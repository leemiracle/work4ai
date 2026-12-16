<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · extra page TUI Popups, Status, and Approval Overlays · fetched 2026-11-19 -->

# TUI Popups, Status, and Approval Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server-protocol/schema/json/CommandExecutionRequestApprovalParams.json](codex-rs/app-server-protocol/schema/json/CommandExecutionRequestApprovalParams.json)
- [codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalParams.json](codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalParams.json)
- [codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalResponse.json](codex-rs/app-server-protocol/schema/json/PermissionsRequestApprovalResponse.json)
- [codex-rs/app-server-protocol/schema/json/ServerRequest.json](codex-rs/app-server-protocol/schema/json/ServerRequest.json)
- [codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewCompletedNotification.json](codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewCompletedNotification.json)
- [codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewStartedNotification.json](codex-rs/app-server-protocol/schema/json/v2/ItemGuardianApprovalReviewStartedNotification.json)
- [codex-rs/app-server-protocol/src/protocol/v2/permissions.rs](codex-rs/app-server-protocol/src/protocol/v2/permissions.rs)
- [codex-rs/tui/src/bottom_pane/approval_overlay.rs](codex-rs/tui/src/bottom_pane/approval_overlay.rs)
- [codex-rs/tui/src/bottom_pane/bottom_pane_view.rs](codex-rs/tui/src/bottom_pane/bottom_pane_view.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer/footer_state.rs](codex-rs/tui/src/bottom_pane/chat_composer/footer_state.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer/history_search.rs](codex-rs/tui/src/bottom_pane/chat_composer/history_search.rs)
- [codex-rs/tui/src/bottom_pane/command_popup.rs](codex-rs/tui/src/bottom_pane/command_popup.rs)
- [codex-rs/tui/src/bottom_pane/file_search_popup.rs](codex-rs/tui/src/bottom_pane/file_search_popup.rs)
- [codex-rs/tui/src/bottom_pane/footer.rs](codex-rs/tui/src/bottom_pane/footer.rs)
- [codex-rs/tui/src/bottom_pane/list_selection_view.rs](codex-rs/tui/src/bottom_pane/list_selection_view.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/layout.rs](codex-rs/tui/src/bottom_pane/request_user_input/layout.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs](codex-rs/tui/src/bottom_pane/request_user_input/mod.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/render.rs](codex-rs/tui/src/bottom_pane/request_user_input/render.rs)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_footer_wrap.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_footer_wrap.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_freeform.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_freeform.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_multi_question_first.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_multi_question_first.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_multi_question_last.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_multi_question_last.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_options.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_options.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_options_notes_visible.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_options_notes_visible.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_scrolling_options.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_scrolling_options.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_tight_height.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_tight_height.snap)
- [codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_wrapped_options.snap](codex-rs/tui/src/bottom_pane/request_user_input/snapshots/codex_tui__bottom_pane__request_user_input__tests__request_user_input_wrapped_options.snap)
- [codex-rs/tui/src/bottom_pane/selection_popup_common.rs](codex-rs/tui/src/bottom_pane/selection_popup_common.rs)
- [codex-rs/tui/src/bottom_pane/skill_popup.rs](codex-rs/tui/src/bottom_pane/skill_popup.rs)
- [codex-rs/tui/src/bottom_pane/skills_toggle_view.rs](codex-rs/tui/src/bottom_pane/skills_toggle_view.rs)
- [codex-rs/tui/src/bottom_pane/slash_commands.rs](codex-rs/tui/src/bottom_pane/slash_commands.rs)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__footer_mode_shortcut_overlay.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__footer_mode_shortcut_overlay.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__footer_mode_shortcut_overlay_queue_submissions.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__footer_mode_shortcut_overlay_queue_submissions.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__mention_popup_type_prefixes.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__mention_popup_type_prefixes.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__plugin_mention_popup.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__plugin_mention_popup.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__slash_popup_res.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__chat_composer__tests__slash_popup_res.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_ctrl_c_quit_idle.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_ctrl_c_quit_idle.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_ctrl_c_quit_running.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_ctrl_c_quit_running.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_collaboration_modes_enabled.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_collaboration_modes_enabled.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_default.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_default.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_running.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_running.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_shift_and_esc.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__footer__tests__footer_shortcuts_shift_and_esc.snap)
- [codex-rs/tui/src/chatwidget/skills.rs](codex-rs/tui/src/chatwidget/skills.rs)
- [codex-rs/tui/src/resume_picker.rs](codex-rs/tui/src/resume_picker.rs)
- [codex-rs/tui/src/skills_helpers.rs](codex-rs/tui/src/skills_helpers.rs)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_screen.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_screen.snap)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_table.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_table.snap)
- [codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_thread_names.snap](codex-rs/tui/src/snapshots/codex_tui__resume_picker__tests__resume_picker_thread_names.snap)
- [codex-rs/tui/src/status/card.rs](codex-rs/tui/src/status/card.rs)
- [codex-rs/tui/src/status/rate_limits.rs](codex-rs/tui/src/status/rate_limits.rs)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_cached_limits_hide_credits_without_flag.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_cached_limits_hide_credits_without_flag.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_credits_and_limits.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_credits_and_limits.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_forked_from.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_forked_from.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_monthly_limit.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_monthly_limit.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_reasoning_details.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_reasoning_details.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_active_user_defined_profile.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_active_user_defined_profile.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_auto_review_permissions.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_auto_review_permissions.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_missing_limits_message.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_missing_limits_message.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_refreshing_limits_notice.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_refreshing_limits_notice.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_stale_limits_message.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_stale_limits_message.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_unavailable_limits_message.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_shows_unavailable_limits_message.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_treats_refreshing_empty_limits_as_unavailable.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_treats_refreshing_empty_limits_as_unavailable.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_truncates_in_narrow_terminal.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_truncates_in_narrow_terminal.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_uses_default_reasoning_when_config_empty.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_uses_default_reasoning_when_config_empty.snap)
- [codex-rs/tui/src/status/tests.rs](codex-rs/tui/src/status/tests.rs)

</details>



This page documents the interactive terminal overlays, status tracking widgets, and modal approval interfaces within the Open Interpreter TUI. These components manage the transition between autonomous agent execution and human-in-the-loop intervention, providing real-time feedback on resource usage, permissions, and task progress.

## Status Indicator Widget

The `StatusIndicatorWidget` is a live task status row rendered above the composer while the agent is busy [codex-rs/tui/src/status_indicator_widget.rs:1-5](). It provides a non-intrusive way to track elapsed time and current sub-tasks without vertical layout churn.

### Key Components
*   **Header**: Animated text (defaulting to "Interpreting") indicating active processing [codex-rs/tui/src/status_indicator_widget.rs:43-44]().
*   **Timer**: Tracks active execution time, supporting pause and resume functionality during user interruptions [codex-rs/tui/src/status_indicator_widget.rs:156-179]().
*   **Inline Message**: A suffix for short context, such as background process summaries from the `unified-exec` system [codex-rs/tui/src/status_indicator_widget.rs:131-135]().
*   **Wrapped Details**: Multi-line text shown below the header for more verbose status updates [codex-rs/tui/src/status_indicator_widget.rs:108-124]().

### Data Flow: Status Updates
The widget receives updates via the `AppEventSender` and triggers redraws through the `FrameRequester` [codex-rs/tui/src/status_indicator_widget.rs:92-94]().

| Function | Purpose |
| :--- | :--- |
| `update_header` | Changes the primary label (e.g., "Searching", "Coding") [codex-rs/tui/src/status_indicator_widget.rs:103-105](). |
| `update_details` | Updates the multi-line description below the header [codex-rs/tui/src/status_indicator_widget.rs:108-113](). |
| `pause_timer` | Halts the elapsed time counter when the agent is waiting [codex-rs/tui/src/status_indicator_widget.rs:156-158](). |

Sources: [codex-rs/tui/src/status_indicator_widget.rs:1-196]()

## Approval Overlay

The `ApprovalOverlay` is a modal interface that intercepts sensitive agent actions (shell execution, file patches, permission changes) and requires explicit user consent [codex-rs/tui/src/bottom_pane/approval_overlay.rs:139-148]().

### Approval Request Types
The system handles several distinct categories of approval requests defined in the `ApprovalRequest` enum [codex-rs/tui/src/bottom_pane/approval_overlay.rs:54-87]():

*   **Exec**: Shell command execution, including command content and reasoning [codex-rs/tui/src/bottom_pane/approval_overlay.rs:55-64]().
*   **Permissions**: Requests for additional sandbox capabilities (e.g., network access) [codex-rs/tui/src/bottom_pane/approval_overlay.rs:65-71]().
*   **ApplyPatch**: Proposed file system modifications [codex-rs/tui/src/bottom_pane/approval_overlay.rs:72-79]().
*   **McpElicitation**: Requests from Model Context Protocol (MCP) servers for additional info [codex-rs/tui/src/bottom_pane/approval_overlay.rs:80-86]().

### Natural Language to Code Entity Mapping: Approvals
The following diagram illustrates how an agent's request for action in "Natural Language Space" maps to specific code structures and TUI components.

Title: Approval Request Lifecycle
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I need to run: rm -rf /'"] -- "Agent Logic" --> B["Proposed Action"]
    end

    subgraph "Code Entity Space"
        B -- "Constructs" --> C["ApprovalRequest::Exec"]
        C -- "Contains" --> D["ReviewDecision"]
        C -- "Pushed to" --> E["ApprovalOverlay::queue"]
        E -- "Rendered by" --> F["ListSelectionView"]
        F -- "User selects" --> G["AppEvent::SubmitResolvedRequest"]
    end
```
Sources: [codex-rs/tui/src/bottom_pane/approval_overlay.rs:54-168]()

## Status Card and Rate Limits

The `/status` command generates a `StatusHistoryCell`, which renders a comprehensive overview of the current session's health, including token usage and rate limits [codex-rs/tui/src/status/card.rs:96-110]().

### Rate Limit Tracking
Rate limits are tracked via `StatusRateLimitData`, which categorizes snapshots as `Available`, `Stale`, `Unavailable`, or `Missing` [codex-rs/tui/src/status/rate_limits.rs:48-57](). A snapshot is considered stale if it is older than 15 minutes [codex-rs/tui/src/status/rate_limits.rs:59-60]().

### Data Representation
*   **Token Usage**: Displays total, input, and output tokens, along with context window saturation [codex-rs/tui/src/status/card.rs:56-61]().
*   **Visual Bars**: Rate limits are rendered using character-based progress bars (e.g., `█` and `░`) [codex-rs/tui/src/status/rate_limits.rs:20-22]().
*   **Permissions Summary**: A human-readable summary of the current sandbox policy (e.g., "read-only", "workspace-write") [codex-rs/tui/src/status/card.rs:100-101]().

Sources: [codex-rs/tui/src/status/card.rs:48-110](), [codex-rs/tui/src/status/rate_limits.rs:48-60]()

## Resume Picker

The `run_resume_picker_with_app_server` function launches an interactive table for selecting previous sessions [codex-rs/tui/src/resume_picker.rs:148-154]().

### Features
*   **Pagination**: Uses cursor-based pagination (default `PAGE_SIZE = 25`) to handle large numbers of threads [codex-rs/tui/src/resume_picker.rs:66]().
*   **Filtering**: Supports filtering by Current Working Directory (CWD) and Model Provider [codex-rs/tui/src/resume_picker.rs:163-165]().
*   **Actions**: Users can choose to `Resume` (continue thread) or `Fork` (clone thread state) [codex-rs/tui/src/resume_picker.rs:106-107]().

Title: Resume Picker Data Flow
```mermaid
graph LR
    subgraph "App Server"
        AS["thread/list API"]
    end

    subgraph "Resume Picker UI"
        LP["PageLoader"] -- "JSON-RPC" --> AS
        AS -- "ThreadList" --> PE["BackgroundEvent::PageLoaded"]
        PE -- "Update" --> PS["PickerState"]
        PS -- "Render" --> T["Ratatui Table"]
    end
```
Sources: [codex-rs/tui/src/resume_picker.rs:66](), [codex-rs/tui/src/resume_picker.rs:106-107](), [codex-rs/tui/src/resume_picker.rs:148-165]()

## Footer and Keyboard Shortcuts

The footer area provides transient hints and context indicators [codex-rs/tui/src/bottom_pane/footer.rs:1-5]().

### Footer Modes
The `FooterMode` enum determines which content is displayed [codex-rs/tui/src/bottom_pane/footer.rs:144-160]():
*   **ShortcutOverlay**: Multi-line help menu shown when the user presses `?` [codex-rs/tui/src/bottom_pane/footer.rs:149-150]().
*   **QuitShortcutReminder**: "Press again to quit" hint shown during `Ctrl+C` sequences [codex-rs/tui/src/bottom_pane/footer.rs:147-148]().
*   **HistorySearch**: UI for incremental history search (`Ctrl+R`) [codex-rs/tui/src/bottom_pane/footer.rs:145-146]().

### Collaboration Indicators
When collaboration modes are enabled, the footer displays the active mode (e.g., "Plan mode", "Execute mode") and a hint to cycle modes using `Shift+Tab` [codex-rs/tui/src/bottom_pane/footer.rs:113-127]().

Sources: [codex-rs/tui/src/bottom_pane/footer.rs:1-160]()

## Request-User-Input View

This specialized overlay handles complex multi-question elicitations from the agent [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:1-8]().

### Implementation Details
*   **State Management**: Each question has an `AnswerState` containing its own `ComposerDraft` and scroll position for options [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:122-131]().
*   **Focus Logic**: The view toggles between `Focus::Options` (selecting predefined answers) and `Focus::Notes` (freeform text input) [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:70-73]().
*   **Composer Reuse**: It embeds a `ChatComposer` configured for plain text to ensure input consistency [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:171-174]().

Sources: [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:1-176]()

---


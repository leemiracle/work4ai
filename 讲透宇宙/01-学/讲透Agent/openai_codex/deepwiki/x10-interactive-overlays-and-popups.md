<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · extra page Interactive Overlays and Popups · fetched 2026-11-13 -->

# Interactive Overlays and Popups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/request_processors/feedback_log_snapshot_tests.rs](codex-rs/app-server/src/request_processors/feedback_log_snapshot_tests.rs)
- [codex-rs/app-server/src/request_processors/feedback_processor.rs](codex-rs/app-server/src/request_processors/feedback_processor.rs)
- [codex-rs/app-server/src/request_processors/feedback_thread_index.rs](codex-rs/app-server/src/request_processors/feedback_thread_index.rs)
- [codex-rs/app-server/src/request_processors/feedback_thread_index_tests.rs](codex-rs/app-server/src/request_processors/feedback_thread_index_tests.rs)
- [codex-rs/app-server/tests/suite/v2/feedback.rs](codex-rs/app-server/tests/suite/v2/feedback.rs)
- [codex-rs/core/src/guardian/feedback.rs](codex-rs/core/src/guardian/feedback.rs)
- [codex-rs/feedback/Cargo.toml](codex-rs/feedback/Cargo.toml)
- [codex-rs/feedback/src/feedback_diagnostics.rs](codex-rs/feedback/src/feedback_diagnostics.rs)
- [codex-rs/feedback/src/feedback_event_tests.rs](codex-rs/feedback/src/feedback_event_tests.rs)
- [codex-rs/feedback/src/guardian.rs](codex-rs/feedback/src/guardian.rs)
- [codex-rs/feedback/src/guardian_tests.rs](codex-rs/feedback/src/guardian_tests.rs)
- [codex-rs/feedback/src/lib.rs](codex-rs/feedback/src/lib.rs)
- [codex-rs/feedback/src/metadata_tests.rs](codex-rs/feedback/src/metadata_tests.rs)
- [codex-rs/feedback/src/report_upload.rs](codex-rs/feedback/src/report_upload.rs)
- [codex-rs/feedback/src/rollout_archive.rs](codex-rs/feedback/src/rollout_archive.rs)
- [codex-rs/feedback/src/rollout_attachment_tests.rs](codex-rs/feedback/src/rollout_attachment_tests.rs)
- [codex-rs/feedback/src/upload.rs](codex-rs/feedback/src/upload.rs)
- [codex-rs/rollout/src/compression/read_diagnostics.rs](codex-rs/rollout/src/compression/read_diagnostics.rs)
- [codex-rs/rollout/src/compression/read_diagnostics_tests.rs](codex-rs/rollout/src/compression/read_diagnostics_tests.rs)
- [codex-rs/tui/src/app/agent_center/render.rs](codex-rs/tui/src/app/agent_center/render.rs)
- [codex-rs/tui/src/app/agent_center/rows.rs](codex-rs/tui/src/app/agent_center/rows.rs)
- [codex-rs/tui/src/app/agent_center_tests.rs](codex-rs/tui/src/app/agent_center_tests.rs)
- [codex-rs/tui/src/app/agents_overview.rs](codex-rs/tui/src/app/agents_overview.rs)
- [codex-rs/tui/src/app/agents_overview_actions.rs](codex-rs/tui/src/app/agents_overview_actions.rs)
- [codex-rs/tui/src/app/agents_overview_actions_tests.rs](codex-rs/tui/src/app/agents_overview_actions_tests.rs)
- [codex-rs/tui/src/app/agents_overview_details.rs](codex-rs/tui/src/app/agents_overview_details.rs)
- [codex-rs/tui/src/app/agents_overview_grouping.rs](codex-rs/tui/src/app/agents_overview_grouping.rs)
- [codex-rs/tui/src/app/agents_overview_tests.rs](codex-rs/tui/src/app/agents_overview_tests.rs)
- [codex-rs/tui/src/app/agents_overview_threads.rs](codex-rs/tui/src/app/agents_overview_threads.rs)
- [codex-rs/tui/src/app/agents_overview_usage.rs](codex-rs/tui/src/app/agents_overview_usage.rs)
- [codex-rs/tui/src/app/agents_overview_usage_tests.rs](codex-rs/tui/src/app/agents_overview_usage_tests.rs)
- [codex-rs/tui/src/app/agents_overview_view.rs](codex-rs/tui/src/app/agents_overview_view.rs)
- [codex-rs/tui/src/app/feedback_upload.rs](codex-rs/tui/src/app/feedback_upload.rs)
- [codex-rs/tui/src/app/history_pagination.rs](codex-rs/tui/src/app/history_pagination.rs)
- [codex-rs/tui/src/app/history_ui.rs](codex-rs/tui/src/app/history_ui.rs)
- [codex-rs/tui/src/app/recap.rs](codex-rs/tui/src/app/recap.rs)
- [codex-rs/tui/src/app/recap_tests.rs](codex-rs/tui/src/app/recap_tests.rs)
- [codex-rs/tui/src/app/snapshots/codex_tui__app__agents_overview__tests__actions__hiding_tasks_keeps_selection_adjacent_in_display_order.snap](codex-rs/tui/src/app/snapshots/codex_tui__app__agents_overview__tests__actions__hiding_tasks_keeps_selection_adjacent_in_display_order.snap)
- [codex-rs/tui/src/app/snapshots/codex_tui__app__agents_overview__tests__command_center__live_center_keeps_status_order_across_progress_refreshes.snap](codex-rs/tui/src/app/snapshots/codex_tui__app__agents_overview__tests__command_center__live_center_keeps_status_order_across_progress_refreshes.snap)
- [codex-rs/tui/src/app/snapshots/codex_tui__app__agents_overview__tests__command_center__live_center_selected_status_styles.snap](codex-rs/tui/src/app/snapshots/codex_tui__app__agents_overview__tests__command_center__live_center_selected_status_styles.snap)
- [codex-rs/tui/src/app/snapshots/codex_tui__app__owned_transcript__tests__browsing__browsing_footer.snap](codex-rs/tui/src/app/snapshots/codex_tui__app__owned_transcript__tests__browsing__browsing_footer.snap)
- [codex-rs/tui/src/app/snapshots/codex_tui__app__owned_transcript__tests__prompt_navigation.snap](codex-rs/tui/src/app/snapshots/codex_tui__app__owned_transcript__tests__prompt_navigation.snap)
- [codex-rs/tui/src/app/snapshots/codex_tui__app__tests__owned_prompt_revert_retained_history.snap](codex-rs/tui/src/app/snapshots/codex_tui__app__tests__owned_prompt_revert_retained_history.snap)
- [codex-rs/tui/src/app/tests/navigation_reconnect_tests.rs](codex-rs/tui/src/app/tests/navigation_reconnect_tests.rs)
- [codex-rs/tui/src/app/tests/realtime_requests.rs](codex-rs/tui/src/app/tests/realtime_requests.rs)
- [codex-rs/tui/src/app/tests/recap_generation_tests.rs](codex-rs/tui/src/app/tests/recap_generation_tests.rs)
- [codex-rs/tui/src/app/tests/snapshots/codex_tui__app__tests__transcript_composer__transcript_flag_off_viewer.snap](codex-rs/tui/src/app/tests/snapshots/codex_tui__app__tests__transcript_composer__transcript_flag_off_viewer.snap)
- [codex-rs/tui/src/app/tests/transcript_composer.rs](codex-rs/tui/src/app/tests/transcript_composer.rs)
- [codex-rs/tui/src/app/thread_title.rs](codex-rs/tui/src/app/thread_title.rs)
- [codex-rs/tui/src/app/thread_title_tests.rs](codex-rs/tui/src/app/thread_title_tests.rs)
- [codex-rs/tui/src/app_backtrack.rs](codex-rs/tui/src/app_backtrack.rs)
- [codex-rs/tui/src/app_backtrack/legacy_input.rs](codex-rs/tui/src/app_backtrack/legacy_input.rs)
- [codex-rs/tui/src/app_event_sender.rs](codex-rs/tui/src/app_event_sender.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer/composer_layout.rs](codex-rs/tui/src/bottom_pane/chat_composer/composer_layout.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer/footer_state_tests.rs](codex-rs/tui/src/bottom_pane/chat_composer/footer_state_tests.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer/snapshots/codex_tui__bottom_pane__chat_composer__status_surface__tests__slash_popup_footer_wide.snap](codex-rs/tui/src/bottom_pane/chat_composer/snapshots/codex_tui__bottom_pane__chat_composer__status_surface__tests__slash_popup_footer_wide.snap)
- [codex-rs/tui/src/bottom_pane/feedback_view.rs](codex-rs/tui/src/bottom_pane/feedback_view.rs)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__feedback_view__tests__feedback_upload_consent_lists_doctor_report.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__feedback_view__tests__feedback_upload_consent_lists_doctor_report.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__feedback_view__tests__feedback_upload_consent_lists_windows_sandbox_log_when_included.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__feedback_view__tests__feedback_upload_consent_lists_windows_sandbox_log_when_included.snap)
- [codex-rs/tui/src/bottom_pane/voice_strip.rs](codex-rs/tui/src/bottom_pane/voice_strip.rs)
- [codex-rs/tui/src/bottom_pane/voice_strip_tests.rs](codex-rs/tui/src/bottom_pane/voice_strip_tests.rs)
- [codex-rs/tui/src/chatwidget/realtime.rs](codex-rs/tui/src/chatwidget/realtime.rs)
- [codex-rs/tui/src/chatwidget/realtime/recording_controls.rs](codex-rs/tui/src/chatwidget/realtime/recording_controls.rs)
- [codex-rs/tui/src/chatwidget/realtime/recording_controls_tests.rs](codex-rs/tui/src/chatwidget/realtime/recording_controls_tests.rs)
- [codex-rs/tui/src/chatwidget/realtime/session_metrics_tests.rs](codex-rs/tui/src/chatwidget/realtime/session_metrics_tests.rs)
- [codex-rs/tui/src/chatwidget/realtime/snapshots/codex_tui__chatwidget__realtime__tests__recording_controls_tests__voice_footer_renders_the_main_conversation_states.snap](codex-rs/tui/src/chatwidget/realtime/snapshots/codex_tui__chatwidget__realtime__tests__recording_controls_tests__voice_footer_renders_the_main_conversation_states.snap)
- [codex-rs/tui/src/chatwidget/realtime/snapshots/codex_tui__chatwidget__realtime__tests__recording_controls_tests__voice_meters_do_not_sample_again_on_early_redraws.snap](codex-rs/tui/src/chatwidget/realtime/snapshots/codex_tui__chatwidget__realtime__tests__recording_controls_tests__voice_meters_do_not_sample_again_on_early_redraws.snap)
- [codex-rs/tui/src/chatwidget/realtime_split_flap.rs](codex-rs/tui/src/chatwidget/realtime_split_flap.rs)
- [codex-rs/tui/src/chatwidget/realtime_split_flap_tests.rs](codex-rs/tui/src/chatwidget/realtime_split_flap_tests.rs)
- [codex-rs/tui/src/chatwidget/realtime_tests.rs](codex-rs/tui/src/chatwidget/realtime_tests.rs)
- [codex-rs/tui/src/chatwidget/realtime_tests/caption_replay.rs](codex-rs/tui/src/chatwidget/realtime_tests/caption_replay.rs)
- [codex-rs/tui/src/chatwidget/realtime_tests/handoffs.rs](codex-rs/tui/src/chatwidget/realtime_tests/handoffs.rs)
- [codex-rs/tui/src/chatwidget/realtime_tests/lifecycle.rs](codex-rs/tui/src/chatwidget/realtime_tests/lifecycle.rs)
- [codex-rs/tui/src/chatwidget/realtime_tests/transcripts.rs](codex-rs/tui/src/chatwidget/realtime_tests/transcripts.rs)
- [codex-rs/tui/src/chatwidget/safety_buffering.rs](codex-rs/tui/src/chatwidget/safety_buffering.rs)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__feedback_good_result_consent_popup.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__feedback_good_result_consent_popup.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__feedback_upload_consent_popup.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__feedback_upload_consent_popup.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_retry_confirmation.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_retry_confirmation.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_retry_confirmation_narrow.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_retry_confirmation_narrow.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_retry_prompt.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_retry_prompt.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_side_conversation_without_retry.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_side_conversation_without_retry.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_status_without_retry.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__safety_buffering_status_without_retry.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__voice_live_transcript_and_stream.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__voice_live_transcript_and_stream.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__voice_partial_transcript_hidden.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__voice_partial_transcript_hidden.snap)
- [codex-rs/tui/src/chatwidget/tests/snapshots/codex_tui__chatwidget__tests__app_server__app_server_bio_policy_error_renders_dedicated_notice.snap](codex-rs/tui/src/chatwidget/tests/snapshots/codex_tui__chatwidget__tests__app_server__app_server_bio_policy_error_renders_dedicated_notice.snap)
- [codex-rs/tui/src/history_cell/notices.rs](codex-rs/tui/src/history_cell/notices.rs)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__cyber_policy_error_event_narrow_snapshot.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__cyber_policy_error_event_narrow_snapshot.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__cyber_policy_error_event_snapshot.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__cyber_policy_error_event_snapshot.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__safety_access_block_event_snapshot.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__safety_access_block_event_snapshot.snap)
- [codex-rs/tui/src/motion.rs](codex-rs/tui/src/motion.rs)
- [codex-rs/tui/src/pager_overlay.rs](codex-rs/tui/src/pager_overlay.rs)
- [codex-rs/tui/src/pager_overlay/scrolling.rs](codex-rs/tui/src/pager_overlay/scrolling.rs)
- [codex-rs/tui/src/pager_overlay/scrolling_tests.rs](codex-rs/tui/src/pager_overlay/scrolling_tests.rs)
- [codex-rs/tui/src/pager_overlay/transcript.rs](codex-rs/tui/src/pager_overlay/transcript.rs)
- [codex-rs/tui/src/pager_overlay/transcript_tests.rs](codex-rs/tui/src/pager_overlay/transcript_tests.rs)
- [codex-rs/tui/src/resume_picker.rs](codex-rs/tui/src/resume_picker.rs)
- [codex-rs/tui/src/resume_picker/archive.rs](codex-rs/tui/src/resume_picker/archive.rs)
- [codex-rs/tui/src/resume_picker/archive_tests.rs](codex-rs/tui/src/resume_picker/archive_tests.rs)
- [codex-rs/tui/src/resume_picker/sources.rs](codex-rs/tui/src/resume_picker/sources.rs)
- [codex-rs/tui/src/shimmer.rs](codex-rs/tui/src/shimmer.rs)
- [codex-rs/tui/src/snapshots/codex_tui__app__agents_overview__tests__agents_overview_worktree_grouping.snap](codex-rs/tui/src/snapshots/codex_tui__app__agents_overview__tests__agents_overview_worktree_grouping.snap)
- [codex-rs/tui/src/snapshots/codex_tui__transcript_view__tests__consecutive_user_prompts_share_one_background_block.snap](codex-rs/tui/src/snapshots/codex_tui__transcript_view__tests__consecutive_user_prompts_share_one_background_block.snap)
- [codex-rs/tui/src/temporary_structured_request.rs](codex-rs/tui/src/temporary_structured_request.rs)
- [codex-rs/tui/src/temporary_structured_request_tests.rs](codex-rs/tui/src/temporary_structured_request_tests.rs)
- [codex-rs/tui/src/transcript_view/prompt_header.rs](codex-rs/tui/src/transcript_view/prompt_header.rs)
- [codex-rs/tui/src/transcript_view/prompt_header_tests.rs](codex-rs/tui/src/transcript_view/prompt_header_tests.rs)
- [codex-rs/tui/src/transcript_view/snapshots/codex_tui__transcript_view__prompt_header__tests__header_sanitizes_controls_and_truncates_by_display_width.snap](codex-rs/tui/src/transcript_view/snapshots/codex_tui__transcript_view__prompt_header__tests__header_sanitizes_controls_and_truncates_by_display_width.snap)
- [codex-rs/tui/src/transcript_view/snapshots/codex_tui__transcript_view__prompt_header__tests__prompt_header_tracks_reading_and_yields_to_visible_prompts_and_short_screens.snap](codex-rs/tui/src/transcript_view/snapshots/codex_tui__transcript_view__prompt_header__tests__prompt_header_tracks_reading_and_yields_to_visible_prompts_and_short_screens.snap)

</details>



This page documents the interactive overlay, modal, and popup system in the Codex Terminal User Interface (TUI). It details how interactive overlays like approval prompts, pager/transcript overlays, resume pickers, feedback views, settings popups, and the realtime voice UI are implemented and integrated. The page covers their architecture, input handling, state management, and key interactions through the `AppEvent` message bus.

For foundational TUI layout and rendering, see [codex-rs/tui/src/chatwidget/constructor.rs:1-161](). For the `BottomPane` and modal view stack, see [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:105-109]().

---

## Overlay Architecture and Layering

The Codex TUI organizes its interactive overlays using a strict three-tier overlay layering model. This model ensures focused input management, screen coverage, and priority dismissal.

```mermaid
graph TD
    App["App\n(codex-rs/tui/src/app.rs)"]
    ChatWidget["ChatWidget\n(codex-rs/tui/src/chatwidget/constructor.rs)"]
    BottomPane["BottomPane\n(codex-rs/tui/src/bottom_pane/request_user_input/mod.rs)"]
    ChatComposer["ChatComposer\n(codex-rs/tui/src/bottom_pane/request_user_input/mod.rs)"]

    App -->|overlay: Option<Overlay>| FullScreenOverlay["TranscriptOverlay / StaticOverlay / ResumePicker\n(codex-rs/tui/src/pager_overlay.rs)"]
    ChatWidget --> BottomPane
    BottomPane -->|view_stack: Vec<Box<dyn BottomPaneView>>| ViewStack["BottomPaneView Implementations"]
    BottomPane --> ChatComposer
    ChatComposer -->|active_popup: ActivePopup| Popups["CommandPopup / FileSearchPopup / SkillPopup"]

    ViewStack -->|Modal Views| ApprovalOverlay["ApprovalOverlay\n(codex-rs/tui/src/bottom_pane/approval_overlay.rs)"]
    ViewStack -->|Modal Views| ListSelectionView["ListSelectionView"]
    ViewStack -->|Modal Views| RequestUserInputOverlay["RequestUserInputOverlay\n(codex-rs/tui/src/bottom_pane/request_user_input/mod.rs)"]
    ViewStack -->|Modal Views| PluginsView["Plugins View / Marketplace\n(codex-rs/tui/src/chatwidget/plugins.rs)"]
    ViewStack -->|Modal Views| FeedbackView["FeedbackView\n(codex-rs/tui/src/bottom_pane/feedback_view.rs)"]
    ViewStack -->|Modal Views| McpServerElicitation["McpServerElicitation\n(codex-rs/tui/src/bottom_pane/mcp_server_elicitation.rs)"]
    ViewStack -->|Modal Views| AppLinkView["AppLinkView\n(codex-rs/tui/src/bottom_pane/app_link_view.rs)"]
```

| Overlay Layer           | Owner Component                  | Screen Scope          | Representative Examples                                               |
|------------------------|---------------------------------|-----------------------|----------------------------------------------------------------------|
| Composer Popups        | `ChatComposer.active_popup`      | Directly above input  | `CommandPopup`, `FileSearchPopup`, `SkillPopup`                     |
| Bottom-Pane View Stack | `BottomPane.view_stack`          | Replaces composer input | `ApprovalOverlay`, `ListSelectionView`, `RequestUserInputOverlay`, `PluginsView`, `FeedbackView`, `McpServerElicitation`, `AppLinkView` |
| Full-Screen Overlay    | `App.overlay`                    | Covers full viewport  | `TranscriptOverlay`, `StaticOverlay`, `ResumePicker`                 |

This layering ensures clean focus management: the `active_popup` is the most ephemeral, the `view_stack` handles interactive modal views, and the full-screen `overlay` dominates for transcript browsing and session picking.

Sources: [codex-rs/tui/src/pager_overlay.rs:44-97](), [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:105-109](), [codex-rs/tui/src/chatwidget/constructor.rs:1-161]()

---

## The `BottomPaneView` Protocol

All modal views hosted inside the `BottomPane` implement the `BottomPaneView` trait, which defines their interaction lifecycle and cancellation semantics.

### Core Trait Methods

- `handle_key_event(&mut self, event: KeyEvent) -> Result<bool>`  
  Handles scoped keyboard input events. Returns whether the event was handled.
  [codex-rs/tui/src/bottom_pane/bottom_pane_view.rs:29-30]()

- `on_ctrl_c(&mut self) -> CancellationEvent`  
  Ensures consistent cancellation behavior on Ctrl+C interrupts.
  [codex-rs/tui/src/bottom_pane/bottom_pane_view.rs:32-33]()

- `is_complete(&self) -> bool`  
  Indicates if the view should be popped off the modal stack (closed).
  [codex-rs/tui/src/bottom_pane/bottom_pane_view.rs:35-36]()

- `prefer_esc_to_handle_key_event(&self) -> bool`  
  Controls whether an `Esc` key should be interpreted locally (e.g., for editing inside the view) or consume cancellation.
  [codex-rs/tui/src/bottom_pane/bottom_pane_view.rs:38-39]()

### Input Routing Logic

Keyboard input at runtime goes in priority order:

1. Topmost `BottomPaneView` in the `BottomPane.view_stack`.
2. If no modal views are active, the `ChatComposer.active_popup` receives input.
3. Underlying conversation history handles inputs as fallback.

This ensures modal overlays like approvals or selection views fully capture input without interference.

Sources: [codex-rs/tui/src/bottom_pane/bottom_pane_view.rs:1-100](), [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:105-109]()

---

## Approval Overlays

Approval overlays present high-risk user confirmation dialogs in response to agent tool requests requiring explicit user consent, such as:

- Executing shell commands (`Exec`)
- Applying code patches (`ApplyPatch`)
- Requesting elevated permissions (`Permissions`)
- External MCP server elicitations (`McpElicitation`)

The primary struct is `ApprovalOverlay` which renders choices and handles user decision input.

### Flow and Interaction

When the app-server dispatches an approval request:

1. The TUI pushes an `ApprovalOverlay` onto the `BottomPane.view_stack`, displaying the approval prompt.
2. User inputs select denials or explicit approvals ("Allow once").
3. On confirmation, an `AppEvent` with the decision is sent to the core agent.
4. The core resumes or aborts the tool execution flow depending on the decision.

MCP elicitation requests enforce that pressing `Esc` always cancels (no accidental silent approval).

```mermaid
sequenceDiagram
    participant AppServer as "AppServerSession"
    participant TUI as "ChatWidget / ApprovalOverlay"
    participant Core as "Codex Core Agent"

    AppServer->>TUI: Send Approval Request (e.g. McpElicitation)
    TUI->>TUI: Push ApprovalOverlay onto BottomPane view stack
    TUI->>Core: User selects approval/deny
    Core->>AppServer: Submit approval decision event
    AppServer->>Core: Resume or abort tool exec flow
```

Sources: [codex-rs/tui/src/chatwidget/permission_popups.rs:1-172](), [codex-rs/tui/src/chatwidget/tests/permissions.rs:1-156]()

---

## Request User Input Overlays

`RequestUserInputOverlay` manages interactive multi-question inputs that tools may request dynamically during execution. This overlay supports freeform notes, option selections, and timeouts.

### State Model

- `AnswerState` tracks current option index, drafts for questions notes (via `ComposerDraft`), commit readiness, and visibility states.
  [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:129-138]()
- Input focus jumps seamlessly between selecting options and typing notes.
- Typing triggers focus switch from option list to note buffer automatically.

### Auto-Resolution Countdown

An auto-resolution timer drives state transitions:

- `HiddenGrace` — brief grace period after display.
- `VisibleCountdown` — countdown timer visible to user.
- `Due` — timeout reached, auto-submitting the current selection.

This is implemented with internal timers in the overlay event loop.
[codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:83-88]()

Sources: [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:1-188]()

---

## Resume Picker and Transcript Backtracking

### Resume Picker

The resume picker lets users browse and select previous conversation threads to resume or fork. It fetches thread listings with paged requests to the app-server using `ThreadListParams`. Filtering by working directory and sorting by activity is supported.

The main types and flow:

- `SessionTarget` describes candidate threads with metadata (thread id, cwd, history mode) [codex-rs/tui/src/resume_picker.rs:113-122]().
- The picker issues async page loads (`PageLoadRequest`) and maintains selection state [codex-rs/tui/src/resume_picker.rs:190-201]().
- User picks an action: resume, fork, start fresh, or exit [codex-rs/tui/src/resume_picker.rs:143-150]().

Sources: [codex-rs/tui/src/resume_picker.rs:1-210](), [codex-rs/tui/src/pager_overlay.rs:44-97]()

### Transcript Browsing and Backtracking

Backtracking enables users to "rewind" conversation history to edit previous user messages.

Feature flow:

1. Pressing `Esc` with an empty composer primes backtrack mode and captures the base thread context [codex-rs/tui/src/app_backtrack.rs:144-155]().
2. Pressing `Esc` again opens a compact transcript overlay showing user prompts [codex-rs/tui/src/app_backtrack.rs:144-155]().
3. Navigate user prompts with `Left`/`Right`.
4. Use `Ctrl+T` to toggle detailed view of transcript entries [codex-rs/tui/src/app_backtrack.rs:1-23]().
5. Confirm with `Enter` to revert to the selected prompt for editing.

The selection is encapsulated in `BacktrackSelection` containing thread id, user message index, and prompt content [codex-rs/tui/src/app_backtrack.rs:115-123]().

On confirming, a revert event is emitted to restore state for in-place editing [codex-rs/tui/src/app_backtrack.rs:157-164]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant App as "TUI App (App struct / BacktrackState)"
    participant Core as "Codex Core Agent"

    User->>App: "Press Esc (empty composer)"
    App->>App: "Prime backtrack mode (BacktrackState)"
    User->>App: "Press Esc again"
    App->>App: "Open transcript overlay (TranscriptOverlay)"
    User->>App: "Navigate Left/Right, Ctrl+T for details"
    User->>App: "Press Enter to select prompt"
    App->>Core: "Emit RevertSessionForPromptEdit with BacktrackSelection"
    Core->>App: "Restore session state for editing"
```

Sources: [codex-rs/tui/src/app_backtrack.rs:1-164](), [codex-rs/tui/src/pager_overlay.rs:44-97]()

---

## Feedback Views and Settings Popups

### Feedback Views

The TUI provides a `FeedbackView` to allow users to submit feedback, including logs and diagnostic information.

- The `FeedbackView` is pushed onto the `BottomPane`'s view stack [codex-rs/tui/src/bottom_pane/feedback_view.rs:1-10]().
- It collects user input for classification and reason.
- The `FeedbackRequestProcessor` on the app-server handles the actual upload, including gathering attachments like daemon logs, tools cache, and sandbox logs [codex-rs/app-server/src/request_processors/feedback_processor.rs:55-67]().
- Feedback can be uploaded or saved locally [codex-rs/app-server/src/request_processors/feedback_processor.rs:69-92]().

Sources: [codex-rs/tui/src/bottom_pane/feedback_view.rs:1-10](), [codex-rs/app-server/src/request_processors/feedback_processor.rs:1-182](), [codex-rs/feedback/src/lib.rs:1-76]()

### Settings Popups and Config Persistence

Settings popups allow runtime configuration edits (e.g., collaboration modes, daybreak access, permission profiles).

- Config changes leverage async persistence or config editting builders like `ConfigEditsBuilder` [codex-rs/tui/src/resume_picker.rs:18-19]().
- Settings changes update the in-memory configuration state and synchronize views.
- Permission profiles and approval policies are managed with overlays that fetch server catalogs and allow explicit user selection.

Sources: [codex-rs/tui/src/resume_picker.rs:1-210](), [codex-rs/tui/src/app/agents_overview.rs:78-87]()

---

## Realtime Voice UI

The realtime voice user interface is handled by `RealtimeConversationUiState` in `chatwidget/realtime.rs`.

Highlights:

- The voice UI is a locally owned WebRTC voice streaming session, supporting live captioning [codex-rs/tui/src/chatwidget/realtime.rs:1-5]().
- The UI state machine transitions through:
  - `Inactive`
  - `Starting`
  - `Active`
  - `Stopping`
  [codex-rs/tui/src/chatwidget/realtime.rs:101-107]()

- Transcripts are rendered with split-flap animation effects and isolate completed stable lines from interleaved partial captions [codex-rs/tui/src/chatwidget/realtime.rs:1-5]().
- Voice amplitude history maintains smooth visual feedback [codex-rs/tui/src/chatwidget/realtime.rs:159-160]().
- Recovery logic suppresses stale speech output while preserving fallback unspoken text on interruption [codex-rs/tui/src/chatwidget/realtime.rs:1-5]().

Sources: [codex-rs/tui/src/chatwidget/realtime.rs:1-192]()

---

## Natural Language Space to Code Entity Space Mapping

We provide two bridging diagrams that map user-facing interactive overlay concepts to specific code entities in the codebase.

### Bridge Diagram 1: Approval and Modal Workflows

```mermaid
graph TD
    NL_Approval["User Approves Shell Command or MCP Elicitation"] --> CE_ApprovalOverlay["ApprovalOverlay\n(tui/src/chatwidget/permission_popups.rs)"]
    NL_UserInput["Multi-Question Tool Prompt"] --> CE_UserInput["RequestUserInputOverlay\n(tui/src/bottom_pane/request_user_input/mod.rs)"]
    NL_Resume["Session Resume & Forking Selection"] --> CE_Resume["ResumePicker\n(tui/src/resume_picker.rs)"]
    NL_Feedback["User Submits Feedback"] --> CE_FeedbackView["FeedbackView\n(tui/src/bottom_pane/feedback_view.rs)"]

    CE_ApprovalOverlay --> CE_AppEvent["AppEvent Dispatcher\n(tui/src/app_event.rs)"]
    CE_UserInput --> CE_AppEvent
    CE_Resume --> CE_AppEvent
    CE_FeedbackView --> CE_AppEvent
```

Sources: [codex-rs/tui/src/chatwidget/permission_popups.rs:1-172](), [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:1-188](), [codex-rs/tui/src/resume_picker.rs:1-210](), [codex-rs/tui/src/bottom_pane/feedback_view.rs:1-10]()

### Bridge Diagram 2: Pager, Plugins, and Voice UI

```mermaid
graph TD
    NL_Transcript["Transcript Backtracking & Browsing"] --> CE_Backtrack["BacktrackState & TranscriptOverlay\n(tui/src/app_backtrack.rs, tui/src/pager_overlay.rs)"]
    NL_Voice["Realtime WebRTC Voice Session"] --> CE_Realtime["RealtimeConversationUiState\n(tui/src/chatwidget/realtime.rs)"]
    NL_Settings["User Changes Settings"] --> CE_ConfigPersistence["ConfigPersistence\n(tui/src/resume_picker.rs)"]

    CE_Backtrack --> CE_TuiEvent["TuiEvent Loop\n(tui/src/tui.rs)"]
    CE_Realtime --> CE_Webrtc["RealtimeWebrtcSessionHandle\n(codex-realtime-webrtc)"]
    CE_ConfigPersistence --> CE_AppEvent["AppEvent Dispatcher\n(tui/src/app_event.rs)"]
```

Sources: [codex-rs/tui/src/app_backtrack.rs:1-164](), [codex-rs/tui/src/pager_overlay.rs:44-97](), [codex-rs/tui/src/chatwidget/realtime.rs:1-192](), [codex-rs/tui/src/resume_picker.rs:1-210]()

---

## References

| Concept / Subsystem                  | Source Citation                                         |
|------------------------------------|--------------------------------------------------------|
| Approval Overlay and Requests       | [codex-rs/tui/src/chatwidget/permission_popups.rs:1-172]() |
| Request User Input Overlay          | [codex-rs/tui/src/bottom_pane/request_user_input/mod.rs:1-188]() |
| Transcript & Static Pager Overlays | [codex-rs/tui/src/pager_overlay.rs:44-97]()            |
| Backtracking State & Revert Logic  | [codex-rs/tui/src/app_backtrack.rs:1-164]()            |
| Realtime Voice UI & Split-Flap     | [codex-rs/tui/src/chatwidget/realtime.rs:1-192]()      |
| Bottom Pane View Protocol           | [codex-rs/tui/src/bottom_pane/bottom_pane_view.rs:1-100]() |
| Feedback View                       | [codex-rs/tui/src/bottom_pane/feedback_view.rs:1-10]() |
| Resume Picker                       | [codex-rs/tui/src/resume_picker.rs:1-210]()            |

Sources: All cited files above.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/agent_init.py](agent/agent_init.py)
- [agent/agent_runtime_helpers.py](agent/agent_runtime_helpers.py)
- [agent/auxiliary_client.py](agent/auxiliary_client.py)
- [agent/chat_completion_helpers.py](agent/chat_completion_helpers.py)
- [agent/compression_facade.py](agent/compression_facade.py)
- [agent/context_compressor.py](agent/context_compressor.py)
- [agent/conversation_compression.py](agent/conversation_compression.py)
- [agent/conversation_compression_manual.py](agent/conversation_compression_manual.py)
- [agent/conversation_loop.py](agent/conversation_loop.py)
- [agent/manual_compression_feedback.py](agent/manual_compression_feedback.py)
- [agent/memory_manager.py](agent/memory_manager.py)
- [agent/memory_provider.py](agent/memory_provider.py)
- [agent/model_metadata_token_memo.py](agent/model_metadata_token_memo.py)
- [agent/runtime_session_lifecycle.py](agent/runtime_session_lifecycle.py)
- [agent/turn_context.py](agent/turn_context.py)
- [agent/turn_finalizer.py](agent/turn_finalizer.py)
- [cli-config.yaml.example](cli-config.yaml.example)
- [cli.py](cli.py)
- [contributors/emails/12357213+Halldrix@users.noreply.github.com](contributors/emails/12357213+Halldrix@users.noreply.github.com)
- [evals/desktop_bug_campaign/leases_live.py](evals/desktop_bug_campaign/leases_live.py)
- [gateway/run.py](gateway/run.py)
- [gateway/session.py](gateway/session.py)
- [gateway/session_images.py](gateway/session_images.py)
- [gateway/session_lifecycle.py](gateway/session_lifecycle.py)
- [gateway/session_persistence.py](gateway/session_persistence.py)
- [gateway/session_recovery.py](gateway/session_recovery.py)
- [gateway/session_transcript.py](gateway/session_transcript.py)
- [gateway/shutdown_flush.py](gateway/shutdown_flush.py)
- [gateway/slash_commands.py](gateway/slash_commands.py)
- [hermes_cli/cli_commands_mixin.py](hermes_cli/cli_commands_mixin.py)
- [hermes_cli/commands.py](hermes_cli/commands.py)
- [hermes_cli/commands_platforms.py](hermes_cli/commands_platforms.py)
- [hermes_cli/config.py](hermes_cli/config.py)
- [hermes_cli/config_defaults.py](hermes_cli/config_defaults.py)
- [hermes_cli/context_switch_guard.py](hermes_cli/context_switch_guard.py)
- [hermes_cli/main.py](hermes_cli/main.py)
- [hermes_cli/setup.py](hermes_cli/setup.py)
- [hermes_state.py](hermes_state.py)
- [hermes_state_worker_lifecycle.py](hermes_state_worker_lifecycle.py)
- [run_agent.py](run_agent.py)
- [scripts/gen_plugin_api_docs.py](scripts/gen_plugin_api_docs.py)
- [tests/agent/test_auxiliary_client.py](tests/agent/test_auxiliary_client.py)
- [tests/agent/test_compression_commit_fence_race.py](tests/agent/test_compression_commit_fence_race.py)
- [tests/agent/test_compression_concurrent_fork.py](tests/agent/test_compression_concurrent_fork.py)
- [tests/agent/test_compression_stall_fallback.py](tests/agent/test_compression_stall_fallback.py)
- [tests/agent/test_context_compressor.py](tests/agent/test_context_compressor.py)
- [tests/agent/test_conversation_compression_manual.py](tests/agent/test_conversation_compression_manual.py)
- [tests/agent/test_manual_compression_feedback.py](tests/agent/test_manual_compression_feedback.py)
- [tests/agent/test_memory_provider.py](tests/agent/test_memory_provider.py)
- [tests/agent/test_memory_stalled_background_call.py](tests/agent/test_memory_stalled_background_call.py)
- [tests/agent/test_streaming_context_scrubber.py](tests/agent/test_streaming_context_scrubber.py)
- [tests/agent/test_switch_model_reapplies_config_context_pin.py](tests/agent/test_switch_model_reapplies_config_context_pin.py)
- [tests/agent/test_token_memo_lru_budget.py](tests/agent/test_token_memo_lru_budget.py)
- [tests/agent/test_token_memo_release_on_close.py](tests/agent/test_token_memo_release_on_close.py)
- [tests/agent/test_turn_context.py](tests/agent/test_turn_context.py)
- [tests/agent/test_turn_finalizer_final_response_persistence.py](tests/agent/test_turn_finalizer_final_response_persistence.py)
- [tests/agent/test_turn_finalizer_iteration_limit_exit.py](tests/agent/test_turn_finalizer_iteration_limit_exit.py)
- [tests/e2e/core/platforms/test_telegram_thread_never_routes_to_delegate_child.py](tests/e2e/core/platforms/test_telegram_thread_never_routes_to_delegate_child.py)
- [tests/gateway/test_active_turn_recovery.py](tests/gateway/test_active_turn_recovery.py)
- [tests/gateway/test_agent_cache.py](tests/gateway/test_agent_cache.py)
- [tests/gateway/test_agent_cache_memory_lifecycle.py](tests/gateway/test_agent_cache_memory_lifecycle.py)
- [tests/gateway/test_compress_command.py](tests/gateway/test_compress_command.py)
- [tests/gateway/test_compression_in_flight_check.py](tests/gateway/test_compression_in_flight_check.py)
- [tests/gateway/test_delegate_child_route_guard.py](tests/gateway/test_delegate_child_route_guard.py)
- [tests/gateway/test_hygiene_failure_cooldown_ladder.py](tests/gateway/test_hygiene_failure_cooldown_ladder.py)
- [tests/gateway/test_interrupt_keeps_parked_internal_wake.py](tests/gateway/test_interrupt_keeps_parked_internal_wake.py)
- [tests/gateway/test_profile_spool_recovery.py](tests/gateway/test_profile_spool_recovery.py)
- [tests/gateway/test_queued_native_image_session_key.py](tests/gateway/test_queued_native_image_session_key.py)
- [tests/gateway/test_resume_delegate_child_sticks.py](tests/gateway/test_resume_delegate_child_sticks.py)
- [tests/gateway/test_route_transition_racing_turn.py](tests/gateway/test_route_transition_racing_turn.py)
- [tests/gateway/test_routing_entry_origin_heal.py](tests/gateway/test_routing_entry_origin_heal.py)
- [tests/gateway/test_session.py](tests/gateway/test_session.py)
- [tests/gateway/test_session_hygiene.py](tests/gateway/test_session_hygiene.py)
- [tests/gateway/test_session_images.py](tests/gateway/test_session_images.py)
- [tests/gateway/test_session_images_profile.py](tests/gateway/test_session_images_profile.py)
- [tests/gateway/test_session_recovery.py](tests/gateway/test_session_recovery.py)
- [tests/gateway/test_shutdown_flush.py](tests/gateway/test_shutdown_flush.py)
- [tests/gateway/test_shutdown_flush_recovery.py](tests/gateway/test_shutdown_flush_recovery.py)
- [tests/gateway/test_shutdown_spool_limits.py](tests/gateway/test_shutdown_spool_limits.py)
- [tests/gateway/test_vision_memory_leak.py](tests/gateway/test_vision_memory_leak.py)
- [tests/hermes_cli/test_commands.py](tests/hermes_cli/test_commands.py)
- [tests/hermes_cli/test_commands_bundle_catalog_safety.py](tests/hermes_cli/test_commands_bundle_catalog_safety.py)
- [tests/hermes_cli/test_context_switch_guard.py](tests/hermes_cli/test_context_switch_guard.py)
- [tests/hermes_cli/test_custom_provider_identity.py](tests/hermes_cli/test_custom_provider_identity.py)
- [tests/hermes_cli/test_gateway_agent_compress.py](tests/hermes_cli/test_gateway_agent_compress.py)
- [tests/hermes_cli/test_kanban_comment_queries.py](tests/hermes_cli/test_kanban_comment_queries.py)
- [tests/hermes_cli/test_model_picker_expensive_confirm.py](tests/hermes_cli/test_model_picker_expensive_confirm.py)
- [tests/hermes_cli/test_web_multi_profile_scope.py](tests/hermes_cli/test_web_multi_profile_scope.py)
- [tests/hermes_state/test_reset_row_delegate_marker.py](tests/hermes_state/test_reset_row_delegate_marker.py)
- [tests/hermes_state/test_runtime_worker_metadata.py](tests/hermes_state/test_runtime_worker_metadata.py)
- [tests/tools/test_kanban_comment_injection.py](tests/tools/test_kanban_comment_injection.py)
- [tests/tools/test_kanban_persisted_identity.py](tests/tools/test_kanban_persisted_identity.py)
- [tests/tui_gateway/_turn_marker_backend.py](tests/tui_gateway/_turn_marker_backend.py)
- [tests/tui_gateway/test_auto_continue.py](tests/tui_gateway/test_auto_continue.py)
- [tests/tui_gateway/test_busy_compression_demotion.py](tests/tui_gateway/test_busy_compression_demotion.py)
- [tests/tui_gateway/test_compress_lock_skip.py](tests/tui_gateway/test_compress_lock_skip.py)
- [tests/tui_gateway/test_compression_config_hot_reload.py](tests/tui_gateway/test_compression_config_hot_reload.py)
- [tests/tui_gateway/test_deferred_model_switch_confirm.py](tests/tui_gateway/test_deferred_model_switch_confirm.py)
- [tests/tui_gateway/test_file_attachment_allocation.py](tests/tui_gateway/test_file_attachment_allocation.py)
- [tests/tui_gateway/test_heartbeat_tui_tick.py](tests/tui_gateway/test_heartbeat_tui_tick.py)
- [tests/tui_gateway/test_history_inline_images.py](tests/tui_gateway/test_history_inline_images.py)
- [tests/tui_gateway/test_launch_db_home_override_race.py](tests/tui_gateway/test_launch_db_home_override_race.py)
- [tests/tui_gateway/test_live_config_context_pin_mirror.py](tests/tui_gateway/test_live_config_context_pin_mirror.py)
- [tests/tui_gateway/test_manual_compress_history_fence.py](tests/tui_gateway/test_manual_compress_history_fence.py)
- [tests/tui_gateway/test_multi_profile_hosting_fail_closed.py](tests/tui_gateway/test_multi_profile_hosting_fail_closed.py)
- [tests/tui_gateway/test_out_of_band_history_adoption.py](tests/tui_gateway/test_out_of_band_history_adoption.py)
- [tests/tui_gateway/test_profile_terminal_scope_entrypoints.py](tests/tui_gateway/test_profile_terminal_scope_entrypoints.py)
- [tests/tui_gateway/test_projects_rpc.py](tests/tui_gateway/test_projects_rpc.py)
- [tests/tui_gateway/test_protocol.py](tests/tui_gateway/test_protocol.py)
- [tests/tui_gateway/test_queued_prompt_persistence.py](tests/tui_gateway/test_queued_prompt_persistence.py)
- [tests/tui_gateway/test_remote_backend_launch_cwd.py](tests/tui_gateway/test_remote_backend_launch_cwd.py)
- [tests/tui_gateway/test_restored_delegation_transport.py](tests/tui_gateway/test_restored_delegation_transport.py)
- [tests/tui_gateway/test_resume_child_run_profile_scope.py](tests/tui_gateway/test_resume_child_run_profile_scope.py)
- [tests/tui_gateway/test_resume_live_profile_scope.py](tests/tui_gateway/test_resume_live_profile_scope.py)
- [tests/tui_gateway/test_serve_exit_flush.py](tests/tui_gateway/test_serve_exit_flush.py)
- [tests/tui_gateway/test_server_requests.py](tests/tui_gateway/test_server_requests.py)
- [tests/tui_gateway/test_session_db_ownership_teardown.py](tests/tui_gateway/test_session_db_ownership_teardown.py)
- [tests/tui_gateway/test_session_resume_db_ownership.py](tests/tui_gateway/test_session_resume_db_ownership.py)
- [tests/tui_gateway/test_submit_time_user_row.py](tests/tui_gateway/test_submit_time_user_row.py)
- [tests/tui_gateway/test_tui_gateway_queue_on_busy.py](tests/tui_gateway/test_tui_gateway_queue_on_busy.py)
- [tests/tui_gateway/test_tui_gateway_server.py](tests/tui_gateway/test_tui_gateway_server.py)
- [tests/tui_gateway/test_tui_gateway_server_attach_errors.py](tests/tui_gateway/test_tui_gateway_server_attach_errors.py)
- [tests/tui_gateway/test_unowned_notification_retention.py](tests/tui_gateway/test_unowned_notification_retention.py)
- [tests/tui_gateway/test_ws_orphan_races.py](tests/tui_gateway/test_ws_orphan_races.py)
- [tui_gateway/methods_complete.py](tui_gateway/methods_complete.py)
- [tui_gateway/methods_complete_helpers.py](tui_gateway/methods_complete_helpers.py)
- [tui_gateway/methods_prompt.py](tui_gateway/methods_prompt.py)
- [tui_gateway/methods_session.py](tui_gateway/methods_session.py)
- [tui_gateway/methods_slash.py](tui_gateway/methods_slash.py)
- [tui_gateway/notification_park.py](tui_gateway/notification_park.py)
- [tui_gateway/prompt_attachments.py](tui_gateway/prompt_attachments.py)
- [tui_gateway/prompt_turn.py](tui_gateway/prompt_turn.py)
- [tui_gateway/render.py](tui_gateway/render.py)
- [tui_gateway/server.py](tui_gateway/server.py)
- [tui_gateway/server_requests.py](tui_gateway/server_requests.py)
- [tui_gateway/session_auto_continue.py](tui_gateway/session_auto_continue.py)
- [tui_gateway/session_compression.py](tui_gateway/session_compression.py)
- [tui_gateway/session_lifecycle.py](tui_gateway/session_lifecycle.py)
- [tui_gateway/session_notifications.py](tui_gateway/session_notifications.py)
- [tui_gateway/session_reaper.py](tui_gateway/session_reaper.py)
- [tui_gateway/session_workdir.py](tui_gateway/session_workdir.py)
- [tui_gateway/slash_fuzzy.py](tui_gateway/slash_fuzzy.py)
- [tui_gateway/synthetic_turn.py](tui_gateway/synthetic_turn.py)
- [tui_gateway/turn_marker.py](tui_gateway/turn_marker.py)
- [ui-tui/src/__tests__/details.test.ts](ui-tui/src/__tests__/details.test.ts)
- [ui-tui/src/domain/details.ts](ui-tui/src/domain/details.ts)
- [website/docs/developer-guide/gateway-session-lifecycle.md](website/docs/developer-guide/gateway-session-lifecycle.md)
- [website/docs/developer-guide/memory-provider-plugin.md](website/docs/developer-guide/memory-provider-plugin.md)
- [website/docs/getting-started/quickstart.md](website/docs/getting-started/quickstart.md)
- [website/docs/integrations/providers.md](website/docs/integrations/providers.md)
- [website/docs/reference/cli-commands.md](website/docs/reference/cli-commands.md)
- [website/docs/reference/environment-variables.md](website/docs/reference/environment-variables.md)
- [website/docs/reference/slash-commands.md](website/docs/reference/slash-commands.md)
- [website/docs/user-guide/cli.md](website/docs/user-guide/cli.md)
- [website/docs/user-guide/configuration.md](website/docs/user-guide/configuration.md)
- [website/docs/user-guide/desktop.md](website/docs/user-guide/desktop.md)
- [website/docs/user-guide/features/fallback-providers.md](website/docs/user-guide/features/fallback-providers.md)
- [website/docs/user-guide/messaging/index.md](website/docs/user-guide/messaging/index.md)
- [website/docs/user-guide/tui.md](website/docs/user-guide/tui.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/environment-variables.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/environment-variables.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/configuration.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/configuration.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/fallback-providers.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/fallback-providers.md)

</details>



This page defines codebase-specific terminology, architectural concepts, and domain jargon used throughout the Hermes Agent project. It serves as a technical reference for onboarding engineers to map natural language concepts to specific code entities and understand their detailed implementation, data flow, and code pointers.

---

## Core Architectural Terms

### 1. AIAgent
The core orchestration class managing conversation loops, tool executions, and agent state. It acts as the central reasoning engine of Hermes Agent.

- **Implementation:** The `AIAgent` class is defined in [run_agent.py:1-161](). It composes multiple mixins such as `ClientLifecycleMixin`, `InterruptControlMixin`, and `SessionPersistenceMixin` to cover aspects like lifecycle, error handling, session storage, and concurrency control.
- **Responsibilities:** Manages iterative conversation turns which include LLM model calls, tool invocations, session persistence, context construction, iteration budgeting, message sanitization, and error classification.
- **Conversation Loop:** The iterative turn execution logic is encapsulated in the `run_conversation()` method that drives a turn from user input to tool calls and finalizing output, including retry and interruption support [agent/conversation_loop.py:1-139]().
- **Agent Cache Management:** In the gateway context, a bounded LRU cache holds up to 128 active `AIAgent` instances keyed by session to optimize resource usage, evicting idle agents after 1 hour [gateway/run.py:51-53]().

Sources: [run_agent.py:1-161](), [agent/conversation_loop.py:1-139](), [gateway/run.py:51-53]()

### 2. Toolset
A configurable grouping of tools that the agent can execute. Toolsets enable modular and extensible capabilities, allowing mode-specific or platform-specific tool activation.

- **Implementation:** Managed dynamically in `run_agent.py`, toolsets are resolved via `get_toolset_for_tool()` which returns the toolset containing a requested tool by name [run_agent.py:103]().
- **Configuration:** Composed from configuration profiles and skills; agents acquire their available commands and capabilities via active toolsets. The default toolset is `hermes-cli` [hermes_cli/config_defaults.py:30]().

Sources: [run_agent.py:103](), [hermes_cli/config_defaults.py:30]()

### 3. Iteration Budget
A concurrency-safe counter limiting the maximum number of reasoning or tool call iterations per conversation turn to prevent runaway loops.

- **Implementation:** The `IterationBudget` class imported in `run_agent.py` [run_agent.py:91]() manages counting and enforcing iteration limits.
- **Functionality:** Supports sharing or partitioning budget across subagents and delegation tools to control overall reasoning steps. The `_review_input_budget_exhausted` function in [agent/conversation_loop.py:114-124]() checks if a detached review fork has replayed its aggregate input budget.

Sources: [run_agent.py:91](), [agent/conversation_loop.py:114-124]()

### 4. Gateway
The messaging platform adapter system enabling Hermes to interact with multiple chat platforms (Telegram, Discord, Slack, WhatsApp, Matrix, and more).

- **Implementation:** The orchestration is done by the `GatewayRunner` class seen in [gateway/run.py:1-129](), responsible for starting platform adapters, managing their lifecycle, message routing, session expiry, multiplexing multiple profiles, and integrating cron jobs.
- **Platform Adapters:** Each chat service connects through specialized adapter classes implementing `BasePlatformAdapter`, providing streaming message delivery and message formatting.
- **Session Store:** The gateway stores chat session state and message history in a dedicated SQLite-backed session database integrated with `SessionDB` in [hermes_state.py:1-151]().

Sources: [gateway/run.py:1-129](), [hermes_state.py:1-151]()

### 5. Auxiliary Client
A secondary LLM client subsystem dedicated to auxiliary tasks outside the main conversation loop, such as image analysis, web extraction, and compression.

- **Implementation:** The `agent.auxiliary_client` module [agent/auxiliary_client.py:1-170]() provides the shared client router. It includes provider resolution chains and fallback strategies for tasks like compression, search, and vision.
- **Routing Logic:** Includes provider/model overrides for specific auxiliary tasks, with HTTP error handling triggering fallback resolution. The `_resolve_aux_verify` function in [agent/auxiliary_client.py:152-163]() determines the SSL verification settings for an auxiliary client's base URL.

Sources: [agent/auxiliary_client.py:1-170]()

---

## Technical Mapping: From Concept to Code

These diagrams bridge user-visible system concepts to codebase entities, aiding navigation and mental model alignment.

### System Entities and Code Classes

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent"]
        B["Sandbox Environment"]
        C["Chat Gateway"]
        D["Skills System"]
        E["Session Storage"]
        F["Configuration"]
    end

    subgraph "CodeEntitySpace"
        A --> |"Implemented by"| AIAgent["AIAgent (`run_agent.py`)"]
        B --> |"Managed by"| TerminalTool["terminal_tool (`tools/terminal_tool.py`)"]
        C --> |"Orchestrated by"| GatewayRunner["GatewayRunner (`gateway/run.py`)"]
        D --> |"Managed by"| SkillManage["skill_manage Tool (`hermes_cli/cli_commands_mixin.py`)"]
        E --> |"Handled by"| SessionDB["SessionDB (`hermes_state.py`)"]
        F --> |"Managed by"| ConfigManager["config.py (`hermes_cli/config.py`)"]
    end

    AIAgent --> |"Drives Turn"| ConvLoop["run_conversation (`agent/conversation_loop.py`)"]
    ConvLoop --> |"Fetches Tools via"| GetToolset["get_toolset_for_tool (`model_tools.py`)"]
    GatewayRunner --> |"Spawns / Manages"| AIAgent
    SessionDB --> |"Uses Extension"| FTS5["FTS5 CJK Tokenizer (`hermes_state.py`)"]
    ConfigManager --> |"Loads from"| ConfigYAML["config.yaml"]
    ConfigManager --> |"Loads from"| DotEnv["`.env`"]
```

Sources: [run_agent.py:1-161](), [gateway/run.py:1-129](), [hermes_cli/cli_commands_mixin.py:30-50](), [hermes_state.py:1-151](), [agent/conversation_loop.py:1-139](), [hermes_cli/config.py:1-143]()

### Subsystem and Storage Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["Context Compression"]
        S2["Auxiliary LLM Client"]
        S3["TUI / Gateway RPC"]
        S4["Database & State Store"]
    end

    subgraph "CodeEntitySpace"
        S1 --> |"Executed by"| Compactor["ContextCompressor (`agent/context_compressor.py`)"]
        S2 --> |"Routed by"| AuxClient["auxiliary_client (`agent/auxiliary_client.py`)"]
        S3 --> |"Served by"| TUIGateway["TUIGatewayServer (`tui_gateway/server.py`)"]
        S4 --> |"Managed in"| StateStore["SessionState (`hermes_state.py`)"]
    end

    Compactor --> |"Calls LLM via"| AuxClient
    TUIGateway --> |"Persists via"| StateStore
```

Sources: [agent/context_compressor.py:1-100](), [agent/auxiliary_client.py:1-170](), [tui_gateway/server.py:1-138](), [hermes_state.py:1-151]()

---

## Domain Jargon & Abbreviations

| Term                  | Definition                                                                                                               | Code Pointer                                      |
|-----------------------|--------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------|
| **ACP**               | Agent Client Protocol — protocol for IDE/editor integration supporting session and edit synchronization communication.    | [hermes_cli/main.py:1-161]()                      |
| **Auxiliary Client**  | An LLM client subsystem for non-core tasks like vision, text compression, and web content extraction with fallback chains. | [agent/auxiliary_client.py:1-170]()               |
| **Context Compression**| Automatic summarization of chat history to fit token limits, implemented via the `ContextCompressor` pipeline.          | [gateway/run.py:33-39]()                          |
| **FTS5**              | SQLite Full-Text Search extension used for efficient, language-aware indexing of messages in sessions.                     | [hermes_state.py:54]()                            |
| **Gateway**           | Multi-platform messaging adapter orchestration engine supporting Telegram, Discord, Slack, Web, etc.                     | [gateway/run.py:1-129]()                          |
| **SOUL.md**           | The primary agent persona definition file in Markdown, injected into the system prompt to define agent identity/personality. | [hermes_cli/config.py:36]()                       |
| **Slash Command**     | Commands starting with `/` used in CLI and messaging platforms to trigger special actions in the agent or gateway.          | [gateway/run.py:74]()                             |
| **TUI**               | Terminal User Interface — a React Ink based full-screen CLI frontend offering enhanced interactive capabilities.          | [cli.py:46]()                                     |
| **WAL Mode**          | SQLite Write-Ahead Logging mode allowing concurrent read access and a single writer, used for session DB durability.        | [hermes_state.py:74]()                            |

Sources: [hermes_cli/main.py:1-161](), [agent/auxiliary_client.py:1-170](), [gateway/run.py:33-39](), [hermes_state.py:54](), [gateway/run.py:1-129](), [hermes_cli/config.py:36](), [gateway/run.py:74](), [cli.py:46](), [hermes_state.py:74]()

---

## Execution Environment Backends

Hermes Agent supports multiple backend execution environments that can be used to run commands or code from tools. These backends isolate, secure, or distribute execution as needed.

| Backend   | Description                                                         | Code Pointer                    |
|-----------|---------------------------------------------------------------------|---------------------------------|
| **local**  | Executes shell commands directly on the local machine environment.  | [run_agent.py:43-54]()          |
| **docker** | Runs commands inside Docker containers for isolation and uniformity.| [hermes_cli/config_defaults.py:13]() |
| **ssh**    | Executes commands remotely via SSH connections.                     | [hermes_cli/config.py:46]()     |

- The active backend is determined by environment variables such as `TERMINAL_ENV` and user configuration profiles. The `_launch_cwd_for_session` function in [run_agent.py:43-54]() checks the `TERMINAL_ENV` to determine if a session is local.
- The default sandbox image for container backends is `nousresearch/hermes-sandbox:desktop` [hermes_cli/config_defaults.py:13]().

Sources: [run_agent.py:43-54](), [hermes_cli/config_defaults.py:13](), [hermes_cli/config.py:46]()

---

## Configuration Hierarchy & Profiles

Hermes Agent resolves configuration settings via the following precedence order, ensuring predictable override semantics:

1. **CLI Arguments:** Immediate invocation-time overrides passed as flags.
2. **Config File (`config.yaml`):** Main user-editable file stored in `~/.hermes/config.yaml` [website/docs/user-guide/configuration.md:53-64](). The `hermes_cli.config` module [hermes_cli/config.py:1-143]() handles reading, writing, and validating this file.
3. **Environment Variables (`.env`):** Sensitive secrets like API keys and tokens, loaded automatically from `~/.hermes/.env`. The `load_hermes_dotenv` function in [run_agent.py:92]() is responsible for loading these.
4. **Built-in Defaults:** Hardcoded fallback values if no explicit user or environment settings exist. These are often defined in `hermes_cli/config_defaults.py` [hermes_cli/config_defaults.py:1-5]().

Additional notes:

- OAuth credentials and provider tokens persist securely in `~/.hermes/` with file locking for concurrent access safety.
- Profiles allow multiple configurations for different work or deployment contexts, with active profile scoping configuration and environment variable resolution. The `get_active_profile_name` function (imported in [run_agent.py:77]()) helps determine the current profile.
- The `hermes config set` command automatically routes values to `config.yaml` or `.env` based on naming conventions [website/docs/user-guide/configuration.md:53-64]().

Sources: [website/docs/user-guide/configuration.md:53-64](), [run_agent.py:92-101](), [hermes_cli/config.py:1-143](), [run_agent.py:77](), [hermes_cli/config_defaults.py:1-5]()
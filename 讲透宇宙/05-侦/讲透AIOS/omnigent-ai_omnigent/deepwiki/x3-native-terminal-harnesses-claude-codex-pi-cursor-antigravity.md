<!-- source: DeepWiki mcp.deepwiki.com · repo omnigent-ai/omnigent · extra page Native Terminal Harnesses (Claude, Codex, Pi, Cursor, Antigravity) · fetched 2026-11-16 -->

# Native Terminal Harnesses (Claude, Codex, Pi, Cursor, Antigravity)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/harness-diagnostics.md](docs/harness-diagnostics.md)
- [docs/terminal-lifecycle-diagnostics.md](docs/terminal-lifecycle-diagnostics.md)
- [feature-map/README.md](feature-map/README.md)
- [feature-map/native-harnesses.md](feature-map/native-harnesses.md)
- [omnigent/harness_startup_config.py](omnigent/harness_startup_config.py)
- [omnigent/harnesses/claude_native/__init__.py](omnigent/harnesses/claude_native/__init__.py)
- [omnigent/harnesses/claude_native/bridge.py](omnigent/harnesses/claude_native/bridge.py)
- [omnigent/harnesses/claude_native/delivery_diagnostics.py](omnigent/harnesses/claude_native/delivery_diagnostics.py)
- [omnigent/harnesses/claude_native/forwarder.py](omnigent/harnesses/claude_native/forwarder.py)
- [omnigent/harnesses/claude_native/main.py](omnigent/harnesses/claude_native/main.py)
- [omnigent/harnesses/claude_native/status.py](omnigent/harnesses/claude_native/status.py)
- [omnigent/harnesses/codex_egress.py](omnigent/harnesses/codex_egress.py)
- [omnigent/harnesses/codex_native/app_server.py](omnigent/harnesses/codex_native/app_server.py)
- [omnigent/harnesses/codex_native/forwarder.py](omnigent/harnesses/codex_native/forwarder.py)
- [omnigent/harnesses/codex_native/launch_args.py](omnigent/harnesses/codex_native/launch_args.py)
- [omnigent/harnesses/codex_native/stderr_diagnostics.py](omnigent/harnesses/codex_native/stderr_diagnostics.py)
- [omnigent/harnesses/diagnostics.py](omnigent/harnesses/diagnostics.py)
- [omnigent/harnesses/pi_native/bridge.py](omnigent/harnesses/pi_native/bridge.py)
- [omnigent/harnesses/pi_native/resume.py](omnigent/harnesses/pi_native/resume.py)
- [omnigent/inner/claude_native_executor.py](omnigent/inner/claude_native_executor.py)
- [omnigent/inner/codex_harness.py](omnigent/inner/codex_harness.py)
- [omnigent/inner/codex_staging.py](omnigent/inner/codex_staging.py)
- [omnigent/inner/codex_worker.py](omnigent/inner/codex_worker.py)
- [omnigent/models/model_catalog.py](omnigent/models/model_catalog.py)
- [omnigent/native/failure_telemetry.py](omnigent/native/failure_telemetry.py)
- [omnigent/native/native_terminal.py](omnigent/native/native_terminal.py)
- [omnigent/resources/pi_native/omnigent_pi_native_extension.js](omnigent/resources/pi_native/omnigent_pi_native_extension.js)
- [omnigent/resources/pi_native/omnigent_pi_native_extension.test.js](omnigent/resources/pi_native/omnigent_pi_native_extension.test.js)
- [omnigent/resources/scripts/claude_tool_env.sh](omnigent/resources/scripts/claude_tool_env.sh)
- [omnigent/runner/launch_failure.py](omnigent/runner/launch_failure.py)
- [omnigent/runner/native/orchestration.py](omnigent/runner/native/orchestration.py)
- [omnigent/stores/conversation_store/overrides.py](omnigent/stores/conversation_store/overrides.py)
- [tests/e2e/test_acp_session_selection.py](tests/e2e/test_acp_session_selection.py)
- [tests/e2e/test_claude_native_prompt_flag_forwarding_e2e.py](tests/e2e/test_claude_native_prompt_flag_forwarding_e2e.py)
- [tests/e2e/test_codex_native_runtime_diagnostics_e2e.py](tests/e2e/test_codex_native_runtime_diagnostics_e2e.py)
- [tests/e2e/test_model_catalog_cli_upgrade_e2e.py](tests/e2e/test_model_catalog_cli_upgrade_e2e.py)
- [tests/e2e/test_pi_native_fork_parallel_tool_results_e2e.py](tests/e2e/test_pi_native_fork_parallel_tool_results_e2e.py)
- [tests/e2e/test_pi_native_resume_duplicate_tool_result_e2e.py](tests/e2e/test_pi_native_resume_duplicate_tool_result_e2e.py)
- [tests/e2e_ui/chat/test_codex_early_tui_startup_error.py](tests/e2e_ui/chat/test_codex_early_tui_startup_error.py)
- [tests/e2e_ui/messages/test_native_claude_peer_message_label.py](tests/e2e_ui/messages/test_native_claude_peer_message_label.py)
- [tests/harnesses/claude_native/forwarder/test_failure_telemetry.py](tests/harnesses/claude_native/forwarder/test_failure_telemetry.py)
- [tests/harnesses/claude_native/forwarder/test_settlement.py](tests/harnesses/claude_native/forwarder/test_settlement.py)
- [tests/harnesses/claude_native/forwarder/test_transcript_cursors.py](tests/harnesses/claude_native/forwarder/test_transcript_cursors.py)
- [tests/harnesses/claude_native/test_claude_native.py](tests/harnesses/claude_native/test_claude_native.py)
- [tests/harnesses/claude_native/test_claude_native_bridge.py](tests/harnesses/claude_native/test_claude_native_bridge.py)
- [tests/harnesses/claude_native/test_claude_native_delivery_logging.py](tests/harnesses/claude_native/test_claude_native_delivery_logging.py)
- [tests/harnesses/claude_native/test_claude_native_shell_mode_draft.py](tests/harnesses/claude_native/test_claude_native_shell_mode_draft.py)
- [tests/harnesses/claude_native/test_claude_native_slow_ready.py](tests/harnesses/claude_native/test_claude_native_slow_ready.py)
- [tests/harnesses/claude_native/test_claude_native_status.py](tests/harnesses/claude_native/test_claude_native_status.py)
- [tests/harnesses/claude_native/test_input_guard_diagnostics.py](tests/harnesses/claude_native/test_input_guard_diagnostics.py)
- [tests/harnesses/codex_native/app_server/test_launch_config.py](tests/harnesses/codex_native/app_server/test_launch_config.py)
- [tests/harnesses/codex_native/app_server/test_session_profiles.py](tests/harnesses/codex_native/app_server/test_session_profiles.py)
- [tests/harnesses/codex_native/app_server/test_startup.py](tests/harnesses/codex_native/app_server/test_startup.py)
- [tests/harnesses/codex_native/forwarder/test_turn_errors.py](tests/harnesses/codex_native/forwarder/test_turn_errors.py)
- [tests/harnesses/codex_native/session/test_launch_config.py](tests/harnesses/codex_native/session/test_launch_config.py)
- [tests/harnesses/codex_native/test_codex_native_app_server_stderr.py](tests/harnesses/codex_native/test_codex_native_app_server_stderr.py)
- [tests/harnesses/codex_native/test_codex_native_launch_args.py](tests/harnesses/codex_native/test_codex_native_launch_args.py)
- [tests/harnesses/pi_native/test_pi_native_bridge.py](tests/harnesses/pi_native/test_pi_native_bridge.py)
- [tests/harnesses/pi_native/test_pi_native_extension.py](tests/harnesses/pi_native/test_pi_native_extension.py)
- [tests/harnesses/pi_native/test_pi_native_resume.py](tests/harnesses/pi_native/test_pi_native_resume.py)
- [tests/inner/test_claude_native_executor.py](tests/inner/test_claude_native_executor.py)
- [tests/inner/test_codex_harness.py](tests/inner/test_codex_harness.py)
- [tests/inner/test_codex_worker_containment.py](tests/inner/test_codex_worker_containment.py)
- [tests/native/test_failure_telemetry.py](tests/native/test_failure_telemetry.py)
- [tests/runner/test_acp_session_selection.py](tests/runner/test_acp_session_selection.py)
- [tests/runner/test_app_claude_native_launch_args.py](tests/runner/test_app_claude_native_launch_args.py)
- [tests/runner/test_app_sessions_native_terminal_routing.py](tests/runner/test_app_sessions_native_terminal_routing.py)
- [tests/runner/test_app_sessions_native_terminals_autocreate.py](tests/runner/test_app_sessions_native_terminals_autocreate.py)
- [tests/runner/test_app_sessions_native_terminals_runtime.py](tests/runner/test_app_sessions_native_terminals_runtime.py)
- [tests/runner/test_app_sessions_native_wake_forwarders.py](tests/runner/test_app_sessions_native_wake_forwarders.py)
- [tests/runner/test_app_sessions_native_workflow_init.py](tests/runner/test_app_sessions_native_workflow_init.py)
- [tests/runner/test_codex_startup_telemetry.py](tests/runner/test_codex_startup_telemetry.py)
- [tests/runner/test_launch_failure.py](tests/runner/test_launch_failure.py)
- [tests/runner/test_native_launch_os_diagnostics.py](tests/runner/test_native_launch_os_diagnostics.py)
- [tests/runner/test_native_terminal_start_error_payload.py](tests/runner/test_native_terminal_start_error_payload.py)
- [tests/runner/test_terminal_startup_exit.py](tests/runner/test_terminal_startup_exit.py)
- [tests/runtime/test_inference_routing.py](tests/runtime/test_inference_routing.py)
- [tests/server/routes/test_sessions_snapshot.py](tests/server/routes/test_sessions_snapshot.py)
- [tests/test_codex_egress.py](tests/test_codex_egress.py)
- [tests/test_harness_diagnostics.py](tests/test_harness_diagnostics.py)
- [tests/test_harness_startup_config.py](tests/test_harness_startup_config.py)
- [tests/test_model_catalog.py](tests/test_model_catalog.py)
- [tests/test_native_initial_prompt.py](tests/test_native_initial_prompt.py)
- [tests/test_native_terminal.py](tests/test_native_terminal.py)
- [web/src/components/blocks/StatusBlocks.test.tsx](web/src/components/blocks/StatusBlocks.test.tsx)
- [web/src/components/blocks/StatusBlocks.tsx](web/src/components/blocks/StatusBlocks.tsx)

</details>



## Purpose and Scope

The native terminal harness subsystem in Omnigent facilitates integration of interactive terminal multiplexer (tmux) sessions and TUI-based coding agents—including Claude Code, Codex, Pi, Cursor, and Antigravity—with Omnigent's runtime and server infrastructure. Unlike purely API-based integrations, these harnesses operate native interactive binaries within persistent tmux panes, linking their input and output through filesystem rendezvous (bridge) directories, MCP stdio relays, JSONL transcript forwarders, app-server clients, and native policy hooks. This approach enables native policy enforcement, tool invocation, and session orchestration leveraging the existing terminal UX while maintaining a rich observability envelope.

Sources: [omnigent/harnesses/claude_native/bridge.py:1-30](), [omnigent/runner/native/orchestration.py:1-80]()

---

## 1. Rendezvous & Bridge Directories Architecture

Each native harness session configures a dedicated **bridge directory** on the local filesystem, scoped per user via `stable_user_id()` and housed under a sandboxed temp directory hierarchy [omnigent/harnesses/claude_native/bridge.py:139-141](). This directory acts as a communication hub between the Omnigent services and the native terminal process:

- **`bridge.json`**: Main session connection and state metadata.
- **`tmux.json`**: Contains tmux socket and target pane information for input injection.
- **`tool_relay.json` / `tool_relay.env`**: Exposes the local tool relay HTTP endpoint and token for managing native MCP tool calls and hooks.

### Key Components and Flow

1. The Omnigent runner launches or attaches to a tmux pane with the native harness TUI process attached (e.g., `claude` CLI).
2. The runner publishes tmux target connection info into the bridge directory (`tmux.json`) [omnigent/runner/native/orchestration.py:133-184]().
3. Web UI or API turns dispatch messages by driving `tmux send-keys` injections into the harness terminal pane [omnigent/harnesses/claude_native/bridge.py:16-20]().
4. The native harness MCP stdio relay, running as a child process of the harness binary, exposes Omnigent tools to the interactive session [omnigent/harnesses/claude_native/bridge.py:16-20]().
5. Background forwarding processes tail transcripts and mirror state updates to Omnigent server stores.

```mermaid
%% Diagram: Natural Language to Terminal Input Injection Bridge
graph TD
    subgraph NaturalLanguageSpace
        User["User Chat UI"]
        Runner["Omnigent Runner Web App"]
        User -->|Send Message| Runner
    end
    subgraph CodeEntitySpace
        Runner["omnigent.runner.native.orchestration"] -->|_publish_tmux_target_for_bridge()| ResourceRegistry["SessionResourceRegistry"]
        ResourceRegistry -->|Write tmux.json| TmuxJson["tmux.json (socket + pane)"]
        TmuxJson -->|Read| ClaudeBridge["omnigent.harnesses.claude_native.bridge"]
        ClaudeBridge -->|inject_user_message()| TmuxPane["Native Terminal Pane"]
    end
```

*Figure 1: Omnigent bridging user natural language inputs by injecting keystrokes into tmux pane attached to the native harness.*

Sources: [omnigent/harnesses/claude_native/bridge.py:16-20,139-141](), [omnigent/runner/native/orchestration.py:133-184]()

---

## 2. Transcript Forwarding & State Mirroring

The native harnesses maintain transcript forwarder processes that continuously monitor and parse the live session transcript outputs and state indicators. These forwarders:

- For Claude, tail augmented JSONL transcript files updated by the native harness's live copy [omnigent/harnesses/claude_native/forwarder.py:40-46]().
- For Codex, connect to the native harness app-server endpoint via `CodexAppServerClient` and relay events [omnigent/harnesses/codex_native/forwarder.py:31-35]().
- Incrementally post updates (transcript lines, tool calls, and reasoning data) to the central Omnigent store via HTTP APIs [omnigent/harnesses/claude_native/forwarder.py:58-62]().

This strategy separates message injection from output consumption, preventing race conditions or duplicate transcript emission on the client side.

```mermaid
%% Diagram: Forwarding Transcript State from Native App-Server or Files to Backend
graph TD
    subgraph NaturalLanguageSpace
        TranscriptEvents["Agent Transcript Stream (JSONL or App Server)"]
        TranscriptEvents -->|Emit| Forwarder["Transcript Forwarder Process"]
    end
    subgraph CodeEntitySpace
        Forwarder["omnigent.harnesses.claude_native.forwarder.ClaudeTranscriptForwarder"] -->|read_transcript_items_from_offset()| ClaudeTranscriptFile["claude.jsonl"]
        Forwarder["omnigent.harnesses.codex_native.forwarder.CodexForwarder"] -->|subscribe_to_notifications()| CodexAppServerClient["CodexAppServerClient"]
        CodexAppServerClient -->|post_session_events()| ServerEndpoint["Omnigent Server API"]
        ServerEndpoint -->|Persist| Database["Omnigent Session Store"]
    end
```

*Figure 2: Transcript forwarder marries native transcript streams with backend persistence.*

Sources: [omnigent/harnesses/claude_native/forwarder.py:1-62](), [omnigent/harnesses/codex_native/forwarder.py:1-64]()

---

## 3. Native Policy Hooks & Elicitation Parking

Omnigent enforces policies natively by intercepting lifecycle events (e.g., `PreToolUse`, `SessionStart`) through filesystem hooks and HTTP relay calls embedded in the native harness context [omnigent/harnesses/codex_native/app_server.py:155-162]().

The policy evaluation HTTP call scheme conforms to:

```
POST /v1/sessions/{sessionId}/policies/evaluate
{
  "hook": "TOOL_CALL",
  "context": {...},
  ...
}
```

If the server responds with a policy verdict of `ASK` (request for human approval), the native hook logic **parks** the execution. A parked request holds the HTTP connection open, publishing an approval card in the web UI and deferring the final allow/deny verdict until a human operator resolves it. This disallows proceeding until explicit authorization is received.

The native Pi harness implements a resilient HTTP polling and re-attachment strategy in its long-poll loop to handle connection timeouts and retries robustly [omnigent/resources/pi_native/omnigent_pi_native_extension.js:1-137]().

```python
# Example policy evaluation function in omnigent/native/native_policy_hook.py:
def evaluate_native_policy(bridge_dir: Path, payload: dict[str, Any]) -> dict[str, Any]:
    """
    Executes an HTTP POST to the Omnigent server session policy endpoint,
    handling retries and ASK parking to enforce governance.
    """
    # ... implementation details ...
```

Sources: [omnigent/resources/pi_native/omnigent_pi_native_extension.js:1-137](), [omnigent/harnesses/codex_native/app_server.py:155-162]()

---

## 4. Harness Implementations Overview

Omnigent supports multiple harnesses under a unified model of native terminal bridging. Each uses different IPC and state mechanisms suited to the agent's native runtime:

| Harness Name | Core IPC / Protocol | Key Modules | Notes |
|---|---|---|---|
| **Claude Code** | Filesystem rendezvous, MCP stdio server, tmux `send-keys` | `omnigent.harnesses.claude_native.bridge`<br>`omnigent.inner.claude_native_executor`<br>`omnigent.harnesses.claude_native.forwarder` | Uses tmux injection and JSONL transcript forwarder. |
| **Codex** | Unix socket JSON-RPC app-server, config syncing | `omnigent.harnesses.codex_native.bridge`<br>`omnigent.inner.codex_harness`<br>`omnigent.harnesses.codex_native.forwarder`<br>`omnigent.harnesses.codex_native.app_server` | Connects to app-server, streams events, uses JSON-RPC protocol. |
| **Pi** | Node.js extension with HTTP long-poll policy hook | `omnigent.resources.pi_native.omnigent_pi_native_extension.js` | Implements resilient HTTP policy evaluation with re-attachment semantics. |
| **Cursor** | Bridge directories and socket targets for native TUI | `omnigent.harnesses.cursor_native.bridge` | Supports workspace bridging and event forwarding. |
| **Antigravity** | State-file monitoring and step-level synchronization | `omnigent.harnesses.antigravity_native.bridge` | Uses native state files and synchronizes step execution. |

### Code Entity Mapping Diagram:

```mermaid
stateDiagram-v2
    [*] --> ClaudeNative: "omnigent.harnesses.claude_native"
    [*] --> CodexNative: "omnigent.harnesses.codex_native"
    [*] --> PiNative: "omnigent.resources.pi_native"
    [*] --> CursorNative: "omnigent.harnesses.cursor_native"
    [*] --> AntigravityNative: "omnigent.harnesses.antigravity_native"

    ClaudeNative --> ClaudeBridge: "bridge.py"
    ClaudeNative --> ClaudeExecutor: "inner.claude_native_executor.py"
    ClaudeNative --> ClaudeForwarder: "forwarder.py"

    CodexNative --> CodexBridge: "bridge.py"
    CodexNative --> CodexExecutor: "inner.codex_harness.py"
    CodexNative --> CodexForwarder: "forwarder.py"
    CodexNative --> CodexAppServer: "app_server.py"

    PiNative --> PiExtensionJS: "omnigent_pi_native_extension.js"
    PiNative --> PiExecutor: "inner.pi_native_executor.py"

    CursorNative --> CursorBridge: "bridge.py"

    AntigravityNative --> AntigravityBridge: "bridge.py"
```

*Figure 3: Native terminal harnesses mapped to their key bridge, executor, and forwarder code modules.*

Sources: [omnigent/harnesses/claude_native/bridge.py:1-178](), [omnigent/harnesses/claude_native/forwarder.py:1-168](), [omnigent/harnesses/codex_native/app_server.py:1-175](), [omnigent/harnesses/codex_native/forwarder.py:1-157](), [omnigent/resources/pi_native/omnigent_pi_native_extension.js:1-155](), [tests/runner/test_app_sessions_native_terminals_runtime.py:66-119](), [tests/runner/test_app_sessions_native_terminals_runtime.py:25-32]()

---

## Summary

The native terminal harness layer in Omnigent orchestrates multiple agents that run as native interactive CLI or TUI programs inside tmux or equivalent terminal multiplexers. Through carefully designed bridge directories, tmux injection locks, MCP stdio relays, transcript file tailing, native app-server clients, and real-time forwarding, the system achieves a tight coupling between Omnigent’s web UI and the native agent processes.

Governance policies are enforced inline through native policy hooks that issue session-level HTTP evaluations and manage deferred prompts with parking semantics. The modular harness implementations for Claude, Codex, Pi, Cursor, and Antigravity balance the need for responsive native user interactions with robust server-side migration and observability.

This design empowers a seamless hybrid of native and web UI usage, maximizing productivity while preserving strict security and policy governance.

---

## References

- `omnigent/harnesses/claude_native/bridge.py` [1-178]()
- `omnigent/harnesses/claude_native/forwarder.py` [1-168]()
- `omnigent/harnesses/claude_native/main.py` [1-203]()
- `omnigent/harnesses/codex_native/app_server.py` [1-175]()
- `omnigent/harnesses/codex_native/forwarder.py` [1-157]()
- `omnigent/resources/pi_native/omnigent_pi_native_extension.js` [1-155]()
- `omnigent/runner/native/orchestration.py` [1-187]()
- `tests/runner/test_app_sessions_native_terminals_runtime.py` [66-119]()
- `tests/runner/test_app_sessions_native_terminals_runtime.py` [25-32]()

---


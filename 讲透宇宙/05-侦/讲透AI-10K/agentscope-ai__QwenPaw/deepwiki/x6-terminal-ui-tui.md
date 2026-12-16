<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · extra page Terminal UI (TUI) · fetched 2026-11-19 -->

# Terminal UI (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/agents/acp/meta.py](src/qwenpaw/agents/acp/meta.py)
- [src/qwenpaw/agents/acp/runtime_provider.py](src/qwenpaw/agents/acp/runtime_provider.py)
- [src/qwenpaw/agents/acp/server.py](src/qwenpaw/agents/acp/server.py)
- [src/qwenpaw/app/channels/renderer.py](src/qwenpaw/app/channels/renderer.py)
- [src/qwenpaw/cli/acp_cmd.py](src/qwenpaw/cli/acp_cmd.py)
- [src/qwenpaw/cli/main.py](src/qwenpaw/cli/main.py)
- [src/qwenpaw/cli/tui/app.py](src/qwenpaw/cli/tui/app.py)
- [src/qwenpaw/cli/tui/events.py](src/qwenpaw/cli/tui/events.py)
- [src/qwenpaw/cli/tui/launch.py](src/qwenpaw/cli/tui/launch.py)
- [src/qwenpaw/cli/tui/transport/acp.py](src/qwenpaw/cli/tui/transport/acp.py)
- [src/qwenpaw/cli/tui/widgets/messages.py](src/qwenpaw/cli/tui/widgets/messages.py)
- [src/qwenpaw/cli/tui/widgets/permission_overlay.py](src/qwenpaw/cli/tui/widgets/permission_overlay.py)
- [src/qwenpaw/hooks/session/session_hook.py](src/qwenpaw/hooks/session/session_hook.py)
- [src/qwenpaw/runtime/builtin_commands.py](src/qwenpaw/runtime/builtin_commands.py)
- [src/qwenpaw/utils/markdown_cjk.py](src/qwenpaw/utils/markdown_cjk.py)
- [tests/integration/_acp_fault_driver.py](tests/integration/_acp_fault_driver.py)
- [tests/integration/test_acp_fix_scope.py](tests/integration/test_acp_fix_scope.py)
- [tests/integration/test_acp_long_tool_liveness.py](tests/integration/test_acp_long_tool_liveness.py)
- [tests/unit/agents/acp/test_acp_exit_semantics.py](tests/unit/agents/acp/test_acp_exit_semantics.py)
- [tests/unit/agents/hooks/test_session_hook.py](tests/unit/agents/hooks/test_session_hook.py)
- [tests/unit/agents/test_acp_available_commands.py](tests/unit/agents/test_acp_available_commands.py)
- [tests/unit/agents/test_acp_runtime_provider.py](tests/unit/agents/test_acp_runtime_provider.py)
- [tests/unit/app/channels/__init__.py](tests/unit/app/channels/__init__.py)
- [tests/unit/app/channels/test_access_control.py](tests/unit/app/channels/test_access_control.py)
- [tests/unit/app/channels/test_command_registry.py](tests/unit/app/channels/test_command_registry.py)
- [tests/unit/app/channels/test_renderer.py](tests/unit/app/channels/test_renderer.py)
- [tests/unit/app/channels/test_schema.py](tests/unit/app/channels/test_schema.py)
- [tests/unit/app/channels/test_unified_queue_manager.py](tests/unit/app/channels/test_unified_queue_manager.py)
- [tests/unit/cli/test_cli_version.py](tests/unit/cli/test_cli_version.py)
- [tests/unit/cli/tui/_fake_acp_agent.py](tests/unit/cli/tui/_fake_acp_agent.py)
- [tests/unit/cli/tui/test_acp_transport.py](tests/unit/cli/tui/test_acp_transport.py)
- [tests/unit/cli/tui/test_app.py](tests/unit/cli/tui/test_app.py)
- [tests/unit/cli/tui/test_launch.py](tests/unit/cli/tui/test_launch.py)
- [tests/unit/modes/test_advisor_middleware.py](tests/unit/modes/test_advisor_middleware.py)
- [tests/unit/utils/test_markdown_cjk.py](tests/unit/utils/test_markdown_cjk.py)

</details>



The Terminal User Interface (TUI) provides a full-screen, interactive chat client for QwenPaw, delivering a rich user experience directly within the terminal. It tightly integrates with the backend via the Agent Control Protocol (ACP), enabling feature parity with the web console—including streaming chat, tool invocation, permission handling, session management, and specialized Markdown/CJK rendering.

This page fully documents:
- Launch flow for the TUI CLI command `[src/qwenpaw/cli/tui/launch.py:1-233]()`
- The ACP stdio transport managing subprocess communication `[src/qwenpaw/cli/tui/transport/acp.py:1-728]()`
- Event normalization converting ACP envelopes to typed UI events `[src/qwenpaw/cli/tui/events.py:1-227]()`
- Markdown & CJK rendering pipelines for proper formatting `[src/qwenpaw/utils/markdown_cjk.py:1-121]()`, `[src/qwenpaw/app/channels/renderer.py:1-216]()`
- The permission overlay widget for inline user approval on tool requests `[src/qwenpaw/cli/tui/widgets/permission_overlay.py]()`
- Parity maintenance via the ACP server agent providing session consistency with the web console `[src/qwenpaw/agents/acp/server.py:1-1921]()`

---

## Launch Flow

### Overview

The QwenPaw TUI is launched using the `qwenpaw` CLI with commands like:

```bash
qwenpaw
qwenpaw tui
qwenpaw tui --agent my-agent
qwenpaw tui --resume sess-123
qwenpaw tui /path/to/project
```

The primary CLI entrypoint for TUI is the `tui_cmd` command registered in the Click CLI lazy group hierarchy `[src/qwenpaw/cli/main.py:131-183]()`, which internally invokes `run_tui()` defined in `src/qwenpaw/cli/tui/launch.py` `[src/qwenpaw/cli/tui/launch.py:1-233]()`.

### Steps in `run_tui()`

1. **Apply Textual Compatibility**: Calls `apply_textual_compat()` to patch runtime quirks and enable smooth terminal rendering `[tests/unit/cli/tui/test_launch.py:200-230]()`.
2. **Build Transport**: Constructs an `AcpTransport` instance via `_build_transport()` responsible for spawning the `qwenpaw acp` subprocess, passing resolved working directories, and handling session resumption `[tests/unit/cli/tui/test_launch.py:30-78]()`.
3. **Run Textual Application**: Instantiates `PawApp` (`src/qwenpaw/cli/tui/app.py`), passing the transport, and launches the asynchronous UI event loop `[tests/unit/cli/tui/test_launch.py:168-199]()`.
4. **Print Resume Hint**: Upon exit, prints a command-line snippet informing users how to resume the session `[tests/unit/cli/tui/test_launch.py:168-199]()`.

### Launch Flow Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserCmd["User runs `qwenpaw tui`"] -->|CLI invocation| TuiCmd["`tui_cmd` in src/qwenpaw/cli/main.py"]
    TuiCmd -->|calls| RunTui["`run_tui()` in src/qwenpaw/cli/tui/launch.py"]
    RunTui -->|builds transport| BuildTransport["`_build_transport()` -> `AcpTransport`"]
    BuildTransport -->|spawns subprocess| AcpProc["`qwenpaw acp` via src/qwenpaw/cli/acp_cmd.py"]
    RunTui -->|executes app| PawApp["`PawApp` in src/qwenpaw/cli/tui/app.py"]
    PawApp -->|on exit| PrintHint["Print resume command string"]
```
Sources: `[src/qwenpaw/cli/main.py:131-183]`, `[src/qwenpaw/cli/tui/launch.py:1-233]`, `[tests/unit/cli/tui/test_launch.py:30-230]`

---

## ACP Transport Layer

### Purpose

The TUI communicates with the backend `qwenpaw acp` agent process through the Agent Control Protocol (ACP) using stdio JSON-RPC. The ACP transport manages subprocess communication, session initialization, and message dispatch.

### `AcpTransport` and `_TuiClient` Implementation

Located in `src/qwenpaw/cli/tui/transport/acp.py`, `AcpTransport` encapsulates:
- **Process Management**: Spawns `qwenpaw acp` with proper command line arguments (`--agent`, `--local-diagnostics`) and routes stderr to `acp.log` to prevent pipe deadlocks `[src/qwenpaw/cli/tui/transport/acp.py:82-104]()`.
- **Subprocess Buffering**: Sets an increased stdio buffer limit of `_STDIO_BUFFER_LIMIT = 50 * 1024 * 1024` bytes (50 MB) to handle large tool outputs such as screenshots `[src/qwenpaw/cli/tui/transport/acp.py:64-68]()`.
- **`_TuiClient` Callbacks**: Implements ACP client handlers for `session_update`, `request_permission`, and related extensions, pushing normalized `TuiEvent` instances onto an internal `asyncio.Queue` `[src/qwenpaw/cli/tui/transport/acp.py:197-204]()`.

### ACP Transport Flow Diagram

```mermaid
graph TD
    UserInput["User input in TUI"] -->|`AcpTransport.send()`| TuiClient["`_TuiClient` in src/qwenpaw/cli/tui/transport/acp.py"]
    TuiClient -->|JSON-RPC stdio| ACPAgent["`QwenPawACPAgent` in src/qwenpaw/agents/acp/server.py"]
    ACPAgent -->|`stream_query` envelopes| EnvelopeTracker["`_EnvelopeTracker`"]
    EnvelopeTracker -->|Normalize updates| NormEvents["Normalized `TuiEvent` objects"]
    NormEvents -->|Asyncio queue| PawApp["`PawApp` consumer loop"]
```
Sources: `[src/qwenpaw/cli/tui/transport/acp.py:1-728]`, `[src/qwenpaw/agents/acp/server.py:1-1921]`

---

## Event Normalization

### Concept

The ACP server emits raw JSON-RPC messages and update envelopes during agent execution. The TUI normalizes these streams into strongly-typed `TuiEvent` dataclasses (`src/qwenpaw/cli/tui/events.py`).

### Key Event Classes

- `Connected`: Session established with ID, agent profile, and version data `[tests/unit/cli/tui/test_app.py:59-88]()`.
- `TextDelta`: Streamed chunks of text content for assistant replies `[tests/unit/cli/tui/test_app.py:105-106]()`.
- `ThoughtDelta`: Inner reasoning or thought blocks from the model `[tests/unit/cli/tui/test_acp_transport.py:83]()`.
- `ToolCall`: Status tracking and payloads for tool invocations `[tests/unit/cli/tui/test_app.py:108-115]()`.
- `PermissionRequest` / `PermissionExpired`: Approval prompts and timeouts `[tests/unit/cli/tui/test_app.py:92-103]()`.
- `TurnEnded`: Marks completion of an assistant turn `[tests/unit/cli/tui/test_app.py:116]()`.

`_EnvelopeTracker` in `src/qwenpaw/agents/acp/server.py` assists by disambiguating message IDs between reasoning thoughts and response texts `[src/qwenpaw/agents/acp/server.py:218-233]()`.

Sources: `[src/qwenpaw/cli/tui/events.py:1-227]`, `[src/qwenpaw/agents/acp/server.py:218-233]`, `[tests/unit/cli/tui/test_app.py:59-150]`

---

## Markdown & CJK Rendering

### Purpose

Terminal text renderers often misinterpret CJK punctuation placed immediately after markdown emphasis markers (`*`, `**`, `_`, `__`) due to strict flanking rules in standard Markdown parsers. QwenPaw handles this via specialized utilities to ensure renderable and clean documentation/chat transcripts.

### Key Components

- **CJK Emphasis Normalization**: `normalize_cjk_emphasis()` in `src/qwenpaw/utils/markdown_cjk.py` rewrites boundaries by moving trailing CJK punctuation outside the formatting delimiters `[src/qwenpaw/utils/markdown_cjk.py:98-108]()`. For example, converting `**粗体。**后文` into `**粗体**。后文` so that rich and textual markdown engines display emphasis properly `[tests/unit/utils/test_markdown_cjk.py:7-12]()`.
- **Pluggable Message Renderer**: `MessageRenderer` and `RenderStyle` in `src/qwenpaw/app/channels/renderer.py` map internal structured messages into parts compatible with terminal output styling (such as code blocks, emoji suppression options, and markdown capability flags) `[src/qwenpaw/app/channels/renderer.py:113-171]()`.

Sources: `[src/qwenpaw/utils/markdown_cjk.py:1-121]`, `[tests/unit/utils/test_markdown_cjk.py:1-121]`, `[src/qwenpaw/app/channels/renderer.py:1-216]`

---

## Permission Overlay Widget

### Purpose

To protect against unauthorized or dangerous tool executions, the TUI implements a `PermissionOverlay` widget that pauses input and prompts the user inline.

### Implementation Details

- **Event Listener**: Listens for `PermissionRequest` events emitted by the transport layer `[tests/unit/cli/tui/test_app.py:92-103]()`.
- **Parameter Inspection**: Displays tool call names, command inputs, and expiration deadlines parsed using metadata keys from `src/qwenpaw/agents/acp/meta.py` `[src/qwenpaw/cli/tui/transport/acp.py:134-154]()`.
- **Resolution**: User selections (e.g. allow once, deny) trigger `resolve_permission()`, sending an ACP response back to the background agent process `[tests/unit/cli/tui/test_app.py:142-145]()`.

Sources: `[src/qwenpaw/cli/tui/widgets/permission_overlay.py]()`, `[src/qwenpaw/cli/tui/transport/acp.py:134-186]`, `[src/qwenpaw/agents/acp/meta.py:1-10]`

---

## Parity with Web Console Sessions

### `QwenPawACPAgent` Backend

The TUI connects to `QwenPawACPAgent` (`src/qwenpaw/agents/acp/server.py`), ensuring complete parity with the web console. It shares:
- Full `Workspace` lifecycle management `[src/qwenpaw/agents/acp/server.py:7-10]()`
- MCP tool integration, memory stores, and sub-agent delegation `[src/qwenpaw/agents/acp/server.py:1-10]()`
- Dynamic slash-command discovery via `available_commands_update` notifications `[tests/unit/agents/test_acp_available_commands.py:173-195]()`

### UI Layout Components

The Textual application `PawApp` (`src/qwenpaw/cli/tui/app.py`) composes several visual elements:
- `TranscriptScroll`: Transcript view supporting lazy anchor scrolling `[src/qwenpaw/cli/tui/app.py:78-146]()`
- `PromptInput`: Interactive text area supporting recall, input history, and autocomplete
- `StatusBar`: Connection indicators, model names, and usage summary `[src/qwenpaw/cli/tui/app.py:69]()`
- `PermissionOverlay`: Intercepts flow for governance approvals `[src/qwenpaw/cli/tui/app.py:64]()`

### Parity Architecture Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
    SubConsole["Web Console User"] -->|HTTP / WebSocket| WebUI["Web Console Frontend"]
    WebUI -->|API Routes| QwenPawAgent["`QwenPawACPAgent` in src/qwenpaw/agents/acp/server.py"]

    SubTUI["Terminal User"] -->|Keystrokes| PawApp["`PawApp` in src/qwenpaw/cli/tui/app.py"]
    PawApp -->|Stdio JSON-RPC| AcpTransport["`AcpTransport` in src/qwenpaw/cli/tui/transport/acp.py"]
    AcpTransport -->|Spawns| QwenPawAgent

    subgraph SharedBackendCapabilities
        MCP["MCP Tools & Drivers"]
        Mem["Memory Management"]
        CmdReg["Slash Command Registry"]
        Perm["Permission Governance"]
    end

    QwenPawAgent --> MCP
    QwenPawAgent --> Mem
    QwenPawAgent --> CmdReg
    QwenPawAgent --> Perm
```
Sources: `[src/qwenpaw/agents/acp/server.py:1-20]`, `[src/qwenpaw/cli/tui/app.py:60-146]`, `[src/qwenpaw/cli/tui/transport/acp.py:1-60]`, `[tests/unit/agents/test_acp_available_commands.py:173-195]`

---

# References

| File/Module | Description |
| :--- | :--- |
| `src/qwenpaw/cli/tui/launch.py` | TUI launch command, workspace/agent resolution |
| `src/qwenpaw/cli/tui/transport/acp.py` | ACP protocol-based stdio subprocess transport |
| `src/qwenpaw/agents/acp/server.py` | ACP server agent implementation and envelope tracking |
| `src/qwenpaw/cli/tui/events.py` | Normalized TUI event dataclasses |
| `src/qwenpaw/utils/markdown_cjk.py` | CJK-friendly markdown emphasis normalization |
| `src/qwenpaw/app/channels/renderer.py` | Pluggable message rendering and style configuration |
| `src/qwenpaw/cli/tui/widgets/permission_overlay.py` | Permission dialog UI widget |
| `src/qwenpaw/cli/tui/app.py` | Main TUI application UI with Textual widgets |
| `tests/unit/agents/test_acp_available_commands.py` | Tests for slash-command advertising over ACP |

Sources:
`[src/qwenpaw/cli/tui/launch.py:1-233]()`,
`[src/qwenpaw/cli/tui/transport/acp.py:1-728]()`,
`[src/qwenpaw/agents/acp/server.py:1-1921]()`,
`[src/qwenpaw/cli/tui/events.py:1-227]()`,
`[src/qwenpaw/utils/markdown_cjk.py:1-121]()`,
`[src/qwenpaw/app/channels/renderer.py:1-216]()`,
`[src/qwenpaw/cli/tui/app.py:1-1460]()`,
`[tests/unit/agents/test_acp_available_commands.py:1-217]()`

---


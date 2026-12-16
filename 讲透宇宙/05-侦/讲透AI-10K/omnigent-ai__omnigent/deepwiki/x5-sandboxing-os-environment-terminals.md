<!-- source: DeepWiki mcp.deepwiki.com · repo omnigent-ai/omnigent · extra page Sandboxing, OS Environment & Terminals · fetched 2026-11-19 -->

# Sandboxing, OS Environment & Terminals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/e2e-run/claude-billing-notice/package-lock.json](.github/actions/e2e-run/claude-billing-notice/package-lock.json)
- [.github/actions/e2e-run/claude-billing-notice/package.json](.github/actions/e2e-run/claude-billing-notice/package.json)
- [dev/lint/sleep_then_assert_baseline.json](dev/lint/sleep_then_assert_baseline.json)
- [docs/terminal-probe-error-capture.md](docs/terminal-probe-error-capture.md)
- [feature-map/terminals.md](feature-map/terminals.md)
- [omnigent/entities/environment_filesystem.py](omnigent/entities/environment_filesystem.py)
- [omnigent/harnesses/claude_native/program_status.py](omnigent/harnesses/claude_native/program_status.py)
- [omnigent/harnesses/claude_native/status_file.py](omnigent/harnesses/claude_native/status_file.py)
- [omnigent/inner/os_env.py](omnigent/inner/os_env.py)
- [omnigent/inner/terminal.py](omnigent/inner/terminal.py)
- [omnigent/runner/direct_attach.py](omnigent/runner/direct_attach.py)
- [omnigent/runner/environment_filesystem.py](omnigent/runner/environment_filesystem.py)
- [omnigent/runner/resource_registry.py](omnigent/runner/resource_registry.py)
- [omnigent/runner/resource_routes.py](omnigent/runner/resource_routes.py)
- [omnigent/server/routes/terminal_attach.py](omnigent/server/routes/terminal_attach.py)
- [omnigent/terminals/control_bridge.py](omnigent/terminals/control_bridge.py)
- [omnigent/workspace_fs.py](omnigent/workspace_fs.py)
- [tests/browser_ui/chat/test_terminal_auto_resume.py](tests/browser_ui/chat/test_terminal_auto_resume.py)
- [tests/db/test_db_fixture.py](tests/db/test_db_fixture.py)
- [tests/e2e/test_claude_native_billing_notice_e2e.py](tests/e2e/test_claude_native_billing_notice_e2e.py)
- [tests/e2e/test_codex_native_tmux_scrollback_e2e.py](tests/e2e/test_codex_native_tmux_scrollback_e2e.py)
- [tests/e2e/test_harness_stream_error_surfaces_cause.py](tests/e2e/test_harness_stream_error_surfaces_cause.py)
- [tests/e2e_ui/files/test_right_panel.py](tests/e2e_ui/files/test_right_panel.py)
- [tests/e2e_ui/shells/test_antigravity_gateway_setup.py](tests/e2e_ui/shells/test_antigravity_gateway_setup.py)
- [tests/e2e_ui/shells/test_new_shell.py](tests/e2e_ui/shells/test_new_shell.py)
- [tests/harnesses/claude_native/test_claude_native_overdrawn_prompt.py](tests/harnesses/claude_native/test_claude_native_overdrawn_prompt.py)
- [tests/harnesses/claude_native/test_claude_native_program_status.py](tests/harnesses/claude_native/test_claude_native_program_status.py)
- [tests/harnesses/claude_native/test_claude_native_status_file.py](tests/harnesses/claude_native/test_claude_native_status_file.py)
- [tests/inner/test_os_env.py](tests/inner/test_os_env.py)
- [tests/inner/test_os_env_grant_reach.py](tests/inner/test_os_env_grant_reach.py)
- [tests/inner/test_os_env_runtime_imports.py](tests/inner/test_os_env_runtime_imports.py)
- [tests/inner/test_terminal.py](tests/inner/test_terminal.py)
- [tests/inner/test_terminal_probe_diagnostics.py](tests/inner/test_terminal_probe_diagnostics.py)
- [tests/runner/test_environment_filesystem.py](tests/runner/test_environment_filesystem.py)
- [tests/runner/test_resource_registry.py](tests/runner/test_resource_registry.py)
- [tests/runner/test_session_resources.py](tests/runner/test_session_resources.py)
- [tests/runner/test_stream_failure_diagnostics.py](tests/runner/test_stream_failure_diagnostics.py)
- [tests/runner/test_terminal_resource_attach_ws.py](tests/runner/test_terminal_resource_attach_ws.py)
- [tests/server/conftest.py](tests/server/conftest.py)
- [tests/server/routes/test_session_updates_ws.py](tests/server/routes/test_session_updates_ws.py)
- [tests/server/routes/test_terminal_attach.py](tests/server/routes/test_terminal_attach.py)
- [tests/server/test_db_fixture.py](tests/server/test_db_fixture.py)
- [tests/terminals/test_control_bridge.py](tests/terminals/test_control_bridge.py)
- [tests/test_workspace_fs.py](tests/test_workspace_fs.py)
- [web/src/components/blocks/TerminalSession.test.ts](web/src/components/blocks/TerminalSession.test.ts)
- [web/src/components/blocks/TerminalSession.ts](web/src/components/blocks/TerminalSession.ts)
- [web/src/components/blocks/TerminalView.test.tsx](web/src/components/blocks/TerminalView.test.tsx)
- [web/src/components/blocks/TerminalView.tsx](web/src/components/blocks/TerminalView.tsx)
- [web/src/shell/MainTerminalView.test.tsx](web/src/shell/MainTerminalView.test.tsx)
- [web/src/shell/MainTerminalView.tsx](web/src/shell/MainTerminalView.tsx)

</details>



## Purpose and Scope

This page documents Omnigent's OS environment containment, sandboxing primitives, network egress filtering, managed tmux terminal lifecycles, and the control-mode WebSocket bridge (`[omnigent/inner/terminal.py]()`, `[omnigent/inner/os_env.py]()`, `[omnigent/inner/sandbox.py]()`, `[omnigent/terminals/control_bridge.py]()`). These layers protect the host system while providing agents and interactive web terminals with high-performance filesystem access, safe subprocess execution, and real-time ANSI terminal streaming.

---

## 1. OS Environment Abstraction & Helper Subprocess

Omnigent abstracts the OS environment via the `OSEnvironment` class [`omnigent/inner/os_env.py:10-160`]() and `OSEnvSpec` [`omnigent/inner/datamodel.py:10-160`](). This abstraction runs agent file and shell commands in a managed environment configured with sanitized environment variables, optional containment, and credential proxy injection.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Agent File Read/Write"]
        B["OS Shell Command"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C["OSEnvironment [omnigent/inner/os_env.py]"]
        D["_HelperProcessClient [omnigent/inner/os_env.py]"]
        E["_run_launcher [omnigent/inner/sandbox.py]"]
        F["CredentialProxyRuntime [omnigent/inner/credential_proxy.py]"]
        G["OSEnvSpec [omnigent/inner/datamodel.py]"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    C --> F
    G --> C

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Figure 1: OS Environment Abstraction Flow**

- **`OSEnvironment`** encapsulates filesystem operations and shell execution, managing environment variables and working directory [`omnigent/inner/os_env.py:10-160`]().
- Environment variables are strictly controlled. A whitelist `_DEFAULT_ENV_PASSTHROUGH` includes safe POSIX and Windows variables but omits injection vectors like `LD_PRELOAD` or `PYTHONSTARTUP` [`omnigent/inner/os_env.py:136-165`]().
- Helpers such as `read()`, `write()`, `edit()`, and `shell()` run via helper subprocesses communicating JSON-RPC requests [`omnigent/inner/os_env.py:70-75`]().
- Credential proxy runtime configurations enable safe injection of secrets when allowed by agent specs [`omnigent/inner/os_env.py:37-42`]().
- The `OSEnvSpec` in the agent YAML defines the desired OS environment, including `env_passthrough` for specific environment variables and `credential_proxy` for credential management [`omnigent/inner/datamodel.py:43-50`]().

Sources: `[omnigent/inner/os_env.py]()`, `[omnigent/inner/datamodel.py]()`

---

## 2. Sandbox Containment: Bubblewrap & Seatbelt

Filesystem and process sandboxing are implemented using platform-native containment tools—Bubblewrap (Linux) and Seatbelt (macOS). This layer applies sandbox policies to child processes to restrict filesystem writes, deny Unix sockets, and dictate allowed network egress [`omnigent/inner/sandbox.py`]() based on the `OSEnvSandboxSpec` [`omnigent/inner/datamodel.py:33-33`]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Sandbox Policy Enforcement"]
        B["Filesystem Write Protection"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C["SandboxPolicy [omnigent/inner/sandbox.py]"]
        D["activate_sandbox [omnigent/inner/sandbox.py]"]
        E["create_exec_launcher [omnigent/inner/sandbox.py]"]
        F["create_private_tmpdir [omnigent/inner/sandbox.py]"]
        G["OSEnvSandboxSpec [omnigent/inner/datamodel.py]"]
    end

    A --> C
    C --> D
    D --> E
    D --> F
    G --> C

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Figure 2: Sandbox Containment Flow**

- **`SandboxPolicy`** configures writable and read-only roots and Unix socket restrictions [`omnigent/inner/sandbox.py:49-57`]().
- **`activate_sandbox`** chooses the backend and applies the policy to sandboxed commands [`omnigent/inner/sandbox.py:49-57`]().
- **`create_exec_launcher`** builds the command line that runs the sandboxed process with mount namespaces or seatbelt profiles [`omnigent/inner/sandbox.py:57-59`]().
- Private tmp directories isolate processes and enforce ownership, cleaned up after use [`omnigent/inner/sandbox.py:51-52`]().
- The `OSEnvSandboxSpec` allows agents to declare their sandbox requirements, such as `read_paths`, `write_paths`, and `deny_unix_sockets` [`omnigent/inner/datamodel.py:33-41`]().

Sources: `[omnigent/inner/sandbox.py]()`, `[omnigent/inner/datamodel.py]()`

---

## 3. Egress Proxy & Network Isolation

Network access from sandboxed environments is mediated by an egress proxy subsystem implemented via HTTP/HTTPS interception to enforce policies on outbound requests [`omnigent/inner/terminal.py:42-43`]().

- **`start_egress_proxy`** sets up a local HTTP proxy listener that filters requests [`omnigent/inner/terminal.py:42-43`]().
- **`apply_egress_env`** configures environment variables (e.g., `HTTP_PROXY`) to route all outbound connections through the proxy handle (`EgressProxyHandle`) [`omnigent/inner/terminal.py:42-43`]().
- This ensures network activity conforms to runtime policies and action controls.
- The `model_egress` field in `AgentSpec` allows agents to declare specific network egress rules for LLM calls [`omnigent/spec/types.py:10-160`]().

Sources: `[omnigent/inner/terminal.py]()`, `[omnigent/inner/egress/proxy.py]()`, `[omnigent/spec/types.py]()`

---

## 4. Persistent Terminal Management

Omnigent manages persistent terminal sessions using isolated tmux servers with private Unix sockets. Each `TerminalInstance` runs a shell or agent CLI inside a dedicated tmux server instance [`omnigent/inner/terminal.py`]().

- **`TerminalInstance`** represents a tmux server encapsulated in a private directory and socket path with tracking of running state [`omnigent/inner/terminal.py:28-30`]().
- **Terminal creation** uses `create_terminal_instance` which:
  - Allocates a unique temporary directory (`_TERMINAL_DIR_PREFIX`) for isolation [`omnigent/inner/terminal.py:91-92`]().
  - Records the launching process via an owner-PID file enabling later cleanups of orphaned terminals [`omnigent/inner/terminal.py:93-96`]().
  - Applies tmux server options for scrollback and session persistence [`omnigent/inner/terminal.py:122-151`]().

- **Remain-on-exit** option is configured so the tmux pane survives the CLI termination, allowing diagnostic capture of final output without the tmux server dying immediately [`omnigent/inner/terminal.py:154-173`]().
- **Idle watcher threads** monitor the terminal's liveness and pane activity to report exit events or inactivity using user-defined callbacks [`omnigent/inner/terminal.py:99-102`]().
- Tests validate the idle watcher behavior and pane state retention on exit [`tests/inner/test_terminal.py:78-188`]().
- The `TerminalEnvSpec` in the agent YAML allows defining named interactive terminal environments for the agent [`omnigent/inner/datamodel.py:52-58`]().

Sources: `[omnigent/inner/terminal.py]()`, `[tests/inner/test_terminal.py]()`, `[omnigent/inner/datamodel.py]()`

---

## 5. Tmux Control Bridge & WebSocket Transport

The control bridge connects browser terminal clients to managed tmux sessions using tmux's control mode (`tmux -C`) over WebSocket. This enables real-time streaming of ANSI output and input forwarding [`omnigent/terminals/control_bridge.py`]().

```mermaid
sequenceDiagram
    participant Browser as "TerminalView [TerminalView.tsx]"
    participant Runner as "Attach Route [terminal_attach.py]"
    participant Bridge as "Control Bridge [control_bridge.py]"
    participant Tmux as "TerminalInstance [terminal.py]"

    Browser->>Runner: WS Connect (/v1/sessions/.../attach)
    Runner->>Bridge: bridge_tmux_control_to_websocket()
    Bridge->>Tmux: Attach tmux -C control mode (-S socket)
    Tmux-->>Bridge: %output <pane-id> <escaped-bytes>
    Bridge-->>Browser: Binary Frame (Raw ANSI bytes)
    Browser->>Bridge: Binary Frame (Keystrokes / Resize)
    Bridge->>Tmux: send-keys -H <hex-bytes>
```
**Figure 3: Tmux Control Bridge Data Flow**

- **`bridge_tmux_control_to_websocket`** establishes a control-mode client to tmux, parses `%output` lines, unescapes octal-escaped bytes (`unescape_control_output`), and sends binary frames to the browser [`omnigent/terminals/control_bridge.py:76-78`]().
- Browser keyboard input and resize events are encoded as hexadecimal `send-keys -H` commands and injected into tmux, ensuring lossless transmission of control characters and UTF-8 [`omnigent/terminals/control_bridge.py:23-27`]().
- Buffer events like `%paste-buffer-changed` are processed to manage clipboard synchronization [`omnigent/terminals/control_bridge.py:135-140`]().
- The bridge handles lifecycle commands (`%exit`, `%window-close`) and communicates close reasons for clean client disconnects [`omnigent/terminals/control_bridge.py:11-12`]().
- WebSocket close codes include application-specific reasons such as wrong-replica routing (`4400`) and terminal not found (`4404`), enabling robust reconnection logic in the frontend [`web/src/components/blocks/TerminalSession.ts:41-44`]().
- Tests cover the correctness of output unescaping, hex send keys chunking, clipboard buffer management, and graceful cancellation on disconnect [`tests/terminals/test_control_bridge.py`]().

Sources: `[omnigent/terminals/control_bridge.py]()`, `[omnigent/server/routes/terminal_attach.py]()`, `[tests/terminals/test_control_bridge.py]()`, `[web/src/components/blocks/TerminalSession.ts]()`

---

## 6. Frontend Terminal View & Session

The web UI integrates the managed tmux terminals into a responsive browser experience with the `TerminalSession` pure-JavaScript class and React wrapper component `TerminalView` [`web/src/components/blocks/TerminalSession.ts`]() and [`web/src/components/blocks/TerminalView.tsx`]().

- **`TerminalSession`** handles raw binary input/output over WebSocket, decodes tmux control events, manages scrollback, and implements features like WebGL acceleration, OSC 52 clipboard syncing, and resize handling. It lives outside React lifecycle for stability [`web/src/components/blocks/TerminalSession.ts:1-13`]().
- **`TerminalView`** is a React component creating and disposing `TerminalSession` instances, synchronizing theme preferences (light/dark terminal palettes), and controlling keyboard focus behavior [`web/src/components/blocks/TerminalView.tsx:1-13`]().
- It includes automatic exponential backoff reconnection schedules (`RECONNECT_BACKOFF_MS`) for resiliency against transient network or server outages [`web/src/components/blocks/TerminalView.tsx:71-77`]().
- Clickable links in terminal output use safe custom handlers (`openTerminalLink`) that open URLs in new tabs or route internal session links client-side without reloading [`web/src/components/blocks/TerminalSession.ts:129-151`]().
- File URI click handling enables linking to workspace files relative to the root [`web/src/components/blocks/TerminalSession.ts:105-127`]().
- These components allow seamless interactive usage of native agent terminals directly in the browser.

Sources: `[web/src/components/blocks/TerminalSession.ts]()`, `[web/src/components/blocks/TerminalView.tsx]()`, `[web/src/components/blocks/TerminalSession.test.ts]()`

---

# Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Components"]
        A1["Agent File & Shell Operations"]
        A2["Sandbox Policy Enforcement"]
        A3["Network Egress Filtering"]
        A4["Persistent Terminal Sessions"]
        A5["Terminal WebSocket Bridge"]
        A6["Browser Terminal UI"]
    end
    
    subgraph CodeEntities["Core Code Entities"]
        C1[OSEnvironment<br/>`omnigent/inner/os_env.py`]<br/>OSEnvSpec<br/>`omnigent/inner/datamodel.py`]
        C2[SandboxPolicy / Sandbox Launcher<br/>`omnigent/inner/sandbox.py`]<br/>OSEnvSandboxSpec<br/>`omnigent/inner/datamodel.py`]
        C3[Egress Proxy / Env Injection<br/>`omnigent/inner/terminal.py` & `innner/egress`]<br/>model_egress<br/>`omnigent/spec/types.py`]
        C4[TerminalInstance / tmux Manager<br/>`omnigent/inner/terminal.py`]<br/>TerminalEnvSpec<br/>`omnigent/inner/datamodel.py`]
        C5[Control Bridge / WS handler<br/>`omnigent/terminals/control_bridge.py`]
        C6[TerminalSession / TerminalView UI<br/>`web/src/components/blocks`]
    end

    A1 --> C1
    A2 --> C2
    A3 --> C3
    A4 --> C4
    A5 --> C5
    A6 --> C6
    
    C5 --> C4
    C3 --> C4
    C1 --> C4
    C6 --> C5
```

**Figure 4: Relating high-level Omnigent sandbox, environment, and terminal concepts to core implementation files and classes.**

---

# Key Functions and Classes Reference

| Component | Key Classes/Functions/Constants | Description | Location and Lines |
|---|---|---|---|
| OS Environment Layer | `OSEnvironment` | Manages working directories, environment variables, and helper subprocess invocation. | `omnigent/inner/os_env.py` |
| | `OSEnvSpec` | Agent specification for OS environment configuration. | `omnigent/inner/datamodel.py` |
| | `_DEFAULT_ENV_PASSTHROUGH` | Allowed environment variable names and prefixes. | `omnigent/inner/os_env.py:136-165` |
| | Helper subprocess JSON-RPC protocol (`OpRequest`) | JSON-RPC request/response dict formats for helper subprocesses. | `omnigent/inner/os_env.py:70-75` |
| Sandbox Containment | `SandboxPolicy` | Represents sandbox configuration for write roots and Unix socket denial. | `omnigent/inner/sandbox.py:49-57` |
| | `OSEnvSandboxSpec` | Agent specification for sandbox configuration. | `omnigent/inner/datamodel.py` |
| | `activate_sandbox`, `create_exec_launcher` | Launch sandboxed subprocesses using Bubblewrap or Seatbelt. | `omnigent/inner/sandbox.py` |
| Egress Proxy | `start_egress_proxy`, `apply_egress_env` | Start proxy listener, apply proxy env vars to terminal subprocesses. | `omnigent/inner/terminal.py:42-43` |
| | `model_egress` | Agent specification for allowed network egress rules. | `omnigent/spec/types.py` |
| Terminal Management | `TerminalInstance` | Encapsulates private tmux server instance with socket and directory. | `omnigent/inner/terminal.py:28-30` |
| | `TerminalEnvSpec` | Agent specification for named interactive terminal environments. | `omnigent/inner/datamodel.py` |
| | `create_terminal_instance` | Allocates dedicated tmpdir, sets tmux options, and initializes terminal instance. | `omnigent/inner/terminal.py:30-170` |
| | Terms: `_TERMINAL_DIR_PREFIX`, `_REAP_KILL_TIMEOUT_S`| Prefix for terminal temp dirs; timeout for orphan kill during reap. | `omnigent/inner/terminal.py:91-96` |
| Tmux Control Bridge | `bridge_tmux_control_to_websocket` | Connects tmux -C control mode to a WebSocket for real-time terminal control. | `omnigent/terminals/control_bridge.py`|
| | `unescape_control_output` | Decodes octal-escaped bytes in tmux `%output` frames. | `omnigent/terminals/control_bridge.py:80-81` |
| | `_SEND_KEYS_HEX_BYTES_PER_CALL` | Max bytes of input encoded per single tmux `send-keys -H` call (1024 bytes). | `omnigent/terminals/control_bridge.py:99-100` |
| Frontend Terminal UI | `TerminalSession` | A pure JS class that manages terminal WebSocket I/O, buffering, and events outside React. | `web/src/components/blocks/TerminalSession.ts` |
| | `TerminalView` | React component providing terminal lifecycle, theming, and reconnection UI. | `web/src/components/blocks/TerminalView.tsx` |
| | `RECONNECT_BACKOFF_MS` | Exponential backoff schedule for terminal WebSocket reconnect attempts. | `web/src/components/blocks/TerminalView.tsx:71-77` |

---

# Data Flow Overview: Terminal and OS Environment Integration

```mermaid
flowchart TD
    A[Agent or User Command] --> B[OSEnvironment]
    B --> C{Sandbox?}
    C -->|No| D[Run Helper Subprocess]
    C -->|Yes| E[Setup Bubblewrap / Seatbelt]
    E --> D

    D --> F[TerminalInstance (tmux server)]
    F --> G[Control Bridge: Pipe output & input]
    G --> H[Browser TerminalSession (xterm.js)]
    H --> I[TerminalView React UI]

    subgraph "Egress Proxy"
        J[Intercept network via Env Proxy]
        D --> J
    end
```
**Figure 5: Terminal and OS Environment Integration Data Flow**

- Commands from agents or users pass through `OSEnvironment` which applies sandbox policies and environment filters.
- The sandbox (if specified) is activated before launching the helper process.
- Terminal sessions run inside `TerminalInstance` tmux servers.
- The `bridge_tmux_control_to_websocket` control bridge enables streaming of terminal output and forwarding of input to/from the browser terminal UI.
- Network egress is filtered via an injected local proxy.

Sources: `[omnigent/inner/terminal.py]()`, `[omnigent/inner/os_env.py]()`, `[omnigent/terminals/control_bridge.py]()`, `[web/src/components/blocks/TerminalSession.ts]()`, `[web/src/components/blocks/TerminalView.tsx]()`

---

# Additional Details

### Terminal Lifecycle and Session Persistence

The terminal instances use tmux features like:

- `remain-on-exit on` option to keep pane contents available after the program inside exits for diagnostics [`omnigent/inner/terminal.py:154-173`]().
- Session persistence commands can keep the tmux server alive despite inner pane exit [`omnigent/inner/terminal.py:154-173`]().
- Background idle watcher threads detect tmux session disappearance or pane death [`omnigent/inner/terminal.py:99-102`]().
- Threaded and async watchers are implemented to monitor tmux server presence and pane liveness [`tests/inner/test_terminal.py:78-188`]().
- Diagnostics capture and log terminal exit output truncated by line and character count limits [`omnigent/runner/resource_registry.py:25-28`]().

### WebSocket Interaction Protocol

- The browser terminal connects to the server's attach route over WebSocket [`omnigent/server/routes/terminal_attach.py:10-160`]().
- The server attaches to tmux in control mode (`tmux -C`) on the terminal instance's socket [`omnigent/terminals/control_bridge.py:15-18`]().
- Raw terminal output is sent via binary frames, while control and clipboard messages use text JSON frames [`omnigent/terminals/control_bridge.py:5-10`]().
- Input from the browser is encoded as hexadecimal with `send-keys -H` ensuring exact byte fidelity [`omnigent/terminals/control_bridge.py:23-27`]().
- Clipboard integration supports tmux paste buffers and respects local user consent and terminal preferences [`omnigent/terminals/control_bridge.py:135-140`]().
- The bridge handles lifecycle commands including graceful disconnects, and propagates disconnect codes for frontend logic [`omnigent/terminals/control_bridge.py:11-12`]().

---

# References

- **Terminal Environment Core:** `omnigent/inner/terminal.py`
- **OS Environment & Helper Subprocess:** `omnigent/inner/os_env.py`
- **Sandbox Logic:** `omnigent/inner/sandbox.py`
- **Egress Proxy:** `omnigent/inner/egress/proxy.py`, parts in `terminal.py`
- **Tmux Control Bridge:** `omnigent/terminals/control_bridge.py`
- **Frontend Terminal UI:** `web/src/components/blocks/TerminalSession.ts`, `TerminalView.tsx`
- **Tests:** `tests/inner/test_terminal.py`, `tests/terminals/test_control_bridge.py`

---

This comprehensive layering from OS environment abstractions through sandboxed persistent terminal processes to browser interactive terminals enables secure, performant, and user-friendly interactivity for agent workflows and developer terminal sessions inside Omnigent.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · extra page execd Web Controllers & SSE Streaming · fetched 2026-11-16 -->

# execd Web Controllers & SSE Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/execd/PTY.md](components/execd/PTY.md)
- [components/execd/pkg/log/log.go](components/execd/pkg/log/log.go)
- [components/execd/pkg/runtime/bash_session.go](components/execd/pkg/runtime/bash_session.go)
- [components/execd/pkg/runtime/bash_session_test.go](components/execd/pkg/runtime/bash_session_test.go)
- [components/execd/pkg/runtime/bash_session_windows.go](components/execd/pkg/runtime/bash_session_windows.go)
- [components/execd/pkg/runtime/command_status.go](components/execd/pkg/runtime/command_status.go)
- [components/execd/pkg/runtime/command_status_test.go](components/execd/pkg/runtime/command_status_test.go)
- [components/execd/pkg/runtime/context.go](components/execd/pkg/runtime/context.go)
- [components/execd/pkg/runtime/context_test.go](components/execd/pkg/runtime/context_test.go)
- [components/execd/pkg/runtime/ctrl.go](components/execd/pkg/runtime/ctrl.go)
- [components/execd/pkg/runtime/interrupt.go](components/execd/pkg/runtime/interrupt.go)
- [components/execd/pkg/runtime/interrupt_windows.go](components/execd/pkg/runtime/interrupt_windows.go)
- [components/execd/pkg/runtime/isolated_background.go](components/execd/pkg/runtime/isolated_background.go)
- [components/execd/pkg/runtime/isolated_background_test.go](components/execd/pkg/runtime/isolated_background_test.go)
- [components/execd/pkg/runtime/isolated_session_interrupt_test.go](components/execd/pkg/runtime/isolated_session_interrupt_test.go)
- [components/execd/pkg/runtime/output_lines.go](components/execd/pkg/runtime/output_lines.go)
- [components/execd/pkg/runtime/output_lines_test.go](components/execd/pkg/runtime/output_lines_test.go)
- [components/execd/pkg/runtime/pty_session.go](components/execd/pkg/runtime/pty_session.go)
- [components/execd/pkg/runtime/pty_session_test.go](components/execd/pkg/runtime/pty_session_test.go)
- [components/execd/pkg/runtime/pty_session_windows.go](components/execd/pkg/runtime/pty_session_windows.go)
- [components/execd/pkg/runtime/replay_buffer.go](components/execd/pkg/runtime/replay_buffer.go)
- [components/execd/pkg/runtime/replay_buffer_test.go](components/execd/pkg/runtime/replay_buffer_test.go)
- [components/execd/pkg/runtime/types.go](components/execd/pkg/runtime/types.go)
- [components/execd/pkg/runtime/workingdir.go](components/execd/pkg/runtime/workingdir.go)
- [components/execd/pkg/runtime/workingdir_test.go](components/execd/pkg/runtime/workingdir_test.go)
- [components/execd/pkg/web/controller/codeinterpreting.go](components/execd/pkg/web/controller/codeinterpreting.go)
- [components/execd/pkg/web/controller/codeinterpreting_session_env_test.go](components/execd/pkg/web/controller/codeinterpreting_session_env_test.go)
- [components/execd/pkg/web/controller/codeinterpreting_test.go](components/execd/pkg/web/controller/codeinterpreting_test.go)
- [components/execd/pkg/web/controller/file_owner_other.go](components/execd/pkg/web/controller/file_owner_other.go)
- [components/execd/pkg/web/controller/file_owner_unix.go](components/execd/pkg/web/controller/file_owner_unix.go)
- [components/execd/pkg/web/controller/filesystem.go](components/execd/pkg/web/controller/filesystem.go)
- [components/execd/pkg/web/controller/filesystem_created_at_linux_test.go](components/execd/pkg/web/controller/filesystem_created_at_linux_test.go)
- [components/execd/pkg/web/controller/filesystem_download.go](components/execd/pkg/web/controller/filesystem_download.go)
- [components/execd/pkg/web/controller/filesystem_test.go](components/execd/pkg/web/controller/filesystem_test.go)
- [components/execd/pkg/web/controller/filesystem_upload.go](components/execd/pkg/web/controller/filesystem_upload.go)
- [components/execd/pkg/web/controller/filesystem_upload_atomic_test.go](components/execd/pkg/web/controller/filesystem_upload_atomic_test.go)
- [components/execd/pkg/web/controller/filesystem_windows.go](components/execd/pkg/web/controller/filesystem_windows.go)
- [components/execd/pkg/web/controller/isolated_session_controller_test.go](components/execd/pkg/web/controller/isolated_session_controller_test.go)
- [components/execd/pkg/web/controller/isolated_session_files.go](components/execd/pkg/web/controller/isolated_session_files.go)
- [components/execd/pkg/web/controller/metric_test.go](components/execd/pkg/web/controller/metric_test.go)
- [components/execd/pkg/web/controller/pty_controller.go](components/execd/pkg/web/controller/pty_controller.go)
- [components/execd/pkg/web/controller/pty_ws.go](components/execd/pkg/web/controller/pty_ws.go)
- [components/execd/pkg/web/controller/pty_ws_test.go](components/execd/pkg/web/controller/pty_ws_test.go)
- [components/execd/pkg/web/controller/sse.go](components/execd/pkg/web/controller/sse.go)
- [components/execd/pkg/web/controller/syscall_linux.go](components/execd/pkg/web/controller/syscall_linux.go)
- [components/execd/pkg/web/controller/syscall_others.go](components/execd/pkg/web/controller/syscall_others.go)
- [components/execd/pkg/web/controller/utils.go](components/execd/pkg/web/controller/utils.go)
- [components/execd/pkg/web/controller/utils_test.go](components/execd/pkg/web/controller/utils_test.go)
- [components/execd/pkg/web/controller/utils_windows.go](components/execd/pkg/web/controller/utils_windows.go)
- [components/execd/pkg/web/model/codeinterpreting.go](components/execd/pkg/web/model/codeinterpreting.go)
- [components/execd/pkg/web/model/codeinterpreting_test.go](components/execd/pkg/web/model/codeinterpreting_test.go)
- [components/execd/pkg/web/model/command.go](components/execd/pkg/web/model/command.go)
- [components/execd/pkg/web/model/pty.go](components/execd/pkg/web/model/pty.go)
- [components/execd/pkg/web/model/pty_ws.go](components/execd/pkg/web/model/pty_ws.go)
- [components/execd/pkg/web/model/session.go](components/execd/pkg/web/model/session.go)
- [components/execd/pkg/web/router.go](components/execd/pkg/web/router.go)
- [docs/architecture/data-plane/execd.md](docs/architecture/data-plane/execd.md)
- [docs/reference/code-interpreter-image-migration.md](docs/reference/code-interpreter-image-migration.md)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/command/run_in_session.py](sdks/sandbox/python/src/opensandbox/api/execd/api/command/run_in_session.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/get_isolated_run_logs.py](sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/get_isolated_run_logs.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/get_isolated_run_status.py](sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/get_isolated_run_status.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/run_in_isolated_session.py](sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/run_in_isolated_session.py)

</details>



This page details the inner workings of the `execd` daemon’s Gin-based HTTP server within OpenSandbox [components/execd/pkg/web/router.go:43-61](). It explains how it manages code execution, shell command execution, interactive PTY session WebSocket handling, and filesystem operations inside sandbox containers [components/execd/pkg/web/router.go:65-138](). It also covers the Server-Sent Events (SSE) streaming protocol used for real-time output, replay buffer mechanics for PTY sessions, and the related data models exposed through the web API [components/execd/pkg/web/controller/pty_ws.go:71-178](), [components/execd/pkg/web/controller/codeinterpreting.go:108-185]().

---

## Overview of Web Controllers

The `execd` HTTP server is organized into multiple Gin-based controllers, each exposing REST or WebSocket interfaces that map client operations into sandbox runtime commands and state management [components/execd/pkg/web/router.go:43-61](). Controllers are implemented across several key packages and files:

- **`CodeInterpretingController`**  
  Manages language-specific code execution contexts, integrates with Jupyter kernels, runs code with SSE streaming, and manages background shell commands and bash sessions [components/execd/pkg/web/controller/codeinterpreting.go:43-188]().
  
- **Command Handlers**  
  Extends `CodeInterpretingController` to handle foreground and background shell commands, status lookups, and tailing of background command output [components/execd/pkg/web/controller/command.go:32-179]().

- **`FilesystemController` / Utils**  
  Manages file metadata queries, uploads, downloads, file system modifications, and directory listings, including permission, ownership, renaming, and platform-specific adjustments [components/execd/pkg/web/controller/utils.go:35-260](), [components/execd/pkg/web/controller/filesystem_download.go:32-125]().

- **PTY WebSocket Handler `PTYSessionWebSocket`**  
  Manages interactive terminal sessions over WebSocket including session lookup and locking, output replay and live streaming, stdin dispatch, signal forwarding, and client session takeover with locking semantics [components/execd/pkg/web/controller/pty_ws.go:71-178]().

All controllers share a basic infrastructure for JSON binding, uniform error responses, SSE streaming setup, and telemetry instrumentation [components/execd/pkg/web/controller/codeinterpreting.go:73-82]().

### Controller Responsibility Summary

| Controller / Handler           | Responsibility                                                                 | Location                                        |
|-------------------------------|---------------------------------------------------------------------------------|------------------------------------------------|
| `CodeInterpretingController`  | Code execution contexts, code run with SSE streaming, context lifecycle         | [components/execd/pkg/web/controller/codeinterpreting.go:43-188]() |
| Command Handlers              | Shell command execution APIs, status monitoring, background command output       | [components/execd/pkg/web/controller/command.go:32-179]() |
| `FilesystemController`         | File and directory CRUD, permissions, ownership, rename, directory listing      | [components/execd/pkg/web/controller/utils.go:35-260]() |
| `PTYSessionWebSocket`          | Terminal PTY interactive sessions over WS: locking, output replay, streaming, takeover | [components/execd/pkg/web/controller/pty_ws.go:71-178]() |

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:43-188]()  
- [components/execd/pkg/web/controller/command.go:32-179]()  
- [components/execd/pkg/web/controller/pty_ws.go:71-178]()  
- [components/execd/pkg/web/controller/utils.go:35-260]()  
- [components/execd/pkg/web/router.go:43-61]()

---

## Server-Sent Events (SSE) Streaming Protocol

The `execd` server employs Server-Sent Events (SSE) for streaming real-time outputs from code execution and commands to clients over HTTP connections. SSE uses the `text/event-stream` MIME type to carry ordered event data that can be incrementally received and displayed by clients, ensuring low-latency and flow-controlled output delivery.

### Implementation Highlights

- **Lazy Response Headers:**  
  The `Content-Type: text/event-stream` header for SSE responses is sent lazily only on the first event frame dispatch. This delays commitment of SSE headers until actual output occurs, allowing synchronous JSON error messages to be sent before any event data [components/execd/pkg/web/controller/codeinterpreting.go:170-182]().

- **Structured Event Hooks:**  
  The streaming hooks associate code execution hooks such as `OnExecuteStdout`, `OnExecuteResult`, `OnExecuteError`, and `OnExecuteComplete` with the HTTP streaming context [components/execd/pkg/web/controller/codeinterpreting.go:143-168](). These hooks serialize different event types—stdout, stderr, execution results, errors—into JSON-encoded SSE messages following the SSE event conventions.

- **Concurrency Safety:**  
  Writes to the SSE HTTP response stream are protected to ensure atomic and race-free writes, critical for ordered binary/text event delivery from concurrent goroutines [components/execd/pkg/web/controller/command.go:53-126]().

### SSE Streaming Flow for Code Execution

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant WebController as "CodeInterpretingController"
    participant RuntimeCtrl as "runtime.Controller"
    participant JupyterSrv as "Jupyter Kernel"

    Client->>WebController: "POST /code (RunCodeRequest)"
    WebController->>RuntimeCtrl: "Execute(request with SSE hooks)"
    RuntimeCtrl->>JupyterSrv: "ExecuteCodeStream()"
    JupyterSrv-->>RuntimeCtrl: "Streaming output events"
    RuntimeCtrl->>WebController: "Invoke OnExecuteStdout / OnExecuteResult / OnExecuteError"
    WebController->>Client: "SSE text/event-stream frames (stdout, stderr, errors)"
```

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:108-185]()  
- [components/execd/pkg/web/controller/command.go:32-126]()

---

## Code Interpretation & Jupyter Integration

`execd` integrates tightly with a Jupyter server backend to support multi-language code execution contexts, enabling persistent kernel-backed sessions and seamless streaming execution [components/execd/pkg/runtime/context.go:36-62]().

### Lifecycle of Code Context & Execution

- **Context Creation:**  
  Clients create a persistent code execution context by sending `POST /code/context`. The server establishes a Jupyter kernel session internally and maps the session ID for future references [components/execd/pkg/web/controller/codeinterpreting.go:73-102]().

- **Code Execution:**  
  Execution requests are sent to `POST /code` with the snippet and context ID. The server utilizes SSE streaming to send back incremental stdout, stderr, and eventual execution status [components/execd/pkg/web/controller/codeinterpreting.go:108-185]().

- **Interrupt:**  
  Code execution can be interrupted via a DELETE or interrupt command endpoint, hooking into the runtime controller's interrupt method [components/execd/pkg/web/controller/codeinterpreting.go:104-106]().

### Jupyter Execution Data Flow Diagram

```mermaid
graph TD
  subgraph WebControllerLayer
    CIRC["CodeInterpretingController.RunCode()"] --> RUN["codeRunner.Execute()"]
  end

  subgraph RuntimeLayer
    RUN --> JUP["Controller.Execute()"]
    JUP --> EXEC["jupyter.Client.ExecuteCodeStream()"]
  end

  subgraph JupyterKernel
    EXEC -- "ZeroMQ/WebSocket" --> KERNEL["JupyterKernel"]
    KERNEL -- "Execution Results" --> EXEC
  end

  EXEC --> DISPATCH["dispatchExecutionResultHooks()"]
  DISPATCH --> HOOKS["OnExecuteStdout / OnExecuteResult"]
  HOOKS -- "SSE Frame Write" --> CLIENT["Client SSE Stream"]
```

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:73-185]()  
- [components/execd/pkg/runtime/context.go:36-62]()

---

## Interactive PTY and WebSocket Shell Sessions

Interactive terminal sessions inside sandboxes are exposed by `execd` over a WebSocket at `GET /pty/:sessionId/ws`. This enables live terminal interaction in PTY or pipe modes, with support for output replay and session takeover [components/execd/pkg/web/controller/pty_ws.go:71-94]().

### PTY Session Abstraction

- **`PTYSession` Interface:**  
  This interface represents an interactive PTY or pipe-mode shell process, providing exclusive WebSocket locking, output replay buffers, stdin writing, signal dispatching, and PTY window resizing [components/execd/pkg/runtime/pty_session.go:41-60]().

- **Replay Buffer:**  
  A replay buffer accumulates all stdout/stderr output so disconnected clients can receive past outputs on reconnect. This is achieved through `AttachOutputWithSnapshot` which atomically captures the buffer and attaches live output pipes [components/execd/pkg/runtime/pty_session.go:56,98-99]().

- **WebSocket Locking & Takeover:**  
  Only one WebSocket client can hold the exclusive lock at a time via `LockWS()`. Takeover requests gracefully evict current holders using eviction handlers, enabling session continuity through reconnection with output replay [components/execd/pkg/runtime/pty_session.go:132-190]().

### WebSocket Handler Protocol for PTY Sessions

The `PTYSessionWebSocket` function implements the endpoint handler:

1. **Session Lookup:**  
   Obtains the `ptySession` instance by ID, returning HTTP 404 if not found [components/execd/pkg/web/controller/pty_ws.go:82-90]().

2. **Exclusive Lock Attempt:**  
   Tries to acquire the exclusive WebSocket lock (`LockWS()`). Rejects concurrent clients with HTTP 409 unless a takeover is requested via `?takeover=1` [components/execd/pkg/web/controller/pty_ws.go:102-110]().

3. **Upgrade to WebSocket:**  
   Performs the HTTP-to-WebSocket upgrade handshake. Takeover eviction happens only after successful handshake [components/execd/pkg/web/controller/pty_ws.go:114-132]().

4. **Start Shell Process:**  
   If the shell is not already running in the session, start it in PTY or pipe mode [components/execd/pkg/web/controller/pty_ws.go:140-154]().

5. **Attach Output & Replay:**  
   Atomically snapshot replay buffer and attach live output readers, sending a replay frame if output is available [components/execd/pkg/web/controller/pty_ws.go:159]().

6. **Run Event Loops:**  
   Launch ping pumps, output pumps, and read loop for client-to-server input routing. Register eviction handlers for graceful client disconnection and takeover support [components/execd/pkg/web/controller/pty_ws.go:168-178]().

### PTY WebSocket Handler Flow

```mermaid
sequenceDiagram
    participant Client as "WebSocketClient"
    participant PTY_WS as "PTYSessionWebSocket"
    participant PTY_Session as "ptySession"
    participant Shell as "ShellProcess"

    Client->>PTY_WS: "GET /pty/:sessionId/ws?pty=1"
    PTY_WS->>PTY_Session: "LockWS()"
    PTY_Session-->>PTY_WS: "Lock granted (or takeover)"
    PTY_WS->>PTY_Session: "StartPTY()"
    PTY_Session->>Shell: "exec shell with PTY"
    PTY_WS->>PTY_Session: "AttachOutputWithSnapshot(since)"
    PTY_Session-->>PTY_WS: "replayBuffer snapshot + stdout/stderr readers"
    PTY_WS->>Client: "BinReplay frame (output catch-up)"
    
    par Live Output Stream
        Shell->>PTY_Session: "stdout/stderr data"
        PTY_Session->>PTY_WS: "forward data frames"
        PTY_WS->>Client: "BinStdout/BinStderr WebSocket frames"
    and Client Input Stream
        Client->>PTY_WS: "BinStdin frames"
        PTY_WS->>PTY_Session: "WriteStdin()"
        PTY_Session->>Shell: "stdin pipe writes"
    end
```

Sources:  
- [components/execd/pkg/web/controller/pty_ws.go:71-178]()  
- [components/execd/pkg/runtime/pty_session.go:41-60](), [components/execd/pkg/runtime/pty_session.go:76-118]()  

---

## Filesystem Operations Web Controller

Filesystem utilities in `execd` expose API support for file metadata retrieval, file and directory manipulations, and permissions/ownership changes inside the sandbox environment [components/execd/pkg/web/controller/utils.go:35-260](), [components/execd/pkg/web/controller/filesystem_download.go:32-125]().

### Capabilities

- **Metadata Retrieval:**  
  `buildFileInfo` inspects path information and system stat data to return fields like type (file, directory, symlink), size, timestamps (modification, creation), and permissions including owner/group names resolved by user/group lookup [components/execd/pkg/web/controller/utils.go:232-259]().

- **File & Directory Manipulation:**  
  Operations include deletion (`DeleteFile`), renaming (`RenameFile`), chmod-style permission application (`ChmodFile`), ownership setting (`SetFileOwnership`), and recursive directory creation with ownership applied to newly created folders only via `MkdirAllWithOwnership` [components/execd/pkg/web/controller/utils.go:35-216]().

- **Cross-Platform:**  
  Unix-based user and group lookup through `os/user` APIs with fallbacks and null ops on Windows variants [components/execd/pkg/web/controller/utils.go:79-113]().

Sources:  
- [components/execd/pkg/web/controller/utils.go:35-260]()  
- [components/execd/pkg/web/controller/filesystem_download.go:32-125]()

---

## Summary Diagrams Bridging Concepts to Code Entities

### Natural Language Space to Code Entity Space for execd Web Controllers

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        NL1["Code Execution (multi-language)"]
        NL2["Shell Commands (bash sessions)"]
        NL3["Interactive Terminal (PTY WebSocket)"]
        NL4["Filesystem Operations (CRUD)"]
    end

    subgraph CodeEntitySpace
        C1["CodeInterpretingController"]
        C2["runtime.Controller"]
        C3["PTYSessionWebSocket"]
        C4["ptySession"]
        C5["FilesystemController"]
    end

    NL1 --> C1
    NL2 --> C1
    NL1 --> C2
    NL2 --> C2
    NL3 --> C3
    C3 --> C4
    NL4 --> C5
```

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:43-188]()  
- [components/execd/pkg/web/controller/pty_ws.go:71-178]()  
- [components/execd/pkg/runtime/pty_session.go:41-60]()  
- [components/execd/pkg/web/controller/utils.go:35-260]()

---

### Streaming Protocols to execd Code Entities

```mermaid
graph LR
    subgraph StreamingProtocols
        SSE["Server-Sent Events (SSE)"]
        WS["WebSocket (PTY Terminal)"]
    end

    subgraph CodeEntities
        CI["CodeInterpretingController"]
        PTYWS["PTYSessionWebSocket"]
        PS["ptySession"]
    end

    SSE --> CI
    WS --> PTYWS
    PTYWS --> PS
    PS --> PTYWS
```

Sources:  
- [components/execd/pkg/web/controller/codeinterpreting.go:108-188]()  
- [components/execd/pkg/web/controller/pty_ws.go:71-178]()  
- [components/execd/pkg/runtime/pty_session.go:41-60]()

---


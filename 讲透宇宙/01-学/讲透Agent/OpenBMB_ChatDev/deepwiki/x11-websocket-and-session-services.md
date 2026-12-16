<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page WebSocket and Session Services · fetched 2026-11-13 -->

# WebSocket and Session Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entity/configs/node/node.py](entity/configs/node/node.py)
- [server/routes/websocket.py](server/routes/websocket.py)
- [server/services/attachment_service.py](server/services/attachment_service.py)
- [server/services/message_handler.py](server/services/message_handler.py)
- [server/services/session_store.py](server/services/session_store.py)
- [server/services/websocket_manager.py](server/services/websocket_manager.py)
- [server/services/workflow_run_service.py](server/services/workflow_run_service.py)
- [tests/test_attachment_upload_filename.py](tests/test_attachment_upload_filename.py)
- [tests/test_websocket_send_message_sync.py](tests/test_websocket_send_message_sync.py)
- [workflow/graph.py](workflow/graph.py)

</details>



This page details the implementation of WebSocket and session management services within ChatDev 2.0's backend. These services are crucial for enabling real-time communication between the frontend and backend, facilitating features like live log streaming, human-in-the-loop interactions, and persistent workflow sessions. Key components include `WebSocketManager`, the `/ws` WebSocket route, `WorkflowSessionStore`, `WorkflowRunService`, `MessageHandler`, and `AttachmentService`.

## WebSocketManager

The `WebSocketManager` [server/services/websocket_manager.py:41-250]() is responsible for managing WebSocket connections, handling message sending, and orchestrating session lifecycle events. It acts as the central hub for all real-time communication.

### Key Responsibilities

*   **Connection Management**: Establishes and maintains WebSocket connections, allowing for reconnection to existing sessions.
*   **Message Encoding and Sending**: Provides methods to send messages to specific sessions, handling JSON serialization. It supports both asynchronous (`send_message`) and synchronous (`send_message_sync`) message sending, with the latter being thread-safe for use by worker threads during workflow execution.
*   **Session Lifecycle**: Integrates with `WorkflowSessionStore` to manage session state, including buffering messages for reconnection and initiating garbage collection for inactive sessions.
*   **Message Handling**: Delegates incoming WebSocket messages to the `MessageHandler` for processing based on message type.
*   **Heartbeat**: Responds to `ping` messages to keep connections alive.

### Implementation Details

The `WebSocketManager` maintains a dictionary of `active_connections` [server/services/websocket_manager.py:52-52]() mapping `session_id` to `WebSocket` objects. It also tracks `connection_timestamps` [server/services/websocket_manager.py:53-53]() for garbage collection purposes.

When a client connects via WebSocket, the `connect` method [server/services/websocket_manager.py:70-132]() is invoked. If a `session_id` is provided and exists, the manager attempts to reconnect, closing any old WebSocket associated with that session and replaying buffered messages. For new connections, a unique `session_id` is generated.

Messages are buffered in the `WorkflowSession`'s `message_buffer` [server/services/session_store.py:60-60]() to allow for replay upon reconnection. This ensures that clients can resume a session and receive all messages that occurred while they were disconnected.

The `send_message_sync` method [server/services/websocket_manager.py:166-169]() is critical for enabling worker threads (which execute workflow nodes) to send real-time updates back to the client without blocking the main event loop. It achieves this by scheduling the send operation on the main event loop using `run_coroutine_threadsafe` [server/services/websocket_manager.py:170-170]().

#### WebSocketManager Class Diagram

```mermaid
classDiagram
    class WebSocketManager {
        +active_connections: Dict[str, WebSocket]
        +connection_timestamps: Dict[str, float]
        +session_store: WorkflowSessionStore
        +session_controller: SessionExecutionController
        +attachment_service: AttachmentService
        +workflow_run_service: WorkflowRunService
        +message_handler: MessageHandler
        +connect(websocket: WebSocket, session_id: Optional[str]) -> str
        +disconnect(session_id: str)
        +send_message(session_id: str, message: Dict[str, Any])
        +send_message_sync(session_id: str, message: Dict[str, Any])
        -_send_raw(session_id: str, message: Dict[str, Any])
        +handle_message(session_id: str, message: str)
        +handle_heartbeat(session_id: str)
        -_start_gc()
        -_gc_sessions()
    }
    class WorkflowSessionStore {
        +create_session(...)
        +get_session(...)
        +update_session_status(...)
        +append_message(message: Dict[str, Any])
    }
    class SessionExecutionController {
        +provide_human_input(...)
    }
    class AttachmentService {
        +prepare_session_workspace(...)
    }
    class WorkflowRunService {
        +request_cancel(...)
        +start_workflow(...)
    }
    class MessageHandler {
        +handle_message(session_id: str, data: Dict[str, Any], websocket_manager)
    }
    class WebSocket {
        +accept()
        +send_text(data: str)
        +receive_text()
        +close(code: int, reason: str)
    }

    WebSocketManager "1" *-- "1" WorkflowSessionStore
    WebSocketManager "1" *-- "1" SessionExecutionController
    WebSocketManager "1" *-- "1" AttachmentService
    WebSocketManager "1" *-- "1" WorkflowRunService
    WebSocketManager "1" *-- "1" MessageHandler
    WebSocketManager "1" -- "N" WebSocket : manages
```
Sources:
[server/services/websocket_manager.py:41-250]()
[server/services/websocket_manager.py:52-53]()
[server/services/websocket_manager.py:70-132]()
[server/services/session_store.py:60-60]()
[server/services/websocket_manager.py:166-169]()
[server/services/websocket_manager.py:170-170]()

## WebSocket Route

The `/ws` WebSocket endpoint [server/routes/websocket.py:10-19]() is the entry point for all WebSocket connections. It is defined in `server/routes/websocket.py`.

```python
@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, session_id: str = ""):
    manager = get_websocket_manager()
    sid = await manager.connect(websocket, session_id=session_id or None)
    try:
        while True:
            message = await websocket.receive_text()
            await manager.handle_message(sid, message)
    except WebSocketDisconnect:
        manager.disconnect(sid)
```

Upon connection, it calls `manager.connect()` [server/routes/websocket.py:13-13]() to register the new WebSocket. It then enters a loop to continuously `receive_text()` [server/routes/websocket.py:16-16]() messages from the client and passes them to `manager.handle_message()` [server/routes/websocket.py:17-17()] for processing. If the WebSocket disconnects, `manager.disconnect()` [server/routes/websocket.py:19-19]() is called to clean up the connection.

Sources:
[server/routes/websocket.py:10-19]()
[server/routes/websocket.py:13-13]()
[server/routes/websocket.py:16-16]()
[server/routes/websocket.py:17-17]()
[server/routes/websocket.py:19-19]()

## WorkflowSessionStore

The `WorkflowSessionStore` [server/services/session_store.py:70-158]() is an in-memory registry that tracks the metadata and state of active workflow sessions. Each session is represented by a `WorkflowSession` dataclass [server/services/session_store.py:25-68]().

### Key Responsibilities

*   **Session Creation and Retrieval**: Provides methods to `create_session` [server/services/session_store.py:77-90](), `get_session` [server/services/session_store.py:95-95](), and `has_session` [server/services/session_store.py:98-98]().
*   **Status Management**: Updates the `SessionStatus` [server/services/session_store.py:13-22]() of a session (e.g., `IDLE`, `RUNNING`, `WAITING_FOR_INPUT`, `COMPLETED`, `ERROR`, `CANCELLED`) using `update_session_status` [server/services/session_store.py:101-110]().
*   **Message Buffering**: Each `WorkflowSession` [server/services/session_store.py:25-68]() includes a `message_buffer` [server/services/session_store.py:60-60]() to store recent messages, enabling clients to receive a history of events upon reconnection.
*   **Human Input Tracking**: Manages the state related to human input, including `waiting_for_input` [server/services/session_store.py:42-42]() and `human_input_future` [server/services/session_store.py:45-45]().
*   **Cancellation**: Stores a `cancel_event` [server/services/session_store.py:56-56]() for signaling workflow cancellation.
*   **Artifact Queue**: Provides an `ArtifactEventQueue` [server/services/session_store.py:53-53]() for streaming artifacts.

### WorkflowSession State Diagram

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RUNNING : start_workflow
    RUNNING --> WAITING_FOR_INPUT : human_input_required
    WAITING_FOR_INPUT --> RUNNING : provide_human_input
    RUNNING --> COMPLETED : workflow_finished
    RUNNING --> ERROR : workflow_failed
    RUNNING --> CANCELLED : request_cancel
    WAITING_FOR_INPUT --> CANCELLED : request_cancel
    ERROR --> [*]
    COMPLETED --> [*]
    CANCELLED --> [*]
```
Sources:
[server/services/session_store.py:70-158]()
[server/services/session_store.py:25-68]()
[server/services/session_store.py:77-90]()
[server/services/session_store.py:95-95]()
[server/services/session_store.py:98-98]()
[server/services/session_store.py:13-22]()
[server/services/session_store.py:101-110]()
[server/services/session_store.py:60-60]()
[server/services/session_store.py:42-42]()
[server/services/session_store.py:45-45]()
[server/services/session_store.py:56-56]()
[server/services/session_store.py:53-53]()

## WorkflowRunService

The `WorkflowRunService` [server/services/workflow_run_service.py:24-33]() is responsible for initiating and managing the execution of workflows for WebSocket sessions. It orchestrates the setup, execution, and error handling of a workflow run.

### Key Responsibilities

*   **Workflow Initiation**: The `start_workflow` method [server/services/workflow_run_service.py:56-65]() handles the initial setup, including validating the YAML file, preparing the session workspace via `AttachmentService`, creating a `WorkflowSession`, and updating its status.
*   **Workflow Execution**: It calls `_execute_workflow_async` [server/services/workflow_run_service.py:136-144]() to load the workflow configuration, build a `GraphContext`, and instantiate a `WebSocketGraphExecutor` [server/services/workflow_run_service.py:161-169]() to run the workflow.
*   **Cancellation**: The `request_cancel` method [server/services/workflow_run_service.py:36-55]() allows for stopping a running workflow by setting the `cancel_event` [server/services/session_store.py:56-56]() in the `WorkflowSession`.
*   **Error Handling**: Catches `ValidationError` and general exceptions during workflow startup and execution, updating the session status and sending error messages to the client.
*   **Attachment Management**: Utilizes `AttachmentService` to prepare the session's workspace for attachments.

### Workflow Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant WebSocketRoute as WS Route
    participant WebSocketManager as WS Manager
    participant WorkflowRunService as Workflow Run Service
    participant WorkflowSessionStore as Session Store
    participant AttachmentService as Attachment Service
    participant WebSocketGraphExecutor as WS Graph Executor
    participant GraphContext as Graph Context

    Client->>WS Route: Connect /ws?session_id=...
    WS Route->>WS Manager: connect(websocket, session_id)
    WS Manager->>Session Store: has_session(session_id)?
    alt Existing Session
        WS Manager->>WS Manager: Close old WebSocket
        WS Manager->>Session Store: get_session(session_id)
        WS Manager->>Client: "connection" message
        WS Manager->>Client: Replay buffered messages
        WS Manager->>Client: "session_resumed" snapshot
    else New Session
        WS Manager->>WS Manager: Generate new session_id
        WS Manager->>Client: "connection" message
    end
    Client->>WS Route: Start Workflow (message: "start_workflow", data: {yaml_file, task_prompt, attachments})
    WS Route->>WS Manager: handle_message(session_id, message)
    WS Manager->>MessageHandler: handle_message(session_id, data, self)
    MessageHandler->>WorkflowRunService: start_workflow(session_id, yaml_file, task_prompt, websocket_manager, attachments)
    WorkflowRunService->>AttachmentService: prepare_session_workspace(session_id)
    WorkflowRunService->>Session Store: create_session(...)
    WorkflowRunService->>Session Store: update_session_status(RUNNING)
    WorkflowRunService->>WS Manager: send_message("workflow_started")
    WorkflowRunService->>WorkflowRunService: _execute_workflow_async(...)
    WorkflowRunService->>GraphContext: load_config(yaml_path)
    WorkflowRunService->>WS Graph Executor: new(graph_context, session_id, ...)
    WS Graph Executor->>Session Store: set session.executor
    WS Graph Executor->>WS Graph Executor: run_workflow(...)
    WS Graph Executor-->>Client: Stream logs/events via WS Manager
    alt Human Input Required
        WS Graph Executor->>Client: "human_input_required" message
        Client->>WS Route: Provide Human Input (message: "human_input", data: {input, attachments})
        WS Route->>WS Manager: handle_message(session_id, message)
        WS Manager->>MessageHandler: handle_message(session_id, data, self)
        MessageHandler->>SessionExecutionController: provide_human_input(session_id, input_data)
        SessionExecutionController->>WS Graph Executor: Resume execution
    end
    WS Graph Executor->>Session Store: complete_session(...) or set_session_error(...)
    WS Graph Executor-->>Client: "workflow_completed" or "error" message
```
Sources:
[server/services/workflow_run_service.py:24-33]()
[server/services/workflow_run_service.py:56-65]()
[server/services/workflow_run_service.py:136-144]()
[server/services/workflow_run_service.py:161-169]()
[server/services/workflow_run_service.py:36-55]()
[server/services/session_store.py:56-56]()

## MessageHandler

The `MessageHandler` [server/services/message_handler.py:10-22]() is responsible for routing incoming WebSocket messages from the client to the appropriate service handlers.

### Key Responsibilities

*   **Message Dispatch**: The `handle_message` method [server/services/message_handler.py:24-39]() inspects the `type` field of incoming messages and dispatches them to specific private handler methods.
*   **Human Input**: Processes `human_input` messages [server/services/message_handler.py:26-27]() by calling `session_controller.provide_human_input` [server/services/message_handler.py:61-64](). This is crucial for human-in-the-loop workflows.
*   **Ping/Pong**: Responds to `ping` messages [server/services/message_handler.py:28-29]() to maintain WebSocket connection liveness.
*   **Status Requests**: Handles `get_status` messages [server/services/message_handler.py:30-31]() by retrieving session information from the `WorkflowSessionStore`.
*   **Cancellation**: Processes `cancel` messages [server/services/message_handler.py:32-33]() by calling `workflow_run_service.request_cancel` [server/services/message_handler.py:42-42]().

Sources:
[server/services/message_handler.py:10-22]()
[server/services/message_handler.py:24-39]()
[server/services/message_handler.py:26-27]()
[server/services/message_handler.py:61-64]()
[server/services/message_handler.py:28-29]()
[server/services/message_handler.py:30-31]()
[server/services/message_handler.py:32-33]()
[server/services/message_handler.py:42-42]()

## AttachmentService

The `AttachmentService` [server/services/attachment_service.py:17-131]() manages the lifecycle of attachments associated with workflow sessions. This includes handling file uploads, organizing session-specific workspaces, and cleaning up temporary files.

### Key Responsibilities

*   **Session Workspace Management**: Creates and manages a dedicated directory for each session's attachments using `prepare_session_workspace` [server/services/attachment_service.py:28-28]().
*   **File Uploads**: The `save_upload_file` method [server/services/attachment_service.py:62-97]() securely handles incoming `UploadFile` objects, sanitizing filenames to prevent path traversal vulnerabilities [server/services/attachment_service.py:46-61]() and storing them in the session's attachment store.
*   **Attachment Records**: Registers uploaded files as `AttachmentRecord` objects [utils/attachments.py](), which can then be referenced within workflow messages.
*   **Cleanup**: Provides `cleanup_session` [server/services/attachment_service.py:30-41]() to remove session-specific attachment directories, with an option to disable cleanup for debugging or persistence.
*   **Message Block Conversion**: Can convert attachment IDs into `MessageBlock` objects [entity/messages.py]() for inclusion in workflow messages using `build_attachment_blocks` [server/services/attachment_service.py:99-119]().

### Secure Filename Handling

A critical aspect of `AttachmentService` is its `_safe_upload_filename` method [server/services/attachment_service.py:46-61](). This static method sanitizes client-provided filenames from `UploadFile` objects to prevent directory traversal attacks. It extracts only the basename, effectively neutralizing any `../` or `..\` sequences that could lead to arbitrary file writes or deletions outside the intended temporary directory.

Sources:
[server/services/attachment_service.py:17-131]()
[server/services/attachment_service.py:28-28]()
[server/services/attachment_service.py:62-97]()
[server/services/attachment_service.py:46-61]()
[utils/attachments.py]()
[server/services/attachment_service.py:30-41]()
[server/services/attachment_service.py:99-119]()
[entity/messages.py]()
[server/services/attachment_service.py:46-61]()
[tests/test_attachment_upload_filename.py:1-74]()

---


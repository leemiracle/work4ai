<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 6 Messaging Platform Integration · fetched 2026-11-19 -->

# Messaging Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smoke/lib/e2e.py](smoke/lib/e2e.py)
- [smoke/product/test_messaging_product_live.py](smoke/product/test_messaging_product_live.py)
- [src/free_claude_code/messaging/command_context.py](src/free_claude_code/messaging/command_context.py)
- [src/free_claude_code/messaging/commands.py](src/free_claude_code/messaging/commands.py)
- [src/free_claude_code/messaging/platforms/discord.py](src/free_claude_code/messaging/platforms/discord.py)
- [src/free_claude_code/messaging/platforms/ports.py](src/free_claude_code/messaging/platforms/ports.py)
- [src/free_claude_code/messaging/platforms/telegram.py](src/free_claude_code/messaging/platforms/telegram.py)
- [src/free_claude_code/messaging/platforms/voice_flow.py](src/free_claude_code/messaging/platforms/voice_flow.py)
- [src/free_claude_code/messaging/voice.py](src/free_claude_code/messaging/voice.py)
- [src/free_claude_code/messaging/workflow.py](src/free_claude_code/messaging/workflow.py)
- [tests/messaging/test_handler.py](tests/messaging/test_handler.py)
- [tests/messaging/test_handler_markdown_and_status_edges.py](tests/messaging/test_handler_markdown_and_status_edges.py)
- [tests/messaging/test_messaging.py](tests/messaging/test_messaging.py)
- [tests/messaging/test_platform_voice_flow.py](tests/messaging/test_platform_voice_flow.py)
- [tests/messaging/test_restart_reply_restore.py](tests/messaging/test_restart_reply_restore.py)
- [tests/messaging/test_tree_concurrency.py](tests/messaging/test_tree_concurrency.py)
- [tests/messaging/test_tree_processor.py](tests/messaging/test_tree_processor.py)
- [tests/messaging/test_tree_queue.py](tests/messaging/test_tree_queue.py)
- [tests/messaging/test_tree_repository.py](tests/messaging/test_tree_repository.py)
- [tests/messaging/test_voice_services.py](tests/messaging/test_voice_services.py)

</details>



The Messaging Platform Integration subsystem provides a remote agent interface for Claude Code, allowing users to interact with the CLI via Discord or Telegram bots. It bridges the gap between the asynchronous, event-driven nature of messaging platforms and the stateful, session-based execution of the Claude Code CLI.

The architecture is built around a platform-agnostic core that handles message queuing, conversation state management, and CLI event processing, while delegating platform-specific tasks (like message rendering and API calls) to specialized adapters.

### High-Level Architecture

The integration follows a pipeline where incoming messages are converted into a common format, inserted into a tree-based queue, and then processed by spawning or resuming CLI sessions. The `MessagingWorkflow` orchestrates these transitions [src/free_claude_code/messaging/workflow.py:88-131]().

#### Interaction Flow: Natural Language to CLI Events
The following diagram illustrates how a user message moves from the messaging platform into the `ManagedClaudeSession` and how output is returned.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message"]
        Platform["MessagingRuntime (Discord/Telegram)"]
    end

    subgraph "Integration Layer"
        IM["IncomingMessage (messaging/models.py)"]
        MW["MessagingWorkflow (messaging/workflow.py)"]
        MT["MessageTree (messaging/trees/runtime.py)"]
        TQM["TreeQueueManager (messaging/trees/manager.py)"]
    end

    subgraph "Code Entity Space (CLI)"
        CSM["ManagedClaudeSessionManager (cli/managed/)"]
        CS["ManagedClaudeSession (cli/managed/)"]
        TB["TranscriptBuffer (messaging/transcript.py)"]
    end

    User --> Platform
    Platform -- "on_message callback" --> MW
    MW -- "wrap" --> IM
    MW -- "admit" --> TQM
    TQM -- "manage" --> MT
    MW -- "get_or_create_session" --> CSM
    CSM -- "spawn/fork" --> CS
    CS -- "yield JSON events" --> MW
    MW -- "accumulate" --> TB
    TB -- "render & rate-limit" --> Platform
```
**Sources:** [src/free_claude_code/messaging/workflow.py:116-143](), [src/free_claude_code/messaging/models.py:9-32](), [src/free_claude_code/messaging/platforms/ports.py:14-30](), [src/free_claude_code/messaging/trees/manager.py:28-50]()

---

## Message Handler & Processing Pipeline

The `MessagingWorkflow` [src/free_claude_code/messaging/workflow.py:88]() serves as the central orchestrator. It uses `MessagingTurnIntake` to handle the entry point of messages [src/free_claude_code/messaging/workflow.py:132-142]().
- **Command Parsing:** The `parse_command_base` utility detects and executes administrative commands like `/clear`, `/stop`, and `/stats` [src/free_claude_code/messaging/command_dispatcher.py:12]().
- **Node Execution:** The `MessagingNodeRunner` [src/free_claude_code/messaging/node_runner.py:32]() handles the lifecycle of a single interaction, including status message updates and error propagation.
- **Event Streaming:** It processes CLI events (e.g., `thinking`, `tool_use`) using `process_parsed_cli_event` to generate user-facing status updates [tests/messaging/test_handler_markdown_and_status_edges.py:8]().

For details, see [Message Handler & Processing Pipeline](#6.1).

**Sources:** [src/free_claude_code/messaging/workflow.py:117-142](), [src/free_claude_code/messaging/command_dispatcher.py:1-12](), [src/free_claude_code/messaging/node_runner.py:32-60]()

---

## Tree-Based Conversation Model

To support complex interactions like branching conversations, the system uses a tree-based model.
- **`MessageTree` & `MessageNode`:** Every interaction is stored as a node. A reply to a previous message forks the conversation from that specific point in the history [src/free_claude_code/messaging/trees/node.py:18-35](), [src/free_claude_code/messaging/trees/runtime.py:11]().
- **`MessageState`:** Nodes transition through `PENDING`, `IN_PROGRESS`, `COMPLETED`, or `ERROR` [src/free_claude_code/messaging/trees/node.py:7-15]().
- **Session Persistence:** The `SessionStore` [src/free_claude_code/messaging/session.py:8]() serializes these trees to `sessions.json`, allowing the bot to resume conversations across restarts [tests/messaging/test_restart_reply_restore.py:8-12]().

For details, see [Tree-Based Conversation Model](#6.2).

**Sources:** [src/free_claude_code/messaging/trees/node.py:7-35](), [src/free_claude_code/messaging/session.py:8-23](), [src/free_claude_code/messaging/trees/manager.py:28-40]()

---

## Discord & Telegram Platform Adapters

The system abstracts platform differences through the `MessagingRuntime` and `OutboundMessenger` protocols [src/free_claude_code/messaging/platforms/ports.py:14-63]().
- **Adapters:** `TelegramRuntime` handles the `python-telegram-bot` SDK lifecycle and inbound event handoff [src/free_claude_code/messaging/platforms/telegram.py:43-85]().
- **Components:** Platforms are bundled into `MessagingPlatformComponents` containing the runtime, outbound messenger, and optional voice cancellation handlers [src/free_claude_code/messaging/platforms/ports.py:92-99]().

For details, see [Discord & Telegram Platform Adapters](#6.3).

**Sources:** [src/free_claude_code/messaging/platforms/ports.py:14-99](), [src/free_claude_code/messaging/platforms/telegram.py:43-85]()

---

## Messaging Rate Limiter & Transcript Rendering

Messaging platforms impose strict rate limits. The integration layer includes a `MessagingRateLimiter` to prevent API exhaustion.
- **Task Compaction:** The `TranscriptBuffer` accumulates small CLI text chunks into larger platform messages.
- **Limiting:** The `MessagingRateLimiter` provides sliding-window protection and fire-and-forget task management [src/free_claude_code/messaging/platforms/telegram.py:74-77]().
- **Formatting:** Platform-specific rendering, such as `render_markdown_to_mdv2` for Telegram, ensures output complies with platform markdown quirks [tests/messaging/test_handler_markdown_and_status_edges.py:9-12]().

For details, see [Rate Limiting, Delivery Failures & Transcript Rendering](#6.4).

**Sources:** [src/free_claude_code/messaging/platforms/telegram.py:74-77](), [tests/messaging/test_handler_markdown_and_status_edges.py:9-12]()

---

## Voice Note Transcription

The integration supports voice-controlled coding by transcribing audio attachments.
- **Pipeline:** When a voice note is received, the `VoiceNoteFlow` [src/free_claude_code/messaging/platforms/telegram.py:78-82]() manages the transcription process.
- **Cancellation:** The `VoiceCancellation` protocol allows the system to stop active transcriptions if a `/stop` command is issued [src/free_claude_code/messaging/platforms/ports.py:73-89]().
- **Transcriber:** Transcription is performed by a `Transcriber` implementation, which may use local Whisper or remote NIM Riva [src/free_claude_code/messaging/platforms/telegram.py:18]().

For details, see [Voice Note Transcription](#6.5).

**Sources:** [src/free_claude_code/messaging/platforms/ports.py:73-89](), [src/free_claude_code/messaging/platforms/telegram.py:78-85](), [src/free_claude_code/messaging/platforms/telegram.py:86-104]()

---

### Integration Entity Map

The following diagram maps the logical messaging components to their concrete implementation classes.

```mermaid
classDiagram
    class MessagingRuntime {
        <<Protocol>>
        +start()
        +quiesce()
        +on_message(handler)
    }
    class MessagingWorkflow {
        -TreeQueueManager _tree_queue
        -SessionStore session_store
        +handle_message(IncomingMessage)
        +restore()
    }
    class TreeQueueManager {
        -dict _trees
        +admit(IncomingMessage)
        +complete_claim(NodeClaim)
        +cancel_node(scope, node_id)
    }
    class SessionStore {
        -str storage_path
        +save_tree_snapshot(TreeSnapshot)
        +load_conversation_snapshot()
    }
    class IncomingMessage {
        +str text
        +str chat_id
        +str platform
        +is_reply()
    }

    MessagingRuntime <|-- TelegramRuntime : [messaging/platforms/telegram.py]
    MessagingWorkflow --> MessagingRuntime : uses
    MessagingWorkflow --> TreeQueueManager : manages [messaging/trees/manager.py]
    MessagingWorkflow --> SessionStore : persists [messaging/session.py]
    TreeQueueManager --> MessageTree : contains [messaging/trees/runtime.py]
    MessagingRuntime ..> IncomingMessage : produces [messaging/models.py]
```
**Sources:** [src/free_claude_code/messaging/platforms/ports.py:14-30](), [src/free_claude_code/messaging/workflow.py:88-143](), [src/free_claude_code/messaging/session.py:8-23](), [src/free_claude_code/messaging/trees/manager.py:28-40](), [src/free_claude_code/messaging/models.py:9-32]()

---


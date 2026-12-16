<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 3 Message Processing Pipeline · fetched 2026-11-19 -->

# Message Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/computer/booters/shipyard_search_file_util.py](astrbot/core/computer/booters/shipyard_search_file_util.py)
- [astrbot/core/pipeline/scheduler.py](astrbot/core/pipeline/scheduler.py)
- [astrbot/core/pipeline/stage.py](astrbot/core/pipeline/stage.py)
- [astrbot/core/utils/http_ssl.py](astrbot/core/utils/http_ssl.py)
- [astrbot/core/utils/llm_metadata.py](astrbot/core/utils/llm_metadata.py)
- [astrbot/utils/__init__.py](astrbot/utils/__init__.py)
- [astrbot/utils/http_ssl_common.py](astrbot/utils/http_ssl_common.py)

</details>



The Message Processing Pipeline is the core message handling subsystem in AstrBot that processes all incoming messages through a series of ordered stages. This pipeline transforms platform-specific messages into a unified format, applies security and filtering, invokes the AI agent, decorates responses, and dispatches them back to users.

For information about platform adapters that feed messages into the pipeline, see [Platform Adapters](#4). For details about the AI agent execution within the `ProcessStage`, see [Agent System and Tool Execution](#6).

## Overview and Scope

The message processing pipeline operates on `AstrMessageEvent` objects, which are created by platform adapters from platform-specific messages. The pipeline is managed by the `PipelineScheduler`, which ensures stages are executed in an ordered sequence defined by `STAGES_ORDER` [astrbot/core/pipeline/scheduler.py:18-25](). It implements an "onion model" using asynchronous generators, allowing stages to perform both pre-processing and post-processing (after subsequent stages have yielded) [astrbot/core/pipeline/scheduler.py:51-70]().

The pipeline ensures that message components like `Plain`, `Image`, and `Record` are correctly handled and that temporary resources are cleaned up after the event lifecycle finishes via `event.cleanup_temporary_local_files()` [astrbot/core/pipeline/scheduler.py:99-99]().

**Sources:**
- [astrbot/core/pipeline/scheduler.py:18-100]()
- [astrbot/core/pipeline/stage.py:19-45]()
- [astrbot/core/platform/astr_message_event.py:37-97]()

## Message Data Structures

### AstrBotMessage: Platform-Agnostic Message Representation

The `AstrBotMessage` class represents a normalized message format that abstracts platform-specific differences. Platform adapters convert their native message formats into this structure [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141]().

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `sender` | `MessageMember` | User who sent the message (user_id, nickname) [astrbot/core/platform/astrbot_message.py:25-25]() |
| `session_id` | `str` | Session identifier for routing [astrbot/core/platform/astrbot_message.py:28-28]() |
| `message` | `list[BaseMessageComponent]` | Ordered list of components (Plain, Image, Face, etc.) [astrbot/core/platform/astrbot_message.py:31-31]() |
| `type` | `MessageType` | Message type (GROUP, FRIEND, etc.) [astrbot/core/platform/astrbot_message.py:27-27]() |

**Diagram: Message Normalization Entity Space**

```mermaid
graph TB
    subgraph "Platform Layer"
        Raw["RawMessage (OneBot v11)"]
        Adapter["AiocqhttpAdapter"]
    end
    
    subgraph "Core Entity Space"
        ABM["AstrBotMessage"]
        Sender["sender: MessageMember"]
        Components["message: list[BaseMessageComponent]"]
    end

    subgraph "Pipeline Layer"
        AME["AstrMessageEvent"]
        Context["PipelineContext"]
    end
    
    Raw --> Adapter
    Adapter -- "convert_message()" --> ABM [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141]
    ABM --> AME
    AME -- "carried by" --> Context
    AME --> Sender
    AME --> Components
```
**Sources:**
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141]()
- [astrbot/core/platform/astr_message_event.py:38-50]()
- [astrbot/core/message/components.py:46-70]()

### AstrMessageEvent: Pipeline Event Object

`AstrMessageEvent` wraps `AstrBotMessage` with pipeline-specific state and methods. It is the primary object passed between stages [astrbot/core/pipeline/scheduler.py:44-49]().

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `unified_msg_origin` | `str` | Unique session string: `platform_name:message_type:session_id` [astrbot/core/platform/astr_message_event.py:106-108]() |
| `session` | `MessageSession` | Contains platform ID, message type, and session ID [astrbot/core/platform/astr_message_event.py:70-74]() |
| `trace` | `TraceSpan` | Used for recording event processing diagnostics [astrbot/core/platform/astr_message_event.py:82-90]() |

For details, see [Message Data Structures](#3.1).

**Sources:**
- [astrbot/core/platform/astr_message_event.py:37-108]()
- [astrbot/core/pipeline/scheduler.py:44-49]()

## Pipeline Stage Architecture

### Stage Registration and Ordering

Pipeline stages are Python classes inheriting from the `Stage` base class and registered via the `@register_stage` decorator [astrbot/core/pipeline/stage.py:13-16](). The `PipelineScheduler` initializes these stages and sorts them according to a predefined order [astrbot/core/pipeline/scheduler.py:23-34]().

**Diagram: Pipeline Stage Architecture and Scheduler**

```mermaid
sequenceDiagram
    participant AD as PlatformAdapter
    participant PS as PipelineScheduler
    participant ST as Stage
    participant MA as ProcessStage

    AD->>PS: execute(AstrMessageEvent) [astrbot/core/pipeline/scheduler.py:82-91]
    PS->>ST: initialize(PipelineContext) [astrbot/core/pipeline/scheduler.py:31-34]
    PS->>ST: _process_stages(event) [astrbot/core/pipeline/scheduler.py:36-74]
    ST->>MA: process(event) [astrbot/core/pipeline/stage.py:33-45]
    MA->>ST: Yield/Return Result
    Note over ST: ResultDecorateStage (TTS/T2I/Segmentation)
    Note over ST: RespondStage (Validation/Send)
    ST->>AD: event.send()
```
**Sources:**
- [astrbot/core/pipeline/stage.py:10-45]()
- [astrbot/core/pipeline/scheduler.py:18-100]()
- [astrbot/core/pipeline/stage_order.py:15-15]()

For details, see [Pipeline Stage Architecture](#3.2).

## Security and Filtering Stages

These stages are responsible for initial checks and filtering of incoming messages.

- **WhitelistCheckStage**: Verifies if the sender or group is allowed to interact with the bot.
- **RateLimitStage**: Implements a Fixed Window algorithm to stall or discard requests exceeding configured limits.
- **ContentSafetyCheckStage**: Filters inbound and outbound text for inappropriate content [astrbot/core/pipeline/result_decorate/stage.py:139-157]().
- **WakingCheckStage**: Detects if the bot should "wake up" based on mentions or keywords [astrbot/core/platform/astr_message_event.py:53-56]().

For details, see [Security and Filtering Stages](#3.3).

**Sources:**
- [astrbot/core/pipeline/result_decorate/stage.py:139-157]()
- [astrbot/core/platform/astr_message_event.py:53-56]()

## Main Agent Processing Stage

The `ProcessStage` orchestrates the execution of the AI agent or plugin-specific handlers. It manages `StarRequestSubStage` for plugin commands and `AgentRequestSubStage` for LLM interaction [astrbot/core/pipeline/process_stage/stage.py:20-27]().

If a plugin handler is activated, it executes first; otherwise, it defaults to the main AI agent if the message is a wake command and no prior sending operation occurred [astrbot/core/pipeline/process_stage/stage.py:33-66]().

For details, see [Main Agent Processing Stage](#3.4).

**Sources:**
- [astrbot/core/pipeline/process_stage/stage.py:14-66]()
- [astrbot/core/message/message_event_result.py:208-222]()

## Result Decoration Stage

The `ResultDecorateStage` transforms the agent's output into final message components [astrbot/core/pipeline/result_decorate/stage.py:21-22]().

- **TTS Conversion**: Converts text responses into audio components based on `tts_trigger_probability` [astrbot/core/pipeline/result_decorate/stage.py:46-56]().
- **T2I (Text-to-Image)**: Converts long text to images if text length exceeds `t2i_word_threshold` [astrbot/core/pipeline/result_decorate/stage.py:32-37]().
- **Segmented Reply**: Splits long responses into smaller chunks based on regex or split words [astrbot/core/pipeline/result_decorate/stage.py:58-88]().

For details, see [Result Decoration Stage](#3.5).

**Sources:**
- [astrbot/core/pipeline/result_decorate/stage.py:21-124]()

## Response Stage and Message Sending

The `RespondStage` performs final validation and dispatches messages to the platform [astrbot/core/pipeline/respond/stage.py:18-19]().

### Sending Logic
- **Validation**: Uses `_component_validators` to ensure components like `Plain`, `Image`, and `Record` have valid data before sending [astrbot/core/pipeline/respond/stage.py:21-50]().
- **Platform Dispatch**: Calls `event.send()` which triggers platform-specific methods (e.g., `AiocqhttpMessageEvent.send`) [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:183-197]().
- **Streaming**: Supports real-time streaming via `send_streaming`. Platforms like `QQOfficialMessageEvent` implement complex throttle logic and payload state management (e.g., state=1 for intermediate, state=10 for finish) [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py:115-186]().

For details, see [Response Stage and Message Sending](#3.6).

**Sources:**
- [astrbot/core/pipeline/respond/stage.py:18-50]()
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:183-197]()
- [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py:115-186]()

---


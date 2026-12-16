<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · extra page Pipeline & Assistant APIs (SSE) · fetched 2026-11-12 -->

# Pipeline & Assistant APIs (SSE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/lib/api/ai-pipeline.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiChatStreamRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/PipelineRunStatusRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/RunningPipelineRunRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiStreamRedisService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventOutboxPublisher.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunQueryService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunRedisSignalService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PipelineCursorParser.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/RunCursor.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/controller/ai/AiPipelineSseControllerTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentOutboxMultiInstanceIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentReplayLiveIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentRunQueryServiceTests.java

</details>



## Purpose and Scope
This section covers the technical implementation of the durable AI pipeline and assistant APIs within the `ai-fusion-video` backend and frontend. It details the REST/SSE endpoints exposed by `AiPipelineController`, the real-time Server-Sent Events (SSE) streaming infrastructure powered by Redis (`AiStreamRedisService`, `AgentRunRedisSignalService`, and `AgentEventOutboxPublisher`), durable run cursors (`RunCursor`, `PipelineCursorParser`), event projection (`AgentRunQueryService`), and status/resume/confirmation semantics.

---

## 1. Controller Endpoints & Request Lifecycle (`AiPipelineController`)

The `AiPipelineController` class is mapped to `/api/ai/pipeline` and acts as the entry point for durable, user-authorized AI agent pipeline executions, stream reconnections, cancellations, and tool confirmations `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:37-42]`.

### Core Endpoints
* **`POST /api/ai/pipeline/run`**: Validates conversation authorization (`AgentRunQueryService.authorizeConversationForStart`), initiates a new pipeline execution via `AgentScopePipelineRunService.stream()`, and maps emitted events to SSE data blocks `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:52-62]`.
* **`POST /api/ai/pipeline/continue`**: Resumes a failed or cancelled pipeline for a given `conversationId` `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:64-71]`.
* **`POST /api/ai/pipeline/cancel`**: Resolves an authorized target run by `runId` or `conversationId` and invokes `CancellationCoordinator.cancel()` `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:73-84]`.
* **`POST /api/ai/pipeline/confirm`**: Submits user approval or rejection decisions for pending tool calls through `AgentConfirmationService` `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:86-93]`.
* **`POST /api/ai/pipeline/confirm/expire`**: Manually forces expiration on elapsed tool confirmations `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:95-103]`.
* **`GET /api/ai/pipeline/reconnect`**: Reconnects an active or paused stream, parsing the resume cursor from query parameters or the `Last-Event-ID` header, replaying historical events, and switching to live tailing `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:105-123]`.
* **`GET /api/ai/pipeline/status`**: Queries the runtime status and current sequence of a run `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:125-133]`.
* **`GET /api/ai/pipeline/running`**: Lists all currently running pipelines for the authenticated user `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:135-141]`.

```mermaid
sequenceDiagram
    participant Client as "Next.js Frontend"
    participant Ctrl as "AiPipelineController"
    participant Query as "AgentRunQueryService"
    participant RunSvc as "AgentScopePipelineRunService"
    
    Client->>Ctrl: POST /api/ai/pipeline/run
    Ctrl->>Query: authorizeConversationForStart(conversationId, userId)
    Query-->>Ctrl: Authorized
    Ctrl->>RunSvc: stream(request, userId)
    RunSvc-->>Ctrl: Flux<AiChatStreamRespVO>
    Ctrl-->>Client: Flux<ServerSentEvent<AiChatStreamRespVO>> (text/event-stream)
```
Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:37-147`

---

## 2. SSE Streaming & Redis Signals

To guarantee durability and support multi-instance horizontal scaling, the backend separates MySQL durable event journaling from Redis real-time distribution.

### Redis Signal Architecture
* **`AiStreamRedisService`**: Manages Redis Streams (`fv:ai:stream:*`) and pub/sub channels for run wakeup hints (`fv:ai:run:wakeup:*`) and cancellation signals (`fv:ai:run:cancel:*`) `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiStreamRedisService.java:46-51]`.
* **`AgentRunRedisSignalService`**: Wraps low-level Redis pub/sub operations, verifying sequence numbers and safe ASCII run identifiers before broadcasting wakeup events `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunRedisSignalService.java:13-77]`.
* **`AgentEventOutboxPublisher`**: Periodically or reactively claims committed outbox rows from MySQL (`agent_event`), publishes sequence numbers to Redis pub/sub channels, and marks rows as `PUBLISHED` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventOutboxPublisher.java:26-119]`.

```mermaid
graph TD
    subgraph "Database Layer"
        J[AgentEventJournal] -->|Writes Committed Event| DB[(MySQL agent_event)]
    end
    subgraph "Publisher Layer"
        DB -->|Pending Outbox Rows| OP[AgentEventOutboxPublisher]
        OP -->|Claim & Publish| RS[AgentRunRedisSignalService]
    end
    subgraph "Distribution Layer"
        RS -->|Pub/Sub Channel| RC[Redis Pub/Sub fv:ai:run:wakeup]
        RC -->|Wakeup Hint sequence| Client[SSE Reconnect / Live Stream Bridge]
    end
```
Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiStreamRedisService.java:41-143`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunRedisSignalService.java:13-77`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventOutboxPublisher.java:26-119`

---

## 3. Run Cursors, Replay, and Projection

When a client reconnects via `GET /api/ai/pipeline/reconnect`, the backend coordinates historical journal replay with live tailing `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:105-123]`.

### Key Components
* **`PipelineCursorParser`**: Parses and validates `afterSequence` query parameters and `Last-Event-ID` HTTP headers into a unified `RunCursor` object, preventing conflicting inputs `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:116-117]`.
* **`AgentRunReplayService`**: Fetches historical committed events from MySQL starting from `afterSequence` and transitions seamlessly into live Redis wakeup signals (`replayThenLive`) `[ai-fusion-video/src/main/java/com/stonewu/fusion/integration/AgentReplayLiveIT.java:117-123]`.
* **`AgentRunQueryService`**: Projects raw database events and journal deltas into structured API wire format objects (`AiChatStreamRespVO`) `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunQueryService.java:36-121]`.

```mermaid
sequenceDiagram
    participant Client as "Next.js Frontend"
    participant Ctrl as "AiPipelineController"
    participant Parser as "PipelineCursorParser"
    participant Replay as "AgentRunReplayService"
    participant Query as "AgentRunQueryService"

    Client->>Ctrl: GET /api/ai/pipeline/reconnect (Last-Event-ID: run-1:7)
    Ctrl->>Parser: parse("run-1", null, "run-1:7")
    Parser-->>Ctrl: RunCursor(runId="run-1", afterSequence=7)
    Ctrl->>Replay: replayThenLive("run-1", 7)
    Replay-->>Ctrl: Flux<CommittedAgentEvent>
    Ctrl->>Query: project(run, event)
    Query-->>Ctrl: AiChatStreamRespVO
    Ctrl-->>Client: SSE stream (id: run-1:8, event: pipeline-event, data: ...)
```
Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:105-123`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunQueryService.java:36-121`, `ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentReplayLiveIT.java:117-123`

---

## 4. Status, Resume, and Tool Confirmation Semantics

Pipeline executions can enter waiting states—specifically when encountering tool calls requiring human-in-the-loop validation (`USER_CONFIRMATION_REQUIRED`) `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiChatStreamRespVO.java:93-97]`.

### Semantics & State Flow
* **Status Query (`PipelineRunStatusRespVO`)**: Reports whether a run is `RUNNING`, `WAITING_CONFIRMATION`, `COMPLETED`, `FAILED`, or `CANCELLED` `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/PipelineRunStatusRespVO.java]`.
* **Tool Confirmation (`ToolConfirmationReqVO`)**: When tools require approval, the run pauses until `AiPipelineController.confirm()` processes user decisions `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:86-93]`.
* **Expiration Handling**: `AgentConfirmationExpiryCoordinator` tracks timeouts on pending tool confirmations, automatically expiring un-responded actions when thresholds are crossed `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:95-103]`.
* **Frontend Handling (`ai-pipeline.ts`)**: The Next.js client parses incoming SSE chunks, verifies schema version `1`, validates event IDs in the format `runId:sequence`, and manages stream reconnection loops `[ai-fusion-video-web/lib/api/ai-pipeline.ts:46-224]`.

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:86-133`, `ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiChatStreamRespVO.java:93-107`, `ai-fusion-video-web/lib/api/ai-pipeline.ts:46-224`

---


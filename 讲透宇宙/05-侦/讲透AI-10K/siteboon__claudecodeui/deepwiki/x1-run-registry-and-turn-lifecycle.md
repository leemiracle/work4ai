<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · extra page Run Registry and Turn Lifecycle · fetched 2026-11-19 -->

# Run Registry and Turn Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/tests/claude-background-work.test.ts](server/modules/providers/tests/claude-background-work.test.ts)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/index.ts](server/modules/websocket/index.ts)
- [server/modules/websocket/services/chat-run-registry.service.ts](server/modules/websocket/services/chat-run-registry.service.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-run-registry.test.ts](server/modules/websocket/tests/chat-run-registry.test.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)

</details>



## Purpose and scope

`chatRunRegistry` is the in-memory coordination point for live chat runs keyed by stable app session ID. This page covers run admission and ownership, event sequencing and replay buffering, completion and settlement notifications, detached turns, and how background work can continue after a turn completes. The available implementation excerpt shows the registry’s state and event-recording logic through `decorateAndRecordEvent`; behavior beyond that excerpt is described only where the supplied architecture documentation or other supplied files establish it. [server/modules/websocket/services/chat-run-registry.service.ts:10-25]() [docs/architecture/01-websocket-transport.md:19-23]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:10-25](), [docs/architecture/01-websocket-transport.md:19-23]()

## Core model: a server-owned run for an app session

A `ChatRun` represents one provider run associated with an `appSessionId`. It stores the provider, the provider-native session ID when known, a `running` or `completed` status, a monotonically increasing sequence number, buffered normalized events, a `ChatSessionWriter`, and start/completion timestamps. The registry’s `runs` map is keyed by app session ID and is documented as the in-memory source of truth used by the chat handler, abort path, and subscribe path. [server/modules/websocket/services/chat-run-registry.service.ts:10-36] [server/modules/websocket/services/chat-run-registry.service.ts:53-60]()

The app session ID is the stable identifier used on the wire. The provider-native ID is captured separately for provider operations and for persisting the mapping needed by history and resume. The gateway resolves the session row from the database rather than trusting provider identity supplied by the client. [server/modules/websocket/services/chat-run-registry.service.ts:16-18] [server/modules/websocket/services/chat-run-registry.service.ts:172-178] [server/modules/websocket/services/chat-websocket.service.ts:158-175]() The architecture documentation states the same boundary: the client supplies a session ID and prompt, while provider, project path, and provider-native session ID come from the database. [docs/architecture/01-websocket-transport.md:19-23]()

A run belongs to the server, not to the socket that initiated it. The architecture documentation explicitly distinguishes closing a tab—which detaches a listener—from cancelling the run, and allows a run to have multiple viewers or no audience. [docs/architecture/01-websocket-transport.md:39-44]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:10-36](), [server/modules/websocket/services/chat-run-registry.service.ts:53-60](), [server/modules/websocket/services/chat-run-registry.service.ts:172-178](), [server/modules/websocket/services/chat-websocket.service.ts:158-175](), [docs/architecture/01-websocket-transport.md:19-23](), [docs/architecture/01-websocket-transport.md:39-44]()

### Natural-language to code-entity map

This map links the lifecycle concepts to the names used in the implementation and architecture documentation. [server/modules/websocket/services/chat-run-registry.service.ts:10-36] [server/modules/websocket/services/chat-websocket.service.ts:158-175] [server/modules/websocket/index.ts:8-11] [docs/architecture/01-websocket-transport.md:64-81]()

**Diagram: Chat lifecycle concepts and implementation entities**

```mermaid
flowchart LR
    Admission["Run admission"] --> Gateway["handleChatSend"]
    Gateway --> Dispatch["dispatchRun"]
    Dispatch --> Registry["chatRunRegistry"]
    Registry --> Run["ChatRun"]
    Run --> Writer["ChatSessionWriter"]
    Writer --> Runtime["ProviderRuntimeGateway.run"]
    Runtime --> Events["NormalizedMessage events"]
    Events --> Decorator["decorateAndRecordEvent"]
    Decorator --> Buffer["ChatRun.events"]
    Buffer --> Replay["chat.subscribe replay"]
    Decorator --> Complete["kind complete"]
    Complete --> Settled["onRunSettled"]
    Settled --> Queue["queued-message dispatcher"]
    Detached["Scheduled-message trigger"] --> DetachedRun["runDetachedChatTurn"]
    DetachedRun --> Dispatch
```

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:10-36](), [server/modules/websocket/services/chat-run-registry.service.ts:93-153](), [server/modules/websocket/services/chat-websocket.service.ts:158-175](), [server/modules/websocket/index.ts:8-11](), [docs/architecture/01-websocket-transport.md:64-81]()

## Admission and dispatch

For `chat.send`, `handleChatSend` resolves a send target and then calls `dispatchRun` with the resolved app session ID, database session row, input data, and runtime dependency. The shared `resolveSendTarget` front half is also used by `chat.edit-send`; it requires a nonempty session ID and looks up the session in `sessionsDb`. [server/modules/websocket/services/chat-websocket.service.ts:158-200]()

The gateway’s `ProviderRuntimeGateway` contract centralizes provider execution. Its `run` method takes a provider, command, options, and `ProviderRuntimeWriter`; the same contract exposes abort, steering, background-task stopping, and a background-work check. [server/modules/websocket/services/chat-websocket.service.ts:76-93]() At the provider-adapter level, `IProviderRuntime.run` accepts a command, options, writer, and runtime context. [server/shared/interfaces.ts:30-44]()

The registry excerpt identifies `runs` as the single in-memory source of truth for whether something is running for a session, and its `status` field as preventing duplicate sends into that session. The implementation lines that perform admission and construct a `ChatRun` are outside the supplied registry excerpt, so this page does not infer their exact method names or branching details. [server/modules/websocket/services/chat-run-registry.service.ts:19-24] [server/modules/websocket/services/chat-run-registry.service.ts:53-60]()

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-93](), [server/modules/websocket/services/chat-websocket.service.ts:158-200](), [server/modules/providers/tests/claude-runtime-hold.test.ts:84-105](), [server/shared/interfaces.ts:30-44](), [server/modules/websocket/services/chat-run-registry.service.ts:19-24](), [server/modules/websocket/services/chat-run-registry.service.ts:53-60]()

## Event sequencing, buffering, and replay

`decorateAndRecordEvent` performs the registry’s per-event lifecycle work. It drops a `complete` event if the run is already completed, increments `lastSeq`, remaps the outbound `sessionId` to the app session ID, and stamps the event with the new `seq`. [server/modules/websocket/services/chat-run-registry.service.ts:93-118]()

For a terminal `complete`, the function also sets `actualSessionId` to the app session ID, marks the run completed, records `completedAt`, schedules eviction, and notifies settled listeners. The outbound event is then appended to `run.events`. [server/modules/websocket/services/chat-run-registry.service.ts:120-130]() If the buffer exceeds `MAX_BUFFERED_EVENTS_PER_RUN`—5,000 events—the oldest entries are removed. [server/modules/websocket/services/chat-run-registry.service.ts:46-51] [server/modules/websocket/services/chat-run-registry.service.ts:130-134]()

Replay is driven by the client’s highest observed `seq`. `useChatRealtimeHandlers` updates `lastSeqRef` for each sequenced event, and its documentation says `chat.subscribe` sends that value as `lastSeq` so the server can replay events the client missed. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:31-38] [src/modules/chat/hooks/useChatRealtimeHandlers.ts:123-132]() The architecture documentation describes the protocol as sending a `chat.subscribe` with the highest observed sequence, receiving an authoritative acknowledgement, and then receiving missed frames. [docs/architecture/01-websocket-transport.md:45-51]()

The registry retains completed runs for five minutes to cover the gap before a client refreshes transcript history over REST. The retention timer is tied to the specific `ChatRun` object; it checks that the map still points to that run and that it remains completed before acting. If the provider runtime reports background work for the session, the timer re-arms rather than evicting the run. [server/modules/websocket/services/chat-run-registry.service.ts:38-43] [server/modules/websocket/services/chat-run-registry.service.ts:63-90]()

**Diagram: Live event sequencing and catch-up**

```mermaid
sequenceDiagram
    participant Runtime as "Provider runtime"
    participant Writer as "ChatSessionWriter"
    participant Registry as "chatRunRegistry"
    participant Client as "WebSocket client"
    Runtime->>Writer: "send NormalizedMessage"
    Writer->>Registry: "record run event"
    Registry->>Registry: "decorateAndRecordEvent"
    Registry->>Registry: "increment lastSeq and buffer event"
    Registry-->>Client: "outbound event with app sessionId and seq"
    Client->>Client: "update lastSeqRef"
    Note over Client,Registry: "After reconnect, client subscribes with lastSeq"
    Client->>Registry: "chat.subscribe with lastSeq"
    Registry-->>Client: "acknowledgement and missed buffered events"
```

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:93-135](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:31-38](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:123-132](), [docs/architecture/01-websocket-transport.md:45-51]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:38-51](), [server/modules/websocket/services/chat-run-registry.service.ts:63-90](), [server/modules/websocket/services/chat-run-registry.service.ts:93-135](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:31-38](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:123-132](), [docs/architecture/01-websocket-transport.md:45-51]()

## Completion and settlement

The registry enforces an exactly-one-`complete` contract. If a run has already completed, a later `complete` is dropped; this covers the case where the chat handler emits completion on abort and the stopped runtime later emits its own completion. [server/modules/websocket/services/chat-run-registry.service.ts:103-110]() The architecture documentation also distinguishes `error` from `complete`: provider errors can occur mid-run, while only `complete` ends the run and clears processing state. [docs/architecture/01-websocket-transport.md:47-51]()

`onRunSettled(listener)` registers a listener and returns an unsubscribe function. When a run reaches terminal completion, `notifyRunSettled` queues each listener on a microtask, checks that it remains subscribed, and catches listener exceptions so they cannot disrupt the event that settled the run. [server/modules/websocket/services/chat-run-registry.service.ts:138-170]()

The registry comments identify the queued-message dispatcher as a consumer of settlement notifications: a message queued during a turn can be sent when that turn ends rather than waiting for the next poll. The websocket module exports both `chatRunRegistry` and `onRunSettled` for consumers. [server/modules/websocket/services/chat-run-registry.service.ts:138-153] [server/modules/websocket/index.ts:1-3]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:103-110](), [server/modules/websocket/services/chat-run-registry.service.ts:120-128](), [server/modules/websocket/services/chat-run-registry.service.ts:138-170](), [server/modules/websocket/index.ts:1-3](), [docs/architecture/01-websocket-transport.md:47-51]()

## Detached turns

`runDetachedChatTurn` is exported from the websocket module for the scheduled-messages module to start a turn from a timer, without a socket to stream to or report errors on. [server/modules/websocket/index.ts:8-11]() This is consistent with the server-owned run model: a run can start without an audience and does not depend on the initiating socket staying connected. [docs/architecture/01-websocket-transport.md:19-23] [docs/architecture/01-websocket-transport.md:39-44]()

The supplied implementation excerpt does not include the body of `runDetachedChatTurn`; therefore its exact arguments, run-registration sequence, and error-handling behavior are not specified here. The codebase exposes it as a websocket-module API for the scheduled-messages module. [server/modules/websocket/index.ts:8-11]()

**Diagram: Detached scheduled turn in code-entity terms**

```mermaid
flowchart LR
    Timer["Scheduled-message timer"] --> Caller["scheduled-messages module"]
    Caller --> Export["server/modules/websocket/index.ts"]
    Export --> Detached["runDetachedChatTurn"]
    Detached --> Registry["chatRunRegistry"]
    Detached --> Runtime["ProviderRuntimeGateway"]
    Runtime --> Writer["ChatSessionWriter"]
    Writer --> Events["NormalizedMessage events"]
    Events --> Registry
```

Sources: [server/modules/websocket/index.ts:8-11](), [server/modules/websocket/services/chat-run-registry.service.ts:10-36](), [server/modules/websocket/services/chat-websocket.service.ts:76-93](), [docs/architecture/01-websocket-transport.md:19-23]()

Sources: [server/modules/websocket/index.ts:8-11](), [server/modules/websocket/services/chat-run-registry.service.ts:10-36](), [server/modules/websocket/services/chat-websocket.service.ts:76-93](), [docs/architecture/01-websocket-transport.md:19-23]()

## Background work outliving a turn

A provider runtime may keep background work alive after the chat turn itself has completed. The runtime contract allows implementations to report sessions with outstanding work through `listBackgroundWork`, and to stop one task through `stopBackgroundTask`. [server/shared/interfaces.ts:45-58]() The websocket gateway exposes `hasBackgroundWork(sessionId)` and `stopBackgroundTask(...)` on its runtime interface. [server/modules/websocket/services/chat-websocket.service.ts:85-93]()

The registry’s `retainCompletedRun` callback is intended to connect this runtime state to event delivery. When background work remains, the completed run stays registered so its writer can continue sending live events and new subscribers can attach to it; eviction is retried while the callback remains true. [server/modules/websocket/services/chat-run-registry.service.ts:63-90]() This separates *turn completion*—the client-facing terminal `complete` event—from *runtime lifetime*, which may continue while agents, workflows, or commands are active. [server/modules/websocket/services/chat-run-registry.service.ts:63-68] [server/modules/providers/tests/claude-runtime-hold.test.ts:140-152]()

On the client, `useChatRealtimeHandlers` handles completion by deriving remaining background tasks from the session’s stored messages and reporting them through `onSessionBackground`; when no tasks remain, the session can be marked idle. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]() The supplied test demonstrates a workflow launch followed by `complete`: the session remains background work until a task notification settles the task, after which the client reports an empty task set and synchronizes the session. [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-123]()

The Claude runtime hold test demonstrates the runtime-side distinction: after a `complete` event, `listClaudeSDKBackgroundWork()` still reports the task and the CLI’s input stream remains held; stopping the outstanding task is handled separately. [server/modules/providers/tests/claude-runtime-hold.test.ts:140-157]() The provider interface specifies that stopping a task returns `false` when the session does not have that live task, while a rejected stop can be reported as `TASK_STOP_FAILED`. [server/shared/interfaces.ts:53-58]()

**Diagram: Turn completion versus background-task settlement**

```mermaid
stateDiagram-v2
    [*] --> TurnRunning
    TurnRunning --> TurnComplete: "kind complete"
    TurnComplete --> BackgroundWorkRetained: "runtime reports outstanding tasks"
    TurnComplete --> Idle: "no outstanding tasks"
    BackgroundWorkRetained --> BackgroundWorkRetained: "task_status progress"
    BackgroundWorkRetained --> Idle: "task_status notification settles final task"
    BackgroundWorkRetained --> Idle: "task stopped or otherwise settled"
```

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:120-128](), [server/modules/websocket/services/chat-run-registry.service.ts:63-90](), [server/shared/interfaces.ts:45-58](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](), [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-123](), [server/modules/providers/tests/claude-runtime-hold.test.ts:140-157]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:63-90](), [server/shared/interfaces.ts:45-58](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](), [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-123](), [server/modules/providers/tests/claude-runtime-hold.test.ts:140-157]()

### Stopping background tasks

The websocket gateway’s stop operation is scoped by provider, app session ID, and task ID. [server/modules/websocket/services/chat-websocket.service.ts:85-93]() The supplied stop-task tests establish that the provider is resolved from the session row, not from the client frame; a missing task ID is rejected before reaching the runtime, an unknown task produces `NO_SUCH_TASK`, and a failed stop produces `TASK_STOP_FAILED`. [server/modules/websocket/tests/chat-stop-task.test.ts:87-143]()

The client’s `BackgroundTasksStrip` presents running tasks and sends stop requests through the chat websocket; its props include the session ID and websocket send function. [src/modules/chat/transcript/BackgroundTasksStrip.tsx:18-40] [src/modules/chat/transcript/BackgroundTasksStrip.tsx:100-119]() The strip combines running launches derived from loaded transcript messages with tasks reported by the activity map, allowing tasks to remain visible even when their launch row is not loaded. [src/modules/chat/transcript/BackgroundTasksStrip.tsx:18-27] [src/modules/chat/transcript/BackgroundTasksStrip.tsx:106-119]()

Sources: [server/modules/websocket/services/chat-websocket.service.ts:85-93](), [server/modules/websocket/tests/chat-stop-task.test.ts:87-143](), [src/modules/chat/transcript/BackgroundTasksStrip.tsx:18-40](), [src/modules/chat/transcript/BackgroundTasksStrip.tsx:100-119]()

## Lifecycle invariants

- The registry keys runs by app session ID, while retaining the provider-native session ID separately for runtime addressing and history/resume mapping. [server/modules/websocket/services/chat-run-registry.service.ts:16-18] [server/modules/websocket/services/chat-run-registry.service.ts:26-36] [server/modules/websocket/services/chat-run-registry.service.ts:172-178]()
- Each recorded live event receives the next per-run `seq` and enters the replay buffer; the buffer is capped at 5,000 events. [server/modules/websocket/services/chat-run-registry.service.ts:93-135]()
- `complete` is terminal for the turn and is emitted at most once by the registry; `error` is not the terminal completion signal. [server/modules/websocket/services/chat-run-registry.service.ts:103-110]() [docs/architecture/01-websocket-transport.md:47-51]()
- A completed run is normally retained for five minutes, but remains available while the runtime reports background work for its session. [server/modules/websocket/services/chat-run-registry.service.ts:38-43] [server/modules/websocket/services/chat-run-registry.service.ts:63-90]()
- Socket disconnection detaches a viewer; it does not cancel the server-owned run. [docs/architecture/01-websocket-transport.md:39-44]()
- `onRunSettled` runs listeners asynchronously and isolates listener failures from the event that completed the run. [server/modules/websocket/services/chat-run-registry.service.ts:138-170]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:16-18](), [server/modules/websocket/services/chat-run-registry.service.ts:26-36](), [server/modules/websocket/services/chat-run-registry.service.ts:38-43](), [server/modules/websocket/services/chat-run-registry.service.ts:63-90](), [server/modules/websocket/services/chat-run-registry.service.ts:93-135](), [server/modules/websocket/services/chat-run-registry.service.ts:138-170](), [docs/architecture/01-websocket-transport.md:39-51]()

---


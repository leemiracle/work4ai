<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · extra page Steering, Side Questions and Background Tasks · fetched 2026-11-19 -->

# Steering, Side Questions and Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/index.ts](server/modules/providers/index.ts)
- [server/modules/providers/list/claude/claude-side-question.provider.ts](server/modules/providers/list/claude/claude-side-question.provider.ts)
- [server/modules/providers/list/codex/codex-app-server.client.ts](server/modules/providers/list/codex/codex-app-server.client.ts)
- [server/modules/providers/list/opencode/opencode-runtime.provider.ts](server/modules/providers/list/opencode/opencode-runtime.provider.ts)
- [server/modules/providers/services/provider-capabilities.service.ts](server/modules/providers/services/provider-capabilities.service.ts)
- [server/modules/providers/services/provider-runtime.service.ts](server/modules/providers/services/provider-runtime.service.ts)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/codex-side-question.test.ts](server/modules/providers/tests/codex-side-question.test.ts)
- [server/modules/providers/tests/fixtures/fake-opencode-serve.ts](server/modules/providers/tests/fixtures/fake-opencode-serve.ts)
- [server/modules/providers/tests/opencode-side-question.test.ts](server/modules/providers/tests/opencode-side-question.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [server/shared/utils.ts](server/shared/utils.ts)
- [src/modules/chat/ChatInterface.tsx](src/modules/chat/ChatInterface.tsx)
- [src/modules/chat/composer/BackgroundSendDialog.tsx](src/modules/chat/composer/BackgroundSendDialog.tsx)
- [src/modules/chat/composer/ChatComposer.tsx](src/modules/chat/composer/ChatComposer.tsx)
- [src/modules/chat/hooks/useChatComposerState.ts](src/modules/chat/hooks/useChatComposerState.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundSendDialog.test.tsx](src/modules/chat/tests/backgroundSendDialog.test.tsx)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/tests/composerSendCleanupScope.test.ts](src/modules/chat/tests/composerSendCleanupScope.test.ts)
- [src/modules/chat/tests/composerSendOverBackgroundWork.test.ts](src/modules/chat/tests/composerSendOverBackgroundWork.test.ts)
- [src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx](src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)

</details>



## Purpose and scope

This page explains three ways to handle work around a chat turn: steering a message into a turn that is already running, asking a side question without replacing that turn, and tracking or stopping work that continues after the turn completes. It covers the composer-to-WebSocket flow, the provider runtime contract, capability gating, and the frontend’s background-activity state. [src/modules/chat/hooks/useChatComposerState.ts:36-76](); [server/shared/interfaces.ts:30-81](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]()

Sources: [src/modules/chat/hooks/useChatComposerState.ts:36-76](); [server/shared/interfaces.ts:30-81](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]()

## Concepts and boundaries

| Concept | Meaning in this flow |
| --- | --- |
| **Steering** | Deliver a message to a running turn. The runtime may accept it for the model to read at its next tool-call boundary; if it cannot accept the message, the caller falls back to an ordinary new turn. [server/shared/interfaces.ts:73-81]() |
| **Side question** | Ask a question while a session is active using a provider-native fork when available, or a history-based fallback supplied by the provider runtime service. [server/shared/interfaces.ts:59-71]() |
| **Background task** | Work launched by a turn that remains outstanding after the turn’s `complete` event. The client can represent that session as background activity rather than idle. [server/shared/interfaces.ts:45-58](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:10-17]() |
| **Session fork** | A separate capability: materializing a transcript prefix as an independent, resumable provider session. It is distinct from asking a side question. [server/shared/interfaces.ts:99-105](); [server/shared/interfaces.ts:109-128]() |

Sources: [server/shared/interfaces.ts:45-81](); [server/shared/interfaces.ts:99-128](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:10-17]()

## Code entities at a glance

The following diagram maps user-facing actions to the symbols that implement their handling. Its provider-specific path begins at the WebSocket gateway and continues through the runtime contract; the supplied excerpts do not expose the full provider capability catalog or every provider implementation. [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/hooks/useChatComposerState.ts:30-34](); [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/shared/interfaces.ts:36-81]()

**Diagram: User actions mapped to chat and provider entities**

```mermaid
flowchart LR
  User["User action"]
  SendMenu["ComposerSendMenu"]
  Composer["ChatComposer"]
  State["useChatComposerState"]
  Socket["chat WebSocket frame"]
  Gateway["chat-websocket.service.ts"]
  Runtime["ProviderRuntimeGateway"]
  Contract["IProviderRuntime"]
  SideHook["useAskSideQuestion"]
  SideStore["sideQuestionStore"]
  Strip["BackgroundTasksStrip"]

  User --> SendMenu
  SendMenu --> Composer
  Composer --> State
  State --> Socket
  Socket --> Gateway
  Gateway --> Runtime
  Runtime --> Contract
  State --> SideHook
  SideHook --> SideStore
  Strip --> User
```

Sources: [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/hooks/useChatComposerState.ts:30-34](); [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/shared/interfaces.ts:36-81](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:7-10]()

## Steering a message into a running turn

### Client behavior and message identity

`useChatComposerState` receives provider capability flags, the WebSocket send function, session state, and UI callbacks. Its `SubmitOptions` includes `steerIntoTurn`; the option is documented as sending into a running turn instead of queueing, with an ordinary-send fallback if the turn has ended by the time the action is handled. [src/modules/chat/hooks/useChatComposerState.ts:36-76](); [src/modules/chat/hooks/useChatComposerState.ts:97-117]()

The hook defines `createSteerMessageId` to generate a v4 UUID for a steered message. The ID becomes the transcript UUID. It uses `crypto.randomUUID` when available and falls back to `crypto.getRandomValues`, covering contexts where `randomUUID` is unavailable. [src/modules/chat/hooks/useChatComposerState.ts:123-138]()

Steered messages can appear optimistically in the composer as pending cards. `ChatComposer` accepts `pendingSteers` and renders `SteeredMessageCard`; the realtime handler accepts `onSteerOutcome` so it can report acceptance/refusal and settle the card when the live user-message echo arrives. [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/composer/ChatComposer.tsx:96-103](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:48-53]()

The echo matcher accounts for text-only messages using the original ID and messages with images using derived IDs that begin with the original ID plus an underscore. This lets the client correlate split text/image echoes with the optimistic steered message. [src/modules/chat/hooks/useChatComposerState.ts:140-145]()

Sources: [src/modules/chat/hooks/useChatComposerState.ts:36-76](); [src/modules/chat/hooks/useChatComposerState.ts:97-145](); [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/composer/ChatComposer.tsx:96-103](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:48-53]()

### Server dispatch and runtime contract

`ProviderRuntimeGateway` exposes `steer(provider, sessionId, command, options)`, returning a boolean that indicates whether the running turn could take the message. Its comment specifies that `false` means no turn can take it. The gateway also exposes `run`, `abort`, `stopBackgroundTask`, and background-work inspection through the same provider boundary. [server/modules/websocket/services/chat-websocket.service.ts:76-92]()

At the provider-adapter boundary, `IProviderRuntime.steer` is optional. Implementations that support it deliver the message into the running turn without stopping that turn; the provider reads the message at its next tool-call boundary. The options carry verified image/file descriptors and the message UUID. A provider that cannot take the message resolves `false`, allowing the caller to send an ordinary new turn instead. [server/shared/interfaces.ts:73-81]()

The WebSocket gateway resolves runtime operations using session state rather than trusting a client-supplied provider. For `chat.send` and `chat.edit-send`, the shared target resolver obtains the session row and provider from the database. The stop-task tests also verify that the provider passed to the runtime comes from the session row, not the frame. [server/modules/websocket/services/chat-websocket.service.ts:158-200](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-96]()

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/modules/websocket/services/chat-websocket.service.ts:158-200](); [server/shared/interfaces.ts:73-81](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-96]()

**Diagram: Steering from composer through the runtime contract**

```mermaid
sequenceDiagram
  participant User as "User"
  participant Composer as "ChatComposer"
  participant State as "useChatComposerState"
  participant Gateway as "chat-websocket.service.ts"
  participant Runtime as "ProviderRuntimeGateway"
  participant Adapter as "IProviderRuntime.steer"

  User->>Composer: "Choose steer"
  Composer->>State: "SubmitOptions.steerIntoTurn"
  State->>State: "Create message UUID"
  State->>Gateway: "Send steering request"
  Gateway->>Runtime: "steer(provider, sessionId, command, options)"
  Runtime->>Adapter: "Optional provider steer method"
  Adapter-->>Runtime: "true or false"
  Runtime-->>State: "Accepted or refused outcome"
  State-->>Composer: "Keep or settle pending steer card"
  Note over Runtime,Adapter: "False means fall back to an ordinary send"
```

Sources: [src/modules/chat/composer/ChatComposer.tsx:96-103](); [src/modules/chat/hooks/useChatComposerState.ts:97-145](); [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/shared/interfaces.ts:73-81](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:48-53]()

## Side-question forks

### Provider contract and fallback

`IProviderRuntime.askSideQuestion` is optional and accepts a `SideQuestionRequest`, a `SideQuestionSink`, and the runtime context. A provider implementing it can use its native fork capability. When it is absent, the provider runtime service supplies history and drives the Claude adapter as a fallback. The contract says the method returns a `SideQuestionOutcome` for both success and error rather than rejecting. [server/shared/interfaces.ts:59-71]()

This is separate from `IProvider.fork`. The latter is an optional transcript-branching facet that copies a conversation, up to an optional anchor, into a new provider session. The side-question contract is for asking while a session is active; the fork facet is for creating an independently resumable session. [server/shared/interfaces.ts:90-105](); [server/shared/interfaces.ts:109-128]()

On the client, `useChatComposerState` imports and uses `useAskSideQuestion`. It receives `supportsSideQuestions` as a capability input, documented as gating the `/btw` branch and initially false until capabilities have loaded. `ChatComposer` passes the same capability to its send-menu and background-send UI so unsupported providers are not offered the side-question choice. [src/modules/chat/hooks/useChatComposerState.ts:30-34](); [src/modules/chat/hooks/useChatComposerState.ts:75-76](); [src/modules/chat/composer/ChatComposer.tsx:96-101]()

The composer state also receives `isConnected`; the documented reason is to avoid sending a side-question request that would be dropped while the socket is disconnected, leaving an optimistic entry pending indefinitely. [src/modules/chat/hooks/useChatComposerState.ts:53-60]()

Sources: [server/shared/interfaces.ts:59-71](); [server/shared/interfaces.ts:90-128](); [src/modules/chat/hooks/useChatComposerState.ts:30-34](); [src/modules/chat/hooks/useChatComposerState.ts:53-76](); [src/modules/chat/composer/ChatComposer.tsx:96-101]()

### Capability matrix and what it controls

The frontend consumes provider capability results through `useChatProviderState` and passes the resulting flags into the composer state. `ChatInterface` obtains `supportsSessionForking`, `supportsSideQuestions`, and `supportsSteering` from that hook. The composer state uses `supportsSteering` to gate the send-menu Steer choice, and `supportsSideQuestions` to gate the `/btw` path. [src/modules/chat/ChatInterface.tsx:104-132](); [src/modules/chat/hooks/useChatComposerState.ts:55-60](); [src/modules/chat/hooks/useChatComposerState.ts:75-76]()

The supplied code excerpts identify the capability service and provider-specific side-question implementations as additional files, but do not include their contents. Therefore, the matrix below describes the capability semantics visible in the contracts and UI, not per-provider support values. The exact provider-by-provider entries cannot be established from the excerpts. [src/modules/providers/services/provider-capabilities.service.ts](); [server/shared/interfaces.ts:59-81]()

| Capability | Contract or UI gate | Effect |
| --- | --- | --- |
| Steering | Optional `IProviderRuntime.steer`; frontend `supportsSteering` | Offers steering only when the capability is available; runtime refusal permits fallback to ordinary send. [server/shared/interfaces.ts:73-81](); [src/modules/chat/hooks/useChatComposerState.ts:55-60]() |
| Side questions | Optional `IProviderRuntime.askSideQuestion`; frontend `supportsSideQuestions` | Uses a provider-native fork when available, otherwise the documented history/Claude fallback; the UI gates the `/btw` and send-menu choices. [server/shared/interfaces.ts:59-71](); [src/modules/chat/hooks/useChatComposerState.ts:75-76](); [src/modules/chat/composer/ChatComposer.tsx:96-101]() |
| Session forking | Optional `IProvider.fork`; frontend `supportsSessionForking` | Enables transcript branching into an independent resumable provider session; it is not the side-question mechanism. [server/shared/interfaces.ts:99-105](); [server/shared/interfaces.ts:109-128](); [src/modules/chat/ChatInterface.tsx:124-128]() |

Sources: [server/shared/interfaces.ts:59-81](); [server/shared/interfaces.ts:90-128](); [src/modules/chat/ChatInterface.tsx:104-132](); [src/modules/chat/hooks/useChatComposerState.ts:55-76](); [src/modules/chat/composer/ChatComposer.tsx:96-101]()

**Diagram: Capability flags and contract-level behavior**

```mermaid
flowchart TD
  Provider["Provider adapter"]
  Runtime["IProviderRuntime"]
  Steering["steer?"]
  SideQuestion["askSideQuestion?"]
  Fork["IProvider.fork?"]
  Capability["provider capability result"]
  ProviderState["useChatProviderState"]
  Composer["ChatComposer"]
  Turn["Running turn"]
  Side["Side-question outcome"]
  NewSession["Independent provider session"]

  Provider --> Runtime
  Runtime --> Steering
  Runtime --> SideQuestion
  Provider --> Fork
  Capability --> ProviderState
  ProviderState --> Composer
  Composer -->|"supportsSteering"| Steering
  Composer -->|"supportsSideQuestions"| SideQuestion
  Steering --> Turn
  SideQuestion --> Side
  SideQuestion -->|"No native method"| Side
  Fork --> NewSession
```

Sources: [server/shared/interfaces.ts:36-81](); [server/shared/interfaces.ts:90-128](); [src/modules/chat/ChatInterface.tsx:104-132](); [src/modules/chat/composer/ChatComposer.tsx:96-103]()

## Background tasks and the task strip

### Turn completion versus session activity

`IProviderRuntime` optionally exposes `listBackgroundWork` and `stopBackgroundTask`. The first reports sessions with outstanding tasks even if their turn has ended; the second stops one task and returns `false` when that session has no live process tracking that task. A rejected stop can be surfaced by the caller as a task-stop failure. [server/shared/interfaces.ts:45-58]()

The realtime hook derives background activity from the session’s stored normalized messages. `reportRemainingBackgroundWork` calls `collectRunningBackgroundTasks` on the session store’s messages and reports the result through `onSessionBackground`. Its comment identifies this as the same task-state fold used by transcript cards. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]()

The background-work tests describe the expected lifecycle: after task-launch events and a successful `complete`, the session remains background activity if tasks are still running. Progress does not remove a task. A task notification that settles it triggers a history sync and leaves the session idle when no tasks remain. An aborted turn leaves the session idle. [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:10-17](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-123](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:125-136]()

`ChatComposer` includes `BackgroundSendDialog`, `BackgroundSendChoice`, and a send-menu callback with the choices `queue`, `steer`, `sideQuestion`, and `send`. Those controls distinguish what to do with a new message when activity is in progress; they are separate from the runtime’s later reporting of launched tasks. [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/composer/ChatComposer.tsx:84-103]()

Sources: [server/shared/interfaces.ts:45-58](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:10-17](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-136](); [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/composer/ChatComposer.tsx:84-103]()

**Diagram: A completed turn can leave background activity**

```mermaid
stateDiagram-v2
  [*] --> TurnRunning
  TurnRunning --> TurnComplete: "complete with no running tasks"
  TurnComplete --> Idle: "no remaining tasks"
  TurnRunning --> BackgroundOnly: "complete with tasks still running"
  BackgroundOnly --> BackgroundOnly: "task_status progress"
  BackgroundOnly --> Idle: "task notification settles final task"
  TurnRunning --> Idle: "aborted"
  Idle --> [*]
```

Sources: [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:88-136]()

### Background task strip and task state

The background task strip is part of the chat feature cluster, with `BackgroundTasksStrip` and `backgroundTasksStrip.test.tsx` identified as relevant files. The supplied excerpts do not include the component’s implementation, so details such as its exact grouping, rendering, and click behavior are not specified here. The observable state feeding background activity is gathered from normalized session messages by `collectRunningBackgroundTasks`. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:9-10](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-105]()

For the workflow example in the test, the task is identified by `taskId`, linked to its launch using `toolUseId`, and described with fields such as `taskType`, `description`, and `workflowName`. The task starts from an asynchronous launch acknowledgement and a `task_status` event. The realtime handler’s background report includes the task ID and launch metadata. [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-105]()

Sources: [src/modules/chat/hooks/useChatRealtimeHandlers.ts:9-10](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-105]()

## Stop-task flow

### Client command and gateway validation

The WebSocket gateway exposes `stopBackgroundTask(provider, sessionId, taskId)` on `ProviderRuntimeGateway`. The server-side stop-task test sends a `chat.stop-task` frame containing `sessionId` and `taskId`; it verifies that the runtime receives the provider derived from the database session row and that a successful stop is not echoed as a direct frame to the requesting socket. [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-96]()

The tests specify the main protocol outcomes:

| Condition | Outcome |
| --- | --- |
| Known live task | Forward to the session’s provider runtime. [server/modules/websocket/tests/chat-stop-task.test.ts:87-96]() |
| Runtime does not track the task | `protocol_error` with `NO_SUCH_TASK`, including the session and task IDs. [server/modules/websocket/tests/chat-stop-task.test.ts:99-111]() |
| Stop operation throws | `TASK_STOP_FAILED`, including the task ID and runtime error text. [server/modules/websocket/tests/chat-stop-task.test.ts:113-123]() |
| Missing task ID | `TASK_ID_REQUIRED`; the runtime is not called. [server/modules/websocket/tests/chat-stop-task.test.ts:125-133]() |
| Unknown session | `SESSION_NOT_FOUND`; the runtime is not called. [server/modules/websocket/tests/chat-stop-task.test.ts:135-143]() |

The runtime contract says a stop can return `false` when the session has no live process tracking the task, or when that task has already settled or does not belong to that runtime. The WebSocket tests establish that an untracked task is reported as `NO_SUCH_TASK`. [server/shared/interfaces.ts:53-58](); [server/modules/websocket/tests/chat-stop-task.test.ts:99-111]()

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/shared/interfaces.ts:53-58](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-143]()

**Diagram: Stop-task validation and runtime delegation**

```mermaid
sequenceDiagram
  participant UI as "Background task UI"
  participant WS as "chat WebSocket"
  participant Handler as "handleChatConnection"
  participant Session as "sessionsDb session row"
  participant Gateway as "ProviderRuntimeGateway.stopBackgroundTask"
  participant Runtime as "IProviderRuntime.stopBackgroundTask"

  UI->>WS: "chat.stop-task(sessionId, taskId)"
  WS->>Handler: "Handle frame"
  Handler->>Handler: "Validate sessionId and taskId"
  Handler->>Session: "Resolve session and provider"
  Session-->>Handler: "Session provider"
  Handler->>Gateway: "stopBackgroundTask(provider, sessionId, taskId)"
  Gateway->>Runtime: "Stop tracked task"
  Runtime-->>Gateway: "Stopped, not tracked, or failure"
  Gateway-->>Handler: "Result"
  alt "Task stopped"
    Handler-->>WS: "No direct success echo"
  else "Missing or unknown task"
    Handler-->>WS: "protocol_error: NO_SUCH_TASK"
  else "Stop failed"
    Handler-->>WS: "protocol_error: TASK_STOP_FAILED"
  end
```

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-143](); [server/shared/interfaces.ts:53-58]()

### Claude runtime hold behavior

The Claude runtime tests document a case where `queryClaudeSDK` keeps the CLI’s prompt input open after the turn’s result while background work remains outstanding. The runtime reports completion for the turn while retaining the task in `listClaudeSDKBackgroundWork`; stopping the last outstanding task releases the held process. [server/modules/providers/tests/claude-runtime-hold.test.ts:16-21](); [server/modules/providers/tests/claude-runtime-hold.test.ts:140-156]()

This illustrates why turn completion and background-task completion are separate lifecycle events: the client can finish the assistant turn while the provider process remains available to track or stop the work it launched. The realtime tests separately show the frontend retaining background activity after `complete` and returning to idle when the task’s notification settles it. [server/modules/providers/tests/claude-runtime-hold.test.ts:140-156](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:88-123]()

Sources: [server/modules/providers/tests/claude-runtime-hold.test.ts:16-21](); [server/modules/providers/tests/claude-runtime-hold.test.ts:140-156](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:88-123]()

## Implementation boundaries and troubleshooting

- **Steer is not queueing.** Steering targets the active turn; the provider runtime can decline it when no turn can accept the message, after which the ordinary-send path is used. [src/modules/chat/hooks/useChatComposerState.ts:107-117](); [server/shared/interfaces.ts:73-81]()
- **Side questions are not session forks.** `askSideQuestion` may use a native provider fork or a history-based fallback; `IProvider.fork` creates a new resumable provider session. [server/shared/interfaces.ts:59-71](); [server/shared/interfaces.ts:99-128]()
- **Capability flags are UI gates, not proof of runtime success.** The composer hides or disables unsupported actions, but steering still has a runtime acceptance result. [src/modules/chat/hooks/useChatComposerState.ts:55-60](); [src/modules/chat/hooks/useChatComposerState.ts:75-76](); [server/shared/interfaces.ts:73-81]()
- **A completed turn may still be active as background work.** The realtime handler derives remaining tasks from stored session messages and reports background activity separately from idle. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]()
- **Stop-task errors are protocol errors.** Use the returned error code to distinguish missing IDs, unknown sessions/tasks, and failures while stopping a task. [server/modules/websocket/tests/chat-stop-task.test.ts:99-143]()

Sources: [src/modules/chat/hooks/useChatComposerState.ts:55-76](); [src/modules/chat/hooks/useChatComposerState.ts:97-117](); [server/shared/interfaces.ts:59-81](); [server/shared/interfaces.ts:99-128](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [server/modules/websocket/tests/chat-stop-task.test.ts:99-143]()

---


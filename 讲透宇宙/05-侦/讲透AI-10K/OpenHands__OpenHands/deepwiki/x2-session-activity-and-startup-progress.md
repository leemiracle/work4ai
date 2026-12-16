<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · extra page Session Activity and Startup Progress · fetched 2026-11-19 -->

# Session Activity and Startup Progress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/frontend-development/references/guide.md](.agents/skills/frontend-development/references/guide.md)
- [__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx](__tests__/components/conversation-events/chat/event-message-components/event-group.test.tsx)
- [__tests__/components/features/chat/conversation-launch-view.test.tsx](__tests__/components/features/chat/conversation-launch-view.test.tsx)
- [__tests__/components/features/home/home-chat-launcher-failed-launch.test.tsx](__tests__/components/features/home/home-chat-launcher-failed-launch.test.tsx)
- [__tests__/components/features/home/home-chat-launcher.test.tsx](__tests__/components/features/home/home-chat-launcher.test.tsx)
- [__tests__/hooks/query/use-start-tasks.test.tsx](__tests__/hooks/query/use-start-tasks.test.tsx)
- [__tests__/stores/session-activity-store.test.ts](__tests__/stores/session-activity-store.test.ts)
- [src/components/conversation-events/chat/event-message-components/event-group.tsx](src/components/conversation-events/chat/event-message-components/event-group.tsx)
- [src/components/conversation-events/chat/event-message-components/session-activity.tsx](src/components/conversation-events/chat/event-message-components/session-activity.tsx)
- [src/components/conversation-events/chat/messages.tsx](src/components/conversation-events/chat/messages.tsx)
- [src/components/features/chat/conversation-launch-view.tsx](src/components/features/chat/conversation-launch-view.tsx)
- [src/components/features/chat/conversation-startup-progress.tsx](src/components/features/chat/conversation-startup-progress.tsx)
- [src/components/features/chat/task-startup-progress.tsx](src/components/features/chat/task-startup-progress.tsx)
- [src/components/features/conversation-panel/start-task-card/start-task-card.tsx](src/components/features/conversation-panel/start-task-card/start-task-card.tsx)
- [src/components/features/home/home-chat-launcher.tsx](src/components/features/home/home-chat-launcher.tsx)
- [src/hooks/query/use-active-conversation.ts](src/hooks/query/use-active-conversation.ts)
- [src/hooks/query/use-start-tasks.ts](src/hooks/query/use-start-tasks.ts)
- [src/i18n/translation.json](src/i18n/translation.json)
- [src/stores/conversation-launch-store.ts](src/stores/conversation-launch-store.ts)
- [src/stores/session-activity-store.ts](src/stores/session-activity-store.ts)

</details>



This page documents the session-activity management subsystem within Agent Canvas, covering the Zustand `useSessionActivityStore`, the phase translation logic in `SessionActivityDetails`, the startup visualization in `ConversationStartupProgress`, and how conversation launch views bridge container creation with chat streaming.

---

## 1. Session Activity Store Architecture

The session activity subsystem tracks non-persistent presentation history for agent container initialization and resumption tasks. It operates independently of raw agent event streams, persisting progress state in `sessionStorage` [src/stores/session-activity-store.ts:1-204]().

### Data Model (`SessionActivity`)

Each session activity entry represents a discrete launch or resume phase lifecycle:

```ts
export interface SessionActivity {
  id: string;
  kind: "initialize" | "resume";
  startedAt: number;
  phase: "pending" | "connecting" | "complete" | "failed";
  steps: AppConversationStartTaskStatus[];
  currentStatus?: AppConversationStartTaskStatus;
  open: boolean;
  detailsOpen?: boolean;
  afterEventId?: string;
}
```
*Sources: [src/stores/session-activity-store.ts:7-17]()*

### Store Actions and Lifecycle

The `useSessionActivityStore` provides the following state mutations:
- `begin(key, kind, afterEventId)`: Initializes a new session activity entry if none are active in `pending` or `connecting` phases [src/stores/session-activity-store.ts:75-104]().
- `observe(key, status)`: Appends an `AppConversationStartTaskStatus` step and updates the current active phase (`READY` maps to `"connecting"`, `ERROR` maps to `"failed"`, otherwise `"pending"`) [src/stores/session-activity-store.ts:105-130]().
- `complete(key, id)`: Transitions a connecting session into `"complete"` [src/stores/session-activity-store.ts:131-142]().
- `transfer(from, to)`: Migrates session activity history when shifting temporary launch keys to resolved conversation IDs [src/stores/session-activity-store.ts:143-147]().
- `setOpen` / `setDetailsOpen`: Controls accordion and disclosure UI states for collapsible activity blocks [src/stores/session-activity-store.ts:148-165]().

### Diagram: Session Activity Store Data Flow (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    sub5["User Launches Conversation"] -->|Triggers| nc["HomeChatLauncher"]
    nc -->|Calls| ccs["AgentServerConversationService.createConversation"]
    ccs -->|Emits Status| obs["useSessionActivityStore.observe()"]
    obs -->|Updates State| store["SessionActivityState.entries"]
    store -->|Renders UI| sp["ConversationStartupProgress"]
    sp -->|Contains| sad["SessionActivityDetails"]
```
*Sources: [src/stores/session-activity-store.ts:55-171](), [src/components/features/chat/conversation-startup-progress.tsx:23-120](), [src/components/features/home/home-chat-launcher.tsx:67-125]()*

Sources: [src/stores/session-activity-store.ts:1-204](), [__tests__/stores/session-activity-store.test.ts:1-68]()

---

## 2. Startup Progress Phases and Mapping

When an agent backend initializes a sandbox container, prepares workspaces, runs setup scripts, or configures git hooks, status updates stream through `AppConversationStartTaskStatus` codes. These codes are mapped to internationalized presentation labels [src/components/conversation-events/chat/event-message-components/session-activity.tsx:10-41]().

### Phase Mapping Table

| Task Status (`AppConversationStartTaskStatus`) | Live Status i18n Key (`I18nKey`) | Detail Step i18n Key (`I18nKey`) |
| :--- | :--- | :--- |
| `WAITING_FOR_SANDBOX` | `COMMON$WAITING_FOR_SANDBOX` | `EVENT_GROUP$SANDBOX_CONNECTION` |
| `PREPARING_REPOSITORY` | `EVENT_GROUP$PREPARING_WORKSPACE` | `EVENT_GROUP$WORKSPACE_PREPARATION` |
| `RUNNING_SETUP_SCRIPT` | `EVENT_GROUP$CHECKING_SETUP_SCRIPT` | `EVENT_GROUP$SETUP_SCRIPT_CHECK` |
| `SETTING_UP_GIT_HOOKS` | `STATUS$SETTING_UP_GIT_HOOKS` | `EVENT_GROUP$GIT_HOOKS` |
| `SETTING_UP_SKILLS` | `STATUS$SETTING_UP_SKILLS` | `EVENT_GROUP$SKILLS` |
| `STARTING_CONVERSATION` | `EVENT_GROUP$CONNECTING_AGENT` | `EVENT_GROUP$AGENT_CONNECTION` |
| `READY` | `EVENT_GROUP$CONNECTING_AGENT` | `EVENT_GROUP$AGENT_CONNECTION` |

*Sources: [src/components/conversation-events/chat/event-message-components/session-activity.tsx:10-41]()*

### Component Implementation: `SessionActivityDetails` and `ConversationStartupProgress`

- `sessionActivityLiveTitle(session)` inspects session phase and step history to determine the active header message [src/components/conversation-events/chat/event-message-components/session-activity.tsx:43-49]().
- `SessionActivityDetails` renders a disclosure list of completed steps or a fallback status indicator [src/components/conversation-events/chat/event-message-components/session-activity.tsx:62-112]().
- `ConversationStartupProgress` wraps activity updates inside an `EventGroup` or collapsible startup banner, exposing error retry actions and edit triggers when a container fails [src/components/features/chat/conversation-startup-progress.tsx:23-153]().

### Diagram: Startup Phase Lifecycle Mapping

```mermaid
graph TD
    taskStatus["AppConversationStartTaskStatus"] -->|Lookup| pm["phaseLabels Map"]
    pm -->|Extracts| liveKey["Live i18n Key"]
    pm -->|Extracts| detailKey["Detail i18n Key"]
    liveKey -->|Renders via t()| sadUi["SessionActivityDetails"]
    detailKey -->|Renders via t()| sadUi
    sadUi -->|Hosted in| csp["ConversationStartupProgress"]
```
*Sources: [src/components/conversation-events/chat/event-message-components/session-activity.tsx:10-112](), [src/components/features/chat/conversation-startup-progress.tsx:23-153]()*

Sources: [src/components/conversation-events/chat/event-message-components/session-activity.tsx:1-112](), [src/components/features/chat/conversation-startup-progress.tsx:1-153]()

---

## 3. Conversation Launch Views

The conversation launch flow transitions users from the home page chat composer (`HomeChatLauncher`) into a fully realized conversation session. 

### Launch State Management (`useConversationLaunchStore`)

- The launch store coordinates pending conversation creation intents across backend instances.
- When `HomeChatLauncher` submits an initial prompt or repository selection, a pending launch ID is registered [src/components/features/home/home-chat-launcher.tsx:75-82]().
- The session activity store key is generated via `sessionActivityKey(backendId, orgId, conversationId)` [src/stores/session-activity-store.ts:19-23](), ensuring container setup progress remains scoped to the correct backend and organization boundary.

Sources: [src/components/features/home/home-chat-launcher.tsx:67-138](), [src/stores/session-activity-store.ts:1-204]()

---


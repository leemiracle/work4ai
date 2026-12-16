<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · extra page Craft Frontend and Onboarding · fetched 2026-11-19 -->

# Craft Frontend and Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/feature-map/components/craft-sessions.md](.agents/feature-map/components/craft-sessions.md)
- [.agents/feature-map/components/craft-streaming.md](.agents/feature-map/components/craft-streaming.md)
- [backend/onyx/server/features/build/sandbox/factory.py](backend/onyx/server/features/build/sandbox/factory.py)
- [backend/onyx/server/features/build/sandbox/opencode/serve_client.py](backend/onyx/server/features/build/sandbox/opencode/serve_client.py)
- [backend/onyx/server/features/build/sandbox/serve_transport.py](backend/onyx/server/features/build/sandbox/serve_transport.py)
- [backend/onyx/server/features/build/scheduled_tasks/executor.py](backend/onyx/server/features/build/scheduled_tasks/executor.py)
- [backend/onyx/server/features/build/session/streaming.py](backend/onyx/server/features/build/session/streaming.py)
- [backend/tests/external_dependency_unit/craft/conftest.py](backend/tests/external_dependency_unit/craft/conftest.py)
- [backend/tests/external_dependency_unit/craft/test_ensure_sandbox_running.py](backend/tests/external_dependency_unit/craft/test_ensure_sandbox_running.py)
- [backend/tests/external_dependency_unit/craft/test_prompt_slot_distributed.py](backend/tests/external_dependency_unit/craft/test_prompt_slot_distributed.py)
- [backend/tests/external_dependency_unit/craft/test_scheduled_task_executor.py](backend/tests/external_dependency_unit/craft/test_scheduled_task_executor.py)
- [backend/tests/external_dependency_unit/craft/test_streaming_persistence.py](backend/tests/external_dependency_unit/craft/test_streaming_persistence.py)
- [backend/tests/unit/onyx/server/features/craft/sandbox/test_sandbox_backend_selection.py](backend/tests/unit/onyx/server/features/craft/sandbox/test_sandbox_backend_selection.py)
- [web/src/app/craft/components/BuildMessageList.test.tsx](web/src/app/craft/components/BuildMessageList.test.tsx)
- [web/src/app/craft/components/BuildMessageList.tsx](web/src/app/craft/components/BuildMessageList.tsx)
- [web/src/app/craft/components/ChatPanel.test.tsx](web/src/app/craft/components/ChatPanel.test.tsx)
- [web/src/app/craft/components/ChatPanel.tsx](web/src/app/craft/components/ChatPanel.tsx)
- [web/src/app/craft/components/CraftInputBar.test.tsx](web/src/app/craft/components/CraftInputBar.test.tsx)
- [web/src/app/craft/components/CraftInputBar.tsx](web/src/app/craft/components/CraftInputBar.tsx)
- [web/src/app/craft/components/SkillsStaleNotice.test.tsx](web/src/app/craft/components/SkillsStaleNotice.test.tsx)
- [web/src/app/craft/components/SkillsStaleNotice.tsx](web/src/app/craft/components/SkillsStaleNotice.tsx)
- [web/src/app/craft/components/tool-cards/CraftToolGroup.test.tsx](web/src/app/craft/components/tool-cards/CraftToolGroup.test.tsx)
- [web/src/app/craft/hooks/useBuildSessionController.test.tsx](web/src/app/craft/hooks/useBuildSessionController.test.tsx)
- [web/src/app/craft/hooks/useBuildSessionController.ts](web/src/app/craft/hooks/useBuildSessionController.ts)
- [web/src/app/craft/hooks/useBuildSessionStore.test.tsx](web/src/app/craft/hooks/useBuildSessionStore.test.tsx)
- [web/src/app/craft/hooks/useBuildSessionStore.ts](web/src/app/craft/hooks/useBuildSessionStore.ts)
- [web/src/app/craft/hooks/useBuildStreaming.test.tsx](web/src/app/craft/hooks/useBuildStreaming.test.tsx)
- [web/src/app/craft/hooks/useBuildStreaming.ts](web/src/app/craft/hooks/useBuildStreaming.ts)
- [web/src/app/craft/services/apiServices.ts](web/src/app/craft/services/apiServices.ts)
- [web/src/app/craft/types/displayTypes.ts](web/src/app/craft/types/displayTypes.ts)
- [web/src/app/craft/types/streamingTypes.ts](web/src/app/craft/types/streamingTypes.ts)
- [web/src/app/craft/utils/packetTypes.ts](web/src/app/craft/utils/packetTypes.ts)
- [web/src/app/craft/utils/parsePacket.test.ts](web/src/app/craft/utils/parsePacket.test.ts)
- [web/src/app/craft/utils/parsePacket.ts](web/src/app/craft/utils/parsePacket.ts)
- [web/src/providers/CraftStreamingProvider.test.tsx](web/src/providers/CraftStreamingProvider.test.tsx)
- [web/src/providers/CraftStreamingProvider.tsx](web/src/providers/CraftStreamingProvider.tsx)
- [web/src/sections/input/BaseInputBar.tsx](web/src/sections/input/BaseInputBar.tsx)

</details>



## Purpose and Scope
This page provides technical documentation for the Onyx Craft frontend components, state management stores, streaming hooks, packet parsing pipelines, output previews, and user onboarding flow. It details how the Next.js frontend interacts with backend build sessions and SSE streams.

---

## 1. Craft Chat Panel and Message List Components

### Overview
The `BuildChatPanel` component (`[web/src/app/craft/components/ChatPanel.tsx]()`) serves as the primary conversational interface for Craft, toggling between a welcome screen and the active conversation transcript. When a session is active, it delegates message rendering to `BuildMessageList` (`[web/src/app/craft/components/BuildMessageList.tsx]()`).

### Core Implementation Details
- `ChatPanelContent` manages state subscriptions via `useBuildSessionStore` (`[web/src/app/craft/hooks/useBuildSessionStore.ts]()`) to track session existence, running turns, and interruptions.
- `BuildMessageList` organizes incoming `StreamItem[]` arrays and saved messages into render blocks, combining tool calls, thinking states, and final responses.
- Integrates file upload attachments via `BuildMessageAttachment` (`[web/src/app/craft/types/streamingTypes.ts]()`) and coordinates subagent views.

```mermaid
graph TD
  UserAction["User Navigation"] --> ChatPanel["ChatPanelContent [web/src/app/craft/components/ChatPanel.tsx]"]
  ChatPanel --> CheckSession{"hasSession?"}
  CheckSession -->|No| Welcome["BuildWelcome"]
  CheckSession -->|Yes| MessageList["BuildMessageList [web/src/app/craft/components/BuildMessageList.tsx]"]
  MessageList --> RenderBlocks["Group Stream Items into Render Blocks"]
  RenderBlocks --> ToolCards["CraftToolCard / TodoListCard / TextChunk"]

  subgraph "Code Entity Space"
    ChatPanel
    MessageList
  end
```
Sources: `web/src/app/craft/components/ChatPanel.tsx:78-184()`, `web/src/app/craft/components/BuildMessageList.tsx:43-96()`

---

## 2. Build Session Store and Lifecycle Controllers

### Zustand Store: `useBuildSessionStore`
The store (`[web/src/app/craft/hooks/useBuildSessionStore.ts]()`) centralizes build session state across the application:
- Stores active sessions inside a `Map<string, BuildSessionData>`.
- `convertMessagesToStreamItems` (`[web/src/app/craft/hooks/useBuildSessionStore.ts:85-207]()`) parses raw message metadata from the database, transforming historical records into renderable `StreamItem[]` instances (text chunks, thought chunks, tool call progresses, and todo lists).
- Manages pre-provisioned session status (`preProvisioning`), output inventories, and error handling.

### URL-based Session Controller: `useBuildSessionController`
The controller hook (`[web/src/app/craft/hooks/useBuildSessionController.ts]()`) synchronizes state with URL search parameters:
- Triggers `loadSession` when an existing session identifier is present.
- Invokes `ensurePreProvisionedSession` on new build pages when valid language model providers are available.

```mermaid
graph TD
  URLChange["URL Parameter Change"] --> Controller["useBuildSessionController [web/src/app/craft/hooks/useBuildSessionController.ts]"]
  Controller --> CheckId{"existingSessionId Present?"}
  CheckId -->|Yes| Load["loadSession(sessionId) [useBuildSessionStore]"]
  CheckId -->|No| Provision["ensurePreProvisionedSession() [useBuildSessionStore]"]
  Load --> API["fetchSession & fetchMessages [web/src/app/craft/services/apiServices.ts]"]
  API --> Parser["convertMessagesToStreamItems [useBuildSessionStore.ts:85-207]"]
  Provision --> Sandbox["Provision Sandbox Workspace"]

  subgraph "Code Entity Space"
    Controller
    Load
    Parser
  end
```
Sources: `web/src/app/craft/hooks/useBuildSessionStore.ts:85-207()`, `web/src/app/craft/hooks/useBuildSessionController.ts:39-183()`

---

## 3. Streaming Architecture and Packet Parsing

### SSE Stream Processing
Craft leverages Server-Sent Events (SSE) to consume real-time execution outputs from sandbox turns.
- `processSSEStream` (`[web/src/app/craft/services/apiServices.ts:39-88]()`) reads the response body reader, decodes buffer chunks, parses event data, and calls the packet handler.
- `useBuildStreaming` (`[web/src/app/craft/hooks/useBuildStreaming.ts]()`) dispatches stream updates in FIFO sequence, appending text chunks, handling thinking streams, and updating tool calls.

```mermaid
graph TD
  Server["Backend Turn SSE Endpoint"] --> FetchStream["fetchTurnEventStream [web/src/app/craft/services/apiServices.ts]"]
  FetchStream --> ProcessSSE["processSSEStream [apiServices.ts:39-88]"]
  ProcessSSE --> Parse["parsePacket [web/src/app/craft/utils/parsePacket.ts]"]
  Parse --> Hook["useBuildStreaming [web/src/app/craft/hooks/useBuildStreaming.ts]"]
  Hook --> StoreUpdate["useBuildSessionStore State Mutations"]

  subgraph "Code Entity Space"
    ProcessSSE
    Parse
    Hook
  end
```
Sources: `web/src/app/craft/services/apiServices.ts:39-88()`, `web/src/app/craft/hooks/useBuildStreaming.ts:148-193()`

---

## 4. Output Panel and Previewing Build Artifacts

### Output Inventory and Panel Management
- The output panel tracks files and generated artifacts through hooks like `useOutputCards` (`[lib/build/hooks]()`) and session store methods.
- Sandbox files written under output paths are exposed as output cards associated with specific turn indices (`[web/src/app/craft/components/ChatPanel.tsx:117-140]()`).
- Supports preview integrations such as document viewers, Markdown exports, and interactive web application frames via the webapp proxy.

Sources: `web/src/app/craft/components/ChatPanel.tsx:117-140()`, `web/src/app/craft/hooks/useBuildSessionStore.ts:26-28()`

---

## 5. Onboarding Flow and Model Picker

### Model Selection and Onboarding State
- `useLanguageModels` (`[lib/languageModels/hooks]()`) and `hasSupportedCraftProvider` (`[web/src/app/craft/onboarding/constants.ts:51-53]()`) validate availability of supported LLM configurations.
- `BuildLLMPopover` (`[web/src/app/craft/components/ModelPickerButton.tsx]()`) provides the user interface for selecting or overriding the model used in build sessions.
- `resolveSessionLlmSelection` maps backend provider/model configurations to frontend `BuildLlmSelection` structures.

Sources: `web/src/app/craft/components/ModelPickerButton.tsx:1-47()`, `web/src/app/craft/onboarding/constants.ts:50-53()`

---

# Summary

This page documented the Craft frontend architecture, state management via `useBuildSessionStore`, real-time streaming mechanisms through `useBuildStreaming`, packet processing pipelines, and onboarding configuration components.

---


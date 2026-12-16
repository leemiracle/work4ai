<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · extra page Chat, Streaming, and Inspector · fetched 2026-11-16 -->

# Chat, Streaming, and Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app/ironclaw_composition/src/product_surface.rs](crates/app/ironclaw_composition/src/product_surface.rs)
- [crates/app/ironclaw_composition/src/product_surface/tests.rs](crates/app/ironclaw_composition/src/product_surface/tests.rs)
- [crates/app/ironclaw_composition/src/runtime/capability_host.rs](crates/app/ironclaw_composition/src/runtime/capability_host.rs)
- [crates/app/ironclaw_composition/src/runtime/capability_host/tests.rs](crates/app/ironclaw_composition/src/runtime/capability_host/tests.rs)
- [crates/app/ironclaw_composition/src/runtime/capability_host/tests/tests/display_preview.rs](crates/app/ironclaw_composition/src/runtime/capability_host/tests/tests/display_preview.rs)
- [crates/app/ironclaw_composition/src/runtime/production.rs](crates/app/ironclaw_composition/src/runtime/production.rs)
- [crates/extensions/ironclaw_extension_host/src/product_lifecycle.rs](crates/extensions/ironclaw_extension_host/src/product_lifecycle.rs)
- [crates/extensions/ironclaw_extension_manager/src/lifecycle_product_service.rs](crates/extensions/ironclaw_extension_manager/src/lifecycle_product_service.rs)
- [crates/loop/ironclaw_loop_host/src/tool_diagnostics.rs](crates/loop/ironclaw_loop_host/src/tool_diagnostics.rs)
- [crates/product/ironclaw_assistant/CLAUDE.md](crates/product/ironclaw_assistant/CLAUDE.md)
- [crates/product/ironclaw_assistant/src/reborn_services/extensions.rs](crates/product/ironclaw_assistant/src/reborn_services/extensions.rs)
- [crates/product/ironclaw_assistant/src/reborn_services/product_capability_handlers.rs](crates/product/ironclaw_assistant/src/reborn_services/product_capability_handlers.rs)
- [crates/product/ironclaw_webui/CLAUDE.md](crates/product/ironclaw_webui/CLAUDE.md)
- [crates/product/ironclaw_webui/frontend/scripts/check-bundle-budgets.ts](crates/product/ironclaw_webui/frontend/scripts/check-bundle-budgets.ts)
- [crates/product/ironclaw_webui/frontend/src/app/auth.ts](crates/product/ironclaw_webui/frontend/src/app/auth.ts)
- [crates/product/ironclaw_webui/frontend/src/components/link-payload-panel.test.ts](crates/product/ironclaw_webui/frontend/src/components/link-payload-panel.test.ts)
- [crates/product/ironclaw_webui/frontend/src/components/pairing-web-code-panel.test.ts](crates/product/ironclaw_webui/frontend/src/components/pairing-web-code-panel.test.ts)
- [crates/product/ironclaw_webui/frontend/src/design-system/modal.test.ts](crates/product/ironclaw_webui/frontend/src/design-system/modal.test.ts)
- [crates/product/ironclaw_webui/frontend/src/hooks/useNotifications.test.ts](crates/product/ironclaw_webui/frontend/src/hooks/useNotifications.test.ts)
- [crates/product/ironclaw_webui/frontend/src/hooks/useNotifications.ts](crates/product/ironclaw_webui/frontend/src/hooks/useNotifications.ts)
- [crates/product/ironclaw_webui/frontend/src/hooks/useSidebar.test.ts](crates/product/ironclaw_webui/frontend/src/hooks/useSidebar.test.ts)
- [crates/product/ironclaw_webui/frontend/src/lib/notifications.test.ts](crates/product/ironclaw_webui/frontend/src/lib/notifications.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/chat-page.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/chat-page.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/chat.inspector-navigation.test.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/chat.inspector-navigation.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/chat.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/chat.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/activity-run.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/components/activity-run.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/empty-state.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/components/empty-state.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/empty-state.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/components/empty-state.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/message-bubble.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/components/message-bubble.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/message-bubble.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/components/message-bubble.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/components/suggested-task-surface.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/components/suggested-task-surface.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useChat.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useChat.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useConnectLinkLanding.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useConnectLinkLanding.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSSE.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSSE.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSuggestions.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSuggestions.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSuggestions.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSuggestions.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useThreads.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useThreads.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-api.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-api.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-panel.test.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-panel.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-panel.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-panel.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-state.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-state.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/useInspector.test.tsx](crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/useInspector.test.tsx)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/useInspector.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/useInspector.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/chat.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/lib/chat.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/connect-link-flow.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/lib/connect-link-flow.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/message-types.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/lib/message-types.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/run-tracking-state.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/lib/run-tracking-state.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/stream-order-memory.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/lib/stream-order-memory.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useChatEvents.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useChatEvents.test.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useChatEvents.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useChatEvents.ts)
- [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useSSE.test.ts](crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useSSE.test.ts)
- [crates/product/ironclaw_webui/src/webui_rate_limit.rs](crates/product/ironclaw_webui/src/webui_rate_limit.rs)
- [crates/product/ironclaw_webui/src/webui_rate_limit_router_contract_test.rs](crates/product/ironclaw_webui/src/webui_rate_limit_router_contract_test.rs)
- [crates/product/ironclaw_webui/src/webui_serve.rs](crates/product/ironclaw_webui/src/webui_serve.rs)
- [crates/product/ironclaw_webui/src/webui_v2/descriptors.rs](crates/product/ironclaw_webui/src/webui_v2/descriptors.rs)
- [crates/product/ironclaw_webui/src/webui_v2/handlers.rs](crates/product/ironclaw_webui/src/webui_v2/handlers.rs)
- [crates/product/ironclaw_webui/src/webui_v2/mod.rs](crates/product/ironclaw_webui/src/webui_v2/mod.rs)
- [crates/product/ironclaw_webui/src/webui_v2/router.rs](crates/product/ironclaw_webui/src/webui_v2/router.rs)
- [crates/product/ironclaw_webui/tests/webui_v2_descriptors_contract.rs](crates/product/ironclaw_webui/tests/webui_v2_descriptors_contract.rs)
- [docs/internal/design/oobe/IMPLEMENTATION.md](docs/internal/design/oobe/IMPLEMENTATION.md)
- [docs/internal/design/oobe/VISION-RECONCILIATION.md](docs/internal/design/oobe/VISION-RECONCILIATION.md)
- [docs/using/webui.mdx](docs/using/webui.mdx)

</details>



This page covers the technical internals of the WebChat v2 chat page, event streaming, run tracking, Out-Of-Box Experience (OOBE) suggestions, activity runs, notifications, and the operator Inspector panel. 

---

## 1. Overview and Scope

The chat interface is implemented within `crates/product/ironclaw_webui/frontend/src/pages/chat/` [crates/product/ironclaw_webui/frontend/scripts/check-bundle-budgets.ts]() and supported by backend handlers in `crates/product/ironclaw_webui/src/webui_v2/handlers.rs` [crates/product/ironclaw_webui/src/webui_v2/handlers.rs:1-12]. It manages:
- Real-time event streaming (`useSSE`, `useChatEvents`)
- Run tracking, message ordering, and terminal state resolution (`stream-order-memory.ts`, `run-tracking-state.ts`)
- OOBE Empty State and generated suggestions (`useSuggestions.ts`, `empty-state.tsx`)
- Activity runs and notifications
- The operator Inspector panel (`InspectorPanel`, `useInspector.ts`)

---

## 2. Event Streaming (`useSSE` and `useChatEvents`)

The browser connects to a Server-Sent Events (SSE) stream to receive live updates for active threads. The streaming transport uses `EventSourcePlus` [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useSSE.test.ts:60-134] and handles connection dropouts, last-event-id replays, and visibility states.

### Data Flow Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Client Stream and Event Pipeline"]
    BrowserTab["Browser Tab / UI"] -->|Mounts| UseSSE["useSSE.ts"]
    UseSSE -->|GET /events/{threadId}| WebUI["Axum WebUI v2 Handler"]
    WebUI -->|Stream Events| UseSSE
    UseSSE -->|WebChatV2EventFrame| UseChatEvents["useChatEvents.ts"]
    UseChatEvents -->|Dispatch Envelope| InspectorPub["publishProductInspectorEnvelope"]
    UseChatEvents -->|Update Messages| SetMessages["setMessages() / State"]
    end

    subgraph CodeEntitySpace ["Backend Routing"]
    WebUI -->|Route Pattern| StreamHandler["WEBUI_V2_PATTERN_STREAM_EVENTS"]
    StreamHandler -->|Service Call| ProductSurface["ProductSurface trait"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class BrowserTab,UseSSE,WebUI,UseChatEvents,InspectorPub,SetMessages,StreamHandler,ProductSurface default;
```
*Sources: `crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useSSE.test.ts`, `crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSSE.ts`, `crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useChatEvents.ts`, `crates/product/ironclaw_webui/src/webui_v2/router.rs`*

`useChatEvents` processes envelopes containing types like `accepted`, `running`, `capability_progress`, `capability_activity`, `final_reply`, and projection snapshots [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/useChatEvents.ts:87-128].

---

## 3. Run Tracking and State Management

Run lifecycle state is coordinated via `run-tracking-state.ts` and `stream-order-memory.ts`. Runs track:
- `settledRuns`: Runs that have completed, failed, or been cancelled, ensuring idempotent projection handling.
- `latestRunId`: The most recent run ID associated with thread capability streams.
- `promptRunId`: The run ID whose gate prompt is currently rendered on screen.

Message replacement logic (`replaceAssistantReplyForRun`) reconciles streaming chunks and replaces live assistant blocks with the final reply when a run completes [crates/product/ironclaw_webui/frontend/src/pages/chat/lib/stream-order-memory.ts:53-95].

---

## 4. OOBE Empty State and Suggestions

When a thread or workspace has no message history, `EmptyState` displays the initial landing view containing the composer and OOBE task suggestions (`useSuggestions.ts`, `suggested-task-surface.tsx`) [crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSuggestions.ts:1-21].

### OOBE State Machine Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["OOBE Suggestions Lifecycle"]
    Empty["Empty State / Landing"] -->|Load Query| FetchSugs["fetchSuggestions()"]
    FetchSugs -->|Status: empty| ShowCTA["Render Generate CTA"]
    ShowCTA -->|User Clicks Generate| PostGen["generateSuggestions() (202 Accepted)"]
    PostGen -->|Status: generating| PollState["Refetch Interval Active"]
    PollState -->|Status: ready| RenderCards["Render SuggestedTaskCard List"]
    RenderCards -->|User Approves Card| StartSug["startSuggestion(id)"]
    StartSug -->|Returns Thread/Run Binding| Navigate["Navigate to Active Thread"]
    end

    subgraph CodeEntitySpace ["React Query and API Client"]
    FetchSugs -->|Query Key| SUGGESTIONS_QUERY_KEY["SUGGESTIONS_QUERY_KEY"]
    PostGen -->|Mutation Hook| useSuggestions["useSuggestions() hook"]
    StartSug -->|Invalidate Cache| Invalidate["queryClient.invalidateQueries()"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Empty,FetchSugs,ShowCTA,PostGen,PollState,RenderCards,StartSug,Navigate,SUGGESTIONS_QUERY_KEY,useSuggestions,Invalidate default;
```
*Sources: `crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSuggestions.ts`, `crates/product/ironclaw_webui/frontend/src/pages/chat/hooks/useSuggestions.test.ts`, `crates/product/ironclaw_webui/frontend/src/pages/chat/components/empty-state.tsx`*

---

## 5. Activity Runs and Notifications

Activity runs display execution steps, including tool invocations, reasoning loops, and intermediate progress. 
The WebUI also features a server-backed notification center integrated into the header layout, driven by inbox hooks and notification mutations (`crates/product/ironclaw_webui/frontend/src/hooks/useNotifications.ts`) [crates/product/ironclaw_webui/frontend/scripts/check-bundle-budgets.ts:109-111].

---

## 6. Operator Inspector Panel

The Inspector panel (`InspectorPanel`, `useInspector.ts`) provides operators with live diagnostics, prompt inspection, tool invocation payloads, and run snapshots [crates/product/ironclaw_webui/frontend/src/pages/chat/chat.tsx:37-48].

### Inspector Architecture Diagram

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Operator Diagnostics Pipeline"]
    UserAction["Operator Action / Event Frame"] -->|Publish Envelope| InspectorPub["publishProductInspectorEnvelope"]
    InspectorPub -->|Store State| InspectorState["Inspector Shell State"]
    InspectorPanel["InspectorPanel Component"] -->|Read State| UseInspector["useInspector() Hook"]
    UseInspector -->|Fetch Artifacts| InspectorApi["inspector-api.ts"]
    end

    subgraph CodeEntitySpace ["Backend Inspector Endpoints"]
    InspectorApi -->|GET /inspector/prompt| PromptHandler["WEBUI_V2_PATTERN_INSPECTOR_PROMPT"]
    InspectorApi -->|GET /inspector/snapshot| SnapshotHandler["WEBUI_V2_PATTERN_INSPECTOR_SNAPSHOT"]
    InspectorApi -->|GET /inspector/tool| ToolHandler["WEBUI_V2_PATTERN_INSPECTOR_TOOL"]
    PromptHandler -->|ProductSurface Service| ProductSurface["ProductSurface trait"]
    SnapshotHandler -->|ProductSurface Service| ProductSurface
    ToolHandler -->|ProductSurface Service| ProductSurface
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class UserAction,InspectorPub,InspectorState,InspectorPanel,UseInspector,InspectorApi,PromptHandler,SnapshotHandler,ToolHandler,ProductSurface default;
```
*Sources: `crates/product/ironclaw_webui/frontend/src/pages/chat/chat.tsx`, `crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-panel.tsx`, `crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/useInspector.ts`, `crates/product/ironclaw_webui/frontend/src/pages/chat/inspector/inspector-api.ts`, `crates/product/ironclaw_webui/src/webui_v2/router.rs`*

---


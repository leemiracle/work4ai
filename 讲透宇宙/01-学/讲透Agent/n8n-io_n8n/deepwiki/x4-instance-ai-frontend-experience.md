<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · extra page Instance AI Frontend Experience · fetched 2026-11-13 -->

# Instance AI Frontend Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@n8n/instance-ai/src/stream/__tests__/map-chunk.test.ts](packages/@n8n/instance-ai/src/stream/__tests__/map-chunk.test.ts)
- [packages/@n8n/instance-ai/src/stream/map-chunk.ts](packages/@n8n/instance-ai/src/stream/map-chunk.ts)
- [packages/frontend/@n8n/rest-api-client/src/api/templates.ts](packages/frontend/@n8n/rest-api-client/src/api/templates.ts)
- [packages/frontend/editor-ui/src/app/components/KeyboardShortcutTooltip.vue](packages/frontend/editor-ui/src/app/components/KeyboardShortcutTooltip.vue)
- [packages/frontend/editor-ui/src/app/components/WorkflowCanvasHost.vue](packages/frontend/editor-ui/src/app/components/WorkflowCanvasHost.vue)
- [packages/frontend/editor-ui/src/app/components/WorkflowCanvasHostBody.vue](packages/frontend/editor-ui/src/app/components/WorkflowCanvasHostBody.vue)
- [packages/frontend/editor-ui/src/app/components/WorkflowPreview.test.ts](packages/frontend/editor-ui/src/app/components/WorkflowPreview.test.ts)
- [packages/frontend/editor-ui/src/app/components/WorkflowPreview.vue](packages/frontend/editor-ui/src/app/components/WorkflowPreview.vue)
- [packages/frontend/editor-ui/src/app/components/WorkflowPreviewHost.vue](packages/frontend/editor-ui/src/app/components/WorkflowPreviewHost.vue)
- [packages/frontend/editor-ui/src/app/components/transitions/SlideTransition.vue](packages/frontend/editor-ui/src/app/components/transitions/SlideTransition.vue)
- [packages/frontend/editor-ui/src/app/composables/useEditorContext.ts](packages/frontend/editor-ui/src/app/composables/useEditorContext.ts)
- [packages/frontend/editor-ui/src/app/composables/usePostMessageHandler.test.ts](packages/frontend/editor-ui/src/app/composables/usePostMessageHandler.test.ts)
- [packages/frontend/editor-ui/src/app/composables/usePostMessageHandler.ts](packages/frontend/editor-ui/src/app/composables/usePostMessageHandler.ts)
- [packages/frontend/editor-ui/src/app/composables/useWorkflowImport.test.ts](packages/frontend/editor-ui/src/app/composables/useWorkflowImport.test.ts)
- [packages/frontend/editor-ui/src/app/composables/useWorkflowImport.ts](packages/frontend/editor-ui/src/app/composables/useWorkflowImport.ts)
- [packages/frontend/editor-ui/src/app/constants/ai.ts](packages/frontend/editor-ui/src/app/constants/ai.ts)
- [packages/frontend/editor-ui/src/app/constants/experiments.ts](packages/frontend/editor-ui/src/app/constants/experiments.ts)
- [packages/frontend/editor-ui/src/app/constants/injectionKeys.ts](packages/frontend/editor-ui/src/app/constants/injectionKeys.ts)
- [packages/frontend/editor-ui/src/app/css/index.scss](packages/frontend/editor-ui/src/app/css/index.scss)
- [packages/frontend/editor-ui/src/app/css/plugins/index.scss](packages/frontend/editor-ui/src/app/css/plugins/index.scss)
- [packages/frontend/editor-ui/src/app/dev/i18nHmr.ts](packages/frontend/editor-ui/src/app/dev/i18nHmr.ts)
- [packages/frontend/editor-ui/src/app/layouts/BaseLayout.vue](packages/frontend/editor-ui/src/app/layouts/BaseLayout.vue)
- [packages/frontend/editor-ui/src/app/layouts/DemoLayout.test.ts](packages/frontend/editor-ui/src/app/layouts/DemoLayout.test.ts)
- [packages/frontend/editor-ui/src/app/layouts/DemoLayout.vue](packages/frontend/editor-ui/src/app/layouts/DemoLayout.vue)
- [packages/frontend/editor-ui/src/app/layouts/WorkflowLayout.test.ts](packages/frontend/editor-ui/src/app/layouts/WorkflowLayout.test.ts)
- [packages/frontend/editor-ui/src/app/layouts/WorkflowLayout.vue](packages/frontend/editor-ui/src/app/layouts/WorkflowLayout.vue)
- [packages/frontend/editor-ui/src/app/layouts/documentStoreNullWindow.test.ts](packages/frontend/editor-ui/src/app/layouts/documentStoreNullWindow.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentSessionHistoryDropdown.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentSessionHistoryDropdown.test.ts)
- [packages/frontend/editor-ui/src/features/ai/assistant/components/Agent/CreditsSettingsDropdown.test.ts](packages/frontend/editor-ui/src/features/ai/assistant/components/Agent/CreditsSettingsDropdown.test.ts)
- [packages/frontend/editor-ui/src/features/ai/assistant/components/Agent/CreditsSettingsDropdown.vue](packages/frontend/editor-ui/src/features/ai/assistant/components/Agent/CreditsSettingsDropdown.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiEmptyView.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiEmptyView.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiThreadView.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiThreadView.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiAgentPreview.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiAgentPreview.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiArtifactsPanel.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiArtifactsPanel.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiConfirmationPanel.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiConfirmationPanel.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiCredentialSetup.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiCredentialSetup.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiEmptyView.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiEmptyView.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiInput.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiInput.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiMarkdown.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiMarkdown.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiPreviewTabBar.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiPreviewTabBar.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiQuestions.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiQuestions.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiThreadView.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiThreadView.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiWorkflowPreview.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/InstanceAiWorkflowPreview.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/agentTimeline.utils.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/agentTimeline.utils.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/artifactThread.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/artifactThread.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/canvasPreview.utils.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/canvasPreview.utils.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/createThreadComponentRenderer.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/createThreadComponentRenderer.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/instanceAi.threadRuntime.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/instanceAi.threadRuntime.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useCanvasPreview.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useCanvasPreview.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useInstanceAiHandoff.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useInstanceAiHandoff.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useOpenArtifactTabs.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useOpenArtifactTabs.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useProjectResourceSearch.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useProjectResourceSearch.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useResourceRegistry.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useResourceRegistry.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useResponseFeedback.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/useResponseFeedback.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/agentTimeline.utils.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/agentTimeline.utils.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/artifactPreviewMemory.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/artifactPreviewMemory.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/artifactThread.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/artifactThread.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/__tests__/assistantArtifactMessages.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/__tests__/assistantArtifactMessages.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/assistantArtifactMessages.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/assistantArtifactMessages.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/canvasPreview.utils.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/canvasPreview.utils.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/AgentBuildingIndicator.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/AgentBuildingIndicator.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/AgentTimeline.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/AgentTimeline.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/DomainAccessApproval.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/DomainAccessApproval.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/GatewayResourceDecision.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/GatewayResourceDecision.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiAgentPreview.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiAgentPreview.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiArtifactsPanel.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiArtifactsPanel.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiConfirmationPanel.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiConfirmationPanel.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiConversation.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiConversation.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiCredentialSetup.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiCredentialSetup.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiInput.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiInput.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiMarkdown.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiMarkdown.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiPreviewTabBar.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiPreviewTabBar.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiQuestions.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiQuestions.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiViewHeader.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiViewHeader.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiWorkflowPreview.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiWorkflowPreview.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/__tests__/InstanceAiConversation.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/components/__tests__/InstanceAiConversation.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/__tests__/InstanceAiViewHeader.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/components/__tests__/InstanceAiViewHeader.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/composables/useInstanceAiHandoff.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/composables/useInstanceAiHandoff.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/composables/useInstanceAiWorkflowPreviewExecution.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/composables/useInstanceAiWorkflowPreviewExecution.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/composables/useOpenArtifactTabs.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/composables/useOpenArtifactTabs.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/composables/useProjectResourceSearch.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/composables/useProjectResourceSearch.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/confirmationKinds.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/confirmationKinds.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/embed/InstanceAiChatPanel.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/embed/InstanceAiChatPanel.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/embed/__tests__/InstanceAiChatPanel.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/embed/__tests__/InstanceAiChatPanel.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.memory.api.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.memory.api.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.threadRuntime.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.threadRuntime.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/useCanvasPreview.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/useCanvasPreview.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/useResourceRegistry.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/useResourceRegistry.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/useResponseFeedback.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/useResponseFeedback.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/workflowSetup/components/WorkflowSetupCard.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/workflowSetup/components/WorkflowSetupCard.vue)
- [packages/frontend/editor-ui/src/features/workflows/templates/recommendations/components/RecommendedTemplateCard.vue](packages/frontend/editor-ui/src/features/workflows/templates/recommendations/components/RecommendedTemplateCard.vue)
- [packages/frontend/editor-ui/src/features/workflows/templates/utils/templateActions.ts](packages/frontend/editor-ui/src/features/workflows/templates/utils/templateActions.ts)
- [packages/frontend/editor-ui/src/features/workflows/templates/views/TemplatesWorkflowView.vue](packages/frontend/editor-ui/src/features/workflows/templates/views/TemplatesWorkflowView.vue)
- [packages/frontend/editor-ui/src/features/workflows/workflowHistory/components/WorkflowHistoryContent.test.ts](packages/frontend/editor-ui/src/features/workflows/workflowHistory/components/WorkflowHistoryContent.test.ts)
- [packages/frontend/editor-ui/src/features/workflows/workflowHistory/components/_timeline.scss](packages/frontend/editor-ui/src/features/workflows/workflowHistory/components/_timeline.scss)

</details>



## Purpose and Scope
This document details the frontend architecture, component hierarchy, and data flows for n8n's Instance AI feature. It covers `InstanceAiView` and `InstanceAiThreadView` [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiThreadView.vue:1-53](), thread runtime Server-Sent Event (SSE) streaming management [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.threadRuntime.ts:1-187](), confirmation and plan review panels [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiConfirmationPanel.vue:1-120](), artifact panels [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiThreadView.vue:43](), canvas preview mechanics [packages/frontend/editor-ui/src/features/ai/instanceAi/useCanvasPreview.ts:1-194](), credential setup [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiCredentialSetup.vue:1-40](), and settings integration views.

---

## 1. Architecture and Component Hierarchy

The Instance AI user interface centers around `InstanceAiView.vue`, which routes state between the onboarding experience, prompt selectors (`InstanceAiEmptyView.vue`) [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiEmptyView.vue:1-105](), and active conversation threads (`InstanceAiThreadView.vue`) [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiThreadView.vue:40-53]().

```mermaid
graph TD
    Root["InstanceAiView"] -->|SetupIncomplete| Onboard["InstanceAiOnboardingView"]
    Root -->|RouteEmpty| Empty["InstanceAiEmptyView"]
    Root -->|RouteThread| Thread["InstanceAiThreadView"]
    Thread --> Conv["InstanceAiConversation"]
    Thread --> Artifacts["InstanceAiArtifactsPanel"]
    Thread --> WorkflowPrev["InstanceAiWorkflowPreview"]
    Thread --> AgentPrev["InstanceAiAgentPreview"]
    Empty --> Input["InstanceAiInput"]
    Conv --> Input
```
Sources:
- [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiThreadView.vue:1-53]()
- [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiEmptyView.vue:1-105]()

### Natural Language Space to Code Entity Space: Component Mapping

This diagram links conceptual assistant interface features to their underlying implementation files and symbols.

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        NL1["ActiveConversationThread"]
        NL2["PromptInputComposer"]
        NL3["GeneratedArtifactsPanel"]
        NL4["GlobalInstanceStateStore"]
    end
    subgraph CodeEntitySpace
        CE1["InstanceAiThreadView.vue"]
        CE2["InstanceAiInput.vue"]
        CE3["InstanceAiArtifactsPanel.vue"]
        CE4["useInstanceAiStore"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
Sources:
- [packages/frontend/editor-ui/src/features/ai/instanceAi/InstanceAiThreadView.vue:1-76]()
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiInput.vue:1-40]()

---

## 2. Thread Runtime and SSE Streaming

Each conversation thread utilizes a dedicated `ThreadRuntime` instance managed by `useInstanceAiStore` [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.store.ts:27-28](). The runtime coordinates historical message hydration, SSE connection lifecycle, and event reduction (`reduceEvent`) to update reactive message trees [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.threadRuntime.ts:60-70]().

```mermaid
sequenceDiagram
    autonumber
    participant UI as "InstanceAiThreadView"
    participant Store as "useInstanceAiStore"
    participant Runtime as "ThreadRuntime"
    participant API as "BackendSSEEndpoint"

    UI->>Store: "getOrCreateRuntime(threadId)"
    Store->>Runtime: "createThreadRuntime(threadId)"
    Runtime->>API: "fetchThreadMessages() & fetchThreadStatus()"
    API-->>Runtime: "Historical Messages & Status"
    Runtime->>API: "Open EventSource SSE Connection"
    API-->>Runtime: "Stream InstanceAiEvents (run-start, text-delta)"
    Runtime->>Runtime: "reduceEvent() updates reactive tree"
    Runtime-->>UI: "Trigger reactive view updates"
```
Sources:
- [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.store.ts:27-28]()
- [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.threadRuntime.ts:60-70]()

### Natural Language Space to Code Entity Space: Runtime Mapping

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        NL_STREAM["RealTimeAssistantStream"]
        NL_STATE["ThreadHydrationAndStatus"]
        NL_REDUCE["IncrementalEventReducer"]
    end
    subgraph CodeEntitySpace
        CE_STREAM["ThreadRuntime.connectSSE()"]
        CE_STATE["fetchThreadStatusApi()"]
        CE_REDUCE["reduceEvent()"]
    end
    NL_STREAM --> CE_STREAM
    NL_STATE --> CE_STATE
    NL_REDUCE --> CE_REDUCE
```
Sources:
- [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.threadRuntime.ts:60-70]()
- [packages/frontend/editor-ui/src/features/ai/instanceAi/__tests__/instanceAi.threadRuntime.test.ts:209]()

---

## 3. Canvas Preview and Artifacts Panel

The `useCanvasPreview` composable manages produced assistant outputs such as workflows, data tables, and agents [packages/frontend/editor-ui/src/features/ai/instanceAi/useCanvasPreview.ts:62-101](). It derives tab metadata from the resource registry and syncs active selections.

- `artifactTabs`: Computed list of produced resources [packages/frontend/editor-ui/src/features/ai/instanceAi/useCanvasPreview.ts:101-143]()
- `InstanceAiWorkflowPreview.vue`: Renders workflow canvases via `WorkflowCanvasHost` [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiWorkflowPreview.vue:1-50]()
- `InstanceAiArtifactsPanel.vue`: Manages tabbed navigation across produced artifacts.

```mermaid
graph TD
    CP["useCanvasPreview"] --> Tabs["artifactTabs (computed)"]
    Tabs --> WF["InstanceAiWorkflowPreview"]
    Tabs --> DT["InstanceAiDataTablePreview"]
    Tabs --> AG["InstanceAiAgentPreview"]
    CP --> Active["activeTabId (ref)"]
    Active --> ActiveWF["activeWorkflowId"]
    Active --> ActiveDT["activeDataTableId"]
```
Sources:
- [packages/frontend/editor-ui/src/features/ai/instanceAi/useCanvasPreview.ts:62-192]()
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiWorkflowPreview.vue:1-50]()

---

## 4. Confirmation and Plan Review Panels

`InstanceAiConfirmationPanel.vue` renders human-in-the-loop validation requests in two distinct display modes [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiConfirmationPanel.vue:44-56]():
- `inline`: Renders multi-step review forms, credential setup, and resource decisions directly in the chat timeline.
- `floating`: Replaces the prompt composer input for single-click approvals, preventing stack overflow by showing only the oldest pending item.

```mermaid
sequenceDiagram
    autonumber
    participant Agent as "AI Orchestrator"
    participant BE as "Backend SSE"
    participant RT as "ThreadRuntime"
    participant UI as "InstanceAiConfirmationPanel"

    Agent->>BE: "Emit tool-call confirmation request"
    BE->>RT: "SSE confirmation-required event"
    RT-->>UI: "Set thread.isAwaitingConfirmation = true"
    UI->>UI: "Render inline or floating approval card"
    UI->>RT: "postConfirmation(requestId, decision)"
    RT->>BE: "POST approval decision payload"
    BE-->>RT: "Resume event stream"
```
Sources:
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiConfirmationPanel.vue:44-120]()
- [packages/frontend/editor-ui/src/features/ai/instanceAi/instanceAi.threadRuntime.ts:51]()

---

## 5. Credential Setup and Settings Views

Instance AI requires secure access to model providers, sandbox runners, and gateway tools. 
- `InstanceAiCredentialSetup.vue` handles interactive credential binding, supporting OAuth and manual key configurations required by agent tools [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiCredentialSetup.vue:1-40]().
- Global settings are maintained via `SettingsInstanceAiView.vue`, utilizing composables to manage model selections, sandbox provider backends (e.g., `n8n-sandbox` vs `Daytona`), and feature flags [packages/frontend/editor-ui/src/features/ai/instanceAi/views/SettingsInstanceAiView.vue:1-200]().

```mermaid
graph TD
    Settings["SettingsInstanceAiView"] --> Config["useInstanceAiConfiguration"]
    Settings --> Test["useInstanceCredentialTest"]
    Config --> Model["Model Credential Selection"]
    Config --> Sandbox["Sandbox Provider Selection"]
    Config --> MCP["MCP Gateway Settings"]
    Settings --> CredSetup["InstanceAiCredentialSetup"]
```
Sources:
- [packages/frontend/editor-ui/src/features/ai/instanceAi/components/InstanceAiCredentialSetup.vue:1-40]()
- [packages/frontend/editor-ui/src/features/ai/instanceAi/views/SettingsInstanceAiView.vue:1-200]()

---


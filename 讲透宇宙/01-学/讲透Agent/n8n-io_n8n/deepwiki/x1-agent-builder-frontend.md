<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · extra page Agent Builder Frontend · fetched 2026-11-13 -->

# Agent Builder Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@n8n/agents/src/runtime/__tests__/model-factory.test.ts](packages/@n8n/agents/src/runtime/__tests__/model-factory.test.ts)
- [packages/@n8n/agents/src/runtime/model/__tests__/provider-credentials.test.ts](packages/@n8n/agents/src/runtime/model/__tests__/provider-credentials.test.ts)
- [packages/@n8n/agents/src/runtime/model/model-factory.ts](packages/@n8n/agents/src/runtime/model/model-factory.ts)
- [packages/@n8n/agents/src/runtime/model/provider-credentials.ts](packages/@n8n/agents/src/runtime/model/provider-credentials.ts)
- [packages/@n8n/api-types/src/agent-sse.ts](packages/@n8n/api-types/src/agent-sse.ts)
- [packages/cli/src/modules/agents/__tests__/agent-sse-stream.test.ts](packages/cli/src/modules/agents/__tests__/agent-sse-stream.test.ts)
- [packages/cli/src/modules/agents/agent-sse-stream.ts](packages/cli/src/modules/agents/agent-sse-stream.ts)
- [packages/cli/src/modules/agents/json-config/__tests__/model-config.test.ts](packages/cli/src/modules/agents/json-config/__tests__/model-config.test.ts)
- [packages/cli/src/modules/agents/json-config/model-config.ts](packages/cli/src/modules/agents/json-config/model-config.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentBuilderEditorColumn.spec.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentBuilderEditorColumn.spec.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentBuilderHeader.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentBuilderHeader.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentBuilderView.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentBuilderView.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentCapabilitiesSection.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentCapabilitiesSection.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentCard.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentCard.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentChatMessageList.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentChatMessageList.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentChatPanel.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentChatPanel.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentChatToolSteps.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentChatToolSteps.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentFilesPanel.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentFilesPanel.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentHeaders.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentHeaders.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentInfoPanel.spec.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentInfoPanel.spec.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentModal.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentModal.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentPublishButton.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentPublishButton.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentRegistryMcpConfigForm.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentRegistryMcpConfigForm.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentSchedulesRow.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentSchedulesRow.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentSessionTimelineView.spec.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentSessionTimelineView.spec.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentSessionsListView.spec.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentSessionsListView.spec.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentSkillModal.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentSkillModal.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentSkillUpload.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentSkillUpload.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentSkillViewer.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentSkillViewer.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentTriggersSection.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentTriggersSection.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/AgentValidationTooltip.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/AgentValidationTooltip.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/useAgentBuilderSession.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/useAgentBuilderSession.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/useAgentCapabilitiesActions.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/useAgentCapabilitiesActions.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/useAgentChatStream.test.ts](packages/frontend/editor-ui/src/features/agents/__tests__/useAgentChatStream.test.ts)
- [packages/frontend/editor-ui/src/features/agents/__tests__/utils/AgentModalTestStub.ts](packages/frontend/editor-ui/src/features/agents/__tests__/utils/AgentModalTestStub.ts)
- [packages/frontend/editor-ui/src/features/agents/agents-design-language.md](packages/frontend/editor-ui/src/features/agents/agents-design-language.md)
- [packages/frontend/editor-ui/src/features/agents/channels/teams/useTeamsSetupRestart.ts](packages/frontend/editor-ui/src/features/agents/channels/teams/useTeamsSetupRestart.ts)
- [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue](packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderHeader.vue](packages/frontend/editor-ui/src/features/agents/components/AgentBuilderHeader.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentCapabilitiesSection.types.ts](packages/frontend/editor-ui/src/features/agents/components/AgentCapabilitiesSection.types.ts)
- [packages/frontend/editor-ui/src/features/agents/components/AgentCapabilitiesSection.utils.ts](packages/frontend/editor-ui/src/features/agents/components/AgentCapabilitiesSection.utils.ts)
- [packages/frontend/editor-ui/src/features/agents/components/AgentCapabilitiesSection.vue](packages/frontend/editor-ui/src/features/agents/components/AgentCapabilitiesSection.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentCard.vue](packages/frontend/editor-ui/src/features/agents/components/AgentCard.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentChatHostEvents.vue](packages/frontend/editor-ui/src/features/agents/components/AgentChatHostEvents.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentChatMessageList.vue](packages/frontend/editor-ui/src/features/agents/components/AgentChatMessageList.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentChatPanel.vue](packages/frontend/editor-ui/src/features/agents/components/AgentChatPanel.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentChatToolSteps.vue](packages/frontend/editor-ui/src/features/agents/components/AgentChatToolSteps.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentChipRow.vue](packages/frontend/editor-ui/src/features/agents/components/AgentChipRow.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentConfirmationModal.vue](packages/frontend/editor-ui/src/features/agents/components/AgentConfirmationModal.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentFilesPanel.vue](packages/frontend/editor-ui/src/features/agents/components/AgentFilesPanel.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentInfoPanel.vue](packages/frontend/editor-ui/src/features/agents/components/AgentInfoPanel.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentItemContextMenu.vue](packages/frontend/editor-ui/src/features/agents/components/AgentItemContextMenu.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentPanel.vue](packages/frontend/editor-ui/src/features/agents/components/AgentPanel.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentPanelHeader.vue](packages/frontend/editor-ui/src/features/agents/components/AgentPanelHeader.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentPublishButton.vue](packages/frontend/editor-ui/src/features/agents/components/AgentPublishButton.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentRegistryMcpConfigForm.vue](packages/frontend/editor-ui/src/features/agents/components/AgentRegistryMcpConfigForm.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentSchedulesRow.vue](packages/frontend/editor-ui/src/features/agents/components/AgentSchedulesRow.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentSessionTimelineHeader.vue](packages/frontend/editor-ui/src/features/agents/components/AgentSessionTimelineHeader.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentSkillFileNav.vue](packages/frontend/editor-ui/src/features/agents/components/AgentSkillFileNav.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentSkillModal.vue](packages/frontend/editor-ui/src/features/agents/components/AgentSkillModal.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentSkillViewer.vue](packages/frontend/editor-ui/src/features/agents/components/AgentSkillViewer.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentSkillsSection.vue](packages/frontend/editor-ui/src/features/agents/components/AgentSkillsSection.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentTriggersSection.vue](packages/frontend/editor-ui/src/features/agents/components/AgentTriggersSection.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentValidationTooltip.vue](packages/frontend/editor-ui/src/features/agents/components/AgentValidationTooltip.vue)
- [packages/frontend/editor-ui/src/features/agents/components/AgentVectorStoresPanel.vue](packages/frontend/editor-ui/src/features/agents/components/AgentVectorStoresPanel.vue)
- [packages/frontend/editor-ui/src/features/agents/components/modals/AgentModal.vue](packages/frontend/editor-ui/src/features/agents/components/modals/AgentModal.vue)
- [packages/frontend/editor-ui/src/features/agents/components/modals/AgentModalMultiStep.vue](packages/frontend/editor-ui/src/features/agents/components/modals/AgentModalMultiStep.vue)
- [packages/frontend/editor-ui/src/features/agents/components/skillVersions/SkillVersionTimeline.vue](packages/frontend/editor-ui/src/features/agents/components/skillVersions/SkillVersionTimeline.vue)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentBuilderSession.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentBuilderSession.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentCapabilitiesActions.test.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentCapabilitiesActions.test.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentCapabilitiesActions.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentCapabilitiesActions.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentCapabilityIssueMessages.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentCapabilityIssueMessages.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentChannelRemoval.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentChannelRemoval.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentChatStream.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentChatStream.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentSkillImport.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentSkillImport.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentThreadsApi.ts](packages/frontend/editor-ui/src/features/agents/composables/useAgentThreadsApi.ts)
- [packages/frontend/editor-ui/src/features/agents/composables/useSkillVersions.ts](packages/frontend/editor-ui/src/features/agents/composables/useSkillVersions.ts)
- [packages/frontend/editor-ui/src/features/agents/utils/__tests__/agentSkillExport.test.ts](packages/frontend/editor-ui/src/features/agents/utils/__tests__/agentSkillExport.test.ts)
- [packages/frontend/editor-ui/src/features/agents/utils/__tests__/agentValidationIssueMessages.test.ts](packages/frontend/editor-ui/src/features/agents/utils/__tests__/agentValidationIssueMessages.test.ts)
- [packages/frontend/editor-ui/src/features/agents/utils/agentSkillExport.ts](packages/frontend/editor-ui/src/features/agents/utils/agentSkillExport.ts)
- [packages/frontend/editor-ui/src/features/agents/utils/agentValidationIssueMessages.ts](packages/frontend/editor-ui/src/features/agents/utils/agentValidationIssueMessages.ts)
- [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue](packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue)
- [packages/frontend/editor-ui/src/features/agents/views/AgentSessionTimelineView.vue](packages/frontend/editor-ui/src/features/agents/views/AgentSessionTimelineView.vue)
- [packages/frontend/editor-ui/src/features/agents/views/AgentSessionsListView.vue](packages/frontend/editor-ui/src/features/agents/views/AgentSessionsListView.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/AssistantAgentThreadView.vue](packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/AssistantAgentThreadView.vue)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/__tests__/AssistantAgentThreadView.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/__tests__/AssistantAgentThreadView.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/__tests__/assistantAgentThreads.test.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/__tests__/assistantAgentThreads.test.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/assistantAgentThreads.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/assistantAgentThreads.ts)
- [packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/useAssistantArtifactThread.ts](packages/frontend/editor-ui/src/features/ai/instanceAi/assistantAgent/useAssistantArtifactThread.ts)
- [packages/frontend/editor-ui/src/features/ai/shared/agentsChat/__tests__/fixtures/testInteractionExtension.ts](packages/frontend/editor-ui/src/features/ai/shared/agentsChat/__tests__/fixtures/testInteractionExtension.ts)
- [packages/frontend/editor-ui/src/features/ai/shared/agentsChat/__tests__/hostEventRenderers.test.ts](packages/frontend/editor-ui/src/features/ai/shared/agentsChat/__tests__/hostEventRenderers.test.ts)
- [packages/frontend/editor-ui/src/features/ai/shared/agentsChat/constants.ts](packages/frontend/editor-ui/src/features/ai/shared/agentsChat/constants.ts)
- [packages/frontend/editor-ui/src/features/ai/shared/agentsChat/interactionRegistry.ts](packages/frontend/editor-ui/src/features/ai/shared/agentsChat/interactionRegistry.ts)
- [packages/frontend/editor-ui/src/features/settings/context/components/SkillsTable.test.ts](packages/frontend/editor-ui/src/features/settings/context/components/SkillsTable.test.ts)
- [packages/frontend/editor-ui/src/features/settings/context/components/SkillsTable.vue](packages/frontend/editor-ui/src/features/settings/context/components/SkillsTable.vue)
- [packages/frontend/editor-ui/src/features/settings/context/views/SettingsSkillsView.test.ts](packages/frontend/editor-ui/src/features/settings/context/views/SettingsSkillsView.test.ts)
- [packages/frontend/editor-ui/src/features/settings/context/views/SettingsSkillsView.vue](packages/frontend/editor-ui/src/features/settings/context/views/SettingsSkillsView.vue)

</details>



The Agent Builder Frontend, implemented primarily in `AgentBuilderView.vue` [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:1-3647](), provides the user interface for creating, configuring, testing, and publishing AI agents within n8n. This page details the key components and their interactions, covering the editor column, chat panel, header, model selector, skill/capability modals, session views, and channel setup.

## Purpose and Scope

This document specifies the technical architecture, UI components, data flows, and store bindings for the Agent Builder frontend module within the `n8n` monorepo (`packages/frontend/editor-ui/src/features/agents/`) [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:1-3647](). It outlines how configuration, state management, real-time message streaming, and modal workflows operate in Vue 3.

---

## AgentBuilderView

The `AgentBuilderView.vue` component [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:1-3647]() serves as the primary container view for the Agent Builder feature. It handles agent loading, local state synchronization, autosaving, real-time web socket events via push connections, and layout resizing.

```mermaid
graph TD
    subgraph AgentBuilderViewCode["AgentBuilderView.vue"]
        A[Route Parameters: projectId, agentId] --> B[getAgent / createAgent]
        B --> C[useAgentConfig: localConfig]
        C --> D[AgentBuilderEditorColumn.vue]
        C --> E[AgentChatPanel.vue]
        C --> F[AgentBuilderHeader.vue]
        C --> G[useAgentConfigAutosave]
        G --> H[Backend API Persist]
    end
    subgraph RealTimeSync["Push Store"]
        I[usePushConnectionStore] -->|PushMessage Event| J[AgentBuilderView Watcher]
        J --> B
    end
```
Sources:
- [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:1-3647]()

`AgentBuilderView` binds several composables and stores:
*   `useRoute`, `useRouter`: Handles route parameter extraction (`projectId`, `agentId`) and navigation transitions [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:20]()
*   `useAgentConfig`: Manages draft configuration states and dirty checks [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:94]()
*   `useAgentConfigAutosave`: Automatically pushes configuration updates to the backend with debounce handling [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:102-105]()
*   `usePushConnectionStore`: Listens for live update events pushed from the server when other users modify the same agent [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:59]()

---

## Editor Column Tabs

The `AgentBuilderEditorColumn.vue` component [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:1-623]() organizes configuration parameters into structured tabs using an `N8nTabs` layout.

```mermaid
graph TD
    subgraph AgentBuilderEditorColumn["AgentBuilderEditorColumn.vue"]
        A[activeMainTab] --> B{Tab Switch}
        B -->|agent| C[AgentIdentityHeader.vue & AgentInfoPanel.vue & AgentCapabilitiesSection.vue]
        B -->|triggers| D[AgentTriggersSection.vue]
        B -->|sessions| E[AgentSessionsListView.vue]
        B -->|evals| F[AgentEvalsSection.vue]
    end
```
Sources:
- [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:1-623]()

Key sections inside the editor column include:
*   **Agent Tab**: Houses identity information, instructions, tool capabilities via `AgentCapabilitiesSection.vue`, skills via `AgentSkillsSection.vue`, file management via `AgentFilesPanel.vue`, memory settings, and sub-agents [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:22-37]().
*   **Triggers Tab**: Manages connected channels and ingress protocols via `AgentTriggersSection.vue` [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:23]().
*   **Sessions Tab**: Embeds `AgentSessionsListView.vue` to inspect execution history and transcripts [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:19]().
*   **Evals Tab**: Renders evaluation definitions and automated test runs via `AgentEvalsSection.vue` [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:35]().

---

## Header and Publish Button

`AgentBuilderHeader.vue` [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderHeader.vue:1-402]() exposes breadcrumbs, an agent selector dropdown, configuration validation warnings, and the publish orchestration widget (`AgentPublishButton.vue`).

```mermaid
graph TD
    subgraph AgentBuilderHeader["AgentBuilderHeader.vue"]
        A[Project Breadcrumb] --> B[N8nBreadcrumbs]
        C[Agent Switcher Dropdown] --> D[emit: switch-agent]
        E[AgentPublishButton.vue] --> F{Validation Check}
        F -->|Valid| G[Publish API Request]
        F -->|Invalid| H[Display Validation Issues]
    end
```
Sources:
- [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderHeader.vue:1-402]()

The header tracks `saveStatus` (`idle`, `saving`, `saved`) and `configValidationStatus` to gate publication flows if required tools or models are misconfigured [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderHeader.vue:42-47]().

---

## Chat Panel and Streaming

`AgentChatPanel.vue` [packages/frontend/editor-ui/src/features/agents/components/AgentChatPanel.vue:1-2018]() implements the conversational interface for interacting with the agent draft or its production channel. It integrates `useAgentChatStream` [packages/frontend/editor-ui/src/features/agents/composables/useAgentChatStream.ts:1-2050]() to handle Server-Sent Events (SSE), tool execution suspensions, and message queue management.

```mermaid
graph TD
    subgraph AgentChatPanel["AgentChatPanel.vue"]
        A[ChatInputBase.vue] -->|Submit Message / Files| B[useAgentChatStream.ts]
        B -->|SSE Stream / PushConnection| C[Backend Agent Runner]
        C -->|Token Chunks / Tool Calls| B
        B --> D[AgentChatMessageList.vue]
        B --> E[ApprovalCard.vue / Interactive Extensions]
    end
```
Sources:
- [packages/frontend/editor-ui/src/features/agents/components/AgentChatPanel.vue:1-2018]()
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentChatStream.ts:1-2050]()

Key streaming behaviors managed by `useAgentChatStream`:
*   **Attachment Handling**: Validates payload limits against `MAX_AGENT_CHAT_ATTACHMENT_SIZE_BYTES` and max count boundaries [packages/frontend/editor-ui/src/features/agents/components/AgentChatPanel.vue:34-36]().
*   **Interactive Tools & Approvals**: Renders specialized components like `ApprovalCard.vue` when an agent suspends execution waiting for human-in-the-loop tool approval (`APPROVAL_TOOL_NAME`, `WAIT_TOOL_NAME`) [packages/frontend/editor-ui/src/features/agents/components/AgentChatPanel.vue:32-33,94]().
*   **Queue Steering**: Allows users to reorder, cancel, or steer queued messages mid-execution via `ChatMessageQueue.vue` [packages/frontend/editor-ui/src/features/agents/components/AgentChatPanel.vue:44]().

---

## Model Selector

Model selection is embedded within `AgentInfoPanel.vue` inside the editor column. It interacts with the credential and model discovery services to let users pick provider models (e.g., Anthropic, OpenAI) bound to the agent configuration [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:112-118]().

---

## Skills and Capabilities Modals

Modals like `AgentSkillModal.vue` [packages/frontend/editor-ui/src/features/agents/components/AgentSkillModal.vue:1-1791]() manage the creation and modification of agent skill definitions, instructions, and reference files.

```mermaid
graph TD
    subgraph AgentSkillModal["AgentSkillModal.vue"]
        A[User Input: Instructions & Reference Content] --> B[Validation Check: Max Lengths]
        B -->|Passed| C[ToolsConnectionModal.vue / Skill Import]
        C --> D[onConfirm Payload]
        D --> E[Save Agent Skill API]
    end
```
Sources:
- [packages/frontend/editor-ui/src/features/agents/components/AgentSkillModal.vue:1-1791]()

Features supported by `AgentSkillModal`:
*   Enforcement of `AGENT_SKILL_INSTRUCTIONS_MAX_LENGTH` and `AGENT_SKILL_REFERENCE_CONTENT_MAX_LENGTH` constraints [packages/frontend/editor-ui/src/features/agents/components/AgentSkillModal.vue:8-9]().
*   Integration with `ToolsConnectionModal.vue` for attaching hub tools and capabilities [packages/frontend/editor-ui/src/features/agents/components/AgentSkillModal.vue:43]().
*   Version history tracking and diff viewing using `SkillVersionTimeline.vue` and `SkillVersionDiff.vue` [packages/frontend/editor-ui/src/features/agents/components/AgentSkillModal.vue:62-63]().

---

## Sessions List and Timeline Views

Historical interactions and debugging traces are organized through `AgentSessionsListView.vue` [packages/frontend/editor-ui/src/features/agents/views/AgentSessionsListView.vue:1-716]() and timeline subcomponents.

```mermaid
graph TD
    subgraph SessionsView["AgentSessionsListView.vue"]
        A[Fetch Agent Sessions] --> B[Pagination & Filtering]
        B --> C[Select Session Item]
        C --> D[AgentSessionTimelineView.vue]
        D --> E[Inspect Tool Steps & Latency]
    end
```
Sources:
- [packages/frontend/editor-ui/src/features/agents/views/AgentSessionsListView.vue:1-716]()

---

## Channel Setup Modals

Managed through `AgentTriggersSection.vue` within the editor column, channel setup configuration dialogs allow binding external integrations (such as Slack, WhatsApp, and Webhook endpoints) to the agent runner [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:23](). Users configure target credentials, auth scopes, and validation parameters prior to production rollout.

Sources:
- [packages/frontend/editor-ui/src/features/agents/views/AgentBuilderView.vue:1-3647]()
- [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderEditorColumn.vue:1-623]()
- [packages/frontend/editor-ui/src/features/agents/components/AgentBuilderHeader.vue:1-402]()
- [packages/frontend/editor-ui/src/features/agents/components/AgentChatPanel.vue:1-2018]()
- [packages/frontend/editor-ui/src/features/agents/composables/useAgentChatStream.ts:1-2050]()
- [packages/frontend/editor-ui/src/features/agents/components/AgentSkillModal.vue:1-1791]()
- [packages/frontend/editor-ui/src/features/agents/views/AgentSessionsListView.vue:1-716]()

---


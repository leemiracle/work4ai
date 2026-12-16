<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · page 4 Agents & Chat · fetched 2026-11-19 -->

# Agents & Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/app/api/integrations/slack/constants.ts](apps/api/src/app/api/integrations/slack/constants.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/ChatPane.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/ChatPane.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/components/AcpChatPane/AcpChatPane.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/components/AcpChatPane/AcpChatPane.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/components/AcpChatPane/utils/sessionInfoFromState/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/components/AcpChatPane/utils/sessionInfoFromState/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/components/AcpChatPane/utils/sessionInfoFromState/sessionInfoFromState.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/components/AcpChatPane/utils/sessionInfoFromState/sessionInfoFromState.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/components/AcpChatPane/utils/sessionInfoFromState/sessionInfoFromState.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/components/AcpChatPane/utils/sessionInfoFromState/sessionInfoFromState.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/utils/sessionInfoPaneData/sessionInfoPaneData.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/utils/sessionInfoPaneData/sessionInfoPaneData.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/utils/sessionInfoPaneData/sessionInfoPaneData.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatPane/utils/sessionInfoPaneData/sessionInfoPaneData.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatSession/components/Composer/Composer.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatSession/components/Composer/Composer.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatSession/components/SessionView/SessionView.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatSession/components/SessionView/SessionView.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/hooks/useSurfaceFork/useSurfaceFork.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/hooks/useSurfaceFork/useSurfaceFork.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/utils/savedChatMode/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/utils/savedChatMode/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/utils/savedChatMode/savedChatMode.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/utils/savedChatMode/savedChatMode.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/utils/savedChatMode/savedChatMode.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/utils/savedChatMode/savedChatMode.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/components/WorkspaceCreateErrorState/WorkspaceCreateErrorState.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/components/WorkspaceCreateErrorState/WorkspaceCreateErrorState.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/DashboardNewWorkspaceForm/PromptGroup/hooks/useSubmitWorkspace/useSubmitWorkspace.ts](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/DashboardNewWorkspaceForm/PromptGroup/hooks/useSubmitWorkspace/useSubmitWorkspace.ts)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/NewWorkspaceScreen.tsx](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/NewWorkspaceScreen.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/components/SamplePrompts/SamplePrompts.tsx](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/components/SamplePrompts/SamplePrompts.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/components/SamplePrompts/constants.ts](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/NewWorkspaceScreen/components/SamplePrompts/constants.ts)
- [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/index.ts](apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/tabOrder.ts](apps/desktop/src/renderer/routes/_authenticated/providers/CollectionsProvider/dashboardSidebarLocal/tabOrder.ts)
- [apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageDrilldownPage/UsageDrilldownPage.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageDrilldownPage/UsageDrilldownPage.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageHistorySection/components/UsageModelTable/UsageModelTable.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageHistorySection/components/UsageModelTable/UsageModelTable.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageHistorySection/constants.ts](apps/desktop/src/renderer/routes/_authenticated/settings/usage/components/UsageHistorySection/constants.ts)
- [apps/desktop/src/renderer/stores/v2-workspace-create-defaults.ts](apps/desktop/src/renderer/stores/v2-workspace-create-defaults.ts)
- [apps/desktop/src/renderer/stores/workspace-creates/index.ts](apps/desktop/src/renderer/stores/workspace-creates/index.ts)
- [apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts](apps/desktop/src/renderer/stores/workspace-creates/useWorkspaceCreates.ts)
- [docs/agent-model-catalog.md](docs/agent-model-catalog.md)
- [packages/chat-runtime/src/commands/commands/commands.test.ts](packages/chat-runtime/src/commands/commands/commands.test.ts)
- [packages/chat-runtime/src/commands/commands/commands.ts](packages/chat-runtime/src/commands/commands/commands.ts)
- [packages/chat-runtime/src/commands/commands/commandsRecovery.test.ts](packages/chat-runtime/src/commands/commands/commandsRecovery.test.ts)
- [packages/chat-runtime/src/commands/commands/commandsSelections.test.ts](packages/chat-runtime/src/commands/commands/commandsSelections.test.ts)
- [packages/chat-runtime/src/harness/acp/acpAdapter.test.ts](packages/chat-runtime/src/harness/acp/acpAdapter.test.ts)
- [packages/chat-runtime/src/harness/acp/acpAdapter.ts](packages/chat-runtime/src/harness/acp/acpAdapter.ts)
- [packages/chat-runtime/src/harness/acp/wire.ts](packages/chat-runtime/src/harness/acp/wire.ts)
- [packages/chat-runtime/src/sessions/liveSession/liveSession.test.ts](packages/chat-runtime/src/sessions/liveSession/liveSession.test.ts)
- [packages/chat-runtime/src/sessions/liveSession/liveSession.ts](packages/chat-runtime/src/sessions/liveSession/liveSession.ts)
- [packages/chat-runtime/src/sessions/registry/registry.ts](packages/chat-runtime/src/sessions/registry/registry.ts)
- [packages/chat-ui/src/components/PromptInput/components/ComposerBody/ComposerBody.test.tsx](packages/chat-ui/src/components/PromptInput/components/ComposerBody/ComposerBody.test.tsx)
- [packages/chat-ui/src/components/PromptInput/components/ComposerBody/ComposerBody.tsx](packages/chat-ui/src/components/PromptInput/components/ComposerBody/ComposerBody.tsx)
- [packages/chat-ui/src/components/PromptInput/components/ComposerBody/utils/getFormatShortcutTarget/getFormatShortcutTarget.test.ts](packages/chat-ui/src/components/PromptInput/components/ComposerBody/utils/getFormatShortcutTarget/getFormatShortcutTarget.test.ts)
- [packages/chat-ui/src/components/PromptInput/components/ComposerBody/utils/getFormatShortcutTarget/getFormatShortcutTarget.ts](packages/chat-ui/src/components/PromptInput/components/ComposerBody/utils/getFormatShortcutTarget/getFormatShortcutTarget.ts)
- [packages/chat-ui/src/components/PromptInput/components/ComposerBody/utils/getFormatShortcutTarget/index.ts](packages/chat-ui/src/components/PromptInput/components/ComposerBody/utils/getFormatShortcutTarget/index.ts)
- [packages/chat-ui/src/components/PromptInput/types.ts](packages/chat-ui/src/components/PromptInput/types.ts)
- [packages/chat/src/core/config/sessionSelections.test.ts](packages/chat/src/core/config/sessionSelections.test.ts)
- [packages/chat/src/core/config/sessionSelections.ts](packages/chat/src/core/config/sessionSelections.ts)
- [packages/chat/src/protocol/commands.ts](packages/chat/src/protocol/commands.ts)
- [packages/host-service/src/trpc/router/agents/agents.test.ts](packages/host-service/src/trpc/router/agents/agents.test.ts)
- [packages/host-service/src/trpc/router/agents/agents.ts](packages/host-service/src/trpc/router/agents/agents.ts)
- [packages/host-service/src/trpc/router/agents/index.ts](packages/host-service/src/trpc/router/agents/index.ts)
- [packages/host-service/src/trpc/router/usage/history/entries.ts](packages/host-service/src/trpc/router/usage/history/entries.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes-homes.test.ts](packages/host-service/src/trpc/router/usage/history/hermes-homes.test.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes-homes.ts](packages/host-service/src/trpc/router/usage/history/hermes-homes.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes-rows.test.ts](packages/host-service/src/trpc/router/usage/history/hermes-rows.test.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes-rows.ts](packages/host-service/src/trpc/router/usage/history/hermes-rows.ts)
- [packages/host-service/src/trpc/router/usage/history/hermes.ts](packages/host-service/src/trpc/router/usage/history/hermes.ts)
- [packages/host-service/src/trpc/router/usage/history/model-provider.test.ts](packages/host-service/src/trpc/router/usage/history/model-provider.test.ts)
- [packages/host-service/src/trpc/router/usage/history/model-provider.ts](packages/host-service/src/trpc/router/usage/history/model-provider.ts)
- [packages/host-service/src/trpc/router/usage/history/opencode.test.ts](packages/host-service/src/trpc/router/usage/history/opencode.test.ts)
- [packages/host-service/src/trpc/router/usage/history/opencode.ts](packages/host-service/src/trpc/router/usage/history/opencode.ts)
- [packages/host-service/src/trpc/router/usage/history/pricing.test.ts](packages/host-service/src/trpc/router/usage/history/pricing.test.ts)
- [packages/host-service/src/trpc/router/usage/history/pricing.ts](packages/host-service/src/trpc/router/usage/history/pricing.ts)
- [packages/host-service/src/trpc/router/usage/types.ts](packages/host-service/src/trpc/router/usage/types.ts)
- [packages/host-service/src/trpc/router/workspace-creation/shared/adopt-existing-worktree.ts](packages/host-service/src/trpc/router/workspace-creation/shared/adopt-existing-worktree.ts)
- [packages/host-service/src/trpc/router/workspaces/workspaces.ts](packages/host-service/src/trpc/router/workspaces/workspaces.ts)
- [packages/host-service/test/integration/workspace-create-delete.integration.test.ts](packages/host-service/test/integration/workspace-create-delete.integration.test.ts)
- [packages/host-service/test/integration/workspace-create-enqueued.integration.test.ts](packages/host-service/test/integration/workspace-create-enqueued.integration.test.ts)
- [packages/shared/src/agent-models.test.ts](packages/shared/src/agent-models.test.ts)
- [packages/shared/src/agent-models.ts](packages/shared/src/agent-models.ts)
- [packages/trpc/src/router/cloud-workspace/cloud-workspace.ts](packages/trpc/src/router/cloud-workspace/cloud-workspace.ts)

</details>



## Purpose and Scope

Paradev orchestrates parallel AI coding agents across local terminal runtimes and the Agent Client Protocol (ACP). This page provides a high-level overview of the agent architecture, covering curated model catalogs, launch command composition, real-time chat execution, automations, and token usage accounting. 

For deep technical details, implementations, and configuration specs, consult the child pages linked throughout this overview.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Agent Model Selection"]
        NL2["Chat Prompt & Composition"]
        NL3["Workspace Automations"]
        NL4["Token Pricing & Usage"]
    end

    subgraph "CodeEntitySpace"
        CE1["packages/shared/src/agent-models.ts"]
        CE2["packages/host-service/src/trpc/router/agents/agents.ts"]
        CE3["packages/chat-runtime/src/harness/acp/acpAdapter.ts"]
        CE4["packages/trpc/src/router/cloud-workspace/cloud-workspace.ts"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE4
    NL4 --> CE3
```
*Sources: [packages/shared/src/agent-models.ts:1-26](), [packages/host-service/src/trpc/router/agents/agents.ts:72-114](), [packages/chat-runtime/src/harness/acp/acpAdapter.ts:1-30]()*

---

## 4.1 Agent Model Catalog & Launch Commands

Paradev maintains curated model catalogs and capability flags for terminal agents (such as Claude, Codex, Gemini, and custom harnesses). These configurations determine how agent parameters like effort levels, model variants, and execution modes are translated into concrete CLI flags or environment variables.

Command string generation handles safety sanitization, prompt transports (`argv` vs `stdin` heredocs for multi-line inputs), session resumption tokens, and explicit validation to catch unsupported model strings before launching processes [packages/host-service/src/trpc/router/agents/agents.ts:72-197](). 

For full details on presets, validation routines, and transport specifications, see [Agent Model Catalog & Launch Commands](#4.1).

*Sources: [packages/shared/src/agent-models.ts:1-66](), [packages/host-service/src/trpc/router/agents/agents.ts:72-197]*

---

## 4.2 Chat Runtime & ACP Integration

The chat subsystem (`packages/chat`, `packages/chat-runtime`) powers interactive sessions through the Agent Client Protocol (ACP). The `AcpAdapter` manages bidirectional JSON-RPC streams with background agent processes, translating raw server updates into structured timeline items, tool calls, user approvals, and model token usage updates [packages/chat-runtime/src/harness/acp/acpAdapter.ts:1-135]().

On the frontend, the chat UI (`packages/chat-ui`, `apps/desktop/.../SessionView.tsx`) uses Lexical-based prompt composers (`ComposerBody.tsx`) to support rich mentions, file attachments, and slash commands [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatSession/components/SessionView/SessionView.tsx:97-150](). 

For implementation specifics on live sessions, the ACP wire protocol, and custom composer views, see [Chat Runtime & ACP Integration](#4.2).

*Sources: [packages/chat-runtime/src/harness/acp/acpAdapter.ts:1-135](), [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatSession/components/SessionView/SessionView.tsx:100-187]()*, [packages/chat-ui/src/components/PromptInput/components/ComposerBody/ComposerBody.tsx:1-169]*

---

## 4.3 Automations & Tasks

Automations and background tasks allow Paradev workspaces to execute routines triggered by webhooks, external issue trackers (such as Linear sync), or cloud dispatch pipelines [packages/host-service/src/trpc/router/workspaces/workspaces.ts:107-150](). Local and cloud routers coordinate task state, webhook receipts, and asynchronous queue management without interrupting active developer workflows.

For schema definitions, webhook handlers, and task dispatch routers, see [Automations & Tasks](#4.3).

*Sources: [packages/host-service/src/trpc/router/workspaces/workspaces.ts:107-150](), [packages/trpc/src/router/cloud-workspace/cloud-workspace.ts:1-55]*

---

## 4.4 Usage, Pricing & Token Accounting

Paradev tracks token consumption and model cost via usage history parsers (supporting Hermes and Opencode outputs), model-provider mappings, and pricing tables [packages/host-service/src/trpc/router/usage/history/pricing.ts](). The resulting telemetry feeds both billing assertions and the usage settings drilldown UI inside the desktop client.

For pricing catalog schemas, parsers, and UI components, see [Usage, Pricing & Token Accounting](#4.4).

*Sources: [packages/host-service/src/trpc/router/usage/history/pricing.ts:1-20]*

---

```mermaid
sequenceDiagram
    participant UI as "SessionView.tsx"
    participant Router as "agents.ts"
    participant Adapter as "acpAdapter.ts"
    participant Agent as "ACP Process"

    UI->>Router: "POST /trpc/agents.run"
    Router->>Adapter: "spawnAcpTransport()"
    Adapter->>Agent: "Initialize / session/new"
    Agent-->>Adapter: "Session Ready"
    Adapter-->>UI: "Stream Timeline Updates"
```
*Sources: [packages/host-service/src/trpc/router/agents/agents.ts:138-169](), [packages/chat-runtime/src/harness/acp/acpAdapter.ts:1-100](), [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/ChatSession/components/SessionView/SessionView.tsx:100-135]*

---


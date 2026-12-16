<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 5 AI Agent System · fetched 2026-11-12 -->

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/fixes/2026-09-03-agent-ui-p0-exception-states.root-cause.json
- docs/fixes/2026-09-24-lane-identity-host-path.root-cause.json
- docs/lessons/dead-i18n-keys-two-causes.md
- docs/lessons/dead-selector-lies-both-ways.md
- docs/plan/2026-09-03-agent-ui-p0-exception-states-impl.md
- docs/plan/2026-10-09-agent-tool-budget.md
- electron/agentLane/laneApprovalGate.ts
- electron/agentLane/laneCanvasTools.ts
- electron/agentLane/laneDesktopInput.ts
- electron/agentLane/laneDesktopRuntime.ts
- electron/agentLane/laneDesktopStructure.test.ts
- electron/agentLane/laneDocumentTools.ts
- electron/agentLane/laneExtendedTools.test.ts
- electron/agentLane/laneExtendedTools.ts
- electron/agentLane/laneFileSystem.mts
- electron/agentLane/laneHost.mts
- electron/agentLane/laneModelContext.test.ts
- electron/agentLane/laneModelContext.ts
- electron/agentLane/laneModelRead.mts
- electron/agentLane/laneNativeAssembly.mts
- electron/agentLane/laneNativeDesktop.mts
- electron/agentLane/lanePromptSections.ts
- electron/agentLane/laneRuntimePort.ts
- electron/agentLane/laneSession.mts
- electron/agentLane/laneTimelineTools.ts
- electron/agentLane/laneToolCatalog.ts
- electron/agentLane/laneToolGroups.mts
- electron/agentLane/laneTools.mts
- electron/capabilityCore/generationSpendDecision.ts
- electron/capabilityCore/mcpGenerationMultiShotSemantic.test.ts
- electron/capabilityCore/mcpLauncherLocale.test.ts
- electron/shared/agentCapabilities/capabilityApprovalPolicy.test.ts
- electron/shared/agentCapabilities/capabilityApprovalPolicy.ts
- electron/shared/agentCapabilities/generationPlanSchemas.ts
- electron/shared/agentCapabilities/modelFacingToolRegistry.ts
- electron/shared/agentCapabilities/transportContracts.ts
- electron/shared/agentLane/laneContracts.ts
- electron/shared/agentLane/laneToolContract.ts
- scripts/check-announced-card-rendered.mjs
- src/devlab/designLab/v4/agentPanelV4LabKit.tsx
- src/devlab/designLab/v4/states/03-flow.tsx
- src/devlab/designLab/v4/states/07-spend-params.tsx
- src/i18n/index.ts
- src/i18n/localeNormalize.equivalence.test.ts
- src/i18n/locales/agentPanelV4.ts
- src/i18n/locales/agentResident.ts
- src/workbench/ai/ProjectAgentResidentShell.tsx
- src/workbench/ai/resident/residentReferenceDisplay.ts
- src/workbench/ai/resident/residentReferences.ts
- src/workbench/ai/resident/residentToolDisplay.test.ts
- src/workbench/ai/resident/residentToolDisplay.ts
- src/workbench/ai/v4/AgentPanelV4AskCard.tsx
- src/workbench/ai/v4/AgentPanelV4Cards.tsx
- src/workbench/ai/v4/AgentPanelV4Composer.tsx
- src/workbench/ai/v4/AgentPanelV4Context.tsx
- src/workbench/ai/v4/AgentPanelV4Message.tsx
- src/workbench/ai/v4/AgentPanelV4Panel.tsx
- src/workbench/ai/v4/AgentPanelV4Receipt.tsx
- src/workbench/ai/v4/AgentPanelV4SlotShell.tsx
- src/workbench/ai/v4/agentPanelSpendCard.test.ts
- src/workbench/ai/v4/agentPanelSpendCard.ts
- src/workbench/ai/v4/agentPanelV4Blocks.test.ts
- src/workbench/ai/v4/agentPanelV4Collapse.test.ts
- src/workbench/ai/v4/agentPanelV4Collapse.ts
- src/workbench/ai/v4/agentPanelV4Form.test.ts
- src/workbench/ai/v4/agentPanelV4Intervention.test.ts
- src/workbench/ai/v4/agentPanelV4Intervention.ts
- src/workbench/ai/v4/agentPanelV4Labels.ts
- src/workbench/ai/v4/agentPanelV4Logic.test.ts
- src/workbench/ai/v4/agentPanelV4Logic.ts
- src/workbench/ai/v4/agentPanelV4MarkdownKernel.test.ts
- src/workbench/ai/v4/agentPanelV4Types.ts
- tests/agent-runtime/lane-b1-contracts.test.mts
- tests/agent-runtime/lane-b1b-real.electron.mts
- tests/agent-runtime/lane-context-budget.test.mts
- tests/agent-runtime/lane-identity-host-path.test.mts
- tests/agent-runtime/lane-session-durability.test.mts
- tests/agent-runtime/lane-tool-contract.test.mts
- tests/agent-runtime/lane-tool-output.test.mts
- tests/agent-runtime/lane-trace-format.test.mts
- tests/agent-runtime/lane-trace-redaction.test.mts
- tests/agent-runtime/laneL1Scenarios.mts
- tests/agent-runtime/stage3-probe-p5-storyboard-schema.test.mts
- tests/ux/design-lab-ask-card-in-panel.walk.mjs
- tests/ux/design-lab-question-card-generality.walk.mjs

</details>



The AI Agent System in Nomi provides intelligent assistance across the video production workflow. It features a resident project agent that interacts with the user through a dedicated UI panel and can utilize a suite of canvas tools to manipulate project elements. This system emphasizes a robust lane runtime, a clear tool-call lifecycle, and critical human-in-the-loop confirmation for actions, especially those involving cost or irreversible changes.

## Agent Architecture Overview

Nomi's agent architecture centers around a **resident project agent** that lives within the application's main workbench. This agent is exposed to the user through the `ProjectAgentResidentShell` [src/workbench/ai/ProjectAgentResidentShell.tsx:94](), which hosts the `AgentPanelV4Panel` [src/workbench/ai/ProjectAgentResidentShell.tsx:25](). The agent's capabilities are extended through a set of **canvas tools** that allow it to read, write, and manipulate elements on the generation canvas.

The core of the agent's operation is its ability to understand user intent, propose actions using its tools, and execute those actions, often requiring user confirmation for sensitive operations.

## Agent Lane Runtime

The agent's backend execution environment is managed by the **Agent Lane Runtime**. This runtime is responsible for:
*   **Session Management**: Handling the lifecycle of agent conversations, including opening, closing, and mapping projects to specific lanes [electron/agentLane/laneHost.mts:17-18]().
*   **Tool Execution**: Orchestrating the execution of agent tools, including applying Nomi's gates and limits (e.g., request limits, repeated failure tracking) [electron/agentLane/laneHost.mts:19-20]().
*   **Transcript Recording**: Appending Nomi's domain-specific records as custom entries into the agent's transcript [electron/agentLane/laneHost.mts:21-22]().

The lane runtime is designed to be thin, offloading heavy lifting like transcript storage, ordering, retries, and cost calculation to the underlying `pi-agent-core` library [electron/agentLane/laneHost.mts:24-27](). It provides a structured port (`laneRuntimePort`) for communication between the main process and the agent's core logic [electron/agentLane/laneRuntimePort.ts:1-11]().

For details, see [Agent Lane Runtime (Backend)](#5.1).

## Agent Panel V4 UI

The user interface for interacting with the agent is the `AgentPanelV4Panel` [src/workbench/ai/v4/AgentPanelV4Panel.tsx:25](), hosted within the `ProjectAgentResidentShell` [src/workbench/ai/ProjectAgentResidentShell.tsx:94](). This panel is composed of several "blocks" or "bricks" (`V4FlowItem`) [src/workbench/ai/v4/agentPanelV4Types.ts:87]() that represent different parts of the conversation and agent activity:
*   **User Bubbles**: Displaying user input (`V4UserBubble`) [src/workbench/ai/v4/AgentPanelV4Message.tsx]().
*   **Assistant Messages**: Showing agent responses, including streaming text and actions (`V4AssistantMessage`) [src/workbench/ai/v4/AgentPanelV4Message.tsx]().
*   **Tool Receipts**: Summarizing tool calls and their outcomes (`V4ToolReceipt`) [src/workbench/ai/v4/AgentPanelV4Receipt.tsx]().
*   **Task Cards**: Representing ongoing or completed tasks, such as generation runs (`V4TaskCard`) [src/workbench/ai/v4/AgentPanelV4Cards.tsx:55]().
*   **Intervention Slots**: Critical UI elements for human-in-the-loop confirmation, such as approvals, spend confirmations, or questions (`V4Intervention`) [src/workbench/ai/v4/AgentPanelV4Cards.tsx:43]().
*   **Queue Rows**: Showing queued commands when the agent is busy (`V4Queue`) [src/workbench/ai/v4/AgentPanelV4Cards.tsx:43]().
*   **Composer**: The input area for user messages, including model and permission controls (`AgentPanelV4Composer`) [src/workbench/ai/v4/AgentPanelV4Composer.tsx:116]().

The panel also includes a **Context Ring** (`V4ContextRing`) [src/workbench/ai/v4/AgentPanelV4Context.tsx]() that provides a visual summary of token usage and estimated costs.

For details, see [Agent Panel V4 UI](#5.2).

## Agent Capabilities & Canvas Tools

The agent's ability to interact with the Nomi environment is defined by its **capabilities** and implemented through **canvas tools**. These tools are registered in the `electron/shared/agentCapabilities/registry.ts` and allow the agent to perform actions like:
*   **Reading and Writing**: `canvasRead`, `canvasWrite`, `canvasDelete` for manipulating canvas nodes [src/i18n/locales/agentResident.ts:43-44]().
*   **Timeline Operations**: `timelineAdd`, `timelineRead`, `timelineWrite` for interacting with the timeline [src/i18n/locales/agentResident.ts:58-62]().
*   **Export**: `toolExport` for preparing video exports [src/i18n/locales/agentResident.ts:65]().
*   **Asking the User**: `ask_user` for prompting the user for information or decisions [electron/agentLane/laneHost.mts:14]().

When the agent proposes an action that modifies the canvas, it generates a **proposal transaction** (`proposalTxn`) [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:24-34](). These transactions can often be undone (`proposalUndo`) [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:36-46](), providing a safety net for agent-driven changes. The system also includes mechanisms to `reconcile deviations` if the canvas state changes unexpectedly during agent processing.

For details, see [Agent Capabilities & Canvas Tools](#5.3).

## Spend Confirmation & Approval

A critical aspect of the AI Agent System is **human-in-the-loop (HITL) confirmation**, particularly for actions that incur cost or are irreversible. This is managed through a sophisticated approval system:
*   **Spend Cards**: When an agent proposes an action that will incur a cost (e.g., generating images or video), a "spend card" (`V4InterventionKind: 'spend'`) [src/workbench/ai/v4/agentPanelV4Types.ts:47]() is displayed in the intervention slot, detailing the estimated cost (`spendCardDraft`, `estimate`) [src/workbench/ai/v4/agentPanelSpendCard.ts:10-11]().
*   **Approval Policy**: Users can configure their `ProjectAgentApprovalPolicy` [electron/shared/agentCapabilities/capabilityApprovalPolicy.ts]() to control how much intervention is required (e.g., "ask every step," "auto-approve safe changes," "fully automatic") [src/i18n/locales/agentPanelV4.ts:64]().
*   **Approval Receipts**: Once an action is approved, an "approval receipt" is generated, providing a record of the confirmed action.
*   **Spend Arbiter**: The system ensures that only one owner can approve a spend at a time, preventing race conditions and double-spending.

The `useAgentPanelSpendConfirm` hook [src/workbench/ai/v4/useAgentPanelSpendConfirm.ts]() integrates the UI with the backend spend confirmation logic.

For details, see [Spend Confirmation & Approval](#5.4).

## Capability Core & MCP Integration

The headless execution layer for agent capabilities is the **Capability Core**. This layer is responsible for:
*   **Dispatcher**: Routing tool calls to the appropriate handlers.
*   **RPC Server**: Facilitating communication between different parts of the system.
*   **Project Gateway**: Providing a unified interface for agents to access project data, whether from the renderer, disk, or a hybrid source.
*   **Mode A/B**: Supporting different operational modes for agent behavior.
*   **MCP stdio server and protocol**: Integrating with the Model Context Protocol (MCP) for external applications and widgets to extend agent functionality.
*   **Tool Catalog**: Maintaining a registry of all available tools and their specifications.

This core ensures that agent actions are executed consistently and securely, regardless of their origin.

For details, see [Capability Core & MCP Integration](#5.5).

## Production Runs & Multi-Shot Landing

When the agent orchestrates complex generation tasks, these are managed as **production runs**. This involves:
*   **Generation Submission and Outbox**: Submitting generation requests and managing their lifecycle.
*   **Multi-Shot Batch Scheduler**: Efficiently scheduling and executing multiple generation tasks.
*   **Shot Phases and Claims**: Tracking the progress of individual shots within a production run.
*   **Canvas Landing Host**: The mechanism by which generated assets and changes are applied back to the canvas.
*   **Single-Ledger Canvas Landing Projection**: Ensuring that all changes are consistently applied to the canvas state.

This system allows the agent to manage and track large-scale creative outputs, providing a structured way to integrate AI-generated content into the user's project.

For details, see [Production Runs & Multi-Shot Landing](#5.6).

### Agent System Architecture
```mermaid
graph TD
    subgraph "User Interface (Renderer Process)"
        UI[("User Input / Interaction")]
        ProjectAgentResidentShell["ProjectAgentResidentShell.tsx"]
        AgentPanelV4Panel["AgentPanelV4Panel.tsx"]
        AgentPanelV4Composer["AgentPanelV4Composer.tsx"]
        V4Intervention["V4Intervention (Spend/Approval Cards)"]
        V4TaskCard["V4TaskCard (Generation Tasks)"]
        useAgentPanelV4Data["useAgentPanelV4Data"]
        useAgentPanelV4Actions["useAgentPanelV4Actions"]
        CanvasToolsUI["Canvas Tools UI (e.g., Node Creation)"]
    end

    subgraph "Agent Lane Runtime (Main Process)"
        laneHost["laneHost.mts"]
        laneRuntimePort["laneRuntimePort.ts"]
        laneApprovalGate["laneApprovalGate.ts"]
        laneTools["laneTools.mts"]
        laneExtendedTools["laneExtendedTools.ts"]
        laneCanvasTools["laneCanvasTools.ts"]
        laneDocumentTools["laneDocumentTools.ts"]
        laneModelRead["laneModelRead.mts"]
        laneSession["laneSession.mts"]
    end

    subgraph "Capability Core & MCP Integration (Main Process)"
        Dispatcher["Dispatcher"]
        RPCServer["RPC Server"]
        ProjectGateway["ProjectGateway"]
        ToolCatalog["Tool Catalog"]
        MCPIntegration["MCP stdio server/protocol"]
    end

    subgraph "Project State & Persistence"
        GenerationCanvasStore["generationCanvasStore (Zustand)"]
        ProjectPersistence["Project Persistence"]
    end

    subgraph "External Services"
        LLM["LLM (Vendor Models)"]
    end

    UI --> ProjectAgentResidentShell
    ProjectAgentResidentShell --> AgentPanelV4Panel
    AgentPanelV4Panel --> AgentPanelV4Composer
    AgentPanelV4Panel --> V4Intervention
    AgentPanelV4Panel --> V4TaskCard

    AgentPanelV4Composer -- "User Message" --> useAgentPanelV4Actions
    useAgentPanelV4Actions -- "Agent Command" --> laneRuntimePort
    laneRuntimePort -- "Open Lane / Commands" --> laneHost
    laneHost -- "Tool Calls" --> laneTools
    laneTools --> laneCanvasTools
    laneTools --> laneDocumentTools
    laneTools --> laneModelRead
    laneTools --> laneExtendedTools
    laneHost -- "Session Management" --> laneSession

    laneTools -- "Execute Tool" --> Dispatcher
    Dispatcher -- "Tool Execution" --> ProjectGateway
    ProjectGateway -- "Read/Write" --> GenerationCanvasStore
    ProjectGateway -- "Read/Write" --> ProjectPersistence

    Dispatcher -- "LLM Interaction" --> LLM
    laneHost -- "LLM Interaction" --> LLM

    V4Intervention -- "User Approval/Rejection" --> laneApprovalGate
    laneApprovalGate -- "Decision" --> laneHost

    useAgentPanelV4Data -- "Lane Projection" --> laneRuntimePort
    laneRuntimePort -- "Snapshot" --> AgentPanelV4Panel

    CanvasToolsUI -- "Apply Canvas Tool Call" --> GenerationCanvasStore

    style ProjectAgentResidentShell fill:#ace,stroke:#333,stroke-width:2px
    style AgentPanelV4Panel fill:#ace,stroke:#333,stroke-width:2px
    style AgentPanelV4Composer fill:#ace,stroke:#333,stroke-width:2px
    style V4Intervention fill:#ace,stroke:#333,stroke-width:2px
    style V4TaskCard fill:#ace,stroke:#333,stroke-width:2px
    style laneHost fill:#bcf,stroke:#333,stroke-width:2px
    style laneRuntimePort fill:#bcf,stroke:#333,stroke-width:2px
    style laneApprovalGate fill:#bcf,stroke:#333,stroke-width:2px
    style laneTools fill:#bcf,stroke:#333,stroke-width:2px
    style Dispatcher fill:#cde,stroke:#333,stroke-width:2px
    style ProjectGateway fill:#cde,stroke:#333,stroke-width:2px
    style LLM fill:#f9f,stroke:#333,stroke-width:2px
    style GenerationCanvasStore fill:#def,stroke:#333,stroke-width:2px
    style ProjectPersistence fill:#def,stroke:#333,stroke-width:2px
```
Sources: [src/workbench/ai/ProjectAgentResidentShell.tsx:94](), [src/workbench/ai/ProjectAgentResidentShell.tsx:25](), [src/workbench/ai/v4/agentPanelV4Types.ts:87](), [src/workbench/ai/v4/AgentPanelV4Message.tsx](), [src/workbench/ai/v4/AgentPanelV4Receipt.tsx](), [src/workbench/ai/v4/AgentPanelV4Cards.tsx:55](), [src/workbench/ai/v4/AgentPanelV4Cards.tsx:43](), [src/workbench/ai/v4/AgentPanelV4Composer.tsx:116](), [src/workbench/ai/v4/AgentPanelV4Context.tsx](), [electron/agentLane/laneHost.mts:17-22](), [electron/agentLane/laneRuntimePort.ts:1-11](), [src/i18n/locales/agentResident.ts:43-44](), [src/i18n/locales/agentResident.ts:58-62](), [src/i18n/locales/agentResident.ts:65](), [electron/agentLane/laneHost.mts:14](), [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:24-34](), [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:36-46](), [src/workbench/ai/v4/agentPanelV4Types.ts:47](), [src/workbench/ai/v4/agentPanelSpendCard.ts:10-11](), [src/i18n/locales/agentPanelV4.ts:64](), [src/workbench/ai/v4/useAgentPanelSpendConfirm.ts]()

### Tool-Call Lifecycle
```mermaid
sequenceDiagram
    participant UI as "Agent Panel V4 UI"
    participant R as "Renderer (useAgentPanelV4Actions)"
    participant MP as "Main Process (laneHost)"
    participant AG as "Approval Gate (laneApprovalGate)"
    participant CC as "Capability Core (Dispatcher)"
    participant LLM as "LLM"
    participant PS as "Project State (Canvas/Timeline)"

    UI->>R: User Input / Command
    R->>MP: laneClient.sendInput(message)
    MP->>LLM: streamText(tools, messages)
    LLM-->>MP: tool_code: tool_call(args)
    MP->>AG: evaluateGate(tool_call)
    alt Requires User Confirmation (e.g., spend, irreversible change)
        AG-->>MP: "Pending Approval"
        MP->>R: Update Lane Projection (pending approval)
        R->>UI: Display V4Intervention (e.g., Spend Card)
        UI->>R: User Confirms / Rejects
        R->>MP: laneClient.settleApproval(decision)
        MP->>AG: settle(decision)
        AG-->>MP: "Approved" / "Denied"
    end
    MP->>CC: Dispatch Tool Execution (execute(args, context))
    CC->>PS: Apply Changes (e.g., applyCanvasToolCall)
    PS-->>CC: Tool Outcome (success/failure)
    CC-->>MP: Tool Outcome
    MP->>LLM: Continue with Tool Result
    LLM-->>MP: LLM Response / Next Tool Call
    MP->>R: Update Lane Projection (new messages, receipts)
    R->>UI: Display V4AssistantMessage / V4ToolReceipt
```
Sources: [src/workbench/ai/v4/AgentPanelV4Panel.tsx:25](), [src/workbench/ai/v4/useAgentPanelV4Actions.ts](), [electron/agentLane/laneHost.mts:17-22](), [electron/agentLane/laneApprovalGate.ts](), [electron/agentLane/laneRuntimePort.ts:1-11](), [src/workbench/ai/v4/AgentPanelV4Cards.tsx:43](), [src/workbench/ai/v4/AgentPanelV4Message.tsx](), [src/workbench/ai/v4/AgentPanelV4Receipt.tsx](), [src/workbench/generationCanvas/agent/applyCanvasToolCall.ts:24-34]()

---
**Child Pages:**
*   [Agent Lane Runtime (Backend)](#5.1)
*   [Agent Panel V4 UI](#5.2)
*   [Agent Capabilities & Canvas Tools](#5.3)
*   [Spend Confirmation & Approval](#5.4)
*   [Capability Core & MCP Integration](#5.5)
*   [Production Runs & Multi-Shot Landing](#5.6)

---


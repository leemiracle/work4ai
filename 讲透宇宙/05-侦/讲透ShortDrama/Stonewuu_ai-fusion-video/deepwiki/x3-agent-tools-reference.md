<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · extra page Agent Tools Reference · fetched 2026-11-12 -->

# Agent Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/components/dashboard/agent-pipeline/state.test.ts
- ai-fusion-video-web/components/dashboard/generation-model-capabilities-result.tsx
- ai-fusion-video-web/components/dashboard/shared/tool-call-argument-metadata.ts
- ai-fusion-video-web/components/dashboard/shared/tool-call-arguments.tsx
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeSubAgentToolAdapter.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java
- ai-fusion-video/src/main/resources/model-presets/openai/image.json
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/tool/GetGenerationModelCapabilitiesToolExecutorTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityServiceTests.java

</details>



The Agent Tools Reference catalogs the `ToolExecutor` implementations, tool/sub-agent adapters, tool execution context, confirmation workflow, and capability query tools that empower the multi-agent system to interact with core domain entities and generation services.

## Tool Execution Framework

The system utilizes a registry-based approach managed by `ToolExecutorRegistry` to bridge natural language reasoning (LLM) and Java service logic.

### ToolExecutor Interface and Execution Context
Every tool implements the `ToolExecutor` interface, which defines identity, description, parameter schemas, and permission risk profiles `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:42-118]()`.

*   **`ToolExecutor`**: Declares `getToolName()`, `getDisplayName()`, `getToolDescription()`, `getParametersSchema()`, and `execute(String toolInput, ToolExecutionContext context)` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:44-118]()`.
*   **`ToolExecutionContext`**: Explicitly passes user identity (`userId`) and tenant scoping (`ownerType`, `ownerId`) without relying on thread-local `SecurityContext`, ensuring thread safety in asynchronous and distributed pipeline executions.

**Natural Language to Code Entity Space Mapping (Standard Tool)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Decision: \"Create Character\""]
        B["ToolCallParam: create_asset"]
    end

    subgraph "Tool Execution Layer"
        C["AgentScopeToolAdapter"]
        D["ToolExecutorRegistry"]
        E["AssetCreateToolExecutor"]
        F["ToolExecutionContext"]
    end

    subgraph "Code Entity Space"
        G["AssetService.create()"]
        H["afv_asset (Database)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E -- "Passes" --> F
    E --> G
    G --> H
```
Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:42-118]`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:28-77]()`

---

## AgentScope Adapters

Platform tools are adapted to the strict AgentScope V2 `ToolBase` contract through specialized adapter classes.

### AgentScopeToolAdapter
`AgentScopeToolAdapter` wraps any `ToolExecutor` as an AgentScope-compatible tool `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:28-46]`. It integrates:
*   **Run Lease Enforcement**: Calls `RunLeaseGuard.assertLease()` before and after invocation to maintain multi-instance coordination and fencing `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:70-74]()`.
*   **Cancellation Checkpoints**: Integrates with `CancellationContext` to abort execution immediately if the run is cancelled `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:53-53]()`.
*   **Scheduler Isolation**: Dispatches blocking tool execution onto an isolated `toolScheduler` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:68-68]()`.

### AgentScopeSubAgentToolAdapter
`AgentScopeSubAgentToolAdapter` executes a durable platform-managed child harness run as an AgentScope V2 tool call `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeSubAgentToolAdapter.java:36-60]()`.

**Sub-Agent Tool Execution Flow**
```mermaid
graph TD
    subgraph "Parent Agent Scope"
        A["AgentScopeSubAgentToolAdapter"]
        B["AgentKernelSpecFactory.createChild()"]
    end

    subgraph "Platform Sub-Agent Port"
        C["PlatformSubAgentRunPort.start()"]
        D["PlatformSubAgentRunPort.awaitCompletion()"]
    end

    subgraph "Child Harness Run"
        E["Child Agent Kernel Execution"]
        F["AgentRunStatus.COMPLETED"]
    end

    A --> B
    B --> C
    C --> E
    E --> F
    F --> D
    D --> A
```
Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeSubAgentToolAdapter.java:36-104]()`

---

## Confirmation Workflow & Risk Management

Tools declare their permission risk via `ToolPermissionRisk` and `getPermissionRisk(Map<String, Object> toolInput)` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:90-103]()`.

*   **`READ_ONLY`**: Automatically approved by default policy.
*   **`EDIT`**: Triggers user confirmation prompts if configured in the workspace policy.
*   **`HIGH_RISK`**: Automatically flagged for destructive operations (e.g., matching keywords like `delete`, `remove`, `destroy`, `drop`, `purge`) and remains gated even under permissive settings `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:94-101]()`.

Frontend event reduction tracks confirmation cycles (`USER_CONFIRMATION_REQUIRED`, `USER_CONFIRM_RESULT`), ensuring parallel tool confirmations merge into exact batches and rejected decisions terminate cleanly `[ai-fusion-video-web/components/dashboard/agent-pipeline/state.test.ts:73-193]()`.

---

## Capability Query Tools

The system provides dedicated query tools to inspect model capabilities dynamically before dispatching generation tasks.

### GetGenerationModelCapabilitiesToolExecutor
`GetGenerationModelCapabilitiesToolExecutor` queries default or model-specific generation parameters (supported image resolutions, reference image constraints, aspect ratios, and video frame requirements) via `GenerationModelCapabilityService` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/generation/GetGenerationModelCapabilitiesToolExecutor.java]`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java:48-127]()`.

| Tool Name | Class | Purpose |
| :--- | :--- | :--- |
| `get_generation_model_capabilities` | `GetGenerationModelCapabilitiesToolExecutor` | Returns active image and video model constraints and configuration payloads `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/generation/GetGenerationModelCapabilitiesToolExecutor.java]()`. |

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/generation/GetGenerationModelCapabilitiesToolExecutor.java]()`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java:26-127]()`

---

## Core Domain Tool Catalogs

### Asset Management Tools
*   **`create_asset`**: Creates a single character, scene, or prop entity `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/AssetCreateToolExecutor.java:31-31]()`.
*   **`batch_create_assets`**: Extracts and bulk-creates multiple assets from script text (up to 10) `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/BatchCreateAssetsToolExecutor.java:31-38]()`.
*   **`update_asset`**: Merges updates into existing asset records `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/AssetUpdateToolExecutor.java:24-42]()`.
*   **`list_project_assets`**: Retrieves project assets and associated sub-items `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/ListProjectAssetsToolExecutor.java:30-44]()`.

### Project, Script & Storyboard Tools
*   **`list_my_projects`**: Lists available projects for scoping `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/ListProjectsToolExecutor.java:27-41]()`.
*   **`get_project`**: Retrieves project settings and art style preset configurations `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/ProjectQueryToolExecutor.java:38-43]()`.
*   **`get_project_script`**: Accesses narrative episodes and raw content `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/GetProjectScriptToolExecutor.java:34-48]()`.
*   **`list_project_storyboards`**: Queries storyboard versions and shot lists `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/ListProjectStoryboardsToolExecutor.java:30-45]()`.

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/AssetCreateToolExecutor.java:24-137]()`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/BatchCreateAssetsToolExecutor.java:31-94]()`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/GetProjectScriptToolExecutor.java:34-48]()`

---


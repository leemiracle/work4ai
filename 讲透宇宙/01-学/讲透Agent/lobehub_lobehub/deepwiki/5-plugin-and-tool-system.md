<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 5 Plugin and Tool System · fetched 2026-11-13 -->

# Plugin and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/cli/src/commands/plugin.test.ts](apps/cli/src/commands/plugin.test.ts)
- [apps/cli/src/commands/plugin.ts](apps/cli/src/commands/plugin.ts)
- [apps/server/src/modules/Mecha/AgentToolsEngine/__tests__/index.test.ts](apps/server/src/modules/Mecha/AgentToolsEngine/__tests__/index.test.ts)
- [apps/server/src/modules/Mecha/AgentToolsEngine/index.ts](apps/server/src/modules/Mecha/AgentToolsEngine/index.ts)
- [apps/server/src/modules/Mecha/AgentToolsEngine/types.ts](apps/server/src/modules/Mecha/AgentToolsEngine/types.ts)
- [apps/server/src/routers/lambda/dashboard.ts](apps/server/src/routers/lambda/dashboard.ts)
- [apps/server/src/services/aiAgent/__tests__/execAgent.pluginTriState.test.ts](apps/server/src/services/aiAgent/__tests__/execAgent.pluginTriState.test.ts)
- [apps/server/src/services/aiAgent/pipeline/__tests__/toolDiscovery.featureGate.test.ts](apps/server/src/services/aiAgent/pipeline/__tests__/toolDiscovery.featureGate.test.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/__tests__/agentBuilder.test.ts](apps/server/src/services/toolExecution/serverRuntimes/__tests__/agentBuilder.test.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/__tests__/agentManagement.test.ts](apps/server/src/services/toolExecution/serverRuntimes/__tests__/agentManagement.test.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/__tests__/legacyIdentifiers.test.ts](apps/server/src/services/toolExecution/serverRuntimes/__tests__/legacyIdentifiers.test.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/agentBuilder.ts](apps/server/src/services/toolExecution/serverRuntimes/agentBuilder.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/agentManagement.ts](apps/server/src/services/toolExecution/serverRuntimes/agentManagement.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/marketToolSearch.ts](apps/server/src/services/toolExecution/serverRuntimes/marketToolSearch.ts)
- [apps/server/src/services/widget/__tests__/agentTool.test.ts](apps/server/src/services/widget/__tests__/agentTool.test.ts)
- [apps/server/src/services/widget/agentTool.ts](apps/server/src/services/widget/agentTool.ts)
- [apps/server/src/services/widget/featureGate.ts](apps/server/src/services/widget/featureGate.ts)
- [locales/en-US/plugin.json](locales/en-US/plugin.json)
- [locales/zh-CN/plugin.json](locales/zh-CN/plugin.json)
- [packages/builtin-tool-agent-builder/src/client/Intervention/InstallPlugin.tsx](packages/builtin-tool-agent-builder/src/client/Intervention/InstallPlugin.tsx)
- [packages/builtin-tool-agent-builder/src/client/Render/InstallPlugin.tsx](packages/builtin-tool-agent-builder/src/client/Render/InstallPlugin.tsx)
- [packages/builtin-tool-agent-builder/src/executor.test.ts](packages/builtin-tool-agent-builder/src/executor.test.ts)
- [packages/builtin-tool-agent-builder/src/executor.ts](packages/builtin-tool-agent-builder/src/executor.ts)
- [packages/builtin-tool-agent-builder/src/index.ts](packages/builtin-tool-agent-builder/src/index.ts)
- [packages/builtin-tool-agent-builder/src/manifest.ts](packages/builtin-tool-agent-builder/src/manifest.ts)
- [packages/builtin-tool-agent-builder/src/normalizeUpdateConfigParams.ts](packages/builtin-tool-agent-builder/src/normalizeUpdateConfigParams.ts)
- [packages/builtin-tool-agent-builder/src/systemRole.ts](packages/builtin-tool-agent-builder/src/systemRole.ts)
- [packages/builtin-tool-agent-builder/src/types.ts](packages/builtin-tool-agent-builder/src/types.ts)
- [packages/builtin-tool-agent-management/src/client/Inspector/index.ts](packages/builtin-tool-agent-management/src/client/Inspector/index.ts)
- [packages/builtin-tool-agent-management/src/executor.ts](packages/builtin-tool-agent-management/src/executor.ts)
- [packages/builtin-tool-agent-management/src/manifest.ts](packages/builtin-tool-agent-management/src/manifest.ts)
- [packages/builtin-tool-agent-management/src/resolveManifest.test.ts](packages/builtin-tool-agent-management/src/resolveManifest.test.ts)
- [packages/builtin-tool-agent-management/src/systemRole.ts](packages/builtin-tool-agent-management/src/systemRole.ts)
- [packages/builtin-tool-agent-management/src/types.ts](packages/builtin-tool-agent-management/src/types.ts)
- [packages/builtin-tools/package.json](packages/builtin-tools/package.json)
- [packages/builtin-tools/src/identifiers.ts](packages/builtin-tools/src/identifiers.ts)
- [packages/builtin-tools/src/index.ts](packages/builtin-tools/src/index.ts)
- [packages/context-engine/src/processors/HistoryTruncate.ts](packages/context-engine/src/processors/HistoryTruncate.ts)
- [packages/context-engine/src/processors/__tests__/HistoryTruncate.test.ts](packages/context-engine/src/processors/__tests__/HistoryTruncate.test.ts)
- [packages/context-engine/src/providers/AgentBuilderContextInjector.ts](packages/context-engine/src/providers/AgentBuilderContextInjector.ts)
- [packages/context-engine/src/providers/__tests__/AgentBuilderContextInjector.test.ts](packages/context-engine/src/providers/__tests__/AgentBuilderContextInjector.test.ts)
- [packages/heterogeneous-agents/package.json](packages/heterogeneous-agents/package.json)
- [packages/locales/src/default/plugin.ts](packages/locales/src/default/plugin.ts)
- [src/features/ChatInput/ControlBar/HeteroDeviceSwitcher.tsx](src/features/ChatInput/ControlBar/HeteroDeviceSwitcher.tsx)
- [src/features/Settings/skill/features/Actions.tsx](src/features/Settings/skill/features/Actions.tsx)
- [src/helpers/executionTarget.test.ts](src/helpers/executionTarget.test.ts)
- [src/helpers/executionTarget.ts](src/helpers/executionTarget.ts)
- [src/helpers/toolEngineering/index.test.ts](src/helpers/toolEngineering/index.test.ts)
- [src/helpers/toolEngineering/index.ts](src/helpers/toolEngineering/index.ts)
- [src/routes/(main)/agent/profile/features/ProfileEditor/MentionList/useMentionItems.tsx](src/routes/(main)/agent/profile/features/ProfileEditor/MentionList/useMentionItems.tsx)
- [src/services/chat/mecha/toolPreload.ts](src/services/chat/mecha/toolPreload.ts)
- [src/services/electron/desktopExportService.tsx](src/services/electron/desktopExportService.tsx)
- [src/store/agent/selectors/chatConfigByIdSelectors.test.ts](src/store/agent/selectors/chatConfigByIdSelectors.test.ts)
- [src/store/agent/selectors/chatConfigByIdSelectors.ts](src/store/agent/selectors/chatConfigByIdSelectors.ts)
- [src/store/agent/selectors/chatConfigSelectors.test.ts](src/store/agent/selectors/chatConfigSelectors.test.ts)
- [src/store/agent/selectors/chatConfigSelectors.ts](src/store/agent/selectors/chatConfigSelectors.ts)
- [src/store/tool/selectors/tool.test.ts](src/store/tool/selectors/tool.test.ts)
- [src/store/tool/selectors/tool.ts](src/store/tool/selectors/tool.ts)
- [src/store/tool/slices/builtin/executors/index.ts](src/store/tool/slices/builtin/executors/index.ts)
- [src/store/tool/slices/builtin/executors/lobe-activator.ts](src/store/tool/slices/builtin/executors/lobe-activator.ts)
- [src/store/tool/slices/builtin/selectors.test.ts](src/store/tool/slices/builtin/selectors.test.ts)
- [src/store/tool/slices/builtin/selectors.ts](src/store/tool/slices/builtin/selectors.ts)
- [src/store/tool/slices/customPlugin/action.test.ts](src/store/tool/slices/customPlugin/action.test.ts)
- [src/store/tool/slices/customPlugin/action.ts](src/store/tool/slices/customPlugin/action.ts)
- [src/store/tool/slices/plugin/action.test.ts](src/store/tool/slices/plugin/action.test.ts)
- [src/store/tool/slices/plugin/action.ts](src/store/tool/slices/plugin/action.ts)
- [src/store/tool/slices/plugin/initialState.ts](src/store/tool/slices/plugin/initialState.ts)
- [src/store/tool/slices/plugin/projection.ts](src/store/tool/slices/plugin/projection.ts)
- [src/store/tool/slices/plugin/selectors.test.ts](src/store/tool/slices/plugin/selectors.test.ts)
- [src/store/tool/slices/plugin/selectors.ts](src/store/tool/slices/plugin/selectors.ts)

</details>



LobeHub features a sophisticated, extensible tool system designed to bridge the gap between Large Language Model (LLM) reasoning and actionable code execution. The system supports multiple tool sources, including the Model Context Protocol (MCP), native built-in tools, third-party integrations, and a robust connector architecture for credential management.

The core of this system is the `ToolsEngine` and `createServerToolsEngine`, which dynamically assemble tool manifests based on agent configuration, runtime context, and environment constraints to provide LLMs with valid function-calling schemas [packages/builtin-tools/src/index.ts:62-81](), [apps/server/src/modules/Mecha/AgentToolsEngine/index.ts:47-90](), [src/helpers/toolEngineering/index.ts:74-140]().

## System Overview

The tool system operates across both the Natural Language Space (where the LLM decides to use a tool) and the Code Entity Space (where the tool is executed).

### Tool Invocation Flow

The following diagram illustrates how a user request results in a tool execution through the `ToolsEngine` and the execution registry:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserPrompt"]
        LLM["LLMFunctionCalling"]
    end

    subgraph "CodeEntitySpace"
        TE["ToolsEngine [src/helpers/toolEngineering/index.ts]"]
        AR["AgentRuntime [packages/agent-runtime]"]
        
        subgraph "ExecutionRegistry"
            BTR["invokeExecutor [src/store/tool/slices/builtin/executors/index.ts]"]
            MCP["MCPConnectors"]
            Klavis["ComposioKlavisSkills"]
        end
        
        subgraph "BuiltinTools"
            BT_LS["LocalSystemManifest [packages/builtin-tools/src/index.ts]"]
            BT_WB["WebBrowsingManifest [packages/builtin-tools/src/index.ts]"]
            BT_LA["LobeAgentManifest [packages/builtin-tools/src/index.ts]"]
        end
    end

    User --> TE
    TE -- "generateTools()" --> LLM
    LLM -- "tool_call" --> AR
    AR -- "dispatch" --> BTR
    BTR -- "invoke" --> BT_LS
    BTR -- "invoke" --> BT_WB
    BTR -- "invoke" --> BT_LA
    AR -- "dispatch" --> MCP
    AR -- "dispatch" --> Klavis
```

**Sources:**  
[src/store/tool/slices/builtin/executors/index.ts:72-114](),  
[packages/builtin-tools/src/index.ts:62-104](),  
[src/helpers/toolEngineering/index.ts:74-140]()

---

## MCP Protocol Integration

LobeHub supports the Model Context Protocol (MCP), enabling one-click plugin installation directly from the MCP Marketplace. MCP connections can operate over standard IO (`stdio`) for local processes or HTTP transports. Because `stdio` requires desktop-level local system access, it is restricted to LobeHub Desktop. 

For detailed mechanics of the MCP integration, plugin installation methods, the MCP Marketplace, and transport layers, see the child page [MCP Protocol Integration](#5.1).

**Sources:**  
[src/store/tool/slices/builtin/selectors.ts:56-74]()

---

## Built-in Tools

LobeHub offers an extensive collection of built-in tools representing core capabilities, managed through manifest identifiers and integrated natively into the tool execution pipeline [packages/builtin-tools/src/index.ts:66-81](). Key built-in tools include:

- **Lobe Agent**: Central agent features like plan management, sub-agent dispatch, and fallback mechanisms (`LobeAgentManifest`) [packages/builtin-tools/src/index.ts:79]()
- **Web Browsing**: Provides real-time web search and content extraction capabilities (`WebBrowsingManifest`) [packages/builtin-tools/src/index.ts:70]()
- **Local System**: Enables file system and command execution in desktop mode (`LocalSystemManifest`) [packages/builtin-tools/src/index.ts:74]()
- **Memory and Knowledge Base**: Implements retrieval-augmented generation and user context (`MemoryManifest`, `KnowledgeBaseManifest`) [packages/builtin-tools/src/index.ts:71-73]()
- **Cloud Sandbox**: Secure code execution environment (`CloudSandboxManifest`) [packages/builtin-tools/src/index.ts:76]()

For a comprehensive list of built-in tools, their manifests, and runtime capabilities, see [Built-in Tools](#5.2).

**Sources:**  
[packages/builtin-tools/src/index.ts:62-81]()

---

## Skills and Third-Party Integrations

Beyond built-ins and MCP connectors, LobeHub supports third-party skill integrations based on manifests similar to built-in tools, such as Composio and enterprise connectors [src/helpers/toolEngineering/index.ts:106-118](). Skills can be enabled or disabled per agent configuration and are represented alongside plugins within the tool system.

Skill tools are managed transparently by selectors such as `composioStoreSelectors.composioAsLobeTools` and `lobehubSkillStoreSelectors.lobehubSkillAsLobeTools` [src/store/tool/slices/builtin/selectors.ts:56-74]().

For full details and configuration of third-party skills, see [Skills and Third-Party Integrations](#5.3).

**Sources:**  
[src/helpers/toolEngineering/index.ts:105-118](),  
[src/store/tool/slices/builtin/selectors.ts:56-74]()

---

## ToolsEngine and Invocation Flow

The `ToolsEngine` class is the central orchestrator in the Plugin and Tool system [src/helpers/toolEngineering/index.ts:134-140](), [apps/server/src/modules/Mecha/AgentToolsEngine/index.ts:84-90](). It aggregates manifests from various sources into a unified tool manifest pool, applying enablement rules and context resolutions to provide LLMs with accurate function calling definitions.

Key capabilities include manifest pool assembly via `assembleManifestPool()` [src/helpers/toolEngineering/index.ts:102-126](), enablement rules using `createEnableChecker()`, and server-side execution via `createServerAgentToolsEngine()` [apps/server/src/modules/Mecha/AgentToolsEngine/index.ts:101-182]().

| Code Entity                           | Responsibility                                              | File Path                                        |
|-------------------------------------|-------------------------------------------------------------|-------------------------------------------------|
| `defaultToolIds`                    | List of tools added to the engine by default                 | [packages/builtin-tools/src/index.ts:66-81]()   |
| `alwaysOnToolIds`                   | Core system tools that cannot be disabled (e.g. `lobe-agent`)| [packages/builtin-tools/src/index.ts:98-103]()  |
| `chatModeAllowedToolIds`            | Whitelist for non-agent chat mode tools                      | [packages/builtin-tools/src/index.ts:135-142]() |
| `createToolsEngine`                 | Client-side `ToolsEngine` factory merging all tool sources   | [src/helpers/toolEngineering/index.ts:74-140]() |
| `createServerAgentToolsEngine`      | Server-side factory with DB context & runtime info          | [apps/server/src/modules/Mecha/AgentToolsEngine/index.ts:101-182]() |
| `invokeExecutor`                   | Dispatch to the correct builtin tool executor at runtime     | [src/store/tool/slices/builtin/executors/index.ts:75-114]() |

For detailed flow and API, see [ToolsEngine and Invocation Flow](#5.4).

**Sources:**  
[packages/builtin-tools/src/index.ts:66-142](),  
[src/helpers/toolEngineering/index.ts:74-140](),  
[apps/server/src/modules/Mecha/AgentToolsEngine/index.ts:101-182](),  
[src/store/tool/slices/builtin/executors/index.ts:75-114]()

---

## Connector System

The Connector subsystem provides architecture for managing custom tool integrations beyond built-in and MCP plugins. These connectors store user credentials securely, handle OAuth2/OIDC flows, and resolve priority when multiple connectors provide overlapping tools [src/helpers/toolEngineering/index.ts:93-97]().

For a deep dive into connector design, authentication flows, and UI, see [Connector System](#5.5).

**Sources:**  
[src/helpers/toolEngineering/index.ts:93-97]()

---

## Web Browsing and Search Tools

The web-browsing tool provides LLMs with real-time search and grounding injection capabilities, utilizing crawler implementations and SSRF-safe fetch mechanics.

For details on crawler strategies and search grounding, see [Web Browsing and Search Tools](#5.6).

**Sources:**  
[src/helpers/toolEngineering/index.test.ts:64-88]()

---

## Dashboards and Widgets

The widget and dashboard subsystem allows sandboxed widget scripts to produce JSON monitoring cards with a full draft, dry-run, and publish lifecycle managed via dedicated tool manifests.

For implementation details, see [Dashboards and Widgets](#5.7).

**Sources:**  
[packages/builtin-tools/src/index.ts:27]()

---

## Component Architecture

The following diagram maps key UI components for tools management to the underlying state and logic entities:

```mermaid
graph LR
    subgraph "UILayer"
        AT["AgentTool [src/store/tool/selectors/tool.ts]"]
        TL["ToolsList [src/store/tool/slices/builtin/selectors.ts]"]
    end

    subgraph "StateLayer"
        TS["useToolStore [src/store/tool]"]
        BS["builtinToolSelectors [src/store/tool/slices/builtin/selectors.ts]"]
    end

    subgraph "LogicLayer"
        EX["getExecutor [src/store/tool/slices/builtin/executors/index.ts]"]
    end

    AT --> TS
    TL --> TS
    TS -- "selectors" --> BS
    BS -- "availability" --> EX
```

**Sources:**  
[src/store/tool/selectors/tool.ts:1-25](),  
[src/store/tool/slices/builtin/selectors.ts:119-159](),  
[src/store/tool/slices/builtin/executors/index.ts:28-30]()

---

For detailed technical and implementation information, please refer to the linked child pages:

- [MCP Protocol Integration](#5.1)  
- [Built-in Tools](#5.2)  
- [Skills and Third-Party Integrations](#5.3)  
- [ToolsEngine and Invocation Flow](#5.4)  
- [Connector System](#5.5)  
- [Web Browsing and Search Tools](#5.6)  
- [Dashboards and Widgets](#5.7)

---


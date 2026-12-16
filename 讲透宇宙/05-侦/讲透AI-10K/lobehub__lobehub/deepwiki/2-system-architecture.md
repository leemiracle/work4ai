<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bunfig.toml](.bunfig.toml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [apps/cli/src/device/systemInfo.ts](apps/cli/src/device/systemInfo.ts)
- [apps/cli/src/tools/browser.test.ts](apps/cli/src/tools/browser.test.ts)
- [apps/cli/src/tools/browser.ts](apps/cli/src/tools/browser.ts)
- [apps/desktop/src/main/services/gatewaySystemInfo.ts](apps/desktop/src/main/services/gatewaySystemInfo.ts)
- [apps/server/src/featureFlags/index.test.ts](apps/server/src/featureFlags/index.test.ts)
- [apps/server/src/featureFlags/index.ts](apps/server/src/featureFlags/index.ts)
- [apps/server/src/globalConfig/getServerGlobalConfig.test.ts](apps/server/src/globalConfig/getServerGlobalConfig.test.ts)
- [apps/server/src/globalConfig/index.ts](apps/server/src/globalConfig/index.ts)
- [apps/server/src/router-hono/agent/handlers/__tests__/runStep.test.ts](apps/server/src/router-hono/agent/handlers/__tests__/runStep.test.ts)
- [apps/server/src/router-hono/agent/handlers/runStep.ts](apps/server/src/router-hono/agent/handlers/runStep.ts)
- [apps/server/src/routers/lambda/__tests__/connector.syncToolsFromClientById.test.ts](apps/server/src/routers/lambda/__tests__/connector.syncToolsFromClientById.test.ts)
- [apps/server/src/routers/lambda/_helpers/__tests__/agentShareFeatureGate.test.ts](apps/server/src/routers/lambda/_helpers/__tests__/agentShareFeatureGate.test.ts)
- [apps/server/src/routers/lambda/_helpers/agentShareFeatureGate.ts](apps/server/src/routers/lambda/_helpers/agentShareFeatureGate.ts)
- [apps/server/src/routers/lambda/connector.getForEdit.test.ts](apps/server/src/routers/lambda/connector.getForEdit.test.ts)
- [apps/server/src/runtimeConfig/types.ts](apps/server/src/runtimeConfig/types.ts)
- [apps/server/src/services/aiAgent/pipeline/__tests__/toolDiscovery.connectorTokenRefresh.test.ts](apps/server/src/services/aiAgent/pipeline/__tests__/toolDiscovery.connectorTokenRefresh.test.ts)
- [apps/server/src/services/connector/exec.test.ts](apps/server/src/services/connector/exec.test.ts)
- [apps/server/src/services/connector/exec.ts](apps/server/src/services/connector/exec.ts)
- [apps/server/src/services/connector/oauth.test.ts](apps/server/src/services/connector/oauth.test.ts)
- [apps/server/src/services/connector/oauth.ts](apps/server/src/services/connector/oauth.ts)
- [apps/server/src/services/connector/refresh.test.ts](apps/server/src/services/connector/refresh.test.ts)
- [apps/server/src/services/connector/refresh.ts](apps/server/src/services/connector/refresh.ts)
- [apps/server/src/services/connector/stateStore.ts](apps/server/src/services/connector/stateStore.ts)
- [apps/server/src/services/connector/tokens.test.ts](apps/server/src/services/connector/tokens.test.ts)
- [apps/server/src/services/connector/tokens.ts](apps/server/src/services/connector/tokens.ts)
- [apps/server/src/services/deviceGateway/__tests__/clientKinds.test.ts](apps/server/src/services/deviceGateway/__tests__/clientKinds.test.ts)
- [apps/server/src/services/queue/__tests__/QueueService.test.ts](apps/server/src/services/queue/__tests__/QueueService.test.ts)
- [apps/server/src/services/queue/impls/qstash.ts](apps/server/src/services/queue/impls/qstash.ts)
- [apps/server/src/services/toolExecution/__tests__/index.test.ts](apps/server/src/services/toolExecution/__tests__/index.test.ts)
- [apps/server/src/services/toolExecution/index.ts](apps/server/src/services/toolExecution/index.ts)
- [apps/server/src/services/toolExecution/mcpAuthError.ts](apps/server/src/services/toolExecution/mcpAuthError.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/__tests__/browser.test.ts](apps/server/src/services/toolExecution/serverRuntimes/__tests__/browser.test.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/browser.ts](apps/server/src/services/toolExecution/serverRuntimes/browser.ts)
- [apps/server/src/utils/scheduleAfterResponse.test.ts](apps/server/src/utils/scheduleAfterResponse.test.ts)
- [apps/server/src/utils/scheduleAfterResponse.ts](apps/server/src/utils/scheduleAfterResponse.ts)
- [changelog/CHANGELOG.v0.md](changelog/CHANGELOG.v0.md)
- [changelog/CHANGELOG.v1.md](changelog/CHANGELOG.v1.md)
- [changelog/v0.json](changelog/v0.json)
- [changelog/v1.json](changelog/v1.json)
- [changelog/v2.json](changelog/v2.json)
- [codecov.yml](codecov.yml)
- [docs/changelog/2025-03-02-new-models.zh-CN.mdx](docs/changelog/2025-03-02-new-models.zh-CN.mdx)
- [docs/changelog/2025-06-08-claude-4.zh-CN.mdx](docs/changelog/2025-06-08-claude-4.zh-CN.mdx)
- [docs/changelog/2025-07-08-mcp-market.zh-CN.mdx](docs/changelog/2025-07-08-mcp-market.zh-CN.mdx)
- [docs/changelog/2025-09-08-gemini.zh-CN.mdx](docs/changelog/2025-09-08-gemini.zh-CN.mdx)
- [docs/changelog/2025-10-08-python.zh-CN.mdx](docs/changelog/2025-10-08-python.zh-CN.mdx)
- [docs/changelog/2025-12-20-mcp.zh-CN.mdx](docs/changelog/2025-12-20-mcp.zh-CN.mdx)
- [docs/changelog/schema.json](docs/changelog/schema.json)
- [docs/self-hosting/advanced/feature-flags.mdx](docs/self-hosting/advanced/feature-flags.mdx)
- [docs/self-hosting/advanced/feature-flags.zh-CN.mdx](docs/self-hosting/advanced/feature-flags.zh-CN.mdx)
- [next.config.ts](next.config.ts)
- [package.json](package.json)
- [packages/app-config/src/featureFlags/schema.test.ts](packages/app-config/src/featureFlags/schema.test.ts)
- [packages/app-config/src/featureFlags/schema.ts](packages/app-config/src/featureFlags/schema.ts)
- [packages/types/src/serverConfig.ts](packages/types/src/serverConfig.ts)
- [renovate.json](renovate.json)
- [scripts/changelogWorkflow/const.ts](scripts/changelogWorkflow/const.ts)
- [src/app/(backend)/oauth/connector/callback/route.test.ts](src/app/(backend)/oauth/connector/callback/route.test.ts)
- [src/app/(backend)/oauth/connector/callback/route.ts](src/app/(backend)/oauth/connector/callback/route.ts)
- [src/features/ShareModal/ShareImage/style.ts](src/features/ShareModal/ShareImage/style.ts)
- [src/libs/next/config/define-config.test.ts](src/libs/next/config/define-config.test.ts)
- [src/libs/next/config/define-config.ts](src/libs/next/config/define-config.ts)
- [vercel.json](vercel.json)

</details>



This page provides a technical overview of how LobeHub's major subsystems interact, covering the frontend, chat pipeline, AI model layer, database, authentication, and deployment infrastructure. As a parent page, this document outlines the high-level architecture and points to dedicated child pages for deep technical details.

Sources: `package.json:48-52`(), `next.config.ts:1-25`()

---

## High-Level Subsystems Interaction

LobeHub is built as a modular, full-stack AI Agent framework using a Next.js monorepo structure. The architecture bridges natural language input from users into executable code entities through context engineering, tool execution, and model runtime dispatch.

**Diagram: Request Flow and Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ChatInput["ChatInput"] -- "Submit" --> ChatService["ChatService"]
        ChatService -- "StateSelection" --> ZustandStores["ZustandStores"]
    end

    subgraph "BridgeLayer"
        contextEngineering["contextEngineering"]
        MessagesEngine["MessagesEngine"]
        ProvidersProcessors["ProvidersProcessors"]
    end

    subgraph "CodeEntitySpace"
        AgentRuntime["AgentRuntime"]
        ModelRuntime["ModelRuntime"]
        ToolsEngine["ToolsEngine"]
        PostgreSQL_Drizzle["PostgreSQL_Drizzle"]
    end

    ChatService --> contextEngineering
    contextEngineering --> MessagesEngine
    MessagesEngine --> ProvidersProcessors
    ProvidersProcessors -- "AssemblePrompt" --> AgentRuntime
    AgentRuntime -- "ExecuteAPI" --> ModelRuntime
    AgentRuntime -- "CallTools" --> ToolsEngine
    ToolsEngine -- "Persistence" --> PostgreSQL_Drizzle
    ModelRuntime -- "StreamResponse" --> ChatInput
```
Sources: `package.json:48-52`(), `src/libs/next/config/define-config.ts:17-50`()

---

## Core Subsystems

### 1. Frontend and State Management
The user interface is constructed using Next.js, React, and Zustand for state management. Global stores handle chat slices, agent configurations, and tool states.
* **Key Components**: `StoreInitialization` [src/layout/GlobalProvider/StoreInitialization.tsx:20-84]() and global Zustand slices.
* **Architecture**: Local-first replication combined with server-side synchronization.

Sources: `src/layout/GlobalProvider/StoreInitialization.tsx:20-84`(), `package.json:2-16`()

### 2. Chat Pipeline and Context Engineering
The chat pipeline transforms user text and system directives into structured prompts via `contextEngineering` and `MessagesEngine` before sending requests to the model layer.
* **Processors**: Handles message truncation, knowledge injection, and memory retrieval.

Sources: `src/libs/next/config/define-config.ts:17-25`(), `package.json:48-54`()

### 3. AI Model and Agent Runtime
LobeHub separates static model cards (`model-bank`) from network execution (`model-runtime`). The `AgentRuntime` orchestrates multi-step tool calls and agentic loops.

Sources: `package.json:48-54`(), `next.config.ts:1-20`()

### 4. Database and Persistence
Data persistence is handled via PostgreSQL managed through Drizzle ORM schemas, supporting topics, threads, messages, agents, and knowledge bases.

Sources: `package.json:62-68`(), `next.config.ts:15-18`()

---

## Deployment and Build Subsystems

The following sections introduce the build, deployment, routing, and satellite application layers. Detailed specifications are maintained in the respective child pages.

### 2.1. Build System and Scripts
The build system relies on a Turbo pipeline and custom Vite plugins to support multiple build modes, including Next.js serverless, standalone Docker containers, and static SPAs. Key scripts in `package.json` coordinate compilation, asset copying, and database migrations.
* For details, see [Build System and Scripts](#2.1)

Sources: `package.json:48-62`(), `vercel.json:1-15`()

### 2.2. CI/CD and Release Pipeline
GitHub Actions workflows automate release publishing, version guards, test matrices, Docker image publishing, database schema synchronization, and upstream fork synchronization. Automation scripts and prompt templates under `.claude/` assist with agentic code reviews.
* For details, see [CI/CD and Release Pipeline](#2.2)

Sources: `.github/workflows/sync.yml:1-30`(), `package.json:64-70`()

### 2.3. Next.js Configuration and Middleware
Configured via `next.config.ts` and `defineConfig()`, the application supports output mode selection (serverless vs standalone vs Docker), security header injection, custom redirects, and route middleware for authentication guards and request proxies.
* For details, see [Next.js Configuration and Middleware](#2.3)

Sources: `next.config.ts:1-25`(), `src/libs/next/config/define-config.ts:17-106`()

### 2.4. Route Variants and Desktop Mode
Dynamic segment routing (`[variants]`) and specialized SPA routers enable distinct layout configurations for web, mobile, and desktop modes. The Electron application shell loads the web UI securely through its internal browser manager.
* For details, see [Route Variants and Desktop Mode](#2.4)

Sources: `package.json:71-78`(), `vercel.json:54-63`()

### 2.5. Satellite Micro-Apps (auth, share, workbench)
Separate micro-applications under `apps/auth`, `apps/share`, and `apps/workbench` provide isolated SPA entry points and workers that are built and deployed alongside the main application package.
* For details, see [Satellite Micro-Apps (auth, share, workbench)](#2.5)

Sources: `package.json:36-43`(), `package.json:56-61`()

---


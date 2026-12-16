<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 11 Configuration and Environment · fetched 2026-11-19 -->

# Configuration and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [apps/server/src/router-hono/workflows/widget/handlers/tick.ts](apps/server/src/router-hono/workflows/widget/handlers/tick.ts)
- [apps/server/src/router-hono/workflows/widget/index.ts](apps/server/src/router-hono/workflows/widget/index.ts)
- [apps/server/src/routers/lambda/__tests__/connector.syncToolsFromClientById.test.ts](apps/server/src/routers/lambda/__tests__/connector.syncToolsFromClientById.test.ts)
- [apps/server/src/routers/lambda/_helpers/__tests__/agentShareFeatureGate.test.ts](apps/server/src/routers/lambda/_helpers/__tests__/agentShareFeatureGate.test.ts)
- [apps/server/src/routers/lambda/_helpers/agentShareFeatureGate.ts](apps/server/src/routers/lambda/_helpers/agentShareFeatureGate.ts)
- [apps/server/src/routers/lambda/_helpers/widgetError.ts](apps/server/src/routers/lambda/_helpers/widgetError.ts)
- [apps/server/src/routers/lambda/config/index.test.ts](apps/server/src/routers/lambda/config/index.test.ts)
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
- [docker-compose/deploy/.env.example](docker-compose/deploy/.env.example)
- [docker-compose/deploy/.env.zh-CN.example](docker-compose/deploy/.env.zh-CN.example)
- [docker-compose/deploy/docker-compose.yml](docker-compose/deploy/docker-compose.yml)
- [docker-compose/dev/docker-compose.yml](docker-compose/dev/docker-compose.yml)
- [docker-compose/production/grafana/docker-compose.yml](docker-compose/production/grafana/docker-compose.yml)
- [docker-compose/setup.sh](docker-compose/setup.sh)
- [docs/self-hosting/advanced/feature-flags.mdx](docs/self-hosting/advanced/feature-flags.mdx)
- [docs/self-hosting/advanced/feature-flags.zh-CN.mdx](docs/self-hosting/advanced/feature-flags.zh-CN.mdx)
- [docs/self-hosting/advanced/upstream-sync.mdx](docs/self-hosting/advanced/upstream-sync.mdx)
- [docs/self-hosting/advanced/upstream-sync.zh-CN.mdx](docs/self-hosting/advanced/upstream-sync.zh-CN.mdx)
- [docs/self-hosting/environment-variables/basic.mdx](docs/self-hosting/environment-variables/basic.mdx)
- [docs/self-hosting/environment-variables/basic.zh-CN.mdx](docs/self-hosting/environment-variables/basic.zh-CN.mdx)
- [docs/self-hosting/examples/azure-openai.mdx](docs/self-hosting/examples/azure-openai.mdx)
- [docs/self-hosting/examples/azure-openai.zh-CN.mdx](docs/self-hosting/examples/azure-openai.zh-CN.mdx)
- [docs/self-hosting/examples/ollama.mdx](docs/self-hosting/examples/ollama.mdx)
- [docs/self-hosting/examples/ollama.zh-CN.mdx](docs/self-hosting/examples/ollama.zh-CN.mdx)
- [docs/self-hosting/platform/docker-compose.mdx](docs/self-hosting/platform/docker-compose.mdx)
- [docs/self-hosting/platform/docker-compose.zh-CN.mdx](docs/self-hosting/platform/docker-compose.zh-CN.mdx)
- [docs/self-hosting/platform/docker.mdx](docs/self-hosting/platform/docker.mdx)
- [docs/self-hosting/platform/docker.zh-CN.mdx](docs/self-hosting/platform/docker.zh-CN.mdx)
- [docs/self-hosting/platform/repocloud.mdx](docs/self-hosting/platform/repocloud.mdx)
- [docs/self-hosting/platform/repocloud.zh-CN.mdx](docs/self-hosting/platform/repocloud.zh-CN.mdx)
- [docs/self-hosting/platform/sealos.mdx](docs/self-hosting/platform/sealos.mdx)
- [docs/self-hosting/platform/sealos.zh-CN.mdx](docs/self-hosting/platform/sealos.zh-CN.mdx)
- [docs/self-hosting/platform/vercel.mdx](docs/self-hosting/platform/vercel.mdx)
- [docs/self-hosting/platform/vercel.zh-CN.mdx](docs/self-hosting/platform/vercel.zh-CN.mdx)
- [docs/self-hosting/platform/zeabur.mdx](docs/self-hosting/platform/zeabur.mdx)
- [docs/self-hosting/platform/zeabur.zh-CN.mdx](docs/self-hosting/platform/zeabur.zh-CN.mdx)
- [docs/usage/providers/ollama.mdx](docs/usage/providers/ollama.mdx)
- [docs/usage/providers/ollama.zh-CN.mdx](docs/usage/providers/ollama.zh-CN.mdx)
- [docs/usage/providers/ollama/gemma.mdx](docs/usage/providers/ollama/gemma.mdx)
- [docs/usage/providers/ollama/gemma.zh-CN.mdx](docs/usage/providers/ollama/gemma.zh-CN.mdx)
- [docs/usage/start.mdx](docs/usage/start.mdx)
- [docs/usage/start.zh-CN.mdx](docs/usage/start.zh-CN.mdx)
- [packages/app-config/src/featureFlags/schema.test.ts](packages/app-config/src/featureFlags/schema.test.ts)
- [packages/app-config/src/featureFlags/schema.ts](packages/app-config/src/featureFlags/schema.ts)
- [packages/env/src/__tests__/gateway.test.ts](packages/env/src/__tests__/gateway.test.ts)
- [packages/types/src/serverConfig.ts](packages/types/src/serverConfig.ts)
- [scripts/dockerComposeDeploy.test.ts](scripts/dockerComposeDeploy.test.ts)
- [scripts/serverLauncher/startServer.js](scripts/serverLauncher/startServer.js)
- [scripts/serverLauncher/startServer.test.ts](scripts/serverLauncher/startServer.test.ts)
- [src/app/(backend)/oauth/connector/callback/route.test.ts](src/app/(backend)/oauth/connector/callback/route.test.ts)
- [src/app/(backend)/oauth/connector/callback/route.ts](src/app/(backend)/oauth/connector/callback/route.ts)

</details>



This page provides a high-level overview of LobeHub's configuration and environment systems, encompassing environment variables, server-side configuration assembly via `getServerGlobalConfig()`, and feature flagging through `FEATURE_FLAGS`. LobeHub supports multiple deployment targets including Vercel cloud, Docker self-hosting, and desktop environments.

For comprehensive technical details, please refer to the child pages:
- [Environment Variables Reference](#11.1)
- [Server Global Configuration](#11.2)
- [Feature Flags and Labs](#11.3)

---

## Configuration Lifecycle and Architecture

The configuration pipeline flows from declarative environment variables through server-side normalization into client-side state management stores.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ENV_FILE["".env.example & Deployment Configs""]
    end

    subgraph "CodeEntitySpace"
        GET_CONFIG["getServerGlobalConfig()"]
        GLOBAL_CONFIG_TYPE["GlobalServerConfig"]
        API_CONFIG["/api/config Endpoint"]
        STORE_INIT["StoreInitialization.tsx"]
        ZUSTAND_STORE["useServerConfigStore"]
    end

    ENV_FILE --> GET_CONFIG
    GET_CONFIG --> GLOBAL_CONFIG_TYPE
    GLOBAL_CONFIG_TYPE --> API_CONFIG
    API_CONFIG --> STORE_INIT
    STORE_INIT --> ZUSTAND_STORE
```

Sources:
- [docs/self-hosting/environment-variables/basic.mdx:16-19]()
- [packages/types/src/serverConfig.ts:122-182]()
- [apps/server/src/globalConfig/index.ts:1-25]()

---

## Environment Variables Reference

LobeHub provides extensive environment variable support to customize deployments. Variables are categorized into security secrets, authentication providers, AI model settings, database connectors, object storage (S3), feature flags, and system agents.

Complex variables such as `DEFAULT_AGENT_CONFIG` support advanced parsing for nested attributes, arrays, and type conversions.

For a comprehensive reference of all available environment variables and usage examples, see [Environment Variables Reference](#11.1).

Sources:
- [docs/self-hosting/environment-variables/basic.mdx:20-111]()
- [docs/self-hosting/environment-variables/basic.zh-CN.mdx:13-186]()

---

## Server Global Configuration

Server-side configuration assembly consolidates environment variables into a strongly typed structure via `getServerGlobalConfig()`, returning a `GlobalServerConfig` object defined in `packages/types/src/serverConfig.ts`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SERVER_ENV["Server Environment Variables"]
    end

    subgraph "CodeEntitySpace"
        GET_SERVER_CONFIG["getServerGlobalConfig()"]
        GLOBAL_SERVER_CONFIG_TYPE["GlobalServerConfig"]
        SERVER_CONFIG_MODULE["apps/server/src/globalConfig/index.ts"]
    end

    SERVER_ENV --> GET_SERVER_CONFIG
    GET_SERVER_CONFIG --> GLOBAL_SERVER_CONFIG_TYPE
    GLOBAL_SERVER_CONFIG_TYPE --> SERVER_CONFIG_MODULE
```

This module processes provider enablement, authentication parameters, system agent mappings, and strips sensitive credentials before exposing safe configuration payloads to the client.

For detailed internal mechanisms, see [Server Global Configuration](#11.2).

Sources:
- [packages/types/src/serverConfig.ts:122-182]()
- [apps/server/src/globalConfig/index.ts:1-30]()

---

## Feature Flags and Labs

Features can be dynamically enabled or disabled globally or per-user using the `FEATURE_FLAGS` environment variable and evaluated via `FeatureFlagsSchema` and `evaluateFeatureFlag()` in `packages/app-config/src/featureFlags/schema.ts`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FEATURE_FLAGS_ENV["FEATURE_FLAGS string (+feature, -feature)"]
    end

    subgraph "CodeEntitySpace"
        SCHEMA["FeatureFlagsSchema"]
        EVAL["evaluateFeatureFlag()"]
        STATE["IFeatureFlagsState"]
    end

    FEATURE_FLAGS_ENV --> SCHEMA
    SCHEMA --> EVAL
    EVAL --> STATE
```

These flags gate UI component visibility, experimental lab features, and backend API routing behavior.

For a complete list of feature flags and evaluation logic, see [Feature Flags and Labs](#11.3).

Sources:
- [packages/app-config/src/featureFlags/schema.ts:8-124]()
- [docs/self-hosting/advanced/feature-flags.mdx:1-50]()

---


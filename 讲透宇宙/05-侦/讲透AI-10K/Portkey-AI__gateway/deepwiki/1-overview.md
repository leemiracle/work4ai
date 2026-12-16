<!-- source: DeepWiki mcp.deepwiki.com · repo Portkey-AI/gateway · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.cn.md](.github/CONTRIBUTING.cn.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/README.cn.md](.github/README.cn.md)
- [.github/README.jp.md](.github/README.jp.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [README.md](README.md)
- [docs/images/cookbook-header.png](docs/images/cookbook-header.png)
- [docs/images/cookbooks/101-configs-1.png](docs/images/cookbooks/101-configs-1.png)
- [docs/images/cookbooks/101-configs-2.png](docs/images/cookbooks/101-configs-2.png)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [rollup.config.js](rollup.config.js)
- [src/apm/index.ts](src/apm/index.ts)
- [src/globals.ts](src/globals.ts)
- [src/middlewares/requestValidator/index.ts](src/middlewares/requestValidator/index.ts)
- [src/middlewares/requestValidator/schema/config.ts](src/middlewares/requestValidator/schema/config.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [src/providers/iointelligence/api.ts](src/providers/iointelligence/api.ts)
- [src/providers/iointelligence/index.ts](src/providers/iointelligence/index.ts)
- [src/providers/monsterapi/api.ts](src/providers/monsterapi/api.ts)
- [src/providers/monsterapi/chatComplete.ts](src/providers/monsterapi/chatComplete.ts)
- [src/providers/monsterapi/index.ts](src/providers/monsterapi/index.ts)
- [src/utils/env.ts](src/utils/env.ts)
- [wrangler.toml](wrangler.toml)

</details>



The **Portkey AI Gateway** is a lightweight, high-performance open-source solution designed to route requests to over 250+ Large Language Models (LLMs) through a single, unified OpenAI-compliant API [[package.json:2-4]](), [[README.md:16-17]](). It is built on the [Hono](https://hono.dev/) framework, ensuring a tiny footprint (~122kb) and ultra-low latency (<1ms) [[README.md:37]]().

The gateway acts as a central control plane for your AI infrastructure, providing enterprise-grade reliability through automatic retries, fallbacks, load balancing, and semantic caching [[README.md:43-48]]().

## Key Capabilities

*   **Unified API**: Connect to providers like OpenAI, Anthropic, Mistral, and Bedrock using a single interface [[src/globals.ts:117-192]]().
*   **Reliability**: Prevent downtime through automatic retries and cross-provider fallbacks [[README.md:45]](), [[src/globals.ts:38-39]]().
*   **Routing Strategies**: Scale AI apps with load balancing, fallback, and conditional routing defined in the `configSchema` [[src/middlewares/requestValidator/schema/config.ts:14-27]]().
*   **Guardrails**: Protect deployments by intercepting requests and responses to enforce data privacy or validate output structures via `input_guardrails` and `output_guardrails` [[README.md:47]](), [[src/middlewares/requestValidator/schema/config.ts:103-118]]().
*   **Observability**: Real-time log streaming and a built-in Gateway Console UI for monitoring local logs [[README.md:123-125]]().

## System Architecture

The gateway is organized into several major subsystems that process a request from the initial entry point to the final provider execution.

### Request Flow & Middleware Pipeline
Every request enters through the application entry point and passes through a stack of Hono middlewares. The `requestValidator` ensures the configuration and headers (like `x-portkey-config` or `x-portkey-provider`) are correct [[src/middlewares/requestValidator/index.ts:85-146]](). It validates the gateway configuration against a Zod-based `configSchema` [[src/middlewares/requestValidator/schema/config.ts:12-191]]().

### Provider Abstraction Layer
The gateway maps internal request structures to provider-specific formats using a registry of providers. Each provider (e.g., OpenAI, Anthropic, MonsterAPI) defines its own API configuration, parameter mapping, and response transformations [[src/providers/index.ts:78-151]](). For example, `MonsterAPIConfig` encapsulates the API endpoints, chat completion parameters, and response transforms for that specific provider [[src/providers/monsterapi/index.ts:8-14]]().

### Deployment & Runtime
The gateway is designed to run in multiple environments. It uses `@hono/node-server` for Node.js environments [[package.json:46]]() and is compatible with Cloudflare Workers via `wrangler` [[wrangler.toml:1-4]]().

## Code Entity Map: Request Handling

The following diagram maps high-level gateway operations to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Entry_Point [src/index.ts]"
        App["Hono App Instance"] --> Val["requestValidator [src/middlewares/requestValidator/index.ts]"]
        Val --> Schema["configSchema [src/middlewares/requestValidator/schema/config.ts]"]
        Schema --> MidStack["Middleware Pipeline (Cache, Hooks, Logs)"]
    end

    subgraph "Handlers [src/handlers/]"
        MidStack --> ChatH["chatCompletionsHandler"]
        MidStack --> EmbedH["embeddingsHandler"]
        MidStack --> ProxyH["proxyHandler"]
    end

    subgraph "Provider_Logic [src/providers/]"
        ChatH --> PRegistry["Providers Registry [src/providers/index.ts]"]
        PRegistry --> MAPI["MonsterAPIConfig [src/providers/monsterapi/index.ts]"]
        MAPI --> MAPI_Param["MonsterAPIChatCompleteConfig [src/providers/monsterapi/chatComplete.ts]"]
    end

    subgraph "Server_Logic [src/start-server.ts]"
        NodeS["serve (@hono/node-server)"] --> App
        App --> Console["Gateway Console (/public)"]
    end
```
**Sources:** [[src/middlewares/requestValidator/index.ts:85-185]](), [[src/providers/index.ts:78-151]](), [[src/providers/monsterapi/index.ts:8-14]](), [[package.json:46-54]]()

## Code Entity Map: Provider Integration Pattern

The gateway uses a standardized interface for adding new LLM providers. Most providers follow a pattern where configurations are separated by functionality.

| Component | Code Entity / File | Purpose |
| :--- | :--- | :--- |
| **API Config** | `api.ts` | Defines base URLs and headers (e.g., `MonsterAPIApiConfig`) [[src/providers/monsterapi/api.ts]](). |
| **Param Map** | `chatComplete.ts` | Maps OpenAI-standard params to provider-specific keys [[src/providers/monsterapi/chatComplete.ts:13-58]](). |
| **Transform** | `ResponseTransform` | Normalizes provider errors and successful responses [[src/providers/monsterapi/chatComplete.ts:68-92]](). |
| **Registry** | `Providers` | The central map in `src/providers/index.ts` that exports all implementations [[src/providers/index.ts:78-151]](). |

```mermaid
graph LR
    subgraph "Provider_Implementation (e.g., MonsterAPI)"
        Config["MonsterAPIConfig [src/providers/monsterapi/index.ts]"]
        Config --> API["MonsterAPIApiConfig [src/providers/monsterapi/api.ts]"]
        Config --> Params["MonsterAPIChatCompleteConfig [src/providers/monsterapi/chatComplete.ts]"]
        Config --> Transform["MonsterAPIChatCompleteResponseTransform"]
    end

    Config --> |Exported_in| Registry["Providers Registry [src/providers/index.ts]"]
    Registry --> |Validated_by| Val["VALID_PROVIDERS [src/globals.ts]"]
```
**Sources:** [[src/providers/monsterapi/index.ts:8-14]](), [[src/providers/index.ts:78-151]](), [[src/globals.ts:117-192]]()

## Explore the Wiki

For deeper technical details, please refer to the following sections:

*   **[Getting Started & Deployment](#1.1)**: Instructions for running the gateway via Node.js, Docker, or Cloudflare Workers. Covers CLI flags and environment variables like `PORT` and `TRUSTED_CUSTOM_HOSTS` [[src/utils/env.ts:43-135]]().
*   **[Configuration Reference](#1.2)**: Comprehensive guide to the Gateway Config object, including `strategy` (loadbalance, fallback), `retry` logic, and `cache` modes [[src/middlewares/requestValidator/schema/config.ts:12-81]]().
*   **Core Architecture**: (Section 2) Deep dives into routing, transformation, and the streaming response pipeline.
*   **Provider Integrations**: (Section 3) Details on how specific providers like OpenAI, Anthropic, and 45+ others are implemented [[src/providers/index.ts:1-76]]().
*   **Guardrails & Plugins**: (Section 4) How to use and write custom plugins for request/response manipulation via `before_request_hooks` and `after_request_hooks` [[src/middlewares/requestValidator/schema/config.ts:97-102]]().
*   **Observability & APM**: (Section 5) Configuring telemetry and log streaming.

**Sources:** [[README.md:64-85]](), [[src/middlewares/requestValidator/schema/config.ts:12-127]](), [[src/utils/env.ts:41-136]]()

---


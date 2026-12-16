<!-- source: DeepWiki mcp.deepwiki.com · repo LibreChat-AI/LibreChat · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.multi](Dockerfile.multi)
- [README.md](README.md)
- [api/package.json](api/package.json)
- [bun.lock](bun.lock)
- [client/jest.config.cjs](client/jest.config.cjs)
- [client/nginx.conf](client/nginx.conf)
- [client/package.json](client/package.json)
- [config/deployed-update.js](config/deployed-update.js)
- [deploy-compose.yml](deploy-compose.yml)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [e2e/jestSetup.js](e2e/jestSetup.js)
- [helm/librechat-rag-api/Chart.yaml](helm/librechat-rag-api/Chart.yaml)
- [helm/librechat-rag-api/readme.md](helm/librechat-rag-api/readme.md)
- [helm/librechat-rag-api/templates/configmap.yaml](helm/librechat-rag-api/templates/configmap.yaml)
- [helm/librechat-rag-api/templates/rag-deployment.yaml](helm/librechat-rag-api/templates/rag-deployment.yaml)
- [helm/librechat-rag-api/templates/service.yaml](helm/librechat-rag-api/templates/service.yaml)
- [helm/librechat-rag-api/templates/tests/test-connection.yaml](helm/librechat-rag-api/templates/tests/test-connection.yaml)
- [helm/librechat-rag-api/templates/vectordb-secret.yaml](helm/librechat-rag-api/templates/vectordb-secret.yaml)
- [helm/librechat-rag-api/values.yaml](helm/librechat-rag-api/values.yaml)
- [helm/librechat/Chart.yaml](helm/librechat/Chart.yaml)
- [librechat.example.yaml](librechat.example.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/client/package.json](packages/client/package.json)
- [packages/data-provider/package.json](packages/data-provider/package.json)
- [packages/data-provider/src/config.spec.ts](packages/data-provider/src/config.spec.ts)
- [packages/data-provider/src/config.ts](packages/data-provider/src/config.ts)
- [packages/data-schemas/package.json](packages/data-schemas/package.json)
- [rag.yml](rag.yml)
- [utils/docker/test-compose.yml](utils/docker/test-compose.yml)

</details>



## Purpose and Scope

This page provides a high-level overview of LibreChat, an open-source monorepo project designed for chat-based AI interactions. It introduces what LibreChat is, explains the monorepo layout including major directories (`api`, `client`, `packages/*`, `e2e`, `helm`, `otel`, `scripts`), and outlines the high-level architecture of the system. The page then guides readers to child pages that cover specific aspects such as local development and configuration management.

For **Getting Started & Local Development**, including installation, npm/bun workspaces, build order (`data-provider` → `data-schemas` → `api` → `client`), dev scripts, `.env.example`, and CLI utilities in `config/`, see [Getting Started & Local Development](#1.1).

For **Configuration: librechat.yaml and Environment**, covering `librechat.example.yaml` structure, config loading/caching, admin config overrides, model specs, and parsers, see [Configuration: librechat.yaml and Environment](#1.2).

Sources: `README.md:1-98`, `package.json:1-15`

---

## What is LibreChat?

LibreChat is an extensible platform for building AI-powered chat interfaces enriched with agent orchestration, multiple backend integrations, and flexible storage options. It supports features like conversations, agent execution, authentication, and resource permissions designed for collaboration and scalable AI interactions.

The project is maintained as a single monorepo, leveraging npm workspaces and TypeScript, enabling seamless dependency management and consistent development practices across frontend and backend components [package.json:1-15]().

Sources: `package.json:1-15`, `README.md:1-98`

---

## Monorepo Layout

LibreChat's codebase is organized in a monorepo structure with the following main folders at the root level:

```plaintext
/api
/client
/packages/*
/e2e
/helm
/otel
/scripts
```

- **`api`**: Backend API server package providing Express-based services, API routes, authentication, authorization, telemetry, and integrations with various LLM providers [api/package.json:1-144]().
- **`client`**: React frontend SPA package implementing the user interface, routing, state management, and interaction with the backend [client/package.json:1-136]().
- **`packages/*`**: Reusable shared packages used across client and API layers:
  - `api`: MCP (Model Context Protocol) services and common API utilities [packages/api/package.json:1-100]().
  - `client`: Shared React components and design system used in the frontend [packages/client/package.json:1-134]().
  - `data-provider`: Data service adapters and config schema validation forming the data layer abstraction [packages/data-provider/package.json:1-76](), [packages/data-provider/src/config.ts:1-75]().
  - `data-schemas`: Mongoose schemas and methods defining database models for users, agents, conversations, and messages.
- **`e2e`**: End-to-end testing setups using Playwright for automated UI and integration testing [package.json:71-79]().
- **`helm`**: Kubernetes Helm chart definitions for deploying LibreChat.
- **`otel`**: OpenTelemetry tracing configurations and fanout setups.
- **`scripts`**: Utility shell scripts and setup tasks for deployment and operational workflows.

Sources: `package.json:1-15`, `api/package.json:1-144`, `packages/api/package.json:1-100`, `packages/data-provider/package.json:1-76`, `client/package.json:1-136`, `Dockerfile:1-82`

---

## High-Level Architecture

LibreChat's architecture is a modern full-stack system composed of interacting layers and runtime services:

```mermaid
flowchart TD
  NL["NaturalLanguageSpace"] -->|ChatUIRequests| Client["ReactFrontend\n(packages/client + client)"]
  Client -->|RESTOrSSERequests| API["BackendAPIServer\n(api + packages/api)"]
  API -->|DBAccess| DB["MongoDBAndRedis"]
  API -->|AgentOrchestration| Agents["AgentPackage\n(@librechat/agents)"]
  API -->|ModelProviderCalls| Models["LLMProviders\nOpenAIAnthropicGoogleBedrock"]
  API -->|Storage| Storage["FileStorage\n(local/S3/Firebase/Azure)"]
  API -->|OAuthOrAuth| Auth["AuthenticationAndAuthorization"]
  Client -->|OAuthUIAndConfig| Auth
  API -->|CacheAndConfig| Config["ConfigManager\n(librechat.yaml and .env)"]
  subgraph DeploymentAndInfra
    Helm["HelmChartsAndDockerfiles\n(helm/, Dockerfile)"]
    E2E["E2ETests\n(e2e/)"]
  end
  Helm --> API
  Helm --> Client
  Helm --> DB
```

Sources: `docker-compose.yml:1-100`, `Dockerfile:1-82`, `librechat.example.yaml:1-126`

---

## Relationships Between Natural Language Actions and Code Entities

### Overview of Layers Bridging Chat to Code

```mermaid
flowchart LR
  UI["ChatUIComponents\n(client/src/components/*)"] --> APIClient["APIReactQueryServices\n(packages/data-provider/src/react-query/*)"]
  APIClient --> RESTRoutes["APIExpressRoutes\n(api/server/routes/*)"]
  RESTRoutes --> Controllers["ControllersAndServices\n(api/server/services/*)"]
  Controllers --> AgentClient["AgentClientLogic\n(@librechat/agents)"]
  AgentClient --> LLMProviders["LLMProviderClients\n(OpenAIAnthropic)"]
  RESTRoutes --> DBModels["MongooseModels\n(packages/data-schemas/src/models/*)"]
  DBModels --> MongoDB["MongoDBDatabase"]
```

Sources: `api/package.json:1-144`, `packages/data-provider/package.json:1-76`, `client/package.json:1-136`

### Detailed Bridge from Chat Intent to Runtime Code

```mermaid
flowchart TD
  subgraph FrontendReactClient
    InputComponent["ChatFormAndInputHandlers"]
    StateHooks["ReactQueryAndRecoilHooks"]
    InputComponent --> StateHooks
    StateHooks --> APIClient["librechat-data-provider React Query"]
  end
  subgraph BackendAPIServer
    ExpressAPI["ExpressRoutes\n(/routes/conversations.js,\n/routes/messages.js)"]
    Middleware["AuthRateLimitCSPMetrics"]
    Services["AgentServiceAndMessageService"]
    ExpressAPI --> Services
    Services --> AgentClient["@librechat/agents"]
    Services --> DBModels["MongooseModels\nUserConversationMessage"]
    Middleware --> ExpressAPI
  end
  subgraph ExternalSystems
    LLMAPI["LLMProviderSDKs\n(OpenAI, Anthropic)"]
    MongoDB["MongoDBStorage"]
  end
  APIClient -->|HTTP| ExpressAPI
  AgentClient --> LLMAPI
  DBModels --> MongoDB
```

Sources: `api/package.json:1-144`, `packages/api/package.json:1-100`, `client/package.json:1-136`

---

## Summary Table: Top-Level Folders and Roles

| Folder     | Description                                                   | Key Contents                                         |
|------------|---------------------------------------------------------------|-----------------------------------------------------|
| `api`      | Backend REST API server, Express app, routes, middleware     | server bootstrap, routes, services, auth strategies |
| `client`   | React frontend SPA                                            | React components, hooks, state, routing              |
| `packages` | Shared libraries & data models                                | `api`, `client`, `data-provider`, `data-schemas`    |
| `e2e`      | End-to-end tests with Playwright                              | test specs, mocks, configs                           |
| `helm`     | Kubernetes Helm charts for deployment                         | Chart.yaml, templates, values.yaml                   |
| `otel`     | OpenTelemetry tracing and configuration                       | exporters and fanout configurations                 |
| `scripts`  | Operational utility shell scripts                             | infrastructure and management scripts               |

Sources: `package.json:1-15`, `Dockerfile:1-82`, `docker-compose.yml:1-100`

---


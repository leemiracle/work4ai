# Page: Overview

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

# Page: Getting Started & Local Development

# Getting Started & Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.multi](Dockerfile.multi)
- [api/package.json](api/package.json)
- [api/server/routes/__tests__/config.rum.spec.js](api/server/routes/__tests__/config.rum.spec.js)
- [api/server/routes/__tests__/rum.spec.js](api/server/routes/__tests__/rum.spec.js)
- [api/server/routes/rum.js](api/server/routes/rum.js)
- [api/server/services/Config/rum.js](api/server/services/Config/rum.js)
- [bun.lock](bun.lock)
- [client/index.html](client/index.html)
- [client/jest.config.cjs](client/jest.config.cjs)
- [client/package.json](client/package.json)
- [client/src/lib/rum/useRum.spec.tsx](client/src/lib/rum/useRum.spec.tsx)
- [client/src/lib/rum/useRum.ts](client/src/lib/rum/useRum.ts)
- [client/src/main.jsx](client/src/main.jsx)
- [client/vite.config.ts](client/vite.config.ts)
- [config/__tests__/helpers.spec.js](config/__tests__/helpers.spec.js)
- [config/__tests__/invite-user.spec.js](config/__tests__/invite-user.spec.js)
- [config/add-balance.js](config/add-balance.js)
- [config/ban-user.js](config/ban-user.js)
- [config/create-user.js](config/create-user.js)
- [config/delete-user.js](config/delete-user.js)
- [config/helpers.js](config/helpers.js)
- [config/invite-user.js](config/invite-user.js)
- [config/list-balances.js](config/list-balances.js)
- [config/set-balance.js](config/set-balance.js)
- [config/update.js](config/update.js)
- [config/user-stats.js](config/user-stats.js)
- [e2e/jestSetup.js](e2e/jestSetup.js)
- [helm/librechat/Chart.yaml](helm/librechat/Chart.yaml)
- [librechat.example.yaml](librechat.example.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/rum/proxy.spec.ts](packages/api/src/rum/proxy.spec.ts)
- [packages/api/src/rum/proxy.ts](packages/api/src/rum/proxy.ts)
- [packages/client/package.json](packages/client/package.json)
- [packages/data-provider/package.json](packages/data-provider/package.json)
- [packages/data-provider/src/config.spec.ts](packages/data-provider/src/config.spec.ts)
- [packages/data-provider/src/config.ts](packages/data-provider/src/config.ts)
- [packages/data-schemas/package.json](packages/data-schemas/package.json)
- [packages/data-schemas/src/methods/agentApiKey.ts](packages/data-schemas/src/methods/agentApiKey.ts)
- [packages/data-schemas/src/methods/agentCategory.ts](packages/data-schemas/src/methods/agentCategory.ts)
- [packages/data-schemas/src/methods/conversationTag.ts](packages/data-schemas/src/methods/conversationTag.ts)

</details>



This page outlines the technical mechanics for installing, building, and running LibreChat locally. It covers npm/bun workspaces configuration, dependency boundaries across the monorepo, build execution order, local development scripts, environment variable configurations [package.json:1-91](), [.env.example:1-29](), and administrative CLI utilities [package.json:16-44]().

Sources:
- [package.json:1-91]()
- [.env.example:1-29]()

## Installation & Workspace Architecture

LibreChat is structured as a multi-package monorepo managed via npm workspaces [package.json:9-13](). Workspace definitions link root scripts to internal packages (`api`, `client`, and packages under `packages/*`) [package.json:9-13](). Clean installations in development or container builds are typically orchestrated using `npm ci` [Dockerfile:47-57]() or `bun install` (when using Bun).

```mermaid
graph TD
    Root["package.json"] --> W1["api"]
    Root --> W2["client"]
    Root --> W3["packages/data-provider"]
    Root --> W4["packages/data-schemas"]
    Root --> W5["packages/api"]
    Root --> W6["packages/client"]
    Root --> W7["packages/chat"]
```
Title: "Workspace Dependency Graph"

Sources:
- [package.json:9-13]()
- [Dockerfile:47-57]()

## Build Order & Dependency Pipeline

Because LibreChat features inter-dependent shared packages and frontend/backend consumers, compiling the monorepo requires a strict topological build order. `packages/data-provider` has the fewest dependencies and must be built first [packages/data-provider/package.json:26](), followed by `packages/data-schemas` [packages/data-schemas/package.json:37](), `packages/api` [packages/api/package.json:30](), `packages/client` [packages/client/package.json:36](), `packages/chat`, and finally the main `client` and `api` servers [package.json:57-66](). Multi-stage container builds enforce this exact sequence to ensure shared type definitions and compiled artifacts (`dist/`) are available for subsequent workspace consumers [Dockerfile.multi:55-105]().

```mermaid
graph TD
    DP["packages/data-provider"] --> DS["packages/data-schemas"]
    DS --> APIPkg["packages/api"]
    APIPkg --> ServerAPI["api"]
    DP --> ClientPkg["packages/client"]
    ClientPkg --> ChatPkg["packages/chat"]
    ChatPkg --> ClientApp["client"]
    ServerAPI -- "Serves Assets" --> ClientApp
```
Title: "Monorepo Build Topology"

Sources:
- [package.json:57-66]()
- [packages/api/package.json:30]()
- [packages/client/package.json:36]()
- [packages/data-provider/package.json:26]()
- [packages/data-schemas/package.json:37]()
- [Dockerfile.multi:55-105]()

## Development Scripts & Execution Flow

Root scripts coordinate local server execution, package compilation, and end-to-end test preparation [package.json:14-91](). For instance, `backend:dev` launches `nodemon` against `api/server/index.js` [package.json:47](), whereas `frontend:dev` launches Vite within the `client` workspace [client/package.json:12](). Bun equivalents are also provided for various build and dev tasks, e.g., `b:build` for client [client/package.json:17]() and `b:build` for packages [packages/api/package.json:48]().

```mermaid
graph TD
    CLI_NPM_Backend["npm run backend:dev"] --> Nodemon["npx nodemon"]
    Nodemon --> ServerEntry["api/server/index.js"]

    CLI_NPM_Frontend["npm run frontend:dev"] --> ViteDev["cd client && npm run dev"]
    ViteDev --> SPAShell["client/vite.config.ts"]

    CLI_Bun_ClientBuild["bun run b:build (client)"] --> BunViteBuild["bun --bun vite build"]
    CLI_Bun_ApiBuild["bun run b:build (packages/api)"] --> BunTsdown["bun run tsdown"]
```
Title: "Development Execution Pipeline"

Sources:
- [package.json:47-48]()
- [client/package.json:12]()
- [client/package.json:17]()
- [packages/api/package.json:48]()

## Environment Variables & Configuration Files

Environment configuration relies on `.env.example` [.env.example:1-143]() and `librechat.example.yaml` [librechat.example.yaml:1-126](). The server reads environment settings for database connections (`MONGO_URI`), server ports (`PORT`), security headers, and telemetry. Meanwhile, YAML options govern tenant limits, tool-call previews, and storage strategies [librechat.example.yaml:12-30](). Configuration parsing and schema validation are handled centrally using Zod schemas [packages/data-provider/src/config.ts:1-40]().

Sources:
- [.env.example:1-50]()
- [librechat.example.yaml:1-30]()
- [packages/data-provider/src/config.ts:1-40]()

## CLI Utilities & Administrative Scripts

The `config/` directory hosts a suite of utility scripts exposed via root `package.json` scripts [package.json:16-44](). These utilities perform administrative actions directly against the database models and configuration files, managing tasks such as user creation (`create-user`), balance modifications (`add-balance`, `set-balance`), password resets (`reset-password`), and user banning (`ban-user`).

```mermaid
graph TD
    RootPackageJson["package.json"] --> CreateUser["config/create-user.js"]
    RootPackageJson --> AddBalance["config/add-balance.js"]
    RootPackageJson --> SetBalance["config/set-balance.js"]
    RootPackageJson --> ListBalances["config/list-balances.js"]
    RootPackageJson --> UserStats["config/user-stats.js"]
    RootPackageJson --> ResetPassword["config/reset-password.js"]
    RootPackageJson --> BanUser["config/ban-user.js"]
    RootPackageJson --> DeleteUser["config/delete-user.js"]

    CreateUser --> MongoDB["MongoDB (Mongoose Models)"]
    AddBalance --> MongoDB
    SetBalance --> MongoDB
    ListBalances --> MongoDB
    UserStats --> MongoDB
    ResetPassword --> MongoDB
    BanUser --> MongoDB
    DeleteUser --> MongoDB
```
Title: "CLI Utilities to Database Bridge"

Sources:
- [package.json:16-44]()

---

# Page: Configuration: librechat.yaml and Environment

# Configuration: librechat.yaml and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.multi](Dockerfile.multi)
- [api/cache/getLogStores.js](api/cache/getLogStores.js)
- [api/package.json](api/package.json)
- [api/server/middleware/buildEndpointOption.js](api/server/middleware/buildEndpointOption.js)
- [api/server/middleware/buildEndpointOption.spec.js](api/server/middleware/buildEndpointOption.spec.js)
- [api/server/middleware/specs.spec.js](api/server/middleware/specs.spec.js)
- [api/server/routes/admin/config.js](api/server/routes/admin/config.js)
- [api/server/services/Config/app.js](api/server/services/Config/app.js)
- [api/server/services/Config/loadCustomConfig.js](api/server/services/Config/loadCustomConfig.js)
- [api/server/services/Config/loadCustomConfig.spec.js](api/server/services/Config/loadCustomConfig.spec.js)
- [api/server/services/Endpoints/agents/addedConvo.js](api/server/services/Endpoints/agents/addedConvo.js)
- [api/server/services/Endpoints/agents/addedConvo.spec.js](api/server/services/Endpoints/agents/addedConvo.spec.js)
- [api/server/services/Endpoints/agents/skillDeps.js](api/server/services/Endpoints/agents/skillDeps.js)
- [api/server/services/Endpoints/agents/skillDeps.spec.js](api/server/services/Endpoints/agents/skillDeps.spec.js)
- [bun.lock](bun.lock)
- [client/jest.config.cjs](client/jest.config.cjs)
- [client/package.json](client/package.json)
- [client/src/utils/__tests__/applyModelSpecEphemeralAgent.test.ts](client/src/utils/__tests__/applyModelSpecEphemeralAgent.test.ts)
- [e2e/jestSetup.js](e2e/jestSetup.js)
- [helm/librechat/Chart.yaml](helm/librechat/Chart.yaml)
- [librechat.example.yaml](librechat.example.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/admin/config.handler.spec.ts](packages/api/src/admin/config.handler.spec.ts)
- [packages/api/src/admin/config.ts](packages/api/src/admin/config.ts)
- [packages/api/src/admin/meta.spec.ts](packages/api/src/admin/meta.spec.ts)
- [packages/api/src/admin/meta.ts](packages/api/src/admin/meta.ts)
- [packages/api/src/admin/secrets.integration.spec.ts](packages/api/src/admin/secrets.integration.spec.ts)
- [packages/api/src/admin/secrets.spec.ts](packages/api/src/admin/secrets.spec.ts)
- [packages/api/src/admin/secrets.ts](packages/api/src/admin/secrets.ts)
- [packages/api/src/agents/__tests__/load.spec.ts](packages/api/src/agents/__tests__/load.spec.ts)
- [packages/api/src/agents/added.ts](packages/api/src/agents/added.ts)
- [packages/api/src/agents/discovery.spec.ts](packages/api/src/agents/discovery.spec.ts)
- [packages/api/src/agents/discovery.ts](packages/api/src/agents/discovery.ts)
- [packages/api/src/agents/load.ts](packages/api/src/agents/load.ts)
- [packages/api/src/app/index.ts](packages/api/src/app/index.ts)
- [packages/api/src/app/service.spec.ts](packages/api/src/app/service.spec.ts)
- [packages/api/src/app/service.ts](packages/api/src/app/service.ts)
- [packages/api/src/cache/index.ts](packages/api/src/cache/index.ts)
- [packages/api/src/cache/lock.cache_integration.spec.ts](packages/api/src/cache/lock.cache_integration.spec.ts)
- [packages/api/src/cache/lock.spec.ts](packages/api/src/cache/lock.spec.ts)
- [packages/api/src/cache/lock.ts](packages/api/src/cache/lock.ts)
- [packages/api/src/modelSpecs/continuation.spec.ts](packages/api/src/modelSpecs/continuation.spec.ts)
- [packages/api/src/modelSpecs/continuation.ts](packages/api/src/modelSpecs/continuation.ts)
- [packages/api/src/modelSpecs/index.ts](packages/api/src/modelSpecs/index.ts)
- [packages/api/src/modelSpecs/modelSpecs.test.ts](packages/api/src/modelSpecs/modelSpecs.test.ts)
- [packages/api/src/skills/sync/github.spec.ts](packages/api/src/skills/sync/github.spec.ts)
- [packages/api/src/skills/sync/github.ts](packages/api/src/skills/sync/github.ts)
- [packages/api/src/utils/author.spec.ts](packages/api/src/utils/author.spec.ts)
- [packages/api/src/utils/author.ts](packages/api/src/utils/author.ts)
- [packages/client/package.json](packages/client/package.json)
- [packages/data-provider/package.json](packages/data-provider/package.json)
- [packages/data-provider/specs/parsers.spec.ts](packages/data-provider/specs/parsers.spec.ts)
- [packages/data-provider/src/config.spec.ts](packages/data-provider/src/config.spec.ts)
- [packages/data-provider/src/config.ts](packages/data-provider/src/config.ts)
- [packages/data-provider/src/models.ts](packages/data-provider/src/models.ts)
- [packages/data-provider/src/parsers.ts](packages/data-provider/src/parsers.ts)
- [packages/data-schemas/package.json](packages/data-schemas/package.json)
- [packages/data-schemas/src/app/resolution.spec.ts](packages/data-schemas/src/app/resolution.spec.ts)
- [packages/data-schemas/src/app/resolution.ts](packages/data-schemas/src/app/resolution.ts)
- [packages/data-schemas/src/methods/config.spec.ts](packages/data-schemas/src/methods/config.spec.ts)
- [packages/data-schemas/src/methods/config.ts](packages/data-schemas/src/methods/config.ts)
- [packages/data-schemas/src/methods/skill.spec.ts](packages/data-schemas/src/methods/skill.spec.ts)
- [packages/data-schemas/src/methods/skill.ts](packages/data-schemas/src/methods/skill.ts)
- [packages/data-schemas/src/schema/config.ts](packages/data-schemas/src/schema/config.ts)
- [packages/data-schemas/src/types/admin.ts](packages/data-schemas/src/types/admin.ts)
- [packages/data-schemas/src/types/config.ts](packages/data-schemas/src/types/config.ts)

</details>



This page details LibreChat's configuration architecture, focusing on the `librechat.example.yaml` structure, environment variable precedence, configuration loading and caching routines in `api/server/services/Config/loadCustomConfig.js` [api/server/services/Config/loadCustomConfig.js](), admin configuration override scopes, and the role of model specifications and parsers [packages/data-provider/src/config.ts:1-75]().

## Configuration Loading and Hierarchy

LibreChat employs a layered configuration architecture that prioritizes environment variables over file-based configurations defined in `librechat.yaml`, which in turn override default fallback values.

### `librechat.yaml` Structure

The `librechat.example.yaml` file serves as the schema blueprint and reference template for application-wide deployments [librechat.example.yaml:1-5](). Key top-level properties include:

*   **`version`**: Specifies the configuration schema version [librechat.example.yaml:5]().
*   **`cache`**: A boolean flag or configuration object enabling caching operations [librechat.example.yaml:8]().
*   **`projects`**: Defines resource limits and quotas for chat projects, such as `maxFiles`, `maxInstructionsLength`, and `maxDescriptionLength` [librechat.example.yaml:32-41]().
*   **`toolCallPreviews`**: Controls bounded length previews for long tool outputs and serialized arguments [librechat.example.yaml:42-53]().
*   **`credentials`**: Configures storage and write encryption formats for sensitive tool/search keys [librechat.example.yaml:54-61]().
*   **`langfuse`**: Configures observability endpoints, custom headers, and metadata tracing fields [librechat.example.yaml:62-114]().
*   **`fileStrategy`**: Configures granular or global storage strategies (`local`, `s3`, `firebase`, `azure_blob`, `cloudfront`) for avatars, images, and documents [librechat.example.yaml:115-134]().

Sources:
- [librechat.example.yaml:1-134]()

### Environment Variables

Environment variables take precedence over settings declared in `librechat.yaml`. They are typically populated via `.env` files or runtime container environment bindings. Essential server and security options are detailed in `.env.example`, including host bindings (`HOST`, `PORT`), database pools (`MONGO_URI`), proxy configurations (`TRUST_PROXY`), and security header controls (`SECURITY_HEADERS`, `CSP_ENABLED`) [.env.example:1-143]().

Title: Configuration Loading and Validation Data Flow
```mermaid
graph TD
    Env["EnvVars_DotEnv"] --> Merger["loadCustomConfig_Service"]
    Yaml["librechatYaml_File"] --> Merger
    Merger --> Validator["ZodSchema_Validation"]
    Validator --> AppState["CachedApplicationState"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for configuration loading, tracing environment variables and `librechat.yaml` into `loadCustomConfig.js` and Zod validation layers.*

Sources:
- [.env.example:1-143]()
- [packages/data-provider/src/config.ts:1-75]()
- [api/server/services/Config/loadCustomConfig.js]()

### Configuration Loading Process

The backend initializes configurations by parsing the custom YAML source via `loadCustomConfig` (found in `api/server/services/Config/loadCustomConfig.js`), merging environment variable overrides, and validating the resulting object against Zod schemas defined in `packages/data-provider/src/config.ts`.

Sources:
- [api/server/services/Config/loadCustomConfig.js]()
- [packages/data-provider/src/config.ts:1-75]()

---

## Admin Configuration Overrides and Resolution

LibreChat provides a multi-tenant hierarchy for administrators to override default configurations across distinct scopes (global, role, group, user).

### Configuration Resolution Order

When evaluating effective settings for a request or session, LibreChat resolves configuration layers using a specific hierarchical precedence:

1.  **User-specific configuration**: Highest priority tier.
2.  **Group-specific configuration**: Overrides role-level configurations.
3.  **Role-specific configuration**: Overrides global base settings.
4.  **Global settings**: Derived from `librechat.yaml` and environment variables.

This resolution logic is executed primarily through `resolveConfig` within `packages/data-schemas/src/app/resolution.ts` alongside schema definitions in `packages/data-schemas/src/methods/config.ts`.

Title: Multi-Tenant Config Resolution Hierarchy
```mermaid
graph TD
    UserCfg["UserConfig_Resolution"] --> Resolved["resolveConfig_Output"]
    GroupCfg["GroupConfig_Resolution"] --> UserCfg
    RoleCfg["RoleConfig_Resolution"] --> GroupCfg
    GlobalCfg["GlobalBaseConfig_librechatYaml"] --> RoleCfg

    classDef default stroke:#000,fill:none;
```
*Figure 2: Natural Language Space to Code Entity Space mapping for multi-tenant hierarchical config overrides utilizing `resolveConfig` in `packages/data-schemas/src/app/resolution.ts` and config methods in `packages/data-schemas/src/methods/config.ts`.*

Sources:
- [packages/data-schemas/src/app/resolution.ts]()
- [packages/data-schemas/src/methods/config.ts]()

### Admin APIs and Secrets Management

Administrators interact with configuration overrides via dedicated Express routes defined in `api/server/routes/admin/config.js` and handled by handlers in `packages/api/src/admin/config.ts`. Sensitive administrative secrets (such as API keys and provider tokens) are securely encrypted and managed through `packages/api/src/admin/secrets.ts`.

Sources:
- [api/server/routes/admin/config.js]()
- [packages/api/src/admin/config.ts]()
- [packages/api/src/admin/secrets.ts]()

---

## Model Specifications and Parsers

LibreChat utilizes model specifications to define LLM capabilities, constraints, and parameters dynamically.

### Model Specifications & Schemas

Model specs are defined in `packages/data-provider/src/models.ts` and managed via `packages/api/src/modelSpecs/index.ts`. They rely on `EModelEndpoint` and validation rules specified via `specsConfigSchema` in `packages/data-provider/src/config.ts`.

Title: Model Specifications Integration
```mermaid
graph TD
    Endpoint["EModelEndpoint_Schema"] --> SpecsSchema["specsConfigSchema"]
    SpecsSchema --> ModelSpecs["ModelSpecifications_Module"]
    ModelSpecs --> UIComp["ControlCombobox_UI"]
    ModelSpecs --> BackendMiddleware["buildEndpointOption_Middleware"]

    classDef default stroke:#000,fill:none;
```
Sources:
- [packages/data-provider/src/config.ts:31-65]()
- [packages/data-provider/src/models.ts]()
- [packages/api/src/modelSpecs/index.ts]()

### Parsers and Dynamic UI Generation

Data parsers located in `packages/data-provider/src/parsers.ts` transform raw responses or configurations into uniform structures [packages/data-provider/src/parsers.ts](). On the frontend, components consume these resolved model specifications to render appropriate parameters based on model capabilities. Concurrently, the backend middleware `buildEndpointOption` utilizes these specifications to configure execution pipelines [api/server/middleware/buildEndpointOption.js]().

Sources:
- [packages/data-provider/src/parsers.ts]()
- [api/server/middleware/buildEndpointOption.js]()

---

# Page: Backend API Server

# Backend API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/experimental.js](api/server/experimental.js)
- [api/server/experimental.spec.js](api/server/experimental.spec.js)
- [api/server/index.js](api/server/index.js)
- [api/server/index.spec.js](api/server/index.spec.js)
- [api/server/routes/index.js](api/server/routes/index.js)
- [api/server/routes/oauth.js](api/server/routes/oauth.js)
- [api/server/routes/oauth.test.js](api/server/routes/oauth.test.js)
- [e2e/specs/mock/scenarios/oauth-pages.spec.ts](e2e/specs/mock/scenarios/oauth-pages.spec.ts)
- [packages/api/src/admin/index.ts](packages/api/src/admin/index.ts)
- [packages/api/src/html/devtools.ts](packages/api/src/html/devtools.ts)
- [packages/api/src/html/index.ts](packages/api/src/html/index.ts)
- [packages/api/src/index.ts](packages/api/src/index.ts)
- [packages/api/src/oauth/callback.spec.ts](packages/api/src/oauth/callback.spec.ts)
- [packages/api/src/oauth/callback.ts](packages/api/src/oauth/callback.ts)
- [packages/api/src/oauth/error.spec.ts](packages/api/src/oauth/error.spec.ts)
- [packages/api/src/oauth/error.ts](packages/api/src/oauth/error.ts)
- [packages/api/src/oauth/failure.spec.ts](packages/api/src/oauth/failure.spec.ts)
- [packages/api/src/oauth/failure.ts](packages/api/src/oauth/failure.ts)
- [packages/api/src/oauth/index.ts](packages/api/src/oauth/index.ts)

</details>



The LibreChat Backend API Server, built with Express.js (`api/server/index.js`), serves as the core application logic, handling API requests, managing data persistence via MongoDB, and orchestrating interactions with various services, tools, and external LLM providers. This page provides a high-level overview of the server's architecture, including its bootstrap process, routing configuration, middleware stack, and key services. Detailed information on specific subsystems is provided in linked child pages.

Sources:
- [api/server/index.js:1-75]()
- [api/server/routes/index.js:1-95]()

## Server Bootstrap, Security & Observability

The server's lifecycle begins with `api/server/index.js`, or `api/server/experimental.js` for clustered worker deployments [api/server/experimental.js:108-110](), which handles initial credential loading, module aliasing, environment configuration, and service initialization. This includes establishing database connections via `connectDb()` [api/db/connect.js:43-75](), configuring Content Security Policy (CSP) headers, memory diagnostics, and setting up observability tools such as Prometheus metrics [api/server/index.js:20-20]() and OpenTelemetry tracing [api/server/index.js:3-3]().

The application ensures robust security through request sanitization (`express-mongo-sanitize`) [api/server/index.js:14-14](), strict timeout configurations [api/server/experimental.js:9-14](), and controlled graceful shutdowns [api/server/experimental.js:16-24]() coordinated via the `@librechat/api` package [packages/api/src/index.ts:71-74]().

For details on the server's startup sequence, security configurations, and observability features, see [Server Bootstrap, Security & Observability](#2.1).

### Server Initialization Flow

```mermaid
graph TD
    Start["api/server/index.js"] --> Load["require('../config/credentials')"]
    Load --> Telemetry["telemetry = require('./telemetry')"]
    Telemetry --> Config["getAppConfig()"]
    Config --> DB["connectDb()"]
    DB --> Stream["GenerationJobManager.configure()"]
    Stream --> MCP["initializeMCPs()"]
    MCP --> Social["configureSocialLogins()"]
    Social --> App["app = express()"]
    App --> Routes["app.use('/api/auth', routes.auth)"]
    Routes --> Listen["app.listen(port)"]
    Listen --> Ready["serverReady = true"]

    subgraph "Code Entity Space"
        Start
        Load
        Telemetry
        Config
        DB
        Stream
        MCP
        Social
        App
        Routes
        Listen
        Ready
    end
```
Sources:
- [api/server/index.js:1-174]()
- [api/db/connect.js:43-75]()
- [api/server/experimental.js:1-136]()

## Middleware, Rate Limiting & Abuse Protection

The LibreChat API server utilizes a comprehensive set of middleware defined across `@librechat/api` [packages/api/src/index.ts:71-76]() and local server directories to process incoming requests, enforce security policies, and manage rate limiting. Sensitive endpoints enforce rate limits (such as login attempt limiters) and domain restrictions (`checkDomainAllowed`) to prevent abuse and ensure fair resource utilization.

Additionally, the server implements request sanitizers, message filter regex validators [api/server/index.js:108-110](), and role-based capability context checks (`capabilityContextMiddleware`) [api/server/index.js:85-85]() prior to dispatching requests to route handlers [api/server/routes/index.js:48-95]().

For a detailed breakdown of the middleware stack, rate limiting strategies, and abuse protection mechanisms, see [Middleware, Rate Limiting & Abuse Protection](#2.2).

### Request Routing and Middleware Dispatch

```mermaid
graph TD
    Req["express.request"] --> Sanitizer["createRequestSanitizer()"]
    Sanitizer --> MongoSanitize["express-mongo-sanitize"]
    MongoSanitize --> Comp["compression()"]
    Comp --> TelemetryMW["telemetry.telemetryMiddleware"]
    TelemetryMW --> RouterDispatch["api/server/routes/index.js"]
    RouterDispatch --> AuthRoute["routes.auth"]
    RouterDispatch --> ConvosRoute["routes.convos"]
    RouterDispatch --> AgentsRoute["routes.agents"]

    subgraph "Code Entity Space"
        Req
        Sanitizer
        MongoSanitize
        Comp
        TelemetryMW
        RouterDispatch
        AuthRoute
        ConvosRoute
        AgentsRoute
    end
```
Sources:
- [api/server/index.js:1-74]()
- [api/server/routes/index.js:48-95]()
- [packages/api/src/index.ts:71-76]()

## Conversations & Messages API

The Conversations & Messages API manages the lifecycle of user conversations and individual chat messages. Registered under modular routers (`routes.convos` and `routes.messages`) [api/server/routes/index.js:31-88](), these endpoints handle persistence operations, conversation title generation, import/fork workflows, and secure sharing capabilities [packages/api/src/index.ts:93-96]().

The server coordinates these operations with the underlying Mongoose models and database utilities, maintaining strict tenant boundaries and supporting real-time streaming updates via SSE (Server-Sent Events).

For an in-depth look at the Conversations & Messages API, including persistence methods and advanced features, see [Conversations & Messages API](#2.3).

Sources:
- [api/server/routes/index.js:31-88]()
- [packages/api/src/index.ts:93-96]()

---

# Page: Server Bootstrap, Security & Observability

# Server Bootstrap, Security & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/experimental.js](api/server/experimental.js)
- [api/server/experimental.spec.js](api/server/experimental.spec.js)
- [api/server/index.js](api/server/index.js)
- [api/server/index.spec.js](api/server/index.spec.js)
- [api/server/routes/__tests__/config.rum.spec.js](api/server/routes/__tests__/config.rum.spec.js)
- [api/server/routes/__tests__/rum.spec.js](api/server/routes/__tests__/rum.spec.js)
- [api/server/routes/index.js](api/server/routes/index.js)
- [api/server/routes/oauth.js](api/server/routes/oauth.js)
- [api/server/routes/oauth.test.js](api/server/routes/oauth.test.js)
- [api/server/routes/rum.js](api/server/routes/rum.js)
- [api/server/services/Config/rum.js](api/server/services/Config/rum.js)
- [client/index.html](client/index.html)
- [client/src/lib/rum/useRum.spec.tsx](client/src/lib/rum/useRum.spec.tsx)
- [client/src/lib/rum/useRum.ts](client/src/lib/rum/useRum.ts)
- [client/src/main.jsx](client/src/main.jsx)
- [client/vite.config.ts](client/vite.config.ts)
- [e2e/specs/mock/scenarios/oauth-pages.spec.ts](e2e/specs/mock/scenarios/oauth-pages.spec.ts)
- [packages/api/src/admin/index.ts](packages/api/src/admin/index.ts)
- [packages/api/src/html/devtools.ts](packages/api/src/html/devtools.ts)
- [packages/api/src/html/index.ts](packages/api/src/html/index.ts)
- [packages/api/src/index.ts](packages/api/src/index.ts)
- [packages/api/src/oauth/callback.spec.ts](packages/api/src/oauth/callback.spec.ts)
- [packages/api/src/oauth/callback.ts](packages/api/src/oauth/callback.ts)
- [packages/api/src/oauth/error.spec.ts](packages/api/src/oauth/error.spec.ts)
- [packages/api/src/oauth/error.ts](packages/api/src/oauth/error.ts)
- [packages/api/src/oauth/failure.spec.ts](packages/api/src/oauth/failure.spec.ts)
- [packages/api/src/oauth/failure.ts](packages/api/src/oauth/failure.ts)
- [packages/api/src/oauth/index.ts](packages/api/src/oauth/index.ts)
- [packages/api/src/rum/proxy.spec.ts](packages/api/src/rum/proxy.spec.ts)
- [packages/api/src/rum/proxy.ts](packages/api/src/rum/proxy.ts)

</details>



This page details the backend server startup architecture, Express initialization in `api/server/index.js` and `api/server/experimental.js`, clustering mechanisms, security headers, Content Security Policy (CSP), health endpoints, Prometheus metrics, Real User Monitoring (RUM) proxy, Langfuse tracing, and OpenTelemetry (OTel) fanout configuration.

## Server Bootstrap and Initialization

The LibreChat backend server is an Express.js application bootstrapped via `api/server/index.js` or clustered via `api/server/experimental.js`.

### Main Server Entry Point (`index.js`)

The standard entry point `api/server/index.js` orchestrates environment credential loading [api/server/index.js:1](), telemetry initialization [api/server/index.js:3](), path aliasing [api/server/index.js:6](), ReDoS-safe regex engine configuration [api/server/index.js:105-110](), database connection [api/server/index.js:75](), background task setup, and middleware registration.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CredentialLoading"] --> B["DatabaseConnection"]
        B --> C["ServerListening"]
    end
    subgraph "CodeEntitySpace"
        D["require_credentials"] --> E["connectDb"]
        E --> F["configureGenerationStreams"]
        F --> G["app_listen"]
    end
    A -.-> D
    B -.-> E
    C -.-> G
```
**Diagram: Server Bootstrap Bridge (`api/server/index.js`)**

Sources:
- [api/server/index.js:1-178]()
- [api/server/index.spec.js:65-174]()

Startup readiness gates prevent premature query and chat execution:
- **Server Readiness**: The `serverReady` boolean flag starts as `false` and is protected by `rejectChatStartsUntilReady` middleware [api/server/index.js:120,127](), which responds with `503 Service Unavailable`, a `SERVER_NOT_READY_CODE` error payload [api/server/index.js:124](), and a `Retry-After: 1` header [api/server/index.js:125]() for incoming chat POST requests.
- **Schedule Gate**: `createScheduleWriteGate` restricts schedule writes until the scheduling subsystem is active [api/server/index.js:67,139]().

Sources:
- [api/server/index.js:119-142]()

### Experimental Clustered Server (`experimental.js`)

`api/server/experimental.js` provides a clustered server mode [api/server/experimental.js:110]() using Node.js `cluster` [api/server/experimental.js:13]() to simulate multi-pod deployments and test Redis cache flushing across worker instances [api/server/experimental.js:120]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P["ClusterPrimary"] --> F["FlushRedisCache"]
        F --> W["ForkWorkers"]
    end
    subgraph "CodeEntitySpace"
        X["cluster_isPrimary"] --> Y["flushRedisCache"]
        Y --> Z["cluster_fork"]
    end
    P -.-> X
    F -.-> Y
    W -.-> Z
```
**Diagram: Clustered Bootstrap Bridge (`api/server/experimental.js`)**

Sources:
- [api/server/experimental.js:1-183]()
- [api/server/experimental.spec.js:7-36]()

---

## Startup Readiness Gates and Lifecycle Reconcilers

During startup, database connections and Redis synchronization must complete before accepting production load.
- **Redis Readiness**: `waitForKeyvRedisClient` ensures shared keyv Redis caching is accessible [api/server/index.js:69]() prior to initializing agent triggers or subagent task routing.
- **Lifecycle Reconciler**: `startCodeEnvironmentLifecycleReconciler` manages isolated code execution environments, initialized immediately after `connectDb()` establishes connection [api/server/index.js:68,75]().

Sources:
- [api/server/index.js:58-75]()
- [api/server/index.spec.js:123-162]()

---

## Security, Headers & Content Security Policy (CSP)

LibreChat integrates rigorous security controls to guard against injection, clickjacking, and XSS vulnerabilities.

### Security Headers & Sanitization
- **NoSQL Injection Defense**: `express-mongo-sanitize` (`mongoSanitize`) strips prohibited query operators from user-supplied payloads [api/server/index.js:14]().
- **Header Encoding**: `encodeHeaderValue` [packages/api/src/utils/env.ts:81-100]() detects non-ASCII extended Unicode characters (>255) in environment variables or user metadata passed to Model Context Protocol (MCP) transport headers, encoding them with a `b64:` prefix to prevent `ByteString` validation errors in fetch transport layers [packages/api/src/utils/env.spec.ts:66-70]().

Sources:
- [api/server/index.js:14]()
- [packages/api/src/utils/env.ts:81-100]()

### Content Security Policy (CSP)
- CSP policies are generated via `createCspPolicy` and injected per-request using `applyCspNonce` and `issueCsp` [api/server/index.js:18-22]().
- Request body sanitization is enforced through `createRequestSanitizer` [api/server/index.js:72]().

Sources:
- [api/server/index.js:16-27]()

---

## Health Endpoints & Readiness Probes

- **Liveness and Readiness**: Container probes interact with standard Express routing handlers [api/server/index.js:118]().
- **Server Timeouts**: Configured via `configureServerTimeouts` to handle connection draining and graceful teardown during container recycling [api/server/index.js:56]().

Sources:
- [api/server/index.js:56-57]()

---

## Prometheus Metrics & Authorization (`/metrics`)

Prometheus monitoring is configured via `createMetrics` [api/server/index.js:20](), providing request path normalization and metric collection. Access to the `/metrics` endpoint is protected by bearer token authentication using `METRICS_SECRET` [api/server/index.metrics.spec.js:88-155]().

```mermaid
graph TD
    subgraph "ObservabilitySpace"
        REQ["IncomingRequest"] --> MW["metricsMiddleware"]
        MW --> NORM["normalizePath"]
        NORM --> REC["RecordDurations"]
        SCRAPE["GET /metrics"] --> AUTH["VerifyMetricsSecret"]
        AUTH --> EXPOSE["ExposePrometheusRegistry"]
    end
```
**Diagram: Prometheus Metrics & Scraping Pipeline**

Sources:
- [api/server/index.js:20]()
- [api/server/index.metrics.spec.js:109-164]()

---

## RUM Proxy, Langfuse Tracing & OpenTelemetry Fanout

- **RUM Proxy**: Forwards client-side diagnostic and performance events through backend proxy routes using `excludeRumBodyParser` and RUM middleware layers [api/server/index.js:30]().
- **Langfuse Tracing**: Implements span tracking, trace management, and feedback handlers via dedicated admin routes (`adminLangfuse`) [api/server/routes/index.js:8]() and backend services [packages/api/src/admin/index.ts:4]().
- **OpenTelemetry Fanout**: Initialized via the `telemetry` module [api/server/index.js:3]() to export distributed traces and metrics to OpenTelemetry collectors and downstream services.

Sources:
- [api/server/index.js:3,30]()
- [api/server/routes/index.js:8]()
- [packages/api/src/admin/index.ts:4]()

---

# Page: Middleware, Rate Limiting & Abuse Protection

# Middleware, Rate Limiting & Abuse Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/Balance.js](api/server/controllers/Balance.js)
- [api/server/controllers/Balance.spec.js](api/server/controllers/Balance.spec.js)
- [api/server/controllers/auth/LogoutController.js](api/server/controllers/auth/LogoutController.js)
- [api/server/controllers/auth/LogoutController.spec.js](api/server/controllers/auth/LogoutController.spec.js)
- [api/server/controllers/auth/oauth.js](api/server/controllers/auth/oauth.js)
- [api/server/controllers/auth/oauth.spec.js](api/server/controllers/auth/oauth.spec.js)
- [api/server/middleware/__tests__/requireJwtAuth.spec.js](api/server/middleware/__tests__/requireJwtAuth.spec.js)
- [api/server/middleware/index.js](api/server/middleware/index.js)
- [api/server/middleware/limiters/index.js](api/server/middleware/limiters/index.js)
- [api/server/middleware/requireJwtAuth.js](api/server/middleware/requireJwtAuth.js)
- [api/server/routes/__tests__/auth.tenant.spec.js](api/server/routes/__tests__/auth.tenant.spec.js)
- [api/server/routes/admin/auth.js](api/server/routes/admin/auth.js)
- [api/server/routes/admin/auth.openid.test.js](api/server/routes/admin/auth.openid.test.js)
- [api/server/routes/admin/auth.refresh.test.js](api/server/routes/admin/auth.refresh.test.js)
- [api/server/routes/auth.2fa-ratelimit.test.js](api/server/routes/auth.2fa-ratelimit.test.js)
- [api/server/routes/auth.cloudfront.test.js](api/server/routes/auth.cloudfront.test.js)
- [api/server/routes/auth.cross-site.test.js](api/server/routes/auth.cross-site.test.js)
- [api/server/routes/auth.js](api/server/routes/auth.js)
- [api/server/routes/auth.reset-password-ratelimit.test.js](api/server/routes/auth.reset-password-ratelimit.test.js)
- [api/server/routes/user.js](api/server/routes/user.js)
- [api/server/services/OpenIDRefreshFlight.spec.js](api/server/services/OpenIDRefreshFlight.spec.js)
- [api/server/services/OpenIDRefreshRecovery.js](api/server/services/OpenIDRefreshRecovery.js)
- [api/server/services/OpenIDSessionRefresh.js](api/server/services/OpenIDSessionRefresh.js)
- [api/server/services/OpenIDSessionRefresh.spec.js](api/server/services/OpenIDSessionRefresh.spec.js)
- [client/src/components/Auth/SocialLoginRender.tsx](client/src/components/Auth/SocialLoginRender.tsx)
- [client/src/utils/__tests__/balance.spec.ts](client/src/utils/__tests__/balance.spec.ts)
- [client/src/utils/balance.ts](client/src/utils/balance.ts)
- [e2e/specs/mock/scenarios/admin-auth-log-ids.spec.ts](e2e/specs/mock/scenarios/admin-auth-log-ids.spec.ts)
- [e2e/specs/mock/scenarios/terms-acceptance.spec.ts](e2e/specs/mock/scenarios/terms-acceptance.spec.ts)
- [packages/api/src/auth/adminPkce.spec.ts](packages/api/src/auth/adminPkce.spec.ts)
- [packages/api/src/auth/exchange.spec.ts](packages/api/src/auth/exchange.spec.ts)
- [packages/api/src/auth/exchange.ts](packages/api/src/auth/exchange.ts)
- [packages/api/src/auth/openid/errors.spec.ts](packages/api/src/auth/openid/errors.spec.ts)
- [packages/api/src/auth/openid/errors.ts](packages/api/src/auth/openid/errors.ts)
- [packages/api/src/auth/openid/flight.spec.ts](packages/api/src/auth/openid/flight.spec.ts)
- [packages/api/src/auth/openid/flight.ts](packages/api/src/auth/openid/flight.ts)
- [packages/api/src/auth/openid/recovery.spec.ts](packages/api/src/auth/openid/recovery.spec.ts)
- [packages/api/src/auth/openid/recovery.ts](packages/api/src/auth/openid/recovery.ts)
- [packages/api/src/auth/openid/session.ts](packages/api/src/auth/openid/session.ts)
- [packages/api/src/auth/openid/types.ts](packages/api/src/auth/openid/types.ts)
- [packages/api/src/auth/refresh.spec.ts](packages/api/src/auth/refresh.spec.ts)
- [packages/api/src/auth/refresh.ts](packages/api/src/auth/refresh.ts)
- [packages/api/src/cache/consume.ts](packages/api/src/cache/consume.ts)
- [packages/api/src/middleware/admin.spec.ts](packages/api/src/middleware/admin.spec.ts)
- [packages/api/src/middleware/admin.ts](packages/api/src/middleware/admin.ts)
- [packages/api/src/middleware/balance.spec.ts](packages/api/src/middleware/balance.spec.ts)
- [packages/api/src/middleware/balance.ts](packages/api/src/middleware/balance.ts)
- [packages/api/src/middleware/checkBalance.spec.ts](packages/api/src/middleware/checkBalance.spec.ts)
- [packages/api/src/middleware/checkBalance.ts](packages/api/src/middleware/checkBalance.ts)
- [packages/api/src/middleware/index.ts](packages/api/src/middleware/index.ts)
- [packages/api/src/middleware/terms.spec.ts](packages/api/src/middleware/terms.spec.ts)
- [packages/api/src/middleware/terms.ts](packages/api/src/middleware/terms.ts)
- [packages/api/src/pulls/connect.spec.ts](packages/api/src/pulls/connect.spec.ts)
- [packages/api/src/pulls/connect.ts](packages/api/src/pulls/connect.ts)
- [packages/api/src/types/balance.ts](packages/api/src/types/balance.ts)
- [packages/data-provider/src/balance.ts](packages/data-provider/src/balance.ts)
- [packages/data-schemas/src/methods/transaction.spec.ts](packages/data-schemas/src/methods/transaction.spec.ts)
- [packages/data-schemas/src/methods/transaction.ts](packages/data-schemas/src/methods/transaction.ts)
- [packages/data-schemas/src/methods/user.methods.spec.ts](packages/data-schemas/src/methods/user.methods.spec.ts)
- [packages/data-schemas/src/methods/user.ts](packages/data-schemas/src/methods/user.ts)
- [packages/data-schemas/src/schema/balance.ts](packages/data-schemas/src/schema/balance.ts)
- [packages/data-schemas/src/schema/user.ts](packages/data-schemas/src/schema/user.ts)
- [packages/data-schemas/src/types/balance.ts](packages/data-schemas/src/types/balance.ts)
- [packages/data-schemas/src/types/user.ts](packages/data-schemas/src/types/user.ts)

</details>



This page details the middleware architecture within LibreChat, focusing on how requests are processed, validated, and protected against abuse. It covers the middleware registry, various rate limiters, the `checkBan` and `logViolation` mechanisms for abuse protection, domain checks, and request validation across both the backend server and shared API packages.

## Middleware Registry

The core backend middleware registry is located at `api/server/middleware/index.js` [api/server/middleware/index.js:1-77](), while shared enterprise and modular middleware are exposed via `@librechat/api` in `packages/api/src/middleware/index.ts` [packages/api/src/middleware/index.ts:1-39](). These files act as central export points for custom middleware functions used throughout the LibreChat API, consolidating authentication, validation, logging, and security measures.

The `module.exports` object in `api/server/middleware/index.js` [api/server/middleware/index.js:43-82]() groups related middleware (such as `abortMiddleware`, `validate`, `limiters`, and `accessResources`) and individually exports items like `checkBan`, `uaParser`, and `setHeaders`. Similarly, `packages/api/src/middleware/index.ts` [packages/api/src/middleware/index.ts:1-39]() exports specialized guards like `createPreAuthTenantGuard`, `requirePreAuthTenantContext`, and message/content filter middleware.

For example, `api/server/routes/auth.js` [api/server/routes/auth.js:75-84]() applies `logHeaders`, `requireSameOrigin`, `loginLimiter`, `checkBan`, `validateEmailLogin`, and auth strategies. The admin authentication router `api/server/routes/admin/auth.js` [api/server/routes/admin/auth.js:161-173]() also uses `preAuthTenantMiddleware`, `requirePreAuthTenantContext`, `logHeaders`, `requireSameOrigin`, `loginLimiter`, `checkBan`, `validateEmailLogin`, `requireLocalAuth`, `tenantContextMiddleware`, `requireAdminAccess`, and `setBalanceConfig`.

```mermaid
graph TD
    subgraph "api/server/middleware/index.js"
        A["abortMiddleware"]
        B["validate"]
        C["limiters"]
        D["accessResources"]
        F["checkBan"]
        I["logHeaders"]
        J["markOAuthNavigation"]
        V["checkDomainAllowed"]
        W["validateEmailLogin"]
        X["validateRegistration"]
        Y["validatePasswordReset"]
        Z["validateMessageReq"]
        AA["validateModel"]
    end

    subgraph "packages/api/src/middleware/index.ts"
        P1["createPreAuthTenantGuard"]
        P2["requirePreAuthTenantContext"]
        P3["tenantContextMiddleware"]
        P4["preAuthTenantMiddleware"]
        P5["checkBalance"]
        P6["requireTermsAcceptance"]
    end

    subgraph "api/server/routes/auth.js"
        AuthRouter["/auth routes"]
        AuthRouter -- "uses" --> P2
        AuthRouter -- "uses" --> I
        AuthRouter -- "uses" --> requireSameOrigin
        AuthRouter -- "uses" --> C
        AuthRouter -- "uses" --> F
        AuthRouter -- "uses" --> W
        AuthRouter -- "uses" --> requireLocalAuth
        AuthRouter -- "uses" --> setBalanceConfig
        AuthRouter -- "uses" --> X
        AuthRouter -- "uses" --> Y
        AuthRouter -- "uses" --> P6
    end

    subgraph "api/server/routes/admin/auth.js"
        AdminAuthRouter["/admin/auth routes"]
        AdminAuthRouter -- "uses" --> P4
        AdminAuthRouter -- "uses" --> P2
        AdminAuthRouter -- "uses" --> I
        AdminAuthRouter -- "uses" --> requireSameOrigin
        AdminAuthRouter -- "uses" --> C
        AdminAuthRouter -- "uses" --> F
        AdminAuthRouter -- "uses" --> W
        AdminAuthRouter -- "uses" --> requireLocalAuth
        AdminAuthRouter -- "uses" --> P3
        AdminAuthRouter -- "uses" --> requireAdminAccess
        AdminAuthRouter -- "uses" --> setBalanceConfig
    end
```
**Middleware Registry and Route Integration**
Sources: [api/server/middleware/index.js:1-82](), [packages/api/src/middleware/index.ts:1-39](), [api/server/routes/auth.js:75-84](), [api/server/routes/admin/auth.js:161-173]()

## Rate Limiting

LibreChat implements various rate limiters to prevent abuse and ensure fair resource usage. These limiters are defined in `api/server/middleware/limiters/` and exported via `api/server/middleware/limiters/index.js` [api/server/middleware/limiters/index.js:1-51]() utilizing `express-rate-limit`.

Key limiters include:
*   **Login Limiter**: `loginLimiter` [api/server/middleware/limiters/index.js:35]() prevents brute-force login attempts.
*   **Registration Limiter**: `registerLimiter` [api/server/middleware/limiters/index.js:38]() controls the rate of new user registrations.
*   **Message Limiters**: Restrict messages sent per IP and user to protect LLM backends [api/server/middleware/limiters/index.js:30]().
*   **Upload Limiters**: `uploadLimiters` manage file upload frequencies [api/server/middleware/limiters/index.js:28]().
*   **Password Reset Limiters**: `resetPasswordLimiter` and `resetPasswordSubmissionLimiter` [api/server/middleware/limiters/index.js:46-48]() control password reset flows.
*   **Two-Factor Authentication Limiters**: `twoFactorTempLimiter` and `twoFactorSetupLimiter` [api/server/middleware/limiters/index.js:49-50]() govern 2FA verification attempts.
*   **Passkey Limiters**: `passkeyLimiter` and `passkeyStepUpLimiter` [api/server/middleware/limiters/index.js:40-41]() control passkey authentication and registration attempts.

```mermaid
graph TD
    IncomingRequest["IncomingRequest"] --> RateLimiterMiddleware{RateLimiterMiddleware};
    RateLimiterMiddleware -- "Within Limit" --> NextMiddlewareOrRouteHandler[NextMiddlewareOrRouteHandler];
    RateLimiterMiddleware -- "Exceeds Limit" --> createHandler[createHandler];
    createHandler -- "Logs Violation" --> logViolation[logViolation];
    createHandler -- "Denies Request" --> denyRequest[denyRequest];
    logViolation --> ViolationLogStore[ViolationLogStore];
    denyRequest --> ClientErrorResponse[ClientErrorResponse];

    subgraph "api/server/middleware/limiters/index.js"
        loginLimiter["loginLimiter"]
        registerLimiter["registerLimiter"]
        messageLimiters["messageLimiters"]
        uploadLimiters["uploadLimiters"]
        resetPasswordLimiter["resetPasswordLimiter"]
        resetPasswordSubmissionLimiter["resetPasswordSubmissionLimiter"]
        twoFactorTempLimiter["twoFactorTempLimiter"]
        twoFactorSetupLimiter["twoFactorSetupLimiter"]
        passkeyLimiter["passkeyLimiter"]
        passkeyStepUpLimiter["passkeyStepUpLimiter"]
    end

    loginLimiter --> createHandler;
    registerLimiter --> createHandler;
    messageLimiters --> createHandler;
    uploadLimiters --> createHandler;
    resetPasswordLimiter --> createHandler;
    resetPasswordSubmissionLimiter --> createHandler;
    twoFactorTempLimiter --> createHandler;
    twoFactorSetupLimiter --> createHandler;
    passkeyLimiter --> createHandler;
    passkeyStepUpLimiter --> createHandler;
```
**Rate Limiting Data Flow**
Sources: [api/server/middleware/limiters/index.js:1-51]()

## Abuse Protection: `checkBan` and `logViolation`

LibreChat employs a robust system for detecting and responding to abusive behavior using `checkBan` and `logViolation`.

### `logViolation` and `banViolation`
*   **`logViolation`**: Identifies the user via `req.user.id` or `req.user._id`, increments violation scores in cache (`getLogStores`), and triggers ban evaluation.
*   **`banViolation`**: Checks `BAN_VIOLATIONS` environment variable and duration intervals, revoking user sessions (`deleteAllUserSessions`) and clearing authentication cookies if thresholds are exceeded.

Sources: [api/cache/logViolation.js:1-40](), [api/cache/banViolation.js:1-90]()

### `checkBan` Middleware
The `checkBan` middleware [api/server/middleware/index.js:49]() is executed early in request lifecycles:
1.  **Cache Lookup**: Evaluates `banCache` (Keyv) for existing IP or user ID bans.
2.  **Ban Response**: Handles OAuth redirects, interactive chat denials (`denyRequest`), or `403 Forbidden` responses via `banResponse`.
3.  **Database Fallback**: Queries `banLogs` if not present in cache, cleaning up expired bans and caching active results.

```mermaid
graph TD
    IncomingRequest["IncomingRequest"] --> checkBan[checkBan];
    checkBan -- "BAN_VIOLATIONS Enabled" --> checkCache{Check banCache Keyv};
    checkCache -- "Ban Found" --> banResponse[banResponse];
    banResponse -- "OAuth Navigation" --> RedirectOAuthFailure[RedirectOAuthFailure];
    banResponse -- "Interactive Chat" --> denyRequest[denyRequest];
    banResponse -- "Other" --> Response403Forbidden[Response403Forbidden];
    checkCache -- "No Cache Match" --> checkDB{Check banLogs DB};
    checkDB -- "Active Ban" --> PopulateCache[Populate banCache];
    PopulateCache --> banResponse;
    checkDB -- "Expired Ban" --> RemoveBanRecord[RemoveBanRecord];
    RemoveBanRecord --> AllowRequest[AllowRequest];
    checkDB -- "No Ban" --> AllowRequest;

    subgraph "api/server/middleware/checkBan.js"
        checkBan
        banResponse
    end
```
**Abuse Protection and Ban Verification Flow**
Sources: [api/server/middleware/checkBan.js:1-174]()

## Domain Checks

The `checkDomainAllowed` middleware verifies that requests originate from or route to permissible domains, preventing SSRF and OAuth redirect exploits. For instance, `checkDomainAllowed` [api/server/middleware/index.js:72]() is used in routes like `api/server/routes/oauth.js` [api/server/routes/oauth.js:96]() to validate client redirect domains against configurations after OAuth callback authentication.

Sources: [api/server/middleware/checkDomainAllowed.js:1-34](), [api/server/middleware/index.js:72]()

## Request Validation

LibreChat applies dedicated request validation middleware before route handlers to guarantee payload structure and security integrity:
*   **`validateEmailLogin`**: Validates credentials on local login [api/server/middleware/index.js:81]().
*   **`validateRegistration`**: Validates registration payloads [api/server/middleware/index.js:79]().
*   **`validatePasswordReset`**: Validates reset tokens and new passwords [api/server/middleware/index.js:80]().
*   **`validateMessageReq`**: Validates message request structures via `prepareMessageRequestValidation` and `sendValidationResponse` [api/server/middleware/index.js:9-15]().
*   **`validateModel`**: Asserts requested model accessibility [api/server/middleware/index.js:33]().

Sources: [api/server/middleware/index.js:1-82](), [api/server/middleware/validateMessageReq.js:1-3]()

---

# Page: Conversations & Messages API

# Conversations & Messages API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/middleware/__tests__/validateMessageReq.spec.js](api/server/middleware/__tests__/validateMessageReq.spec.js)
- [api/server/middleware/validateMessageReq.js](api/server/middleware/validateMessageReq.js)
- [api/server/routes/__test-utils__/convos-route-mocks.js](api/server/routes/__test-utils__/convos-route-mocks.js)
- [api/server/routes/__tests__/convos-duplicate-ratelimit.spec.js](api/server/routes/__tests__/convos-duplicate-ratelimit.spec.js)
- [api/server/routes/__tests__/convos.spec.js](api/server/routes/__tests__/convos.spec.js)
- [api/server/routes/__tests__/messages-content-edit.spec.js](api/server/routes/__tests__/messages-content-edit.spec.js)
- [api/server/routes/__tests__/messages-delete.spec.js](api/server/routes/__tests__/messages-delete.spec.js)
- [api/server/routes/__tests__/messages-feedback.spec.js](api/server/routes/__tests__/messages-feedback.spec.js)
- [api/server/routes/__tests__/messages-get-real-validation.spec.js](api/server/routes/__tests__/messages-get-real-validation.spec.js)
- [api/server/routes/__tests__/messages-get.spec.js](api/server/routes/__tests__/messages-get.spec.js)
- [api/server/routes/__tests__/messages-retention.spec.js](api/server/routes/__tests__/messages-retention.spec.js)
- [api/server/routes/__tests__/messages-subagent-thread.spec.js](api/server/routes/__tests__/messages-subagent-thread.spec.js)
- [api/server/routes/__tests__/messages-update.spec.js](api/server/routes/__tests__/messages-update.spec.js)
- [api/server/routes/__tests__/share.spec.js](api/server/routes/__tests__/share.spec.js)
- [api/server/routes/convos.js](api/server/routes/convos.js)
- [api/server/routes/messages.js](api/server/routes/messages.js)
- [api/server/routes/share.js](api/server/routes/share.js)
- [api/server/utils/import/fork.js](api/server/utils/import/fork.js)
- [api/server/utils/import/fork.spec.js](api/server/utils/import/fork.spec.js)
- [api/server/utils/import/importBatchBuilder.js](api/server/utils/import/importBatchBuilder.js)
- [api/server/utils/import/importers-timestamp.spec.js](api/server/utils/import/importers-timestamp.spec.js)
- [api/server/utils/import/importers.js](api/server/utils/import/importers.js)
- [api/server/utils/import/importers.spec.js](api/server/utils/import/importers.spec.js)
- [client/src/components/Conversations/ConvoOptions/ShareButton.tsx](client/src/components/Conversations/ConvoOptions/ShareButton.tsx)
- [client/src/components/Conversations/ConvoOptions/SharedLinkButton.tsx](client/src/components/Conversations/ConvoOptions/SharedLinkButton.tsx)
- [e2e/specs/mock/scenarios/conversation-list-filters.spec.ts](e2e/specs/mock/scenarios/conversation-list-filters.spec.ts)
- [e2e/specs/mock/scenarios/ephemeral-retention.spec.ts](e2e/specs/mock/scenarios/ephemeral-retention.spec.ts)
- [packages/api/src/conversations/archive.spec.ts](packages/api/src/conversations/archive.spec.ts)
- [packages/api/src/conversations/archive.ts](packages/api/src/conversations/archive.ts)
- [packages/api/src/conversations/chatgpt.spec.ts](packages/api/src/conversations/chatgpt.spec.ts)
- [packages/api/src/conversations/chatgpt.ts](packages/api/src/conversations/chatgpt.ts)
- [packages/api/src/conversations/filters.spec.ts](packages/api/src/conversations/filters.spec.ts)
- [packages/api/src/conversations/filters.ts](packages/api/src/conversations/filters.ts)
- [packages/api/src/conversations/lineage.spec.ts](packages/api/src/conversations/lineage.spec.ts)
- [packages/api/src/conversations/lineage.ts](packages/api/src/conversations/lineage.ts)
- [packages/api/src/middleware/messageValidation.ts](packages/api/src/middleware/messageValidation.ts)
- [packages/api/src/shared-links/access.test.ts](packages/api/src/shared-links/access.test.ts)
- [packages/api/src/shared-links/access.ts](packages/api/src/shared-links/access.ts)
- [packages/data-provider/src/feedback.spec.ts](packages/data-provider/src/feedback.spec.ts)
- [packages/data-provider/src/feedback.ts](packages/data-provider/src/feedback.ts)
- [packages/data-schemas/src/methods/conversation.spec.ts](packages/data-schemas/src/methods/conversation.spec.ts)
- [packages/data-schemas/src/methods/conversation.ts](packages/data-schemas/src/methods/conversation.ts)
- [packages/data-schemas/src/methods/share.test.ts](packages/data-schemas/src/methods/share.test.ts)
- [packages/data-schemas/src/methods/share.ts](packages/data-schemas/src/methods/share.ts)
- [packages/data-schemas/src/schema/convo.ts](packages/data-schemas/src/schema/convo.ts)
- [packages/data-schemas/src/schema/defaults.ts](packages/data-schemas/src/schema/defaults.ts)
- [packages/data-schemas/src/schema/preset.ts](packages/data-schemas/src/schema/preset.ts)
- [packages/data-schemas/src/schema/share.ts](packages/data-schemas/src/schema/share.ts)
- [packages/data-schemas/src/types/convo.ts](packages/data-schemas/src/types/convo.ts)
- [packages/data-schemas/src/types/share.ts](packages/data-schemas/src/types/share.ts)

</details>



This page details the API routes, controllers, and database persistence methods for managing conversations and messages within LibreChat. It covers how conversations are retrieved, created, updated, and deleted, as well as features such as conversation titling, imports, forking, sharing, subagent thread tracking, and message tool call previews.

Sources:
- [api/server/routes/convos.js]()
- [api/server/routes/messages.js]()
- [packages/data-schemas/src/methods/conversation.ts]()
- [packages/data-schemas/src/methods/message.ts]()
- [api/server/utils/import/importers.js]()
- [api/server/utils/import/fork.js]()
- [packages/data-schemas/src/methods/share.ts]()
- [api/server/routes/share.js]()

## Conversation Routes & Controllers

The `/api/convos` endpoint router handles all conversation-level operations, including pagination, updates, archiving, imports, forks, and subagent interactions [api/server/routes/convos.js:81]().

### Get Conversations & Cursor Pagination

- **Route:** `GET /api/convos`
- **Query Parameters:** `cursor`, `sortBy`, `sortDirection`, `pageSize`, `conversationId`, `messageId`, `search` [api/server/routes/convos.js:125-136]()
- **Implementation:**
  - Normalizes parameters using `normalizeLimit`, `normalizeSortDirection`, and `normalizeSortField` [api/server/routes/convos.js:6-8]().
  - Leverages database query methods such as `db.getConvosByCursor` and `db.getConvosQueried` to fetch paginated collections from MongoDB.
  - Applies conversation list filters via `resolveConversationListFilters` [api/server/routes/convos.js:9]().

Sources:
- [api/server/routes/convos.js:6-9]()
- [packages/data-schemas/src/methods/conversation.ts]()

### Conversation Retrieval, Updates & Title Filtering

- **Route:** `GET /api/convos/:conversationId`
  - Fetches a single conversation using ownership validation via `db.getConvoOwnership` [api/server/routes/convos.js:88]().
- **Route:** `POST /api/convos/update`
  - Uses `db.saveConvo` to persist modifications and applies `filterConversationTitle` middleware (backed by `createContentFilter` and `extractConversationTitleContent`) to sanitize and validate title contents [api/server/routes/convos.js:44-48]().

Sources:
- [api/server/routes/convos.js:44-48]()
- [packages/data-schemas/src/methods/conversation.ts]()

### Deletion, Archiving & Clear Operations

- **Delete:** `POST /api/convos/delete` invokes `db.deleteConvos` alongside `deleteAllSharedLinksWithCleanup` and `deleteConvoSharedLinksWithCleanup` to remove associated shared resources [api/server/routes/convos.js:42-43]().
- **Archive All:** `POST /api/convos/archive/all` delegates to `archiveAllHandler` which executes `db.archiveAllConvos` [api/server/routes/convos.js:13]().
- **Archive Individual:** Delegates to `archiveHandler` using `db.saveConvo` and `db.getConvoRetention` [api/server/routes/convos.js:14-18]().

Sources:
- [api/server/routes/convos.js:13-18]()
- [api/server/routes/convos.js:42-43]()

### Import, Fork & Subagent Threads

- **Import:** `POST /api/convos/import` uses `multer` file upload middleware and `importConversations` logic [api/server/routes/convos.js:67]() to ingest backup JSON files from external platforms or LibreChat exports.
- **Fork:** `POST /api/convos/fork` utilizes `forkConversation` and `duplicateConversation` utilities [api/server/routes/convos.js:64]().
- **Subagent Management:**
  - `GET /api/convos/:conversationId/subagents`: Lists child subagent threads via `parentSubagentIndexHandler` [api/server/routes/convos.js:21]().
  - `POST /api/convos/:conversationId/subagents/:subagentThreadId/control`: Handles control operations (`steer`, `queue`, `interrupt`) validated by `validateSubagentControlRequest`, filtered by `filterSubagentControlMessage`, and processed by `subagentControlHandler` [api/server/routes/convos.js:17-19]() [api/server/routes/convos.js:121-126]().

Sources:
- [api/server/routes/convos.js:17-67]()
- [api/server/routes/convos.js:121-126]()
- [api/server/utils/import/fork.js]()

Diagram: Conversation Route Mapping (Natural Language Space to Code Entity Space)
```mermaid
graph TD
  UserAction["User Action: List/Update/Fork/Delete Convo"] --> ExpressRouter["express.Router in api/server/routes/convos.js"]
  ExpressRouter --> |"GET /api/convos"| GetConvos["db.getConvosByCursor() in packages/data-schemas/src/methods/conversation.ts"]
  ExpressRouter --> |"POST /api/convos/update"| SaveConvo["db.saveConvo() in packages/data-schemas/src/methods/conversation.ts"]
  ExpressRouter --> |"POST /api/convos/fork"| ForkConvo["forkConversation() in api/server/utils/import/fork.js"]
  ExpressRouter --> |"POST /api/convos/import"| ImportConvos["importConversations() in api/server/utils/import/importers.js"]
  GetConvos --> MongoConvoDB[("MongoDB Conversation Collection")]
  SaveConvo --> MongoConvoDB
  ForkConvo --> MongoConvoDB
  ImportConvos --> MongoConvoDB
```
Sources:
- [api/server/routes/convos.js:80-96]()
- [packages/data-schemas/src/methods/conversation.ts]()
- [api/server/utils/import/fork.js]()

---

## Message Routes & Controllers

The `/api/messages` endpoint router manages message retrieval, updates, deletions, tool-call previews, and feedback telemetry.

### Get Messages & Tool Call Previews

- **Route:** `GET /api/messages`
- **Query Parameters:** `conversationId`, `messageId`, `cursor`, `sortBy`, `sortDirection`, `pageSize`, `search` [api/server/routes/messages.js:128-136]()
- **Implementation:**
  - Resolves message page size using `resolveMessagesPageSize` [api/server/routes/messages.js:138]().
  - Validates conversation ownership (`db.getConvoOwnership`) and reads messages via `db.getMessages` or `db.getMessagesByCursor`, projecting fields using `CLIENT_MESSAGE_SELECT` [api/server/routes/messages.js:149-157]() [packages/data-schemas/src/methods/message.ts]().
  - Enhances messages with tool call previews using `prepareToolCallPreviews` and `withMessageToolCallPreviews` [api/server/routes/messages.js:147]() [api/server/routes/messages.js:39]().

Sources:
- [api/server/routes/messages.js:125-193]()
- [packages/data-schemas/src/methods/message.ts]()

### Message Updates, Deletion & Feedback

- **Update:** `POST /api/messages/update` validates payload data via `validateMessageReq`, sanitizes content with `filterStoredMessageContent`, and invokes `db.updateMessage` [api/server/routes/messages.js:83-89]() [packages/data-schemas/src/methods/message.ts]().
- **Delete:** `POST /api/messages/delete` enforces chat mutation rules and deletes messages using `db.deleteMessages` [packages/data-schemas/src/methods/message.ts]().
- **Feedback:** `POST /api/messages/feedback` processes rating feedback using `feedbackSchema` and transmits scores via `sendFeedbackScore` [api/server/routes/messages.js:6-13]().
- **Subagent Write Guard:** Child thread writes are guarded by `rejectSubagentThreadWrite` which queries `isSubagentThreadWriteBlocked` and returns a `409` status code on violation [api/server/routes/messages.js:100-123]().

Sources:
- [api/server/routes/messages.js:58-123]()
- [packages/data-schemas/src/methods/message.ts]()

Diagram: Message Route Mapping (Natural Language Space to Code Entity Space)
```mermaid
graph TD
  ClientMessageRequest["Client Request: Get/Update/Delete Message"] --> MessagesRouter["express.Router in api/server/routes/messages.js"]
  MessagesRouter --> |"GET /api/messages"| GetMessagesMethod["db.getMessages() in packages/data-schemas/src/methods/message.ts"]
  MessagesRouter --> |"POST /api/messages/update"| UpdateMessageMethod["db.updateMessage() in packages/data-schemas/src/methods/message.ts"]
  MessagesRouter --> |"POST /api/messages/delete"| DeleteMessageMethod["db.deleteMessages() in packages/data-schemas/src/methods/message.ts"]
  GetMessagesMethod --> MongoMessageDB[("MongoDB Message Collection")]
  UpdateMessageMethod --> MongoMessageDB
  DeleteMessageMethod --> MongoMessageDB
```
Sources:
- [api/server/routes/messages.js]()
- [packages/data-schemas/src/methods/message.ts]()

---

## Persistence, Import, Fork & Sharing Methods

Conversation and message persistence operations are encapsulated inside Mongoose schema methods and backend utility functions.

### Conversation & Message Persistence

- **Save Conversation:** Defined in `packages/data-schemas/src/methods/conversation.ts` (`saveConvo`), handles creating or updating conversation metadata, handling timestamps, and stripping sensitive actor checkpoint fields if unauthorized [packages/data-schemas/src/methods/conversation.ts:61-79]().
- **Lane & Actor State:** Supports persistent state tracking such as `IConversationLaneGit`, `ISubagentThreadLease`, and `IAgentEventActorState` to maintain multi-replica coordination for agentic execution [packages/data-schemas/src/types/convo.ts:25-128]().

Sources:
- [packages/data-schemas/src/methods/conversation.ts]()
- [packages/data-schemas/src/types/convo.ts]()

### Importers & Forking

- **Importers:** Located in `api/server/utils/import/importers.js`, `getImporter` inspects incoming JSON structures to select the appropriate parser (ChatGPT, Claude, ChatbotUI, or LibreChat format) [api/server/utils/import/importers.js:96-125](). `sanitizeImportedMessage` strips executable legacy MCP-UI payloads and private tokens from untrusted imports [api/server/utils/import/importers.js:62-87]().
- **Forking:** Utilities like `forkConversation`, `duplicateConversation`, and `forkSharedConversation` (`api/server/utils/import/fork.js`) clone message lineage and build independent branching trees.

Sources:
- [api/server/utils/import/importers.js:62-125]()
- [api/server/utils/import/fork.js]()

### Sharing & Public Snapshots

- **Sharing API:** Handled via routes in `api/server/routes/share.js` and database methods in `packages/data-schemas/src/methods/share.ts`.
- **File Snapshots:** `resolveShareFile` ensures that shared links only serve explicitly snapshotted files while stripping sensitive storage keys (`SENSITIVE_SHARED_FILE_FIELDS`) to prevent unauthorized access to private bucket data [packages/data-schemas/src/methods/share.ts:117-132]().

Sources:
- [api/server/routes/share.js]()
- [packages/data-schemas/src/methods/share.ts]()

---

# Page: Agents & LLM Execution

# Agents & LLM Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app/clients/BaseClient.js](api/app/clients/BaseClient.js)
- [api/app/clients/specs/BaseClient.test.js](api/app/clients/specs/BaseClient.test.js)
- [api/server/controllers/agents/client.js](api/server/controllers/agents/client.js)
- [api/server/controllers/agents/client.test.js](api/server/controllers/agents/client.test.js)
- [api/server/services/Endpoints/agents/initialize.js](api/server/services/Endpoints/agents/initialize.js)
- [api/server/services/Endpoints/agents/initialize.spec.js](api/server/services/Endpoints/agents/initialize.spec.js)
- [packages/api/src/agents/__tests__/initialize.test.ts](packages/api/src/agents/__tests__/initialize.test.ts)
- [packages/api/src/agents/__tests__/run-summarization.test.ts](packages/api/src/agents/__tests__/run-summarization.test.ts)
- [packages/api/src/agents/__tests__/skills.test.ts](packages/api/src/agents/__tests__/skills.test.ts)
- [packages/api/src/agents/initialize.ts](packages/api/src/agents/initialize.ts)
- [packages/api/src/agents/run.ts](packages/api/src/agents/run.ts)
- [packages/api/src/agents/skills.ts](packages/api/src/agents/skills.ts)
- [packages/api/src/agents/tools.spec.ts](packages/api/src/agents/tools.spec.ts)
- [packages/api/src/agents/tools.ts](packages/api/src/agents/tools.ts)

</details>



This page provides a high-level overview of how LibreChat orchestrates agent runs and LLM execution. It covers the end-to-end flow, from client requests to tool execution and streaming responses. As a parent page, it summarizes core architectural concepts and links to detailed child pages for deeper technical exploration.

## Agent Initialization & Run Orchestration

The process of initiating an agent's interaction with the LLM begins with `initializeClient` and `createRun`. These routines set up the agent's environment, load configuration parameters, and prepare the underlying execution graph. Agent discovery and subagent management allow complex architectures where primary agents delegate tasks or coordinate multi-agent workflows. The `initializeClient` function, defined in `api/server/services/Endpoints/agents/initialize.js`, is responsible for setting up the agent's environment, including loading tools and skills. The `createRun` function, found in `packages/api/src/agents/run.ts`, then orchestrates the execution of the agent's logic.

For details, see [Agent Initialization & Run Orchestration](#3.1).

Title: Agent Initialization and Run Execution Flow
```mermaid
graph TD
    ClientRequest["Client Request"] --> initializeClient["initializeClient (api/server/services/Endpoints/agents/initialize.js)"]
    initializeClient --> createRun["createRun (packages/api/src/agents/run.ts)"]
    createRun --> discoverConnectedAgents["discoverConnectedAgents (packages/api/src/agents/discovery.ts)"]
    discoverConnectedAgents --> SubagentManager["SubagentManager"]
    SubagentManager --> Run["Run (@librechat/agents)"]
    Run --> ResponsesAPI["ResponsesAPI"]
    ResponsesAPI --> Client["Client"]
```
Sources: `api/server/controllers/agents/client.js:[1-214]()`, `packages/api/src/agents/run.ts:[1-3195]()`, `api/server/services/Endpoints/agents/initialize.js:[1-2209]()`, `packages/api/src/agents/initialize.ts:[1-2962]()`

## AgentClient & Message Building

The `BaseClient` and `AgentClient` classes manage the conversation lifecycle and message construction. `BaseClient` (`api/app/clients/BaseClient.js`) provides core functionalities like message history loading, token counting, and balance checks. `AgentClient` (`api/server/controllers/agents/client.js`) extends this for agent-specific operations, including handling attachments, applying context to agents, and recording usage. It also manages the persistence of code approval modes and workspace configurations.

For details, see [AgentClient & Message Building](#3.2).

Title: AgentClient Message Building Pipeline
```mermaid
graph TD
    ClientRequest["Client Request"] --> AgentClient["AgentClient (api/server/controllers/agents/client.js)"]
    AgentClient --> BaseClient["BaseClient (api/app/clients/BaseClient.js)"]
    BaseClient --> loadHistory["getMessages (db/models)"]
    loadHistory --> applyTokenLimits["countTokens (@librechat/api)"]
    applyTokenLimits --> processAttachments["buildMessageFiles (@librechat/api)"]
    processAttachments --> formatAgentMessages["formatAgentMessages (api/server/controllers/agents/client.js)"]
    formatAgentMessages --> abortMiddleware["abortMiddleware"]
    abortMiddleware --> recordCollectedUsage["recordCollectedUsage (@librechat/api)"]
    recordCollectedUsage --> Run["Run (@librechat/agents)"]
```
Sources: `api/server/controllers/agents/client.js:[1-214]()`, `api/app/clients/BaseClient.js:[1-244]()`, `api/app/clients/specs/BaseClient.test.js:[1-208]()`, `api/server/controllers/agents/client.test.js:[1-186]()`

## Tools, Skills & Code Execution

Agents interact with external environments via `ToolService` and specialized tool handlers. The `ToolService` (`api/server/services/ToolService.js`) is responsible for loading and managing tools. Skills provide catalogued capabilities and implementation files, managed by functions like `injectSkillCatalog` and `resolveSkillCatalog` (`packages/api/src/agents/skills.ts`). Sandboxed code execution workspaces and structured tools—like DALL-E 3 and web search—extend model functionality. Sub-topics include Human-in-the-Loop (HITL) approval flows, agent memory tools, background tasks, and scheduled runs.

For details, see [Tools, Skills & Code Execution](#3.3).

Title: Tool Execution and Capability Dispatch
```mermaid
graph TD
    AgentDecision["Agent Decision"] --> ToolService["ToolService (api/server/services/ToolService.js)"]
    ToolService --> loadAgentTools["loadAgentTools (api/server/services/ToolService.js)"]
    loadAgentTools --> loadSkillStates["loadSkillStates (packages/api/src/agents/initialize.ts)"]
    loadSkillStates --> codeWorkspace["Code Workspace (packages/api/src/agents/tools.ts)"]
    codeWorkspace --> StructuredTools["Structured Tools"]
    StructuredTools --> WebSearch["WebSearch"]
    StructuredTools --> DALLE3["DALLE3"]
    WebSearch --> LLMResponse["LLM Response"]
    DALLE3 --> LLMResponse["LLM Response"]
    codeWorkspace --> LLMResponse["LLM Response"]
```
Sources: `api/server/services/Endpoints/agents/initialize.js:[1-2209]()`, `packages/api/src/agents/initialize.ts:[1-2962]()`, `packages/api/src/agents/tools.ts:[1-184]()`, `packages/api/src/agents/skills.ts:[1-161]()`

## Provider Endpoints & Model Configuration

LibreChat supports integration with multiple LLM providers, including OpenAI, Anthropic, Google, Bedrock, and custom endpoints. Provider configurations manage initialization parameters, authentication headers, token limits, and pricing maps via helper utilities like `getProviderConfig` (`packages/api/src/endpoints/config/providers.ts`). The `initializeAgent` function (`packages/api/src/agents/initialize.ts`) plays a key role in resolving these configurations for a given agent.

For details, see [Provider Endpoints & Model Configuration](#3.4).

Title: Provider Initialization and Configuration Routing
```mermaid
graph TD
    UserRequest["User Request"] --> ProviderEndpoints["Provider Endpoints"]
    ProviderEndpoints --> OpenAIClient["OpenAIClient"]
    ProviderEndpoints --> AnthropicClient["AnthropicClient"]
    ProviderEndpoints --> GoogleClient["GoogleClient"]
    ProviderEndpoints --> BedrockClient["BedrockClient"]
    ProviderEndpoints --> CustomEndpoint["CustomEndpoint"]
    OpenAIClient --> getProviderConfig["getProviderConfig (packages/api/src/endpoints/config/providers.ts)"]
    AnthropicClient --> getProviderConfig
    GoogleClient --> getProviderConfig
    BedrockClient --> getProviderConfig
    CustomEndpoint --> getProviderConfig
    getProviderConfig --> TokenMapsAndPricing["Token Maps and Pricing"]
    TokenMapsAndPricing --> LLMExecution["LLM Execution"]
```
Sources: `api/server/controllers/agents/client.js:[1-214]()`, `packages/api/src/agents/run.ts:[1-3195]()`, `packages/api/src/agents/initialize.ts:[1-2962]()`

## Streaming & Generation Jobs

The `GenerationJobManager` (`packages/api/src/agents/run.ts`) coordinates asynchronous generation tasks and manages job state persistence using Redis or in-memory stores. Event transport mechanisms handle chunk emission and resumable Server-Sent Events (SSE) to deliver stable streaming updates to the client interface.

For details, see [Streaming & Generation Jobs](#3.5).

Title: Generation Job Management and Event Streaming
```mermaid
graph TD
    LLMExecution["LLM Execution"] --> GenerationJobManager["GenerationJobManager (packages/api/src/agents/run.ts)"]
    GenerationJobManager --> JobStores["Job Stores"]
    JobStores --> RedisStore["RedisStore"]
    JobStores --> InMemoryStore["InMemoryStore"]
    GenerationJobManager --> EventTransport["Event Transport"]
    EventTransport --> ResumableSSE["ResumableSSE"]
    EventTransport --> AssistantsStreaming["Assistants Streaming"]
    ResumableSSE --> Client["Client"]
    AssistantsStreaming --> Client["Client"]
```
Sources: `api/server/controllers/agents/client.js:[1-214]()`, `packages/api/src/agents/run.ts:[1-3195]()`, `packages/api/src/agents/__tests__/run-summarization.test.ts:[1-210]()`

---

# Page: Agent Initialization & Run Orchestration

# Agent Initialization & Run Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app/clients/BaseClient.js](api/app/clients/BaseClient.js)
- [api/app/clients/specs/BaseClient.test.js](api/app/clients/specs/BaseClient.test.js)
- [api/server/controllers/agents/__tests__/openai.spec.js](api/server/controllers/agents/__tests__/openai.spec.js)
- [api/server/controllers/agents/__tests__/responses.unit.spec.js](api/server/controllers/agents/__tests__/responses.unit.spec.js)
- [api/server/controllers/agents/client.js](api/server/controllers/agents/client.js)
- [api/server/controllers/agents/client.test.js](api/server/controllers/agents/client.test.js)
- [api/server/controllers/agents/filterAuthorizedTools.spec.js](api/server/controllers/agents/filterAuthorizedTools.spec.js)
- [api/server/controllers/agents/openai.js](api/server/controllers/agents/openai.js)
- [api/server/controllers/agents/responses.js](api/server/controllers/agents/responses.js)
- [api/server/controllers/agents/v1.js](api/server/controllers/agents/v1.js)
- [api/server/controllers/agents/v1.spec.js](api/server/controllers/agents/v1.spec.js)
- [api/server/routes/agents/__tests__/revert.mcp.spec.js](api/server/routes/agents/__tests__/revert.mcp.spec.js)
- [api/server/services/Endpoints/agents/initialize.js](api/server/services/Endpoints/agents/initialize.js)
- [api/server/services/Endpoints/agents/initialize.spec.js](api/server/services/Endpoints/agents/initialize.spec.js)
- [api/server/services/Files/process.integration.spec.js](api/server/services/Files/process.integration.spec.js)
- [api/test/migrate-orphaned-agent-files.spec.js](api/test/migrate-orphaned-agent-files.spec.js)
- [client/src/data-provider/Agents/mutations.ts](client/src/data-provider/Agents/mutations.ts)
- [config/migrate-orphaned-agent-files.js](config/migrate-orphaned-agent-files.js)
- [e2e/specs/mock/scenarios/account-deletion.spec.ts](e2e/specs/mock/scenarios/account-deletion.spec.ts)
- [e2e/specs/mock/scenarios/responses-tool-output.spec.ts](e2e/specs/mock/scenarios/responses-tool-output.spec.ts)
- [packages/api/src/agents/__tests__/initialize.test.ts](packages/api/src/agents/__tests__/initialize.test.ts)
- [packages/api/src/agents/__tests__/run-summarization.test.ts](packages/api/src/agents/__tests__/run-summarization.test.ts)
- [packages/api/src/agents/__tests__/skills.test.ts](packages/api/src/agents/__tests__/skills.test.ts)
- [packages/api/src/agents/index.ts](packages/api/src/agents/index.ts)
- [packages/api/src/agents/initialize.ts](packages/api/src/agents/initialize.ts)
- [packages/api/src/agents/openai/README.md](packages/api/src/agents/openai/README.md)
- [packages/api/src/agents/openai/handlers.spec.ts](packages/api/src/agents/openai/handlers.spec.ts)
- [packages/api/src/agents/openai/handlers.ts](packages/api/src/agents/openai/handlers.ts)
- [packages/api/src/agents/openai/service.spec.ts](packages/api/src/agents/openai/service.spec.ts)
- [packages/api/src/agents/openai/service.ts](packages/api/src/agents/openai/service.ts)
- [packages/api/src/agents/openai/toolCalls.contract.spec.ts](packages/api/src/agents/openai/toolCalls.contract.spec.ts)
- [packages/api/src/agents/openai/toolCalls.graph.spec.ts](packages/api/src/agents/openai/toolCalls.graph.spec.ts)
- [packages/api/src/agents/openai/toolCalls.spec.ts](packages/api/src/agents/openai/toolCalls.spec.ts)
- [packages/api/src/agents/openai/types.ts](packages/api/src/agents/openai/types.ts)
- [packages/api/src/agents/orphans.spec.ts](packages/api/src/agents/orphans.spec.ts)
- [packages/api/src/agents/orphans.ts](packages/api/src/agents/orphans.ts)
- [packages/api/src/agents/responses/__tests__/service.test.ts](packages/api/src/agents/responses/__tests__/service.test.ts)
- [packages/api/src/agents/responses/handlers.ts](packages/api/src/agents/responses/handlers.ts)
- [packages/api/src/agents/responses/index.ts](packages/api/src/agents/responses/index.ts)
- [packages/api/src/agents/responses/service.ts](packages/api/src/agents/responses/service.ts)
- [packages/api/src/agents/responses/types.ts](packages/api/src/agents/responses/types.ts)
- [packages/api/src/agents/restore.spec.ts](packages/api/src/agents/restore.spec.ts)
- [packages/api/src/agents/restore.ts](packages/api/src/agents/restore.ts)
- [packages/api/src/agents/run.ts](packages/api/src/agents/run.ts)
- [packages/api/src/agents/skills.ts](packages/api/src/agents/skills.ts)
- [packages/api/src/agents/tools.spec.ts](packages/api/src/agents/tools.spec.ts)
- [packages/api/src/agents/tools.ts](packages/api/src/agents/tools.ts)
- [packages/api/src/files/finalize.database.spec.ts](packages/api/src/files/finalize.database.spec.ts)
- [packages/data-schemas/src/methods/agent.spec.ts](packages/data-schemas/src/methods/agent.spec.ts)
- [packages/data-schemas/src/methods/agent.ts](packages/data-schemas/src/methods/agent.ts)

</details>



This page details the process of initializing agent clients and orchestrating agent runs within LibreChat. It covers the core functions involved in setting up an agent, discovering subagents, handling responses, and integrating with OpenAI-compatible endpoints. The primary focus is on the backend logic that drives agent interactions.

## Agent Initialization

The initialization process is central to setting up an `AgentClient` for a given request. This process orchestrates the loading of agent configurations, tools, and other necessary components before an agent run can commence.

The initialization process involves several key steps:
1.  **Configuration Retrieval**: It fetches custom endpoint configurations and provider-specific settings. [api/server/services/Endpoints/agents/initialize.js:14-17]()
2.  **Agent Validation**: The agent's model is validated to ensure compatibility and proper setup. [api/server/services/Endpoints/agents/initialize.js:14]()
3.  **Skill and Tool Loading**: Skills and tools are loaded, including manual skills and those primed for specific profiles. This involves resolving skill dependencies and building the agent's tool context. [api/server/services/Endpoints/agents/initialize.js:9-15,84-95]()
4.  **Code Environment Setup**: If code execution is involved, the code environment is provisioned, and sessions are checked for liveness. [api/server/services/Endpoints/agents/initialize.js:100-105]()
5.  **Subagent Discovery**: Connected subagents are discovered, and their configurations are resolved. [api/server/services/Endpoints/agents/initialize.js:19,26-38]()
6.  **Context Building**: Various contexts are built, including agent-scoped context, inline memory context, and attachments. [api/server/services/Endpoints/agents/initialize.js:20,25]()
7.  **Client Instantiation**: Finally, an `AgentClient` instance is created with all the resolved configurations and handlers. [api/server/services/Endpoints/agents/initialize.js:109]()

### `createToolLoader` Function

The `createToolLoader` function is responsible for dynamically loading tools required by an agent. It takes request and response objects, an abort signal, and optional parameters like `streamId` and `definitionsOnly`.

```javascript
function createToolLoader(
  req,
  res,
  signal,
  streamId = null,
  definitionsOnly = false,
  jobCreatedAt,
  upstreamTokenProvider,
  upstreamTokenProviderResolver,
) {
  return async function loadTools({
    tools,
    model,
    agentId,
    provider,
    tool_options,
    tool_resources,
    requestBody,
    codeExecutionContext,
    attachedEnvironmentOptOut,
    accessibleMcpServerNames,
  }) {
    const agent = { id: agentId, tools, provider, model, tool_options };
    try {
      return await loadAgentTools({
        req,
        res,
        agent,
        signal,
        streamId,
        jobCreatedAt,
        requestBody,
        tool_resources,
        codeExecutionContext,
        attachedEnvironmentOptOut,
        definitionsOnly,
        accessibleMcpServerNames,
        upstreamTokenProvider,
        upstreamTokenProviderResolver,
      });
    } catch (error) {
      if (isFatalAgentInitializationError(error, { signal }) || isContentFilterError(error)) {
        throw error;
      }
      logger.error('Error loading tools for agent ' + agentId, error);
    }
  };
}
```
[api/server/services/Endpoints/agents/initialize.js:141-202]()

This function returns an asynchronous `loadTools` function that, when called, uses `loadAgentTools` to retrieve the actual tool instances or their definitions. The `definitionsOnly` parameter is crucial for event-driven modes where only serializable tool definitions are needed. [api/server/services/Endpoints/agents/initialize.js:141-202]()

### Agent Initialization Flow

```mermaid
graph TD
    Request["Request"] --> initializeClientWithProvider["initializeClientWithProvider"]
    initializeClientWithProvider --> getCustomEndpointConfig["getCustomEndpointConfig"]
    initializeClientWithProvider --> getProviderConfig["getProviderConfig"]
    initializeClientWithProvider --> validateAgentModel["validateAgentModel"]
    initializeClientWithProvider --> loadSkillStates["loadSkillStates"]
    initializeClientWithProvider --> extractManualSkills["extractManualSkills"]
    initializeClientWithProvider --> getSkillToolDeps["getSkillToolDeps"]
    initializeClientWithProvider --> buildAgentToolContext["buildAgentToolContext"]
    initializeClientWithProvider --> provisionToCodeEnv["provisionToCodeEnv"]
    initializeClientWithProvider --> checkSessionsAlive["checkSessionsAlive"]
    initializeClientWithProvider --> discoverConnectedAgents["discoverConnectedAgents"]
    initializeClientWithProvider --> resolveAgentTokenConfig["resolveAgentTokenConfig"]
    initializeClientWithProvider --> buildAgentScopedContext["buildAgentScopedContext"]
    initializeClientWithProvider --> resolveMemoryAvailability["resolveMemoryAvailability"]
    initializeClientWithProvider --> buildAgentContextAttachmentsByAgentId["buildAgentContextAttachmentsByAgentId"]
    initializeClientWithProvider --> AgentClient["AgentClient"]
    AgentClient --> ReadyForRun["ReadyForRun"]

    subgraph ToolLoading
        loadSkillStates --> createToolLoader["createToolLoader"]
        createToolLoader --> loadAgentTools["loadAgentTools"]
        loadAgentTools --> ReturnTools["ReturnTools"]
    end

    subgraph CodeEnvironment
        provisionToCodeEnv --> loadCodeApiKey["loadCodeApiKey"]
        provisionToCodeEnv --> provisionToCodeEnvImpl["provisionToCodeEnv"]
        provisionToCodeEnv --> provisionToVectorDB["provisionToVectorDB"]
    end
```
**Diagram: Agent Initialization Flow**
Sources: [api/server/services/Endpoints/agents/initialize.js:1-127]()

---

## Agent Run Orchestration

Once an agent client is initialized, the `createRun` function in `packages/api/src/agents/run.ts` is responsible for orchestrating the execution of an agent's task. This function sets up the environment for the agent to process messages, interact with tools, and manage subagents.

Key aspects of `createRun` include:
1.  **Run Configuration**: It takes various parameters to configure the agent's run, such as agents involved, summarization settings, message history, and user information. [packages/api/src/agents/run.ts:184-205]()
2.  **Callback Management**: It integrates with Langchain's callback manager to handle events during the run, such as tool calls, agent steps, and final results. [packages/api/src/agents/run.ts:3-5]()
3.  **Subagent Handling**: It manages the creation and execution of subagents, including resolving subagent graphs and handling their task configurations. [packages/api/src/agents/run.ts:9-16,26-37]()
4.  **Tool Integration**: It ensures that the correct tools are available and properly configured for the agent's use, including handling tool approval policies and run file tools. [packages/api/src/agents/run.ts:97-124]()
5.  **Context and State Management**: It builds and manages the agent's context, including memory, attachments, and code execution context. [packages/api/src/agents/run.ts:64-72]()
6.  **Error Handling**: It includes mechanisms to handle errors during the run, such as content filter errors and fatal initialization errors. [api/server/services/Endpoints/agents/initialize.js:196-202]()

### `createRun` Function

The `createRun` function is a core component for executing agent tasks. It is called with a comprehensive set of options to define the agent's behavior and environment. [packages/api/src/agents/__tests__/run-summarization.test.ts:184-205]()

### Agent Run Orchestration Flow

```mermaid
graph TD
    UserRequest["UserRequest"] --> APIEndpoint["APIEndpoint"]
    APIEndpoint --> ValidateRequest["ValidateRequest"]
    ValidateRequest --> initializeClientWithProvider["initializeClientWithProvider"]
    initializeClientWithProvider --> AgentClient["AgentClient"]
    AgentClient --> createRun["createRun"]
    createRun --> loadAgentTools["loadAgentTools"]
    createRun --> resolveSubagentGraphs["resolveSubagentGraphs"]
    createRun --> buildAgentScopedContext["buildAgentScopedContext"]
    createRun --> buildToolApprovalHooks["buildToolApprovalHooks"]
    createRun --> RunCreate["Run.create"]
    RunCreate --> ProcessMessages["ProcessMessages"]
    ProcessMessages --> GenerateResponse["GenerateResponse"]
    GenerateResponse --> recordCollectedUsage["recordCollectedUsage"]
    recordCollectedUsage --> SendResponse["SendResponse"]
```
**Diagram: Agent Run Orchestration**
Sources: [api/server/services/Endpoints/agents/initialize.js:1-2199](), [packages/api/src/agents/run.ts:1-3157]()

---

## Agent Discovery and Subagents

LibreChat supports the concept of subagents, where an agent can delegate tasks to other agents. This enables complex workflows and modular agent design.

### Subagent Discovery

The `discoverConnectedAgents` function is used to identify and retrieve configurations for subagents. This function is crucial for building the multi-agent graph. [api/server/services/Endpoints/agents/initialize.js:19]()

The `resolveSubagentGraphs` function further processes these discovered agents to construct the graph structure, ensuring that `MAX_SUBAGENT_GRAPH_NODES` and `MAX_SUBAGENT_RUN_CONFIGS` limits are respected. [packages/api/src/agents/discovery.ts:1-100]()

### Subagent Task Configuration

Subagent tasks are configured using `SubagentTaskConfig`. This configuration includes details about the subagent's inputs, outputs, and how it integrates into the overall agent workflow. [packages/api/src/agents/subagentThreads.ts:1-50]()

The `buildSubagentThreadTaskConfig` function is used to create the task configuration for subagent threads. [api/server/services/Endpoints/agents/initialize.js:38]()

Sources:
- [api/server/services/Endpoints/agents/initialize.js:19,38]()
- [packages/api/src/agents/discovery.ts:1-100]()

---

## Responses and OpenAI-Compatible Endpoints

LibreChat provides mechanisms for handling responses from agents and offers OpenAI-compatible endpoints for seamless integration.

### Responses API

The Responses API is designed to manage the lifecycle of agent responses, especially in streaming and event-driven scenarios. Key functions include:
-   `generateResponseId`: Creates a unique ID for each response. [api/server/controllers/agents/responses.js:65]()
-   `createResponseContext`: Establishes a context for the response. [api/server/controllers/agents/responses.js:68]()
-   `createResponseTracker`: Tracks the progress and state of a response. [api/server/controllers/agents/responses.js:69]()
-   `setupStreamingResponse`: Configures the response for streaming. [api/server/controllers/agents/responses.js:70]()
-   `emitResponseCreated`, `emitResponseInProgress`: Emit events related to response creation and progress. [api/server/controllers/agents/responses.js:67,71]()
-   `buildAggregatedResponse`: Combines partial responses into a complete one. [api/server/controllers/agents/responses.js:74]()
-   `sendResponsesErrorResponse`: Handles and sends error responses. [api/server/controllers/agents/responses.js:77]()

### OpenAI-Compatible Endpoints

LibreChat's API includes controllers that expose OpenAI-compatible endpoints, allowing external applications to interact with LibreChat agents using the OpenAI API specification.

The `api/server/controllers/agents/openai.js` file contains the logic for these endpoints:
-   **Message Conversion**: Functions like `convertContentPart` and `convertMessages` transform incoming OpenAI-formatted messages into LibreChat's internal message format and vice-versa. [api/server/controllers/agents/openai.js:174-208]()
-   **Tool Loading**: A specialized `createToolLoader` is used for OpenAI-compatible endpoints, ensuring that tool definitions are loaded correctly. [api/server/controllers/agents/openai.js:131-167]()
-   **Streaming**: The `writeSSE`, `createChunk`, and `sendFinalChunk` functions are used to handle Server-Sent Events (SSE) for streaming responses, mimicking OpenAI's streaming behavior. [api/server/controllers/agents/openai.js:15,17,29]()
-   **Usage Reporting**: `buildCompletionUsage` and `recordCollectedUsage` track token usage for OpenAI-compatible requests. [api/server/controllers/agents/openai.js:30,38]()

### Response Handling Flow

```mermaid
graph TD
    IncomingRequest["IncomingRequest"] --> OpenAIController["api/server/controllers/agents/openai.js"]
    OpenAIController --> convertMessages["convertMessages"]
    convertMessages --> initializeClientWithProvider["initializeClientWithProvider"]
    initializeClientWithProvider --> AgentClient["AgentClient"]
    AgentClient --> createRun["createRun"]
    createRun --> executeAgentRun["executeAgentRun"]
    executeAgentRun --> generateResponseId["generateResponseId"]
    generateResponseId --> writeSSE["writeSSE"]
    writeSSE --> buildCompletionUsage["buildCompletionUsage"]
    buildCompletionUsage --> ResponseToClient["ResponseToClient"]

    subgraph ErrorHandling
        executeAgentRun -.-> handleExecutionError["handleExecutionError"]
        handleExecutionError -.-> sendResponsesErrorResponse["sendResponsesErrorResponse"]
    end
```
**Diagram: OpenAI-Compatible Response Handling**
Sources: [api/server/controllers/agents/openai.js:1-1414](), [api/server/controllers/agents/responses.js:1-1907]()

---

## Agent CRUD & Management

Agent CRUD and management operations are handled via controllers such as `api/server/controllers/agents/v1.js` and supported by Mongoose schemas and methods defined in `packages/data-schemas/src/methods/agent.ts`.

Key capabilities include:
-   **Agent Creation & Validation**: Validating user permissions, processing avatars, and ensuring mass assignment protection via `agentCreateSchema` and `agentUpdateSchema`. [api/server/controllers/agents/v1.js:11-12]()
-   **Access Control**: Integrating with `PermissionService` (`findAccessibleResources`, `grantPermission`) to manage resource ownership and ACL entries (`AclEntry`). [api/server/controllers/agents/v1.spec.js:65-84]()
-   **Marketplace & Discovery**: Filtering and querying agents using marketplace lists, search terms, and sorting configurations (`AGENT_SORT_CONFIG`). [packages/data-schemas/src/methods/agent.ts:154-180]()

Sources:
- [api/server/controllers/agents/v1.js:1-2278]()
- [packages/data-schemas/src/methods/agent.ts:1-2793]()

---

# Page: AgentClient & Message Building

# AgentClient & Message Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app/clients/BaseClient.js](api/app/clients/BaseClient.js)
- [api/app/clients/specs/BaseClient.test.js](api/app/clients/specs/BaseClient.test.js)
- [api/app/clients/tools/structured/FluxAPI.js](api/app/clients/tools/structured/FluxAPI.js)
- [api/app/clients/tools/structured/specs/imageTools-agent.spec.js](api/app/clients/tools/structured/specs/imageTools-agent.spec.js)
- [api/server/controllers/agents/__tests__/callbacks.spec.js](api/server/controllers/agents/__tests__/callbacks.spec.js)
- [api/server/controllers/agents/__tests__/usageEvents.integration.spec.js](api/server/controllers/agents/__tests__/usageEvents.integration.spec.js)
- [api/server/controllers/agents/callbacks.js](api/server/controllers/agents/callbacks.js)
- [api/server/controllers/agents/client.js](api/server/controllers/agents/client.js)
- [api/server/controllers/agents/client.test.js](api/server/controllers/agents/client.test.js)
- [api/server/controllers/assistants/chat.contentFilter.spec.js](api/server/controllers/assistants/chat.contentFilter.spec.js)
- [api/server/controllers/assistants/chatV1.js](api/server/controllers/assistants/chatV1.js)
- [api/server/controllers/assistants/chatV2.js](api/server/controllers/assistants/chatV2.js)
- [api/server/middleware/abortMiddleware.js](api/server/middleware/abortMiddleware.js)
- [api/server/middleware/abortMiddleware.spec.js](api/server/middleware/abortMiddleware.spec.js)
- [api/server/middleware/assistants/run.js](api/server/middleware/assistants/run.js)
- [api/server/routes/assistants/chatV1.js](api/server/routes/assistants/chatV1.js)
- [api/server/routes/assistants/chatV2.js](api/server/routes/assistants/chatV2.js)
- [api/server/routes/assistants/contentFilter.spec.js](api/server/routes/assistants/contentFilter.spec.js)
- [api/server/services/Endpoints/agents/initialize.js](api/server/services/Endpoints/agents/initialize.js)
- [api/server/services/Endpoints/agents/initialize.spec.js](api/server/services/Endpoints/agents/initialize.spec.js)
- [api/server/services/Runs/StreamRunManager.js](api/server/services/Runs/StreamRunManager.js)
- [api/server/services/Runs/StreamRunManager.spec.js](api/server/services/Runs/StreamRunManager.spec.js)
- [api/server/services/Threads/manage.js](api/server/services/Threads/manage.js)
- [api/utils/tokens.spec.js](api/utils/tokens.spec.js)
- [e2e/config/librechat.e2e.yaml](e2e/config/librechat.e2e.yaml)
- [e2e/playwright.config.mock.ts](e2e/playwright.config.mock.ts)
- [e2e/setup/fake-flux-server.js](e2e/setup/fake-flux-server.js)
- [e2e/setup/fake-model.js](e2e/setup/fake-model.js)
- [e2e/specs/mock/scenarios/flux-polling.spec.ts](e2e/specs/mock/scenarios/flux-polling.spec.ts)
- [packages/api/src/agents/__tests__/initialize.test.ts](packages/api/src/agents/__tests__/initialize.test.ts)
- [packages/api/src/agents/__tests__/run-summarization.test.ts](packages/api/src/agents/__tests__/run-summarization.test.ts)
- [packages/api/src/agents/__tests__/skills.test.ts](packages/api/src/agents/__tests__/skills.test.ts)
- [packages/api/src/agents/initialize.ts](packages/api/src/agents/initialize.ts)
- [packages/api/src/agents/run.ts](packages/api/src/agents/run.ts)
- [packages/api/src/agents/skills.ts](packages/api/src/agents/skills.ts)
- [packages/api/src/agents/tools.spec.ts](packages/api/src/agents/tools.spec.ts)
- [packages/api/src/agents/tools.ts](packages/api/src/agents/tools.ts)
- [packages/api/src/agents/usage.spec.ts](packages/api/src/agents/usage.spec.ts)
- [packages/api/src/agents/usage.ts](packages/api/src/agents/usage.ts)
- [packages/api/src/assistants/index.ts](packages/api/src/assistants/index.ts)
- [packages/api/src/endpoints/anthropic/helpers.ts](packages/api/src/endpoints/anthropic/helpers.ts)
- [packages/api/src/endpoints/anthropic/llm.spec.ts](packages/api/src/endpoints/anthropic/llm.spec.ts)
- [packages/api/src/endpoints/anthropic/llm.ts](packages/api/src/endpoints/anthropic/llm.ts)
- [packages/api/src/endpoints/openai/config.anthropic.spec.ts](packages/api/src/endpoints/openai/config.anthropic.spec.ts)
- [packages/api/src/files/resize.spec.ts](packages/api/src/files/resize.spec.ts)
- [packages/api/src/files/resize.ts](packages/api/src/files/resize.ts)
- [packages/api/src/tools/toolkits/flux.spec.ts](packages/api/src/tools/toolkits/flux.spec.ts)
- [packages/api/src/tools/toolkits/flux.ts](packages/api/src/tools/toolkits/flux.ts)
- [packages/api/src/tools/toolkits/index.ts](packages/api/src/tools/toolkits/index.ts)
- [packages/api/src/types/anthropic.ts](packages/api/src/types/anthropic.ts)
- [packages/api/src/utils/tokens.spec.ts](packages/api/src/utils/tokens.spec.ts)
- [packages/api/src/utils/tokens.ts](packages/api/src/utils/tokens.ts)
- [packages/data-provider/specs/bedrock.spec.ts](packages/data-provider/specs/bedrock.spec.ts)
- [packages/data-provider/src/bedrock.ts](packages/data-provider/src/bedrock.ts)
- [packages/data-provider/src/parameterSettings.ts](packages/data-provider/src/parameterSettings.ts)
- [packages/data-provider/src/types/assistants.ts](packages/data-provider/src/types/assistants.ts)
- [packages/data-provider/src/types/runs.ts](packages/data-provider/src/types/runs.ts)
- [packages/data-schemas/src/methods/tx.spec.ts](packages/data-schemas/src/methods/tx.spec.ts)
- [packages/data-schemas/src/methods/tx.ts](packages/data-schemas/src/methods/tx.ts)

</details>



## Purpose and Scope

This page details the `BaseClient` and `AgentClient` architecture within LibreChat, covering foundational conversation handling, history loading, token limit enforcement, file attachments, abort middleware mechanics, and usage recording/pricing structures.

---

## BaseClient and AgentClient Overview

The `BaseClient` class provides the foundational structure for interacting with language models, managing API credentials, message formatting, and conversation persistence [api/app/clients/BaseClient.js:211-243](). Specialized clients (such as `AgentClient`) extend `BaseClient` to support multi-agent orchestrations, tool dispatching, structured content serialization, and detailed usage tracking.

### BaseClient Responsibilities

- **Credential & State Management**: Holds runtime configurations including `apiKey`, `sender`, `currentDateString`, and tracking sets like `savedMessageIds` [api/app/clients/BaseClient.js:212-243]().
- **Conversation Persistence Gates**: Exposes flags like `skipSaveConvo` and `skipSaveUserMessage` to bypass persistence when executing transient operations [api/app/clients/BaseClient.js:221-224]().
- **Token Configuration Keys**: Defines standard token keys (`inputTokensKey` as `prompt_tokens` and `outputTokensKey` as `completion_tokens`) [api/app/clients/BaseClient.js:234-240]().
- **Formatting Helpers**: Implements text and message preparation utilities such as `addInstructions` and `concatenateMessages` [api/app/clients/specs/BaseClient.test.js:147-190]().

Sources:
- [api/app/clients/BaseClient.js:211-243]()
- [api/app/clients/specs/BaseClient.test.js:147-190]()

---

## Message Building and History Loading

To maintain conversational context, LibreChat loads historical messages from storage, filters them against model context constraints, and formats them for upstream providers.

### Token Limits and Model Configuration

Token capacity is governed by lookup tables and helper utilities defined in `packages/api/src/utils/tokens.ts` and tested via `api/utils/tokens.spec.js`. Functions like `getModelMaxTokens` query provider-specific maps (`openAIModels`, `mistralModels`, `anthropicModels`, `googleModels`) using longest-substring matching via `findMatchingPattern` [packages/api/src/utils/tokens.ts:7-22]().

When history exceeds model limits, `BaseClient` invokes summarization routines (`summarizeMessages`) to condense older turns into system summary blocks while preserving active working context [api/app/clients/specs/BaseClient.test.js:192-205]().

#### Model Token Configuration Maps

The `packages/api/src/utils/tokens.ts` file defines `maxTokensMap` which aggregates token limits for various models across different endpoints. The `findMatchingPattern` utility is crucial for resolving the correct token limit, prioritizing exact matches and then the longest partial match [packages/api/src/utils/tokens.ts:7-22]().

**OpenAI Models**:
The `openAIModels` object contains token limits for a wide range of OpenAI models, including `gpt-3.5-turbo`, `gpt-4`, `gpt-4-turbo`, and newer `gpt-4.1`, `gpt-5` series models. These values often include a small buffer subtracted from the absolute maximum to ensure safe operation [packages/api/src/utils/tokens.ts:24-75]().

**Mistral Models**:
The `mistralModels` object lists token limits for Mistral AI models like `mistral-7b`, `mixtral-8x7b`, `mistral-large`, and `codestral` [packages/api/src/utils/tokens.ts:77-98]().

**Cohere Models**:
`cohereModels` provides token limits for Cohere models such as `command-light`, `command`, `command-r`, and `command-a` [packages/api/src/utils/tokens.ts:100-110]().

**Google Models**:
The `googleModels` object specifies token limits for Google's Gemini and Gemma models, including `gemini-pro-vision`, `gemini-1.5`, and `gemini-2.0` [packages/api/src/utils/tokens.ts:112-152]().

**Anthropic Models**:
`anthropicModels` defines token limits for Anthropic's Claude series, including `claude-instant`, `claude-2`, `claude-3`, and `claude-3.5-sonnet` [packages/api/src/utils/tokens.ts:154-197]().

#### Diagram: Natural Language Space to Code Entity Space — History Loading & Token Limiting

```mermaid
graph TD
    UserPromptInput["UserPromptInput"] -->|"BaseClient.getMessagesWithinTokenLimit()"| GetMsg["db.getMessages()"]
    GetMsg -->|"Historical Messages Array"| TokenCount["countTokens()"]
    TokenCount --> Check{"Exceeds maxContextTokens?"}
    Check -->|Yes| Summarizer["BaseClient.summarizeMessages()"]
    Check -->|No| Formatter["Format Messages for LLM"]
    Formatter -->|"Payload Stream"| LLMClient["ChatModel / Provider Execution"]
```

Sources:
- [api/app/clients/BaseClient.js:5-5]()
- [api/app/clients/specs/BaseClient.test.js:192-205]()
- [packages/api/src/utils/tokens.ts:7-22]()
- [packages/api/src/utils/tokens.ts:24-75]()
- [packages/api/src/utils/tokens.ts:77-98]()
- [packages/api/src/utils/tokens.ts:100-110]()
- [packages/api/src/utils/tokens.ts:112-152]()
- [packages/api/src/utils/tokens.ts:154-197]()

---

## Attachments & File Rehydration

File attachments associated with messages and tools undergo sanitization, ownership verification, and payload rehydration before transmission to providers.

### Attachment Processing Mechanics

- **File Filtering & Ownership**: `buildOwnerFileFilter` and `getOwnerHistoricalFiles` ensure that file references (`file_id`) queried from database models belong to the requesting user and tenant context [api/app/clients/BaseClient.js:117-138]().
- **Tool Attachment Sanitization**: `TOOL_ATTACHMENT_KEYS` identify special attachments produced by tools like `file_search`, `web_search`, `ui_resources`, and `memory` [api/app/clients/BaseClient.js:140-145](). Display-only attributes are filtered via `sanitizeDisplayOnlyAttachment` [api/app/clients/BaseClient.js:167-183]().
- **Rehydration**: `rehydrateMessageFileRefs` merges raw stored file references with live records retrieved from storage providers using `filesById` maps [api/app/clients/BaseClient.js:185-209]().

### Diagram: Attachment Processing and Rehydration Flow

```mermaid
graph TD
    StoredMessageFileRefs["StoredMessageFileRefs"] -->|"rehydrateMessageFileRefs()"| Lookup["FilesById Map Lookup"]
    Lookup -->|Found| Transmit["sanitizeFileForTransmit()"]
    Lookup -->|Not Found| DisplayCheck{"preserveDisplayOnly?"}
    DisplayCheck -->|Yes| Sanitize["sanitizeDisplayOnlyAttachment()"]
    DisplayCheck -->|No| Drop["Discard Ref"]
    Transmit --> AttachList["Assembled Attachments Array"]
    Sanitize --> AttachList
```

Sources:
- [api/app/clients/BaseClient.js:117-209]()

---

## Abort Middleware

When users cancel ongoing generation tasks, the abort middleware intercepts the request and terminates the underlying stream worker.

### Execution Flow

The `abortMessage` function in `api/server/middleware/abortMiddleware.js` handles active stream termination:
1. Determines the conversation and user identifiers (`conversationId`, `userId`) [api/server/middleware/abortMiddleware.js:31-32]().
2. Invokes `GenerationJobManager.abortJob(conversationId)` to halt active async generator workers [api/server/middleware/abortMiddleware.js:35-35]().
3. Computes completion tokens for any partial text received using `countTokens` [api/server/middleware/abortMiddleware.js:46-46]().
4. Constructs an incomplete `responseMessage` with `finish_reason: 'incomplete'` and persists it via `db.saveMessage` [api/server/middleware/abortMiddleware.js:48-91]().
5. Notifies thread activity trackers via `announceReply` and transmits a final SSE event to the client [api/server/middleware/abortMiddleware.js:103-143]().

### Diagram: Natural Language Space to Code Entity Space — Abort Flow

```mermaid
sequenceDiagram
    participant User as "User UI"
    participant Route as "abortMessage() [api/server/middleware/abortMiddleware.js]"
    participant JobMgr as "GenerationJobManager [api/server/middleware/abortMiddleware.js]"
    participant Storage as "db.saveMessage() [api/models]"
    
    User->>Route: POST /api/abort (abortKey)
    Route->>JobMgr: abortJob(conversationId)
    JobMgr-->>Route: Return { success, jobData, content, text }
    Route->>Route: countTokens(text)
    Route->>Storage: db.saveMessage(responseMessage with finish_reason: incomplete)
    Route->>Storage: announceReply(...)
    Route-->>User: sendEvent(finalEvent JSON/SSE)
```

Sources:
- [api/server/middleware/abortMiddleware.js:24-144]()

---

## Usage Recording & Pricing Configuration

LibreChat tracks token usage and calculates costs for billing and quota management across primary models and subagent executions.

### Token Pricing Maps & Multipliers

Pricing configurations are maintained in `packages/data-schemas/src/methods/tx.ts`, mapping model name patterns to prompt and completion rates per million tokens (`tokenValues`, `bedrockValues`) [packages/data-schemas/src/methods/tx.ts:32-142](). These tables are evaluated using `findMatchingPattern` to match exact model strings or wildcards during transaction calculations.

The `ModelEndHandler` in `api/server/controllers/agents/callbacks.js` is responsible for collecting and processing usage data after a model call. It captures `input_tokens` and `output_tokens` and can tag usage with `usage_type` (e.g., 'sequential' for hidden intermediate calls) [api/server/controllers/agents/callbacks.js:94-190](). This ensures that even non-primary agent calls are accounted for in cost calculations.

The `cacheUsageFields` function in `e2e/setup/fake-model.js` demonstrates how cache-related usage (creation and read tokens) can be simulated and reported, influencing the total token count and providing detailed breakdowns in `response_metadata` [e2e/setup/fake-model.js:72-98]().

Sources:
- [packages/data-schemas/src/methods/tx.ts:1-142]()
- [api/server/controllers/agents/callbacks.js:94-190]()
- [e2e/setup/fake-model.js:72-98]()

---

# Page: Tools, Skills & Code Execution

# Tools, Skills & Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app/clients/tools/index.js](api/app/clients/tools/index.js)
- [api/app/clients/tools/manifest.json](api/app/clients/tools/manifest.json)
- [api/app/clients/tools/structured/GeminiImageGen.js](api/app/clients/tools/structured/GeminiImageGen.js)
- [api/app/clients/tools/structured/GoogleSearch.js](api/app/clients/tools/structured/GoogleSearch.js)
- [api/app/clients/tools/structured/OpenAIImageTools.js](api/app/clients/tools/structured/OpenAIImageTools.js)
- [api/app/clients/tools/structured/TavilySearchResults.js](api/app/clients/tools/structured/TavilySearchResults.js)
- [api/app/clients/tools/structured/TraversaalSearch.js](api/app/clients/tools/structured/TraversaalSearch.js)
- [api/app/clients/tools/structured/specs/GeminiImageGen.spec.js](api/app/clients/tools/structured/specs/GeminiImageGen.spec.js)
- [api/app/clients/tools/structured/specs/TavilySearchResults.spec.js](api/app/clients/tools/structured/specs/TavilySearchResults.spec.js)
- [api/app/clients/tools/structured/specs/searchErrors.spec.js](api/app/clients/tools/structured/specs/searchErrors.spec.js)
- [api/app/clients/tools/util/handleTools.js](api/app/clients/tools/util/handleTools.js)
- [api/app/clients/tools/util/handleTools.test.js](api/app/clients/tools/util/handleTools.test.js)
- [api/server/routes/code-environments.js](api/server/routes/code-environments.js)
- [api/server/routes/code-environments.test.js](api/server/routes/code-environments.test.js)
- [api/server/services/Files/Code/process.js](api/server/services/Files/Code/process.js)
- [api/server/services/Files/Code/process.spec.js](api/server/services/Files/Code/process.spec.js)
- [api/server/services/ToolService.js](api/server/services/ToolService.js)
- [api/server/services/__tests__/ToolService.spec.js](api/server/services/__tests__/ToolService.spec.js)
- [api/test/app/clients/tools/structured/OpenAIImageTools.test.js](api/test/app/clients/tools/structured/OpenAIImageTools.test.js)
- [client/src/data-provider/CodeEnvironments.ts](client/src/data-provider/CodeEnvironments.ts)
- [client/src/hooks/Agents/__tests__/workspaceLifecycle.spec.tsx](client/src/hooks/Agents/__tests__/workspaceLifecycle.spec.tsx)
- [client/src/hooks/Files/useSetFilesToDelete.ts](client/src/hooks/Files/useSetFilesToDelete.ts)
- [e2e/fixtures/deployment-skills/e2e-removed-file-skill/SKILL.md](e2e/fixtures/deployment-skills/e2e-removed-file-skill/SKILL.md)
- [e2e/fixtures/deployment-skills/e2e-removed-file-skill/a-first.txt](e2e/fixtures/deployment-skills/e2e-removed-file-skill/a-first.txt)
- [e2e/fixtures/deployment-skills/e2e-removed-file-skill/b-removed.txt](e2e/fixtures/deployment-skills/e2e-removed-file-skill/b-removed.txt)
- [e2e/fixtures/deployment-skills/e2e-removed-file-skill/z-last.txt](e2e/fixtures/deployment-skills/e2e-removed-file-skill/z-last.txt)
- [e2e/specs/mock/scenarios/deployment-skill-removed-file.spec.ts](e2e/specs/mock/scenarios/deployment-skill-removed-file.spec.ts)
- [e2e/specs/mock/scenarios/tool-error-text.spec.ts](e2e/specs/mock/scenarios/tool-error-text.spec.ts)
- [packages/api/src/agents/execution.spec.ts](packages/api/src/agents/execution.spec.ts)
- [packages/api/src/agents/execution.ts](packages/api/src/agents/execution.ts)
- [packages/api/src/agents/handlers.spec.ts](packages/api/src/agents/handlers.spec.ts)
- [packages/api/src/agents/handlers.ts](packages/api/src/agents/handlers.ts)
- [packages/api/src/agents/skillFiles.spec.ts](packages/api/src/agents/skillFiles.spec.ts)
- [packages/api/src/agents/skillFiles.ts](packages/api/src/agents/skillFiles.ts)
- [packages/api/src/code/bridge.spec.ts](packages/api/src/code/bridge.spec.ts)
- [packages/api/src/code/bridge.ts](packages/api/src/code/bridge.ts)
- [packages/api/src/code/capabilities.spec.ts](packages/api/src/code/capabilities.spec.ts)
- [packages/api/src/code/capabilities.ts](packages/api/src/code/capabilities.ts)
- [packages/api/src/code/command.spec.ts](packages/api/src/code/command.spec.ts)
- [packages/api/src/code/command.ts](packages/api/src/code/command.ts)
- [packages/api/src/code/config.spec.ts](packages/api/src/code/config.spec.ts)
- [packages/api/src/code/config.ts](packages/api/src/code/config.ts)
- [packages/api/src/code/http.spec.ts](packages/api/src/code/http.spec.ts)
- [packages/api/src/code/http.ts](packages/api/src/code/http.ts)
- [packages/api/src/code/workspace.spec.ts](packages/api/src/code/workspace.spec.ts)
- [packages/api/src/code/workspace.ts](packages/api/src/code/workspace.ts)
- [packages/api/src/mcp/__tests__/zod.spec.ts](packages/api/src/mcp/__tests__/zod.spec.ts)
- [packages/api/src/mcp/zod.ts](packages/api/src/mcp/zod.ts)
- [packages/api/src/skills/__tests__/deployment.test.ts](packages/api/src/skills/__tests__/deployment.test.ts)
- [packages/api/src/skills/deployment.ts](packages/api/src/skills/deployment.ts)
- [packages/api/src/tools/classification.spec.ts](packages/api/src/tools/classification.spec.ts)
- [packages/api/src/tools/classification.ts](packages/api/src/tools/classification.ts)
- [packages/api/src/tools/definitions.spec.ts](packages/api/src/tools/definitions.spec.ts)
- [packages/api/src/tools/definitions.ts](packages/api/src/tools/definitions.ts)
- [packages/api/src/tools/format.spec.ts](packages/api/src/tools/format.spec.ts)
- [packages/api/src/tools/format.ts](packages/api/src/tools/format.ts)
- [packages/api/src/tools/registry/definitions.ts](packages/api/src/tools/registry/definitions.ts)

</details>



This page provides a high-level overview of how LibreChat handles tools, skills, and code execution. It covers `ToolService`, tool handlers, the skills catalog, skill files, and the code workspace/sandbox. Structured tools like DALLE3 and web search are also introduced. For detailed information on specific aspects, refer to the linked child pages.

## ToolService and Tool Handlers

The `ToolService` (`api/server/services/ToolService.js:1-197`[]) manages and executes tools within LibreChat. It orchestrates loading, permission checks, and execution routing for built-in capabilities, MCP servers, and custom actions. 

Tool execution logic is centralized in `createToolExecuteHandler` within `packages/api/src/agents/handlers.ts:1-185`[]. These handlers process incoming tool call requests, invoke the corresponding tool constructors or SDK wrappers, manage timeouts or background handoffs, and return execution results.

```mermaid
graph TD
    subgraph "Natural Language & Agent Layer"
      A["Agent Orchestration"]
    end
    subgraph "Code Entity Space"
      B["ToolService" api/server/services/ToolService.js]
      C["createToolExecuteHandler" packages/api/src/agents/handlers.ts]
      D["executeWorkspaceTool" packages/api/src/code/workspace.ts]
    end
    A -->|"dispatches"| B
    B -->|"resolves context"| C
    C -->|"invokes operation"| D
```
**Diagram: Tool Execution Architecture**

Sources:
- `api/server/services/ToolService.js:1-197`[]
- `packages/api/src/agents/handlers.ts:1-185`[]
- `packages/api/src/code/workspace.ts:1-50`[]

## Skills Catalog and Skill Files

LibreChat supports a dynamic skills catalog that allows agents to ingest custom prompt instructions and auxiliary code files. The `primeSkillFiles` function (`packages/api/src/agents/skillFiles.ts:55-130`[]) coordinates batch uploads and session binding for skill assets against the code execution backend.

Skill files are accessed via specialized path conventions and prefixed identifiers (`packages/api/src/agents/skillFiles.ts:35-39`[]), enabling standard workspace tools (`read_file`, `edit_file`) to reference skill-bundled assets during an agent run.

```mermaid
graph TD
    subgraph "Skill Management"
      A["primeSkillFiles" packages/api/src/agents/skillFiles.ts]
      B["SkillRecord" packages/api/src/agents/skillFiles.ts]
    end
    subgraph "Execution Binding"
      C["CodeExecutionContext" packages/api/src/agents/execution.ts]
      D["Code Sandbox" api/server/services/Files/Code/process.js]
    end
    A -->|"prepares files"| B
    B -->|"binds session"| C
    C -->|"executes inside"| D
```
**Diagram: Skill File Priming Pipeline**

Sources:
- `packages/api/src/agents/skillFiles.ts:55-130`[]
- `api/server/services/Files/Code/process.js:1-50`[]

## Code Workspace and Sandbox

Code execution enables agents to run commands, manipulate files, and perform computations in an isolated environment. The execution environment is configured using `resolveCodeExecutionWorkspaceContext` and managed through `executeWorkspaceTool` (`packages/api/src/code/workspace.ts:1-218`[]). 

Bash execution tools such as `createAttachedWorkspaceBashTool` (`packages/api/src/code/command.ts:35-70`[]) configure timeouts, output bounds, and environment policies, while `processCodeOutput` (`api/server/services/Files/Code/process.js:1-50`[]) handles artifact delivery, text inspection, and storage synchronization.

```mermaid
graph TD
    subgraph "Code Execution Space"
      A["createAttachedWorkspaceBashTool" packages/api/src/code/command.ts]
      B["executeWorkspaceTool" packages/api/src/code/workspace.ts]
      C["processCodeOutput" api/server/services/Files/Code/process.js]
    end
    A -->|"delegates command"| B
    B -->|"returns workspace output"| C
```
**Diagram: Workspace and Sandbox Operations**

Sources:
- `packages/api/src/code/command.ts:35-70`[]
- `packages/api/src/code/workspace.ts:1-218`[]
- `api/server/services/Files/Code/process.js:1-50`[]

## Structured Tools (DALLE3, Web Search)

Structured tools combine rigid schemas with dedicated API integrations. Manifest definitions in `api/app/clients/tools/manifest.json:1-171`[] declare metadata, icons, and authentication requirements for plugins like Wolfram, Tavily, and image generation tools.

The `loadTools` function (`api/app/clients/tools/util/handleTools.js:137-193`[]) instantiates these tools dynamically, integrating auth values and context providers (such as `buildWebSearchContext` and `buildImageToolContext` from `api/server/services/ToolService.js:1-30`[]).

Sources:
- `api/app/clients/tools/manifest.json:1-171`[]
- `api/app/clients/tools/util/handleTools.js:137-193`[]
- `api/server/services/ToolService.js:1-30`[]

---

## Child Pages

For detailed technical specifications, refer to the following sub-pages:
- [Human-in-the-Loop, Memory & Background Tasks](#3.3.1) — HITL approval policy and resume, agent memory tools, background/subagent threads and compaction.
- [Scheduled Runs & Triggers](#3.3.2) — Trigger engine/service and delivery records, schedule admission, client Schedules panel and run-now mutations.

---

# Page: Human-in-the-Loop, Memory & Background Tasks

# Human-in-the-Loop, Memory & Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/routes/__tests__/memories.spec.js](api/server/routes/__tests__/memories.spec.js)
- [api/server/routes/memories.js](api/server/routes/memories.js)
- [api/server/routes/memories.test.js](api/server/routes/memories.test.js)
- [api/server/services/Endpoints/agents/subagentThreadStore.js](api/server/services/Endpoints/agents/subagentThreadStore.js)
- [api/server/services/Endpoints/agents/subagentThreadStore.spec.js](api/server/services/Endpoints/agents/subagentThreadStore.spec.js)
- [api/test/__mocks__/logger.js](api/test/__mocks__/logger.js)
- [e2e/specs/mock/scenarios/mcp-env-approval.spec.ts](e2e/specs/mock/scenarios/mcp-env-approval.spec.ts)
- [e2e/specs/mock/scenarios/mcp-scoped-approval.spec.ts](e2e/specs/mock/scenarios/mcp-scoped-approval.spec.ts)
- [e2e/specs/mock/scenarios/memory-token-count.spec.ts](e2e/specs/mock/scenarios/memory-token-count.spec.ts)
- [packages/api/src/agents/__tests__/memory.test.ts](packages/api/src/agents/__tests__/memory.test.ts)
- [packages/api/src/agents/background.shutdown.spec.ts](packages/api/src/agents/background.shutdown.spec.ts)
- [packages/api/src/agents/background.spec.ts](packages/api/src/agents/background.spec.ts)
- [packages/api/src/agents/background.ts](packages/api/src/agents/background.ts)
- [packages/api/src/agents/backgroundCompletion.ts](packages/api/src/agents/backgroundCompletion.ts)
- [packages/api/src/agents/backgroundCompletionWakeup.spec.ts](packages/api/src/agents/backgroundCompletionWakeup.spec.ts)
- [packages/api/src/agents/backgroundCompletionWakeup.ts](packages/api/src/agents/backgroundCompletionWakeup.ts)
- [packages/api/src/agents/guard.spec.ts](packages/api/src/agents/guard.spec.ts)
- [packages/api/src/agents/guard.ts](packages/api/src/agents/guard.ts)
- [packages/api/src/agents/handlers.background.spec.ts](packages/api/src/agents/handlers.background.spec.ts)
- [packages/api/src/agents/handlers.shutdown.spec.ts](packages/api/src/agents/handlers.shutdown.spec.ts)
- [packages/api/src/agents/harvest.ts](packages/api/src/agents/harvest.ts)
- [packages/api/src/agents/hitl/allow.ts](packages/api/src/agents/hitl/allow.ts)
- [packages/api/src/agents/hitl/hookLoader.spec.ts](packages/api/src/agents/hitl/hookLoader.spec.ts)
- [packages/api/src/agents/hitl/hookLoader.ts](packages/api/src/agents/hitl/hookLoader.ts)
- [packages/api/src/agents/hitl/hooks.spec.ts](packages/api/src/agents/hitl/hooks.spec.ts)
- [packages/api/src/agents/hitl/hooks.ts](packages/api/src/agents/hitl/hooks.ts)
- [packages/api/src/agents/hitl/index.ts](packages/api/src/agents/hitl/index.ts)
- [packages/api/src/agents/hitl/modes.spec.ts](packages/api/src/agents/hitl/modes.spec.ts)
- [packages/api/src/agents/hitl/modes.ts](packages/api/src/agents/hitl/modes.ts)
- [packages/api/src/agents/hitl/policy.spec.ts](packages/api/src/agents/hitl/policy.spec.ts)
- [packages/api/src/agents/hitl/policy.ts](packages/api/src/agents/hitl/policy.ts)
- [packages/api/src/agents/hitl/runtime.spec.ts](packages/api/src/agents/hitl/runtime.spec.ts)
- [packages/api/src/agents/hitl/runtime.ts](packages/api/src/agents/hitl/runtime.ts)
- [packages/api/src/agents/initialize.files.spec.ts](packages/api/src/agents/initialize.files.spec.ts)
- [packages/api/src/agents/memory.spec.ts](packages/api/src/agents/memory.spec.ts)
- [packages/api/src/agents/memory.ts](packages/api/src/agents/memory.ts)
- [packages/api/src/agents/subagentTaskRouting.ts](packages/api/src/agents/subagentTaskRouting.ts)
- [packages/api/src/agents/subagentThreads.spec.ts](packages/api/src/agents/subagentThreads.spec.ts)
- [packages/api/src/agents/subagentThreads.ts](packages/api/src/agents/subagentThreads.ts)
- [packages/api/src/agents/view.spec.ts](packages/api/src/agents/view.spec.ts)
- [packages/api/src/agents/view.ts](packages/api/src/agents/view.ts)
- [packages/api/src/memory/authorization.spec.ts](packages/api/src/memory/authorization.spec.ts)
- [packages/api/src/memory/authorization.ts](packages/api/src/memory/authorization.ts)
- [packages/api/src/memory/handlers.ts](packages/api/src/memory/handlers.ts)
- [packages/api/src/memory/index.ts](packages/api/src/memory/index.ts)
- [packages/api/src/middleware/access.spec.ts](packages/api/src/middleware/access.spec.ts)
- [packages/api/src/middleware/access.ts](packages/api/src/middleware/access.ts)
- [packages/data-provider/src/types/subagents.ts](packages/data-provider/src/types/subagents.ts)
- [packages/data-schemas/src/methods/message.spec.ts](packages/data-schemas/src/methods/message.spec.ts)
- [packages/data-schemas/src/methods/message.ts](packages/data-schemas/src/methods/message.ts)
- [packages/data-schemas/src/schema/memory.ts](packages/data-schemas/src/schema/memory.ts)
- [packages/data-schemas/src/schema/message.ts](packages/data-schemas/src/schema/message.ts)
- [packages/data-schemas/src/types/message.ts](packages/data-schemas/src/types/message.ts)

</details>



## Purpose and scope

This page describes the agent-run components for Human-in-the-Loop (HITL) approval, persistent memory tools, background tool execution, subagent threads, and the compaction-related integration points visible in the supplied code. [packages/api/src/agents/run.ts:74-138](), [packages/api/src/agents/memory.ts:76-96](), [packages/api/src/agents/background.ts:1-31](), [packages/api/src/agents/subagentThreads.ts:81-108](), [api/server/controllers/agents/client.js:193-210]()

Sources: [packages/api/src/agents/run.ts:74-138](), [packages/api/src/agents/memory.ts:76-96](), [packages/api/src/agents/background.ts:1-31](), [packages/api/src/agents/subagentThreads.ts:81-108](), [api/server/controllers/agents/client.js:193-210]()

---

## Human-in-the-Loop (HITL) Approval Policy and Resume

HITL wiring is assembled in the agent-run path. `run.ts` imports policy resolution, approval hooks, approval-session helpers, `buildHITLRunWiring`, and the agent checkpointer; the controller’s imports include helpers for constructing pending actions and capturing approval bindings. [packages/api/src/agents/run.ts:74-138](), [api/server/controllers/agents/client.js:43-60]()

The provided excerpts show the integration points, but not the implementations of the policy resolver, approval hooks, checkpointing, or resume handler. The table therefore identifies the visible responsibilities without inferring policy precedence or persistence behavior not established by these excerpts.

| Concern | Visible code entities | What the supplied excerpt establishes |
|---|---|---|
| Policy resolution | `resolveToolApprovalPolicy` | Resolves the effective policy from layered sources (endpoint, agent, skills, attached code environment). [packages/api/src/agents/hitl/policy.ts:63-78]() |
| Policy enablement | `isHITLEnabled` | Checks if the policy is explicitly enabled. [packages/api/src/agents/hitl/policy.ts:95-99]() |
| Pause capability | `isToolApprovalPauseCapable` | Determines if the policy can structurally return `ask` for any tool. [packages/api/src/agents/hitl/policy.ts:111-148]() |
| Policy mapping | `mapToolApprovalPolicy` | Maps the policy for use by the SDK's `createToolPolicyHook`. [packages/api/src/agents/hitl/runtime.ts:112-116]() |
| Hook wiring | `buildToolApprovalHooks`, `buildHITLRunWiring` | These components are imported by `run.ts` for agent-run setup. `buildHITLRunWiring` assembles static and programmatic hooks. [packages/api/src/agents/run.ts:114-138](), [packages/api/src/agents/hitl/runtime.ts:59-177]() |
| Approval session | `createAgentToolApprovalSession`, `bindRunToolApprovalSession` | These session helpers are imported by `run.ts`. [packages/api/src/agents/run.ts:114-118]() |
| Checkpoint support | `getAgentCheckpointer` | The run module imports the checkpointer; the excerpt does not show how checkpoints are stored or resumed. [packages/api/src/agents/run.ts:128-134]() |
| Pending action and bindings | `buildPendingAction`, `toClientPendingAction`, `captureRunToolApprovalBindings` | The controller imports these helpers; their implementations are not included in the excerpt. [api/server/controllers/agents/client.js:43-60]() |

Sources: [packages/api/src/agents/run.ts:74-138](), [api/server/controllers/agents/client.js:43-60](), [packages/api/src/agents/hitl/policy.ts:63-78](), [packages/api/src/agents/hitl/policy.ts:95-99](), [packages/api/src/agents/hitl/policy.ts:111-148](), [packages/api/src/agents/hitl/runtime.ts:59-177]()

### HITL run wiring: natural-language concepts to code entities

The diagram maps the approval concepts to the symbols named in the run setup and controller imports. It shows visible associations, not undocumented internal call order.

**Diagram: HITL concepts and run/controller entities**

```mermaid
flowchart LR
    Policy["Approval policy (TToolApprovalPolicy)"] --> Resolve["resolveToolApprovalPolicy"]
    Policy --> IsEnabled["isHITLEnabled"]
    Policy --> IsPauseCapable["isToolApprovalPauseCapable"]
    Policy --> MapPolicy["mapToolApprovalPolicy"]
    Hooks["Programmatic hooks"] --> BuildHooks["buildToolApprovalHooks"]
    Resolve --> Wiring["buildHITLRunWiring"]
    BuildHooks --> Wiring
    MapPolicy --> Wiring
    Wiring --> HookRegistry["HookRegistry"]
    Session["Approval session"] --> CreateSession["createAgentToolApprovalSession"]
    Session --> BindSession["bindRunToolApprovalSession"]
    Checkpoint["Checkpoint support"] --> Checkpointer["getAgentCheckpointer"]
    Pending["Pending action representation"] --> BuildPending["buildPendingAction"]
    Pending --> ClientPending["toClientPendingAction"]
    Bindings["Approval bindings"] --> CaptureBindings["captureRunToolApprovalBindings"]
```

Sources: [packages/api/src/agents/run.ts:114-138](), [api/server/controllers/agents/client.js:43-60](), [packages/api/src/agents/hitl/policy.ts:63-78](), [packages/api/src/agents/hitl/policy.ts:95-99](), [packages/api/src/agents/hitl/policy.ts:111-148](), [packages/api/src/agents/hitl/runtime.ts:59-177]()

---

## Agent Memory Tools

`memory.ts` defines `set_memory` and `delete_memory` tool names, memory instructions, and the `createMemoryTool` factory. The instructions tell the agent to use memory tools only when the user asks to remember or forget information, and not to store information merely because it appeared in conversation. [packages/api/src/agents/memory.ts:76-132]()

`formatMemoryContext` formats the persistent-memory instructions and, when available, existing user memory. For an empty store it can announce that memory is available; callers can disable that announcement with `announceEmpty`. [packages/api/src/agents/memory.ts:76-90]()

`createMemoryTool` accepts a user ID, an optional agent partition, memory methods, optional key and size constraints, token-count state, filters, and an `onWrite` callback. Its local `writeChain` and per-key token-count map support serialized writes and updating token accounting when an existing key is replaced. The excerpt shows the setup and rationale, but not the complete tool handlers or their persistence and event-emission behavior. [packages/api/src/agents/memory.ts:136-178]()

| Memory concern | Code entity | Details visible in the supplied excerpt |
|---|---|---|
| Tool identifiers | `SET_MEMORY_TOOL_NAME`, `DELETE_MEMORY_TOOL_NAME` | The identifiers are `set_memory` and `delete_memory`. [packages/api/src/agents/memory.ts:93-94]() |
| User-facing memory context | `memoryInstructions`, `formatMemoryContext` | Supplies instructions and optionally formats existing memory or an empty-store announcement. [packages/api/src/agents/memory.ts:76-90]() |
| Tool construction | `createMemoryTool` | Takes user and optional agent scope alongside memory methods and limits. [packages/api/src/agents/memory.ts:136-162]() |
| Write coordination | `writeChain`, `currentTokensByKey` | Serializes writes and tracks per-key token contributions in the factory’s local state. [packages/api/src/agents/memory.ts:163-172]() |
| Tool use policy | `getDefaultInstructions` | Restricts memory actions to explicit user requests. [packages/api/src/agents/memory.ts:103-132]() |

Sources: [packages/api/src/agents/memory.ts:76-90](), [packages/api/src/agents/memory.ts:93-94](), [packages/api/src/agents/memory.ts:103-132](), [packages/api/src/agents/memory.ts:136-178]()

### Memory flow: natural-language concepts to code entities

This diagram links the user’s memory request to the tool names and factory parameters present in the excerpt. The actual persistence implementation is not shown.

**Diagram: Memory request and tool construction**

```mermaid
flowchart LR
    UserRequest["Explicit request to remember or forget"] --> Instructions["getDefaultInstructions"]
    Instructions --> ToolNames["SET_MEMORY_TOOL_NAME / DELETE_MEMORY_TOOL_NAME"]
    ToolNames --> Factory["createMemoryTool"]
    Factory --> UserScope["userId"]
    Factory --> AgentScope["optional agentId"]
    Factory --> Methods["MemoryMethods.setMemory / deleteMemory"]
    Factory --> Limits["tokenLimit / validKeys / charLimit"]
    Context["Existing memory"] --> Format["formatMemoryContext"]
    Format --> Prompt["memoryInstructions and formatted context"]
```

Sources: [packages/api/src/agents/memory.ts:76-96](), [packages/api/src/agents/memory.ts:103-132](), [packages/api/src/agents/memory.ts:136-162]()

---

## Background Tasks & Subagent Threads

### Background Tool Execution

The background-task module describes a host-side path for detaching eligible event-driven tool calls. The graph receives a synthetic handle so its superstep can resolve while the real invocation runs separately; the model can retrieve results using the `check_background_task` poll tool. [packages/api/src/agents/background.ts:1-10]()

The feature is gated by the `AgentCapabilities.run_in_background` capability and per-tool `tool_options[name].run_in_background` configuration. The code-execution tools `execute_code` and `bash_tool` are described as background-native when the capability is enabled, unless explicitly opted out. [packages/api/src/agents/background.ts:25-31]()

Background work remains owned by one Node process. The module documents a separate deadline signal for detached invocation, result persistence onto the invoking response in some cases, and the limitation that process death does not recreate a live tool execution. Ephemeral request-scoped MCP tools are kept in the foreground because their connection is torn down at request end. [packages/api/src/agents/background.ts:12-23]()

`CHECK_BACKGROUND_TASK_NAME` is the host-special-cased poll tool. The module also defines a set of tools that must not be backgrounded, including memory tools, `ask_user_question`, the subagent tool, and the poll tool itself. [packages/api/src/agents/background.ts:130-159]()

| Background concern | Code entity | Visible behavior |
|---|---|---|
| Request argument | `RUN_IN_BACKGROUND_ARG` | The argument is named `run_in_background`. [packages/api/src/agents/background.ts:111-112]() |
| Poll tool | `CHECK_BACKGROUND_TASK_NAME` | The host-special-cased poll tool is derived from `Constants.CHECK_BACKGROUND_TASK`. [packages/api/src/agents/background.ts:130-131]() |
| Tool eligibility | `EXCLUDED_BACKGROUND_TOOL_NAMES` | The exclusion set includes `set_memory`, `delete_memory`, `ask_user_question`, `subagent`, and the poll tool. [packages/api/src/agents/background.ts:145-159]() |
| Dispatch and result ownership | Background module overview | The detached invoke is process-owned; terminal results may be persisted, but process death does not recreate execution. [packages/api/src/agents/background.ts:12-23]() |
| Subagent integration | `registerBackgroundTaskTool`, `stripBackgroundFromToolRegistry` | `run.ts` imports background registration and registry helpers. [packages/api/src/agents/run.ts:83-88]() |

Sources: [packages/api/src/agents/background.ts:1-31](), [packages/api/src/agents/background.ts:111-131](), [packages/api/src/agents/background.ts:145-159](), [packages/api/src/agents/run.ts:83-88]()

### Subagent threads

`subagentThreads.ts` builds on `InMemorySubagentTaskStore` and defines task-store interfaces for start requests, claims, controls, snapshots, and updates. It also imports message mapping utilities to convert between chat messages and stored messages. [packages/api/src/agents/subagentThreads.ts:9-30]()

The host-side thread implementation defines scope information containing a user ID, parent conversation ID, and optional tenant ID. It also declares lease, drain, routing, and activity-retention limits. These declarations show that thread/task lifecycle and activity handling have bounded and scoped state; the excerpt does not provide the full lifecycle methods. [packages/api/src/agents/subagentThreads.ts:81-108](), [packages/api/src/agents/subagentThreads.ts:110-158]()

The message schema includes server-side subagent fields: a transcript, an activity projection, task status and attempt metadata, a result claim, and control receipts. The transcript and activity projection fields are excluded from default selection, while task status is constrained to `running`, `completed`, `error`, or `cancelled`. [packages/data-schemas/src/schema/message.ts:155-184](), [packages/data-schemas/src/schema/message.ts:199-244]()

`message.ts` contains message-method support for listing subagent tasks and threads, claiming and releasing task results, recording control receipts, and claiming background tool results. The supplied excerpt from that file shows receipt retention and terminal-status handling, but not the full implementations of those methods. [packages/data-schemas/src/methods/message.ts:110-174](), [packages/data-schemas/src/methods/message.spec.ts:35-65]()

### Compaction integration points

The supplied controller excerpt imports `createCompactionSemanticIndexProjection`, `restoreCompactionSemanticIndexSnapshot`, and `markCompactionOutcome`. These names identify compaction-related integration points in the controller, but the excerpt does not show their implementations or the compaction algorithm. [api/server/controllers/agents/client.js:193-210]()

Sources: [api/server/controllers/agents/client.js:193-210]()

### Background and subagent flows: natural-language concepts to code entities

This diagram maps dispatch, polling, detached subagent execution, and stored thread data to the code symbols visible in the supplied files. It distinguishes background-tool registry handling from the separate subagent task store. [packages/api/src/agents/background.ts:1-23](), [packages/api/src/agents/run.ts:83-93](), [packages/api/src/agents/subagentThreads.ts:9-30](), [packages/data-schemas/src/schema/message.ts:155-184]()

**Diagram: Background dispatch and subagent thread entities**

```mermaid
flowchart LR
    ToolCall["Tool call with run_in_background"] --> BackgroundModule["packages/api/src/agents/background.ts"]
    BackgroundModule --> Registry["Background task registry and detached invocation"]
    Registry --> SyntheticHandle["Synthetic handle returned to graph"]
    SyntheticHandle --> PollName["CHECK_BACKGROUND_TASK_NAME"]
    PollName --> Result["Poll and retrieve task result"]
    RunSetup["createRun setup"] --> RegisterTool["registerBackgroundTaskTool"]
    RunSetup --> StripRegistry["stripBackgroundFromToolRegistry"]
    SubagentCall["Subagent task"] --> ThreadStore["SubagentThreadTaskStore"]
    ThreadStore --> InMemoryStore["InMemorySubagentTaskStore"]
    ThreadStore --> MessageFields["IMessage.subagentTranscript / IMessage.subagentActivityProjection"]
    ThreadStore --> TaskFields["IMessage.subagentTask"]
    Compaction["Compaction integration"] --> Projection["createCompactionSemanticIndexProjection"]
    Compaction --> Restore["restoreCompactionSemanticIndexSnapshot"]
    Compaction --> Outcome["markCompactionOutcome"]
```

Sources: [packages/api/src/agents/background.ts:1-23](), [packages/api/src/agents/background.ts:130-159](), [packages/api/src/agents/run.ts:83-93](), [packages/api/src/agents/subagentThreads.ts:9-30](), [packages/data-schemas/src/schema/message.ts:155-184](), [packages/data-schemas/src/schema/message.ts:199-244](), [api/server/controllers/agents/client.js:193-210]()

### Persistence and lifecycle reference

| Data or operation | Code pointer | Notes |
|---|---|---|
| Subagent transcript and activity projection | `IMessage.subagentTranscript`, `IMessage.subagentActivityProjection` | Both are defined as nested schema fields and excluded from default selection. [packages/data-schemas/src/schema/message.ts:165-184]() |
| Task lifecycle status | `IMessage.subagentTask.status` | Allowed values are `running`, `completed`, `error`, and `cancelled`. [packages/data-schemas/src/schema/message.ts:199-209]() |
| Result claim | `IMessage.subagentTask.resultClaim` | Stores claim kind, ID, and time. [packages/data-schemas/src/schema/message.ts:210-218]() |
| Control receipts | `IMessage.subagentTask.controlReceipts` | Stores invocation identity, action, status, and timing fields. [packages/data-schemas/src/schema/message.ts:219-244]() |
| Message-method surface | `createMessageMethods` test setup | Tests bind methods for thread listing, result claims, control receipts, and background-result claims. [packages/data-schemas/src/methods/message.spec.ts:35-65]() |
| Receipt retention behavior | `retainSubagentControlReceipts` | The shown code detects duplicate invocation IDs, conflicting fingerprints, terminal receipts, and capacity limits. [packages/data-schemas/src/methods/message.ts:110-174]() |

Sources: [packages/data-schemas/src/schema/message.ts:155-184](), [packages/data-schemas/src/schema/message.ts:199-244](), [packages/data-schemas/src/methods/message.ts:110-174](), [packages/data-schemas/src/methods/message.spec.ts:35-65]()

---

# Page: Scheduled Runs & Triggers

# Scheduled Runs & Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/agents/filterAuthorizedTools.spec.js](api/server/controllers/agents/filterAuthorizedTools.spec.js)
- [api/server/controllers/agents/v1.js](api/server/controllers/agents/v1.js)
- [api/server/controllers/agents/v1.spec.js](api/server/controllers/agents/v1.spec.js)
- [api/server/routes/agents/__tests__/revert.mcp.spec.js](api/server/routes/agents/__tests__/revert.mcp.spec.js)
- [api/server/services/Files/process.integration.spec.js](api/server/services/Files/process.integration.spec.js)
- [api/test/migrate-orphaned-agent-files.spec.js](api/test/migrate-orphaned-agent-files.spec.js)
- [client/src/data-provider/Agents/mutations.ts](client/src/data-provider/Agents/mutations.ts)
- [config/migrate-orphaned-agent-files.js](config/migrate-orphaned-agent-files.js)
- [e2e/specs/mock/scenarios/account-deletion.spec.ts](e2e/specs/mock/scenarios/account-deletion.spec.ts)
- [packages/api/src/agents/background.shutdown.spec.ts](packages/api/src/agents/background.shutdown.spec.ts)
- [packages/api/src/agents/background.spec.ts](packages/api/src/agents/background.spec.ts)
- [packages/api/src/agents/background.ts](packages/api/src/agents/background.ts)
- [packages/api/src/agents/backgroundCompletion.ts](packages/api/src/agents/backgroundCompletion.ts)
- [packages/api/src/agents/backgroundCompletionWakeup.spec.ts](packages/api/src/agents/backgroundCompletionWakeup.spec.ts)
- [packages/api/src/agents/backgroundCompletionWakeup.ts](packages/api/src/agents/backgroundCompletionWakeup.ts)
- [packages/api/src/agents/handlers.background.spec.ts](packages/api/src/agents/handlers.background.spec.ts)
- [packages/api/src/agents/handlers.shutdown.spec.ts](packages/api/src/agents/handlers.shutdown.spec.ts)
- [packages/api/src/agents/harvest.ts](packages/api/src/agents/harvest.ts)
- [packages/api/src/agents/index.ts](packages/api/src/agents/index.ts)
- [packages/api/src/agents/orphans.spec.ts](packages/api/src/agents/orphans.spec.ts)
- [packages/api/src/agents/orphans.ts](packages/api/src/agents/orphans.ts)
- [packages/api/src/agents/restore.spec.ts](packages/api/src/agents/restore.spec.ts)
- [packages/api/src/agents/restore.ts](packages/api/src/agents/restore.ts)
- [packages/api/src/files/finalize.database.spec.ts](packages/api/src/files/finalize.database.spec.ts)
- [packages/data-schemas/src/methods/agent.spec.ts](packages/data-schemas/src/methods/agent.spec.ts)
- [packages/data-schemas/src/methods/agent.ts](packages/data-schemas/src/methods/agent.ts)

</details>



### Purpose and Scope

This page documents the source-neutral agent trigger delivery system: how adapters prepare and enqueue work, how the service connects durable storage to the delivery engine, and how delivery records represent attempts, ordering, retries, and terminal outcomes. The trigger module is designed to accept work from sources such as schedules, webhooks, queue consumers, MCP integrations, and internal event adapters through a shared envelope and enqueue boundary [packages/api/src/agents/triggers/README.md:1-5]().

The trigger architecture provides a unified execution substrate for automated background tasks, scheduled runs, and event-driven continuations [packages/api/src/agents/triggers/README.md:1-5]().

Sources: `packages/api/src/agents/triggers/README.md:1-5`(), `packages/api/src/agents/triggers/service.ts:1-40`()

---

### Backend Trigger Engine and Service

The trigger module is a trusted, source-neutral boundary for asynchronous agent work. An adapter authenticates and authorizes its source, creates a versioned envelope via `createAgentTriggerEnvelope`, and enqueues it rather than invoking the agent runtime directly [packages/api/src/agents/triggers/README.md:3-19](). For `continue` deliveries, the adapter must provide a persisted conversation and exact parent message; the host defers execution while the parent generation is still running or paused [packages/api/src/agents/triggers/README.md:3-19]().

`createAgentTriggerService` functions as the main service factory defined in `packages/api/src/agents/triggers/service.ts`. Its dependency contract includes persistence methods, delivery-engine options, execution-host dependencies, and lifecycle hooks such as generation-settlement subscription [packages/api/src/agents/triggers/service.ts:53-91](). The service exposes initialization, enqueue, and stop operations [packages/api/src/agents/triggers/service.ts:132-156](), [packages/api/src/agents/triggers/service.delivery.spec.ts:149-184]().

The engine's store contract separates claiming and attempt lifecycle operations from dispatch via `claimNext`, `beginAttempt`, `defer`, `complete`, `retry`, and `dead` [packages/api/src/agents/triggers/engine.ts:9-19](). `AgentTriggerDeliveryDeferredError` represents a pre-dispatch condition that should not consume the retry budget [packages/api/src/agents/triggers/engine.ts:54-63](). The engine’s defaults include concurrency 4, a two-minute lease, a maximum of eight attempts, one-second base retry, five-minute retry cap, and one-second polling tick [packages/api/src/agents/triggers/engine.ts:130-190]().

**Trigger path: adapter concepts mapped to code entities**

```mermaid
flowchart LR
    Schedule["ScheduleAdapter"] --> Envelope["createAgentTriggerEnvelope"]
    Webhook["WebhookAdapter"] --> Envelope
    Queue["QueueConsumer"] --> Envelope
    MCP["MCintegration"] --> Envelope
    Envelope --> Service["createAgentTriggerService"]
    Service --> Enqueue["enqueue"]
    Enqueue --> Persistence["AgentTriggerDeliveryPersistence"]
    Persistence --> Engine["createAgentTriggerDeliveryEngine"]
    Engine --> Claim["claimNext"]
    Claim --> Dispatch["dispatch"]
    Dispatch --> Host["AgentTriggerExecutionHost"]
```

Sources: `packages/api/src/agents/triggers/README.md:3-19`(), `packages/api/src/agents/triggers/service.ts:53-91`(), `packages/api/src/agents/triggers/service.ts:132-156`(), `packages/api/src/agents/triggers/engine.ts:130-190`(), `packages/api/src/agents/triggers/engine.spec.ts:64-98`()

**Code entity responsibilities**

| Code entity | Responsibility |
| --- | --- |
| `createAgentTriggerEnvelope` | Builds the versioned, source-neutral envelope used by adapters. [packages/api/src/agents/triggers/service.delivery.spec.ts:15-16](), [packages/api/src/agents/triggers/service.delivery.spec.ts:28-43]() |
| `createAgentTriggerService` | Coordinates service initialization, enqueue, persistence, and delivery-engine setup. [packages/api/src/agents/triggers/service.ts:31-40](), [packages/api/src/agents/triggers/service.delivery.spec.ts:149-184]() |
| `AgentTriggerDeliveryPersistence` | Defines the persistence operations used by the service. [packages/api/src/agents/triggers/service.ts:132-156]() |
| `createAgentTriggerDeliveryEngine` | Creates the worker engine around a `store` and `dispatch` function. [packages/api/src/agents/triggers/engine.ts:192-217]() |
| `AgentTriggerDeliveryDeferredError` | Marks a pre-dispatch deferral that does not consume a retry attempt. [packages/api/src/agents/triggers/engine.ts:54-63]() |

Sources: `packages/api/src/agents/triggers/service.ts:31-40`(), `packages/api/src/agents/triggers/service.ts:132-156`(), `packages/api/src/agents/triggers/engine.ts:54-63`(), `packages/api/src/agents/triggers/engine.ts:192-217`(), `packages/api/src/agents/triggers/service.delivery.spec.ts:15-16`()

---

### Delivery Records and Persistence Schema

`IAgentTriggerDelivery` represents a durable delivery row [packages/data-schemas/src/types/triggerDelivery.ts:110-187](). Its identity and routing fields include `deliveryKey`, `fingerprint`, `orderingKey`, `laneSequence`, `envelope`, `user`, and optional `tenantId` [packages/data-schemas/src/types/triggerDelivery.ts:110-187](). It tracks lifecycle state, attempt count, availability, lease and claim data, failure records, settlement times, and audit history [packages/data-schemas/src/types/triggerDelivery.ts:110-187]().

The schema (`triggerDeliverySchema`) defines delivery status values including `staging`, `batched`, `pending`, `leased`, `succeeded`, and `dead` [packages/data-schemas/src/schema/triggerDelivery.ts:5-53](). `createAgentTriggerDeliveryMethods` provides the storage boundary supporting enqueue, claim, complete, retry, dead-letter, requeue, status lookup, purge, and recovery operations [packages/data-schemas/src/methods/triggerDelivery.ts:121-133]().

**Delivery record persistence path**

```mermaid
flowchart LR
    Input["EnqueueAgentTriggerDeliveryInput"] --> Methods["createAgentTriggerDeliveryMethods"]
    Methods --> Model["createAgentTriggerDeliveryModel"]
    Model --> Schema["triggerDeliverySchema"]
    Schema --> Collection["MongoDeliveryCollection"]
    Methods --> Enqueue["enqueueAgentTriggerDelivery"]
    Enqueue --> Staging["StagingOrPendingRecord"]
    Staging --> Claim["claimNextAgentTriggerDelivery"]
    Claim --> Lease["LeasedRecordWithClaimFence"]
    Lease --> Terminal["SucceededOrDeadTerminal"]
    Lease --> Retry["RetryWithAvailableAt"]
```

Sources: `packages/data-schemas/src/methods/triggerDelivery.ts:135-150`(), `packages/data-schemas/src/methods/triggerDelivery.ts:121-133`(), `packages/data-schemas/src/schema/triggerDelivery.ts:116-150`(), `packages/api/src/agents/triggers/README.md:47-63`()

---

### Schedule Admission & Validation

The shared trigger adapter contract places source authentication and authorization before envelope creation, requires transport credentials and secrets to be stripped from event payloads, and calls for stable event and delivery identifiers to guarantee idempotency [packages/api/src/agents/triggers/README.md:7-19](). Model input is rendered on the host, while infrastructure and routing remain server-controlled [packages/api/src/agents/triggers/README.md:7-19]().

For `continue` work, the contract requires a persisted `conversationId` and exact `parentMessageId`; external sources must not supply child conversation, parent-message, or agent identifiers directly [packages/api/src/agents/triggers/README.md:14-20](). Instead, they register an event binding and address its opaque binding identifier [packages/api/src/agents/triggers/README.md:14-20]().

**Adapter and envelope boundary**

```mermaid
flowchart LR
    Source["ScheduleSource"] --> Auth["AuthenticateAndAuthorizeSource"]
    Auth --> Sanitize["StripTransportSecrets"]
    Sanitize --> Envelope["createAgentTriggerEnvelope"]
    Envelope --> Mode{"TriggerMode"}
    Mode -->|"fire"| Fire["TargetAgentId"]
    Mode -->|"continue"| Bound["PersistedConversationAndParentMessage"]
    Bound --> Binding["OpaqueBindingId"]
    Fire --> Enqueue["enqueueAgentTrigger"]
    Binding --> Enqueue
    Enqueue --> Key["StableDeliveryKeyAndFingerprint"]
    Key --> Ordering["OrderingKeyAndLaneSequence"]
```

Sources: `packages/api/src/agents/triggers/README.md:7-20`(), `packages/api/src/agents/triggers/README.md:22-45`(), `packages/api/src/agents/triggers/service.delivery.spec.ts:28-66`()

---

### Client Schedules Panel & Run-Now Mutations

The backend interface supports enqueueing a prepared trigger envelope and returning a delivery receipt containing an identifier, delivery key, status, availability time, and replay indicator [packages/api/src/agents/triggers/service.ts:99-105](), [packages/api/src/agents/triggers/service.ts:132-142](). This serves as the underlying server-side delivery boundary for scheduled runs and run-now operations.

**Shared enqueue boundary sequence**

```mermaid
sequenceDiagram
    participant Adapter as "ScheduleOrClientAdapter"
    participant Service as "createAgentTriggerService"
    participant Persistence as "AgentTriggerDeliveryPersistence"
    Adapter->>Service: "enqueue(envelope)"
    Service->>Persistence: "enqueueAgentTriggerDelivery"
    Persistence-->>Service: "deliveryReceiptAndReplayed"
    Service-->>Adapter: "AgentTriggerDeliveryReceipt"
```

Sources: `packages/api/src/agents/triggers/service.ts:99-105`(), `packages/api/src/agents/triggers/service.ts:132-142`()

---

# Page: Provider Endpoints & Model Configuration

# Provider Endpoints & Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/utils/tokens.spec.js](api/utils/tokens.spec.js)
- [e2e/specs/mock/scenarios/gemini-argon.spec.ts](e2e/specs/mock/scenarios/gemini-argon.spec.ts)
- [packages/api/src/endpoints/anthropic/helpers.ts](packages/api/src/endpoints/anthropic/helpers.ts)
- [packages/api/src/endpoints/anthropic/initialize.ts](packages/api/src/endpoints/anthropic/initialize.ts)
- [packages/api/src/endpoints/anthropic/llm.spec.ts](packages/api/src/endpoints/anthropic/llm.spec.ts)
- [packages/api/src/endpoints/anthropic/llm.ts](packages/api/src/endpoints/anthropic/llm.ts)
- [packages/api/src/endpoints/bedrock/initialize.spec.ts](packages/api/src/endpoints/bedrock/initialize.spec.ts)
- [packages/api/src/endpoints/bedrock/initialize.ts](packages/api/src/endpoints/bedrock/initialize.ts)
- [packages/api/src/endpoints/config/index.ts](packages/api/src/endpoints/config/index.ts)
- [packages/api/src/endpoints/config/models.spec.ts](packages/api/src/endpoints/config/models.spec.ts)
- [packages/api/src/endpoints/config/models.ts](packages/api/src/endpoints/config/models.ts)
- [packages/api/src/endpoints/custom/initialize.spec.ts](packages/api/src/endpoints/custom/initialize.spec.ts)
- [packages/api/src/endpoints/custom/initialize.ts](packages/api/src/endpoints/custom/initialize.ts)
- [packages/api/src/endpoints/google/initialize.spec.ts](packages/api/src/endpoints/google/initialize.spec.ts)
- [packages/api/src/endpoints/google/initialize.ts](packages/api/src/endpoints/google/initialize.ts)
- [packages/api/src/endpoints/google/llm.spec.ts](packages/api/src/endpoints/google/llm.spec.ts)
- [packages/api/src/endpoints/google/llm.ts](packages/api/src/endpoints/google/llm.ts)
- [packages/api/src/endpoints/models.spec.ts](packages/api/src/endpoints/models.spec.ts)
- [packages/api/src/endpoints/models.ts](packages/api/src/endpoints/models.ts)
- [packages/api/src/endpoints/openai/config.anthropic.spec.ts](packages/api/src/endpoints/openai/config.anthropic.spec.ts)
- [packages/api/src/endpoints/openai/config.backward-compat.spec.ts](packages/api/src/endpoints/openai/config.backward-compat.spec.ts)
- [packages/api/src/endpoints/openai/config.google.spec.ts](packages/api/src/endpoints/openai/config.google.spec.ts)
- [packages/api/src/endpoints/openai/config.spec.ts](packages/api/src/endpoints/openai/config.spec.ts)
- [packages/api/src/endpoints/openai/config.ts](packages/api/src/endpoints/openai/config.ts)
- [packages/api/src/endpoints/openai/initialize.spec.ts](packages/api/src/endpoints/openai/initialize.spec.ts)
- [packages/api/src/endpoints/openai/initialize.ts](packages/api/src/endpoints/openai/initialize.ts)
- [packages/api/src/endpoints/openai/llm.spec.ts](packages/api/src/endpoints/openai/llm.spec.ts)
- [packages/api/src/endpoints/openai/llm.ts](packages/api/src/endpoints/openai/llm.ts)
- [packages/api/src/endpoints/openai/requests.spec.ts](packages/api/src/endpoints/openai/requests.spec.ts)
- [packages/api/src/endpoints/openai/transform.ts](packages/api/src/endpoints/openai/transform.ts)
- [packages/api/src/types/anthropic.ts](packages/api/src/types/anthropic.ts)
- [packages/api/src/types/bedrock.ts](packages/api/src/types/bedrock.ts)
- [packages/api/src/types/openai.ts](packages/api/src/types/openai.ts)
- [packages/api/src/utils/generators.ts](packages/api/src/utils/generators.ts)
- [packages/api/src/utils/tokens.spec.ts](packages/api/src/utils/tokens.spec.ts)
- [packages/api/src/utils/tokens.ts](packages/api/src/utils/tokens.ts)
- [packages/data-provider/specs/bedrock.spec.ts](packages/data-provider/specs/bedrock.spec.ts)
- [packages/data-provider/src/bedrock.ts](packages/data-provider/src/bedrock.ts)
- [packages/data-provider/src/parameterSettings.ts](packages/data-provider/src/parameterSettings.ts)
- [packages/data-schemas/src/methods/tx.spec.ts](packages/data-schemas/src/methods/tx.spec.ts)
- [packages/data-schemas/src/methods/tx.ts](packages/data-schemas/src/methods/tx.ts)

</details>



This page details how LibreChat initializes and configures various LLM providers and models, including OpenAI, Anthropic, Google, AWS Bedrock, and custom endpoints. It covers the underlying LLM configuration, token mapping, and pricing mechanisms. Understanding these components is crucial for extending LibreChat with new models or providers, and for fine-tuning existing ones.

## Endpoint Initialization

LibreChat supports a variety of LLM providers, each with its own initialization logic. The core architecture abstracts provider-specific details behind uniform configuration interfaces (`getOpenAIConfig`, `getLLMConfig`, `getGoogleConfig`), allowing the execution layer to interact with LLMs consistently.

### OpenAI and Azure OpenAI

OpenAI and Azure OpenAI endpoints share configuration logic due to API compatibility. The `getOpenAIConfig` function [packages/api/src/endpoints/openai/config.ts:93-97]() constructs the LLM client options.

Key configuration aspects:
- **API Key & Model Options**: Authentication via `apiKey` and model options such as `model`, `temperature`, `max_tokens`, `topP`, `frequencyPenalty`, and `presencePenalty` are mapped directly [packages/api/src/endpoints/openai/config.spec.ts:37-43]().
- **`modelKwargs`**: Unrecognized or custom parameters are grouped into `modelKwargs` [packages/api/src/endpoints/openai/config.spec.ts:54-72]().
- **Responses API**: Models requiring specific reasoning parameters (such as `gpt-5.6`) are routed through the OpenAI Responses API when `useResponsesApi` is active [packages/api/src/endpoints/openai/llm.ts:154-169]().
- **Reasoning Parameters**: Parameters like `reasoning_effort`, `reasoning_summary`, `reasoning_mode`, and `reasoning_context` are transformed into a `reasoning` object when using the Responses API, or passed via `modelKwargs` for custom endpoints [packages/api/src/endpoints/openai/config.spec.ts:92-126]().
- **Parameter Exclusion**: For reasoning-focused models (e.g., `o1`, `o3`, `gpt-5`), unsupported sampling parameters like `temperature`, `topP`, and `presencePenalty` are excluded [packages/api/src/endpoints/openai/llm.spec.ts:146-176]().

```mermaid
graph TD
    UserRequest["User Request / Model Selection"] -->|Calls| GetOpenAIConfig["getOpenAIConfig(apiKey, options, endpoint)"]
    GetOpenAIConfig -->|Extracts| ExtractParams["knownOpenAIParams validation"]
    ExtractParams -->|Builds| LlmConfig["llmConfig object"]
    LlmConfig -->|Evaluates| CheckResponses["requiresResponsesApiForReasoning()"]
    CheckResponses -->|If true| FormatResponses["Construct reasoning object in modelKwargs"]
    CheckResponses -->|If false| FormatChat["Format for Chat Completions API"]
    FormatResponses --> ReturnResult["Return { llmConfig, configOptions, tools }"]
    FormatChat --> ReturnResult
```
**Diagram: OpenAI/Azure OpenAI Configuration Flow**  
Sources: [packages/api/src/endpoints/openai/config.ts:93-97](), [packages/api/src/endpoints/openai/config.spec.ts:54-126](), [packages/api/src/endpoints/openai/llm.ts:154-169](), [packages/api/src/endpoints/openai/llm.spec.ts:146-176]()

### Anthropic

Anthropic models supporting adaptive thinking (e.g., Claude Opus 4.6+ and Sonnet 4.6+) configure thinking parameters via `getLLMConfig` [packages/api/src/endpoints/anthropic/llm.ts]().

- **Adaptive Thinking**: Models such as `claude-opus-4-6` utilize `thinking` configurations within `additionalModelRequestFields` [packages/data-provider/src/bedrock.ts:124-126]().
- **Display Modes**: The `thinking.display` property controls output visibility (`summarized`, `omitted`, `updates`) [packages/data-provider/src/bedrock.ts:61-78]().
- **Opus & Sonnet Semantics**: `hasAlwaysOnThinking` identifies models requiring conversation-bound thinking contracts [packages/data-provider/src/bedrock.ts:124-126](), including `block_binding` options [packages/data-provider/src/bedrock.ts:137-139]().
- **Prompt Caching**: `promptCache` flags are passed directly without requiring beta headers for supported model families [packages/api/src/endpoints/anthropic/llm.spec.ts:170-186]().

### Google & Vertex AI

Google endpoints (Gemini, Gemma) are processed via helper utilities in [packages/api/src/endpoints/google/llm.ts]().

- **Thinking Configuration**: Google models utilize `includeThoughts` and `thinkingLevel` (`MINIMAL`, `LOW`, `MEDIUM`, `HIGH`) [packages/api/src/endpoints/google/llm.ts:10-15]().
- **Gemini Flash Rules**: Models such as `gemini-3.5-flash` and `gemini-4-argon` enforce specific thinking level defaults and reject legacy sampling parameters (`temperature`, `topP`) and penalty flags [packages/api/src/endpoints/google/llm.ts:30-82]().
- **Safety & Multi-Region**: Safety filters are mapped via `getThresholdMapping` [packages/api/src/endpoints/google/llm.ts:133-156](), and multi-region routing selects endpoints like `aiplatform.us.rep.googleapis.com` for models such as `gemini-4-argon` [packages/api/src/endpoints/google/llm.ts:92-111]().

### AWS Bedrock

AWS Bedrock acts as a multi-provider gateway handled by initialization routines in [packages/api/src/endpoints/bedrock/initialize.ts]().

- **Provider Prefixes**: Models are identified by provider namespaces (e.g., `anthropic.claude-3-sonnet`).
- **Request Fields**: Provider-specific settings are injected through `additionalModelRequestFields` [packages/data-provider/src/bedrock.ts:85-88]().
- **Beta Features**: Feature flags like `BEDROCK_OUTPUT_128K_BETA` are appended when required [packages/data-provider/src/bedrock.ts:8-10]().

Sources: [packages/api/src/endpoints/openai/config.ts:93-97](), [packages/api/src/endpoints/openai/config.spec.ts:37-126](), [packages/api/src/endpoints/openai/llm.ts:154-169](), [packages/api/src/endpoints/openai/llm.spec.ts:146-176](), [packages/data-provider/src/bedrock.ts:61-139](), [packages/api/src/endpoints/anthropic/llm.spec.ts:152-186](), [packages/api/src/endpoints/google/llm.ts:10-111](), [packages/api/src/endpoints/google/llm.ts:133-156]()

---

## LLM Configuration & Parameter Definitions

The underlying configuration maps parameters to definitions used for UI rendering and validation in [packages/data-provider/src/parameterSettings.ts]().

```typescript
export const librechat = {
  modelLabel: {
    key: 'modelLabel',
    label: 'com_endpoint_custom_name',
    labelCode: true,
    type: 'string',
    default: '',
    component: 'input',
    placeholder: 'com_endpoint_openai_custom_name_placeholder',
    placeholderCode: true,
    optionType: 'conversation',
  } as const,
  maxContextTokens: {
    key: 'maxContextTokens',
    label: 'com_endpoint_context_tokens',
    labelCode: true,
    type: 'number',
    component: 'input',
    placeholder: 'com_endpoint_default',
    placeholderCode: true,
    description: 'com_endpoint_context_info',
    descriptionCode: true,
    optionType: 'model',
    columnSpan: 2,
  } as const,
};
```

Sources: [packages/data-provider/src/parameterSettings.ts:100-181]()

---

## Token Maps and Pricing

Token limits and cost calculation parameters are mapped for tracking usage and budgeting conversation turns.

### Token Maps

The `maxTokensMap` data structures in [packages/api/src/utils/tokens.ts:24-75]() define context windows and output limits per model. The helper `getModelMaxTokens` utilizes `findMatchingPattern` to resolve model variants using longest-substring matching [packages/api/src/utils/tokens.ts:8-22]().

### Pricing

Pricing rates per 1M tokens are defined in `tokenValues` [packages/data-schemas/src/methods/tx.ts:123-140]() and Bedrock-specific tables in `bedrockValues` [packages/data-schemas/src/methods/tx.ts:32-117](). The `getValueKey` method resolves canonical pricing keys across aliases [packages/data-schemas/src/methods/tx.spec.ts:19-151]().

```mermaid
graph TD
    ModelName["Input Model Name"] --> MatchModelName["matchModelName(model, endpoint)"]
    MatchModelName --> CanonicalKey["Canonical Model Key"]
    CanonicalKey --> FindPatternTokens["findMatchingPattern(maxTokensMap)"]
    CanonicalKey --> FindPatternPricing["findMatchingPattern(tokenValues)"]
    FindPatternTokens --> MaxTokens["Max Context & Output Tokens"]
    FindPatternPricing --> Rates["Prompt & Completion Rates"]
    MaxTokens & Rates --> CostCalculation["Usage & Cost Calculation Pipeline"]
```
**Diagram: Token and Pricing Data Flow**  
Sources: [packages/api/src/utils/tokens.ts:8-75](), [packages/api/src/utils/tokens.spec.js:7](), [packages/data-schemas/src/methods/tx.ts:32-140](), [packages/data-schemas/src/methods/tx.spec.ts:19-151]()

---

# Page: Streaming & Generation Jobs

# Streaming & Generation Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/agents/__tests__/request.partialDisconnect.spec.js](api/server/controllers/agents/__tests__/request.partialDisconnect.spec.js)
- [api/server/controllers/agents/__tests__/request.resumeMetadata.spec.js](api/server/controllers/agents/__tests__/request.resumeMetadata.spec.js)
- [api/server/controllers/agents/__tests__/resume.spec.js](api/server/controllers/agents/__tests__/resume.spec.js)
- [api/server/controllers/agents/request.js](api/server/controllers/agents/request.js)
- [api/server/controllers/agents/resume.js](api/server/controllers/agents/resume.js)
- [api/server/controllers/assistants/chat.contentFilter.spec.js](api/server/controllers/assistants/chat.contentFilter.spec.js)
- [api/server/controllers/assistants/chatV1.js](api/server/controllers/assistants/chatV1.js)
- [api/server/controllers/assistants/chatV2.js](api/server/controllers/assistants/chatV2.js)
- [api/server/middleware/abortMiddleware.js](api/server/middleware/abortMiddleware.js)
- [api/server/middleware/abortMiddleware.spec.js](api/server/middleware/abortMiddleware.spec.js)
- [api/server/middleware/assistants/run.js](api/server/middleware/assistants/run.js)
- [api/server/routes/agents/__tests__/abort.spec.js](api/server/routes/agents/__tests__/abort.spec.js)
- [api/server/routes/agents/__tests__/idempotencyLimiter.spec.js](api/server/routes/agents/__tests__/idempotencyLimiter.spec.js)
- [api/server/routes/agents/index.js](api/server/routes/agents/index.js)
- [api/server/routes/assistants/chatV1.js](api/server/routes/assistants/chatV1.js)
- [api/server/routes/assistants/chatV2.js](api/server/routes/assistants/chatV2.js)
- [api/server/routes/assistants/contentFilter.spec.js](api/server/routes/assistants/contentFilter.spec.js)
- [api/server/services/Runs/StreamRunManager.js](api/server/services/Runs/StreamRunManager.js)
- [api/server/services/Runs/StreamRunManager.spec.js](api/server/services/Runs/StreamRunManager.spec.js)
- [api/server/services/Threads/manage.js](api/server/services/Threads/manage.js)
- [packages/api/src/agents/compaction.spec.ts](packages/api/src/agents/compaction.spec.ts)
- [packages/api/src/agents/compaction.ts](packages/api/src/agents/compaction.ts)
- [packages/api/src/assistants/index.ts](packages/api/src/assistants/index.ts)
- [packages/api/src/stream/ApprovalLifecycle.ts](packages/api/src/stream/ApprovalLifecycle.ts)
- [packages/api/src/stream/GenerationJobManager.ts](packages/api/src/stream/GenerationJobManager.ts)
- [packages/api/src/stream/__tests__/GenerationJobManager.stream_integration.spec.ts](packages/api/src/stream/__tests__/GenerationJobManager.stream_integration.spec.ts)
- [packages/api/src/stream/__tests__/RedisEventTransport.spec.ts](packages/api/src/stream/__tests__/RedisEventTransport.spec.ts)
- [packages/api/src/stream/__tests__/RedisEventTransport.stream_integration.spec.ts](packages/api/src/stream/__tests__/RedisEventTransport.stream_integration.spec.ts)
- [packages/api/src/stream/__tests__/RedisJobStore.spec.ts](packages/api/src/stream/__tests__/RedisJobStore.spec.ts)
- [packages/api/src/stream/__tests__/RedisJobStore.stream_integration.spec.ts](packages/api/src/stream/__tests__/RedisJobStore.stream_integration.spec.ts)
- [packages/api/src/stream/__tests__/collectedUsage.spec.ts](packages/api/src/stream/__tests__/collectedUsage.spec.ts)
- [packages/api/src/stream/__tests__/helpers/publisher.ts](packages/api/src/stream/__tests__/helpers/publisher.ts)
- [packages/api/src/stream/__tests__/idempotencyClaim.spec.ts](packages/api/src/stream/__tests__/idempotencyClaim.spec.ts)
- [packages/api/src/stream/__tests__/initialRecovery.stream_integration.spec.ts](packages/api/src/stream/__tests__/initialRecovery.stream_integration.spec.ts)
- [packages/api/src/stream/__tests__/pendingAction.spec.ts](packages/api/src/stream/__tests__/pendingAction.spec.ts)
- [packages/api/src/stream/__tests__/reconnect-reorder-desync.stream_integration.spec.ts](packages/api/src/stream/__tests__/reconnect-reorder-desync.stream_integration.spec.ts)
- [packages/api/src/stream/__tests__/staleJobReaping.spec.ts](packages/api/src/stream/__tests__/staleJobReaping.spec.ts)
- [packages/api/src/stream/__tests__/startup.spec.ts](packages/api/src/stream/__tests__/startup.spec.ts)
- [packages/api/src/stream/implementations/InMemoryEventTransport.ts](packages/api/src/stream/implementations/InMemoryEventTransport.ts)
- [packages/api/src/stream/implementations/InMemoryJobStore.ts](packages/api/src/stream/implementations/InMemoryJobStore.ts)
- [packages/api/src/stream/implementations/RedisEventTransport.ts](packages/api/src/stream/implementations/RedisEventTransport.ts)
- [packages/api/src/stream/implementations/RedisJobStore.ts](packages/api/src/stream/implementations/RedisJobStore.ts)
- [packages/api/src/stream/index.ts](packages/api/src/stream/index.ts)
- [packages/api/src/stream/interfaces/IJobStore.ts](packages/api/src/stream/interfaces/IJobStore.ts)
- [packages/api/src/stream/metadata.ts](packages/api/src/stream/metadata.ts)
- [packages/api/src/types/stream.ts](packages/api/src/types/stream.ts)

</details>



This section covers the detailed implementation of the streaming and generation job system within LibreChat's backend API server. It specifically focuses on the components responsible for managing generation jobs (`GenerationJobManager`), the underlying job stores (`RedisJobStore`, `InMemoryJobStore`), event transport mechanisms (`RedisEventTransport`, `InMemoryEventTransport`), resumable Server-Sent Events (SSE), and assistants/agents streaming interactions. These systems enable efficient, consistent, and scalable streaming of generation data, state synchronization, and recovery in the face of network or server interruptions.

Sources: `packages/api/src/stream/GenerationJobManager.ts:1-157`

---

## Purpose and Scope

LibreChat processes interactive text generation and LLM orchestration requests asynchronously with streaming support: clients consume event streams while the generation occurs. This page explains how:

- **Generation jobs** are created (`createJob`), updated (`updateJob`), and stored reliably across multiple replicas.
- Job data and events are persisted and transmitted utilizing robust storage interfaces (`SerializableJobData`, `IJobStoreV2`).
- Event transport uses Redis or in-memory pub/sub with sequence guarantees (`stream:{streamId}:events`).
- Streaming via SSE supports resumable client reconnects and protocol negotiation (`GenerationProtocolVersion`).
- Agents and Assistants APIs implement streaming endpoints using these primitives.

Detailed class definitions, interaction protocols, and reliability mechanisms are described for engineers implementing, extending, or debugging the streaming pipeline.

Sources: `packages/api/src/stream/interfaces/IJobStore.ts:1-162`, `packages/api/src/stream/GenerationJobManager.ts:1-157`

---

## 1. GenerationJobManager: Central Orchestrator

`GenerationJobManager` is the core singleton service that orchestrates generation job lifecycle, client event streaming, and state synchronization.

- Supports **configuration** with different job stores (`InMemoryJobStore` or `RedisJobStore`) and event transports (`InMemoryEventTransport` or `RedisEventTransport`).
- Manages **job creation**, updates, state transitions, tidying of completed jobs, and recovery.
- Offers a **subscribe API** for SSE clients to join ongoing event streams with resumable sync and chunk replay.
- Tracks and enforces **protocol versions** (`GenerationProtocolVersion`) and idempotency claims (`IdempotencyClaimResult`) for safe reconnections.
- Coordinates early buffer overflow recovery, human-in-the-loop (HITL) pauses, tool approvals, and steering events (`SteerQueueItem`).

Key facilities:
- Gateways for job creation and updates to the underlying job store interface (`IJobStoreV2`).
- Buffered event emission with receipt tracking for backpressure and ordering (`MAX_OUTSTANDING_COALESCED_RECEIPTS` in `packages/api/src/stream/GenerationJobManager.ts:109`).
- State reconciliation to ensure subscribers see consistent event histories.
- Metrics recording hooks for observability (`recordGenerationJob`, `setGenerationJobsInFlight` in `packages/api/src/stream/GenerationJobManager.ts:60-66`).

Sources: `packages/api/src/stream/GenerationJobManager.ts:1-157`, `packages/api/src/stream/interfaces/IJobStore.ts:1-162`

### Core Class & Methods Overview

- `configure(options)`: Assigns the job store and event transport implementations.
- `createJob(streamId, userId, conversationId?, options)`: Creates a generation job record.
- `getJob(streamId)`, `updateJob(streamId, patch)`: Retrieve and mutate job data atomically.
- `subscribe(streamId, callback, opts)`: Subscribe to generation events for SSE streaming.
- `emitChunk(streamId, event, generationId?)`: Publish chunk/delta events.
- `emitDone(streamId, event, generationId?)`: Publish terminal/done events.
- Recovery methods for early buffer overflow and stale job cleanup.

Sources: `packages/api/src/stream/GenerationJobManager.ts:1-157`

### Data Flow

1. Client submits a generation request to the server endpoint (`api/server/routes/agents/index.js:1-188`) or `api/server/controllers/agents/request.js:1-205`).
2. `GenerationJobManager.createJob()` creates a job entry with status `running` (`JobStatus` in `packages/api/src/stream/interfaces/IJobStore.ts:103`).
3. The generation run emits step events, deltas, reasoning, messages, and terminal events.
4. `GenerationJobManager.emitChunk()` transmits these events to subscribers via the configured event transport (`RedisEventTransport`).
5. Subscribers receive ordered messages synchronized via sequence IDs.
6. On completion or abort, `emitDone()` sends terminal signals and triggers cleanup / retention policies.

Sources: `packages/api/src/stream/GenerationJobManager.ts:1-157`, `api/server/routes/agents/index.js:1-188`, `api/server/controllers/agents/request.js:1-205`, `packages/api/src/stream/interfaces/IJobStore.ts:103`

### Diagram: GenerationJobManager & Streaming Architecture

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace
    A["User Client"]
    B["Assistants API Client"]
  end

  subgraph CodeEntitySpace
    GJM["GenerationJobManager<br/><small>packages/api/src/stream/GenerationJobManager.ts</small>"]
    JStoreRedis["RedisJobStore<br/><small>packages/api/src/stream/implementations/RedisJobStore.ts</small>"]
    ETransportRedis["RedisEventTransport<br/><small>packages/api/src/stream/implementations/RedisEventTransport.ts</small>"]
    SSEEndpoint["GET /chat/stream/:streamId<br/><small>api/server/routes/agents/index.js:185-188</small>"]
    AssistantsAPIRouteV1["POST /assistants/chat/<br/><small>api/server/controllers/assistants/chatV1.js</small>"]
    AssistantsAPIRouteV2["POST /assistants/v2/chat/<br/><small>api/server/controllers/assistants/chatV2.js</small>"]
    AgentRequestController["POST /agents/chat<br/><small>api/server/controllers/agents/request.js</small>"]
  end

  A --> SSEEndpoint
  SSEEndpoint -->|"stream requests"| GJM

  AgentRequestController --> GJM
  AssistantsAPIRouteV1 --> GJM
  AssistantsAPIRouteV2 --> GJM
  GJM -->|"store job data"| JStoreRedis
  GJM -->|"publish events"| ETransportRedis
  ETransportRedis -->|"Redis pub/sub"| JStoreRedis

  SSEEndpoint -->|"subscribe to events"| ETransportRedis
```

Sources: `packages/api/src/stream/GenerationJobManager.ts:1-157`, `packages/api/src/stream/implementations/RedisJobStore.ts:1-176`, `packages/api/src/stream/implementations/RedisEventTransport.ts:1-163`, `api/server/routes/agents/index.js:1-188`, `api/server/controllers/agents/request.js:1-205`, `api/server/controllers/assistants/chatV1.js:1-202`, `api/server/controllers/assistants/chatV2.js`

---

## 2. Job Stores: Redis and In-Memory Implementations

### 2.1 Overview

Generation job state persistence abstracts over store implementations adhering to interfaces defined in `IJobStore` and `IJobStoreV2` (`packages/api/src/stream/interfaces/IJobStore.ts:29`).

- **RedisJobStore** offers robust scaling and replication leveraging Redis hashes and Lua scripts (`JOB_CAS_LUA` in `packages/api/src/stream/implementations/RedisJobStore.ts:154-176`).
- **InMemoryJobStore** offers ephemeral local process storage, used mainly in development or single-instance modes (`packages/api/src/stream/implementations/InMemoryJobStore.ts`).

Both implement atomic job state transitions, work queues (steers), pause/approval persistence, and TTL-based cleanup.

Sources: `packages/api/src/stream/interfaces/IJobStore.ts:29`, `packages/api/src/stream/implementations/RedisJobStore.ts:1-176`, `packages/api/src/stream/implementations/InMemoryJobStore.ts`

### 2.2 RedisJobStore

- Implements atomic operations via Redis Lua scripts (`JOB_CAS_LUA` in `packages/api/src/stream/implementations/RedisJobStore.ts:154-176`).
- Stores job metadata in Redis hashes keyed by `stream:{streamId}:job` (`packages/api/src/stream/implementations/RedisEventTransport.ts:39`).
- Maintains event sequence counters and eviction timers.
- Supports **idempotency leasing** (`IdempotencyClaimValue` in `packages/api/src/stream/interfaces/IJobStore.ts:33`) for safely replacing or resuming jobs (`IDEMPOTENCY_TTL_SECONDS` in `packages/api/src/stream/GenerationJobManager.ts:142`).
- Handles pending human approvals and steer queues with separate Redis structures.
- Supports terminal event retention until providers drain (`PROVIDER_DRAIN_TIMEOUT_MS` in `packages/api/src/stream/interfaces/IJobStore.ts:94`).
- Coordinates generation epochs to avoid stale event processing.

Functions like `createJob`, `updateJob`, `transitionStatus` and steer queue operations are all backed by Redis structures and use atomic scripts to prevent race conditions and stale updates. Redis keys and channels use key tags like `{streamId}` to ensure clustered Redis slot affinity.

Sources: `packages/api/src/stream/implementations/RedisJobStore.ts:1-176`, `packages/api/src/stream/interfaces/IJobStore.ts:1-162`, `packages/api/src/stream/GenerationJobManager.ts:142`, `packages/api/src/stream/implementations/RedisEventTransport.ts:39`

### 2.3 InMemoryJobStore

- Simple object and event map in memory for job data (`packages/api/src/stream/implementations/InMemoryJobStore.ts`).
- Used for local development or testing.
- Simulates all Redis store interfaces but has no persistence or cross-instance recovery.

Sources: `packages/api/src/stream/implementations/InMemoryJobStore.ts`

### Diagram: Job Store Layering and Storage Architecture

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace
    UserSubmission["User Chat Submission"]
  end

  subgraph CodeEntitySpace
    JStore["IJobStore Interface<br/><small>packages/api/src/stream/interfaces/IJobStore.ts</small>"]
    JStoreRedis["RedisJobStore<br/><small>packages/api/src/stream/implementations/RedisJobStore.ts</small>"]
    JStoreMem["InMemoryJobStore<br/><small>packages/api/src/stream/implementations/InMemoryJobStore.ts</small>"]
    RedisLua["JOB_CAS_LUA<br/><small>packages/api/src/stream/implementations/RedisJobStore.ts:154-176</small>"]
    RedisServer["Redis Server / Cluster<br/><small>stream:{streamId}:job</small>"]
  end

  UserSubmission --> JStore
  JStore --> JStoreRedis
  JStore --> JStoreMem
  JStoreRedis --> RedisLua
  RedisLua --> RedisServer
```

Sources: `packages/api/src/stream/interfaces/IJobStore.ts:1-162`, `packages/api/src/stream/implementations/RedisJobStore.ts:1-176`, `packages/api/src/stream/implementations/InMemoryJobStore.ts`

---

## 3. Event Transport: Redis & In-Memory Pub/Sub

### 3.1 Overview

To stream generation events such as token deltas, status updates, and terminal signals to clients, the system uses an **event transport abstraction** implementing `IEventTransport` (`packages/api/src/stream/interfaces/IJobStore.ts:27`).

- **RedisEventTransport** uses Redis Pub/Sub channels (`stream:{streamId}:events` in `packages/api/src/stream/implementations/RedisEventTransport.ts:25`) keyed by streamId.
- **InMemoryEventTransport** uses in-process event emitters (`packages/api/src/stream/implementations/InMemoryEventTransport.ts`).
- Both ensure sequencing and ordering of events.
- Support event coalescing to reduce message overhead (`MAX_COALESCED_BYTES` in `packages/api/src/stream/internal/coalescing.ts`).

Events include incremental chunks and control messages like aborts or preempts (`PreemptMessage` in `packages/api/src/stream/interfaces/IJobStore.ts:33`).

Sources: `packages/api/src/stream/implementations/RedisEventTransport.ts:1-163`, `packages/api/src/stream/interfaces/IJobStore.ts:1-162`, `packages/api/src/stream/internal/coalescing.ts`, `packages/api/src/stream/implementations/InMemoryEventTransport.ts`

### 3.2 RedisEventTransport Details

- Manages sequence counters in Redis (`stream:{streamId}:seq` in `packages/api/src/stream/implementations/RedisEventTransport.ts:34`).
- Publishes events atomically with sequences using Lua scripts (`PUBLISH_REPLAY_LUA` in `packages/api/src/stream/internal/replay.ts`).
- Listeners handle out-of-order Redis Cluster message delivery with reorder buffers (`ReorderBuffer` in `packages/api/src/stream/implementations/RedisEventTransport.ts:102-112`).
- Includes mechanisms for abort signals and subscriber demand tracking (`stream:{streamId}:demand` in `packages/api/src/stream/implementations/RedisEventTransport.ts:43`).
- Supports subscriber fences to coordinate multi-client streams.

Sources: `packages/api/src/stream/implementations/RedisEventTransport.ts:1-163`, `packages/api/src/stream/internal/replay.ts`

### Diagram: Event Transport Components and Redis Keyspace

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace
    ClientStream["Streaming SSE Consumer"]
  end

  subgraph CodeEntitySpace
    EventTransport["IEventTransport Interface<br/><small>packages/api/src/stream/interfaces/IJobStore.ts:27</small>"]
    RedisTransport["RedisEventTransport<br/><small>packages/api/src/stream/implementations/RedisEventTransport.ts</small>"]
    MemTransport["InMemoryEventTransport<br/><small>packages/api/src/stream/implementations/InMemoryEventTransport.ts</small>"]
    RedisPubSub["Redis Pub/Sub Channel<br/><small>stream:{streamId}:events</small>"]
    SeqCounter["Sequence Counter Key<br/><small>stream:{streamId}:seq</small>"]
  end

  ClientStream --> EventTransport
  EventTransport --> RedisTransport
  EventTransport --> MemTransport
  RedisTransport --> RedisPubSub
  RedisTransport --> SeqCounter
```

Sources: `packages/api/src/stream/implementations/RedisEventTransport.ts:1-163`, `packages/api/src/stream/interfaces/IJobStore.ts:1-162`, `packages/api/src/stream/implementations/InMemoryEventTransport.ts`

---

## 4. Resumable SSE Streaming in the Client & Server

### 4.1 SSE Endpoint

The API exposes a **Server-Sent Events (SSE)** endpoint to subscribe to ongoing generation jobs:

- `GET /chat/stream/:streamId` (defined in `api/server/routes/agents/index.js:185-188`)
- Supports a `resume` query parameter to indicate reconnections, sending a sync event to catch up missed data.
- Negotiates protocol versions (`GenerationProtocolVersion` in `packages/api/src/stream/interfaces/IJobStore.ts:107`) for backward compatibility (`negotiateRequestGenerationProtocol` in `api/server/routes/agents/index.js:94-96`).
- Authorizes clients to ensure access control (`hasTenantMismatch` in `api/server/routes/agents/index.js:87-89`).
- Uses the `GenerationJobManager.subscribe` method to connect client handlers to the event streams.
- Emits all generation updates, including progressive deltas, approvals, usage events, and terminal signals.

Sources: `api/server/routes/agents/index.js:1-188`, `packages/api/src/stream/GenerationJobManager.ts:1-157`, `packages/api/src/stream/interfaces/IJobStore.ts:107`

### 4.2 Client-side Streaming Hook

- Manages connection lifecycle to the SSE endpoint.
- Handles multiple event types: attachments, final events, message deltas, usage stats, approval actions, and flush control.
- Processes events and updates state atoms to keep the UI in sync.
- Supports abort/stop button state and balance re-fetching for usage tracking.
- Implements buffering, cancellation, and cleanup to maintain UI correctness during streaming.
- The `packages/chat/src/core/resumable/host.ts` defines the `SubscriptionHost` interface and related types for client-side resumable streaming.

Sources: `packages/chat/src/core/resumable/host.ts`, `api/server/routes/agents/index.js:1-188`, `client/src/hooks/SSE/useContentHandler.ts`

### Diagram: Streaming Event Flow from Server to Client

```mermaid
sequenceDiagram
  participant C as Client (SSE Hook)
  participant API as API Server ("GET /chat/stream/:streamId")
  participant GJM as GenerationJobManager
  participant ETrans as RedisEventTransport

  C->>API: "Initiate SSE connection with streamId"
  API->>GJM: "Subscribe client to event stream"
  GJM->>ETrans: "Register event subscribers"
  ETrans--)GJM: "Publish generation events"
  GJM--)API: "Forward ordered event stream"
  API--)C: "Server-Sent Events stream (JSON events)"
  C->>C: "Handle events: message, delta, approval, usage, final"
```

Sources: `api/server/routes/agents/index.js:1-188`, `packages/api/src/stream/GenerationJobManager.ts:1-157`, `packages/api/src/stream/implementations/RedisEventTransport.ts:1-163`

---

## 5. Agents & Assistants Streaming Execution

The agents and assistants subsystems integrate tightly with `GenerationJobManager` and protocol handlers (`api/server/controllers/agents/request.js:1-123`, `api/server/controllers/agents/resume.js:1-122`):

- Processes chat messages by creating runs using OpenAI-compatible clients or agent graphs (`StandardGraph` in `packages/api/src/stream/GenerationJobManager.ts:21`).
- Emits protocol headers (`GENERATION_PROTOCOL_HEADER` in `api/server/controllers/agents/request.js:114`) and versioned responses (`sendGenerationJson` in `api/server/controllers/agents/request.js:118-125`).
- Interacts with generation jobs to maintain conversation state, checkpoints, and metadata (`checkpointNamespace` in `packages/api/src/stream/interfaces/IJobStore.ts:124`).
- Emits SSE events that align with the streaming primitives in `GenerationJobManager`.
- Manages error handling, file uploads, usage recording, and balance management.

Sources: `api/server/controllers/agents/request.js:1-205`, `api/server/controllers/agents/resume.js:1-204`, `packages/api/src/stream/GenerationJobManager.ts:1-157`, `packages/api/src/stream/interfaces/IJobStore.ts:124`

---

# Summary Table

| Component | Description | Key Files |
|---|---|---|
| `GenerationJobManager` | Core manager of job lifecycle, streaming events, and recovery | `packages/api/src/stream/GenerationJobManager.ts` |
| `RedisJobStore` | Scalable Redis-backed persistent job store using Lua scripts | `packages/api/src/stream/implementations/RedisJobStore.ts` |
| `InMemoryJobStore` | Simple ephemeral in-memory store for development | `packages/api/src/stream/implementations/InMemoryJobStore.ts` |
| `RedisEventTransport` | Redis pub/sub event transport with strict sequencing | `packages/api/src/stream/implementations/RedisEventTransport.ts` |
| `InMemoryEventTransport` | In-process event bus transport | `packages/api/src/stream/implementations/InMemoryEventTransport.ts` |
| SSE Streaming Endpoint | Express router serving resumable SSE streams | `api/server/routes/agents/index.js` |
| Agent Request Controller | Manages execution kickoff and generation job creation | `api/server/controllers/agents/request.js` |
| Agent Resume Controller | Handles approval recovery, steering, and checkpoint cleanup | `api/server/controllers/agents/resume.js` |

Sources: `packages/api/src/stream/GenerationJobManager.ts:1-157`, `packages/api/src/stream/implementations/RedisJobStore.ts:1-176`, `packages/api/src/stream/implementations/InMemoryJobStore.ts`, `packages/api/src/stream/implementations/RedisEventTransport.ts:1-163`, `packages/api/src/stream/implementations/InMemoryEventTransport.ts`, `api/server/routes/agents/index.js:1-188`, `api/server/controllers/agents/request.js:1-205`, `api/server/controllers/agents/resume.js:1-204`

---

# References

- `packages/api/src/stream/GenerationJobManager.ts`
- `packages/api/src/stream/interfaces/IJobStore.ts`
- `packages/api/src/stream/implementations/RedisJobStore.ts`
- `packages/api/src/stream/implementations/InMemoryJobStore.ts`
- `packages/api/src/stream/implementations/RedisEventTransport.ts`
- `packages/api/src/stream/implementations/InMemoryEventTransport.ts`
- `api/server/routes/agents/index.js`
- `api/server/controllers/agents/request.js`
- `api/server/controllers/agents/resume.js`
- `packages/chat/src/core/resumable/host.ts`
- `client/src/hooks/SSE/useContentHandler.ts`

---

# Page: MCP (Model Context Protocol) Integration

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/mcp.js](api/server/controllers/mcp.js)
- [api/server/routes/__tests__/mcp.spec.js](api/server/routes/__tests__/mcp.spec.js)
- [api/server/routes/mcp.js](api/server/routes/mcp.js)
- [api/server/services/MCP.js](api/server/services/MCP.js)
- [api/server/services/MCP.spec.js](api/server/services/MCP.spec.js)
- [api/server/services/Tools/mcp.js](api/server/services/Tools/mcp.js)
- [api/server/services/Tools/mcp.spec.js](api/server/services/Tools/mcp.spec.js)
- [packages/api/src/auth/domain.spec.ts](packages/api/src/auth/domain.spec.ts)
- [packages/api/src/auth/domain.ts](packages/api/src/auth/domain.ts)
- [packages/api/src/mcp/MCPConnectionFactory.ts](packages/api/src/mcp/MCPConnectionFactory.ts)
- [packages/api/src/mcp/MCPManager.ts](packages/api/src/mcp/MCPManager.ts)
- [packages/api/src/mcp/UserConnectionManager.ts](packages/api/src/mcp/UserConnectionManager.ts)
- [packages/api/src/mcp/__tests__/MCPConnection.test.ts](packages/api/src/mcp/__tests__/MCPConnection.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts](packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts)
- [packages/api/src/mcp/__tests__/MCPManager.test.ts](packages/api/src/mcp/__tests__/MCPManager.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts)
- [packages/api/src/mcp/__tests__/dbSourced.integration.test.ts](packages/api/src/mcp/__tests__/dbSourced.integration.test.ts)
- [packages/api/src/mcp/__tests__/handler.test.ts](packages/api/src/mcp/__tests__/handler.test.ts)
- [packages/api/src/mcp/authorization.spec.ts](packages/api/src/mcp/authorization.spec.ts)
- [packages/api/src/mcp/authorization.ts](packages/api/src/mcp/authorization.ts)
- [packages/api/src/mcp/catalog/recovery.spec.ts](packages/api/src/mcp/catalog/recovery.spec.ts)
- [packages/api/src/mcp/catalog/recovery.ts](packages/api/src/mcp/catalog/recovery.ts)
- [packages/api/src/mcp/connection.ts](packages/api/src/mcp/connection.ts)
- [packages/api/src/mcp/errors.ts](packages/api/src/mcp/errors.ts)
- [packages/api/src/mcp/mcpConfig.ts](packages/api/src/mcp/mcpConfig.ts)
- [packages/api/src/mcp/oauth/handler.ts](packages/api/src/mcp/oauth/handler.ts)
- [packages/api/src/mcp/oauth/tokens.ts](packages/api/src/mcp/oauth/tokens.ts)
- [packages/api/src/mcp/oauth/types.ts](packages/api/src/mcp/oauth/types.ts)
- [packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts](packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts)
- [packages/api/src/mcp/types/index.ts](packages/api/src/mcp/types/index.ts)
- [packages/data-provider/specs/mcp.spec.ts](packages/data-provider/specs/mcp.spec.ts)
- [packages/data-provider/src/mcp.ts](packages/data-provider/src/mcp.ts)

</details>



The Model Context Protocol (MCP) in LibreChat provides a standardized architecture to integrate external model servers, transport layers, and associated tools. This page provides a high-level overview of how MCP servers are managed, how connections and transport handlers are established, the OAuth and credential mechanisms involved, and how MCP components are exposed in the user interface.

For deep technical details, refer to the child pages:
- [MCP Manager, Registry & Connections](#4.1)
- [MCP OAuth & Credential Flows](#4.2)
- [MCP in the Client UI](#4.3)

---

## MCP Manager, Registry & Connections

The core of the backend integration relies on `MCPManager` [packages/api/src/mcp/MCPManager.ts:139-143](), which extends `UserConnectionManager` [packages/api/src/mcp/UserConnectionManager.ts]() to coordinate both application-level and user-specific connections. Server definitions are parsed and resolved via `MCPServersRegistry` [packages/api/src/mcp/registry/MCPServersRegistry.ts](), supporting static configurations from `librechat.yaml` as well as dynamic database-backed server instances.

When connections are required, `MCPConnectionFactory` [packages/api/src/mcp/MCPConnectionFactory.ts:91-95]() handles transport setup, initialization timeouts, capabilities negotiation, SSRF protections, and retry logic. The underlying transport is encapsulated by `MCPConnection` [packages/api/src/mcp/connection.ts](), which manages protocol communication (Stdio, SSE, WebSocket, or Streamable HTTP) and tool discovery.

For details, see [MCP Manager, Registry & Connections](#4.1).

### MCP Server Management and Connection Architecture

```mermaid
graph TD
    YAML["librechat.yaml / Admin Config"] --> Registry["MCPServersRegistry"]
    Registry --> Manager["MCPManager [packages/api/src/mcp/MCPManager.ts]"]
    Manager --> Factory["MCPConnectionFactory [packages/api/src/mcp/MCPConnectionFactory.ts]"]
    Factory --> Conn["MCPConnection [packages/api/src/mcp/connection.ts]"]
    Conn --> Server["External MCP Server"]
    Server --> Conn
    Conn --> Manager
```
Sources:
- [packages/api/src/mcp/MCPManager.ts:139-143]()
- [packages/api/src/mcp/MCPConnectionFactory.ts:91-95]()
- [packages/api/src/mcp/connection.ts]()
- [packages/api/src/mcp/UserConnectionManager.ts]()
- [packages/api/src/mcp/registry/MCPServersRegistry.ts]()

---

## MCP OAuth & Credential Flows

When MCP servers enforce authentication, `MCPOAuthHandler` [packages/api/src/mcp/oauth/handler.ts:67-68]() orchestrates discovery, client registration, and authorization code exchanges. Retrieved credentials and tokens are securely managed through `MCPTokenStorage` [packages/api/src/mcp/oauth/tokens.ts](), supporting automated silent token refreshes and On-Behalf-Of (OBO) token exchanges.

Flow state transitions and anti-CSRF protections are maintained using the application flow manager infrastructure, ensuring safe callback handling and credential binding across requests.

For details, see [MCP OAuth & Credential Flows](#4.2).

### OAuth Authentication and Credential Flow Architecture

```mermaid
graph TD
    Req["Tool Execution Request"] --> Manager["MCPManager [packages/api/src/mcp/MCPManager.ts]"]
    Manager --> Factory["MCPConnectionFactory [packages/api/src/mcp/MCPConnectionFactory.ts]"]
    Factory --> Handler["MCPOAuthHandler [packages/api/src/mcp/oauth/handler.ts]"]
    Handler --> Storage["MCPTokenStorage [packages/api/src/mcp/oauth/tokens.ts]"]
    Storage --> Factory
    Factory --> Conn["MCPConnection [packages/api/src/mcp/connection.ts]"]
```
Sources:
- [packages/api/src/mcp/oauth/handler.ts:67-68]()
- [packages/api/src/mcp/MCPConnectionFactory.ts:91-95]()
- [packages/api/src/mcp/oauth/tokens.ts]()
- [packages/api/src/mcp/MCPManager.ts:139-143]()
- [packages/api/src/mcp/connection.ts]()

---

## MCP in the Client UI

Client-side integration exposes server statuses, tool selectors (`MCPSelect`, `ToolsDropdown`), and server builder dialogs through React components and hooks like `useMCPServerManager`.

The frontend communicates with the backend via the `/api/mcp/tools` REST router [api/server/routes/mcp.js:127-129](), fetching normalized tool definitions that are integrated directly into the agent execution loop and plugin controller services [api/server/services/MCP.js]().

For details, see [MCP in the Client UI](#4.3).

### Client UI and API Tool Discovery Integration

```mermaid
graph TD
    UI["Client UI useMCPServerManager"] --> Route["GET /api/mcp/tools [api/server/routes/mcp.js]"]
    Route --> Svc["getMCPTools [api/server/controllers/mcp.js]"]
    Svc --> MCPService["resolveAllMcpConfigs [api/server/services/MCP.js]"]
    MCPService --> Manager["MCPManager [packages/api/src/mcp/MCPManager.ts]"]
```
Sources:
- [api/server/routes/mcp.js:127-129]()
- [api/server/controllers/mcp.js:135-136]()
- [api/server/services/MCP.js:161-163]()
- [packages/api/src/mcp/MCPManager.ts:139-143]()

---

# Page: MCP Manager, Registry & Connections

# MCP Manager, Registry & Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/mcp.js](api/server/controllers/mcp.js)
- [api/server/routes/__tests__/mcp.spec.js](api/server/routes/__tests__/mcp.spec.js)
- [api/server/routes/mcp.js](api/server/routes/mcp.js)
- [api/server/services/MCP.js](api/server/services/MCP.js)
- [api/server/services/MCP.spec.js](api/server/services/MCP.spec.js)
- [api/server/services/Tools/mcp.js](api/server/services/Tools/mcp.js)
- [api/server/services/Tools/mcp.spec.js](api/server/services/Tools/mcp.spec.js)
- [config/flush-cache.js](config/flush-cache.js)
- [packages/api/src/auth/domain.spec.ts](packages/api/src/auth/domain.spec.ts)
- [packages/api/src/auth/domain.ts](packages/api/src/auth/domain.ts)
- [packages/api/src/cache/__tests__/cacheConfig.spec.ts](packages/api/src/cache/__tests__/cacheConfig.spec.ts)
- [packages/api/src/cache/__tests__/cacheFactory/limiterCache.cache_integration.spec.ts](packages/api/src/cache/__tests__/cacheFactory/limiterCache.cache_integration.spec.ts)
- [packages/api/src/cache/__tests__/cacheFactory/sessionCache.cache_integration.spec.ts](packages/api/src/cache/__tests__/cacheFactory/sessionCache.cache_integration.spec.ts)
- [packages/api/src/cache/__tests__/cacheFactory/standardCache.cache_integration.spec.ts](packages/api/src/cache/__tests__/cacheFactory/standardCache.cache_integration.spec.ts)
- [packages/api/src/cache/__tests__/cacheFactory/standardCache.in_memory_memoization.spec.ts](packages/api/src/cache/__tests__/cacheFactory/standardCache.in_memory_memoization.spec.ts)
- [packages/api/src/cache/__tests__/cacheFactory/standardCache.namespace_isolation.spec.ts](packages/api/src/cache/__tests__/cacheFactory/standardCache.namespace_isolation.spec.ts)
- [packages/api/src/cache/__tests__/cacheFactory/standardCache.redis_memoization.spec.ts](packages/api/src/cache/__tests__/cacheFactory/standardCache.redis_memoization.spec.ts)
- [packages/api/src/cache/__tests__/cacheFactory/violationCache.cache_integration.spec.ts](packages/api/src/cache/__tests__/cacheFactory/violationCache.cache_integration.spec.ts)
- [packages/api/src/cache/__tests__/heartbeat.spec.ts](packages/api/src/cache/__tests__/heartbeat.spec.ts)
- [packages/api/src/cache/__tests__/recovery.spec.ts](packages/api/src/cache/__tests__/recovery.spec.ts)
- [packages/api/src/cache/__tests__/redisClients.cache_integration.spec.ts](packages/api/src/cache/__tests__/redisClients.cache_integration.spec.ts)
- [packages/api/src/cache/__tests__/redisUtils.cache_integration.spec.ts](packages/api/src/cache/__tests__/redisUtils.cache_integration.spec.ts)
- [packages/api/src/cache/__tests__/resp.helper.ts](packages/api/src/cache/__tests__/resp.helper.ts)
- [packages/api/src/cache/cacheConfig.ts](packages/api/src/cache/cacheConfig.ts)
- [packages/api/src/cache/cacheFactory.ts](packages/api/src/cache/cacheFactory.ts)
- [packages/api/src/cache/heartbeat.ts](packages/api/src/cache/heartbeat.ts)
- [packages/api/src/cache/recovery.ts](packages/api/src/cache/recovery.ts)
- [packages/api/src/cache/redisClients.tls.spec.ts](packages/api/src/cache/redisClients.tls.spec.ts)
- [packages/api/src/cache/redisClients.ts](packages/api/src/cache/redisClients.ts)
- [packages/api/src/cache/redisUtils.spec.ts](packages/api/src/cache/redisUtils.spec.ts)
- [packages/api/src/cache/redisUtils.ts](packages/api/src/cache/redisUtils.ts)
- [packages/api/src/mcp/MCPConnectionFactory.ts](packages/api/src/mcp/MCPConnectionFactory.ts)
- [packages/api/src/mcp/MCPManager.ts](packages/api/src/mcp/MCPManager.ts)
- [packages/api/src/mcp/UserConnectionManager.ts](packages/api/src/mcp/UserConnectionManager.ts)
- [packages/api/src/mcp/__tests__/MCPConnection.test.ts](packages/api/src/mcp/__tests__/MCPConnection.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts](packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts)
- [packages/api/src/mcp/__tests__/MCPManager.test.ts](packages/api/src/mcp/__tests__/MCPManager.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts)
- [packages/api/src/mcp/__tests__/dbSourced.integration.test.ts](packages/api/src/mcp/__tests__/dbSourced.integration.test.ts)
- [packages/api/src/mcp/__tests__/handler.test.ts](packages/api/src/mcp/__tests__/handler.test.ts)
- [packages/api/src/mcp/authorization.spec.ts](packages/api/src/mcp/authorization.spec.ts)
- [packages/api/src/mcp/authorization.ts](packages/api/src/mcp/authorization.ts)
- [packages/api/src/mcp/catalog/recovery.spec.ts](packages/api/src/mcp/catalog/recovery.spec.ts)
- [packages/api/src/mcp/catalog/recovery.ts](packages/api/src/mcp/catalog/recovery.ts)
- [packages/api/src/mcp/connection.ts](packages/api/src/mcp/connection.ts)
- [packages/api/src/mcp/errors.ts](packages/api/src/mcp/errors.ts)
- [packages/api/src/mcp/headers.ts](packages/api/src/mcp/headers.ts)
- [packages/api/src/mcp/mcpConfig.ts](packages/api/src/mcp/mcpConfig.ts)
- [packages/api/src/mcp/oauth/handler.ts](packages/api/src/mcp/oauth/handler.ts)
- [packages/api/src/mcp/oauth/tokens.ts](packages/api/src/mcp/oauth/tokens.ts)
- [packages/api/src/mcp/oauth/types.ts](packages/api/src/mcp/oauth/types.ts)
- [packages/api/src/mcp/registry/MCPServersInitializer.ts](packages/api/src/mcp/registry/MCPServersInitializer.ts)
- [packages/api/src/mcp/registry/MCPServersRegistry.ts](packages/api/src/mcp/registry/MCPServersRegistry.ts)
- [packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts](packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts)
- [packages/api/src/mcp/registry/__tests__/MCPServersInitializer.cache_integration.spec.ts](packages/api/src/mcp/registry/__tests__/MCPServersInitializer.cache_integration.spec.ts)
- [packages/api/src/mcp/registry/__tests__/MCPServersInitializer.test.ts](packages/api/src/mcp/registry/__tests__/MCPServersInitializer.test.ts)
- [packages/api/src/mcp/registry/__tests__/MCPServersRegistry.cache_integration.spec.ts](packages/api/src/mcp/registry/__tests__/MCPServersRegistry.cache_integration.spec.ts)
- [packages/api/src/mcp/registry/__tests__/MCPServersRegistry.test.ts](packages/api/src/mcp/registry/__tests__/MCPServersRegistry.test.ts)
- [packages/api/src/mcp/registry/__tests__/ServerConfigsDB.test.ts](packages/api/src/mcp/registry/__tests__/ServerConfigsDB.test.ts)
- [packages/api/src/mcp/registry/binding.ts](packages/api/src/mcp/registry/binding.ts)
- [packages/api/src/mcp/registry/cache/RegistryStatusCache.ts](packages/api/src/mcp/registry/cache/RegistryStatusCache.ts)
- [packages/api/src/mcp/registry/cache/__tests__/RegistryStatusCache.cache_integration.spec.ts](packages/api/src/mcp/registry/cache/__tests__/RegistryStatusCache.cache_integration.spec.ts)
- [packages/api/src/mcp/registry/db/ServerConfigsDB.ts](packages/api/src/mcp/registry/db/ServerConfigsDB.ts)
- [packages/api/src/mcp/types/index.ts](packages/api/src/mcp/types/index.ts)
- [packages/api/src/middleware/concurrency.ts](packages/api/src/middleware/concurrency.ts)
- [packages/api/src/stream/createStreamServices.ts](packages/api/src/stream/createStreamServices.ts)
- [packages/data-provider/specs/mcp.spec.ts](packages/data-provider/specs/mcp.spec.ts)
- [packages/data-provider/src/mcp.ts](packages/data-provider/src/mcp.ts)

</details>



This page details the Model Context Protocol (MCP) Manager, the MCP Servers Registry, and the underlying connection mechanisms within LibreChat. It covers how MCP servers are discovered, configured, and connected to, including aspects like OAuth authentication, SSRF protection, and error recovery. The MCP Manager acts as a central orchestrator for managing connections to various MCP servers, facilitating tool discovery and execution.

## MCP Manager (`MCPManager`)

The `MCPManager` [packages/api/src/mcp/MCPManager.ts:139-173]() is the central component for managing MCP server connections and tool execution. It extends `UserConnectionManager` [packages/api/src/mcp/UserConnectionManager.ts:1-120]() to handle both application-level (shared) and user-specific connections.

### Initialization and Lifecycle

The `MCPManager` is a singleton, initialized via factory methods and accessed across services. During initialization, it sets up the `MCPServersInitializer` [packages/api/src/mcp/registry/MCPServersInitializer.ts:1-80]() to load and inspect initial MCP server configurations. Application-level connections are managed by an instance of `ConnectionsRepository` [packages/api/src/mcp/ConnectionsRepository.ts:1-90]().

Diagram: MCP Manager Initialization & Bootstrap Flow
```mermaid
graph TD
    A["LibreChat Startup"] --> B["MCPManager.createInstance()"];
    B --> C["MCPServersInitializer.initialize(configs)"];
    C --> D["Load & Inspect Initial MCP Server Configs"];
    D --> E["Initialize App ConnectionsRepository"];
    E --> F["MCPManager Ready"];
```
Sources: [packages/api/src/mcp/MCPManager.ts:139-173](), [packages/api/src/mcp/registry/MCPServersInitializer.ts:1-80]()

### Connection Management

The `MCPManager` handles both application-wide and user-specific connections.
*   **Application Connections:** Stored in `appConnections`, these are shared across all users.
*   **User Connections:** Stored in user maps, these are specific to a user and are managed with a lifecycle that includes tracking last activity and handling pending connections.

The connection acquisition workflow involves several steps:
1.  **Configuration Resolution:** Retrieves the server configuration from the `MCPServersRegistry` [packages/api/src/mcp/registry/MCPServersRegistry.ts:1-120]().
2.  **SSRF Protection:** Checks if SSRF protection is enabled and validates the server's domain and address against allowlists [packages/api/src/mcp/connection.ts:52-52]().
3.  **OAuth Handling:** Determines if OAuth is required and initiates the OAuth flow if necessary.
4.  **Connection Factory:** Uses `MCPConnectionFactory` [packages/api/src/mcp/MCPConnectionFactory.ts:91-140]() to create or retrieve an `MCPConnection` [packages/api/src/mcp/connection.ts:1-100]().
5.  **Tool Discovery:** Once connected, it discovers tools provided by the MCP server.

Diagram: Connection Acquisition and Resolution Flow
```mermaid
graph TD
    A["getUserConnection(userId, serverName)"] --> B{"Get Server Config from MCPServersRegistry"};
    B --> C{"Check SSRF & Allowlists"};
    C -- "Blocked" --> D["Throw SSRF/Domain Error"];
    C -- "Allowed" --> E{"Determine OAuth Requirement"};
    E -- "OAuth Required" --> F["Initiate OAuth Flow via MCPOAuthHandler"];
    E -- "No OAuth" --> G["Create/Retrieve MCPConnection via MCPConnectionFactory"];
    F --> G;
    G --> H["Discover Tools"];
    H --> I["Return MCPConnection"];
```
Sources: [packages/api/src/mcp/MCPManager.ts:139-173](), [packages/api/src/mcp/MCPConnectionFactory.ts:91-140](), [packages/api/src/mcp/connection.ts:52-52]()

### Tool Discovery and Caching

The `MCPManager` is responsible for discovering tools from connected MCP servers.
*   `getAppToolFunctions` retrieves tools from application-level connections.
*   `getUserToolFunctions` retrieves tools for a specific user.
*   Tools are cached and invalidated when necessary via configuration cache hooks [api/server/services/Config.js:84-88]().

The `loadMCPServerCatalogs` function [api/server/services/Tools/mcp.js:208-209]() fetches tools from MCP servers and manages their caching boundaries.

Diagram: Tool Discovery & Catalog Caching
```mermaid
graph TD
    A["Request Tools"] --> B{"getAppToolFunctions / getUserToolFunctions"};
    B --> C{"Check Cache for Tools"};
    C -- "Cache Hit" --> D["Return Cached Tools"];
    C -- "Cache Miss" --> E["Establish MCPConnection"];
    E --> F["MCPConnection.listTools()"];
    F --> G["Cache Tools"];
    G --> D;
```
Sources: [api/server/services/Config.js:84-88](), [api/server/services/Tools/mcp.js:208-209]()

### Error Recovery

The `MCPManager` implements robust error recovery mechanisms, especially for OAuth-related issues and catalog recovery tracking.
*   `handleOAuthRequired` is called when an OAuth authentication error occurs, attempting silent token refresh or initiating an interactive OAuth flow.
*   The `catalogRecoveryTracker` helps manage the state of server catalog recovery attempts [packages/api/src/mcp/catalog/recovery.ts:1-50]().

Sources: [packages/api/src/mcp/MCPManager.ts:139-173](), [packages/api/src/mcp/catalog/recovery.ts:1-50]()

## MCP Servers Registry (`MCPServersRegistry`)

The `MCPServersRegistry` [packages/api/src/mcp/registry/MCPServersRegistry.ts:1-120]() is responsible for storing, retrieving, and managing MCP server configurations. It acts as a central source of truth for all configured MCP servers, whether they are defined in `librechat.yaml`, through admin overrides, or by users.

### Configuration Sources

The registry supports multiple sources for server configurations, each with different trust levels and capabilities:
*   **`yaml`:** Operator-defined in `librechat.yaml`, fully trusted, initialized at boot time.
*   **`config`:** Admin-defined via Config overrides, fully trusted, lazy initialization.
*   **`user`:** User-provided via the UI, sandboxed (restricted placeholder resolution).
*   **`plugin`:** Contributed by an Agent Plugins package, no placeholder resolution.

The `resolveServerSource` function [packages/api/src/mcp/registry/MCPServersRegistry.ts:84-92]() determines the provenance of a server configuration.

### Data Flow and Caching

The registry uses a multi-layered caching strategy to optimize performance and ensure data consistency:
*   **`ServerConfigsDB` [packages/api/src/mcp/registry/db/ServerConfigsDB.ts:1-50]():** Persists user-defined server configurations in the database.
*   **`ReadThroughAllCache` [packages/api/src/mcp/registry/cache/ReadThroughAllCache.ts:1-50]() and `ReadThroughCache` [packages/api/src/mcp/registry/cache/ReadThroughCache.ts:1-50]():** Provide caching layers for server configurations, with transforms for encryption/decryption and normalization of legacy header maps.
*   **`ServerConfigsCacheFactory` [packages/api/src/mcp/registry/cache/ServerConfigsCacheFactory.ts:1-30]():** Creates and manages the different cache instances.

Diagram: Registry Server Configuration & Cache Flow
```mermaid
graph TD
    A["Request Server Config"] --> B{"MCPServersRegistry.getServerConfig()"};
    B --> C{"Check ReadThroughCache Layer"};
    C -- "Cache Hit" --> D["Return Config (Decrypted & Normalized)"];
    C -- "Cache Miss" --> E{"Retrieve from ServerConfigsDB or YAML"};
    E --> F["MCPServerInspector Inspect & Validate Config"];
    F --> G["Cache Config via ServerConfigsCacheFactory"];
    G --> D;
```
Sources: [packages/api/src/mcp/registry/MCPServersRegistry.ts:1-120](), [packages/api/src/mcp/registry/db/ServerConfigsDB.ts:1-50](), [packages/api/src/mcp/registry/cache/ReadThroughCache.ts:1-50](), [packages/api/src/mcp/registry/cache/ServerConfigsCacheFactory.ts:1-30]()

### SSRF Protection

The `MCPServersRegistry` plays a crucial role in Server-Side Request Forgery (SSRF) protection.
*   `shouldEnableSSRFProtection` determines if SSRF protection is active.
*   `getAllowedDomains` and `getAllowedAddresses` provide lists of allowed domains and IP addresses.
*   `resolveAllowlists` combines these to provide a comprehensive allowlist for connection validation.
*   The `isMCPDomainAllowed` function [packages/api/src/auth/domain.ts:1-50]() performs the actual domain validation.

Sources: [packages/api/src/mcp/registry/MCPServersRegistry.ts:1-120](), [packages/api/src/auth/domain.ts:1-50]()

## MCP Connection Factory (`MCPConnectionFactory`)

The `MCPConnectionFactory` [packages/api/src/mcp/MCPConnectionFactory.ts:91-140]() is responsible for creating and managing `MCPConnection` instances. It handles the complexities of different transport types, OAuth authentication, and connection retries.

### OAuth Handling

A significant part of the `MCPConnectionFactory`'s responsibility is managing OAuth authentication.
*   It uses `MCPOAuthHandler` [packages/api/src/mcp/oauth/handler.ts:67-158]() to initiate and complete OAuth flows.
*   `MCPTokenStorage` [packages/api/src/mcp/oauth/tokens.ts:1-50]() is used to store and retrieve OAuth tokens.
*   `attemptSilentTokenRefresh` tries to refresh tokens without user interaction.
*   It also supports On-Behalf-Of (OBO) token resolution and upstream credential providers.

Diagram: MCP Connection Factory & OAuth Resolution
```mermaid
graph TD
    A["MCPConnectionFactory.create()"] --> B{"Determine Transport Type"};
    B -- "Stdio" --> C["StdioClientTransport"];
    B -- "WebSocket" --> D["WebSocketClientTransport"];
    B -- "SSE" --> E["SSEClientTransport"];
    B -- "Streamable HTTP" --> F["StreamableHTTPClientTransport"];
    C --> G["MCPConnection"];
    D --> G;
    E --> G;
    F --> G;
    G --> H{"Check OAuth Requirement"};
    H -- "OAuth Required" --> I["Attempt Silent Token Refresh via MCPTokenStorage"];
    I -- "Success" --> J["Set OAuth Tokens on MCPConnection"];
    I -- "Failure" --> K["Initiate Interactive OAuth Flow via MCPOAuthHandler"];
    K --> J;
    J --> L["Return Connected MCPConnection"];
    H -- "No OAuth" --> L;
```
Sources: [packages/api/src/mcp/MCPConnectionFactory.ts:91-140](), [packages/api/src/mcp/oauth/handler.ts:67-158](), [packages/api/src/mcp/oauth/tokens.ts:1-50]()

## MCP Connection (`MCPConnection`)

The `MCPConnection` [packages/api/src/mcp/connection.ts:1-100]() class represents an active connection to an MCP server. It wraps the underlying transport mechanism (Stdio, WebSocket, SSE, Streamable HTTP) and provides methods for interacting with the MCP server, such as listing tools and making tool calls.

### Transport Types

The `MCPConnection` supports various transport types, each handled by a specific client transport from the `@modelcontextprotocol/sdk`:
*   **Stdio:** `StdioClientTransport` [packages/api/src/mcp/connection.ts:10-13]() for local process communication.
*   **WebSocket:** `WebSocketClientTransport` [packages/api/src/mcp/connection.ts:8-8]() for persistent, bidirectional communication.
*   **SSE (Server-Sent Events):** `SSEClientTransport` [packages/api/src/mcp/connection.ts:7-7]() for unidirectional streaming from server to client.
*   **Streamable HTTP:** `StreamableHTTPClientTransport` [packages/api/src/mcp/connection.ts:9-9]() for HTTP POST with streaming responses.

Helper functions (`isStdioOptions`, `isWebSocketOptions`, `isSSEOptions`, `isStreamableHTTPOptions`) determine the appropriate transport based on the provided options [packages/api/src/mcp/connection.ts:113-152]().

### Core Functionality & SSRF Protection

*   **`connect()`:** Establishes the connection to the MCP server.
*   **`listTools()`:** Retrieves the list of tools available from the connected server.
*   **`callTool()`:** Executes a specific tool on the MCP server.
*   **SSRF Protection:** Uses `createSSRFSafeUndiciConnect` [packages/api/src/mcp/connection.ts:52-52]() and `resolveHostnameSSRF` [packages/api/src/mcp/connection.ts:52-52]() to prevent SSRF attacks during HTTP and SSE/Streamable HTTP requests.

Diagram: MCPConnection Architecture & Transport Bindings
```mermaid
classDiagram
    class MCPConnection {
        +connect(): Promise<void>
        +listTools(): Promise<MCPToolListResponse>
        +callTool(toolName: string, args: object): Promise<MCPToolCallResponse>
        -transport: Transport
        -oauthTokens: MCPOAuthTokens
        -dispatcher: Dispatcher
        -fetch: FetchLike
    }

    class StdioClientTransport {
        +constructor(options: StdioOptions)
    }
    class WebSocketClientTransport {
        +constructor(options: WebSocketOptions)
    }
    class SSEClientTransport {
        +constructor(options: SSEOptions)
    }
    class StreamableHTTPClientTransport {
        +constructor(options: StreamableHTTPOptions)
    }

    class MCPOAuthTokens {
        +accessToken: string
        +refreshToken: string
        +expiresAt: number
    }

    MCPConnection "1" *-- "1" Transport: uses
    StdioClientTransport --|> Transport
    WebSocketClientTransport --|> Transport
    SSEClientTransport --|> Transport
    StreamableHTTPClientTransport --|> Transport
    MCPConnection "1" *-- "0..1" MCPOAuthTokens: holds
```
Sources: [packages/api/src/mcp/connection.ts:1-152](), [packages/api/src/mcp/connection.ts:52-52]()

---

# Page: MCP OAuth & Credential Flows

# MCP OAuth & Credential Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/config/index.js](api/config/index.js)
- [api/server/controllers/UserController.js](api/server/controllers/UserController.js)
- [api/server/controllers/UserController.spec.js](api/server/controllers/UserController.spec.js)
- [api/server/controllers/__tests__/UserController.mcpOAuth.spec.js](api/server/controllers/__tests__/UserController.mcpOAuth.spec.js)
- [api/server/controllers/__tests__/deleteUser.spec.js](api/server/controllers/__tests__/deleteUser.spec.js)
- [api/server/controllers/__tests__/deleteUserMcpServers.spec.js](api/server/controllers/__tests__/deleteUserMcpServers.spec.js)
- [api/server/controllers/__tests__/deleteUserResourceCoverage.spec.js](api/server/controllers/__tests__/deleteUserResourceCoverage.spec.js)
- [api/server/controllers/__tests__/maybeUninstallOAuthMCP.spec.js](api/server/controllers/__tests__/maybeUninstallOAuthMCP.spec.js)
- [api/server/controllers/mcp.js](api/server/controllers/mcp.js)
- [api/server/routes/__tests__/mcp.spec.js](api/server/routes/__tests__/mcp.spec.js)
- [api/server/routes/actions.js](api/server/routes/actions.js)
- [api/server/routes/agents/actions.js](api/server/routes/agents/actions.js)
- [api/server/routes/assistants/actions.js](api/server/routes/assistants/actions.js)
- [api/server/routes/mcp.js](api/server/routes/mcp.js)
- [api/server/services/ActionService.js](api/server/services/ActionService.js)
- [api/server/services/ActionService.spec.js](api/server/services/ActionService.spec.js)
- [api/server/services/MCP.js](api/server/services/MCP.js)
- [api/server/services/MCP.spec.js](api/server/services/MCP.spec.js)
- [api/server/services/Tools/mcp.js](api/server/services/Tools/mcp.js)
- [api/server/services/Tools/mcp.spec.js](api/server/services/Tools/mcp.spec.js)
- [packages/api/src/auth/domain.spec.ts](packages/api/src/auth/domain.spec.ts)
- [packages/api/src/auth/domain.ts](packages/api/src/auth/domain.ts)
- [packages/api/src/mcp/MCPConnectionFactory.ts](packages/api/src/mcp/MCPConnectionFactory.ts)
- [packages/api/src/mcp/MCPManager.ts](packages/api/src/mcp/MCPManager.ts)
- [packages/api/src/mcp/UserConnectionManager.ts](packages/api/src/mcp/UserConnectionManager.ts)
- [packages/api/src/mcp/__tests__/MCPConnection.test.ts](packages/api/src/mcp/__tests__/MCPConnection.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts](packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts)
- [packages/api/src/mcp/__tests__/MCPManager.test.ts](packages/api/src/mcp/__tests__/MCPManager.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthRaceCondition.test.ts](packages/api/src/mcp/__tests__/MCPOAuthRaceCondition.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts)
- [packages/api/src/mcp/__tests__/dbSourced.integration.test.ts](packages/api/src/mcp/__tests__/dbSourced.integration.test.ts)
- [packages/api/src/mcp/__tests__/handler.test.ts](packages/api/src/mcp/__tests__/handler.test.ts)
- [packages/api/src/mcp/authorization.spec.ts](packages/api/src/mcp/authorization.spec.ts)
- [packages/api/src/mcp/authorization.ts](packages/api/src/mcp/authorization.ts)
- [packages/api/src/mcp/catalog/recovery.spec.ts](packages/api/src/mcp/catalog/recovery.spec.ts)
- [packages/api/src/mcp/catalog/recovery.ts](packages/api/src/mcp/catalog/recovery.ts)
- [packages/api/src/mcp/connection.ts](packages/api/src/mcp/connection.ts)
- [packages/api/src/mcp/errors.ts](packages/api/src/mcp/errors.ts)
- [packages/api/src/mcp/mcpConfig.ts](packages/api/src/mcp/mcpConfig.ts)
- [packages/api/src/mcp/oauth/handler.ts](packages/api/src/mcp/oauth/handler.ts)
- [packages/api/src/mcp/oauth/tokens.ts](packages/api/src/mcp/oauth/tokens.ts)
- [packages/api/src/mcp/oauth/types.ts](packages/api/src/mcp/oauth/types.ts)
- [packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts](packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts)
- [packages/api/src/mcp/types/index.ts](packages/api/src/mcp/types/index.ts)
- [packages/api/src/oauth/tokens.spec.ts](packages/api/src/oauth/tokens.spec.ts)
- [packages/api/src/oauth/tokens.ts](packages/api/src/oauth/tokens.ts)
- [packages/data-provider/specs/actions.spec.ts](packages/data-provider/specs/actions.spec.ts)
- [packages/data-provider/specs/mcp.spec.ts](packages/data-provider/specs/mcp.spec.ts)
- [packages/data-provider/specs/openapiSpecs.ts](packages/data-provider/specs/openapiSpecs.ts)
- [packages/data-provider/src/actions.ts](packages/data-provider/src/actions.ts)
- [packages/data-provider/src/mcp.ts](packages/data-provider/src/mcp.ts)

</details>



This page details the implementation of OAuth and credential management within LibreChat for Model Context Protocol (MCP) servers. It covers the OAuth handler, token storage and refresh mechanisms, the flow manager responsible for coordinating these processes, and how these services interact with actions.

## OAuth Handler

The `MCPOAuthHandler` class [packages/api/src/mcp/oauth/handler.ts:67-67]() is central to managing OAuth flows for MCP servers. It orchestrates the discovery of OAuth metadata, client registration, authorization initiation, and token exchange.

### OAuth Discovery

The handler performs two main types of discovery:
1.  **Resource Metadata Discovery**: `discoverOAuthProtectedResourceMetadata` [packages/api/src/mcp/oauth/handler.ts:14-14]() is used to find the protected resource metadata, which includes the resource identifier and associated authorization servers.
2.  **Authorization Server Metadata Discovery**: `discoverAuthorizationServerMetadata` [packages/api/src/mcp/oauth/handler.ts:13-13]() retrieves the authorization server's configuration, such as authorization and token endpoints, supported grant types, and authentication methods.

These discovery processes can be pre-configured via `MCPOptions` [packages/api/src/mcp/types/index.ts:41-49]() or dynamically discovered.

### Client Registration

If a `client_id` is not provided in the MCP configuration, the handler can dynamically register a client with the authorization server using `registerClient` [packages/api/src/mcp/oauth/handler.ts:10-10](). This involves sending client metadata to the server to obtain a `client_id` and `client_secret`.

### Authorization Flow Initiation

The `initiateOAuthFlow` method starts the OAuth 2.0 Authorization Code Flow. It generates a `code_verifier` and `code_challenge` (PKCE) and constructs the authorization URL. The `startAuthorization` function [packages/api/src/mcp/oauth/handler.ts:11-11]() from the MCP SDK is used for this purpose.

### Token Exchange

After the user grants authorization and the callback is received, the `completeOAuthFlow` method exchanges the authorization code for access and refresh tokens using `exchangeAuthorization` [packages/api/src/mcp/oauth/handler.ts:12-12](). This involves sending the `code_verifier` and other client information.

### Token Endpoint Authentication Methods

The handler intelligently determines the appropriate `token_endpoint_auth_method` [packages/api/src/mcp/oauth/handler.ts:30-34]() based on the client information and discovered metadata. This ensures compatibility with various OAuth providers (e.g., `client_secret_post`, `client_secret_basic`, `none`).

### Hardened Fetch

A `createHardenedOAuthFetch` function [packages/api/src/mcp/oauth/handler.ts:38-38]() is used to create a secure fetch instance that enforces allowed domains and addresses, preventing Server-Side Request Forgery (SSRF) attacks.

```mermaid
graph TD
    "UserInitiatesOAuthFlow" --> "MCPOAuthHandler.initiateOAuthFlow"
    "MCPOAuthHandler.initiateOAuthFlow" --> "DiscoverOAuthMetadata"
    "DiscoverOAuthMetadata" --> "DiscoverProtectedResourceMetadata"
    "DiscoverProtectedResourceMetadata" --> "DiscoverAuthorizationServerMetadata"
    "DiscoverAuthorizationServerMetadata" --> "RegisterClientIfNeeded"
    "RegisterClientIfNeeded" --> "GeneratePKCE"
    "GeneratePKCE" --> "ConstructAuthorizationURL"
    "ConstructAuthorizationURL" --> "RedirectUserToAuthorizationURL"
    "RedirectUserToAuthorizationURL" --> "CallbackReceived"
    "CallbackReceived" --> "MCPOAuthHandler.completeOAuthFlow"
    "MCPOAuthHandler.completeOAuthFlow" --> "ExchangeAuthorizationCodeForTokens"
    "ExchangeAuthorizationCodeForTokens" --> "StoreTokens"
    "StoreTokens" --> "ReturnTokensToClient"
```
**Diagram: OAuth Flow Orchestration**
Sources:
- [packages/api/src/mcp/oauth/handler.ts:67-67]()
- [packages/api/src/mcp/oauth/handler.ts:14-14]()
- [packages/api/src/mcp/oauth/handler.ts:13-13]()
- [packages/api/src/mcp/types/index.ts:41-49]()
- [packages/api/src/mcp/oauth/handler.ts:10-10]()
- [packages/api/src/mcp/oauth/handler.ts:11-11]()
- [packages/api/src/mcp/oauth/handler.ts:12-12]()
- [packages/api/src/mcp/oauth/handler.ts:30-34]()
- [packages/api/src/mcp/oauth/handler.ts:38-38]()

## Token Storage and Refresh

OAuth tokens (access and refresh tokens) are securely stored and managed by the `MCPTokenStorage` class [packages/api/src/mcp/oauth/tokens.ts:36-36](). This class handles encryption, persistence, and refresh logic.

### Token Persistence

Tokens are stored in the database using the `IToken` model. The `storeTokens` method encrypts sensitive token data before saving it. It also stores associated client information and OAuth metadata.

### Token Retrieval and Refresh

The `getTokens` method retrieves tokens. If an access token is expired and a refresh token is available, it attempts to refresh the tokens. The refresh process is coordinated across multiple replicas using a `FlowStateManager` to prevent race conditions and ensure only one refresh attempt is active at a time for a given credential set.

### Error Handling

`MCPTokenStorage` defines specific error types:
*   `ReauthenticationRequiredError` indicates that the user needs to re-authorize the MCP server, typically due to expired or invalid credentials.
*   `MCPTokenStorageUnavailableError` signals issues with the underlying storage mechanism.
*   `MCPTokenRefreshUnavailableError` [packages/api/src/mcp/oauth/tokens.ts:36-36]() indicates a temporary failure in refreshing tokens.

```mermaid
graph TD
    "RequestTokens" --> "MCPTokenStorage.getTokens"
    "MCPTokenStorage.getTokens" --> "AreTokensValidAndNotExpired"
    "AreTokensValidAndNotExpired" -->|"Yes"| "ReturnTokens"
    "AreTokensValidAndNotExpired" -->|"No"| "IsRefreshTokenAvailable"
    "IsRefreshTokenAvailable" -->|"No"| "ThrowReauthenticationRequiredError"
    "IsRefreshTokenAvailable" -->|"Yes"| "AcquireLeaseForRefresh"
    "AcquireLeaseForRefresh" -->|"Acquired"| "PerformTokenRefresh"
    "PerformTokenRefresh" -->|"Success"| "StoreNewTokens"
    "StoreNewTokens" --> "ReleaseLease"
    "ReleaseLease" --> "ReturnTokens"
    "PerformTokenRefresh" -->|"Failed"| "ThrowMCPTokenRefreshUnavailableError"
    "ThrowMCPTokenRefreshUnavailableError" --> "ReleaseLease"
    "AcquireLeaseForRefresh" -->|"Not Acquired"| "WaitForLeaseRelease"
    "WaitForLeaseRelease" --> "MCPTokenStorage.getTokens"
```
**Diagram: Token Retrieval and Refresh Flow**
Sources:
- [packages/api/src/mcp/oauth/tokens.ts:36-36]()

## Flow Manager

The `FlowStateManager` class is a generic mechanism for managing the state of multi-step asynchronous operations, such as OAuth flows. It uses a Keyv store (e.g., Redis) to persist flow state and coordinate operations across different processes or replicas.

### Key Features

*   **State Persistence**: Stores `FlowState` objects in a Keyv instance, allowing flows to be resumed or monitored.
*   **Guarded Mutations**: Provides methods that ensure state updates are atomic and only apply if the observed state matches. This prevents race conditions when multiple processes might try to update the same flow.
*   **Leasing Mechanism**: Lease methods implement a distributed locking mechanism. This is crucial for serializing operations like token refreshes, ensuring only one process attempts a refresh at a time for a given credential set.
*   **Flow ID Generation**: `MCPOAuthHandler.generateFlowId` creates unique, tenant-scoped flow IDs for OAuth operations, which are then used by the `FlowStateManager` to track specific OAuth flows.

```mermaid
graph TD
    "FlowStateManager" --> "KeyvStore"
    "KeyvStore" --> "FlowStateObject"
    "FlowStateObject" --> "FlowMetadata"
    "FlowMetadata" --> "Status"
    "FlowMetadata" --> "ResultOrError"
    "FlowMetadata" --> "Timestamps"
    "FlowStateManager" --> "acquireLease"
    "acquireLease" --> "FlowLease"
    "FlowStateManager" --> "guardedCompleteFlow"
    "FlowStateManager" --> "guardedFailFlow"
    "FlowStateManager" --> "guardedDeleteFlow"
```
**Diagram: FlowStateManager Architecture**
Sources:
- [packages/api/src/mcp/oauth/handler.ts:67-67]()

## Action Services and OAuth

The `ActionService` [api/server/services/ActionService.js:40-40]() and related routes (`api/server/routes/assistants/actions.js` [api/server/routes/assistants/actions.js:20-20](), `api/server/routes/agents/actions.js` [api/server/routes/agents/actions.js:34-34]()) integrate OAuth flows for actions (tools/plugins).

### Action Metadata

Actions can include metadata which specifies OAuth configuration, such as `authorization_url`, `token_url`, `client_id`, `client_secret`, and `scope` [packages/api/src/mcp/types/index.ts:41-49](). This metadata is validated using `validateActionOAuthMetadata` [api/server/routes/assistants/actions.js:89-89]().

### Credential Management for Actions

When an action requires OAuth, the `ActionService` handles the acquisition and refresh of tokens.
*   **Encryption**: Sensitive OAuth credentials (like `client_secret`) within action metadata are encrypted using `encryptMetadata` [api/server/routes/assistants/actions.js:50-50]() before storage and decrypted using `decryptMetadata` [api/server/services/ActionService.js:12-12]() when needed.
*   **Token Refresh**: The `refreshAccessToken` function [api/server/services/ActionService.js:11-11]() is used to obtain new access tokens when they expire, leveraging the stored refresh token and the `MCPTokenStorage` mechanisms.
*   **Deletion**: When an action is deleted, `deleteActionOAuthTokens` [api/server/routes/agents/actions.js:36-40]() ensures that associated OAuth tokens are also removed from storage.

### Action Request Execution

The `ActionRequest` class [packages/data-provider/src/actions.ts:158-167]() is responsible for executing API calls defined by actions. When an action requires OAuth, `setAuth` [packages/data-provider/src/actions.ts:208-208]() method is called to inject the appropriate authorization headers, including the access token obtained through the OAuth flow.

```mermaid
graph TD
    "UserCreatesOrUpdatesAction" --> "ActionRoutes"
    "ActionRoutes" --> "ActionMetadata"
    "ActionMetadata" --> "ValidateActionOAuthMetadata"
    "ValidateActionOAuthMetadata" --> "EncryptSensitiveCredentials"
    "EncryptSensitiveCredentials" --> "StoreActionInDB"
    "StoreActionInDB" --> "AgentExecutesAction"
    "AgentExecutesAction" --> "ActionService.createActionTool"
    "ActionService.createActionTool" --> "RetrieveEncryptedOAuthCredentials"
    "RetrieveEncryptedOAuthCredentials" --> "DecryptCredentials"
    "DecryptCredentials" --> "MCPTokenStorage.getTokens"
    "MCPTokenStorage.getTokens" --> "AccessToken"
    "AccessToken" --> "ActionRequest.setAuth"
    "ActionRequest.setAuth" --> "ExecuteAPICallWithAccessToken"
    "ExecuteAPICallWithAccessToken" --> "ReturnResultToAgent"
```
**Diagram: Action OAuth Integration**
Sources:
- [api/server/services/ActionService.js:40-40]()
- [api/server/routes/assistants/actions.js:20-20]()
- [api/server/routes/agents/actions.js:34-34]()
- [packages/api/src/mcp/types/index.ts:41-49]()
- [api/server/routes/assistants/actions.js:89-89]()
- [api/server/routes/assistants/actions.js:50-50]()
- [api/server/services/ActionService.js:12-12]()
- [api/server/services/ActionService.js:11-11]()
- [api/server/routes/agents/actions.js:36-40]()
- [packages/data-provider/src/actions.ts:158-167]()
- [packages/data-provider/src/actions.ts:208-208]()

---

# Page: MCP in the Client UI

# MCP in the Client UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/FavoritesController.js](api/server/controllers/FavoritesController.js)
- [api/server/controllers/PluginController.js](api/server/controllers/PluginController.js)
- [api/server/controllers/PluginController.spec.js](api/server/controllers/PluginController.spec.js)
- [api/server/services/PluginService.js](api/server/services/PluginService.js)
- [api/server/services/initializeMCPs.js](api/server/services/initializeMCPs.js)
- [api/server/services/initializeMCPs.spec.js](api/server/services/initializeMCPs.spec.js)
- [api/test/jestSetup.js](api/test/jestSetup.js)
- [client/src/Providers/BadgeRowContext.tsx](client/src/Providers/BadgeRowContext.tsx)
- [client/src/Providers/ComposerHostContext.tsx](client/src/Providers/ComposerHostContext.tsx)
- [client/src/Providers/PromptGroupsContext.tsx](client/src/Providers/PromptGroupsContext.tsx)
- [client/src/components/Chat/Input/CommandList.tsx](client/src/components/Chat/Input/CommandList.tsx)
- [client/src/components/Chat/Input/Mention.tsx](client/src/components/Chat/Input/Mention.tsx)
- [client/src/components/Chat/Input/PromptsCommand.tsx](client/src/components/Chat/Input/PromptsCommand.tsx)
- [client/src/components/Chat/Input/__tests__/PromptsCommand.spec.tsx](client/src/components/Chat/Input/__tests__/PromptsCommand.spec.tsx)
- [client/src/components/Insights/InsightsView.tsx](client/src/components/Insights/InsightsView.tsx)
- [client/src/components/MCP/CustomUserVarsSection.tsx](client/src/components/MCP/CustomUserVarsSection.tsx)
- [client/src/components/MCP/MCPConfigDialog.tsx](client/src/components/MCP/MCPConfigDialog.tsx)
- [client/src/components/MCP/ServerInitializationSection.spec.tsx](client/src/components/MCP/ServerInitializationSection.spec.tsx)
- [client/src/components/MCP/ServerInitializationSection.tsx](client/src/components/MCP/ServerInitializationSection.tsx)
- [client/src/components/MCP/__tests__/CustomUserVarsSection.test.tsx](client/src/components/MCP/__tests__/CustomUserVarsSection.test.tsx)
- [client/src/components/Plugins/Store/PluginAuthForm.tsx](client/src/components/Plugins/Store/PluginAuthForm.tsx)
- [client/src/components/Prompts/sidebar/GroupSidePanel.tsx](client/src/components/Prompts/sidebar/GroupSidePanel.tsx)
- [client/src/components/SidePanel/MCPBuilder/MCPBuilderPanel.tsx](client/src/components/SidePanel/MCPBuilder/MCPBuilderPanel.tsx)
- [client/src/components/SidePanel/MCPBuilder/MCPServerList.tsx](client/src/components/SidePanel/MCPBuilder/MCPServerList.tsx)
- [client/src/hooks/Agents/__tests__/useApplyModelSpecAgents.spec.tsx](client/src/hooks/Agents/__tests__/useApplyModelSpecAgents.spec.tsx)
- [client/src/hooks/Agents/useApplyModelSpecAgents.ts](client/src/hooks/Agents/useApplyModelSpecAgents.ts)
- [client/src/hooks/MCP/__tests__/polling.spec.ts](client/src/hooks/MCP/__tests__/polling.spec.ts)
- [client/src/hooks/MCP/__tests__/useMCPSelect.test.tsx](client/src/hooks/MCP/__tests__/useMCPSelect.test.tsx)
- [client/src/hooks/MCP/__tests__/useMCPServerManager.spec.tsx](client/src/hooks/MCP/__tests__/useMCPServerManager.spec.tsx)
- [client/src/hooks/MCP/polling.ts](client/src/hooks/MCP/polling.ts)
- [client/src/hooks/MCP/useMCPSelect.ts](client/src/hooks/MCP/useMCPSelect.ts)
- [client/src/hooks/MCP/useMCPServerManager.ts](client/src/hooks/MCP/useMCPServerManager.ts)
- [client/src/hooks/Plugins/__tests__/useToolToggle.pinDefault.test.tsx](client/src/hooks/Plugins/__tests__/useToolToggle.pinDefault.test.tsx)
- [client/src/hooks/Plugins/__tests__/useToolToggle.test.tsx](client/src/hooks/Plugins/__tests__/useToolToggle.test.tsx)
- [client/src/hooks/Plugins/useToolToggle.ts](client/src/hooks/Plugins/useToolToggle.ts)
- [client/src/hooks/Prompts/usePromptGroupsNav.ts](client/src/hooks/Prompts/usePromptGroupsNav.ts)
- [client/src/store/favorites.ts](client/src/store/favorites.ts)
- [client/src/store/jotai-utils.ts](client/src/store/jotai-utils.ts)
- [client/src/store/mcp.ts](client/src/store/mcp.ts)
- [client/src/utils/textarea.ts](client/src/utils/textarea.ts)
- [e2e/specs/mock/scenarios/composer-mention.spec.ts](e2e/specs/mock/scenarios/composer-mention.spec.ts)
- [e2e/specs/mock/scenarios/composer-prompts.spec.ts](e2e/specs/mock/scenarios/composer-prompts.spec.ts)
- [packages/api/src/credentials.spec.ts](packages/api/src/credentials.spec.ts)
- [packages/api/src/credentials.ts](packages/api/src/credentials.ts)
- [packages/api/src/mcp/__tests__/handler.refreshScope.test.ts](packages/api/src/mcp/__tests__/handler.refreshScope.test.ts)
- [packages/chat/src/components/composer/MentionItem.tsx](packages/chat/src/components/composer/MentionItem.tsx)
- [packages/chat/src/components/composer/popover/Mention.tsx](packages/chat/src/components/composer/popover/Mention.tsx)
- [packages/chat/src/components/composer/popover/Prompts.tsx](packages/chat/src/components/composer/popover/Prompts.tsx)
- [packages/chat/src/components/composer/popover/__tests__/Prompts.spec.tsx](packages/chat/src/components/composer/popover/__tests__/Prompts.spec.tsx)
- [packages/chat/src/react/input.tsx](packages/chat/src/react/input.tsx)
- [packages/client/src/components/MultiSelect.tsx](packages/client/src/components/MultiSelect.tsx)

</details>



This page details the client-side implementation of the Model Context Protocol (MCP) within LibreChat's user interface. It covers the `useMCPServerManager` hook, the `MCPSelect` and `ToolsDropdown` components, MCP builder dialogs, and the integration with the plugin controller. The purpose is to explain how users interact with MCP servers, manage their connections, and configure them through the UI.

## `useMCPServerManager` Hook

The `useMCPServerManager` hook [client/src/hooks/MCP/useMCPServerManager.ts:79-99]() is the central client-side logic for managing MCP servers. It provides functionalities for fetching server lists, handling OAuth flows, managing server initialization states, and interacting with server configurations.

### Implementation Details

The hook leverages several React hooks and LibreChat-specific utilities:
- **State Management**: `useState`, `useMemo`, `useRef`, `useEffect` for local component state and `useAtom` from Jotai for global state management of MCP server initialization states (`mcpServerInitStatesAtom`) [client/src/hooks/MCP/useMCPServerManager.ts:1-3,46]().
- **Data Fetching**: `useQueryClient` from `@tanstack/react-query` for cache invalidation and `useMCPServersQuery`, `useMCPToolsQuery`, `useGetAllEffectivePermissionsQuery` from `librechat-data-provider/react-query` for fetching MCP server and tool data [client/src/hooks/MCP/useMCPServerManager.ts:4-5,18-19,46]().
- **User Interface**: `useToastContext` for displaying notifications and `useLocalize` for internationalization [client/src/hooks/MCP/useMCPServerManager.ts:3,40]().
- **Permissions**: `useHasAccess` to check user permissions for MCP server usage [client/src/hooks/MCP/useMCPServerManager.ts:41]().
- **MCP Selection**: `useMCPSelect` for managing the selection and pinning of MCP servers in the chat interface [client/src/hooks/MCP/useMCPServerManager.ts:42]().
- **OAuth and Initialization**: `useCancelMCPOAuthMutation`, `useUpdateUserPluginsMutation`, `useReinitializeMCPServerMutation` for handling OAuth cancellation, plugin updates, and server reinitialization [client/src/hooks/MCP/useMCPServerManager.ts:15-17]().

The hook defines the `MCPServerDefinition` interface [client/src/hooks/MCP/useMCPServerManager.ts:51-59]() which encapsulates server metadata, configuration, permissions, and flags like `consumeOnly` and `requestScoped`.

### Key Functions and Data Flow

1.  **Server Data Retrieval**:
    *   `useMCPServersQuery` fetches the list of available MCP servers [client/src/hooks/MCP/useMCPServerManager.ts:114]().
    *   `useMCPToolsQuery` fetches discovered tools associated with MCP servers [client/src/hooks/MCP/useMCPServerManager.ts:116-122]().
    *   `useGetAllEffectivePermissionsQuery` retrieves user permissions for each MCP server [client/src/hooks/MCP/useMCPServerManager.ts:125-127]().
    *   These queries are enabled based on `mcpEnabled` and `mcpServersReady` flags, ensuring data is fetched only when MCP is accessible and the catalog is ready [client/src/hooks/MCP/useMCPServerManager.ts:111-112,117-121]().

2.  **`availableMCPServers` Memoization**: The `availableMCPServers` array is constructed by combining `loadedServers` with their `effectivePermissions` [client/src/hooks/MCP/useMCPServerManager.ts:133-154](). This array is then used to derive `selectableServers` which are displayed in the UI [client/src/hooks/MCP/useMCPServerManager.ts:157-160]().

3.  **MCP Selection Management**: The `useMCPSelect` hook manages the currently selected MCP servers (`mcpValues`) and their pinned state (`isPinned`) [client/src/hooks/MCP/useMCPServerManager.ts:162-169](). It also handles the synchronization of `mcpValues` with the ephemeral agent state [client/src/hooks/MCP/useMCPServerManager.ts:173-175]().

4.  **Server Initialization and OAuth**:
    *   `initializeServer(serverName, force)`: Initiates the connection process for a given server. It handles different initialization states, including OAuth flows. If OAuth is required, it fetches the OAuth URL and opens it in a new tab.
    *   `cancelOAuthFlow(serverName)`: Cancels an ongoing OAuth flow for a server.
    *   `revokeOAuthForServer(serverName)`: Revokes OAuth access for a server, typically used for disconnecting or uninstalling.

5.  **Configuration Dialogs**: `useMCPServerManager` manages the state and properties of config modal dialogs, allowing users to configure server-specific variables.

### `MCPServerDefinition`

```mermaid
classDiagram
    direction "LR"
    class "MCPServerDefinition" {
        +string serverName
        +MCPOptions config
        +string dbId
        +number effectivePermissions
        +boolean consumeOnly
        +boolean requestScoped
    }
    class "MCPOptions" {
        +string type
        +string url
        +string title
        +boolean chatMenu
    }
    "MCPServerDefinition" --> "MCPOptions" : "contains"
```
Sources:
- [client/src/hooks/MCP/useMCPServerManager.ts:51-59]()
- [packages/data-provider/src/mcp.ts]()

### `useMCPServerManager` Data Flow

```mermaid
graph TD
    subgraph "Client_UI"
        A["useMCPServerManager"] --> B{"mcpEnabled & ready?"}
        B -->|Yes| C["useMCPServersQuery"]
        B -->|Yes| D["useMCPToolsQuery"]
        B -->|Yes| E["useGetAllEffectivePermissionsQuery"]
        C --> F["loadedServers"]
        D --> G["discoveredMCPTools"]
        E --> H["permissionsMap"]
        F & H --> I["availableMCPServers"]
        I --> J["selectableServers"]
        J --> K["useMCPSelect"]
        K --> L["mcpValues"]
        K --> M["isPinned"]
        A --> N["initializeServer"]
        A --> O["cancelOAuthFlow"]
        A --> P["revokeOAuthForServer"]
    end

    subgraph "LibreChat_API"
        API_C["GET /api/mcp/servers"] --> C
        API_D["GET /api/mcp/tools"] --> D
        API_E["GET /api/permissions/effective/mcp_server"] --> E
    end

    subgraph "External_MCP_Server"
        EXT_S["MCPServer"]
    end

    API_C --> EXT_S
    API_D --> EXT_S
```
Sources:
- [client/src/hooks/MCP/useMCPServerManager.ts:79-175]()

## `MCPSelect` and `ToolsDropdown` Components

These components provide the user interface for selecting and managing MCP servers.

### `useMCPSelect` Hook

The `useMCPSelect` hook [client/src/hooks/MCP/useMCPSelect.ts:40-209]() manages the selection state of MCP servers within the client UI. It handles:
- **Initialization**: Sets up default values for `mcpValues` (selected servers) and `isPinned` (whether the MCP dropdown is pinned) [client/src/hooks/MCP/useMCPSelect.ts:70-71]().
- **Conversation Context**: Keys the MCP atom by conversation ID or a storage context key for new conversations, ensuring per-conversation isolation or shared defaults [client/src/hooks/MCP/useMCPSelect.ts:78-82]().
- **Default Pinning**: Seeds the pinned state from `startupConfig.interface.defaultPinnedTools`, allowing administrators to pre-pin the MCP dropdown or specific servers [client/src/hooks/MCP/useMCPSelect.ts:95-119]().
- **Pruning Selections**: Filters out selected servers that are no longer available in the `servers` list or are not retained by the active model specification [client/src/hooks/MCP/useMCPSelect.ts:123-131]().
- **Ephemeral Agent Synchronization**: Mirrors the ephemeral agent's MCP list into the component's atom, ensuring consistency across different parts of the application [client/src/hooks/MCP/useMCPSelect.ts:142-158]().
- **Timestamp Management**: Calls `setTimestamp` when `mcpValues` are updated to persist the selection in local storage [client/src/hooks/MCP/useMCPSelect.ts:160-164]().

### `MCPSelect`

The `MCPSelect` component is responsible for rendering the MCP server selection dropdown in the chat input area.
- It accesses the `mcpServerManager` via context hooks.
- It checks permissions and available servers to conditionally render the selector.
- It displays selected MCP servers and lists each selectable server as an `MCPServerMenuItem`, allowing users to toggle its selection.

### `ToolsDropdown`

The `ToolsDropdown` component provides a menu for various tools, including an `MCPSubMenu` for MCP server management.
- It integrates `useBadgeRowContext` [client/src/Providers/BadgeRowContext.tsx:31]() to access tool management hooks.
- The `MCPSubMenu` is a nested menu specifically for MCP servers, providing icons, placeholder text, and pin toggles.

### `MCPConfigDialog` and `CustomUserVarsSection`

The `MCPConfigDialog` and `CustomUserVarsSection` components [client/src/components/MCP/CustomUserVarsSection.tsx:111-193]() allow users to configure runtime-scoped user variables or API secrets for MCP servers.
- `CustomUserVarsSection` builds forms dynamically using `react-hook-form` [client/src/components/MCP/CustomUserVarsSection.tsx:129-137]() based on required fields.
- Integrates secure credential handling via `SecretInput` components [client/src/components/MCP/CustomUserVarsSection.tsx:97]().

### UI Components Diagram

```mermaid
graph TD
    A["ChatInput"] --> B["BadgeRow"]
    B --> C["MCPSelect"]
    B --> D["ToolsDropdown"]
    C --> E["MCPSelectContent"]
    D --> F["MCPSubMenu"]
    E --> G["MCPServerMenuItem"]
    F --> G
    G --> H["MCPConfigDialog"]
    H --> I["ServerInitializationSection"]
    H --> J["CustomUserVarsSection"]
```
Sources:
- [client/src/components/MCP/CustomUserVarsSection.tsx:111-193]()
- [client/src/components/MCP/ServerInitializationSection.tsx:17-24]()

## MCP Builder Dialogs

MCP builder dialogs facilitate the configuration, validation, and management of MCP servers directly from the side panel or modal interfaces.

### `ServerInitializationSection`

This section [client/src/components/MCP/ServerInitializationSection.tsx:17-24]() within the configuration dialog is responsible for displaying the connection status of an MCP server and providing actions:
- **Initialize/Reinitialize**: Connects to the server or re-establishes a connection [client/src/components/MCP/ServerInitializationSection.tsx:144-154]().
- **Authenticate (OAuth)**: Provides flows to continue OAuth authentication [client/src/components/MCP/ServerInitializationSection.tsx:90-105]().
- **Cancel OAuth**: Allows users to cancel ongoing OAuth processes [client/src/components/MCP/ServerInitializationSection.tsx:77-86]().
- **Revoke Access**: Revokes previously granted OAuth access or stored credentials [client/src/components/MCP/ServerInitializationSection.tsx:132-142]().

### `CustomUserVarsSection`

This component [client/src/components/MCP/CustomUserVarsSection.tsx:111-193]() handles the display and submission of custom user variables for an MCP server.
- It uses `useForm` from `react-hook-form` to manage form state and validation [client/src/components/MCP/CustomUserVarsSection.tsx:129-137]().
- It fetches existing authentication values using `useMCPAuthValuesQuery` [client/src/components/MCP/CustomUserVarsSection.tsx:121-123]().
- `AuthField` [client/src/components/MCP/CustomUserVarsSection.tsx:36-109]() renders individual input fields, using `SecretInput` for sensitive data and `Input` for non-sensitive data [client/src/components/MCP/CustomUserVarsSection.tsx:94-97]().
- It provides "Save" and "Revoke" buttons to update or clear the user variables [client/src/components/MCP/CustomUserVarsSection.tsx:173-189]().

## Plugin Controller Integration

The client-side MCP integration relies on the backend's `PluginController` [api/server/controllers/PluginController.js:12-56]() to fetch available tools and plugins.

### `getAvailableTools`

This controller [api/server/controllers/PluginController.js:12-56]() is used to retrieve available tools, which include MCP-provided tools.
- It fetches cached tools or re-initializes them from `appConfig` if the cache is empty [api/server/controllers/PluginController.js:28-34]().
- It filters tools based on definitions and toolkits [api/server/controllers/PluginController.js:56]().
- Handles `agentsOnly` tools: these are scoped out of the assistants listing (`/api/assistants/tools`) but kept for agents (`/api/agents/tools`) [api/server/controllers/PluginController.js:46-56]().

### Backend MCP Initialization

On the backend, `initializeMCPs` [api/server/services/initializeMCPs.js:118-168]() sets up the `MCPServersRegistry` and `MCPManager`.
- Merges agent plugin MCP servers with configured servers [api/server/services/initializeMCPs.js:119-121]().
- Registers handlers for tool list change notifications [api/server/services/initializeMCPs.js:156-161]().
- Connects to configured servers and merges their tools into application-available tools [api/server/services/initializeMCPs.js:164-168]().

### Plugin Controller Integration Diagram

```mermaid
graph TD
    subgraph "Client"
        A["ToolsDropdown"] --> B["GET /api/mcp/tools"]
    end

    subgraph "LibreChat_Backend"
        B --> C["PluginController.getAvailableTools"]
        C --> D{"Is Assistants Route?"}
        D -->|Yes| E["Filter out agentsOnly tools"]
        D -->|No| F["Include agentsOnly tools"]
        C --> G["Filter by appConfig"]
        C --> H["Check Authentication"]
    end

    subgraph "MCP_Management"
        I["initializeMCPs"] --> J["createMCPServersRegistry"]
        I --> K["createMCPManager"]
        K --> L["Connect to MCP Servers"]
        L --> M["Fetch Tools"]
        M --> N["mergeAppTools"]
    end
```
Sources:
- [api/server/controllers/PluginController.js:12-56]()
- [api/server/services/initializeMCPs.js:118-168]()

---

# Page: Authentication, Authorization & Permissions

# Authentication, Authorization & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/AuthController.js](api/server/controllers/AuthController.js)
- [api/server/controllers/AuthController.spec.js](api/server/controllers/AuthController.spec.js)
- [api/server/controllers/auth/LoginController.js](api/server/controllers/auth/LoginController.js)
- [api/server/services/AuthService.js](api/server/services/AuthService.js)
- [api/server/services/AuthService.spec.js](api/server/services/AuthService.spec.js)
- [api/strategies/jwtStrategy.js](api/strategies/jwtStrategy.js)
- [api/strategies/jwtStrategy.spec.js](api/strategies/jwtStrategy.spec.js)
- [api/strategies/localStrategy.js](api/strategies/localStrategy.js)
- [api/strategies/openIdJwtStrategy.js](api/strategies/openIdJwtStrategy.js)
- [api/strategies/openIdJwtStrategy.spec.js](api/strategies/openIdJwtStrategy.spec.js)
- [api/strategies/openidStrategy.js](api/strategies/openidStrategy.js)
- [api/strategies/openidStrategy.spec.js](api/strategies/openidStrategy.spec.js)
- [api/typedefs.js](api/typedefs.js)
- [e2e/specs/mock/scenarios/reset-password-failure.spec.ts](e2e/specs/mock/scenarios/reset-password-failure.spec.ts)
- [packages/api/src/auth/openid.spec.ts](packages/api/src/auth/openid.spec.ts)
- [packages/api/src/auth/openid.ts](packages/api/src/auth/openid.ts)
- [packages/api/src/auth/passwordReset.ts](packages/api/src/auth/passwordReset.ts)
- [packages/api/src/utils/env.spec.ts](packages/api/src/utils/env.spec.ts)
- [packages/api/src/utils/env.ts](packages/api/src/utils/env.ts)
- [packages/api/src/utils/oidc.spec.ts](packages/api/src/utils/oidc.spec.ts)
- [packages/api/src/utils/oidc.ts](packages/api/src/utils/oidc.ts)

</details>



This section provides a high-level overview of the authentication, authorization, and permission architecture in LibreChat. It details how the system handles user identity verification, multi-strategy authentication, session persistence, and role-based access control (RBAC). Detailed technical specifications are delegated to child pages.

---

## 5.1 Overview of Auth Architecture

LibreChat separates authentication (verifying identity) from authorization (enforcing permissions). The core architecture comprises three primary subsystems:
- **AuthService & Token Layer**: Manages user registration, local credentials, password hashing via `bcrypt`, password reset tokens, email verification, and JWT issuance/revocation [api/server/services/AuthService.js:1-74]().
- **Identity Providers (IdP)**: Integrates third-party federated logins via Passport strategies (OpenID Connect, OAuth social logins, LDAP, and SAML), handling token validation, mapping, and session refresh coordination [api/strategies/openidStrategy.js:1-136](), [api/strategies/openIdJwtStrategy.js:1-152]().
- **Permissions & ACL**: Enforces resource-level access control through `PermissionService`, managing role definitions, user groups, and secure resource sharing links.

For registration flows, JWT lifecycles, and session management, see [AuthService, Tokens & Sessions](#5.1).
For OpenID Connect, social logins, LDAP, and SAML configurations, see [Identity Providers: OpenID, Social, LDAP & SAML](#5.2).
For ACL entries, role permissions, and resource sharing, see [ACL, Roles & Resource Sharing](#5.3).

Sources: [api/server/services/AuthService.js:1-74](), [api/strategies/openidStrategy.js:1-136](), [api/strategies/openIdJwtStrategy.js:1-152]()

---

## 5.2 User Identity, Tokens & Sessions

User authentication supports both local accounts (via `passport-local`) and federated tokens. User records store hashed secrets, 2FA states, and federation identifiers. Session state is maintained through durable database records and cryptographically signed cookies.

Local authentication verifies credentials using `passportLogin` in `api/strategies/localStrategy.js`, matching email records and comparing password hashes before issuing session credentials [api/strategies/localStrategy.js:18-61]().

### Diagram: Natural Language to Code Entities for Authentication Flow

Title: "AuthPipelineCodeEntities"
```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    ClientReq["Client Login Request"] --> ServerAPI["Express Server API Routing"]
  end
  subgraph "CodeEntitySpace"
    ServerAPI --> LocalStrat["localStrategy.js: passportLogin"]
    ServerAPI --> AuthCtrl["AuthController.js: registrationController"]
    LocalStrat --> AuthSvc["AuthService.js: logoutUser"]
    AuthCtrl --> AuthReg["AuthService.js: registerUser"]
    AuthReg --> TokenModel["packages/data-schemas/src/schema/token.ts"]
  end
```
Sources: [api/strategies/localStrategy.js:18-61](), [api/server/controllers/AuthController.js:66-90](), [api/server/services/AuthService.js:236-260]()

---

## 5.3 Federated Identity Providers & OpenID Connect

Federated authentication uses Passport strategies to bridge external identity providers. OpenID Connect implementations handle token exchange, JWKS verification via `jwks-rsa`, and automatic user provisioning [api/strategies/openIdJwtStrategy.js:130-158]().

To maintain session continuity across service calls without hammering the upstream IdP, LibreChat employs a robust OpenID session refresh mechanism featuring refresh flights and token bridges managed in controllers and recovery services [api/server/controllers/AuthController.js:100-136]().

### Diagram: Linking OpenID Connect Token Validation to Code Entities

Title: "OpenIDJWTValidationArchitecture"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    BearerToken["Incoming Bearer Token"] --> JwtValidation["JWT Signature & Audience Check"]
  end
  subgraph "CodeEntitySpace"
    JwtValidation --> Strategy["openIdJwtStrategy.js: openIdJwtLogin"]
    Strategy --> JwksClient["jwks-rsa: passportJwtSecret"]
    Strategy --> UserLookup["models/index.js: findUser"]
    UserLookup --> CacheStore["cache/getLogStores.js: CacheKeys.AUTH_USER_DOC"]
  end
```
Sources: [api/strategies/openIdJwtStrategy.js:130-158](), [api/strategies/openIdJwtStrategy.js:1-35]()

---

## 5.4 Access Control, Roles & Resource Sharing

Authorization is governed by a flexible Role-Based Access Control (RBAC) and Access Control List (ACL) model. 
- **PermissionService**: Evaluates user entitlements against requested resource actions.
- **Roles & User Groups**: Assigns system or custom roles (such as `SystemRoles.ADMIN` or `SystemRoles.USER`) to partition capabilities.
- **Sharing**: Generates cryptographically safe share tokens and ACL entries enabling granular access to conversations and artifacts.

For full architectural details on access control rules, see [ACL, Roles & Resource Sharing](#5.3).

Sources: [api/server/services/AuthService.js:1-15]()

---

## Links to Child Pages

- [AuthService, Tokens & Sessions](#5.1) — Registration/login flows, JWT, refresh, logout, password reset emails, 2FA, client AuthContext.
- [Identity Providers: OpenID, Social, LDAP & SAML](#5.2) — Passport strategies, OIDC session refresh, social logins, LDAP/SAML configuration.
- [ACL, Roles & Resource Sharing](#5.3) — PermissionService, ACL entries, role permissions, user groups, people picker, shared links.

---

## Summary Table: Auth Modules & Responsibilities

| Module / File Path | Primary Responsibility |
|-------------------|------------------------|
| `api/server/services/AuthService.js` | User registration, password reset tokens, logout, session lifecycle |
| `api/server/controllers/AuthController.js` | Express request handlers for authentication, registration, and refresh |
| `api/strategies/localStrategy.js` | Local email/password Passport strategy and validation |
| `api/strategies/openidStrategy.js` | OpenID Connect client configuration and authorization parameters |
| `api/strategies/openIdJwtStrategy.js` | JWKS-based JWT extraction and stateless Bearer validation |

Sources: [api/server/services/AuthService.js:1-74](), [api/server/controllers/AuthController.js:66-90](), [api/strategies/localStrategy.js:1-81](), [api/strategies/openidStrategy.js:1-136](), [api/strategies/openIdJwtStrategy.js:1-152]()

---

# Page: AuthService, Tokens & Sessions

# AuthService, Tokens & Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/AuthController.js](api/server/controllers/AuthController.js)
- [api/server/controllers/AuthController.spec.js](api/server/controllers/AuthController.spec.js)
- [api/server/controllers/auth/LoginController.js](api/server/controllers/auth/LoginController.js)
- [api/server/routes/__tests__/config.spec.js](api/server/routes/__tests__/config.spec.js)
- [api/server/routes/config.js](api/server/routes/config.js)
- [api/server/services/AuthService.js](api/server/services/AuthService.js)
- [api/server/services/AuthService.spec.js](api/server/services/AuthService.spec.js)
- [api/server/utils/__tests__/sendEmail.spec.js](api/server/utils/__tests__/sendEmail.spec.js)
- [api/server/utils/emails/passwordReset.handlebars](api/server/utils/emails/passwordReset.handlebars)
- [api/server/utils/emails/requestPasswordReset.handlebars](api/server/utils/emails/requestPasswordReset.handlebars)
- [api/server/utils/emails/verifyEmail.handlebars](api/server/utils/emails/verifyEmail.handlebars)
- [api/server/utils/sendEmail.js](api/server/utils/sendEmail.js)
- [api/strategies/jwtStrategy.js](api/strategies/jwtStrategy.js)
- [api/strategies/jwtStrategy.spec.js](api/strategies/jwtStrategy.spec.js)
- [api/strategies/localStrategy.js](api/strategies/localStrategy.js)
- [api/strategies/openIdJwtStrategy.js](api/strategies/openIdJwtStrategy.js)
- [api/strategies/openIdJwtStrategy.spec.js](api/strategies/openIdJwtStrategy.spec.js)
- [api/strategies/openidStrategy.js](api/strategies/openidStrategy.js)
- [api/strategies/openidStrategy.spec.js](api/strategies/openidStrategy.spec.js)
- [api/typedefs.js](api/typedefs.js)
- [client/src/components/Auth/AuthLayout.tsx](client/src/components/Auth/AuthLayout.tsx)
- [client/src/components/Auth/ErrorMessage.tsx](client/src/components/Auth/ErrorMessage.tsx)
- [client/src/components/Auth/Login.tsx](client/src/components/Auth/Login.tsx)
- [client/src/components/Auth/LoginForm.tsx](client/src/components/Auth/LoginForm.tsx)
- [client/src/components/Auth/Registration.tsx](client/src/components/Auth/Registration.tsx)
- [client/src/components/Auth/RequestPasswordReset.tsx](client/src/components/Auth/RequestPasswordReset.tsx)
- [client/src/components/Auth/ResetPassword.tsx](client/src/components/Auth/ResetPassword.tsx)
- [client/src/components/Auth/SocialButton.tsx](client/src/components/Auth/SocialButton.tsx)
- [client/src/components/Auth/__tests__/Login.spec.tsx](client/src/components/Auth/__tests__/Login.spec.tsx)
- [client/src/components/Auth/__tests__/Registration.spec.tsx](client/src/components/Auth/__tests__/Registration.spec.tsx)
- [client/src/components/Auth/__tests__/RequestPasswordReset.spec.tsx](client/src/components/Auth/__tests__/RequestPasswordReset.spec.tsx)
- [client/src/hooks/AuthContext.tsx](client/src/hooks/AuthContext.tsx)
- [client/src/hooks/__tests__/AuthContext.spec.tsx](client/src/hooks/__tests__/AuthContext.spec.tsx)
- [client/src/routes/Layouts/Startup.tsx](client/src/routes/Layouts/Startup.tsx)
- [client/src/routes/__tests__/StartupLayout.spec.tsx](client/src/routes/__tests__/StartupLayout.spec.tsx)
- [client/src/routes/__tests__/useAuthRedirect.spec.tsx](client/src/routes/__tests__/useAuthRedirect.spec.tsx)
- [client/src/routes/useAuthRedirect.ts](client/src/routes/useAuthRedirect.ts)
- [client/src/utils/__tests__/redirect.test.ts](client/src/utils/__tests__/redirect.test.ts)
- [client/src/utils/redirect.ts](client/src/utils/redirect.ts)
- [e2e/specs/mock/auth.spec.ts](e2e/specs/mock/auth.spec.ts)
- [e2e/specs/mock/db.ts](e2e/specs/mock/db.ts)
- [e2e/specs/mock/scenarios/auth-control-shape.spec.ts](e2e/specs/mock/scenarios/auth-control-shape.spec.ts)
- [e2e/specs/mock/scenarios/passkeys.spec.ts](e2e/specs/mock/scenarios/passkeys.spec.ts)
- [e2e/specs/mock/scenarios/password-reset-request.spec.ts](e2e/specs/mock/scenarios/password-reset-request.spec.ts)
- [e2e/specs/mock/scenarios/reset-password-failure.spec.ts](e2e/specs/mock/scenarios/reset-password-failure.spec.ts)
- [e2e/specs/mock/scenarios/theme-token-utilities.spec.ts](e2e/specs/mock/scenarios/theme-token-utilities.spec.ts)
- [packages/api/src/auth/index.ts](packages/api/src/auth/index.ts)
- [packages/api/src/auth/openid.spec.ts](packages/api/src/auth/openid.spec.ts)
- [packages/api/src/auth/openid.ts](packages/api/src/auth/openid.ts)
- [packages/api/src/auth/passwordReset.spec.ts](packages/api/src/auth/passwordReset.spec.ts)
- [packages/api/src/auth/passwordReset.ts](packages/api/src/auth/passwordReset.ts)
- [packages/api/src/utils/__tests__/email.test.ts](packages/api/src/utils/__tests__/email.test.ts)
- [packages/api/src/utils/email.ts](packages/api/src/utils/email.ts)
- [packages/api/src/utils/env.spec.ts](packages/api/src/utils/env.spec.ts)
- [packages/api/src/utils/env.ts](packages/api/src/utils/env.ts)
- [packages/api/src/utils/oidc.spec.ts](packages/api/src/utils/oidc.spec.ts)
- [packages/api/src/utils/oidc.ts](packages/api/src/utils/oidc.ts)
- [packages/data-provider/specs/api-endpoints.spec.ts](packages/data-provider/specs/api-endpoints.spec.ts)
- [packages/data-provider/specs/request-interceptor-subdir.spec.ts](packages/data-provider/specs/request-interceptor-subdir.spec.ts)
- [packages/data-provider/specs/request-interceptor.spec.ts](packages/data-provider/specs/request-interceptor.spec.ts)
- [packages/data-provider/src/request.spec.ts](packages/data-provider/src/request.spec.ts)
- [packages/data-provider/src/request.ts](packages/data-provider/src/request.ts)

</details>



This page details the authentication, token issuance, and session management architecture within LibreChat. It covers user registration and login flows, JSON Web Tokens (JWT), refresh token rotations, logout procedures, password reset mechanisms, two-factor authentication (2FA), and the client-side `AuthContext`.

## Purpose and Scope

The authentication subsystem secures endpoints, manages user sessions across multiple database and token strategies (local, OpenID Connect, social logins), and coordinates state between the Express backend server and the React frontend client (`AuthContext`).

Sources:
- [api/server/services/AuthService.js:1-57]()
- [api/server/controllers/AuthController.js:1-52]()
- [client/src/hooks/AuthContext.tsx:1-53]()

## User Registration and Login

Registration and login flows bridge unauthenticated client requests with backend validation, database record creation, email verification, and session token generation.

### Registration Flow

New accounts are processed via `registrationController` [api/server/controllers/AuthController.js:67-90](), which invokes `registerUser` [api/server/services/AuthService.js:32]() from `AuthService.js`.

1.  **Validation**: Registration payload parameters are checked against `registerSchema` [api/server/services/AuthService.js:61]() using Zod validation.
2.  **Persistence**: If the email is unique, a user document is created using `createUser` [api/server/services/AuthService.js:47]().
3.  **Verification Token Generation**: If email verification is enabled, a cryptographic token is created via `generateToken` [api/server/services/AuthService.js:57]() and persisted with `createToken` [api/server/services/AuthService.js:52](). An email is then dispatched using `sendEmail` [api/server/services/AuthService.js:63]().
4.  **Invite Cleanup**: If an invite token was attached to the request, it is consumed and deleted using `deleteTokens` [api/server/controllers/AuthController.js:78]().

### Login Flow

Users authenticate via local credentials or alternate identity providers [client/src/components/Auth/LoginForm.tsx:101-150]().

1.  **Credential Validation**: Passwords are verified against stored hashes using `compareSecret` [api/server/services/AuthService.js:38]().
2.  **Session Creation**: Upon success, a JWT access token and a refresh token are generated. Sessions are maintained in the database using `createSession` or `upsertSession` [api/server/services/AuthService.js:55-56]().
3.  **Cookie Configuration**: Refresh tokens and session markers are securely bound to HTTP-only cookies using `setRefreshTokenCookie` and `setLocalSessionCookies` [api/server/services/AuthService.js:26-28]().
4.  **2FA Interception**: If 2FA is required or enrolled, the login sequence returns a pending state, redirecting the user to verify their TOTP code [api/server/controllers/AuthController.js:19-20]().

Diagram: Registration and Login Code Mapping (`registrationController`, `registerUser`, `compareSecret`)
```mermaid
sequenceDiagram
    participant C as "Client [LoginForm.tsx]"
    participant R as "Router"
    participant AC as "AuthController.js [registrationController]"
    participant AS as "AuthService.js [registerUser]"
    participant DB as "Database Models [createUser]"

    C->>R: "POST /api/auth/login"
    R->>AC: "loginController(req, res)"
    AC->>AS: "loginUser(credentials)"
    AS->>DB: "findUser(email)"
    DB-->>AS: "User document"
    AS->>AS: "compareSecret(password)"
    alt Invalid Password
        AS-->>AC: "Error: Invalid credentials"
        AC-->>C: "401 Unauthorized"
    else Valid Password
        alt 2FA Enrolled
            AS-->>AC: "2FA Pending Response"
            AC-->>C: "Redirect to 2FA verification"
        else Standard Login
            AS->>AS: "generateToken() / generateRefreshToken()"
            AS->>DB: "upsertSession(refreshToken)"
            DB-->>AS: "Session stored"
            AS-->>AC: "Auth tokens & user object"
            AC->>C: "Set httpOnly cookies & return user/JWT"
        end
    end
```

Sources:
- [api/server/controllers/AuthController.js:67-90]()
- [api/server/services/AuthService.js:26-63]()
- [client/src/components/Auth/LoginForm.tsx:101-150]()

## JWT and Refresh Tokens

LibreChat isolates short-lived access tokens from long-lived refresh tokens.

### Access Tokens (JWT)

-   Access tokens are signed JWTs passed in the `Authorization` header as Bearer tokens for all protected API calls [packages/data-provider/src/request.ts:22-28]().
-   The client library sets headers globally via `setTokenHeader` [client/src/hooks/AuthContext.tsx:127]() whenever a token updates.

### Refresh Tokens

-   Stored securely in HTTP-only cookies (`refreshToken`) to prevent XSS-based extraction [api/server/services/AuthService.js:26]().
-   Handled on the client via `useRefreshTokenMutation` [client/src/hooks/AuthContext.tsx:47]() and on the server via `refreshController` [api/server/controllers/AuthController.js:101]().
-   Incorporates OpenID Connect token recovery mechanisms (`recoverOpenIDRefreshBridge`, `refreshOpenIDUser`) for federated IdP sync [api/server/controllers/AuthController.js:46-50]().

Diagram: Token Refresh Flow (`refreshController`, `findSession`, `upsertSession`)
```mermaid
sequenceDiagram
    participant C as "Client [AuthContext.tsx]"
    participant R as "Router"
    participant AC as "AuthController.js [refreshController]"
    participant AS as "AuthService.js"
    participant DB as "Database Models [findSession]"

    C->>R: "API Request with expired JWT"
    R->>AC: "Verify JWT middleware -> 401"
    AC-->>C: "Unauthorized Response"
    C->>R: "POST /api/auth/refresh (Cookie: refreshToken)"
    R->>AC: "refreshController(req, res)"
    AC->>AS: "Validate refresh token session"
    AS->>DB: "findSession({ refreshToken })"
    DB-->>AS: "Session Record"
    AS->>AS: "Generate new JWT & Refresh Token"
    AS->>DB: "upsertSession()"
    AS-->>AC: "New token set"
    AC->>C: "Set updated cookie & return new JWT"
    C->>C: "Dispatch tokenUpdated event & retry request"
```

Sources:
- [packages/data-provider/src/request.ts:22-28]()
- [client/src/hooks/AuthContext.tsx:47-127]()
- [api/server/services/AuthService.js:26]()
- [api/server/controllers/AuthController.js:46-50]()

## Logout

Logout execution invalidates sessions across both client and server state.

1.  **Client Action**: The client triggers logout mutations, invoking `endSessionClientState` to clear local storage, draft state, and caches [client/src/hooks/AuthContext.tsx:67-75]().
2.  **Server Session Removal**: `logoutUser` looks up the active session by `userId` and `refreshToken` [api/server/services/AuthService.js:245-246](), deleting it using `deleteSession` [api/server/services/AuthService.js:250]().
3.  **Express Destruction**: The server destroys the Express session via `req.session.destroy()` [api/server/services/AuthService.js:258]().
4.  **Cookie Clearing**: All authentication cookies, OpenID markers, and CloudFront scopes are cleared using `clearOpenIDAuthTokens` and `clearCloudFrontCookies` [api/server/services/AuthService.js:219-234]().

Diagram: Logout Flow (`logoutUser`, `deleteSession`, `endSessionClientState`)
```mermaid
sequenceDiagram
    participant C as "Client [AuthContext.tsx]"
    participant R as "Router"
    participant AS as "AuthService.js [logoutUser]"
    participant DB as "Database Models [deleteSession]"

    C->>R: "POST /api/auth/logout"
    R->>AS: "logoutUser(req, refreshToken)"
    AS->>DB: "findSession({ userId, refreshToken })"
    DB-->>AS: "Active session record"
    AS->>DB: "deleteSession({ sessionId })"
    DB-->>AS: "Session deleted"
    AS->>AS: "req.session.destroy()"
    AS-->>C: "Logout successful status (200)"
    C->>C: "Clear client storage, tokens, & user context"
```

Sources:
- [client/src/hooks/AuthContext.tsx:67-75]()
- [api/server/services/AuthService.js:219-258]()

## Password Reset Emails

Users can request password resets through secure email tokens.

1.  **Request Phase**: `requestPasswordReset` [api/server/services/AuthService.js:39]() looks up the user by email, generates a secure token via `generateToken` [api/server/services/AuthService.js:57](), and stores a password reset token record using `createToken` [api/server/services/AuthService.js:52](). An email is then dispatched using `sendEmail` [api/server/services/AuthService.js:63]().
2.  **Commit Phase**: When the user posts their new password with the token, `resetPassword` [api/server/services/AuthService.js:34]() validates the token's validity and unexpired state, updates the user password hash via `updateUser` [api/server/services/AuthService.js:48](), and deletes the consumed token using `deleteTokens` [api/server/services/AuthService.js:53]().

Diagram: Password Reset Sequence (`requestPasswordReset`, `resetPassword`, `findToken`)
```mermaid
sequenceDiagram
    participant C as "Client [RequestPasswordReset.tsx]"
    participant R as "Router"
    participant AC as "AuthController.js [resetPasswordRequestController]"
    participant AS as "AuthService.js [requestPasswordReset]"
    participant DB as "Database Models [findToken]"
    participant ES as "Email Service [sendEmail]"

    C->>R: "POST /api/auth/requestPasswordReset"
    R->>AC: "resetPasswordRequestController(req, res)"
    AC->>AS: "requestPasswordReset(email)"
    AS->>DB: "findUser(email)"
    DB-->>AS: "User found"
    AS->>AS: "generateToken()"
    AS->>DB: "createToken(PASSWORD_RESET)"
    AS->>ES: "sendEmail(resetLink)"
    ES-->>AS: "Email delivered"
    AS-->>AC: "Success response"
    AC-->>C: "Success message"

    C->>R: "POST /api/auth/resetPassword (token, newPassword)"
    R->>AC: "resetPasswordController(req, res)"
    AC->>AS: "resetPassword(token, newPassword)"
    AS->>DB: "findToken({ token, type: PASSWORD_RESET })"
    DB-->>AS: "Token record"
    AS->>DB: "updateUser(userId, hashedPassword)"
    AS->>DB: "deleteTokens(token)"
    AS-->>AC: "Password updated successfully"
    AC-->>C: "Success message"
```

Sources:
- [api/server/controllers/AuthController.js:188-189]()
- [api/server/services/AuthService.js:34-63]()

## Two-Factor Authentication (2FA)

-   **Setup & Enrollment**: Users generate TOTP secrets in profile settings, producing backup codes and verification challenges. The `enable2FA` controller handles initial setup, while `confirm2FA` finalizes it.
-   **Login Enforcement**: When `isTwoFactorEnrollmentRequired` [api/server/controllers/AuthController.js:19]() or user enrollment is active, responses return a special 2FA required status code.
-   **Client Handling**: The frontend routes users to code submission screens, sending TOTP verification payloads to finalize session minting.

Diagram: Two-Factor Authentication Workflow
```mermaid
graph TD
    A[UserInitiates2FASetup] --> B[GenerateTOTPSecret];
    B --> C[DisplayQRCodeAndBackupCodes];
    C --> D[UserSubmitsTOTPCodeForConfirmation];
    
    E[Post2FaEnable] --> F[StoreTOTPSecretAndBackupCodes];
    F --> G[ReturnSetupDetailsToClient];
    
    D --> I[Post2FaConfirm] --> J[VerifyTOTPCode];
    J -->|Valid| K[Mark2FAAsEnabledForUser];
    J -->|Invalid| L[ReturnError];
    
    M[UserAttemptsLogin] --> N[Check2FAStatus];
    N -->|2FA Enabled| O[PromptForTOTPCode];
    O --> P[Post2FaVerifyTemp] --> Q[VerifyTOTPCode];
    Q -->|Valid| R[GrantAccess];
    Q -->|Invalid| S[DenyAccess];

    A --> E;
    G --> C;
    K --> M;
```

Sources:
- [api/server/controllers/AuthController.js:16-20]()

## Client AuthContext

The React client manages global authentication state through `AuthContextProvider` [client/src/hooks/AuthContext.tsx:89-95]().

-   **State Management**: Tracks `user`, `token`, `isAuthenticated`, and `isAuthReady` [client/src/hooks/AuthContext.tsx:96-103]().
-   **Token Interceptors**: Synchronizes Axios headers with bearer tokens via `setTokenHeader` [client/src/hooks/AuthContext.tsx:127]().
-   **Navigation & Redirects**: Manages secure post-login redirects and cleans up cached TTS data or session atoms upon sign-out [client/src/hooks/AuthContext.tsx:67-75, 154-165]().

Diagram: Client AuthContext State and Mutation Mapping (`AuthContextProvider`, `setUserContext`, `useLoginUserMutation`)
```mermaid
graph TD
    subgraph ReactClient
        A[AuthContextProvider] --> B[AuthContextState];
        B -->|user, token, isAuthenticated, isAuthReady| C[useAuthContextHook];
        C --> D[LoginForm];
        C --> E[RegistrationForm];
        C --> F[ProtectedComponents];
    end

    subgraph DataLayer
        G[useLoginUserMutation] --> H[ApiAuthLogin];
        I[useRegisterUserMutation] --> J[ApiAuthRegister];
        K[useLogoutUserMutation] --> L[ApiAuthLogout];
        M[useRefreshTokenMutation] --> N[ApiAuthRefresh];
    end

    subgraph Utilities
        O[setTokenHeader] --> P[AxiosRequestInterceptor];
        Q[endSessionClientState] --> R[ClearLocalStorageAndCache];
        S[navigate] --> T[RouterNavigation];
    end

    D -->|onSubmit| G;
    E -->|onSubmit| I;
    F -->|logout| K;
    F -->|tokenExpired| M;
    B -->|tokenChange| O;
    B -->|logout| Q;
    B -->|redirect| S;
```

Sources:
- [client/src/hooks/AuthContext.tsx:43-165]()

---

# Page: Identity Providers: OpenID, Social, LDAP & SAML

# Identity Providers: OpenID, Social, LDAP & SAML

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/auth/LogoutController.js](api/server/controllers/auth/LogoutController.js)
- [api/server/controllers/auth/LogoutController.spec.js](api/server/controllers/auth/LogoutController.spec.js)
- [api/server/controllers/auth/oauth.js](api/server/controllers/auth/oauth.js)
- [api/server/controllers/auth/oauth.spec.js](api/server/controllers/auth/oauth.spec.js)
- [api/server/routes/admin/auth.js](api/server/routes/admin/auth.js)
- [api/server/routes/admin/auth.openid.test.js](api/server/routes/admin/auth.openid.test.js)
- [api/server/routes/admin/auth.refresh.test.js](api/server/routes/admin/auth.refresh.test.js)
- [api/server/services/OpenIDRefreshFlight.spec.js](api/server/services/OpenIDRefreshFlight.spec.js)
- [api/server/services/OpenIDRefreshRecovery.js](api/server/services/OpenIDRefreshRecovery.js)
- [api/server/services/OpenIDSessionRefresh.js](api/server/services/OpenIDSessionRefresh.js)
- [api/server/services/OpenIDSessionRefresh.spec.js](api/server/services/OpenIDSessionRefresh.spec.js)
- [api/server/socialLogins.js](api/server/socialLogins.js)
- [api/server/socialLogins.spec.js](api/server/socialLogins.spec.js)
- [api/strategies/appleStrategy.test.js](api/strategies/appleStrategy.test.js)
- [api/strategies/discordStrategy.js](api/strategies/discordStrategy.js)
- [api/strategies/facebookStrategy.js](api/strategies/facebookStrategy.js)
- [api/strategies/githubStrategy.js](api/strategies/githubStrategy.js)
- [api/strategies/googleStrategy.js](api/strategies/googleStrategy.js)
- [api/strategies/index.js](api/strategies/index.js)
- [api/strategies/ldapStrategy.js](api/strategies/ldapStrategy.js)
- [api/strategies/ldapStrategy.spec.js](api/strategies/ldapStrategy.spec.js)
- [api/strategies/process.js](api/strategies/process.js)
- [api/strategies/process.test.js](api/strategies/process.test.js)
- [api/strategies/samlStrategy.js](api/strategies/samlStrategy.js)
- [api/strategies/samlStrategy.spec.js](api/strategies/samlStrategy.spec.js)
- [api/strategies/socialLogin.js](api/strategies/socialLogin.js)
- [api/strategies/socialLogin.test.js](api/strategies/socialLogin.test.js)
- [e2e/specs/mock/scenarios/admin-auth-log-ids.spec.ts](e2e/specs/mock/scenarios/admin-auth-log-ids.spec.ts)
- [packages/api/src/auth/adminPkce.spec.ts](packages/api/src/auth/adminPkce.spec.ts)
- [packages/api/src/auth/exchange.spec.ts](packages/api/src/auth/exchange.spec.ts)
- [packages/api/src/auth/exchange.ts](packages/api/src/auth/exchange.ts)
- [packages/api/src/auth/googleRefresh.spec.ts](packages/api/src/auth/googleRefresh.spec.ts)
- [packages/api/src/auth/googleRefresh.ts](packages/api/src/auth/googleRefresh.ts)
- [packages/api/src/auth/ldap.ts](packages/api/src/auth/ldap.ts)
- [packages/api/src/auth/openid/delivery.spec.ts](packages/api/src/auth/openid/delivery.spec.ts)
- [packages/api/src/auth/openid/delivery.ts](packages/api/src/auth/openid/delivery.ts)
- [packages/api/src/auth/openid/errors.spec.ts](packages/api/src/auth/openid/errors.spec.ts)
- [packages/api/src/auth/openid/errors.ts](packages/api/src/auth/openid/errors.ts)
- [packages/api/src/auth/openid/flight.spec.ts](packages/api/src/auth/openid/flight.spec.ts)
- [packages/api/src/auth/openid/flight.ts](packages/api/src/auth/openid/flight.ts)
- [packages/api/src/auth/openid/index.ts](packages/api/src/auth/openid/index.ts)
- [packages/api/src/auth/openid/recovery.spec.ts](packages/api/src/auth/openid/recovery.spec.ts)
- [packages/api/src/auth/openid/recovery.ts](packages/api/src/auth/openid/recovery.ts)
- [packages/api/src/auth/openid/retry.spec.ts](packages/api/src/auth/openid/retry.spec.ts)
- [packages/api/src/auth/openid/retry.ts](packages/api/src/auth/openid/retry.ts)
- [packages/api/src/auth/openid/session.ts](packages/api/src/auth/openid/session.ts)
- [packages/api/src/auth/openid/types.ts](packages/api/src/auth/openid/types.ts)
- [packages/api/src/auth/provision.spec.ts](packages/api/src/auth/provision.spec.ts)
- [packages/api/src/auth/refresh.spec.ts](packages/api/src/auth/refresh.spec.ts)
- [packages/api/src/auth/refresh.ts](packages/api/src/auth/refresh.ts)
- [packages/api/src/auth/saml.ts](packages/api/src/auth/saml.ts)
- [packages/api/src/cache/consume.ts](packages/api/src/cache/consume.ts)
- [packages/api/src/middleware/admin.spec.ts](packages/api/src/middleware/admin.spec.ts)
- [packages/api/src/middleware/admin.ts](packages/api/src/middleware/admin.ts)
- [packages/api/src/middleware/index.ts](packages/api/src/middleware/index.ts)

</details>



This page details the implementation of various identity providers (IdPs) within LibreChat, including OpenID Connect (OIDC), social logins (Google, Facebook, GitHub, Discord, Apple), LDAP, and SAML. It covers the use of Passport.js strategies for authentication, OIDC session refresh mechanisms, proxy handling, admin exchange flows, and the configuration specifics for each IdP.

## Passport Strategies

LibreChat leverages [Passport.js](https://www.passportjs.org/) as its primary authentication middleware. Passport strategies are used to authenticate users against various identity providers, each managed via dedicated strategy files in `api/strategies/` and orchestrated through server configuration [api/server/socialLogins.js:1-146]().

### OpenID Connect (OIDC)

LibreChat supports OpenID Connect for authentication and token exchange, allowing integration with OIDC-compliant identity providers. The core implementation resides in `api/strategies/openidStrategy.js` and `api/strategies/openIdJwtStrategy.js`.

#### OIDC Strategy (`openidStrategy.js`)

The `openidStrategy.js` file defines the `CustomOpenIDStrategy` which extends `openid-client/passport`'s `OpenIDStrategy`. This custom strategy overrides:
- `currentUrl`: Ensures correct URL construction using `process.env.DOMAIN_SERVER`.
- `authorizationRequestParams`: Adds an `audience` parameter if `OPENID_AUDIENCE` is configured, generates a `nonce` if `OPENID_GENERATE_NONCE` is enabled, and forwards state parameters.

Additionally, `customFetch` wraps `undici.fetch` to support proxy dispatchers via `getOpenIdProxyDispatcher()` and cleans up non-standard `WWW-Authenticate` headers on 200 OK responses to comply strictly with RFC 7235.

```mermaid
graph TD
    "A[User Initiates OIDC Login]" --> "B[Passport.authenticate('openid')]";
    "B" --> "C[CustomOpenIDStrategy.currentUrl]";
    "C" --> "D[Construct Callback URL using DOMAIN_SERVER]";
    "B" --> "E[CustomOpenIDStrategy.authorizationRequestParams]";
    "E" --> "F[Add OPENID_AUDIENCE and NONCE to params]";
    "F" --> "G[Redirect to OIDC Provider for Authorization]";
    "G" --> "H[OIDC Provider Authenticates User]";
    "H" --> "I[OIDC Provider Redirects back to LibreChat]";
    "I" --> "J[Passport.authenticate('openid') Callback]";
    "J" --> "K[OpenIDStrategy.verify Callback]";
    "K" --> "L[Exchange Code for Tokens]";
    "L" --> "M[Extract Claims from ID Token]";
    "M" --> "N[Find User by openidId sub]";
    "N" --> "O[Find User by Email]";
    "O" --> "P[Migrate User: Add openidId]";
    "O" --> "Q[Create New User]";
    "P" --> "R[Update User Details]";
    "Q" --> "R";
    "R" --> "S[Process Avatar URL]";
    "S" --> "T[Done: User Authenticated]";
```
**OpenID Connect Authentication Flow**
Sources:
- [api/strategies/openidStrategy.js]()

#### OIDC JWT Strategy (`openIdJwtStrategy.js`)

The `openIdJwtStrategy.js` file implements a Passport JWT strategy specifically for OpenID Connect tokens. This strategy is used for stateless session management and token reuse. It extracts the JWT from the `Authorization` header as a Bearer token and verifies signatures using JWKS retrieved from the provider's `jwks_uri`.

Key aspects include:
- **Audience Validation**: Validates the JWT's audience against `OPENID_CLIENT_ID` and `OPENID_AUDIENCE` list.
- **Issuer Validation**: Validates the issuer (`iss` claim), supporting dynamic tenant ID replacement templates (`{tenantid}`).
- **Caching & Reuse**: When `OPENID_REUSE_TOKENS` is enabled, user document caching (`CacheKeys.AUTH_USER_DOC`) and cookie tracking via `openid_user_id` optimize lookup frequency.

```mermaid
graph TD
    "A[Client Request with Bearer Token]" --> "B[requireJwtAuth Middleware]";
    "B" --> "C[Check OPENID_REUSE_TOKENS and strategy]";
    "C" --> "D[Passport.authenticate('openidJwt')]";
    "C" --> "E[Passport.authenticate('jwt')]";
    "D" --> "F[openIdJwtLogin Strategy]";
    "F" --> "G[Extract JWT from Authorization Header]";
    "G" --> "H[Retrieve JWKS from OIDC Provider]";
    "H" --> "I[Verify JWT Signature and Claims]";
    "I" --> "J[Is Issuer Allowed]";
    "J" --> "K[Authentication Failed: Invalid Issuer]";
    "J" --> "L[Is User Document Cached]";
    "L" --> "M[Return Cached User]";
    "L" --> "N[Find User by openidId sub]";
    "N" --> "O[Find User by Email]";
    "O" --> "P[Migrate User: Add openidId]";
    "O" --> "Q[Authentication Failed: User Not Found]";
    "P" --> "R[Update User Details]";
    "N" --> "R";
    "R" --> "S[Cache User Document]";
    "S" --> "T[Authentication Successful]";
    "T" --> "U[tenantContextMiddleware]";
```
**OIDC JWT Authentication Flow**
Sources:
- [api/strategies/openIdJwtStrategy.js]()

#### OIDC Session Refresh, Admin Exchange & Logout

LibreChat implements mechanisms to manage OIDC sessions and cross-origin admin panel authentication flows:
- **Session Refresh**: The `configureOpenId` function in `api/server/socialLogins.js` initializes the Express session middleware backed by Redis/in-memory storage (`CacheKeys.OPENID_SESSION`) with a max age governed by `OPENID_REUSE_MAX_SESSION_AGE_MS` [api/server/socialLogins.js:31-76]().
- **Admin Exchange Code**: When an authentication callback targets the admin panel (`isAdminPanelRedirect`), standard cookie setting is bypassed. Instead, an exchange code is generated via `generateAdminExchangeCode` and sent back via query parameters [api/server/controllers/auth/oauth.js:41-71](). PKCE verification is supported for secure code exchange [packages/api/src/auth/exchange.ts:92-182]().
- **RP-Initiated Logout**: The `logoutController` handles cleanup of durable refresh tokens, session caches, and triggers OIDC end-session redirects using a cascading strategy (`id_token_hint`, `logout_hint`, or `client_id`) based on `OPENID_MAX_LOGOUT_URL_LENGTH` [api/server/controllers/auth/LogoutController.js:31-165]().

Sources:
- [api/server/socialLogins.js:31-76]()
- [api/server/controllers/auth/oauth.js:41-71]()
- [packages/api/src/auth/exchange.ts:92-182]()
- [api/server/controllers/auth/LogoutController.js:31-165]()

### Social Logins

LibreChat supports various social login providers (Google, Facebook, GitHub, Discord, Apple), initialized via `configureSocialLogins` in `api/server/socialLogins.js` [api/server/socialLogins.js:83-144]().

Each provider registers both a primary login strategy and an admin strategy variant:
- **Google**: `api/strategies/googleStrategy.js` (Strategies: `googleLogin`, `googleAdminLogin`) [api/server/socialLogins.js:91-94]()
- **Facebook**: `api/strategies/facebookStrategy.js` (Strategies: `facebookLogin`, `facebookAdminLogin`) [api/server/socialLogins.js:95-98]()
- **GitHub**: `api/strategies/githubStrategy.js` (Strategies: `githubLogin`, `githubAdminLogin`, with support for GitHub Enterprise base URLs) [api/server/socialLogins.js:99-102](), [api/strategies/githubStrategy.js:17-31]()
- **Discord**: `api/strategies/discordStrategy.js` (Strategies: `discordLogin`, `discordAdminLogin`) [api/server/socialLogins.js:103-106]()
- **Apple**: `api/strategies/appleStrategy.js` (Strategies: `appleLogin`, `appleAdminLogin`) [api/server/socialLogins.js:107-110]()

Common responsibilities handled by `socialLogin` (`api/strategies/socialLogin.js`) and user processing helpers (`api/strategies/process.js`) include OAuth state TTL enforcement, profile parsing, email domain validation (`allowedDomains`), avatar sizing/processing, and automatic user provisioning or linking [api/strategies/socialLogin.js:14-136](), [api/strategies/process.js:24-141]().

Sources:
- [api/server/socialLogins.js:83-144]()
- [api/strategies/socialLogin.js:14-136]()
- [api/strategies/process.js:24-141]()
- [api/strategies/githubStrategy.js:17-31]()

### LDAP

LibreChat supports LDAP user authentication via `api/strategies/ldapStrategy.js`, leveraging `passport-ldapauth` [api/strategies/ldapStrategy.js:2-2]().

The LDAP options structure configures connection endpoints, binding credentials, search filters (defaulting to `mail={{username}}`), search attributes, and TLS options including custom CA certificate loading (`LDAP_CA_CERT_PATH`) [api/strategies/ldapStrategy.js:70-95](). Authentication includes pre-auth domain allowlist verification and auto-provisioning [api/strategies/ldapStrategy.js:129-171]().

```mermaid
graph TD
    "A[User Submits Credentials]" --> "B[Passport.authenticate('ldapauth')]";
    "B" --> "C[LdapStrategy Binds & Searches Directory]";
    "C" --> "D[Extract User Attributes: ldapId, mail, fullName]";
    "D" --> "E[Verify Email Domain against allowedDomains]";
    "E" --> "F[Find Existing User by ldapId]";
    "F" --> "G[Provision or Update User Profile]";
    "G" --> "H[Session Established]";
```
**LDAP Authentication & Provisioning Flow**
Sources:
- [api/strategies/ldapStrategy.js:70-95]()
- [api/strategies/ldapStrategy.js:97-176]()

### SAML

LibreChat integrates with SAML 2.0 identity providers using `@node-saml/passport-saml` in `api/strategies/samlStrategy.js` [api/strategies/samlStrategy.js:6-6](). 

Configuration involves parsing SAML metadata certificates supporting RFC7468 PEM strings, raw Base64 strings, or file paths (`getCertificateContent`) [api/strategies/samlStrategy.js:50-85](). Claims extraction helpers map provider assertions to user profiles (`getSamlClaim`) [api/strategies/samlStrategy.js:94-122](), and assertions are validated through `createSamlCallback` [api/strategies/samlStrategy.js:191-196]().

Sources:
- [api/strategies/samlStrategy.js:50-122]()
- [api/strategies/samlStrategy.js:191-196]()
- [api/server/socialLogins.js:121-143]()

---

# Page: ACL, Roles & Resource Sharing

# ACL, Roles & Resource Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/controllers/PermissionsController.js](api/server/controllers/PermissionsController.js)
- [api/server/controllers/__tests__/PermissionsController.spec.js](api/server/controllers/__tests__/PermissionsController.spec.js)
- [api/server/middleware/accessResources/canAccessAgentResource.spec.js](api/server/middleware/accessResources/canAccessAgentResource.spec.js)
- [api/server/middleware/checkPeoplePickerAccess.js](api/server/middleware/checkPeoplePickerAccess.js)
- [api/server/routes/__tests__/share.spec.js](api/server/routes/__tests__/share.spec.js)
- [api/server/routes/admin/roles.js](api/server/routes/admin/roles.js)
- [api/server/routes/share.js](api/server/routes/share.js)
- [api/server/services/PermissionService.js](api/server/services/PermissionService.js)
- [api/server/services/PermissionService.spec.js](api/server/services/PermissionService.spec.js)
- [client/src/components/Conversations/ConvoOptions/ShareButton.tsx](client/src/components/Conversations/ConvoOptions/ShareButton.tsx)
- [client/src/components/Conversations/ConvoOptions/SharedLinkButton.tsx](client/src/components/Conversations/ConvoOptions/SharedLinkButton.tsx)
- [client/src/components/Skills/sidebar/SkillsAccordion.tsx](client/src/components/Skills/sidebar/SkillsAccordion.tsx)
- [e2e/specs/mock/scenarios/native-search-warning.spec.ts](e2e/specs/mock/scenarios/native-search-warning.spec.ts)
- [e2e/specs/mock/scenarios/role-delete-identity.spec.ts](e2e/specs/mock/scenarios/role-delete-identity.spec.ts)
- [packages/api/src/acl/accessControlService.ts](packages/api/src/acl/accessControlService.ts)
- [packages/api/src/acl/search.spec.ts](packages/api/src/acl/search.spec.ts)
- [packages/api/src/acl/search.ts](packages/api/src/acl/search.ts)
- [packages/api/src/admin/roles.spec.ts](packages/api/src/admin/roles.spec.ts)
- [packages/api/src/admin/roles.ts](packages/api/src/admin/roles.ts)
- [packages/api/src/app/permissions.spec.ts](packages/api/src/app/permissions.spec.ts)
- [packages/api/src/app/permissions.ts](packages/api/src/app/permissions.ts)
- [packages/api/src/cache/principals.ts](packages/api/src/cache/principals.ts)
- [packages/api/src/shared-links/access.test.ts](packages/api/src/shared-links/access.test.ts)
- [packages/api/src/shared-links/access.ts](packages/api/src/shared-links/access.ts)
- [packages/data-provider/src/accessPermissions.ts](packages/data-provider/src/accessPermissions.ts)
- [packages/data-provider/src/permissions.ts](packages/data-provider/src/permissions.ts)
- [packages/data-provider/src/roles.spec.ts](packages/data-provider/src/roles.spec.ts)
- [packages/data-provider/src/roles.ts](packages/data-provider/src/roles.ts)
- [packages/data-schemas/src/index.ts](packages/data-schemas/src/index.ts)
- [packages/data-schemas/src/methods/aclEntry.spec.ts](packages/data-schemas/src/methods/aclEntry.spec.ts)
- [packages/data-schemas/src/methods/aclEntry.ts](packages/data-schemas/src/methods/aclEntry.ts)
- [packages/data-schemas/src/methods/index.ts](packages/data-schemas/src/methods/index.ts)
- [packages/data-schemas/src/methods/role.methods.spec.ts](packages/data-schemas/src/methods/role.methods.spec.ts)
- [packages/data-schemas/src/methods/role.ts](packages/data-schemas/src/methods/role.ts)
- [packages/data-schemas/src/methods/share.test.ts](packages/data-schemas/src/methods/share.test.ts)
- [packages/data-schemas/src/methods/share.ts](packages/data-schemas/src/methods/share.ts)
- [packages/data-schemas/src/methods/userGroup.spec.ts](packages/data-schemas/src/methods/userGroup.spec.ts)
- [packages/data-schemas/src/methods/userGroup.ts](packages/data-schemas/src/methods/userGroup.ts)
- [packages/data-schemas/src/schema/aclEntry.ts](packages/data-schemas/src/schema/aclEntry.ts)
- [packages/data-schemas/src/schema/role.ts](packages/data-schemas/src/schema/role.ts)
- [packages/data-schemas/src/schema/share.ts](packages/data-schemas/src/schema/share.ts)
- [packages/data-schemas/src/types/aclEntry.ts](packages/data-schemas/src/types/aclEntry.ts)
- [packages/data-schemas/src/types/cache.ts](packages/data-schemas/src/types/cache.ts)
- [packages/data-schemas/src/types/role.ts](packages/data-schemas/src/types/role.ts)
- [packages/data-schemas/src/types/share.ts](packages/data-schemas/src/types/share.ts)

</details>



## Purpose and Scope

This page details LibreChat's Access Control List (ACL) system, role-based permissions, user groups, and resource sharing mechanisms. It covers `PermissionService`, the structure of ACL entries, how role permissions are synchronized via `updateInterfacePermissions`, user groups with transactional cache invalidation, people picker permissions, and conversation sharing via shared links with content snapshotting and file sanitization.

---

## 1. PermissionService & Effective Permissions

The `PermissionService` (`[api/server/services/PermissionService.js:22-22]`) is the central backend module for managing resource-level permissions. It implements permission checks, grants, and effective permission aggregations using bitmask permissions (`permBits`).

### Core Functions

- `grantPermission`: Grants a specific role-based permission to a principal (`USER`, `GROUP`, `ROLE`, or `PUBLIC`) for a resource (`[api/server/services/PermissionService.js:63-71]()`). It validates parameters, looks up the role via `db.findRoleByIdentifier`, and invokes `db.grantPermission` (`[api/server/services/PermissionService.js:103-123]()`).
- `checkPermission`: Verifies if a user holds the required permission bits on a resource (`[api/server/services/PermissionService.js:146-150]()`). It aggregates principals via `db.getUserPrincipals` and tests against `db.hasPermission` (`[api/server/services/PermissionService.js:154-160]()`).
- `getEffectivePermissions`: Computes the combined bitmask for a user across all associated principals on a target resource.
- `bulkUpdateResourcePermissions`: Performs multi-principal atomic updates (grants/revocations) for a given resource (`[api/server/controllers/PermissionsController.js:173-180]()`).

### Principal & Resource Types

- **Principal Types** (`[packages/data-provider/src/permissions.ts:10-15]()`): `USER`, `GROUP`, `ROLE`, `PUBLIC`.
- **Resource Types** (`[packages/data-provider/src/permissions.ts:17-34]()`): `AGENT`, `PROMPTGROUP`, `SKILL`, `MCP_SERVER`, `CONVERSATION`, `FILE`, `USER_GROUP`, `ACCESS_ROLE`, `SHARE`, etc.
- **Permission Bits** (`[packages/data-provider/src/permissions.ts:36-54]()`): Bitmasks including `VIEW` (1), `EDIT` (2), `DELETE` (4), `CREATE` (8), `SHARE` (16), `SHARE_PUBLIC` (32), `USE` (64), `CONFIGURE_OBO` (128).

Title: "Permission Check Natural Language to Code Mapping"
```mermaid
graph TD
    subgraph "Code Entity Space"
        Req["HTTP Request / Controller"] --> PS["PermissionService.checkPermission"]
        PS --> GP["db.getUserPrincipals"]
        GP --> HP["db.hasPermission"]
        HP --> DB["AclEntry Model"]
    end

    subgraph "Natural Language Space"
        UserReq["User requests resource access"] --> CheckAuth["Evaluate user/group/role permissions"]
        CheckAuth --> QueryACL["Query Access Control List"]
        QueryACL --> AccessGranted["Allow / Deny access"]
    end

    PS -.-> CheckAuth
    HP -.-> QueryACL
    DB -.-> AccessGranted
```
Sources:
- [api/server/services/PermissionService.js:22-22]()
- [api/server/services/PermissionService.js:63-71]()
- [api/server/services/PermissionService.js:103-123]()
- [api/server/services/PermissionService.js:146-150]()
- [api/server/services/PermissionService.js:154-160]()
- [api/server/controllers/PermissionsController.js:173-180]()
- [packages/data-provider/src/permissions.ts:10-54]()

---

## 2. ACL Entries & Schema

ACL entries link principals to resources with specific permission bitmasks (`permBits`). The underlying schema and methods are implemented in `[packages/data-schemas/src/methods/aclEntry.ts]()`.

Title: "ACL Entry ER Diagram"
```mermaid
erDiagram
    AclEntry {
        ObjectId _id PK
        string principalType
        ObjectId principalId FK
        string principalModel
        string resourceType
        ObjectId resourceId FK
        number permBits
        ObjectId roleId FK
        ObjectId grantedBy FK
        Date grantedAt
    }
    User {
        ObjectId _id PK
        string email
    }
    Group {
        ObjectId _id PK
        string name
    }
    AccessRole {
        ObjectId _id PK
        string identifier
        number permBits
    }

    AclEntry }|--o{ User : "principalId"
    AclEntry }|--o{ Group : "principalId"
    AclEntry }|--o{ AccessRole : "roleId"
```
Sources:
- [packages/data-schemas/src/methods/aclEntry.ts]()
- [packages/data-schemas/src/methods/aclEntry.spec.ts:47-67]()

---

## 3. Role Permissions & Synchronization

System roles (`USER`, `ADMIN`) and custom access roles define baseline permissions (`[packages/data-provider/src/roles.ts:10-11]()`). Configuration values from `librechat.yaml` are synchronized to database role documents via `updateInterfacePermissions` (`[packages/api/src/app/permissions.ts:104-127]()`).

### Precedence & Native Search Warnings
1. Explicit user configuration (`librechat.yaml`).
2. Role-specific defaults (`roleDefaults`).
3. Interface schema defaults.

Additionally, `updateInterfacePermissions` inspects `interface.webSearch` and logs warnings via `warnNativeWebSearchDenied` if model specs require native web search while the role permissions block it (`[packages/api/src/app/permissions.ts:80-102]()`).

Title: "Role Permissions Synchronization Flow"
```mermaid
graph TD
    Config["AppConfig (librechat.yaml)"] --> UIP["updateInterfacePermissions()"]
    UIP --> Roles["SystemRoles.USER / ADMIN"]
    Roles --> UpdateRole["updateAccessPermissions()"]
    UpdateRole --> DB["AccessRole / Role Collection in DB"]
```
Sources:
- [packages/data-provider/src/roles.ts:10-11]()
- [packages/api/src/app/permissions.ts:80-137]()
- [packages/api/src/app/permissions.spec.ts:65-70]()
- [packages/data-schemas/src/methods/role.ts:111-140]()

---

## 4. User Groups & Transactional Caching

User groups allow grouping multiple users for collective permission management. Group methods are implemented in `[packages/data-schemas/src/methods/userGroup.ts:169-184]()`.

- **Key Operations**: `findGroupById`, `findGroupByExternalId`, `findGroupsByNamePattern`, `createGroup`, `addUserToGroup`.
- **Transactional Invalidation**: Cache drops for membership modifications are deferred until transaction commit using `runAfterTransaction` (`[packages/data-schemas/src/methods/userGroup.ts:90-108]()`).

Title: "User Group Cache Invalidation Natural Language to Code Mapping"
```mermaid
graph TD
    subgraph "Code Entity Space"
        UGM["createUserGroupMethods()"] --> AddUser["addUserToGroup()"]
        AddUser --> Rat["runAfterTransaction()"]
        Rat --> Cache["Invalidate Member Caches"]
    end

    subgraph "Natural Language Space"
        AdminAction["Admin adds user to group"] --> UpdateDB["Update group document"]
        UpdateDB --> Commit["Transaction commits successfully"]
        Commit --> ClearCache["Evict stale group membership cache"]
    end

    AddUser -.-> AdminAction
    Rat -.-> Commit
    Cache -.-> ClearCache
```
Sources:
- [packages/data-schemas/src/methods/userGroup.ts:90-108]()
- [packages/data-schemas/src/methods/userGroup.ts:111-166]()
- [packages/data-schemas/src/methods/userGroup.ts:169-184]()

---

## 5. People Picker & Resource Granting

The People Picker UI component allows users to search and select users, groups, or roles when sharing resources.
- **Controller & Service Integration**: Requests are handled by `updateResourcePermissions` in `[api/server/controllers/PermissionsController.js:70-77]()`, which validates inputs and calls `bulkUpdateResourcePermissions` (`[api/server/controllers/PermissionsController.js:173-180]()`).
- **Configuration**: Enabled types (users, groups, roles) are governed by `interface.peoplePicker` settings in `librechat.yaml` (`[packages/api/src/app/permissions.spec.ts:38-48]()`).
- **Client Integration**: Managed via `GenericGrantAccessDialog` (`[client/src/components/Sharing/GenericGrantAccessDialog.tsx:39-72]()`) and state synchronization handlers (`[client/src/components/Sharing/GenericGrantAccessDialog.tsx:185-205]()`).

Sources:
- [api/server/controllers/PermissionsController.js:70-180]()
- [packages/api/src/app/permissions.spec.ts:38-48]()
- [client/src/components/Sharing/GenericGrantAccessDialog.tsx:39-72]()
- [client/src/components/Sharing/GenericGrantAccessDialog.tsx:185-205]()

---

## 6. Shared Links & Content Sanitization

Shared links enable public or restricted sharing of conversation threads. The share router is defined in `[api/server/routes/share.js:1-62]()`.

- **Creation**: `createSharedLink` (`[packages/data-schemas/src/methods/share.ts:151-194]()`) generates a `shareId`, snapshots messages, and sanitizes file attachments by stripping sensitive internal keys (`[packages/data-schemas/src/methods/share.ts:117-132]()`).
- **Access Control & Expiration**: Enforced by `canAccessSharedLink` middleware (`[api/server/routes/share.js:52]()`) and expiration checking (`[api/server/routes/share.js:18-19]()`).
- **Forking**: Viewers can fork shared conversations back into their own workspace via `forkSharedConversation` (`[api/server/routes/share.js:54]()`).

Title: "Shared Link Creation Flow"
```mermaid
graph TD
    Req["POST /api/share/create"] --> Check["checkSharedLinksAccess"]
    Check --> Preflight["createShareContentPreflight"]
    Preflight --> Create["shareMethods.createSharedLink"]
    Create --> Snapshot["Snapshot Messages & Files"]
    Snapshot --> DB["Store SharedLink Document"]
    DB --> Res["Return shareId URL"]
```
Sources:
- [api/server/routes/share.js:1-62]()
- [packages/data-schemas/src/methods/share.ts:117-194]()

---

# Page: Files, Media & Storage

# Files, Media & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/services/Files/process.js](api/server/services/Files/process.js)
- [api/server/services/Files/process.spec.js](api/server/services/Files/process.spec.js)
- [api/server/services/Files/strategies.js](api/server/services/Files/strategies.js)
- [client/src/data-provider/Files/mutations.ts](client/src/data-provider/Files/mutations.ts)
- [client/src/hooks/Conversations/__tests__/useNewChat.spec.ts](client/src/hooks/Conversations/__tests__/useNewChat.spec.ts)
- [client/src/hooks/Conversations/useNewChat.ts](client/src/hooks/Conversations/useNewChat.ts)
- [client/src/hooks/Files/__tests__/useFileHandling.test.ts](client/src/hooks/Files/__tests__/useFileHandling.test.ts)
- [client/src/hooks/Files/useFileHandling.ts](client/src/hooks/Files/useFileHandling.ts)
- [client/src/utils/__tests__/retainedFileDeletions.spec.ts](client/src/utils/__tests__/retainedFileDeletions.spec.ts)
- [client/src/utils/files.ts](client/src/utils/files.ts)
- [e2e/specs/mock/scenarios/upload-error-toast.spec.ts](e2e/specs/mock/scenarios/upload-error-toast.spec.ts)
- [packages/api/src/files/code/delete.spec.ts](packages/api/src/files/code/delete.spec.ts)
- [packages/api/src/files/code/delete.ts](packages/api/src/files/code/delete.ts)
- [packages/api/src/files/index.ts](packages/api/src/files/index.ts)
- [packages/client/src/components/Toast.tsx](packages/client/src/components/Toast.tsx)
- [packages/client/src/components/__tests__/Toast.spec.tsx](packages/client/src/components/__tests__/Toast.spec.tsx)
- [packages/client/src/hooks/useLocalize.ts](packages/client/src/hooks/useLocalize.ts)
- [packages/client/src/hooks/useToast.ts](packages/client/src/hooks/useToast.ts)
- [packages/client/src/store.ts](packages/client/src/store.ts)
- [packages/data-provider/src/file-config.spec.ts](packages/data-provider/src/file-config.spec.ts)
- [packages/data-provider/src/file-config.ts](packages/data-provider/src/file-config.ts)
- [packages/data-provider/src/types/files.ts](packages/data-provider/src/types/files.ts)

</details>



This page provides a high-level overview of how LibreChat handles file uploads, various storage strategies, and multimodal encoding. It covers the core components involved in managing files, from their initial upload to their processing and storage, and how they integrate with different services. For detailed information on specific aspects, please refer to the linked child pages.

Sources:
- [packages/data-provider/src/types/files.ts:1-20]()
- [api/server/services/Files/process.js:1-30]()

## Upload Pipeline & Storage Strategies

LibreChat implements a modular file upload pipeline supporting multiple storage backends defined in `FileSources` [packages/data-provider/src/types/files.ts:5-20](). The `api/server/services/Files/process.js` module orchestrates file sanitization, processing, and interactions with underlying storage strategies. Filename sanitization is standardized globally via `createSanitizedUploadWrapper` [api/server/services/Files/process.js:89-102]().

Storage strategies manage operations like upload, deletion, and stream retrieval across local storage, Firebase, Azure Blob, Amazon S3, CloudFront CDN, and vector databases. The `getStrategyFunctions` utility [api/server/services/Files/strategies.js:78-222]() provides the appropriate handlers for each `FileSource`. Avatars, message attachments, and tool resources are managed through these strategies with strict permission checks and retention policies.

For details, see [Upload Pipeline & Storage Strategies](#6.1).

Sources:
- [packages/data-provider/src/types/files.ts:5-20]()
- [api/server/services/Files/process.js:89-102]()
- [api/server/services/Files/strategies.js:78-222]()

## Encoding, OCR, RAG & Vector Search

LibreChat supports multimodal capabilities by processing various media formats, including documents, images, audio, and video, as outlined in `fullMimeTypesList` [packages/data-provider/src/file-config.ts:37-103](). The system performs document extraction and Optical Character Recognition (OCR) using supported providers and configuration parameters, with `ocr.supportedMimeTypes` [packages/data-provider/src/types/files.ts:91-93]() defining eligible file types.

Extracted text and embedded files feed into Retrieval-Augmented Generation (RAG) and vector search pipelines (`FileSources.vectordb`) [packages/data-provider/src/types/files.ts:13](). Agents can query indexed content to supply relevant context during execution through resource priming. The `getUploadExtractedTextPlan` function [api/server/services/Files/process.js:40]() determines the appropriate extraction method (OCR, RAG, or document parser).

For details, see [Encoding, OCR, RAG & Vector Search](#6.2).

Sources:
- [packages/data-provider/src/file-config.ts:37-103]()
- [packages/data-provider/src/types/files.ts:5-20]()
- [packages/data-provider/src/types/files.ts:91-93]()
- [api/server/services/Files/process.js:40]()

## Speech: STT and TTS

Speech-to-Text (STT) and Text-to-Speech (TTS) integration allows voice-based interactions within the chat interface. The `STTService` [api/server/services/Files/process.js:77]() handles the ingestion and transcription of audio buffers using backend audio processing pipelines. Client-side audio hooks and recorders interface with these backend endpoints to support streaming and playback. The `stt.supportedMimeTypes` [packages/data-provider/src/types/files.ts:98-100]() configuration dictates which audio formats are supported for transcription.

For details, see [Speech: STT and TTS](#6.3).

Sources:
- [api/server/services/Files/process.js:77]()
- [packages/data-provider/src/types/files.ts:98-100]()

### File Upload and Processing Flow

The following diagram bridges natural language upload concepts to the specific code functions and routes responsible for handling uploads in the backend codebase.

Title: File Upload and Processing Flow
```mermaid
graph TD
    Client["ClientUploadRequest (useUploadFileMutation)"] --> Route["POST /files (api/server/routes/files/files.js)"];
    Route --> Auth["verifyAgentUploadPermission"];
    Auth --> Endpoint["resolveUploadEndpoint"];
    Endpoint --> Process["processAgentFileUpload (api/server/services/Files/process.js)"];
    Process --> Sanitize["sanitizeFilename"];
    Sanitize --> StrategyMap["getStrategyFunctions (api/server/services/Files/strategies.js)"];
    StrategyMap --> Storage["handleFileUpload (e.g., uploadFileToS3)"];
    Storage --> Parse["extractFileContent"];
    Parse --> DB["updateFile (db.File.update)"];
    DB --> Response["sendUploadSuccess"];

    subgraph "Code Entity Space"
        Route
        Auth
        Endpoint
        Process
        Sanitize
        StrategyMap
        Storage
        Parse
        DB
        Response
    end
```
Sources:
- [api/server/services/Files/process.js:89-102]()
- [api/server/services/Files/strategies.js:78-222]()
- [client/src/data-provider/Files/mutations.ts:20-49]()

### File Deletion and Retention

File deletion utilizes `enqueueDeleteOperation` and `getDeleteMethod` to safely execute deletions across primary and secondary storage targets [api/server/services/Files/process.js:116-182]().

Title: File Deletion and Retention Flow
```mermaid
graph TD
    DeleteReq["UserDeleteRequest (useDeleteFilesMutation)"] --> ApiRoute["DELETE /files Route"];
    ApiRoute --> ProcessDel["processDeleteRequest"];
    ProcessDel --> GetDeleter["getDeleteMethod (api/server/services/Files/process.js)"];
    GetDeleter --> Enqueue["enqueueDeleteOperation"];
    Enqueue --> StrategyDelete["deleteFile (e.g., deleteFileFromS3)"];
    StrategyDelete --> RemoveDB["Database Record Removal (db.File.deleteMany)"];

    subgraph "Retention Sweep Engine"
        Leader["isLeader Check"] --> Sweep["sweepExpiredFilesWithDeps"];
        Sweep --> ProcessDel;
    end

    subgraph "Code Entity Space"
        ApiRoute
        ProcessDel
        GetDeleter
        Enqueue
        StrategyDelete
        RemoveDB
        Leader
        Sweep
    end
```
Sources:
- [api/server/services/Files/process.js:116-182]()
- [client/src/data-provider/Files/mutations.ts:180-187]()

### File Access Control

File access relies on middleware and schema scopes to verify file ownership and agent-based permissions before returning assets to clients.

Title: File Access Control Flow
```mermaid
graph TD
    Request["FileAccessRequest"] --> Middleware["fileAccessMiddleware"];
    Middleware --> CheckId["Verify file_id and userId"];
    CheckId --> Retrieve["Retrieve MongoFile (db.File.findById)"];
    Retrieve --> CheckTenant["Verify tenantId"];
    CheckTenant --> CheckOwner["Check File Ownership"];
    CheckOwner -- "Not Owner" --> AgentCheck["filterFilesByAgentAccess"];
    CheckOwner -- "Owner" --> Grant["Grant Access"];
    AgentCheck -- "Allowed" --> Grant;
    AgentCheck -- "Denied" --> Reject["Return 403/404 Error"];

    subgraph "Code Entity Space"
        Request
        Middleware
        CheckId
        Retrieve
        CheckTenant
        CheckOwner
        AgentCheck
        Grant
        Reject
    end
```
Sources:
- [packages/api/src/files/access.ts:1-40]() (example of file access logic)

---

# Page: Upload Pipeline & Storage Strategies

# Upload Pipeline & Storage Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/middleware/accessResources/fileAccess.js](api/server/middleware/accessResources/fileAccess.js)
- [api/server/middleware/accessResources/fileAccess.spec.js](api/server/middleware/accessResources/fileAccess.spec.js)
- [api/server/routes/files/files.agents.test.js](api/server/routes/files/files.agents.test.js)
- [api/server/routes/files/files.js](api/server/routes/files/files.js)
- [api/server/routes/files/files.test.js](api/server/routes/files/files.test.js)
- [api/server/routes/files/images.js](api/server/routes/files/images.js)
- [api/server/routes/files/preview.spec.js](api/server/routes/files/preview.spec.js)
- [api/server/services/Files/permissions.js](api/server/services/Files/permissions.js)
- [api/server/services/Files/permissions.spec.js](api/server/services/Files/permissions.spec.js)
- [api/server/services/Files/process.js](api/server/services/Files/process.js)
- [api/server/services/Files/process.spec.js](api/server/services/Files/process.spec.js)
- [api/server/services/Files/strategies.js](api/server/services/Files/strategies.js)
- [api/server/utils/files.js](api/server/utils/files.js)
- [api/server/utils/files.spec.js](api/server/utils/files.spec.js)
- [client/src/Providers/DragDropContext.tsx](client/src/Providers/DragDropContext.tsx)
- [client/src/Providers/UploadModalContext.tsx](client/src/Providers/UploadModalContext.tsx)
- [client/src/Providers/__tests__/DragDropContext.spec.tsx](client/src/Providers/__tests__/DragDropContext.spec.tsx)
- [client/src/Providers/index.ts](client/src/Providers/index.ts)
- [client/src/components/Chat/Input/Files/DragDropModal.tsx](client/src/components/Chat/Input/Files/DragDropModal.tsx)
- [client/src/components/Chat/Input/Files/DragDropWrapper.tsx](client/src/components/Chat/Input/Files/DragDropWrapper.tsx)
- [client/src/components/Chat/Input/Files/__tests__/DragDropModal.spec.tsx](client/src/components/Chat/Input/Files/__tests__/DragDropModal.spec.tsx)
- [client/src/data-provider/Files/mutations.ts](client/src/data-provider/Files/mutations.ts)
- [client/src/data-provider/Files/queries.ts](client/src/data-provider/Files/queries.ts)
- [client/src/hooks/Conversations/__tests__/useNewChat.spec.ts](client/src/hooks/Conversations/__tests__/useNewChat.spec.ts)
- [client/src/hooks/Conversations/useNewChat.ts](client/src/hooks/Conversations/useNewChat.ts)
- [client/src/hooks/Files/__tests__/useFileHandling.test.ts](client/src/hooks/Files/__tests__/useFileHandling.test.ts)
- [client/src/hooks/Files/useDragHelpers.ts](client/src/hooks/Files/useDragHelpers.ts)
- [client/src/hooks/Files/useFileHandling.ts](client/src/hooks/Files/useFileHandling.ts)
- [client/src/hooks/Files/useFileUploadRouter.ts](client/src/hooks/Files/useFileUploadRouter.ts)
- [client/src/hooks/Files/useUploadOptions.ts](client/src/hooks/Files/useUploadOptions.ts)
- [client/src/utils/__tests__/retainedFileDeletions.spec.ts](client/src/utils/__tests__/retainedFileDeletions.spec.ts)
- [client/src/utils/files.ts](client/src/utils/files.ts)
- [e2e/specs/mock/scenarios/upload-error-toast.spec.ts](e2e/specs/mock/scenarios/upload-error-toast.spec.ts)
- [packages/api/src/files/code/delete.spec.ts](packages/api/src/files/code/delete.spec.ts)
- [packages/api/src/files/code/delete.ts](packages/api/src/files/code/delete.ts)
- [packages/api/src/files/index.ts](packages/api/src/files/index.ts)
- [packages/api/src/utils/files.spec.ts](packages/api/src/utils/files.spec.ts)
- [packages/api/src/utils/files.ts](packages/api/src/utils/files.ts)
- [packages/client/src/components/Toast.tsx](packages/client/src/components/Toast.tsx)
- [packages/client/src/components/__tests__/Toast.spec.tsx](packages/client/src/components/__tests__/Toast.spec.tsx)
- [packages/client/src/hooks/useLocalize.ts](packages/client/src/hooks/useLocalize.ts)
- [packages/client/src/hooks/useToast.ts](packages/client/src/hooks/useToast.ts)
- [packages/client/src/store.ts](packages/client/src/store.ts)
- [packages/data-provider/src/file-config.spec.ts](packages/data-provider/src/file-config.spec.ts)
- [packages/data-provider/src/file-config.ts](packages/data-provider/src/file-config.ts)
- [packages/data-provider/src/types/files.ts](packages/data-provider/src/types/files.ts)

</details>



This page details LibreChat's file upload pipeline, request routing (`process.js`), `multer` middleware integration, local/Firebase/Azure/S3/OpenAI CRUD strategies, avatar processing, permission layers, background expiration sweeping, and client-side drag-and-drop upload workflows (`DragDropModal`, `useFileHandling`).

---

## File Upload Routing and Processing

The file upload process in LibreChat is orchestrated through Express API routers such as `api/server/routes/files/files.js` [api/server/routes/files/files.js:61-94](). The core logic for processing file uploads and deletions resides in `api/server/services/Files/process.js` [api/server/services/Files/process.js:1-174]().

### Request Flow & Client Drag-Drop Integration

When a user initiates a file upload from the client via drag-and-drop or the attachment picker, the request lifecycle proceeds as follows:

1. **Client Preparation & Drag-Drop Modal**: The `DragDropModal` component [client/src/components/Chat/Input/Files/DragDropModal.tsx:27-120]() identifies upload types, tool resource targets (e.g., `EToolResources.file_search`, `EToolResources.execute_code`), and invokes `useFileHandling` [client/src/hooks/Files/useFileHandling.ts:1-183]().
2. **Client-side Queue & Resizing**: The `useFileHandling` hook manages batch validations, duplication checks, and image compression before dispatching multipart requests.
3. **Server Routing & Middleware**: Incoming requests hit `router.post('/')` or other routes in `api/server/routes/files/files.js` [api/server/routes/files/files.js:61-94](). The `fileAccess` middleware [api/server/routes/files/files.js:50-51]() verifies resource ownership.
4. **Authorization & Policy Enforcement**: Permission checkers validate agent bindings and tool capabilities.
5. **Processing Service**: The upload is handed to `processFileUpload` or `processAgentFileUpload` [api/server/services/Files/process.js:41-44]() which coordinates sanitization, storage strategy resolution, text extraction, and database persistence.

Title: Upload Pipeline Code Architecture
```mermaid
graph TD
    Client["DragDropModal.tsx"] -->|Dispatch| Hook["useFileHandling.ts"]
    Hook -->|MultipartPOST| Router["files.js"]
    Router -->|Middleware| Access["fileAccess.js"]
    Access -->|Validated| Proc["process.js"]
    Proc -->|Sanitize| Sanit["sanitizeFilename"]
    Proc -->|StrategyLookup| Strat["strategies.js"]
    Strat -->|Persist| DB["db.File.create"]
```
Sources:
- [api/server/routes/files/files.js:50-94]()
- [api/server/services/Files/process.js:41-44]()
- [client/src/hooks/Files/useFileHandling.ts:1-183]()
- [client/src/components/Chat/Input/Files/DragDropModal.tsx:27-120]()

---

## Multer Integration & Multipart Form Handling

LibreChat uses `multer` configured with memory storage to handle `multipart/form-data` uploads across endpoints.

* **Memory Storage**: Files are captured into memory buffers via `multer({ storage: multer.memoryStorage() })`.
* **Sanitization Wrapper**: `createSanitizedUploadWrapper` [api/server/services/Files/process.js:89-102]() wraps storage strategy upload functions, ensuring every filename is cleaned via `sanitizeFilename` [api/server/services/Files/process.js:97-97]() to prevent path traversal and maintain consistency.

Title: Multer Memory Storage Flow
```mermaid
graph TD
    Multipart["MultipartFormRequest"] --> MulterMiddleware["multer.memoryStorage"]
    MulterMiddleware --> ReqFile["req.file Buffer"]
    ReqFile --> Wrapper["createSanitizedUploadWrapper"]
    Wrapper --> Sanitizer["sanitizeFilename"]
    Sanitizer --> StorageUpload["uploadFunction"]
```
Sources:
- [api/server/services/Files/process.js:89-102]()

---

## Storage Strategies & CRUD Operations

LibreChat abstracts storage operations via `getStrategyFunctions`, supporting multiple backend providers mapped via `FileSources` [packages/data-provider/src/types/files.ts:5-20]().

| Strategy Source | Key Functions & Modules | Description |
| :--- | :--- | :--- |
| **Local** (`local`) | `uploadLocalFile`, `saveLocalBuffer`, `deleteLocalFile`, `getLocalFileStream` [api/server/services/Files/process.js:71-79]() | Stores files directly on the server's local file system. |
| **Firebase** (`firebase`) | `uploadFileToFirebase`, `saveBufferToFirebase`, `deleteFirebaseFile` [api/server/services/Files/process.js:71-79]() | Integrates with Google Firebase Storage buckets. |
| **Azure** (`azure`, `azure_blob`) | `uploadFileToAzure`, `saveBufferToAzure`, `deleteFileFromAzure` [api/server/services/Files/process.js:71-79]() | Manages blobs in Azure Blob Storage. |
| **S3 & CloudFront** (`s3`, `cloudfront`) | `uploadFileToS3`, `saveBufferToS3`, `deleteFileFromS3`, `getS3FileStream` [api/server/services/Files/process.js:71-79]() | Uploads to Amazon S3 with optional CloudFront CDN delivery. |
| **OpenAI** (`openai`, `azure`) | `uploadOpenAIFile`, `deleteOpenAIFile`, `getOpenAIFileStream` [api/server/services/Files/process.js:69-71]() | Direct upload to OpenAI Assistants/Vector stores. |
| **VectorDB** (`vectordb`) | `uploadVectors`, `deleteVectors` [api/server/services/Files/process.js:71-79]() | Processes text/documents into vector database embeddings. |
| **Code Environment** (`execute_code`) | `uploadCodeEnvFile`, `deleteCodeEnvFile`, `getCodeOutputDownloadStream` [api/server/services/Files/process.js:58-60]() | Mounts files into agent code execution sandboxes. |

Sources:
- [packages/data-provider/src/types/files.ts:5-20]()
- [api/server/services/Files/process.js:58-79]()

---

## Avatar Management & Image Processing

User and agent avatars are processed using specialized image utilities.

* **Processing Pipeline**: Image resizing, format conversion (e.g., via `resizeAndConvert` or `convertImage`), and storage management are handled through file and image utilities [api/server/services/Files/process.js:63-67]().
* **Database Sync**: Once stored, the user or agent record is updated with the persistent avatar URL or reference.

Title: Avatar Processing Workflow
```mermaid
graph TD
    Upload["AvatarUploadRequest"] --> Process["processAvatar"]
    Process --> Resize["resizeAndConvert"]
    Resize --> Store["saveBuffer"]
    Store --> Update["UpdateUserAgentRecord"]
```
Sources:
- [api/server/services/Files/process.js:63-67]()

---

## Permissions & Content Validation

File operations enforce strict ACLs and content policies:

* **File Access Middleware**: `fileAccess` intercepts requests to ensure callers own the target file or possess appropriate resource grants [api/server/routes/files/files.js:50-51]().
* **Agent Upload Permissions**: `verifyAgentUploadPermission` and `checkToolResourceUploadPermission` validate that agent tool resource configurations allow attachments [api/server/routes/files/files.js:17-23]().
* **Content Inspection**: `assertUploadContentAllowed` checks uploaded payloads against PII patterns and active file policies [api/server/routes/files/files.js:20-21]().

Sources:
- [api/server/routes/files/files.js:17-51]()

---

## Sweeping Expired Files & TTL Retention

To manage storage constraints, LibreChat provides automated file sweeping:

* **Expiration Tracking**: Files assigned an `expiresAt` or `expiredAt` timestamp [packages/data-provider/src/types/files.ts:173-195]() are targeted by retention jobs.
* **Leader Election**: Background sweeps use leader election (`isLeader`) to ensure only a single cluster instance executes `sweepExpiredFiles` [api/server/services/Files/process.js:51-61]() at any given time.
* **Concurrency Controls**: Cleanup tasks adhere to concurrency limits such as `DEFAULT_SKILL_IMPORT_CLEANUP_CONCURRENCY` [packages/data-provider/src/file-config.ts:8-11]() during blob deletions.

Title: Expired File Sweep Pipeline
```mermaid
graph TD
    Trigger["ScheduledBackgroundJob"] --> CheckLeader["isLeader"]
    CheckLeader -->|LeaderTrue| Sweep["sweepExpiredFilesWithDeps"]
    Sweep --> Find["QueryExpiredFiles"]
    Find --> Delete["DeleteFileFromStorage"]
    Delete --> RemoveDB["RemoveRecordFromDatabase"]
```
Sources:
- [packages/data-provider/src/file-config.ts:8-11]()
- [api/server/services/Files/process.js:51-61]()
- [packages/data-provider/src/types/files.ts:173-195]()

---

# Page: Encoding, OCR, RAG & Vector Search

# Encoding, OCR, RAG & Vector Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app/clients/prompts/createContextHandlers.js](api/app/clients/prompts/createContextHandlers.js)
- [api/app/clients/prompts/createContextHandlers.spec.js](api/app/clients/prompts/createContextHandlers.spec.js)
- [api/app/clients/tools/util/fileSearch.js](api/app/clients/tools/util/fileSearch.js)
- [api/server/middleware/moderateText.js](api/server/middleware/moderateText.js)
- [api/server/middleware/moderateText.spec.js](api/server/middleware/moderateText.spec.js)
- [api/server/routes/agents/chat.js](api/server/routes/agents/chat.js)
- [api/server/services/Files/VectorDB/crud.js](api/server/services/Files/VectorDB/crud.js)
- [api/server/services/Files/images/encode.js](api/server/services/Files/images/encode.js)
- [api/server/services/Files/images/encode.spec.js](api/server/services/Files/images/encode.spec.js)
- [api/test/app/clients/tools/util/fileSearch.test.js](api/test/app/clients/tools/util/fileSearch.test.js)
- [client/src/components/SidePanel/Agents/Search/ApiKeyDialog.test.tsx](client/src/components/SidePanel/Agents/Search/ApiKeyDialog.test.tsx)
- [client/src/components/SidePanel/Agents/Search/ApiKeyDialog.tsx](client/src/components/SidePanel/Agents/Search/ApiKeyDialog.tsx)
- [client/src/hooks/Plugins/useAuthSearchTool.ts](client/src/hooks/Plugins/useAuthSearchTool.ts)
- [packages/api/src/files/encode/audio.ts](packages/api/src/files/encode/audio.ts)
- [packages/api/src/files/encode/document.spec.ts](packages/api/src/files/encode/document.spec.ts)
- [packages/api/src/files/encode/document.ts](packages/api/src/files/encode/document.ts)
- [packages/api/src/files/encode/image.spec.ts](packages/api/src/files/encode/image.spec.ts)
- [packages/api/src/files/encode/image.ts](packages/api/src/files/encode/image.ts)
- [packages/api/src/files/encode/index.ts](packages/api/src/files/encode/index.ts)
- [packages/api/src/files/encode/memoryGuard.spec.ts](packages/api/src/files/encode/memoryGuard.spec.ts)
- [packages/api/src/files/encode/memoryGuard.ts](packages/api/src/files/encode/memoryGuard.ts)
- [packages/api/src/files/encode/utils.spec.ts](packages/api/src/files/encode/utils.spec.ts)
- [packages/api/src/files/encode/utils.ts](packages/api/src/files/encode/utils.ts)
- [packages/api/src/files/encode/video.ts](packages/api/src/files/encode/video.ts)
- [packages/api/src/files/filter.spec.ts](packages/api/src/files/filter.spec.ts)
- [packages/api/src/files/filter.ts](packages/api/src/files/filter.ts)
- [packages/api/src/files/rag/context.spec.ts](packages/api/src/files/rag/context.spec.ts)
- [packages/api/src/files/rag/context.ts](packages/api/src/files/rag/context.ts)
- [packages/api/src/files/rag/search.ts](packages/api/src/files/rag/search.ts)
- [packages/api/src/middleware/messageFilterPii.spec.ts](packages/api/src/middleware/messageFilterPii.spec.ts)
- [packages/api/src/middleware/messageFilterPii.ts](packages/api/src/middleware/messageFilterPii.ts)
- [packages/api/src/types/files.ts](packages/api/src/types/files.ts)
- [packages/api/src/web/web.spec.ts](packages/api/src/web/web.spec.ts)
- [packages/api/src/web/web.ts](packages/api/src/web/web.ts)
- [packages/data-provider/src/types/web.ts](packages/data-provider/src/types/web.ts)
- [packages/data-schemas/src/app/web.spec.ts](packages/data-schemas/src/app/web.spec.ts)
- [packages/data-schemas/src/app/web.ts](packages/data-schemas/src/app/web.ts)
- [packages/data-schemas/src/types/web.ts](packages/data-schemas/src/types/web.ts)

</details>



This page details LibreChat's capabilities for processing and leveraging various media types, including documents, images, audio, and video. It covers the encoding mechanisms for multimodal AI models, the integration of Mistral OCR for text extraction, the file search tool for Retrieval Augmented Generation (RAG), and the context handlers for vector databases and citations.

## Multimodal Encoding

LibreChat supports encoding various media types (documents, images, audio, video) to be sent as input to multimodal AI models. The encoding process adapts to the specific requirements of different providers and models.

### Document Encoding

Document encoding is handled by `encodeAndFormatDocuments` [packages/api/src/files/encode/document.ts:198-203](). This function takes a list of files and provider-specific parameters to convert documents into a format suitable for the target AI model.

**Supported Document Types and Providers:**

*   **Anthropic**: Only accepts PDFs as base64 documents and textual types as plain text. Other binary document types are skipped.
    *   `getAnthropicDocumentSource` [packages/api/src/files/encode/document.ts:143-165]() determines the source type (`base64` or `text`).
    *   `usesAnthropicDocumentCapabilities` [packages/api/src/files/encode/document.ts:171-176]() checks if the provider or model has Anthropic's document capabilities.
*   **Google/VertexAI**: Documents are formatted as `media` blocks with `mimeType` and `data` (base64 content) [packages/api/src/types/files.ts:80-84]().
*   **OpenAI-like Providers (excluding Azure)**: Documents are formatted as `file` blocks with `filename` and `file_data` (base64 content) [packages/api/src/types/files.ts:87-93]().
*   **OpenAI Responses API**: Documents are formatted as `input_file` blocks [packages/api/src/types/files.ts:101-106]().
*   **Bedrock**: Only encodes types specified in `bedrockDocumentFormats` [packages/api/src/files/encode/document.ts:1-9]().
    *   `validateBedrockDocument` is used for validation [packages/api/src/files/encode/document.spec.ts:13-17]().

**Encoding Process & Data Flow:**

Title: "Document Encoding Data Flow: Bridging Natural Language to Code Entities"
```mermaid
graph TD
    A["UserUploadsDocument"] --> B["encodeAndFormatDocuments"];
    B --> C["filterProviderDocumentFiles"];
    C -- "Supported" --> D["getFileStream"];
    D -- "Stream" --> E["ReadFileContent"];
    E -- "Buffer" --> F["Base64Encode"];
    F -- "Base64" --> G["runGuardedEncode"];
    G -- "GuardedContent" --> H["validatePdf/validateBedrockDocument"];
    H -- "Validated" --> I["formatDocumentBlock"];
    I -- "Block" --> J["MultimodalAIModelInput"];
    C -- "Unsupported" --> K["Skipped"];

    subgraph "NaturalLanguageSpace"
        A
        J
        K
    end

    subgraph "CodeEntitySpace"
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
Sources:
- [packages/api/src/files/encode/document.ts:1-9]()
- [packages/api/src/files/encode/document.ts:143-165]()
- [packages/api/src/files/encode/document.ts:171-176]()
- [packages/api/src/files/encode/document.ts:198-203]()
- [packages/api/src/files/encode/document.spec.ts:13-17]()
- [packages/api/src/types/files.ts:80-84]()
- [packages/api/src/types/files.ts:87-93]()
- [packages/api/src/types/files.ts:101-106]()

---

### Image, Audio, and Video Encoding

LibreChat provides specialized modules to encode images, audio streams, and videos into standard payload blocks for distinct LLM providers:
*   **Images**: Prepared via image encoding handlers supporting OpenAI-like `image_url` blocks, Google `media` blocks, and Anthropic `image` blocks [api/server/services/Files/images/encode.js:1-10]() [packages/api/src/files/encode/image.spec.ts:1-54]().
*   **Audio**: Handled via `encodeAndFormatAudios`, generating Google `media` blocks or OpenAI-compatible `input_audio` blocks [packages/api/src/types/files.ts:140-156]().
*   **Video**: Handled via `encodeAndFormatVideos`, generating Google `media` blocks or OpenAI-compatible `video_url` blocks [packages/api/src/types/files.ts:36-51]().

Sources:
- [api/server/services/Files/images/encode.js:1-10]()
- [packages/api/src/files/encode/image.spec.ts:1-54]()
- [packages/api/src/types/files.ts:36-51]()
- [packages/api/src/types/files.ts:140-156]()

---

## Mistral OCR

LibreChat integrates with Mistral OCR for Optical Character Recognition, allowing text extraction from images and documents (`packages/api/src/files/mistral/crud.ts`).

**Key Functions:**
*   `uploadDocumentToMistral`: Uploads a document to the Mistral API using file streaming (`fs.createReadStream`) to avoid loading the entire file into memory.
*   `getSignedUrl`: Retrieves a signed URL for a file stored on Mistral with configurable expiry.
*   `performOCR`: Submits document or image URLs to the Mistral OCR endpoint (`/ocr`) using an Axios instance configured with proxy and SSRF protection.

Title: "Mistral OCR Pipeline"
```mermaid
graph TD
    A["UserUploadsFile"] --> B["uploadDocumentToMistral"];
    B -- "file_id" --> C["getSignedUrl"];
    C -- "SignedURL" --> D["performOCR"];
    D -- "OCRRequest" --> E["MistralOCREndpoint"];
    E -- "OCRResult" --> F["ApplicationProcessing"];
```
Sources:
- [packages/api/src/files/encode/document.ts:1-190]()

---

## File Search Tool & RAG Pipeline

LibreChat provides a `file_search` tool for Retrieval Augmented Generation (RAG), enabling agents to semantically search through attached documents (`api/app/clients/tools/util/fileSearch.js`) [api/app/clients/tools/util/fileSearch.js:1-142]().

**Key Components:**
*   `fileSearchJsonSchema`: Defines the input schema requiring a natural language `query` string [api/app/clients/tools/util/fileSearch.js:14-24]().
*   `primeFiles`: Filters files based on user and agent access control (`filterFilesByAgentAccess`) and constructs the `toolContext` string [api/app/clients/tools/util/fileSearch.js:38-85]().
*   `createFileSearchTool`: Wraps `executeFileSearchQuery` and sets up the tool schema with citation prompt instructions [api/app/clients/tools/util/fileSearch.js:97-140]().

Title: "File Search Tool and RAG Architecture: Natural Language to Code Mapping"
```mermaid
graph TD
    A["AgentQueryInvocation"] --> B["createFileSearchTool"];
    B --> C["primeFiles"];
    C -- "AccessibleFiles" --> D["executeFileSearchQuery"];
    D -- "GenerateToken" --> E["generateShortLivedToken"];
    E -- "JWT" --> F["AxiosPostToRagApiQuery"];
    F -- "PassagesAndMetadata" --> G["FormatOutputWithCitations"];
    G --> H["AgentResponse"];

    subgraph "NaturalLanguageSpace"
        A
        H
    end

    subgraph "CodeEntitySpace"
        B
        C
        D
        E
        F
        G
    end
```
Sources:
- [api/app/clients/tools/util/fileSearch.js:1-142]()
- [api/app/clients/tools/util/fileSearch.js:14-24]()
- [api/app/clients/tools/util/fileSearch.js:38-85]()
- [api/app/clients/tools/util/fileSearch.js:97-140]()

---

## Vector DB Context Handlers & Citations

LibreChat configures vector store uploads and deletes via dedicated service modules (`api/server/services/Files/VectorDB/crud.js`) [api/server/services/Files/VectorDB/crud.js:1-107]().
*   `uploadVectors`: Posts file streams and metadata to the RAG vector service (`RAG_API_URL/embed`) using short-lived JWT authentication [api/server/services/Files/VectorDB/crud.js:38-102]().
*   `deleteVectors`: Manages vector cleanup via `createVectorFileDeleter` [api/server/services/Files/VectorDB/crud.js:13-20]().
*   File citations are parsed and formatted using anchor markers (e.g., `\ue202turn0file0`) so models can accurately reference passages from retrieved documents [api/app/clients/tools/util/fileSearch.js:127-134]().

Sources:
- [api/server/services/Files/VectorDB/crud.js:1-107]()
- [api/server/services/Files/VectorDB/crud.js:13-20]()
- [api/server/services/Files/VectorDB/crud.js:38-102]()
- [api/app/clients/tools/util/fileSearch.js:127-134]()

---

# Page: Speech: STT and TTS

# Speech: STT and TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/routes/__tests__/convos-import.spec.js](api/server/routes/__tests__/convos-import.spec.js)
- [api/server/services/Files/Audio/STTService.js](api/server/services/Files/Audio/STTService.js)
- [api/server/services/Files/Audio/STTService.spec.js](api/server/services/Files/Audio/STTService.spec.js)
- [api/server/services/Files/Audio/TTSService.js](api/server/services/Files/Audio/TTSService.js)
- [api/server/services/Files/Audio/TTSService.spec.js](api/server/services/Files/Audio/TTSService.spec.js)
- [api/server/services/Files/Audio/getCustomConfigSpeech.js](api/server/services/Files/Audio/getCustomConfigSpeech.js)
- [api/server/services/Files/Audio/getVoices.js](api/server/services/Files/Audio/getVoices.js)
- [api/server/services/Files/Audio/index.js](api/server/services/Files/Audio/index.js)
- [api/server/services/Files/Audio/speechSSRF.spec.js](api/server/services/Files/Audio/speechSSRF.spec.js)
- [api/server/utils/import/importConversations.js](api/server/utils/import/importConversations.js)
- [client/src/components/Nav/SettingsTabs/Account/Avatar.tsx](client/src/components/Nav/SettingsTabs/Account/Avatar.tsx)
- [client/src/components/Nav/SettingsTabs/Data/ImportConversations.tsx](client/src/components/Nav/SettingsTabs/Data/ImportConversations.tsx)
- [client/src/hooks/Input/useSpeechToText.ts](client/src/hooks/Input/useSpeechToText.ts)
- [client/src/hooks/Input/useSpeechToTextBrowser.ts](client/src/hooks/Input/useSpeechToTextBrowser.ts)
- [client/src/hooks/Input/useSpeechToTextExternal.spec.ts](client/src/hooks/Input/useSpeechToTextExternal.spec.ts)
- [client/src/hooks/Input/useSpeechToTextExternal.ts](client/src/hooks/Input/useSpeechToTextExternal.ts)
- [packages/api/src/files/audio.spec.ts](packages/api/src/files/audio.spec.ts)
- [packages/api/src/files/audio.ts](packages/api/src/files/audio.ts)
- [packages/api/src/files/mistral/crud.spec.ts](packages/api/src/files/mistral/crud.spec.ts)
- [packages/api/src/files/mistral/crud.ts](packages/api/src/files/mistral/crud.ts)
- [packages/api/src/files/ocr.ts](packages/api/src/files/ocr.ts)
- [packages/api/src/types/http.ts](packages/api/src/types/http.ts)
- [packages/api/src/utils/__tests__/import.test.ts](packages/api/src/utils/__tests__/import.test.ts)
- [packages/api/src/utils/azure.ts](packages/api/src/utils/azure.ts)
- [packages/api/src/utils/import.ts](packages/api/src/utils/import.ts)
- [packages/data-schemas/src/app/ocr.spec.ts](packages/data-schemas/src/app/ocr.spec.ts)
- [packages/data-schemas/src/app/ocr.ts](packages/data-schemas/src/app/ocr.ts)

</details>



## Purpose and Scope
This page details the implementation of Speech-to-Text (STT) and Text-to-Speech (TTS) functionalities within LibreChat. It covers backend service classes (`STTService` and `TTSService`), configuration endpoints (`getCustomConfigSpeech`, `getVoices`), voice catalog routing, and client-side hooks and components managing audio recording, browser recognition, and audio stream processing.

---

## Speech-to-Text (STT)

LibreChat provides robust Speech-to-Text capabilities, allowing users to capture audio from a microphone, package it into structured forms, and submit it for transcription to providers like OpenAI and Azure OpenAI.

### Backend STT Service & Configuration

The `STTService` class [api/server/services/Files/Audio/STTService.js:131-137]() coordinates STT transcription requests.

- **Provider Strategies**: Mapped via `providerStrategies` supporting `STTProviders.OPENAI` and `STTProviders.AZURE_OPENAI` [api/server/services/Files/Audio/STTService.js:133-136]().
- **Configuration Resolution**: `getProviderSchema(req)` [api/server/services/Files/Audio/STTService.js:156-183]() extracts application configuration (falling back to dynamic loading via `getAppConfig` [api/server/services/Files/Audio/STTService.js:158-163]()), reads `speech.stt`, and guarantees exactly one provider is active using `listConfiguredSpeechProviders` [api/server/services/Files/Audio/STTService.js:171]().
- **MIME & Language Utilities**:
  - `MIME_TO_EXTENSION_MAP`: Translates container types (`audio/webm`, `audio/mp4`, `audio/ogg`, `audio/wav`, `audio/flac`) into correct file extensions [api/server/services/Files/Audio/STTService.js:31-52]().
  - `getValidatedLanguageCode(language)`: Validates ISO-639-1 locale formats (e.g., `en-US` or `en`) [api/server/services/Files/Audio/STTService.js:59-80]().
- **Speech Settings Endpoint (`getCustomConfigSpeech`)**: Retrieves `speechTab` settings from custom configuration (`librechat.yaml`) to verify external STT/TTS enablement and advanced modes [api/server/services/Files/Audio/getCustomConfigSpeech.js:31-95]().

```mermaid
graph TD
    ClientReq["Client POST /api/files/speech/stt"] --> STTService["STTService.js"];
    STTService --> GetSchema["STTService.getProviderSchema()"];
    GetSchema --> AppConfig["GetAppConfig / librechat.yaml"];
    AppConfig --> ProviderCheck{Single Provider Active?};
    ProviderCheck -- Yes --> StrategySelect["STTService.openAIProvider or azureOpenAIProvider"];
    StrategySelect --> ExternalAPI["External STT Provider API"];
    ExternalAPI --> TranscribedText["Transcribed Text JSON"];
    TranscribedText --> ClientResponse["Client Chat Input Updated"];
```
**Diagram: STT Backend Data Flow**  
Sources: [api/server/services/Files/Audio/STTService.js:131-224](), [api/server/services/Files/Audio/getCustomConfigSpeech.js:31-95]()

### Client-side STT Hooks and Components

Client-side audio capture relies on browser Media APIs and custom hooks.

- **Mime Detection**: `getBestSupportedMimeType()` evaluates browser support across Opus/Ogg, WAV, WebM, and MP4 formats [client/src/hooks/Input/useSpeechToTextExternal.ts:7-35]().
- **External STT Hook (`useSpeechToTextExternal`)**: Manages `MediaStream`, `MediaRecorder`, and chunk collection (`audioChunksRef`) [client/src/hooks/Input/useSpeechToTextExternal.ts:37-62](). It interacts with `useSpeechToTextMutation` to post `FormData` containing audio blobs and language hints [client/src/hooks/Input/useSpeechToTextExternal.ts:71-125](). It also includes silence detection via `monitorSilence()` using an `AudioContext` [client/src/hooks/Input/useSpeechToTextExternal.ts:164-186]().
- **Browser STT Hook (`useSpeechToTextBrowser`)**: Bridges native browser speech recognition via `react-speech-recognition` and `useSpeechRecognition`, managing interim and final transcripts [client/src/hooks/Input/useSpeechToTextBrowser.ts:31-192]().

Sources: [api/server/services/Files/Audio/STTService.js:1-224](), [client/src/hooks/Input/useSpeechToTextExternal.ts:1-186](), [client/src/hooks/Input/useSpeechToTextBrowser.ts:1-202]()

---

## Text-to-Speech (TTS)

Text-to-Speech converts generated assistant responses into spoken audio streams.

### Backend TTS Service & Voice Catalog

The `TTSService` class [api/server/services/Files/Audio/TTSService.js:27-38]() manages speech synthesis across multiple providers.

- **Supported Providers**: `TTSProviders.OPENAI`, `TTSProviders.AZURE_OPENAI`, `TTSProviders.ELEVENLABS`, and `TTSProviders.LOCALAI` [api/server/services/Files/Audio/TTSService.js:32-37]().
- **Voice Selection**: `getVoice(providerSchema, requestVoice)` filters out `ALL` wildcards and resolves a specific voice or selects a random candidate via `getRandomVoiceId` [api/server/services/Files/Audio/TTSService.js:83-90]().
- **Voices Endpoint (`getVoices.js`)**: Exposes configured voice arrays per provider for UI dropdown population [api/server/services/Files/Audio/getVoices.js:15-54]().
- **Request Preparation**: Providers such as `openAIProvider`, `azureOpenAIProvider`, and `elevenLabsProvider` validate voices against schema settings and construct appropriate authorization headers and payloads [api/server/services/Files/Audio/TTSService.js:117-201]().

```mermaid
graph TD
    TTSReq["Client POST /api/files/speech/tts"] --> TTSService["TTSService.js"];
    TTSService --> GetProvider["TTSService.getProvider()"];
    GetProvider --> SelectVoice["TTSService.getVoice()"];
    SelectVoice --> ProviderPrep["elevenLabsProvider / openAIProvider"];
    ProviderPrep --> ExternalTTS["External TTS Provider API"];
    ExternalTTS --> StreamChunks["Audio Readable Stream"];
    StreamChunks --> ClientStream["StreamAudio.tsx / MediaSourceAppender"];
```
**Diagram: TTS Backend Processing & Streaming**  
Sources: [api/server/services/Files/Audio/TTSService.js:27-201](), [api/server/services/Files/Audio/getVoices.js:15-54]()

### Client-side TTS Integration

Client-side playback handles streaming chunks, caching, and playback controls.

- **`StreamAudio` Component**: Manages automatic playback triggers, queries cached blobs, and processes incoming chunks using streaming media append mechanisms [client/src/hooks/Input/useSpeechToTextExternal.ts:1-62]().
- **Browser TTS Hook (`useTextToSpeechBrowser`)**: Interfaces directly with `window.speechSynthesis` and `SpeechSynthesisUtterance` for local speech synthesis [client/src/hooks/Input/useSpeechToTextBrowser.ts:31-100]().
- **External TTS Hook (`useTextToSpeechExternal`)**: Manages mutations to `/api/files/speech/tts`, handles playback rates, audio element references, and local blob caching [client/src/hooks/Input/useSpeechToTextExternal.ts:71-157]().

Sources: [client/src/hooks/Input/useSpeechToTextExternal.ts:1-186](), [client/src/hooks/Input/useSpeechToTextBrowser.ts:1-202]()

---

# Page: Frontend Client

# Frontend Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/Providers/ActivePanelContext.tsx](client/src/Providers/ActivePanelContext.tsx)
- [client/src/Providers/__tests__/ActivePanelContext.spec.tsx](client/src/Providers/__tests__/ActivePanelContext.spec.tsx)
- [client/src/components/Chat/ChatView.tsx](client/src/components/Chat/ChatView.tsx)
- [client/src/components/Chat/Footer.tsx](client/src/components/Chat/Footer.tsx)
- [client/src/components/Chat/__tests__/ChatView.slots.spec.tsx](client/src/components/Chat/__tests__/ChatView.slots.spec.tsx)
- [client/src/components/Chat/__tests__/ChatView.spec.tsx](client/src/components/Chat/__tests__/ChatView.spec.tsx)
- [client/src/components/Chat/__tests__/ChatView.subagent.spec.tsx](client/src/components/Chat/__tests__/ChatView.subagent.spec.tsx)
- [client/src/components/Nav/AgentMarketplaceButton.tsx](client/src/components/Nav/AgentMarketplaceButton.tsx)
- [client/src/components/Nav/NavToggle.tsx](client/src/components/Nav/NavToggle.tsx)
- [client/src/components/Nav/__tests__/AgentMarketplaceButton.spec.tsx](client/src/components/Nav/__tests__/AgentMarketplaceButton.spec.tsx)
- [client/src/components/SidePanel/Nav.tsx](client/src/components/SidePanel/Nav.tsx)
- [client/src/components/UnifiedSidebar/ExpandedPanel.tsx](client/src/components/UnifiedSidebar/ExpandedPanel.tsx)
- [client/src/components/UnifiedSidebar/Sidebar.tsx](client/src/components/UnifiedSidebar/Sidebar.tsx)
- [client/src/components/UnifiedSidebar/UnifiedSidebar.tsx](client/src/components/UnifiedSidebar/UnifiedSidebar.tsx)
- [client/src/components/UnifiedSidebar/__tests__/ExpandedPanel.spec.tsx](client/src/components/UnifiedSidebar/__tests__/ExpandedPanel.spec.tsx)
- [client/src/components/UnifiedSidebar/__tests__/drawerPaint.spec.tsx](client/src/components/UnifiedSidebar/__tests__/drawerPaint.spec.tsx)
- [client/src/components/UnifiedSidebar/constants.ts](client/src/components/UnifiedSidebar/constants.ts)
- [client/src/components/UnifiedSidebar/mobile/BottomBar.tsx](client/src/components/UnifiedSidebar/mobile/BottomBar.tsx)
- [client/src/components/UnifiedSidebar/mobile/Header.tsx](client/src/components/UnifiedSidebar/mobile/Header.tsx)
- [client/src/components/UnifiedSidebar/mobile/NewChat.tsx](client/src/components/UnifiedSidebar/mobile/NewChat.tsx)
- [client/src/components/UnifiedSidebar/mobile/Scrim.tsx](client/src/components/UnifiedSidebar/mobile/Scrim.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/BottomBar.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/BottomBar.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/Header.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/Header.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/NewChat.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/NewChat.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/Scrim.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/Scrim.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/ShortcutTargets.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/ShortcutTargets.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/index.ts](client/src/components/UnifiedSidebar/mobile/index.ts)
- [client/src/hooks/Nav/__tests__/useDrawerDismiss.spec.tsx](client/src/hooks/Nav/__tests__/useDrawerDismiss.spec.tsx)
- [client/src/hooks/Nav/__tests__/useDrawerSwipe.spec.tsx](client/src/hooks/Nav/__tests__/useDrawerSwipe.spec.tsx)
- [client/src/hooks/Nav/useDrawerDismiss.ts](client/src/hooks/Nav/useDrawerDismiss.ts)
- [client/src/hooks/Nav/useDrawerSwipe.ts](client/src/hooks/Nav/useDrawerSwipe.ts)
- [client/src/routes/Root.tsx](client/src/routes/Root.tsx)
- [e2e/specs/mock/scenarios/entry-panel.spec.ts](e2e/specs/mock/scenarios/entry-panel.spec.ts)
- [e2e/specs/mock/scenarios/mobile-drawer-controls.spec.ts](e2e/specs/mock/scenarios/mobile-drawer-controls.spec.ts)
- [e2e/specs/mock/scenarios/mobile-drawer-large-chat.spec.ts](e2e/specs/mock/scenarios/mobile-drawer-large-chat.spec.ts)
- [e2e/specs/mock/scenarios/new-chat-panel-preference.spec.ts](e2e/specs/mock/scenarios/new-chat-panel-preference.spec.ts)
- [e2e/specs/mock/scenarios/rail-nav-states.spec.ts](e2e/specs/mock/scenarios/rail-nav-states.spec.ts)
- [e2e/specs/mock/scenarios/scroll-control-fade.spec.ts](e2e/specs/mock/scenarios/scroll-control-fade.spec.ts)
- [e2e/specs/mock/scenarios/sidebar-close-click.spec.ts](e2e/specs/mock/scenarios/sidebar-close-click.spec.ts)
- [packages/chat/src/components/messages/ScrollButton.tsx](packages/chat/src/components/messages/ScrollButton.tsx)
- [packages/chat/src/components/messages/ScrollToBottom.tsx](packages/chat/src/components/messages/ScrollToBottom.tsx)
- [packages/chat/src/components/messages/__tests__/ScrollButton.spec.tsx](packages/chat/src/components/messages/__tests__/ScrollButton.spec.tsx)
- [packages/chat/src/components/pane/ChatPane.tsx](packages/chat/src/components/pane/ChatPane.tsx)
- [packages/chat/src/components/pane/__tests__/ChatPane.spec.tsx](packages/chat/src/components/pane/__tests__/ChatPane.spec.tsx)
- [packages/chat/src/components/pane/view.ts](packages/chat/src/components/pane/view.ts)

</details>



The LibreChat frontend client is a React application built with Vite, providing a responsive and interactive user experience. It leverages a component-based architecture, React Router for client-side routing, Recoil and Jotai for global and local state management [client/src/components/Chat/ChatView.tsx:1-15](), and React Query for data fetching, caching, and background revalidation [client/src/routes/Root.tsx:145-148]().

This page provides a high-level overview of the frontend architecture, covering its core components, routing mechanisms, state management, and data interaction patterns. Detailed explanations of specific features and functionalities are delegated to dedicated child pages.

Sources:
- [client/src/components/Chat/ChatView.tsx:1-15]()
- [client/src/routes/Root.tsx:145-148]()

## Application Structure & Build Process

The frontend application resides in the `client/` directory and utilizes Vite for fast development server startup and optimized production builds. The application initializes internationalization (`i18n`) and renders the root component (`RootLayout`) within global context providers, handling user authentication, health checks, and feature catalogs [client/src/routes/Root.tsx:84-148]().

### Diagram: Frontend Client Architecture Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Root & Layout"] --> B["Chat View Pane"]
        A --> C["Sidebar Navigation"]
    end
    subgraph "Code Entity Space"
        Root["Root.tsx"] --> ChatView["ChatView.tsx"]
        Root --> UnifiedSidebar["UnifiedSidebar.tsx"]
        UnifiedSidebar --> ExpandedPanel["ExpandedPanel.tsx"]
    end
```
Sources:
- [client/src/routes/Root.tsx:84-148]()
- [client/src/components/Chat/ChatView.tsx:73-84]()
- [client/src/components/UnifiedSidebar/UnifiedSidebar.tsx:54-62]()

## Core Sub-Topics & Child Pages

The frontend client is modularized into several core subsystems. For detailed technical information, refer to the corresponding child pages:

- **App Shell, Routing & Navigation**: Root routing via `RootLayout` [client/src/routes/Root.tsx:84-182](), unified sidebar, conversation lists, settings tabs, and mobile drawers via `UnifiedSidebar` [client/src/components/UnifiedSidebar/UnifiedSidebar.tsx:54-62]() and `useDrawerSwipe` [client/src/hooks/Nav/useDrawerSwipe.ts:1-25](). For details, see [App Shell, Routing & Navigation](#7.1).
- **Chat Input & Submission**: Message composition, textareas with autosave, mentions, prompt commands, file attach menus, model selection, and token usage meters handled via `ChatForm` and `ChatView` [client/src/components/Chat/ChatView.tsx:35-155](). For details, see [Chat Input & Submission](#7.2).
- **Message Rendering & Content Parts**: Rendering trees of messages via `ChatViewPane` [client/src/components/Chat/ChatView.tsx:73-84](), tool call parts, markdown, LaTeX, images, and reasoning blocks. For details, see [Message Rendering & Content Parts](#7.3).
- **Client Data Layer & SSE Hooks**: React Query keys, queries, mutations, resumable Server-Sent Events (SSE) hooks, and adaptive streaming handlers [client/src/routes/Root.tsx:139-148](). For details, see [Client Data Layer & SSE Hooks](#7.4).
- **Agent Builder, Artifacts & Marketplace UI**: Side panels for agent configuration, parameters, artifacts editors, and agent cards via `ExpandedPanel` [client/src/components/UnifiedSidebar/ExpandedPanel.tsx:124-140]() and `Nav` [client/src/components/SidePanel/Nav.tsx:4-14](). For details, see [Agent Builder, Artifacts & Marketplace UI](#7.5).
- **Design System, Styling & i18n**: Shared packages client components (Dialog, DropdownPopup, Button), theme tokens, Tailwind styling, and localization workflows. For details, see [Design System, Styling & i18n](#7.6).

Sources:
- [client/src/routes/Root.tsx:84-182]()
- [client/src/components/Chat/ChatView.tsx:35-155]()
- [client/src/components/UnifiedSidebar/UnifiedSidebar.tsx:54-62]()
- [client/src/hooks/Nav/useDrawerSwipe.ts:1-25]()
- [client/src/components/UnifiedSidebar/ExpandedPanel.tsx:124-140]()
- [client/src/components/SidePanel/Nav.tsx:4-14]()

## Routing, State Management & Data Flow

The client manages dynamic conversation contexts, user preferences, and real-time messaging updates through a hierarchy of providers. `RootLayout` ensures authentication and loads startup configurations [client/src/routes/Root.tsx:125-148](), while `ChatView` configures conversation scopes, file maps, and assistant/agent maps before rendering the chat screen [client/src/components/Chat/ChatView.tsx:109-165]().

### Diagram: State & Sidebar Action Routing
```mermaid
graph TD
    subgraph "Natural Language Space"
        D["Drawer Swipe & Dismiss"] --> E["Chat Session & Form Provider"]
    end
    subgraph "Code Entity Space"
        Swipe["useDrawerSwipe.ts"] --> Header["Header.tsx"]
        ChatViewComp["ChatView.tsx"] --> ChatSessionProvider["ChatSessionProvider"]
        ExpandedPanelComp["ExpandedPanel.tsx"] --> Nav["Nav.tsx"]
    end
```
Sources:
- [client/src/hooks/Nav/useDrawerSwipe.ts:1-25]()
- [client/src/components/UnifiedSidebar/mobile/Header.tsx:21-37]()
- [client/src/components/Chat/ChatView.tsx:10-15]()
- [client/src/components/UnifiedSidebar/ExpandedPanel.tsx:124-140]()
- [client/src/components/SidePanel/Nav.tsx:4-14]()

For deep technical details on individual subsystems, please refer to the child pages linked above.

---

# Page: App Shell, Routing & Navigation

# App Shell, Routing & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/strategies/validators.js](api/strategies/validators.js)
- [api/strategies/validators.spec.js](api/strategies/validators.spec.js)
- [client/public/assets/mistral.png](client/public/assets/mistral.png)
- [client/src/Providers/ActivePanelContext.tsx](client/src/Providers/ActivePanelContext.tsx)
- [client/src/Providers/AgentsMapContext.tsx](client/src/Providers/AgentsMapContext.tsx)
- [client/src/Providers/__tests__/ActivePanelContext.spec.tsx](client/src/Providers/__tests__/ActivePanelContext.spec.tsx)
- [client/src/components/Auth/Footer.tsx](client/src/components/Auth/Footer.tsx)
- [client/src/components/Chat/Header.tsx](client/src/components/Chat/Header.tsx)
- [client/src/components/Chat/Menus/OpenSidebar.tsx](client/src/components/Chat/Menus/OpenSidebar.tsx)
- [client/src/components/Conversations/ChatFilterMenu.tsx](client/src/components/Conversations/ChatFilterMenu.tsx)
- [client/src/components/Conversations/Conversations.tsx](client/src/components/Conversations/Conversations.tsx)
- [client/src/components/Conversations/Convo.tsx](client/src/components/Conversations/Convo.tsx)
- [client/src/components/Conversations/ConvoLink.tsx](client/src/components/Conversations/ConvoLink.tsx)
- [client/src/components/Conversations/ConvoOptions/ConvoOptions.tsx](client/src/components/Conversations/ConvoOptions/ConvoOptions.tsx)
- [client/src/components/Conversations/PinnedSection.tsx](client/src/components/Conversations/PinnedSection.tsx)
- [client/src/components/Conversations/ProjectsSection.tsx](client/src/components/Conversations/ProjectsSection.tsx)
- [client/src/components/Conversations/__tests__/Conversations.test.tsx](client/src/components/Conversations/__tests__/Conversations.test.tsx)
- [client/src/components/Conversations/__tests__/Convo.pullRequest.spec.tsx](client/src/components/Conversations/__tests__/Convo.pullRequest.spec.tsx)
- [client/src/components/Conversations/__tests__/Convo.touch.spec.tsx](client/src/components/Conversations/__tests__/Convo.touch.spec.tsx)
- [client/src/components/Conversations/__tests__/Convo.unpin.spec.tsx](client/src/components/Conversations/__tests__/Convo.unpin.spec.tsx)
- [client/src/components/Conversations/__tests__/DateLabel.test.tsx](client/src/components/Conversations/__tests__/DateLabel.test.tsx)
- [client/src/components/Conversations/__tests__/PinnedSection.spec.tsx](client/src/components/Conversations/__tests__/PinnedSection.spec.tsx)
- [client/src/components/Conversations/__tests__/chatFilters.spec.ts](client/src/components/Conversations/__tests__/chatFilters.spec.ts)
- [client/src/components/Conversations/__tests__/running.spec.ts](client/src/components/Conversations/__tests__/running.spec.ts)
- [client/src/components/Conversations/chatFilters.ts](client/src/components/Conversations/chatFilters.ts)
- [client/src/components/Conversations/focus.ts](client/src/components/Conversations/focus.ts)
- [client/src/components/Conversations/running.ts](client/src/components/Conversations/running.ts)
- [client/src/components/Conversations/utils.ts](client/src/components/Conversations/utils.ts)
- [client/src/components/Endpoints/Icon.tsx](client/src/components/Endpoints/Icon.tsx)
- [client/src/components/Endpoints/MinimalIcon.tsx](client/src/components/Endpoints/MinimalIcon.tsx)
- [client/src/components/Nav/AccountSettings.tsx](client/src/components/Nav/AccountSettings.tsx)
- [client/src/components/Nav/AgentMarketplaceButton.tsx](client/src/components/Nav/AgentMarketplaceButton.tsx)
- [client/src/components/Nav/Favorites/FavoriteItem.tsx](client/src/components/Nav/Favorites/FavoriteItem.tsx)
- [client/src/components/Nav/NavToggle.tsx](client/src/components/Nav/NavToggle.tsx)
- [client/src/components/Nav/SearchBar.tsx](client/src/components/Nav/SearchBar.tsx)
- [client/src/components/Nav/Settings/__tests__/Sidebar.spec.tsx](client/src/components/Nav/Settings/__tests__/Sidebar.spec.tsx)
- [client/src/components/Nav/Settings/__tests__/registry.spec.ts](client/src/components/Nav/Settings/__tests__/registry.spec.ts)
- [client/src/components/Nav/Settings/context.tsx](client/src/components/Nav/Settings/context.tsx)
- [client/src/components/Nav/Settings/registry.tsx](client/src/components/Nav/Settings/registry.tsx)
- [client/src/components/Nav/Settings/types.ts](client/src/components/Nav/Settings/types.ts)
- [client/src/components/Nav/SettingsTabs/Data/SharedLinks.tsx](client/src/components/Nav/SettingsTabs/Data/SharedLinks.tsx)
- [client/src/components/Nav/SettingsTabs/General/ArchivedChatsModal.tsx](client/src/components/Nav/SettingsTabs/General/ArchivedChatsModal.tsx)
- [client/src/components/Nav/SettingsTabs/General/ArchivedChatsTable.tsx](client/src/components/Nav/SettingsTabs/General/ArchivedChatsTable.tsx)
- [client/src/components/Nav/SettingsTabs/General/__tests__/ArchivedChats.spec.tsx](client/src/components/Nav/SettingsTabs/General/__tests__/ArchivedChats.spec.tsx)
- [client/src/components/Nav/__tests__/AgentMarketplaceButton.spec.tsx](client/src/components/Nav/__tests__/AgentMarketplaceButton.spec.tsx)
- [client/src/components/Projects/ProjectChatList.tsx](client/src/components/Projects/ProjectChatList.tsx)
- [client/src/components/SidePanel/Agents/Advanced/AgentHandoffs.tsx](client/src/components/SidePanel/Agents/Advanced/AgentHandoffs.tsx)
- [client/src/components/SidePanel/Nav.tsx](client/src/components/SidePanel/Nav.tsx)
- [client/src/components/UnifiedSidebar/ConversationsSection.tsx](client/src/components/UnifiedSidebar/ConversationsSection.tsx)
- [client/src/components/UnifiedSidebar/ExpandedPanel.tsx](client/src/components/UnifiedSidebar/ExpandedPanel.tsx)
- [client/src/components/UnifiedSidebar/Sidebar.tsx](client/src/components/UnifiedSidebar/Sidebar.tsx)
- [client/src/components/UnifiedSidebar/UnifiedSidebar.tsx](client/src/components/UnifiedSidebar/UnifiedSidebar.tsx)
- [client/src/components/UnifiedSidebar/__tests__/ConversationsSection.spec.tsx](client/src/components/UnifiedSidebar/__tests__/ConversationsSection.spec.tsx)
- [client/src/components/UnifiedSidebar/__tests__/ExpandedPanel.spec.tsx](client/src/components/UnifiedSidebar/__tests__/ExpandedPanel.spec.tsx)
- [client/src/components/UnifiedSidebar/__tests__/drawerPaint.spec.tsx](client/src/components/UnifiedSidebar/__tests__/drawerPaint.spec.tsx)
- [client/src/components/UnifiedSidebar/constants.ts](client/src/components/UnifiedSidebar/constants.ts)
- [client/src/components/UnifiedSidebar/mobile/BottomBar.tsx](client/src/components/UnifiedSidebar/mobile/BottomBar.tsx)
- [client/src/components/UnifiedSidebar/mobile/Header.tsx](client/src/components/UnifiedSidebar/mobile/Header.tsx)
- [client/src/components/UnifiedSidebar/mobile/NewChat.tsx](client/src/components/UnifiedSidebar/mobile/NewChat.tsx)
- [client/src/components/UnifiedSidebar/mobile/Scrim.tsx](client/src/components/UnifiedSidebar/mobile/Scrim.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/BottomBar.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/BottomBar.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/Header.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/Header.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/NewChat.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/NewChat.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/Scrim.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/Scrim.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/__tests__/ShortcutTargets.spec.tsx](client/src/components/UnifiedSidebar/mobile/__tests__/ShortcutTargets.spec.tsx)
- [client/src/components/UnifiedSidebar/mobile/index.ts](client/src/components/UnifiedSidebar/mobile/index.ts)
- [client/src/components/Web/__tests__/plugin.test.ts](client/src/components/Web/__tests__/plugin.test.ts)
- [client/src/hooks/Config/__tests__/useClearStates.spec.tsx](client/src/hooks/Config/__tests__/useClearStates.spec.tsx)
- [client/src/hooks/Config/useClearStates.ts](client/src/hooks/Config/useClearStates.ts)
- [client/src/hooks/Conversations/useNavigateToConvo.tsx](client/src/hooks/Conversations/useNavigateToConvo.tsx)
- [client/src/hooks/Generic/index.ts](client/src/hooks/Generic/index.ts)
- [client/src/hooks/Generic/useShiftKey.ts](client/src/hooks/Generic/useShiftKey.ts)
- [client/src/hooks/Input/useQueryParams.spec.ts](client/src/hooks/Input/useQueryParams.spec.ts)
- [client/src/hooks/Input/useQueryParams.ts](client/src/hooks/Input/useQueryParams.ts)
- [client/src/hooks/Input/useSelectMention.ts](client/src/hooks/Input/useSelectMention.ts)
- [client/src/hooks/Messages/index.ts](client/src/hooks/Messages/index.ts)
- [client/src/hooks/Nav/__tests__/useDrawerDismiss.spec.tsx](client/src/hooks/Nav/__tests__/useDrawerDismiss.spec.tsx)
- [client/src/hooks/Nav/__tests__/useDrawerSwipe.spec.tsx](client/src/hooks/Nav/__tests__/useDrawerSwipe.spec.tsx)
- [client/src/hooks/Nav/useDrawerDismiss.ts](client/src/hooks/Nav/useDrawerDismiss.ts)
- [client/src/hooks/Nav/useDrawerSwipe.ts](client/src/hooks/Nav/useDrawerSwipe.ts)
- [client/src/hooks/useLocalStorageAlt.tsx](client/src/hooks/useLocalStorageAlt.tsx)
- [client/src/hooks/useNewConvo.ts](client/src/hooks/useNewConvo.ts)
- [client/src/routes/ChatRoute.tsx](client/src/routes/ChatRoute.tsx)
- [client/src/routes/Root.tsx](client/src/routes/Root.tsx)
- [client/src/store/families.ts](client/src/store/families.ts)
- [client/src/store/settings.ts](client/src/store/settings.ts)
- [client/src/utils/__tests__/getDefaultModelSpec.test.ts](client/src/utils/__tests__/getDefaultModelSpec.test.ts)
- [client/src/utils/__tests__/localStorage.test.ts](client/src/utils/__tests__/localStorage.test.ts)
- [client/src/utils/endpoints.ts](client/src/utils/endpoints.ts)
- [client/src/utils/localStorage.ts](client/src/utils/localStorage.ts)
- [e2e/specs/mock/scenarios/account-menu-separators.spec.ts](e2e/specs/mock/scenarios/account-menu-separators.spec.ts)
- [e2e/specs/mock/scenarios/chat-filter-menu.spec.ts](e2e/specs/mock/scenarios/chat-filter-menu.spec.ts)
- [e2e/specs/mock/scenarios/entry-panel.spec.ts](e2e/specs/mock/scenarios/entry-panel.spec.ts)
- [e2e/specs/mock/scenarios/mobile-current-chat.spec.ts](e2e/specs/mock/scenarios/mobile-current-chat.spec.ts)
- [e2e/specs/mock/scenarios/mobile-drawer-controls.spec.ts](e2e/specs/mock/scenarios/mobile-drawer-controls.spec.ts)
- [e2e/specs/mock/scenarios/mobile-drawer-large-chat.spec.ts](e2e/specs/mock/scenarios/mobile-drawer-large-chat.spec.ts)
- [e2e/specs/mock/scenarios/new-chat-panel-preference.spec.ts](e2e/specs/mock/scenarios/new-chat-panel-preference.spec.ts)
- [e2e/specs/mock/scenarios/rail-nav-states.spec.ts](e2e/specs/mock/scenarios/rail-nav-states.spec.ts)
- [e2e/specs/mock/scenarios/shared-part-classes.spec.ts](e2e/specs/mock/scenarios/shared-part-classes.spec.ts)
- [e2e/specs/mock/scenarios/sidebar-close-click.spec.ts](e2e/specs/mock/scenarios/sidebar-close-click.spec.ts)
- [e2e/specs/mock/scenarios/sidebar-icons.spec.ts](e2e/specs/mock/scenarios/sidebar-icons.spec.ts)
- [e2e/specs/mock/scenarios/sidebar-row-state.spec.ts](e2e/specs/mock/scenarios/sidebar-row-state.spec.ts)
- [e2e/specs/mock/scenarios/url-submit-slow-history.spec.ts](e2e/specs/mock/scenarios/url-submit-slow-history.spec.ts)
- [e2e/specs/mock/sidebar.spec.ts](e2e/specs/mock/sidebar.spec.ts)
- [e2e/specs/mock/soft-default.spec.ts](e2e/specs/mock/soft-default.spec.ts)
- [packages/client/src/components/DataTable/DataTable.spec.tsx](packages/client/src/components/DataTable/DataTable.spec.tsx)
- [packages/client/src/components/DataTable/DataTable.tsx](packages/client/src/components/DataTable/DataTable.tsx)
- [packages/client/src/components/DataTable/DataTableComponents.tsx](packages/client/src/components/DataTable/DataTableComponents.tsx)
- [packages/client/src/components/DataTable/DataTableSearch.spec.tsx](packages/client/src/components/DataTable/DataTableSearch.spec.tsx)
- [packages/client/src/components/DataTable/DataTableSearch.tsx](packages/client/src/components/DataTable/DataTableSearch.tsx)
- [packages/client/src/components/focus.spec.tsx](packages/client/src/components/focus.spec.tsx)
- [packages/client/src/locales/en/translation.json](packages/client/src/locales/en/translation.json)
- [packages/client/src/theme/highContrast.css](packages/client/src/theme/highContrast.css)
- [packages/client/src/theme/parts.css](packages/client/src/theme/parts.css)

</details>



## Purpose and Scope
This page documents the LibreChat frontend architecture responsible for the application shell, React Router navigation layouts, state synchronization, the unified sidebar, windowed conversation lists, settings dialog tabs, navigation links, mobile drawers, and deployment theme first paint. It details how the React client bootstraps state, handles URL parameters (`ChatRoute.tsx`), orchestrates sidebar transitions, and renders conversational histories.

Sources: `client/src/routes/Root.tsx`, `client/src/routes/ChatRoute.tsx`, `client/src/store/settings.ts`

---

## 1. Root & App Routing Layout

The LibreChat client bootstrap sequence begins at the top-level route element `Root` (`client/src/routes/Root.tsx`), which governs authentication validation, global context providers, and layout frame dimensions. If unauthenticated, `Root` halts rendering; otherwise, it wraps the entire application tree in feature-catalog and state providers (`CodeHighlightThrottleContext`, `SetConvoProvider`, `FileMapContext`, `AssistantsMapContext`, `AgentsMapContext`, `PromptGroupsProvider`) [client/src/routes/Root.tsx:84-185]().

`ChatRoute` (`client/src/routes/ChatRoute.tsx`) manages individual conversation views, parameter synchronization, and project scoping (`chatProjectId`). It initializes reactive queries for model lists, endpoints, and agent catalogues while managing temporary conversation states and draft tokens [client/src/routes/ChatRoute.tsx:41-164]().

### Diagram: Natural Language to Code Entity - App Bootstrap & Routing

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["User Opens Application"] --> B["Authentication Guard & Validation"]
    B --> C["Load App Shell & Context Providers"]
    C --> D["Resolve Active Conversation or New Chat Route"]
  end

  subgraph "CodeEntitySpace"
    Root["Root() <br/> client/src/routes/Root.tsx"] --> AuthCheck["useAuthContext() <br/> client/src/routes/Root.tsx"]
    AuthCheck --> Providers["FileMapContext & AgentsMapContext <br/> client/src/routes/Root.tsx"]
    Providers --> ChatRoute["ChatRoute() <br/> client/src/routes/ChatRoute.tsx"]
    ChatRoute --> QueryInit["useGetConvoIdQuery() & useGetEndpointsQuery() <br/> client/src/routes/ChatRoute.tsx"]
  end

  A -.-> Root
  B -.-> AuthCheck
  C -.-> Providers
  D -.-> ChatRoute
```

Sources: `client/src/routes/Root.tsx`, `client/src/routes/ChatRoute.tsx`

---

## 2. Unified Sidebar & Mobile Drawer Architecture

The application layout uses a `UnifiedSidebar` component combined with media-query-aware hook managers to handle responsive viewports. 

State persistence and screen sizing are coordinated via `useSidebarState` and persisted locally through Recoil storage atoms in `client/src/store/settings.ts` [client/src/store/settings.ts:39-49](). On mobile viewports (`max-width: 768px`), the sidebar morphs into a sliding drawer controlled by `useDrawerSwipe` and `useDrawerDismiss`, toggled imperatively via `useSidebarToggle` [client/src/routes/Root.tsx:87-137]().

### Diagram: Natural Language to Code Entity - Responsive Drawer & Sidebar

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["Toggle Sidebar or Swipe Edge on Mobile"] --> B["Determine Viewport Breakpoint Size"]
    B --> C["Animate Sliding Mobile Drawer or Expand Pane"]
  end

  subgraph "CodeEntitySpace"
    Toggle["useSidebarToggle() <br/> client/src/routes/Root.tsx"] --> State["useSidebarState() <br/> client/src/store/settings.ts"]
    State --> Swipe["useDrawerSwipe() <br/> client/src/hooks/Nav/useDrawerSwipe.ts"]
    Swipe --> Dismiss["useDrawerDismiss() <br/> client/src/hooks/Nav/useDrawerDismiss.ts"]
    Dismiss --> Sidebar["UnifiedSidebar <br/> client/src/components/UnifiedSidebar/UnifiedSidebar.tsx"]
  end

  A -.-> Toggle
  B -.-> State
  C -.-> Sidebar
```

Sources: `client/src/routes/Root.tsx`, `client/src/store/settings.ts`, `client/src/hooks/Nav/useDrawerSwipe.ts`

---

## 3. Conversations List, Virtualization & Actions

The conversations list is optimized for performance using `react-virtualized` (`CellMeasurer`, `CellMeasurerCache`, and `List`) inside `Conversations.tsx` [client/src/components/Conversations/Conversations.tsx:1-118](). 

Each row is rendered by the `Conversation` component (`Convo.tsx`), which integrates HTML5 drag-and-drop sources via `useDrag` and handles inline title renaming, pinning, and project assignments [client/src/components/Conversations/Convo.tsx:36-143](). Overflow menus and actions are managed via `ConvoOptions` and `ConvoMenuController` [client/src/components/Conversations/ConvoOptions/ConvoOptions.tsx:27-101]().

### Diagram: Conversations Rendering Pipeline

```mermaid
graph TD
  subgraph "ConversationsPipeline"
    A["Conversations List <br/> client/src/components/Conversations/Conversations.tsx"] --> B["CellMeasurerCache <br/> client/src/components/Conversations/Conversations.tsx"]
    B --> C["Conversation() <br/> client/src/components/Conversations/Convo.tsx"]
    C --> D["ConvoOptions() <br/> client/src/components/Conversations/ConvoOptions/ConvoOptions.tsx"]
  end
```

Sources: `client/src/components/Conversations/Conversations.tsx`, `client/src/components/Conversations/Convo.tsx`, `client/src/components/Conversations/ConvoOptions/ConvoOptions.tsx`

---

## 4. Navigation Links, Settings Tabs & Theme First Paint

Navigation utilities and user menu elements are generated by `AccountSettings` (`client/src/components/Nav/AccountSettings.tsx`), which provides access to archived chats, settings, help modals, and logout actions [client/src/components/Nav/AccountSettings.tsx:101-169](). 

Settings preferences are managed through a centralized options store defined via `atomWithLocalStorage` in `client/src/store/settings.ts`, separating General, Chat, Beta, Commands, Speech, and Account configurations [client/src/store/settings.ts:37-132](). Theme first paint and drawer navigation flags toggle the `data-drawer-nav` attribute directly on `document.documentElement` during layout startup to avoid layout shifts [client/src/routes/Root.tsx:163-167]().

### Diagram: Settings & Configuration Store Architecture

```mermaid
graph TD
  subgraph "SettingsArchitecture"
    A["Settings Modal <br/> client/src/components/Nav/Settings.tsx"] --> B["Settings Tabs Registry <br/> client/src/components/Nav/SettingsTabs/"]
    B --> C["Recoil localStorage Atoms <br/> client/src/store/settings.ts"]
    C --> D["Document Attributes & Theme First Paint <br/> client/src/routes/Root.tsx"]
  end
```

Sources: `client/src/store/settings.ts`, `client/src/components/Nav/AccountSettings.tsx`, `client/src/routes/Root.tsx`

---

# Page: Chat Input & Submission

# Chat Input & Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/common/selector.ts](client/src/common/selector.ts)
- [client/src/components/Chat/Input/AskUserQuestionPopover.tsx](client/src/components/Chat/Input/AskUserQuestionPopover.tsx)
- [client/src/components/Chat/Input/ChatForm.tsx](client/src/components/Chat/Input/ChatForm.tsx)
- [client/src/components/Chat/Input/CodeApprovalMenu.tsx](client/src/components/Chat/Input/CodeApprovalMenu.tsx)
- [client/src/components/Chat/Input/CodeWorkspaceMenu.tsx](client/src/components/Chat/Input/CodeWorkspaceMenu.tsx)
- [client/src/components/Chat/Input/SkillsCommand.tsx](client/src/components/Chat/Input/SkillsCommand.tsx)
- [client/src/components/Chat/Input/__tests__/AskUserQuestionPopover.test.tsx](client/src/components/Chat/Input/__tests__/AskUserQuestionPopover.test.tsx)
- [client/src/components/Chat/Input/__tests__/CodeApprovalMenu.spec.tsx](client/src/components/Chat/Input/__tests__/CodeApprovalMenu.spec.tsx)
- [client/src/components/Chat/Input/__tests__/CodeWorkspaceMenu.spec.tsx](client/src/components/Chat/Input/__tests__/CodeWorkspaceMenu.spec.tsx)
- [client/src/components/Chat/Input/__tests__/SkillsCommand.spec.tsx](client/src/components/Chat/Input/__tests__/SkillsCommand.spec.tsx)
- [client/src/components/Chat/Menus/Endpoints/CustomMenu.tsx](client/src/components/Chat/Menus/Endpoints/CustomMenu.tsx)
- [client/src/components/Chat/Menus/Endpoints/ModelSelector.tsx](client/src/components/Chat/Menus/Endpoints/ModelSelector.tsx)
- [client/src/components/Chat/Menus/Endpoints/ModelSelectorContext.tsx](client/src/components/Chat/Menus/Endpoints/ModelSelectorContext.tsx)
- [client/src/components/Chat/Menus/Endpoints/__tests__/utils.test.ts](client/src/components/Chat/Menus/Endpoints/__tests__/utils.test.ts)
- [client/src/components/Chat/Menus/Endpoints/components/EndpointItem.tsx](client/src/components/Chat/Menus/Endpoints/components/EndpointItem.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/EndpointModelItem.tsx](client/src/components/Chat/Menus/Endpoints/components/EndpointModelItem.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/Marketplace.tsx](client/src/components/Chat/Menus/Endpoints/components/Marketplace.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/ModelSpecItem.tsx](client/src/components/Chat/Menus/Endpoints/components/ModelSpecItem.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/SearchResults.tsx](client/src/components/Chat/Menus/Endpoints/components/SearchResults.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/__tests__/EndpointItem.test.tsx](client/src/components/Chat/Menus/Endpoints/components/__tests__/EndpointItem.test.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/__tests__/EndpointModelItem.test.tsx](client/src/components/Chat/Menus/Endpoints/components/__tests__/EndpointModelItem.test.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/__tests__/SearchResults.test.tsx](client/src/components/Chat/Menus/Endpoints/components/__tests__/SearchResults.test.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/__tests__/VirtualizedModelList.test.tsx](client/src/components/Chat/Menus/Endpoints/components/__tests__/VirtualizedModelList.test.tsx)
- [client/src/components/Chat/Menus/Endpoints/components/index.ts](client/src/components/Chat/Menus/Endpoints/components/index.ts)
- [client/src/components/Chat/Menus/Endpoints/utils.ts](client/src/components/Chat/Menus/Endpoints/utils.ts)
- [client/src/components/Chat/Messages/Content/AskUserQuestion.tsx](client/src/components/Chat/Messages/Content/AskUserQuestion.tsx)
- [client/src/components/Chat/Messages/Content/AskUserQuestions.tsx](client/src/components/Chat/Messages/Content/AskUserQuestions.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/AskUserQuestion.test.tsx](client/src/components/Chat/Messages/Content/__tests__/AskUserQuestion.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/AskUserQuestionCollapse.test.tsx](client/src/components/Chat/Messages/Content/__tests__/AskUserQuestionCollapse.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/AskUserQuestions.test.tsx](client/src/components/Chat/Messages/Content/__tests__/AskUserQuestions.test.tsx)
- [client/src/components/Chat/Messages/ui/__tests__/MessageRender.test.ts](client/src/components/Chat/Messages/ui/__tests__/MessageRender.test.ts)
- [client/src/components/Nav/Favorites/tests/FavoriteItem.spec.tsx](client/src/components/Nav/Favorites/tests/FavoriteItem.spec.tsx)
- [client/src/data-provider/Endpoints/queries.ts](client/src/data-provider/Endpoints/queries.ts)
- [client/src/hooks/Agents/__tests__/useCodeApprovalMode.test.ts](client/src/hooks/Agents/__tests__/useCodeApprovalMode.test.ts)
- [client/src/hooks/Agents/__tests__/useCodeWorkspace.equivalence.spec.tsx](client/src/hooks/Agents/__tests__/useCodeWorkspace.equivalence.spec.tsx)
- [client/src/hooks/Agents/__tests__/useCodeWorkspace.test.tsx](client/src/hooks/Agents/__tests__/useCodeWorkspace.test.tsx)
- [client/src/hooks/Agents/useCodeApprovalMode.ts](client/src/hooks/Agents/useCodeApprovalMode.ts)
- [client/src/hooks/Agents/useCodeWorkspace.ts](client/src/hooks/Agents/useCodeWorkspace.ts)
- [client/src/hooks/Chat/__tests__/services.readCodeInputs.spec.tsx](client/src/hooks/Chat/__tests__/services.readCodeInputs.spec.tsx)
- [client/src/hooks/Chat/__tests__/useChatFunctions.regenerate.spec.tsx](client/src/hooks/Chat/__tests__/useChatFunctions.regenerate.spec.tsx)
- [client/src/hooks/Chat/__tests__/useQueueDrain.spec.tsx](client/src/hooks/Chat/__tests__/useQueueDrain.spec.tsx)
- [client/src/hooks/Chat/__tests__/useSteerCancel.spec.tsx](client/src/hooks/Chat/__tests__/useSteerCancel.spec.tsx)
- [client/src/hooks/Chat/__tests__/useSteerConvert.spec.tsx](client/src/hooks/Chat/__tests__/useSteerConvert.spec.tsx)
- [client/src/hooks/Chat/__tests__/useSteerEscalate.spec.tsx](client/src/hooks/Chat/__tests__/useSteerEscalate.spec.tsx)
- [client/src/hooks/Chat/__tests__/useSteerRecovery.spec.tsx](client/src/hooks/Chat/__tests__/useSteerRecovery.spec.tsx)
- [client/src/hooks/Chat/__tests__/useSteering.spec.tsx](client/src/hooks/Chat/__tests__/useSteering.spec.tsx)
- [client/src/hooks/Chat/useChatFunctions.ts](client/src/hooks/Chat/useChatFunctions.ts)
- [client/src/hooks/Endpoint/useEndpoints.ts](client/src/hooks/Endpoint/useEndpoints.ts)
- [client/src/hooks/Input/mentions.spec.ts](client/src/hooks/Input/mentions.spec.ts)
- [client/src/hooks/Input/mentions.ts](client/src/hooks/Input/mentions.ts)
- [client/src/hooks/Input/useArrivalFocus.ts](client/src/hooks/Input/useArrivalFocus.ts)
- [client/src/hooks/Input/useAskAnswerMode.spec.ts](client/src/hooks/Input/useAskAnswerMode.spec.ts)
- [client/src/hooks/Input/useAskAnswerMode.ts](client/src/hooks/Input/useAskAnswerMode.ts)
- [client/src/hooks/Input/useAskQuestionsForm.ts](client/src/hooks/Input/useAskQuestionsForm.ts)
- [client/src/hooks/Input/useAutoSave.spec.ts](client/src/hooks/Input/useAutoSave.spec.ts)
- [client/src/hooks/Input/useAutoSave.ts](client/src/hooks/Input/useAutoSave.ts)
- [client/src/hooks/Input/useHandleKeyUp.spec.ts](client/src/hooks/Input/useHandleKeyUp.spec.ts)
- [client/src/hooks/Input/useHandleKeyUp.ts](client/src/hooks/Input/useHandleKeyUp.ts)
- [client/src/hooks/Input/useMentions.ts](client/src/hooks/Input/useMentions.ts)
- [client/src/hooks/Input/useTextarea.spec.tsx](client/src/hooks/Input/useTextarea.spec.tsx)
- [client/src/hooks/Input/useTextarea.ts](client/src/hooks/Input/useTextarea.ts)
- [client/src/hooks/Nav/useSideNavLinks.ts](client/src/hooks/Nav/useSideNavLinks.ts)
- [client/src/utils/__tests__/messages.test.ts](client/src/utils/__tests__/messages.test.ts)
- [client/src/utils/drafts.spec.ts](client/src/utils/drafts.spec.ts)
- [client/src/utils/drafts.ts](client/src/utils/drafts.ts)
- [client/src/utils/messages.ts](client/src/utils/messages.ts)
- [e2e/specs/mock/conversation-management.spec.ts](e2e/specs/mock/conversation-management.spec.ts)
- [e2e/specs/mock/scenarios/ask-keyboard.spec.ts](e2e/specs/mock/scenarios/ask-keyboard.spec.ts)
- [e2e/specs/mock/scenarios/ask-question-refine.spec.ts](e2e/specs/mock/scenarios/ask-question-refine.spec.ts)
- [e2e/specs/mock/scenarios/composer-pane-controls.spec.ts](e2e/specs/mock/scenarios/composer-pane-controls.spec.ts)
- [e2e/specs/mock/scenarios/composer-skills.spec.ts](e2e/specs/mock/scenarios/composer-skills.spec.ts)
- [e2e/specs/mock/scenarios/model-maker-icons.spec.ts](e2e/specs/mock/scenarios/model-maker-icons.spec.ts)
- [e2e/specs/mock/scenarios/model-selector-search.spec.ts](e2e/specs/mock/scenarios/model-selector-search.spec.ts)
- [packages/api/src/agents/hitl/byom.spec.ts](packages/api/src/agents/hitl/byom.spec.ts)
- [packages/api/src/agents/hitl/byom.ts](packages/api/src/agents/hitl/byom.ts)
- [packages/api/src/code/decision.spec.ts](packages/api/src/code/decision.spec.ts)
- [packages/api/src/code/decision.ts](packages/api/src/code/decision.ts)
- [packages/chat/src/components/composer/DuringRunSendButton.tsx](packages/chat/src/components/composer/DuringRunSendButton.tsx)
- [packages/chat/src/components/composer/__tests__/DuringRunSendButton.spec.tsx](packages/chat/src/components/composer/__tests__/DuringRunSendButton.spec.tsx)
- [packages/chat/src/components/composer/ask/Popover.tsx](packages/chat/src/components/composer/ask/Popover.tsx)
- [packages/chat/src/components/composer/ask/__tests__/Popover.spec.tsx](packages/chat/src/components/composer/ask/__tests__/Popover.spec.tsx)
- [packages/chat/src/components/composer/popover/Command.tsx](packages/chat/src/components/composer/popover/Command.tsx)
- [packages/chat/src/components/composer/popover/Skills.tsx](packages/chat/src/components/composer/popover/Skills.tsx)
- [packages/chat/src/components/composer/popover/__tests__/Skills.spec.tsx](packages/chat/src/components/composer/popover/__tests__/Skills.spec.tsx)
- [packages/chat/src/core/code/index.ts](packages/chat/src/core/code/index.ts)
- [packages/chat/src/react/parts/ask.tsx](packages/chat/src/react/parts/ask.tsx)
- [packages/data-provider/src/code/workspace.ts](packages/data-provider/src/code/workspace.ts)

</details>



This page documents the architecture of the LibreChat chat input interface (`ChatForm`), textarea lifecycle management, autosave mechanics, file attachment pipelines, command systems (mentions, skills, prompts), model selection, token usage metering, and the submission and resumable SSE execution pipeline.

---

## 1. ChatForm Component & Form Context

The chat input interface is anchored by the `ChatForm` component defined in `client/src/components/Chat/Input/ChatForm.tsx`. It acts as the central composer surface in LibreChat, operating inside `ChatView` (`client/src/components/Chat/ChatView.tsx`), which wraps the component tree with `ChatFormProvider` (backed by `react-hook-form`) and `ChatContext` [client/src/components/Chat/Input/ChatForm.tsx:1-53]().

`ChatForm` receives properties defining its layout position (`isLandingPage`, `centerFormOnLanding`, `footerBelow`), conversation state (`conversation`, `files`, `setFiles`), and submission lifecycle flags (`isSubmitting`) [client/src/components/Chat/Input/ChatForm.tsx:94-130]().

```mermaid
graph TD
    ChatView["ChatView\n(client/src/components/Chat/ChatView.tsx)"] --> ChatFormProvider["ChatFormProvider\n(react-hook-form)"]
    ChatFormProvider --> ChatForm["ChatForm\n(client/src/components/Chat/Input/ChatForm.tsx)"]
    ChatForm --> Textarea["TextareaAutosize\n(client/src/components/Chat/Input/ChatForm.tsx)"]
    ChatForm --> AttachMenu["AttachFileMenu\n(client/src/components/Chat/Input/Files/AttachFileMenu.tsx)"]
    ChatForm --> SubmitButton["SendButton / DuringRunSendButton\n(client/src/components/Chat/Input/ChatForm.tsx)"]

    subgraph "NaturalLanguageSpace_to_CodeEntitySpace"
        LS1["User Typing & Formatting"] --> Textarea
        LS2["Attaching Files"] --> AttachMenu
        LS3["Submitting Message"] --> SubmitButton
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `client/src/components/Chat/Input/ChatForm.tsx:1-180`, `client/src/components/Chat/ChatView.tsx:1-162`

---

## 2. Textarea Lifecycle, Shortcuts & Autosave

Text input management is handled by `useTextarea` (`client/src/hooks/Input/useTextarea.ts`), which monitors keyboard events, handles command insertions, manages composer state across conversations, and coordinates paste-to-file conversions [client/src/hooks/Input/useTextarea.ts:46-95]().

Draft persistence across unmounts, tab switches, and conversation navigation is delegated to `useAutoSave` (`client/src/hooks/Input/useAutoSave.ts`). `useAutoSave` serializes textarea content and attached file lists into local storage or state atoms keyed by conversation or pending draft identifiers [client/src/hooks/Input/useAutoSave.ts:1-65]().

```mermaid
graph TD
    UserTyping["User Input in Textarea"] --> UseTextarea["useTextarea()\n(client/src/hooks/Input/useTextarea.ts)"]
    UseTextarea --> FormContext["ChatFormContext setValue()\n(client/src/hooks/Input/useTextarea.ts)"]
    FormContext --> UseAutoSave["useAutoSave()\n(client/src/hooks/Input/useAutoSave.ts)"]
    UseAutoSave --> DraftStorage["LocalStorage / Draft Atoms\n(client/src/utils/drafts.ts)"]

    subgraph "CodeEntitySpace"
        UseTextarea
        UseAutoSave
        DraftStorage
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `client/src/hooks/Input/useTextarea.ts:1-90`, `client/src/hooks/Input/useAutoSave.ts:1-65`

---

## 3. File Attachments & Upload Pipeline

File handling within the composer is controlled by attachment components and `useFileUploadRouter` (`client/src/hooks/Files/useFileUploadRouter.ts`). It inspects the current agent, endpoint configuration, and upload limits to filter acceptable MIME types and categories (images, documents, video, audio) [client/src/hooks/Input/useTextarea.ts:78-85]().

When files are selected or dropped onto the composer, the underlying file handlers process the upload lifecycle, tracking progress and updating the `files` map passed to `ChatForm` [client/src/components/Chat/Input/ChatForm.tsx:121-126]().

```mermaid
graph TD
    UserClick["Attach File / Drag-Drop"] --> FileRouter["useFileUploadRouter()\n(client/src/hooks/Files/useFileUploadRouter.ts)"]
    FileRouter --> MimeFilter["Upload Options Validation\n(librechat-data-provider)"]
    MimeFilter --> FileHandler["File Handling Pipeline\n(client/src/hooks/Files/useFileHandling.ts)"]
    FileHandler --> StateUpdate["setFiles Map Update\n(ExtendedFile)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `client/src/hooks/Files/useFileUploadRouter.ts:1-50`, `client/src/hooks/Input/useTextarea.ts:75-90`

---

## 4. Commands, Mentions & Prompts

The input field parses inline tokens to trigger specialized command palettes:
- **Mentions (`Mention.tsx`)**: Allows switching endpoints, agents, or assistants inline.
- **Skills (`SkillsCommand.tsx`)**: Invokes manual skills or code interpreter resources.
- **Prompts (`PromptsCommand.tsx`)**: Inserts pre-configured prompt templates into the composer buffer via `activePrompt` state atoms [client/src/hooks/Input/useTextarea.ts:100-153]().

Sources: `client/src/components/Chat/Input/ChatForm.tsx:59-78`, `client/src/hooks/Input/useTextarea.ts:100-155`

---

## 5. Model Selection, Steering & Token Usage Meter

### Model Selector
The header model selector (`ModelSelector.tsx`) allows users to switch active models, endpoints, and model specs before submission, updating the active conversation configuration via state families like `conversationByIndex` [client/src/store/families.ts:22-30]().

### Steering & Queued Turns
During active generation, the composer transitions to support steering or queuing new turns. Hooks like `useSteering` (`client/src/hooks/Chat/useSteering.ts`) and queue subsystems manage mid-flight prompts that modify execution or append queued turns [client/src/hooks/Chat/__tests__/useSteering.spec.tsx:2-55](). Mid-run steering edits and server-applied parts are rendered via `SteerPart` components [client/src/components/Chat/Messages/Content/Parts/SteerPart.tsx:25-52]().

### Code Workspace Menu
The `CodeWorkspaceMenu` component [client/src/components/Chat/Input/CodeWorkspaceMenu.tsx:1-194]() provides an interface for managing code environments and workspaces, particularly for agents that support stateful code sessions. It allows users to select, attach, detach, or move conversations between different code environments and workspaces. The menu displays the current environment and workspace, along with options for checkout modes (e.g., `auto`, `isolated`, `source`) [client/src/components/Chat/Input/CodeWorkspaceMenu.tsx:62-93]().

The `useCodeWorkspace` hook [client/src/hooks/Agents/useCodeWorkspace.ts:1-179]() determines the available code environments and workspaces based on the conversation's agent, user permissions, and system configuration. It resolves the workspace lock status, environment decisions, and potential transitions (attach, detach, move) [client/src/hooks/Agents/useCodeWorkspace.ts:111-179]().

```mermaid
graph TD
    User["User Interaction"] --> CodeWorkspaceMenu["CodeWorkspaceMenu\n(client/src/components/Chat/Input/CodeWorkspaceMenu.tsx)"]
    CodeWorkspaceMenu --> UseCodeWorkspace["useCodeWorkspace()\n(client/src/hooks/Agents/useCodeWorkspace.ts)"]
    UseCodeWorkspace --> AgentConfig["Agent Configuration\n(agentsConfig)"]
    UseCodeWorkspace --> UserPermissions["User Permissions\n(canRunCode)"]
    UseCodeWorkspace --> ConversationState["Conversation State\n(conversation.codeWorkspaces)"]
    UseCodeWorkspace --> CodeEnvironmentStatusQueries["useCodeEnvironmentStatusQueries()\n(client/src/data-provider/Endpoints/queries.ts)"]
    CodeWorkspaceMenu --> DataService["dataService.moveConversationCodeEnvironment()\n(librechat-data-provider)"]
    CodeWorkspaceMenu --> DataService2["dataService.reconcileConversationCodeEnvironment()\n(librechat-data-provider)"]

    subgraph "CodeEntitySpace"
        CodeWorkspaceMenu
        UseCodeWorkspace
        CodeEnvironmentStatusQueries
        DataService
        DataService2
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `client/src/components/Chat/Input/CodeWorkspaceMenu.tsx:1-194`, `client/src/hooks/Agents/useCodeWorkspace.ts:1-179`, `client/src/data-provider/Endpoints/queries.ts:1-100`

### Token Usage Meter
Token consumption and usage metrics are aggregated via hooks such as `useTokenUsage.ts` and rendered using atom stores like `activeUsageResponseIdFamily` (`client/src/components/Chat/Input/TokenUsage/store.ts`) to display real-time token usage breakdown [client/src/hooks/Chat/useTokenUsage.ts:1-40]().

Sources: `client/src/hooks/Chat/useSteering.ts:85-120`, `client/src/store/families.ts:20-45`, `client/src/components/Chat/Messages/Content/Parts/SteerPart.tsx:25-52`, `client/src/hooks/Chat/__tests__/useSteering.spec.tsx:2-55`

---

## 6. Message Submission Pipeline

When the user submits text from the composer (`submitFromComposer`), execution flows through `useChatFunctions` (`client/src/hooks/Chat/useChatFunctions.ts`), which constructs user/assistant message objects, assigns parent IDs, and triggers the execution pipeline via `useResumableSSE` (`client/src/hooks/SSE/useResumableSSE.ts`) and `useSSE` (`client/src/hooks/SSE/useSSE.ts`) [client/src/hooks/Chat/useChatFunctions.ts:18](). Resumable SSE decouples the POST request start from GET stream subscriptions, allowing robust auto-reconnection with exponential backoff [client/src/hooks/SSE/useResumableSSE.ts:51-61]().

```mermaid
graph TD
    UserSubmit["submitFromComposer()\n(client/src/components/Chat/Input/submit.ts)"] --> ChatFunctions["useChatFunctions.ask()\n(client/src/hooks/Chat/useChatFunctions.ts)"]
    ChatFunctions --> Payload["createPayload()\n(librechat-data-provider)"]
    Payload --> ResumableSSE["useResumableSSE()\n(client/src/hooks/SSE/useResumableSSE.ts)"]
    ResumableSSE --> SSEEndpoint["POST /api/chat or /api/agents\n(Backend API)"]

    subgraph "CodeEntitySpace"
        UserSubmit
        ChatFunctions
        Payload
        ResumableSSE
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `client/src/hooks/Chat/useChatFunctions.ts:55-110`, `client/src/hooks/SSE/useResumableSSE.ts:62-140`, `client/src/hooks/SSE/useSSE.ts:43-85`

---

# Page: Message Rendering & Content Parts

# Message Rendering & Content Parts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/Providers/MediaContext.tsx](client/src/Providers/MediaContext.tsx)
- [client/src/Providers/MessagesHostContext.tsx](client/src/Providers/MessagesHostContext.tsx)
- [client/src/components/Chat/Messages/Content/ActivityPhaseGroup.tsx](client/src/components/Chat/Messages/Content/ActivityPhaseGroup.tsx)
- [client/src/components/Chat/Messages/Content/AgentHandoff.tsx](client/src/components/Chat/Messages/Content/AgentHandoff.tsx)
- [client/src/components/Chat/Messages/Content/ContentParts.tsx](client/src/components/Chat/Messages/Content/ContentParts.tsx)
- [client/src/components/Chat/Messages/Content/Markdown.tsx](client/src/components/Chat/Messages/Content/Markdown.tsx)
- [client/src/components/Chat/Messages/Content/MarkdownComponents.tsx](client/src/components/Chat/Messages/Content/MarkdownComponents.tsx)
- [client/src/components/Chat/Messages/Content/MarkdownErrorBoundary.tsx](client/src/components/Chat/Messages/Content/MarkdownErrorBoundary.tsx)
- [client/src/components/Chat/Messages/Content/MarkdownLite.tsx](client/src/components/Chat/Messages/Content/MarkdownLite.tsx)
- [client/src/components/Chat/Messages/Content/MemoryArtifacts.tsx](client/src/components/Chat/Messages/Content/MemoryArtifacts.tsx)
- [client/src/components/Chat/Messages/Content/MessageContent.tsx](client/src/components/Chat/Messages/Content/MessageContent.tsx)
- [client/src/components/Chat/Messages/Content/ParallelContent.tsx](client/src/components/Chat/Messages/Content/ParallelContent.tsx)
- [client/src/components/Chat/Messages/Content/Part.tsx](client/src/components/Chat/Messages/Content/Part.tsx)
- [client/src/components/Chat/Messages/Content/Parts/BashCall.tsx](client/src/components/Chat/Messages/Content/Parts/BashCall.tsx)
- [client/src/components/Chat/Messages/Content/Parts/ExecuteCode.tsx](client/src/components/Chat/Messages/Content/Parts/ExecuteCode.tsx)
- [client/src/components/Chat/Messages/Content/Parts/FileAuthoringCall.tsx](client/src/components/Chat/Messages/Content/Parts/FileAuthoringCall.tsx)
- [client/src/components/Chat/Messages/Content/Parts/OpenAIImageGen/OpenAIImageGen.tsx](client/src/components/Chat/Messages/Content/Parts/OpenAIImageGen/OpenAIImageGen.tsx)
- [client/src/components/Chat/Messages/Content/Parts/ReadFileCall.tsx](client/src/components/Chat/Messages/Content/Parts/ReadFileCall.tsx)
- [client/src/components/Chat/Messages/Content/Parts/Reasoning.tsx](client/src/components/Chat/Messages/Content/Parts/Reasoning.tsx)
- [client/src/components/Chat/Messages/Content/Parts/SkillCall.tsx](client/src/components/Chat/Messages/Content/Parts/SkillCall.tsx)
- [client/src/components/Chat/Messages/Content/Parts/SubagentCall.tsx](client/src/components/Chat/Messages/Content/Parts/SubagentCall.tsx)
- [client/src/components/Chat/Messages/Content/Parts/Thinking.tsx](client/src/components/Chat/Messages/Content/Parts/Thinking.tsx)
- [client/src/components/Chat/Messages/Content/Parts/__tests__/BashCall.test.tsx](client/src/components/Chat/Messages/Content/Parts/__tests__/BashCall.test.tsx)
- [client/src/components/Chat/Messages/Content/Parts/__tests__/FileAuthoringCall.test.tsx](client/src/components/Chat/Messages/Content/Parts/__tests__/FileAuthoringCall.test.tsx)
- [client/src/components/Chat/Messages/Content/Parts/__tests__/ReasoningCompact.test.tsx](client/src/components/Chat/Messages/Content/Parts/__tests__/ReasoningCompact.test.tsx)
- [client/src/components/Chat/Messages/Content/Parts/__tests__/SkillCall.test.tsx](client/src/components/Chat/Messages/Content/Parts/__tests__/SkillCall.test.tsx)
- [client/src/components/Chat/Messages/Content/Parts/__tests__/SubagentCall.share.test.tsx](client/src/components/Chat/Messages/Content/Parts/__tests__/SubagentCall.share.test.tsx)
- [client/src/components/Chat/Messages/Content/Parts/__tests__/SubagentCall.test.tsx](client/src/components/Chat/Messages/Content/Parts/__tests__/SubagentCall.test.tsx)
- [client/src/components/Chat/Messages/Content/Parts/__tests__/Thinking.test.tsx](client/src/components/Chat/Messages/Content/Parts/__tests__/Thinking.test.tsx)
- [client/src/components/Chat/Messages/Content/Parts/useToolCallState.ts](client/src/components/Chat/Messages/Content/Parts/useToolCallState.ts)
- [client/src/components/Chat/Messages/Content/ProgressText.tsx](client/src/components/Chat/Messages/Content/ProgressText.tsx)
- [client/src/components/Chat/Messages/Content/RetrievalCall.tsx](client/src/components/Chat/Messages/Content/RetrievalCall.tsx)
- [client/src/components/Chat/Messages/Content/SearchContent.tsx](client/src/components/Chat/Messages/Content/SearchContent.tsx)
- [client/src/components/Chat/Messages/Content/ToolCall.tsx](client/src/components/Chat/Messages/Content/ToolCall.tsx)
- [client/src/components/Chat/Messages/Content/ToolCallGroup.tsx](client/src/components/Chat/Messages/Content/ToolCallGroup.tsx)
- [client/src/components/Chat/Messages/Content/ToolOutput/OutputRenderer.tsx](client/src/components/Chat/Messages/Content/ToolOutput/OutputRenderer.tsx)
- [client/src/components/Chat/Messages/Content/ToolOutput/__tests__/OutputRenderer.test.tsx](client/src/components/Chat/Messages/Content/ToolOutput/__tests__/OutputRenderer.test.tsx)
- [client/src/components/Chat/Messages/Content/WebSearch.tsx](client/src/components/Chat/Messages/Content/WebSearch.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/ActivityPhaseGroup.test.tsx](client/src/components/Chat/Messages/Content/__tests__/ActivityPhaseGroup.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/ContentParts.integration.test.tsx](client/src/components/Chat/Messages/Content/__tests__/ContentParts.integration.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/ContentParts.test.tsx](client/src/components/Chat/Messages/Content/__tests__/ContentParts.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/LiveParity.test.tsx](client/src/components/Chat/Messages/Content/__tests__/LiveParity.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/MarkdownHighlight.test.tsx](client/src/components/Chat/Messages/Content/__tests__/MarkdownHighlight.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/MarkdownImage.test.tsx](client/src/components/Chat/Messages/Content/__tests__/MarkdownImage.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/MemoryArtifacts.test.tsx](client/src/components/Chat/Messages/Content/__tests__/MemoryArtifacts.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/OpenAIImageGen.test.tsx](client/src/components/Chat/Messages/Content/__tests__/OpenAIImageGen.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/ParallelContent.test.ts](client/src/components/Chat/Messages/Content/__tests__/ParallelContent.test.ts)
- [client/src/components/Chat/Messages/Content/__tests__/ProgressText.test.tsx](client/src/components/Chat/Messages/Content/__tests__/ProgressText.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/ToolCall.test.tsx](client/src/components/Chat/Messages/Content/__tests__/ToolCall.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/ToolCallGroup.test.tsx](client/src/components/Chat/Messages/Content/__tests__/ToolCallGroup.test.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/WebSearch.test.tsx](client/src/components/Chat/Messages/Content/__tests__/WebSearch.test.tsx)
- [client/src/components/Chat/Messages/Content/live.ts](client/src/components/Chat/Messages/Content/live.ts)
- [client/src/components/Chat/Messages/Content/markdownConfig.ts](client/src/components/Chat/Messages/Content/markdownConfig.ts)
- [client/src/components/Chat/Messages/SearchMessage.tsx](client/src/components/Chat/Messages/SearchMessage.tsx)
- [client/src/components/Chat/Messages/ui/__tests__/MessageRender.wakeup.spec.tsx](client/src/components/Chat/Messages/ui/__tests__/MessageRender.wakeup.spec.tsx)
- [client/src/components/Chat/Trace/preview.ts](client/src/components/Chat/Trace/preview.ts)
- [client/src/components/Share/Message.subagent.spec.tsx](client/src/components/Share/Message.subagent.spec.tsx)
- [client/src/components/Share/Message.tsx](client/src/components/Share/Message.tsx)
- [client/src/components/Web/Sources.tsx](client/src/components/Web/Sources.tsx)
- [client/src/routes/Search.tsx](client/src/routes/Search.tsx)
- [client/src/utils/index.ts](client/src/utils/index.ts)
- [client/src/utils/latex.spec.ts](client/src/utils/latex.spec.ts)
- [client/src/utils/latex.ts](client/src/utils/latex.ts)
- [e2e/specs/mock/activity-fold.spec.ts](e2e/specs/mock/activity-fold.spec.ts)
- [e2e/specs/mock/scenarios/fold-tree.spec.ts](e2e/specs/mock/scenarios/fold-tree.spec.ts)
- [e2e/specs/mock/scenarios/long-conversation-mount.spec.ts](e2e/specs/mock/scenarios/long-conversation-mount.spec.ts)
- [e2e/specs/mock/scenarios/message-footer.spec.ts](e2e/specs/mock/scenarios/message-footer.spec.ts)
- [e2e/specs/mock/scenarios/source-rails.spec.ts](e2e/specs/mock/scenarios/source-rails.spec.ts)
- [e2e/specs/mock/scenarios/subagent-shared-dialog.spec.ts](e2e/specs/mock/scenarios/subagent-shared-dialog.spec.ts)
- [e2e/specs/mock/scenarios/tool-headers.spec.ts](e2e/specs/mock/scenarios/tool-headers.spec.ts)
- [eslint-suppressions.json](eslint-suppressions.json)
- [packages/chat/src/__fixtures__/messagesHost.ts](packages/chat/src/__fixtures__/messagesHost.ts)
- [packages/chat/src/components.ts](packages/chat/src/components.ts)
- [packages/chat/src/components/messages/ContentRow.tsx](packages/chat/src/components/messages/ContentRow.tsx)
- [packages/chat/src/components/messages/MessageFooter.tsx](packages/chat/src/components/messages/MessageFooter.tsx)
- [packages/chat/src/components/messages/MessagesView.tsx](packages/chat/src/components/messages/MessagesView.tsx)
- [packages/chat/src/components/messages/WakeupRow.tsx](packages/chat/src/components/messages/WakeupRow.tsx)
- [packages/chat/src/components/messages/__tests__/ContentRow.spec.tsx](packages/chat/src/components/messages/__tests__/ContentRow.spec.tsx)
- [packages/chat/src/components/messages/__tests__/MessageFooter.spec.tsx](packages/chat/src/components/messages/__tests__/MessageFooter.spec.tsx)
- [packages/chat/src/components/messages/__tests__/MessagesView.spec.tsx](packages/chat/src/components/messages/__tests__/MessagesView.spec.tsx)
- [packages/chat/src/components/messages/__tests__/WakeupRow.spec.tsx](packages/chat/src/components/messages/__tests__/WakeupRow.spec.tsx)
- [packages/chat/src/components/messages/thread/__tests__/MultiMessage.spec.tsx](packages/chat/src/components/messages/thread/__tests__/MultiMessage.spec.tsx)
- [packages/chat/src/react.ts](packages/chat/src/react.ts)
- [packages/chat/src/react/messages/host.tsx](packages/chat/src/react/messages/host.tsx)
- [packages/chat/test/consumer.spec.tsx](packages/chat/test/consumer.spec.tsx)

</details>



## Purpose & Scope

This page covers the frontend message rendering pipeline in LibreChat, detailing how chat histories, real-time Server-Sent Events (SSE), and complex multimodal content are transformed into responsive React components. It spans the top-level virtualization container (`MessagesView`), row layouts (`MessageRender`, `MessageParts`), granular content breakdown (`ContentParts`, `Part`), rich text handling (Markdown, LaTeX), and structured execution outputs (tool calls, reasoning tokens, and activity phases). 

For subagent activity views, execution trace logs, and message mutation controls, see [Subagent Threads, Traces & Editing](#7.3.1).

---

## 1. MessagesView & Message Layout

The message rendering engine begins at `MessagesView`, which wraps conversation trees with state providers, message scrolling hooks (`useMessageScrolling`), and progressive row mounting (`useProgressiveRowMount`) to optimize DOM performance for long chat histories `[packages/chat/src/components.ts:80-112]()`. 

Individual rows are managed by `MessageRender` (or `MessageParts`) which wraps message content in a standard layout (`MessageRow`) incorporating user/assistant icons, headers, sibling navigation (`SiblingSwitch`), and action toolbars (`HoverButtons`) `[packages/chat/src/components.ts:80-112]()`. `MessageNav` builds sidebar/rail jump navigation by reading message DOM nodes and text previews `[packages/chat/src/components.ts:109-109]()`.

```mermaid
graph TD
    NaturalLanguageChat[""Natural Language Chat History""] --> MessagesView[""MessagesView.tsx (MessagesView)""]
    MessagesView --> ScrollHook[""useMessageScrolling.ts (useMessageScrolling)""]
    MessagesView --> MountHook[""useProgressiveRowMount (RowMountProvider)""]
    MountHook --> MessageRowWrapper[""MessageParts.tsx (MessageParts)""]
    MessageRowWrapper --> MessageUI[""MessageRender.tsx (MessageRender)""]
    MessageRowComp[""MessageRow.tsx (MessageRow)""] --> MessageUI
    
    subgraph Code_Entity_Space
        MessagesView
        ScrollHook
        MountHook
        MessageRowWrapper
        MessageUI
        MessageRowComp
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[packages/chat/src/components.ts:80-112]()`, `[client/src/components/Chat/Messages/Content/ContentParts.tsx:1-49]()`

---

## 2. ContentParts Architecture

LibreChat parses assistant and user messages into sequential content parts using `ContentParts.tsx` and `Part.tsx` `[client/src/components/Chat/Messages/Content/ContentParts.tsx:1-61]()`, `[client/src/components/Chat/Messages/Content/Part.tsx:1-61]()`. Instead of treating a message as a monolithic text string, the streaming runtime segments data into distinct content types defined in `@librechat/data-provider`:
- `ContentTypes.TEXT`: Standard markdown or plain text responses.
- `ContentTypes.THINK`: Reasoning or internal monologue tokens (`Reasoning`, `ReasoningMarker`) `[client/src/components/Chat/Messages/Content/Parts/Reasoning.tsx:1-40]()`.
- `ContentTypes.TOOL_CALL`: Executed function calls, MCP commands, and custom tool output cards `[client/src/components/Chat/Messages/Content/ToolCall.tsx:46-84]()`.
- `ContentTypes.SUMMARY`: Compaction or summarization records.
- `ContentTypes.ERROR`: Failure states handled via `ErrorMessage` and `ConnectionError` `[client/src/components/Chat/Messages/Content/MessageContent.tsx:1-50]()`.

```mermaid
graph TD
    UserPrompt[""User Message & Agent SSE Stream""] --> ContentParts[""ContentParts.tsx (collectMessageContent)""]
    ContentParts --> PartRouter[""Part.tsx (tools / renderers)""]
    
    PartRouter --> TextType[""ContentTypes.TEXT -> Text.tsx""]
    PartRouter --> ThinkType[""ContentTypes.THINK -> Reasoning.tsx""]
    PartRouter --> ToolType[""ContentTypes.TOOL_CALL -> ToolCall.tsx""]
    PartRouter --> ErrorType[""ContentTypes.ERROR -> ErrorMessage""]

    subgraph Code_Entity_Space
        ContentParts
        PartRouter
        TextType
        ThinkType
        ToolType
        ErrorType
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[client/src/components/Chat/Messages/Content/ContentParts.tsx:1-61]()`, `[client/src/components/Chat/Messages/Content/Part.tsx:1-61]()`, `[client/src/components/Chat/Messages/Content/ToolCall.tsx:46-84]()`

---

## 3. Markdown, LaTeX & Media Rendering

Text content parts are passed to `MessageContent`, which determines whether to render via full `Markdown` rendering or lightweight user-message markdown (`MarkdownLite`) `[client/src/components/Chat/Messages/Content/Markdown.tsx:14-64]()`. 

The core `Markdown` component (`Markdown.tsx`) integrates remark and rehype plugins, handling streaming animation thresholds, error boundaries (`MarkdownErrorBoundary`), and LaTeX parsing configuration `[client/src/components/Chat/Messages/Content/Markdown.tsx:14-64]()`. Multimodal attachments, images, web search source indicators, and code sandbox outputs are embedded inline within the content stream.

Sources: `[client/src/components/Chat/Messages/Content/Markdown.tsx:14-64]()`, `[client/src/components/Chat/Messages/Content/MessageContent.tsx:1-50]()`

---

## 4. Tool Calls & Activity Phases

Tool executions and multi-step agent actions are rendered via `ToolCall.tsx` and grouped using `ActivityPhaseGroup.tsx` `[client/src/components/Chat/Messages/Content/ToolCall.tsx:46-84]()`, `[client/src/components/Chat/Messages/Content/ActivityPhaseGroup.tsx:67-115]()`. 

The component parses tool identities, distinguishes Model Context Protocol (MCP) servers using `Constants.mcp_delimiter`, handles OAuth bindings, and reflects run-step execution metadata (`runStepStatus`, `runStepDurationMs`) `[client/src/components/Chat/Messages/Content/ToolCall.tsx:100-140]()`.

```mermaid
graph TD
    ToolStream[""SSE Run Step Events""] --> ToolCallComp[""ToolCall.tsx (ToolCall)""]
    ToolCallComp --> MCPParser[""splitToolCallName / mcpServerNames""]
    ToolCallComp --> AuthCheck[""bindOAuth / ToolAuthWarning""]
    ActivityGroup[""ActivityPhaseGroup.tsx (ActivityPhaseGroup)""] --> GroupComp[""ToolCallGroup.tsx (ToolCallGroup)""]
    GroupComp --> ToolCallComp

    subgraph Code_Entity_Space
        ToolCallComp
        MCPParser
        AuthCheck
        ActivityGroup
        GroupComp
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[client/src/components/Chat/Messages/Content/ToolCall.tsx:46-140]()`, `[client/src/components/Chat/Messages/Content/ActivityPhaseGroup.tsx:67-115]()`, `[client/src/components/Chat/Messages/Content/ToolCallGroup.tsx:93-110]()`

---

## 5. Subagents, Traces & Editing

Subagent activities, execution trace inspections, hover action buttons, and edit/regenerate/compaction controls are managed through dedicated child interfaces. 

For full technical details on subagent threads, trace visualizers, and message editing mechanics, see [Subagent Threads, Traces & Editing](#7.3.1).

Sources: `[client/src/components/Chat/Messages/Content/ContentParts.tsx:1-49]()`, `[packages/chat/src/react.ts:1-10]()`

---

# Page: Subagent Threads, Traces & Editing

# Subagent Threads, Traces & Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/Providers/__tests__/SubagentsHostContext.spec.tsx](client/src/Providers/__tests__/SubagentsHostContext.spec.tsx)
- [client/src/components/Chat/AddMultiConvo.tsx](client/src/components/Chat/AddMultiConvo.tsx)
- [client/src/components/Chat/ExportAndShareMenu.tsx](client/src/components/Chat/ExportAndShareMenu.tsx)
- [client/src/components/Chat/Input/PopoverButtons.tsx](client/src/components/Chat/Input/PopoverButtons.tsx)
- [client/src/components/Chat/Menus/BookmarkMenu.tsx](client/src/components/Chat/Menus/BookmarkMenu.tsx)
- [client/src/components/Chat/Menus/Presets/EditPresetDialog.tsx](client/src/components/Chat/Menus/Presets/EditPresetDialog.tsx)
- [client/src/components/Chat/Menus/Presets/PresetItems.tsx](client/src/components/Chat/Menus/Presets/PresetItems.tsx)
- [client/src/components/Chat/Menus/PresetsMenu.tsx](client/src/components/Chat/Menus/PresetsMenu.tsx)
- [client/src/components/Chat/Messages/Content/EditContentParts.tsx](client/src/components/Chat/Messages/Content/EditContentParts.tsx)
- [client/src/components/Chat/Messages/Content/EditMessage.tsx](client/src/components/Chat/Messages/Content/EditMessage.tsx)
- [client/src/components/Chat/Messages/Content/Parts/MemoryCall.tsx](client/src/components/Chat/Messages/Content/Parts/MemoryCall.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/EditContentParts.spec.tsx](client/src/components/Chat/Messages/Content/__tests__/EditContentParts.spec.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/EditMessage.spec.tsx](client/src/components/Chat/Messages/Content/__tests__/EditMessage.spec.tsx)
- [client/src/components/Chat/Messages/Content/__tests__/preparation.test.tsx](client/src/components/Chat/Messages/Content/__tests__/preparation.test.tsx)
- [client/src/components/Chat/Messages/__tests__/HoverButtons.spec.tsx](client/src/components/Chat/Messages/__tests__/HoverButtons.spec.tsx)
- [client/src/components/Chat/Presentation.test.tsx](client/src/components/Chat/Presentation.test.tsx)
- [client/src/components/Chat/Presentation.tsx](client/src/components/Chat/Presentation.tsx)
- [client/src/components/Nav/ExportConversation/ExportModal.tsx](client/src/components/Nav/ExportConversation/ExportModal.tsx)
- [client/src/hooks/Conversations/__tests__/format.test.ts](client/src/hooks/Conversations/__tests__/format.test.ts)
- [client/src/hooks/Conversations/format.ts](client/src/hooks/Conversations/format.ts)
- [client/src/hooks/Conversations/useExportConversation.ts](client/src/hooks/Conversations/useExportConversation.ts)
- [client/src/hooks/Conversations/usePresets.ts](client/src/hooks/Conversations/usePresets.ts)
- [client/src/hooks/index.ts](client/src/hooks/index.ts)
- [client/src/utils/files.spec.ts](client/src/utils/files.spec.ts)
- [client/src/utils/map.ts](client/src/utils/map.ts)
- [e2e/specs/mock/compaction.helpers.ts](e2e/specs/mock/compaction.helpers.ts)
- [e2e/specs/mock/hover-actions.spec.ts](e2e/specs/mock/hover-actions.spec.ts)
- [e2e/specs/mock/scenarios/compaction-abort-finalize.spec.ts](e2e/specs/mock/scenarios/compaction-abort-finalize.spec.ts)
- [e2e/specs/mock/scenarios/compaction-collision-settlement.spec.ts](e2e/specs/mock/scenarios/compaction-collision-settlement.spec.ts)
- [e2e/specs/mock/scenarios/compaction-rerun-controls.spec.ts](e2e/specs/mock/scenarios/compaction-rerun-controls.spec.ts)
- [e2e/specs/mock/scenarios/compaction-snapshot-modes.spec.ts](e2e/specs/mock/scenarios/compaction-snapshot-modes.spec.ts)
- [e2e/specs/mock/scenarios/step-reducer.spec.ts](e2e/specs/mock/scenarios/step-reducer.spec.ts)
- [packages/chat/src/components/subagents/__tests__/panel.spec.tsx](packages/chat/src/components/subagents/__tests__/panel.spec.tsx)
- [packages/chat/src/components/subagents/load.ts](packages/chat/src/components/subagents/load.ts)
- [packages/chat/src/components/subagents/panel.tsx](packages/chat/src/components/subagents/panel.tsx)
- [packages/chat/src/core/parts/index.ts](packages/chat/src/core/parts/index.ts)
- [packages/chat/src/react/subagents/context.ts](packages/chat/src/react/subagents/context.ts)
- [packages/chat/src/react/subagents/provider.tsx](packages/chat/src/react/subagents/provider.tsx)
- [packages/chat/src/react/subagents/state.ts](packages/chat/src/react/subagents/state.ts)
- [packages/chat/src/react/subagents/surface.tsx](packages/chat/src/react/subagents/surface.tsx)
- [packages/chat/src/react/subagents/thread.ts](packages/chat/src/react/subagents/thread.ts)
- [packages/data-provider/src/messages.spec.ts](packages/data-provider/src/messages.spec.ts)
- [packages/data-provider/src/messages.ts](packages/data-provider/src/messages.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of subagent execution threads, conversational trace visualization, message hover action controls, inline editing/regeneration/compaction workflows, and message navigation rails in LibreChat. It covers how child agent activity is surfaced through reactive UI panels (`SubagentThreadPanel`), how trace data is modeled, how user interaction handles message updates (`EditMessage`, `EditContentParts`, `HoverButtons`), and how the document navigation rail indexes conversation turns (`MessageNav`).

---

## 1. Subagent Panels, Threads & Activity Stream

Subagents execute bounded child tasks within parent agent conversations. Their lifecycle and real-time output are coordinated via specialized React components, Jotai state atoms, and activity streams.

### Subagent Call Rendering and Ticker (`SubagentCall`)
The parent message renders child executions using `SubagentCall` [packages/chat/src/components/subagents/SubagentCall.tsx](). It manages a compact ticker view that displays real-time tool usage, reasoning, and status updates by listening to streamed events.

- **Throttling (`useThrottledValue`)**: To prevent excessive re-renders during high-frequency token streaming, `SubagentCall` uses a trailing-edge throttle (default `SUBAGENT_TICKER_THROTTLE_MS` = `400ms` [packages/chat/src/components/subagents/SubagentCall.tsx]()) with a low-buffer pass-through threshold (`TICKER_PASSTHROUGH_CHARS` = `120` [packages/chat/src/components/subagents/SubagentCall.tsx]()).
- **Progress Atoms**: Progress is retrieved from the `subagentProgressByToolCallId` Jotai atom family, keyed by parent message ID, tool call ID, and part index via `subagentProgressKey` [packages/chat/src/react/subagents/state.ts]().

### Subagent Thread Panel (`SubagentThreadPanel`)
When a user clicks on a subagent call badge or ticker, `SubagentThreadPanel` [packages/chat/src/components/subagents/panel.tsx]() opens as a modal panel or sliding drawer.
- It wraps content in an `ApprovalProvider` [client/src/components/Chat/Messages/Content/ApprovalContext.tsx]() for Human-in-the-Loop tool authorizations.
- It provides command execution controls (`steer`, `queue`, `interrupt`, `cancel`) mapping keyboard shortcuts (`CONTROL_FOR_ACTION` [packages/chat/src/components/subagents/panel.tsx]()) to backend subagent control mutations (`useSubagentControlMutation` [packages/chat/src/components/subagents/panel.tsx]()).
- It fetches durable thread views using `useSubagentThreadQuery` [packages/chat/src/components/subagents/panel.tsx]().
- The `Presentation` component [client/src/components/Chat/Presentation.tsx]() conditionally renders `SubagentThreadPanel` within a `ParentSubagentsProvider` [client/src/components/Chat/Presentation.tsx:119-123](). The panel's visibility is controlled by the `activeSubagentPanel` atom [client/src/components/Chat/Presentation.tsx:50]().

### Activity Groups and Wakeup Continuation (`EventSubagentActivityGroup`, `Wakeup`)
- **`EventSubagentActivityGroup`**: Aggregates multiple subagent executions across parent message IDs into an expandable list with status counts (`STATUS_COUNT_LABEL_KEYS` [packages/chat/src/components/subagents/EventSubagentActivityGroup.tsx]()).
- **`Wakeup`**: Renders host-authored wake-up continuations using `WakeupTaskCard` and `SubagentOutcomeIcon` [client/src/components/Chat/Messages/Content/Wakeup.tsx]().

```mermaid
graph TD
    subagentCall["SubagentCall.tsx"] -->|Reads Progress Atom| atom["subagentProgressByToolCallId"]
    atom -->|Keyed by| progressKey["subagentProgressKey()"]
    userClick["User Interaction"] -->|Opens Panel| panel["SubagentThreadPanel.tsx"]
    panel -->|Fetches Durable Thread| threadQuery["useSubagentThreadQuery"]
    panel -->|Sends Control Action| controlMut["useSubagentControlMutation"]
    panel -->|Renders Activity Surface| activity["SubagentActivity.tsx"]
    Presentation["Presentation.tsx"] -->|Conditionally Renders| panel

    subagentCall -.->|"Natural Language: Child Agent Ticker"| subagentCall
    panel -.->|"Natural Language: Subagent Panel & Controls"| panel

    style subagentCall fill:#ffffff,stroke:#000000,stroke-width:1px
    style atom fill:#ffffff,stroke:#000000,stroke-width:1px
    style panel fill:#ffffff,stroke:#000000,stroke-width:1px
    style activity fill:#ffffff,stroke:#000000,stroke-width:1px
    style Presentation fill:#ffffff,stroke:#000000,stroke-width:1px
```
Sources: [packages/chat/src/components/subagents/SubagentCall.tsx](), [packages/chat/src/components/subagents/panel.tsx](), [packages/chat/src/components/subagents/SubagentActivity.tsx](), [packages/chat/src/components/subagents/EventSubagentActivityGroup.tsx](), [client/src/components/Chat/Messages/Content/Wakeup.tsx](), [client/src/components/Chat/Presentation.tsx](), [packages/chat/src/react/subagents/state.ts]()

---

## 2. Trace Viewer & Execution Inspector

The conversation trace viewer enables developers and users to inspect execution graphs, model latency, token usage, tool call execution parameters, and errors across conversation turns.

### Viewer Bootstrap and Model Building (`Viewer.tsx`)
The `Viewer` component [client/src/components/Chat/Trace/Viewer.tsx]() coordinates the trace data layer and visualization subcomponents:
- **Queries**: Fetches trace pages via `useConversationTraceRecordsQuery` [client/src/components/Chat/Trace/Viewer.tsx]() and Langfuse session links via `useGetLangfuseSessionLinkQuery` [client/src/components/Chat/Trace/Viewer.tsx]().
- **Trace Model (`buildTraceModel`)**: Transforms raw `TTraceRecord` arrays into a hierarchical `TraceModel` containing turns, steps, and nodes using `model.ts` [client/src/components/Chat/Trace/model.ts]().
- **Modes & Scales**: Supports `simple` vs `full` modes and `sequence` vs `time` scales (`traceModeAtom`, `traceScaleAtom` [client/src/components/Chat/Trace/store.ts]()).

```mermaid
graph TD
    viewer["Viewer.tsx"] -->|Fetches Records| traceQuery["useConversationTraceRecordsQuery"]
    viewer -->|Fetches Link| langfuseQuery["useGetLangfuseSessionLinkQuery"]
    traceQuery -->|Raw Records| model["model.ts buildTraceModel()"]
    model -->|Hierarchical TraceModel| ui["Trace UI Components"]

    viewer -.->|"Natural Language: Trace Viewer Dashboard"| viewer
    model -.->|"Natural Language: Trace Data Transformation"| model

    style viewer fill:#ffffff,stroke:#000000,stroke-width:1px
    style traceQuery fill:#ffffff,stroke:#000000,stroke-width:1px
    style model fill:#ffffff,stroke:#000000,stroke-width:1px
    style ui fill:#ffffff,stroke:#000000,stroke-width:1px
```
Sources: [client/src/components/Chat/Trace/Viewer.tsx](), [client/src/components/Chat/Trace/model.ts]()

---

## 3. Message Hover Buttons & Generation Capabilities

When hovering over message rows, `HoverButtons` [packages/chat/src/components/Messages/HoverButtons.tsx]() provides contextual actions via memoized `HoverButton` components such as copying, editing, continuing, forking, and regenerating.

### Capabilities Resolution (`useGenerationsByLatest`)
The availability of actions is determined by `useGenerationsByLatest` [client/src/hooks/useGenerationsByLatest.ts]():
- **Active Streaming**: While a message is actively streaming (`isActiveStreamingMessage`), generation-dependent buttons (edit, regenerate, continue) are disabled or hidden to prevent race conditions [packages/chat/src/components/Messages/HoverButtons.tsx:177-180]().
- **Copy Verification**: `getCanCopy` [packages/chat/src/components/Messages/HoverButtons.tsx]() validates whether a message contains copyable text using helper checks (`hasCopyableText` [client/src/hooks/Messages/useCopyToClipboard.ts]()).
- **Parent Resolution**: Determines whether a message parent is a user message by looking up IDs through message view contexts (`findMessageById` [packages/chat/src/components/Messages/HoverButtons.tsx:136-145]()).
- **Error Handling**: `HoverButtons` withholds fork and edit actions on error responses, offering only copy [client/src/components/Chat/Messages/__tests__/HoverButtons.spec.tsx:172-194]().

Sources: [packages/chat/src/components/Messages/HoverButtons.tsx](), [client/src/hooks/useGenerationsByLatest.ts](), [client/src/components/Chat/Messages/__tests__/HoverButtons.spec.tsx]()

---

## 4. Editing, Regenerating, Compaction & Message Navigation

### Message Editing (`EditMessage.tsx`)
The `EditMessage` component [client/src/components/Chat/Messages/Content/EditMessage.tsx]() manages inline text editing for user and assistant messages:
- **User Turn Resubmission (`resubmitMessage`)**: Updates text and invokes `ask()`, carrying forward override files (`keptFiles`), manual skills (`overrideManualSkills`), and quoted excerpts (`overrideQuotes`) [client/src/components/Chat/Messages/Content/EditMessage.tsx:76-95]().
- **Assistant Turn Regeneration (`rerunResponse`)**: Locates the parent message using `findRerunParent` [client/src/components/Chat/Messages/Content/EditMessage.tsx:112-118]() and triggers a regeneration run targeting the specific response message ID (`targetResponseMessageId`) [client/src/components/Chat/Messages/Content/EditMessage.tsx:119-135]().
- **Persistence (`updateMessage`)**: Persists edits via `useUpdateMessageMutation` [client/src/components/Chat/Messages/Content/EditMessage.tsx:145-153]().

### Content Part Editing (`EditContentParts.tsx`)
For messages with structured content parts, `EditContentParts` [client/src/components/Chat/Messages/Content/EditContentParts.tsx]() provides granular editing:
- **Editable Parts**: Identifies editable parts (e.g., `ContentTypes.TEXT`, `ContentTypes.THINK`) using `isEditablePart` [client/src/components/Chat/Messages/Content/EditContentParts.tsx:62-77]().
- **Draft Management**: Manages drafts for each editable part in a `Record<number, string>` state [client/src/components/Chat/Messages/Content/EditContentParts.tsx:79-81]().
- **Save Changes (`saveChanges`)**: Iterates through `changedParts` and calls `updateMessageContentMutation` for each modified part. It applies saved parts to the message tree using `applySavedParts` [client/src/components/Chat/Messages/Content/EditContentParts.tsx:159-174]().
- **Rerun Logic**: Similar to `EditMessage`, it determines `canRerun` based on whether the message is a user turn or has a rerun parent [client/src/components/Chat/Messages/Content/EditContentParts.tsx:104-107]().

### Message Navigation Rail (`MessageNav.tsx`)
The `MessageNav` component provides a side-rail navigation widget across conversation messages:
- **Entry Extraction (`buildEntry`, `buildSteerEntry`, `buildFallbackEntry`)**: Parses message content or DOM nodes (`extractPreviewFromContent`, `rowText`) to build lightweight `MessageEntry` objects [packages/chat/src/components/Messages/MessageNav.tsx:32-134]().
- **Preview Localization (`previewTextFor`)**: Formats tooltip and rib descriptions for start/end terminals or generated previews [packages/chat/src/components/Messages/MessageNav.tsx:148-163]().

```mermaid
graph TD
    editMsg["EditMessage.tsx"] -->|User Turn Draft| resubmitMsg["resubmitMessage() calls ask()"]
    editMsg -->|Assistant Turn Draft| rerunMsg["rerunResponse() via findRerunParent()"]
    editMsg -->|Direct Persistence| mutMsg["useUpdateMessageMutation()"]

    editParts["EditContentParts.tsx"] -->|Editable Parts| isEditable["isEditablePart()"]
    editParts -->|Draft Management| drafts["useState<Record<number, string>>()"]
    editParts -->|Save Changes| saveParts["saveChanges() calls updateMessageContentMutation()"]
    editParts -->|Apply to Tree| applyParts["applySavedParts()"]
    editParts -->|Rerun Logic| rerunParts["canRerun logic"]

    mutMsg -->|Updates DB| convoSchema["convo.ts (MongoDB Schema)"]
    saveParts -->|Updates DB| convoSchema

    nav["MessageNav.tsx"] -->|Extracts Entries| build["buildEntry() / buildSteerEntry()"]
    build -->|Formats Previews| preview["previewTextFor()"]

    editMsg -.->|"Natural Language: Inline Editor & Save"| editMsg
    editParts -.->|"Natural Language: Content Part Editor & Save"| editParts
    nav -.->|"Natural Language: Message Navigation Rail"| nav

    style editMsg fill:#ffffff,stroke:#000000,stroke-width:1px
    style editParts fill:#ffffff,stroke:#000000,stroke-width:1px
    style mutMsg fill:#ffffff,stroke:#000000,stroke-width:1px
    style saveParts fill:#ffffff,stroke:#000000,stroke-width:1px
    style nav fill:#ffffff,stroke:#000000,stroke-width:1px
    style build fill:#ffffff,stroke:#000000,stroke-width:1px
```
Sources: [client/src/components/Chat/Messages/Content/EditMessage.tsx](), [client/src/components/Chat/Messages/Content/EditContentParts.tsx](), [packages/chat/src/components/Messages/MessageNav.tsx](), [packages/data-schemas/src/schema/convo.ts]()

---

# Page: Client Data Layer & SSE Hooks

# Client Data Layer & SSE Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/Providers/ChatHostContext.tsx](client/src/Providers/ChatHostContext.tsx)
- [client/src/Providers/StreamHostContext.tsx](client/src/Providers/StreamHostContext.tsx)
- [client/src/data-provider/Messages/__tests__/queries.test.ts](client/src/data-provider/Messages/__tests__/queries.test.ts)
- [client/src/data-provider/Messages/queries.ts](client/src/data-provider/Messages/queries.ts)
- [client/src/data-provider/mutations.ts](client/src/data-provider/mutations.ts)
- [client/src/data-provider/queries.ts](client/src/data-provider/queries.ts)
- [client/src/hooks/Chat/__tests__/contract.spec.tsx](client/src/hooks/Chat/__tests__/contract.spec.tsx)
- [client/src/hooks/Chat/__tests__/feedback.spec.tsx](client/src/hooks/Chat/__tests__/feedback.spec.tsx)
- [client/src/hooks/Chat/__tests__/transport.spec.tsx](client/src/hooks/Chat/__tests__/transport.spec.tsx)
- [client/src/hooks/Chat/__tests__/turn.messageIds.spec.ts](client/src/hooks/Chat/__tests__/turn.messageIds.spec.ts)
- [client/src/hooks/Chat/services.ts](client/src/hooks/Chat/services.ts)
- [client/src/hooks/SSE/__tests__/useResumableSSE.spec.ts](client/src/hooks/SSE/__tests__/useResumableSSE.spec.ts)
- [client/src/hooks/SSE/__tests__/useResumeOnLoad.spec.tsx](client/src/hooks/SSE/__tests__/useResumeOnLoad.spec.tsx)
- [client/src/hooks/SSE/__tests__/useStepHandler.spec.ts](client/src/hooks/SSE/__tests__/useStepHandler.spec.ts)
- [client/src/hooks/SSE/index.ts](client/src/hooks/SSE/index.ts)
- [client/src/hooks/SSE/services.ts](client/src/hooks/SSE/services.ts)
- [client/src/hooks/__tests__/useNewConvo.spec.ts](client/src/hooks/__tests__/useNewConvo.spec.ts)
- [client/src/locales/en/translation.json](client/src/locales/en/translation.json)
- [client/src/routes/__tests__/ChatRoute.spec.tsx](client/src/routes/__tests__/ChatRoute.spec.tsx)
- [client/src/utils/convos.spec.ts](client/src/utils/convos.spec.ts)
- [client/src/utils/convos.ts](client/src/utils/convos.ts)
- [client/test/streamHost.tsx](client/test/streamHost.tsx)
- [client/test/turnServices.ts](client/test/turnServices.ts)
- [e2e/specs/mock/scenarios/chat-context.spec.ts](e2e/specs/mock/scenarios/chat-context.spec.ts)
- [e2e/specs/mock/scenarios/chat-package.spec.ts](e2e/specs/mock/scenarios/chat-package.spec.ts)
- [e2e/specs/mock/scenarios/messages-prefetch.spec.ts](e2e/specs/mock/scenarios/messages-prefetch.spec.ts)
- [e2e/specs/mock/thread-fold.spec.ts](e2e/specs/mock/thread-fold.spec.ts)
- [packages/chat/src/core/__tests__/chat.spec.ts](packages/chat/src/core/__tests__/chat.spec.ts)
- [packages/chat/src/core/__tests__/dispatch.spec.ts](packages/chat/src/core/__tests__/dispatch.spec.ts)
- [packages/chat/src/core/__tests__/executor.spec.ts](packages/chat/src/core/__tests__/executor.spec.ts)
- [packages/chat/src/core/__tests__/generations.spec.ts](packages/chat/src/core/__tests__/generations.spec.ts)
- [packages/chat/src/core/__tests__/lifecycle.spec.ts](packages/chat/src/core/__tests__/lifecycle.spec.ts)
- [packages/chat/src/core/__tests__/resume.spec.ts](packages/chat/src/core/__tests__/resume.spec.ts)
- [packages/chat/src/core/__tests__/turns.spec.ts](packages/chat/src/core/__tests__/turns.spec.ts)
- [packages/chat/src/core/__tests__/writes.spec.ts](packages/chat/src/core/__tests__/writes.spec.ts)
- [packages/chat/src/core/chat.ts](packages/chat/src/core/chat.ts)
- [packages/chat/src/core/executor.ts](packages/chat/src/core/executor.ts)
- [packages/chat/src/core/resumable/placement.ts](packages/chat/src/core/resumable/placement.ts)
- [packages/chat/src/core/resumable/resume.ts](packages/chat/src/core/resumable/resume.ts)
- [packages/chat/src/core/resumable/sync.ts](packages/chat/src/core/resumable/sync.ts)
- [packages/chat/src/core/turns/build.ts](packages/chat/src/core/turns/build.ts)
- [packages/chat/src/core/turns/index.ts](packages/chat/src/core/turns/index.ts)
- [packages/chat/src/core/turns/regenerate.ts](packages/chat/src/core/turns/regenerate.ts)
- [packages/chat/src/core/turns/types.ts](packages/chat/src/core/turns/types.ts)
- [packages/chat/src/core/types.ts](packages/chat/src/core/types.ts)
- [packages/chat/src/react/__tests__/core.spec.tsx](packages/chat/src/react/__tests__/core.spec.tsx)
- [packages/chat/src/react/__tests__/state.spec.ts](packages/chat/src/react/__tests__/state.spec.ts)
- [packages/chat/src/react/chat/__fixtures__/services.ts](packages/chat/src/react/chat/__fixtures__/services.ts)
- [packages/chat/src/react/chat/__tests__/stop.spec.tsx](packages/chat/src/react/chat/__tests__/stop.spec.tsx)
- [packages/chat/src/react/chat/__tests__/turns.spec.tsx](packages/chat/src/react/chat/__tests__/turns.spec.tsx)
- [packages/chat/src/react/chat/contract.ts](packages/chat/src/react/chat/contract.ts)
- [packages/chat/src/react/chat/helpers.ts](packages/chat/src/react/chat/helpers.ts)
- [packages/chat/src/react/chat/host.tsx](packages/chat/src/react/chat/host.tsx)
- [packages/chat/src/react/chat/index.ts](packages/chat/src/react/chat/index.ts)
- [packages/chat/src/react/chat/messages.ts](packages/chat/src/react/chat/messages.ts)
- [packages/chat/src/react/chat/turns.ts](packages/chat/src/react/chat/turns.ts)
- [packages/chat/src/react/core.ts](packages/chat/src/react/core.ts)
- [packages/chat/src/react/snapshot.ts](packages/chat/src/react/snapshot.ts)
- [packages/chat/src/react/state.ts](packages/chat/src/react/state.ts)
- [packages/chat/src/react/stream/__tests__/adaptive.spec.tsx](packages/chat/src/react/stream/__tests__/adaptive.spec.tsx)
- [packages/chat/src/react/stream/adaptive.ts](packages/chat/src/react/stream/adaptive.ts)
- [packages/chat/src/react/stream/host.tsx](packages/chat/src/react/stream/host.tsx)
- [packages/chat/src/react/stream/index.ts](packages/chat/src/react/stream/index.ts)
- [packages/chat/src/react/stream/services.ts](packages/chat/src/react/stream/services.ts)
- [packages/chat/src/react/subagents/__tests__/stream.spec.tsx](packages/chat/src/react/subagents/__tests__/stream.spec.tsx)
- [packages/data-provider/src/api-endpoints.ts](packages/data-provider/src/api-endpoints.ts)
- [packages/data-provider/src/data-service.ts](packages/data-provider/src/data-service.ts)
- [packages/data-provider/src/index.ts](packages/data-provider/src/index.ts)
- [packages/data-provider/src/keys.ts](packages/data-provider/src/keys.ts)
- [packages/data-provider/src/react-query/react-query-service.ts](packages/data-provider/src/react-query/react-query-service.ts)
- [packages/data-provider/src/schemas.ts](packages/data-provider/src/schemas.ts)
- [packages/data-provider/src/types.ts](packages/data-provider/src/types.ts)
- [packages/data-provider/src/types/mutations.ts](packages/data-provider/src/types/mutations.ts)
- [packages/data-provider/src/types/queries.ts](packages/data-provider/src/types/queries.ts)

</details>



## Purpose and Scope

The Client Data Layer and Server-Sent Events (SSE) hooks architecture handles communication between the React frontend (`client/`) and the backend API, state synchronization via TanStack React Query, real-time LLM token streaming via resumable SSE connections, and the chat package host contract (`packages/chat/src/react/chat/host.tsx`).

The core data contracts, API endpoint definitions, and React Query key structures reside in `packages/data-provider/`, providing a strict separation of concerns between raw HTTP requests, optimistic UI caching, and reactive hooks.

Sources: [packages/data-provider/src/types.ts:1-209](), [packages/chat/src/react/chat/host.tsx:1-100]()

---

## 1. Data Provider Core: Types, Endpoints & Query Keys

The data provider package defines schemas, payload models, and URL builders used across both frontend components and server integrations.

### Core Data Types and Payloads
- **`TPayload`**: Defines the object structure submitted during a chat generation request [packages/data-provider/src/types.ts:146-190](). It encapsulates conversation IDs, appended files, ephemeral agent flags, manual skills, timezone data, idempotency keys (`clientRequestId`), and expected predecessor timestamps.
- **`TEphemeralAgent`**: Specifies dynamic run-time capabilities like `web_search`, `file_search`, `execute_code`, `memory`, `ask_user_question`, and `run_in_background` [packages/data-provider/src/types.ts:122-144]().
- **`TEndpointOption`**: Extracts configurable parameters from `TConversation` (such as model options, temperature, max tokens, reasoning effort, and provider-specific fields) [packages/data-provider/src/types.ts:42-120]().

### API Endpoints and Query Keys
Endpoint paths are dynamically constructed via helper functions in `packages/data-provider/src/api-endpoints.ts` (e.g., `conversations()`, `messages()`, `codeEnvironments()`) [packages/data-provider/src/api-endpoints.ts:43-171]().

TanStack React Query keys are centralized in `packages/data-provider/src/keys.ts`. Key constants include conversation caches, message trees, and agent queued turns [packages/data-provider/src/keys.ts:1-126]().

### Architecture Mapping: Data Flow to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["UserActionMutation"] --> B["APIEndpointConstruction"]
        B --> C["TanStackReactQueryCacheUpdate"]
    end

    subgraph CodeEntitySpace
        D["TPayload"] --> E["apiEndpoints.conversations()"]
        E --> F["dataService"]
        F --> G["useUpdateConversationMutation"]
        G --> H["QueryKeys.conversation"]
    end

    A --> D
    B --> E
    C --> G
```
Sources: [packages/data-provider/src/types.ts:42-190](), [packages/data-provider/src/api-endpoints.ts:43-171](), [client/src/data-provider/mutations.ts:37-89]()

---

## 2. React Query Mutations & Queries

The client data layer wraps API calls in custom React Query hooks [client/src/data-provider/mutations.ts:37-173](). These hooks handle cache invalidation, optimistic updates, and multi-query synchronization.

### Conversation Mutations
- **`useUpdateConversationMutation`**: Updates conversation metadata (such as titles). It selectively patches the target query cache via `queryClient.setQueryData` and invalidates conversation lists [client/src/data-provider/mutations.ts:37-89]().
- **`useArchiveConvoMutation`**: Handles conversation archiving and restoration. It removes target conversations from active query caches and triggers background refetches [client/src/data-provider/mutations.ts:116-173]().
- **`useTagConversationMutation`**: Manages bookmark and filter tags, invalidating `QueryKeys.pinnedConversations` when tags modify filtered memberships [client/src/data-provider/mutations.ts:91-114]().

Sources: [client/src/data-provider/mutations.ts:37-173]()

---

## 3. Resumable SSE Hooks & Subscriptions

LibreChat implements a resilient SSE generation pipeline capable of recovering dropped connections, detecting stream interruptions, and reconciling client state. The core orchestration primitives reside in `packages/chat/src/core/resumable/` and `packages/chat/src/react/stream/host.tsx`.

### Core Resumable Modules
- **`start` & `resume`**: Handle initiating an agent run or re-attaching to an active stream session [packages/chat/src/core/resumable/start.ts:1-10](), [packages/chat/src/core/resumable/resume.ts:1-10]().
- **`sync` & `terminal`**: Manage SSE event listener subscriptions, message patches, error recovery, and terminal stream states [packages/chat/src/core/resumable/sync.ts:1-10]().
- **`reconcile` & `frames`**: Reconcile delta updates against local message caches and decode event frames.

Sources: [packages/chat/src/core/resumable/start.ts:1-10](), [packages/chat/src/core/resumable/resume.ts:1-10](), [packages/chat/src/core/resumable/sync.ts:1-10](), [packages/chat/src/react/stream/host.tsx:1-100]()

---

## 4. Queued Turns & Multi-Turn Stream Management

When agents execute long-running tasks or users submit consecutive prompts during an active generation run, LibreChat queues turns to preserve strict chronological ordering.

### Implementation Details
- **Idempotency and Fencing**: Submissions include `clientRequestId` and `expectedPredecessorCreatedAt` timestamps to prevent duplicate billable generations during network retries [packages/data-provider/src/types.ts:175-189]().
- **Queued Turns**: The client tracks queued items via specialized query keys and queue drain hooks, allowing seamless transition to the next turn once the active SSE stream terminates [packages/chat/src/core/turns/index.ts:1-9]().

Sources: [packages/data-provider/src/types.ts:175-189](), [packages/chat/src/core/turns/index.ts:1-9]()

---

## 5. Chat Package Host Contract

The chat package host contract defines the public TypeScript interface separating the shared chat engine from host UI implementations (`packages/chat/src/react/chat/host.tsx`) [packages/chat/src/react/chat/host.tsx:1-100]().

### Core Contract Contracts
- **`ChatConversationContract`**: Manages pane conversation identity, presets, option settings, and new conversation initializers.
- **`ChatMessagesContract`**: Handles message cache lookups (`getMessages`), list mutations (`setMessages`), active branch depth/tail tracking, and live attachment streams.
- **`ChatSubmissionContract`**: Wraps prompt submissions (`ask`), regenerations (`regenerate`), and submission status flags (`isSubmitting`).
- **`ChatAbortContract`**: Controls generation abort routines (`stopGenerating`) and scroll holds post-stop.
- **`ChatFilesContract` & `ChatViewContract`**: Track staged composer attachments (`ExtendedFile`) and view-scoped configuration flags like feedback availability.

### Architecture Mapping: Chat Contract to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["ChatPaneInitialization"] --> B["MessageTreeReadWrite"]
        B --> C["PromptSubmissionAbortControl"]
    end

    subgraph CodeEntitySpace
        D["ChatHostContext.ChatConversationContract"] --> E["ChatHostContext.ChatMessagesContract"]
        E --> F["ChatHostContext.ChatSubmissionContract"]
        F --> G["ChatHostContext.ChatAbortContract"]
        G --> H["ChatHostContext.ChatFilesContract"]
    end

    A --> D
    B --> E
    C --> F
    C --> G
```
Sources: [packages/chat/src/react/chat/host.tsx:1-100]()

---

# Page: Agent Builder, Artifacts & Marketplace UI

# Agent Builder, Artifacts & Marketplace UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/services/Agents/ownerContact.js](api/server/services/Agents/ownerContact.js)
- [client/src/Providers/AgentPanelContext.tsx](client/src/Providers/AgentPanelContext.tsx)
- [client/src/Providers/ArtifactsContext.tsx](client/src/Providers/ArtifactsContext.tsx)
- [client/src/common/agents-types.ts](client/src/common/agents-types.ts)
- [client/src/common/artifacts.ts](client/src/common/artifacts.ts)
- [client/src/common/types.ts](client/src/common/types.ts)
- [client/src/components/Agents/AgentCard.tsx](client/src/components/Agents/AgentCard.tsx)
- [client/src/components/Agents/AgentContact.tsx](client/src/components/Agents/AgentContact.tsx)
- [client/src/components/Agents/AgentDetailContent.tsx](client/src/components/Agents/AgentDetailContent.tsx)
- [client/src/components/Agents/AgentGrid.tsx](client/src/components/Agents/AgentGrid.tsx)
- [client/src/components/Agents/CategoryTabs.tsx](client/src/components/Agents/CategoryTabs.tsx)
- [client/src/components/Agents/Marketplace.tsx](client/src/components/Agents/Marketplace.tsx)
- [client/src/components/Agents/MarketplaceAdminSettings.tsx](client/src/components/Agents/MarketplaceAdminSettings.tsx)
- [client/src/components/Agents/SearchBar.tsx](client/src/components/Agents/SearchBar.tsx)
- [client/src/components/Agents/SmartLoader.tsx](client/src/components/Agents/SmartLoader.tsx)
- [client/src/components/Agents/VirtualizedAgentGrid.tsx](client/src/components/Agents/VirtualizedAgentGrid.tsx)
- [client/src/components/Agents/tests/Accessibility.spec.tsx](client/src/components/Agents/tests/Accessibility.spec.tsx)
- [client/src/components/Agents/tests/AgentCard.spec.tsx](client/src/components/Agents/tests/AgentCard.spec.tsx)
- [client/src/components/Agents/tests/AgentContact.spec.tsx](client/src/components/Agents/tests/AgentContact.spec.tsx)
- [client/src/components/Agents/tests/AgentDetailContent.spec.tsx](client/src/components/Agents/tests/AgentDetailContent.spec.tsx)
- [client/src/components/Agents/tests/AgentGrid.integration.spec.tsx](client/src/components/Agents/tests/AgentGrid.integration.spec.tsx)
- [client/src/components/Agents/tests/ErrorDisplay.spec.tsx](client/src/components/Agents/tests/ErrorDisplay.spec.tsx)
- [client/src/components/Agents/tests/SearchBar.spec.tsx](client/src/components/Agents/tests/SearchBar.spec.tsx)
- [client/src/components/Agents/tests/SmartLoader.spec.tsx](client/src/components/Agents/tests/SmartLoader.spec.tsx)
- [client/src/components/Agents/tests/VirtualizedAgentGrid.test.tsx](client/src/components/Agents/tests/VirtualizedAgentGrid.test.tsx)
- [client/src/components/Artifacts/Artifact.tsx](client/src/components/Artifacts/Artifact.tsx)
- [client/src/components/Artifacts/ArtifactButton.tsx](client/src/components/Artifacts/ArtifactButton.tsx)
- [client/src/components/Artifacts/ArtifactCodeEditor.test.tsx](client/src/components/Artifacts/ArtifactCodeEditor.test.tsx)
- [client/src/components/Artifacts/ArtifactCodeEditor.tsx](client/src/components/Artifacts/ArtifactCodeEditor.tsx)
- [client/src/components/Artifacts/ArtifactPreview.tsx](client/src/components/Artifacts/ArtifactPreview.tsx)
- [client/src/components/Artifacts/ArtifactTabs.test.tsx](client/src/components/Artifacts/ArtifactTabs.test.tsx)
- [client/src/components/Artifacts/ArtifactTabs.tsx](client/src/components/Artifacts/ArtifactTabs.tsx)
- [client/src/components/Artifacts/Artifacts.tsx](client/src/components/Artifacts/Artifacts.tsx)
- [client/src/components/Artifacts/DownloadArtifact.tsx](client/src/components/Artifacts/DownloadArtifact.tsx)
- [client/src/components/Artifacts/SandboxArtifactTabs.test.tsx](client/src/components/Artifacts/SandboxArtifactTabs.test.tsx)
- [client/src/components/Artifacts/SandboxArtifactTabs.tsx](client/src/components/Artifacts/SandboxArtifactTabs.tsx)
- [client/src/components/Artifacts/__tests__/DownloadArtifact.test.tsx](client/src/components/Artifacts/__tests__/DownloadArtifact.test.tsx)
- [client/src/components/Chat/Landing.tsx](client/src/components/Chat/Landing.tsx)
- [client/src/components/Chat/__tests__/Landing.agent-contact.spec.tsx](client/src/components/Chat/__tests__/Landing.agent-contact.spec.tsx)
- [client/src/components/Endpoints/Settings/Anthropic.tsx](client/src/components/Endpoints/Settings/Anthropic.tsx)
- [client/src/components/Endpoints/Settings/Google.tsx](client/src/components/Endpoints/Settings/Google.tsx)
- [client/src/components/Endpoints/Settings/OpenAI.tsx](client/src/components/Endpoints/Settings/OpenAI.tsx)
- [client/src/components/Share/ShareArtifacts.tsx](client/src/components/Share/ShareArtifacts.tsx)
- [client/src/components/Share/ShareView.tsx](client/src/components/Share/ShareView.tsx)
- [client/src/components/SidePanel/Agents/AgentConfig.tsx](client/src/components/SidePanel/Agents/AgentConfig.tsx)
- [client/src/components/SidePanel/Agents/AgentPanel.test.tsx](client/src/components/SidePanel/Agents/AgentPanel.test.tsx)
- [client/src/components/SidePanel/Agents/AgentPanel.tsx](client/src/components/SidePanel/Agents/AgentPanel.tsx)
- [client/src/components/SidePanel/Agents/AgentSelect.tsx](client/src/components/SidePanel/Agents/AgentSelect.tsx)
- [client/src/components/SidePanel/Agents/ModelPanel.test.tsx](client/src/components/SidePanel/Agents/ModelPanel.test.tsx)
- [client/src/components/SidePanel/Agents/ModelPanel.tsx](client/src/components/SidePanel/Agents/ModelPanel.tsx)
- [client/src/components/SidePanel/Agents/__tests__/AgentPanel.helpers.spec.ts](client/src/components/SidePanel/Agents/__tests__/AgentPanel.helpers.spec.ts)
- [client/src/components/SidePanel/Agents/parameters.ts](client/src/components/SidePanel/Agents/parameters.ts)
- [client/src/components/SidePanel/Parameters/DynamicCheckbox.tsx](client/src/components/SidePanel/Parameters/DynamicCheckbox.tsx)
- [client/src/components/SidePanel/Parameters/DynamicCombobox.tsx](client/src/components/SidePanel/Parameters/DynamicCombobox.tsx)
- [client/src/components/SidePanel/Parameters/DynamicInput.tsx](client/src/components/SidePanel/Parameters/DynamicInput.tsx)
- [client/src/components/SidePanel/Parameters/DynamicSlider.tsx](client/src/components/SidePanel/Parameters/DynamicSlider.tsx)
- [client/src/components/SidePanel/Parameters/DynamicSwitch.tsx](client/src/components/SidePanel/Parameters/DynamicSwitch.tsx)
- [client/src/components/SidePanel/Parameters/DynamicTags.tsx](client/src/components/SidePanel/Parameters/DynamicTags.tsx)
- [client/src/components/SidePanel/Parameters/DynamicTextarea.tsx](client/src/components/SidePanel/Parameters/DynamicTextarea.tsx)
- [client/src/components/SidePanel/Parameters/OptionHover.tsx](client/src/components/SidePanel/Parameters/OptionHover.tsx)
- [client/src/components/SidePanel/Parameters/Panel.tsx](client/src/components/SidePanel/Parameters/Panel.tsx)
- [client/src/components/SidePanel/Parameters/Sections.tsx](client/src/components/SidePanel/Parameters/Sections.tsx)
- [client/src/hooks/Artifacts/__tests__/useArtifactProps.test.ts](client/src/hooks/Artifacts/__tests__/useArtifactProps.test.ts)
- [client/src/hooks/Artifacts/__tests__/useArtifacts.test.ts](client/src/hooks/Artifacts/__tests__/useArtifacts.test.ts)
- [client/src/hooks/Artifacts/useArtifactDownload.ts](client/src/hooks/Artifacts/useArtifactDownload.ts)
- [client/src/hooks/Artifacts/useArtifactProps.ts](client/src/hooks/Artifacts/useArtifactProps.ts)
- [client/src/hooks/Artifacts/useArtifacts.ts](client/src/hooks/Artifacts/useArtifacts.ts)
- [client/src/hooks/Config/__tests__/useAppStartup.spec.tsx](client/src/hooks/Config/__tests__/useAppStartup.spec.tsx)
- [client/src/hooks/Config/useAppStartup.ts](client/src/hooks/Config/useAppStartup.ts)
- [client/src/hooks/Conversations/useDebouncedInput.ts](client/src/hooks/Conversations/useDebouncedInput.ts)
- [client/src/hooks/Conversations/useParameterEffects.ts](client/src/hooks/Conversations/useParameterEffects.ts)
- [client/src/hooks/Nav/__tests__/useRevealChat.spec.ts](client/src/hooks/Nav/__tests__/useRevealChat.spec.ts)
- [client/src/hooks/Nav/useRevealChat.ts](client/src/hooks/Nav/useRevealChat.ts)
- [client/src/utils/__tests__/artifacts.test.ts](client/src/utils/__tests__/artifacts.test.ts)
- [client/src/utils/__tests__/markdown.test.ts](client/src/utils/__tests__/markdown.test.ts)
- [client/src/utils/agentModelSelection.ts](client/src/utils/agentModelSelection.ts)
- [client/src/utils/artifacts.ts](client/src/utils/artifacts.ts)
- [client/src/utils/forms.tsx](client/src/utils/forms.tsx)
- [client/src/utils/markdown.ts](client/src/utils/markdown.ts)
- [e2e/specs/mock/scenarios/agent-detail-focus-handoff.spec.ts](e2e/specs/mock/scenarios/agent-detail-focus-handoff.spec.ts)
- [e2e/specs/mock/scenarios/sandpack-empty-bundler.spec.ts](e2e/specs/mock/scenarios/sandpack-empty-bundler.spec.ts)
- [e2e/specs/mock/scenarios/short-artifact-type.spec.ts](e2e/specs/mock/scenarios/short-artifact-type.spec.ts)
- [e2e/specs/mock/scenarios/theme-sweep-roles.spec.ts](e2e/specs/mock/scenarios/theme-sweep-roles.spec.ts)
- [packages/api/src/agents/contact.spec.ts](packages/api/src/agents/contact.spec.ts)
- [packages/api/src/agents/contact.ts](packages/api/src/agents/contact.ts)
- [packages/api/src/agents/validation.spec.ts](packages/api/src/agents/validation.spec.ts)
- [packages/api/src/agents/validation.ts](packages/api/src/agents/validation.ts)
- [packages/api/src/shared-links/config.test.ts](packages/api/src/shared-links/config.test.ts)
- [packages/api/src/shared-links/config.ts](packages/api/src/shared-links/config.ts)
- [packages/client/src/theme/allowlist.md](packages/client/src/theme/allowlist.md)
- [packages/data-provider/specs/config-schemas.spec.ts](packages/data-provider/specs/config-schemas.spec.ts)
- [packages/data-provider/specs/generate.spec.ts](packages/data-provider/specs/generate.spec.ts)
- [packages/data-provider/src/generate.ts](packages/data-provider/src/generate.ts)
- [packages/data-provider/src/types/agents.spec.ts](packages/data-provider/src/types/agents.spec.ts)
- [packages/data-provider/src/types/agents.ts](packages/data-provider/src/types/agents.ts)
- [packages/data-schemas/src/app/interface.spec.ts](packages/data-schemas/src/app/interface.spec.ts)
- [packages/data-schemas/src/app/interface.ts](packages/data-schemas/src/app/interface.ts)
- [packages/data-schemas/src/schema/agent.ts](packages/data-schemas/src/schema/agent.ts)
- [packages/data-schemas/src/types/agent.ts](packages/data-schemas/src/types/agent.ts)

</details>



## Purpose and Scope
This page documents the user interface and frontend architecture for LibreChat's **Agent Builder**, **Artifacts Editor & Preview Engine**, and the **Agent Marketplace / Landing Page**. It details how users configure custom agents inside the `SidePanel` (`AgentPanel.tsx`), manage tool selections and model parameters, preview and edit code/document artifacts via Sandpack and Monaco, and interact with community or system agent cards on the landing page and agent discovery directories.

---

## 1. Agent Builder & SidePanel Configuration

The Agent Builder is integrated directly into the application's collapsible sidebar via `AgentPanelProvider` [client/src/Providers/AgentPanelContext.tsx]() and rendered through `AgentPanel.tsx` [client/src/components/SidePanel/Agents/AgentPanel.tsx:1-175](). It provides form state management via `react-hook-form` to construct or update agents adhering to backend validation schemas [packages/api/src/agents/validation.ts]() (or related package validation schemas).

### Architecture & Component Tree

Title: Agent Builder Component Architecture and Data Flow
```mermaid
graph TD
    "AgentPanelProvider" --> "AgentPanel"
    "AgentPanel" --> "AgentSelect"
    "AgentPanel" --> "AgentConfig"
    "AgentPanel" --> "ModelPanel"
    "AgentPanel" --> "AdvancedPanel"
    "AgentPanel" --> "AgentFooter"
    "AgentConfig" --> "ToolsSection"
    "AgentConfig" --> "FileContext"
    "ModelPanel" --> "Sections"
    
    subgraph "Code Entity Space"
    AgentPanel[client/src/components/SidePanel/Agents/AgentPanel.tsx]
    composeAgentUpdatePayload[composeAgentUpdatePayload]
    pruneAgentModelParameters[pruneAgentModelParameters]
    end

    style AgentPanel fill:#ace
    style composeAgentUpdatePayload fill:#ace
    style pruneAgentModelParameters fill:#ace
```
Sources: [client/src/Providers/AgentPanelContext.tsx](), [client/src/components/SidePanel/Agents/AgentPanel.tsx:1-175](), [client/src/components/SidePanel/Agents/AgentConfig.tsx:1-176](), [client/src/components/SidePanel/Agents/ModelPanel.tsx:1-176]()

### Payload Normalization & Parameter Pruning
When saving an agent, `composeAgentUpdatePayload` sanitizes form values, ensures code-execution options are correctly bound, strips out role-gated model parameters using `pruneAgentModelParameters()`, and maps Git identity configuration [client/src/components/SidePanel/Agents/AgentPanel.tsx:73-185]().

```typescript
// Example normalization pattern inside composeAgentUpdatePayload
export function composeAgentUpdatePayload(
  data: AgentForm,
  agent_id: string | null | undefined,
  parameterConfig: AgentParameterConfig | undefined,
  flags: { instructionsPromptChanged: boolean },
) {
  const {
    name,
    model: _model,
    model_parameters: currentModelParameters,
    provider: _provider,
    // ... other properties
  } = data;
  
  const modelParameterSettings = parameterConfig
    ? resolveAgentParameterSettings({ ...parameterConfig, model, provider })
    : undefined;
    
  const model_parameters = modelParameterSettings
    ? pruneAgentModelParameters(currentModelParameters, modelParameterSettings)
    : currentModelParameters;

  return { payload: { name, model, provider, model_parameters, ... } };
}
```
Sources: [client/src/components/SidePanel/Agents/AgentPanel.tsx:73-185]()

---

## 2. Artifacts Editor & Preview Engine

LibreChat's artifacts system parses, previews, and edits code blocks, React apps, SVGs, Markdown files, Mermaid diagrams, and Office preview documents (`.docx`, `.xlsx`, `.pptx`) using Sandpack and Monaco [client/src/utils/artifacts.ts:1-177](), [client/src/components/Artifacts/Artifacts.tsx:1-173](), and [client/src/components/Artifacts/ArtifactCodeEditor.tsx]().

### Artifact Component Hierarchy

Title: Artifacts Execution and Editing Architecture
```mermaid
graph TD
    Artifacts[client/src/components/Artifacts/Artifacts.tsx] --> ArtifactTabs[client/src/components/Artifacts/ArtifactTabs.tsx]
    ArtifactTabs --> ArtifactPreview[client/src/components/Artifacts/ArtifactPreview.tsx]
    ArtifactTabs --> ArtifactCodeEditor[client/src/components/Artifacts/ArtifactCodeEditor.tsx]
    ArtifactPreview --> SandpackProvider["@codesandbox/sandpack-react::SandpackProvider"]
    ArtifactCodeEditor --> MonacoEditor["react-monaco-editor::MonacoEditor"]
    
    subgraph "Code Entity Space"
    Artifacts
    getArtifactFilename[client/src/utils/artifacts.ts::getArtifactFilename]
    ArtifactCodeEditor
    end

    style Artifacts fill:#ace
    style getArtifactFilename fill:#ace
    style ArtifactCodeEditor fill:#ace
```
Sources: [client/src/utils/artifacts.ts:22-84](), [client/src/components/Artifacts/Artifacts.tsx:45-105](), [client/src/components/Artifacts/ArtifactCodeEditor.tsx]()

### Sandpack & Template Mapping Matrix

The `artifactFilename` and `artifactTemplate` objects in `client/src/utils/artifacts.ts` define how different artifact types are mapped to filenames and Sandpack templates for rendering and editing.

| Artifact MIME / Type | Target Sandpack Template | Companion File / Shell |
| :--- | :--- | :--- |
| `text/html` | `static` | `index.html` |
| `application/vnd.react` | `react-ts` | `App.tsx` |
| `application/vnd.mermaid` | `react-ts` | `App.tsx` (for Mermaid rendering) |
| `application/vnd.code` | `static` | `index.html` (wrapped code block) |
| `text/markdown` | `static` | `index.html` (rendered markdown) |
| `text/plain` | `static` | `index.html` (plain text) |
| `application/vnd.librechat.docx-preview` | `static` | `index.html` (sanitized HTML payload) |
| `application/vnd.librechat.spreadsheet-preview` | `static` | `index.html` (sanitized HTML payload) |
| `application/vnd.librechat.presentation-preview` | `static` | `index.html` (sanitized HTML payload) |
| `image/svg+xml` | `static` | `index.svg` wrapped in `index.html` shell |
| `default` | `static` | `index.html` |

Sources: [client/src/utils/artifacts.ts:22-84]()

---

## 3. Agent Marketplace & Landing Page UI

The Landing Page (`Landing.tsx`) manages initialization greetings, endpoint icons, agent discovery mapping, and dynamic margin layout based on prompt line count and custom welcome banners [client/src/components/Chat/Landing.tsx:40-140](). The `Marketplace.tsx` component [client/src/components/Agents/Marketplace.tsx]() is responsible for displaying agent cards and facilitating agent discovery.

### Key Entity Resolution Flow

Title: Landing Page and Entity Resolution Pipeline
```mermaid
graph TD
    Landing[client/src/components/Chat/Landing.tsx] --> useChatContext["~/Providers::useChatContext"]
    Landing --> getEntity[client/src/utils::getEntity]
    Landing --> ConvoIcon[client/src/components/Endpoints/ConvoIcon.tsx]
    Landing --> SplitText["@librechat/client::SplitText"]
    getEntity --> agentsMap["~/Providers::useAgentsMapContext"]
    getEntity --> assistantMap["~/Providers::useAssistantsMapContext"]
    
    subgraph "Code Entity Space"
    Landing
    getEntity
    ConvoIcon
    end

    style Landing fill:#ace
    style getEntity fill:#ace
    style ConvoIcon fill:#ace
```
Sources: [client/src/components/Chat/Landing.tsx:40-141]()

1.  **Endpoint Evaluation**: Inspects `conversation.endpoint`, normalizing Azure OpenAI to standard OpenAI routing [client/src/components/Chat/Landing.tsx:55-65]().
2.  **Entity Lookup**: Queries `agentsMap` and `assistantMap` using `getEntity()` to retrieve custom metadata, display names, and SVG/image avatars [client/src/components/Chat/Landing.tsx:67-73]().
3.  **Spec Fallbacks**: Falls back to configured model specifications (`modelSpecs`) and global startup configurations (`startupConfig.interface.customWelcome`) if no agent is bound [client/src/components/Chat/Landing.tsx:75-95]().

Sources: [client/src/components/Chat/Landing.tsx:40-141]()

---

## 4. Summary of Key Data Entities & Functions

| Entity / Function Name | File Location | Role & Description |
| :--- | :--- | :--- |
| `composeAgentUpdatePayload` | `client/src/components/SidePanel/Agents/AgentPanel.tsx` | Sanitizes form inputs, resets avatars, and prunes model parameters before submission. |
| `AgentPanelProvider` | `client/src/Providers/AgentPanelContext.tsx` | Context provider managing active tool states, MCP servers map, and panel visibility. |
| `getArtifactFilename` | `client/src/utils/artifacts.ts` | Resolves target filenames (`App.tsx`, `index.svg`, `index.html`) per MIME type. |
| `ArtifactCodeEditor` | `client/src/components/Artifacts/ArtifactCodeEditor.tsx` | Monaco-based editor supporting custom contrast themes and syntax maps. |
| `Landing` | `client/src/components/Chat/Landing.tsx` | Root chat landing component handling animated greetings and agent branding. |
| `Panel` enum | `client/src/common/types.ts` | Defines the different panels within the Agent Builder UI: `advanced`, `builder`, `actions`, `model`, `version`. |
| `AgentPanelProps` type | `client/src/common/types.ts` | Defines the props for the `AgentPanel` component, including agent ID, active panel, MCP data, and mutation functions. |
| `AgentPanelContextType` type | `client/src/common/types.ts` | Defines the context provided by `AgentPanelProvider`, including agent/action data, MCP server info, and panel state. |
| `MCPServerInfo` interface | `client/src/common/types.ts` | Provides information about an MCP server, including its name, tools, and connection status. |
| `deriveSpecInterface` | `packages/data-schemas/src/app/interface.ts` | Determines which UI elements (`modelSelect`, `parameters`, `presets`) are enabled based on model specifications and explicit configuration. |
| `loadDefaultInterface` | `packages/data-schemas/src/app/interface.ts` | Loads the default interface configuration, applying overrides and deriving spec-related settings. |

Sources: [client/src/components/SidePanel/Agents/AgentPanel.tsx:73](), [client/src/Providers/AgentPanelContext.tsx](), [client/src/utils/artifacts.ts:90](), [client/src/components/Artifacts/ArtifactCodeEditor.tsx](), [client/src/components/Chat/Landing.tsx:40](), [client/src/common/types.ts:87-93](), [client/src/common/types.ts:134-149](), [client/src/common/types.ts:164-189](), [client/src/common/types.ts:151-162](), [packages/data-schemas/src/app/interface.ts:22-54](), [packages/data-schemas/src/app/interface.ts:63-132]()

---

# Page: Design System, Styling & i18n

# Design System, Styling & i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/components/Chat/Input/ConversationStarters.tsx](client/src/components/Chat/Input/ConversationStarters.tsx)
- [client/src/components/Chat/Input/TokenUsage/index.spec.tsx](client/src/components/Chat/Input/TokenUsage/index.spec.tsx)
- [client/src/components/Chat/Input/TokenUsage/index.tsx](client/src/components/Chat/Input/TokenUsage/index.tsx)
- [client/src/components/Chat/SubagentThreadLink.tsx](client/src/components/Chat/SubagentThreadLink.tsx)
- [client/src/components/Chat/__tests__/SubagentThreadLink.test.tsx](client/src/components/Chat/__tests__/SubagentThreadLink.test.tsx)
- [client/src/components/Nav/Settings/Dialog.tsx](client/src/components/Nav/Settings/Dialog.tsx)
- [client/src/components/SidePanel/Agents/Code/Settings.tsx](client/src/components/SidePanel/Agents/Code/Settings.tsx)
- [client/src/components/SidePanel/Agents/__tests__/CodeSettings.spec.tsx](client/src/components/SidePanel/Agents/__tests__/CodeSettings.spec.tsx)
- [client/src/locales/de/translation.json](client/src/locales/de/translation.json)
- [client/src/locales/es/translation.json](client/src/locales/es/translation.json)
- [client/src/locales/et/translation.json](client/src/locales/et/translation.json)
- [client/src/locales/fr/translation.json](client/src/locales/fr/translation.json)
- [client/src/locales/he/translation.json](client/src/locales/he/translation.json)
- [client/src/locales/it/translation.json](client/src/locales/it/translation.json)
- [client/src/locales/ja/translation.json](client/src/locales/ja/translation.json)
- [client/src/locales/ko/translation.json](client/src/locales/ko/translation.json)
- [client/src/locales/lv/translation.json](client/src/locales/lv/translation.json)
- [client/src/locales/nb/translation.json](client/src/locales/nb/translation.json)
- [client/src/locales/nl/translation.json](client/src/locales/nl/translation.json)
- [client/src/locales/pl/translation.json](client/src/locales/pl/translation.json)
- [client/src/locales/pt-BR/translation.json](client/src/locales/pt-BR/translation.json)
- [client/src/locales/pt-PT/translation.json](client/src/locales/pt-PT/translation.json)
- [client/src/locales/ru/translation.json](client/src/locales/ru/translation.json)
- [client/src/locales/sv/translation.json](client/src/locales/sv/translation.json)
- [client/src/locales/tr/translation.json](client/src/locales/tr/translation.json)
- [client/src/locales/uk/translation.json](client/src/locales/uk/translation.json)
- [client/src/locales/zh-Hans/translation.json](client/src/locales/zh-Hans/translation.json)
- [client/src/locales/zh-Hant/translation.json](client/src/locales/zh-Hant/translation.json)
- [client/src/style.css](client/src/style.css)
- [client/src/style.spec.ts](client/src/style.spec.ts)
- [client/tailwind.config.cjs](client/tailwind.config.cjs)
- [e2e/specs/mock/model-spec-starters.spec.ts](e2e/specs/mock/model-spec-starters.spec.ts)
- [e2e/specs/mock/scenarios/clickhouse-sidebar-boundaries.spec.ts](e2e/specs/mock/scenarios/clickhouse-sidebar-boundaries.spec.ts)
- [e2e/specs/mock/scenarios/clickhouse-theme-shape.spec.ts](e2e/specs/mock/scenarios/clickhouse-theme-shape.spec.ts)
- [e2e/specs/mock/scenarios/header-control-surface.spec.ts](e2e/specs/mock/scenarios/header-control-surface.spec.ts)
- [e2e/specs/mock/scenarios/nested-popovers.spec.ts](e2e/specs/mock/scenarios/nested-popovers.spec.ts)
- [e2e/specs/mock/scenarios/persisted-context-usage.spec.ts](e2e/specs/mock/scenarios/persisted-context-usage.spec.ts)
- [e2e/specs/mock/scenarios/select-arrow-theme.spec.ts](e2e/specs/mock/scenarios/select-arrow-theme.spec.ts)
- [e2e/specs/mock/scenarios/series-eight-theme.spec.ts](e2e/specs/mock/scenarios/series-eight-theme.spec.ts)
- [e2e/specs/mock/scenarios/settings-dropdown-escape.spec.ts](e2e/specs/mock/scenarios/settings-dropdown-escape.spec.ts)
- [e2e/specs/mock/scenarios/subagent-context-total.spec.ts](e2e/specs/mock/scenarios/subagent-context-total.spec.ts)
- [e2e/specs/mock/scenarios/theme-radius-font-scale.spec.ts](e2e/specs/mock/scenarios/theme-radius-font-scale.spec.ts)
- [e2e/specs/mock/scenarios/v4-rendering.spec.ts](e2e/specs/mock/scenarios/v4-rendering.spec.ts)
- [e2e/specs/mock/usage.spec.ts](e2e/specs/mock/usage.spec.ts)
- [packages/chat/src/components/pane/__tests__/starters.spec.tsx](packages/chat/src/components/pane/__tests__/starters.spec.tsx)
- [packages/chat/src/components/pane/starters.tsx](packages/chat/src/components/pane/starters.tsx)
- [packages/client/src/components/Button.spec.tsx](packages/client/src/components/Button.spec.tsx)
- [packages/client/src/components/Button.tsx](packages/client/src/components/Button.tsx)
- [packages/client/src/components/Dropdown.css](packages/client/src/components/Dropdown.css)
- [packages/client/src/components/Dropdown.tsx](packages/client/src/components/Dropdown.tsx)
- [packages/client/src/components/OriginalDialog.tsx](packages/client/src/components/OriginalDialog.tsx)
- [packages/client/src/components/SegmentedMeter.spec.tsx](packages/client/src/components/SegmentedMeter.spec.tsx)
- [packages/client/src/components/SegmentedMeter.tsx](packages/client/src/components/SegmentedMeter.tsx)
- [packages/client/src/components/Tooltip.css](packages/client/src/components/Tooltip.css)
- [packages/client/src/components/__tests__/dialogNames.spec.ts](packages/client/src/components/__tests__/dialogNames.spec.ts)
- [packages/client/src/components/__tests__/dialogPopoverFocus.spec.tsx](packages/client/src/components/__tests__/dialogPopoverFocus.spec.tsx)
- [packages/client/src/components/__tests__/dialogToastEscape.spec.tsx](packages/client/src/components/__tests__/dialogToastEscape.spec.tsx)
- [packages/client/src/components/__tests__/dropdownEscape.spec.tsx](packages/client/src/components/__tests__/dropdownEscape.spec.tsx)
- [packages/client/src/components/__tests__/popoverLayering.spec.tsx](packages/client/src/components/__tests__/popoverLayering.spec.tsx)
- [packages/client/src/components/__tests__/radixLayers.spec.ts](packages/client/src/components/__tests__/radixLayers.spec.ts)
- [packages/client/src/components/index.ts](packages/client/src/components/index.ts)
- [packages/client/src/theme/README.md](packages/client/src/theme/README.md)
- [packages/client/src/theme/defaults.css](packages/client/src/theme/defaults.css)
- [packages/client/src/theme/defaults.spec.ts](packages/client/src/theme/defaults.spec.ts)
- [packages/client/src/theme/primitives.spec.ts](packages/client/src/theme/primitives.spec.ts)
- [packages/client/src/theme/registry.spec.ts](packages/client/src/theme/registry.spec.ts)
- [packages/client/src/theme/semanticTokens.spec.ts](packages/client/src/theme/semanticTokens.spec.ts)
- [packages/client/src/theme/tailwind.spec.js](packages/client/src/theme/tailwind.spec.js)
- [packages/client/src/theme/themes/clickhouse.spec.tsx](packages/client/src/theme/themes/clickhouse.spec.tsx)
- [packages/client/src/theme/themes/clickhouse.ts](packages/client/src/theme/themes/clickhouse.ts)
- [packages/client/src/theme/themes/clickui.json](packages/client/src/theme/themes/clickui.json)
- [packages/client/src/theme/themes/clickui.spec.ts](packages/client/src/theme/themes/clickui.spec.ts)
- [packages/client/src/theme/tokens.css](packages/client/src/theme/tokens.css)
- [packages/client/tailwind.preset.cjs](packages/client/tailwind.preset.cjs)
- [packages/data-provider/src/theme.ts](packages/data-provider/src/theme.ts)
- [scripts/sort-imports.mts](scripts/sort-imports.mts)

</details>



This page covers the technical architecture of LibreChat's frontend design system, shared component libraries in `packages/client`, the dynamic theme registry and `applyTheme` utility, Tailwind styling layers (`style.css`), and the internationalization (i18n) translation workflow.

---

## 1. Shared Components & Design System (`packages/client`)

The `packages/client` workspace hosts core UI primitives used across LibreChat's features. These components combine headless libraries (such as Radix UI primitives and TanStack Table) with Tailwind CSS utility classes and semantic theme tokens [packages/client/src/theme/README.md:1-25]().

### Dialog Architecture and Nesting (`OriginalDialog.tsx`)

Modals and dialogs are implemented using Radix UI primitives wrapped inside `OriginalDialog.tsx`. To support nested dialogs, portaled popovers, and correct z-index layering without visual overlap issues, LibreChat implements a custom React context (`DialogDepthContext`) [packages/client/src/components/OriginalDialog.tsx:7-23]().

*   `DialogDepthContext`: Tracks the current nesting depth of modals [packages/client/src/components/OriginalDialog.tsx:7-10]().
*   `usePopoverZIndex()`: Computes dynamic z-indices for portaled popovers inside modals based on the current depth [packages/client/src/components/OriginalDialog.tsx:16-23]().
*   `useNestedPopoverStyle()`: Resolves pointer events and z-indices for popovers rendered inside dialog overlays [packages/client/src/components/OriginalDialog.tsx:41-45]().
*   `escapeBelongsToPopup()`: Checks whether an active sub-element (such as a dropdown menu, listbox, combobox, or tooltip) consumes the `Escape` key event before propagating it to close the parent dialog [packages/client/src/components/OriginalDialog.tsx:53-73]().

Title: Dialog Nesting and Z-Index Resolution
```mermaid
graph TD
  A["OGDialog"] --> B["DialogDepthContext"]
  B --> C["OGDialogContent"]
  C --> D["OGDialogOverlay"]
  C --> E["usePopoverZIndex"]
  E --> F["PortaledPopover"]
  
  subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F code;
```
Sources: [packages/client/src/components/OriginalDialog.tsx:1-113]()

### DropdownPopup & Button Primitives (`DropdownPopup.tsx`, `Button.tsx`)

The shared component library provides consistent interactive triggers and action elements:
*   `DropdownPopup`: Manages anchored floating menus, keyboard navigation, and click-outside dismissal [packages/client/src/components/DropdownPopup.tsx:1-50]().
*   `Button`: Uses `class-variance-authority` (`cva`) to support variant styles (primary, secondary, ghost, destructive, outline) and sizing scales tied to theme appearance variables [packages/client/src/components/Button.tsx:75-139]().

Title: Component Variant and Popup Architecture
```mermaid
graph TD
  subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  A["UserInteraction"] --> B["DropdownPopup.tsx"]
  A --> C["Button.tsx"]
  B --> D["RadixDropdownMenu"]
  C --> E["ThemeAppearanceTokens"]
  class A,B,C,D,E code;
```
Sources: [packages/client/src/components/DropdownPopup.tsx:1-50](), [packages/client/src/components/Button.tsx:1-139]()

### Data Tables (`DataTable.tsx`)

Tabular layouts within administrative panels and settings views utilize tabular components, built on top of underlying table primitives to support sorting, pagination, filtering, and row selections [packages/client/src/components/index.ts:26-78]().

Title: Data Table Component Architecture
```mermaid
graph TD
  A["DataTableProps"] --> B["useReactTable"]
  B --> C["HeaderGroups"]
  B --> D["RowModel"]
  C --> E["TableHeader"]
  D --> F["TableBody"]
  F --> G["PaginationControls"]
  
  subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F,G code;
```
Sources: [packages/client/src/components/index.ts:26-78]()

---

## 2. Dynamic Theme Registry, Tokens & Application

LibreChat features a dynamic theme system that allows runtime re-skinning and dark/light mode switching without rebuilding CSS assets [packages/client/src/theme/README.md:1-125]().

### Theme Definitions & Registry (`registry.ts`, `clickhouse.ts`)

Themes are defined using the versioned `ThemeDefinition` interface containing appearance metrics and mode-specific RGB color channels [packages/client/src/theme/README.md:5-24](). The canonical list of color tokens is verified via registry tests and theme definitions [packages/client/src/theme/registry.spec.ts:44-60]().

*   `resolveTheme()`: Combines partial theme definitions with LibreChat bundled defaults (such as `defaultTheme`, `darkTheme`, or reference themes like `clickHouseLightTheme`) [packages/client/src/theme/registry.spec.ts:50-60](), [packages/client/src/theme/themes/clickhouse.ts:26-110]().
*   Reference themes such as the bundled ClickHouse theme demonstrate comprehensive token re-mapping derived from Click UI variables [packages/client/src/theme/themes/clickhouse.ts:1-110]().

Title: Theme Resolution and Application Pipeline
```mermaid
graph TD
  subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  A["ThemeDefinition"] -->|resolveTheme| B["resolveTheme(theme, mode)"]
  B --> C["defaultTheme"]
  B --> D["darkTheme"]
  B --> E["clickHouseLightTheme"]
  C --> F["tokens.css"]
  D --> F
  E --> F
  class A,B,C,D,E,F code;
```
Sources: [packages/client/src/theme/registry.spec.ts:23-60](), [packages/client/src/theme/themes/clickhouse.ts:26-110]()

### Bridge: Theme Concept to Code Entity Mapping

The following diagram bridges natural language theme concepts to concrete code functions and definitions:

Title: Theme Concept to Code Entity Mapping
```mermaid
graph TD
  subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  subgraph "Natural Language Space"
    NL1["Theme Definition & Appearance"]
    NL2["Color Token Registry"]
    NL3["High Contrast Mode"]
  end
  subgraph "Code Entity Space"
    CE1["ThemeDefinition interface / packages/client/src/theme/README.md"]
    CE2["resolveTheme() / packages/client/src/theme/registry.spec.ts"]
    CE3["html.high-contrast rules / client/src/style.css"]
  end
  NL1 --> CE1
  NL2 --> CE2
  NL3 --> CE3
  class NL1,NL2,NL3,CE1,CE2,CE3 code;
```
Sources: [packages/client/src/theme/README.md:1-30](), [packages/client/src/theme/registry.spec.ts:23-60](), [client/src/style.css:124-189]()

---

## 3. Tailwind Architecture & Global Styling (`style.css`)

LibreChat uses Tailwind CSS as its primary utility framework, extended by custom design tokens, semantic variables, and targeted mobile overrides [client/src/style.css:1-6]().

### Global CSS Variables and Design Tokens (`style.css`)

The core styling entry point `client/src/style.css` imports Tailwind v4 and the shared package token sheet (`packages/client/src/theme/tokens.css`) [client/src/style.css:1-6]().

*   **Tailwind Layers & Base Overrides**: Restores specific v3 preflight defaults for input placeholders and border colors using compatibility scales [client/src/style.css:14-34]().
*   **Custom Variables**: Defines root variables for typography sizes, root scaling (`--ui-scale`), and transition durations [client/src/style.css:40-72]().
*   **Animation Utilities**: Implements custom cross-fading utilities (`.t-icon-swap`) and avatar hover lift animations (`.t-avatar`) [client/src/style.css:75-122]().
*   **High Contrast Modes**: Scopes rules under `html.high-contrast` to enforce strict WCAG contrast ratios, custom scrollbar styling, and explicit focus outlines [client/src/style.css:124-189]().

Title: Global Styling and CSS Architecture
```mermaid
graph TD
  subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  A["client/src/style.css"] --> B["tailwindcss v4"]
  A --> C["tokens.css"]
  A --> D["Base Preflight Overrides"]
  A --> E[".t-icon-swap Animation"]
  A --> F[".t-avatar Hover Lift"]
  A --> G["html.high-contrast Rules"]
  class A,B,C,D,E,F,G code;
```
Sources: [client/src/style.css:1-189]()

---

## 4. Internationalization (i18n) & Translation Workflow

LibreChat supports multi-language interfaces using structured JSON locale files located in `client/src/locales/` [client/src/locales/lv/translation.json:1-93](). 

### Translation File Structure

Each language directory (e.g., `lv` for Latvian, `de` for German, `zh-Hans` for Simplified Chinese, `he` for Hebrew) contains translation dictionaries (`translation.json`) mapping UI keys to localized strings [client/src/locales/lv/translation.json:1-93](), [client/src/locales/de/translation.json:1-90](), [client/src/locales/zh-Hans/translation.json:1-138](), [client/src/locales/he/translation.json:1-108]().

*   **Interpolation**: Strings use double curly braces for variable injection (e.g., `{{date}}`, `{{count}}`, `{{name}}`) [client/src/locales/lv/translation.json:5-12]().
*   **Accessibility Strings**: Dedicated namespaces (`com_a11y_*`) provide screen reader announcements for AI generation states [client/src/locales/lv/translation.json:4-11]().
*   **Feature Namespaces**: Granular prefixes categorize sections such as agents (`com_agents_*`), assistants (`com_assistants_*`), and general errors [client/src/locales/lv/translation.json:12-65]().

Title: Internationalization Locale Namespace Structure
```mermaid
graph TD
  subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  A["Locale JSON Files"] --> B["lv/translation.json"]
  A --> C["de/translation.json"]
  A --> D["zh-Hans/translation.json"]
  B --> E["Interpolation Keys {{variable}}"]
  B --> F["Accessibility Strings com_a11y_*"]
  B --> G["Feature Namespaces com_agents_*"]
  class A,B,C,D,E,F,G code;
```
Sources: [client/src/locales/lv/translation.json:1-93](), [client/src/locales/de/translation.json:1-90](), [client/src/locales/zh-Hans/translation.json:1-138]()

### Bridge: i18n Concept to Code Entity Mapping

The following diagram bridges internationalization concepts to code entities and hooks:

Title: i18n Concept to Code Entity Mapping
```mermaid
graph TD
  subclassDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  subgraph "Natural Language Space"
    NL1["Localized String Key"]
    NL2["Variable Interpolation"]
    NL3["Screen Reader Announcement"]
  end
  subgraph "Code Entity Space"
    CE1["useTranslation() hook / packages/client/src/theme/themes/clickui.spec.ts"]
    CE2["{{date}} / client/src/locales/lv/translation.json"]
    CE3["com_a11y_* namespaces / client/src/locales/lv/translation.json"]
  end
  NL1 --> CE1
  NL2 --> CE2
  NL3 --> CE3
  class NL1,NL2,NL3,CE1,CE2,CE3 code;
```
Sources: [packages/client/src/theme/themes/clickui.spec.ts:27-29](), [client/src/locales/lv/translation.json:1-15]()

---

# Page: Shared Packages & Data Layer

# Shared Packages & Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.multi](Dockerfile.multi)
- [api/package.json](api/package.json)
- [api/server/routes/admin/roles.js](api/server/routes/admin/roles.js)
- [bun.lock](bun.lock)
- [client/jest.config.cjs](client/jest.config.cjs)
- [client/package.json](client/package.json)
- [e2e/jestSetup.js](e2e/jestSetup.js)
- [e2e/specs/mock/scenarios/role-delete-identity.spec.ts](e2e/specs/mock/scenarios/role-delete-identity.spec.ts)
- [helm/librechat/Chart.yaml](helm/librechat/Chart.yaml)
- [librechat.example.yaml](librechat.example.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/admin/roles.spec.ts](packages/api/src/admin/roles.spec.ts)
- [packages/api/src/admin/roles.ts](packages/api/src/admin/roles.ts)
- [packages/client/package.json](packages/client/package.json)
- [packages/data-provider/package.json](packages/data-provider/package.json)
- [packages/data-provider/src/config.spec.ts](packages/data-provider/src/config.spec.ts)
- [packages/data-provider/src/config.ts](packages/data-provider/src/config.ts)
- [packages/data-schemas/package.json](packages/data-schemas/package.json)
- [packages/data-schemas/src/index.ts](packages/data-schemas/src/index.ts)
- [packages/data-schemas/src/methods/index.ts](packages/data-schemas/src/methods/index.ts)
- [packages/data-schemas/src/methods/role.methods.spec.ts](packages/data-schemas/src/methods/role.methods.spec.ts)
- [packages/data-schemas/src/methods/role.ts](packages/data-schemas/src/methods/role.ts)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of the shared packages and data layer in LibreChat. The monorepo organizes shared logic, type definitions, validation schemas, and database models into distinct packages under `packages/` [package.json:9-13](). 

The core boundaries separate client-side data orchestration and configuration (`librechat-data-provider`) from server-side persistence models and database schemas (`@librechat/data-schemas`) [packages/data-provider/package.json:1-20](). For comprehensive technical details on individual subsystems, refer to the child pages:
- [data-schemas: Mongoose Models & Methods](#8.1)
- [data-provider: Types, Config Schemas & API Client](#8.2)

Sources: [package.json:9-13](), [packages/data-provider/package.json:1-20](), [api/package.json:50-70]()

---

## Package Architecture & Boundaries

LibreChat enforces strict modular boundaries across its monorepo packages to ensure that frontend components, API clients, and backend services share consistent typings, validation rules, and persistence layers.

Title: "Package Dependencies & Data Flow"
```mermaid
graph TD
    UI["Frontend Client (@librechat/frontend)"] -->|Imports hooks & types| DP["Data Provider (librechat-data-provider)"]
    DP -->|HTTP / Axios requests| API["Backend Server (@librechat/backend)"]
    API -->|Validates & persists via| DS["Data Schemas (@librechat/data-schemas)"]
    DS -->|Mongoose ODM| DB["MongoDB Database"]
```

Sources: [package.json:9-13](), [packages/data-provider/package.json:1-20](), [api/package.json:50-70]()

Title: "Data Layer Entity to Code Mapping"
```mermaid
graph LR
    Models["Mongoose Models Factory"] -->|Defined in| CM["createModels() in packages/data-schemas/src/models/index.ts"]
    Schemas["Database Schemas"] -->|Exported via| SI["packages/data-schemas/src/schema/index.ts"]
    Methods["Business Methods Layer"] -->|Created via| MX["createMethods() in packages/data-schemas/src/methods/index.ts"]
    TenantMigrations["Tenant Index Migration"] -->|Executed via| TM["migrateTenantIndexes() in packages/data-schemas/src/migrations/tenantIndexes.ts"]
```

Sources: [packages/data-schemas/src/models/index.ts](), [packages/data-schemas/src/schema/index.ts](), [packages/data-schemas/src/migrations/tenantIndexes.ts]()

Title: "Data Provider Configuration & Client Mapping"
```mermaid
graph LR
    ConfigSchema["Zod Config Validation Schemas"] -->|Implemented in| CFG["config.ts in packages/data-provider/src/config.ts"]
    EndpointDefinitions["Model Endpoints"] -->|Typed via| SCH["schemas.ts in packages/data-provider/src/schemas.ts"]
    ReactQueryService["API Client & Hooks"] -->|Managed in| RQ["react-query-service.ts in packages/data-provider/src/react-query/"]
```

Sources: [packages/data-provider/src/config.ts:1-42](), [packages/data-provider/src/schemas.ts]()

---

## 8.1. data-schemas: Mongoose Models & Methods

The `@librechat/data-schemas` package handles database definition, Mongoose model creation via `createModels()`, schema methods, and search index synchronization [packages/data-schemas/package.json:1-30](). It defines the structural layout for core entities including users, conversations, messages, agents, roles, and shared links [packages/data-schemas/package.json:1-30]().

For detailed documentation on models, methods, plugins, and MeiliSearch index synchronization, see [data-schemas: Mongoose Models & Methods](#8.1).

Sources: [packages/data-schemas/package.json:1-30]()

---

## 8.2. data-provider: Types, Config Schemas & API Client

The `librechat-data-provider` package provides shared TypeScript interfaces, Zod configuration parsing schemas [packages/data-provider/src/config.ts:1-42](), endpoint definitions (`EModelEndpoint`), HTTP request interceptors, and the React Query service layer [packages/data-provider/package.json:1-20]().

For detailed documentation on Zod configuration schemas, endpoint mappings, request interceptors, and React Query hooks, see [data-provider: Types, Config Schemas & API Client](#8.2).

Sources: [packages/data-provider/src/config.ts:1-42](), [packages/data-provider/package.json:1-20]()

---

# Page: data-schemas: Mongoose Models & Methods

# data-schemas: Mongoose Models & Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/db/index.js](api/db/index.js)
- [api/db/index.spec.js](api/db/index.spec.js)
- [api/db/indexSync.js](api/db/indexSync.js)
- [api/db/indexSync.spec.js](api/db/indexSync.spec.js)
- [api/db/utils.js](api/db/utils.js)
- [api/db/utils.spec.js](api/db/utils.spec.js)
- [api/server/controllers/Balance.js](api/server/controllers/Balance.js)
- [api/server/controllers/Balance.spec.js](api/server/controllers/Balance.spec.js)
- [api/server/routes/admin/roles.js](api/server/routes/admin/roles.js)
- [api/server/services/Endpoints/agents/subagentThreadStore.js](api/server/services/Endpoints/agents/subagentThreadStore.js)
- [api/server/services/Endpoints/agents/subagentThreadStore.spec.js](api/server/services/Endpoints/agents/subagentThreadStore.spec.js)
- [client/src/utils/__tests__/balance.spec.ts](client/src/utils/__tests__/balance.spec.ts)
- [client/src/utils/balance.ts](client/src/utils/balance.ts)
- [config/reset-meili-sync.js](config/reset-meili-sync.js)
- [e2e/specs/mock/scenarios/role-delete-identity.spec.ts](e2e/specs/mock/scenarios/role-delete-identity.spec.ts)
- [packages/api/src/admin/roles.spec.ts](packages/api/src/admin/roles.spec.ts)
- [packages/api/src/admin/roles.ts](packages/api/src/admin/roles.ts)
- [packages/api/src/agents/guard.spec.ts](packages/api/src/agents/guard.spec.ts)
- [packages/api/src/agents/guard.ts](packages/api/src/agents/guard.ts)
- [packages/api/src/agents/initialize.files.spec.ts](packages/api/src/agents/initialize.files.spec.ts)
- [packages/api/src/agents/subagentTaskRouting.ts](packages/api/src/agents/subagentTaskRouting.ts)
- [packages/api/src/agents/subagentThreads.spec.ts](packages/api/src/agents/subagentThreads.spec.ts)
- [packages/api/src/agents/subagentThreads.ts](packages/api/src/agents/subagentThreads.ts)
- [packages/api/src/agents/view.spec.ts](packages/api/src/agents/view.spec.ts)
- [packages/api/src/agents/view.ts](packages/api/src/agents/view.ts)
- [packages/api/src/middleware/balance.spec.ts](packages/api/src/middleware/balance.spec.ts)
- [packages/api/src/middleware/balance.ts](packages/api/src/middleware/balance.ts)
- [packages/api/src/middleware/checkBalance.spec.ts](packages/api/src/middleware/checkBalance.spec.ts)
- [packages/api/src/middleware/checkBalance.ts](packages/api/src/middleware/checkBalance.ts)
- [packages/api/src/types/balance.ts](packages/api/src/types/balance.ts)
- [packages/data-provider/src/balance.ts](packages/data-provider/src/balance.ts)
- [packages/data-provider/src/types/subagents.ts](packages/data-provider/src/types/subagents.ts)
- [packages/data-schemas/src/index.ts](packages/data-schemas/src/index.ts)
- [packages/data-schemas/src/methods/index.ts](packages/data-schemas/src/methods/index.ts)
- [packages/data-schemas/src/methods/message.spec.ts](packages/data-schemas/src/methods/message.spec.ts)
- [packages/data-schemas/src/methods/message.ts](packages/data-schemas/src/methods/message.ts)
- [packages/data-schemas/src/methods/role.methods.spec.ts](packages/data-schemas/src/methods/role.methods.spec.ts)
- [packages/data-schemas/src/methods/role.ts](packages/data-schemas/src/methods/role.ts)
- [packages/data-schemas/src/methods/transaction.spec.ts](packages/data-schemas/src/methods/transaction.spec.ts)
- [packages/data-schemas/src/methods/transaction.ts](packages/data-schemas/src/methods/transaction.ts)
- [packages/data-schemas/src/methods/user.methods.spec.ts](packages/data-schemas/src/methods/user.methods.spec.ts)
- [packages/data-schemas/src/methods/user.ts](packages/data-schemas/src/methods/user.ts)
- [packages/data-schemas/src/models/plugins/mongoMeili.findOneAndUpdate.spec.ts](packages/data-schemas/src/models/plugins/mongoMeili.findOneAndUpdate.spec.ts)
- [packages/data-schemas/src/models/plugins/mongoMeili.spec.ts](packages/data-schemas/src/models/plugins/mongoMeili.spec.ts)
- [packages/data-schemas/src/models/plugins/mongoMeili.ts](packages/data-schemas/src/models/plugins/mongoMeili.ts)
- [packages/data-schemas/src/schema/balance.ts](packages/data-schemas/src/schema/balance.ts)
- [packages/data-schemas/src/schema/message.ts](packages/data-schemas/src/schema/message.ts)
- [packages/data-schemas/src/schema/user.ts](packages/data-schemas/src/schema/user.ts)
- [packages/data-schemas/src/types/balance.ts](packages/data-schemas/src/types/balance.ts)
- [packages/data-schemas/src/types/message.ts](packages/data-schemas/src/types/message.ts)
- [packages/data-schemas/src/types/user.ts](packages/data-schemas/src/types/user.ts)

</details>



## Purpose & Scope

The `packages/data-schemas` package acts as the authoritative persistence and domain methods layer for LibreChat. It defines MongoDB Mongoose schemas, domain models, model creation factories, atomic helper methods, retention filters, tenant isolation structures, and the `mongoMeili` synchronization plugin. It bridges raw MongoDB collections with high-level application services by providing modularized method factories (`createMessageMethods`, `createConversationMethods`, `grantPermission`, etc.) and asynchronous indexing pipelines.

Sources:
- [packages/data-schemas/src/methods/index.ts:1-190]()
- [packages/data-schemas/src/models/plugins/mongoMeili.ts:164-187]()

---

## 1. Core Mongoose Models & Schemas

LibreChat structures its persistence layer using Mongoose schemas instantiated via factory functions to allow runtime configuration and multi-tenant context injection. 

Key model domains include:
- **User & Session**: Managed via `createUserMethods`, `createSessionMethods`, and Mongoose schema definitions supporting authentication states, tokens, and 2FA [packages/data-schemas/src/methods/index.ts:41-43](). The `User` schema includes fields for `personalization` such as `statefulCodeEnvironment` [packages/data-schemas/src/schema/user.ts:150-151]().
- **Conversations & Messages**: Defined with temporal retention filters, temporary chat expiration (`expiredAt`), and subagent execution states in `packages/data-schemas/src/schema/convo.ts` and `packages/data-schemas/src/schema/message.ts` [packages/data-schemas/src/schema/message.ts:7-244](). The `Message` schema also includes fields for `subagentContent`, `subagentTranscript`, `subagentActivityProjection`, `subagentTriggerProjection`, and `subagentTask` to manage subagent interactions and state [packages/data-schemas/src/schema/message.ts:155-244]().
- **Agents & Roles**: Structured around access control lists (`aclEntry`), system grants, roles, and skill catalogs [packages/data-schemas/src/methods/index.ts:69-82](). The `Role` schema defines permissions and is used by `createRoleMethods` for role management [packages/data-schemas/src/methods/role.ts:87-124]().
- **Shared Links**: Handled via `createShareMethods` for public conversation sharing [packages/data-schemas/src/methods/index.ts:91]().

Sources:
- [packages/data-schemas/src/methods/index.ts:30-94]()
- [packages/data-schemas/src/schema/message.ts:1-244]()
- [packages/data-schemas/src/schema/user.ts:150-151]()
- [packages/data-schemas/src/methods/role.ts:87-124]()

---

## 2. Methods Layer Architecture

Rather than attaching instance methods directly to Mongoose models in a monolithic fashion, LibreChat uses a functional composition pattern (`createMethods`, `createMessageMethods`, `createConversationMethods`) where database models and context dependencies are injected.

```mermaid
graph TD
    UserMessageSubmission["UserMessageSubmission"] --> APIControllerOrRoute["APIControllerOrRoute"]
    APIControllerOrRoute --> createMessageMethods["createMessageMethods()"]
    createMessageMethods --> saveMessage["saveMessage()"]
    saveMessage --> MessageModel_findOneAndUpdate["MessageModel.findOneAndUpdate()"]
    saveMessage --> tenantSafeBulkWrite["tenantSafeBulkWrite()"]

    style UserMessageSubmission fill:#fff,stroke:#333,stroke-width:2px
    style APIControllerOrRoute fill:#fff,stroke:#333,stroke-width:2px
    style createMessageMethods fill:#fff,stroke:#333,stroke-width:2px
    style saveMessage fill:#fff,stroke:#333,stroke-width:2px
    style MessageModel_findOneAndUpdate fill:#fff,stroke:#333,stroke-width:2px
    style tenantSafeBulkWrite fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram 1: Natural Language Space to Code Entity Space for Message Methods*

The `createMessageMethods` factory function [packages/data-schemas/src/methods/message.ts:86]() provides a suite of operations for managing messages, including `saveMessage`, `getMessages`, `updateMessage`, `deleteMessages`, and specialized functions for subagent task management like `claimSubagentTaskResult` and `recordSubagentTaskControlReceipt` [packages/data-schemas/src/methods/message.ts:86-101](). These methods often utilize `tenantSafeBulkWrite` for multi-tenant operations [packages/data-schemas/src/methods/message.ts:17]().

Similarly, `createUserMethods` [packages/data-schemas/src/methods/user.ts:51]() provides functions for user management, such as `findUser`, `createUser`, `updateUser`, and `searchUsers` [packages/data-schemas/src/methods/user.ts:55-171](). It also includes methods for handling two-factor authentication and user deletion fences [packages/data-schemas/src/methods/user.ts:85-183]().

Sources:
- [packages/data-schemas/src/methods/index.ts:100-114]()
- [packages/data-schemas/src/methods/message.ts:1-20]()
- [packages/data-schemas/src/methods/message.ts:86-101]()
- [packages/data-schemas/src/methods/message.ts:17]()
- [packages/data-schemas/src/methods/user.ts:51]()
- [packages/data-schemas/src/methods/user.ts:55-171]()
- [packages/data-schemas/src/methods/user.ts:85-183]()

---

## 3. MeiliSearch Plugin & Index Synchronization

The `mongoMeili` plugin (`packages/data-schemas/src/models/plugins/mongoMeili.ts`) hooks into Mongoose lifecycle events (`post('save')`, `post('updateOne')`, `post('deleteOne')`) to asynchronously push updates to MeiliSearch.

```mermaid
graph TD
    DocumentSaveOrUpdate["DocumentSaveOrUpdate"] --> MongooseLifecycleHook["MongooseLifecycleHook"]
    MongooseLifecycleHook --> mongoMeiliTs["mongoMeili.ts"]
    mongoMeiliTs --> retryDetachedMeiliWrite["retryDetachedMeiliWrite()"]
    retryDetachedMeiliWrite --> MeiliSearch_index_addDocuments["MeiliSearch.index.addDocuments()"]
    indexSyncJs["indexSync.js"] --> ensureFilterableAttributes["ensureFilterableAttributes()"]
    indexSyncJs --> deleteDocumentsWithoutUserField["deleteDocumentsWithoutUserField()"]

    style DocumentSaveOrUpdate fill:#fff,stroke:#333,stroke-width:2px
    style MongooseLifecycleHook fill:#fff,stroke:#333,stroke-width:2px
    style mongoMeiliTs fill:#fff,stroke:#333,stroke-width:2px
    style retryDetachedMeiliWrite fill:#fff,stroke:#333,stroke-width:2px
    style MeiliSearch_index_addDocuments fill:#fff,stroke:#333,stroke-width:2px
    style indexSyncJs fill:#fff,stroke:#333,stroke-width:2px
    style ensureFilterableAttributes fill:#fff,stroke:#333,stroke-width:2px
    style deleteDocumentsWithoutUserField fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram 2: Natural Language Space to Code Entity Space for Search Indexing*

### Key Functions & Behaviors

- **`mongoMeili` Plugin (`packages/data-schemas/src/models/plugins/mongoMeili.ts:18-87`)**: Intercepts queries and document saves to queue search indexing with exponential backoff via `retryDetachedMeiliWrite` [packages/data-schemas/src/models/plugins/mongoMeili.ts:132](). It also handles exclusion of documents from the index based on paths like `excludeFromIndexPath` [packages/data-schemas/src/models/plugins/mongoMeili.ts:35](). The plugin defines `MEILI_INDEX_SCHEMA_VERSION` to track schema changes for indexing [packages/data-schemas/src/models/plugins/mongoMeili.ts:121]().
- **Index Synchronization (`api/db/indexSync.js:18-82`)**: The `MeiliSearchClient` [api/db/indexSync.js:18-32]() validates connectivity, ensures required filterable attributes (like `user`) are present, and sweeps orphaned documents that lack ownership metadata using `deleteDocumentsWithoutUserField` [api/db/indexSync.js:41-82]() and `ensureFilterableAttributes` [api/db/indexSync.js:89-185]().
- **Retention Filters (`packages/data-schemas/src/models/plugins/mongoMeili.ts:164-187`)**: Automatically omits temporary or expired chat sessions from being synced to search indexes using `buildRetentionVisibilityFilter` and `legacyPermanentExpirationFilter` [packages/data-schemas/src/models/plugins/mongoMeili.ts:15]().

Sources:
- [packages/data-schemas/src/models/plugins/mongoMeili.ts:18-187]()
- [api/db/indexSync.js:18-82]()
- [packages/data-schemas/src/models/plugins/mongoMeili.ts:132]()
- [packages/data-schemas/src/models/plugins/mongoMeili.ts:35]()
- [packages/data-schemas/src/models/plugins/mongoMeili.ts:121]()
- [api/db/indexSync.js:18-32]()
- [api/db/indexSync.js:41-82]()
- [api/db/indexSync.js:89-185]()
- [packages/data-schemas/src/models/plugins/mongoMeili.ts:15]()

---

## 4. Tenant Migrations & Index Maintenance

Tenant-isolated environments and schema evolutions require explicit migration routines to manage collection indexes without downtime.

- **Index Migrations (`packages/data-schemas/src/migrations/tenantIndexes.ts:1-60`)**: Functions like `migrateTenantIndexes` and `dropSupersededTenantIndexes` inspect existing collection index definitions, ensuring multi-tenant tenancy fields (`tenantId`) and composite unique constraints match current requirements. These migrations are crucial for maintaining data integrity and performance across different tenants.
- **Operational CLI Scripts (`config/reset-meili-sync.js:1-21`)**: Standalone administration scripts invoke model migration functions across multi-tenant deployments. For example, `reset-meili-sync.js` can be used to reset MeiliSearch synchronization flags on documents [config/reset-meili-sync.js:1-21]().

Sources:
- `packages/data-schemas/src/migrations/tenantIndexes.ts:1-60`
- [config/reset-meili-sync.js:1-21]()

---

# Page: data-provider: Types, Config Schemas & API Client

# data-provider: Types, Config Schemas & API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/middleware/buildEndpointOption.js](api/server/middleware/buildEndpointOption.js)
- [api/server/middleware/buildEndpointOption.spec.js](api/server/middleware/buildEndpointOption.spec.js)
- [api/server/middleware/specs.spec.js](api/server/middleware/specs.spec.js)
- [api/server/services/Endpoints/agents/addedConvo.js](api/server/services/Endpoints/agents/addedConvo.js)
- [api/server/services/Endpoints/agents/addedConvo.spec.js](api/server/services/Endpoints/agents/addedConvo.spec.js)
- [client/src/data-provider/mutations.ts](client/src/data-provider/mutations.ts)
- [client/src/data-provider/queries.ts](client/src/data-provider/queries.ts)
- [client/src/hooks/AuthContext.tsx](client/src/hooks/AuthContext.tsx)
- [client/src/hooks/__tests__/AuthContext.spec.tsx](client/src/hooks/__tests__/AuthContext.spec.tsx)
- [client/src/locales/en/translation.json](client/src/locales/en/translation.json)
- [client/src/routes/Layouts/Startup.tsx](client/src/routes/Layouts/Startup.tsx)
- [client/src/routes/__tests__/StartupLayout.spec.tsx](client/src/routes/__tests__/StartupLayout.spec.tsx)
- [client/src/routes/__tests__/useAuthRedirect.spec.tsx](client/src/routes/__tests__/useAuthRedirect.spec.tsx)
- [client/src/routes/useAuthRedirect.ts](client/src/routes/useAuthRedirect.ts)
- [client/src/utils/__tests__/applyModelSpecEphemeralAgent.test.ts](client/src/utils/__tests__/applyModelSpecEphemeralAgent.test.ts)
- [client/src/utils/__tests__/redirect.test.ts](client/src/utils/__tests__/redirect.test.ts)
- [client/src/utils/convos.spec.ts](client/src/utils/convos.spec.ts)
- [client/src/utils/convos.ts](client/src/utils/convos.ts)
- [client/src/utils/redirect.ts](client/src/utils/redirect.ts)
- [e2e/specs/mock/auth.spec.ts](e2e/specs/mock/auth.spec.ts)
- [packages/api/src/agents/__tests__/load.spec.ts](packages/api/src/agents/__tests__/load.spec.ts)
- [packages/api/src/agents/added.ts](packages/api/src/agents/added.ts)
- [packages/api/src/agents/discovery.spec.ts](packages/api/src/agents/discovery.spec.ts)
- [packages/api/src/agents/discovery.ts](packages/api/src/agents/discovery.ts)
- [packages/api/src/agents/load.ts](packages/api/src/agents/load.ts)
- [packages/api/src/modelSpecs/continuation.spec.ts](packages/api/src/modelSpecs/continuation.spec.ts)
- [packages/api/src/modelSpecs/continuation.ts](packages/api/src/modelSpecs/continuation.ts)
- [packages/api/src/modelSpecs/index.ts](packages/api/src/modelSpecs/index.ts)
- [packages/api/src/modelSpecs/modelSpecs.test.ts](packages/api/src/modelSpecs/modelSpecs.test.ts)
- [packages/data-provider/specs/api-endpoints.spec.ts](packages/data-provider/specs/api-endpoints.spec.ts)
- [packages/data-provider/specs/parsers.spec.ts](packages/data-provider/specs/parsers.spec.ts)
- [packages/data-provider/specs/request-interceptor-subdir.spec.ts](packages/data-provider/specs/request-interceptor-subdir.spec.ts)
- [packages/data-provider/specs/request-interceptor.spec.ts](packages/data-provider/specs/request-interceptor.spec.ts)
- [packages/data-provider/src/api-endpoints.ts](packages/data-provider/src/api-endpoints.ts)
- [packages/data-provider/src/data-service.ts](packages/data-provider/src/data-service.ts)
- [packages/data-provider/src/index.ts](packages/data-provider/src/index.ts)
- [packages/data-provider/src/keys.ts](packages/data-provider/src/keys.ts)
- [packages/data-provider/src/models.ts](packages/data-provider/src/models.ts)
- [packages/data-provider/src/parsers.ts](packages/data-provider/src/parsers.ts)
- [packages/data-provider/src/react-query/react-query-service.ts](packages/data-provider/src/react-query/react-query-service.ts)
- [packages/data-provider/src/request.spec.ts](packages/data-provider/src/request.spec.ts)
- [packages/data-provider/src/request.ts](packages/data-provider/src/request.ts)
- [packages/data-provider/src/schemas.ts](packages/data-provider/src/schemas.ts)
- [packages/data-provider/src/types.ts](packages/data-provider/src/types.ts)
- [packages/data-provider/src/types/mutations.ts](packages/data-provider/src/types/mutations.ts)
- [packages/data-provider/src/types/queries.ts](packages/data-provider/src/types/queries.ts)

</details>



## Purpose and Scope
The `packages/data-provider` package serves as the core shared data layer between LibreChat's frontend (`client/`) and backend (`api/`). It provides standard TypeScript type definitions, runtime Zod configuration and validation schemas, centralized API route builders, an Axios-based request client with interceptors, and data service functions that power React Query hooks [packages/data-provider/package.json:1-76]().

---

## 1. Endpoint and Provider Taxonomy

LibreChat normalizes LLM interactions using strict enumeration mappings defined in `packages/data-provider/src/schemas.ts`. These taxonomies distinguish between native built-in UI endpoints (`EModelEndpoint`) and underlying API provider adapters (`Providers`).

### Diagram: Endpoint Taxonomy Mapping
```mermaid
graph TD
  nlp["Natural Language Space"] -->|"UI Endpoint Selection"| E1["EModelEndpoint"]
  nlp -->|"Provider Adapter Mapping"| E2["Providers"]

  subgraph CodeEntitySpace["Code Entity Space (packages/data-provider/src/schemas.ts)"]
    E1 -->|"azureOpenAI, openAI, google, anthropic, agents, custom, bedrock"| S1["paramEndpoints / isOpenAILikeProvider"]
    E2 -->|"OPENAI, ANTHROPIC, VERTEXAI, MISTRAL, etc."| S2["cacheSubsetProviders / documentSupportedProviders"]
  end
```
Sources: `packages/data-provider/src/schemas.ts:28-155`

### Key Enums and Helpers
* **`EModelEndpoint`**: Defines frontend-supported integration channels such as `EModelEndpoint.openAI`, `EModelEndpoint.anthropic`, `EModelEndpoint.agents`, and `EModelEndpoint.custom` [packages/data-provider/src/schemas.ts:28-38]().
* **`Providers`**: Mirrors underlying `@librechat/agents` provider identifiers like `Providers.OPENAI`, `Providers.VERTEXAI`, and `Providers.MISTRAL` [packages/data-provider/src/schemas.ts:41-54]().
* **Capability Sets**: Functions like `isOpenAILikeProvider()`, `cacheSubsetProviders`, and `isDocumentSupportedProvider()` determine feature availability (e.g., native PDF ingestion or cache token inclusion) per provider [packages/data-provider/src/schemas.ts:88-125]().

Sources: `packages/data-provider/src/schemas.ts:20-155`

---

## 2. Zod Configuration & Validation Schemas

Configuration schemas enforce structural validity for global system setups (`librechat.yaml`), agent parameters, and runtime subagent execution constraints.

### Diagram: Configuration Validation Pipeline
```mermaid
graph TD
  nlp["Natural Language Space"] -->|"Admin Config Setup"| YAML["librechat.yaml"]

  subgraph CodeEntitySpace ["Code Entity Space (packages/data-provider/src/config.ts)"]
    YAML -->|"Parse Payload"| CS["configSchema"]
    CS -->|"Validate Subsystems"| AES["agentsEndpointSchema"]
    AES -->|"Enforce Timeouts & Quotas"| RT["Runtime Options"]
  end
```
Sources: `packages/data-provider/src/config.ts:1-75`, `packages/data-provider/src/models.ts:1-50`

### Schema Enforcement
* **`configSchema` & Subsystems**: Validates global configuration options including endpoints, model specs, and file limits [packages/data-provider/src/schemas.ts:1-50]().
* **Timeouts & Limits**: Enforces bounds on response body timeouts and configuration properties, rejecting malformed or out-of-bounds payloads [packages/data-provider/src/config.ts:1-120]().

Sources: `packages/data-provider/src/config.ts:1-120`, `packages/data-provider/src/schemas.ts:1-209`

---

## 3. API Client & Request Interceptors

The HTTP layer is built around a configured Axios instance in `packages/data-provider/src/request.ts`, paired with deterministic route generators in `packages/data-provider/src/api-endpoints.ts`.

### Diagram: API Route Resolution & Dispatch
```mermaid
graph TD
  nlp["Natural Language Space"] -->|"API Route Request"| CB["apiBaseUrl()"]

  subgraph CodeEntitySpace ["Code Entity Space (packages/data-provider/src/api-endpoints.ts)"]
    CB -->|"Base URL Prefix"| RQ["request.ts (Axios Client)"]
    EP["api-endpoints.ts (e.g., conversationsRoot)"] -->|"Endpoint URL"| RQ
    RQ -->|"Interceptors & Headers"| EX["Express Backend API Server"]
  end
```
Sources: `packages/data-provider/src/api-endpoints.ts:1-50`, `packages/data-provider/src/request.ts:11-70`

### Route Builders & Query Serialization
* **`apiBaseUrl()`**: Resolves the root API prefix dynamically using document `<base>` elements in browser contexts or defaults to root [packages/data-provider/src/api-endpoints.ts:1-30]().
* **`buildQuery()`**: Serializes query parameters, omitting null or undefined fields and handling array expansions safely [packages/data-provider/src/api-endpoints.ts:25-50]().
* **Conversation & Message Endpoints**: Functions like `conversations()`, `messages()`, and `subagentThread()` construct pathing for deep traversal and multi-turn subagent operations [packages/data-provider/src/api-endpoints.ts:50-171]().

Sources: `packages/data-provider/src/api-endpoints.ts:1-171`, `packages/data-provider/src/request.ts:1-196`

---

## 4. React Query Service & Data Layer

`packages/data-provider/src/data-service.ts` exports raw request wrapper functions consumed by TanStack React Query hooks in both `client/` and shared packages. Query keys are centrally defined in `packages/data-provider/src/keys.ts`.

### Diagram: Data Layer Execution Flow
```mermaid
graph TD
  nlp["Natural Language Space"] -->|"User Intent / UI Mutation"| UI["React UI / Hook"]

  subgraph CodeEntitySpace ["Code Entity Space (packages/data-provider/src/data-service.ts)"]
    UI -->|"Invoke Mutation/Query"| DS["data-service.ts"]
    DS -->|"HTTP Request"| REQ["request.ts"]
    REQ -->|"JSON Payload"| BE["Backend API Route"]
  end
```
Sources: `packages/data-provider/src/data-service.ts:1-50`, `client/src/data-provider/mutations.ts:38-90`

### Service Functions & Mutations
* **Insights & Tracing**: `getInsights()`, `getConversationTraceAvailability()`, and `getConversationTraceRecords()` provide access to telemetry and agent step histories [packages/data-provider/src/data-service.ts:35-76]().
* **Code Environments**: Code interpreter workspace management functions (`getCodeEnvironments()`, `pairCodeEnvironment()`, `moveConversationCodeEnvironment()`) coordinate sandbox states [packages/data-provider/src/data-service.ts:166-193]().
* **Mutation Integration**: Client hooks invoke data service primitives, executing targeted query cache updates and invalidations for optimistic UI synchronization [client/src/data-provider/mutations.ts:38-115]().

Sources: `packages/data-provider/src/data-service.ts:1-1981`, `packages/data-provider/src/keys.ts:1-126`, `client/src/data-provider/mutations.ts:1-2139`

---

## 5. Parsers & Helpers

Utilities in `packages/data-provider/src/parsers.ts` handle text manipulation, model specs formatting, and endpoint validation.

### Parsers & Formatting
* **`parseConvo()`**: Validates and parses conversation payloads against endpoint-specific Zod schemas [packages/data-provider/src/parsers.ts:167-197]().
* **`getEnabledEndpoints()` & `orderEndpointsConfig()`**: Inspects environment variables (`ENDPOINTS`) to determine active integration endpoints and order them correctly [packages/data-provider/src/parsers.ts:73-129]().
* **Content Serialization**: Handles safe parsing of errors into strings and fallback lookups [packages/data-provider/src/parsers.ts:131-161]().

Sources: `packages/data-provider/src/parsers.ts:1-215`

---

# Page: Infrastructure, Testing & CI

# Infrastructure, Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.dockerignore](.dockerignore)
- [.github/scripts/install-playwright-fonts.sh](.github/scripts/install-playwright-fonts.sh)
- [.github/scripts/playwright-matrix.test.mjs](.github/scripts/playwright-matrix.test.mjs)
- [.github/scripts/playwright-shards.mjs](.github/scripts/playwright-shards.mjs)
- [.github/scripts/playwright-shards.test.mjs](.github/scripts/playwright-shards.test.mjs)
- [.github/scripts/vote-gate.mjs](.github/scripts/vote-gate.mjs)
- [.github/scripts/vote-gate.test.mjs](.github/scripts/vote-gate.test.mjs)
- [.github/workflows/a11y.yml](.github/workflows/a11y.yml)
- [.github/workflows/agents-integration-tests.yml](.github/workflows/agents-integration-tests.yml)
- [.github/workflows/backend-review.yml](.github/workflows/backend-review.yml)
- [.github/workflows/cache-integration-tests.yml](.github/workflows/cache-integration-tests.yml)
- [.github/workflows/codegraph-e2e-vote-gate.yml](.github/workflows/codegraph-e2e-vote-gate.yml)
- [.github/workflows/codegraph-e2e-votes.yml](.github/workflows/codegraph-e2e-votes.yml)
- [.github/workflows/codegraph-select.yml](.github/workflows/codegraph-select.yml)
- [.github/workflows/docker-smoke.yml](.github/workflows/docker-smoke.yml)
- [.github/workflows/frontend-review.yml](.github/workflows/frontend-review.yml)
- [.github/workflows/frontend-windows-nightly.yml](.github/workflows/frontend-windows-nightly.yml)
- [.github/workflows/playwright-bombadil.yml](.github/workflows/playwright-bombadil.yml)
- [.github/workflows/playwright-mock.yml](.github/workflows/playwright-mock.yml)
- [README.md](README.md)
- [client/nginx.conf](client/nginx.conf)
- [config/deployed-update.js](config/deployed-update.js)
- [deploy-compose.yml](deploy-compose.yml)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [e2e/README.md](e2e/README.md)
- [e2e/specs/mock/scenarios/shard-plan.spec.ts](e2e/specs/mock/scenarios/shard-plan.spec.ts)
- [e2e/timings.mock.json](e2e/timings.mock.json)
- [helm/librechat-rag-api/Chart.yaml](helm/librechat-rag-api/Chart.yaml)
- [helm/librechat-rag-api/readme.md](helm/librechat-rag-api/readme.md)
- [helm/librechat-rag-api/templates/configmap.yaml](helm/librechat-rag-api/templates/configmap.yaml)
- [helm/librechat-rag-api/templates/rag-deployment.yaml](helm/librechat-rag-api/templates/rag-deployment.yaml)
- [helm/librechat-rag-api/templates/service.yaml](helm/librechat-rag-api/templates/service.yaml)
- [helm/librechat-rag-api/templates/tests/test-connection.yaml](helm/librechat-rag-api/templates/tests/test-connection.yaml)
- [helm/librechat-rag-api/templates/vectordb-secret.yaml](helm/librechat-rag-api/templates/vectordb-secret.yaml)
- [helm/librechat-rag-api/values.yaml](helm/librechat-rag-api/values.yaml)
- [rag.yml](rag.yml)
- [utils/docker/test-compose.yml](utils/docker/test-compose.yml)

</details>



This page serves as a high-level overview of LibreChat's deployment architecture, containerization models, quality assurance strategies, continuous integration workflows, and administrative operational CLI tooling. 

For detailed technical specifications, configuration references, and implementation deep-dives, please refer to the respective child pages:
- [Docker, Helm & Deployment](#9.1)
- [Testing Strategy: Unit, Integration & E2E](#9.2)
- [CI Workflows, Lint & Contribution Guide](#9.3)
- [Admin & Operational CLI Tools](#9.4)

---

## 9.1 Docker, Helm & Deployment

LibreChat provides robust deployment configurations supporting local development via Docker Compose (`docker-compose.yml`), production deployments via customized compose stacks (`deploy-compose.yml`), and enterprise Kubernetes orchestration via Helm charts [docker-compose.yml:1-99](), [deploy-compose.yml:1-116](), [helm/librechat-rag-api/values.yaml:1-104](). 

The container architecture links the core API server, MeiliSearch vector indexing, PostgreSQL with `pgvector`, MongoDB persistence, NGINX reverse proxy routing (`client/nginx.conf`), and the RAG API service [docker-compose.yml:5-96](), [deploy-compose.yml:60-71](), [client/nginx.conf:32-38](). Kubernetes deployments utilize configurable Helm values (`values.yaml`) and secret injection pipelines for secure credential handling alongside optional OpenTelemetry/Langfuse tracing [helm/librechat-rag-api/values.yaml:1-104](), [helm/librechat-rag-api/templates/rag-deployment.yaml:1-100]().

### Deployment & Infrastructure Code Entity Space

```mermaid
graph TD
  subgraph NaturalLanguage ["Deployment Domain"]
    LC["DockerComposeDeployment"]
    PR["ProxyRouting"]
  end
  subgraph CodeEntitySpace ["Code Entity Space"]
    DC["docker-compose.yml"]
    DP["deploy-compose.yml"]
    NC["client/nginx.conf"]
  end
  LC --> DC
  LC --> DP
  PR --> NC
```
Sources: [docker-compose.yml:1-99](), [deploy-compose.yml:1-116](), [client/nginx.conf:32-38]()

For details, see [Docker, Helm & Deployment](#9.1).

---

## 9.2 Testing Strategy: Unit, Integration & E2E

The test suite spans multiple validation layers including backend and frontend unit tests via Jest, complex database and integration tests (such as MCP reinitialization recovery), and end-to-end user journey testing using Playwright [e2e/README.md:1-152](), [.github/workflows/playwright-mock.yml:1-113](). 

Test execution utilizes intelligent code-graph test selection in CI environments to optimize feedback loops while maintaining comprehensive post-merge safety nets across sharded execution suites and property-based browser explorations [e2e/README.md:82-152](), [.github/workflows/playwright-mock.yml:38-60]().

Sources: [e2e/README.md:1-152](), [.github/workflows/playwright-mock.yml:1-113]()

For details, see [Testing Strategy: Unit, Integration & E2E](#9.2).

---

## 9.3 CI Workflows, Lint & Contribution Guide

Continuous integration pipelines built on GitHub Actions govern code quality, dependency caching, static analysis, and packaging [.github/workflows/backend-review.yml:1-165](), [.github/workflows/frontend-review.yml:1-163](). Workflows enforce concurrency controls, build validation across monorepo packages (`data-provider`, `data-schemas`, `api`, `client`), and automated Codegraph test selections [.github/workflows/backend-review.yml:36-160](), [.github/workflows/frontend-review.yml:40-125](). 

Contributors must adhere to defined formatting guidelines, static lint checks, husky hooks, and repository documentation conventions (`AGENTS.md`, `CLAUDE.md`).

### CI Workflows & Operational Code Entity Space

```mermaid
graph TD
  subgraph NaturalLanguage ["Operations Domain"]
    CI["ContinuousIntegration"]
    OP["OperationalScripts"]
  end
  subgraph CodeEntitySpace ["Code Entity Space"]
    BR[".github/workflows/backend-review.yml"]
    FR[".github/workflows/frontend-review.yml"]
    DU["config/deployed-update.js"]
  end
  CI --> BR
  CI --> FR
  OP --> DU
```
Sources: [.github/workflows/backend-review.yml:1-165](), [.github/workflows/frontend-review.yml:1-163](), [config/deployed-update.js:1-83]()

For details, see [CI Workflows, Lint & Contribution Guide](#9.3).

---

## 9.4 Admin & Operational CLI Tools

LibreChat includes a suite of command-line administrative utilities located in the `config/` directory. These tools assist operators with tasks such as automated deployments and updates [config/deployed-update.js:1-83](), user database migrations, account balance management, ban enforcements, cache flushing, and Langfuse/admin configuration routes.

Sources: [config/deployed-update.js:1-83]()

For details, see [Admin & Operational CLI Tools](#9.4).

---

# Page: Docker, Helm & Deployment

# Docker, Helm & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.dockerignore](.dockerignore)
- [.github/playwright.yml](.github/playwright.yml)
- [.github/workflows/dev-branch-images.yml](.github/workflows/dev-branch-images.yml)
- [.github/workflows/dev-images.yml](.github/workflows/dev-images.yml)
- [.github/workflows/dev-staging-images.yml](.github/workflows/dev-staging-images.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/main-image-workflow.yml](.github/workflows/main-image-workflow.yml)
- [.github/workflows/retry-docker-builds.yml](.github/workflows/retry-docker-builds.yml)
- [.github/workflows/tag-images.yml](.github/workflows/tag-images.yml)
- [README.md](README.md)
- [client/nginx.conf](client/nginx.conf)
- [config/deployed-update.js](config/deployed-update.js)
- [deploy-compose.yml](deploy-compose.yml)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [helm/librechat-rag-api/Chart.yaml](helm/librechat-rag-api/Chart.yaml)
- [helm/librechat-rag-api/readme.md](helm/librechat-rag-api/readme.md)
- [helm/librechat-rag-api/templates/configmap.yaml](helm/librechat-rag-api/templates/configmap.yaml)
- [helm/librechat-rag-api/templates/rag-deployment.yaml](helm/librechat-rag-api/templates/rag-deployment.yaml)
- [helm/librechat-rag-api/templates/service.yaml](helm/librechat-rag-api/templates/service.yaml)
- [helm/librechat-rag-api/templates/tests/test-connection.yaml](helm/librechat-rag-api/templates/tests/test-connection.yaml)
- [helm/librechat-rag-api/templates/vectordb-secret.yaml](helm/librechat-rag-api/templates/vectordb-secret.yaml)
- [helm/librechat-rag-api/values.yaml](helm/librechat-rag-api/values.yaml)
- [helm/librechat/DNS_CONFIGURATION.md](helm/librechat/DNS_CONFIGURATION.md)
- [helm/librechat/examples/dns-configuration.yaml](helm/librechat/examples/dns-configuration.yaml)
- [helm/librechat/examples/hostaliases-values.yaml](helm/librechat/examples/hostaliases-values.yaml)
- [helm/librechat/readme.md](helm/librechat/readme.md)
- [helm/librechat/templates/NOTES.txt](helm/librechat/templates/NOTES.txt)
- [helm/librechat/templates/_helpers.tpl](helm/librechat/templates/_helpers.tpl)
- [helm/librechat/templates/configmap-env.yaml](helm/librechat/templates/configmap-env.yaml)
- [helm/librechat/templates/configmaps-additional.yaml](helm/librechat/templates/configmaps-additional.yaml)
- [helm/librechat/templates/deployment.yaml](helm/librechat/templates/deployment.yaml)
- [helm/librechat/templates/hpa.yaml](helm/librechat/templates/hpa.yaml)
- [helm/librechat/templates/langfuse-fanout-deployment.yaml](helm/librechat/templates/langfuse-fanout-deployment.yaml)
- [helm/librechat/templates/serviceaccount.yaml](helm/librechat/templates/serviceaccount.yaml)
- [helm/librechat/values.yaml](helm/librechat/values.yaml)
- [packages/data-provider/specs/utils.spec.ts](packages/data-provider/specs/utils.spec.ts)
- [packages/data-provider/src/utils.ts](packages/data-provider/src/utils.ts)
- [rag.yml](rag.yml)
- [utils/docker/test-compose.yml](utils/docker/test-compose.yml)

</details>



## Purpose and Scope
This page details the deployment infrastructure of LibreChat, covering multi-stage Docker builds (`[Dockerfile.multi]()`), container orchestration using Docker Compose (`[docker-compose.yml]()` and `[deploy-compose.yml]()`), NGINX reverse-proxy routing (`[client/nginx.conf]()`), Kubernetes deployments via Helm charts (`[helm/librechat/values.yaml]()`), and supporting infrastructure components including the RAG API (`rag_api`), `vectordb` (`pgvector`), MeiliSearch (`meilisearch`), MongoDB (`mongodb`), and OpenTelemetry (OTel) tracing fanout (`[helm/librechat/templates/langfuse-fanout-deployment.yaml]()`).

Sources: `[docker-compose.yml:1-100]`, `[deploy-compose.yml:1-117]`, `[helm/librechat/values.yaml:1-125]`

---

## 1. Docker Image Construction and Multi-Stage Builds
LibreChat provides a standard `[Dockerfile]()` and a production-optimized multi-stage build file `[Dockerfile.multi]()`. Both configurations leverage Node.js Alpine images, integrate `jemalloc` for memory optimization, and include Astral's `uv` for high-performance Python package management required by advanced MCP tools and the RAG pipeline.

The multi-stage layout cleanly separates workspace package builds (`data-provider`, `data-schemas`, `packages/api`, `packages/client`) from the final production runtime container (`api-build`).

```mermaid
graph TD
    subgraph "DockerBuildPipeline"
        baseMin["baseMin:Dockerfile.multi"] --> base["base:Dockerfile.multi"]
        base --> dpBuild["dpBuild:data-provider-build"]
        dpBuild --> dsBuild["dsBuild:data-schemas-build"]
        dpBuild --> apiPkgBuild["apiPkgBuild:api-package-build"]
        dpBuild --> clientPkgBuild["clientPkgBuild:client-package-build"]
        base --> clientBuild["clientBuild:client-build"]
        dpBuild --> clientBuild
        clientPkgBuild --> clientBuild
        dsBuild --> apiPkgBuild
        clientBuild --> apiBuild["apiBuild:api-build"]
        apiPkgBuild --> apiBuild
        dsBuild --> apiBuild
    end
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Multi-stage Docker build pipeline data flow mapping intermediate build targets (`api-build`, `node`) defined in CI workflows.*

Sources: `[Dockerfile.multi:1-134]`, `[.github/workflows/dev-images.yml:1-45]`

---

## 2. Container Orchestration with Docker Compose (`docker-compose.yml` & `deploy-compose.yml`)
The local and deployment compose configurations wire together the API server, database storage layers, search indices, and RAG services. 

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        nginxContainer["nginxContainer:client/nginx.conf"]
        apiContainer["apiContainer:docker-compose.yml"]
        mongoContainer["mongoContainer:chat-mongodb"]
        meiliContainer["meiliContainer:chat-meilisearch"]
        ragContainer["ragContainer:rag_api"]
        vectorContainer["vectorContainer:vectordb"]
    end
    subgraph "NaturalLanguageSpace"
        client["Client Browser"] -->|HTTP/HTTPS Port 80/443| nginxContainer
        nginxContainer -->|/api/ proxy| apiContainer
        apiContainer -->|TCP 27017| mongoContainer
        apiContainer -->|HTTP 7700| meiliContainer
        apiContainer -->|HTTP 8000| ragContainer
        ragContainer -->|TCP 5432| vectorContainer
    end
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Docker Compose production service topology mapping natural language deployment units to code files (`deploy-compose.yml`, `client/nginx.conf`).*

The `api` container explicitly depends on MongoDB and `rag_api`, mounts runtime bind volumes for configuration, uploads (`./uploads`), logs (`./logs`), skills (`./skill`), and utilizes named Docker volumes like `librechat-data` for isolated state preservation `[docker-compose.yml:17-39]`, `[deploy-compose.yml:17-43]`.

The production deployment (`[deploy-compose.yml]()`) introduces an NGINX container (`client`) configured via `[client/nginx.conf:1-70]` to handle TLS termination, static asset routing, and upstream proxying for both the main API server and the ClickHouse/admin-panel `[deploy-compose.yml:60-71]`.

Sources: `[docker-compose.yml:1-100]`, `[deploy-compose.yml:1-117]`, `[client/nginx.conf:1-70]`

---

## 3. RAG API and Vector Database Infrastructure (`rag_api` & `vectordb`)
Retrieval-Augmented Generation (RAG) is hosted as a separate microservice (`rag_api`) powered by a PostgreSQL instance running the `pgvector` extension (`vectordb`) `[docker-compose.yml:75-95]`.

- **`rag_api`**: Exposes embedding and document chunking endpoints consumed by the main LibreChat Node.js backend via `RAG_API_URL` (default port `8000`) `[docker-compose.yml:85-95]`.
- **`vectordb`**: Uses image `pgvector/pgvector:0.8.0-pg15-trixie` with persistent volume storage (`pgdata2`) to store high-dimensional vector representations `[docker-compose.yml:75-84]`.

Sources: `[docker-compose.yml:75-95]`, `[deploy-compose.yml:94-112]`

---

## 4. Redis Caching, Sessions, and Cluster Configuration
LibreChat supports both single-node and clustered Redis deployments to handle session stores, rate limiting, and distributed streaming event distribution.

- **Environment Integration**: Redis connections are enabled via flags such as `REDIS_URI`, `REDIS_HOST`, and `REDIS_PASSWORD` `[docker-compose.override.yml.example:138-140]`.
- **Password Management**: Bundled Redis subcharts generate credentials securely, passing them down via `REDIS_PASSWORD` to dependent services and container instances `[helm/librechat/readme.md:9-11]`.

Sources: `[docker-compose.override.yml.example:138-156]`, `[helm/librechat/readme.md:9-12]`

---

## 5. Helm Charts and Kubernetes Deployments
Kubernetes deployments are managed via Helm charts located under `helm/librechat/` and `helm/librechat-rag-api/`. 

- **Chart Configuration**: `Chart.yaml` defines metadata, versioning, and chart dependencies for Helm releases.
- **Values Configuration**: `values.yaml` defines configurable parameters including replica counts (`replicaCount`), image repositories, environment variables, ingress routing rules, and persistent volume claims `[helm/librechat/values.yaml:1-125]`.
- **Templates**: Kubernetes manifests under `helm/librechat/templates/` include `deployment.yaml`, `hpa.yaml`, `configmap-env.yaml`, and `serviceaccount.yaml` to orchestrate pods, services, and dynamic configuration injection `[helm/librechat/templates/deployment.yaml:1-161]`.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        helmValues["valuesFile:helm/librechat/values.yaml"]
        helmDeployment["deploymentTemplate:helm/librechat/templates/deployment.yaml"]
        configEnvMap["configMapEnv:configmap-env.yaml"]
        secretRef["secretRef:global.librechat.existingSecretName"]
        bundledMongo["bundledMongo:mongodb.secretName"]
        bundledRedis["bundledRedis:redis.secretName"]
    end
    subgraph "NaturalLanguageSpace"
        helmValues --> helmDeployment
        helmDeployment --> podSpec["Pod Deployment Spec"]
        podSpec --> configEnvMap
        podSpec --> secretRef
        podSpec --> bundledMongo
        podSpec --> bundledRedis
    end
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Helm chart configuration flow mapping `values.yaml` properties into Kubernetes Deployment environment maps and secret references citing specific template files.*

Sources: `[helm/librechat/values.yaml:1-125]`, `[helm/librechat/templates/deployment.yaml:1-161]`, `[helm/librechat/readme.md:1-90]`

---

## 6. Observability, Tracing & OTel/Langfuse Fanout
LibreChat includes built-in OpenTelemetry instrumentation for backend services, Express routing, MongoDB/Mongoose queries, Redis clients, and outbound HTTP requests.

- **Exporter Fanout**: Telemetry data can be exported to distributed tracing collectors (such as Langfuse or OpenTelemetry Collectors) using environment variables `[docker-compose.override.yml.example:141-144]`.
- **Kubernetes Fanout Deployment**: Managed via specialized templates such as `langfuse-fanout-deployment.yaml` when `langfuseFanout.enabled=true` `[helm/librechat/readme.md:11]`.

Sources: `[docker-compose.override.yml.example:141-144]`, `[helm/librechat/readme.md:9-12]`

---

# Page: Testing Strategy: Unit, Integration & E2E

# Testing Strategy: Unit, Integration & E2E

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/scripts/install-playwright-fonts.sh](.github/scripts/install-playwright-fonts.sh)
- [.github/scripts/playwright-matrix.test.mjs](.github/scripts/playwright-matrix.test.mjs)
- [.github/scripts/playwright-shards.mjs](.github/scripts/playwright-shards.mjs)
- [.github/scripts/playwright-shards.test.mjs](.github/scripts/playwright-shards.test.mjs)
- [.github/scripts/vote-gate.mjs](.github/scripts/vote-gate.mjs)
- [.github/scripts/vote-gate.test.mjs](.github/scripts/vote-gate.test.mjs)
- [.github/workflows/a11y.yml](.github/workflows/a11y.yml)
- [.github/workflows/agents-integration-tests.yml](.github/workflows/agents-integration-tests.yml)
- [.github/workflows/backend-review.yml](.github/workflows/backend-review.yml)
- [.github/workflows/cache-integration-tests.yml](.github/workflows/cache-integration-tests.yml)
- [.github/workflows/codegraph-e2e-vote-gate.yml](.github/workflows/codegraph-e2e-vote-gate.yml)
- [.github/workflows/codegraph-e2e-votes.yml](.github/workflows/codegraph-e2e-votes.yml)
- [.github/workflows/codegraph-select.yml](.github/workflows/codegraph-select.yml)
- [.github/workflows/docker-smoke.yml](.github/workflows/docker-smoke.yml)
- [.github/workflows/frontend-review.yml](.github/workflows/frontend-review.yml)
- [.github/workflows/frontend-windows-nightly.yml](.github/workflows/frontend-windows-nightly.yml)
- [.github/workflows/playwright-bombadil.yml](.github/workflows/playwright-bombadil.yml)
- [.github/workflows/playwright-mock.yml](.github/workflows/playwright-mock.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.multi](Dockerfile.multi)
- [api/app/clients/tools/structured/FluxAPI.js](api/app/clients/tools/structured/FluxAPI.js)
- [api/app/clients/tools/structured/specs/imageTools-agent.spec.js](api/app/clients/tools/structured/specs/imageTools-agent.spec.js)
- [api/package.json](api/package.json)
- [api/server/controllers/agents/__tests__/callbacks.spec.js](api/server/controllers/agents/__tests__/callbacks.spec.js)
- [api/server/controllers/agents/__tests__/usageEvents.integration.spec.js](api/server/controllers/agents/__tests__/usageEvents.integration.spec.js)
- [api/server/controllers/agents/callbacks.js](api/server/controllers/agents/callbacks.js)
- [bun.lock](bun.lock)
- [client/jest.config.cjs](client/jest.config.cjs)
- [client/package.json](client/package.json)
- [e2e/README.md](e2e/README.md)
- [e2e/config/librechat.e2e.yaml](e2e/config/librechat.e2e.yaml)
- [e2e/jestSetup.js](e2e/jestSetup.js)
- [e2e/playwright.config.mock.ts](e2e/playwright.config.mock.ts)
- [e2e/setup/fake-flux-server.js](e2e/setup/fake-flux-server.js)
- [e2e/setup/fake-model.js](e2e/setup/fake-model.js)
- [e2e/specs/mock/scenarios/flux-polling.spec.ts](e2e/specs/mock/scenarios/flux-polling.spec.ts)
- [e2e/specs/mock/scenarios/shard-plan.spec.ts](e2e/specs/mock/scenarios/shard-plan.spec.ts)
- [e2e/timings.mock.json](e2e/timings.mock.json)
- [helm/librechat/Chart.yaml](helm/librechat/Chart.yaml)
- [librechat.example.yaml](librechat.example.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/agents/usage.spec.ts](packages/api/src/agents/usage.spec.ts)
- [packages/api/src/agents/usage.ts](packages/api/src/agents/usage.ts)
- [packages/api/src/files/resize.spec.ts](packages/api/src/files/resize.spec.ts)
- [packages/api/src/files/resize.ts](packages/api/src/files/resize.ts)
- [packages/api/src/tools/toolkits/flux.spec.ts](packages/api/src/tools/toolkits/flux.spec.ts)
- [packages/api/src/tools/toolkits/flux.ts](packages/api/src/tools/toolkits/flux.ts)
- [packages/api/src/tools/toolkits/index.ts](packages/api/src/tools/toolkits/index.ts)
- [packages/client/package.json](packages/client/package.json)
- [packages/data-provider/package.json](packages/data-provider/package.json)
- [packages/data-provider/src/config.spec.ts](packages/data-provider/src/config.spec.ts)
- [packages/data-provider/src/config.ts](packages/data-provider/src/config.ts)
- [packages/data-provider/src/types/assistants.ts](packages/data-provider/src/types/assistants.ts)
- [packages/data-provider/src/types/runs.ts](packages/data-provider/src/types/runs.ts)
- [packages/data-schemas/package.json](packages/data-schemas/package.json)

</details>



### Purpose and Scope
This document outlines LibreChat's multi-tiered testing and quality assurance architecture. The testing strategy spans backend unit tests using `jest` [packages/api/package.json:35-36](), database and cache integration test suites [packages/api/package.json:41-42](), browser-based end-to-end (E2E) testing via Playwright [package.json:71-75](), credential-free in-process model execution [e2e/setup/fake-model.js:1-12](), automated performance benchmarks [package.json:80-83](), and continuous integration optimization powered by Codegraph-driven test selection [/.github/workflows/backend-review.yml:139-165]().

---

## 1. Jest Unit & Backend Integration Testing Framework

LibreChat's backend testing relies on Jest configured across monorepo workspaces (`packages/api`, `packages/data-provider`, `packages/data-schemas`, `client`) [api/package.json:8-10](), [packages/api/package.json:35-44](), [packages/client/package.json:41-42](), [packages/data-provider/package.json:28-29](). Standard unit tests execute with mocked boundaries, while integration suites boot real backing services such as MongoDB and Redis instances.

### Workspace Build Order and Test Isolation
Because backend packages depend on compiled types and schemas from `packages/data-provider` and `packages/data-schemas`, test runners enforce a strict build-first prerequisite before executing unit or integration suites [/.github/workflows/backend-review.yml:75-106]().

*   **Unit Tests (`npm test`)**: Run isolated modules with minimal mocking. Network layers, authentication tokens, and storage providers are mocked via Jest global mocks [packages/api/package.json:8-10](), [packages/client/package.json:41-42]().
*   **Integration Tests (`npm run test:integration`)**: Execute database-dependent workflows against live MongoDB and Redis instances [packages/api/package.json:42](), [.github/workflows/agents-integration-tests.yml:38-42]().
*   **Cache Integration Tests (`npm run test:cache-integration`)**: Spin up single-node Redis and Redis Cluster instances to test Pub/Sub boundaries, streaming state stores, and Redis-backed connection pools [packages/api/package.json:37-41](), [.github/workflows/cache-integration-tests.yml:33-36]().

Diagram: Workspace Build and Integration Test Topology
```mermaid
graph TD
  packagesDataProv[""packages/data-provider""] -->|"Build Artifacts"| packagesDataSchemas[""packages/data-schemas""]
  packagesDataSchemas -->|"Build Artifacts"| packagesApi[""packages/api""]
  packagesApi -->|"Jest Runner"| unitSuites[""Unit Suites (Mocks)""]
  packagesApi -->|"Jest Runner"| integSuites[""Integration Suites""]
  integSuites --> mongo[""MongoDB""]
  integSuites --> redis[""Redis / Cluster""]

  classDef default font-family:monospace;
```
Sources: [/.github/workflows/backend-review.yml:75-106](), [packages/api/package.json:35-44](), [.github/workflows/agents-integration-tests.yml:38-42](), [.github/workflows/cache-integration-tests.yml:33-36]()

### Advanced Integration Testing: MCP Reinit Recovery
Complex backend resilience features are tested via dedicated integration suites. For instance, `MCPReinitRecovery.integration.test.ts` exercises the complete `MCPServersInitializer` -> `MCPServersRegistry` -> `MCPServerInspector` pipeline using real `StreamableHTTPServerTransport` instances [packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts:8-15]():

```typescript
// Example pattern from MCPReinitRecovery.integration.test.ts
async function createMCPServerOnPort(port: number): Promise<TestServer> {
  const sessions = new Map<string, StreamableHTTPServerTransport>();
  const httpServer = http.createServer(async (req, res) => {
    // Real MCP Streamable HTTP transport handling
    ...
  });
  ...
}
```
Sources: [packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts:1-201]()

---

## 2. Playwright E2E Architecture & Configurations

LibreChat maintains multiple Playwright configurations tailored for mock, real, accessibility, and performance scenarios [package.json:71-79](), [e2e/playwright.config.mock.ts:1-37]().

### Mock Configuration Setup & Replicas
The mock configuration (`e2e/playwright.config.mock.ts`) provisions isolated local server instances (supporting single or clustered multi-replica setups via `E2E_REPLICAS`), fake Model Context Protocol (MCP) servers, and mock code/label execution backends [e2e/playwright.config.mock.ts:8-37]().

| Service Component | Port / Identifier | Role in E2E Pipeline |
| :--- | :--- | :--- |
| **App Server Cluster** | Dynamic / `start-server-cluster.js` | Hosts Express app instance (`replicaCount === 2` supported) [e2e/playwright.config.mock.ts:8-15]() |
| **MCP HTTP Server** | `8765` (`E2E_MCP_HTTP_PORT`) | Provides Streamable HTTP transport for allowlist and transport tests [e2e/playwright.config.mock.ts:16-20]() |
| **MCP OAuth Server** | `8767` (`E2E_MCP_OAUTH_PORT`) | Emulates protected OAuth MCP flows and token issuance [e2e/playwright.config.mock.ts:17-22]() |
| **Label / Custom API** | `8889` (`E2E_LABEL_PORT`) | Intercepts custom endpoint base URLs (`baseURL: http://127.0.0.1:8889/v1`) [e2e/playwright.config.mock.ts:28-31]() |
| **Code Execution API** | `8790` (`E2E_CODE_API_PORT`) | Simulates sandbox code interpretation backends [e2e/playwright.config.mock.ts:32-36]() |
| **RAG API Server** | `8791` (`E2E_RAG_API_PORT`) | Simulates vector search and document ingestion pipelines [e2e/playwright.config.mock.ts:33-37]() |

Sources: [e2e/playwright.config.mock.ts:1-140]()

---

## 3. Credential-Free E2E Infrastructure: Fake Models & MCP Servers

To enable robust UI and agent flow coverage without API keys or live third-party LLM dependencies, LibreChat uses an in-process fake model harness and auxiliary test servers.

Diagram: Playwright Mock and In-Process Model Architecture
```mermaid
graph TD
  playwrightTest[""Playwright Test Browser""] -->|"HTTP / SSE"| expressServer[""Express App Server (start-server.js)""]
  expressServer -->|"LIBRECHAT_TEST_RUN_HOOK"| fakeChatModel[""In-Process Fake LLM Model Engine (fake-model.js & FakeChatModel)""]
  fakeChatModel --> stdioMCP[""Stdio MCP Server Fixture (fake-mcp-server.js)""]
  fakeChatModel --> httpMCP[""HTTP MCP Server Fixture (127.0.0.1:8765)""]

  classDef default font-family:monospace;
```
Sources: [e2e/setup/fake-model.js:1-12](), [e2e/config/librechat.e2e.yaml:45-60]()

### In-Process Fake LLM (`fake-model.js`)
Loaded via the `LIBRECHAT_TEST_RUN_HOOK` environment variable, `e2e/setup/fake-model.js` swaps standard LLM provider calls for the agents package's `FakeChatModel` via `run.Graph.overrideTestModel(...)` [e2e/setup/fake-model.js:1-12](). 

Key behaviors supported by markers in test prompts:
*   **Tool Execution & Skills**: Intercepts markers like `E2E_CREATE_SKILL:`, `E2E_EDIT_SKILL:`, and tool invocations to validate tool-call loops without network calls [e2e/setup/fake-model.js:28-40]().
*   **Streaming & Delays**: Simulates token chunking cadences using configurable delays (`MOCK_LLM_CHUNK_DELAY_MS`) and specialized streaming markers (`E2E_THINK_REPLY:`, `E2E_SLOW_REPLY:`) [e2e/setup/fake-model.js:25-42]().
*   **HITL & Approvals**: Drives human-in-the-loop tool approval workflows configured in `librechat.e2e.yaml` [e2e/config/librechat.e2e.yaml:128-136]().

Sources: [e2e/setup/fake-model.js:1-126](), [e2e/config/librechat.e2e.yaml:128-136]()

---

## 4. Performance Benchmarks & Lighthouse Audits

LibreChat includes automated performance suites built on Playwright and Lighthouse to catch regressions in rendering latency, reasoning streams, and bundle delivery [package.json:43](), [package.json:80-83]().

### Benchmark Configurations
*   **Agent Startup Latency (`agent-startup.latency.spec.ts`)**: Measured via `e2e/playwright.config.benchmark.ts` to verify initialization bounds for complex multi-agent graphs [package.json:80]()
*   **Navigation & Reasoning Performance**: Benchmarked via `e2e/playwright.config.navigation-perf.ts` and `e2e/playwright.config.reasoning-perf.ts` to ensure real-time SSE stream rendering stays within responsive thresholds [package.json:81-82]()
*   **Mobile Chat Performance**: Evaluated via `e2e/playwright.config.mobile-chat-perf.ts` to test resource constraints on simulated mobile viewports [package.json:83]()

Sources: [package.json:43](), [package.json:80-83]()

---

## 5. CI Workflows & Codegraph-Driven Test Selection

LibreChat optimizes CI execution times across GitHub Actions by employing **Codegraph test selection**. Instead of running entire test suites on every pull request synchronization, the `codegraph_select` job queries a dependency graph analysis service to isolate affected workspaces and test files [/.github/workflows/backend-review.yml:139-165](), [/.github/workflows/frontend-review.yml:68-115](), [/.github/workflows/playwright-mock.yml:38-95]().

Diagram: Codegraph-Driven Test Selection Pipeline
```mermaid
graph TD
  prEvent[""Pull Request Synchronize / Push""] --> fetchChanges[""Fetch Changed Files via GitHub API""]
  fetchChanges --> postQuery[""POST /v1/select to Codegraph Service""]
  postQuery --> backendJest[""Backend Jest (backend-review)""]
  postQuery --> frontendJest[""Frontend Jest (frontend-review)""]
  postQuery --> playwrightMatrix[""Playwright Matrix (playwright-mock)""]
  backendJest --> fallback[""Fail-Open Fallback: Run FULL suite if service unavailable""]
  frontendJest --> fallback
  playwrightMatrix --> fallback

  classDef default font-family:monospace;
```
Sources: [/.github/workflows/backend-review.yml:139-165](), [/.github/workflows/frontend-review.yml:68-115](), [/.github/workflows/playwright-mock.yml:38-95]()

### Fail-Open Robustness & Safety Guards
To prevent broken CI builds due to service degradation or parsing anomalies, workflows enforce strict fail-open policies:
*   If the Codegraph API is unreachable or returns a malformed response, the pipeline defaults to running the `FULL` test suite [/.github/workflows/frontend-review.yml:112-115](), [/.github/workflows/playwright-mock.yml:91-94]().
*   Explicit kill-switches (e.g., repository variables like `CODEGRAPH_GATING=off`) bypass graph selection entirely and fall back to legacy full execution baselines [/.github/workflows/backend-review.yml:130-147](), [/.github/workflows/frontend-review.yml:68-76]().

Sources: [/.github/workflows/backend-review.yml:130-147](), [/.github/workflows/frontend-review.yml:68-76](), [/.github/workflows/playwright-mock.yml:38-47]()

---

# Page: CI Workflows, Lint & Contribution Guide

# CI Workflows, Lint & Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bun-version](.bun-version)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/BUG-REPORT.yml](.github/ISSUE_TEMPLATE/BUG-REPORT.yml)
- [.github/ISSUE_TEMPLATE/FEATURE-REQUEST.yml](.github/ISSUE_TEMPLATE/FEATURE-REQUEST.yml)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/install-playwright-fonts.sh](.github/scripts/install-playwright-fonts.sh)
- [.github/scripts/playwright-matrix.test.mjs](.github/scripts/playwright-matrix.test.mjs)
- [.github/scripts/playwright-shards.mjs](.github/scripts/playwright-shards.mjs)
- [.github/scripts/playwright-shards.test.mjs](.github/scripts/playwright-shards.test.mjs)
- [.github/scripts/vote-gate.mjs](.github/scripts/vote-gate.mjs)
- [.github/scripts/vote-gate.test.mjs](.github/scripts/vote-gate.test.mjs)
- [.github/workflows/a11y.yml](.github/workflows/a11y.yml)
- [.github/workflows/agents-integration-tests.yml](.github/workflows/agents-integration-tests.yml)
- [.github/workflows/backend-review.yml](.github/workflows/backend-review.yml)
- [.github/workflows/cache-integration-tests.yml](.github/workflows/cache-integration-tests.yml)
- [.github/workflows/codegraph-e2e-vote-gate.yml](.github/workflows/codegraph-e2e-vote-gate.yml)
- [.github/workflows/codegraph-e2e-votes.yml](.github/workflows/codegraph-e2e-votes.yml)
- [.github/workflows/codegraph-select.yml](.github/workflows/codegraph-select.yml)
- [.github/workflows/docker-smoke.yml](.github/workflows/docker-smoke.yml)
- [.github/workflows/frontend-review.yml](.github/workflows/frontend-review.yml)
- [.github/workflows/frontend-windows-nightly.yml](.github/workflows/frontend-windows-nightly.yml)
- [.github/workflows/playwright-bombadil.yml](.github/workflows/playwright-bombadil.yml)
- [.github/workflows/playwright-mock.yml](.github/workflows/playwright-mock.yml)
- [.github/workflows/static-checks.yml](.github/workflows/static-checks.yml)
- [.gitignore](.gitignore)
- [.husky/pre-push](.husky/pre-push)
- [.npmrc](.npmrc)
- [AGENTS.md](AGENTS.md)
- [e2e/README.md](e2e/README.md)
- [e2e/specs/mock/scenarios/dependency-scan.spec.ts](e2e/specs/mock/scenarios/dependency-scan.spec.ts)
- [e2e/specs/mock/scenarios/pre-push.spec.ts](e2e/specs/mock/scenarios/pre-push.spec.ts)
- [e2e/specs/mock/scenarios/shard-plan.spec.ts](e2e/specs/mock/scenarios/shard-plan.spec.ts)
- [e2e/specs/mock/scenarios/suppression-baseline.spec.ts](e2e/specs/mock/scenarios/suppression-baseline.spec.ts)
- [e2e/specs/mock/scenarios/typecheck.spec.ts](e2e/specs/mock/scenarios/typecheck.spec.ts)
- [e2e/timings.mock.json](e2e/timings.mock.json)
- [eslint.config.mjs](eslint.config.mjs)
- [scripts/imports.mts](scripts/imports.mts)
- [scripts/imports.test.mts](scripts/imports.test.mts)
- [scripts/pre-push.mts](scripts/pre-push.mts)
- [scripts/pre-push.test.mts](scripts/pre-push.test.mts)
- [scripts/static-checks.mts](scripts/static-checks.mts)
- [scripts/typecheck.mts](scripts/typecheck.mts)

</details>



This page details the continuous integration (CI) architecture, automated code quality checks, static analysis rules, design-rule backlogs, local git hooks, stylesheet color checkers, and developer contribution protocols established across the LibreChat monorepo.

---

## 1. Overview & Scope

The LibreChat codebase maintains strict quality gates to prevent regressions across its backend services, database contracts, shared providers, and frontend client. Quality enforcement spans three layers:
1. **GitHub Actions CI Pipelines**: Automated validation workflows (`.github/workflows/static-checks.yml`) that execute typechecks, unit tests, E2E suites, and path-filtered static checks [`.github/workflows/static-checks.yml:1-171`]().
2. **Static Analysis & Linting**: Flat ESLint configurations (`eslint.config.mjs`), AST-based tenant security selectors (`tenantModelRestrictions`), stylesheet color scanners (`scripts/css-colors.mts`), and local runner scripts (`scripts/static-checks.mts`) [`eslint.config.mjs:28-44`](), [`scripts/static-checks.mts:1-38`]().
3. **Local Developer Workflows**: Git hooks (`.husky/pre-commit`), strict workspace boundaries (`AGENTS.md`), and AI-assisted contribution protocols [`.github/CONTRIBUTING.md:13-29`]().

Sources: [`AGENTS.md:1-10`](), [`.github/CONTRIBUTING.md:1-15`]()

---

## 2. GitHub Actions CI Workflows & Path Filtering

LibreChat utilizes GitHub Actions workflows to validate pull requests and enforce release safety nets. The `Static Checks` workflow [`.github/workflows/static-checks.yml`]() uses `dorny/paths-filter` to dynamically determine which validation jobs execute based on the files touched in a pull request diff [`.github/workflows/static-checks.yml:52-152`]().

```mermaid
graph TD
    TriggerPR["Pull Request Event"] --> dornyPathsFilter["dorny/paths-filter@v4"]
    dornyPathsFilter -->|"api/**, packages/**"| staticChecksYml["static-checks.yml Job"]
    dornyPathsFilter -->|"packages/client/**"| buildClientPackage["Build Client Package Step"]
    dornyPathsFilter -->|"scripts/**"| scriptsStaticChecksMts["scripts/static-checks.mts Runner"]
    
    staticChecksYml --> RunStaticChecks["Execute CI Verification Gate"]
    buildClientPackage --> RunStaticChecks
    scriptsStaticChecksMts --> RunStaticChecks
```
*Figure 1: Path-Filtered Static Check Pipeline Topology bridging workflow definitions to `scripts/static-checks.mts` and `.github/workflows/static-checks.yml`.*

The local equivalent, `scripts/static-checks.mts`, mirrors these path filters and validation rules so developers can execute exact CI checks locally via `npm run static-checks` or `npm run static-checks:full` [`scripts/static-checks.mts:2-38`]().

Sources: [`.github/workflows/static-checks.yml:1-171`](), [`scripts/static-checks.mts:1-175`]()

---

## 3. Static Analysis Runner & Linting (`eslint.config.mjs`)

Static code analysis is governed by a flat ESLint configuration (`eslint.config.mjs`) that integrates plugins for TypeScript, React, Hooks, JSX A11y, Jest, and Prettier [`eslint.config.mjs:58-102`]().

### Tenant Isolation Guards

To protect multi-tenant deployments, `eslint.config.mjs` defines strict AST selectors under `tenantModelRestrictions` that intercept dangerous Mongoose operations bypassing query middleware [`eslint.config.mjs:28-44`]():
* `Model.bulkSave()`: Blocked because it derives writes without query middleware scopes [`eslint.config.mjs:28-33`]().
* `Model.watch()`: Blocked because change streams open outside query middleware and emit events across all tenants [`eslint.config.mjs:34-39`]().
* `Model.estimatedDocumentCount()`: Blocked because it reads metadata across all tenants without filter arguments [`eslint.config.mjs:40-44`]().

```mermaid
graph TD
    CodeFileTs["Source File (*.ts, *.js)"] --> eslintConfigMjs["ESLint Engine eslint.config.mjs"]
    eslintConfigMjs --> typescriptEslintParser["AST Parser @typescript-eslint/parser"]
    typescriptEslintParser --> tenantModelRestrictions{"tenantModelRestrictions Selector Match?"}
    
    tenantModelRestrictions -->|"CallExpression[callee.property.name='bulkSave']"| ErrBulkSave["Error: Avoid bulkSave(), use tenantSafeBulkWrite()"]
    tenantModelRestrictions -->|"CallExpression[callee.property.name='watch']"| ErrWatch["Error: Avoid Model.watch() without tenant guard"]
    tenantModelRestrictions -->|"CallExpression[callee.property.name='estimatedDocumentCount']"| ErrCount["Error: Avoid estimatedDocumentCount(), use countDocuments()"]
    tenantModelRestrictions -->|"Clean AST"| Pass["Lint Success"]
```
*Figure 2: AST Selector Enforcement for Tenant Security via Code Entities defined in `eslint.config.mjs` and parsed by `@typescript-eslint/parser`.*

Sources: [`eslint.config.mjs:1-180`](), [`scripts/static-checks.mts:1-65`]()

---

## 4. CSS Color Linting & Allowlist Enforcement (`scripts/css-colors.mts`)

Because the primary design lint reads JSX components, stylesheets under `client/src` or `packages/client/src` are validated by `scripts/css-colors.mts`. This script scans CSS files for raw color literals, hex values, or bare channel triplets, enforcing that all UI styling resolves through semantic theme roles.

Exemptions are strictly cataloged in `packages/client/src/theme/allowlist.md` and parsed via `CSS_COLOR_ALLOWED_FILES` and `CSS_COLOR_ALLOWED_RULES` in `scripts/css-colors.mts`.

Sources: [`scripts/static-checks.mts:120-135`]()

---

## 5. Design Rules & Suppressions Baseline

Pre-existing design rule violations and warnings are tracked in `eslint-suppressions.json`. The test suite in `e2e/specs/mock/scenarios/suppression-baseline.spec.ts` ensures that fixing a recorded violation does not fail CI, while preventing contributors from introducing unpruned slack or bypassing design rules [`e2e/specs/mock/scenarios/suppression-baseline.spec.ts:18-30`]().

Sources: [`e2e/specs/mock/scenarios/suppression-baseline.spec.ts:1-137`](), [`scripts/static-checks.mts:80-118`]()

---

## 6. Git Hooks & Local Quality Enforcement

Local pre-commit validation is configured using Husky and `lint-staged`:
* `.husky/pre-push` triggers the lint-staged pipeline upon push [`.husky/pre-push`]().
* `scripts/pre-push.mts` contains the logic for the pre-push hook, including checks for dirty worktrees and ref validation [`scripts/pre-push.mts`]().
* `e2e/specs/mock/scenarios/pre-push.spec.ts` contains tests for the pre-push hook's behavior [`e2e/specs/mock/scenarios/pre-push.spec.ts`]().

Sources: [`.husky/pre-push`](), [`scripts/pre-push.mts`](), [`e2e/specs/mock/scenarios/pre-push.spec.ts`]()

---

## 7. Contribution Conventions, Workspace Boundaries & AI Guidelines

Repository conventions are strictly enforced via `AGENTS.md`, `.github/CONTRIBUTING.md`, and pull request templates (`.github/pull_request_template.md`).

### Branching and Pull Request Workflow

*   **Target Branch**: Always branch off `dev` and target `dev` explicitly (`gh pr create --base dev`) [`AGENTS.md:9-11`]().
*   **Released Branch**: `main` serves as a fast-forward release mirror. Never open pull requests or backports directly against `main` [`AGENTS.md:12-14`]().
*   **Issue Tracking**: Because PRs target `dev`, GitHub keyword auto-closure (`Fixes #N`) is inactive; resolved issues must be closed manually [`AGENTS.md:25-26`]().

### Workspace Boundaries & Architecture

| Workspace | Language / Role | Key Responsibilities |
| :--- | :--- | :--- |
| `/api` | JavaScript (CJS) | Express routing, server wiring, and HTTP request plumbing [`AGENTS.md:3-4, 78-83`]() |
| `/packages/api` | TypeScript | Core backend business logic, services, and execution orchestration [`AGENTS.md:3-4`]() |
| `/packages/data-schemas` | TypeScript | Mongoose database models, schemas, and persistence contracts [`AGENTS.md:4, 84-89`]() |
| `/packages/data-provider` | TypeScript | Shared API types, request interceptors, and Zod configuration schemas [`AGENTS.md:5`]() |
| `/client` | TS / React | Single Page Application (SPA) frontend [`AGENTS.md:5-6`]() |
| `/packages/client` | TypeScript | Shared frontend components and design system primitives [`AGENTS.md:5-6`]() |

### AI-Assisted Contribution Protocol

AI coding agents are welcomed under strict governance to protect maintainer review bandwidth [`.github/CONTRIBUTING.md:13-17`]():
1.  **Claim First**: Locate or open an issue, request assignment, and await confirmation before opening a PR [`.github/CONTRIBUTING.md:19-23`]().
2.  **Security Vulnerabilities**: Never disclose security vulnerabilities publicly via issues or PRs; use private vulnerability reporting (`SECURITY.md`) [`.github/CONTRIBUTING.md:29`]().
3.  **Prohibited Patterns**: Unannounced bulk batches, whole-file reformatting rewrites, and unverifiable claims result in immediate closure [`.github/CONTRIBUTING.md:35-43`]().

Sources: [`AGENTS.md:1-98`](), [`.github/CONTRIBUTING.md:1-82`](), [`.github/pull_request_template.md:1-100`]()

---

# Page: Admin & Operational CLI Tools

# Admin & Operational CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/cache/getLogStores.js](api/cache/getLogStores.js)
- [api/server/routes/admin/config.js](api/server/routes/admin/config.js)
- [api/server/services/Config/app.js](api/server/services/Config/app.js)
- [api/server/services/Config/loadCustomConfig.js](api/server/services/Config/loadCustomConfig.js)
- [api/server/services/Config/loadCustomConfig.spec.js](api/server/services/Config/loadCustomConfig.spec.js)
- [api/server/services/Endpoints/agents/skillDeps.js](api/server/services/Endpoints/agents/skillDeps.js)
- [api/server/services/Endpoints/agents/skillDeps.spec.js](api/server/services/Endpoints/agents/skillDeps.spec.js)
- [config/__tests__/helpers.spec.js](config/__tests__/helpers.spec.js)
- [config/__tests__/invite-user.spec.js](config/__tests__/invite-user.spec.js)
- [config/add-balance.js](config/add-balance.js)
- [config/ban-user.js](config/ban-user.js)
- [config/create-user.js](config/create-user.js)
- [config/delete-user.js](config/delete-user.js)
- [config/helpers.js](config/helpers.js)
- [config/invite-user.js](config/invite-user.js)
- [config/list-balances.js](config/list-balances.js)
- [config/set-balance.js](config/set-balance.js)
- [config/update.js](config/update.js)
- [config/user-stats.js](config/user-stats.js)
- [packages/api/src/admin/config.handler.spec.ts](packages/api/src/admin/config.handler.spec.ts)
- [packages/api/src/admin/config.ts](packages/api/src/admin/config.ts)
- [packages/api/src/admin/meta.spec.ts](packages/api/src/admin/meta.spec.ts)
- [packages/api/src/admin/meta.ts](packages/api/src/admin/meta.ts)
- [packages/api/src/admin/secrets.integration.spec.ts](packages/api/src/admin/secrets.integration.spec.ts)
- [packages/api/src/admin/secrets.spec.ts](packages/api/src/admin/secrets.spec.ts)
- [packages/api/src/admin/secrets.ts](packages/api/src/admin/secrets.ts)
- [packages/api/src/app/index.ts](packages/api/src/app/index.ts)
- [packages/api/src/app/service.spec.ts](packages/api/src/app/service.spec.ts)
- [packages/api/src/app/service.ts](packages/api/src/app/service.ts)
- [packages/api/src/cache/index.ts](packages/api/src/cache/index.ts)
- [packages/api/src/cache/lock.cache_integration.spec.ts](packages/api/src/cache/lock.cache_integration.spec.ts)
- [packages/api/src/cache/lock.spec.ts](packages/api/src/cache/lock.spec.ts)
- [packages/api/src/cache/lock.ts](packages/api/src/cache/lock.ts)
- [packages/api/src/skills/sync/github.spec.ts](packages/api/src/skills/sync/github.spec.ts)
- [packages/api/src/skills/sync/github.ts](packages/api/src/skills/sync/github.ts)
- [packages/api/src/utils/author.spec.ts](packages/api/src/utils/author.spec.ts)
- [packages/api/src/utils/author.ts](packages/api/src/utils/author.ts)
- [packages/data-schemas/src/app/resolution.spec.ts](packages/data-schemas/src/app/resolution.spec.ts)
- [packages/data-schemas/src/app/resolution.ts](packages/data-schemas/src/app/resolution.ts)
- [packages/data-schemas/src/methods/agentApiKey.ts](packages/data-schemas/src/methods/agentApiKey.ts)
- [packages/data-schemas/src/methods/agentCategory.ts](packages/data-schemas/src/methods/agentCategory.ts)
- [packages/data-schemas/src/methods/config.spec.ts](packages/data-schemas/src/methods/config.spec.ts)
- [packages/data-schemas/src/methods/config.ts](packages/data-schemas/src/methods/config.ts)
- [packages/data-schemas/src/methods/conversationTag.ts](packages/data-schemas/src/methods/conversationTag.ts)
- [packages/data-schemas/src/methods/skill.spec.ts](packages/data-schemas/src/methods/skill.spec.ts)
- [packages/data-schemas/src/methods/skill.ts](packages/data-schemas/src/methods/skill.ts)
- [packages/data-schemas/src/schema/config.ts](packages/data-schemas/src/schema/config.ts)
- [packages/data-schemas/src/types/admin.ts](packages/data-schemas/src/types/admin.ts)
- [packages/data-schemas/src/types/config.ts](packages/data-schemas/src/types/config.ts)

</details>





## Purpose and Scope
This document covers the administrative and operational command-line interface (CLI) scripts located in the `config/` directory [config/create-user.js:1-4](), as well as the backend admin configuration management services, routing, and overrides defined in `packages/api/src/admin/config.ts` [packages/api/src/admin/config.ts:1-32]() and `api/server/routes/admin/config.js`. These utilities enable system operators to perform offline database maintenance, user provisioning, ban enforcement, balance allocations, password resets, system updates, and runtime configuration overrides including Langfuse integration.

---

## 1. Operational CLI Scripts (`config/`)
The `config/` directory houses standalone Node.js operational scripts. These scripts establish a direct connection to MongoDB via a shared connection helper and utilize Mongoose models or high-level service routines to modify system state [config/create-user.js:9-10](), [config/add-balance.js:11-12]().

### User Provisioning & Management (`create-user.js`, `ban-user.js`, `list-users.js`, `invite-user.js`, `delete-user.js`)
- **`create-user.js`**: Provisions new user accounts directly in the database without requiring an active HTTP registration round-trip [config/create-user.js:9-127](). It reads command-line flags (`--email-verified=`, `--provider=`) or prompts interactively [config/create-user.js:29-78](), delegating creation to `registerUser` [config/create-user.js:110-110]().
- **`ban-user.js`**: Toggles or applies user ban statuses directly within the database records, preventing unauthorized access without manual frontend intervention.
- **`list-users.js`**: Queries and formats registered user records, roles, and verification states for administrative auditing.
- **`invite-user.js`**: Generates an invitation link for a new user, optionally assigning a role and setting an expiration date. This script leverages `AuthService.createInvite` to create the invitation token and stores it in the database.
- **`delete-user.js`**: Deletes a user account and associated data from the database.

Sources: `config/create-user.js:1-127`, `config/ban-user.js`, `config/list-users.js`, `config/invite-user.js`, `config/delete-user.js`

### Balance Management (`config/add-balance.js`, `config/set-balance.js`, `config/list-balances.js`)
These scripts manage user credit balances when balance tracking is enabled in `librechat.yaml` [config/add-balance.js:36-42](), [config/set-balance.js:35-40]().
- `add-balance.js` invokes `createTransaction` to append token credits with an `admin` context [config/add-balance.js:78-84]().
- `set-balance.js` performs an absolute overwrite on the `Balance` collection using `Balance.findOneAndUpdate` with upsert support [config/set-balance.js:85-94]().
- `list-balances.js`: Lists current balances for all users or a specific user.

Sources: `config/add-balance.js:1-103`, `config/set-balance.js:1-112`, `config/list-balances.js`

### Password Reset (`config/reset-password.js`)
The `reset-password.js` script updates user credentials offline [config/reset-password.js:29-75]().
- Prompts for an email and a validated new password using masked input handlers [config/reset-password.js:33-58]().
- Generates a `bcrypt` salt and hash [config/reset-password.js:60-61]().
- Updates the user record via data-schemas methods and invalidates active sessions [config/reset-password.js:69-94]().

Sources: `config/reset-password.js:1-108`

### Application Updater (`config/update.js`)
The `update.js` script automates repository updates, dependency pruning, and container rebuilding [config/update.js:1-137]().
- Executes Git fetches and pulls on the `main` branch [config/update.js:71-83]().
- Handles Docker container teardown, image pruning, and rebuilding (`docker compose build --no-cache`) [config/update.js:85-107]().
- For local setups, it recursively sweeps `node_modules` and runs `npm ci` [config/update.js:109-118]().

Sources: `config/update.js:1-137`

### Cache Flushing (`config/flush-cache.js`)
The `flush-cache.js` script provides a mechanism to clear various application caches.
- It leverages the `clearAllExpiredFromCache` function from `api/cache/getLogStores.js` [api/cache/getLogStores.js:166-174]() to clear expired entries from all TTL-enabled stores.
- This is particularly useful for non-Redis cache configurations, where `setInterval` is used to periodically clean up expired entries [api/cache/getLogStores.js:176-181]().
- The script can be run with an optional `--all` flag to clear all caches, regardless of expiration.

Sources: `config/flush-cache.js`, `api/cache/getLogStores.js:1-231`

---

## 2. Terminal Helper Infrastructure (`config/helpers.js`)
All CLI scripts rely on `config/helpers.js` for terminal input/output formatting and execution flow control [config/create-user.js:6](), [config/helpers.js:1-138]().

```mermaid
graph TD
    A[config/helpers.js] --> B{askQuestion(query)}
    A --> C{askSilentQuestion(query, input, destination)}
    A --> D{askMultiLineQuestion(query)}
    A --> E{deleteNodeModules(dir)}
    A --> F{silentExit(code)}
    A --> G{coloredConsole (orange, green, red, blue, purple, etc.)}
```
Sources: `config/helpers.js:1-138`

### Key Functions
- `askQuestion(query)`: Wraps `readline` to present a cyan-styled prompt and return a resolved answer string [config/helpers.js:17-29]().
- `askSilentQuestion(query, input, destination)`: Mutes output terminal streams to securely capture passwords or secrets [config/helpers.js:37-66]().
- `deleteNodeModules(dir)`: Recursively purges `node_modules` directories with built-in retry logic to mitigate transient `ENOTEMPTY`/`EBUSY` filesystem locks on macOS and Windows [config/helpers.js:106-112]().
- `silentExit(code)`: Suppresses further console logging output and terminates the process [config/helpers.js:114-117]().

Sources: `config/helpers.js:1-138`

---

## Diagram: Operational CLI Execution Architecture
The following diagram maps natural language operational tasks to the underlying code entities executed during CLI workflows, bridging natural language requirements to specific code implementations.

```mermaid
graph TD
    UserCLI["User CLI Invocation"] --> ConnectScript["config/connect.js"]
    ConnectScript --> MongoConnection["Mongoose ODM connection"]
    
    UserCLI -- "create-user" --> CreateUserScript["config/create-user.js"]
    CreateUserScript --> AuthService["AuthService.registerUser"]
    
    UserCLI -- "add-balance" --> AddBalanceScript["config/add-balance.js"]
    AddBalanceScript --> TransactionModel["models.createTransaction"]
    
    UserCLI -- "set-balance" --> SetBalanceScript["config/set-balance.js"]
    SetBalanceScript --> BalanceModel["Balance.findOneAndUpdate"]

    UserCLI -- "reset-password" --> ResetPwdScript["config/reset-password.js"]
    ResetPwdScript --> UserModel["User.updateOne"]
    
    UserCLI -- "update" --> UpdateScript["config/update.js"]
    UpdateScript --> ChildProcess["child_process.execSync"]

    UserCLI -- "flush-cache" --> FlushCacheScript["config/flush-cache.js"]
    FlushCacheScript --> ClearCacheFn["clearAllExpiredFromCache"]

    AuthService --> MongoConnection
    TransactionModel --> MongoConnection
    BalanceModel --> MongoConnection
    UserModel --> MongoConnection
    ClearCacheFn --> KeyvStores["Keyv cache stores"]
    
    subgraph "Code Entity Space"
        ConnectScript
        AuthService
        TransactionModel
        BalanceModel
        UserModel
        ChildProcess
        FlushCacheScript
        ClearCacheFn
        KeyvStores
    end
    
    subgraph "Natural Language Space"
        UserCLI
        MongoConnection
    end
```
Sources: `config/create-user.js:1-127`, `config/add-balance.js:1-103`, `config/set-balance.js:1-112`, `config/reset-password.js:1-108`, `config/update.js:1-137`, `config/connect.js`, `config/flush-cache.js`, `api/cache/getLogStores.js:1-231`

---

## 3. Admin Configuration Service & RBAC Overrides (`packages/api/src/admin/config.ts`)
In addition to CLI utilities, administrative configuration and dynamic overrides are controlled via backend services in `packages/api/src/admin/config.ts` [packages/api/src/admin/config.ts:1-32](). This module defines the core logic for managing application configuration through a robust system of overrides, revisions, and security checks.

### Configuration Resolution and Merging
The `mergeConfigOverrides` function [packages/data-schemas/src/app/resolution.ts:70-71]() is central to how LibreChat applies configuration. It takes a base configuration (typically from `librechat.yaml`) and a list of `ConfigOverrideLayer` objects [packages/data-schemas/src/app/resolution.ts:70-71](). These layers represent configuration changes from different sources (e.g., role-based, user-specific) and are applied in a defined precedence order [packages/data-schemas/src/app/resolution.ts:69-75]().

Key aspects of the merging process include:
- **Base-Only Sections**: Certain configuration sections, like `filters` and `mcpAppSandbox`, are designated as "base-only" [packages/data-schemas/src/app/resolution.ts:117-120](). This means their values can only be set in `librechat.yaml` and cannot be overridden or tombstoned by database-stored configurations [packages/data-schemas/src/app/resolution.ts:117-145]().
- **Deployment-Only Paths**: Similar to base-only sections, `DEPLOYMENT_ONLY_CONFIG_PATHS` are fields that are read at startup or directly from `librechat.yaml` and cannot be modified via overrides [packages/data-schemas/src/app/resolution.ts:139-141]().
- **Derived Paths**: The system identifies and ignores paths that are derived at runtime (e.g., `endpoints.vertex`) rather than directly written [packages/data-schemas/src/app/resolution.ts:88-91](), ensuring consistency [packages/data-schemas/src/app/resolution.ts:101-121]().
- **Array Merging**: Special rules apply to arrays, particularly for `endpoints.custom` and `modelSpecs.list`, where items are merged based on a `mergeKey` (e.g., `name` for endpoints) [packages/data-schemas/src/app/resolution.ts:38-40](). This allows for adding, updating, or removing specific items within an array.
- **Tombstones**: Configuration documents can include `tombstones`, which are paths explicitly marked for deletion. When a tombstone is encountered, the corresponding field in the merged configuration is removed [packages/data-schemas/src/app/resolution.ts:173-177]().

### Path Validation and Security Rules
- **Path Validation**: Ensures configuration override paths are well-formed strings, blocking prototype pollution attempts and unsafe segment traversal (`constructor`, `prototype`, `__*`) [packages/api/src/admin/config.ts:33-36](), [packages/api/src/admin/config.ts:185-186]().
- **Langfuse Integration Rules**: `isLangfuseHeadersFieldPath(fieldPath)` restricts Langfuse export proxy/gateway header maps, ensuring they cannot be dynamically stored unencrypted as database overrides [packages/api/src/admin/config.ts:204-206]().
- **Secret Management**: Utilizes dedicated handlers (`encryptConfigSecrets`, `redactConfigSecrets`, `preserveConfigSecrets`) to secure sensitive API keys and provider tokens stored within configuration override documents [packages/api/src/admin/config.ts:134-149](), [packages/api/src/admin/config.handler.spec.ts:126-156]().

Sources: `packages/api/src/admin/config.ts:1-213`, `packages/api/src/admin/config.handler.spec.ts:124-156`, `packages/data-schemas/src/app/resolution.ts:1-3094`, `packages/api/src/app/service.ts:1-187`

---

## 4. Admin Config & Langfuse Routes (`api/server/routes/admin/config.js`)
Administrative HTTP routes govern runtime reloads, cache flushes, and overrides.
- **Cache Flushing & Reloads**: Exposes endpoints to clear override caches (`_resetOverrideStrictCache`) and reload `librechat.yaml` configuration profiles without restarting the server instance. The `reloadConfig` handler [api/server/routes/admin/config.js]() triggers a reload of the application configuration, which can be audited via `RELOAD_AUDIT_TARGET` [packages/api/src/admin/config.ts:189-190]().
- **Langfuse & Admin Meta Routes**: Integrates routes that report admin configuration feature flags and metadata via `buildAdminConfigMeta` [packages/api/src/admin/meta.ts:82-117](), supporting secure tracking integrations.

Sources: `api/server/routes/admin/config.js`, `packages/api/src/admin/meta.ts:82-117`, `packages/api/src/admin/config.ts:189-190`

---

## Diagram: Admin Configuration Override Pipeline
This diagram illustrates the data flow for administrative configuration patch requests through validation and secret redaction filters, bridging administrative concepts to backend functions.

```mermaid
graph TD
    ClientRequest["ServerRequest (Admin API)"] --> ValidatePath["isValidFieldPath (packages/api/src/admin/config.ts)"]
    ValidatePath --> CheckLangfuse["isLangfuseHeadersFieldPath (packages/api/src/admin/config.ts)"]
    CheckLangfuse --> SecretEncryption["encryptConfigSecrets (packages/api/src/admin/secrets.ts)"]
    SecretEncryption --> UpsertOperation["upsertConfig / patchConfigFields (packages/data-schemas/src/methods/config.ts)"]
    UpsertOperation --> MongoConfigDB["MongoDB Config Collection"]
    
    subgraph "Code Entity Space"
        ValidatePath
        CheckLangfuse
        SecretEncryption
        UpsertOperation
    end
    
    subgraph "Natural Language Space"
        ClientRequest
        MongoConfigDB
    end
```
Sources: `packages/api/src/admin/config.ts:33-213`, `packages/api/src/admin/config.handler.spec.ts:1-199`, `packages/api/src/admin/secrets.ts`, `packages/data-schemas/src/methods/config.ts`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [Dockerfile.multi](Dockerfile.multi)
- [api/app/clients/BaseClient.js](api/app/clients/BaseClient.js)
- [api/app/clients/specs/BaseClient.test.js](api/app/clients/specs/BaseClient.test.js)
- [api/package.json](api/package.json)
- [api/server/controllers/agents/client.js](api/server/controllers/agents/client.js)
- [api/server/controllers/agents/client.test.js](api/server/controllers/agents/client.test.js)
- [api/server/controllers/mcp.js](api/server/controllers/mcp.js)
- [api/server/routes/__tests__/mcp.spec.js](api/server/routes/__tests__/mcp.spec.js)
- [api/server/routes/mcp.js](api/server/routes/mcp.js)
- [api/server/services/Endpoints/agents/initialize.js](api/server/services/Endpoints/agents/initialize.js)
- [api/server/services/Endpoints/agents/initialize.spec.js](api/server/services/Endpoints/agents/initialize.spec.js)
- [api/server/services/MCP.js](api/server/services/MCP.js)
- [api/server/services/MCP.spec.js](api/server/services/MCP.spec.js)
- [api/server/services/Tools/mcp.js](api/server/services/Tools/mcp.js)
- [api/server/services/Tools/mcp.spec.js](api/server/services/Tools/mcp.spec.js)
- [bun.lock](bun.lock)
- [client/jest.config.cjs](client/jest.config.cjs)
- [client/package.json](client/package.json)
- [e2e/jestSetup.js](e2e/jestSetup.js)
- [helm/librechat/Chart.yaml](helm/librechat/Chart.yaml)
- [librechat.example.yaml](librechat.example.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/api/package.json](packages/api/package.json)
- [packages/api/src/agents/__tests__/initialize.test.ts](packages/api/src/agents/__tests__/initialize.test.ts)
- [packages/api/src/agents/__tests__/run-summarization.test.ts](packages/api/src/agents/__tests__/run-summarization.test.ts)
- [packages/api/src/agents/__tests__/skills.test.ts](packages/api/src/agents/__tests__/skills.test.ts)
- [packages/api/src/agents/initialize.ts](packages/api/src/agents/initialize.ts)
- [packages/api/src/agents/run.ts](packages/api/src/agents/run.ts)
- [packages/api/src/agents/skills.ts](packages/api/src/agents/skills.ts)
- [packages/api/src/agents/tools.spec.ts](packages/api/src/agents/tools.spec.ts)
- [packages/api/src/agents/tools.ts](packages/api/src/agents/tools.ts)
- [packages/api/src/auth/domain.spec.ts](packages/api/src/auth/domain.spec.ts)
- [packages/api/src/auth/domain.ts](packages/api/src/auth/domain.ts)
- [packages/api/src/mcp/MCPConnectionFactory.ts](packages/api/src/mcp/MCPConnectionFactory.ts)
- [packages/api/src/mcp/MCPManager.ts](packages/api/src/mcp/MCPManager.ts)
- [packages/api/src/mcp/UserConnectionManager.ts](packages/api/src/mcp/UserConnectionManager.ts)
- [packages/api/src/mcp/__tests__/MCPConnection.test.ts](packages/api/src/mcp/__tests__/MCPConnection.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts](packages/api/src/mcp/__tests__/MCPConnectionAgentLifecycle.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.oauthSdk.integration.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFactory.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts](packages/api/src/mcp/__tests__/MCPConnectionFetchTools.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSSRF.test.ts)
- [packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts](packages/api/src/mcp/__tests__/MCPConnectionSseConflict.test.ts)
- [packages/api/src/mcp/__tests__/MCPManager.test.ts](packages/api/src/mcp/__tests__/MCPManager.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenExpiry.test.ts)
- [packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts](packages/api/src/mcp/__tests__/MCPOAuthTokenStorage.test.ts)
- [packages/api/src/mcp/__tests__/dbSourced.integration.test.ts](packages/api/src/mcp/__tests__/dbSourced.integration.test.ts)
- [packages/api/src/mcp/__tests__/handler.test.ts](packages/api/src/mcp/__tests__/handler.test.ts)
- [packages/api/src/mcp/authorization.spec.ts](packages/api/src/mcp/authorization.spec.ts)
- [packages/api/src/mcp/authorization.ts](packages/api/src/mcp/authorization.ts)
- [packages/api/src/mcp/catalog/recovery.spec.ts](packages/api/src/mcp/catalog/recovery.spec.ts)
- [packages/api/src/mcp/catalog/recovery.ts](packages/api/src/mcp/catalog/recovery.ts)
- [packages/api/src/mcp/connection.ts](packages/api/src/mcp/connection.ts)
- [packages/api/src/mcp/errors.ts](packages/api/src/mcp/errors.ts)
- [packages/api/src/mcp/mcpConfig.ts](packages/api/src/mcp/mcpConfig.ts)
- [packages/api/src/mcp/oauth/handler.ts](packages/api/src/mcp/oauth/handler.ts)
- [packages/api/src/mcp/oauth/tokens.ts](packages/api/src/mcp/oauth/tokens.ts)
- [packages/api/src/mcp/oauth/types.ts](packages/api/src/mcp/oauth/types.ts)
- [packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts](packages/api/src/mcp/registry/__tests__/MCPReinitRecovery.integration.test.ts)
- [packages/api/src/mcp/types/index.ts](packages/api/src/mcp/types/index.ts)
- [packages/client/package.json](packages/client/package.json)
- [packages/data-provider/package.json](packages/data-provider/package.json)
- [packages/data-provider/specs/mcp.spec.ts](packages/data-provider/specs/mcp.spec.ts)
- [packages/data-provider/src/config.spec.ts](packages/data-provider/src/config.spec.ts)
- [packages/data-provider/src/config.ts](packages/data-provider/src/config.ts)
- [packages/data-provider/src/mcp.ts](packages/data-provider/src/mcp.ts)
- [packages/data-schemas/package.json](packages/data-schemas/package.json)

</details>



## Purpose and Scope
This document serves as the technical reference glossary for LibreChat. It defines LibreChat-specific core abstractions, architectural patterns, data structures, and protocol bindings. Each entry includes its system role, implementation context, and code pointer references into the monorepo codebase.

---

## Core Entities and Execution Terms

### EModelEndpoint
An enumeration defining the recognized AI provider integrations and backend endpoints supported by LibreChat. It determines how requests are routed, normalized, and executed across model providers.
- **Code Pointer:** `[packages/data-provider/src/schemas.ts:23-33]()`, `[packages/data-provider/src/config.ts:25-31]()`
- **Supported Values:** `azureOpenAI`, `openAI`, `google`, `anthropic`, `assistants`, `azureAssistants`, `agents`, `custom`, `bedrock`.
- **Implementation Context:** Used across the API and client data layers to branch configuration validators, model token maps, and payload builders.

### GenerationJob
The core asynchronous stream execution primitive that orchestrates model turn execution, event pub/sub, tool calls, and persistence. Managed by `GenerationJobManager`, it decouples long-running LLM streaming from HTTP socket lifetimes using job stores (Redis or in-memory).
- **Code Pointer:** `[api/server/controllers/agents/client.js:43-44]()`
- **Implementation Context:** Tracks state, idempotency claims, step indexing, tool executions, and handles resumable Server-Sent Events (SSE).

### Model Spec
A configuration abstraction mapping user-facing model dropdown selections to underlying API endpoint configurations, default parameters, and overrides.
- **Code Pointer:** `[packages/data-provider/src/config.ts:66-66]()`
- **Implementation Context:** Defined via `librechat.yaml` and resolved during startup config injection to provide tenant-level or global model restriction catalogs.

Sources: `[packages/data-provider/src/schemas.ts:23-33]()`, `[api/server/controllers/agents/client.js:43-44]()`, `[packages/data-provider/src/config.ts:25-66]()`

---

## Agent & Runtime Subsystem Terms

### Agent
A specialized, no-code or configured assistant entity equipped with instructions, specific model bindings, and a collection of tools (such as file search, code execution, or MCP servers).
- **Code Pointer:** `[packages/api/package.json:68]()`, `[api/package.json:43]()`
- **Implementation Context:** Agents execute through the `@librechat/agents` graph runner, supporting subagent delegation and specialized tool execution context.

### Skill
A reusable markdown-based instruction bundle (`SKILL.md`) that can be loaded manually via commands or automatically by an agent to inject specialized domain knowledge or workflows into a turn.
- **Code Pointer:** `[api/server/controllers/agents/client.js:147-150]()`
- **Implementation Context:** Users invoke skills via the `$` popover. The backend resolves them against the user's ACL-accessible skill set and prepends them as meta-messages before the LLM execution turn.

### Steering
A mechanism to inject guidance, corrections, or follow-up intents into an active or queued generation stream without breaking conversation continuity.
- **Code Pointer:** `[api/server/controllers/agents/client.js:100-112]()`
- **Implementation Context:** Parked steer sources are consumed durably once a new turn's user message is saved.

### Compaction
The process of summarizing historical context or message branches up to a specific parent message ID to reduce token overhead while retaining conversation continuity.
- **Code Pointer:** `[api/server/controllers/agents/client.js:199-200]()`
- **Implementation Context:** Triggered via semantic index projection handlers to summarize context without generating standard user-facing replies.

### HITL (Human-in-the-Loop)
An execution policy allowing agents to pause mid-run, surface approval dialogs or clarifying questions (e.g., `ask_user_question`), and wait for user input or policy decisions before proceeding with dangerous tool calls or file mutations.
- **Code Pointer:** `[api/server/controllers/agents/client.js:58-60]()`
- **Implementation Context:** Integrates with `ApprovalLifecycle` to enforce timeouts, persist pending states, and resume graphs upon user interaction.

Sources: `[packages/api/package.json:68]()`, `[api/package.json:43]()`, `[api/server/controllers/agents/client.js:58-200]()`

---

## Integrations, Protocols & UI Terms

### MCP (Model Context Protocol)
An open standard protocol enabling AI models to securely connect to external tools and data sources. In LibreChat, MCP servers are managed via `MCPManager` and `MCPConnectionFactory` to discover tools, handle OAuth authentication, and execute remote procedures.
- **Code Pointer:** `[packages/api/package.json:72]()`, `[api/package.json:47]()`
- **Implementation Context:** Provides tool discovery, SSRF protection, tenant-isolated credential mapping, and OAuth token refresh workflows.

### Artifact
Generative UI components or documents (such as React apps, HTML pages, or Mermaid diagrams) rendered directly within the chat interface alongside traditional message streams.
- **Code Pointer:** `[client/package.json:32-108]()`
- **Implementation Context:** Parsed from model output streams via specialized content part detectors and previewed in a dedicated editor pane using Sandpack or Monaco.

### ACL Principal
An Access Control List entry representing a user, role, or user group evaluated against permission types (such as `PermissionTypes.MCP_SERVERS`) to authorize resource access.
- **Code Pointer:** `[api/server/controllers/agents/client.js:9]()`
- **Implementation Context:** Checked during request handling via access verification filters to determine operational privileges.

### Trigger Delivery
The execution dispatch tracking mechanism for scheduled runs and background MCP tool tasks, ensuring delivery records and payload policies are correctly admitted and executed.
- **Code Pointer:** `[packages/data-provider/src/config.ts:39-42]()`
- **Implementation Context:** Manages schedule admission state, read-only policies, and automated background trigger execution slots.

Sources: `[packages/api/package.json:72]()`, `[api/package.json:47]()`, `[client/package.json:32-108]()`, `[api/server/controllers/agents/client.js:9]()`, `[packages/data-provider/src/config.ts:39-42]()`

---

## Architectural Mapping Diagrams

### Natural Language to Code Entity Space: Agent Execution & Stream Lifecycle
The following diagram maps high-level agent execution concepts to their concrete TypeScript and Node.js implementation modules.

```mermaid
graph TD
  UserPrompt["User Prompt & Payload"] -->|Submits| PayloadSchema["payloadParser (api/server/controllers/agents/client.js:14)"]
  PayloadSchema -->|Triggers| GenManager["GenerationJobManager (api/server/controllers/agents/client.js:43)"]
  
  GenManager -->|Orchestrates| AgentGraph["createRun (api/server/controllers/agents/client.js:7)"]
  GenManager -->|Executes Tools| ToolService["MCPConnectionFactory (packages/api/src/mcp/MCPConnectionFactory.ts)"]
  
  ToolService -->|Connects via Protocol| MCP["MCPManager (packages/api/src/mcp/MCPManager.ts)"]
  GenManager -->|Publishes Events| JobStore["GenerationJobManager (api/server/controllers/agents/client.js:43)"]
  JobStore -->|Streams via SSE| ClientUI["Client UI (client/src/hooks/SSE/useStepHandler.ts)"]
```
Sources: `[api/server/controllers/agents/client.js:7-43]()`, `[packages/api/src/mcp/MCPConnectionFactory.ts]()`, `[packages/api/src/mcp/MCPManager.ts]()`

### Natural Language to Code Entity Space: Tool & MCP Discovery Pipeline
The following diagram maps the logical flow of discovering and authorizing MCP tools to the underlying backend services.

```mermaid
graph TD
  Request["Incoming Chat Request"] -->|Extracts User Context| MCPService["api/server/services/MCP.js"]
  MCPService -->|Evaluates Permissions| AccessCheck["checkAccess (api/server/controllers/agents/client.js:9)"]
  
  AccessCheck -->|Authorized| Registry["MCPManager.getMCPServersRegistry() (packages/api/src/mcp/MCPManager.ts)"]
  Registry -->|Spawns Connection| Factory["MCPConnectionFactory.create() (packages/api/src/mcp/MCPConnectionFactory.ts)"]
  
  Factory -->|Handles OAuth / Tokens| TokenStorage["MCPTokenStorage (packages/api/src/mcp/oauth/tokens.ts)"]
  Factory -->|Discovers Tools| ToolDiscovery["ToolDiscoveryResult (packages/api/src/mcp/types/index.ts)"]
```
Sources: `[api/server/services/MCP.js]()`, `[api/server/controllers/agents/client.js:9]()`, `[packages/api/src/mcp/MCPManager.ts]()`, `[packages/api/src/mcp/MCPConnectionFactory.ts]()`, `[packages/api/src/mcp/oauth/tokens.ts]()`, `[packages/api/src/mcp/types/index.ts]()`
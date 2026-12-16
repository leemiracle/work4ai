<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 10 Contributing to n8n · fetched 2026-11-19 -->

# Contributing to n8n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-stack/SKILL.md](.agents/skills/gh-stack/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/@n8n/db/AGENTS.md](packages/@n8n/db/AGENTS.md)
- [packages/@n8n/db/src/repositories/base-repository.ts](packages/@n8n/db/src/repositories/base-repository.ts)
- [packages/@n8n/module-cli/README.md](packages/@n8n/module-cli/README.md)
- [packages/@n8n/module-cli/package.json](packages/@n8n/module-cli/package.json)
- [packages/@n8n/module-cli/src/backend.mjs](packages/@n8n/module-cli/src/backend.mjs)
- [packages/@n8n/module-cli/src/backend.test.mjs](packages/@n8n/module-cli/src/backend.test.mjs)
- [packages/@n8n/module-cli/src/frontend.mjs](packages/@n8n/module-cli/src/frontend.mjs)
- [packages/@n8n/module-cli/src/frontend.test.mjs](packages/@n8n/module-cli/src/frontend.test.mjs)
- [packages/@n8n/module-cli/src/main.mjs](packages/@n8n/module-cli/src/main.mjs)
- [packages/@n8n/module-cli/src/templates/backend/README.md.template](packages/@n8n/module-cli/src/templates/backend/README.md.template)
- [packages/@n8n/module-cli/src/templates/backend/index.ts.template](packages/@n8n/module-cli/src/templates/backend/index.ts.template)
- [packages/@n8n/module-cli/src/templates/backend/module.test.ts.template](packages/@n8n/module-cli/src/templates/backend/module.test.ts.template)
- [packages/@n8n/module-cli/src/templates/backend/module.ts.template](packages/@n8n/module-cli/src/templates/backend/module.ts.template)
- [packages/@n8n/module-cli/src/templates/backend/oxlint.config.mts.template](packages/@n8n/module-cli/src/templates/backend/oxlint.config.mts.template)
- [packages/@n8n/module-cli/src/templates/backend/package.json.template](packages/@n8n/module-cli/src/templates/backend/package.json.template)
- [packages/@n8n/module-cli/src/templates/frontend/README.md.template](packages/@n8n/module-cli/src/templates/frontend/README.md.template)
- [packages/@n8n/module-cli/src/templates/frontend/design-system-icons.test.ts.template](packages/@n8n/module-cli/src/templates/frontend/design-system-icons.test.ts.template)
- [packages/@n8n/module-cli/src/templates/frontend/package.json.template](packages/@n8n/module-cli/src/templates/frontend/package.json.template)
- [packages/@n8n/module-cli/src/templates/frontend/setup.ts.template](packages/@n8n/module-cli/src/templates/frontend/setup.ts.template)
- [packages/@n8n/module-cli/src/templates/frontend/stylelint.config.mjs.template](packages/@n8n/module-cli/src/templates/frontend/stylelint.config.mjs.template)
- [packages/@n8n/module-cli/src/templates/frontend/vite.config.ts.template](packages/@n8n/module-cli/src/templates/frontend/vite.config.ts.template)
- [packages/cli/AGENTS.md](packages/cli/AGENTS.md)
- [packages/cli/src/modules/inbound-auth-core/__tests__/trusted-source.gate.test.ts](packages/cli/src/modules/inbound-auth-core/__tests__/trusted-source.gate.test.ts)
- [packages/cli/src/modules/inbound-auth-core/trusted-source.gate.ts](packages/cli/src/modules/inbound-auth-core/trusted-source.gate.ts)
- [packages/frontend/AGENTS.md](packages/frontend/AGENTS.md)
- [packages/frontend/editor-ui/src/app/constants/durations.ts](packages/frontend/editor-ui/src/app/constants/durations.ts)
- [packages/frontend/editor-ui/src/app/stores/pushConnection.store.test.ts](packages/frontend/editor-ui/src/app/stores/pushConnection.store.test.ts)
- [packages/frontend/editor-ui/src/app/stores/pushConnection.store.ts](packages/frontend/editor-ui/src/app/stores/pushConnection.store.ts)
- [scripts/backend-module/backend-module-guide.md](scripts/backend-module/backend-module-guide.md)

</details>



This page serves as the entry point for engineers contributing to n8n [CONTRIBUTING.md:1](). n8n is a workflow automation platform built with TypeScript, structured as a modular monorepo managed via `pnpm` workspaces [AGENTS.md:7-8](). 

This document outlines the high-level contribution workflow, project organization, and development principles. For detailed setup instructions, see [Development Environment Setup](#10.1). For architectural standards and design patterns, see [Architecture Patterns and Best Practices](#10.2).

---

## Monorepo Overview and Package Structure

The n8n repository houses core execution engines, command-line interfaces, over 500 built-in nodes, the Vue 3 frontend, and specialized AI modules in a single codebase [CONTRIBUTING.md:49-65](). 

### Package Dependency Flow and Code Entity Mapping

The architecture separates conceptual system domains ("Natural Language Space") from concrete implementation packages and files ("Code Entity Space"). Foundational types reside in `n8n-workflow`, execution logic in `n8n-core`, and server coordination in `n8n-cli`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        WorkflowEngine["Workflow Engine"]
        DIContainer["Dependency Injection"]
        ServerCore["Server & CLI Orchestration"]
        NodeSystem["Node Integrations"]
        FrontendUI["Frontend Workspace"]
    end

    subgraph "Code Entity Space"
        WFlowPkg["n8n-workflow<br/>(packages/workflow)"]
        CorePkg["n8n-core<br/>(packages/core)"]
        CLIPkg["n8n-cli<br/>(packages/cli)"]
        NodesPkg["nodes-base<br/>(packages/nodes-base)"]
        FrontendPkg["editor-ui<br/>(packages/frontend/editor-ui)"]
    end

    WorkflowEngine --> WFlowPkg
    DIContainer --> CorePkg
    ServerCore --> CLIPkg
    NodeSystem --> NodesPkg
    FrontendUI --> FrontendPkg

    WFlowPkg --> CorePkg
    CorePkg --> CLIPkg
    CLIPkg --> NodesPkg
```

**Key Packages:**
- `n8n-workflow` (`/packages/workflow`): Shared data structures, interfaces, and graph utilities [CONTRIBUTING.md:64-65]().
- `n8n-core` (`/packages/core`): Workflow execution engine, active webhooks, and core services [CONTRIBUTING.md:56-59]().
- `n8n-cli` (`/packages/cli`): Backend server runner, REST API controllers, and database migrations [CONTRIBUTING.md:55]().
- `nodes-base` (`/packages/nodes-base`): Standard node implementations [CONTRIBUTING.md:63]().
- `editor-ui` (`/packages/frontend/editor-ui`): Vue 3 workflow editor and administration frontend [CONTRIBUTING.md:61]().

Sources: [CONTRIBUTING.md:49-65](), [AGENTS.md:7-8]()

---

## 10.1 Development Environment Setup

Setting up a local environment requires Node.js 24+, `pnpm` (pinned in `packageManager`), and standard build essentials [CONTRIBUTING.md:80-92](). Developers can utilize containerized workflows via DevContainers or boostrap environments rapidly using automated setup scripts [CONTRIBUTING.md:72]().

For a complete guide covering prerequisites, workspace installation, DevContainers, VS Code configurations, local dev commands, and `.agents/skills` tooling, see **[Development Environment Setup](#10.1)**.

Sources: [CONTRIBUTING.md:72-101](), [AGENTS.md:87-102]()

---

## 10.2 Architecture Patterns and Best Practices

The codebase enforces strict modular boundaries, dependency injection via `inversify` (`@n8n/di`), explicit service layers, and repository patterns that insulate business logic from ORM implementation details [packages/cli/AGENTS.md:6-48](). Code quality is guarded by custom ESLint rules, automated lint pipelines, and backend module boundaries [packages/cli/AGENTS.md:19-26]().

For detailed guidelines on dependency injection, the repository pattern, TypeORM boundaries, transaction runners, backend modules, and lint configurations, see **[Architecture Patterns and Best Practices](#10.2)**.

Sources: [packages/cli/AGENTS.md:6-50](), [scripts/backend-module/backend-module-guide.md:1-54]()

---


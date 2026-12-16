<!-- source: DeepWiki mcp.deepwiki.com · repo medusajs/medusa · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cache-deps/action.yml](.github/actions/cache-deps/action.yml)
- [.github/actions/setup-server/action.yml](.github/actions/setup-server/action.yml)
- [.github/workflows/action.yml](.github/workflows/action.yml)
- [.github/workflows/oas-test.yml](.github/workflows/oas-test.yml)
- [.gitignore](.gitignore)
- [.yarn/plugins/@yarnpkg/plugin-workspace-tools.cjs](.yarn/plugins/@yarnpkg/plugin-workspace-tools.cjs)
- [.yarnrc.yml](.yarnrc.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [define_jest_config.js](define_jest_config.js)
- [integration-tests/README.md](integration-tests/README.md)
- [integration-tests/http/jest.config.js](integration-tests/http/jest.config.js)
- [integration-tests/http/package.json](integration-tests/http/package.json)
- [integration-tests/jest.config.js](integration-tests/jest.config.js)
- [integration-tests/modules/jest.config.js](integration-tests/modules/jest.config.js)
- [integration-tests/modules/package.json](integration-tests/modules/package.json)
- [integration-tests/package.json](integration-tests/package.json)
- [integration-tests/setup-env.js](integration-tests/setup-env.js)
- [integration-tests/setup.js](integration-tests/setup.js)
- [package.json](package.json)
- [packages/admin/admin-bundler/package.json](packages/admin/admin-bundler/package.json)
- [packages/admin/admin-vite-plugin/package.json](packages/admin/admin-vite-plugin/package.json)
- [packages/admin/dashboard/LICENSE](packages/admin/dashboard/LICENSE)
- [packages/admin/dashboard/package.json](packages/admin/dashboard/package.json)
- [packages/cli/create-medusa-app/package.json](packages/cli/create-medusa-app/package.json)
- [packages/cli/medusa-cli/package.json](packages/cli/medusa-cli/package.json)
- [packages/core/core-flows/LICENSE](packages/core/core-flows/LICENSE)
- [packages/core/core-flows/package.json](packages/core/core-flows/package.json)
- [packages/core/framework/LICENSE](packages/core/framework/LICENSE)
- [packages/core/framework/package.json](packages/core/framework/package.json)
- [packages/core/js-sdk/LICENSE](packages/core/js-sdk/LICENSE)
- [packages/core/js-sdk/package.json](packages/core/js-sdk/package.json)
- [packages/core/modules-sdk/package.json](packages/core/modules-sdk/package.json)
- [packages/core/orchestration/package.json](packages/core/orchestration/package.json)
- [packages/core/types/package.json](packages/core/types/package.json)
- [packages/core/utils/package.json](packages/core/utils/package.json)
- [packages/core/workflows-sdk/package.json](packages/core/workflows-sdk/package.json)
- [packages/deps/package.json](packages/deps/package.json)
- [packages/medusa-test-utils/package.json](packages/medusa-test-utils/package.json)
- [packages/medusa/CHANGELOG.md](packages/medusa/CHANGELOG.md)
- [packages/medusa/README.md](packages/medusa/README.md)
- [packages/medusa/package.json](packages/medusa/package.json)
- [packages/modules/event-bus-redis/README.md](packages/modules/event-bus-redis/README.md)
- [packages/plugins/draft-order/package.json](packages/plugins/draft-order/package.json)
- [packages/plugins/loyalty/package.json](packages/plugins/loyalty/package.json)
- [turbo.json](turbo.json)
- [www/apps/api-reference/README.md](www/apps/api-reference/README.md)
- [www/vale/styles/docs/Npm2Yarn.yml](www/vale/styles/docs/Npm2Yarn.yml)
- [www/vale/styles/docs/NpmCommands.yml](www/vale/styles/docs/NpmCommands.yml)
- [www/vale/styles/docs/NpmGlobal.yml](www/vale/styles/docs/NpmGlobal.yml)
- [yarn.lock](yarn.lock)

</details>



Medusa is a modular, composable commerce platform built with Node.js and TypeScript. It offers a collection of commerce primitives alongside a framework designed for building customized commerce applications without reinventing core commerce logic.

This repository is structured as a Yarn workspaces monorepo, combining core backend services, commerce modules, workflows, admin dashboard, integration tests, and documentation sites under one roof.

For further in-depth information, please refer to the linked child pages:

- **Repository Structure**: Details the organization of the monorepo, including important directories like `packages/`, `www/`, and workspace tooling. See [Repository Structure](#1.1).
- **Key Concepts and Terminology**: Defines core architectural components such as Modules, Workflows, Steps, Module Links, Providers, and patterns underlying the platform. See [Key Concepts and Terminology](#1.2).
- **Core Framework**: Overview of the foundational capabilities provided by `@medusajs/framework`. See [Core Framework](#2).
- **Commerce Modules**: Description of the built-in e-commerce domain modules such as product catalog, cart, order management, payment, and promotion systems. See [Commerce Modules](#4).

---

## What is Medusa

Medusa is a **composable commerce platform** that delivers modular building blocks for digital commerce applications. Instead of a monolithic architecture, Medusa provides distinct, independently deployable components that interoperate:

1.  **Backend Application**  
    A Node.js/Express HTTP server exposing RESTful APIs. This is the core Medusa backend, implemented in [packages/medusa/package.json](packages/medusa/package.json:2-151) as the main package.

2.  **Admin Dashboard**  
    A React-based administrative UI built on Vite and a custom design system, located in [packages/admin/dashboard/package.json](packages/admin/dashboard/package.json:2-119).

3.  **Commerce Modules**  
    Independent packages, such as `@medusajs/product`, `@medusajs/cart`, and `@medusajs/order`, each encapsulating domain-specific logic and data models. Examples are defined in [packages/medusa/package.json](packages/medusa/package.json:70-106).

4.  **Workflow Engine**  
    Orchestration framework for complex, multi-step business processes that require transaction consistency and compensation strategies. Implementations include Redis and In-Memory engines as part of core flows ([packages/medusa/package.json:108-109]()).

5.  **Framework Core**  
    Provides the dependency injection container, module loading infrastructure, data modeling language (DML), and orchestration utilities, primarily through `@medusajs/framework` ([packages/core/framework/package.json](packages/core/framework/package.json:1-117)).

These components are integrated into a single monorepo managed by Yarn Workspaces and Turbo for build orchestration.

Sources: [packages/medusa/package.json:1-151](), [packages/admin/dashboard/package.json:1-119](), [README.md:43-48](), [package.json:4-21](), [packages/core/framework/package.json:1-117]()

---

## Platform Architecture

This diagram maps key system components in the natural language space to their respective code entity packages and constructs, providing a clear relationship between architectural features and code organization.

### Code Entity Mapping: Backend to Infrastructure

```mermaid
graph TB
  subgraph "HTTP API Layer [packages/medusa/dist/api]"
    AdminAPI["Admin Routes\n(/admin/*)"]
    StoreAPI["Store Routes\n(/store/*)"]
  end

  subgraph "Workflow Orchestration [packages/core/core-flows]"
    Workflow["createWorkflow()"]
    Step["createStep()"]
    Orchestrator["TransactionOrchestrator"]
  end

  subgraph "Commerce Modules [packages/modules/*]"
    ProductMod["@medusajs/product\nProductModuleService"]
    CartMod["@medusajs/cart\nCartModuleService"]
    OrderMod["@medusajs/order\nOrderModuleService"]
  end

  subgraph "Framework Core [packages/core/framework]"
    Container["MedusaContainer\nDependency Injection"]
    DML["Data Model Language\nmodel.define()"]
    Linker["Link Module\ndefineLink()"]
  end

  subgraph "External Systems"
    Postgres[("PostgreSQL\nMikroORM ORM")]
    RedisDB[("Redis\nBullMQ / Cache")]
  end

  AdminAPI -->|Invoke| Container
  StoreAPI -->|Invoke| Container
  Container --> Workflow
  Workflow --> Step
  Step --> ProductMod
  Step --> CartMod
  Step --> OrderMod
  ProductMod --> Postgres
  OrderMod --> Postgres
  CartMod --> Postgres
  RedisDB --> Orchestrator
  Workflow -->|Persistence| RedisDB
```

### Architectural Patterns Summary

| Pattern                  | Description                                         | Code/Package Example                           |
|--------------------------|-----------------------------------------------------|-----------------------------------------------|
| **Modularity**           | Separate commerce concerns encapsulated in modules | `@medusajs/product`, `@medusajs/cart` in `packages/modules/` |
| **Workflow Orchestration** | Multi-step transactional business logic           | `createWorkflow()`, `createStep()`, `TransactionOrchestrator` in `@medusajs/core-flows` |
| **Module Links**         | Decoupled cross-module relationships                | `defineLink()` in `@medusajs/link-modules`   |
| **Data Modeling Language (DML)** | Define entities and relationships declaratively | `model.define()` in framework core            |
| **Dependency Injection** | Container pattern for service/module orchestration | `MedusaContainer` in `@medusajs/framework`   |

Sources: [packages/medusa/package.json:54-121](), [package.json:4-21](), [packages/core/framework/package.json:16-53](), [README.md:43-48]()

---

## Repository Structure

The Medusa repository is a monorepo orchestrated with Yarn Workspaces and Turbo ([package.json:4-22]()). It organizes source code, tests, and documentation in distinct directories:

| Category         | Key Location                 | Description                                                                           |
|------------------|------------------------------|---------------------------------------------------------------------------------------|
| **Core Application** | [packages/medusa/](packages/medusa/package.json) | Backend HTTP server, API handlers, core commerce flows, and module integrations.         |
| **Framework**       | [packages/core/framework/](packages/core/framework/package.json) | Foundational framework components supporting modules, orchestration, dependency injection, and data modeling. |
| **Commerce Modules**| [packages/modules/](packages/medusa/package.json:70-107) | Individual, domain-focused commerce packages like product, cart, order, payment, and pricing. |
| **Admin Dashboard** | [packages/admin/dashboard/](packages/admin/dashboard/package.json) | React-based Admin UI built with Vite and the Medusa UI design system.                   |
| **Integration Tests** | [integration-tests/](integration-tests/package.json) | Automated tests split by API, HTTP, and modules functionality.                        |
| **Documentation**   | [www/](www/)                | Multiple Next.js apps serving docs: Book, Resources, API Reference, Cloud, UI, and User Guide. |

Additionally, the repository contains specialized directories such as:

- `.claude/`: AI agent skills for intelligent assistance workflows.
- `scripts/`: CI/CD helpers and automation scripts.
- `.changeset/`: Release versioning and change management.
- `.yarn/`: Yarn plugin and configuration files.

For a comprehensive overview, see [Repository Structure](#1.1).

Sources: [package.json:4-22](), [packages/medusa/package.json:1-151](), [packages/admin/dashboard/package.json:1-119]()

---

## Commerce Modules

Medusa is designed around standalone commerce modules that encapsulate business logic for distinct domains. This modular approach enables extensibility and replacement of functionality as needed.

| Module Domain          | Package Name             | Description                                            |
|-----------------------|--------------------------|--------------------------------------------------------|
| Product Catalog       | `@medusajs/product`       | Product variants, collections, categories.             |
| Cart & Checkout       | `@medusajs/cart`          | Cart handling, item management, and checkout steps.    |
| Order Management      | `@medusajs/order`         | Order lifecycle, versioning, returns, claims.          |
| Payment Processing    | `@medusajs/payment`       | Payment collections, sessions, providers (e.g., Stripe). |
| Pricing & Taxation    | `@medusajs/pricing`       | Price rules, price lists, tax providers, calculation.  |
| Promotions & Campaigns| `@medusajs/promotion`     | Promotion definitions, campaign budgets, application rules. |
| Authentication & Users| `@medusajs/auth` and others | User auth, MFA, roles, and access control.                |

Each module follows the architecture defined by the core framework (see [Key Concepts and Terminology](#1.2)) and can integrate seamlessly into workflows and API routes.

Sources: [packages/medusa/package.json:70-107](), [README.md:43-48]()

---

## Workflow Orchestration

Medusa leverages a workflow engine to implement reliable, long-running business processes. Workflows consist of discrete steps with compensation methods for rollback on failure, providing consistency and fault tolerance in distributed scenarios.

- Workflows and steps are created using APIs like `createWorkflow()` and `createStep()` found in the core flows ([packages/medusa/package.json:14]()).
- Execution is managed by the `TransactionOrchestrator`, with support for Redis and in-memory state storage.
- Features include retries, transactional checkpoints, hooks for extensibility, and integration with module services.

This framework is critical for complex multi-step operations such as checkout, payment capture, and order fulfillment.

Sources: [packages/medusa/package.json:14,108-109](), [packages/core/framework/package.json:35-37]()

---

## Documentation and AI Integration

The Medusa project embraces modern documentation practices and AI-assistance:

- Provides AI-optimized documentation artifacts (`llms.txt`, `llms-full.txt`) to facilitate Large Language Models (LLMs) in understanding the codebase ([packages/medusa/package.json:41-42]()).
- Includes `.claude/` directory containing agentic skills for AI tools to assist with PR review, issue triage, and doc generation.
- Integrates a Model Context Protocol (MCP) server to serve knowledge context efficiently for AI systems ([packages/medusa/package.json:43]()).

This setup enhances developer onboarding, knowledge sharing, and automates routine documentation tasks.

Sources: [packages/medusa/package.json:40-43]()

---

## Next Steps

For detailed technical exploration of the Medusa codebase, refer to these child pages:

- [Repository Structure](#1.1) — Organization of the monorepo, packages, tooling, and folder layout.
- [Key Concepts and Terminology](#1.2) — Core architectural concepts and domain terminology.
- [Core Framework](#2) — The foundation of modules, workflows, and infrastructure.
- [Application Development](#3) — Guidance on building custom Medusa applications.
- [Commerce Modules](#4) — Deep dive into built-in commerce modules and features.

Sources: [README.md:43-48](), [packages/medusa/package.json:1-152]()

---


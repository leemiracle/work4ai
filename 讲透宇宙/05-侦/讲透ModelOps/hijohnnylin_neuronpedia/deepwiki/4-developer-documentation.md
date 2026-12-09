<!-- source: DeepWiki mcp.deepwiki.com · repo hijohnnylin/neuronpedia · page 4 Developer Documentation · fetched 2026-11-28 -->

# Developer Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/webapp/.npmrc](apps/webapp/.npmrc)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/package-lock.json](apps/webapp/package-lock.json)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/prisma/generated/zod/index.ts](apps/webapp/prisma/generated/zod/index.ts)
- [apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql](apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql)
- [apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql](apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql)
- [apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql](apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql)
- [apps/webapp/prisma/schema.prisma](apps/webapp/prisma/schema.prisma)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



This documentation provides essential information for developers who want to contribute to or extend Neuronpedia. It covers development environment setup, coding standards, testing procedures, and an overview of the codebase architecture from a developer's perspective. For specific API details, see [API Reference](#4.1). For deployment instructions, see [Deployment](#4.3).

## Development Environment Overview

Neuronpedia is a monorepo consisting of a Next.js web application and several supporting services. The system relies on a PostgreSQL database with the `pgvector` extension for storing activations, explanations, and semantic embeddings.

### Core System Entity Mapping

The following diagram bridges the high-level system components to their primary code entry points and data storage entities.

```mermaid
graph TD
    subgraph "Web Layer"
        WebApp["webapp (Next.js)"]
        Nav["NavBarButtons\n[apps/webapp/components/nav/navbar-buttons.tsx]()"]
    end

    subgraph "Logic & Schema"
        Prisma["Prisma Client\n[apps/webapp/prisma/schema.prisma]()"]
        Zod["Zod Schemas\n[apps/webapp/prisma/generated/zod/index.ts]()"]
    end

    subgraph "Data Store"
        DB[("PostgreSQL\n(pgvector)")]
        UserT["User Table"]
        ModelT["Model Table"]
        SourceT["Source Table"]
    end
    
    WebApp --> Nav
    WebApp --> Prisma
    Prisma --> Zod
    Prisma --> DB
    DB --- UserT
    DB --- ModelT
    DB --- SourceT
```

Sources: [apps/webapp/prisma/schema.prisma:1-25](), [apps/webapp/components/nav/navbar-buttons.tsx:23-40](), [apps/webapp/prisma/generated/zod/index.ts:1-65]()

## Repository Structure

Neuronpedia uses a standard monorepo structure where the web application acts as the primary orchestrator.

```mermaid
graph TD
    repo["neuronpedia (root)"]
    apps["apps/"]
    
    repo --> apps
    repo --> Makefile["Makefile (Root orchestrator)"]
    repo --> README["README.md (Setup Guide)"]
    
    apps --> webapp["webapp/ (Next.js frontend + API)"]
    apps --> inference["inference/ (Model activations & steering)"]
    apps --> autointerp["autointerp/ (LLM-based explanations)"]
    
    webapp --> prisma["prisma/ (Schema & Migrations)"]
    webapp --> components["components/ (React UI)"]
    webapp --> app["app/ (Next.js App Router)"]
```

Sources: [README.md:36-42](), [apps/webapp/package.json:1-10]()

## Development Setup

### Prerequisites

- **Node.js**: Version 18+ (managed via `nvm` recommended)
- **Docker**: For running the database and production-like environments
- **Make**: Used for standardizing commands across the repository

### Local Development Commands

The `webapp` is the central hub for development. It uses `prisma` for database management and `next` for the frontend.

| Task | Command | File Reference |
|---------|---------------|-------------|
| Install Dependencies | `make webapp-localhost-install` | [README.md:114-119]() |
| Run Dev Server | `npm run dev:localhost` | [apps/webapp/package.json:7]() |
| Generate DB Client | `npx prisma generate` | [apps/webapp/package.json:6]() |
| Push DB Schema | `npx prisma db push` | [apps/webapp/package.json:17]() |
| Run Unit Tests | `npm run test:vitest` | [apps/webapp/package.json:25]() |
| Run E2E Tests | `npm run test:playwright` | [apps/webapp/package.json:26]() |

Sources: [apps/webapp/package.json:5-32](), [README.md:82-89]()

## Service Architecture for Developers

### Database Schema Entity Mapping

Developers interacting with the data layer should refer to the `Prisma` schema. The system uses specific models to represent the mechanistic interpretability domain.

```mermaid
classDiagram
    class User {
        String name
        Boolean admin
        secrets UserSecret[]
    }
    class Model {
        String id
        String displayName
        layers Int
    }
    class Source {
        String id
        String modelId
        String hfRepoId
    }
    class Neuron {
        String modelId
        Int layer
        Int index
        vector Float[]
    }
    User "1" -- "*" Source : creates
    Model "1" -- "*" Source : has
    Source "1" -- "*" Neuron : contains
```

Sources: [apps/webapp/prisma/schema.prisma:81-143](), [apps/webapp/prisma/schema.prisma:248-268](), [apps/webapp/prisma/schema.prisma:315-343]()

### Webapp Architecture

The web application handles both the user interface and the primary API gateway. It utilizes:
- **Next.js App Router**: For page routing and server actions.
- **Tailwind CSS**: For styling, with custom plugins for animations and typography.
- **Radix UI**: For accessible primitive components.
- **Zod**: For runtime type validation and schema synchronization with Prisma.

Sources: [apps/webapp/package.json:37-155](), [apps/webapp/prisma/schema.prisma:7-13]()

## Development Workflow

### Code Quality and Standards
- **Linting**: Handled by `eslint` and `typescript-eslint`.
- **Formatting**: Enforced via `prettier` with plugins for Tailwind and import organization.
- **AI-Assisted Coding**: The repository includes `.cursorrules` to support AI agent development workflows.

Sources: [apps/webapp/package.json:28-31](), [CONTRIBUTING.md:34-38]()

### Testing
Neuronpedia maintains high reliability through a tiered testing strategy:
- **Unit/Component Tests**: Using `Vitest` and `React Testing Library`.
- **End-to-End (E2E) Tests**: Using `Playwright` to verify critical user journeys (e.g., Gemma Scope exploration).
- **Integration Tests**: Verification of API communication between the webapp and inference services.

For details, see [Testing](#4.2).

Sources: [apps/webapp/package.json:25-27](), [apps/webapp/tests-playwright/production/gemmascope.test.ts:1-7]()

## References

For more detailed information, refer to the following child documentation pages:

- [API Reference](#4.1) — Detailed API documentation for webapp, inference, and autointerp services.
- [Testing](#4.2) — Complete guide to Vitest and Playwright testing suites.
- [Deployment](#4.3) — Docker, Kubernetes, and data pipeline configurations.
- [Contributing Guide](#4.4) — Guidelines for PRs, code style, and monorepo structure.

Sources: [README.md:45](), [CONTRIBUTING.md:1-42]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.husky/pre-commit](.husky/pre-commit)
- [.vscode/extensions.json](.vscode/extensions.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [agents/README.md](agents/README.md)
- [agents/commands.md](agents/commands.md)
- [agents/knowledge-base.md](agents/knowledge-base.md)
- [agents/rules/_sections.md](agents/rules/_sections.md)
- [agents/rules/architecture-features-modules.md](agents/rules/architecture-features-modules.md)
- [agents/rules/architecture-page-level-auth.md](agents/rules/architecture-page-level-auth.md)
- [agents/rules/data-prefer-select-over-include.md](agents/rules/data-prefer-select-over-include.md)
- [agents/rules/patterns-trigger-dev.md](agents/rules/patterns-trigger-dev.md)
- [agents/rules/performance-dayjs-usage.md](agents/rules/performance-dayjs-usage.md)
- [agents/rules/quality-avoid-barrel-imports.md](agents/rules/quality-avoid-barrel-imports.md)
- [agents/rules/quality-code-comments.md](agents/rules/quality-code-comments.md)
- [apps/api/v2/package.json](apps/api/v2/package.json)
- [apps/api/v2/trigger.version.ts](apps/api/v2/trigger.version.ts)
- [apps/api/v2/tsconfig.json](apps/api/v2/tsconfig.json)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/trigger.version.ts](apps/web/trigger.version.ts)
- [example-apps/credential-sync/README.md](example-apps/credential-sync/README.md)
- [example-apps/credential-sync/package.json](example-apps/credential-sync/package.json)
- [package.json](package.json)
- [packages/app-store-cli/README.md](packages/app-store-cli/README.md)
- [packages/app-store/CONTRIBUTING.md](packages/app-store/CONTRIBUTING.md)
- [packages/app-store/pipedrive-crm/DESCRIPTION.md](packages/app-store/pipedrive-crm/DESCRIPTION.md)
- [packages/app-store/pipedrive-crm/README.md](packages/app-store/pipedrive-crm/README.md)
- [packages/embeds/embed-core/package.json](packages/embeds/embed-core/package.json)
- [packages/embeds/embed-react/package.json](packages/embeds/embed-react/package.json)
- [packages/embeds/embed-snippet/package.json](packages/embeds/embed-snippet/package.json)
- [packages/platform/atoms/CHANGELOG.md](packages/platform/atoms/CHANGELOG.md)
- [packages/platform/atoms/package.json](packages/platform/atoms/package.json)
- [packages/platform/examples/base/package.json](packages/platform/examples/base/package.json)
- [packages/platform/libraries/index.ts](packages/platform/libraries/index.ts)
- [packages/platform/libraries/package.json](packages/platform/libraries/package.json)
- [packages/platform/libraries/vite.config.js](packages/platform/libraries/vite.config.js)
- [vitest.config.mts](vitest.config.mts)
- [yarn.lock](yarn.lock)

</details>



Cal.diy is a community-driven, fully open-source scheduling platform. It is a fork of Cal.com, with all enterprise and commercial features removed, and is licensed under the MIT license [README.md:44-46](). This wiki provides a comprehensive guide to understanding, setting up, and contributing to the Cal.diy codebase.

## What is Cal.diy?

Cal.diy is designed for individuals and self-hosters who desire complete control over their scheduling infrastructure without commercial dependencies [README.md:46-47](). Unlike the commercial Cal.com, it requires no license key, has no proprietary "Enterprise Edition" features (such as Teams, Organizations, or SSO), and is 100% open source [README.md:48-53]().

It is built with a modern tech stack including:
*   **Next.js** for the web application [README.md:59]().
*   **tRPC** for type-safe API communication [README.md:60]().
*   **Prisma.io** as the ORM [README.md:63]().
*   **Tailwind CSS** for styling [README.md:62]().
*   **NestJS** for the Platform API (v2) [apps/api/v2/package.json:4-9]().

Sources:
- [README.md:44-63]()
- [apps/api/v2/package.json:4-9]()

## Monorepo Structure

The Cal.diy project is organized as a monorepo, utilizing **Yarn Workspaces** and **Turborepo** for efficient management of multiple interdependent packages [package.json:5-16]().

### Codebase Organization
*   **`apps/web`**: The main Next.js application, containing the booking pages and user dashboard [apps/web/package.json:2-3]().
*   **`apps/api/v2`**: The NestJS-based Platform API v2, providing a RESTful interface for headless scheduling [apps/api/v2/package.json:2-3]().
*   **`packages/prisma`**: The single source of truth for the database schema (`schema.prisma`) and migrations [package.json:65]().
*   **`packages/trpc`**: The tRPC API layer, with routers located in `server/routers/` [AGENTS.md:118]().
*   **`packages/features`**: Houses core business logic and feature-specific modules (e.g., bookings, calendars, webhooks) [AGENTS.md:120]().
*   **`packages/app-store`**: Manages third-party integrations (Google Calendar, Zoom, Stripe, etc.) [package.json:11]().
*   **`packages/platform/atoms`**: Customizable UI components ("Atoms") for integrating scheduling into other products [packages/platform/atoms/package.json:2-5]().

Sources:
- [package.json:5-16]()
- [apps/web/package.json:2-3]()
- [apps/api/v2/package.json:2-3]()
- [AGENTS.md:116-121]()

### Code Entity Mapping
This diagram maps high-level system components to their corresponding entities in the code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DB["Database Schema"]
        API["Web API (tRPC)"]
        REST["Platform API (REST)"]
        UI["UI Components"]
        CORE["Business Logic"]
    end

    subgraph "Code Entity Space"
        DB_CODE["packages/prisma/schema.prisma"]
        API_CODE["packages/trpc/server/routers/"]
        REST_CODE["apps/api/v2/src/"]
        UI_CODE["packages/ui/components/"]
        CORE_CODE["packages/features/"]
    end

    DB --- DB_CODE
    API --- API_CODE
    REST --- REST_CODE
    UI --- UI_CODE
    CORE --- CORE_CODE
```
Sources:
- [AGENTS.md:116-121]()
- [package.json:5-16]()

## Key Applications and Technologies

Cal.diy leverages specific frameworks and libraries to maintain a high-performance scheduling engine.

### System Architecture
The following diagram illustrates how requests flow from the user through the various layers of the monorepo.

```mermaid
graph TD
    subgraph "Frontend Layer"
        "User" -->|"Interacts"| WEB["@calcom/web (Next.js)"]
        "User" -->|"Embeds"| ATOMS["@calcom/atoms (React Components)"]
    end

    subgraph "API Layer"
        WEB -->|"Query/Mutation"| TRPC["@calcom/trpc (tRPC Router)"]
        ExternalApp["External App"] -->|"REST Request"| APIV2["@calcom/api-v2 (NestJS)"]
    end

    subgraph "Logic & Data Layer"
        TRPC -->|"Calls"| FEATURES["@calcom/features (Services)"]
        APIV2 -->|"Calls"| FEATURES
        FEATURES -->|"Uses"| LIB["@calcom/lib (Utilities)"]
        FEATURES -->|"Data Access"| PRISMA["@calcom/prisma (Prisma Client)"]
        PRISMA -->|"SQL"| DB[("PostgreSQL")]
    end

    subgraph "Integration Layer"
        FEATURES -->|"Sync"| APPSTORE["@calcom/app-store (Integrations)"]
    end
```
Sources:
- [AGENTS.md:134-142]()
- [package.json:5-16]()
- [packages/platform/libraries/index.ts:1-11]()

### Core Technologies
*   **Data Access**: Prisma ORM is the primary tool for database interaction. Developers are encouraged to use `select` rather than `include` for performance and security [AGENTS.md:7, 160-173]().
*   **Authentication**: Built on `next-auth`, supporting various providers and custom credential logic [apps/web/package.json:111]().
*   **Task Management**: An internal `Tasker` system handles background jobs, with an option for async execution via `ENABLE_ASYNC_TASKER` [packages/platform/libraries/index.ts:50, 107-108]().

Sources:
- [AGENTS.md:7, 160-173]()
- [apps/web/package.json:111]()
- [packages/platform/libraries/index.ts:50, 107-108]()

## Navigating the Wiki

This wiki is designed to guide you from initial setup to deep architectural understanding.

*   **[Getting Started & Local Development](#1.1)**: Step-by-step guide for setting up the development environment, including prerequisites, the `yarn dx` Docker-based quickstart, and environment variables.
*   **[Monorepo Architecture & Build System](#1.2)**: Detailed explanation of the Yarn Workspaces + Turborepo layout, key workspace packages, and the build pipeline.
*   **[Contributing Guidelines & Code Standards](#1.3)**: Essential reading for contributors, covering PR size limits, coding rules (Repository pattern, thin controllers), and AI-assisted development guidelines.

Sources:
- [README.md:68-155]()
- [CONTRIBUTING.md:1-59]()
- [AGENTS.md:1-54]()

---


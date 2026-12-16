# Page: Overview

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

# Page: Getting Started & Local Development

# 1.1. Getting Started & Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.husky/pre-commit](.husky/pre-commit)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/web/app/api/cron/bookingReminder/route.ts](apps/web/app/api/cron/bookingReminder/route.ts)
- [apps/web/app/api/cron/syncAppMeta/route.ts](apps/web/app/api/cron/syncAppMeta/route.ts)
- [apps/web/app/api/email/route.ts](apps/web/app/api/email/route.ts)
- [apps/web/app/api/geolocation/route.ts](apps/web/app/api/geolocation/route.ts)
- [apps/web/lib/hooks/useRouterQuery.ts](apps/web/lib/hooks/useRouterQuery.ts)
- [apps/web/playwright/settings/upload-avatar.e2e.ts](apps/web/playwright/settings/upload-avatar.e2e.ts)
- [example-apps/credential-sync/README.md](example-apps/credential-sync/README.md)
- [packages/app-store-cli/README.md](packages/app-store-cli/README.md)
- [packages/app-store/CONTRIBUTING.md](packages/app-store/CONTRIBUTING.md)
- [packages/app-store/_utils/validateAppKeys.test.ts](packages/app-store/_utils/validateAppKeys.test.ts)
- [packages/app-store/_utils/validateAppKeys.ts](packages/app-store/_utils/validateAppKeys.ts)
- [packages/app-store/googlecalendar/api/add.ts](packages/app-store/googlecalendar/api/add.ts)
- [packages/app-store/googlecalendar/api/callback.ts](packages/app-store/googlecalendar/api/callback.ts)
- [packages/app-store/larkcalendar/api/callback.ts](packages/app-store/larkcalendar/api/callback.ts)
- [packages/app-store/office365calendar/api/callback.ts](packages/app-store/office365calendar/api/callback.ts)
- [packages/app-store/pipedrive-crm/DESCRIPTION.md](packages/app-store/pipedrive-crm/DESCRIPTION.md)
- [packages/app-store/pipedrive-crm/README.md](packages/app-store/pipedrive-crm/README.md)
- [packages/app-store/zohocalendar/DESCRIPTION.md](packages/app-store/zohocalendar/DESCRIPTION.md)
- [packages/app-store/zohocalendar/api/add.ts](packages/app-store/zohocalendar/api/add.ts)
- [packages/app-store/zohocalendar/api/callback.ts](packages/app-store/zohocalendar/api/callback.ts)
- [packages/app-store/zohocalendar/lib/CalendarService.ts](packages/app-store/zohocalendar/lib/CalendarService.ts)
- [packages/app-store/zohocalendar/types/ZohoCalendar.ts](packages/app-store/zohocalendar/types/ZohoCalendar.ts)
- [packages/features/apps/repository/PrismaAppRepository.ts](packages/features/apps/repository/PrismaAppRepository.ts)
- [packages/features/calendars/lib/CalendarManager.test.ts](packages/features/calendars/lib/CalendarManager.test.ts)
- [packages/features/calendars/lib/CalendarManager.ts](packages/features/calendars/lib/CalendarManager.ts)
- [packages/features/conferencing/lib/videoClient.ts](packages/features/conferencing/lib/videoClient.ts)
- [packages/lib/OgImages.test.ts](packages/lib/OgImages.test.ts)
- [packages/lib/OgImages.tsx](packages/lib/OgImages.tsx)
- [packages/lib/connectedCalendar.ts](packages/lib/connectedCalendar.ts)
- [packages/lib/constants.ts](packages/lib/constants.ts)
- [packages/types/Credential.d.ts](packages/types/Credential.d.ts)
- [scripts/seed-app-store.ts](scripts/seed-app-store.ts)
- [scripts/seed-performance-testing.ts](scripts/seed-performance-testing.ts)
- [scripts/seed-utils.ts](scripts/seed-utils.ts)
- [scripts/seed.ts](scripts/seed.ts)
- [turbo.json](turbo.json)

</details>



This page provides a step-by-step guide to setting up your local development environment for Cal.diy. It covers prerequisites, a quickstart using `yarn dx` with Docker, environment variable configuration, database seeding, and common developer scripts.

## Prerequisites

Before you begin, ensure you have the following installed:

*   **Node.js**: Version `>=18.x` [README.md:75-76]()
*   **PostgreSQL**: Version `>=13.x` [README.md:77-78]()
*   **Yarn**: Recommended package manager [README.md:78]()
*   **Docker and Docker Compose**: Required for the `yarn dx` quickstart [README.md:136-137]()

Sources: [README.md:75-78](), [README.md:136-137]()

## Setup

Follow these steps to get the Cal.diy codebase running locally:

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/calcom/cal.diy.git
    ```
    If you are on Windows, use `git clone -c core.symlinks=true https://github.com/calcom/cal.diy.git` in Git Bash with admin privileges to handle symlinks correctly. [README.md:88-93]()

2.  **Navigate to the project folder**:
    ```bash
    cd cal.diy
    ```
    [README.md:95-97]()

3.  **Install dependencies**:
    ```bash
    yarn
    ```
    [README.md:101-103]()

4.  **Set up environment variables**:
    *   Duplicate `.env.example` to `.env`. [README.md:108-109]()
    *   Generate a `NEXTAUTH_SECRET` using `openssl rand -base64 32` and add it to your `.env` file. [README.md:110]()
    *   Generate a `CALENDSO_ENCRYPTION_KEY` using `openssl rand -base64 24` and add it to your `.env` file. [README.md:111]()

    **Windows Note:** Replace the `packages/prisma/.env` symlink with a real copy to avoid Prisma character errors:
    ```bash
    rm packages/prisma/.env && cp .env packages/prisma/.env
    ```
    [README.md:114-118]()

5.  **Set Node.js version**:
    Use `nvm` (Node Version Manager) to ensure you are using the correct version:
    ```bash
    nvm install && nvm use
    ```
    [README.md:120-132]()

Sources: [README.md:88-132]()

## Quick Start with `yarn dx`

The `yarn dx` command is the fastest way to spin up the entire stack. It uses Docker Compose to manage the database and local services.

```bash
yarn dx
```

This command performs the following automated steps:
1.  Starts a local PostgreSQL instance. [README.md:137-138]()
2.  Runs database migrations.
3.  Seeds the database with test users. [README.md:138]()

### Default Credentials

Once the setup is complete, you can sign in at [http://localhost:3000](http://localhost:3000) using these accounts:

| Email | Password | Role |
| :--- | :--- | :--- |
| `free@example.com` | `free` | Free user |
| `pro@example.com` | `pro` | Pro user |
| `trial@example.com` | `trial` | Trial user |
| `admin@example.com` | `ADMINadmin2022!` | Admin user |
| `onboarding@example.com` | `onboarding` | Incomplete Onboarding |

[README.md:144-152]()

### Local Environment Architecture
The following diagram maps the development commands to the underlying code entities and infrastructure.

```mermaid
graph TD
    subgraph "Local Infrastructure"
        Docker["Docker Engine"]
        Postgres["PostgreSQL (Port 5450)"]
    end

    subgraph "Scripts & Commands"
        YarnDX["yarn dx"]
        YarnSeed["yarn db-seed"]
        YarnStudio["yarn db-studio"]
    end

    subgraph "Code Entities"
        PrismaSchema["packages/prisma/schema.prisma"]
        SeedScript["scripts/seed.ts"]
        EnvFile[".env"]
    end

    YarnDX --> EnvFile
    YarnDX --> Docker
    Docker --> Postgres
    YarnDX --> PrismaSchema
    YarnDX --> SeedScript
    SeedScript --> Postgres
    YarnStudio --> Postgres
```
**Diagram: Development Infrastructure Mapping**

Sources: [README.md:135-156](), [scripts/seed.ts:1-20]()

## Environment Variables (`.env`)

Cal.diy relies on a variety of environment variables for database connectivity, authentication, and integration settings.

### Key Variables

| Variable | Description | Source |
| :--- | :--- | :--- |
| `DATABASE_URL` | Prisma connection string for PostgreSQL. | [.env.example:17]() |
| `NEXTAUTH_SECRET` | Secret for session encryption. | [.env.example:59]() |
| `CALENDSO_ENCRYPTION_KEY` | 32-byte key for symmetric encryption (AES256). | [.env.example:74-76]() |
| `NEXT_PUBLIC_WEBAPP_URL` | Base URL for the web application (usually localhost:3000). | [.env.example:28]() |
| `NEXT_PUBLIC_LOGGER_LEVEL` | Controls tRPC logging verbosity (0-6). | [README.md:162-171]() |

### Protocol Enforcement
The application uses `ensureProtocol` in `packages/lib/constants.ts` to ensure that environment variables like `NEXT_PUBLIC_WEBAPP_URL` always have a protocol prefix (`http://` or `https://`) before being used to construct `WEBAPP_URL`. [packages/lib/constants.ts:6-29]()

Sources: [.env.example:1-100](), [packages/lib/constants.ts:6-29](), [README.md:161-171]()

## Database Seeding

The seeding process populates your local database with functional users and event types for testing.

### Seeding Logic
The primary logic resides in `scripts/seed.ts`. It utilizes `createUserAndEventType` to generate the default user profiles and their corresponding booking links. [scripts/seed.ts:175-200]()

For team-based testing, `createTeamAndAddUsers` handles the creation of `Team` entities and populates `Membership` records with roles like `OWNER` or `MEMBER`. [scripts/seed.ts:26-87]()

### Data Flow: Seed to Database
```mermaid
graph LR
    SeedTS["scripts/seed.ts"] -- "calls" --> SeedUtils["scripts/seed-utils.ts"]
    SeedUtils -- "invokes" --> PrismaClient["Prisma Client"]
    PrismaClient -- "writes to" --> UserTable["User Table"]
    PrismaClient -- "writes to" --> ETTable["EventType Table"]
    PrismaClient -- "writes to" --> MembershipTable["Membership Table"]
```
**Diagram: Seeding Data Flow**

Sources: [scripts/seed.ts:26-111](), [scripts/seed.ts:175-220]()

## Common Developer Scripts

| Command | Purpose |
| :--- | :--- |
| `yarn build` | Builds the project; must pass before pushing code. [CONTRIBUTING.md:159-163]() |
| `yarn lint` | Checks code formatting and style. [CONTRIBUTING.md:188-191]() |
| `yarn db-studio` | Launches a GUI for browsing the database at `http://localhost:5555`. [README.md:156]() |
| `npx playwright install` | Installs browsers required for E2E testing. [CONTRIBUTING.md:177]() |

### Performance Tip
To speed up the build process on machines with high RAM, you can increase the Node.js memory limit:
`export NODE_OPTIONS="--max-old-space-size=16384"` [README.md:159-160]()

Sources: [CONTRIBUTING.md:159-191](), [README.md:156-160]()

---

# Page: Monorepo Architecture & Build System

# Monorepo Architecture & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/actions/yarn-install/action.yml](.github/actions/yarn-install/action.yml)
- [.github/actions/yarn-playwright-install/action.yml](.github/actions/yarn-playwright-install/action.yml)
- [.github/workflows/cleanup-report.yml](.github/workflows/cleanup-report.yml)
- [.github/workflows/cleanup.yml](.github/workflows/cleanup.yml)
- [.github/workflows/draft-release.yml](.github/workflows/draft-release.yml)
- [.github/workflows/e2e-report.yml](.github/workflows/e2e-report.yml)
- [.github/workflows/i18n.yml](.github/workflows/i18n.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/merge-reports.yml](.github/workflows/merge-reports.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/publish-report.yml](.github/workflows/publish-report.yml)
- [apps/api/v2/package.json](apps/api/v2/package.json)
- [apps/api/v2/trigger.version.ts](apps/api/v2/trigger.version.ts)
- [apps/api/v2/tsconfig.json](apps/api/v2/tsconfig.json)
- [apps/web/lib/hooks/useRouterQuery.ts](apps/web/lib/hooks/useRouterQuery.ts)
- [apps/web/lib/pages/document/_applyThemeForDocument.test.ts](apps/web/lib/pages/document/_applyThemeForDocument.test.ts)
- [apps/web/lib/pages/document/_applyThemeForDocument.ts](apps/web/lib/pages/document/_applyThemeForDocument.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/playwright/settings/upload-avatar.e2e.ts](apps/web/playwright/settings/upload-avatar.e2e.ts)
- [apps/web/trigger.version.ts](apps/web/trigger.version.ts)
- [example-apps/credential-sync/package.json](example-apps/credential-sync/package.json)
- [package.json](package.json)
- [packages/app-store-cli/package.json](packages/app-store-cli/package.json)
- [packages/app-store/googlecalendar/api/add.ts](packages/app-store/googlecalendar/api/add.ts)
- [packages/app-store/googlecalendar/api/callback.ts](packages/app-store/googlecalendar/api/callback.ts)
- [packages/app-store/larkcalendar/api/callback.ts](packages/app-store/larkcalendar/api/callback.ts)
- [packages/app-store/office365calendar/api/callback.ts](packages/app-store/office365calendar/api/callback.ts)
- [packages/app-store/zohocalendar/DESCRIPTION.md](packages/app-store/zohocalendar/DESCRIPTION.md)
- [packages/app-store/zohocalendar/api/add.ts](packages/app-store/zohocalendar/api/add.ts)
- [packages/app-store/zohocalendar/api/callback.ts](packages/app-store/zohocalendar/api/callback.ts)
- [packages/app-store/zohocalendar/lib/CalendarService.ts](packages/app-store/zohocalendar/lib/CalendarService.ts)
- [packages/app-store/zohocalendar/types/ZohoCalendar.ts](packages/app-store/zohocalendar/types/ZohoCalendar.ts)
- [packages/config/package.json](packages/config/package.json)
- [packages/embeds/embed-core/package.json](packages/embeds/embed-core/package.json)
- [packages/embeds/embed-react/package.json](packages/embeds/embed-react/package.json)
- [packages/embeds/embed-snippet/package.json](packages/embeds/embed-snippet/package.json)
- [packages/features/calendars/lib/CalendarManager.test.ts](packages/features/calendars/lib/CalendarManager.test.ts)
- [packages/features/calendars/lib/CalendarManager.ts](packages/features/calendars/lib/CalendarManager.ts)
- [packages/features/conferencing/lib/videoClient.ts](packages/features/conferencing/lib/videoClient.ts)
- [packages/features/package.json](packages/features/package.json)
- [packages/lib/OgImages.test.ts](packages/lib/OgImages.test.ts)
- [packages/lib/OgImages.tsx](packages/lib/OgImages.tsx)
- [packages/lib/connectedCalendar.ts](packages/lib/connectedCalendar.ts)
- [packages/lib/constants.ts](packages/lib/constants.ts)
- [packages/lib/package.json](packages/lib/package.json)
- [packages/lib/server/service/lingoDotDev.ts](packages/lib/server/service/lingoDotDev.ts)
- [packages/platform/atoms/CHANGELOG.md](packages/platform/atoms/CHANGELOG.md)
- [packages/platform/atoms/package.json](packages/platform/atoms/package.json)
- [packages/platform/examples/base/package.json](packages/platform/examples/base/package.json)
- [packages/platform/libraries/index.ts](packages/platform/libraries/index.ts)
- [packages/platform/libraries/package.json](packages/platform/libraries/package.json)
- [packages/platform/libraries/vite.config.js](packages/platform/libraries/vite.config.js)
- [packages/platform/types/package.json](packages/platform/types/package.json)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/types/Credential.d.ts](packages/types/Credential.d.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [turbo.json](turbo.json)
- [yarn.lock](yarn.lock)

</details>



This page details the monorepo structure of the Cal.diy codebase, focusing on how Yarn Workspaces and Turborepo are utilized for package management and task orchestration. It covers the key packages within the monorepo, the build system's task pipeline (including `build`, `dev`, and `db-migrate`), the specialized `app-store` build process, and the dependency relationships between different packages.

## Monorepo Structure with Yarn Workspaces

The Cal.diy project is organized as a monorepo, leveraging Yarn Workspaces to manage multiple packages within a single repository. This setup allows for shared dependencies, simplified local development, and consistent tooling across different parts of the application.

The `package.json` file at the root of the repository defines the workspaces [package.json:5-16]():
```json
{
  "name": "calcom-monorepo",
  "version": "0.0.0",
  "private": true,
  "workspaces": [
    "apps/*",
    "apps/api/*",
    "packages/*",
    "packages/embeds/*",
    "packages/features/*",
    "packages/app-store",
    "packages/app-store/*",
    "packages/platform/*",
    "packages/platform/examples/base",
    "example-apps/*"
  ],
  // ...
}
```

This configuration indicates that packages are located in several directories:
*   `apps/*`: Contains primary applications like `apps/web` and `apps/api/v2`.
*   `packages/*`: General utility and shared packages.
*   `packages/embeds/*`: Packages related to the embeddable components.
*   `packages/features/*`: Feature-specific packages.
*   `packages/app-store` and `packages/app-store/*`: Packages for the App Store and individual app integrations.
*   `packages/platform/*`: Platform-specific packages, including `packages/platform/atoms` and `packages/platform/libraries`.
*   `example-apps/*`: Example applications.

### Key Workspace Packages

Here's a breakdown of some critical packages and their roles:

*   **`@calcom/web` (`apps/web`)**: The main Next.js web application [apps/web/package.json:2-3](). It depends on many internal packages like `@calcom/app-store`, `@calcom/lib`, `@calcom/prisma`, `@calcom/trpc`, and `@calcom/ui` [apps/web/package.json:35-48]().
*   **`@calcom/api-v2` (`apps/api/v2`)**: The NestJS-based Platform API v2 [apps/api/v2/package.json:2-3](). It depends on `@calcom/platform-constants`, `@calcom/platform-enums`, `@calcom/platform-libraries`, `@calcom/platform-types`, `@calcom/platform-utils`, and `@calcom/prisma` [apps/api/v2/package.json:43-48]().
*   **`@calcom/lib` (`packages/lib`)**: A core library containing shared utilities and constants, such as `WEBAPP_URL`, `IS_PRODUCTION`, and `EMBED_LIB_URL` [packages/lib/constants.ts:23-72]().
*   **`@calcom/prisma` (`packages/prisma`)**: Contains the Prisma schema and client for database interactions.
*   **`@calcom/trpc` (`packages/trpc`)**: Houses the tRPC server and client configurations.
*   **`@calcom/ui` (`packages/ui`)**: The shared UI component library, exporting components through a structured index [packages/ui/package.json:7-63]().
*   **`@calcom/atoms` (`packages/platform/atoms`)**: Customizable UI components (Atoms) designed for integration into other products [packages/platform/atoms/package.json:5-6](). It has its own build process using Vite [packages/platform/atoms/package.json:13-14]().
*   **`@calcom/platform-libraries` (`packages/platform/libraries`)**: A collection of shared backend logic and services, exporting functions like `getBookingForReschedule`, `handleCancelBooking`, and `symmetricEncrypt` [packages/platform/libraries/index.ts:1-14]().
*   **`@calcom/app-store-cli` (`packages/app-store-cli`)**: A command-line interface for managing App Store integrations.

### Package Dependencies

Dependencies between packages are defined in their respective `package.json` files using `workspace:*`. For example, `apps/web` depends on `@calcom/app-store`, `@calcom/lib`, `@calcom/prisma`, `@calcom/trpc`, and `@calcom/ui` [apps/web/package.json:35-48]().

The `yarn.lock` file [yarn.lock:1-3]() tracks the exact versions of all dependencies, ensuring consistent installations across environments.

#### Monorepo Package Dependency Graph

```mermaid
graph TD
    subgraph "Applications"
        A["@calcom/web"]
        B["@calcom/api-v2"]
    end

    subgraph "Core Libraries"
        C["@calcom/lib"]
        D["@calcom/prisma"]
        E["@calcom/trpc"]
        F["@calcom/ui"]
        G["@calcom/platform-libraries"]
        H["@calcom/atoms"]
    end

    subgraph "App Store"
        I["@calcom/app-store"]
        J["@calcom/app-store-cli"]
    end

    subgraph "Embeds"
        K["@calcom/embed-core"]
        L["@calcom/embed-react"]
        M["@calcom/embed-snippet"]
    end

    A --> C
    A --> D
    A --> E
    A --> F
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
    A --> H

    B --> C
    B --> D
    B --> E
    B --> G
    B --> I

    G --> C
    G --> D
    G --> E
    G --> I

    H --> C
    H --> F

    I --> C
    I --> D
    I --> E

    J --> I

    K --> C
    L --> K
    M --> K

    F --> C
```

Sources:
- [apps/web/package.json:35-48]()
- [apps/api/v2/package.json:43-48]()
- [packages/platform/libraries/index.ts:1-14]()
- [packages/platform/atoms/package.json:5-6]()
- [packages/platform/atoms/package.json:13-14]()
- [packages/lib/constants.ts:23-72]()
- [packages/ui/package.json:18-30, 64]()

## Turborepo Task Pipeline

Turborepo is used to define and orchestrate tasks across the monorepo, enabling efficient caching and parallel execution. The `turbo.json` file at the root configures the task pipeline [turbo.json:1-3]().

### Global Configuration

The `globalDependencies` array specifies files that, if changed, invalidate the cache for all tasks. `yarn.lock` is a key global dependency [turbo.json:3]().
`globalEnv` lists environment variables that Turborepo should consider when determining cache validity, including `DATABASE_URL`, `NEXTAUTH_SECRET`, and `STRIPE_PRIVATE_KEY` [turbo.json:4-229]().

### Task Definitions

The pipeline defines various tasks and their dependencies:

*   **`build`**: Depends on the build of its dependencies (`^build`) and `copy-app-store-static`. It caches `dist/**` and `.next/**` [turbo.json:1-3]().
*   **`dev` / `dx`**: These tasks are not cached (`cache: false`) and are persistent, allowing for continuous development servers [apps/web/package.json:10, 14]().
*   **`db-deploy` / `db-seed`**: Used for database management, these tasks are not cached to ensure they always interact with the live database [package.json:33-34]().
*   **`type-check`**: Runs TypeScript validation across the workspace [apps/web/package.json:16]().
*   **`lint`**: Executes Biome linting across the monorepo [apps/web/package.json:23]().

#### Turborepo Task Pipeline Diagram

```mermaid
graph TD
    subgraph "Root Config"
        A["yarn.lock"] --> B("turbo.json")
        B --> C("Global Env Vars")
    end

    subgraph "Pipeline Tasks"
        D("build")
        E("lint")
        F("dev")
        G("dx")
        H("db-deploy")
        I("db-seed")
        J("type-check")
        K("copy-app-store-static")
    end

    D -- "dependsOn ^build" --> D
    D -- "dependsOn" --> K
    F -- "cache: false" --> DEV_RUN("Development Server")
    G -- "cache: false" --> DEV_RUN
    H -- "cache: false" --> DB_OPS("Prisma Migration")
    I -- "cache: false" --> DB_OPS

    D -- "outputs" --> D_OUT["dist/**, .next/**"]
    K -- "outputs" --> K_OUT["public/app-store/**"]
```

Sources:
- [turbo.json:1-3]()
- [turbo.json:4-229]()
- [apps/web/package.json:23-25]()
- [apps/web/package.json:16-17]()
- [package.json:30]()
- [package.json:47]()
- [package.json:33]()
- [packages/platform/atoms/package.json:14]()

## The `app-store` Build Step

The `app-store` build process is critical for integrating external applications into Cal.diy. It uses a specialized CLI and a static asset copy step.

The `@calcom/app-store-cli` package provides the command-line interface for managing app store integrations [package.json:18-21](). The `app-store:build` command in the root `package.json` builds this CLI using Turborepo [package.json:19]().

The `apps/web` package's `dev` script includes `turbo run copy-app-store-static` [apps/web/package.json:10](). This script, located at `apps/web/scripts/copy-app-store-static.js`, copies assets from individual app directories to the public folder [apps/web/package.json:20]().

This step is essential for integrations like `googlecalendar`, which involves complex OAuth flows and callback handlers [packages/app-store/googlecalendar/api/callback.ts:26-185]().

### App Store Build Process Diagram

```mermaid
graph TD
    A["Root package.json"] --> B("yarn app-store:build")
    B --> C["turbo run build --filter=@calcom/app-store-cli"]
    C --> D["packages/app-store-cli"]
    
    E["apps/web/package.json"] --> F("yarn dev")
    F --> G["turbo run copy-app-store-static"]
    G --> H["apps/web/scripts/copy-app-store-static.js"]
    H --> I["public/app-store/**"]

    J["Integrations"] --> K["googlecalendar/api/callback.ts"]
    J --> L["office365calendar/api/callback.ts"]
    K -- "Registration" --> I
    L -- "Registration" --> I
```

Sources:
- [package.json:18-21]()
- [apps/web/package.json:10, 20]()
- [packages/app-store/googlecalendar/api/callback.ts:26-185]()
- [apps/api/v2/package.json:9-10]()

---

# Page: Contributing Guidelines & Code Standards

# Contributing Guidelines & Code Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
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
- [example-apps/credential-sync/README.md](example-apps/credential-sync/README.md)
- [packages/app-store-cli/README.md](packages/app-store-cli/README.md)
- [packages/app-store/CONTRIBUTING.md](packages/app-store/CONTRIBUTING.md)
- [packages/app-store/pipedrive-crm/DESCRIPTION.md](packages/app-store/pipedrive-crm/DESCRIPTION.md)
- [packages/app-store/pipedrive-crm/README.md](packages/app-store/pipedrive-crm/README.md)
- [vitest.config.mts](vitest.config.mts)

</details>



This page outlines the development workflow, coding standards, and pull request (PR) requirements for the Cal.diy project. As a community-driven fork of Cal.com, maintaining high code quality and consistency is essential for long-term maintainability by independent contributors.

## Spec-First Development Workflow

Cal.diy encourages a "spec-first" approach for significant features or architectural changes. This ensures that the community can discuss and approve the design before engineering resources are spent on implementation.

- **The `specs/` Directory**: New feature designs should be documented in the `specs/` directory using provided templates.
- **Approval Process**: For feature requests, contributors must wait for a core team member to approve the idea and remove the `🚨 needs approval` label before coding or submitting a PR [CONTRIBUTING.md:13-15]().
- **Bug Fixes**: For bugs, security, performance, or documentation, coding can start immediately even if the approval label is present [CONTRIBUTING.md:17-17]().

### Visualizing the Workflow

The following diagram bridges the gap between the natural language requirements (Issues/Specs) and the resulting code entities.

**Diagram: Requirement to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        [A_Issue] -- "GitHub Issue (Bug/Feature)" --> [B_Spec]
        [B_Spec] -- "Spec Document (specs/*.md)" --> [C_Approval]
        [C_Approval] -- "Core Team Approval" --> [D_Entity]
    end

    subgraph "Code Entity Space"
        [D_Entity] -- "schema.prisma" --> [E_Repo]
        [E_Repo] -- "Prisma<Entity>Repository.ts" --> [F_Service]
        [F_Service] -- "<Entity>Service.ts" --> [G_Router]
        [G_Router] -- "packages/trpc/server/routers/" --> [H_View]
        [H_View] -- "apps/web/modules/" --> [I_Output]
    end
```
Sources: [CONTRIBUTING.md:13-19](), [AGENTS.md:113-131](), [agents/knowledge-base.md:60-62]()

---

## PR Size Limits & Quality

To ensure thorough reviews and reduce the risk of regressions, Cal.diy enforces strict PR size guidelines. Large PRs (>500 lines or >10 files) are discouraged and may be rejected [AGENTS.md:32-32](), [ .github/PULL_REQUEST_TEMPLATE.md:46-46]().

### Size Limits
- **Lines Changed**: Keep PRs under **500 lines** of code (additions + deletions) [AGENTS.md:41-41]().
- **Files Changed**: Keep PRs under **10 code files** [AGENTS.md:42-42]().
- **Single Responsibility**: Each PR should do one thing well [AGENTS.md:43-43]().

*Note: Documentation (README.md), lock files (yarn.lock), and auto-generated files (like `*.generated.ts`) are excluded from these counts [AGENTS.md:44-46]().*

### Mandatory PR Checklist
Every PR must include:
1. **Summary**: A clear explanation of *why* the change was made [CONTRIBUTING.md:40-43]().
2. **Visual Demo**: A video or image demonstration is strongly recommended for UI changes [ .github/PULL_REQUEST_TEMPLATE.md:9-12]().
3. **Test Evidence**: Mention what was tested and how it was validated [CONTRIBUTING.md:48-51]().
4. **Auto-Linking**: Use keywords like `Fixes #123` to link issues [CONTRIBUTING.md:44-47]().

Sources: [AGENTS.md:35-77](), [CONTRIBUTING.md:25-58](), [ .github/PULL_REQUEST_TEMPLATE.md:1-47]()

---

## Coding Rules & Patterns

### 1. Repository & Service Patterns
Cal.diy follows a strict separation of concerns between data access and business logic.

- **Repositories**: Handle raw database interactions using Prisma. They must be named `Prisma<Entity>Repository.ts` and the file name must match the exported class exactly in PascalCase [CONTRIBUTING.md:104-112]().
- **Services**: Contain business logic and orchestrate repositories. They must be named `<Entity>Service.ts` [CONTRIBUTING.md:126-134]().
- **Thin Controllers**: Business logic belongs in Services, never in Repositories [AGENTS.md:29-29]().

### 2. Dependency Injection (DI)
The codebase utilizes dependency injection patterns to maintain decoupling. Service and Repository classes are typically injected rather than instantiated directly [agents/README.md:64-64]().

### 3. Prisma Best Practices
- **`select` over `include`**: Always use `select` in Prisma queries for better performance and to prevent accidental exposure of sensitive fields [AGENTS.md:7-7](), [AGENTS.md:160-173]().
- **Sensitive Data**: Never expose `credential.key` fields in API responses or queries [AGENTS.md:26-26]().
- **No `as any`**: Use proper type-safe solutions instead of type casting [AGENTS.md:25-25]().

### 4. File Naming Conventions
- Files must use **PascalCase** if they export a class [CONTRIBUTING.md:108-108]().
- New files should avoid dot-suffixes like `.service.ts` or `.repository.ts` [CONTRIBUTING.md:148-148]().

**Diagram: Data Flow Pattern**
```mermaid
graph LR
    subgraph "Transport Layer"
        [A_Web] -- "apps/web" --> [B_tRPC]
        [B_tRPC] -- "packages/trpc" --> [C_Service]
    end

    subgraph "Logic Layer"
        [C_Service] -- "EntityService.ts" --> [D_Repo]
    end

    subgraph "Data Layer"
        [D_Repo] -- "PrismaEntityRepository.ts" --> [E_Prisma]
        [E_Prisma] -- "findFirst({select: ...})" --> [F_DB]
        [F_DB] -- "PostgreSQL" --> [G_Data]
    end
```
Sources: [CONTRIBUTING.md:100-145](), [AGENTS.md:7-10](), [AGENTS.md:157-179]()

---

## AI-Assisted Development (Agents)

Cal.diy provides a comprehensive knowledge base and set of rules for AI agents (and human developers) to maintain consistency and speed up development.

- **`AGENTS.md`**: The primary entry point for AI instructions, prioritizing type safety and security [AGENTS.md:1-5]().
- **Knowledge Base**: Contains domain-specific rules, such as the structure of Managed Event Types (parent vs. child) and the distinction between `OAuthClient` and `PlatformOAuthClient` [agents/knowledge-base.md:5-31]().
- **Rules Engine**: A directory of specialized rules (`agents/rules/`) covering architecture, data layer boundaries, and performance [agents/README.md:9-70]().

### Key Commands for Development
| Command | Purpose |
| :--- | :--- |
| `yarn dx` | Quick start with Docker Postgres and seeded test users [README.md:135-141]() |
| `yarn type-check:ci --force` | Mandatory type check to run before pushing [AGENTS.md:83-83]() |
| `yarn biome check --write .` | Lint and format code using Biome [AGENTS.md:84-84]() |
| `yarn app-store:build` | Build the app store and generate `*.generated.ts` files [ .husky/pre-commit:7-7]() |
| `yarn db-studio` | Open Prisma Studio to view database state [README.md:156-156]() |

Sources: [AGENTS.md:1-112](), [agents/knowledge-base.md:1-95](), [agents/commands.md:1-66]()

---

# Page: Core Data Layer

# Core Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cron-monthlyDigestEmail.yml](.github/workflows/cron-monthlyDigestEmail.yml)
- [apps/api/v2/src/instrument.ts](apps/api/v2/src/instrument.ts)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/app/error.tsx](apps/web/app/error.tsx)
- [apps/web/app/global-error.tsx](apps/web/app/global-error.tsx)
- [apps/web/app/not-found.tsx](apps/web/app/not-found.tsx)
- [apps/web/app/notFoundClient.tsx](apps/web/app/notFoundClient.tsx)
- [apps/web/components/error/error-page.tsx](apps/web/components/error/error-page.tsx)
- [apps/web/modules/auth/setup-view.tsx](apps/web/modules/auth/setup-view.tsx)
- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/pages/_error.tsx](apps/web/pages/_error.tsx)
- [apps/web/playwright/app-list-card.e2e.ts](apps/web/playwright/app-list-card.e2e.ts)
- [apps/web/playwright/app-router-not-found.e2e.ts](apps/web/playwright/app-router-not-found.e2e.ts)
- [packages/emails/src/templates/MonthlyDigestEmail.tsx](packages/emails/src/templates/MonthlyDigestEmail.tsx)
- [packages/emails/templates/monthly-digest-email.ts](packages/emails/templates/monthly-digest-email.ts)
- [packages/features/bookings/types.ts](packages/features/bookings/types.ts)
- [packages/features/eventtypes/lib/getPublicEvent.ts](packages/features/eventtypes/lib/getPublicEvent.ts)
- [packages/features/eventtypes/lib/types.ts](packages/features/eventtypes/lib/types.ts)
- [packages/lib/redactError.ts](packages/lib/redactError.ts)
- [packages/lib/server/eventTypeSelect.ts](packages/lib/server/eventTypeSelect.ts)
- [packages/lib/test/builder.ts](packages/lib/test/builder.ts)
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts](packages/platform/atoms/event-types/hooks/useEventTypeForm.ts)
- [packages/prisma/migrations/20230828175052_/migration.sql](packages/prisma/migrations/20230828175052_/migration.sql)
- [packages/prisma/package.json](packages/prisma/package.json)
- [packages/prisma/run-enum-generator.js](packages/prisma/run-enum-generator.js)
- [packages/prisma/schema.prisma](packages/prisma/schema.prisma)
- [packages/prisma/zod-utils.ts](packages/prisma/zod-utils.ts)
- [packages/trpc/server/routers/viewer/eventTypes/types.ts](packages/trpc/server/routers/viewer/eventTypes/types.ts)

</details>



The Core Data Layer of Cal.com is responsible for defining the application's data structures, managing interactions with the database, and providing a consistent interface for data access throughout the codebase. It primarily leverages Prisma as its Object-Relational Mapper (ORM) and employs a Repository pattern to abstract data access logic. This page provides a high-level overview of these components, with detailed explanations available in dedicated child pages.

## Database Schema and Data Models

The foundation of the data layer is the database schema, defined using Prisma Schema Language in `packages/prisma/schema.prisma` [packages/prisma/schema.prisma:1-85](). This schema outlines all the entities (models), their fields, and the relationships between them. Key entities include `User`, `EventType`, `Booking`, `Team`, and `Profile`, which represent the core business objects of the application. The schema also incorporates advanced features like JSON fields for flexible metadata storage and custom Zod validations for data integrity.

For a comprehensive understanding of the database schema, including detailed model definitions, relationships, and the use of JSON metadata fields, refer to [Prisma Schema & Data Models](#2.1).

### Core Entities

The application's data revolves around several core entities defined in the schema:

-   **User**: Represents an individual user of the platform, storing personal information, authentication details, and preferences [packages/prisma/schema.prisma:62-63]().
-   **EventType**: Defines the types of meetings or events that users can create and offer for booking. This includes details like duration, location, and scheduling rules [packages/prisma/schema.prisma:156-220]().
-   **Booking**: Records individual scheduled appointments, linking users, event types, and specific time slots [packages/prisma/schema.prisma:183-183]().
-   **Host**: Manages the relationship between users and event types, particularly for team or round-robin scheduling [packages/prisma/schema.prisma:61-85]().
-   **Team**: Facilitates collaboration among multiple users, allowing them to manage event types and bookings collectively [packages/prisma/schema.prisma:180-181]().

Sources:
- [packages/prisma/schema.prisma:61-220]()

### Schema Generation and Validation

The Prisma schema is used for database migrations, generating client code, and validation utilities. The `generator client` [packages/prisma/schema.prisma:10-17]() generates the Prisma Client. Additionally, `generator zod` [packages/prisma/schema.prisma:19-30]() is used to generate Zod schemas directly from the Prisma models. These Zod schemas are further extended with custom validation logic defined in `packages/prisma/zod-utils.ts` [packages/prisma/zod-utils.ts:1-212]().

Title: Prisma Schema Generation Flow
```mermaid
graph TD
    A["packages/prisma/schema.prisma"] --> B["generator client"]
    A --> C["generator zod"]
    A --> D["generator kysely"]
    A --> E["generator enums"]
    B --> F["Prisma Client (ORM)"]
    C --> G["Zod Schemas (Data Validation)"]
    D --> H["Kysely Types (Type-safe Query Builder)"]
    E --> I["Prisma Enums"]
    G --> J["packages/prisma/zod-utils.ts (Custom Validations)"]
```

Sources:
- [packages/prisma/schema.prisma:10-40]()
- [packages/prisma/zod-utils.ts:1-212]()

## Repository Pattern and Data Access

To maintain a clean separation of concerns and facilitate testability, the codebase employs a Repository pattern for data access. This pattern abstracts the underlying data storage mechanism (Prisma) from the business logic.

For a detailed explanation of the Repository pattern, including naming conventions, dependency injection, and examples of key repositories, refer to [Repository Pattern & Data Access](#2.2).

### Repository Structure

Repositories are typically named `Prisma<Entity>Repository`. They encapsulate all the logic required to retrieve, create, update, and delete specific entities. For example, `UserRepository` is imported and used in services to fetch host details [packages/features/eventtypes/lib/getPublicEvent.ts:9-9](). This approach ensures that business logic does not directly interact with the Prisma Client, making the application more modular.

Title: Data Access Flow with Repository Pattern
```mermaid
graph TD
    A["Service Layer (e.g. getPublicEvent.ts)"] --> B["UserRepository"]
    B --> C["Prisma Client"]
    C --> D["PostgreSQL Database"]
```

Sources:
- [packages/features/eventtypes/lib/getPublicEvent.ts:9-14]()
- [packages/prisma/package.json:28-32]()

## Key Data Models

While the [Prisma Schema & Data Models](#2.1) page provides a deep dive, critical data models and their associated validation schemas are highlighted here.

### EventType

The `EventType` model [packages/prisma/schema.prisma:156-220]() is central to the scheduling functionality. It defines the characteristics of a bookable event. Its schema includes fields like `title`, `slug`, `description`, `length`, and `schedulingType`. Importantly, it uses JSON fields for `locations` [packages/prisma/schema.prisma:166-166]() and `bookingFields` [packages/prisma/schema.prisma:194-194](), allowing for flexible configuration.

The `EventTypeMetaDataSchema` [packages/prisma/zod-utils.ts:195-195]() and `eventTypeMetaDataSchemaWithUntypedApps` [packages/prisma/zod-utils.ts:189-193]() are Zod schemas used to validate the `metadata` JSON field.

Title: EventType Data Model Relationships
```mermaid
classDiagram
    class "EventType" {
        +Int id
        +String title
        +String slug
        +Json locations
        +Json bookingFields
        +Json metadata
    }

    class "Host" {
        +Int userId
        +Int eventTypeId
        +Int priority
        +Int weight
    }

    class "User" {
        +Int id
        +String email
        +String username
    }

    "EventType" "1" -- "*" "Host" : "has"
    "Host" "*" -- "1" "User" : "assigned to"
    "EventType" "0..1" -- "0..1" "User" : "owned by"
    "EventType" --> "EventTypeMetaDataSchema" : "validated by"
```

Sources:
- [packages/prisma/schema.prisma:156-220]()
- [packages/prisma/zod-utils.ts:147-197]()
- [packages/features/eventtypes/lib/types.ts:49-57]()

### Zod Utilities

The `packages/prisma/zod-utils.ts` [packages/prisma/zod-utils.ts:1-212]() file provides a collection of Zod schemas and utility functions for validating various data structures:

-   **Email Validation**: `emailRegexSchema` [packages/prisma/zod-utils.ts:29-32]() for robust email format checking.
-   **Interval Limits**: `intervalLimitsType` [packages/prisma/zod-utils.ts:71-78]() for defining booking and duration limits.
-   **Booker Layouts**: `bookerLayouts` [packages/prisma/zod-utils.ts:109-114]() for configuring the display of booking pages.
-   **Booking Responses**: `bookingResponses` [packages/prisma/zod-utils.ts:203-212]() for validating data submitted during the booking process.

Sources:
- [packages/prisma/zod-utils.ts:1-212]()
- [packages/trpc/server/routers/viewer/eventTypes/types.ts:11-21]()

---

# Page: Prisma Schema & Data Models

# Prisma Schema & Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/modules/event-types/components/EventTypeDescription.tsx](apps/web/modules/event-types/components/EventTypeDescription.tsx)
- [apps/web/modules/event-types/components/tabs/advanced/FormBuilder.tsx](apps/web/modules/event-types/components/tabs/advanced/FormBuilder.tsx)
- [packages/features/bookings/lib/getBookingFields.ts](packages/features/bookings/lib/getBookingFields.ts)
- [packages/features/bookings/lib/getBookingResponsesSchema.test.ts](packages/features/bookings/lib/getBookingResponsesSchema.test.ts)
- [packages/features/bookings/lib/getBookingResponsesSchema.ts](packages/features/bookings/lib/getBookingResponsesSchema.ts)
- [packages/features/bookings/lib/requiresConfirmation/getBookingRequest.ts](packages/features/bookings/lib/requiresConfirmation/getBookingRequest.ts)
- [packages/features/bookings/types.ts](packages/features/bookings/types.ts)
- [packages/features/eventtypes/lib/getPublicEvent.ts](packages/features/eventtypes/lib/getPublicEvent.ts)
- [packages/features/eventtypes/lib/types.ts](packages/features/eventtypes/lib/types.ts)
- [packages/features/form-builder/fieldTypes.ts](packages/features/form-builder/fieldTypes.ts)
- [packages/features/form-builder/schema.ts](packages/features/form-builder/schema.ts)
- [packages/features/form-builder/utils.ts](packages/features/form-builder/utils.ts)
- [packages/features/form-builder/utils/variantsConfig.ts](packages/features/form-builder/utils/variantsConfig.ts)
- [packages/lib/idempotencyKey/idempotencyKeyService.ts](packages/lib/idempotencyKey/idempotencyKeyService.ts)
- [packages/lib/server/PiiHasher.test.ts](packages/lib/server/PiiHasher.test.ts)
- [packages/lib/server/PiiHasher.ts](packages/lib/server/PiiHasher.ts)
- [packages/lib/server/eventTypeSelect.ts](packages/lib/server/eventTypeSelect.ts)
- [packages/lib/smsLockState.ts](packages/lib/smsLockState.ts)
- [packages/lib/test/builder.ts](packages/lib/test/builder.ts)
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts](packages/platform/atoms/event-types/hooks/useEventTypeForm.ts)
- [packages/prisma/__mocks__/prisma.ts](packages/prisma/__mocks__/prisma.ts)
- [packages/prisma/extensions/booking-idempotency-key.ts](packages/prisma/extensions/booking-idempotency-key.ts)
- [packages/prisma/extensions/exclude-locked-users.ts](packages/prisma/extensions/exclude-locked-users.ts)
- [packages/prisma/extensions/exclude-pending-payment-teams.ts](packages/prisma/extensions/exclude-pending-payment-teams.ts)
- [packages/prisma/is-prisma-available-check.ts](packages/prisma/is-prisma-available-check.ts)
- [packages/prisma/schema.prisma](packages/prisma/schema.prisma)
- [packages/prisma/selects/app.ts](packages/prisma/selects/app.ts)
- [packages/prisma/selects/credential.ts](packages/prisma/selects/credential.ts)
- [packages/prisma/selects/payment.ts](packages/prisma/selects/payment.ts)
- [packages/prisma/zod-utils.ts](packages/prisma/zod-utils.ts)
- [packages/sms/sms-manager.ts](packages/sms/sms-manager.ts)
- [packages/sms/test/sms-manager.test.ts](packages/sms/test/sms-manager.test.ts)
- [packages/trpc/server/routers/viewer/admin/listPaginated.handler.ts](packages/trpc/server/routers/viewer/admin/listPaginated.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/types.ts](packages/trpc/server/routers/viewer/eventTypes/types.ts)

</details>



This page provides a deep dive into the Cal.diy data layer, centered around the Prisma schema. It explores core entities, their relationships, the use of JSON fields for flexible metadata, and the utility layer that bridges database records with application logic.

## Data Architecture Overview

The codebase uses **PostgreSQL** as its primary data store, managed through **Prisma ORM**. The schema is designed to support multi-tenancy (Organizations/Teams), complex scheduling logic (Event Types), and a robust booking lifecycle.

### Core Entities Relationship
The following diagram illustrates the primary entities and how they relate within the system.

**Entity Relationship Diagram**
```mermaid
erDiagram
    "User" ||--o{ "Membership" : "belongs to"
    "User" ||--o{ "EventType" : "owns (owner)"
    "User" ||--o{ "Host" : "acts as"
    "Team" ||--o{ "Membership" : "contains"
    "Team" ||--o{ "EventType" : "hosts"
    "Profile" ||--o{ "EventType" : "associates"
    "EventType" ||--o{ "Booking" : "generates"
    "EventType" ||--o{ "Host" : "has"
    "EventType" ||--o{ "Availability" : "defines"
    "Booking" ||--o{ "Attendee" : "has"
    "Host" }|--|| "Schedule" : "uses"
```
**Sources:** [packages/prisma/schema.prisma:61-205]()

---

## Core Data Models

### User & Profile
The `User` model represents an identity. To support Organizations and sub-identities, Cal.diy uses a `Profile` model.
- **User**: Stores authentication details, global settings, and primary identity [packages/prisma/schema.prisma:173-176]().
- **Profile**: Allows a user to have different identities across different organizations or teams [packages/prisma/schema.prisma:177-178]().

### EventType
The `EventType` is the core configuration for scheduling. It defines *how* a meeting can be booked.
- **Scheduling Types**: Supports `ROUND_ROBIN`, `COLLECTIVE`, and `MANAGED` [packages/prisma/schema.prisma:42-46]().
- **Availability**: Linked via `Availability` models or a specific `Schedule` [packages/prisma/schema.prisma:184-195]().
- **Metadata**: Uses a JSON field validated by Zod to store app-specific configurations and UI preferences [packages/prisma/zod-utils.ts:189-198]().
- **Public Selection**: The `getPublicEventSelect` function defines the specific fields exposed to the booking page to ensure security and performance [packages/features/eventtypes/lib/getPublicEvent.ts:70-187]().

### Booking
Represents a scheduled instance of an `EventType`.
- **Status**: Tracked via `BookingStatus` (e.g., `ACCEPTED`, `CANCELLED`, `REJECTED`) [packages/lib/test/builder.ts:53]().
- **Responses**: Stores attendee answers in a JSON field [packages/lib/test/builder.ts:70](). This field is validated against the `EventType.bookingFields` definition [packages/features/bookings/lib/getBookingResponsesSchema.ts:31-81]().

### Host & HostGroup
Used primarily for Team and Round Robin scheduling.
- **Host**: Links a `User` to an `EventType` with specific `weight` and `priority` for distribution logic [packages/prisma/schema.prisma:61-80]().
- **HostGroup**: Allows grouping hosts for collective or alternative scheduling logic [packages/prisma/schema.prisma:87-98]().
- **HostLocation**: Provides per-host overrides for meeting locations (e.g., different Zoom accounts for different team members) [packages/prisma/schema.prisma:100-117]().

---

## JSON Metadata & Zod Validation

To maintain a flexible schema without constant migrations, Cal.diy extensively uses `Json` columns in Prisma. These are strictly validated in the application layer using Zod.

### Zod Utilities (`zod-utils.ts`)
The `zod-utils.ts` file provides the source of truth for complex field validation.

| Field | Zod Schema | Description |
| :--- | :--- | :--- |
| `metadata` (EventType) | `EventTypeMetaDataSchema` | Stores app settings (e.g., Stripe, Zoom) and UI layouts [packages/prisma/zod-utils.ts:195](). |
| `bookingFields` | `eventTypeBookingFields` | Custom questions asked during the booking flow [packages/prisma/zod-utils.ts:193](). |
| `locations` | `eventTypeLocations` | Array of possible meeting locations (Physical, Zoom, Google Meet) [packages/prisma/schema.prisma:166](). |
| `bookingResponses` | `bookingResponses` | Validates the answers provided by attendees during booking [packages/prisma/zod-utils.ts:203](). |

### Dynamic Field Validation
The `getBookingResponsesSchema.ts` utility generates a Zod schema on-the-fly by merging system fields (name, email) with custom `bookingFields` defined on the `EventType` [packages/features/bookings/lib/getBookingResponsesSchema.ts:88-106](). It handles complex preprocessing like:
- Converting string booleans to real booleans [packages/features/bookings/lib/getBookingResponsesSchema.ts:51-54]().
- Normalizing phone numbers [packages/features/bookings/lib/getBookingResponsesSchema.ts:76-77]().
- Parsing JSON for `radioInput` fields [packages/features/bookings/lib/getBookingResponsesSchema.ts:60-75]().

**Sources:** [packages/prisma/zod-utils.ts:146-215](), [packages/features/bookings/lib/getBookingResponsesSchema.ts:31-81]()

---

## Prisma Client Extensions

The Prisma client is extended to inject global behaviors and safety checks across the application.

### Exclude Locked Users
This extension ensures that any query fetching users automatically filters out those whose accounts are "locked" (e.g., for security or administrative reasons) [packages/prisma/extensions/exclude-locked-users.ts]().

### Booking Idempotency
To prevent double-booking during network retries or concurrent requests, an idempotency extension is used. It checks for an `idempotencyKey` on the `Booking` model before executing creation logic [packages/prisma/extensions/booking-idempotency-key.ts](). This is supported by the `idempotencyKeyService.ts` [packages/lib/idempotencyKey/idempotencyKeyService.ts]().

---

## Data Flow: From Request to Entity

The following diagram bridges the "Natural Language" requirements of a user booking an event to the "Code Entity Space" where Prisma models interact.

**Booking Creation Data Flow**
```mermaid
sequenceDiagram
    participant U as "Booker (Web/API)"
    participant R as "RegularBookingService"
    participant BV as "getBookingResponsesSchema"
    participant P as "PrismaClient (Extended)"
    participant DB as "PostgreSQL"

    U->>R: POST /booking (with bookingFields)
    R->>BV: Validate responses against "eventTypeBookingFields"
    BV-->>R: Validated Data
    R->>P: booking.create(data)
    Note over P: Check "booking-idempotency-key.ts"
    P->>DB: INSERT INTO "Booking"
    DB-->>P: Return Entity
    P-->>R: Booking Model
    R-->>U: 201 Created
```
**Sources:** [packages/features/bookings/lib/getBookingResponsesSchema.ts:88-106](), [packages/prisma/zod-utils.ts:203-215](), [packages/prisma/extensions/booking-idempotency-key.ts]()

---

## Schema Generation & Tooling

The `@calcom/prisma` package manages the lifecycle of the database schema and generated types.

### Generators
The `schema.prisma` file defines several generators to produce artifacts used across the monorepo:
1.  **prisma-client**: The standard ORM client [packages/prisma/schema.prisma:10-17]().
2.  **zod-prisma-types**: Generates Zod schemas directly from Prisma models for runtime validation [packages/prisma/schema.prisma:19-30]().
3.  **prisma-kysely**: Generates TypeScript types for **Kysely**, used for complex type-safe raw SQL queries [packages/prisma/schema.prisma:32-36]().
4.  **prisma-enum-generator**: Extracts Prisma enums into a standalone TypeScript file [packages/prisma/schema.prisma:38-40]().

### System Fields Injection
Cal.diy uses a "virtual" field system where certain fields (like `name`, `email`, `notes`) are treated as `system` fields but can be reordered or hidden alongside user-defined custom inputs. The `getBookingFieldsWithSystemFields` utility ensures these fields are always present and correctly typed before being sent to the UI or validator [packages/features/bookings/lib/getBookingFields.ts:34-60]().

**Sources:** [packages/prisma/schema.prisma:1-40](), [packages/features/bookings/lib/getBookingFields.ts:62-171]()

---

# Page: Repository Pattern & Data Access

# Repository Pattern & Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/auth/signup/handlers/calcomSignupHandler.ts](apps/web/app/api/auth/signup/handlers/calcomSignupHandler.ts)
- [apps/web/modules/settings/outOfOffice/CreateNewOutOfOfficeEntryButton.tsx](apps/web/modules/settings/outOfOffice/CreateNewOutOfOfficeEntryButton.tsx)
- [apps/web/playwright/booking-confirm-reject.e2e.ts](apps/web/playwright/booking-confirm-reject.e2e.ts)
- [packages/emails/src/templates/AttendeeWasRequestedToRescheduleEmail.tsx](packages/emails/src/templates/AttendeeWasRequestedToRescheduleEmail.tsx)
- [packages/emails/src/templates/BaseScheduledEmail.tsx](packages/emails/src/templates/BaseScheduledEmail.tsx)
- [packages/emails/src/templates/OrganizerPaymentRefundFailedEmail.tsx](packages/emails/src/templates/OrganizerPaymentRefundFailedEmail.tsx)
- [packages/emails/src/templates/OrganizerReassignedEmail.tsx](packages/emails/src/templates/OrganizerReassignedEmail.tsx)
- [packages/emails/src/templates/OrganizerRequestedToRescheduleEmail.tsx](packages/emails/src/templates/OrganizerRequestedToRescheduleEmail.tsx)
- [packages/emails/src/templates/OrganizerScheduledEmail.tsx](packages/emails/src/templates/OrganizerScheduledEmail.tsx)
- [packages/emails/templates/organizer-reassigned-email.ts](packages/emails/templates/organizer-reassigned-email.ts)
- [packages/features/CalendarEventBuilder.ts](packages/features/CalendarEventBuilder.ts)
- [packages/features/bookings/lib/handleNewBooking/test/spam-booking.integration-test.ts](packages/features/bookings/lib/handleNewBooking/test/spam-booking.integration-test.ts)
- [packages/features/bookings/lib/service/RegularBookingService.ts](packages/features/bookings/lib/service/RegularBookingService.ts)
- [packages/features/bookings/repositories/BookingRepository.ts](packages/features/bookings/repositories/BookingRepository.ts)
- [packages/features/di/watchlist/containers/watchlist.ts](packages/features/di/watchlist/containers/watchlist.ts)
- [packages/features/eventtypes/lib/defaultEvents.ts](packages/features/eventtypes/lib/defaultEvents.ts)
- [packages/features/eventtypes/lib/getEventTypeById.integration-test.ts](packages/features/eventtypes/lib/getEventTypeById.integration-test.ts)
- [packages/features/eventtypes/lib/getEventTypeById.ts](packages/features/eventtypes/lib/getEventTypeById.ts)
- [packages/features/eventtypes/lib/getEventTypesByViewer.ts](packages/features/eventtypes/lib/getEventTypesByViewer.ts)
- [packages/features/eventtypes/repositories/eventTypeRepository.ts](packages/features/eventtypes/repositories/eventTypeRepository.ts)
- [packages/features/profile/repositories/ProfileRepository.ts](packages/features/profile/repositories/ProfileRepository.ts)
- [packages/features/users/repositories/UserRepository.ts](packages/features/users/repositories/UserRepository.ts)
- [packages/features/watchlist/lib/repository/GlobalWatchlistRepository.test.ts](packages/features/watchlist/lib/repository/GlobalWatchlistRepository.test.ts)
- [packages/features/watchlist/lib/repository/GlobalWatchlistRepository.ts](packages/features/watchlist/lib/repository/GlobalWatchlistRepository.ts)
- [packages/features/watchlist/lib/repository/WatchlistRepository.ts](packages/features/watchlist/lib/repository/WatchlistRepository.ts)
- [packages/features/watchlist/lib/service/AdminWatchlistOperationsService.test.ts](packages/features/watchlist/lib/service/AdminWatchlistOperationsService.test.ts)
- [packages/features/watchlist/lib/service/AdminWatchlistOperationsService.ts](packages/features/watchlist/lib/service/AdminWatchlistOperationsService.ts)
- [packages/prisma/selects/user.ts](packages/prisma/selects/user.ts)
- [packages/trpc/server/routers/viewer/admin/lockUserAccount.handler.test.ts](packages/trpc/server/routers/viewer/admin/lockUserAccount.handler.test.ts)
- [packages/trpc/server/routers/viewer/admin/lockUserAccount.handler.ts](packages/trpc/server/routers/viewer/admin/lockUserAccount.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/get.handler.ts](packages/trpc/server/routers/viewer/eventTypes/get.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/getActiveOnOptions.handler.ts](packages/trpc/server/routers/viewer/eventTypes/getActiveOnOptions.handler.ts)
- [packages/trpc/server/routers/viewer/me/checkForInvalidAppCredentials.ts](packages/trpc/server/routers/viewer/me/checkForInvalidAppCredentials.ts)
- [packages/trpc/server/routers/viewer/me/get.handler.ts](packages/trpc/server/routers/viewer/me/get.handler.ts)
- [packages/trpc/server/routers/viewer/ooo/outOfOffice.utils.ts](packages/trpc/server/routers/viewer/ooo/outOfOffice.utils.ts)
- [packages/types/Calendar.d.ts](packages/types/Calendar.d.ts)

</details>



This page details the Repository pattern implemented across the Cal.com codebase, focusing on its structure, naming conventions, and how data access is managed through dependency injection. It covers key repositories like `BookingRepository`, `UserRepository`, and `EventTypeRepository`, and illustrates how services interact with these repositories to perform data operations.

## Purpose and Scope

The Repository pattern abstracts the data layer from the business logic, providing a clean API for data access. This separation makes the codebase more maintainable, testable, and flexible to changes in the underlying data storage technology (currently Prisma with PostgreSQL). This page explains how repositories are structured, instantiated, and consumed by higher-level services.

## Repository Naming Conventions

Repositories in Cal.com follow a clear naming convention: `Prisma<Entity>Repository`. However, in practice, the `Prisma` prefix is often omitted, and repositories are named `<Entity>Repository`. For example, `BookingRepository` handles operations related to `Booking` entities.

All repositories are located under `packages/features/<feature-name>/repositories/`.

Sources:
- [packages/features/bookings/repositories/BookingRepository.ts:12]()
- [packages/features/users/repositories/UserRepository.ts:123]()
- [packages/features/eventtypes/repositories/eventTypeRepository.ts:81]()
- [packages/features/profile/repositories/ProfileRepository.ts:94]()

## Dependency Injection and Instantiation

Repositories are typically instantiated with a `PrismaClient` instance. While some parts of the codebase use manual instantiation, newer features leverage `ioctopus` for dependency injection.

### Repository Instantiation

The standard pattern involves passing the Prisma client via the constructor:

```typescript
export class UserRepository {
  constructor(private prismaClient: PrismaClient) {}
  // ... methods ...
}
```
[packages/features/users/repositories/UserRepository.ts:123-125]()

### Diagram: Data Access Layer Architecture

This diagram bridges the "Natural Language Space" of scheduling concepts to the "Code Entity Space" of the repository implementation.

```mermaid
graph TD
    subgraph "Code Entity Space"
        PR["prisma (PrismaClient)"]
        UR["UserRepository"]
        BR["BookingRepository"]
        ER["EventTypeRepository"]
        PROF["ProfileRepository"]
    end

    subgraph "Natural Language Space"
        User["User Identity"]
        Booking["Scheduled Meeting"]
        ET["Event Configuration"]
        Org["Organization Profile"]
    end

    PR --> UR
    PR --> BR
    PR --> ER
    PR --> PROF

    UR -.-> User
    BR -.-> Booking
    ER -.-> ET
    PROF -.-> Org
```

Sources:
- [packages/features/users/repositories/UserRepository.ts:123-125]()
- [packages/features/bookings/repositories/BookingRepository.ts:47]()
- [packages/features/eventtypes/repositories/eventTypeRepository.ts:82]()
- [packages/features/profile/repositories/ProfileRepository.ts:97-99]()

## Key Repositories

### `BookingRepository`

The `BookingRepository` [packages/features/bookings/repositories/BookingRepository.ts:11]() is responsible for all data access operations related to `Booking` entities. It handles complex queries for availability and meeting lifecycle management.

Key methods include:
- `getBookingForCalEventBuilder`: Fetches a booking with all relations (User, EventType, Attendees) required to build a `CalendarEvent` [packages/features/bookings/repositories/BookingRepository.ts:167-275]().
- `buildWhereClauseForActiveBookings`: Constructs a `Prisma.BookingWhereInput` object to filter active bookings based on `eventTypeId`, `startDate`, `endDate`, and associated users [packages/features/bookings/repositories/BookingRepository.ts:111-165]().

Sources:
- [packages/features/bookings/repositories/BookingRepository.ts:11]()
- [packages/features/bookings/repositories/BookingRepository.ts:111-165]()
- [packages/features/bookings/repositories/BookingRepository.ts:167-275]()

### `UserRepository`

The `UserRepository` [packages/features/users/repositories/UserRepository.ts:123]() manages data operations for `User` entities. It handles fetching user details, including their associated teams and profiles.

Key methods include:
- `findTeamsByUserId`: Retrieves teams a user belongs to, filtering for accepted memberships [packages/features/users/repositories/UserRepository.ts:126-147]().
- `findOrganizations`: Specifically retrieves organization-type teams for a user [packages/features/users/repositories/UserRepository.ts:149-163]().
- `findUsersByUsername`: Finds users by usernames within a specific organization context (`orgSlug`) [packages/features/users/repositories/UserRepository.ts:168-199]().

Sources:
- [packages/features/users/repositories/UserRepository.ts:123]()
- [packages/features/users/repositories/UserRepository.ts:126-147]()
- [packages/features/users/repositories/UserRepository.ts:168-199]()

### `EventTypeRepository`

The `EventTypeRepository` [packages/features/eventtypes/repositories/eventTypeRepository.ts:81]() manages `EventType` entities, which define the scheduling rules for users and teams.

Key methods include:
- `findAllByUpId`: Finds all event types associated with a Universal Profile ID (`upId`), supporting both user and team-level event types [packages/features/eventtypes/repositories/eventTypeRepository.ts:169-233]().
- `create`: Creates a new event type with associated `calVideoSettings` [packages/features/eventtypes/repositories/eventTypeRepository.ts:154-161]().
- `findParentEventTypeId`: Used in managed event type logic to trace child event types back to their parent [packages/features/eventtypes/repositories/eventTypeRepository.ts:84-98]().

Sources:
- [packages/features/eventtypes/repositories/eventTypeRepository.ts:81]()
- [packages/features/eventtypes/repositories/eventTypeRepository.ts:84-98]()
- [packages/features/eventtypes/repositories/eventTypeRepository.ts:154-161]()
- [packages/features/eventtypes/repositories/eventTypeRepository.ts:169-233]()

### `ProfileRepository`

The `ProfileRepository` [packages/features/profile/repositories/ProfileRepository.ts:94]() handles the multi-tenant identity layer via `Profile` entities.

Key methods include:
- `getLookupTarget`: Parses a `upId` (Universal Profile ID) string (e.g., `usr-123` or `prof-uuid`) into a structured `LookupTarget` object [packages/features/profile/repositories/ProfileRepository.ts:148-177]().
- `findByUpIdWithAuth`: Finds a profile while ensuring the requesting user has the appropriate permissions [packages/features/eventtypes/lib/getEventTypesByViewer.ts:48]().

Sources:
- [packages/features/profile/repositories/ProfileRepository.ts:94]()
- [packages/features/profile/repositories/ProfileRepository.ts:148-177]()
- [packages/features/eventtypes/lib/getEventTypesByViewer.ts:48]()

## Service Consumption Pattern

Services encapsulate business logic and consume one or more repositories. This prevents "leaking" database-specific logic into the application layer.

### Diagram: Booking Service Data Flow

This diagram shows how `RegularBookingService` coordinates multiple repositories to fulfill a booking request.

```mermaid
graph LR
    subgraph "Service Layer"
        RBS["RegularBookingService"]
    end

    subgraph "Repository Layer"
        UR["UserRepository"]
        BR["BookingRepository"]
        PROF["ProfileRepository"]
    end

    subgraph "Database"
        DB[("PostgreSQL (Prisma)")]
    end

    RBS --> UR
    RBS --> BR
    RBS --> PROF
    UR --> DB
    BR --> DB
    PROF --> DB
```

### Example: `RegularBookingService` Implementation

The `RegularBookingService` imports and utilizes repositories to validate users and persist booking data.

```typescript
import { ProfileRepository } from "@calcom/features/profile/repositories/ProfileRepository";
import { UsersRepository } from "@calcom/features/users/users.repository";
import { BookingRepository } from "../../repositories/BookingRepository";

// ... usage within service methods ...
```
[packages/features/bookings/lib/service/RegularBookingService.ts:42-45]()

### Data Access in Viewers (tRPC)

The tRPC layer often instantiates repositories directly to fetch data for the UI. For example, `getEventTypesByViewer` uses `EventTypeRepository`, `MembershipRepository`, and `UserRepository` to aggregate data for the user's dashboard [packages/features/eventtypes/lib/getEventTypesByViewer.ts:75-132]().

Sources:
- [packages/features/bookings/lib/service/RegularBookingService.ts:42-45]()
- [packages/features/eventtypes/lib/getEventTypesByViewer.ts:75-132]()
- [packages/features/CalendarEventBuilder.ts:97-101]()

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/auth/error/page.tsx](apps/web/app/(use-page-wrapper)/auth/error/page.tsx)
- [apps/web/modules/settings/security/two-factor-auth-view.tsx](apps/web/modules/settings/security/two-factor-auth-view.tsx)
- [apps/web/modules/users/components/AdminPasswordBanner.test.tsx](apps/web/modules/users/components/AdminPasswordBanner.test.tsx)
- [apps/web/modules/users/components/AdminPasswordBanner.tsx](apps/web/modules/users/components/AdminPasswordBanner.tsx)
- [packages/features/auth/lib/getServerSession.ts](packages/features/auth/lib/getServerSession.ts)
- [packages/features/auth/lib/next-auth-options.test.ts](packages/features/auth/lib/next-auth-options.test.ts)
- [packages/features/auth/lib/next-auth-options.ts](packages/features/auth/lib/next-auth-options.ts)
- [packages/features/auth/lib/userFromSessionUtils.ts](packages/features/auth/lib/userFromSessionUtils.ts)
- [packages/features/data-table/__tests__/filterSegments/create.test.ts](packages/features/data-table/__tests__/filterSegments/create.test.ts)
- [packages/features/data-table/__tests__/filterSegments/delete.test.ts](packages/features/data-table/__tests__/filterSegments/delete.test.ts)
- [packages/features/data-table/__tests__/filterSegments/get.test.ts](packages/features/data-table/__tests__/filterSegments/get.test.ts)
- [packages/features/data-table/__tests__/filterSegments/update.test.ts](packages/features/data-table/__tests__/filterSegments/update.test.ts)
- [packages/features/schedules/services/ScheduleService.ts](packages/features/schedules/services/ScheduleService.ts)
- [packages/prisma/index.ts](packages/prisma/index.ts)
- [packages/trpc/server/middlewares/sessionMiddleware.ts](packages/trpc/server/middlewares/sessionMiddleware.ts)
- [packages/trpc/server/routers/publicViewer/procedures/event.ts](packages/trpc/server/routers/publicViewer/procedures/event.ts)
- [packages/types/next-auth.d.ts](packages/types/next-auth.d.ts)

</details>



The Cal.diy authentication system is a multi-layered architecture designed to support diverse identity providers, multi-tenant organizations, and secure API access. It primarily leverages **NextAuth.js** for the web application and a custom **NestJS-based** layer for the Platform API (v2).

## System Architecture

The authentication flow bridges the web application session (NextAuth) with the backend data layer (Prisma). It ensures that users are not only identified but also authorized based on their organizational context and security status (e.g., 2FA enforcement).

### Auth Flow & Entity Mapping
The following diagram illustrates how high-level authentication concepts map to specific code entities and how they interact during a session lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLogin["User Login"]
        SessionMgmt["Session Management"]
        AccessControl["Access Control"]
    end

    subgraph "Code Entity Space"
        NP["next-auth-options.ts"]
        GSS["getServerSession.ts"]
        GUS["getUserSession.ts"]
        SMW["sessionMiddleware.ts"]
        UR["UserRepository.ts"]
        PA["Prisma Client Extensions"]
    end

    UserLogin --> NP
    NP -- "validates via" --> UR
    SessionMgmt --> GSS
    GSS -- "caches in" --> LRU["LRUCache"]
    AccessControl --> SMW
    SMW -- "calls" --> GUS
    GUS -- "fetches" --> GSS
    UR -- "respects" --> PA
```
**Sources:** [packages/features/auth/lib/next-auth-options.ts:151-163](), [packages/features/auth/lib/getServerSession.ts:26-42](), [packages/trpc/server/middlewares/sessionMiddleware.ts:7-17](), [packages/prisma/index.ts:79-83]()

---

## Web Authentication (NextAuth.js)

The core of the web application's identity management is built on NextAuth.js. It supports multiple `IdentityProviders` including Google, Azure AD (OIDC), SAML, and standard Credentials (Email/Password).

- **Identity Providers:** Managed via `getIdentityProvider` and configured within the `AuthOptions` [packages/features/auth/lib/next-auth-options.ts:5-51]().
- **Session Strategy:** Uses JWT-based sessions. The `getServerSession` implementation is a slimmed-down, high-performance version that utilizes an `LRUCache` to minimize database hits for session validation [packages/features/auth/lib/getServerSession.ts:26-39]().
- **Security States:** Includes logic for `INACTIVE_ADMIN`, a state where a user has administrative privileges but hasn't met security requirements like 2FA or a strong password [packages/types/next-auth.d.ts:43-45](). This state is communicated to the user via the `AdminPasswordBanner` [apps/web/modules/users/components/AdminPasswordBanner.tsx:32-35]().

For details, see [NextAuth.js Configuration & Session Management](#3.1).

**Sources:** [packages/features/auth/lib/next-auth-options.ts:47-50](), [packages/features/auth/lib/getServerSession.ts:57-62](), [apps/web/modules/users/components/AdminPasswordBanner.tsx:9-30]()

---

## Authorization & Guards

Authorization is enforced at multiple levels, primarily through tRPC middlewares for the web app and NestJS guards for the API.

### tRPC Middlewares
The system uses specialized middlewares to protect procedures:
- `isAuthed`: Basic check to ensure a valid session and user exist [packages/trpc/server/middlewares/sessionMiddleware.ts:7-24]().
- `isAdminMiddleware`: Restricts access to global platform admins [packages/trpc/server/middlewares/sessionMiddleware.ts:26-32]().
- `isOrgAdminMiddleware`: Restricts access to organization-level owners or admins [packages/trpc/server/middlewares/sessionMiddleware.ts:35-41]().

### Data Access Security
Security is also enforced at the database level using Prisma extensions. The `excludeLockedUsersExtension` automatically prevents locked accounts from being returned in standard queries, ensuring that even if a session exists, a locked user cannot perform operations [packages/prisma/index.ts:68-83]().

**Sources:** [packages/trpc/server/middlewares/sessionMiddleware.ts:7-41](), [packages/prisma/index.ts:68-83]()

---

## API v2 Authentication

The Platform API (v2) operates independently of the web session, utilizing its own authentication strategies tailored for headless integration.

- **Strategies:** Supports API Keys and OAuth 2.0 Bearer tokens.
- **Client Types:** Distinguishes between standard `OAuthClient` and `PlatformOAuthClient` for managed infrastructure.
- **Permission Guards:** Uses a granular role-based access control (RBAC) system to manage permissions across different API domains.

For details, see [API v2 Authentication & OAuth Clients](#3.2).

---

## Authentication State Machine

The following diagram shows the transition of a user from an unauthenticated state to an active session, including security checks and organizational logic.

```mermaid
stateDiagram-v2
    [*] --> Unauthenticated
    Unauthenticated --> Authenticating : "Credentials / OAuth"
    Authenticating --> Locked : "Account Locked (Prisma Extension)"
    Authenticating --> InactiveAdmin : "Admin missing 2FA/Password"
    Authenticating --> Authenticated : "Success"
    
    state Authenticated {
        [*] --> SessionActive
        SessionActive --> SessionCached : "LRUCache.set()"
        SessionActive --> OrgJoined : "Auto-link via domain"
    }
    
    InactiveAdmin --> AdminBanner : "Display Warning"
    AdminBanner --> Authenticated : "Security Requirements Met"
    Locked --> AuthErrorPage : "Display Error"
```
**Sources:** [packages/features/auth/lib/next-auth-options.ts:170-172](), [packages/features/auth/lib/getServerSession.ts:147-151](), [apps/web/modules/users/components/AdminPasswordBanner.tsx:32-35](), [packages/features/auth/lib/next-auth-options.ts:129-145]()

---

## Key Components

| Component | Description | File Path |
| :--- | :--- | :--- |
| `authorizeCredentials` | Validates email/password, checks rate limits, and account locks. | [packages/features/auth/lib/next-auth-options.ts:151]() |
| `getServerSession` | High-performance session retrieval with LRU caching and profile enrichment. | [packages/features/auth/lib/getServerSession.ts:39]() |
| `getUserSession` | Utility to extract user and session data from tRPC context. | [packages/trpc/server/middlewares/sessionMiddleware.ts:10]() |
| `AdminPasswordBanner` | UI component that warns admins in the `INACTIVE_ADMIN` state. | [apps/web/modules/users/components/AdminPasswordBanner.tsx:32]() |
| `TwoFactorAuthView` | Client-side view for managing 2FA status and triggering session refreshes. | [apps/web/modules/settings/security/two-factor-auth-view.tsx:27]() |

**Sources:** [packages/features/auth/lib/next-auth-options.ts:151](), [packages/features/auth/lib/getServerSession.ts:39](), [packages/trpc/server/middlewares/sessionMiddleware.ts:10](), [apps/web/modules/users/components/AdminPasswordBanner.tsx:32](), [apps/web/modules/settings/security/two-factor-auth-view.tsx:27]()

---

# Page: NextAuth.js Configuration & Session Management

# NextAuth.js Configuration & Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/auth/error/page.tsx](apps/web/app/(use-page-wrapper)/auth/error/page.tsx)
- [apps/web/lib/signup/getServerSideProps.tsx](apps/web/lib/signup/getServerSideProps.tsx)
- [apps/web/modules/auth/login-view.tsx](apps/web/modules/auth/login-view.tsx)
- [apps/web/modules/onboarding/getting-started/onboarding-view.tsx](apps/web/modules/onboarding/getting-started/onboarding-view.tsx)
- [apps/web/modules/onboarding/hooks/useSubmitPersonalOnboarding.ts](apps/web/modules/onboarding/hooks/useSubmitPersonalOnboarding.ts)
- [apps/web/modules/onboarding/personal/calendar/personal-calendar-view.tsx](apps/web/modules/onboarding/personal/calendar/personal-calendar-view.tsx)
- [apps/web/modules/settings/security/two-factor-auth-view.tsx](apps/web/modules/settings/security/two-factor-auth-view.tsx)
- [apps/web/modules/signup-view.tsx](apps/web/modules/signup-view.tsx)
- [apps/web/modules/users/components/AdminPasswordBanner.test.tsx](apps/web/modules/users/components/AdminPasswordBanner.test.tsx)
- [apps/web/modules/users/components/AdminPasswordBanner.tsx](apps/web/modules/users/components/AdminPasswordBanner.tsx)
- [apps/web/playwright/ab-tests-redirect.e2e.ts](apps/web/playwright/ab-tests-redirect.e2e.ts)
- [apps/web/playwright/onboarding.e2e.ts](apps/web/playwright/onboarding.e2e.ts)
- [apps/web/playwright/signup.e2e.ts](apps/web/playwright/signup.e2e.ts)
- [apps/web/public/google-icon-colored.svg](apps/web/public/google-icon-colored.svg)
- [packages/app-store/stripepayment/lib/utils.ts](packages/app-store/stripepayment/lib/utils.ts)
- [packages/emails/lib/sanitizeDisplayName.ts](packages/emails/lib/sanitizeDisplayName.ts)
- [packages/emails/templates/_base-email.ts](packages/emails/templates/_base-email.ts)
- [packages/emails/templates/attendee-verify-email.ts](packages/emails/templates/attendee-verify-email.ts)
- [packages/emails/templates/disabled-app-email.ts](packages/emails/templates/disabled-app-email.ts)
- [packages/emails/templates/slug-replacement-email.ts](packages/emails/templates/slug-replacement-email.ts)
- [packages/features/auth/lib/getServerSession.ts](packages/features/auth/lib/getServerSession.ts)
- [packages/features/auth/lib/next-auth-options.test.ts](packages/features/auth/lib/next-auth-options.test.ts)
- [packages/features/auth/lib/next-auth-options.ts](packages/features/auth/lib/next-auth-options.ts)
- [packages/features/auth/lib/verifyEmail.ts](packages/features/auth/lib/verifyEmail.ts)
- [packages/prisma/index.ts](packages/prisma/index.ts)
- [packages/prisma/migrations/20260213000000_enable_onboarding_v3_globally/migration.sql](packages/prisma/migrations/20260213000000_enable_onboarding_v3_globally/migration.sql)
- [packages/trpc/server/routers/loggedInViewer/addSecondaryEmail.handler.ts](packages/trpc/server/routers/loggedInViewer/addSecondaryEmail.handler.ts)
- [packages/trpc/server/routers/viewer/apiKeys/_router.tsx](packages/trpc/server/routers/viewer/apiKeys/_router.tsx)
- [packages/trpc/server/routers/viewer/auth/_router.tsx](packages/trpc/server/routers/viewer/auth/_router.tsx)
- [packages/trpc/server/routers/viewer/auth/resendVerifyEmail.handler.ts](packages/trpc/server/routers/viewer/auth/resendVerifyEmail.handler.ts)
- [packages/trpc/server/routers/viewer/auth/sendVerifyEmailCode.handler.ts](packages/trpc/server/routers/viewer/auth/sendVerifyEmailCode.handler.ts)
- [packages/trpc/server/routers/viewer/auth/sendVerifyEmailCode.schema.ts](packages/trpc/server/routers/viewer/auth/sendVerifyEmailCode.schema.ts)
- [packages/trpc/server/routers/viewer/deploymentSetup/_router.tsx](packages/trpc/server/routers/viewer/deploymentSetup/_router.tsx)
- [packages/types/next-auth.d.ts](packages/types/next-auth.d.ts)

</details>



This page details the authentication architecture of Cal.diy, centered around a highly customized implementation of NextAuth.js. It covers the identity provider configurations, session enrichment logic, and specialized security states like 2FA enforcement and administrative restrictions.

## Overview of Auth Configuration

The core of the authentication system is defined in the `getOptions` logic (exported as `nextAuthOptions`), which configures providers, callbacks, and a custom database adapter. The system is designed to handle multi-tenant environments (Organizations), identity merging, and strict security requirements for administrative accounts.

### Key Components
- **Custom Adapter**: `CalComAdapter` bridges NextAuth's internal expectations with the Cal.diy Prisma schema [packages/features/auth/lib/next-auth-options.ts:55]().
- **Identity Providers**: Supports Google, Azure AD (Office 365), SAML, and standard Credentials (Email/Password) [packages/features/auth/lib/next-auth-options.ts:47-50]().
- **Session Caching**: An LRU cache is utilized to minimize database hits during session validation [packages/features/auth/lib/getServerSession.ts:26]().

Sources: [packages/features/auth/lib/next-auth-options.ts:1-100](), [packages/features/auth/lib/getServerSession.ts:26-38]()

---

## Identity Providers & Identity Merging

Cal.diy supports several authentication methods. The system includes logic to automatically link accounts or join organizations based on email domains.

### Provider Implementations
1.  **Google & Azure AD**: Configured with specific scopes for calendar access (`GOOGLE_CALENDAR_SCOPES`, `MICROSOFT_CALENDAR_SCOPES`) [packages/features/auth/lib/next-auth-options.ts:19-24]().
2.  **Credentials Provider**: Uses `authorizeCredentials` to validate email/password against the `UserRepository`. It includes rate limiting via `checkRateLimitAndThrowError` [packages/features/auth/lib/next-auth-options.ts:151-174]().
3.  **SAML**: Managed through the `getIdentityProvider` utility to handle enterprise SSO [packages/features/auth/lib/next-auth-options.ts:5]().

### Auto-Merge & Org Auto-Join
When a user signs in via an external provider (OAuth), the system checks if the email domain matches a verified organization with `orgAutoAcceptEmail` enabled. If a match is found, the user is automatically associated with that `orgId` [packages/features/auth/lib/next-auth-options.ts:129-145]().

**Identity Flow Diagram**
```mermaid
sequenceDiagram
    participant U as "User (Browser)"
    participant NA as "NextAuth (lib/next-auth-options.ts)"
    participant P as "Identity Provider (Google/Azure)"
    participant DB as "PrismaClient (prisma/index.ts)"

    U->>NA: "Click Login with Google"
    NA->>P: "Redirect to OAuth Flow"
    P-->>NA: "Return ExtendedOAuthProfile"
    NA->>DB: "checkIfUserShouldBelongToOrg(email)"
    DB-->>NA: "orgId (if domain matches orgAutoAcceptEmail)"
    NA->>DB: "UserRepository.findByEmailAndIncludeProfilesAndPassword"
    alt "User Exists"
        NA->>DB: "Update Account/Profile"
    else "New User"
        NA->>DB: "Create User + Profile + Org Membership"
    end
    NA-->>U: "Set Session Cookie"
```
Sources: [packages/features/auth/lib/next-auth-options.ts:129-145](), [packages/features/auth/lib/next-auth-options.ts:161-163](), [packages/features/auth/lib/next-auth-options.ts:62-65]()

---

## Session Management & LRU Caching

To avoid excessive database lookups on every request (especially within `getServerSideProps` or API routes), Cal.diy implements a custom `getServerSession` with an in-memory `LRUCache`.

### `getServerSession` Implementation
The function extracts the JWT token using NextAuth's `getToken`. If a session for that token string exists in the `CACHE`, it is returned immediately [packages/features/auth/lib/getServerSession.ts:45-62]().

If not cached:
1.  The `userId` is extracted from the token's `sub` field [packages/features/auth/lib/getServerSession.ts:64]().
2.  The user is fetched from `prisma.user` and enriched with their active profile using `UserRepository.enrichUserWithTheProfile` [packages/features/auth/lib/getServerSession.ts:71-99]().
3.  The session object is constructed, including impersonation data if the token contains `impersonatedBy` info [packages/features/auth/lib/getServerSession.ts:127-145]().
4.  The result is stored in the `LRUCache` (max 1000 entries) [packages/features/auth/lib/getServerSession.ts:26, 147]().

**Session Enrichment Data Structure**
| Field | Source | Description |
| :--- | :--- | :--- |
| `upId` | Token/User | Unique Profile ID (e.g., `usr-123`) [packages/features/auth/lib/getServerSession.ts:87]() |
| `role` | User Table | Permission level (USER, ADMIN, etc.) [packages/features/auth/lib/getServerSession.ts:113]() |
| `org` | Token | Organization metadata for multi-tenant routing [packages/features/auth/lib/getServerSession.ts:118]() |
| `impersonatedBy` | Token | Details of the admin performing impersonation [packages/features/auth/lib/getServerSession.ts:139-143]() |

Sources: [packages/features/auth/lib/getServerSession.ts:26-151](), [packages/types/next-auth.d.ts:12-49]()

---

## Security Enforcement: 2FA & INACTIVE_ADMIN

The system enforces strict security states during the login flow and session creation.

### 2FA Enforcement
During the credentials login flow, if a user has Two-Factor Authentication enabled, the `authorizeCredentials` function triggers a `SecondFactorRequired` error [apps/web/modules/auth/login-view.tsx:166](). The user must then provide a TOTP or backup code to complete the session via the `TwoFactor` or `BackupCode` components [apps/web/modules/auth/login-view.tsx:13-14, 153-171]().

### `INACTIVE_ADMIN` State
This is a specialized role used when a user has the `ADMIN` permission but does not meet mandatory security requirements (e.g., missing 2FA or using an insecure password). 
- **Logic**: The `AdapterUserPresenter` can map a user to `INACTIVE_ADMIN` [packages/features/auth/lib/next-auth-options.ts:72]().
- **Effect**: Users in this state are typically restricted from accessing administrative panels. The reason is tracked via `inactiveAdminReason` ("2fa", "password", or "both") [packages/types/next-auth.d.ts:43-45]().

Sources: [packages/features/auth/lib/next-auth-options.ts:69-80](), [apps/web/modules/auth/login-view.tsx:131-138](), [packages/types/next-auth.d.ts:61-62]()

---

## Data Flow: Authentication to Request Context

The following diagram illustrates how an authenticated request flows from the browser through the NextAuth logic and into the session management layer.

**Auth Context Propagation**
```mermaid
graph TD
    subgraph "Client Side (apps/web/modules/auth/)"
        LoginView["login-view.tsx"] -- "signIn('credentials')" --> NextAuthRoute["/api/auth/[...nextauth]"]
        SignupView["signup-view.tsx"] -- "fetchSignup()" --> SignupAPI["/api/auth/signup"]
    end

    subgraph "Server Side: Auth Logic"
        NextAuthRoute -- "getOptions" --> authorizeCredentials["authorizeCredentials()"]
        authorizeCredentials -- "UserRepository" --> DB[("PrismaClient")]
        NextAuthRoute -- "JWT Callback" --> SessionEnrich["Enrich JWT with Org/Profile"]
    end

    subgraph "Server Side: Session Management"
        GSS["getServerSession.ts"] -- "getToken()" --> JWT["JWT Token"]
        GSS -- "check" --> Cache{"LRUCache"}
        Cache -- "Miss" --> UserRepository["UserRepository.enrichUserWithTheProfile"]
        UserRepository -- "fetch" --> DB
        Cache -- "Hit" --> SessionObject["Session Interface"]
    end
```
Sources: [packages/features/auth/lib/getServerSession.ts:39-48](), [apps/web/modules/auth/login-view.tsx:156-160](), [apps/web/modules/signup-view.tsx:6-10]()

### Signup and Onboarding
New users enter via `signup-view.tsx`, which validates usernames against `fetchUsername` [apps/web/modules/signup-view.tsx:24, 135](). Upon successful account creation, users are redirected to the onboarding flow (`onboarding-view.tsx`) to select a plan (Personal, Team, or Organization) and configure initial settings [apps/web/modules/onboarding/getting-started/onboarding-view.tsx:78-84]().

Sources: [apps/web/modules/signup-view.tsx:1-200](), [apps/web/modules/onboarding/getting-started/onboarding-view.tsx:1-120]()

---

# Page: API v2 Authentication & OAuth Clients

# API v2 Authentication & OAuth Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/v2/src/app.e2e-spec.ts](apps/api/v2/src/app.e2e-spec.ts)
- [apps/api/v2/src/lib/enums/auth-methods.ts](apps/api/v2/src/lib/enums/auth-methods.ts)
- [apps/api/v2/src/lib/is-origin-allowed/is-origin-allowed.spec.ts](apps/api/v2/src/lib/is-origin-allowed/is-origin-allowed.spec.ts)
- [apps/api/v2/src/lib/is-origin-allowed/is-origin-allowed.ts](apps/api/v2/src/lib/is-origin-allowed/is-origin-allowed.ts)
- [apps/api/v2/src/modules/auth/auth.module.ts](apps/api/v2/src/modules/auth/auth.module.ts)
- [apps/api/v2/src/modules/auth/decorators/api-auth-guard-only-allow.decorator.ts](apps/api/v2/src/modules/auth/decorators/api-auth-guard-only-allow.decorator.ts)
- [apps/api/v2/src/modules/auth/decorators/get-user/get-user.decorator.ts](apps/api/v2/src/modules/auth/decorators/get-user/get-user.decorator.ts)
- [apps/api/v2/src/modules/auth/decorators/methods/get-auth-methods.decorator.ts](apps/api/v2/src/modules/auth/decorators/methods/get-auth-methods.decorator.ts)
- [apps/api/v2/src/modules/auth/guards/optional-api-auth/optional-api-auth.guard.ts](apps/api/v2/src/modules/auth/guards/optional-api-auth/optional-api-auth.guard.ts)
- [apps/api/v2/src/modules/auth/guards/roles/roles.guard.ts](apps/api/v2/src/modules/auth/guards/roles/roles.guard.ts)
- [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.e2e-spec.ts](apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.e2e-spec.ts)
- [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts](apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts)
- [apps/api/v2/src/modules/event-types/controllers/event-types-webhooks.controller.ts](apps/api/v2/src/modules/event-types/controllers/event-types-webhooks.controller.ts)
- [apps/api/v2/src/modules/jwt/jwt.service.ts](apps/api/v2/src/modules/jwt/jwt.service.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/outputs/create-managed-user.output.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/outputs/create-managed-user.output.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-webhooks/oauth-client-webhooks.controller.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-webhooks/oauth-client-webhooks.controller.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.e2e-spec.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.e2e-spec.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.e2e-spec.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.e2e-spec.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/responses/KeysResponse.dto.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/responses/KeysResponse.dto.ts)
- [apps/api/v2/src/modules/oauth-clients/guards/oauth-client-guard.ts](apps/api/v2/src/modules/oauth-clients/guards/oauth-client-guard.ts)
- [apps/api/v2/src/modules/oauth-clients/oauth-client.module.ts](apps/api/v2/src/modules/oauth-clients/oauth-client.module.ts)
- [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts](apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts)
- [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts](apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts)
- [apps/api/v2/src/modules/organizations/organizations.module.ts](apps/api/v2/src/modules/organizations/organizations.module.ts)
- [apps/api/v2/src/modules/redis/redis.service.ts](apps/api/v2/src/modules/redis/redis.service.ts)
- [apps/api/v2/src/modules/tokens/tokens.module.ts](apps/api/v2/src/modules/tokens/tokens.module.ts)
- [apps/api/v2/src/modules/tokens/tokens.repository.ts](apps/api/v2/src/modules/tokens/tokens.repository.ts)
- [apps/api/v2/src/modules/tokens/tokens.service.ts](apps/api/v2/src/modules/tokens/tokens.service.ts)
- [apps/api/v2/src/modules/users/users.repository.ts](apps/api/v2/src/modules/users/users.repository.ts)
- [apps/api/v2/src/modules/webhooks/controllers/webhooks.controller.ts](apps/api/v2/src/modules/webhooks/controllers/webhooks.controller.ts)
- [apps/api/v2/src/modules/webhooks/guards/is-oauth-client-webhook-guard.ts](apps/api/v2/src/modules/webhooks/guards/is-oauth-client-webhook-guard.ts)
- [apps/api/v2/src/modules/webhooks/guards/is-user-event-type-webhook-guard.ts](apps/api/v2/src/modules/webhooks/guards/is-user-event-type-webhook-guard.ts)
- [apps/api/v2/src/modules/webhooks/guards/is-user-webhook-guard.ts](apps/api/v2/src/modules/webhooks/guards/is-user-webhook-guard.ts)
- [apps/api/v2/test/fixtures/repository/billing.repository.fixture.ts](apps/api/v2/test/fixtures/repository/billing.repository.fixture.ts)
- [apps/web/app/api/auth/oauth/refreshToken/route.ts](apps/web/app/api/auth/oauth/refreshToken/route.ts)
- [apps/web/app/api/auth/oauth/token/__tests__/route.test.ts](apps/web/app/api/auth/oauth/token/__tests__/route.test.ts)
- [apps/web/app/api/auth/oauth/token/route.ts](apps/web/app/api/auth/oauth/token/route.ts)
- [apps/web/app/api/parseRequestData.ts](apps/web/app/api/parseRequestData.ts)
- [apps/web/modules/auth/oauth2/authorize-view.tsx](apps/web/modules/auth/oauth2/authorize-view.tsx)
- [apps/web/playwright/oauth-provider.e2e.ts](apps/web/playwright/oauth-provider.e2e.ts)
- [packages/features/oauth/repositories/AccessCodeRepository.ts](packages/features/oauth/repositories/AccessCodeRepository.ts)
- [packages/prisma/migrations/20251205111359_add_is_trust_to_o_auth_client/migration.sql](packages/prisma/migrations/20251205111359_add_is_trust_to_o_auth_client/migration.sql)
- [packages/trpc/server/routers/viewer/oAuth/generateAuthCode.handler.ts](packages/trpc/server/routers/viewer/oAuth/generateAuthCode.handler.ts)
- [packages/trpc/server/routers/viewer/oAuth/generateAuthCode.schema.ts](packages/trpc/server/routers/viewer/oAuth/generateAuthCode.schema.ts)

</details>



This page details the authentication and authorization mechanisms for the Cal.diy API v2, which is built on NestJS. It covers the various authentication strategies, the distinction between different types of OAuth clients, the concept of managed users, the OAuth flow, and how permission guards are implemented using roles and permissions.

## API v2 Authentication Strategies

The API v2 supports multiple authentication methods to cater to different use cases, including API keys, OAuth Bearer tokens, and NextAuth.js sessions. The `ApiAuthStrategy` [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:38-142]() is responsible for determining the authentication method used for an incoming request and validating the credentials.

### Authentication Methods

The `AuthMethods` enum [apps/api/v2/src/lib/enums/auth-methods.ts]() defines the possible authentication methods:

*   `API_KEY`: For programmatic access using a static API key.
*   `ACCESS_TOKEN`: For OAuth 2.0 bearer tokens issued by Cal.diy.
*   `OAUTH_CLIENT`: For OAuth client credentials (client ID and client secret).
*   `NEXT_AUTH`: For authenticated users logged in via NextAuth.js sessions.
*   `THIRD_PARTY_ACCESS_TOKEN`: For tokens issued by external identity providers.

The `ApiAuthStrategy` [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:54-142]() inspects request headers and parameters to identify the authentication method.

### API Key Authentication

API key authentication involves providing a secret key in the `Authorization` header as a Bearer token. The `ApiAuthStrategy` [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:89-92]() validates this key against stored API keys using the `ApiKeysRepository`.

### OAuth Bearer Token Authentication

OAuth Bearer tokens are used for authenticated user access. These tokens are typically obtained through an OAuth flow. The `ApiAuthStrategy` [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:92]() validates these tokens by checking their expiry and ensuring they are associated with a valid user and OAuth client.

### OAuth Client Credentials Authentication

This method is used by OAuth clients to authenticate themselves directly using their `clientId` and `clientSecret`. These are typically passed in custom headers: `X-CAL-CLIENT-ID` and `X-CAL-SECRET-KEY` [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts:47-50](). The `ApiAuthStrategy` [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:72-75]() validates these credentials.

### NextAuth.js Session Authentication

For requests originating from the web application, NextAuth.js sessions can be used for authentication. The `ApiAuthStrategy` [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:113-118]() extracts the JWT token from the request and validates it using the NextAuth secret.

### Authentication Flow

The `authenticate` method [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:55-142]() in `ApiAuthStrategy` orchestrates the authentication process:

1.  It checks for `X-CAL-CLIENT-ID` and `X-CAL-SECRET-KEY` headers for OAuth client credentials [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:58-60]().
2.  If a `Bearer` token is present, it attempts to validate it as an API key or an OAuth access token [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:77-92]().
3.  If no other method is found, it attempts to authenticate using a NextAuth.js session token [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:113-118]().

#### API Authentication Strategy
```mermaid
graph TD
    A["Request Arrives"] --> B{"Check for X-CAL-CLIENT-ID & X-CAL-SECRET-KEY headers?"};
    B -- "Yes" --> C{"Validate OAuth Client Credentials"};
    C -- "Valid" --> D["Auth Method: OAUTH_CLIENT"];
    C -- "Invalid" --> E{"Error: Unauthorized"};

    B -- "No" --> F{"Check for Authorization: Bearer header?"};
    F -- "Yes" --> G{"Is it an API Key?"};
    G -- "Yes" --> H{"Validate API Key"};
    H -- "Valid" --> I["Auth Method: API_KEY"];
    H -- "Invalid" --> E;

    G -- "No" --> J{"Is it an OAuth Access Token?"};
    J -- "Yes" --> K{"Validate OAuth Access Token"};
    K -- "Valid" --> L["Auth Method: ACCESS_TOKEN"];
    K -- "Invalid" --> M{"Is it a Third-Party Access Token?"};
    M -- "Yes" --> N{"Validate Third-Party Access Token"};
    N -- "Valid" --> O["Auth Method: THIRD_PARTY_ACCESS_TOKEN"];
    N -- "Invalid" --> E;
    M -- "No" --> E;

    F -- "No" --> P{"Check for NextAuth.js Session Token?"};
    P -- "Yes" --> Q{"Validate NextAuth.js Session Token"};
    Q -- "Valid" --> R["Auth Method: NEXT_AUTH"];
    Q -- "Invalid" --> E;
    P -- "No" --> E;

    D --> S["Authentication Successful"];
    I --> S;
    L --> S;
    O --> S;
    R --> S;
```
Sources:
- [apps/api/v2/src/modules/auth/strategies/api-auth/api-auth.strategy.ts:38-142]()
- [apps/api/v2/src/lib/enums/auth-methods.ts]()
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts:47-50]()

## OAuthClient vs PlatformOAuthClient

The codebase distinguishes between standard OAuth clients and platform-level clients:

*   **`OAuthClient`**: Standard OAuth clients used for user-facing integrations. They involve user consent for accessing data. The `apps/web/playwright/oauth-provider.e2e.ts` [apps/web/playwright/oauth-provider.e2e.ts:47-124]() test demonstrates the flow for creating and using such a client.
*   **`PlatformOAuthClient`**: Internal or platform-managed OAuth clients. They are used for managing "managed users" and have elevated permissions within an organization [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:28-30]().

The `OAuthClientRepository` [apps/api/v2/src/modules/oauth-clients/oauth-client.repository.ts]() handles data access for both types of clients.

Sources:
- [apps/web/playwright/oauth-provider.e2e.ts:47-124]()
- [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:28-110]()

## Managed Users

Managed users are account entities created and controlled by a `PlatformOAuthClient` within a specific organization. They are used for platform integrations where an external system provisions accounts programmatically.

The `OAuthClientUsersService` [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:16-162]() manages these users:

*   **Creation**: `createOAuthClientUser` [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:28-110]() creates a new user, connects them to the organization, and generates initial tokens.
    *   **Email Formatting**: Emails are uniquely identified using `getOAuthUserEmail` [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:155-161](), which appends the `oAuthClientId` to the username (e.g., `user+clientId@domain.com`).
*   **Management**: The `OAuthClientUsersController` [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts:40-177]() provides REST endpoints for managed user CRUD.
*   **Deprecation**: These endpoints are currently marked as deprecated [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts:45]().

The `UsersRepository` provides specialized lookups like `findManagedUsersByOAuthClientIdAndEmails` [apps/api/v2/src/modules/users/users.repository.ts:216-241]().

#### Managed User Creation Flow
```mermaid
sequenceDiagram
    actor APIClient
    participant "OAuthClientUsersController" as CTRL
    participant "OAuthClientUsersService" as SVC
    participant "createNewUsersConnectToOrgIfExists" as LIB
    participant "UsersRepository" as REPO
    participant "TokensRepository" as TOKENS

    APIClient->>CTRL: POST /v2/oauth-clients/:clientId/users
    CTRL->>SVC: createOAuthClientUser(client, body)
    SVC->>SVC: getOAuthUserEmail(clientId, body.email)
    SVC->>LIB: createNewUsersConnectToOrgIfExists(config)
    LIB-->>SVC: createdUser
    SVC->>REPO: addToOAuthClient(createdUser.id, clientId)
    SVC->>TOKENS: createOAuthTokens(clientId, user.id)
    TOKENS-->>SVC: tokens
    SVC-->>CTRL: {user, tokens}
    CTRL-->>APIClient: 201 Created
```
Sources:
- [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:28-110]()
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts:40-177]()
- [apps/api/v2/src/modules/users/users.repository.ts:216-241]()

## OAuth Flow Controller

The `OAuthFlowController` [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:41-135]() implements the standard OAuth 2.0 authorization code flow.

### Authorization (`/authorize`)

*   Users access the `/authorize` endpoint [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:48-81]().
*   The `Authorize` React component [apps/web/modules/auth/oauth2/authorize-view.tsx:19-201]() displays the consent UI.
*   Upon approval, `TokensRepository.createAuthorizationToken` [apps/api/v2/src/modules/tokens/tokens.repository.ts:21-35]() generates a short-lived code.

### Token Exchange (`/exchange`)

*   Clients POST to `/exchange` [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:83-106]() with the authorization code.
*   `OAuthFlowService.exchangeAuthorizationToken` [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts:30-50]() validates the code and client secret.
*   `TokensRepository.createOAuthTokens` [apps/api/v2/src/modules/tokens/tokens.repository.ts:55-93]() issues JWT-based access and refresh tokens.

### Token Refresh (`/refresh`)

*   The `/refresh` endpoint [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:108-134]() handles token renewal.
*   Cal.diy uses **refresh token rotation** [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:119-120]().
*   `TokensRepository.refreshOAuthTokens` [apps/api/v2/src/modules/tokens/tokens.repository.ts:171-210]() invalidates the old refresh token and issues a new pair.

Sources:
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:37-134]()
- [apps/api/v2/src/modules/tokens/tokens.repository.ts:55-93]()
- [apps/api/v2/src/modules/tokens/tokens.repository.ts:171-210]()

## Permission Guards (Roles, Permissions)

Authorization is enforced via NestJS Guards and custom decorators.

### `ApiAuthGuard`
A global guard that utilizes `ApiAuthStrategy` to ensure the request is authenticated [apps/api/v2/src/modules/auth/guards/api-auth/api-auth.guard.ts]().

### `MembershipRoles` and `RolesGuard`
*   **Decorator**: `@MembershipRoles` [apps/api/v2/src/modules/auth/decorators/roles/membership-roles.decorator.ts]() defines the required `MembershipRole` (e.g., `ADMIN`, `OWNER`).
*   **Guard**: `RolesGuard` [apps/api/v2/src/modules/auth/guards/roles/roles.guard.ts]() verifies the user's role within the organization context.

### `OAuthClientGuard`
Ensures the client ID in the request parameters exists and belongs to the current organization [apps/api/v2/src/modules/oauth-clients/guards/oauth-client-guard.ts]().

#### API v2 Authorization Flow
```mermaid
graph TD
    A["Incoming Request"] --> B{"ApiAuthGuard"};
    B -- "Authenticated" --> C{"OAuthClientGuard (if :clientId present)"};
    C -- "Valid Client" --> D{"RolesGuard (if @MembershipRoles used)"};
    D -- "Authorized" --> E["Execute Controller Handler"];
    B -- "Fail" --> F["401 Unauthorized"];
    C -- "Fail" --> G["404 Not Found / 403 Forbidden"];
    D -- "Fail" --> H["403 Forbidden"];
```
Sources:
- [apps/api/v2/src/modules/auth/guards/api-auth/api-auth.guard.ts]()
- [apps/api/v2/src/modules/auth/guards/roles/roles.guard.ts]()
- [apps/api/v2/src/modules/oauth-clients/guards/oauth-client-guard.ts]()

---

# Page: Scheduling Engine

# Scheduling Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/test/lib/getSchedule.test.ts](apps/web/test/lib/getSchedule.test.ts)
- [apps/web/test/lib/getSchedule/calendarEvents.test.ts](apps/web/test/lib/getSchedule/calendarEvents.test.ts)
- [apps/web/test/lib/getSchedule/delegation-credential.test.ts](apps/web/test/lib/getSchedule/delegation-credential.test.ts)
- [apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts](apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts)
- [apps/web/test/lib/getSchedule/restrictionSchedule.test.ts](apps/web/test/lib/getSchedule/restrictionSchedule.test.ts)
- [apps/web/test/lib/getSchedule/selectedSlots.test.ts](apps/web/test/lib/getSchedule/selectedSlots.test.ts)
- [packages/features/bookings/lib/client/booking-event-form/booking-to-mutation-input-mapper.tsx](packages/features/bookings/lib/client/booking-event-form/booking-to-mutation-input-mapper.tsx)
- [packages/features/bookings/types.ts](packages/features/bookings/types.ts)
- [packages/features/eventtypes/lib/getPublicEvent.ts](packages/features/eventtypes/lib/getPublicEvent.ts)
- [packages/features/eventtypes/lib/types.ts](packages/features/eventtypes/lib/types.ts)
- [packages/lib/server/eventTypeSelect.ts](packages/lib/server/eventTypeSelect.ts)
- [packages/lib/test/builder.ts](packages/lib/test/builder.ts)
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts](packages/platform/atoms/event-types/hooks/useEventTypeForm.ts)
- [packages/platform/atoms/hooks/useAvailableSlots.ts](packages/platform/atoms/hooks/useAvailableSlots.ts)
- [packages/platform/types/embed.ts](packages/platform/types/embed.ts)
- [packages/prisma/schema.prisma](packages/prisma/schema.prisma)
- [packages/prisma/zod-utils.ts](packages/prisma/zod-utils.ts)
- [packages/trpc/server/routers/viewer/eventTypes/types.ts](packages/trpc/server/routers/viewer/eventTypes/types.ts)
- [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts](packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts)
- [packages/trpc/server/routers/viewer/slots/reserveSlot.handler.test.ts](packages/trpc/server/routers/viewer/slots/reserveSlot.handler.test.ts)
- [packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts](packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts)
- [packages/trpc/server/routers/viewer/slots/types.ts](packages/trpc/server/routers/viewer/slots/types.ts)
- [packages/trpc/server/routers/viewer/slots/util.ts](packages/trpc/server/routers/viewer/slots/util.ts)

</details>



The Scheduling Engine is the core of Cal.com, responsible for defining event types, calculating available time slots, and managing the booking lifecycle. It orchestrates interactions between user configurations, calendar integrations, and various business rules to present bookable times and process appointments.

This page provides a high-level overview of the scheduling engine's major components. For detailed information on each subsystem, please refer to the linked child pages.

## Event Types

Event Types (`EventType` model in [packages/prisma/schema.prisma:156-201]()) are the blueprints for all bookable events in Cal.com. They define crucial aspects of a meeting, such as its duration (`length`), scheduling type (`schedulingType`), buffer times (`beforeEventBuffer`, `afterEventBuffer`), and various booking limits (`bookingLimits`, `durationLimits`). Event types can be configured with custom booking fields (`bookingFields`) to gather specific information from attendees.

The system supports different scheduling types, including `ROUND_ROBIN`, `COLLECTIVE`, and `MANAGED` [packages/prisma/schema.prisma:43-46](), which dictate how hosts are assigned and how availability is aggregated for team events. Event types also manage future booking limits through `periodType` (e.g., `UNLIMITED`, `ROLLING`, `RANGE`) [packages/prisma/schema.prisma:48-52](), allowing administrators to control how far in advance events can be booked.

The `getPublicEvent` resolver [packages/features/eventtypes/lib/getPublicEvent.ts:189-229]() is responsible for fetching and preparing event type data for public display on booking pages, including filtering sensitive information and processing metadata. Users interact with event type configurations through forms managed by `useEventTypeForm` [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:22-34](), which handles validation and submission of changes via tRPC.

For details on event type configuration, booking fields, and the update pipeline, see [Event Types](#4.1).

Sources:
- [packages/prisma/schema.prisma:43-46]()
- [packages/prisma/schema.prisma:48-52]()
- [packages/prisma/schema.prisma:156-201]()
- [packages/features/eventtypes/lib/getPublicEvent.ts:189-229]()
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:22-34]()

## Slot Availability Calculation

The calculation of available time slots is a complex process handled primarily by the `AvailableSlotsService` [packages/trpc/server/routers/viewer/slots/util.ts:143-144]() and the `getSchedule` handler [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts](). This subsystem aggregates availability from multiple sources and applies various constraints to determine when an event can be booked.

The process involves:
1.  **Host Qualification**: Identifying eligible hosts based on the event type's configuration and any specified `teamMemberEmail` for CRM lead skipping [apps/web/test/lib/getSchedule.test.ts:40-172]().
2.  **Busy Time Aggregation**: Collecting busy times from connected calendars, existing bookings, and "Out of Office" (OOO) entries for all qualified hosts.
3.  **Booking and Duration Limits**: Applying limits defined on the event type, such as maximum bookings per day (`bookingLimits`) or total duration of meetings (`durationLimits`) [packages/prisma/zod-utils.ts:67-78]().
4.  **Future Limits**: Enforcing `ROLLING` or `RANGE` period types to restrict how far into the future bookings can be made [apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts:75-223]().
5.  **Selected Slot Reservations**: Managing temporary reservations of slots to prevent double-booking during the booking process [packages/trpc/server/routers/viewer/slots/util.ts:146-155]().
6.  **Timezone Handling**: Correctly converting and displaying slots based on the booker's and host's timezones.
7.  **Caching**: Utilizing Redis to cache availability results for performance optimization [packages/trpc/server/routers/viewer/slots/util.ts:104-140]().

The `AvailableSlotsService` relies on several repositories and services, including `PrismaOOORepository`, `ScheduleRepository`, `ISelectedSlotRepository`, `UserRepository`, `BookingRepository`, `EventTypeRepository`, `CheckBookingLimitsService`, `UserAvailabilityService`, `BusyTimesService`, and `IRedisService` [packages/trpc/server/routers/viewer/slots/util.ts:90-101]().

For a deep dive into how slots are calculated, see [Slot Availability Calculation](#4.2).

Sources:
- [packages/prisma/zod-utils.ts:67-78]()
- [packages/trpc/server/routers/viewer/slots/util.ts:90-101]()
- [packages/trpc/server/routers/viewer/slots/util.ts:104-140]()
- [packages/trpc/server/routers/viewer/slots/util.ts:143-144]()
- [packages/trpc/server/routers/viewer/slots/util.ts:146-155]()
- [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts]()
- [apps/web/test/lib/getSchedule.test.ts:40-172]()
- [apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts:75-223]()

### Scheduling Engine: Slot Availability Calculation Flow

```mermaid
graph TD
    A["Booker Requests Slots"] --> B["getSchedule.handler.ts"]
    B --> C["AvailableSlotsService.getAvailableSlots"]
    C --> C1{"withSlotsCache (Redis)"}
    C1 -- "Cache Hit" --> C2["Return IGetAvailableSlots"]
    C1 -- "Cache Miss" --> D["QualifiedHostsService.findQualifiedHosts"]
    D --> E["getBusyTimesService"]
    E -- "Calendars, Bookings, OOO" --> F["CheckBookingLimitsService"]
    F --> G["isTimeViolatingFutureLimit (ROLLING/RANGE)"]
    G --> H["getSlots (lib/slots.ts)"]
    H --> I["filterBlockedHosts"]
    I --> J["_getReservedSlotsAndCleanupExpired"]
    J --> K["Format & Return Slots"]
    K --> C3["redisClient.set (Cache Miss Update)"]
    C3 --> B
```
Sources:
- [packages/trpc/server/routers/viewer/slots/util.ts:104-140]()
- [packages/trpc/server/routers/viewer/slots/util.ts:143-144]()
- [packages/trpc/server/routers/viewer/slots/util.ts:146-155]()
- [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts]()

## Booking Creation & Lifecycle

The booking creation and lifecycle management encompass the entire process from an attendee selecting a slot to the event being confirmed, rescheduled, or cancelled. The `RegularBookingService` is central to this process.

Key stages and functionalities include:
-   **Booking Initiation**: When an attendee selects a slot, the `RegularBookingService` handles the initial creation request.
-   **Seated Event Logic**: For event types with `seatsPerTimeSlot` enabled, the system manages seat availability and ensures capacity limits are respected.
-   **Calendar Event Creation**: The `CalendarEventBuilder` constructs the event details and interacts with calendar integrations to create the actual calendar event for both host and attendee.
-   **Payment Integration**: If the event type has a price, the `handlePayment` logic integrates with payment providers (e.g., Stripe, PayPal) to process transactions.
-   **Confirmation Flow**: After successful creation and payment (if applicable), confirmation emails and notifications are sent to all participants.
-   **Cancellation**: The `handleCancelBooking` function manages the cancellation process, updating booking statuses, notifying participants, and potentially processing refunds.
-   **Reschedule Requests**: The system supports rescheduling, which involves cancelling the original booking and creating a new one, often with specific rules like `rescheduleWithSameRoundRobinHost`.

The `Booking` model [packages/lib/test/builder.ts:34-81]() in the database tracks the state and details of each appointment.

For a comprehensive explanation of the booking lifecycle, see [Booking Creation & Lifecycle](#4.3).

Sources:
- [packages/lib/test/builder.ts:34-81]()

## Booking Management UI

The Booking Management UI provides users with an interface to view, manage, and interact with their scheduled appointments. This includes both upcoming and past bookings.

Key UI components and functionalities:
-   **Bookings List View**: Displays a list of all bookings, often with filtering and sorting options.
-   **`BookingListItem` Component**: Renders individual booking details in the list, providing quick access to essential information.
-   **Booking Detail Sheet**: A detailed view of a specific booking, showing all relevant information, attendees, and actions.
-   **Action Dialogs**: Modals and dialogs for performing actions such as cancelling a booking, rescheduling, adding guests, marking wrong assignments, or noting no-shows.
-   **tRPC Bookings Router**: The backend API for fetching and modifying booking data, exposed via tRPC procedures.
-   **Kysely-based Union Query**: A sophisticated database query using Kysely to efficiently fetch bookings, often joining data from multiple tables to present a unified view.

This UI layer leverages the core scheduling engine's capabilities to provide a rich and interactive experience for managing appointments.

For more information on the booking management interface, see [Booking Management UI](#4.4).

Sources:
- [packages/features/bookings/types.ts:12-72]()

### Scheduling Engine: Core Components and Interactions

```mermaid
graph TD
    subgraph "User Interface (UI)"
        UI["BookerPlatformWrapper / Shell"]
    end

    subgraph "Backend Services"
        direction LR
        A["EventTypeRepository / useEventTypeForm"] --> B["AvailableSlotsService"]
        B --> C["RegularBookingService"]
        C --> D["BookingRepository / Kysely Queries"]
    end

    subgraph "Data Layer"
        DB[("PostgreSQL (Prisma)")]
        Redis[("Redis (IRedisService)")]
    end

    UI -- "Configure EventType" --> A
    UI -- "Request Slots (getSchedule)" --> B
    UI -- "Create Booking" --> C
    UI -- "Manage Bookings" --> D

    A -- "Fetch/Update" --> DB
    B -- "BusyTimes / Limits" --> DB
    B -- "withSlotsCache" --> Redis
    C -- "handleNewBooking / handlePayment" --> DB
    C -- "CalendarEventBuilder" --> Integrations["Calendar/Video Apps"]
    D -- "Union Query" --> DB

```
Sources:
- [packages/prisma/schema.prisma]()
- [packages/trpc/server/routers/viewer/slots/util.ts]()
- [packages/features/eventtypes/lib/getPublicEvent.ts]()
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts]()
- [packages/lib/test/builder.ts]()

---

# Page: Event Types

# Event Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/(main-nav)/event-types/page.tsx](apps/web/app/(use-page-wrapper)/(main-nav)/event-types/page.tsx)
- [apps/web/app/(use-page-wrapper)/onboarding/getting-started/page.tsx](apps/web/app/(use-page-wrapper)/onboarding/getting-started/page.tsx)
- [apps/web/app/_trpc/context.ts](apps/web/app/_trpc/context.ts)
- [apps/web/app/_types.ts](apps/web/app/_types.ts)
- [apps/web/app/page.tsx](apps/web/app/page.tsx)
- [apps/web/modules/data-table/components/DataTable.tsx](apps/web/modules/data-table/components/DataTable.tsx)
- [apps/web/modules/event-types/components/EventTypeLayout.tsx](apps/web/modules/event-types/components/EventTypeLayout.tsx)
- [apps/web/modules/event-types/components/locations/CalVideoSettings.tsx](apps/web/modules/event-types/components/locations/CalVideoSettings.tsx)
- [apps/web/modules/event-types/views/event-types-listing-view.tsx](apps/web/modules/event-types/views/event-types-listing-view.tsx)
- [apps/web/modules/settings/my-account/general-view.tsx](apps/web/modules/settings/my-account/general-view.tsx)
- [apps/web/playwright/locale.e2e.ts](apps/web/playwright/locale.e2e.ts)
- [packages/app-store/_components/AppCategoryNavigation.tsx](packages/app-store/_components/AppCategoryNavigation.tsx)
- [packages/features/auth/lib/getLocale.ts](packages/features/auth/lib/getLocale.ts)
- [packages/features/auth/lib/onboardingUtils.ts](packages/features/auth/lib/onboardingUtils.ts)
- [packages/features/auth/lib/verifyCodeUnAuthenticated.ts](packages/features/auth/lib/verifyCodeUnAuthenticated.ts)
- [packages/features/bookings/lib/handleNewBooking/checkActiveBookingsLimitForBooker.ts](packages/features/bookings/lib/handleNewBooking/checkActiveBookingsLimitForBooker.ts)
- [packages/features/bookings/lib/handleNewBooking/checkIfBookerEmailIsBlocked.ts](packages/features/bookings/lib/handleNewBooking/checkIfBookerEmailIsBlocked.ts)
- [packages/features/bookings/lib/handleNewBooking/test/booking-validations.test.ts](packages/features/bookings/lib/handleNewBooking/test/booking-validations.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/email-verification-booking.test.ts](packages/features/bookings/lib/handleNewBooking/test/email-verification-booking.test.ts)
- [packages/features/bookings/types.ts](packages/features/bookings/types.ts)
- [packages/features/eventtypes/components/AssignAllTeamMembers.tsx](packages/features/eventtypes/components/AssignAllTeamMembers.tsx)
- [packages/features/eventtypes/components/CheckedTeamSelect.tsx](packages/features/eventtypes/components/CheckedTeamSelect.tsx)
- [packages/features/eventtypes/components/ChildrenEventTypeSelect.tsx](packages/features/eventtypes/components/ChildrenEventTypeSelect.tsx)
- [packages/features/eventtypes/components/LearnMoreLink.tsx](packages/features/eventtypes/components/LearnMoreLink.tsx)
- [packages/features/eventtypes/components/tabs/limits/EventLimitsTab.tsx](packages/features/eventtypes/components/tabs/limits/EventLimitsTab.tsx)
- [packages/features/eventtypes/components/tabs/limits/MaxActiveBookingsPerBookerController.tsx](packages/features/eventtypes/components/tabs/limits/MaxActiveBookingsPerBookerController.tsx)
- [packages/features/eventtypes/components/tabs/recurring/EventRecurringTab.tsx](packages/features/eventtypes/components/tabs/recurring/EventRecurringTab.tsx)
- [packages/features/eventtypes/components/tabs/recurring/RecurringEventController.tsx](packages/features/eventtypes/components/tabs/recurring/RecurringEventController.tsx)
- [packages/features/eventtypes/lib/getPublicEvent.ts](packages/features/eventtypes/lib/getPublicEvent.ts)
- [packages/features/eventtypes/lib/types.ts](packages/features/eventtypes/lib/types.ts)
- [packages/features/membership/repositories/MembershipRepository.ts](packages/features/membership/repositories/MembershipRepository.ts)
- [packages/features/profile/repositories/ProfileRepository.test.ts](packages/features/profile/repositories/ProfileRepository.test.ts)
- [packages/lib/components/ServerTrans.tsx](packages/lib/components/ServerTrans.tsx)
- [packages/lib/hooks/useUrlMatchesCurrentUrl.ts](packages/lib/hooks/useUrlMatchesCurrentUrl.ts)
- [packages/lib/server/eventTypeSelect.ts](packages/lib/server/eventTypeSelect.ts)
- [packages/lib/test/builder.ts](packages/lib/test/builder.ts)
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts](packages/platform/atoms/event-types/hooks/useEventTypeForm.ts)
- [packages/platform/atoms/event-types/wrappers/EventLimitsTabPlatformWrapper.tsx](packages/platform/atoms/event-types/wrappers/EventLimitsTabPlatformWrapper.tsx)
- [packages/platform/atoms/event-types/wrappers/EventRecurringTabPlatformWrapper.tsx](packages/platform/atoms/event-types/wrappers/EventRecurringTabPlatformWrapper.tsx)
- [packages/prisma/schema.prisma](packages/prisma/schema.prisma)
- [packages/prisma/zod-utils.ts](packages/prisma/zod-utils.ts)
- [packages/trpc/server/routers/publicViewer/checkIfUserEmailVerificationRequired.handler.ts](packages/trpc/server/routers/publicViewer/checkIfUserEmailVerificationRequired.handler.ts)
- [packages/trpc/server/routers/viewer/auth/verifyCodeUnAuthenticated.handler.ts](packages/trpc/server/routers/viewer/auth/verifyCodeUnAuthenticated.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/__tests__/getUserEventGroups.test.ts](packages/trpc/server/routers/viewer/eventTypes/__tests__/getUserEventGroups.test.ts)
- [packages/trpc/server/routers/viewer/eventTypes/_router.ts](packages/trpc/server/routers/viewer/eventTypes/_router.ts)
- [packages/trpc/server/routers/viewer/eventTypes/getByViewer.handler.ts](packages/trpc/server/routers/viewer/eventTypes/getByViewer.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/getByViewer.schema.ts](packages/trpc/server/routers/viewer/eventTypes/getByViewer.schema.ts)
- [packages/trpc/server/routers/viewer/eventTypes/getEventTypesFromGroup.handler.ts](packages/trpc/server/routers/viewer/eventTypes/getEventTypesFromGroup.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/getEventTypesFromGroup.integration-test.ts](packages/trpc/server/routers/viewer/eventTypes/getEventTypesFromGroup.integration-test.ts)
- [packages/trpc/server/routers/viewer/eventTypes/getUserEventGroups.handler.ts](packages/trpc/server/routers/viewer/eventTypes/getUserEventGroups.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/types.ts](packages/trpc/server/routers/viewer/eventTypes/types.ts)
- [packages/trpc/server/routers/viewer/eventTypes/usecases/EventGroupBuilder.ts](packages/trpc/server/routers/viewer/eventTypes/usecases/EventGroupBuilder.ts)
- [packages/ui/components/navigation/tabs/HorizontalTabItem.tsx](packages/ui/components/navigation/tabs/HorizontalTabItem.tsx)
- [packages/ui/components/navigation/tabs/HorizontalTabs.tsx](packages/ui/components/navigation/tabs/HorizontalTabs.tsx)
- [packages/ui/components/navigation/tabs/VerticalTabItem.tsx](packages/ui/components/navigation/tabs/VerticalTabItem.tsx)
- [packages/ui/components/navigation/tabs/VerticalTabs.tsx](packages/ui/components/navigation/tabs/VerticalTabs.tsx)
- [packages/ui/components/navigation/tabs/navigation.test.tsx](packages/ui/components/navigation/tabs/navigation.test.tsx)

</details>



This page provides a comprehensive overview of Event Types within the Cal.diy codebase. It covers their configuration, how they are retrieved and displayed, the forms used for their management, and the update pipeline via tRPC. Event Types are fundamental to the scheduling engine, defining the characteristics and rules for various booking experiences.

## EventType Configuration

An `EventType` in Cal.diy is a core data model that defines the parameters for a bookable event. It is stored in the database as defined in `packages/prisma/schema.prisma` [packages/prisma/schema.prisma:156-202]().

Key configurable aspects of an `EventType` include:

*   **Duration**: The `length` field specifies the duration of the event in minutes [packages/prisma/schema.prisma:168]().
*   **Buffers**: `beforeEventBuffer` and `afterEventBuffer` define buffer times around the event [packages/prisma/schema.prisma:202]().
*   **Booking Fields**: `bookingFields` is a JSON field that stores custom fields required from the booker [packages/prisma/schema.prisma:194](). The structure of these fields is validated by `eventTypeBookingFields` schema in `packages/prisma/zod-utils.ts` [packages/prisma/zod-utils.ts:201-202]().
*   **Scheduling Types**: The `schedulingType` enum defines how hosts are assigned for an event.
    *   `ROUND_ROBIN`: Distributes bookings evenly among a group of hosts.
    *   `COLLECTIVE`: Allows multiple hosts to be booked for the same event.
    *   `MANAGED`: Events where the host is explicitly assigned or managed.
    These are defined in `packages/prisma/schema.prisma` [packages/prisma/schema.prisma:42-46]().
*   **Period Type**: `periodType` defines the availability window for an event, such as `UNLIMITED`, `ROLLING`, `ROLLING_WINDOW`, or `RANGE` [packages/prisma/schema.prisma:196]().
*   **Metadata**: The `metadata` JSON field stores additional configuration, validated by `EventTypeMetaDataSchema` [packages/prisma/zod-utils.ts:195](). This can include settings like `multipleDuration`, `hideDurationSelectorInBookingPage`, `disableSuccessPage`, and `bookerLayouts` [packages/prisma/zod-utils.ts:146-187]().
*   **Locations**: The `locations` JSON field stores details about where the event will take place, such as physical addresses or conferencing links [packages/prisma/schema.prisma:166]().
*   **Custom Inputs**: `customInputs` is a JSON field for additional custom questions for the booker [packages/prisma/schema.prisma:189]().

### EventType Data Model

The `EventType` Prisma model is central to defining bookable events.

Title: EventType Entity Relationships
```mermaid
erDiagram
    "User" ||--o{ "EventType" : "owner"
    "Team" ||--o{ "EventType" : "team"
    "Profile" ||--o{ "EventType" : "profile"
    "Schedule" ||--o{ "EventType" : "schedule"
    "EventType" ||--o{ "Host" : "hosts"
    "EventType" ||--o{ "HashedLink" : "hashedLink"
    "EventType" ||--o{ "Booking" : "bookings"
    "EventType" ||--o{ "Availability" : "availability"
    "EventType" ||--o{ "Webhook" : "webhooks"
    "EventType" ||--o{ "DestinationCalendar" : "destinationCalendar"
    "EventType" ||--o{ "EventTypeCustomInput" : "customInputs"
    "EventType" ||--o{ "EventType" : "parent"
    "EventType" {
        int id PK
        string title
        string slug
        string description
        string interfaceLanguage
        int position
        json locations
        int length
        int offsetStart
        boolean hidden
        int userId FK "owner"
        int profileId FK
        int teamId FK
        json bookingFields
        string timeZone
        PeriodType periodType
        DateTime periodStartDate
        DateTime periodEndDate
        int periodDays
        boolean periodCountCalendarDays
        boolean lockTimeZoneToggleOnBookingPage
        string lockedTimeZone
        boolean requiresConfirmation
        boolean requiresBookerEmailVerification
        RecurringEvent recurringEvent
        boolean disableGuests
        boolean hideCalendarNotes
        int minimumBookingNotice
        int beforeEventBuffer
        int afterEventBuffer
        int seatsPerTimeSlot
        boolean onlyShowFirstAvailableSlot
        boolean showOptimizedSlots
        boolean disableCancelling
        boolean disableRescheduling
        int minimumRescheduleNotice
        boolean seatsShowAttendees
        boolean seatsShowAvailabilityCount
        int scheduleId FK
        int instantMeetingScheduleId FK
        int price
        string currency
        int slotInterval
        json metadata
        string successRedirectUrl
        boolean forwardParamsSuccessRedirect
        boolean isInstantEvent
        int instantMeetingExpiryTimeOffsetInSeconds
        string_array instantMeetingParameters
        SchedulingType schedulingType
        boolean assignAllTeamMembers
        boolean rescheduleWithSameRoundRobinHost
        boolean isRRWeightsEnabled
        boolean enablePerHostLocations
        string eventTypeColor
        string customReplyToEmail
        CancellationReasonRequirement requiresCancellationReason
        boolean useBookerTimezone
        boolean bookingRequiresAuthentication
        DateTime createdAt
        DateTime updatedAt
    }
```

**Sources:**
- [packages/prisma/schema.prisma:42-46]()
- [packages/prisma/schema.prisma:156-202]()
- [packages/prisma/zod-utils.ts:146-187]()
- [packages/prisma/zod-utils.ts:195]()
- [packages/prisma/zod-utils.ts:201-202]()

## `getPublicEvent` Resolver

The `getPublicEvent` logic is responsible for fetching and preparing `EventType` data for public display, such as on booking pages. It constructs a comprehensive `EventType` object by selecting various related fields and performing necessary transformations.

### Data Flow and Key Operations

1.  **Selection**: It uses `getPublicEventSelect` [packages/features/eventtypes/lib/getPublicEvent.ts:70-187]() to define which fields of the `EventType` and its relations (e.g., `hosts`, `owner`, `team`) should be fetched from the database. This includes details like `title`, `description`, `length`, `locations`, `customInputs`, `bookingFields`, and `schedulingType`.
2.  **Host Information**: It fetches `hosts` associated with the event type, including their `User` details [packages/features/eventtypes/lib/getPublicEvent.ts:144-151]().
3.  **Team Information**: If the event type belongs to a team, it fetches relevant `Team` details like `name`, `slug`, `brandColor`, and `logoUrl` [packages/features/eventtypes/lib/getPublicEvent.ts:110-140]().
4.  **Metadata Parsing**: It parses the `metadata` JSON field using `eventTypeMetaDataSchemaWithTypedApps` to ensure type safety [packages/features/eventtypes/lib/getPublicEvent.ts:5-5]().
5.  **Booking Fields**: `getBookingFieldsWithSystemFields` is called to retrieve and combine custom booking fields with any system-defined fields [packages/features/eventtypes/lib/getPublicEvent.ts:7-7]().
6.  **Recurring Events**: It checks if the event is recurring using `isRecurringEvent` and parses its details with `parseRecurringEvent` [packages/features/eventtypes/lib/getPublicEvent.ts:12-12]().
7.  **Availability Check**: For instant events, `isCurrentlyAvailable` [packages/features/eventtypes/lib/getPublicEvent.ts:189-229]() determines if the event is currently bookable based on the schedule and event length.

Title: getPublicEvent Execution Flow
```mermaid
graph TD
    "RequestPublicEvent" --> "getPublicEventSelect"
    "getPublicEventSelect" --> "PrismaQuery"
    "PrismaQuery" --> "RawEventTypeData"
    "RawEventTypeData" --> "ProcessHosts"
    "RawEventTypeData" --> "ProcessTeam"
    "RawEventTypeData" --> "ParseMetadata"
    "RawEventTypeData" --> "GetBookingFields"
    "RawEventTypeData" --> "CheckRecurring"
    "CheckRecurring" -- "Yes" --> "parseRecurringEvent"
    "RawEventTypeData" --> "isCurrentlyAvailable"
    "ProcessHosts" & "ProcessTeam" & "ParseMetadata" & "GetBookingFields" & "parseRecurringEvent" & "isCurrentlyAvailable" --> "ConstructPublicEvent"
    "ConstructPublicEvent" --> "ReturnPublicEvent"
```

**Sources:**
- [packages/features/eventtypes/lib/getPublicEvent.ts:5-5]()
- [packages/features/eventtypes/lib/getPublicEvent.ts:7-7]()
- [packages/features/eventtypes/lib/getPublicEvent.ts:12-12]()
- [packages/features/eventtypes/lib/getPublicEvent.ts:70-187]()
- [packages/features/eventtypes/lib/getPublicEvent.ts:110-140]()
- [packages/features/eventtypes/lib/getPublicEvent.ts:144-151]()
- [packages/features/eventtypes/lib/getPublicEvent.ts:189-229]()

## Event Type Listing View

The event type listing view, implemented in `apps/web/modules/event-types/views/event-types-listing-view.tsx` [apps/web/modules/event-types/views/event-types-listing-view.tsx:1-414](), provides a user interface to display and manage event types.

### Key Components and Data Flow

1.  **`InfiniteTeamsTab`**: This component [apps/web/modules/event-types/views/event-types-listing-view.tsx:114-168]() fetches event types for a specific team or user.
    *   It uses the `trpc.viewer.eventTypes.getEventTypesFromGroup.useInfiniteQuery` hook [apps/web/modules/event-types/views/event-types-listing-view.tsx:119-134]() to fetch event types with pagination.
    *   The `getEventTypesFromGroup` handler [packages/trpc/server/routers/viewer/eventTypes/getEventTypesFromGroup.handler.ts:26-196]() retrieves event types based on `teamId`, `parentId`, and `searchQuery`.
2.  **`InfiniteEventTypeList`**: This component renders the list of event types. It uses `useInViewObserver` [apps/web/modules/event-types/views/event-types-listing-view.tsx:136-140]() for infinite scrolling.
3.  **`Item` Component**: Represents a single event type in the list [apps/web/modules/event-types/views/event-types-listing-view.tsx:170-189]().
    *   Displays event details like `title`, `description`, `length`, and `schedulingType`.
    *   Provides actions like editing, duplicating, embedding, and deleting.
4.  **Search Functionality**: The `SearchContextInternal` [apps/web/modules/event-types/views/event-types-listing-view.tsx:78-81]() and `useSearchContext` hook manage the search term.

**Sources:**
- [apps/web/modules/event-types/views/event-types-listing-view.tsx:78-81]()
- [apps/web/modules/event-types/views/event-types-listing-view.tsx:114-168]()
- [apps/web/modules/event-types/views/event-types-listing-view.tsx:119-134]()
- [apps/web/modules/event-types/views/event-types-listing-view.tsx:136-140]()
- [apps/web/modules/event-types/views/event-types-listing-view.tsx:170-189]()
- [packages/trpc/server/routers/viewer/eventTypes/getEventTypesFromGroup.handler.ts:26-196]()

## Form Management (`useEventTypeForm`)

The `useEventTypeForm` hook [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:22-34]() encapsulates the logic for managing event type forms using `react-hook-form` and `zod`.

### Key Features

*   **Initialization**: It initializes the form with `defaultValues` derived from an existing `EventType` object [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:42-137]().
*   **Validation**: It uses `zodResolver` [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:142-143]() to apply a Zod schema for form validation [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:144-300]().
    *   Custom validation functions include `validateIntervalLimitOrder` [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:12-12]() and `validateBookerLayouts` [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:13-13]().
*   **Submission**: The `onSubmit` callback transforms the form data into an `EventTypeUpdateInput` object [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:28-28]().

**Sources:**
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:12-13]()
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:22-34]()
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:42-137]()
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:142-143]()
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:144-300]()

## EventType Update Pipeline via tRPC

The update pipeline for `EventType` uses tRPC for type-safe API calls. The `BaseEventTypeUpdateInput` Zod schema [packages/trpc/server/routers/viewer/eventTypes/types.ts:103-178]() defines the structure for updating an event type.

### Schema Definition (`BaseEventTypeUpdateInput`)

The `BaseEventTypeUpdateInput` schema validates all fields that can be updated for an `EventType`. It includes:

*   **Required `id`**: The `id` of the event type to be updated [packages/trpc/server/routers/viewer/eventTypes/types.ts:106]().
*   **Core Fields**: `periodType`, `schedulingType`, `title`, `slug`, `description`, `length`, `hidden`, `timeZone`, `requiresConfirmation` [packages/trpc/server/routers/viewer/eventTypes/types.ts:109-178]().
*   **JSON Fields**: `locations`, `bookingFields`, `metadata`, `recurringEvent`, `bookingLimits`, `durationLimits` [packages/trpc/server/routers/viewer/eventTypes/types.ts:115-177]().
*   **Nested Objects**: `calVideoSettings`, `hosts`, `hostGroups`, `children`, `hashedLink`, `destinationCalendar` [packages/trpc/server/routers/viewer/eventTypes/types.ts:38-94]().

Title: EventType Update Data Pipeline
```mermaid
graph LR
    "UI_Edit" --> "useEventTypeForm"
    "useEventTypeForm" -- "FormValues" --> "Transform_UpdateInput"
    "Transform_UpdateInput" --> "tRPC_Mutation"
    "tRPC_Mutation" --> "BaseEventTypeUpdateInput_Zod"
    "BaseEventTypeUpdateInput_Zod" -- "Valid" --> "EventTypeRepository_update"
    "EventTypeRepository_update" --> "Prisma_Update"
    "Prisma_Update" --> "Database"
```

**Sources:**
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:22-34]()
- [packages/trpc/server/routers/viewer/eventTypes/types.ts:38-94]()
- [packages/trpc/server/routers/viewer/eventTypes/types.ts:103-178]()
- [packages/trpc/server/routers/viewer/eventTypes/types.ts:106]()
- [packages/trpc/server/routers/viewer/eventTypes/types.ts:109-178]()
- [packages/trpc/server/routers/viewer/eventTypes/types.ts:115-177]()

---

# Page: Slot Availability Calculation

# Slot Availability Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/changesets.yml](.github/workflows/changesets.yml)
- [apps/api/v2/src/lib/modules/available-slots.module.ts](apps/api/v2/src/lib/modules/available-slots.module.ts)
- [apps/api/v2/src/lib/repositories/prisma-selected-slot.repository.ts](apps/api/v2/src/lib/repositories/prisma-selected-slot.repository.ts)
- [apps/api/v2/src/lib/services/available-slots.service.ts](apps/api/v2/src/lib/services/available-slots.service.ts)
- [apps/api/v2/src/modules/slots/slots-2024-04-15/controllers/slots.controller.e2e-spec.ts](apps/api/v2/src/modules/slots/slots-2024-04-15/controllers/slots.controller.e2e-spec.ts)
- [apps/api/v2/src/modules/slots/slots-2024-04-15/controllers/slots.controller.ts](apps/api/v2/src/modules/slots/slots-2024-04-15/controllers/slots.controller.ts)
- [apps/api/v2/src/modules/slots/slots-2024-04-15/workers/slots.worker.ts](apps/api/v2/src/modules/slots/slots-2024-04-15/workers/slots.worker.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/e2e/user-event-type-slots.controller.e2e-spec.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/e2e/user-event-type-slots.controller.e2e-spec.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/slots.controller.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/slots.controller.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-input.service.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-input.service.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-output.service.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-output.service.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/slots.repository.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/slots.repository.ts)
- [apps/api/v2/test/fixtures/repository/ooo.repository.fixture.ts](apps/api/v2/test/fixtures/repository/ooo.repository.fixture.ts)
- [apps/api/v2/test/fixtures/repository/selected-slot.repository.fixture.ts](apps/api/v2/test/fixtures/repository/selected-slot.repository.fixture.ts)
- [apps/web/modules/troubleshooter/components/LargeCalendar.tsx](apps/web/modules/troubleshooter/components/LargeCalendar.tsx)
- [apps/web/test/lib/getSchedule.test.ts](apps/web/test/lib/getSchedule.test.ts)
- [apps/web/test/lib/getSchedule/calendarEvents.test.ts](apps/web/test/lib/getSchedule/calendarEvents.test.ts)
- [apps/web/test/lib/getSchedule/delegation-credential.test.ts](apps/web/test/lib/getSchedule/delegation-credential.test.ts)
- [apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts](apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts)
- [apps/web/test/lib/getSchedule/restrictionSchedule.test.ts](apps/web/test/lib/getSchedule/restrictionSchedule.test.ts)
- [apps/web/test/lib/getSchedule/selectedSlots.test.ts](apps/web/test/lib/getSchedule/selectedSlots.test.ts)
- [packages/features/availability/lib/getUserAvailability.ts](packages/features/availability/lib/getUserAvailability.ts)
- [packages/features/availability/lib/getUserAvailabilityIncludingBusyTimesFromLimits.test.ts](packages/features/availability/lib/getUserAvailabilityIncludingBusyTimesFromLimits.test.ts)
- [packages/features/bookings/lib/client/booking-event-form/booking-to-mutation-input-mapper.tsx](packages/features/bookings/lib/client/booking-event-form/booking-to-mutation-input-mapper.tsx)
- [packages/features/bookings/lib/getLuckyUser.test.ts](packages/features/bookings/lib/getLuckyUser.test.ts)
- [packages/features/bookings/lib/getLuckyUser.ts](packages/features/bookings/lib/getLuckyUser.ts)
- [packages/features/busyTimes/lib/getBusyTimesFromLimits.ts](packages/features/busyTimes/lib/getBusyTimesFromLimits.ts)
- [packages/features/busyTimes/services/getBusyTimes.integration-test.ts](packages/features/busyTimes/services/getBusyTimes.integration-test.ts)
- [packages/features/busyTimes/services/getBusyTimes.test.ts](packages/features/busyTimes/services/getBusyTimes.test.ts)
- [packages/features/busyTimes/services/getBusyTimes.ts](packages/features/busyTimes/services/getBusyTimes.ts)
- [packages/features/schedules/lib/date-ranges.ts](packages/features/schedules/lib/date-ranges.ts)
- [packages/lib/intervalLimits/limitManager.ts](packages/lib/intervalLimits/limitManager.ts)
- [packages/platform/atoms/hooks/useAvailableSlots.ts](packages/platform/atoms/hooks/useAvailableSlots.ts)
- [packages/platform/libraries/repositories.ts](packages/platform/libraries/repositories.ts)
- [packages/platform/libraries/slots.ts](packages/platform/libraries/slots.ts)
- [packages/platform/types/bookings/2024-08-13/inputs/cancel-booking-input.pipe.ts](packages/platform/types/bookings/2024-08-13/inputs/cancel-booking-input.pipe.ts)
- [packages/platform/types/bookings/2024-08-13/inputs/create-booking-input.pipe.ts](packages/platform/types/bookings/2024-08-13/inputs/create-booking-input.pipe.ts)
- [packages/platform/types/embed.ts](packages/platform/types/embed.ts)
- [packages/platform/types/slots/slots-2024-04-15/inputs/index.ts](packages/platform/types/slots/slots-2024-04-15/inputs/index.ts)
- [packages/platform/types/slots/slots-2024-09-04/inputs/get-slots-input.pipe.ts](packages/platform/types/slots/slots-2024-09-04/inputs/get-slots-input.pipe.ts)
- [packages/platform/types/slots/slots-2024-09-04/inputs/get-slots.input.ts](packages/platform/types/slots/slots-2024-09-04/inputs/get-slots.input.ts)
- [packages/trpc/server/routers/viewer/availability/user.handler.ts](packages/trpc/server/routers/viewer/availability/user.handler.ts)
- [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts](packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts)
- [packages/trpc/server/routers/viewer/slots/reserveSlot.handler.test.ts](packages/trpc/server/routers/viewer/slots/reserveSlot.handler.test.ts)
- [packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts](packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts)
- [packages/trpc/server/routers/viewer/slots/types.ts](packages/trpc/server/routers/viewer/slots/types.ts)
- [packages/trpc/server/routers/viewer/slots/util.ts](packages/trpc/server/routers/viewer/slots/util.ts)

</details>



This page provides an in-depth technical exploration of the slot availability calculation logic in Cal.diy. It focuses primarily on the `AvailableSlotsService` and the `getSchedule` handler, detailing how host qualification, aggregation of busy times (from calendars, existing bookings, and out-of-office periods), booking and duration limits, future scheduling limits, selected slot reservations, Redis caching strategies, and timezone handling work in concert to produce the available slots presented in the system.

---

## Overview and Purpose

Cal.diy’s scheduling engine requires robust and efficient computation of a user's availability slots considering multiple constraints. This is crucial for delivering accurate booking slot options to end-users. The core components defining this are:

- **`AvailableSlotsService`**: The service responsible for computing the available time slots by querying and merging data sources about user availability, busy times, booking limits, and handling various scheduling rules. [packages/trpc/server/routers/viewer/slots/util.ts:143-144]()
- **`getSchedule` Handler**: The API-level handler invoked by client requests that drives slot availability calculation by leveraging the `AvailableSlotsService`, handling input validation, and formatting outputs accordingly. [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts:1-20]()

---

## 1. AvailableSlotsService: Core Slot Calculation Engine

The `AvailableSlotsService` is located in `packages/trpc/server/routers/viewer/slots/util.ts` and is the heart of the availability calculation.

### 1.1. Dependencies and Interface

The service depends on a collection of repositories and helper services injected via the `IAvailableSlotsService` interface [packages/trpc/server/routers/viewer/slots/util.ts:89-102]():

- `oooRepo`: Repository for out-of-office (OOO) entries (`PrismaOOORepository`).
- `scheduleRepo`: Repository for user schedules.
- `selectedSlotRepo`: Repository managing selected (reserved) slots.
- `userRepo`: User repository.
- `bookingRepo`: Booking repository.
- `eventTypeRepo`: Event type repository.
- `checkBookingLimitsService`: Service to enforce booking and duration limits.
- `userAvailabilityService`: Service to fetch user availability and busy time details.
- `busyTimesService`: Service aggregating busy events from calendars.
- `redisClient`: Redis client for caching.
- `qualifiedHostsService`: Service to find qualified hosts for round-robin or delegations.
- `noSlotsNotificationService`: Service to notify when no slots are available.

### 1.2. Slot Fetch with Redis Caching

A higher-order function `withSlotsCache` wraps the primary slot retrieval logic [packages/trpc/server/routers/viewer/slots/util.ts:104-141]():

- **Cache Key**: Uses a JSON-serialized version of the query input [packages/trpc/server/routers/viewer/slots/util.ts:109]().
- **TTL**: Defaults to 2000ms but is configurable via `SLOTS_CACHE_TTL` [packages/trpc/server/routers/viewer/slots/util.ts:79-134]().
- **Behavior**: If a cache hit occurs, it returns immediately [packages/trpc/server/routers/viewer/slots/util.ts:129-132](). On a miss, it computes the slots and performs a "fire and forget" cache set to avoid blocking the response [packages/trpc/server/routers/viewer/slots/util.ts:133-137]().

### 1.3. Slot Calculation Workflow (`_getAvailableSlots`)

The core logic within `_getAvailableSlots` follows these steps:

1.  **Busy Time Aggregation**: Gathers busy times from `busyTimesService` (calendars), `bookingRepo` (existing bookings), and `oooRepo` (OOO entries) [packages/trpc/server/routers/viewer/slots/util.ts:90-98]().
2.  **Enforce Limits**: Uses `checkBookingLimitsService` to parse `IntervalLimit` configurations (ROLLING/RANGE) [packages/trpc/server/routers/viewer/slots/util.ts:54-65]().
3.  **Selected Slot Reservations**: Invokes `_getReservedSlotsAndCleanupExpired` to filter out slots currently being held by other users [packages/trpc/server/routers/viewer/slots/util.ts:146-160]().
4.  **Slot Enumeration**: Generates candidate slots using `getSlots` and filters them against the aggregated busy times [packages/trpc/server/routers/viewer/slots/util.ts:44]().

**Sources**: [packages/trpc/server/routers/viewer/slots/util.ts:1-160](), [packages/features/availability/lib/getUserAvailability.ts:1-100]()

---

## 2. `getSchedule` Handler: API Layer Slot Query

The `getSchedule` handler is the entry point for slot queries, often consumed by the Booker UI or the Platform API.

### 2.1. Input Validation
The handler uses `getScheduleSchema` to validate inputs [packages/trpc/server/routers/viewer/slots/types.ts:43-61]():
- Validates `startTime` and `endTime` ISO strings.
- Ensures `endTime` is after `startTime`.
- Requires either an `eventTypeId` or a combination of `usernameList` and `eventTypeSlug`.

### 2.2. Round Robin and Host Selection
For team events, the handler determines the host set. If `roundRobinLeadSkip` is enabled (CRM integration), it can prioritize a specific `teamMemberEmail` [apps/web/test/lib/getSchedule.test.ts:91-99]().

**Sources**: [packages/trpc/server/routers/viewer/slots/types.ts:7-61](), [apps/web/test/lib/getSchedule.test.ts:120-131]()

---

## 3. Constraining Factors and Logic

### 3.1. Future Limits (ROLLING/RANGE)
The system enforces boundaries on how far in the future a user can book [packages/trpc/server/routers/viewer/slots/util.ts:64-69]():
- **ROLLING**: A moving window (e.g., "available for the next 30 days").
- **RANGE**: A fixed date range (e.g., "available only between June 1st and June 30th").
The `calculatePeriodLimits` and `isTimeViolatingFutureLimit` functions are used to prune slots outside these bounds [packages/trpc/server/routers/viewer/slots/util.ts:62-64]().

### 3.2. Booking and Duration Limits
`LimitManager` enforces frequency constraints (e.g., "max 2 bookings per day") [packages/trpc/server/routers/viewer/slots/util.ts:54-58](). It aggregates counts from `BookingRepository` and checks them against `IntervalLimit` units (PER_DAY, PER_WEEK, etc.) [packages/trpc/server/routers/viewer/slots/util.ts:54]().

### 3.3. Selected Slot Reservations
To prevent race conditions, the `reserveSlot` logic creates a temporary entry in the `SelectedSlot` table [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:174-182](). These slots block availability for others for a short `reservationDuration` (default 5 minutes) [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:41]().

**Sources**: [packages/trpc/server/routers/viewer/slots/util.ts:54-69](), [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:158-183]()

---

## 4. Data Flow & Architecture Diagram

### System Data Flow: getSchedule
This diagram illustrates the flow from a request to the final slot list, highlighting the role of caching and the `AvailableSlotsService`.

```mermaid
flowchart TD
    "ClientRequest" --> "GetScheduleHandler[getSchedule.handler.ts]"
    "GetScheduleHandler" --> "withSlotsCache[util.ts:104]"
    "withSlotsCache" -- "Cache Hit" --> "Redis[IRedisService]"
    "withSlotsCache" -- "Cache Miss" --> "AvailableSlotsService[_getAvailableSlots]"
    
    subgraph "SlotCalculationLogic"
        "AvailableSlotsService" --> "QualifiedHosts[QualifiedHostsService]"
        "AvailableSlotsService" --> "BusyTimes[BusyTimesService]"
        "AvailableSlotsService" --> "Limits[CheckBookingLimitsService]"
        "AvailableSlotsService" --> "OOO[PrismaOOORepository]"
    end
    
    "BusyTimes" --> "CalendarIntegrations[Google/Outlook/etc]"
    "Limits" --> "BookingRepo[BookingRepository]"
    "AvailableSlotsService" --> "FinalSlots[getSlots utility]"
    "FinalSlots" --> "ClientRequest"
```

**Sources**: [packages/trpc/server/routers/viewer/slots/util.ts:104-143](), [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts:1-50]()

---

## 5. Entities and Code Components Mapping

### Code Entity Space Mapping
This diagram bridges natural language concepts to specific class and service names used in the codebase.

```mermaid
classDiagram
    class AvailableSlotsService {
        +dependencies: IAvailableSlotsService
        +_getAvailableSlots(args)
        +_getReservedSlotsAndCleanupExpired()
    }
    class BusyTimesService {
        +getBusyTimes(params)
    }
    class LimitManager {
        +getLimitKeys()
        +isBookingWithinPeriod()
    }
    class SlotsService_2024_09_04 {
        +getAvailableSlots(query)
        +reserveSlot(input)
    }
    
    AvailableSlotsService "1" *-- "1" BusyTimesService : uses
    AvailableSlotsService "1" *-- "1" LimitManager : enforces
    SlotsService_2024_09_04 "1" -- "1" AvailableSlotsService : wraps for API v2
```

**Sources**: [packages/trpc/server/routers/viewer/slots/util.ts:143-145](), [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:45-55](), [packages/features/busyTimes/services/getBusyTimes.ts]()

---

## 6. Key Implementation Details

### 6.1. Timezone Handling
Timezones are handled using `dayjs` and `luxon`. The input `timeZone` [packages/trpc/server/routers/viewer/slots/types.ts:19]() is used to calculate the correct UTC offsets. When slots are returned via the Platform API, they are formatted using `SlotsOutputService_2024_09_04` to ensure the correct offset is applied to the ISO strings [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:64-70]().

### 6.2. Round Robin Lead Skip
In round-robin events, if a `teamMemberEmail` is provided (e.g., from a CRM contact owner), the `AvailableSlotsService` filters availability to only include that specific host, effectively "skipping" the standard round-robin rotation [apps/web/test/lib/getSchedule.test.ts:120-131]().

### 6.3. Busy Time Sources
The system aggregates busy times from:
- **External Calendars**: Via `getBusyTimes` [packages/trpc/server/routers/viewer/slots/util.ts:37-38]().
- **Internal Bookings**: Fetched via `BookingRepository` [packages/trpc/server/routers/viewer/slots/util.ts:36]().
- **Out of Office (OOO)**: Fetched via `PrismaOOORepository` [packages/trpc/server/routers/viewer/slots/util.ts:41]().

**Sources**: [packages/trpc/server/routers/viewer/slots/util.ts:35-53](), [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-output.service.ts](), [apps/web/test/lib/getSchedule.test.ts:41-100]()

---

# Page: Booking Creation & Lifecycle

# Booking Creation & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/payment/[uid]/PaymentPage.tsx](apps/web/app/(use-page-wrapper)/payment/[uid]/PaymentPage.tsx)
- [apps/web/app/api/avatar/[uuid]/route.ts](apps/web/app/api/avatar/[uuid]/route.ts)
- [apps/web/app/api/cancel/route.ts](apps/web/app/api/cancel/route.ts)
- [apps/web/lib/daily-webhook/triggerWebhooks.ts](apps/web/lib/daily-webhook/triggerWebhooks.ts)
- [packages/app-store/_utils/oauth/updateProfilePhotoGoogle.ts](packages/app-store/_utils/oauth/updateProfilePhotoGoogle.ts)
- [packages/app-store/constants.ts](packages/app-store/constants.ts)
- [packages/emails/src/templates/AttendeeWasRequestedToRescheduleEmail.tsx](packages/emails/src/templates/AttendeeWasRequestedToRescheduleEmail.tsx)
- [packages/emails/src/templates/BaseScheduledEmail.tsx](packages/emails/src/templates/BaseScheduledEmail.tsx)
- [packages/emails/src/templates/OrganizerPaymentRefundFailedEmail.tsx](packages/emails/src/templates/OrganizerPaymentRefundFailedEmail.tsx)
- [packages/emails/src/templates/OrganizerReassignedEmail.tsx](packages/emails/src/templates/OrganizerReassignedEmail.tsx)
- [packages/emails/src/templates/OrganizerRequestedToRescheduleEmail.tsx](packages/emails/src/templates/OrganizerRequestedToRescheduleEmail.tsx)
- [packages/emails/src/templates/OrganizerScheduledEmail.tsx](packages/emails/src/templates/OrganizerScheduledEmail.tsx)
- [packages/emails/templates/organizer-reassigned-email.ts](packages/emails/templates/organizer-reassigned-email.ts)
- [packages/features/CalendarEventBuilder.test.ts](packages/features/CalendarEventBuilder.test.ts)
- [packages/features/CalendarEventBuilder.ts](packages/features/CalendarEventBuilder.ts)
- [packages/features/bookings/lib/dto/BookingCancel.d.ts](packages/features/bookings/lib/dto/BookingCancel.d.ts)
- [packages/features/bookings/lib/getBookingToDelete.ts](packages/features/bookings/lib/getBookingToDelete.ts)
- [packages/features/bookings/lib/getWebhookPayloadForBooking.ts](packages/features/bookings/lib/getWebhookPayloadForBooking.ts)
- [packages/features/bookings/lib/handleCancelBooking.ts](packages/features/bookings/lib/handleCancelBooking.ts)
- [packages/features/bookings/lib/handleConfirmation.ts](packages/features/bookings/lib/handleConfirmation.ts)
- [packages/features/bookings/lib/handleNewBooking/createBooking.ts](packages/features/bookings/lib/handleNewBooking/createBooking.ts)
- [packages/features/bookings/lib/handleNewBooking/ensureAvailableUsers.ts](packages/features/bookings/lib/handleNewBooking/ensureAvailableUsers.ts)
- [packages/features/bookings/lib/handleNewBooking/findBookingQuery.ts](packages/features/bookings/lib/handleNewBooking/findBookingQuery.ts)
- [packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts](packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts)
- [packages/features/bookings/lib/handleNewBooking/test/buildDryRunBooking.test.ts](packages/features/bookings/lib/handleNewBooking/test/buildDryRunBooking.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/computeTeamData.test.ts](packages/features/bookings/lib/handleNewBooking/test/computeTeamData.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts](packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/reschedule.test.ts](packages/features/bookings/lib/handleNewBooking/test/reschedule.test.ts)
- [packages/features/bookings/lib/handleNewBooking/types.ts](packages/features/bookings/lib/handleNewBooking/types.ts)
- [packages/features/bookings/lib/handlePayment.test.ts](packages/features/bookings/lib/handlePayment.test.ts)
- [packages/features/bookings/lib/handlePayment.ts](packages/features/bookings/lib/handlePayment.ts)
- [packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts](packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts)
- [packages/features/bookings/lib/handleSeats/create/createNewSeat.integration-test.ts](packages/features/bookings/lib/handleSeats/create/createNewSeat.integration-test.ts)
- [packages/features/bookings/lib/handleSeats/create/createNewSeat.ts](packages/features/bookings/lib/handleSeats/create/createNewSeat.ts)
- [packages/features/bookings/lib/handleSeats/handleSeats.ts](packages/features/bookings/lib/handleSeats/handleSeats.ts)
- [packages/features/bookings/lib/handleSeats/reschedule/attendee/attendeeRescheduleSeatedBooking.ts](packages/features/bookings/lib/handleSeats/reschedule/attendee/attendeeRescheduleSeatedBooking.ts)
- [packages/features/bookings/lib/handleSeats/reschedule/owner/combineTwoSeatedBookings.ts](packages/features/bookings/lib/handleSeats/reschedule/owner/combineTwoSeatedBookings.ts)
- [packages/features/bookings/lib/handleSeats/reschedule/owner/moveSeatedBookingToNewTimeSlot.ts](packages/features/bookings/lib/handleSeats/reschedule/owner/moveSeatedBookingToNewTimeSlot.ts)
- [packages/features/bookings/lib/handleSeats/test/handleSeats.test.ts](packages/features/bookings/lib/handleSeats/test/handleSeats.test.ts)
- [packages/features/bookings/lib/handleSeats/types.d.ts](packages/features/bookings/lib/handleSeats/types.d.ts)
- [packages/features/bookings/lib/service/RegularBookingService.ts](packages/features/bookings/lib/service/RegularBookingService.ts)
- [packages/features/bookings/repositories/BookingRepository.ts](packages/features/bookings/repositories/BookingRepository.ts)
- [packages/features/handleMarkNoShow.ts](packages/features/handleMarkNoShow.ts)
- [packages/features/webhooks/lib/scheduleTrigger.ts](packages/features/webhooks/lib/scheduleTrigger.ts)
- [packages/features/webhooks/lib/sendPayload.test.ts](packages/features/webhooks/lib/sendPayload.test.ts)
- [packages/features/webhooks/lib/sendPayload.ts](packages/features/webhooks/lib/sendPayload.ts)
- [packages/lib/server/avatar.ts](packages/lib/server/avatar.ts)
- [packages/trpc/server/routers/loggedInViewer/markNoShow.handler.ts](packages/trpc/server/routers/loggedInViewer/markNoShow.handler.ts)
- [packages/trpc/server/routers/publicViewer/markHostAsNoShow.handler.ts](packages/trpc/server/routers/publicViewer/markHostAsNoShow.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts](packages/trpc/server/routers/viewer/bookings/confirm.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/editLocation.schema.ts](packages/trpc/server/routers/viewer/bookings/editLocation.schema.ts)
- [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts](packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/heavy/create.handler.ts](packages/trpc/server/routers/viewer/eventTypes/heavy/create.handler.ts)
- [packages/trpc/server/routers/viewer/me/updateProfile.handler.ts](packages/trpc/server/routers/viewer/me/updateProfile.handler.ts)
- [packages/types/Calendar.d.ts](packages/types/Calendar.d.ts)

</details>



This page details the complete lifecycle of a booking within Cal.diy, from its initial creation to confirmation, cancellation, and rescheduling. It covers the core services and handlers involved, including payment integration, seated event logic, and the use of the `CalendarEventBuilder`.

## Booking Creation

The booking creation process is primarily handled by the `RegularBookingService` [packages/features/bookings/lib/service/RegularBookingService.ts:1-1120](). This service orchestrates various steps to ensure a booking is valid, processed, and recorded correctly.

### Initial Request and Validation

A booking request typically originates from the `/api/book/event` endpoint or `/api/book/recurring-event` for recurring events. The `RegularBookingService` receives a `BookingHandlerInput` which includes `bookingData`.

The initial steps involve:
1.  **Loading Event Type and Users**: The service fetches the `EventType` and associated `User` data via `getEventType` [packages/features/bookings/lib/handleNewBooking/getEventType.ts:1-10]() and `loadAndValidateUsers` [packages/features/bookings/lib/handleNewBooking/loadAndValidateUsers.ts:1-10]().
2.  **Spam Check**: If enabled, a spam check is performed using `getSpamCheckService` [packages/features/bookings/lib/service/RegularBookingService.ts:33]().
3.  **Booking Data Schema Validation**: The `getBookingDataSchema` function [packages/features/bookings/lib/service/RegularBookingService.ts:88]() is used to validate the incoming booking responses against the `EventType`'s defined booking fields.
4.  **Availability Check**: `ensureAvailableUsers` [packages/features/bookings/lib/handleNewBooking/ensureAvailableUsers.ts:1-10]() verifies that the selected time slot is still available for all involved users.
5.  **Booking Limits**: `checkActiveBookingsLimitForBooker` [packages/features/bookings/lib/service/RegularBookingService.ts:90]() and `checkBookingAndDurationLimits` [packages/features/bookings/lib/service/RegularBookingService.ts:26]() enforce limits on the number of active bookings a booker can have and the duration of the event.
6.  **Booker Email Blocklist**: `checkIfBookerEmailIsBlocked` [packages/features/bookings/lib/service/RegularBookingService.ts:91]() prevents bookings from blocked email addresses.

```mermaid
graph TD
    A["Booking Request"] --> B{"/api/book/event"}
    B --> C["RegularBookingService.handler"]
    C --> C1["loadAndValidateUsers"]
    C1 --> C2["getSpamCheckService"]
    C2 --> C3["getBookingDataSchema"]
    C3 --> C4["ensureAvailableUsers"]
    C4 --> C5["checkActiveBookingsLimitForBooker"]
    C5 --> C6["checkIfBookerEmailIsBlocked"]
    C6 --> D{"Validation Successful?"}
    D -- "No" --> E["Throw HttpError"]
    D -- "Yes" --> F["Proceed to Booking Creation"]
```
**Diagram: Booking Creation Initial Validation Flow**
Sources:
- [packages/features/bookings/lib/service/RegularBookingService.ts:1-1120]()
- [packages/features/bookings/lib/handleNewBooking/loadAndValidateUsers.ts:1-10]()
- [packages/features/bookings/lib/handleNewBooking/ensureAvailableUsers.ts:1-10]()

### Seated Event Logic (`handleSeats`)

For event types configured with `seatsPerTimeSlot`, the `handleSeats` function [packages/features/bookings/lib/handleSeats/handleSeats.ts:1-100]() is invoked. This function manages the allocation and tracking of seats for group events.

The `handleSeats` function performs the following:
1.  **Seat Creation**: If a new booking, `createNewSeat` [packages/features/bookings/lib/handleSeats/create/createNewSeat.ts:1-100]() is called to create a `BookingSeat` record.
2.  **Seat Rescheduling**: If rescheduling, `attendeeRescheduleSeatedBooking` [packages/features/bookings/lib/handleSeats/reschedule/attendee/attendeeRescheduleSeatedBooking.ts:1-100]() or `moveSeatedBookingToNewTimeSlot` [packages/features/bookings/lib/handleSeats/reschedule/owner/moveSeatedBookingToNewTimeSlot.ts:1-100]() handles updating the seat.
3.  **Seat Cancellation**: If cancelling, `cancelAttendeeSeat` [packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts:1-100]() marks the seat as cancelled.

```mermaid
graph TD
    A["RegularBookingService"] --> B{"EventType.seatsPerTimeSlot?"}
    B -- "Yes" --> C["handleSeats"]
    C --> C1{"Action?"}
    C1 -- "New" --> C1a["createNewSeat"]
    C1 -- "Reschedule" --> C1b["attendeeRescheduleSeatedBooking"]
    C1 -- "Cancel" --> C1c["cancelAttendeeSeat"]
```
**Diagram: Seated Event Logic Flow**
Sources:
- [packages/features/bookings/lib/handleSeats/handleSeats.ts:1-100]()
- [packages/features/bookings/lib/handleSeats/create/createNewSeat.ts:1-100]()
- [packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts:1-100]()

### Calendar Event Building (`CalendarEventBuilder`)

The `CalendarEventBuilder` [packages/features/CalendarEventBuilder.ts:83-200]() is a crucial component for constructing the `CalendarEvent` object, which represents the event to be created in external calendars and used for notifications.

The builder pattern allows for flexible construction:
1.  **Static Initialization**: `CalendarEventBuilder.fromBooking` [packages/features/CalendarEventBuilder.ts:97]() fetches booking details including attendees [packages/features/CalendarEventBuilder.ts:132](), video call data [packages/features/CalendarEventBuilder.ts:136](), and custom responses [packages/features/CalendarEventBuilder.ts:152]().
2.  **Adding Metadata**: Methods like `withMetadataAndResponses` [packages/features/CalendarEventBuilder.ts:190]() populate the event with specific user fields.
3.  **Finalization**: The builder produces a `CalendarEvent` [packages/types/Calendar.d.ts:163]() used by the `EventManager`.

Sources:
- [packages/features/CalendarEventBuilder.ts:1-200]()
- [packages/types/Calendar.d.ts:163-233]()

### Payment Integration (`handlePayment`)

If the event type requires payment, the `handlePayment` [packages/features/bookings/lib/handlePayment.ts:1-50]() function is called.

1.  **Payment Processing**: Integrates with providers (Stripe/PayPal) to create a payment intent.
2.  **Booking Status**: The booking status is set to `PENDING` if payment is required and not yet completed, or `ACCEPTED` if successful.
3.  **Webhook Trigger**: `BOOKING_PAYMENT_INITIATED` webhook is fired [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:46]().

Sources:
- [packages/features/bookings/lib/handlePayment.ts:1-50]()
- [packages/features/bookings/lib/service/RegularBookingService.ts:27]()

### Confirmation Flow (`handleConfirmation`)

If the event type requires host confirmation, the booking enters a `PENDING` state. The `confirmHandler` [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts:51]() is responsible for accepting or rejecting these bookings.

1.  **Authorization**: `BookingAccessService` [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts:166]() verifies the host's permission.
2.  **Calendar Creation**: `EventManager.create` [packages/features/bookings/lib/handleConfirmation.ts:80]() creates the event in external calendars.
3.  **Notifications**: `sendScheduledEmailsAndSMS` [packages/features/bookings/lib/handleConfirmation.ts:108]() dispatches confirmation details.
4.  **No-Show Triggers**: `scheduleNoShowTriggers` [packages/features/bookings/lib/handleConfirmation.ts:21]() sets up background tasks for post-event verification.

Sources:
- [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts:1-200]()
- [packages/features/bookings/lib/handleConfirmation.ts:1-150]()

## Booking Cancellation (`handleCancelBooking`)

The `handleCancelBooking` function [packages/features/bookings/lib/handleCancelBooking.ts:80]() manages the cancellation process.

1.  **Retrieval**: `getBookingToDelete` [packages/features/bookings/lib/handleCancelBooking.ts:105]() fetches the record.
2.  **Pre-conditions**: Checks if already cancelled [packages/features/bookings/lib/handleCancelBooking.ts:122]() or if cancellation is disabled [packages/features/bookings/lib/handleCancelBooking.ts:133]().
3.  **Refunds**: `processPaymentRefund` [packages/features/bookings/lib/handleCancelBooking.ts:10]() handles financial reversals.
4.  **Deletion**: `EventManager.delete` removes the event from calendars.
5.  **Task Cleanup**: `cancelNoShowTasksForBooking` [packages/features/bookings/lib/handleCancelBooking.ts:19]() and `deleteWebhookScheduledTriggers` [packages/features/bookings/lib/handleCancelBooking.ts:20]() clean up background jobs.

Sources:
- [packages/features/bookings/lib/handleCancelBooking.ts:1-250]()
- [packages/features/webhooks/lib/scheduleTrigger.ts:1-50]()

## Reschedule Request Handling (`requestRescheduleHandler`)

The `requestRescheduleHandler` [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts:47]() is used when a host requests an attendee to pick a new time.

1.  **Cancellation**: The original booking is marked as `CANCELLED` [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts:82]().
2.  **Cleanup**: Webhooks and no-show tasks for the old slot are deleted [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts:90-91]().
3.  **Calendar Sequence**: The `iCalSequence` is incremented [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts:138]() to notify calendar providers of the update.
4.  **Notification**: `sendRequestRescheduleEmailAndSMS` [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts:7]() sends the request to the attendee.

```mermaid
graph LR
    A["Existing Booking"] -- "requestRescheduleHandler" --> B["Status: CANCELLED"]
    B --> C["deleteWebhookScheduledTriggers"]
    B --> D["CalendarEventBuilder (iCalSequence++)"]
    D --> E["sendRequestRescheduleEmailAndSMS"]
```
**Diagram: Reschedule Request Flow**
Sources:
- [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts:1-165]()
- [packages/features/bookings/repositories/BookingRepository.ts:1-200]()

---

# Page: Booking Management UI

# Booking Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/v2/src/modules/destination-calendars/controllers/destination-calendars.controller.e2e-spec.ts](apps/api/v2/src/modules/destination-calendars/controllers/destination-calendars.controller.e2e-spec.ts)
- [apps/api/v2/test/mocks/calendars-service-mock.ts](apps/api/v2/test/mocks/calendars-service-mock.ts)
- [apps/web/app/(use-page-wrapper)/(main-nav)/bookings/[status]/page.tsx](apps/web/app/(use-page-wrapper)/(main-nav)/bookings/[status]/page.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(admin-layout)/AdminLayoutAppDirClient.tsx](apps/web/app/(use-page-wrapper)/settings/(admin-layout)/AdminLayoutAppDirClient.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(admin-layout)/layout.tsx](apps/web/app/(use-page-wrapper)/settings/(admin-layout)/layout.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx](apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/layout.tsx](apps/web/app/(use-page-wrapper)/settings/(settings-layout)/layout.tsx)
- [apps/web/components/booking/BookingListItem.tsx](apps/web/components/booking/BookingListItem.tsx)
- [apps/web/components/booking/CancelBooking.tsx](apps/web/components/booking/CancelBooking.tsx)
- [apps/web/components/booking/actions/BookingActionsDropdown.tsx](apps/web/components/booking/actions/BookingActionsDropdown.tsx)
- [apps/web/components/booking/actions/BookingActionsStoreProvider.tsx](apps/web/components/booking/actions/BookingActionsStoreProvider.tsx)
- [apps/web/components/booking/actions/bookingActions.test.ts](apps/web/components/booking/actions/bookingActions.test.ts)
- [apps/web/components/booking/actions/bookingActions.ts](apps/web/components/booking/actions/bookingActions.ts)
- [apps/web/components/booking/actions/store.ts](apps/web/components/booking/actions/store.ts)
- [apps/web/components/booking/types.ts](apps/web/components/booking/types.ts)
- [apps/web/components/dialog/AddGuestsDialog.tsx](apps/web/components/dialog/AddGuestsDialog.tsx)
- [apps/web/components/dialog/EditLocationDialog.tsx](apps/web/components/dialog/EditLocationDialog.tsx)
- [apps/web/components/dialog/RescheduleDialog.tsx](apps/web/components/dialog/RescheduleDialog.tsx)
- [apps/web/components/dialog/WrongAssignmentDialog.tsx](apps/web/components/dialog/WrongAssignmentDialog.tsx)
- [apps/web/lib/booking.ts](apps/web/lib/booking.ts)
- [apps/web/modules/bookings/components/BookingDetailsSheet.test.tsx](apps/web/modules/bookings/components/BookingDetailsSheet.test.tsx)
- [apps/web/modules/bookings/components/BookingDetailsSheet.tsx](apps/web/modules/bookings/components/BookingDetailsSheet.tsx)
- [apps/web/modules/bookings/components/BookingListContainer.tsx](apps/web/modules/bookings/components/BookingListContainer.tsx)
- [apps/web/modules/bookings/hooks/useActiveFiltersValidator.test.ts](apps/web/modules/bookings/hooks/useActiveFiltersValidator.test.ts)
- [apps/web/modules/bookings/hooks/useActiveFiltersValidator.ts](apps/web/modules/bookings/hooks/useActiveFiltersValidator.ts)
- [apps/web/modules/bookings/store/bookingDetailsSheetStore.tsx](apps/web/modules/bookings/store/bookingDetailsSheetStore.tsx)
- [apps/web/modules/bookings/views/bookings-single-view.getServerSideProps.tsx](apps/web/modules/bookings/views/bookings-single-view.getServerSideProps.tsx)
- [apps/web/modules/bookings/views/bookings-single-view.tsx](apps/web/modules/bookings/views/bookings-single-view.tsx)
- [apps/web/modules/bookings/views/bookings-view.tsx](apps/web/modules/bookings/views/bookings-view.tsx)
- [apps/web/modules/calendars/weeklyview/components/event/Event.tsx](apps/web/modules/calendars/weeklyview/components/event/Event.tsx)
- [packages/app-store/locations.ts](packages/app-store/locations.ts)
- [packages/emails/email-manager.ts](packages/emails/email-manager.ts)
- [packages/emails/src/templates/index.ts](packages/emails/src/templates/index.ts)
- [packages/features/bookings/lib/getUserBooking.ts](packages/features/bookings/lib/getUserBooking.ts)
- [packages/features/bookings/lib/handleCancelBooking/test/handleCancelBooking.test.ts](packages/features/bookings/lib/handleCancelBooking/test/handleCancelBooking.test.ts)
- [packages/features/bookings/lib/interfaces/IBookingCancelService.ts](packages/features/bookings/lib/interfaces/IBookingCancelService.ts)
- [packages/features/credentials/services/CredentialAccessService.test.ts](packages/features/credentials/services/CredentialAccessService.test.ts)
- [packages/features/credentials/services/CredentialAccessService.ts](packages/features/credentials/services/CredentialAccessService.ts)
- [packages/features/data-table/index.ts](packages/features/data-table/index.ts)
- [packages/features/di/containers/DestinationCalendar.ts](packages/features/di/containers/DestinationCalendar.ts)
- [packages/features/di/modules/DestinationCalendar.ts](packages/features/di/modules/DestinationCalendar.ts)
- [packages/features/flags/hooks/useIsFeatureEnabledForTeam.ts](packages/features/flags/hooks/useIsFeatureEnabledForTeam.ts)
- [packages/lib/__tests__/buildCalEventFromBooking.test.ts](packages/lib/__tests__/buildCalEventFromBooking.test.ts)
- [packages/lib/buildCalEventFromBooking.ts](packages/lib/buildCalEventFromBooking.ts)
- [packages/lib/dayjs/formatToLocalizedTimezone.test.ts](packages/lib/dayjs/formatToLocalizedTimezone.test.ts)
- [packages/platform/types/bookings/2024-08-13/inputs/get-bookings.input.ts](packages/platform/types/bookings/2024-08-13/inputs/get-bookings.input.ts)
- [packages/trpc/server/routers/viewer/admin/_router.ts](packages/trpc/server/routers/viewer/admin/_router.ts)
- [packages/trpc/server/routers/viewer/bookings/_router.tsx](packages/trpc/server/routers/viewer/bookings/_router.tsx)
- [packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts](packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/addGuests.schema.ts](packages/trpc/server/routers/viewer/bookings/addGuests.schema.ts)
- [packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts](packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/get.handler.integration-test.ts](packages/trpc/server/routers/viewer/bookings/get.handler.integration-test.ts)
- [packages/trpc/server/routers/viewer/bookings/get.handler.test.ts](packages/trpc/server/routers/viewer/bookings/get.handler.test.ts)
- [packages/trpc/server/routers/viewer/bookings/get.handler.ts](packages/trpc/server/routers/viewer/bookings/get.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/get.schema.ts](packages/trpc/server/routers/viewer/bookings/get.schema.ts)
- [packages/trpc/server/routers/viewer/bookings/reportBooking.handler.ts](packages/trpc/server/routers/viewer/bookings/reportBooking.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/reportWrongAssignment.handler.test.ts](packages/trpc/server/routers/viewer/bookings/reportWrongAssignment.handler.test.ts)
- [packages/trpc/server/routers/viewer/bookings/reportWrongAssignment.handler.ts](packages/trpc/server/routers/viewer/bookings/reportWrongAssignment.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/reportWrongAssignment.schema.ts](packages/trpc/server/routers/viewer/bookings/reportWrongAssignment.schema.ts)
- [packages/trpc/server/routers/viewer/bookings/requestReschedule.schema.ts](packages/trpc/server/routers/viewer/bookings/requestReschedule.schema.ts)

</details>



This page details the user interface and underlying logic for managing bookings within the Cal.diy application. It covers the bookings list view, the `BookingListItem` component, the booking detail sheet, various action dialogs (cancel, reschedule, add guests, wrong assignment, no-show), the tRPC bookings router, and the Kysely-based union query used for fetching booking data.

## Bookings List View

The bookings list view is the primary interface for users to see and interact with their scheduled events. It displays a list of bookings, categorized by status (e.g., upcoming, past, cancelled, unconfirmed, recurring).

The main component responsible for rendering the bookings list is `Bookings` [apps/web/modules/bookings/views/bookings-view.tsx:60-76](). This component uses a `DataTableProvider` [apps/web/modules/bookings/views/bookings-view.tsx:68-72]() to manage filtering and segmentation of the booking data.

### System Segments

The `useSystemSegments` hook [apps/web/modules/bookings/views/bookings-view.tsx:32-58]() defines predefined filters for the bookings list. For instance, it provides a "My Bookings" segment [apps/web/modules/bookings/views/bookings-view.tsx:40-53]() that filters bookings by the current user's ID using `ColumnFilterType.MULTI_SELECT` [apps/web/modules/bookings/views/bookings-view.tsx:47]().

### Booking List Container

The `BookingListContainer` [apps/web/modules/bookings/views/bookings-view.tsx:84-89]() is responsible for rendering the actual list of `BookingListItem` components. It receives the current `status`, user `permissions`, and feature flags (`bookingsV3Enabled`, `bookingAuditEnabled`) as props.

**Sources:**
- [apps/web/modules/bookings/views/bookings-view.tsx:1-101]()

## BookingListItem Component

The `BookingListItem` component [apps/web/components/booking/BookingListItem.tsx:130-590]() represents a single booking entry in the list. It displays key information about the booking and provides interactive elements for managing it.

### Data Parsing and State

The `buildParsedBooking` function [apps/web/components/booking/BookingListItem.tsx:70-88]() processes the raw booking data, extracting relevant fields and parsing metadata using `bookingMetadataSchema` [apps/web/components/booking/BookingListItem.tsx:80-81]().

The component determines various booking states such as `isUpcoming`, `isOngoing`, `isBookingInPast`, `isCancelled`, `isConfirmed`, `isRejected`, `isPending`, `isRescheduled`, and `isRecurring` [apps/web/components/booking/BookingListItem.tsx:161-169]() based on the booking's `startTime`, `endTime`, and `status`.

### Displayed Information

Each `BookingListItem` displays:
- Event type title and color [apps/web/components/booking/BookingListItem.tsx:185-187]().
- Booking status badge (e.g., "Pending", "Cancelled") [apps/web/components/booking/BookingListItem.tsx:23-24]().
- Attendee names and avatars [apps/web/components/booking/BookingListItem.tsx:249-251]().
- Date and time of the booking, formatted according to the user's locale and timezone [apps/web/components/booking/BookingListItem.tsx:260-262]().
- Location details, including a link to join if it's a video call [apps/web/components/booking/BookingListItem.tsx:189-191]().
- Recurring event information if applicable [apps/web/components/booking/BookingListItem.tsx:300-302]().

### Actions and Interactivity

The `BookingListItem` provides a `BookingActionsDropdown` [apps/web/components/booking/BookingListItem.tsx:49]() which contains various actions depending on the booking's status and the user's permissions. These actions include:
- Accept/Reject (for pending bookings) [apps/web/components/booking/BookingListItem.tsx:47-48]().
- Reschedule, Cancel, and Add Guests [apps/web/components/booking/BookingListItem.tsx:49-50]().
- Report Wrong Assignment [apps/web/components/booking/BookingListItem.tsx:43]().

Clicking on a booking item opens the `BookingDetailsSheet` [apps/web/components/booking/BookingListItem.tsx:143-144]().

**Sources:**
- [apps/web/components/booking/BookingListItem.tsx:1-590]()

## Booking Detail Sheet

The `BookingDetailsSheet` [apps/web/modules/bookings/components/BookingDetailsSheet.tsx:63-97]() provides a comprehensive view of a single booking. It's a slide-over panel that appears when a user clicks on a `BookingListItem`.

### State Management

The `useBookingDetailsSheetStore` [apps/web/modules/bookings/store/bookingDetailsSheetStore.tsx:1-100]() is a Zustand store that manages the state of the booking detail sheet, including which booking is currently selected (`selectedBookingUid`) and the active segment within the sheet (e.g., "info" or "history").

### Content and Sections

The sheet is divided into two main segments: "Info" and "History" [apps/web/modules/bookings/components/BookingDetailsSheet.tsx:109-139]().
- **Info Tab**: Displays detailed information about the booking, including event title, host/attendee details, date, time, and timezone. It also includes a "Join Meeting" button [apps/web/modules/bookings/components/BookingDetailsSheet.tsx:51]() if a video link is present.
- **History Tab**: (If `bookingAuditEnabled` is true) shows a timeline of changes and actions related to the booking [apps/web/modules/bookings/components/BookingDetailsSheet.tsx:121-124]().

### Navigation

The sheet supports navigation between bookings in the current list using "Next" and "Previous" buttons [apps/web/modules/bookings/components/BookingDetailsSheet.tsx:190-196](). It also handles keyboard shortcuts for navigation and closing the sheet via `createBookingSheetKeydownHandler` [apps/web/modules/bookings/components/BookingDetailsSheet.tsx:207-212]().

**Sources:**
- [apps/web/modules/bookings/components/BookingDetailsSheet.tsx:1-212]()
- [apps/web/modules/bookings/store/bookingDetailsSheetStore.tsx:1-100]()

## Action Dialogs

Several dialogs are used to facilitate specific booking management actions.

### Cancel Booking Dialog

The `CancelBooking` component [apps/web/components/booking/CancelBooking.tsx:118-205]() is used to cancel a booking.
- It allows the user to provide a cancellation reason [apps/web/components/booking/CancelBooking.tsx:119]().
- It checks for and warns about potential no-show cancellation fees using `shouldChargeNoShowCancellationFee` [apps/web/components/booking/CancelBooking.tsx:155-159]().
- It supports internal note presets for hosts [apps/web/components/booking/CancelBooking.tsx:28-32]().

### Edit Location Dialog

The `EditLocationDialog` [apps/web/components/dialog/EditLocationDialog.tsx:82-212]() allows users to update the meeting location for an existing booking.
- It uses `LocationSelect` to choose between various location types (In-Person, Phone, Video, etc.) [apps/web/components/dialog/EditLocationDialog.tsx:20-21]().
- It validates the input based on the selected location type, such as checking for valid URLs or phone numbers [apps/web/components/dialog/EditLocationDialog.tsx:107-152]().

**Sources:**
- [apps/web/components/booking/CancelBooking.tsx:1-205]()
- [apps/web/components/dialog/EditLocationDialog.tsx:1-212]()

## tRPC Bookings Router

The frontend UI interacts with the backend primarily through tRPC. The bookings-related tRPC procedures are defined in the bookings router.

### `viewer.bookings.get`

This procedure [packages/trpc/server/routers/viewer/bookings/get.handler.ts:40-85]() is responsible for fetching a list of bookings based on various filters and pagination parameters.
- It supports filtering by `statuses` (e.g., "upcoming", "past", "cancelled") [packages/trpc/server/routers/viewer/bookings/get.handler.ts:57-59]().
- It leverages the `getAllUserBookings` utility [packages/trpc/server/routers/viewer/bookings/get.handler.ts:61]() to retrieve booking data.

### `viewer.bookings.editLocation`

The `editLocation.handler.ts` [packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts:31-37]() handles updating the location of a booking.
- It uses `EventManager` [packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts:43]() to update the location in connected calendar apps via `eventManager.updateLocation` [packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts:52]().
- It updates the booking's `location` and `metadata` in the database via `BookingRepository.updateLocationById` [packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts:111-123]().
- It sends location change emails and SMS notifications via `sendLocationChangeEmailsAndSMS` [packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts:4]().

**Sources:**
- [packages/trpc/server/routers/viewer/bookings/get.handler.ts:1-85]()
- [packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts:1-213]()

## Kysely-based Union Query for Fetching Bookings

The `getBookings` function [packages/trpc/server/routers/viewer/bookings/get.handler.ts:93-205]() in `get.handler.ts` is central to fetching booking data. It constructs a complex Kysely-based union query to retrieve bookings relevant to a user.

### Query Construction

The function builds multiple sub-queries and combines them using `union` to cover different scenarios:
1.  **Bookings created by the filtered users**: Filters `Booking` records where `userId` is in `filters.userIds` [packages/trpc/server/routers/viewer/bookings/get.handler.ts:167-176]().
2.  **Attendee email matches filtered users' emails**: Joins `Booking` with `Attendee` and filters by `Attendee.email` [packages/trpc/server/routers/viewer/bookings/get.handler.ts:181-192]().
3.  **Seat reference attendee email matches filtered users' emails**: Joins `Booking` with `BookingSeat` and `Attendee` to filter by `Attendee.email` associated with a seat [packages/trpc/server/routers/viewer/bookings/get.handler.ts:196-205]().

### Permission Checks

Before executing the query, the function ensures the user has the necessary permissions to view bookings for specified `userIds`, throwing a `FORBIDDEN` error if checks fail [packages/trpc/server/routers/viewer/bookings/get.handler.ts:159-164]().

**Sources:**
- [packages/trpc/server/routers/viewer/bookings/get.handler.ts:93-205]()

### Diagram: Booking Data Flow and UI Interaction

```mermaid
graph TD
    subgraph "Frontend (apps/web)"
        A["Bookings List View"] --> B["BookingListItem"]
        B --> C{"Booking Actions Dropdown"}
        B -- "Click" --> D["BookingDetailsSheet"]
        C -- "Cancel, Reschedule, etc." --> E["Action Dialogs"]
        D -- "Join Meeting" --> F["External Meeting Link"]
    end

    subgraph "Backend (tRPC Server)"
        G["tRPC Router: viewer.bookings"]
        G -- "get(filters, pagination)" --> H["getHandler"]
        G -- "editLocation(input)" --> J["editLocationHandler"]
        G -- "cancel(input)" --> M["cancelHandler"]
    end

    subgraph "Data Layer"
        N["getBookings (Kysely Union)"]
        O["BookingRepository"]
        Q["PostgreSQL Database"]
    end

    A -- "Fetch Bookings" --> G
    H -- "Construct Query" --> N
    N -- "Execute Union Query" --> Q
    J -- "Update Booking Location" --> O
    O -- "Persist Changes" --> Q
    M -- "Handle Cancellation" --> O

    E -- "Trigger Action" --> G
    J -- "Send Notifications" --> R["EmailManager"]
    R -- "Send Emails/SMS" --> S["Email/SMS Service"]

    subgraph "External Services"
        T["Calendar Integrations"]
        U["Video Conferencing (Daily, Zoom)"]
    end

    J -- "Update Calendar Event" --> T
    J -- "Update Video Metadata" --> U
```
**Diagram: Booking Data Flow and UI Interaction**

Sources:
- [apps/web/modules/bookings/views/bookings-view.tsx:1-101]()
- [packages/trpc/server/routers/viewer/bookings/get.handler.ts:1-205]()
- [packages/trpc/server/routers/viewer/bookings/editLocation.handler.ts:1-213]()

### Diagram: Kysely Booking Query Logic

```mermaid
graph TD
    subgraph "getBookings Function"
        A["Start: getBookings"] --> B["Permission Check Service"]
        B -- "Valid Permissions" --> C["Fetch EventType IDs from Team Filters"]
        C --> D["Fetch Attendee Emails from User Filters"]
        D --> E{"Are userIds filters present?"}

        E -- "Yes" --> G["Validate userIds within Org/Team"]
        G -- "Invalid" --> H["Throw FORBIDDEN Error"]
        G -- "Valid" --> I["Subquery 1: Booking.userId matches"]
        I --> J["Subquery 2: Attendee.email matches"]
        J --> K["Subquery 3: BookingSeat.Attendee.email matches"]
        K --> L["Combine with UNION ALL"]
        
        E -- "No" --> L
        
        L --> M["Apply Status Filters"]
        M --> N["Apply Date Range Filters"]
        N --> O["Apply Sorting & Pagination"]
        O --> P["Execute Kysely Query"]
        P --> Q["Return Bookings Result"]
    end

    subgraph "Database Tables"
        DB_B["Booking"]
        DB_A["Attendee"]
        DB_BS["BookingSeat"]
    end

    I -- "Select" --> DB_B
    J -- "Join" --> DB_A
    K -- "Join" --> DB_BS
```
**Diagram: Kysely Booking Query Logic**

Sources:
- [packages/trpc/server/routers/viewer/bookings/get.handler.ts:93-205]()

---

# Page: App Store & Integrations

# App Store & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app-store-cli/src/build.ts](packages/app-store-cli/src/build.ts)
- [packages/app-store/_utils/getAnalytics.ts](packages/app-store/_utils/getAnalytics.ts)
- [packages/app-store/analytics.services.generated.ts](packages/app-store/analytics.services.generated.ts)
- [packages/app-store/apps.browser.generated.tsx](packages/app-store/apps.browser.generated.tsx)
- [packages/app-store/apps.keys-schemas.generated.ts](packages/app-store/apps.keys-schemas.generated.ts)
- [packages/app-store/apps.metadata.generated.ts](packages/app-store/apps.metadata.generated.ts)
- [packages/app-store/apps.schemas.generated.ts](packages/app-store/apps.schemas.generated.ts)
- [packages/app-store/apps.server.generated.ts](packages/app-store/apps.server.generated.ts)
- [packages/app-store/bookerApps.metadata.generated.ts](packages/app-store/bookerApps.metadata.generated.ts)
- [packages/app-store/calendar.services.generated.ts](packages/app-store/calendar.services.generated.ts)
- [packages/app-store/databuddy/DESCRIPTION.md](packages/app-store/databuddy/DESCRIPTION.md)
- [packages/app-store/databuddy/api/add.ts](packages/app-store/databuddy/api/add.ts)
- [packages/app-store/databuddy/api/index.ts](packages/app-store/databuddy/api/index.ts)
- [packages/app-store/databuddy/components/EventTypeAppCardInterface.tsx](packages/app-store/databuddy/components/EventTypeAppCardInterface.tsx)
- [packages/app-store/databuddy/components/EventTypeAppSettingsInterface.tsx](packages/app-store/databuddy/components/EventTypeAppSettingsInterface.tsx)
- [packages/app-store/dub/api/add.ts](packages/app-store/dub/api/add.ts)
- [packages/app-store/dub/lib/AnalyticsService.ts](packages/app-store/dub/lib/AnalyticsService.ts)
- [packages/app-store/dub/lib/index.ts](packages/app-store/dub/lib/index.ts)
- [packages/app-store/dub/zod.ts](packages/app-store/dub/zod.ts)
- [packages/app-store/googlevideo/zod.ts](packages/app-store/googlevideo/zod.ts)
- [packages/app-store/payment.services.generated.ts](packages/app-store/payment.services.generated.ts)
- [packages/app-store/redirect-apps.generated.ts](packages/app-store/redirect-apps.generated.ts)
- [packages/app-store/video.adapters.generated.ts](packages/app-store/video.adapters.generated.ts)
- [packages/types/AppMetaSchema.ts](packages/types/AppMetaSchema.ts)
- [setupVitest.ts](setupVitest.ts)

</details>



The Cal.diy App Store provides a flexible and extensible way to integrate with various third-party services, enhancing the core scheduling functionality. This page offers a high-level overview of the App Store's architecture, its code-generation system, and the different categories of integrations available. Detailed information for each integration category is provided in dedicated child pages.

## App Store Architecture & Build Pipeline

The App Store leverages a convention-over-configuration plugin system, allowing developers to easily add new integrations. Each app resides in its own directory within `packages/app-store/`, containing essential files like `config.json` for metadata, `zod.ts` for schema validation, an `api/` directory for server-side logic, and `components/` for UI elements.

A crucial part of this architecture is the `app-store-cli` build step [packages/app-store-cli/src/build.ts:45-46](). This CLI tool automatically scans the app directories and generates several `*.generated.ts` files, such as `apps.metadata.generated.ts` [packages/app-store/apps.metadata.generated.ts:1-116](), `apps.server.generated.ts` [packages/app-store/apps.server.generated.ts:1-91](), `apps.browser.generated.tsx` [packages/app-store/apps.browser.generated.tsx:1-71](), `apps.schemas.generated.ts` [packages/app-store/apps.schemas.generated.ts:1-107](), and `apps.keys-schemas.generated.ts` [packages/app-store/apps.keys-schemas.generated.ts:1-107](). These generated files consolidate app metadata, API handlers, and UI components, making them easily discoverable and usable throughout the application. For instance, `apiHandlers` [packages/app-store/apps.server.generated.ts:5-90]() provides a gateway to server-side API logic for each app.

The system also handles OAuth state encoding and utilizes an `AppDeclarativeHandler` for managing app lifecycle events.

For a deep dive into the plugin system, directory structure, code generation, and core components, see [App Store Architecture & Build Pipeline](#5.1).

### App Store Code Generation Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputConfig["Integration Requirements (Metadata, UI, API)"]
    end

    subgraph "Code Entity Space: Input"
        Dir["packages/app-store/<app-name>/"]
        Config["config.json / _metadata.ts"]
        Zod["zod.ts (appDataSchema)"]
        API["api/ (index.ts)"]
        Comp["components/"]
    end

    subgraph "Code Entity Space: Build System"
        CLI["app-store-cli build.ts"]
        GenMeta["apps.metadata.generated.ts"]
        GenServer["apps.server.generated.ts (apiHandlers)"]
        GenBrowser["apps.browser.generated.tsx (InstallAppButtonMap)"]
        GenSchemas["apps.schemas.generated.ts (appDataSchemas)"]
    end

    InputConfig --> Dir
    Dir --> Config
    Dir --> Zod
    Dir --> API
    Dir --> Comp

    Config & Zod & API & Comp --> CLI
    CLI --> GenMeta
    CLI --> GenServer
    CLI --> GenBrowser
    CLI --> GenSchemas

    GenMeta --> Frontend["App Store Gallery UI"]
    GenServer --> Backend["Next.js /api/integrations/ handlers"]
    GenBrowser --> Booker["Booker UI Components"]
```
Sources: [packages/app-store-cli/src/build.ts:45-112](), [packages/app-store/apps.server.generated.ts:5-90](), [packages/app-store/apps.browser.generated.tsx:6-54](), [packages/app-store/apps.schemas.generated.ts:55-106]()

## Integration Categories

The App Store categorizes integrations to manage different types of external services. These categories are defined in app metadata and dictate how the application interacts with the plugin.

Each app's metadata, defined in `config.json` or `_metadata.ts` [packages/app-store-cli/src/build.ts:82-98](), specifies its properties like `type`, `name`, `description`, and `logo`. The `app-store-cli` aggregates these into `appStoreMetadata` [packages/app-store/apps.metadata.generated.ts:116]().

| Category | Primary Interface/Map | Key Examples |
| :--- | :--- | :--- |
| **Calendar** | `CalendarServiceMap` | Google, Office 365, Apple, CalDAV |
| **Video** | `VideoApiAdapterMap` | Zoom, Daily.co, Google Meet, Webex |
| **Analytics** | `AnalyticsServiceMap` | Dub, GA4, Fathom, Plausible |
| **Payment** | `PaymentServiceMap` | Stripe, PayPal, HitPay |
| **CRM** | `CrmServiceMap` | Salesforce, HubSpot, Pipedrive |

### App Metadata Logic

```mermaid
graph LR
    subgraph "App Definition"
        C["config.json"] -- "Parsed by" --> S["AppMetaSchema"]
        M["_metadata.ts"] -- "Exported as" --> ME["metadata object"]
    end

    subgraph "Build Process"
        CLI["app-store-cli/src/build.ts"]
        CLI -- "forEachAppDir" --> Process["generateFiles()"]
    end

    C --> CLI
    M --> CLI
    Process --> Out["apps.metadata.generated.ts"]
    Process --> OutB["bookerApps.metadata.generated.ts"]

    style Out stroke-width:2px
    style OutB stroke-width:2px
```
Sources: [packages/app-store-cli/src/build.ts:80-112](), [packages/app-store/apps.metadata.generated.ts:116-119](), [packages/app-store/bookerApps.metadata.generated.ts:50-96]()

## Calendar Integrations

Calendar integrations are fundamental to Cal.diy's functionality, allowing users to connect their external calendars to manage availability and create events. The system provides a unified `Calendar` interface, with various provider implementations mapped in `CalendarServiceMap` [packages/app-store/calendar.services.generated.ts:5-20]().

These integrations handle OAuth callback flows for secure authentication and persist credentials for ongoing access. The system supports a wide range of providers including Google Calendar, Office 365, Exchange, and niche providers like Lark or Feishu [packages/app-store/apps.metadata.generated.ts:37,56]().

For details on calendar integrations, including OAuth flows and credential management, see [Calendar Integrations](#5.2).

## Video Conferencing Integrations

Video conferencing integrations enable users to automatically generate meeting links for their scheduled events. The `VideoApiAdapter` interface defines the contract for these integrations, with implementations for popular services mapped in `VideoApiAdapterMap` [packages/app-store/video.adapters.generated.ts:5-21]().

Notable integrations include Daily.co (the native Cal Video solution), Zoom, and Office 365 Video [packages/app-store/apps.metadata.generated.ts:21,70,115](). The system ensures that if `NEXT_PUBLIC_IS_E2E` is enabled, adapters are bypassed for testing stability [packages/app-store/video.adapters.generated.ts:6-8]().

For a comprehensive overview of video conferencing integrations, including the `VideoApiAdapter` and specific provider details, see [Video Conferencing Integrations](#5.3).

## CRM & Payment Integrations

CRM and payment integrations extend Cal.diy's capabilities to manage customer relationships and handle financial transactions.

The `CrmService` interface defines operations for CRM systems, with implementations for Salesforce and HubSpot [packages/app-store/apps.metadata.generated.ts:49,82](). These integrations typically support functionalities like contact lookup and writing event data back to CRM objects.

The `PaymentService` interface handles payment processing, with implementations for Stripe and PayPal [packages/app-store/apps.metadata.generated.ts:71,89](). The payment flow supports different strategies, such as `ON_BOOKING` (payment at the time of booking) and `HOLD` (payment authorization).

For more information on CRM and payment integrations, including service interfaces and payment flows, see [CRM & Payment Integrations](#5.4).

---

# Page: App Store Architecture & Build Pipeline

# App Store Architecture & Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/components/apps/App.tsx](apps/web/components/apps/App.tsx)
- [packages/app-store-cli/src/build.ts](packages/app-store-cli/src/build.ts)
- [packages/app-store/_appRegistry.ts](packages/app-store/_appRegistry.ts)
- [packages/app-store/_utils/getAnalytics.ts](packages/app-store/_utils/getAnalytics.ts)
- [packages/app-store/_utils/oauth/decodeOAuthState.ts](packages/app-store/_utils/oauth/decodeOAuthState.ts)
- [packages/app-store/_utils/oauth/encodeOAuthState.ts](packages/app-store/_utils/oauth/encodeOAuthState.ts)
- [packages/app-store/analytics.services.generated.ts](packages/app-store/analytics.services.generated.ts)
- [packages/app-store/apps.browser.generated.tsx](packages/app-store/apps.browser.generated.tsx)
- [packages/app-store/apps.keys-schemas.generated.ts](packages/app-store/apps.keys-schemas.generated.ts)
- [packages/app-store/apps.metadata.generated.ts](packages/app-store/apps.metadata.generated.ts)
- [packages/app-store/apps.schemas.generated.ts](packages/app-store/apps.schemas.generated.ts)
- [packages/app-store/apps.server.generated.ts](packages/app-store/apps.server.generated.ts)
- [packages/app-store/basecamp3/api/callback.ts](packages/app-store/basecamp3/api/callback.ts)
- [packages/app-store/bookerApps.metadata.generated.ts](packages/app-store/bookerApps.metadata.generated.ts)
- [packages/app-store/calendar.services.generated.ts](packages/app-store/calendar.services.generated.ts)
- [packages/app-store/databuddy/DESCRIPTION.md](packages/app-store/databuddy/DESCRIPTION.md)
- [packages/app-store/databuddy/api/add.ts](packages/app-store/databuddy/api/add.ts)
- [packages/app-store/databuddy/api/index.ts](packages/app-store/databuddy/api/index.ts)
- [packages/app-store/databuddy/components/EventTypeAppCardInterface.tsx](packages/app-store/databuddy/components/EventTypeAppCardInterface.tsx)
- [packages/app-store/databuddy/components/EventTypeAppSettingsInterface.tsx](packages/app-store/databuddy/components/EventTypeAppSettingsInterface.tsx)
- [packages/app-store/dub/api/add.ts](packages/app-store/dub/api/add.ts)
- [packages/app-store/dub/api/callback.ts](packages/app-store/dub/api/callback.ts)
- [packages/app-store/dub/lib/AnalyticsService.ts](packages/app-store/dub/lib/AnalyticsService.ts)
- [packages/app-store/dub/lib/index.ts](packages/app-store/dub/lib/index.ts)
- [packages/app-store/dub/zod.ts](packages/app-store/dub/zod.ts)
- [packages/app-store/googlevideo/zod.ts](packages/app-store/googlevideo/zod.ts)
- [packages/app-store/hubspot/api/callback.ts](packages/app-store/hubspot/api/callback.ts)
- [packages/app-store/office365video/api/add.ts](packages/app-store/office365video/api/add.ts)
- [packages/app-store/office365video/api/callback.ts](packages/app-store/office365video/api/callback.ts)
- [packages/app-store/office365video/lib/VideoApiAdapter.ts](packages/app-store/office365video/lib/VideoApiAdapter.ts)
- [packages/app-store/payment.services.generated.ts](packages/app-store/payment.services.generated.ts)
- [packages/app-store/redirect-apps.generated.ts](packages/app-store/redirect-apps.generated.ts)
- [packages/app-store/salesforce/api/callback.ts](packages/app-store/salesforce/api/callback.ts)
- [packages/app-store/server.ts](packages/app-store/server.ts)
- [packages/app-store/stripepayment/api/callback.ts](packages/app-store/stripepayment/api/callback.ts)
- [packages/app-store/tandemvideo/api/callback.ts](packages/app-store/tandemvideo/api/callback.ts)
- [packages/app-store/types.d.ts](packages/app-store/types.d.ts)
- [packages/app-store/utils.test.ts](packages/app-store/utils.test.ts)
- [packages/app-store/utils.ts](packages/app-store/utils.ts)
- [packages/app-store/video.adapters.generated.ts](packages/app-store/video.adapters.generated.ts)
- [packages/app-store/webex/api/callback.ts](packages/app-store/webex/api/callback.ts)
- [packages/app-store/webex/lib/VideoApiAdapter.ts](packages/app-store/webex/lib/VideoApiAdapter.ts)
- [packages/app-store/zoho-bigin/api/callback.ts](packages/app-store/zoho-bigin/api/callback.ts)
- [packages/app-store/zohocrm/api/callback.ts](packages/app-store/zohocrm/api/callback.ts)
- [packages/lib/apps/getInstallCountPerApp.ts](packages/lib/apps/getInstallCountPerApp.ts)
- [packages/trpc/server/routers/viewer/apps/appById.handler.test.ts](packages/trpc/server/routers/viewer/apps/appById.handler.test.ts)
- [packages/trpc/server/routers/viewer/apps/appById.handler.ts](packages/trpc/server/routers/viewer/apps/appById.handler.ts)
- [packages/trpc/server/routers/viewer/apps/updateUserDefaultConferencingApp.handler.ts](packages/trpc/server/routers/viewer/apps/updateUserDefaultConferencingApp.handler.ts)
- [packages/types/App.d.ts](packages/types/App.d.ts)
- [packages/types/AppMetaSchema.ts](packages/types/AppMetaSchema.ts)
- [setupVitest.ts](setupVitest.ts)

</details>



This page details the architecture and build process for the Cal.diy App Store, which enables a convention-over-configuration plugin system for various integrations. It covers the standardized directory structure for apps, the `app-store-cli` build step that generates critical TypeScript files, the `AppDeclarativeHandler` for API interactions, OAuth state encoding, and the `apiHandlers` gateway for server-side app logic.

## App Directory Structure

Each app in the Cal.diy App Store adheres to a specific directory structure within the `packages/app-store/` directory. This convention allows the build pipeline to automatically discover and integrate apps.

A typical app directory, such as `packages/app-store/databuddy/`, contains the following key files and directories:

*   `config.json`: This file defines the app's metadata, such as its name, description, categories, and other properties. It is parsed against the `AppMetaSchema` [packages/app-store-cli/src/build.ts:84-94]().
*   `zod.ts`: Contains Zod schemas for validating app-specific data, including `appDataSchema` for general app settings and `appKeysSchema` for API keys or credentials [packages/app-store/apps.schemas.generated.ts:5-54]().
*   `api/`: Houses server-side API handlers. These are dynamically imported by the `apiHandlers` gateway [packages/app-store/apps.server.generated.ts:5-90]().
*   `components/`: Contains React components for the app's UI, such as `InstallAppButton`, `AppSettingsInterface`, and `EventTypeAppCardInterface`. These are dynamically imported via `next/dynamic` [packages/app-store/apps.browser.generated.tsx:6-54]().
*   `_metadata.ts`: For complex apps that require dynamic logic in their metadata definition, this file is used instead of a static `config.json` [packages/app-store-cli/src/build.ts:95-97]().

**Sources:**
* [packages/app-store-cli/src/build.ts:84-97]()
* [packages/app-store/apps.browser.generated.tsx:6-54]()
* [packages/app-store/apps.server.generated.ts:5-90]()
* [packages/app-store/apps.schemas.generated.ts:5-54]()

## app-store-cli Build Step

The `app-store-cli` is a crucial part of the App Store's architecture. It automates the generation of several TypeScript files that consolidate app metadata, schemas, and UI components, enabling dynamic loading and integration. This build step is triggered by `yarn app-store:build` [packages/app-store/apps.metadata.generated.ts:2]().

The `generateFiles` function in `packages/app-store-cli/src/build.ts` is responsible for:

1.  **Discovering Apps**: It scans the `packages/app-store/` directory, including subdirectories like `ee` and `templates` [packages/app-store-cli/src/build.ts:55-78]().
2.  **Reading App Metadata**: For each app, it attempts to read `config.json` or `_metadata.ts` to get the app's configuration [packages/app-store-cli/src/build.ts:80-100]().
3.  **Generating `*.generated.ts` Files**: Based on the app metadata and file presence, it generates:
    *   `apps.metadata.generated.ts`: A map of app slugs to their full configuration object [packages/app-store/apps.metadata.generated.ts:116-120]().
    *   `apps.server.generated.ts`: An `apiHandlers` object containing dynamic imports for each app's `api` directory [packages/app-store/apps.server.generated.ts:5-90]().
    *   `apps.browser.generated.tsx`: Exports `InstallAppButtonMap`, `AppSettingsComponentsMap`, and `EventTypeAddonMap` using `next/dynamic` [packages/app-store/apps.browser.generated.tsx:6-70]().
    *   `apps.schemas.generated.ts`: Exports an `appDataSchemas` object for validating user-provided app data [packages/app-store/apps.schemas.generated.ts:55-106]().
    *   `apps.keys-schemas.generated.ts`: Exports an `appKeysSchemas` object for validating global API keys [packages/app-store/apps.keys-schemas.generated.ts:55-106]().

### Build Pipeline Flow

```mermaid
graph TD
    "APP_STORE_PATH"["packages/app-store/"] --> "generateFiles"["generateFiles()"]
    "generateFiles" --> "AppMetaSchema"["AppMetaSchema.parse(config.json)"]
    
    subgraph "Code Generation"
        "generateFiles" --> "MetadataGen"["apps.metadata.generated.ts"]
        "generateFiles" --> "ServerGen"["apps.server.generated.ts"]
        "generateFiles" --> "BrowserGen"["apps.browser.generated.tsx"]
        "generateFiles" --> "SchemaGen"["apps.schemas.generated.ts"]
    end

    "ServerGen" --> "apiHandlers"["apiHandlers: Record<string, Promise<any>>"]
    "BrowserGen" --> "dynamicImports"["next/dynamic components"]
```
**Title:** "App Store Build Pipeline and Entity Association"

**Sources:**
* [packages/app-store-cli/src/build.ts:45-112]()
* [packages/app-store-cli/src/build.ts:144-172]()
* [packages/app-store/apps.metadata.generated.ts:116-120]()
* [packages/app-store/apps.server.generated.ts:5-90]()
* [packages/app-store/apps.browser.generated.tsx:5-70]()

## OAuth State Encoding & Callback Handling

For apps using OAuth flows (e.g., Google Calendar, Zoom, Webex), the system maintains state across redirects using encoded tokens.

### State Encoding
When a user clicks "Connect", the application generates an OAuth URL. The `state` parameter is encoded using `encodeOAuthState` (not shown) and decoded in the callback using `decodeOAuthState` [packages/app-store/webex/api/callback.ts:9](). This state typically includes:
*   `returnTo`: The URL to redirect the user back to after successful installation [packages/app-store/types.d.ts:9]().
*   `fromApp`: Whether the request originated from the app store UI [packages/app-store/types.d.ts:11]().
*   `teamId`: Optional context if installing for a specific team [packages/app-store/types.d.ts:13]().

### Callback Handler Implementation
A standard OAuth callback handler (e.g., `webex/api/callback.ts`) performs the following:
1.  Decodes the state via `decodeOAuthState` [packages/app-store/webex/api/callback.ts:16]().
2.  Exchanges the authorization `code` for an access token [packages/app-store/webex/api/callback.ts:21-37]().
3.  Deletes existing credentials for the same app/user to prevent duplicates [packages/app-store/webex/api/callback.ts:69-84]().
4.  Persists the new token using `createOAuthAppCredential` [packages/app-store/webex/api/callback.ts:86]().
5.  Redirects the user to the `returnTo` path or the app's settings page [packages/app-store/webex/api/callback.ts:88-90]().

**Sources:**
* [packages/app-store/webex/api/callback.ts:13-91]()
* [packages/app-store/types.d.ts:8-17]()
* [packages/app-store/_utils/oauth/decodeOAuthState.ts]()

## Integration Adapters (Video & Calendar)

Apps that provide specific functionality (like Video Conferencing) implement a standard interface. For example, `VideoApiAdapter` defines how the system interacts with third-party video providers.

The `TeamsVideoApiAdapter` for Office 365 Video demonstrates the use of `OAuthManager` to handle token refreshes and credential management [packages/app-store/office365video/lib/VideoApiAdapter.ts:40-128]().

### Data Flow: Video Meeting Creation

```mermaid
sequenceDiagram
    participant "BookingService"["BookingService"]
    participant "VideoApiAdapter"["TeamsVideoApiAdapter"]
    participant "OAuthManager"["OAuthManager"]
    participant "ExternalAPI"["Microsoft Graph API"]

    "BookingService" ->> "VideoApiAdapter"["createMeeting(event)"]
    "VideoApiAdapter" ->> "OAuthManager"["getAccessToken()"]
    "OAuthManager" ->> "OAuthManager"["checkExpiry()"]
    alt "Token Expired"
        "OAuthManager" ->> "ExternalAPI"["POST /token (refresh_token)"]
        "ExternalAPI" -->> "OAuthManager"["New Access Token"]
        "OAuthManager" ->> "OAuthManager"["updateTokenObject()"]
    end
    "OAuthManager" -->> "VideoApiAdapter"["Valid Access Token"]
    "VideoApiAdapter" ->> "ExternalAPI"["POST /onlineMeetings"]
    "ExternalAPI" -->> "VideoApiAdapter"["TeamsEventResult"]
    "VideoApiAdapter" -->> "BookingService"["VideoCallData (joinWebUrl)"]
```
**Title:** "Integration Adapter Data Flow (Video Meeting)"

**Sources:**
* [packages/app-store/office365video/lib/VideoApiAdapter.ts:40-128]()
* [packages/app-store/office365video/lib/VideoApiAdapter.ts:22-29]()
* [packages/types/VideoApiAdapter.d.ts]()

## apiHandlers Gateway

The `apiHandlers` object is the server-side entry point for app-specific logic. It allows the core application to route requests to individual app handlers without hard-coding every integration.

In `packages/app-store/apps.server.generated.ts`, every app with an `api` directory is registered:
```typescript
export const apiHandlers = {
  alby: import("./alby/api"),
  applecalendar: import("./applecalendar/api"),
  // ...
  zoomvideo: import("./zoomvideo/api"),
};
```
[packages/app-store/apps.server.generated.ts:5-90]()

When an integration route (e.g., `/api/integrations/[app]/[...path]`) is hit, the system:
1.  Identifies the `app` slug from the URL.
2.  Retrieves the dynamic import from `apiHandlers`.
3.  Awaits the module and executes the corresponding handler (e.g., `add.ts` or `callback.ts`).

**Sources:**
* [packages/app-store/apps.server.generated.ts:5-90]()
* [packages/app-store/webex/api/callback.ts:13-16]()

---

# Page: Calendar Integrations

# Calendar Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [apps/web/app/api/cron/selected-calendars/__tests__/cron.test.ts](apps/web/app/api/cron/selected-calendars/__tests__/cron.test.ts)
- [apps/web/app/api/cron/selected-calendars/route.ts](apps/web/app/api/cron/selected-calendars/route.ts)
- [apps/web/components/apps/CalendarListContainer.tsx](apps/web/components/apps/CalendarListContainer.tsx)
- [apps/web/components/apps/MultiDisconnectIntegration.tsx](apps/web/components/apps/MultiDisconnectIntegration.tsx)
- [apps/web/lib/hooks/useRouterQuery.ts](apps/web/lib/hooks/useRouterQuery.ts)
- [apps/web/modules/apps/components/AdminAppsList.tsx](apps/web/modules/apps/components/AdminAppsList.tsx)
- [apps/web/modules/apps/components/ConferencingAppsViewWebWrapper.tsx](apps/web/modules/apps/components/ConferencingAppsViewWebWrapper.tsx)
- [apps/web/modules/apps/installed/[category]/installed-category-view.tsx](apps/web/modules/apps/installed/[category]/installed-category-view.tsx)
- [apps/web/modules/calendars/components/SelectedCalendarsSettingsWebWrapper.tsx](apps/web/modules/calendars/components/SelectedCalendarsSettingsWebWrapper.tsx)
- [apps/web/playwright/settings/upload-avatar.e2e.ts](apps/web/playwright/settings/upload-avatar.e2e.ts)
- [apps/web/vercel.json](apps/web/vercel.json)
- [packages/app-store/_utils/getCalendar.ts](packages/app-store/_utils/getCalendar.ts)
- [packages/app-store/delegationCredential.ts](packages/app-store/delegationCredential.ts)
- [packages/app-store/exchange2013calendar/lib/CalendarService.ts](packages/app-store/exchange2013calendar/lib/CalendarService.ts)
- [packages/app-store/exchange2016calendar/lib/CalendarService.ts](packages/app-store/exchange2016calendar/lib/CalendarService.ts)
- [packages/app-store/exchangecalendar/lib/CalendarService.ts](packages/app-store/exchangecalendar/lib/CalendarService.ts)
- [packages/app-store/googlecalendar/api/add.ts](packages/app-store/googlecalendar/api/add.ts)
- [packages/app-store/googlecalendar/api/callback.ts](packages/app-store/googlecalendar/api/callback.ts)
- [packages/app-store/googlecalendar/lib/CalendarService.ts](packages/app-store/googlecalendar/lib/CalendarService.ts)
- [packages/app-store/googlecalendar/lib/__mocks__/features.repository.ts](packages/app-store/googlecalendar/lib/__mocks__/features.repository.ts)
- [packages/app-store/googlecalendar/lib/__mocks__/googleapis.ts](packages/app-store/googlecalendar/lib/__mocks__/googleapis.ts)
- [packages/app-store/googlecalendar/lib/__tests__/CalendarService.test.ts](packages/app-store/googlecalendar/lib/__tests__/CalendarService.test.ts)
- [packages/app-store/larkcalendar/api/callback.ts](packages/app-store/larkcalendar/api/callback.ts)
- [packages/app-store/larkcalendar/lib/CalendarService.ts](packages/app-store/larkcalendar/lib/CalendarService.ts)
- [packages/app-store/office365calendar/api/add.ts](packages/app-store/office365calendar/api/add.ts)
- [packages/app-store/office365calendar/api/callback.ts](packages/app-store/office365calendar/api/callback.ts)
- [packages/app-store/office365calendar/lib/CalendarService.ts](packages/app-store/office365calendar/lib/CalendarService.ts)
- [packages/app-store/retell-ai/DESCRIPTION.md](packages/app-store/retell-ai/DESCRIPTION.md)
- [packages/app-store/tests/__mocks__/OAuthManager.ts](packages/app-store/tests/__mocks__/OAuthManager.ts)
- [packages/app-store/vital/components/AppConfiguration.tsx](packages/app-store/vital/components/AppConfiguration.tsx)
- [packages/app-store/webex/README.md](packages/app-store/webex/README.md)
- [packages/app-store/zohocalendar/DESCRIPTION.md](packages/app-store/zohocalendar/DESCRIPTION.md)
- [packages/app-store/zohocalendar/api/add.ts](packages/app-store/zohocalendar/api/add.ts)
- [packages/app-store/zohocalendar/api/callback.ts](packages/app-store/zohocalendar/api/callback.ts)
- [packages/app-store/zohocalendar/lib/CalendarService.ts](packages/app-store/zohocalendar/lib/CalendarService.ts)
- [packages/app-store/zohocalendar/types/ZohoCalendar.ts](packages/app-store/zohocalendar/types/ZohoCalendar.ts)
- [packages/features/apps/components/AppList.tsx](packages/features/apps/components/AppList.tsx)
- [packages/features/apps/components/AppSetDefaultLinkDialog.tsx](packages/features/apps/components/AppSetDefaultLinkDialog.tsx)
- [packages/features/calendar-subscription/lib/cache/CalendarCacheWrapper.ts](packages/features/calendar-subscription/lib/cache/CalendarCacheWrapper.ts)
- [packages/features/calendar-subscription/lib/cache/__tests__/CalendarCacheWrapper.test.ts](packages/features/calendar-subscription/lib/cache/__tests__/CalendarCacheWrapper.test.ts)
- [packages/features/calendar-subscription/lib/telemetry/CalendarTelemetryWrapper.ts](packages/features/calendar-subscription/lib/telemetry/CalendarTelemetryWrapper.ts)
- [packages/features/calendars/lib/CalendarManager.test.ts](packages/features/calendars/lib/CalendarManager.test.ts)
- [packages/features/calendars/lib/CalendarManager.ts](packages/features/calendars/lib/CalendarManager.ts)
- [packages/features/conferencing/lib/videoClient.ts](packages/features/conferencing/lib/videoClient.ts)
- [packages/lib/CalendarService.test.ts](packages/lib/CalendarService.test.ts)
- [packages/lib/CalendarService.ts](packages/lib/CalendarService.ts)
- [packages/lib/OgImages.test.ts](packages/lib/OgImages.test.ts)
- [packages/lib/OgImages.tsx](packages/lib/OgImages.tsx)
- [packages/lib/connectedCalendar.ts](packages/lib/connectedCalendar.ts)
- [packages/lib/constants.ts](packages/lib/constants.ts)
- [packages/lib/sanitizeCalendarObject.ts](packages/lib/sanitizeCalendarObject.ts)
- [packages/platform/atoms/connect/conferencing-apps/AppListCardPlatformWrapper.tsx](packages/platform/atoms/connect/conferencing-apps/AppListCardPlatformWrapper.tsx)
- [packages/platform/atoms/connect/conferencing-apps/ConferencingAppsViewPlatformWrapper.tsx](packages/platform/atoms/connect/conferencing-apps/ConferencingAppsViewPlatformWrapper.tsx)
- [packages/types/Credential.d.ts](packages/types/Credential.d.ts)
- [packages/types/ical.d.ts](packages/types/ical.d.ts)
- [turbo.json](turbo.json)

</details>



This page details the calendar integration system within Cal.diy, covering the `Calendar` interface, its various provider implementations (Google, Office 365, Exchange, Lark, CalDAV), the OAuth callback flows for connecting these services, how credentials are securely stored, the management of `SelectedCalendar` entries, the `CalendarManager` for orchestrating calendar operations, and the calendar cache system for performance optimization.

## The Calendar Interface

The core of the calendar integration system is the `Calendar` interface. This interface abstracts the common operations required for any calendar service, allowing Cal.diy to interact with different providers uniformly.

Key methods implemented by providers include:
*   `getAvailability`: Fetches busy times for a given date range.
*   `listCalendars`: Retrieves a list of calendars associated with the authenticated user.
*   `createEvent`: Creates a new event on a specified calendar.
*   `updateEvent`: Modifies an existing event.
*   `deleteEvent`: Removes an event.

Sources:
* `packages/app-store/googlecalendar/lib/CalendarService.ts:76-76`()
* `packages/app-store/office365calendar/lib/CalendarService.ts:56-56`()
* `packages/lib/CalendarService.ts:9-18`()

## Calendar Provider Implementations

Cal.diy supports various calendar providers, each with its own implementation of the `Calendar` interface. These implementations handle the specifics of interacting with each provider's API.

### Google Calendar
The Google Calendar integration is handled by the `GoogleCalendarService` class.

*   **Authentication**: Uses `OAuth2Client` from `googleapis-common` for OAuth 2.0 authentication. The `CalendarAuth` class manages client instantiation [packages/app-store/googlecalendar/lib/CalendarService.ts:85-86]().
*   **Event Creation**: The `createEvent` method constructs a `calendar_v3.Schema$Event` object, handling attendees, reminders, and location details [packages/app-store/googlecalendar/lib/CalendarService.ts:179-183]().
*   **Availability**: Filters out Google system calendars like holidays and birthdays which do not provide useful free/busy data [packages/app-store/googlecalendar/lib/CalendarService.ts:39-47]().
*   **Primary Calendar**: Fetches the user's primary calendar, which is crucial for default event placement [packages/app-store/googlecalendar/lib/CalendarService.ts:55-55]().

### Office 365 Calendar
The `Office365CalendarService` class interacts with the Microsoft Graph API.

*   **Authentication**: Uses `OAuthManager` for token management, supporting both user-delegated and application-level flows [packages/app-store/office365calendar/lib/CalendarService.ts:68-75]().
*   **Delegation**: Includes specialized logic for handling delegation credential errors and triggering associated webhooks [packages/app-store/office365calendar/lib/CalendarService.ts:126-147]().
*   **Graph API**: Uses the `https://graph.microsoft.com/v1.0` endpoint for operations [packages/app-store/office365calendar/lib/CalendarService.ts:61-61]().

### CalDAV
A generic implementation for CalDAV-compatible servers (e.g., Apple iCloud, Nextcloud).

*   **RFC 5545 Compliance**: Includes a `foldLine` utility to ensure iCalendar strings do not exceed 75 octets [packages/lib/CalendarService.ts:102-125]().
*   **Schedule Agent**: Injects `SCHEDULE-AGENT=CLIENT` into organizer and attendee properties to prevent duplicate invitation emails from the server [packages/lib/CalendarService.ts:145-173]().
*   **DST Handling**: Binary-searches for Daylight Saving Time transitions to ensure `DTSTART` local times are correctly calculated [packages/lib/CalendarService.ts:179-207]().

Sources:
* `packages/app-store/googlecalendar/lib/CalendarService.ts`()
* `packages/app-store/office365calendar/lib/CalendarService.ts`()
* `packages/lib/CalendarService.ts`()

## OAuth Callback Flows

When a user connects an integration, the provider redirects back to Cal.diy's callback endpoint. For Google Calendar, this is handled in `packages/app-store/googlecalendar/api/callback.ts`().

1.  **Code Exchange**: The authorization `code` is exchanged for access and refresh tokens [packages/app-store/googlecalendar/api/callback.ts:53-54]().
2.  **Scope Verification**: Ensures required scopes (e.g., `GOOGLE_CALENDAR_SCOPES`) were granted [packages/app-store/googlecalendar/api/callback.ts:56-57]().
3.  **Credential Persistence**: Tokens are stored via `CredentialRepository.create` [packages/app-store/googlecalendar/api/callback.ts:81-81]().
4.  **SelectedCalendar Setup**: Attempts to automatically select the primary calendar for the user [packages/app-store/googlecalendar/api/callback.ts:119-123](). It handles race conditions where a calendar might already be linked [packages/app-store/googlecalendar/api/callback.ts:126-129]().

Sources:
* `packages/app-store/googlecalendar/api/callback.ts`()
* `packages/features/credentials/repositories/CredentialRepository.ts`()

## Calendar Persistence & Encryption

Sensitive integration data (OAuth tokens) are stored in the `Credential` table.
*   **Encryption**: Data is encrypted using `CALENDSO_ENCRYPTION_KEY` [turbo.json:34](), [.env.example:76]().
*   **Decryption**: Services use `symmetricDecrypt` to retrieve keys for API calls [packages/lib/CalendarService.ts:35-35]().

## CalendarManager

The `CalendarManager` orchestrates interactions across multiple services. It abstracts provider-specific logic into a unified interface for the scheduling engine.

### Code-to-Entity Mapping: Calendar Management
The following diagram maps high-level calendar operations to the specific code entities that handle them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Action1["Fetch Busy Times"]
        Action2["Manage Connected Accounts"]
        Action3["Set Default Calendar"]
    end

    subgraph "Code Entity Space"
        CM["CalendarManager.ts"]
        GCE["getCalendarsEvents.ts"]
        GC["getCalendar.ts"]
        CCV["CalendarListContainer.tsx"]
    end

    Action1 --> GCE
    Action2 --> CCV
    Action3 --> CM

    GCE --> GC
    CM --> GC
    GC --> CM
```

Key functions:
*   **`getCalendarCredentials`**: Filters a user's credentials to find active calendar integrations [packages/features/calendars/lib/CalendarManager.ts:85-98]().
*   **`getConnectedCalendars`**: Fetches all sub-calendars (e.g., "Work", "Personal") for every connected account [packages/features/calendars/lib/CalendarManager.ts:112-128]().
*   **`processEvent`**: Prepares event metadata, including generating rich descriptions and handling privacy settings like `hideOrganizerEmail` [packages/features/calendars/lib/CalendarManager.ts:34-63]().

Sources:
* `packages/features/calendars/lib/CalendarManager.ts`()
* `packages/app-store/_utils/getCalendar.ts`()
* `apps/web/components/apps/CalendarListContainer.tsx`()

## Calendar Cache System

To minimize latency during availability checks, Cal.diy uses a caching layer. This is primarily active when the `mode` is set to `"slots"` [packages/app-store/_utils/getCalendar.ts:54-54]().

### Code-to-Entity Mapping: Caching Flow
This diagram illustrates how the system decides between a fresh API call and a cached response.

```mermaid
graph TD
    subgraph "Process Flow"
        Start["Request Availability"]
        CheckMode{"Mode == 'slots'?"}
        CheckFlags{"Feature Flags Enabled?"}
        WrapCache["CalendarCacheWrapper"]
        WrapTele["CalendarTelemetryWrapper"]
        Original["Original Service (e.g. GoogleCalendarService)"]
    end

    subgraph "Code Entities"
        GET_CAL["getCalendar.ts"]
        FLAGS["FeaturesRepository.ts"]
        CACHE_WRAP["CalendarCacheWrapper.ts"]
        TELE_WRAP["CalendarTelemetryWrapper.ts"]
    end

    Start --> GET_CAL
    GET_CAL --> CheckMode
    CheckMode -- Yes --> CheckFlags
    CheckFlags -- Yes --> WrapCache
    WrapCache --> Original
    CheckFlags -- No --> Original
    Original --> WrapTele
    WrapTele --> TELE_WRAP
    WrapCache --> CACHE_WRAP
```

*   **`CalendarCacheWrapper`**: Intercepts `getAvailability` calls to check the `CalendarCacheEventRepository` [packages/app-store/_utils/getCalendar.ts:98-101]().
*   **Feature Flags**: Caching is controlled by the `CALENDAR_SUBSCRIPTION_CACHE_FEATURE` flag, checked both globally and per-user [packages/app-store/_utils/getCalendar.ts:58-67]().
*   **Telemetry**: Regardless of caching, services are wrapped in `CalendarTelemetryWrapper` to track performance metrics if telemetry is enabled [packages/app-store/_utils/getCalendar.ts:106-118]().

Sources:
* `packages/app-store/_utils/getCalendar.ts`()
* `packages/features/calendar-subscription/lib/cache/CalendarCacheWrapper.ts`()
* `packages/features/calendar-subscription/lib/telemetry/CalendarTelemetryWrapper.ts`()

---

# Page: Video Conferencing Integrations

# Video Conferencing Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/lib/video/[uid]/getServerSideProps.ts](apps/web/lib/video/[uid]/getServerSideProps.ts)
- [apps/web/modules/videos/views/videos-single-view.tsx](apps/web/modules/videos/views/videos-single-view.tsx)
- [apps/web/public/start-recording.svg](apps/web/public/start-recording.svg)
- [apps/web/public/stop-recording.svg](apps/web/public/stop-recording.svg)
- [packages/app-store/_utils/oauth/OAuthManager.test.ts](packages/app-store/_utils/oauth/OAuthManager.test.ts)
- [packages/app-store/_utils/oauth/OAuthManager.ts](packages/app-store/_utils/oauth/OAuthManager.ts)
- [packages/app-store/_utils/oauth/decodeOAuthState.ts](packages/app-store/_utils/oauth/decodeOAuthState.ts)
- [packages/app-store/_utils/oauth/encodeOAuthState.ts](packages/app-store/_utils/oauth/encodeOAuthState.ts)
- [packages/app-store/_utils/oauth/getCurrentTokenObject.ts](packages/app-store/_utils/oauth/getCurrentTokenObject.ts)
- [packages/app-store/_utils/oauth/getTokenObjectFromCredential.ts](packages/app-store/_utils/oauth/getTokenObjectFromCredential.ts)
- [packages/app-store/_utils/oauth/oAuthManagerHelper.ts](packages/app-store/_utils/oauth/oAuthManagerHelper.ts)
- [packages/app-store/_utils/oauth/updateTokenObject.ts](packages/app-store/_utils/oauth/updateTokenObject.ts)
- [packages/app-store/basecamp3/api/callback.ts](packages/app-store/basecamp3/api/callback.ts)
- [packages/app-store/dailyvideo/lib/VideoApiAdapter.ts](packages/app-store/dailyvideo/lib/VideoApiAdapter.ts)
- [packages/app-store/dailyvideo/lib/types.ts](packages/app-store/dailyvideo/lib/types.ts)
- [packages/app-store/dailyvideo/zod.ts](packages/app-store/dailyvideo/zod.ts)
- [packages/app-store/dub/api/callback.ts](packages/app-store/dub/api/callback.ts)
- [packages/app-store/googlecalendar/lib/__mocks__/getGoogleAppKeys.ts](packages/app-store/googlecalendar/lib/__mocks__/getGoogleAppKeys.ts)
- [packages/app-store/hubspot/api/callback.ts](packages/app-store/hubspot/api/callback.ts)
- [packages/app-store/office365video/api/add.ts](packages/app-store/office365video/api/add.ts)
- [packages/app-store/office365video/api/callback.ts](packages/app-store/office365video/api/callback.ts)
- [packages/app-store/office365video/lib/VideoApiAdapter.ts](packages/app-store/office365video/lib/VideoApiAdapter.ts)
- [packages/app-store/salesforce/api/callback.ts](packages/app-store/salesforce/api/callback.ts)
- [packages/app-store/stripepayment/api/callback.ts](packages/app-store/stripepayment/api/callback.ts)
- [packages/app-store/tandemvideo/api/callback.ts](packages/app-store/tandemvideo/api/callback.ts)
- [packages/app-store/types.d.ts](packages/app-store/types.d.ts)
- [packages/app-store/webex/api/callback.ts](packages/app-store/webex/api/callback.ts)
- [packages/app-store/webex/lib/VideoApiAdapter.ts](packages/app-store/webex/lib/VideoApiAdapter.ts)
- [packages/app-store/zoho-bigin/api/callback.ts](packages/app-store/zoho-bigin/api/callback.ts)
- [packages/app-store/zohocrm/api/callback.ts](packages/app-store/zohocrm/api/callback.ts)
- [packages/app-store/zoomvideo/api/add.ts](packages/app-store/zoomvideo/api/add.ts)
- [packages/app-store/zoomvideo/api/callback.ts](packages/app-store/zoomvideo/api/callback.ts)
- [packages/app-store/zoomvideo/lib/VideoApiAdapter.test.ts](packages/app-store/zoomvideo/lib/VideoApiAdapter.test.ts)
- [packages/app-store/zoomvideo/lib/VideoApiAdapter.ts](packages/app-store/zoomvideo/lib/VideoApiAdapter.ts)
- [packages/features/get-cal-video-reference.test.ts](packages/features/get-cal-video-reference.test.ts)
- [packages/features/get-cal-video-reference.ts](packages/features/get-cal-video-reference.ts)
- [packages/trpc/server/routers/viewer/apps/_router.tsx](packages/trpc/server/routers/viewer/apps/_router.tsx)
- [packages/trpc/server/routers/viewer/apps/setDefaultConferencingApp.handler.ts](packages/trpc/server/routers/viewer/apps/setDefaultConferencingApp.handler.ts)
- [packages/trpc/server/routers/viewer/apps/setDefaultConferencingApp.schema.ts](packages/trpc/server/routers/viewer/apps/setDefaultConferencingApp.schema.ts)
- [packages/trpc/server/routers/viewer/calVideo/_router.tsx](packages/trpc/server/routers/viewer/calVideo/_router.tsx)
- [packages/trpc/server/routers/viewer/calVideo/getMeetingInformation.schema.ts](packages/trpc/server/routers/viewer/calVideo/getMeetingInformation.schema.ts)
- [packages/types/VideoApiAdapter.d.ts](packages/types/VideoApiAdapter.d.ts)
- [packages/ui/components/table/TableActions.tsx](packages/ui/components/table/TableActions.tsx)

</details>



This page provides a detailed overview of video conferencing integrations within the Cal.diy platform. It covers the core `VideoApiAdapter` interface, the native Cal Video (Daily.co) integration, and third-party integrations like Zoom, Office 365 Video, and Webex.

## VideoApiAdapter Interface

The `VideoApiAdapter` is a standard interface that abstracts different video conferencing providers. It defines a contract for creating, updating, and deleting meetings, as well as retrieving recordings and transcripts.

```typescript
export interface VideoCallData {
  type: string;
  id: string;
  password: string;
  url: string;
}

export type VideoApiAdapter =
  | {
      createMeeting(event: CalendarEvent): Promise<VideoCallData>;
      updateMeeting(bookingRef: PartialReference, event: CalendarEvent): Promise<VideoCallData>;
      deleteMeeting(uid: string): Promise<unknown>;
      getAvailability(dateFrom?: string, dateTo?: string): Promise<EventBusyDate[]>;
      getRecordings?(roomName: string): Promise<GetRecordingsResponseSchema>;
      // ... (additional optional methods for transcripts and batch processing)
    }
  | undefined;
```
[packages/types/VideoApiAdapter.d.ts:12-53]()

The interface specifies core methods like `createMeeting` and `updateMeeting` which return a `VideoCallData` object containing the meeting URL and credentials.

Sources:
- [packages/types/VideoApiAdapter.d.ts:12-53]()

## Daily.co (Native Cal Video) Integration

Daily.co serves as the native video conferencing solution for Cal.com. The implementation resides in the `dailyvideo` app-store package.

### Core Adapter Logic

The `DailyVideoApiAdapter` [packages/app-store/dailyvideo/lib/VideoApiAdapter.ts:239]() manages the lifecycle of Daily.co rooms. It uses a custom `fetcher` [packages/app-store/dailyvideo/lib/VideoApiAdapter.ts:23]() to communicate with the Daily API.

Key functions:
*   `createOrUpdateMeeting`: Constructs the room configuration, including privacy settings and AI features like transcription storage. [packages/app-store/dailyvideo/lib/VideoApiAdapter.ts:240-244]()
*   `updateMeetingTokenIfExpired`: Ensures the organizer's token is valid for the duration of the meeting (plus a 14-day buffer). [packages/app-store/dailyvideo/lib/VideoApiAdapter.ts:144-182]()
*   `generateGuestMeetingTokenFromOwnerMeetingToken`: Creates restricted tokens for attendees based on the owner's credentials. [packages/app-store/dailyvideo/lib/VideoApiAdapter.ts:184-203]()

### Native Video Flow

The following diagram bridges the Natural Language concepts to the Code Entities used in the Daily.co integration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Create Meeting Request"]
        B["Meeting Token Management"]
        C["Room Configuration"]
    end

    subgraph "Code Entity Space"
        A --> D["DailyVideoApiAdapter.createMeeting"]
        B --> E["updateMeetingTokenIfExpired"]
        B --> F["generateGuestMeetingTokenFromOwnerMeetingToken"]
        C --> G["dailyReturnTypeSchema"]
        D --> H["postToDailyAPI"]
    end

    H --> I[("Daily.co REST API")]
```
Title: Daily.co Integration: Concept to Code Mapping
Sources:
- [packages/app-store/dailyvideo/lib/VideoApiAdapter.ts:144-244]()
- [packages/app-store/dailyvideo/lib/types.ts:4-25]()

## Third-Party Adapters (Zoom, Teams, Webex)

Other video providers follow the same interface but typically require OAuth2.0 flows managed by the `OAuthManager`.

### Zoom Integration
The `ZoomVideoApiAdapter` [packages/app-store/zoomvideo/lib/VideoApiAdapter.ts:240]() includes complex logic for password compliance. Zoom requires specific complexity for meeting passwords, handled by `validatePasswordAgainstRequirements` [packages/app-store/zoomvideo/lib/VideoApiAdapter.ts:146-184]().

### Office 365 (Teams) Video
The `TeamsVideoApiAdapter` [packages/app-store/office365video/lib/VideoApiAdapter.ts:40]() supports both standard user OAuth and **Delegated Credentials** for enterprise environments. It uses `triggerDelegationCredentialError` [packages/app-store/office365video/lib/VideoApiAdapter.ts:45-61]() to notify admins of configuration issues via webhooks.

### Webex Integration
The Webex integration manages credentials by ensuring no duplicate keys exist for a single user during the callback flow. It deletes existing credentials of the same type before creating a new one in `handler` [packages/app-store/webex/api/callback.ts:69-86]().

Sources:
- [packages/app-store/zoomvideo/lib/VideoApiAdapter.ts:146-240]()
- [packages/app-store/office365video/lib/VideoApiAdapter.ts:40-61]()
- [packages/app-store/webex/api/callback.ts:69-86]()

## Video Single-View Page

The single-view page is the interface where users join native Cal Video calls. It is implemented as a Next.js client component.

### Server-Side Preparation
`getServerSideProps` [apps/web/lib/video/[uid]/getServerSideProps.ts:121]() performs the following:
1.  Fetches the booking and its `bookingReferences` via `BookingRepository`. [apps/web/lib/video/[uid]/getServerSideProps.ts:124-127]()
2.  Validates if the meeting is in the past (allowing a 14-day exit buffer). [apps/web/lib/video/[uid]/getServerSideProps.ts:174-190]()
3.  Refreshes the Daily.co token if it has expired. [apps/web/lib/video/[uid]/getServerSideProps.ts:205-210]()
4.  Determines if the user is an organizer or attendee to set appropriate UI permissions (recording/transcription buttons). [apps/web/lib/video/[uid]/getServerSideProps.ts:214-230]()

### Client-Side Rendering
The `JoinCall` component [apps/web/modules/videos/views/videos-single-view.tsx:30]() uses the `@daily-co/daily-react` library. It initializes the call frame via `createCallFrame` [apps/web/modules/videos/views/videos-single-view.tsx:64-129]() with custom branding and tray buttons for premium features like AI transcription.

```mermaid
graph TD
    subgraph "apps/web/lib/video/[uid]/getServerSideProps.ts"
        A["findBookingIncludeCalVideoSettingsAndReferences"]
        B["updateMeetingTokenIfExpired"]
        C["checkIfUserIsHost"]
    end

    subgraph "apps/web/modules/videos/views/videos-single-view.tsx"
        D["JoinCall Component"]
        E["createCallFrame"]
        F["DailyIframe.createFrame"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
```
Title: Video View Data Flow
Sources:
- [apps/web/lib/video/[uid]/getServerSideProps.ts:121-230]()
- [apps/web/modules/videos/views/videos-single-view.tsx:30-129]()

## Conferencing App Management

Users can manage their video integrations through the App Store and settings.

*   **OAuth Callbacks**: Each video app (Zoom, Webex, HubSpot, etc.) implements a `callback.ts` handler that exchanges the authorization `code` for tokens and persists them using `createOAuthAppCredential`. [packages/app-store/hubspot/api/callback.ts:50](), [packages/app-store/salesforce/api/callback.ts:52]().
*   **Default App**: Users can set a default conferencing app via the `setDefaultConferencingApp` tRPC handler.
*   **Token Management**: The `OAuthManager` [packages/app-store/_utils/oauth/OAuthManager.ts:74]() centralizes the logic for checking token expiry and performing refreshes using the `fetchNewTokenObject` callback. [packages/app-store/_utils/oauth/OAuthManager.ts:79]().

Sources:
- [packages/app-store/hubspot/api/callback.ts:18-55]()
- [packages/app-store/salesforce/api/callback.ts:14-61]()
- [packages/app-store/_utils/oauth/OAuthManager.ts:74-142]()

---

# Page: CRM & Payment Integrations

# CRM & Payment Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/pages/api/integrations/alby/webhook.ts](apps/web/pages/api/integrations/alby/webhook.ts)
- [apps/web/pages/api/integrations/paypal/webhook.ts](apps/web/pages/api/integrations/paypal/webhook.ts)
- [packages/app-store/EventTypeAppContext.tsx](packages/app-store/EventTypeAppContext.tsx)
- [packages/app-store/_components/AppCard.tsx](packages/app-store/_components/AppCard.tsx)
- [packages/app-store/_components/EventTypeAppCardInterface.tsx](packages/app-store/_components/EventTypeAppCardInterface.tsx)
- [packages/app-store/_components/OmniInstallAppButton.tsx](packages/app-store/_components/OmniInstallAppButton.tsx)
- [packages/app-store/_components/crm/WriteToObjectSettings.tsx](packages/app-store/_components/crm/WriteToObjectSettings.tsx)
- [packages/app-store/_components/crm/WriteToObjectSettings.types.ts](packages/app-store/_components/crm/WriteToObjectSettings.types.ts)
- [packages/app-store/_components/crm/WriteToObjectSettings.utils.ts](packages/app-store/_components/crm/WriteToObjectSettings.utils.ts)
- [packages/app-store/_components/eventTypeAppCardInterface.test.tsx](packages/app-store/_components/eventTypeAppCardInterface.test.tsx)
- [packages/app-store/_lib/crm-enums.ts](packages/app-store/_lib/crm-enums.ts)
- [packages/app-store/_lib/crm-schemas.ts](packages/app-store/_lib/crm-schemas.ts)
- [packages/app-store/_utils/useIsAppEnabled.ts](packages/app-store/_utils/useIsAppEnabled.ts)
- [packages/app-store/alby/components/EventTypeAppCardInterface.tsx](packages/app-store/alby/components/EventTypeAppCardInterface.tsx)
- [packages/app-store/hubspot/_metadata.ts](packages/app-store/hubspot/_metadata.ts)
- [packages/app-store/hubspot/api/add.ts](packages/app-store/hubspot/api/add.ts)
- [packages/app-store/hubspot/components/EventTypeAppCardInterface.tsx](packages/app-store/hubspot/components/EventTypeAppCardInterface.tsx)
- [packages/app-store/hubspot/index.ts](packages/app-store/hubspot/index.ts)
- [packages/app-store/hubspot/lib/CrmService.test.ts](packages/app-store/hubspot/lib/CrmService.test.ts)
- [packages/app-store/hubspot/lib/CrmService.ts](packages/app-store/hubspot/lib/CrmService.ts)
- [packages/app-store/hubspot/zod.ts](packages/app-store/hubspot/zod.ts)
- [packages/app-store/paypal/api/capture.ts](packages/app-store/paypal/api/capture.ts)
- [packages/app-store/paypal/components/EventTypeAppCardInterface.tsx](packages/app-store/paypal/components/EventTypeAppCardInterface.tsx)
- [packages/app-store/paypal/lib/Paypal.ts](packages/app-store/paypal/lib/Paypal.ts)
- [packages/app-store/paypal/lib/currencyOptions.ts](packages/app-store/paypal/lib/currencyOptions.ts)
- [packages/app-store/paypal/lib/updateAppCredentials.validator.ts](packages/app-store/paypal/lib/updateAppCredentials.validator.ts)
- [packages/app-store/salesforce/api/add.ts](packages/app-store/salesforce/api/add.ts)
- [packages/app-store/salesforce/components/EventTypeAppCardInterface.tsx](packages/app-store/salesforce/components/EventTypeAppCardInterface.tsx)
- [packages/app-store/salesforce/components/components/FieldRulesSettings.tsx](packages/app-store/salesforce/components/components/FieldRulesSettings.tsx)
- [packages/app-store/salesforce/components/components/WriteToObjectSettings.tsx](packages/app-store/salesforce/components/components/WriteToObjectSettings.tsx)
- [packages/app-store/salesforce/lib/CrmService.test.ts](packages/app-store/salesforce/lib/CrmService.test.ts)
- [packages/app-store/salesforce/lib/CrmService.ts](packages/app-store/salesforce/lib/CrmService.ts)
- [packages/app-store/salesforce/lib/__tests__/CrmService.integration.test.ts](packages/app-store/salesforce/lib/__tests__/CrmService.integration.test.ts)
- [packages/app-store/salesforce/lib/__tests__/getSalesforceTokenLifetime.test.ts](packages/app-store/salesforce/lib/__tests__/getSalesforceTokenLifetime.test.ts)
- [packages/app-store/salesforce/lib/__tests__/salesforceMock.ts](packages/app-store/salesforce/lib/__tests__/salesforceMock.ts)
- [packages/app-store/salesforce/lib/enums.ts](packages/app-store/salesforce/lib/enums.ts)
- [packages/app-store/salesforce/lib/getSalesforceAppKeys.ts](packages/app-store/salesforce/lib/getSalesforceAppKeys.ts)
- [packages/app-store/salesforce/lib/getSalesforceTokenLifetime.ts](packages/app-store/salesforce/lib/getSalesforceTokenLifetime.ts)
- [packages/app-store/salesforce/lib/graphql/SalesforceGraphQLClient.ts](packages/app-store/salesforce/lib/graphql/SalesforceGraphQLClient.ts)
- [packages/app-store/salesforce/lib/graphql/__tests__/SalesforceGraphQLClient.test.ts](packages/app-store/salesforce/lib/graphql/__tests__/SalesforceGraphQLClient.test.ts)
- [packages/app-store/salesforce/lib/graphql/__tests__/urqlMock.ts](packages/app-store/salesforce/lib/graphql/__tests__/urqlMock.ts)
- [packages/app-store/salesforce/zod.ts](packages/app-store/salesforce/zod.ts)
- [packages/app-store/stripepayment/components/EventTypeAppCardInterface.tsx](packages/app-store/stripepayment/components/EventTypeAppCardInterface.tsx)
- [packages/app-store/stripepayment/lib/PaymentService.ts](packages/app-store/stripepayment/lib/PaymentService.ts)
- [packages/app-store/test-setup.ts](packages/app-store/test-setup.ts)
- [packages/app-store/vital/api/webhook.ts](packages/app-store/vital/api/webhook.ts)
- [packages/app-store/zoho-bigin/api/add.ts](packages/app-store/zoho-bigin/api/add.ts)
- [packages/app-store/zohocrm/api/_getAdd.ts](packages/app-store/zohocrm/api/_getAdd.ts)
- [packages/features/credentials/handleDeleteCredential.integration-test.ts](packages/features/credentials/handleDeleteCredential.integration-test.ts)
- [packages/features/credentials/handleDeleteCredential.ts](packages/features/credentials/handleDeleteCredential.ts)
- [packages/features/crmManager/crmManager.ts](packages/features/crmManager/crmManager.ts)
- [packages/features/tasker/tasks/crm/__tests__/createCRMEvent.test.ts](packages/features/tasker/tasks/crm/__tests__/createCRMEvent.test.ts)
- [packages/features/tasker/tasks/crm/createCRMEvent.ts](packages/features/tasker/tasks/crm/createCRMEvent.ts)
- [packages/features/webhooks/lib/WebhookService.test.ts](packages/features/webhooks/lib/WebhookService.test.ts)
- [packages/features/webhooks/lib/WebhookService.ts](packages/features/webhooks/lib/WebhookService.ts)
- [packages/lib/errorCodes.ts](packages/lib/errorCodes.ts)
- [packages/lib/errors.ts](packages/lib/errors.ts)
- [packages/lib/perf.ts](packages/lib/perf.ts)
- [packages/lib/server/getServerErrorFromUnknown.test.ts](packages/lib/server/getServerErrorFromUnknown.test.ts)
- [packages/lib/server/getServerErrorFromUnknown.ts](packages/lib/server/getServerErrorFromUnknown.ts)
- [packages/prisma/migrations/20250226133600_add_last_failed_attempt_to_task/migration.sql](packages/prisma/migrations/20250226133600_add_last_failed_attempt_to_task/migration.sql)
- [packages/trpc/server/routers/viewer/apps/updateAppCredentials.handler.ts](packages/trpc/server/routers/viewer/apps/updateAppCredentials.handler.ts)
- [packages/trpc/server/routers/viewer/availability/team/listTeamAvailability.handler.ts](packages/trpc/server/routers/viewer/availability/team/listTeamAvailability.handler.ts)
- [packages/trpc/server/routers/viewer/availability/team/listTeamAvailability.schema.ts](packages/trpc/server/routers/viewer/availability/team/listTeamAvailability.schema.ts)
- [packages/types/CrmService.d.ts](packages/types/CrmService.d.ts)
- [packages/types/PaymentService.d.ts](packages/types/PaymentService.d.ts)

</details>



This page details the implementation of CRM and Payment integrations within the Cal.diy platform. It covers the core interfaces (`CRM` and `IAbstractPaymentService`), their concrete implementations (Salesforce, HubSpot, Stripe, PayPal), the payment flow mechanisms (`ON_BOOKING` vs. `HOLD`), and the background tasker responsible for CRM event creation.

## CRM Integrations

The platform integrates with various CRM systems to manage contacts and events. This is achieved through the `CRM` interface, which defines the contract for CRM services.

### `CRM` Interface

The `CRM` interface [packages/types/CrmService.d.ts:1-20]() defines the essential operations for any CRM integration. Key methods include:

- `getContacts(opts: { emails: string | string[]; includeOwner?: boolean }): Promise<Contact[]>`: Retrieves contact information from the CRM based on email addresses.
- `createContact(contact: ContactCreateInput): Promise<Contact>`: Creates a new contact in the CRM.
- `createEvent(event: CrmEvent): Promise<void>`: Creates an event in the CRM.
- `updateEvent(event: CrmEvent): Promise<void>`: Updates an existing event in the CRM.
- `deleteEvent(event: CrmEvent): Promise<void>`: Deletes an event from the CRM.
- `getOwner(ownerId: string): Promise<Contact | undefined>`: Retrieves owner information.
- `getOwners(ownerIds: string[]): Promise<Contact[]>`: Retrieves multiple owners.
- `getOwnerByEmail(email: string): Promise<Contact | undefined>`: Retrieves an owner by email.
- `getOwnersByEmail(emails: string[]): Promise<Contact[]>`: Retrieves multiple owners by email.

Sources:
- [packages/types/CrmService.d.ts:1-20]()

### Salesforce CRM Integration

The Salesforce integration is implemented by `SalesforceCRMService` [packages/app-store/salesforce/lib/CrmService.ts:114-115](), which extends the base `CRM` interface with Salesforce-specific functionalities defined in `SalesforceCRM` [packages/app-store/salesforce/lib/CrmService.ts:34-47]().

#### Key Features

- **Contact Lookup**: The `getContacts` method [packages/app-store/salesforce/lib/CrmService.test.ts:137-224]() queries Salesforce for contacts based on email addresses. It constructs SOQL queries to retrieve `Id`, `Email`, `OwnerId`, and `Owner.Email` from the `Contact` object.
- **Write-to-Object**: The integration supports writing booking data to Salesforce objects. This is configured via `appDataSchema` [packages/app-store/salesforce/zod.ts:38-63](), which includes options like `onBookingWriteToEventObject` and `onBookingWriteToRecord`.
- **Token Refresh**: Salesforce access tokens are refreshed using the `refreshAccessToken` method [packages/app-store/salesforce/lib/CrmService.ts:158-200](), which makes a POST request to Salesforce's OAuth2 token endpoint and optionally performs token introspection via `getSalesforceTokenLifetime` [packages/app-store/salesforce/lib/CrmService.ts:193-197]().
- **Round Robin Lead Skip**: The `roundRobinLeadSkip` feature [packages/app-store/salesforce/zod.ts:39]() allows skipping lead assignment based on rules defined in `rrSkipFieldRules` [packages/app-store/salesforce/zod.ts:44]().
- **Event Creation**: Events can be created on `Contact`, `Lead`, or `Account` objects, configurable via `createEventOn` [packages/app-store/salesforce/zod.ts:48]().

#### Data Flow for Contact Lookup

When `getContacts` is called, it constructs a SOQL query to fetch contacts.

```mermaid
sequenceDiagram
    participant A as "Caller (e.g., Booking Flow)"
    participant S as "SalesforceCRMService"
    participant C as "Salesforce Connection (jsforce)"
    participant SF as "Salesforce API"

    A->>S: getContacts({ emails: ["test@example.com"] })
    S->>S: Ensure Salesforce Connection is established
    S->>C: query("SELECT Id, Email, OwnerId, Owner.Email FROM Contact WHERE Email IN ('test@example.com')")
    C->>SF: SOQL Query
    SF-->>C: Query Result (e.g., { records: [{ Id: "001", Email: "test@example.com", OwnerId: "owner001" }] })
    C-->>S: Query Result
    S->>S: Map Salesforce records to Contact[]
    S-->>A: [{ id: "001", email: "test@example.com", recordType: "Contact" }]
```

Title: Salesforce Contact Lookup Flow
Sources:
- [packages/app-store/salesforce/lib/CrmService.ts:114-147]()
- [packages/app-store/salesforce/lib/CrmService.test.ts:137-224]()

#### Configuration

Salesforce integration settings are managed through the `EventTypeAppCard` component [packages/app-store/salesforce/components/EventTypeAppCardInterface.tsx:24-108](), which uses `appDataSchema` [packages/app-store/salesforce/zod.ts:38-63]() for validation.

```mermaid
graph TD
    subgraph "Salesforce App Configuration"
        A["EventTypeAppCard"] --> B["useAppContextWithSchema"]
        B --> C["roundRobinLeadSkip"]
        B --> D["roundRobinSkipCheckRecordOn"]
        B --> E["rrSkipFieldRules"]
        B --> F["createEventOn"]
        B --> G["onBookingWriteToEventObject"]
        B --> H["onBookingWriteToRecord"]
    end
    subgraph "Salesforce Zod Schemas"
        C -- "uses" --> Z1["appDataSchema.roundRobinLeadSkip"]
        D -- "uses" --> Z2["appDataSchema.roundRobinSkipCheckRecordOn"]
        E -- "uses" --> Z3["appDataSchema.rrSkipFieldRules"]
        F -- "uses" --> Z4["appDataSchema.createEventOn"]
        G -- "uses" --> Z5["appDataSchema.onBookingWriteToEventObject"]
        H -- "uses" --> Z6["appDataSchema.onBookingWriteToRecordFields"]
        Z3 -- "defines type" --> Z7["rrSkipFieldRuleSchema"]
        Z6 -- "defines type" --> Z8["writeToBookingEntry"]
    end
```

Title: Salesforce App Configuration Flow
Sources:
- [packages/app-store/salesforce/components/EventTypeAppCardInterface.tsx:24-63]()
- [packages/app-store/salesforce/zod.ts:38-63]()

Sources:
- [packages/app-store/salesforce/lib/CrmService.ts:34-47]()
- [packages/app-store/salesforce/lib/CrmService.ts:114-115]()
- [packages/app-store/salesforce/lib/CrmService.ts:158-200]()
- [packages/app-store/salesforce/lib/CrmService.test.ts:137-224]()
- [packages/app-store/salesforce/zod.ts:38-63]()
- [packages/app-store/salesforce/components/EventTypeAppCardInterface.tsx:24-108]()

### HubSpot CRM Integration

The HubSpot integration is handled by `HubspotCalendarService` [packages/app-store/hubspot/lib/CrmService.ts:29-30](), which also implements the `CRM` interface.

#### Key Features

- **Contact Management**: `createContact` [packages/app-store/hubspot/lib/CrmService.ts:300-319]() and `getContacts` [packages/app-store/hubspot/lib/CrmService.ts:240-298]() methods interact with the HubSpot CRM API to create and retrieve contacts.
- **Meeting Creation**: The `createEvent` method [packages/app-store/hubspot/lib/CrmService.ts:321-429]() creates "meetings" in HubSpot, associating them with contacts. It constructs the meeting body using `getHubspotMeetingBody` [packages/app-store/hubspot/lib/CrmService.ts:55-87]() and ensures custom fields exist via `ensureFieldsExistOnMeeting` [packages/app-store/hubspot/lib/CrmService.ts:89-120]().
- **OAuth Authentication**: HubSpot uses OAuth for authentication, managed by `hubspotAuth` [packages/app-store/hubspot/lib/CrmService.ts:46](). Tokens are refreshed using `refreshOAuthTokens` [packages/app-store/hubspot/lib/CrmService.ts:25]().
- **Booking Tracking Data**: The integration can pull data from booking tracking records (`PrismaTrackingRepository`) using `getTextValueFromBookingTracking` [packages/app-store/hubspot/lib/CrmService.ts:122-136]() to populate CRM fields.

#### Data Flow for Meeting Creation

```mermaid
sequenceDiagram
    participant B as "Booking Creation Flow"
    participant H as "HubspotCalendarService"
    participant HC as "HubSpot API Client"
    participant HS as "HubSpot CRM"

    B->>H: createEvent(crmEvent)
    H->>H: Authenticate with HubSpot (refresh token if needed)
    H->>H: getHubspotMeetingBody(event)
    H->>H: ensureFieldsExistOnMeeting(fieldsToTest)
    H->>HC: crm.objects.meetings.basicApi.create(meetingProperties)
    HC->>HS: Create Meeting Object
    HS-->>HC: Meeting Object Created
    H->>HC: crm.associations.batchApi.create(associations)
    HC->>HS: Associate Meeting with Contact
    HS-->>HC: Association Created
    HC-->>H: Success
    H-->>B: Event Created in HubSpot
```

Title: HubSpot Meeting Creation Flow
Sources:
- [packages/app-store/hubspot/lib/CrmService.ts:29-30]()
- [packages/app-store/hubspot/lib/CrmService.ts:321-429]()
- [packages/app-store/hubspot/lib/CrmService.ts:55-87]()

Sources:
- [packages/app-store/hubspot/lib/CrmService.ts:25]()
- [packages/app-store/hubspot/lib/CrmService.ts:29-30]()
- [packages/app-store/hubspot/lib/CrmService.ts:55-87]()
- [packages/app-store/hubspot/lib/CrmService.ts:89-120]()
- [packages/app-store/hubspot/lib/CrmService.ts:122-136]()
- [packages/app-store/hubspot/lib/CrmService.ts:240-298]()
- [packages/app-store/hubspot/lib/CrmService.ts:300-319]()
- [packages/app-store/hubspot/lib/CrmService.ts:321-429]()

## Payment Integrations

The platform supports various payment gateways through the `IAbstractPaymentService` interface [packages/types/PaymentService.d.ts:1-20]().

### `IAbstractPaymentService` Interface

This interface defines the contract for payment services. Key methods include:

- `create(...)`: Initiates a payment for a booking [packages/app-store/stripepayment/lib/PaymentService.ts:61-72]().
- `collectCard(...)`: Collects card details for later payment (e.g., for `HOLD` payments) [packages/app-store/stripepayment/lib/PaymentService.ts:148-154]().
- `charge(paymentId: number)`: Charges a previously collected card [packages/app-store/stripepayment/lib/PaymentService.ts:214]().
- `refund(paymentId: number)`: Refunds a payment [packages/app-store/stripepayment/lib/PaymentService.ts:262]().
- `cancel(paymentId: number)`: Cancels a payment intent [packages/app-store/stripepayment/lib/PaymentService.ts:308]().

Sources:
- [packages/types/PaymentService.d.ts:1-20]()
- [packages/app-store/stripepayment/lib/PaymentService.ts:31-310]()

### Stripe Payment Integration

The Stripe integration is implemented by `StripePaymentService` [packages/app-store/stripepayment/lib/PaymentService.ts:31-32]().

#### Key Features

- **Payment Intent Creation**: The `create` method [packages/app-store/stripepayment/lib/PaymentService.ts:71-146]() creates a Stripe `PaymentIntent` for `ON_BOOKING` payments.
- **Setup Intent for Card Collection**: The `collectCard` method [packages/app-store/stripepayment/lib/PaymentService.ts:148-212]() creates a Stripe `SetupIntent` for `HOLD` payments, allowing card details to be collected without immediate charge.
- **Customer Management**: It uses `retrieveOrCreateStripeCustomerByEmail` [packages/app-store/stripepayment/lib/customer.ts:20-20]() to manage Stripe customers, associating them with booker emails.
- **Error Handling**: Stripe-specific errors are caught and logged, and `ErrorWithCode` [packages/lib/errors.ts:1-10]() is used for standardized error reporting. `getServerErrorFromUnknown` [packages/lib/server/getServerErrorFromUnknown.ts:82-87]() specifically handles Stripe invalid request errors.

#### Payment Flow: `ON_BOOKING` vs. `HOLD`

The platform supports two main payment options:

- **`ON_BOOKING`**: Payment is processed immediately when the booking is made.
    - The `create` method [packages/app-store/stripepayment/lib/PaymentService.ts:71-146]() is used, which creates a `PaymentIntent`.
    - If successful, the `Payment` record in the database is marked `success: false` initially until the webhook confirms success.
- **`HOLD`**: Card details are collected and authorized, but the actual charge is deferred.
    - The `collectCard` method [packages/app-store/stripepayment/lib/PaymentService.ts:148-212]() is used, which creates a `SetupIntent`.
    - The `charge` method [packages/app-store/stripepayment/lib/PaymentService.ts:214-260]() is called later to capture the payment.

```mermaid
graph TD
    subgraph "Booking Flow"
        A["User books event"] --> B{"Payment Required?"}
        B -- "Yes" --> C{"Payment Option?"}
        C -- "ON_BOOKING" --> D["StripePaymentService.create()"]
        C -- "HOLD" --> E["StripePaymentService.collectCard()"]
    end

    subgraph "Stripe Integration"
        D --> D1["Create Stripe PaymentIntent"]
        D1 --> D2["Save Payment Record (Prisma)"]
        D2 --> D3["Return Client Secret"]

        E --> E1["Create Stripe SetupIntent"]
        E1 --> E2["Save Payment Record (Prisma)"]
        E2 --> E3["Return Setup Client Secret"]

        F["Later Charge"] --> G["StripePaymentService.charge(paymentId)"]
        G --> G1["Confirm PaymentIntent"]
    end
```

Title: Stripe Payment Flow
Sources:
- [packages/app-store/stripepayment/lib/PaymentService.ts:71-146]()
- [packages/app-store/stripepayment/lib/PaymentService.ts:148-212]()
- [packages/app-store/stripepayment/lib/PaymentService.ts:214-260]()

Sources:
- [packages/app-store/stripepayment/lib/PaymentService.ts:31-32]()
- [packages/app-store/stripepayment/lib/PaymentService.ts:71-146]()
- [packages/app-store/stripepayment/lib/PaymentService.ts:148-212]()
- [packages/app-store/stripepayment/lib/PaymentService.ts:214-260]()
- [packages/app-store/stripepayment/lib/customer.ts:20-20]()
- [packages/lib/errorCodes.ts:1-44]()
- [packages/lib/server/getServerErrorFromUnknown.ts:82-87]()

### PayPal Payment Integration

The PayPal integration is handled by `PaypalPaymentService` [packages/app-store/paypal/lib/Paypal.ts:30-31]().

#### Key Features

- **Order Creation**: The `create` method [packages/app-store/paypal/lib/Paypal.ts:60-100]() creates a PayPal order.
- **Order Capture**: The `charge` method [packages/app-store/paypal/lib/Paypal.ts:102-130]() captures a previously created PayPal order.
- **Refunds**: The `refund` method [packages/app-store/paypal/lib/Paypal.ts:132-159]() processes refunds for captured payments.

Sources:
- [packages/app-store/paypal/lib/Paypal.ts:30-31]()
- [packages/app-store/paypal/lib/Paypal.ts:60-100]()
- [packages/app-store/paypal/lib/Paypal.ts:102-130]()
- [packages/app-store/paypal/lib/Paypal.ts:132-159]()

## CRM Tasker

The CRM tasker is a background job system that handles the creation of CRM events. It uses the `tasker` module [packages/features/tasker/tasks/crm/createCRMEvent.ts:10-10]() to schedule and execute tasks.

### `createCRMEvent` Task

The `createCRMEvent` task [packages/features/tasker/tasks/crm/createCRMEvent.ts:10-11]() is responsible for creating events in CRM systems after a booking is made.

#### Data Flow

1. **Booking Creation**: When a booking is successfully created, a task is enqueued.
2. **Task Execution**: The `createCRMEvent` task is picked up by the tasker.
3. **CRM Service Invocation**: The task retrieves the appropriate `CrmService` implementation (e.g., Salesforce, HubSpot) based on the event type's configuration.
4. **Event Creation**: The `createEvent` method of the `CrmService` is called to create the event in the CRM.

```mermaid
sequenceDiagram
    participant B as "Booking Creation"
    participant T as "Tasker (Background Jobs)"
    participant C as "createCRMEvent Task"
    participant CS as "CRM Service Implementation"
    participant CRM as "CRM System (API)"

    B->>T: Enqueue "createCRMEvent" task
    T->>C: Execute createCRMEvent task
    C->>CS: createEvent(crmEventData)
    CS->>CRM: API Call to create event
    CRM-->>CS: Success
    CS-->>C: Complete
```

Title: CRM Event Creation Task Flow
Sources:
- [packages/features/tasker/tasks/crm/createCRMEvent.ts:10-11]()

Sources:
- [packages/features/tasker/tasks/crm/createCRMEvent.ts:10-11]()

---

# Page: Platform API (v2)

# Platform API (v2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/v2/.env.example](apps/api/v2/.env.example)
- [apps/api/v2/src/app.controller.ts](apps/api/v2/src/app.controller.ts)
- [apps/api/v2/src/app.module.ts](apps/api/v2/src/app.module.ts)
- [apps/api/v2/src/bootstrap.ts](apps/api/v2/src/bootstrap.ts)
- [apps/api/v2/src/config/app.ts](apps/api/v2/src/config/app.ts)
- [apps/api/v2/src/config/type.ts](apps/api/v2/src/config/type.ts)
- [apps/api/v2/src/env.ts](apps/api/v2/src/env.ts)
- [apps/api/v2/src/lib/logger.ts](apps/api/v2/src/lib/logger.ts)
- [apps/api/v2/src/lib/throttler-guard.ts](apps/api/v2/src/lib/throttler-guard.ts)
- [apps/api/v2/src/main.ts](apps/api/v2/src/main.ts)
- [apps/api/v2/src/middleware/app.logger.middleware.ts](apps/api/v2/src/middleware/app.logger.middleware.ts)
- [apps/api/v2/src/middleware/app.rewrites.middleware.ts](apps/api/v2/src/middleware/app.rewrites.middleware.ts)
- [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.spec.ts](apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.spec.ts)
- [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts](apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts)
- [apps/api/v2/src/modules/prisma/prisma-read.service.ts](apps/api/v2/src/modules/prisma/prisma-read.service.ts)
- [apps/api/v2/src/modules/prisma/prisma-worker.module.ts](apps/api/v2/src/modules/prisma/prisma-worker.module.ts)
- [apps/api/v2/src/modules/prisma/prisma-write.service.ts](apps/api/v2/src/modules/prisma/prisma-write.service.ts)
- [apps/api/v2/src/modules/prisma/prisma.module.ts](apps/api/v2/src/modules/prisma/prisma.module.ts)
- [apps/api/v2/src/swagger/generate-swagger-script.ts](apps/api/v2/src/swagger/generate-swagger-script.ts)
- [apps/api/v2/src/vercel-webhook.controller.e2e-spec.ts](apps/api/v2/src/vercel-webhook.controller.e2e-spec.ts)
- [apps/api/v2/src/vercel-webhook.controller.ts](apps/api/v2/src/vercel-webhook.controller.ts)
- [apps/api/v2/src/vercel-webhook.guard.ts](apps/api/v2/src/vercel-webhook.guard.ts)
- [apps/api/v2/test/setEnvVars.ts](apps/api/v2/test/setEnvVars.ts)
- [biome.json](biome.json)

</details>



The Platform API (v2) serves as a headless scheduling interface for Cal.diy, built on NestJS. It provides a robust and versioned set of REST endpoints, allowing developers to integrate scheduling capabilities into their own applications. This API is the primary programmatic interface for interacting with core features such as managing bookings, event types, and user availability.

This page provides a high-level overview of the API's architecture, versioning strategy, and module structure. Detailed information about specific API domains, including application bootstrap, endpoint specifics, and OAuth client management, can be found in the linked child pages.

## Architecture Overview

The Platform API (v2) is a NestJS application, leveraging its modular structure and dependency injection capabilities. It is designed to be deployed in a serverless environment, with specific adaptations for platforms like Vercel. The API handles various concerns including authentication, authorization, request validation, rate limiting, and logging.

### High-Level API v2 Architecture

```mermaid
graph TD
    A["Client Application"] -->|HTTP/HTTPS| B["NestExpressApplication"]
    B --> C{"CustomThrottlerGuard"}
    C --> D["AuthModule / PermissionsGuard"]
    D --> E["EndpointsModule"]
    E --> F["PrismaReadService / PrismaWriteService"]
    F --> G[("PostgreSQL")]
    E --> H["RedisService"]
    H --> I[("Redis")]

    subgraph "apps/api/v2/src"
        B
        C
        D
        E
        F
        H
    end

    subgraph "Data Layer"
        G
        I
    end
```
Sources: [apps/api/v2/src/app.module.ts:27-85](), [apps/api/v2/src/main.ts:109-122](), [apps/api/v2/src/lib/throttler-guard.ts:31-52]()

## Versioning Strategy

The API employs a strict versioning strategy to ensure backward compatibility. Versioning is primarily managed through URL prefixes (e.g., `/v2/`) and the `API_VERSIONS_VALUES` constant used in controllers [apps/api/v2/src/vercel-webhook.controller.ts:19-22](). This allows for independent evolution of different API resources.

## Application Bootstrap & Configuration

The NestJS application for API v2 is bootstrapped in `apps/api/v2/src/main.ts` and `apps/api/v2/src/bootstrap.ts`. This process involves setting up the `NestExpressApplication` instance, configuring global pipes, interceptors, and CORS. Environment variables are managed through `apps/api/v2/src/env.ts` and `apps/api/v2/src/config/app.ts`, providing a structured `AppConfig` type for application settings [apps/api/v2/src/config/type.ts:1-40]().

Swagger documentation is generated during development to provide an interactive API reference [apps/api/v2/src/main.ts:69-72](). The application includes a `CustomThrottlerGuard` that integrates with Redis via `ThrottlerStorageRedisService` to enforce rate limits based on API keys, OAuth clients, or IP addresses [apps/api/v2/src/lib/throttler-guard.ts:31-69](). For Vercel deployments, a specific serverless handler is exported to manage the Express instance within a serverless lifecycle [apps/api/v2/src/main.ts:84-104]().

For a detailed breakdown of the application bootstrap, configuration, and global handlers, see [API v2 Application Bootstrap & Configuration](#6.1).

Sources:
- [apps/api/v2/src/main.ts:26-50]()
- [apps/api/v2/src/bootstrap.ts]()
- [apps/api/v2/src/env.ts:1-46]()
- [apps/api/v2/src/config/app.ts:4-53]()
- [apps/api/v2/src/lib/throttler-guard.ts:31-139]()

## Module Structure

The API v2 is organized into various NestJS modules, each responsible for a specific domain. The `AppModule` [apps/api/v2/src/app.module.ts:27-62]() acts as the root module, importing and orchestrating feature modules:

- **AuthModule**: Handles authentication and authorization concerns.
- **EndpointsModule**: Contains the core API endpoints for various resources.
- **PrismaModule**: Integrates Prisma ORM, utilizing `PrismaReadService` and `PrismaWriteService` for database interactions with configurable connection pooling [apps/api/v2/src/modules/prisma/prisma-read.service.ts:10-15](), [apps/api/v2/src/modules/prisma/prisma-write.service.ts:18-21]().
- **RedisModule**: Provides Redis client services via `RedisService` for caching and rate limiting storage [apps/api/v2/src/app.module.ts:36-57]().

### Core API v2 Modules and Data Services

```mermaid
graph TD
    A["AppModule"] --> B["AuthModule"]
    A --> C["EndpointsModule"]
    A --> D["PrismaModule"]
    A --> E["RedisModule"]
    
    D --> F["PrismaReadService"]
    D --> G["PrismaWriteService"]
    
    F --> H["PrismaClient (Read)"]
    G --> I["PrismaClient (Write)"]
    
    E --> J["RedisService"]
    J --> K["ThrottlerStorageRedisService"]
```
Sources: [apps/api/v2/src/app.module.ts:27-62](), [apps/api/v2/src/modules/prisma/prisma-read.service.ts:10-15](), [apps/api/v2/src/modules/prisma/prisma-write.service.ts:18-21]()

## API Endpoints: Bookings, Event Types & Slots

The Platform API (v2) exposes a comprehensive set of REST endpoints for managing scheduling-related entities. These include operations for:

- **Bookings**: Creating, retrieving, rescheduling, and canceling bookings.
- **Event Types**: CRUD operations for event types, including support for team event types and customizable booking fields.
- **Slots**: Retrieving available time slots and reserving them.

The API uses `PrismaReadService` for fetching availability and `PrismaWriteService` for persisting new bookings and event type changes.

For detailed information on these endpoints, their request/response DTOs, and usage examples, refer to [API v2 Endpoints: Bookings, Event Types & Slots](#6.2).

Sources:
- [apps/api/v2/src/modules/prisma/prisma-read.service.ts:10-15]()
- [apps/api/v2/src/modules/prisma/prisma-write.service.ts:18-21]()

## Organizations & OAuth Client Management

The API v2 includes modules for managing organizations and OAuth clients, which are crucial for platform integrations:

- **OAuth Client CRUD**: Endpoints for managing OAuth clients.
- **Managed User Management**: Programmatic user creation and management.
- **OAuth Flow**: Support for the standard OAuth authorization code flow, managed by `AuthModule`.
- **Webhook Management**: Configuration of webhooks for real-time event notifications.

The `PermissionsGuard` ensures that requests are authorized based on the scope of the API key or OAuth token provided [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts]().

For an in-depth look at organization and OAuth client management, see [API v2 Organizations & OAuth Client Management](#6.3).

Sources:
- [apps/api/v2/src/app.module.ts:60]()
- [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts]()

---

# Page: API v2 Application Bootstrap & Configuration

# API v2 Application Bootstrap & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/v2/.env.example](apps/api/v2/.env.example)
- [apps/api/v2/src/app.controller.ts](apps/api/v2/src/app.controller.ts)
- [apps/api/v2/src/app.module.ts](apps/api/v2/src/app.module.ts)
- [apps/api/v2/src/bootstrap.ts](apps/api/v2/src/bootstrap.ts)
- [apps/api/v2/src/config/app.ts](apps/api/v2/src/config/app.ts)
- [apps/api/v2/src/config/type.ts](apps/api/v2/src/config/type.ts)
- [apps/api/v2/src/env.ts](apps/api/v2/src/env.ts)
- [apps/api/v2/src/filters/calendar-service-exception.filter.ts](apps/api/v2/src/filters/calendar-service-exception.filter.ts)
- [apps/api/v2/src/filters/http-exception.filter.ts](apps/api/v2/src/filters/http-exception.filter.ts)
- [apps/api/v2/src/filters/prisma-exception.filter.ts](apps/api/v2/src/filters/prisma-exception.filter.ts)
- [apps/api/v2/src/filters/trpc-exception.filter.ts](apps/api/v2/src/filters/trpc-exception.filter.ts)
- [apps/api/v2/src/filters/zod-exception.filter.ts](apps/api/v2/src/filters/zod-exception.filter.ts)
- [apps/api/v2/src/lib/extract-user-context.ts](apps/api/v2/src/lib/extract-user-context.ts)
- [apps/api/v2/src/lib/filterReqHeaders.ts](apps/api/v2/src/lib/filterReqHeaders.ts)
- [apps/api/v2/src/lib/logger.ts](apps/api/v2/src/lib/logger.ts)
- [apps/api/v2/src/lib/throttler-guard.ts](apps/api/v2/src/lib/throttler-guard.ts)
- [apps/api/v2/src/main.ts](apps/api/v2/src/main.ts)
- [apps/api/v2/src/middleware/app.logger.middleware.ts](apps/api/v2/src/middleware/app.logger.middleware.ts)
- [apps/api/v2/src/middleware/app.rewrites.middleware.ts](apps/api/v2/src/middleware/app.rewrites.middleware.ts)
- [apps/api/v2/src/middleware/request-ids/request-id.interceptor.ts](apps/api/v2/src/middleware/request-ids/request-id.interceptor.ts)
- [apps/api/v2/src/middleware/request-ids/request-id.middleware.ts](apps/api/v2/src/middleware/request-ids/request-id.middleware.ts)
- [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.spec.ts](apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.spec.ts)
- [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts](apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts)
- [apps/api/v2/src/modules/prisma/prisma-read.service.ts](apps/api/v2/src/modules/prisma/prisma-read.service.ts)
- [apps/api/v2/src/modules/prisma/prisma-worker.module.ts](apps/api/v2/src/modules/prisma/prisma-worker.module.ts)
- [apps/api/v2/src/modules/prisma/prisma-write.service.ts](apps/api/v2/src/modules/prisma/prisma-write.service.ts)
- [apps/api/v2/src/modules/prisma/prisma.module.ts](apps/api/v2/src/modules/prisma/prisma.module.ts)
- [apps/api/v2/src/swagger/generate-swagger-script.ts](apps/api/v2/src/swagger/generate-swagger-script.ts)
- [apps/api/v2/src/vercel-webhook.controller.e2e-spec.ts](apps/api/v2/src/vercel-webhook.controller.e2e-spec.ts)
- [apps/api/v2/src/vercel-webhook.controller.ts](apps/api/v2/src/vercel-webhook.controller.ts)
- [apps/api/v2/src/vercel-webhook.guard.ts](apps/api/v2/src/vercel-webhook.guard.ts)
- [apps/api/v2/test/setEnvVars.ts](apps/api/v2/test/setEnvVars.ts)
- [biome.json](biome.json)
- [packages/app-store/stripepayment/lib/team-billing.ts](packages/app-store/stripepayment/lib/team-billing.ts)
- [packages/platform/atoms/event-types/hooks/useAtomUpdateEventType.ts](packages/platform/atoms/event-types/hooks/useAtomUpdateEventType.ts)
- [packages/platform/atoms/lib/http.ts](packages/platform/atoms/lib/http.ts)
- [packages/platform/constants/api.ts](packages/platform/constants/api.ts)
- [packages/platform/types/api.ts](packages/platform/types/api.ts)

</details>



This page details the initialization and configuration of the NestJS-based API v2 application. It covers the core bootstrap process, environment variable management, Swagger API documentation generation, global exception handling, request ID tracking, API throttling, and the specific setup for deployment on Vercel.

## Application Bootstrap (`main.ts`, `bootstrap.ts`)

The API v2 application uses NestJS, and its entry point is `apps/api/v2/src/main.ts` [apps/api/v2/src/main.ts:1-123](). This file handles both local development startup and serverless deployment on Vercel.

### Local Development Startup

During local development, the `run()` function is executed [apps/api/v2/src/main.ts:55-79](). It first calls `createNestApp()` to instantiate the NestJS application [apps/api/v2/src/main.ts:63](). Then, `bootstrap()` is called to apply global configurations like pipes, interceptors, and CORS settings [apps/api/v2/src/main.ts:64](). If the environment type is "development", Swagger documentation is generated via `generateSwaggerForApp()` [apps/api/v2/src/main.ts:69-71](). Finally, the application starts listening on the configured port [apps/api/v2/src/main.ts:74]().

### Vercel Serverless Handler

For Vercel deployments, the application is designed as a serverless function. The `default` export in `apps/api/v2/src/main.ts` [apps/api/v2/src/main.ts:84-104]() serves as the entry point for Vercel. It uses a `NestServer` singleton to ensure the NestJS application is initialized only once per container lifecycle [apps/api/v2/src/main.ts:26-49](). The `getInstance()` method of `NestServer` creates and bootstraps the NestJS app if it doesn't already exist, then extracts the underlying Express instance [apps/api/v2/src/main.ts:35-45](). Before delegating the request to the Express instance, it re-parses query strings to handle array formats correctly, which is a common requirement for Vercel/AWS environments [apps/api/v2/src/main.ts:89-94]().

### `createNestApp()` Function

The `createNestApp()` function [apps/api/v2/src/main.ts:109-122]() is responsible for creating the NestJS application instance. It uses `NestFactory.create()` with `AppModule` [apps/api/v2/src/main.ts:112](). Key configurations here include:
*   **Logger**: Uses `WinstonModule.createLogger(loggerConfig())` for logging [apps/api/v2/src/main.ts:113]().
*   **Body Parser**: `bodyParser: false` is set, indicating that custom body parsing middleware will be used [apps/api/v2/src/main.ts:115]().
*   **Query Parser**: A custom query parser is set for the underlying Express app using `qs.parse` to handle array limits [apps/api/v2/src/main.ts:118-119]().

### `bootstrap()` Function

The `bootstrap()` function, defined in `apps/api/v2/src/bootstrap.ts`, applies global configurations to the NestJS application. This includes:
*   **Global Pipes**:
    *   `ValidationPipe`: Configured to transform payloads, strip unknown properties, and disable detailed errors in production [apps/api/v2/src/bootstrap.ts:16-22]().
    *   `ZodValidationPipe`: A custom pipe for Zod schema validation [apps/api/v2/src/bootstrap.ts:23]().
*   **Global Filters**:
    *   `TRPCExceptionFilter`: Handles `TRPCError` exceptions [apps/api/v2/src/bootstrap.ts:25]().
    *   `PrismaExceptionFilter`: Catches and formats `PrismaClientKnownRequestError` exceptions [apps/api/v2/src/bootstrap.ts:26]().
    *   `ZodExceptionFilter`: Catches and formats `ZodError` exceptions [apps/api/v2/src/bootstrap.ts:27]().
    *   `HttpExceptionFilter`: A general filter for `HttpException` [apps/api/v2/src/bootstrap.ts:28]().
    *   `CalendarServiceExceptionFilter`: Handles exceptions from calendar services [apps/api/v2/src/bootstrap.ts:29]().
*   **CORS**: Enables Cross-Origin Resource Sharing with specific origins, methods, and headers [apps/api/v2/src/bootstrap.ts:31-37]().
*   **Versioning**: Configures API versioning using `Header` strategy with `CAL_API_VERSION_HEADER` [apps/api/v2/src/bootstrap.ts:39-42]().
*   **Prefix**: Sets a global API prefix `/v2` [apps/api/v2/src/bootstrap.ts:44]().

Title: API v2 Application Bootstrap Flow
```mermaid
graph TD
    A["Vercel Request"] --> B{"Is NestServer initialized?"};
    B -- "No" --> C["createNestApp()"];
    C --> D["bootstrap(app)"];
    D --> E["app.init()"];
    E --> F["Extract Express instance"];
    F --> G["Cache Express instance"];
    B -- "Yes" --> G;
    G --> H["Re-parse Query String (qs.parse)"];
    H --> I["Delegate to Express instance"];
    I --> J["Response"];

    subgraph LocalDevelopment ["Local Development"]
        K["Node.js Process"] --> L["run()"];
        L --> C;
        D --> M["generateSwaggerForApp() if dev"];
        M --> N["app.listen(port)"];
        N --> J;
    end

    subgraph createNestAppFunc ["createNestApp()"]
        C --> C1["NestFactory.create(AppModule)"];
        C1 --> C2["WinstonModule Logger"];
        C1 --> C3["bodyParser: false"];
        C1 --> C4["Custom query parser (qs.parse)"];
    end

    subgraph bootstrapFunc ["bootstrap()"]
        D --> D1["GlobalPipes: ValidationPipe, ZodValidationPipe"];
        D --> D2["GlobalFilters: TRPC, Prisma, Zod, HTTP, CalendarService"];
        D --> D3["Enable CORS"];
        D --> D4["Enable API Versioning (Header)"];
        D --> D5["Set Global Prefix /v2"];
    end
```
Sources: [apps/api/v2/src/main.ts:1-123](), [apps/api/v2/src/bootstrap.ts:1-45]()

## Environment Configuration (`env.ts`, `app.ts`)

Environment variables are crucial for configuring the API v2 application. They are managed through `apps/api/v2/src/env.ts` and `apps/api/v2/src/config/app.ts`.

### `env.ts`

The `apps/api/v2/src/env.ts` file defines the `Environment` type, which lists all expected environment variables [apps/api/v2/src/env.ts:3-46](). It also provides a `getEnv` helper function [apps/api/v2/src/env.ts:48-63]() to safely retrieve environment variables, throwing an error if a required variable is missing and no fallback is provided. This ensures that the application fails fast if critical configuration is absent.

Example environment variables include:
*   `NODE_ENV`: "development" or "production" [apps/api/v2/src/env.ts:4]()
*   `API_PORT`: Port for the API server [apps/api/v2/src/env.ts:5]()
*   `DATABASE_READ_URL`, `DATABASE_WRITE_URL`: Database connection strings [apps/api/v2/src/env.ts:7-8]()
*   `NEXTAUTH_SECRET`, `JWT_SECRET`: Secrets for authentication [apps/api/v2/src/env.ts:9, 11]()
*   `REDIS_URL`: Redis connection string for caching and throttling [apps/api/v2/src/env.ts:16]()
*   `RATE_LIMIT_DEFAULT_TTL_MS`, `RATE_LIMIT_DEFAULT_LIMIT_API_KEY`, etc.: Parameters for rate limiting [apps/api/v2/src/env.ts:25-30]()

### `app.ts`

The `apps/api/v2/src/config/app.ts` file contains the `loadConfig` function [apps/api/v2/src/config/app.ts:4-52](), which aggregates environment variables into a structured `AppConfig` object (defined in `apps/api/v2/src/config/type.ts`). This function uses `getEnv` to retrieve values and provides default fallbacks where appropriate.

The `AppConfig` object organizes settings into categories like `env`, `api`, `db`, `next`, `stripe`, and `app` [apps/api/v2/src/config/app.ts:14-52](). This structured approach makes configuration management cleaner and more type-safe. For instance, `api.port` is parsed as a number, and `db.usePool` is converted to a boolean.

Title: Environment Variable Mapping to Code Entities
```mermaid
graph TD
    A["process.env (OS Environment)"] --> B["getEnv() helper (env.ts)"];
    B -- "Validation & Type Casting" --> C["loadConfig() (config/app.ts)"];
    C --> D["AppConfig Object"];

    subgraph EnvVars ["Environment Variables"]
        A1["NODE_ENV"]
        A2["API_PORT"]
        A3["DATABASE_URL"]
        A4["REDIS_URL"]
    end

    subgraph ConfigObject ["AppConfig Code Entities"]
        D1["config.env.type"]
        D2["config.api.port"]
        D3["config.db.readUrl"]
        D4["config.db.redisUrl"]
    end

    A1 --> D1
    A2 --> D2
    A3 --> D3
    A4 --> D4
```
Sources: [apps/api/v2/src/env.ts:3-63](), [apps/api/v2/src/config/app.ts:4-52]()

## Swagger Generation

Swagger (OpenAPI) documentation is generated for the API v2 application to provide an interactive API reference. This process is conditionally executed during local development.

The `generateSwaggerForApp()` function is imported and called in `apps/api/v2/src/main.ts` [apps/api/v2/src/main.ts:70-71]() if `NODE_ENV` is "development". The actual generation logic resides in `apps/api/v2/src/swagger/generate-swagger.ts` (referenced in `main.ts` via dynamic import) and is triggered via `generate-swagger-script.ts`. This script uses `@nestjs/swagger` to build the OpenAPI document based on decorators used in controllers and DTOs throughout the application.

This setup ensures that developers have up-to-date API documentation readily available when running the application locally, without impacting production deployments.

Sources: [apps/api/v2/src/main.ts:70-71](), [apps/api/v2/src/swagger/generate-swagger-script.ts:1-10]()

## Global Filters

Global exception filters are registered in `apps/api/v2/src/bootstrap.ts` [apps/api/v2/src/bootstrap.ts:24-29]() to provide consistent error handling across the API. These filters catch specific types of exceptions and transform them into standardized API error responses defined by `ApiErrorResponse` [packages/platform/types/api.ts:19-24]().

### `TRPCExceptionFilter`

The `TRPCExceptionFilter` [apps/api/v2/src/filters/trpc-exception.filter.ts:104-141]() catches `TRPCError` instances. It maps TRPC error codes (e.g., `UNAUTHORIZED`, `NOT_FOUND`, `INTERNAL_SERVER_ERROR`) to appropriate HTTP status codes and messages using `TRPC_ERROR_MAP` [apps/api/v2/src/filters/trpc-exception.filter.ts:37-100](). It also logs the exception details, including the request ID and user context, and sets the `X-Request-Id` header in the response.

### `PrismaExceptionFilter`

The `PrismaExceptionFilter` [apps/api/v2/src/filters/prisma-exception.filter.ts]() handles `PrismaClientKnownRequestError` exceptions. This is crucial for translating database-related errors (e.g., unique constraint violations, record not found) into user-friendly API responses, preventing raw database errors from being exposed.

### `ZodExceptionFilter`

The `ZodExceptionFilter` [apps/api/v2/src/filters/zod-exception.filter.ts]() catches `ZodError` instances, which typically arise from validation failures. It formats these errors into a structured response, often detailing which fields failed validation and why.

### `HttpExceptionFilter`

The `HttpExceptionFilter` [apps/api/v2/src/filters/http-exception.filter.ts]() is a general-purpose filter for `HttpException` and its subclasses (e.g., `BadRequestException`, `NotFoundException`). It ensures that all standard NestJS HTTP exceptions are caught and formatted consistently using `ERROR_STATUS` [packages/platform/constants/api.ts:10]().

### `CalendarServiceExceptionFilter`

The `CalendarServiceExceptionFilter` [apps/api/v2/src/filters/calendar-service-exception.filter.ts]() is designed to catch and handle exceptions specifically originating from calendar integration services, providing tailored error messages for issues related to external calendar providers.

Title: Exception Handling and Filter Mapping
```mermaid
graph TD
    A["Incoming Request"] --> B["NestJS Pipeline"];
    B --> C{"Controller/Service Logic"};
    C -- "Throws TRPCError" --> D["TRPCExceptionFilter"];
    C -- "Throws Prisma Error" --> E["PrismaExceptionFilter"];
    C -- "Throws ZodError" --> F["ZodExceptionFilter"];
    C -- "Throws HttpException" --> G["HttpExceptionFilter"];
    C -- "Throws Calendar Error" --> H["CalendarServiceExceptionFilter"];
    D --> I["Standardized ApiErrorResponse"];
    E --> I;
    F --> I;
    G --> I;
    H --> I;
    I --> J["Client"];
```
Sources: [apps/api/v2/src/bootstrap.ts:24-29](), [apps/api/v2/src/filters/trpc-exception.filter.ts:104-141](), [packages/platform/types/api.ts:19-24](), [packages/platform/constants/api.ts:10]()

## Request ID Middleware

The API v2 implements a request ID tracking mechanism to facilitate logging and debugging.

### `RequestIdMiddleware`

The `RequestIdMiddleware` [apps/api/v2/src/middleware/request-ids/request-id.middleware.ts]() is applied globally to all routes [apps/api/v2/src/app.module.ts:117-118](). It generates a unique `X-Request-Id` for each incoming request if one is not already present. This ID is then attached to the request object, making it available throughout the request lifecycle.

### `ResponseInterceptor`

The `ResponseInterceptor` [apps/api/v2/src/middleware/request-ids/request-id.interceptor.ts:7-49]() is a global interceptor [apps/api/v2/src/app.module.ts:77-80]() that leverages the request ID. It sets the `X-Request-Id` header in the outgoing response [apps/api/v2/src/middleware/request-ids/request-id.interceptor.ts:15-16](). More importantly, it logs details about the outgoing response, including the `requestId`, HTTP method, URL, status code, response time, and a JSON string of the response body [apps/api/v2/src/middleware/request-ids/request-id.interceptor.ts:36-45]().

Sources: [apps/api/v2/src/middleware/request-ids/request-id.middleware.ts](), [apps/api/v2/src/middleware/request-ids/request-id.interceptor.ts:7-49](), [apps/api/v2/src/app.module.ts:77-118]()

## Throttling Guard

API rate limiting is implemented using a custom throttling guard to protect against abuse and ensure fair usage.

### `CustomThrottlerGuard`

The `CustomThrottlerGuard` [apps/api/v2/src/lib/throttler-guard.ts:30-200]() extends NestJS's `ThrottlerGuard` and is registered as a global guard in `AppModule` [apps/api/v2/src/app.module.ts:81-84](). It uses `ThrottlerStorageRedisService` for storing rate limit data in Redis [apps/api/v2/src/lib/throttler-guard.ts:45-47]().

The `handleRequest` method [apps/api/v2/src/lib/throttler-guard.ts:53-69]() is the core logic. It determines the `tracker` key based on the request (e.g., API key, OAuth client, access token, or IP address).
*   **Endpoint-specific throttling**: If a route has a `@Throttle` decorator, `handleApiEndpointThrottle` [apps/api/v2/src/lib/throttler-guard.ts:71-78]() applies specific limits.
*   **API Key throttling**: If the request is authenticated with an API key, `handleApiKeyRequest` [apps/api/v2/src/lib/throttler-guard.ts:80-96]() retrieves custom rate limits associated with that API key from the database via `PrismaReadService` [apps/api/v2/src/lib/throttler-guard.ts:154-166]().
*   **Default throttling**: For other requests, `handleNonApiKeyRequest` [apps/api/v2/src/lib/throttler-guard.ts:98-110]() applies default rate limits configured via environment variables like `RATE_LIMIT_DEFAULT_LIMIT` [apps/api/v2/src/lib/throttler-guard.ts:39]().

Sources: [apps/api/v2/src/lib/throttler-guard.ts:30-200](), [apps/api/v2/src/app.module.ts:81-84]()

## Vercel Deployment Adapter

The API v2 application is designed to be deployed as a serverless function on Vercel. This requires specific adaptations in the main entry point.

As described in the "Application Bootstrap" section, `apps/api/v2/src/main.ts` [apps/api/v2/src/main.ts:84-104]() exports an asynchronous default function that acts as the Vercel serverless handler. This function:
1.  **Singleton Instance**: Uses `NestServer.getInstance()` [apps/api/v2/src/main.ts:86]() to retrieve a cached instance of the NestJS application's underlying Express server.
2.  **Query String Parsing**: Addresses a common Vercel issue by explicitly re-parsing the request's query string using `qs.parse` [apps/api/v2/src/main.ts:89-95](). This ensures that array parameters are correctly interpreted.
3.  **Request Delegation**: Delegates the incoming `req` and `res` objects directly to the Express instance obtained from NestJS [apps/api/v2/src/main.ts:98]().
4.  **Error Handling**: Includes a `try-catch` block to log critical initialization failures and return a generic 500 error response [apps/api/v2/src/main.ts:99-103]().

Sources: [apps/api/v2/src/main.ts:84-104]()

---

# Page: API v2 Endpoints: Bookings, Event Types & Slots

# API v2 Endpoints: Bookings, Event Types & Slots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/oasdiff-err-ignore.txt](.github/oasdiff-err-ignore.txt)
- [.github/workflows/changesets.yml](.github/workflows/changesets.yml)
- [apps/api/v2/src/lib/modules/available-slots.module.ts](apps/api/v2/src/lib/modules/available-slots.module.ts)
- [apps/api/v2/src/lib/repositories/prisma-selected-slot.repository.ts](apps/api/v2/src/lib/repositories/prisma-selected-slot.repository.ts)
- [apps/api/v2/src/lib/services/available-slots.service.ts](apps/api/v2/src/lib/services/available-slots.service.ts)
- [apps/api/v2/src/modules/slots/slots-2024-04-15/controllers/slots.controller.e2e-spec.ts](apps/api/v2/src/modules/slots/slots-2024-04-15/controllers/slots.controller.e2e-spec.ts)
- [apps/api/v2/src/modules/slots/slots-2024-04-15/controllers/slots.controller.ts](apps/api/v2/src/modules/slots/slots-2024-04-15/controllers/slots.controller.ts)
- [apps/api/v2/src/modules/slots/slots-2024-04-15/workers/slots.worker.ts](apps/api/v2/src/modules/slots/slots-2024-04-15/workers/slots.worker.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/e2e/user-event-type-slots.controller.e2e-spec.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/e2e/user-event-type-slots.controller.e2e-spec.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/slots.controller.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/slots.controller.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-input.service.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-input.service.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-output.service.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots-output.service.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts)
- [apps/api/v2/src/modules/slots/slots-2024-09-04/slots.repository.ts](apps/api/v2/src/modules/slots/slots-2024-09-04/slots.repository.ts)
- [apps/api/v2/src/modules/verified-resources/outputs/verified-email.output.ts](apps/api/v2/src/modules/verified-resources/outputs/verified-email.output.ts)
- [apps/api/v2/src/modules/verified-resources/outputs/verified-phone.output.ts](apps/api/v2/src/modules/verified-resources/outputs/verified-phone.output.ts)
- [apps/api/v2/src/modules/webhooks/inputs/webhook.input.ts](apps/api/v2/src/modules/webhooks/inputs/webhook.input.ts)
- [apps/api/v2/src/modules/webhooks/outputs/webhook.output.ts](apps/api/v2/src/modules/webhooks/outputs/webhook.output.ts)
- [apps/api/v2/test/fixtures/repository/bookings.repository.fixture.ts](apps/api/v2/test/fixtures/repository/bookings.repository.fixture.ts)
- [apps/api/v2/test/fixtures/repository/ooo.repository.fixture.ts](apps/api/v2/test/fixtures/repository/ooo.repository.fixture.ts)
- [apps/api/v2/test/fixtures/repository/selected-slot.repository.fixture.ts](apps/api/v2/test/fixtures/repository/selected-slot.repository.fixture.ts)
- [docs/api-reference/v2/openapi.json](docs/api-reference/v2/openapi.json)
- [packages/features/bookings/lib/BookingEmailSmsHandler.ts](packages/features/bookings/lib/BookingEmailSmsHandler.ts)
- [packages/features/bookings/lib/getLuckyUser.test.ts](packages/features/bookings/lib/getLuckyUser.test.ts)
- [packages/features/bookings/lib/getLuckyUser.ts](packages/features/bookings/lib/getLuckyUser.ts)
- [packages/features/bookings/services/BookingAttendeesService.ts](packages/features/bookings/services/BookingAttendeesService.ts)
- [packages/platform/libraries/bookings.ts](packages/platform/libraries/bookings.ts)
- [packages/platform/libraries/repositories.ts](packages/platform/libraries/repositories.ts)
- [packages/platform/libraries/slots.ts](packages/platform/libraries/slots.ts)
- [packages/platform/types/bookings/2024-08-13/inputs/cancel-booking-input.pipe.ts](packages/platform/types/bookings/2024-08-13/inputs/cancel-booking-input.pipe.ts)
- [packages/platform/types/bookings/2024-08-13/inputs/create-booking-input.pipe.ts](packages/platform/types/bookings/2024-08-13/inputs/create-booking-input.pipe.ts)
- [packages/platform/types/bookings/2024-08-13/inputs/create-booking.input.ts](packages/platform/types/bookings/2024-08-13/inputs/create-booking.input.ts)
- [packages/platform/types/bookings/2024-08-13/inputs/index.ts](packages/platform/types/bookings/2024-08-13/inputs/index.ts)
- [packages/platform/types/bookings/2024-08-13/outputs/booking.output.ts](packages/platform/types/bookings/2024-08-13/outputs/booking.output.ts)
- [packages/platform/types/event-types/event-types_2024_06_14/inputs/booking-fields.input.ts](packages/platform/types/event-types/event-types_2024_06_14/inputs/booking-fields.input.ts)
- [packages/platform/types/event-types/event-types_2024_06_14/inputs/create-event-type.input.ts](packages/platform/types/event-types/event-types_2024_06_14/inputs/create-event-type.input.ts)
- [packages/platform/types/event-types/event-types_2024_06_14/inputs/update-event-type.input.ts](packages/platform/types/event-types/event-types_2024_06_14/inputs/update-event-type.input.ts)
- [packages/platform/types/event-types/event-types_2024_06_14/outputs/booking-fields.output.ts](packages/platform/types/event-types/event-types_2024_06_14/outputs/booking-fields.output.ts)
- [packages/platform/types/event-types/event-types_2024_06_14/outputs/event-type.output.ts](packages/platform/types/event-types/event-types_2024_06_14/outputs/event-type.output.ts)
- [packages/platform/types/slots/slots-2024-04-15/inputs/index.ts](packages/platform/types/slots/slots-2024-04-15/inputs/index.ts)
- [packages/platform/types/slots/slots-2024-09-04/inputs/get-slots-input.pipe.ts](packages/platform/types/slots/slots-2024-09-04/inputs/get-slots-input.pipe.ts)
- [packages/platform/types/slots/slots-2024-09-04/inputs/get-slots.input.ts](packages/platform/types/slots/slots-2024-09-04/inputs/get-slots.input.ts)

</details>



This page documents the versioned REST endpoints for managing bookings, event types, and available slots within the Cal.diy platform's API v2. It covers operations such as creating, retrieving, rescheduling, and canceling bookings, as well as CRUD operations for event types, including team event types and their booking fields. Additionally, it details how to retrieve available time slots and reserve them.

## Bookings

The `/v2/bookings` endpoint facilitates the management of scheduling events. It supports creating various types of bookings (regular, recurring, instant), retrieving existing bookings, and modifying their status.

### Create a Booking

The `POST /v2/bookings` endpoint is used to create new bookings. The type of booking created depends on the `eventTypeId` provided. If it belongs to a recurring event type, a recurring booking is created [docs/api-reference/v2/openapi.json:49-49]().

**Endpoint:** `POST /v2/bookings`
**Headers:**
*   `cal-api-version`: `2024-08-13` (required) [docs/api-reference/v2/openapi.json:52-60]()
*   `Authorization`: `Bearer <token>` (API key or managed user access token) [docs/api-reference/v2/openapi.json:62-69]()

**Request Body:**
Accepts `CreateBookingInput_2024_08_13` or `CreateRecurringBookingInput_2024_08_13` via `oneOf` [docs/api-reference/v2/openapi.json:92-105]().

**Key Validation Rules:**
*   **Event Identification**: Must provide `eventTypeId` OR (`eventTypeSlug` + `username`) OR (`eventTypeSlug` + `teamSlug`) [packages/platform/types/bookings/2024-08-13/inputs/create-booking.input.ts:48-75]().
*   **Attendee**: Must have at least one contact method (email or phone number) [packages/platform/types/bookings/2024-08-13/inputs/create-booking.input.ts:77-100]().
*   **Timezone**: Start time must be in ISO 8601 format in UTC [packages/platform/types/bookings/2024-08-13/inputs/create-booking.input.ts:222-229]().

**Response:**
Returns `CreateBookingOutput_2024_08_13` [packages/platform/types/bookings/2024-08-13/outputs/booking.output.ts:131-276]().

Sources:
* `docs/api-reference/v2/openapi.json:45-119`
* `packages/platform/types/bookings/2024-08-13/inputs/create-booking.input.ts:222-275`
* `packages/platform/types/bookings/2024-08-13/outputs/booking.output.ts:131-276`

### Booking Lifecycle Management

| Operation | Endpoint | Input DTO |
| :--- | :--- | :--- |
| **Get All** | `GET /v2/bookings` | N/A (Query Params: `status`, `attendeeEmail`) [docs/api-reference/v2/openapi.json:121-150]() |
| **Cancel** | `POST /v2/bookings/{bookingUid}/cancel` | `CancelBookingInput_2024_08_13` [docs/api-reference/v2/openapi.json:238-277]() |
| **Reschedule**| `POST /v2/bookings/{bookingUid}/reschedule` | `RescheduleBookingInput_2024_08_13` [docs/api-reference/v2/openapi.json:279-320]() |

### Booking Data Flow

The following diagram bridges the natural language request to the code entities responsible for execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["'I want to book a 30min slot with Bob'"]
    end

    subgraph "Code Entity Space"
        Controller["BookingsController_2024_08_13"]
        Input["CreateBookingInput_2024_08_13"]
        Repo["BookingsRepository"]
        Handler["BookingEmailSmsHandler"]
    end

    Req -->|HTTP POST /v2/bookings| Controller
    Controller -->|Validates| Input
    Controller -->|Persists| Repo
    Repo -->|Triggers Notifications| Handler
```
**Diagram: Booking Request to Code Entity Mapping**

Sources:
* `apps/api/v2/src/modules/bookings/bookings-2024-08-13/controllers/bookings.controller.ts`
* `packages/platform/types/bookings/2024-08-13/inputs/create-booking.input.ts`
* `packages/features/bookings/lib/BookingEmailSmsHandler.ts`

---

## Event Types

The `/v2/event-types` endpoint manages the configuration of meeting templates (durations, availability, locations).

### Configuration & CRUD

**Create Event Type**: `POST /v2/event-types`
Uses `CreateEventTypeInput_2024_06_14`. Key fields include:
*   `lengthInMinutes`: The primary duration [packages/platform/types/event-types/event-types_2024_06_14/inputs/create-event-type.input.ts:198-222]().
*   `locations`: Array of `InputLocation_2024_06_14` (e.g., Cal Video, Phone, Physical Address) [packages/platform/types/event-types/event-types_2024_06_14/inputs/locations.input.ts:74-86]().
*   `bookingFields`: Custom form fields required for the booking [packages/platform/types/event-types/event-types_2024_06_14/inputs/booking-fields.input.ts:29-51]().

**Update Event Type**: `PATCH /v2/event-types/{eventTypeId}`
Uses `BaseUpdateEventTypeInput`. Note that providing `bookingFields` in a PATCH request **replaces** all existing custom fields [packages/platform/types/event-types/event-types_2024_06_14/inputs/update-event-type.input.ts:173-177]().

### Booking Fields Specification
The platform supports versioned booking fields [packages/platform/types/event-types/event-types_2024_06_14/outputs/booking-fields.output.ts:41-60]():
*   **Default Fields**: `Name`, `Email`, `Location`, `Notes`.
*   **Custom Fields**: `Address`, `MultiSelect`, `Phone`, `TextArea`, `Number`.

Sources:
* `packages/platform/types/event-types/event-types_2024_06_14/inputs/create-event-type.input.ts`
* `packages/platform/types/event-types/event-types_2024_06_14/inputs/update-event-type.input.ts`
* `packages/platform/types/event-types/event-types_2024_06_14/outputs/event-type.output.ts`

---

## Slots & Availability

The `/v2/slots` endpoint is the core of the scheduling engine's external interface, providing real-time availability calculation.

### Fetching Available Slots

**Endpoint**: `GET /v2/slots` [apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/slots.controller.ts:60-61]()

The endpoint supports 4 identification methods for individual users and 3 for teams [apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/slots.controller.ts:64-83]():
1.  `eventTypeId`
2.  `eventTypeSlug` + `username`
3.  `organizationSlug` + `eventTypeSlug` + `username`
4.  `usernames` (for dynamic group booking)

**Key Logic**:
*   `AvailableSlotsService.getAvailableSlots` aggregates busy times from calendars and existing bookings [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:59-62]().
*   `bookingUidToReschedule`: If provided, the original booking's time is excluded from busy calculations so it appears as "available" to the person rescheduling [apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/slots.controller.ts:90-91]().

### Slot Reservation Flow

To prevent race conditions during a multi-step booking process, slots can be reserved.

```mermaid
graph LR
    subgraph "API Controller"
        SC["SlotsController_2024_09_04"]
    end

    subgraph "Service Layer"
        SS["SlotsService_2024_09_04"]
        AS["AvailableSlotsService"]
    end

    subgraph "Data Layer"
        SR["SlotsRepository_2024_09_04"]
        SSR["PrismaSelectedSlotRepository"]
    end

    SC -->|reserveSlot| SS
    SS -->|validateRoundRobin| AS
    SS -->|createSlot| SR
    SR -->|Persist| SSR
```
**Diagram: Slot Reservation Implementation**

**Reserve Slot**: `POST /v2/slots/reserve`
*   Creates a temporary hold on a time slot [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:174-181]().
*   For `ROUND_ROBIN` events, it validates availability across hosts before reserving [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:158-166]().
*   Default reservation duration is 5 minutes [apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts:41-41]().

Sources:
* `apps/api/v2/src/modules/slots/slots-2024-09-04/controllers/slots.controller.ts`
* `apps/api/v2/src/modules/slots/slots-2024-09-04/services/slots.service.ts`
* `apps/api/v2/src/lib/services/available-slots.service.ts`
* `apps/api/v2/src/lib/repositories/prisma-selected-slot.repository.ts`

---

# Page: API v2 Organizations & OAuth Client Management

# API v2 Organizations & OAuth Client Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/v2/src/modules/atoms/atoms-secondary-emails.repository.ts](apps/api/v2/src/modules/atoms/atoms-secondary-emails.repository.ts)
- [apps/api/v2/src/modules/atoms/atoms.module.ts](apps/api/v2/src/modules/atoms/atoms.module.ts)
- [apps/api/v2/src/modules/atoms/atoms.repository.ts](apps/api/v2/src/modules/atoms/atoms.repository.ts)
- [apps/api/v2/src/modules/atoms/controllers/atoms.verification.controller.ts](apps/api/v2/src/modules/atoms/controllers/atoms.verification.controller.ts)
- [apps/api/v2/src/modules/atoms/inputs/add-verified-email.input.ts](apps/api/v2/src/modules/atoms/inputs/add-verified-email.input.ts)
- [apps/api/v2/src/modules/atoms/inputs/get-verified-emails-params.ts](apps/api/v2/src/modules/atoms/inputs/get-verified-emails-params.ts)
- [apps/api/v2/src/modules/atoms/outputs/get-verified-emails-output.ts](apps/api/v2/src/modules/atoms/outputs/get-verified-emails-output.ts)
- [apps/api/v2/src/modules/atoms/services/event-types-atom.service.ts](apps/api/v2/src/modules/atoms/services/event-types-atom.service.ts)
- [apps/api/v2/src/modules/atoms/services/verification-atom.service.ts](apps/api/v2/src/modules/atoms/services/verification-atom.service.ts)
- [apps/api/v2/src/modules/auth/decorators/get-user/get-user.decorator.ts](apps/api/v2/src/modules/auth/decorators/get-user/get-user.decorator.ts)
- [apps/api/v2/src/modules/auth/guards/roles/roles.guard.ts](apps/api/v2/src/modules/auth/guards/roles/roles.guard.ts)
- [apps/api/v2/src/modules/event-types/controllers/event-types-webhooks.controller.ts](apps/api/v2/src/modules/event-types/controllers/event-types-webhooks.controller.ts)
- [apps/api/v2/src/modules/jwt/jwt.service.ts](apps/api/v2/src/modules/jwt/jwt.service.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/oauth-client-users.controller.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/outputs/create-managed-user.output.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-users/outputs/create-managed-user.output.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-webhooks/oauth-client-webhooks.controller.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-webhooks/oauth-client-webhooks.controller.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.e2e-spec.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.e2e-spec.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.e2e-spec.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.e2e-spec.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts)
- [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/responses/KeysResponse.dto.ts](apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/responses/KeysResponse.dto.ts)
- [apps/api/v2/src/modules/oauth-clients/guards/oauth-client-guard.ts](apps/api/v2/src/modules/oauth-clients/guards/oauth-client-guard.ts)
- [apps/api/v2/src/modules/oauth-clients/oauth-client.module.ts](apps/api/v2/src/modules/oauth-clients/oauth-client.module.ts)
- [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts](apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts)
- [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts](apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts)
- [apps/api/v2/src/modules/organizations/organizations.module.ts](apps/api/v2/src/modules/organizations/organizations.module.ts)
- [apps/api/v2/src/modules/teams/teams/teams.repository.ts](apps/api/v2/src/modules/teams/teams/teams.repository.ts)
- [apps/api/v2/src/modules/tokens/tokens.repository.ts](apps/api/v2/src/modules/tokens/tokens.repository.ts)
- [apps/api/v2/src/modules/webhooks/controllers/webhooks.controller.ts](apps/api/v2/src/modules/webhooks/controllers/webhooks.controller.ts)
- [apps/api/v2/src/modules/webhooks/guards/is-oauth-client-webhook-guard.ts](apps/api/v2/src/modules/webhooks/guards/is-oauth-client-webhook-guard.ts)
- [apps/api/v2/src/modules/webhooks/guards/is-user-event-type-webhook-guard.ts](apps/api/v2/src/modules/webhooks/guards/is-user-event-type-webhook-guard.ts)
- [apps/api/v2/src/modules/webhooks/guards/is-user-webhook-guard.ts](apps/api/v2/src/modules/webhooks/guards/is-user-webhook-guard.ts)
- [apps/api/v2/test/fixtures/repository/billing.repository.fixture.ts](apps/api/v2/test/fixtures/repository/billing.repository.fixture.ts)
- [packages/features/isValidEmail.ts](packages/features/isValidEmail.ts)

</details>



This page details the implementation of Organizations and OAuth Client management within the Cal.com API v2. It covers the lifecycle of OAuth clients, the creation and management of Platform Managed Users, the multi-step OAuth flow used to authorize third-party access to user resources, and webhook management for platform integrations.

## Organizations Module

The `OrganizationsModule` provides the foundational structure for multi-tenant platform operations. It integrates with various sub-modules like `SchedulesModule`, `EventTypesModule`, and `MembershipsModule` to ensure that resources created via the API are correctly scoped to an organization [apps/api/v2/src/modules/organizations/organizations.module.ts:29-40]().

Key components include:
- **OrganizationsRepository**: Handles database interactions for organization entities [apps/api/v2/src/modules/organizations/organizations.module.ts:42]().
- **Dependency Integration**: It provides the necessary services for conferencing (Zoom, Google Meet), billing (Stripe), and tokens to support organization-level scheduling [apps/api/v2/src/modules/organizations/organizations.module.ts:43-58]().
- **Global Availability**: Many of these services are exported or provided globally via the `OAuthClientModule` to support platform-wide user management [apps/api/v2/src/modules/oauth-clients/oauth-client.module.ts:32-65]().

**Sources:** [apps/api/v2/src/modules/organizations/organizations.module.ts:1-66](), [apps/api/v2/src/modules/oauth-clients/oauth-client.module.ts:29-68]()

## OAuth Client Management

OAuth Clients (specifically `PlatformOAuthClient` in the database) are the entities that allow developers to build on top of the Cal Platform. They are owned by an organization and possess a `clientId` and `clientSecret`.

### CRUD Operations
The `OAuthClientsController` manages the lifecycle of these clients:
- **Creation**: Handled by `OAuthClientsService.createOAuthClient`, requiring `ADMIN` or `OWNER` roles within the organization [apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.ts:67-79]().
- **Management**: Includes fetching all clients for an org, updating metadata (redirect URIs, name), and deletion [apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.ts:81-159]().
- **Security**: Access is protected by the `ApiAuthGuard` (API Key) and the `OAuthClientGuard`, which ensures the requester has authority over the specific client [apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.ts:45-47]().

**Sources:** [apps/api/v2/src/modules/oauth-clients/controllers/oauth-clients/oauth-clients.controller.ts:1-161](), [apps/api/v2/src/modules/oauth-clients/oauth-client.module.ts:32-67]()

## Managed User Lifecycle

Managed users are specialized user accounts created and controlled by an OAuth Client. They are automatically joined to the OAuth Client's organization and marked as `isPlatformManaged`.

### Creation Logic
When `OAuthClientUsersService.createOAuthClientUser` is called:
1. **Email Mapping**: The system generates a platform-specific email using `getOAuthUserEmail` (e.g., `user+clientId@domain.com`) to avoid collisions with existing regular users [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:45-46](), [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:155-161]().
2. **Organization Connection**: The user is created via `createNewUsersConnectToOrgIfExists` and automatically connected to the organization with a `MEMBER` role [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:47-71]().
3. **Provisioning**: 
    - **Default Event Types**: If `areDefaultEventTypesEnabled` is true, default event types are created via `eventTypesService.createUserDefaultEventTypes` [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:85-87]().
    - **Schedules**: A default schedule is generated based on the provided timezone [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:89-92]().
    - **Calendars**: Default calendars are initialized in the database [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:94-99]().
4. **Token Generation**: An initial set of Access and Refresh tokens is returned immediately [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:82-83]().

### Managed User Flow
Title: Managed User Provisioning Flow
```mermaid
sequenceDiagram
    participant C as "OAuthClientUsersController"
    participant S as "OAuthClientUsersService"
    participant R as "UsersRepository"
    participant T as "TokensRepository"
    participant Lib as "@calcom/platform-libraries"

    C->>S: "createOAuthClientUser(client, body)"
    S->>S: "getOAuthUserEmail(clientId, email)"
    S->>Lib: "createNewUsersConnectToOrgIfExists()"
    S->>R: "addToOAuthClient(userId, clientId)"
    S->>T: "createOAuthTokens(clientId, userId)"
    T-->>S: "accessToken, refreshToken"
    S->>S: "Provision Schedules & EventTypes"
    S-->>C: "Return User + Tokens"
```
**Sources:** [apps/api/v2/src/modules/oauth-clients/services/oauth-clients-users.service.ts:28-110](), [apps/api/v2/src/modules/tokens/tokens.repository.ts:55-93]()

## OAuth Flow: Authorization & Token Exchange

The API v2 implements a standard OAuth 2.0 flow to allow users to authorize Platform applications.

### 1. Authorization
The `/authorize` endpoint validates the `redirectUri` against the client's allowed list and checks if the user has already authorized the client [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:52-76](). If successful, it creates a `PlatformAuthorizationToken` and redirects the user back with a `code` [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:78-80]().

### 2. Token Exchange
The `/exchange` endpoint consumes the `code` (sent as a Bearer token in the Authorization header) and the `clientSecret` [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:86-100](). 
- **Validation**: `OAuthFlowService.exchangeAuthorizationToken` verifies the client credentials and the validity of the authorization token [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts:106-125]().
- **Token Creation**: It generates a JWT-based `AccessToken` (valid for 60 mins) and a `RefreshToken` (valid for 1 year) [apps/api/v2/src/modules/tokens/tokens.repository.ts:55-85]().
- **Invalidation**: The short-lived authorization code is deleted after use [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts:129]().

### 3. Token Refresh
The system uses **Refresh Token Rotation**. When a refresh token is used at the `/refresh` endpoint, the old refresh token is deleted and a brand new pair of tokens is issued [apps/api/v2/src/modules/tokens/tokens.repository.ts:171-205]().

### OAuth Code Mapping
Title: OAuth Flow Code Entity Mapping
```mermaid
graph TD
    subgraph "Request Layer"
        A["OAuthFlowController.authorize()"] --> |"Uses"| B["OAuthAuthorizeInput"]
        C["OAuthFlowController.exchange()"] --> |"Uses"| D["ExchangeAuthorizationCodeInput"]
    end

    subgraph "Service Layer"
        E["OAuthFlowService.exchangeAuthorizationToken()"]
        F["OAuthFlowService.refreshToken()"]
        G["OAuthFlowService.validateAccessToken()"]
    end

    subgraph "Data Layer"
        H["TokensRepository.createOAuthTokens()"]
        I["TokensRepository.refreshOAuthTokens()"]
        J["Prisma.PlatformAuthorizationToken"]
    end

    C --> E
    E --> H
    F --> I
    A --> J
```
**Sources:** [apps/api/v2/src/modules/oauth-clients/controllers/oauth-flow/oauth-flow.controller.ts:37-134](), [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts:106-169](), [apps/api/v2/src/modules/tokens/tokens.repository.ts:171-208]()

## Webhook Management for OAuth Clients

OAuth Clients can register webhooks to receive real-time updates about their managed users' activities.

- **Controller**: `OAuthClientWebhooksController` handles CRUD for webhooks scoped to a `clientId` [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-webhooks/oauth-client-webhooks.controller.ts:27-39]().
- **Security**: The `IsOAuthClientWebhookGuard` ensures that a client can only modify or view webhooks it owns [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-webhooks/oauth-client-webhooks.controller.ts:74]().
- **Service**: `OAuthClientWebhooksService` handles the persistence and retrieval of webhook configurations, including paginated listings and bulk deletion [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-webhooks/oauth-client-webhooks.controller.ts:114-164]().

**Sources:** [apps/api/v2/src/modules/oauth-clients/controllers/oauth-client-webhooks/oauth-client-webhooks.controller.ts:1-165]()

## Token Security & Caching

To ensure high performance for authenticated API requests, access tokens are cached in Redis.

- **Propagation**: When a token is created or exchanged, `propagateAccessToken` stores the `ownerId` and `expiresAt` in Redis using the key prefix `act_` [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts:24-40]().
- **Validation**: `validateAccessToken` first attempts a `readFromCache` check. If the cache is missing, it falls back to the database and re-populates the cache [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts:68-93]().
- **Ownership**: `getOwnerId` resolves the user ID associated with a token, also utilizing a Redis cache with a 1-hour TTL [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts:46-65]().

**Sources:** [apps/api/v2/src/modules/oauth-clients/services/oauth-flow.service.ts:24-104](), [apps/api/v2/src/modules/tokens/tokens.repository.ts:146-169]()

---

# Page: Platform Atoms & Embed System

# Platform Atoms & Embed System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/playwright/fixtures/bookings.ts](apps/web/playwright/fixtures/bookings.ts)
- [apps/web/playwright/wipe-my-cal.e2e.ts](apps/web/playwright/wipe-my-cal.e2e.ts)
- [packages/app-store/tsconfig.json](packages/app-store/tsconfig.json)
- [packages/embeds/README.md](packages/embeds/README.md)
- [packages/embeds/embed-core/embed-iframe-init.ts](packages/embeds/embed-core/embed-iframe-init.ts)
- [packages/embeds/embed-core/index.html](packages/embeds/embed-core/index.html)
- [packages/embeds/embed-core/playwright/lib/testUtils.ts](packages/embeds/embed-core/playwright/lib/testUtils.ts)
- [packages/embeds/embed-core/playwright/tests/action-based.e2e.ts](packages/embeds/embed-core/playwright/tests/action-based.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/embed-pages.e2e.ts](packages/embeds/embed-core/playwright/tests/embed-pages.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/inline.e2e.ts](packages/embeds/embed-core/playwright/tests/inline.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/namespacing.e2e.ts](packages/embeds/embed-core/playwright/tests/namespacing.e2e.ts)
- [packages/embeds/embed-core/src/constants.ts](packages/embeds/embed-core/src/constants.ts)
- [packages/embeds/embed-core/src/embed-iframe.ts](packages/embeds/embed-core/src/embed-iframe.ts)
- [packages/embeds/embed-core/src/embed.test.ts](packages/embeds/embed-core/src/embed.test.ts)
- [packages/embeds/embed-core/src/embed.ts](packages/embeds/embed-core/src/embed.ts)
- [packages/embeds/embed-core/src/lib/utils.ts](packages/embeds/embed-core/src/lib/utils.ts)
- [packages/embeds/embed-core/src/sdk-event.ts](packages/embeds/embed-core/src/sdk-event.ts)
- [packages/embeds/embed-core/src/types.ts](packages/embeds/embed-core/src/types.ts)
- [packages/embeds/embed-react/playwright/tests/basic.e2e.ts](packages/embeds/embed-react/playwright/tests/basic.e2e.ts)
- [packages/embeds/embed-react/test/packaged/api.test.ts](packages/embeds/embed-react/test/packaged/api.test.ts)
- [packages/features/auth/tsconfig.json](packages/features/auth/tsconfig.json)
- [packages/features/bookings/Booker/utils/getBookerWrapperClasses.ts](packages/features/bookings/Booker/utils/getBookerWrapperClasses.ts)
- [packages/features/tsconfig.json](packages/features/tsconfig.json)
- [packages/lib/formatCalendarEvent.ts](packages/lib/formatCalendarEvent.ts)
- [packages/lib/getAvatarUrl.ts](packages/lib/getAvatarUrl.ts)
- [packages/platform/atoms/booker-embed/BookerEmbed.tsx](packages/platform/atoms/booker-embed/BookerEmbed.tsx)
- [packages/platform/atoms/cal-provider/BaseCalProvider.tsx](packages/platform/atoms/cal-provider/BaseCalProvider.tsx)
- [packages/platform/atoms/cal-provider/CalProvider.tsx](packages/platform/atoms/cal-provider/CalProvider.tsx)
- [packages/platform/atoms/cal-provider/languages.ts](packages/platform/atoms/cal-provider/languages.ts)
- [packages/platform/atoms/hooks/event-types/public/useAtomGetPublicEvent.tsx](packages/platform/atoms/hooks/event-types/public/useAtomGetPublicEvent.tsx)
- [packages/platform/atoms/hooks/useAtomsContext.ts](packages/platform/atoms/hooks/useAtomsContext.ts)
- [packages/platform/atoms/hooks/useMe.ts](packages/platform/atoms/hooks/useMe.ts)
- [packages/platform/atoms/hooks/useOAuthClient.ts](packages/platform/atoms/hooks/useOAuthClient.ts)
- [packages/platform/atoms/hooks/useOAuthFlow.ts](packages/platform/atoms/hooks/useOAuthFlow.ts)
- [packages/platform/atoms/lib/useLocale.ts](packages/platform/atoms/lib/useLocale.ts)
- [packages/platform/atoms/src/components/atoms-wrapper.tsx](packages/platform/atoms/src/components/atoms-wrapper.tsx)
- [packages/platform/atoms/tsconfig.json](packages/platform/atoms/tsconfig.json)
- [packages/platform/atoms/vite.config.ts](packages/platform/atoms/vite.config.ts)

</details>



This section provides a high-level overview of the Cal.diy Platform Atoms and the Embed System. These technologies allow developers to integrate scheduling functionality directly into third-party applications, either as granular React components (Atoms) or as cross-framework iframe-based widgets (Embeds).

## Platform Atoms (@calcom/atoms)

The `@calcom/atoms` package is a collection of customizable UI components designed for React environments. Atoms are built to be platform-agnostic, allowing them to blend into a host application's design system while communicating with the Cal.com API v2.

### Core Components
- **Booker Atom**: A full-featured scheduling interface that handles slot fetching and booking execution via the `BookerPlatformWrapper` [packages/platform/atoms/booker-embed/BookerEmbed.tsx:29-29]().
- **CalProvider**: The essential context provider that manages OAuth client initialization, access tokens, and API versioning [packages/platform/atoms/cal-provider/CalProvider.tsx:60-75]().
- **BaseCalProvider**: Handles the heavy lifting of the Atoms context, including timezone updates via `useTimezone` and internationalization support [packages/platform/atoms/cal-provider/BaseCalProvider.tsx:54-90]().

### Architecture Overview
Atoms are powered by a shared context (`AtomsContext`) and a specialized hook-based state management layer. The `BookerPlatformWrapper` acts as the primary orchestrator, while `useOAuthClient` ensures the platform credentials and organization context are valid [packages/platform/atoms/hooks/useOAuthClient.ts:24-32]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `CalProvider` | React Query and global configuration wrapper. | [packages/platform/atoms/cal-provider/CalProvider.tsx:60-112]() |
| `BaseCalProvider` | Manages `AtomsContext`, `i18n`, and `useOAuthFlow`. | [packages/platform/atoms/cal-provider/BaseCalProvider.tsx:54-217]() |
| `BookerEmbed` | Pre-configured Booker component for Platform users. | [packages/platform/atoms/booker-embed/BookerEmbed.tsx:18-32]() |
| `useOAuthClient` | Validates `clientId` and fetches organization data. | [packages/platform/atoms/hooks/useOAuthClient.ts:24-72]() |

For technical implementation details, state machine transitions, and Vite build configurations, see **[Platform Atoms: Booker, Availability & Calendar Components](#7.1)**.

---

## Embed System

The Embed System provides a way to integrate scheduling into any website using a few lines of JavaScript. It is designed to be framework-agnostic and performant, utilizing iframes to ensure CSS and JS isolation.

### Three-Layer Architecture
1.  **embed-snippet**: A tiny loader script (often manually placed in HTML `<head>`) that initializes the `window.Cal` queue and fetches the core library [packages/embeds/embed-core/index.html:52-85]().
2.  **embed-core**: The vanilla JavaScript engine (`embed.ts`) responsible for managing iframe lifecycles, `ModalBox` elements, and `postMessage` communication [packages/embeds/embed-core/src/embed.ts:44-46]().
3.  **embed-react**: A React-specific wrapper providing a declarative component for integration in modern web apps.

### Integration Flow
The following diagram illustrates how the Embed System bridges the Host Page environment with the Cal application via the Core Library.

**Embed Communication Diagram**
```mermaid
graph TD
    subgraph "Host_Page_Space"
        Snippet["embed-snippet"] -- "Injects script" --> Core["embed-core (embed.ts)"]
        Core -- "Defines" --> Namespace["window.Cal Namespace"]
        Namespace -- "Calls .inline() or .modal()" --> UI["ModalBox / Inline Element"]
    end

    subgraph "Code_Entity_Space"
        UI -- "Creates" --> Iframe["HTMLIFrameElement"]
        Iframe -- "Loads /embed path" --> WebApp["apps/web (Booking Page)"]
        WebApp -- "postMessage (sdkActionManager)" --> Core
        Core -- "Executes Callback" --> HostApp["Host Application Logic"]
    end

    subgraph "State_Management"
        Core -- "Syncs" --> EmbedStore["embedStore (embed-iframe.ts)"]
    end
```
Sources: [packages/embeds/embed-core/src/embed.ts:22-24](), [packages/embeds/embed-core/src/embed-iframe.ts:7-12](), [packages/embeds/embed-core/index.html:52-85]()

### Key Capabilities
- **Namespace Support**: Allows multiple instances of Cal embeds on a single page using `Cal.ns` to avoid collisions [packages/embeds/embed-core/index.html:72-79]().
- **Dynamic Configuration**: Supports passing `ui.color-scheme`, `layout`, and `config` overrides during initialization [packages/embeds/embed-core/src/embed.ts:160-168]().
- **Prerendering**: Optimizes performance by pre-loading iframes before they are displayed to the user [packages/embeds/embed-core/src/embed.ts:60-67]().

For details on the loader, the vanilla JS engine, and E2E testing for embeds, see **[Embed System (embed-core, embed-react, embed-snippet)](#7.2)**.

---

## Relationship Between Atoms and Embeds

While both systems serve the goal of integration, they target different use cases:

| Feature | Platform Atoms | Embed System |
| :--- | :--- | :--- |
| **Technology** | React / Vite | Vanilla JS / Iframe |
| **Customization** | Deep (Native UI components) | Medium (CSS Vars & Config) |
| **Isolation** | Shared JS Context | Isolated Iframe Context |
| **Auth Pattern** | Managed User Access Tokens | Public Links / Session Cookies |
| **Best For** | SaaS Product Integration | Marketing Sites & Popups |

**Platform Integration Hierarchy**
```mermaid
graph BT
    subgraph "Core_Services"
        API["API v2 (NestJS)"]
        TRPC["tRPC Router"]
    end

    subgraph "Component_Layer"
        Atoms["@calcom/atoms"] -- "REST API Calls" --> API
        Web["apps/web (Next.js)"] -- "tRPC Calls" --> TRPC
    end

    subgraph "Distribution_Layer"
        Embed["embed-core"] -- "Wraps /embed route" --> Web
        HostReact["Custom React App"] -- "Imports" --> Atoms
    end
```
Sources: [packages/platform/atoms/booker-embed/BookerEmbed.tsx:22-30](), [packages/embeds/embed-core/src/embed.ts:42-46](), [packages/platform/atoms/cal-provider/CalProvider.tsx:47-51]()

Sources:
- [packages/platform/atoms/cal-provider/CalProvider.tsx:60-112]()
- [packages/platform/atoms/cal-provider/BaseCalProvider.tsx:54-217]()
- [packages/embeds/embed-core/src/embed.ts:1-100]()
- [packages/embeds/embed-core/src/embed-iframe.ts:1-100]()
- [packages/embeds/embed-core/index.html:52-85]()
- [packages/platform/atoms/booker-embed/BookerEmbed.tsx:1-32]()
- [packages/platform/atoms/hooks/useOAuthClient.ts:24-72]()

---

# Page: Platform Atoms: Booker, Availability & Calendar Components

# Platform Atoms: Booker, Availability & Calendar Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app-store/tsconfig.json](packages/app-store/tsconfig.json)
- [packages/features/auth/tsconfig.json](packages/features/auth/tsconfig.json)
- [packages/features/bookings/Booker/store.ts](packages/features/bookings/Booker/store.ts)
- [packages/features/bookings/Booker/types.ts](packages/features/bookings/Booker/types.ts)
- [packages/features/schedules/components/DateOverrideInputDialog.tsx](packages/features/schedules/components/DateOverrideInputDialog.tsx)
- [packages/features/schedules/components/DateOverrideList.tsx](packages/features/schedules/components/DateOverrideList.tsx)
- [packages/features/tsconfig.json](packages/features/tsconfig.json)
- [packages/lib/formatCalendarEvent.ts](packages/lib/formatCalendarEvent.ts)
- [packages/lib/getAvatarUrl.ts](packages/lib/getAvatarUrl.ts)
- [packages/platform/atoms/availability/AvailabilitySettings.tsx](packages/platform/atoms/availability/AvailabilitySettings.tsx)
- [packages/platform/atoms/availability/types.ts](packages/platform/atoms/availability/types.ts)
- [packages/platform/atoms/availability/wrappers/AvailabilitySettingsPlatformWrapper.tsx](packages/platform/atoms/availability/wrappers/AvailabilitySettingsPlatformWrapper.tsx)
- [packages/platform/atoms/booker-embed/BookerEmbed.tsx](packages/platform/atoms/booker-embed/BookerEmbed.tsx)
- [packages/platform/atoms/booker/BookerPlatformWrapper.tsx](packages/platform/atoms/booker/BookerPlatformWrapper.tsx)
- [packages/platform/atoms/booker/types.ts](packages/platform/atoms/booker/types.ts)
- [packages/platform/atoms/cal-provider/BaseCalProvider.tsx](packages/platform/atoms/cal-provider/BaseCalProvider.tsx)
- [packages/platform/atoms/cal-provider/CalProvider.tsx](packages/platform/atoms/cal-provider/CalProvider.tsx)
- [packages/platform/atoms/cal-provider/languages.ts](packages/platform/atoms/cal-provider/languages.ts)
- [packages/platform/atoms/calendar-settings/wrappers/CalendarSettingsPlatformWrapper.tsx](packages/platform/atoms/calendar-settings/wrappers/CalendarSettingsPlatformWrapper.tsx)
- [packages/platform/atoms/connect/OAuthConnect.tsx](packages/platform/atoms/connect/OAuthConnect.tsx)
- [packages/platform/atoms/connect/apple/AppleConnect.tsx](packages/platform/atoms/connect/apple/AppleConnect.tsx)
- [packages/platform/atoms/connect/google/GcalConnect.tsx](packages/platform/atoms/connect/google/GcalConnect.tsx)
- [packages/platform/atoms/connect/index.ts](packages/platform/atoms/connect/index.ts)
- [packages/platform/atoms/connect/outlook/OutlookConnect.tsx](packages/platform/atoms/connect/outlook/OutlookConnect.tsx)
- [packages/platform/atoms/destination-calendar/DestinationCalendar.tsx](packages/platform/atoms/destination-calendar/DestinationCalendar.tsx)
- [packages/platform/atoms/destination-calendar/wrappers/DestinationCalendarSettingsPlatformWrapper.tsx](packages/platform/atoms/destination-calendar/wrappers/DestinationCalendarSettingsPlatformWrapper.tsx)
- [packages/platform/atoms/event-types/wrappers/EventTypePlatformWrapper.tsx](packages/platform/atoms/event-types/wrappers/EventTypePlatformWrapper.tsx)
- [packages/platform/atoms/hooks/connect/useCheck.ts](packages/platform/atoms/hooks/connect/useCheck.ts)
- [packages/platform/atoms/hooks/connect/useConnect.ts](packages/platform/atoms/hooks/connect/useConnect.ts)
- [packages/platform/atoms/hooks/event-types/public/useAtomGetPublicEvent.tsx](packages/platform/atoms/hooks/event-types/public/useAtomGetPublicEvent.tsx)
- [packages/platform/atoms/hooks/useAtomsContext.ts](packages/platform/atoms/hooks/useAtomsContext.ts)
- [packages/platform/atoms/hooks/useConnectedCalendars.tsx](packages/platform/atoms/hooks/useConnectedCalendars.tsx)
- [packages/platform/atoms/hooks/useMe.ts](packages/platform/atoms/hooks/useMe.ts)
- [packages/platform/atoms/hooks/useOAuthClient.ts](packages/platform/atoms/hooks/useOAuthClient.ts)
- [packages/platform/atoms/hooks/useOAuthFlow.ts](packages/platform/atoms/hooks/useOAuthFlow.ts)
- [packages/platform/atoms/index.ts](packages/platform/atoms/index.ts)
- [packages/platform/atoms/lib/useLocale.ts](packages/platform/atoms/lib/useLocale.ts)
- [packages/platform/atoms/selected-calendars/wrappers/SelectedCalendarsSettingsPlatformWrapper.tsx](packages/platform/atoms/selected-calendars/wrappers/SelectedCalendarsSettingsPlatformWrapper.tsx)
- [packages/platform/atoms/src/components/atoms-wrapper.tsx](packages/platform/atoms/src/components/atoms-wrapper.tsx)
- [packages/platform/atoms/src/components/ui/tooltip.tsx](packages/platform/atoms/src/components/ui/tooltip.tsx)
- [packages/platform/atoms/tsconfig.json](packages/platform/atoms/tsconfig.json)
- [packages/platform/atoms/vite.config.ts](packages/platform/atoms/vite.config.ts)
- [packages/platform/examples/base/src/components/Navbar/index.tsx](packages/platform/examples/base/src/components/Navbar/index.tsx)
- [packages/platform/examples/base/src/pages/[bookingUid].tsx](packages/platform/examples/base/src/pages/[bookingUid].tsx)
- [packages/platform/examples/base/src/pages/booking.tsx](packages/platform/examples/base/src/pages/booking.tsx)
- [packages/platform/examples/base/src/pages/bookings.tsx](packages/platform/examples/base/src/pages/bookings.tsx)
- [packages/platform/examples/base/src/pages/calendars.tsx](packages/platform/examples/base/src/pages/calendars.tsx)
- [packages/platform/examples/base/src/pages/event-types.tsx](packages/platform/examples/base/src/pages/event-types.tsx)
- [packages/platform/examples/base/src/pages/index.tsx](packages/platform/examples/base/src/pages/index.tsx)
- [packages/platform/examples/base/tests/availability-settings-atom/availability-settings-atom.e2e.ts](packages/platform/examples/base/tests/availability-settings-atom/availability-settings-atom.e2e.ts)
- [packages/platform/examples/base/tests/booker-atom/booker-atom.e2e.ts](packages/platform/examples/base/tests/booker-atom/booker-atom.e2e.ts)
- [packages/ui/components/app-list-card/AppListCard.tsx](packages/ui/components/app-list-card/AppListCard.tsx)
- [packages/ui/components/tooltip/Tooltip.tsx](packages/ui/components/tooltip/Tooltip.tsx)

</details>



The `@calcom/atoms` package provides a set of embeddable, high-level React components (Atoms) that allow developers to integrate Cal.com's scheduling functionality into third-party applications. These atoms wrap complex business logic—such as slot calculation, booking state machines, and availability management—into reusable UI units.

## Core Provider Setup

All Platform Atoms must be wrapped in a `CalProvider` to manage global state, authentication context, and API communication.

### CalProvider & BaseCalProvider
`CalProvider` initializes the application context, including the `clientId` for Platform API authentication and optional configuration for the organization [packages/platform/atoms/cal-provider/CalProvider.tsx:8-25](). It uses `BaseCalProvider` to inject the `AtomsContext`, which provides shared hooks like `useAtomsContext` to child atoms [packages/platform/atoms/cal-provider/BaseCalProvider.tsx:1-15]().

The provider handles:
- **Authentication**: Managing the `clientId` and ensuring requests are scoped to the correct Platform user [packages/platform/atoms/cal-provider/CalProvider.tsx:15-20]().
- **Query Client**: Setting up `react-query` for data fetching across all atoms.
- **Theming & I18n**: Providing localization and styling context to the UI components.

Sources: `[packages/platform/atoms/cal-provider/CalProvider.tsx:1-25]()`, `[packages/platform/atoms/cal-provider/BaseCalProvider.tsx:1-15]()`.

---

## BookerPlatformWrapper

The `Booker` atom is the most complex component in the package. It handles the entire booking lifecycle, from viewing available slots to executing the booking transaction.

### State Management & Lifecycle
The Booker utilizes a Zustand-based store defined in `BookerStoreProvider`. It maintains a state machine with the following stages:
- `loading`: Initial data fetching (Event Type details, User/Team info).
- `selecting_date`: The user is interacting with the calendar to pick a day.
- `selecting_time`: The user is picking a specific slot from the sidebar.
- `booking`: The user is filling out the booking form and submitting.

The `BookerPlatformWrapper` synchronizes this internal state with external consumers via the `onBookerStateChange` callback, utilizing a debounced subscription to the store [packages/platform/atoms/booker/BookerPlatformWrapper.tsx:79-135]().

### Slot Fetching & Execution
1. **Slot Calculation**: It uses the `useSlots` and `useAvailableSlots` hooks to fetch available times for a specific `eventSlug` and `username` [packages/platform/atoms/booker/BookerPlatformWrapper.tsx:36-40]().
2. **Booking Execution**: Depending on whether the event is recurring or a single instance, it invokes `useCreateBooking` or `useCreateRecurringBooking` [packages/platform/atoms/booker/BookerPlatformWrapper.tsx:27-28]().
3. **Rescheduling**: If a `rescheduleUid` is provided, the wrapper fetches existing booking data via `useGetBookingForReschedule` and pre-fills the store [packages/platform/atoms/booker/BookerPlatformWrapper.tsx:137-142]().

### Data Flow: Booker Execution
The following diagram illustrates the flow from the UI interaction to the Platform API.

**Booker Execution Flow**
```mermaid
graph TD
    subgraph "UI Layer (BookerPlatformWrapper)"
        A["User selects Slot"] --> B["BookerState: selecting_time"]
        B --> C["User fills BookingForm"]
        C --> D["Submit Booking"]
    end

    subgraph "State Machine (BookerStore)"
        D --> E{"isRecurring?"}
        E -- "No" --> F["useCreateBooking"]
        E -- "Yes" --> G["useCreateRecurringBooking"]
    end

    subgraph "API Layer"
        F --> H["POST /v2/bookings"]
        G --> I["POST /v2/bookings/recurring"]
    end

    H --> J["onCreateBookingSuccess"]
    I --> K["onCreateRecurringBookingSuccess"]
```
Sources: `[packages/platform/atoms/booker/BookerPlatformWrapper.tsx:27-42]()`, `[packages/features/bookings/Booker/store.ts:302-332]()`, `[packages/platform/atoms/booker/types.ts:65-75]()`.

---

## AvailabilitySettings Atom

The `AvailabilitySettings` atom allows users to manage their schedules, including working hours and date overrides.

### Implementation Details
- **Wrapper Pattern**: `AvailabilitySettingsPlatformWrapper` acts as a data fetcher, using `useAtomSchedule` to retrieve the user's schedule and `useAtomUpdateSchedule` for persistence [packages/platform/atoms/availability/wrappers/AvailabilitySettingsPlatformWrapper.tsx:63-108]().
- **Date Overrides**: Managed via `DateOverrideInputDialog`, which allows users to select specific dates and mark them as unavailable or set custom hours [packages/features/schedules/components/DateOverrideInputDialog.tsx:22-145]().
- **Validation**: Uses `react-hook-form` to validate time ranges and ensure start times precede end times [packages/platform/atoms/availability/AvailabilitySettings.tsx:14-114]().

### Availability Data Structure
| Field | Type | Description |
| :--- | :--- | :--- |
| `workingHours` | `WorkingHours[]` | Standard weekly availability (e.g., Mon-Fri 9-5) |
| `dateOverrides` | `TimeRange[]` | Specific dates with custom availability or blocked status |
| `timeZone` | `string` | The IANA timezone for the schedule |

Sources: `[packages/platform/atoms/availability/AvailabilitySettings.tsx:89-114]()`, `[packages/platform/atoms/availability/wrappers/AvailabilitySettingsPlatformWrapper.tsx:114-130]()`.

---

## Calendar Connect Atoms

These atoms facilitate the OAuth flow for connecting external calendars (Google, Outlook, Apple).

### Connection Flow
The atoms (e.g., `GcalConnect`, `OutlookConnect`) leverage a shared `useConnect` hook and `OAuthConnect` component [packages/platform/atoms/index.ts:11-16](). 

**Calendar Connection Architecture**
```mermaid
graph LR
    subgraph "Platform Atom"
        A["GcalConnect"] --> B["useOAuthFlow"]
        C["OutlookConnect"] --> B
        B --> D["OAuthConnect Component"]
    end

    subgraph "External Provider"
        D -- "Redirect" --> E["OAuth Provider (Google/MSFT)"]
        E -- "Auth Code" --> F["Platform API Callback"]
    end

    subgraph "Backend"
        F --> G["CredentialRepository"]
        G --> H["Platform API v2"]
    end
```
Sources: `[packages/platform/atoms/index.ts:11-16]()`, `[packages/platform/atoms/connect/google/GcalConnect.tsx:1-20]()`, `[packages/platform/atoms/connect/OAuthConnect.tsx:1-30]()`.

---

## EventType Atom

The `EventTypeSettings` atom provides a comprehensive interface for configuring event types. It is modularized into several tabs:
- **Setup**: Basic info (title, slug, length) [packages/platform/atoms/event-types/wrappers/EventTypePlatformWrapper.tsx:39]().
- **Availability**: Linking the event type to a specific schedule [packages/platform/atoms/event-types/wrappers/EventTypePlatformWrapper.tsx:35]().
- **Limits**: Booking frequency and notice period constraints [packages/platform/atoms/event-types/wrappers/EventTypePlatformWrapper.tsx:36]().
- **Payments**: Stripe/PayPal integration settings [packages/platform/atoms/event-types/wrappers/EventTypePlatformWrapper.tsx:37]().

It utilizes `useEventTypeForm` to manage the complex form state and `useAtomUpdateEventType` to sync changes back to the API [packages/platform/atoms/event-types/wrappers/EventTypePlatformWrapper.tsx:123-157]().

Sources: `[packages/platform/atoms/event-types/wrappers/EventTypePlatformWrapper.tsx:71-170]()`.

---

## Vite Build Configuration

The `@calcom/atoms` package uses Vite for its build pipeline to produce a highly optimized ESM bundle.

### Key Build Features
- **Library Mode**: Configured to output an ES module named `CalAtoms` with the entry point at `index.ts` [packages/platform/atoms/vite.config.ts:56-61]().
- **External Dependencies**: React, React-DOM, and the Prisma client are marked as external to prevent duplication in the host application's bundle [packages/platform/atoms/vite.config.ts:63-74]().
- **Path Aliasing**: Extensive use of `resolve.alias` to map internal monorepo packages (like `@calcom/lib`, `@calcom/prisma`, and `@calcom/dayjs`) to local paths during the build [packages/platform/atoms/vite.config.ts:85-100]().
- **Type Generation**: Uses `vite-plugin-dts` to generate TypeScript declaration files, ensuring type safety for consumers [packages/platform/atoms/vite.config.ts:4-39]().

Sources: `[packages/platform/atoms/vite.config.ts:1-103]()`.

---

# Page: Embed System (embed-core, embed-react, embed-snippet)

# Embed System (embed-core, embed-react, embed-snippet)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/playwright/embed-code-generator.e2e.ts](apps/web/playwright/embed-code-generator.e2e.ts)
- [apps/web/playwright/filter-helpers.ts](apps/web/playwright/filter-helpers.ts)
- [apps/web/playwright/fixtures/bookings.ts](apps/web/playwright/fixtures/bookings.ts)
- [apps/web/playwright/fixtures/embeds.ts](apps/web/playwright/fixtures/embeds.ts)
- [apps/web/playwright/hash-my-url.e2e.ts](apps/web/playwright/hash-my-url.e2e.ts)
- [apps/web/playwright/login.e2e.ts](apps/web/playwright/login.e2e.ts)
- [apps/web/playwright/profile.e2e.ts](apps/web/playwright/profile.e2e.ts)
- [apps/web/playwright/wipe-my-cal.e2e.ts](apps/web/playwright/wipe-my-cal.e2e.ts)
- [packages/app-store/wordpress/plugin.php](packages/app-store/wordpress/plugin.php)
- [packages/embeds/README.md](packages/embeds/README.md)
- [packages/embeds/embed-core/embed-iframe-init.ts](packages/embeds/embed-core/embed-iframe-init.ts)
- [packages/embeds/embed-core/index.html](packages/embeds/embed-core/index.html)
- [packages/embeds/embed-core/playwright/lib/testUtils.ts](packages/embeds/embed-core/playwright/lib/testUtils.ts)
- [packages/embeds/embed-core/playwright/tests/action-based.e2e.ts](packages/embeds/embed-core/playwright/tests/action-based.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/embed-pages.e2e.ts](packages/embeds/embed-core/playwright/tests/embed-pages.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/inline.e2e.ts](packages/embeds/embed-core/playwright/tests/inline.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/namespacing.e2e.ts](packages/embeds/embed-core/playwright/tests/namespacing.e2e.ts)
- [packages/embeds/embed-core/playwright/tests/preview.e2e.ts](packages/embeds/embed-core/playwright/tests/preview.e2e.ts)
- [packages/embeds/embed-core/preview.html](packages/embeds/embed-core/preview.html)
- [packages/embeds/embed-core/src/constants.ts](packages/embeds/embed-core/src/constants.ts)
- [packages/embeds/embed-core/src/embed-iframe.ts](packages/embeds/embed-core/src/embed-iframe.ts)
- [packages/embeds/embed-core/src/embed.test.ts](packages/embeds/embed-core/src/embed.test.ts)
- [packages/embeds/embed-core/src/embed.ts](packages/embeds/embed-core/src/embed.ts)
- [packages/embeds/embed-core/src/lib/utils.ts](packages/embeds/embed-core/src/lib/utils.ts)
- [packages/embeds/embed-core/src/preview.ts](packages/embeds/embed-core/src/preview.ts)
- [packages/embeds/embed-core/src/sdk-event.ts](packages/embeds/embed-core/src/sdk-event.ts)
- [packages/embeds/embed-core/src/types.ts](packages/embeds/embed-core/src/types.ts)
- [packages/embeds/embed-core/vite.config.js](packages/embeds/embed-core/vite.config.js)
- [packages/embeds/embed-react/element-click.html](packages/embeds/embed-react/element-click.html)
- [packages/embeds/embed-react/element-click.tsx](packages/embeds/embed-react/element-click.tsx)
- [packages/embeds/embed-react/floating.tsx](packages/embeds/embed-react/floating.tsx)
- [packages/embeds/embed-react/index.html](packages/embeds/embed-react/index.html)
- [packages/embeds/embed-react/inline.html](packages/embeds/embed-react/inline.html)
- [packages/embeds/embed-react/playwright/tests/basic.e2e.ts](packages/embeds/embed-react/playwright/tests/basic.e2e.ts)
- [packages/embeds/embed-react/test/packaged/api.test.ts](packages/embeds/embed-react/test/packaged/api.test.ts)
- [packages/embeds/embed-snippet/src/index.ts](packages/embeds/embed-snippet/src/index.ts)
- [packages/embeds/vite.config.js](packages/embeds/vite.config.js)
- [packages/features/bookings/Booker/utils/getBookerWrapperClasses.ts](packages/features/bookings/Booker/utils/getBookerWrapperClasses.ts)
- [packages/features/embed/lib/EmbedCodes.tsx](packages/features/embed/lib/EmbedCodes.tsx)
- [packages/features/embed/lib/EmbedTabs.tsx](packages/features/embed/lib/EmbedTabs.tsx)
- [packages/features/embed/lib/getApiName.test.tsx](packages/features/embed/lib/getApiName.test.tsx)
- [packages/features/embed/lib/getApiName.tsx](packages/features/embed/lib/getApiName.tsx)
- [packages/features/embed/lib/hooks/index.tsx](packages/features/embed/lib/hooks/index.tsx)
- [packages/features/embed/types/index.d.ts](packages/features/embed/types/index.d.ts)
- [packages/lib/getSafeRedirectUrl.test.ts](packages/lib/getSafeRedirectUrl.test.ts)
- [packages/lib/getSafeRedirectUrl.ts](packages/lib/getSafeRedirectUrl.ts)
- [packages/lib/getTldPlus1.ts](packages/lib/getTldPlus1.ts)

</details>



The Cal.com embed system is a three-layer architecture designed to allow users to integrate scheduling functionality into any website. It supports vanilla JavaScript, React, and a lightweight snippet loader to ensure minimal impact on page load performance.

## Architecture Overview

The system is divided into three primary packages:
1.  **`embed-snippet`**: A tiny script that users paste into their HTML. It asynchronously loads the main embed engine.
2.  **`embed-core`**: The vanilla JavaScript engine. It manages the `Namespace` logic, `iframe` lifecycle, and `postMessage` communication.
3.  **`embed-react`**: A React wrapper around `embed-core` providing native components like `<Inline />`.

### Data Flow and Communication
The communication between the host page and the booking `iframe` is handled via `postMessage`.

Title: Embed Architecture and Code Entities
```mermaid
graph TD
    subgraph "Host_Page"
        Snippet["embed-snippet/src/index.ts"] -- "Loads" --> CoreJS["embed-core/src/embed.ts"]
        CoreJS -- "Defines" --> Namespace["Cal Namespace"]
        Namespace -- "Executes" --> ActionManager["SdkActionManager"]
    end

    subgraph "Iframe_Booker_Page"
        IframeInit["embed-core/embed-iframe-init.ts"] -- "Notifies" --> IframeReady["__iframeReady"]
        IframeStore["embed-core/src/embed-iframe/lib/embedStore.ts"]
        ReactHooks["embed-core/src/embed-iframe/react-hooks.ts"]
    end

    ActionManager -- "postMessage" --> IframeInit
    IframeInit -- "postMessage" --> ActionManager
    IframeStore -- "Provides State" --> ReactHooks
```
Sources: [packages/embeds/embed-core/src/embed.ts:1-80](), [packages/embeds/embed-core/src/embed-iframe.ts:1-50](), [packages/embeds/embed-snippet/src/index.ts:1-20]()

---

## 1. Embed Snippet (`embed-snippet`)

The snippet is the entry point for most integrations. Its primary role is to initialize the `window.Cal` object and queue any commands called before the full `embed-core` library has finished loading.

### Implementation Details
The snippet defines a queue `Cal.q` to store instructions. Once `embed-core` loads, it processes this queue sequentially. It also handles **Namespacing**, allowing multiple independent Cal instances on a single page without configuration collisions.

- **Queueing Mechanism**: Uses an array `q` to capture `arguments` from function calls before the script is `loaded` [packages/embeds/embed-core/index.html:51-86]().
- **Namespace Support**: If an `init` call includes a string namespace, it creates a specific API instance in `cal.ns[namespace]` [packages/embeds/embed-core/index.html:72-80]().

Sources: [packages/embeds/embed-core/index.html:51-86](), [packages/embeds/embed-snippet/src/index.ts:1-30]()

---

## 2. Embed Core (`embed-core`)

`embed-core` is the engine that transforms user instructions into DOM elements and manages the booking lifecycle.

### Key Components
-   **`Cal` Class**: The main class instantiated for each namespace. It handles the `init`, `inline`, and `ui` methods.
-   **`SdkActionManager`**: Manages outgoing and incoming messages. It fires events like `linkReady`, `bookingCompleted`, and `dimensionChanged` [packages/embeds/embed-core/src/embed.ts:24-30]().
-   **Validation**: Uses a custom `validate` function to ensure configuration objects match the expected schema with minimal overhead [packages/embeds/embed-core/src/embed.ts:108-143]().
-   **Custom Elements**: The library uses Web Components for UI elements:
    -   `<cal-modal-box>`: The container for popup embeds [packages/embeds/embed-core/src/embed.ts:44]().
    -   `<cal-floating-button>`: The floating action button [packages/embeds/embed-core/src/embed.ts:45]().
    -   `<cal-inline>`: The container for inline embeds [packages/embeds/embed-core/src/embed.ts:46]().

### Iframe Lifecycle
When an embed is triggered, `embed-core` creates an `iframe` pointing to the booking URL with an `/embed` suffix. It appends specific query parameters to control the UI (e.g., `embed`, `theme`, `layout`).

Title: Iframe Creation and Messaging
```mermaid
sequenceDiagram
    participant H as Host Page (embed-core)
    participant I as Iframe (Booker)
    
    H->>H: validate(data, schema)
    H->>I: Create Iframe with src=".../embed"
    I->>H: postMessage("__iframeReady")
    H->>I: postMessage("ui", config)
    I->>H: postMessage("linkReady")
    Note over H,I: Communication via SdkActionManager
```
Sources: [packages/embeds/embed-core/src/embed.ts:108-143](), [packages/embeds/embed-core/src/embed-iframe.ts:40-52](), [packages/embeds/embed-core/src/embed-iframe.ts:170-171]()

---

## 3. Embed React (`embed-react`)

The `@calcom/embed-react` package provides a declarative way to use Cal embeds within React applications.

### Hooks and State Management
-   **`useEmbedTheme`**: A hook that synchronizes the host application's theme with the embed. It listens for URL changes and fires `__routeChanged` events [packages/embeds/embed-core/src/embed-iframe.ts:163-176]().
-   **`useEmbedUiConfig`**: Provides access to the current UI configuration within the iframe by maintaining a list of active setters in `embedStore.setUiConfig` [packages/embeds/embed-core/src/embed-iframe.ts:183-196]().
-   **`embedStore`**: A global store within the iframe context that tracks `styles`, `nonStyles`, `theme`, and `uiConfig` [packages/embeds/embed-core/src/embed-iframe.ts:7-12]().

Sources: [packages/embeds/embed-core/src/embed-iframe.ts:163-212](), [packages/embeds/embed-react/floating.tsx:1-20]()

---

## 4. Embed Code Generator UI

The web application includes a generator to help users create their embed code. This is located in `packages/features/embed`.

-   **`EmbedTabs`**: Displays different code formats: `HTML (iframe)`, `React (iframe)`, and `React (Atom)` [packages/features/embed/lib/EmbedTabs.tsx:18-22]().
-   **`EmbedTabName`**: Enum defining the available integration types [packages/features/embed/lib/EmbedTabs.tsx:18-22]().
-   **`useGetEmbedSnippetString`**: A hook that retrieves the base snippet for the namespace [packages/features/embed/lib/EmbedTabs.tsx:36]().
-   **`getEmbedTypeSpecificString`**: A utility function that generates the actual code snippet based on the selected framework (Vanilla vs React) and embed type (Inline, Popup, etc.) [packages/features/embed/lib/EmbedTabs.tsx:66-73]().

Sources: [packages/features/embed/lib/EmbedTabs.tsx:11-40](), [packages/features/embed/lib/EmbedCodes.tsx:1-50]()

---

## 5. E2E Testing for Embeds

Embeds are tested using Playwright to ensure cross-origin communication and UI rendering work correctly.

### Test Fixtures and Helpers
-   **`getEmbedIframe`**: Locates the Cal embed iframe on a page, waits for `window.iframeReady`, and ensures it has loaded the correct namespace [packages/embeds/embed-core/playwright/lib/testUtils.ts:37-77]().
-   **`bookFirstEvent`**: Automates the full booking flow within the embed iframe, including selecting time slots and filling the booking form [packages/embeds/embed-core/playwright/lib/testUtils.ts:110-133]().
-   **`cancelBookingThroughEmbed`**: Verifies that a user can cancel a booking directly from within the embedded view [packages/embeds/embed-core/playwright/lib/testUtils.ts:193-202]().
-   **`deleteAllBookingsByEmail`**: A cleanup utility used in `afterEach` hooks to maintain test isolation [packages/embeds/embed-core/playwright/lib/testUtils.ts:8-17]().

### Scenario Testing
E2E tests cover various scenarios:
- **Action-based**: Rescheduling and canceling via popups [packages/embeds/embed-core/playwright/tests/action-based.e2e.ts:81-134]().
- **Theme/UI**: Verifying that "dark" or "light" themes are correctly applied based on Embed API configuration [packages/embeds/embed-core/playwright/tests/action-based.e2e.ts:137-180]().

Sources: [packages/embeds/embed-core/playwright/tests/action-based.e2e.ts:20-49](), [packages/embeds/embed-core/playwright/lib/testUtils.ts:79-93](), [packages/embeds/embed-core/playwright/lib/testUtils.ts:193-202]()

---

# Page: Web Application (apps/web)

# Web Application (apps/web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(booking-page-wrapper)/layout.tsx](apps/web/app/(booking-page-wrapper)/layout.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/loading.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/loading.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/page.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/page.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/skeleton.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/skeleton.tsx)
- [apps/web/app/(use-page-wrapper)/layout.tsx](apps/web/app/(use-page-wrapper)/layout.tsx)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/app/providers.tsx](apps/web/app/providers.tsx)
- [apps/web/components/I18nLanguageHandler.tsx](apps/web/components/I18nLanguageHandler.tsx)
- [apps/web/components/PageWrapper.tsx](apps/web/components/PageWrapper.tsx)
- [apps/web/components/PageWrapperAppDir.tsx](apps/web/components/PageWrapperAppDir.tsx)
- [apps/web/components/apps/layouts/AppsLayout.tsx](apps/web/components/apps/layouts/AppsLayout.tsx)
- [apps/web/lib/app-providers-app-dir.tsx](apps/web/lib/app-providers-app-dir.tsx)
- [apps/web/lib/app-providers.tsx](apps/web/lib/app-providers.tsx)
- [apps/web/lib/hooks/useIsThemeSupported.ts](apps/web/lib/hooks/useIsThemeSupported.ts)
- [apps/web/modules/apps/apps-view.tsx](apps/web/modules/apps/apps-view.tsx)
- [apps/web/modules/bookings/components/BookingsCsvDownload.tsx](apps/web/modules/bookings/components/BookingsCsvDownload.tsx)
- [apps/web/modules/shell/Shell.tsx](apps/web/modules/shell/Shell.tsx)
- [apps/web/modules/shell/SideBar.tsx](apps/web/modules/shell/SideBar.tsx)
- [apps/web/modules/shell/user-dropdown/ProfileDropdown.tsx](apps/web/modules/shell/user-dropdown/ProfileDropdown.tsx)
- [apps/web/modules/shell/user-dropdown/UserDropdown.test.tsx](apps/web/modules/shell/user-dropdown/UserDropdown.test.tsx)
- [apps/web/modules/shell/user-dropdown/UserDropdown.tsx](apps/web/modules/shell/user-dropdown/UserDropdown.tsx)
- [apps/web/pages/_app.tsx](apps/web/pages/_app.tsx)
- [apps/web/pages/_document.tsx](apps/web/pages/_document.tsx)
- [apps/web/styles/globals.css](apps/web/styles/globals.css)
- [packages/prisma/migrations/20260109090244_seed_sidebar_tips_feature/migration.sql](packages/prisma/migrations/20260109090244_seed_sidebar_tips_feature/migration.sql)

</details>



The `apps/web` directory contains the primary Next.js application for Cal.diy. It serves as the main entry point for both the administrative dashboard (settings, event type management, availability) and the public-facing booking engine. The application is currently in a transitional state, utilizing both the Next.js **Pages Router** and the **App Router**.

## Architecture Overview

The web application acts as the orchestration layer, consuming logic from shared packages like `@calcom/features`, `@calcom/lib`, and `@calcom/trpc`. It handles authentication via NextAuth.js, internationalization (i18n), and provides the responsive UI for scheduling.

### High-Level Component Relationship
The following diagram illustrates how the web application bridges user requests to the underlying core logic.

**Web App Service Mapping**
```mermaid
graph TD
    User["User/Browser"] -- "HTTP Requests" --> NextJS["Next.js App (apps/web)"]
    
    subgraph "Routing Layers"
        NextJS --> AppRouter["App Router (app/*)"]
        NextJS --> PagesRouter["Pages Router (pages/*)"]
    end

    subgraph "UI Subsystems"
        AppRouter --> Shell["App Shell & Navigation"]
        PagesRouter --> PublicBooking["Public Booking Pages"]
        AppRouter --> Settings["User Settings & Onboarding"]
    end

    subgraph "Data & Logic"
        Shell --> tRPC["tRPC API (@calcom/trpc)"]
        PublicBooking --> Features["Core Logic (@calcom/features)"]
        Settings --> Prisma["Database (@calcom/prisma)"]
    end
```
Sources: [apps/web/app/layout.tsx:13-14](), [apps/web/app/layout.tsx:115-116]()

---

## Core Subsystems

### 1. App Shell, Providers & Routing
The application uses a complex provider tree to manage state, themes, and translations across both routing paradigms. 
- **Providers**: Centralized in `Providers` [apps/web/app/providers.tsx:21-40](), which wraps the application in `TrpcProvider`, `SessionProvider`, and `WebPushProvider`.
- **Layouts**: The `RootLayout` [apps/web/app/layout.tsx:96-171]() handles global concerns like fonts (`interFont`, `calFont`), CSP nonces, and SEO metadata.
- **Shell**: A consistent navigation experience is provided via the `Shell` component [apps/web/modules/shell/Shell.tsx:111-124](), which manages the `SideBarContainer`, `TopNavContainer`, and `DynamicModals` for authenticated users.

For details, see [App Shell, Providers & Routing](#8.1).

### 2. Public Booking Pages & User Profiles
These are the high-traffic, public-facing pages where guests book time with hosts.
- **Dynamic Routing**: Supports user-level and event-specific routes, often identified by the `isBookingPage` flag [apps/web/lib/app-providers-app-dir.tsx:98]().
- **Embed Support**: Logic in `getThemeProviderProps` and `getEmbedNamespace` [apps/web/lib/app-providers.tsx:63-67]() ensures that booking pages can be seamlessly embedded while maintaining the parent site's theme or a specific `embedNamespace`.
- **Global Styles**: Custom selection colors and desktop-app specific CSS are defined in `globals.css` [apps/web/styles/globals.css:7-43]().

For details, see [Public Booking Pages & User Profiles](#8.2).

### 3. Settings, Onboarding & User Account
This subsystem handles the "back-office" functionality for users to configure their scheduling preferences.
- **Onboarding**: Uses hooks like `useRedirectToOnboardingIfNeeded` [apps/web/modules/shell/Shell.tsx:114]() within the shell to guide new users.
- **Management**: Detailed interfaces for managing Apps via `AppsLayout` [apps/web/components/apps/layouts/AppsLayout.tsx:17-40](), which handles empty states for both admins and regular users.
- **Theme Persistence**: `CalcomThemeProvider` [apps/web/lib/app-providers.tsx:134-159]() manages `storageKey` generation to prevent theme flickering across different settings and booking pages.

For details, see [Settings, Onboarding & User Account](#8.3).

---

## Technical Stack & Entry Points

The application's behavior is defined by several key configuration files and entry points:

| Feature | Code Entity / Path | Role |
| :--- | :--- | :--- |
| **Main Entry (App)** | `apps/web/app/layout.tsx` | Root layout for App Router [apps/web/app/layout.tsx:96]() |
| **Main Entry (Pages)** | `apps/web/pages/_app.tsx` | Legacy entry for Pages Router [apps/web/pages/_app.tsx:14]() |
| **Global Providers** | `AppProviders` | Logic for theme and feature flags [apps/web/lib/app-providers-app-dir.tsx:96]() |
| **Theme Management** | `CalcomThemeProvider` | Handles system/dark/light modes and embed themes [apps/web/lib/app-providers.tsx:134]() |
| **Internationalization** | `AppRouterI18nProvider` | Client-side translation provider [apps/web/app/layout.tsx:164]() |
| **Styles** | `apps/web/styles/globals.css` | Tailwind CSS v4 entry point [apps/web/styles/globals.css:1]() |

### Code Entity Association
This diagram bridges the visual browser experience to the underlying code structures in `apps/web`.

**Code Entity Association**
```mermaid
graph LR
    subgraph "Browser Space"
        URL["/[user]/[event-type]"]
        Theme["Dark/Light Mode"]
        Dialog["Timezone/Modal"]
    end

    subgraph "Code Space (apps/web)"
        URL --> PageWrapper["PageWrapperAppDir.tsx"]
        PageWrapper --> Providers["app/providers.tsx"]
        Theme --> CTP["CalcomThemeProvider"]
        CTP --> NT["next-themes"]
        Dialog --> Shell["Shell.tsx"]
        Shell --> DM["DynamicModals.tsx"]
    end
```
Sources: [apps/web/lib/app-providers.tsx:134-159](), [apps/web/components/PageWrapperAppDir.tsx:14-38](), [apps/web/modules/shell/Shell.tsx:41-42]()

---

## Navigation to Child Pages

- **[App Shell, Providers & Routing](#8.1)**: Deep dive into the `app/` directory, tRPC setup, and navigation components.
- **[Public Booking Pages & User Profiles](#8.2)**: Technical details on slot selection, rescheduling, and public profile rendering.
- **[Settings, Onboarding & User Account](#8.3)**: Implementation of the settings dashboard, availability management, and onboarding steps.

Sources: [apps/web/app/layout.tsx:1-171](), [apps/web/lib/app-providers.tsx:1-175](), [apps/web/modules/shell/Shell.tsx:1-124]()

---

# Page: App Shell, Providers & Routing

# App Shell, Providers & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cron-monthlyDigestEmail.yml](.github/workflows/cron-monthlyDigestEmail.yml)
- [apps/api/v2/src/instrument.ts](apps/api/v2/src/instrument.ts)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/app/(booking-page-wrapper)/layout.tsx](apps/web/app/(booking-page-wrapper)/layout.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/loading.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/loading.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/page.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/page.tsx)
- [apps/web/app/(use-page-wrapper)/apps/(homepage)/skeleton.tsx](apps/web/app/(use-page-wrapper)/apps/(homepage)/skeleton.tsx)
- [apps/web/app/(use-page-wrapper)/layout.tsx](apps/web/app/(use-page-wrapper)/layout.tsx)
- [apps/web/app/_trpc/trpc-provider.tsx](apps/web/app/_trpc/trpc-provider.tsx)
- [apps/web/app/error.tsx](apps/web/app/error.tsx)
- [apps/web/app/global-error.tsx](apps/web/app/global-error.tsx)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/app/not-found.tsx](apps/web/app/not-found.tsx)
- [apps/web/app/notFoundClient.tsx](apps/web/app/notFoundClient.tsx)
- [apps/web/app/providers.tsx](apps/web/app/providers.tsx)
- [apps/web/components/I18nLanguageHandler.tsx](apps/web/components/I18nLanguageHandler.tsx)
- [apps/web/components/PageWrapper.tsx](apps/web/components/PageWrapper.tsx)
- [apps/web/components/PageWrapperAppDir.tsx](apps/web/components/PageWrapperAppDir.tsx)
- [apps/web/components/apps/layouts/AppsLayout.tsx](apps/web/components/apps/layouts/AppsLayout.tsx)
- [apps/web/components/error/error-page.tsx](apps/web/components/error/error-page.tsx)
- [apps/web/lib/app-providers-app-dir.tsx](apps/web/lib/app-providers-app-dir.tsx)
- [apps/web/lib/app-providers.tsx](apps/web/lib/app-providers.tsx)
- [apps/web/lib/hooks/useIsThemeSupported.ts](apps/web/lib/hooks/useIsThemeSupported.ts)
- [apps/web/modules/apps/apps-view.tsx](apps/web/modules/apps/apps-view.tsx)
- [apps/web/modules/auth/setup-view.tsx](apps/web/modules/auth/setup-view.tsx)
- [apps/web/modules/bookings/components/BookingsCsvDownload.tsx](apps/web/modules/bookings/components/BookingsCsvDownload.tsx)
- [apps/web/modules/shell/Shell.tsx](apps/web/modules/shell/Shell.tsx)
- [apps/web/modules/shell/SideBar.tsx](apps/web/modules/shell/SideBar.tsx)
- [apps/web/modules/shell/user-dropdown/ProfileDropdown.tsx](apps/web/modules/shell/user-dropdown/ProfileDropdown.tsx)
- [apps/web/modules/shell/user-dropdown/UserDropdown.test.tsx](apps/web/modules/shell/user-dropdown/UserDropdown.test.tsx)
- [apps/web/modules/shell/user-dropdown/UserDropdown.tsx](apps/web/modules/shell/user-dropdown/UserDropdown.tsx)
- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/pages/_app.tsx](apps/web/pages/_app.tsx)
- [apps/web/pages/_document.tsx](apps/web/pages/_document.tsx)
- [apps/web/pages/_error.tsx](apps/web/pages/_error.tsx)
- [apps/web/pages/api/trpc/appsRouter/[trpc].ts](apps/web/pages/api/trpc/appsRouter/[trpc].ts)
- [apps/web/playwright/app-list-card.e2e.ts](apps/web/playwright/app-list-card.e2e.ts)
- [apps/web/playwright/app-router-not-found.e2e.ts](apps/web/playwright/app-router-not-found.e2e.ts)
- [apps/web/styles/globals.css](apps/web/styles/globals.css)
- [packages/emails/src/templates/MonthlyDigestEmail.tsx](packages/emails/src/templates/MonthlyDigestEmail.tsx)
- [packages/emails/templates/monthly-digest-email.ts](packages/emails/templates/monthly-digest-email.ts)
- [packages/features/feature-opt-in/config.ts](packages/features/feature-opt-in/config.ts)
- [packages/features/feature-opt-in/services/FeatureOptInService.integration-test.ts](packages/features/feature-opt-in/services/FeatureOptInService.integration-test.ts)
- [packages/features/feature-opt-in/services/FeatureOptInService.test.ts](packages/features/feature-opt-in/services/FeatureOptInService.test.ts)
- [packages/features/feature-opt-in/services/FeatureOptInService.ts](packages/features/feature-opt-in/services/FeatureOptInService.ts)
- [packages/features/feature-opt-in/services/IFeatureOptInService.ts](packages/features/feature-opt-in/services/IFeatureOptInService.ts)
- [packages/features/feature-opt-in/types.ts](packages/features/feature-opt-in/types.ts)
- [packages/lib/redactError.ts](packages/lib/redactError.ts)
- [packages/prisma/migrations/20230828175052_/migration.sql](packages/prisma/migrations/20230828175052_/migration.sql)
- [packages/prisma/migrations/20260109090244_seed_sidebar_tips_feature/migration.sql](packages/prisma/migrations/20260109090244_seed_sidebar_tips_feature/migration.sql)
- [packages/prisma/package.json](packages/prisma/package.json)
- [packages/prisma/run-enum-generator.js](packages/prisma/run-enum-generator.js)
- [packages/trpc/react/shared.ts](packages/trpc/react/shared.ts)
- [packages/trpc/react/trpc.ts](packages/trpc/react/trpc.ts)
- [packages/trpc/server/routers/viewer/_router.tsx](packages/trpc/server/routers/viewer/_router.tsx)

</details>



This section covers the foundational architecture of the Cal.diy web application, focusing on the transition from the Next.js Pages Router to the App Router, the global provider hierarchy, and the mechanisms for routing, theming, and internationalization.

## Next.js Architecture & Directory Structure

Cal.diy is currently in a hybrid state, migrating from the `pages/` directory to the `app/` directory. The `app/` directory is the primary focus for new features, while `pages/` remains for legacy routes like `/router` [apps/web/lib/app-providers.tsx:2-8]().

### Root Layout and Entry Points
The application entry point in the App Router is `apps/web/app/layout.tsx`. This file defines the HTML structure, global fonts (Inter and Cal Sans), and metadata [apps/web/app/layout.tsx:17-79](). It also handles initial server-side logic for locale detection and embed state [apps/web/app/layout.tsx:81-94]().

In the legacy Pages Router, `apps/web/pages/_document.tsx` and `apps/web/pages/_app.tsx` serve as the entry points, handling similar logic for theme application and locale injection into the window object [apps/web/pages/_document.tsx:13-67]().

### App Router vs. Pages Router Comparison

| Feature | App Router Implementation | Pages Router Implementation |
| :--- | :--- | :--- |
| **Root Entry** | `app/layout.tsx` | `pages/_app.tsx` |
| **Providers** | `app/providers.tsx` | `lib/app-providers.tsx` |
| **Wrappers** | `components/PageWrapperAppDir.tsx` | `components/PageWrapper.tsx` |
| **Metadata** | `export const metadata` | `next-seo` / `DefaultSeo` |

**Sources:** [apps/web/app/layout.tsx:96-171](), [apps/web/pages/_app.tsx:14-27](), [apps/web/lib/app-providers.tsx:1-8]().

## Provider Hierarchy & Data Flow

The application wraps the component tree in a series of providers that manage global state, authentication, and API communication.

### Provider Stack (App Router)
The `Providers` component in `apps/web/app/providers.tsx` aggregates essential client-side contexts:
1.  **GeoProvider**: Handles country-specific logic [apps/web/app/providers.tsx:25]().
2.  **SessionProvider**: Manages NextAuth.js sessions [apps/web/app/providers.tsx:26]().
3.  **TrpcProvider**: Initializes the tRPC client for API communication [apps/web/app/providers.tsx:27]().
4.  **ToastProvider**: Provides UI feedback notifications [apps/web/app/providers.tsx:28]().
5.  **WebPushProvider**: Handles browser push notifications [apps/web/app/providers.tsx:32]().

### tRPC Setup
The tRPC provider is configured via `trpc.withTRPC` in the Pages Router [apps/web/pages/_app.tsx:55]() and through a dedicated `TrpcProvider` in the App Router [apps/web/app/_trpc/trpc-provider.tsx:1-10](). The server-side router is defined in `packages/trpc/server/routers/viewer/_router.tsx`, which exposes sub-routers for bookings, event types, and user settings [packages/trpc/server/routers/viewer/_router.tsx:30-58]().

**App Shell Data Flow**
```mermaid
graph TD
    subgraph "Server Space (Next.js)"
        RootLayout["RootLayout (app/layout.tsx)"]
        LoadTranslations["loadTranslations"]
        GetLocale["getLocale"]
    end

    subgraph "Code Entity Space (Providers)"
        Providers["Providers (app/providers.tsx)"]
        TRPC["TrpcProvider"]
        Session["SessionProvider (NextAuth)"]
        I18n["AppRouterI18nProvider"]
        Theme["CalcomThemeProvider"]
    end

    RootLayout --> GetLocale
    RootLayout --> LoadTranslations
    RootLayout --> Providers
    Providers --> Session
    Providers --> TRPC
    Providers --> I18n
    I18n --> Theme
    Theme --> Children["Page Content"]
```
**Sources:** [apps/web/app/layout.tsx:102-167](), [apps/web/app/providers.tsx:21-39](), [packages/trpc/server/routers/viewer/_router.tsx:30-58]().

## Page Wrappers & Shell Navigation

Cal.diy uses "Page Wrappers" to apply consistent layouts (like the side navigation or booking page headers) without re-rendering the entire shell on every navigation.

### PageWrapper Components
-   **`PageWrapperAppDir`**: Used in the App Router to wrap pages with common logic, including license checks and specific provider overrides [apps/web/app/not-found.tsx:28]().
-   **`PageWrapper` (Legacy)**: Used in the Pages Router, integrating `next-seo` for metadata and handling legacy layout functions [apps/web/components/PageWrapper.tsx:44-110]().

### Shell Navigation
The main application shell (`Shell.tsx`) provides the navigation sidebar and top bar for authenticated users. It manages the visibility of navigation items based on user permissions and active feature flags. The `Shell` component wraps the content in a `KBarWrapper` for command-palette support [apps/web/modules/shell/Shell.tsx:92-100]() and handles redirects if the user is unauthenticated [apps/web/modules/shell/Shell.tsx:111-115]().

**Sources:** [apps/web/components/PageWrapperAppDir.tsx:1-20](), [apps/web/components/PageWrapper.tsx:44-60](), [apps/web/modules/shell/Shell.tsx:30-60]().

## Internationalization (i18n)

The i18n system ensures that the UI is translated and the text direction (LTR/RTL) is correctly applied.

1.  **Detection**: The locale is detected on the server using `getLocale`, which checks cookies and request headers [apps/web/app/layout.tsx:85]().
2.  **Loading**: Translations are loaded via `loadTranslations` for the required namespace (usually `common`) [apps/web/app/layout.tsx:105]().
3.  **Provider**: The `AppRouterI18nProvider` injects the translations into the client-side context [apps/web/app/layout.tsx:164-166]().
4.  **Direction**: The `dir` function from `i18next` determines if the layout should be `ltr` or `rtl` based on the locale [apps/web/app/layout.tsx:86]().

**Sources:** [apps/web/app/layout.tsx:1-5](), [apps/web/app/layout.tsx:81-94](), [apps/web/components/I18nLanguageHandler.tsx:1-15]().

## Theme Support & Embeds

Cal.diy supports light, dark, and system themes, with special handling for embedded booking pages.

### CalcomThemeProvider
The `CalcomThemeProvider` (implemented for both App and Pages routers) manages theme persistence using `next-themes`. A critical feature is the `storageKey` generation via `getThemeProviderProps`, which prevents "theme flickering" when multiple Cal.diy pages or embeds with different themes are open in the same browser [apps/web/lib/app-providers.tsx:161-172]().

### Embed Handling
When the application is rendered inside an iframe (Embed Mode), specific styles are applied:
-   The background is set to `transparent` [apps/web/app/layout.tsx:137]().
-   Visibility is set to `hidden` until the parent container initializes the iframe height and theme [apps/web/app/layout.tsx:142-145]().
-   `color-scheme` is controlled via the `x-embedColorScheme` header or `ui.color-scheme` query parameter [apps/web/app/layout.tsx:84](), [apps/web/pages/_document.tsx:31]().

**Theming and Layout Logic**
```mermaid
graph TD
    subgraph "Logic Entities"
        GTP["getThemeProviderProps (lib/getThemeProviderProps.ts)"]
        GEN["getEmbedNamespace (lib/app-providers.tsx)"]
        IT["useIsThemeSupported (lib/hooks/useIsThemeSupported.ts)"]
    end

    subgraph "Styles & Configuration"
        GlobalCSS["globals.css (apps/web/styles/globals.css)"]
        Tokens["tokens.css"]
        Tailwind["tailwindcss"]
    end

    GTP -->|calculates| StorageKey["storageKey (localStorage)"]
    GEN -->|detects| EmbedMode["isEmbedMode"]
    EmbedMode --> GTP
    IT --> CalcomThemeProvider["CalcomThemeProvider (lib/app-providers.tsx)"]
    CalcomThemeProvider --> GTP
    GlobalCSS -->|imports| Tokens
```
**Sources:** [apps/web/lib/app-providers.tsx:134-159](), [apps/web/styles/globals.css:1-5](), [apps/web/app/layout.tsx:135-150]().

## Error Handling & Global Pages

The application defines custom handlers for various error states to maintain a consistent user experience.

-   **404 Not Found**: Handled by `apps/web/app/not-found.tsx`, which uses a client-side `NotFound` component to provide a helpful redirect or message [apps/web/app/not-found.tsx:22-31]().
-   **500/General Errors**: `apps/web/app/error.tsx` acts as a React Error Boundary for the `app/` directory, while `apps/web/pages/_error.tsx` handles legacy router errors [apps/web/pages/_error.tsx:32-45]().
-   **Global Error**: `apps/web/app/global-error.tsx` is the last resort for errors that occur within the root layout itself. It resets the state and provides a fallback UI [apps/web/app/global-error.tsx:15-30]().

**Sources:** [apps/web/app/not-found.tsx:1-33](), [apps/web/pages/_error.tsx:51-112](), [apps/web/app/error.tsx:1-10](), [apps/web/app/global-error.tsx:5-32]().

---

# Page: Public Booking Pages & User Profiles

# Public Booking Pages & User Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/link/__tests__/route.test.ts](apps/web/app/api/link/__tests__/route.test.ts)
- [apps/web/app/api/link/route.ts](apps/web/app/api/link/route.ts)
- [apps/web/app/api/verify-booking-token/__tests__/route.test.ts](apps/web/app/api/verify-booking-token/__tests__/route.test.ts)
- [apps/web/app/api/verify-booking-token/route.ts](apps/web/app/api/verify-booking-token/route.ts)
- [apps/web/components/error/BookingPageErrorBoundary.tsx](apps/web/components/error/BookingPageErrorBoundary.tsx)
- [apps/web/lib/d/[link]/[slug]/getServerSideProps.tsx](apps/web/lib/d/[link]/[slug]/getServerSideProps.tsx)
- [apps/web/lib/reschedule/[uid]/getServerSideProps.ts](apps/web/lib/reschedule/[uid]/getServerSideProps.ts)
- [apps/web/modules/d/[link]/d-type-view.tsx](apps/web/modules/d/[link]/d-type-view.tsx)
- [apps/web/modules/users/views/users-public-view.tsx](apps/web/modules/users/views/users-public-view.tsx)
- [apps/web/modules/users/views/users-type-public-view.tsx](apps/web/modules/users/views/users-type-public-view.tsx)
- [apps/web/server/lib/[user]/[type]/getServerSideProps.ts](apps/web/server/lib/[user]/[type]/getServerSideProps.ts)
- [apps/web/server/lib/[user]/getServerSideProps.ts](apps/web/server/lib/[user]/getServerSideProps.ts)
- [packages/app-store/_utils/getAppActor.ts](packages/app-store/_utils/getAppActor.ts)
- [packages/emails/src/templates/OrganizerRequestEmail.tsx](packages/emails/src/templates/OrganizerRequestEmail.tsx)
- [packages/embeds/embed-core/src/FloatingButton/FloatingButton.ts](packages/embeds/embed-core/src/FloatingButton/FloatingButton.ts)
- [packages/features/bookings/lib/get-booking.ts](packages/features/bookings/lib/get-booking.ts)
- [packages/lib/dayjs/index.ts](packages/lib/dayjs/index.ts)
- [packages/lib/getBooking.tsx](packages/lib/getBooking.tsx)
- [packages/lib/server/checkCfTurnstileToken.ts](packages/lib/server/checkCfTurnstileToken.ts)
- [packages/trpc/server/routers/publicViewer/event.schema.ts](packages/trpc/server/routers/publicViewer/event.schema.ts)
- [packages/trpc/server/routers/viewer/calVideo/getMeetingInformation.handler.ts](packages/trpc/server/routers/viewer/calVideo/getMeetingInformation.handler.ts)

</details>



This page details the implementation of the public-facing booking infrastructure in Cal.com. It covers how user and team profiles are rendered, the logic behind event-specific booking pages, the rescheduling flow, and the security measures integrated into these public entry points.

## Overview of Public Routing

Public booking pages are primarily served via Next.js dynamic routes in `apps/web`. These pages rely heavily on `getServerSideProps` (GSSP) to pre-fetch critical data, handle organization-level redirects, and validate booking state (e.g., for rescheduling).

| Route Pattern | Description | GSSP Logic |
| :--- | :--- | :--- |
| `/[user]` | User Public Profile (Event List) | [apps/web/server/lib/[user]/getServerSideProps.ts:78-181]() |
| `/[user]/[type]` | Individual User Event Booking | [apps/web/server/lib/[user]/[type]/getServerSideProps.ts:212-320]() |
| `/team/[slug]/[type]` | Team Event Booking | [apps/web/lib/team/[slug]/[type]/getServerSideProps.tsx:21-184]() |
| `/d/[link]/[slug]` | Hashed/Private Booking Links | [apps/web/lib/d/[link]/[slug]/getServerSideProps.tsx:22-152]() |
| `/reschedule/[uid]` | Reschedule Entry Point | [apps/web/lib/reschedule/[uid]/getServerSideProps.ts:24-208]() |

### Organization Redirect Logic
All public routes utilize `handleOrgRedirect` to ensure that if a user or team belongs to a specific organization (subdomain), the request is redirected to the correct canonical URL [apps/web/server/lib/[user]/getServerSideProps.ts:85-95]().

Sources: [apps/web/server/lib/[user]/getServerSideProps.ts](), [apps/web/lib/d/[link]/[slug]/getServerSideProps.tsx:70-87]().

## User Profiles & Event Listings

The `/[user]` route displays a user's public profile, including their bio, avatar, and a list of active public event types.

### Data Fetching and Transformation
1.  **User Resolution**: The `getUsersInOrgContext` function is used to fetch the user's data within the current organization context [apps/web/server/lib/[user]/getServerSideProps.ts:97-100]().
2.  **Branding**: `getBrandingForUser` calculates theme preferences and brand colors [apps/web/server/lib/[user]/getServerSideProps.ts:135]().
3.  **Bio Sanitization**: Markdown bios are converted to safe HTML using `markdownToSafeHTML` [apps/web/server/lib/[user]/getServerSideProps.ts:182]().
4.  **Single Event Redirect**: If a user has exactly one public event type, the system automatically redirects the visitor to that specific event's booking page [apps/web/server/lib/[user]/getServerSideProps.ts:167-180]().

### UI Implementation
The `UserPage` component in `apps/web/modules/users/views/users-public-view.tsx` renders the profile. It uses `UserAvatar` and `OrgBanner` for visual identity and maps through `eventTypes` to display clickable links [apps/web/modules/users/views/users-public-view.tsx:73-112]().

**Profile Rendering Flow:**
```mermaid
graph TD
    subgraph "getServerSideProps (apps/web/server/lib/[user]/getServerSideProps.ts)"
        A["getServerSideProps"] --> B["getUsersInOrgContext"]
        B --> C["getEventTypesPublic(userId)"]
        C --> D["getBrandingForUser"]
        D --> E["markdownToSafeHTML(bio)"]
    end
    E --> F["UserPage Component (apps/web/modules/users/views/users-public-view.tsx)"]
    F --> G["UserAvatar"]
    F --> H["EventTypeDescription"]
    F --> I["Link to /[user]/[type]"]
```
Sources: [apps/web/server/lib/[user]/getServerSideProps.ts](), [apps/web/modules/users/views/users-public-view.tsx]().

## Booking Page Implementation

The booking page (`/[user]/[type]`) is the core interface where guests select slots and provide information.

### Event Resolution
The `EventRepository.getPublicEvent` function is the primary data fetcher for these pages. It resolves event metadata, including durations, custom fields, and host information [apps/web/server/lib/[user]/[type]/getServerSideProps.ts:152-160]().

### The Booker Wrapper
The frontend uses `BookerWebWrapper` (aliased as `Booker`), which encapsulates the complex state machine of the booking process, including slot selection and form submission [apps/web/modules/users/views/users-type-public-view.tsx:33-50]().

### Dynamic Group Booking
When multiple usernames are provided in the URL (e.g., `/user1+user2`), the GSSP logic detects a "dynamic group" and redirects to a specialized dynamic booking flow [apps/web/server/lib/[user]/getServerSideProps.ts:105-119]().

Sources: [apps/web/server/lib/[user]/[type]/getServerSideProps.ts](), [apps/web/modules/users/views/users-type-public-view.tsx](), [apps/web/modules/d/[link]/d-type-view.tsx]().

## Reschedule Flow

Rescheduling is handled by a dedicated entry point that validates the booking's eligibility before redirecting to the booking page with a `rescheduleUid`.

### Validation Logic
The `determineReschedulePreventionRedirect` function checks several criteria:
-   **Status**: If the booking is cancelled and `allowReschedulingCancelledBookings` is false [apps/web/lib/reschedule/[uid]/getServerSideProps.ts:123-143]().
-   **Notice Period**: Checks `minimumRescheduleNotice` against the current time [packages/features/bookings/lib/get-booking.ts:68]().
-   **Settings**: Whether `disableRescheduling` is toggled on the event type [packages/features/bookings/lib/get-booking.ts:67]().

### Seated Events
For seated events, the system must distinguish between rescheduling the entire booking (host) and rescheduling a single seat (attendee). This is resolved using `maybeGetBookingUidFromSeat`, which translates a `seatReferenceUid` into the parent `bookingUid` [apps/web/lib/reschedule/[uid]/getServerSideProps.ts:38-42]().

**Reschedule Resolution Flow:**
```mermaid
sequenceDiagram
    participant Guest
    participant ReschedulePage as "apps/web/lib/reschedule/[uid]/getServerSideProps.ts"
    participant DB as "Prisma Client"
    participant Booker as "apps/web/modules/users/views/users-type-public-view.tsx"

    Guest->>ReschedulePage: Access /reschedule/[uid]
    ReschedulePage->>DB: prisma.booking.findUnique
    DB-->>ReschedulePage: Booking Data + EventType Settings
    ReschedulePage->>ReschedulePage: determineReschedulePreventionRedirect()
    Note over ReschedulePage: Validates status, notice, and seat UID
    ReschedulePage->>Booker: Redirect with ?rescheduleUid=[uid]
    Booker->>DB: getBookingForReschedule(uid)
```
Sources: [apps/web/lib/reschedule/[uid]/getServerSideProps.ts](), [packages/features/bookings/lib/get-booking.ts:126-233]().

## Direct Booking Actions (Magic Links)

Cal.com supports direct actions via tokens for confirming or rejecting bookings without requiring a full login session.

### Verify Booking Token
The route `apps/web/app/api/verify-booking-token/route.ts` handles one-time password (OTP) based confirmation.
-   **GET/POST**: Supports both methods. Rejections require `POST` to provide a reason [apps/web/app/api/verify-booking-token/route.ts:30-38]().
-   **Confirmation**: Uses `confirmHandler` from the tRPC router to execute the business logic [apps/web/app/api/verify-booking-token/route.ts:99-119]().

### Magic Links
The `/api/link` route handles encrypted tokens used in emails for quick actions [apps/web/app/api/link/route.ts:33-50](). It decrypts the token using `symmetricDecrypt` and calls `confirmHandler` [apps/web/app/api/link/route.ts:68-95]().

Sources: [apps/web/app/api/verify-booking-token/route.ts](), [apps/web/app/api/link/route.ts]().

## Security & Bot Detection

Public booking pages are protected against automated abuse using multiple layers.

### Cloudflare Turnstile
Cal.com integrates Cloudflare Turnstile for non-intrusive bot detection. Server-side verification validates the token provided by the client during the booking request.

### Bot Detection & Monitoring
-   **Rate Limiting**: Integrated via `checkRateLimitAndThrowError` to prevent brute-force slot discovery.
-   **Sentry Monitoring**: Public pages are instrumented with Sentry. Tags like `errorSource` (client/server/edge) are added to distinguish where failures occur in the distributed Next.js environment.

Sources: [packages/lib/server/checkCfTurnstileToken.ts]().

## Hashed Links (Private Booking)

Hashed links allow users to share a single-use or private booking URL that does not reveal their public username or event slug structure.

1.  **Validation**: `HashedLinkService.validate(link)` checks if the link exists and is not expired [apps/web/lib/d/[link]/[slug]/getServerSideProps.tsx:38-44]().
2.  **Redirection Masking**: To maintain privacy, if a hashed link requires an organization redirect, the system ensures the resulting URL still uses the `/d/[link]` prefix rather than exposing the real `/[user]/[type]` path [apps/web/lib/d/[link]/[slug]/getServerSideProps.tsx:70-87]().

Sources: [apps/web/lib/d/[link]/[slug]/getServerSideProps.tsx]().

---

# Page: Settings, Onboarding & User Account

# Settings, Onboarding & User Account

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/(main-nav)/availability/actions.ts](apps/web/app/(use-page-wrapper)/(main-nav)/availability/actions.ts)
- [apps/web/app/(use-page-wrapper)/(main-nav)/availability/loading.tsx](apps/web/app/(use-page-wrapper)/(main-nav)/availability/loading.tsx)
- [apps/web/app/(use-page-wrapper)/(main-nav)/availability/page.tsx](apps/web/app/(use-page-wrapper)/(main-nav)/availability/page.tsx)
- [apps/web/app/(use-page-wrapper)/(main-nav)/availability/skeleton.tsx](apps/web/app/(use-page-wrapper)/(main-nav)/availability/skeleton.tsx)
- [apps/web/app/(use-page-wrapper)/(main-nav)/bookings/[status]/page.tsx](apps/web/app/(use-page-wrapper)/(main-nav)/bookings/[status]/page.tsx)
- [apps/web/app/(use-page-wrapper)/getting-started/[[...step]]/page.tsx](apps/web/app/(use-page-wrapper)/getting-started/[[...step]]/page.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(admin-layout)/AdminLayoutAppDirClient.tsx](apps/web/app/(use-page-wrapper)/settings/(admin-layout)/AdminLayoutAppDirClient.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(admin-layout)/layout.tsx](apps/web/app/(use-page-wrapper)/settings/(admin-layout)/layout.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx](apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/layout.tsx](apps/web/app/(use-page-wrapper)/settings/(settings-layout)/layout.tsx)
- [apps/web/components/getting-started/components/AppConnectionItem.tsx](apps/web/components/getting-started/components/AppConnectionItem.tsx)
- [apps/web/components/getting-started/steps-views/ConnectCalendars.tsx](apps/web/components/getting-started/steps-views/ConnectCalendars.tsx)
- [apps/web/components/getting-started/steps-views/ConnectedVideoStep.tsx](apps/web/components/getting-started/steps-views/ConnectedVideoStep.tsx)
- [apps/web/components/getting-started/steps-views/SetupAvailability.tsx](apps/web/components/getting-started/steps-views/SetupAvailability.tsx)
- [apps/web/components/getting-started/steps-views/UserProfile.tsx](apps/web/components/getting-started/steps-views/UserProfile.tsx)
- [apps/web/components/getting-started/steps-views/UserSettings.tsx](apps/web/components/getting-started/steps-views/UserSettings.tsx)
- [apps/web/modules/auth/login-view.tsx](apps/web/modules/auth/login-view.tsx)
- [apps/web/modules/availability/[schedule]/schedule-view.tsx](apps/web/modules/availability/[schedule]/schedule-view.tsx)
- [apps/web/modules/availability/availability-view.tsx](apps/web/modules/availability/availability-view.tsx)
- [apps/web/modules/bookings/components/AvailableTimesHeader.tsx](apps/web/modules/bookings/components/AvailableTimesHeader.tsx)
- [apps/web/modules/bookings/components/BookingListContainer.tsx](apps/web/modules/bookings/components/BookingListContainer.tsx)
- [apps/web/modules/bookings/components/__mocks__/Header.tsx](apps/web/modules/bookings/components/__mocks__/Header.tsx)
- [apps/web/modules/bookings/components/__mocks__/Section.tsx](apps/web/modules/bookings/components/__mocks__/Section.tsx)
- [apps/web/modules/bookings/components/event-meta/Details.tsx](apps/web/modules/bookings/components/event-meta/Details.tsx)
- [apps/web/modules/bookings/components/event-meta/Duration.tsx](apps/web/modules/bookings/components/event-meta/Duration.tsx)
- [apps/web/modules/bookings/hooks/useActiveFiltersValidator.test.ts](apps/web/modules/bookings/hooks/useActiveFiltersValidator.test.ts)
- [apps/web/modules/bookings/hooks/useActiveFiltersValidator.ts](apps/web/modules/bookings/hooks/useActiveFiltersValidator.ts)
- [apps/web/modules/bookings/store/bookingDetailsSheetStore.tsx](apps/web/modules/bookings/store/bookingDetailsSheetStore.tsx)
- [apps/web/modules/bookings/views/bookings-view.tsx](apps/web/modules/bookings/views/bookings-view.tsx)
- [apps/web/modules/event-types/components/tabs/setup/EventSetupTab.tsx](apps/web/modules/event-types/components/tabs/setup/EventSetupTab.tsx)
- [apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx](apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx)
- [apps/web/modules/onboarding/getting-started/onboarding-view.tsx](apps/web/modules/onboarding/getting-started/onboarding-view.tsx)
- [apps/web/modules/onboarding/hooks/useSubmitPersonalOnboarding.ts](apps/web/modules/onboarding/hooks/useSubmitPersonalOnboarding.ts)
- [apps/web/modules/onboarding/personal/calendar/personal-calendar-view.tsx](apps/web/modules/onboarding/personal/calendar/personal-calendar-view.tsx)
- [apps/web/modules/settings/my-account/components/CompanyEmailOrganizationBanner.tsx](apps/web/modules/settings/my-account/components/CompanyEmailOrganizationBanner.tsx)
- [apps/web/modules/settings/my-account/components/MailIcon.tsx](apps/web/modules/settings/my-account/components/MailIcon.tsx)
- [apps/web/modules/settings/my-account/profile-view.tsx](apps/web/modules/settings/my-account/profile-view.tsx)
- [apps/web/modules/signup-view.tsx](apps/web/modules/signup-view.tsx)
- [apps/web/playwright/ab-tests-redirect.e2e.ts](apps/web/playwright/ab-tests-redirect.e2e.ts)
- [apps/web/playwright/hide-duration-selector.e2e.ts](apps/web/playwright/hide-duration-selector.e2e.ts)
- [apps/web/playwright/onboarding.e2e.ts](apps/web/playwright/onboarding.e2e.ts)
- [apps/web/playwright/signup.e2e.ts](apps/web/playwright/signup.e2e.ts)
- [apps/web/public/google-icon-colored.svg](apps/web/public/google-icon-colored.svg)
- [packages/app-store/stripepayment/lib/utils.ts](packages/app-store/stripepayment/lib/utils.ts)
- [packages/app-store/zapier/api/subscriptions/listOOOEntries.ts](packages/app-store/zapier/api/subscriptions/listOOOEntries.ts)
- [packages/features/availability/components/SkeletonLoader.tsx](packages/features/availability/components/SkeletonLoader.tsx)
- [packages/features/data-table/index.ts](packages/features/data-table/index.ts)
- [packages/features/flags/hooks/useIsFeatureEnabledForTeam.ts](packages/features/flags/hooks/useIsFeatureEnabledForTeam.ts)
- [packages/features/schedules/lib/slots.test.ts](packages/features/schedules/lib/slots.test.ts)
- [packages/features/schedules/lib/slots.ts](packages/features/schedules/lib/slots.ts)
- [packages/lib/dayjs/timeZone.schema.ts](packages/lib/dayjs/timeZone.schema.ts)
- [packages/prisma/migrations/20260213000000_enable_onboarding_v3_globally/migration.sql](packages/prisma/migrations/20260213000000_enable_onboarding_v3_globally/migration.sql)
- [packages/trpc/server/routers/loggedInViewer/_router.tsx](packages/trpc/server/routers/loggedInViewer/_router.tsx)
- [packages/trpc/server/routers/viewer/admin/_router.ts](packages/trpc/server/routers/viewer/admin/_router.ts)
- [packages/trpc/server/routers/viewer/availability/schedule/_router.tsx](packages/trpc/server/routers/viewer/availability/schedule/_router.tsx)
- [packages/trpc/server/routers/viewer/availability/schedule/bulkUpdateDefaultAvailability.handler.ts](packages/trpc/server/routers/viewer/availability/schedule/bulkUpdateDefaultAvailability.handler.ts)
- [packages/trpc/server/routers/viewer/availability/schedule/bulkUpdateDefaultAvailability.schema.ts](packages/trpc/server/routers/viewer/availability/schedule/bulkUpdateDefaultAvailability.schema.ts)
- [packages/trpc/server/routers/viewer/availability/schedule/create.schema.ts](packages/trpc/server/routers/viewer/availability/schedule/create.schema.ts)
- [packages/trpc/server/routers/viewer/availability/schedule/update.schema.ts](packages/trpc/server/routers/viewer/availability/schedule/update.schema.ts)

</details>



This section details the implementation of user-facing configuration interfaces, the multi-step onboarding sequences, and the core authentication views (Signup/Login) within the Cal.diy web application.

## Settings Infrastructure

The settings area is built around a unified layout that provides consistent navigation across account, security, developer, and organization configurations.

### Settings Layout & Navigation
The `SettingsLayoutAppDirClient` serves as the primary navigation wrapper for all settings pages. It defines a structured set of tabs categorized into logical sections:
*   **My Account**: Profile, General, Calendars, Conferencing, Appearance, and Out of Office [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx:39-82]().
*   **Security**: Password and Two-Factor Authentication [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx:83-99]().
*   **Developer**: Webhooks, OAuth Clients, and API Keys [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx:100-129]().
*   **Admin**: System-wide feature flags and license management (restricted to users with `ADMIN` or `OWNER` roles) [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx:189-211]().

The layout is protected by `getServerSession` in the parent `layout.tsx`, which redirects unauthenticated users to `/auth/login` [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/layout.tsx:9-13]().

### User Profile Management
The `ProfileView` component handles the core user identity data. It utilizes `react-hook-form` with `zod` validation to manage updates to:
*   **Identity**: Username availability checks via `UsernameAvailabilityField`, display name, and bio [apps/web/modules/settings/my-account/profile-view.tsx:30-30](), [apps/web/modules/settings/my-account/profile-view.tsx:56-63]().
*   **Avatars**: Integration with `ImageUploader` for profile pictures [apps/web/modules/settings/my-account/profile-view.tsx:23-23]().
*   **Email Management**: Support for primary and secondary email addresses, including verification flows via `addSecondaryEmail` and `resendVerifyEmail` tRPC mutations [apps/web/modules/settings/my-account/profile-view.tsx:112-124]().
*   **Account Deletion**: Managed via `deleteMe` mutation, supporting both password and password-less (OAuth) account deletion flows [apps/web/modules/settings/my-account/profile-view.tsx:169-176]().

**Sources:**
* [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx]()
* [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/layout.tsx]()
* [apps/web/modules/settings/my-account/profile-view.tsx]()

---

## Availability & Schedule Management

Availability is managed through "Schedules," which are sets of rules defining when a user can be booked.

### Schedule List View
The `AvailabilityList` component displays all defined schedules for a user. Key features include:
*   **Default Schedule**: Users can toggle which schedule is the "Default" for new event types [apps/web/modules/availability/availability-view.tsx:150-150]().
*   **Bulk Updates**: When a default schedule is changed, the `BulkEditDefaultForEventsModal` allows users to apply this change across all existing event types via the `bulkUpdateToDefaultAvailability` mutation [apps/web/modules/availability/availability-view.tsx:80-81](), [apps/web/modules/availability/availability-view.tsx:163-174]().
*   **CRUD Operations**: Handled via `viewer.availability.schedule` tRPC router, including `delete`, `update`, and `duplicate` mutations [apps/web/modules/availability/availability-view.tsx:30-117]().

### Data Flow: Schedule Update
| Step | Component/Function | Action |
| :--- | :--- | :--- |
| 1 | `ScheduleListItem` | User triggers "Set as Default" or "Delete" |
| 2 | `trpc.viewer.availability.schedule.update` | Mutation sent to server to update Prisma `Schedule` model |
| 3 | `revalidateAvailabilityList` | Next.js Server Action called to purge cache [apps/web/modules/availability/availability-view.tsx:15-15]() |
| 4 | `utils.viewer.availability.list.invalidate` | Client-side tRPC cache invalidated to refresh UI [apps/web/modules/availability/availability-view.tsx:52-52]() |

**Sources:**
* [apps/web/modules/availability/availability-view.tsx]()
* [packages/trpc/server/routers/viewer/availability/schedule/_router.tsx]()

---

## Onboarding Flows

Cal.diy utilizes modular onboarding sequences to guide new users through account setup, primarily through the "Getting Started" flow.

### Onboarding Sequence (Getting Started)
The `OnboardingPage` in `apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx` manages a multi-step sequence defined by `BASE_STEPS` [apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx:28-34]():
1.  **User Settings**: Basic info and username setup [apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx:180-182]().
2.  **Connected Calendar**: Connecting Google, Outlook, or other calendar providers [apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx:183-185]().
3.  **Connected Video**: Setting up Cal Video (Daily.co), Zoom, or other meeting apps [apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx:187-189]().
4.  **Setup Availability**: Configuring the default schedule using the `Schedule` component [apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx:191-193](), [apps/web/components/getting-started/steps-views/SetupAvailability.tsx:73-73]().
5.  **User Profile**: Finalizing the public profile [apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx:194-194]().

### Onboarding V3 (Plan-Based)
The newer `OnboardingView` allows users to select between "Personal", "Team", or "Organization" plans [apps/web/modules/onboarding/getting-started/onboarding-view.tsx:94-119](). It uses a centralized store `useOnboardingStore` to manage state [apps/web/modules/onboarding/getting-started/onboarding-view.tsx:26-26]().

### Onboarding State Transition
Title: User Onboarding State Transition
```mermaid
sequenceDiagram
    participant U as User
    participant P as OnboardingPage (Next.js)
    participant T as tRPC (viewer.availability.schedule)

    U->>P: Access /getting-started
    P->>P: Render UserSettings
    U->>P: Connect Calendar
    P->>P: Render ConnectedCalendars
    U->>P: Set Schedule
    P->>T: create.mutateAsync({ name: "Default" })
    T-->>P: Success
    P->>P: goToNextStep("user-profile")
    U->>P: Complete Profile
    P->>P: Redirect to /event-types
```

**Sources:**
* [apps/web/modules/onboarding/getting-started/onboarding-view.tsx]()
* [apps/web/modules/getting-started/[[...step]]/onboarding-view.tsx]()
* [apps/web/components/getting-started/steps-views/SetupAvailability.tsx]()
* [apps/web/playwright/onboarding.e2e.ts]()

---

## Signup & Login

The authentication views manage user entry into the system, supporting both credentials and OAuth providers.

### Signup Flow
The `Signup` component handles new account creation:
*   **Validation**: Uses `signupSchema` (extending `apiSignupSchema`) to validate email, password, and username [apps/web/modules/signup-view.tsx:55-58]().
*   **Username Availability**: Real-time checking via `fetchUsername` as the user types, with a debounce of 600ms [apps/web/modules/signup-view.tsx:122-138]().
*   **Bot Protection**: Integration with Cloudflare Turnstile via the `TurnstileCaptcha` component [apps/web/modules/signup-view.tsx:60-62]().
*   **Organization Invites**: Detects if the user is signing up via a specific organization slug and adjusts the UI accordingly [apps/web/modules/signup-view.tsx:203-203]().

### Login View
The `Login` component manages authentication via NextAuth:
*   **Multi-Factor**: Supports `totpCode` and `backupCode` inputs if 2FA is enabled for the account [apps/web/modules/auth/login-view.tsx:31-37]().
*   **Provider Memory**: Uses `useLastUsed` hook to highlight the last method the user used to sign in (e.g., Google vs Credentials) [apps/web/modules/auth/login-view.tsx:11-11]().
*   **Error Handling**: Maps `ErrorCode` constants (e.g., `IncorrectEmailPassword`, `SecondFactorRequired`) to localized error messages [apps/web/modules/auth/login-view.tsx:131-138]().

### Authentication Component Map
Title: Auth View to Code Entity Mapping
```mermaid
graph TD
    subgraph "Signup View"
        SV["signup-view.tsx"]
        USF["UsernameField"]
        TS["TurnstileCaptcha"]
        FSU["fetchSignup"]
    end

    subgraph "Login View"
        LV["login-view.tsx"]
        TFA["TwoFactor (Component)"]
        BC["BackupCode (Component)"]
    end

    SV -->|validates| ZS["signupSchema (zod-utils)"]
    LV -->|calls| NA["signIn (next-auth/react)"]
    USF -->|calls| FU["fetchUsername (lib/fetchUsername)"]
    FSU -->|POST| API["/api/auth/signup"]
```

**Sources:**
* [apps/web/modules/signup-view.tsx]()
* [apps/web/modules/auth/login-view.tsx]()
* [apps/web/playwright/signup.e2e.ts]()

---

## Admin Panel

The Admin panel provides global system configuration, restricted to users with elevated privileges.

*   **Feature Flags**: Managed via the `admin` tRPC router, specifically the `flags` sub-router [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx:197-197]().
*   **System Setup**: The `/auth/setup` route is used for initial instance configuration and license key application [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx:202-202]().
*   **Impersonation**: Managed through the `loggedInViewerRouter`, allowing admins to view the application as another user [packages/trpc/server/routers/loggedInViewer/_router.tsx]().

**Sources:**
* [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/SettingsLayoutAppDirClient.tsx]()
* [packages/trpc/server/routers/viewer/admin/_router.ts]()
* [packages/trpc/server/routers/loggedInViewer/_router.tsx]()

---

# Page: Notifications, Webhooks & Background Tasks

# Notifications, Webhooks & Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/modules/webhooks/components/WebhookForm.tsx](apps/web/modules/webhooks/components/WebhookForm.tsx)
- [packages/emails/src/components/ManageLink.tsx](packages/emails/src/components/ManageLink.tsx)
- [packages/emails/src/components/WhoInfo.tsx](packages/emails/src/components/WhoInfo.tsx)
- [packages/emails/src/templates/DailyVideoDownloadTranscriptEmail.tsx](packages/emails/src/templates/DailyVideoDownloadTranscriptEmail.tsx)
- [packages/emails/templates/attendee-add-guests-email.ts](packages/emails/templates/attendee-add-guests-email.ts)
- [packages/emails/templates/attendee-cancelled-email.ts](packages/emails/templates/attendee-cancelled-email.ts)
- [packages/emails/templates/attendee-daily-video-download-recording-email.ts](packages/emails/templates/attendee-daily-video-download-recording-email.ts)
- [packages/emails/templates/attendee-daily-video-download-transcript-email.ts](packages/emails/templates/attendee-daily-video-download-transcript-email.ts)
- [packages/emails/templates/attendee-location-change-email.ts](packages/emails/templates/attendee-location-change-email.ts)
- [packages/emails/templates/attendee-request-email.ts](packages/emails/templates/attendee-request-email.ts)
- [packages/emails/templates/attendee-rescheduled-email.ts](packages/emails/templates/attendee-rescheduled-email.ts)
- [packages/emails/templates/attendee-scheduled-email.ts](packages/emails/templates/attendee-scheduled-email.ts)
- [packages/emails/templates/attendee-updated-email.ts](packages/emails/templates/attendee-updated-email.ts)
- [packages/emails/templates/attendee-was-requested-to-reschedule-email.ts](packages/emails/templates/attendee-was-requested-to-reschedule-email.ts)
- [packages/emails/templates/organizer-add-guests-email.ts](packages/emails/templates/organizer-add-guests-email.ts)
- [packages/emails/templates/organizer-cancelled-email.ts](packages/emails/templates/organizer-cancelled-email.ts)
- [packages/emails/templates/organizer-daily-video-download-recording-email.ts](packages/emails/templates/organizer-daily-video-download-recording-email.ts)
- [packages/emails/templates/organizer-daily-video-download-transcript-email.ts](packages/emails/templates/organizer-daily-video-download-transcript-email.ts)
- [packages/emails/templates/organizer-location-change-email.ts](packages/emails/templates/organizer-location-change-email.ts)
- [packages/emails/templates/organizer-request-email.ts](packages/emails/templates/organizer-request-email.ts)
- [packages/emails/templates/organizer-request-reminder-email.ts](packages/emails/templates/organizer-request-reminder-email.ts)
- [packages/emails/templates/organizer-requested-to-reschedule-email.ts](packages/emails/templates/organizer-requested-to-reschedule-email.ts)
- [packages/emails/templates/organizer-rescheduled-email.ts](packages/emails/templates/organizer-rescheduled-email.ts)
- [packages/emails/templates/organizer-scheduled-email.ts](packages/emails/templates/organizer-scheduled-email.ts)
- [packages/features/tasker/README.md](packages/features/tasker/README.md)
- [packages/features/tasker/api/cron.ts](packages/features/tasker/api/cron.ts)
- [packages/features/tasker/internal-tasker.ts](packages/features/tasker/internal-tasker.ts)
- [packages/features/tasker/repository.ts](packages/features/tasker/repository.ts)
- [packages/features/tasker/task-processor.ts](packages/features/tasker/task-processor.ts)
- [packages/features/tasker/tasker.ts](packages/features/tasker/tasker.ts)
- [packages/features/tasker/tasks/index.ts](packages/features/tasker/tasks/index.ts)
- [packages/features/webhooks/lib/constants.ts](packages/features/webhooks/lib/constants.ts)
- [packages/features/webhooks/lib/dto/types.ts](packages/features/webhooks/lib/dto/types.ts)
- [packages/features/webhooks/lib/factory/base/index.ts](packages/features/webhooks/lib/factory/base/index.ts)
- [packages/features/webhooks/lib/factory/types.ts](packages/features/webhooks/lib/factory/types.ts)
- [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.test.ts](packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.test.ts)
- [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts](packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts)
- [packages/features/webhooks/lib/factory/versioned/registry.test.ts](packages/features/webhooks/lib/factory/versioned/registry.test.ts)
- [packages/features/webhooks/lib/factory/versioned/registry.ts](packages/features/webhooks/lib/factory/versioned/registry.ts)
- [packages/lib/CalEventParser.ts](packages/lib/CalEventParser.ts)

</details>



The Cal.diy platform employs a decoupled architecture for handling asynchronous operations, user communications, and external system synchronizations. This infrastructure ensures that the core scheduling engine remains performant by offloading non-critical paths to specialized managers and background workers.

## Communication & Task Pipeline

The system reacts to lifecycle events (e.g., `BOOKING_CREATED`, `BOOKING_CANCELLED`) by triggering a chain of notifications and background jobs.

### System Interaction Overview

```mermaid
graph TD
    subgraph "Event Sources"
        A["Booking Service"] -- "Lifecycle Event" --> B["Event Dispatcher"]
        C["tRPC Handlers"] -- "Manual/System Trigger" --> B
    end

    subgraph "Notification Pipeline"
        B --> D["EmailManager"]
        B --> E["SMS Manager"]
    end

    subgraph "External Hooks"
        B --> F["WebhookService"]
        F --> G["External Endpoints"]
    end

    subgraph "Background Processing"
        B --> H["Tasker (Abstraction)"]
        H --> I["InternalTasker (DB-based)"]
        H --> J["TriggerDevTasker (External)"]
    end

    I --> K["Cron Processor"]
    K --> L["Task Handlers (CRM, Analytics, etc.)"]
```

**Sources:** [packages/features/tasker/tasker.ts:5-41](), [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:137-151]().

---

## 9.1 Email & SMS Notifications

Communications are centralized through the `EmailManager`. It handles the complexity of template selection, localization, and variable substitution via the `CalEventParser`.

- **Templates:** Built using a `BaseEmail` class [packages/emails/templates/_base-email.ts](), with specialized templates such as `AttendeeScheduledEmail` [packages/emails/templates/attendee-scheduled-email.ts:11-11]() and `OrganizerScheduledEmail` [packages/emails/templates/organizer-scheduled-email.ts:16-16]().
- **Substitution Engine:** `CalEventParser` provides utility functions like `getWho`, `getWhat`, and `getWhen` to extract and format data from `CalendarEvent` objects for plain-text and HTML bodies [packages/lib/CalEventParser.ts:29-94]().
- **Multi-channel:** Includes logic for handling SMS via the `sendSms` task type [packages/features/tasker/tasker.ts:8-8]().

For details on template structures and the substitution engine, see [Email & SMS Notifications](#9.1).

**Sources:** [packages/emails/templates/attendee-scheduled-email.ts:11-37](), [packages/emails/templates/organizer-scheduled-email.ts:16-39](), [packages/lib/CalEventParser.ts:29-130]().

---

## 9.2 Webhook System

The Webhook system allows external applications to subscribe to scheduling events. It supports versioned payloads to ensure backward compatibility and allows for custom payload templates.

- **Trigger Logic:** Supported events are defined in `WebhookTriggerEvents`, including core booking actions and meeting lifecycle events like `MEETING_STARTED` [packages/features/webhooks/lib/constants.ts:45-64]().
- **Payload Construction:** The `PayloadBuilderFactory` selects the correct builder (e.g., `IBookingPayloadBuilder`) based on the webhook's version and the trigger event [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:177-185]().
- **Management:** Users configure webhooks through the `WebhookForm` component, which manages fields like `subscriberUrl`, `secret`, and `eventTriggers` [apps/web/modules/webhooks/components/WebhookForm.tsx:27-37]().

For details on payload schemas and delivery retry logic, see [Webhook System](#9.2).

### Webhook Code Entities

| Entity | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Trigger Events** | `WebhookTriggerEvents` | Enum defining supported events (e.g., `BOOKING_PAID`, `OOO_CREATED`) [packages/features/webhooks/lib/constants.ts:47-59](). |
| **Payload Builder** | `PayloadBuilderFactory` | Resolves the correct payload schema for a given version [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:137-151](). |
| **Version Registry** | `WebhookVersion` | Enum for API versioning (e.g., `V_2021_10_20`) [packages/features/webhooks/lib/constants.ts:11-14](). |
| **Data Transfer** | `BaseEventDTO` | Base interface for webhook event data structures [packages/features/webhooks/lib/dto/types.ts:6-15](). |

**Sources:** [packages/features/webhooks/lib/constants.ts:45-70](), [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:61-94](), [apps/web/modules/webhooks/components/WebhookForm.tsx:46-71]().

---

## 9.3 Tasker: Background Job System

`Tasker` is the primary abstraction for managing long-running or deferred tasks. It supports multiple implementations, primarily an `InternalTasker` that uses the application database as a queue via the `Task` table.

- **Task Types:** Defined in `TaskPayloads`, including `createCRMEvent`, `webhookDelivery`, and `sendAnalyticsEvent` [packages/features/tasker/tasker.ts:6-27]().
- **Repository:** The `TaskRepository` handles database interactions such as `create`, `getNextBatch` for polling, and `retry` logic with `minRetryIntervalMins` [packages/features/tasker/repository.ts:43-137]().
- **Handlers:** Task logic is decoupled into handlers (e.g., `triggerHostNoShow`) mapped in the central `tasks` configuration [packages/features/tasker/tasks/index.ts:9-25]().

For details on task registration and the internal polling mechanism, see [Tasker: Background Job System](#9.3).

### Tasker Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant T as "Tasker (Abstraction)"
    participant DB as "Prisma (Task Table)"
    participant P as "Task Processor (Cron)"

    App->>T: create("createCRMEvent", payload, {scheduledAt})
    T->>DB: TaskRepository.create() [packages/features/tasker/repository.ts:46]
    Note over P, DB: Polling interval (cron)
    P->>DB: getNextBatch() [packages/features/tasker/repository.ts:65]
    DB-->>P: List of Tasks (scheduledAt < now)
    P->>P: Execute Handler (from tasksConfig) [packages/features/tasker/tasks/index.ts:27]
    alt Success
        P->>DB: succeed(taskId) [packages/features/tasker/repository.ts:139]
    else Failure
        P->>DB: retry(taskId, lastError) [packages/features/tasker/repository.ts:110]
    end
```

**Sources:** [packages/features/tasker/tasker.ts:28-41](), [packages/features/tasker/repository.ts:22-37](), [packages/features/tasker/tasks/index.ts:9-36]().

---

# Page: Email & SMS Notifications

# Email & SMS Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/components/booking/BookingListItem.tsx](apps/web/components/booking/BookingListItem.tsx)
- [apps/web/components/booking/CancelBooking.tsx](apps/web/components/booking/CancelBooking.tsx)
- [apps/web/lib/booking.ts](apps/web/lib/booking.ts)
- [apps/web/modules/bookings/views/bookings-single-view.getServerSideProps.tsx](apps/web/modules/bookings/views/bookings-single-view.getServerSideProps.tsx)
- [apps/web/modules/bookings/views/bookings-single-view.tsx](apps/web/modules/bookings/views/bookings-single-view.tsx)
- [apps/web/modules/event-types/components/EventTypeDescription.tsx](apps/web/modules/event-types/components/EventTypeDescription.tsx)
- [apps/web/modules/event-types/components/tabs/advanced/FormBuilder.tsx](apps/web/modules/event-types/components/tabs/advanced/FormBuilder.tsx)
- [packages/emails/email-manager.ts](packages/emails/email-manager.ts)
- [packages/emails/src/components/ManageLink.tsx](packages/emails/src/components/ManageLink.tsx)
- [packages/emails/src/components/WhoInfo.tsx](packages/emails/src/components/WhoInfo.tsx)
- [packages/emails/src/templates/AttendeeWasRequestedToRescheduleEmail.tsx](packages/emails/src/templates/AttendeeWasRequestedToRescheduleEmail.tsx)
- [packages/emails/src/templates/BaseScheduledEmail.tsx](packages/emails/src/templates/BaseScheduledEmail.tsx)
- [packages/emails/src/templates/DailyVideoDownloadTranscriptEmail.tsx](packages/emails/src/templates/DailyVideoDownloadTranscriptEmail.tsx)
- [packages/emails/src/templates/OrganizerPaymentRefundFailedEmail.tsx](packages/emails/src/templates/OrganizerPaymentRefundFailedEmail.tsx)
- [packages/emails/src/templates/OrganizerReassignedEmail.tsx](packages/emails/src/templates/OrganizerReassignedEmail.tsx)
- [packages/emails/src/templates/OrganizerRequestedToRescheduleEmail.tsx](packages/emails/src/templates/OrganizerRequestedToRescheduleEmail.tsx)
- [packages/emails/src/templates/OrganizerScheduledEmail.tsx](packages/emails/src/templates/OrganizerScheduledEmail.tsx)
- [packages/emails/src/templates/index.ts](packages/emails/src/templates/index.ts)
- [packages/emails/templates/attendee-add-guests-email.ts](packages/emails/templates/attendee-add-guests-email.ts)
- [packages/emails/templates/attendee-cancelled-email.ts](packages/emails/templates/attendee-cancelled-email.ts)
- [packages/emails/templates/attendee-daily-video-download-recording-email.ts](packages/emails/templates/attendee-daily-video-download-recording-email.ts)
- [packages/emails/templates/attendee-daily-video-download-transcript-email.ts](packages/emails/templates/attendee-daily-video-download-transcript-email.ts)
- [packages/emails/templates/attendee-location-change-email.ts](packages/emails/templates/attendee-location-change-email.ts)
- [packages/emails/templates/attendee-request-email.ts](packages/emails/templates/attendee-request-email.ts)
- [packages/emails/templates/attendee-rescheduled-email.ts](packages/emails/templates/attendee-rescheduled-email.ts)
- [packages/emails/templates/attendee-scheduled-email.ts](packages/emails/templates/attendee-scheduled-email.ts)
- [packages/emails/templates/attendee-updated-email.ts](packages/emails/templates/attendee-updated-email.ts)
- [packages/emails/templates/attendee-was-requested-to-reschedule-email.ts](packages/emails/templates/attendee-was-requested-to-reschedule-email.ts)
- [packages/emails/templates/organizer-add-guests-email.ts](packages/emails/templates/organizer-add-guests-email.ts)
- [packages/emails/templates/organizer-cancelled-email.ts](packages/emails/templates/organizer-cancelled-email.ts)
- [packages/emails/templates/organizer-daily-video-download-recording-email.ts](packages/emails/templates/organizer-daily-video-download-recording-email.ts)
- [packages/emails/templates/organizer-daily-video-download-transcript-email.ts](packages/emails/templates/organizer-daily-video-download-transcript-email.ts)
- [packages/emails/templates/organizer-location-change-email.ts](packages/emails/templates/organizer-location-change-email.ts)
- [packages/emails/templates/organizer-reassigned-email.ts](packages/emails/templates/organizer-reassigned-email.ts)
- [packages/emails/templates/organizer-request-email.ts](packages/emails/templates/organizer-request-email.ts)
- [packages/emails/templates/organizer-request-reminder-email.ts](packages/emails/templates/organizer-request-reminder-email.ts)
- [packages/emails/templates/organizer-requested-to-reschedule-email.ts](packages/emails/templates/organizer-requested-to-reschedule-email.ts)
- [packages/emails/templates/organizer-rescheduled-email.ts](packages/emails/templates/organizer-rescheduled-email.ts)
- [packages/emails/templates/organizer-scheduled-email.ts](packages/emails/templates/organizer-scheduled-email.ts)
- [packages/features/CalendarEventBuilder.ts](packages/features/CalendarEventBuilder.ts)
- [packages/features/bookings/lib/getBookingFields.ts](packages/features/bookings/lib/getBookingFields.ts)
- [packages/features/bookings/lib/getBookingResponsesSchema.test.ts](packages/features/bookings/lib/getBookingResponsesSchema.test.ts)
- [packages/features/bookings/lib/getBookingResponsesSchema.ts](packages/features/bookings/lib/getBookingResponsesSchema.ts)
- [packages/features/bookings/lib/getUserBooking.ts](packages/features/bookings/lib/getUserBooking.ts)
- [packages/features/bookings/lib/handleCancelBooking/test/handleCancelBooking.test.ts](packages/features/bookings/lib/handleCancelBooking/test/handleCancelBooking.test.ts)
- [packages/features/bookings/lib/interfaces/IBookingCancelService.ts](packages/features/bookings/lib/interfaces/IBookingCancelService.ts)
- [packages/features/bookings/lib/service/RegularBookingService.ts](packages/features/bookings/lib/service/RegularBookingService.ts)
- [packages/features/bookings/repositories/BookingRepository.ts](packages/features/bookings/repositories/BookingRepository.ts)
- [packages/features/form-builder/fieldTypes.ts](packages/features/form-builder/fieldTypes.ts)
- [packages/features/form-builder/schema.ts](packages/features/form-builder/schema.ts)
- [packages/features/form-builder/utils.ts](packages/features/form-builder/utils.ts)
- [packages/features/form-builder/utils/variantsConfig.ts](packages/features/form-builder/utils/variantsConfig.ts)
- [packages/lib/CalEventParser.ts](packages/lib/CalEventParser.ts)
- [packages/lib/server/PiiHasher.test.ts](packages/lib/server/PiiHasher.test.ts)
- [packages/lib/server/PiiHasher.ts](packages/lib/server/PiiHasher.ts)
- [packages/lib/smsLockState.ts](packages/lib/smsLockState.ts)
- [packages/platform/types/bookings/2024-08-13/inputs/get-bookings.input.ts](packages/platform/types/bookings/2024-08-13/inputs/get-bookings.input.ts)
- [packages/sms/sms-manager.ts](packages/sms/sms-manager.ts)
- [packages/sms/test/sms-manager.test.ts](packages/sms/test/sms-manager.test.ts)
- [packages/trpc/server/routers/viewer/bookings/_router.tsx](packages/trpc/server/routers/viewer/bookings/_router.tsx)
- [packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts](packages/trpc/server/routers/viewer/bookings/addGuests.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/get.handler.integration-test.ts](packages/trpc/server/routers/viewer/bookings/get.handler.integration-test.ts)
- [packages/trpc/server/routers/viewer/bookings/get.handler.test.ts](packages/trpc/server/routers/viewer/bookings/get.handler.test.ts)
- [packages/trpc/server/routers/viewer/bookings/get.handler.ts](packages/trpc/server/routers/viewer/bookings/get.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/get.schema.ts](packages/trpc/server/routers/viewer/bookings/get.schema.ts)
- [packages/trpc/server/routers/viewer/bookings/reportBooking.handler.ts](packages/trpc/server/routers/viewer/bookings/reportBooking.handler.ts)
- [packages/types/Calendar.d.ts](packages/types/Calendar.d.ts)

</details>



The notification system in Cal.diy is responsible for dispatching multi-channel communications to attendees and organizers throughout the booking lifecycle. It utilizes a template-driven architecture where specialized managers coordinate the generation of content and the delivery via email or SMS providers.

## Email Dispatching Architecture

The central hub for email communications is the `EmailManager`. It acts as a dispatcher that maps lifecycle events (scheduling, rescheduling, cancellation, etc.) to specific template classes for both hosts (organizers) and guests (attendees).

### Key Components

*   **EmailManager**: Orchestrates the instantiation and execution of email templates. It handles logic for skipping emails based on Event Type metadata or organization settings [packages/emails/email-manager.ts:79-128]().
*   **BaseEmail**: An abstract base class (referenced as `BaseScheduledEmail` or `BaseEmail`) that provides the core `sendEmail` functionality [packages/emails/email-manager.ts:5-59]().
*   **Template Classes**: Specific implementations for different event states, such as `OrganizerScheduledEmail` [packages/emails/templates/organizer-scheduled-email.ts]() and `AttendeeScheduledEmail` [packages/emails/templates/attendee-scheduled-email.ts]().

### Data Flow: Scheduling Notification
The following diagram illustrates the flow when a booking is successfully scheduled via the `RegularBookingService`.

**Email Dispatch Flow**

```mermaid
graph TD
    subgraph "Logic Layer"
        A["sendScheduledEmailsAndSMS"] --> B{"Check Metadata"}
        B -- "hostEmailDisabled == false" --> C["OrganizerScheduledEmail"]
        B -- "attendeeEmailDisabled == false" --> D["AttendeeScheduledEmail"]
    end

    subgraph "Entity Space"
        C --> E["packages/emails/templates/organizer-scheduled-email.ts"]
        D --> F["packages/emails/templates/attendee-scheduled-email.ts"]
        A --> G["packages/emails/email-manager.ts"]
    end

    subgraph "Execution"
        E --> H["email.sendEmail()"]
        F --> I["email.sendEmail()"]
    end
```

**Sources:** [packages/emails/email-manager.ts:79-133](), [packages/emails/email-manager.ts:50-59](), [packages/features/bookings/lib/service/RegularBookingService.ts:85-85]()

## Template Variable Substitution

To generate personalized content, the system uses `CalEventParser`. This utility extracts data from the `CalendarEvent` object and transforms it into human-readable strings for templates, handling timezones, attendee lists, and custom field responses.

### CalEventParser Functions
*   **`getWho`**: Constructs a list of participants, including the organizer and attendees. It respects privacy settings like `hideOrganizerEmail` and `seatsShowAttendees` [packages/lib/CalEventParser.ts:50-94]().
*   **`getUserFieldsResponses`**: Maps internal response keys to localized labels and values provided during booking using `getLabelValueMapFromResponses` [packages/lib/CalEventParser.ts:103-130]().
*   **`getLocation`**: Determines the meeting location, prioritizing video call URLs (e.g., Cal Video/Daily) via `getVideoCallUrlFromCalEvent` over physical addresses [packages/lib/CalEventParser.ts:186-198]().
*   **`htmlToPlainText`**: A utility that converts rich-text descriptions from the editor into plain text for email clients or SMS, preserving links in markdown format [packages/lib/CalEventParser.ts:153-176]().

**Sources:** [packages/lib/CalEventParser.ts:1-220](), [packages/types/Calendar.d.ts:163-233]()

## SMS Notifications

The `SMSManager` (and associated classes in `packages/sms`) handles text-based notifications. Unlike emails, which contain complex HTML layouts, SMS notifications are concise alerts primarily used for immediate updates.

### Implementation Details
*   **Dispatcher**: The `EmailManager` also triggers SMS. For example, `sendScheduledEmailsAndSMS` instantiates `EventSuccessfullyScheduledSMS` [packages/emails/email-manager.ts:126-127]().
*   **Attendee Target**: SMS are sent to the phone numbers provided in the `attendees` array or the `smsReminderNumber` field of the `Booking` entity [packages/emails/email-manager.ts:157-159](), [packages/features/bookings/repositories/BookingRepository.ts:31-31]().
*   **Template Classes**: SMS templates include `EventCancelledSMS`, `EventDeclinedSMS`, and `EventRequestSMS` [packages/emails/email-manager.ts:18-21]().

**Sources:** [packages/emails/email-manager.ts:16-24](), [packages/emails/email-manager.ts:126-128](), [packages/features/bookings/repositories/BookingRepository.ts:184-184]()

## Booking Lifecycle Handlers

The `BookingEmailSmsHandler` acts as a coordination layer (often utilized within `RegularBookingService`) to respond to status changes.

| Event Type | Handler Function | Recipient(s) |
| :--- | :--- | :--- |
| **New Booking** | `sendScheduledEmailsAndSMS` | Organizer & Attendees |
| **Reschedule** | `sendRescheduledEmailsAndSMS` | Organizer & Attendees |
| **Cancellation** | `sendCancelledEmailsAndSMS` | Organizer & Attendees |
| **Reassignment** | `sendReassignedScheduledEmailsAndSMS` | New Team Members |
| **Request/Pending** | `sendOrganizerRequestEmail` | Organizer |

### Conditional Logic
Notifications can be suppressed via `EventType` metadata. The `shouldSkipAttendeeEmailWithSettings` function specifically checks the `disableStandardEmails` flag in the event type metadata [packages/emails/email-manager.ts:67-73]().

**Sources:** [packages/emails/email-manager.ts:137-163](), [packages/emails/email-manager.ts:75-77](), [packages/features/bookings/lib/service/RegularBookingService.ts:85-85]()

## Data Mapping: Code to Notification

The system bridges the gap between the database (Prisma) and the notification content through a series of parsers and schemas.

**Code Entity to Notification Mapping**

```mermaid
graph LR
    subgraph "Data Layer (Prisma)"
        B["Booking"]
        ET["EventType.bookingFields"]
    end

    subgraph "Processing (Code)"
        P["CalEventParser.ts"]
        S["getBookingResponsesSchema.ts"]
        M["EmailManager.ts"]
    end

    subgraph "Output (Natural Language)"
        N1["'Who: John Doe'"]
        N2["'Location: Cal Video'"]
        N3["'Additional Notes: ...'"]
    end

    B --> P
    ET --> S
    S --> P
    P --> M
    M --> N1
    M --> N2
    M --> N3
```

**Sources:** [packages/lib/CalEventParser.ts:50-63](), [packages/features/bookings/lib/getBookingResponsesSchema.ts:106-123](), [packages/emails/email-manager.ts:86-88]()

## Billing and OAuth Services

Notifications also extend to administrative and third-party app events:
*   **Awaiting Payment**: If a booking requires payment, `AttendeeAwaitingPaymentEmail` and `AwaitingPaymentSMS` are dispatched until the transaction is confirmed via `handlePayment` [packages/emails/email-manager.ts:27-16](), [packages/features/bookings/lib/service/RegularBookingService.ts:27-27]().
*   **Daily.co Integration**: Specialized templates exist for recording downloads and transcriptions, such as `OrganizerDailyVideoDownloadRecordingEmail` and `AttendeeDailyVideoDownloadTranscriptEmail` [packages/emails/email-manager.ts:201-202]().

**Sources:** [packages/emails/email-manager.ts:16-27](), [packages/features/bookings/lib/service/RegularBookingService.ts:27-27]()

---

# Page: Webhook System

# Webhook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/developer/webhooks/(with-loader)/actions.ts](apps/web/app/(use-page-wrapper)/settings/(settings-layout)/developer/webhooks/(with-loader)/actions.ts)
- [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/developer/webhooks/(with-loader)/page.tsx](apps/web/app/(use-page-wrapper)/settings/(settings-layout)/developer/webhooks/(with-loader)/page.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/developer/webhooks/[id]/page.tsx](apps/web/app/(use-page-wrapper)/settings/(settings-layout)/developer/webhooks/[id]/page.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(settings-layout)/developer/webhooks/new/page.tsx](apps/web/app/(use-page-wrapper)/settings/(settings-layout)/developer/webhooks/new/page.tsx)
- [apps/web/lib/daily-webhook/triggerWebhooks.ts](apps/web/lib/daily-webhook/triggerWebhooks.ts)
- [apps/web/modules/webhooks/components/WebhookForm.tsx](apps/web/modules/webhooks/components/WebhookForm.tsx)
- [packages/app-store/constants.ts](packages/app-store/constants.ts)
- [packages/features/bookings/lib/getWebhookPayloadForBooking.ts](packages/features/bookings/lib/getWebhookPayloadForBooking.ts)
- [packages/features/bookings/lib/handleCancelBooking.ts](packages/features/bookings/lib/handleCancelBooking.ts)
- [packages/features/bookings/lib/handleConfirmation.ts](packages/features/bookings/lib/handleConfirmation.ts)
- [packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts](packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts)
- [packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts](packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts)
- [packages/features/handleMarkNoShow.ts](packages/features/handleMarkNoShow.ts)
- [packages/features/webhooks/lib/constants.ts](packages/features/webhooks/lib/constants.ts)
- [packages/features/webhooks/lib/dto/types.ts](packages/features/webhooks/lib/dto/types.ts)
- [packages/features/webhooks/lib/factory/base/index.ts](packages/features/webhooks/lib/factory/base/index.ts)
- [packages/features/webhooks/lib/factory/types.ts](packages/features/webhooks/lib/factory/types.ts)
- [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.test.ts](packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.test.ts)
- [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts](packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts)
- [packages/features/webhooks/lib/factory/versioned/registry.test.ts](packages/features/webhooks/lib/factory/versioned/registry.test.ts)
- [packages/features/webhooks/lib/factory/versioned/registry.ts](packages/features/webhooks/lib/factory/versioned/registry.ts)
- [packages/features/webhooks/lib/scheduleTrigger.ts](packages/features/webhooks/lib/scheduleTrigger.ts)
- [packages/features/webhooks/lib/sendPayload.test.ts](packages/features/webhooks/lib/sendPayload.test.ts)
- [packages/features/webhooks/lib/sendPayload.ts](packages/features/webhooks/lib/sendPayload.ts)
- [packages/trpc/server/routers/loggedInViewer/markNoShow.handler.ts](packages/trpc/server/routers/loggedInViewer/markNoShow.handler.ts)
- [packages/trpc/server/routers/loggedInViewer/teamsAndUserProfilesQuery.handler.ts](packages/trpc/server/routers/loggedInViewer/teamsAndUserProfilesQuery.handler.ts)
- [packages/trpc/server/routers/publicViewer/markHostAsNoShow.handler.ts](packages/trpc/server/routers/publicViewer/markHostAsNoShow.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts](packages/trpc/server/routers/viewer/bookings/confirm.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/editLocation.schema.ts](packages/trpc/server/routers/viewer/bookings/editLocation.schema.ts)
- [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts](packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/heavy/create.handler.ts](packages/trpc/server/routers/viewer/eventTypes/heavy/create.handler.ts)
- [packages/trpc/server/routers/viewer/webhook/_router.tsx](packages/trpc/server/routers/viewer/webhook/_router.tsx)
- [packages/trpc/server/routers/viewer/webhook/create.handler.ts](packages/trpc/server/routers/viewer/webhook/create.handler.ts)
- [packages/trpc/server/routers/viewer/webhook/delete.handler.ts](packages/trpc/server/routers/viewer/webhook/delete.handler.ts)
- [packages/trpc/server/routers/viewer/webhook/edit.handler.ts](packages/trpc/server/routers/viewer/webhook/edit.handler.ts)
- [packages/trpc/server/routers/viewer/webhook/get.handler.ts](packages/trpc/server/routers/viewer/webhook/get.handler.ts)
- [packages/trpc/server/routers/viewer/webhook/get.schema.ts](packages/trpc/server/routers/viewer/webhook/get.schema.ts)
- [packages/trpc/server/routers/viewer/webhook/getByViewer.handler.ts](packages/trpc/server/routers/viewer/webhook/getByViewer.handler.ts)
- [packages/trpc/server/routers/viewer/webhook/list.handler.ts](packages/trpc/server/routers/viewer/webhook/list.handler.ts)
- [packages/trpc/server/routers/viewer/webhook/types.ts](packages/trpc/server/routers/viewer/webhook/types.ts)
- [packages/trpc/server/routers/viewer/webhook/util.ts](packages/trpc/server/routers/viewer/webhook/util.ts)

</details>



The Webhook system in Cal.diy provides a robust mechanism for notifying external services about real-time events within the scheduling lifecycle. It supports versioned payloads, HMAC security, manual and scheduled triggers, and a comprehensive UI for management.

## Core Components

### WebhookService and Payload Dispatch
The system centers around the ability to dispatch data to external URLs when specific triggers occur. The primary entry point for sending a webhook is `sendPayload` or `sendOrSchedulePayload`.

- **`sendPayload`**: Executes an immediate HTTP POST request to the subscriber URL. It handles payload construction, template application (Handlebars), and HMAC signature generation for security. [packages/features/webhooks/lib/sendPayload.ts:217-243]().
- **`sendOrSchedulePayload`**: A wrapper that determines if a webhook should be sent immediately or scheduled for a later time (e.g., for `MEETING_STARTED` events). [packages/features/bookings/lib/handleConfirmation.ts:7-7]().
- **`WebhookService`**: A service-layer abstraction that facilitates sending payloads, particularly used in specialized flows like No-Show updates. [packages/features/handleMarkNoShow.ts:4-4]().

### PayloadBuilderFactory (Versioned Payloads)
To ensure backward compatibility while evolving the data structure, the system uses a `PayloadBuilderFactory`. This factory generates payloads based on the specific version (e.g., `2021-10-20`) configured for the webhook. [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts:1-20]().

- It maps internal entities like `Booking` and `CalendarEvent` into the standardized JSON structure expected by external consumers.
- Supports specialized formatting for integrations like Zapier, which uses a hardcoded `appId` to trigger raw data delivery. [packages/features/webhooks/lib/sendPayload.ts:235-237]().
- **Version Constants**: Versions are managed via `WEBHOOK_VERSION_LABELS` and `WEBHOOK_VERSION_OPTIONS`. [packages/features/webhooks/lib/constants.ts:11-22]().

### Scheduled Triggers
Certain events do not happen at the moment of a database change but are relative to the meeting time.

- **`MEETING_STARTED` / `MEETING_ENDED`**: These are scheduled using the `scheduleTrigger` function, which leverages the `tasker` system to execute at the appropriate timestamp. [packages/features/webhooks/lib/scheduleTrigger.ts:18-21]().
- **No-Show Triggers**: The system can schedule tasks to check for no-shows after a meeting ends via `scheduleNoShowTriggers`. [packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts:21-21]().
- **Cleanup**: When a booking is cancelled or rescheduled, pending scheduled triggers are deleted to prevent stale webhooks from firing. [packages/features/bookings/lib/handleCancelBooking.ts:20-20](), [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts:14-15]().

**Sources:**
- [packages/features/webhooks/lib/sendPayload.ts]()
- [packages/features/webhooks/lib/scheduleTrigger.ts]()
- [packages/features/webhooks/lib/factory/versioned/PayloadBuilderFactory.ts]()
- [packages/features/webhooks/lib/constants.ts]()
- [packages/features/handleMarkNoShow.ts]()

---

## Data Flow: Booking Confirmation to Webhook Dispatch

The following diagram illustrates how a booking confirmation triggers the webhook pipeline.

**Title: Webhook Execution Flow**
```mermaid
sequenceDiagram
    participant CH as "confirmHandler"
    participant HC as "handleConfirmation"
    participant GW as "getWebhooks"
    participant SSP as "sendOrSchedulePayload"
    participant PBF as "PayloadBuilderFactory"
    participant Ext as "External Subscriber"

    CH->>HC: "Trigger Confirmation"
    HC->>GW: "Fetch active webhooks for User/Team"
    GW-->>HC: "List of Webhook Subscribers"
    HC->>SSP: "Dispatch BOOKING_CREATED"
    SSP->>PBF: "Request versioned payload"
    PBF-->>SSP: "JSON Payload"
    SSP->>Ext: "HTTP POST (with X-Cal-Signature-256)"
```
**Sources:**
- [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts:9-10]()
- [packages/features/bookings/lib/handleConfirmation.ts:23-62]()
- [packages/features/webhooks/lib/sendPayload.ts:217-243]()

---

## Webhook Management (tRPC & UI)

Webhooks are managed through the `viewer.webhook` tRPC router, which provides standard CRUD operations.

### Key tRPC Handlers
| Function | File Path | Description |
| :--- | :--- | :--- |
| `getByViewerHandler` | [packages/trpc/server/routers/viewer/webhook/getByViewer.handler.ts]() | Retrieves filtered webhooks and profiles for the current user/org. |
| `createHandler` | [packages/trpc/server/routers/viewer/webhook/create.handler.ts]() | Validates and persists a new webhook subscriber. |
| `editHandler` | [packages/trpc/server/routers/viewer/webhook/edit.handler.ts]() | Updates URL, triggers, or status; handles trigger synchronization for existing bookings. |
| `deleteHandler` | [packages/trpc/server/routers/viewer/webhook/delete.handler.ts]() | Removes a webhook and cancels any pending scheduled tasks. |

### WebhookForm UI
The frontend management is handled by the `WebhookForm` component. [apps/web/modules/webhooks/components/WebhookForm.tsx](). It allows users to:
1. Define the **Subscriber URL** (validated against SSRF in `editHandler`). [packages/trpc/server/routers/viewer/webhook/edit.handler.ts:35-43]().
2. Select **Trigger Events** (grouped by app type). [packages/features/webhooks/lib/constants.ts:45-65]().
3. Set a **Secret Key** for SHA-256 HMAC signatures.
4. Choose the **Payload Version**.

**Sources:**
- [packages/trpc/server/routers/viewer/webhook/getByViewer.handler.ts]()
- [packages/trpc/server/routers/viewer/webhook/edit.handler.ts]()
- [apps/web/modules/webhooks/components/WebhookForm.tsx]()

---

## Webhook Event Constants

The system defines a strict set of events that can trigger a webhook, mapped to the `WebhookTriggerEvents` enum.

**Title: Mapping Natural Language Events to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Events"
        A["Booking Created"]
        B["Booking Cancelled"]
        C["Meeting Started"]
        D["Meeting Ended"]
        E["No Show Marked"]
        F["OOO Entry Created"]
    end

    subgraph "Code Entity (WebhookTriggerEvents)"
        A1["BOOKING_CREATED"]
        B1["BOOKING_CANCELLED"]
        C1["MEETING_STARTED"]
        D1["MEETING_ENDED"]
        E1["BOOKING_NO_SHOW_UPDATED"]
        F1["OOO_CREATED"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    F --- F1
    
    subgraph "Implementation Triggers"
        A1 --> G["handleConfirmation.ts"]
        B1 --> H["handleCancelBooking.ts"]
        E1 --> I["handleMarkNoShow.ts"]
        F1 --> J["scheduleTrigger.ts"]
    end
```

**Common Triggers:**
- `BOOKING_CREATED`: Fired when a booking is confirmed. [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts:30-30]()
- `BOOKING_CANCELLED`: Fired when a host or attendee cancels. [packages/features/bookings/lib/handleCancelBooking.ts:179-179]()
- `BOOKING_NO_SHOW_UPDATED`: Fired when a host marks attendees as no-shows. [packages/features/handleMarkNoShow.ts:205-211]()
- `OOO_CREATED`: Fired when Out-of-Office entries are managed. [packages/features/webhooks/lib/constants.ts:59-59]()

**Sources:**
- [packages/features/webhooks/lib/constants.ts]()
- [packages/features/handleMarkNoShow.ts]()
- [packages/features/bookings/lib/handleCancelBooking.ts]()

---

## Security: HMAC Signatures
To allow subscribers to verify that a payload originated from Cal.diy, the `sendPayload` function calculates an HMAC signature if a `secretKey` is provided.

- **Algorithm**: `sha256` [packages/features/webhooks/lib/sendPayload.ts:1-1]()
- **Header**: `X-Cal-Signature-256`
- **Implementation**: The signature is generated using `node:crypto`.
  ```typescript
  const hmac = createHmac("sha256", secretKey).update(JSON.stringify(payload)).digest("hex");
  ```

**Sources:**
- [packages/features/webhooks/lib/sendPayload.ts]()

---

# Page: Tasker: Background Job System

# Tasker: Background Job System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app-store/stripepayment/lib/PaymentService.ts](packages/app-store/stripepayment/lib/PaymentService.ts)
- [packages/app-store/vital/api/webhook.ts](packages/app-store/vital/api/webhook.ts)
- [packages/features/credentials/handleDeleteCredential.integration-test.ts](packages/features/credentials/handleDeleteCredential.integration-test.ts)
- [packages/features/credentials/handleDeleteCredential.ts](packages/features/credentials/handleDeleteCredential.ts)
- [packages/features/handleMarkNoShow.test.ts](packages/features/handleMarkNoShow.test.ts)
- [packages/features/tasker/README.md](packages/features/tasker/README.md)
- [packages/features/tasker/api/cron.ts](packages/features/tasker/api/cron.ts)
- [packages/features/tasker/internal-tasker.ts](packages/features/tasker/internal-tasker.ts)
- [packages/features/tasker/repository.ts](packages/features/tasker/repository.ts)
- [packages/features/tasker/task-processor.ts](packages/features/tasker/task-processor.ts)
- [packages/features/tasker/tasker.ts](packages/features/tasker/tasker.ts)
- [packages/features/tasker/tasks/crm/__tests__/createCRMEvent.test.ts](packages/features/tasker/tasks/crm/__tests__/createCRMEvent.test.ts)
- [packages/features/tasker/tasks/crm/createCRMEvent.ts](packages/features/tasker/tasks/crm/createCRMEvent.ts)
- [packages/features/tasker/tasks/index.ts](packages/features/tasker/tasks/index.ts)
- [packages/features/tasker/tasks/triggerNoShow/common.ts](packages/features/tasker/tasks/triggerNoShow/common.ts)
- [packages/features/tasker/tasks/triggerNoShow/getBooking.ts](packages/features/tasker/tasks/triggerNoShow/getBooking.ts)
- [packages/features/tasker/tasks/triggerNoShow/triggerGuestNoShow.test.ts](packages/features/tasker/tasks/triggerNoShow/triggerGuestNoShow.test.ts)
- [packages/features/tasker/tasks/triggerNoShow/triggerGuestNoShow.ts](packages/features/tasker/tasks/triggerNoShow/triggerGuestNoShow.ts)
- [packages/features/tasker/tasks/triggerNoShow/triggerHostNoShow.test.ts](packages/features/tasker/tasks/triggerNoShow/triggerHostNoShow.test.ts)
- [packages/features/tasker/tasks/triggerNoShow/triggerHostNoShow.ts](packages/features/tasker/tasks/triggerNoShow/triggerHostNoShow.ts)
- [packages/features/webhooks/lib/WebhookService.test.ts](packages/features/webhooks/lib/WebhookService.test.ts)
- [packages/features/webhooks/lib/WebhookService.ts](packages/features/webhooks/lib/WebhookService.ts)
- [packages/lib/errorCodes.ts](packages/lib/errorCodes.ts)
- [packages/lib/errors.ts](packages/lib/errors.ts)
- [packages/lib/server/getServerErrorFromUnknown.test.ts](packages/lib/server/getServerErrorFromUnknown.test.ts)
- [packages/lib/server/getServerErrorFromUnknown.ts](packages/lib/server/getServerErrorFromUnknown.ts)
- [packages/prisma/migrations/20250226133600_add_last_failed_attempt_to_task/migration.sql](packages/prisma/migrations/20250226133600_add_last_failed_attempt_to_task/migration.sql)
- [packages/trpc/server/routers/viewer/availability/team/listTeamAvailability.handler.ts](packages/trpc/server/routers/viewer/availability/team/listTeamAvailability.handler.ts)
- [packages/trpc/server/routers/viewer/availability/team/listTeamAvailability.schema.ts](packages/trpc/server/routers/viewer/availability/team/listTeamAvailability.schema.ts)
- [packages/types/PaymentService.d.ts](packages/types/PaymentService.d.ts)

</details>



The Tasker system is Cal.diy's background job infrastructure designed to handle asynchronous operations, scheduled triggers, and long-running tasks that should not block the main request-response cycle. It provides an abstraction layer over different execution backends, allowing for local processing via a cron-based system or external processing.

## Overview and Abstraction

The system is built around the `Tasker` interface, which defines the contract for creating, canceling, and cleaning up background jobs [packages/features/tasker/tasker.ts:35-41]().

### Key Tasker Implementations

1.  **InternalTasker**: The default implementation for self-hosted environments. It persists tasks to the database using the `Task` model and relies on a cron-based processor to execute them [packages/features/tasker/internal-tasker.ts:1-1]().
2.  **TriggerDevTasker**: An integration with Trigger.dev for managed task orchestration (referenced via the `ENABLE_ASYNC_TASKER` logic).

The system uses a repository pattern via `TaskRepository` to manage the lifecycle of task records in the database [packages/features/tasker/repository.ts:43-43]().

### Data Flow: Task Lifecycle

The following diagram illustrates how a task moves from creation to execution within the `InternalTasker` flow.

**Task Execution Data Flow**
```mermaid
graph TD
    subgraph "Producer_Space"
        A["App Logic (e.g. BookingService)"] -- "tasker.create(type, payload)" --> B["InternalTasker"]
        B -- "Prisma.task.create()" --> C[("Database: Task Table")]
    end

    subgraph "Consumer_Space_(Cron)"
        D["Cron Trigger (/api/tasker/cron)"] --> E["TaskProcessor.run()"]
        E -- "TaskRepository.getNextBatch()" --> C
        C -- "Tasks[]" --> E
        E -- "Dynamic Import" --> F["Task Handler (e.g. triggerHostNoShow)"]
        F -- "Execution" --> G{"Result"}
        G -- "Success" --> H["TaskRepository.succeed()"]
        G -- "Failure" --> I["TaskRepository.retry()"]
    end
```
Sources: [packages/features/tasker/tasker.ts:30-41](), [packages/features/tasker/repository.ts:46-74](), [packages/features/tasker/task-processor.ts:1-1](), [packages/features/tasker/api/cron.ts:1-1]()

## Task Registration and Configuration

Tasks are registered in a central map where keys represent `TaskTypes` and values are dynamic imports of the actual handler functions. This prevents circular dependencies and reduces the memory footprint of the main application process [packages/features/tasker/tasks/index.ts:9-25]().

### Supported Task Types
| Task Type | Purpose | Payload Schema |
| :--- | :--- | :--- |
| `triggerHostNoShowWebhook` | Checks if a host joined a Cal Video call and triggers webhooks if not. | `ZSendNoShowWebhookPayloadSchema` |
| `triggerGuestNoShowWebhook` | Checks if guests joined the call. | `ZSendNoShowWebhookPayloadSchema` |
| `createCRMEvent` | Syncs booking data to external CRMs (Salesforce/HubSpot). | `createCRMEventSchema` |
| `webhookDelivery` | Handles the actual delivery of outgoing webhooks with retries. | `webhookTaskPayloadSchema` |
| `sendAwaitingPaymentEmail` | Sends reminders for bookings pending payment. | `sendAwaitingPaymentEmailPayloadSchema` |

Sources: [packages/features/tasker/tasker.ts:6-27](), [packages/features/tasker/tasks/index.ts:9-25]()

## The Cron-Based Task Processor

The `InternalTasker` relies on an external trigger (usually a cron job hitting `/api/tasker/cron`) to invoke `TaskProcessor.run()` [packages/features/tasker/api/cron.ts:1-1]().

### Batching and Concurrency
- The processor fetches tasks in batches of up to 1000 [packages/features/tasker/repository.ts:72-72]().
- It filters for tasks where `scheduledAt` is in the past and `succeededAt` is null [packages/features/tasker/repository.ts:22-37]().

### Retry Logic
The system implements an exponential or fixed-interval retry mechanism based on `tasksConfig` [packages/features/tasker/tasks/index.ts:27-36]().
- **Attempts**: The `attempts` counter is incremented on every execution (success or failure) [packages/features/tasker/repository.ts:129-129]().
- **Max Attempts**: Defined per task type. For example, `createCRMEvent` allows up to 10 attempts [packages/features/tasker/tasks/index.ts:30-30]().
- **Interval**: Failed tasks are rescheduled by updating `scheduledAt` using `minRetryIntervalMins` [packages/features/tasker/repository.ts:120-134]().

## No-Show Triggers

One of the primary use cases for the Tasker is detecting "No-Shows" for Cal Video (Daily.co) meetings.

### Implementation Logic
The handlers `triggerHostNoShow` and `triggerGuestNoShow` perform the following steps:
1.  **Retrieve Booking**: Fetches the booking and its `daily_video` reference [packages/features/tasker/tasks/triggerNoShow/common.ts:192-193]().
2.  **Fetch Meeting Sessions**: Calls the video provider API to get actual participant logs for the room [packages/features/tasker/tasks/triggerNoShow/common.ts:205-205]().
3.  **Calculate Grace Period**: Uses `calculateMaxStartTime` (StartTime + Buffer) to determine if the participant joined within the allowed window [packages/features/tasker/tasks/triggerNoShow/common.ts:89-93]().
4.  **Compare Participants**: Matches provider participant emails/IDs against the booking's host or guest list [packages/features/tasker/tasks/triggerNoShow/common.ts:95-103]().
5.  **Trigger Webhook**: If the participant is missing, it sends a `WebhookTriggerEvents.AFTER_HOSTS_CAL_VIDEO_NO_SHOW` payload [packages/features/tasker/tasks/triggerNoShow/common.ts:57-59]().

**No-Show Detection Logic**
```mermaid
sequenceDiagram
    participant T as "TaskProcessor"
    participant H as "triggerHostNoShow"
    participant DB as "PrismaClient (Booking)"
    participant V as "Video Provider (Daily)"
    participant W as "WebhookService"

    T->>H: "execute(payload)"
    H->>DB: "getBooking(bookingId)"
    H->>V: "getMeetingSessions(roomName)"
    V-->>H: "Participant Logs"
    H->>H: "calculateMaxStartTime(startTime, time, unit)"
    alt "Host Email NOT in Logs before MaxStartTime"
        H->>W: "sendPayload(AFTER_HOSTS_CAL_VIDEO_NO_SHOW)"
        H->>DB: "update(noShowHost: true)"
    end
```
Sources: [packages/features/tasker/tasks/triggerNoShow/common.ts:143-208](), [packages/features/tasker/tasks/triggerNoShow/triggerHostNoShow.ts:1-1](), [packages/features/handleMarkNoShow.ts:219-223]()

## CRM Event Creation Tasks

The `createCRMEvent` task handles the synchronization of booking data to integrated CRMs like Salesforce or HubSpot. This is processed asynchronously because CRM API calls are often slow and prone to rate-limiting.

- **Data Flow**: When a booking is confirmed, a task is created with the CRM payload [packages/features/tasker/tasks/crm/createCRMEvent.ts:1-1]().
- **Resilience**: Because CRM integrations are external, these tasks have a high `maxAttempts` (10) and a longer `minRetryIntervalMins` (10 minutes in production) to handle temporary API outages [packages/features/tasker/tasks/index.ts:28-31]().

## Environment Configuration

- **ENABLE_ASYNC_TASKER**: An environment variable that determines if the system should use the `InternalTasker` or an external provider like Trigger.dev.
- **Task Persistence**: Tasks are stored in the `Task` table, which includes fields for `payload` (JSON string), `type`, `attempts`, `maxAttempts`, `scheduledAt`, `lastError`, and `succeededAt` [packages/features/tasker/repository.ts:53-61]().

Sources: [packages/features/tasker/tasker.ts:5-5](), [packages/features/tasker/repository.ts:1-214]()

---

# Page: UI Component Library (@calcom/ui)

# UI Component Library (@calcom/ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/refer/page.tsx](apps/web/app/(use-page-wrapper)/refer/page.tsx)
- [apps/web/components/ui/UsernameAvailability/PremiumTextfield.tsx](apps/web/components/ui/UsernameAvailability/PremiumTextfield.tsx)
- [apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx](apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx)
- [apps/web/components/ui/UsernameAvailability/index.tsx](apps/web/components/ui/UsernameAvailability/index.tsx)
- [packages/app-store/stripepayment/lib/getCustomerAndCheckoutSession.ts](packages/app-store/stripepayment/lib/getCustomerAndCheckoutSession.ts)
- [packages/lib/hooks/useUserAgentData.test.ts](packages/lib/hooks/useUserAgentData.test.ts)
- [packages/lib/hooks/useUserAgentData.ts](packages/lib/hooks/useUserAgentData.ts)
- [packages/prisma/migrations/20241031084229_add_reassign_by_column_to_booking/migration.sql](packages/prisma/migrations/20241031084229_add_reassign_by_column_to_booking/migration.sql)
- [packages/trpc/server/routers/loggedInViewer/stripeCustomer.handler.ts](packages/trpc/server/routers/loggedInViewer/stripeCustomer.handler.ts)
- [packages/ui/components/address/index.ts](packages/ui/components/address/index.ts)
- [packages/ui/components/badge/index.ts](packages/ui/components/badge/index.ts)
- [packages/ui/components/card/FormCard.tsx](packages/ui/components/card/FormCard.tsx)
- [packages/ui/components/dialog/ConfirmationDialogContent.tsx](packages/ui/components/dialog/ConfirmationDialogContent.tsx)
- [packages/ui/components/dialog/Dialog.tsx](packages/ui/components/dialog/Dialog.tsx)
- [packages/ui/components/dialog/dialog.test.tsx](packages/ui/components/dialog/dialog.test.tsx)
- [packages/ui/components/dropdown/Dropdown.tsx](packages/ui/components/dropdown/Dropdown.tsx)
- [packages/ui/components/dropdown/index.ts](packages/ui/components/dropdown/index.ts)
- [packages/ui/components/editor/Editor.test.tsx](packages/ui/components/editor/Editor.test.tsx)
- [packages/ui/components/editor/Editor.tsx](packages/ui/components/editor/Editor.tsx)
- [packages/ui/components/editor/ExampleTheme.ts](packages/ui/components/editor/ExampleTheme.ts)
- [packages/ui/components/editor/index.ts](packages/ui/components/editor/index.ts)
- [packages/ui/components/editor/nodes/VariableNode.test.ts](packages/ui/components/editor/nodes/VariableNode.test.ts)
- [packages/ui/components/editor/plugins/AddVariablesDropdown.test.tsx](packages/ui/components/editor/plugins/AddVariablesDropdown.test.tsx)
- [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx](packages/ui/components/editor/plugins/AddVariablesDropdown.tsx)
- [packages/ui/components/editor/plugins/AutoLinkPlugin.test.tsx](packages/ui/components/editor/plugins/AutoLinkPlugin.test.tsx)
- [packages/ui/components/editor/plugins/CustomEnterKeyPlugin.test.tsx](packages/ui/components/editor/plugins/CustomEnterKeyPlugin.test.tsx)
- [packages/ui/components/editor/plugins/EditablePlugin.test.tsx](packages/ui/components/editor/plugins/EditablePlugin.test.tsx)
- [packages/ui/components/editor/plugins/EditablePlugin.tsx](packages/ui/components/editor/plugins/EditablePlugin.tsx)
- [packages/ui/components/editor/plugins/ToolbarPlugin.test.tsx](packages/ui/components/editor/plugins/ToolbarPlugin.test.tsx)
- [packages/ui/components/editor/plugins/ToolbarPlugin.tsx](packages/ui/components/editor/plugins/ToolbarPlugin.tsx)
- [packages/ui/components/editor/plugins/customEnterKeyPlugin.tsx](packages/ui/components/editor/plugins/customEnterKeyPlugin.tsx)
- [packages/ui/components/editor/stylesEditor.css](packages/ui/components/editor/stylesEditor.css)
- [packages/ui/components/editor/types.ts](packages/ui/components/editor/types.ts)
- [packages/ui/components/form/index.ts](packages/ui/components/form/index.ts)
- [packages/ui/components/form/inputs/Input.tsx](packages/ui/components/form/inputs/Input.tsx)
- [packages/ui/components/form/inputs/TextField.tsx](packages/ui/components/form/inputs/TextField.tsx)
- [packages/ui/components/form/inputs/input.test.tsx](packages/ui/components/form/inputs/input.test.tsx)
- [packages/ui/components/form/inputs/types.d.ts](packages/ui/components/form/inputs/types.d.ts)
- [packages/ui/components/form/select/Select.tsx](packages/ui/components/form/select/Select.tsx)
- [packages/ui/components/form/select/components.tsx](packages/ui/components/form/select/components.tsx)
- [packages/ui/components/form/select/types.ts](packages/ui/components/form/select/types.ts)
- [packages/ui/components/form/switch/Switch.tsx](packages/ui/components/form/switch/Switch.tsx)
- [packages/ui/components/form/toggleGroup/BooleanToggleGroup.tsx](packages/ui/components/form/toggleGroup/BooleanToggleGroup.tsx)
- [packages/ui/components/navigation/index.ts](packages/ui/components/navigation/index.ts)

</details>



The `@calcom/ui` package is a shared collection of reusable React components designed to provide a consistent visual language across the Cal.diy monorepo. It is utilized by both the main web application (`apps/web`) and the platform atoms (`packages/atoms`).

The library leverages **Tailwind CSS** for styling, **Radix UI** for accessible primitives, and **class-variance-authority (CVA)** for managing component variants and states.

## Component Architecture

The library is organized into functional categories, ranging from basic input primitives to complex compound components like the rich text editor and dialog systems.

### Visual Identity & Code Association
The following diagram maps the conceptual UI elements to their corresponding implementations within the `@calcom/ui` workspace.

**UI Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Clickable Action"]
        B["User Input Field"]
        C["Modal Overlay"]
        D["Selection List"]
        E["Rich Formatting"]
    end

    subgraph "Code Entity Space (@calcom/ui)"
        A --> B1["Button"]
        B --> T1["TextField"]
        B --> T2["PasswordField"]
        C --> D1["Dialog"]
        C --> D2["DialogContent"]
        D --> S1["Select"]
        E --> ED["Editor (Lexical)"]
    end

    style B1 stroke-width:2px
    style T1 stroke-width:2px
    style D1 stroke-width:2px
    style ED stroke-width:2px
```
**Sources:** [packages/ui/components/dialog/Dialog.tsx:16-31](), [packages/ui/components/form/inputs/TextField.tsx:14-54](), [packages/ui/components/editor/Editor.tsx:37-57](), [packages/ui/components/form/inputs/Input.tsx:16-55]()

## Core Component Groups

### Form Components & Input Primitives
Cal.diy uses a robust set of form primitives that integrate with `react-hook-form`. These include basic `Input` and `TextField` components, as well as specialized pickers.

*   **TextField & Input**: Base input styles are defined using CVA in `inputStyles` to ensure consistent borders, rings, and focus states [packages/ui/components/form/inputs/TextField.tsx:14-54]().
*   **Specialized Inputs**: Includes `PasswordField` with visibility toggles [packages/ui/components/form/inputs/Input.tsx:16-55](), `EmailField` [packages/ui/components/form/inputs/Input.tsx:71-83](), and `TextAreaField` [packages/ui/components/form/inputs/Input.tsx:105-138]().
*   **Select**: A wrapper around `react-select` that uses custom `OptionComponent` and `ControlComponent` to match the design system [packages/ui/components/form/select/Select.tsx:49-125](), [packages/ui/components/form/select/components.tsx:39-89]().
*   **Switch**: Accessible toggle component built on `@radix-ui/react-switch` [packages/ui/components/form/switch/Switch.tsx:53-87]().

For detailed documentation on properties and usage, see **[Form Components & Input Primitives (#10.1)]**.

### Dialogs & Navigation
Modal interactions and layout navigation are handled by standardized components to maintain user context.

*   **Dialog System**: Built on `@radix-ui/react-dialog`, providing `DialogContent` with two primary modes: `creation` (standard) and `confirmation` (icon + message layout) [packages/ui/components/dialog/Dialog.tsx:92-112]().
*   **Dialog Footer**: Standardized sticky footer for action buttons [packages/ui/components/dialog/Dialog.tsx:151-165]().

For details on modal flows and tabbed navigation, see **[Dialogs, Navigation & Rich Text Editor (#10.2)]**.

### Rich Text Editor
The `Editor` component is a sophisticated implementation based on **Lexical**. It supports:
*   **Markdown**: Integration via `MarkdownShortcutPlugin` with configurable transformers [packages/ui/components/editor/Editor.tsx:113-122]().
*   **Variable Injection**: Allows users to insert dynamic placeholders (e.g., `{EVENT_NAME}`) via `AddVariablesDropdown` and `AddVariablesPlugin` [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx:19-100](), [packages/ui/components/editor/Editor.tsx:111-111]().
*   **Toolbar**: A comprehensive formatting bar including block types (Headings, Lists) and link editing [packages/ui/components/editor/plugins/ToolbarPlugin.tsx:42-49](), [packages/ui/components/editor/plugins/ToolbarPlugin.tsx:85-225]().

For implementation details, see **[Dialogs, Navigation & Rich Text Editor (#10.2)]**.

## Design System Integration

The library relies on a central theme and utility functions to manage styles.

### Theming & Styling
Styling is utility-first via Tailwind. Components use the `classNames` utility to resolve conflicting classes. CVA (Class Variance Authority) is used to define component variants like size and state [packages/ui/components/form/inputs/TextField.tsx:14-54]().

**Component Style Generation**
```mermaid
graph LR
    subgraph "Style Definition"
        CVA["cva() definition"]
    end
    
    subgraph "Runtime Application"
        Props["Component Props (size, variant)"] --> Fn["inputStyles(props)"]
        Fn --> Final["Tailwind String"]
    end
    
    CVA -.-> Fn
```
**Sources:** [packages/ui/components/form/inputs/TextField.tsx:14-54](), [packages/ui/components/dialog/Dialog.tsx:16-31]()

### Shared Logic & Feature Components
Some UI components bridge the gap between pure UI and features. For example, `UsernameAvailability` dynamically switches between `UsernameTextfield` and `PremiumTextfield` based on user status and self-hosting configuration [apps/web/components/ui/UsernameAvailability/index.tsx:36-42]().

**Sources:**
- [packages/ui/components/dialog/Dialog.tsx]()
- [packages/ui/components/form/inputs/TextField.tsx]()
- [packages/ui/components/form/inputs/Input.tsx]()
- [packages/ui/components/form/select/Select.tsx]()
- [packages/ui/components/form/select/components.tsx]()
- [packages/ui/components/form/switch/Switch.tsx]()
- [packages/ui/components/editor/Editor.tsx]()
- [packages/ui/components/editor/plugins/ToolbarPlugin.tsx]()
- [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx]()
- [apps/web/components/ui/UsernameAvailability/index.tsx]()

---

# Page: Form Components & Input Primitives

# Form Components & Input Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/components/settings/TravelScheduleModal.tsx](apps/web/components/settings/TravelScheduleModal.tsx)
- [apps/web/modules/settings/my-account/general-skeleton.tsx](apps/web/modules/settings/my-account/general-skeleton.tsx)
- [apps/web/playwright/icons.e2e.ts](apps/web/playwright/icons.e2e.ts)
- [apps/web/playwright/icons.e2e.ts-snapshots/icons--calcom-web-linux.png](apps/web/playwright/icons.e2e.ts-snapshots/icons--calcom-web-linux.png)
- [apps/web/public/icons/sprite.svg](apps/web/public/icons/sprite.svg)
- [packages/coss-ui/migration_guide.md](packages/coss-ui/migration_guide.md)
- [packages/coss-ui/radix_shadcn_migration_guide.md](packages/coss-ui/radix_shadcn_migration_guide.md)
- [packages/lib/hooks/useUserAgentData.test.ts](packages/lib/hooks/useUserAgentData.test.ts)
- [packages/lib/hooks/useUserAgentData.ts](packages/lib/hooks/useUserAgentData.ts)
- [packages/ui/components/address/index.ts](packages/ui/components/address/index.ts)
- [packages/ui/components/badge/index.ts](packages/ui/components/badge/index.ts)
- [packages/ui/components/button/Button.tsx](packages/ui/components/button/Button.tsx)
- [packages/ui/components/card/FormCard.tsx](packages/ui/components/card/FormCard.tsx)
- [packages/ui/components/dropdown/Dropdown.tsx](packages/ui/components/dropdown/Dropdown.tsx)
- [packages/ui/components/dropdown/index.ts](packages/ui/components/dropdown/index.ts)
- [packages/ui/components/form/date-range-picker/Calendar.tsx](packages/ui/components/form/date-range-picker/Calendar.tsx)
- [packages/ui/components/form/date-range-picker/DateRangePicker.tsx](packages/ui/components/form/date-range-picker/DateRangePicker.tsx)
- [packages/ui/components/form/date-range-picker/dateRangeLogic.test.ts](packages/ui/components/form/date-range-picker/dateRangeLogic.test.ts)
- [packages/ui/components/form/date-range-picker/dateRangeLogic.ts](packages/ui/components/form/date-range-picker/dateRangeLogic.ts)
- [packages/ui/components/form/datepicker/datepicker.test.tsx](packages/ui/components/form/datepicker/datepicker.test.tsx)
- [packages/ui/components/form/index.ts](packages/ui/components/form/index.ts)
- [packages/ui/components/form/inputs/Input.tsx](packages/ui/components/form/inputs/Input.tsx)
- [packages/ui/components/form/inputs/TextField.tsx](packages/ui/components/form/inputs/TextField.tsx)
- [packages/ui/components/form/inputs/input.test.tsx](packages/ui/components/form/inputs/input.test.tsx)
- [packages/ui/components/form/inputs/types.d.ts](packages/ui/components/form/inputs/types.d.ts)
- [packages/ui/components/form/select/Select.tsx](packages/ui/components/form/select/Select.tsx)
- [packages/ui/components/form/switch/Switch.tsx](packages/ui/components/form/switch/Switch.tsx)
- [packages/ui/components/form/toggleGroup/BooleanToggleGroup.tsx](packages/ui/components/form/toggleGroup/BooleanToggleGroup.tsx)
- [packages/ui/components/icon/icon-list.mjs](packages/ui/components/icon/icon-list.mjs)
- [packages/ui/components/icon/icon-names.ts](packages/ui/components/icon/icon-names.ts)
- [packages/ui/components/image-uploader/BannerUploader.tsx](packages/ui/components/image-uploader/BannerUploader.tsx)
- [packages/ui/components/image-uploader/ImageUploader.tsx](packages/ui/components/image-uploader/ImageUploader.tsx)
- [packages/ui/components/navigation/index.ts](packages/ui/components/navigation/index.ts)

</details>



This page documents the shared UI components used for data entry and form construction within the Cal.diy monorepo. These components are primarily located in `@calcom/ui` and are designed to be accessible, localized, and integrated with `react-hook-form`.

## Button

The `Button` component is a polymorphic primitive that can render as either an HTML `<button>` or a Next.js `<Link>`. It uses `class-variance-authority` (CVA) to manage visual states and variants.

### Implementation Details
- **Polymorphism**: If an `href` prop is provided, it renders a Next.js `Link`; otherwise, it renders a standard `button` [packages/ui/components/button/Button.tsx:36-40]().
- **Styling**: Variants are defined using `buttonClasses`, which handles `primary`, `secondary`, `minimal`, and `destructive` color schemes, as well as `xs`, `sm`, `base`, and `lg` sizes [packages/ui/components/button/Button.tsx:42-156]().
- **Icons**: Supports `StartIcon`, `EndIcon`, and `CustomStartIcon` for flexible icon placement. Icons are referenced by name from the generated `IconName` type [packages/ui/components/button/Button.tsx:19-23](), [packages/ui/components/icon/icon-names.ts:3-159]().

### Button State Mapping
| State | CSS Classes / Logic | Source |
| :--- | :--- | :--- |
| **Loading** | `cursor-wait`, reduces opacity based on variant | [packages/ui/components/button/Button.tsx:157-186]() |
| **Disabled** | `disabled:cursor-not-allowed`, `disabled:opacity-30` | [packages/ui/components/button/Button.tsx:43-65]() |
| **Variant: FAB** | `rounded-full`, specific min-width/height for mobile | [packages/ui/components/button/Button.tsx:49]() |

**Sources:** [packages/ui/components/button/Button.tsx:1-219](), [packages/ui/components/icon/icon-names.ts:1-160]()

---

## Input & TextField

Cal.diy distinguishes between raw `Input` primitives and `InputField` components which include labels, hints, and error states.

### TextField Hierarchy
1.  **`inputStyles`**: A CVA function defining the base tailwind classes for all text-based inputs (border, focus rings, padding) [packages/ui/components/form/inputs/TextField.tsx:14-54]().
2.  **`Input`**: A thin wrapper around the native `<input>` element using `inputStyles` [packages/ui/components/form/inputs/TextField.tsx:56-67]().
3.  **`InputField`**: A complex component that manages:
    *   **Add-ons**: Leading (`addOnLeading`) and trailing (`addOnSuffix`) elements inside the input border [packages/ui/components/form/inputs/TextField.tsx:116-117]().
    *   **Labels**: Integrated `Label` component with support for "Required" asterisks [packages/ui/components/form/inputs/TextField.tsx:144-155]().
    *   **Localization**: Automatic placeholder and label resolution using the `useLocale` hook [packages/ui/components/form/inputs/TextField.tsx:105-114]().

### Specialized Inputs
*   **`PasswordField`**: Includes a toggle to show/hide characters using `EyeIcon` and `EyeOffIcon` [packages/ui/components/form/inputs/Input.tsx:16-55]().
*   **`EmailField` / `NumberInput`**: Pre-configured with appropriate `type` and `inputMode` [packages/ui/components/form/inputs/Input.tsx:57-83](), [packages/ui/components/form/inputs/Input.tsx:140-152]().
*   **`TextAreaField`**: A multi-line variant that uses the `TextArea` primitive and integrates with `react-hook-form` context for error display [packages/ui/components/form/inputs/Input.tsx:105-138]().

**Sources:** [packages/ui/components/form/inputs/TextField.tsx:1-237](), [packages/ui/components/form/inputs/Input.tsx:1-167]()

---

## Select & MultiSelect

The selection components are built on top of `react-select` but heavily customized to match the Cal.diy design system.

### Components
*   **`Select`**: The base wrapper for `ReactSelect`. It uses `getReactSelectProps` to inject custom theme logic and tailwind classes into the `react-select` internal elements (control, menu, option, etc.) [packages/ui/components/form/select/Select.tsx:14-125]().
*   **`SelectField`**: Combines `Select` with a `Label` and error container [packages/ui/components/form/select/Select.tsx:127-160]().
*   **`SelectWithValidation`**: A specialized version that uses a hidden input to support native HTML5 form validation for custom select components [packages/ui/components/form/select/Select.tsx:165-201]().

**Sources:** [packages/ui/components/form/select/Select.tsx:1-201]()

---

## Switches & Toggles

### Switch
The `Switch` component is built using `@radix-ui/react-switch`.
- **Logic**: Supports `labelOnLeading` to flip the position of the label relative to the toggle [packages/ui/components/form/switch/Switch.tsx:35]().
- **Variants**: Includes a `size="sm"` variant for tight UIs like table rows [packages/ui/components/form/switch/Switch.tsx:57]().
- **Styling**: Uses `data-[state=checked]` attributes to transition colors and thumb positions [packages/ui/components/form/switch/Switch.tsx:58-70]().

**Sources:** [packages/ui/components/form/switch/Switch.tsx:1-87]()

---

## Date & Range Pickers

These components utilize `react-day-picker` for the calendar logic and `@radix-ui/react-popover` for the floating UI.

### DateRangePicker (`DatePickerWithRange`)
Manages a start and end date selection flow.
- **Selection Logic**: Uses `calculateNewDateRange` to determine if a click should set the start date, the end date, or reset the range [packages/ui/components/form/date-range-picker/DateRangePicker.tsx:43-51]().
- **Hover Effects**: Highlights the potential range as the user hovers over dates after selecting a start date using `hoverRangeModifier` [packages/ui/components/form/date-range-picker/DateRangePicker.tsx:65-76]().
- **Calendar UI**: The `Calendar` component wraps `DayPicker` and styles it using `buttonClasses` from the primary Button component [packages/ui/components/form/date-range-picker/Calendar.tsx:12-73]().

### Data Flow: Date Selection
```mermaid
graph TD
    subgraph "UI Space"
        A["User Clicks Day in Calendar.tsx"] --> B["handleDayClick(date) in DateRangePicker.tsx"]
    end
    
    subgraph "Logic Space"
        B --> C["calculateNewDateRange (dateRangeLogic.ts)"]
        C --> D["onDatesChange({startDate, endDate})"]
    end
    
    subgraph "State Space"
        D --> E["Parent Component State"]
        E --> F["Calendar Component (re-render)"]
    end
```
**Sources:** [packages/ui/components/form/date-range-picker/DateRangePicker.tsx:11-142](), [packages/ui/components/form/date-range-picker/Calendar.tsx:1-74]()

---

## ImageUploader

A comprehensive component for uploading and cropping images (e.g., avatars).

- **Cropping**: Uses `react-easy-crop` to allow users to zoom and pan their images via `CropContainer` [packages/ui/components/image-uploader/ImageUploader.tsx:32-70]().
- **File Handling**: Uses a custom `useFileReader` hook to read files as Data URLs. It enforces a 5MB size limit [packages/ui/components/image-uploader/ImageUploader.tsx:87-104]().
- **Processing**: The `getCroppedImg` function uses a `canvas` element to perform the actual crop. It maintains a `MAX_IMAGE_SIZE` of 512px and disables `imageSmoothingEnabled` to avoid blurriness during the anti-aliasing process [packages/ui/components/image-uploader/ImageUploader.tsx:189-208]().

**Sources:** [packages/ui/components/image-uploader/ImageUploader.tsx:1-208]()

---

## Form Layout: FormCard

`FormCard` is a layout primitive used to group related form fields into a visually distinct container.

### Features
- **Collapsible**: Users can toggle the visibility of the card's body via `onOpenChange` [packages/ui/components/card/FormCard.tsx:128-132]().
- **Actions**: Supports field-level actions like `deleteField` and `duplicateField` [packages/ui/components/card/FormCard.tsx:18-91]().
- **Reordering**: Includes `moveUp` and `moveDown` buttons for list-based forms [packages/ui/components/card/FormCard.tsx:136-153]().

### FormCard Component Mapping
```mermaid
graph LR
    subgraph "FormCard Container (FormCard.tsx)"
        H["Header (Label + Actions)"]
        B["FormCardBody (Children)"]
    end
    
    H --> L["Label (TextField.tsx)"]
    H --> D["Dropdown (Dropdown.tsx)"]
    H --> C["Collapse Toggle (Switch.tsx)"]
    
    B --> F["Form Fields (Input, Select, etc.)"]
```
**Sources:** [packages/ui/components/card/FormCard.tsx:93-221](), [packages/ui/components/dropdown/Dropdown.tsx:10-165]()

---

# Page: Dialogs, Navigation & Rich Text Editor

# Dialogs, Navigation & Rich Text Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(use-page-wrapper)/refer/page.tsx](apps/web/app/(use-page-wrapper)/refer/page.tsx)
- [apps/web/app/(use-page-wrapper)/settings/(admin-layout)/admin/flags/page.tsx](apps/web/app/(use-page-wrapper)/settings/(admin-layout)/admin/flags/page.tsx)
- [apps/web/components/getting-started/components/CreateEventsOnCalendarSelect.tsx](apps/web/components/getting-started/components/CreateEventsOnCalendarSelect.tsx)
- [apps/web/components/ui/UsernameAvailability/PremiumTextfield.tsx](apps/web/components/ui/UsernameAvailability/PremiumTextfield.tsx)
- [apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx](apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx)
- [apps/web/components/ui/UsernameAvailability/index.tsx](apps/web/components/ui/UsernameAvailability/index.tsx)
- [apps/web/modules/bookings/components/DatePicker.test.tsx](apps/web/modules/bookings/components/DatePicker.test.tsx)
- [apps/web/modules/data-table/components/DataTable.tsx](apps/web/modules/data-table/components/DataTable.tsx)
- [apps/web/modules/event-types/components/EventTypeLayout.tsx](apps/web/modules/event-types/components/EventTypeLayout.tsx)
- [apps/web/modules/event-types/components/locations/CalVideoSettings.tsx](apps/web/modules/event-types/components/locations/CalVideoSettings.tsx)
- [apps/web/modules/settings/my-account/appearance-view.tsx](apps/web/modules/settings/my-account/appearance-view.tsx)
- [apps/web/playwright/change-password.e2e.ts](apps/web/playwright/change-password.e2e.ts)
- [apps/web/playwright/change-theme.e2e.ts](apps/web/playwright/change-theme.e2e.ts)
- [packages/app-store/_components/AppCategoryNavigation.tsx](packages/app-store/_components/AppCategoryNavigation.tsx)
- [packages/app-store/stripepayment/lib/getCustomerAndCheckoutSession.ts](packages/app-store/stripepayment/lib/getCustomerAndCheckoutSession.ts)
- [packages/features/eventtypes/components/AssignAllTeamMembers.tsx](packages/features/eventtypes/components/AssignAllTeamMembers.tsx)
- [packages/features/eventtypes/components/CheckedTeamSelect.tsx](packages/features/eventtypes/components/CheckedTeamSelect.tsx)
- [packages/features/eventtypes/components/ChildrenEventTypeSelect.tsx](packages/features/eventtypes/components/ChildrenEventTypeSelect.tsx)
- [packages/features/settings/ThemeLabel.tsx](packages/features/settings/ThemeLabel.tsx)
- [packages/lib/components/ServerTrans.tsx](packages/lib/components/ServerTrans.tsx)
- [packages/lib/hooks/useUrlMatchesCurrentUrl.ts](packages/lib/hooks/useUrlMatchesCurrentUrl.ts)
- [packages/prisma/migrations/20241031084229_add_reassign_by_column_to_booking/migration.sql](packages/prisma/migrations/20241031084229_add_reassign_by_column_to_booking/migration.sql)
- [packages/trpc/server/routers/loggedInViewer/stripeCustomer.handler.ts](packages/trpc/server/routers/loggedInViewer/stripeCustomer.handler.ts)
- [packages/ui/components/dialog/ConfirmationDialogContent.tsx](packages/ui/components/dialog/ConfirmationDialogContent.tsx)
- [packages/ui/components/dialog/Dialog.tsx](packages/ui/components/dialog/Dialog.tsx)
- [packages/ui/components/dialog/dialog.test.tsx](packages/ui/components/dialog/dialog.test.tsx)
- [packages/ui/components/editor/Editor.test.tsx](packages/ui/components/editor/Editor.test.tsx)
- [packages/ui/components/editor/Editor.tsx](packages/ui/components/editor/Editor.tsx)
- [packages/ui/components/editor/ExampleTheme.ts](packages/ui/components/editor/ExampleTheme.ts)
- [packages/ui/components/editor/index.ts](packages/ui/components/editor/index.ts)
- [packages/ui/components/editor/nodes/VariableNode.test.ts](packages/ui/components/editor/nodes/VariableNode.test.ts)
- [packages/ui/components/editor/plugins/AddVariablesDropdown.test.tsx](packages/ui/components/editor/plugins/AddVariablesDropdown.test.tsx)
- [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx](packages/ui/components/editor/plugins/AddVariablesDropdown.tsx)
- [packages/ui/components/editor/plugins/AutoLinkPlugin.test.tsx](packages/ui/components/editor/plugins/AutoLinkPlugin.test.tsx)
- [packages/ui/components/editor/plugins/CustomEnterKeyPlugin.test.tsx](packages/ui/components/editor/plugins/CustomEnterKeyPlugin.test.tsx)
- [packages/ui/components/editor/plugins/EditablePlugin.test.tsx](packages/ui/components/editor/plugins/EditablePlugin.test.tsx)
- [packages/ui/components/editor/plugins/EditablePlugin.tsx](packages/ui/components/editor/plugins/EditablePlugin.tsx)
- [packages/ui/components/editor/plugins/ToolbarPlugin.test.tsx](packages/ui/components/editor/plugins/ToolbarPlugin.test.tsx)
- [packages/ui/components/editor/plugins/ToolbarPlugin.tsx](packages/ui/components/editor/plugins/ToolbarPlugin.tsx)
- [packages/ui/components/editor/plugins/customEnterKeyPlugin.tsx](packages/ui/components/editor/plugins/customEnterKeyPlugin.tsx)
- [packages/ui/components/editor/stylesEditor.css](packages/ui/components/editor/stylesEditor.css)
- [packages/ui/components/editor/types.ts](packages/ui/components/editor/types.ts)
- [packages/ui/components/form/select/components.tsx](packages/ui/components/form/select/components.tsx)
- [packages/ui/components/form/select/types.ts](packages/ui/components/form/select/types.ts)
- [packages/ui/components/navigation/tabs/HorizontalTabItem.tsx](packages/ui/components/navigation/tabs/HorizontalTabItem.tsx)
- [packages/ui/components/navigation/tabs/HorizontalTabs.tsx](packages/ui/components/navigation/tabs/HorizontalTabs.tsx)
- [packages/ui/components/navigation/tabs/VerticalTabItem.tsx](packages/ui/components/navigation/tabs/VerticalTabItem.tsx)
- [packages/ui/components/navigation/tabs/VerticalTabs.tsx](packages/ui/components/navigation/tabs/VerticalTabs.tsx)
- [packages/ui/components/navigation/tabs/navigation.test.tsx](packages/ui/components/navigation/tabs/navigation.test.tsx)
- [packages/ui/components/toast/showToast.tsx](packages/ui/components/toast/showToast.tsx)
- [packages/ui/components/toast/toast.test.tsx](packages/ui/components/toast/toast.test.tsx)
- [packages/ui/styles/useCalcomTheme.tsx](packages/ui/styles/useCalcomTheme.tsx)

</details>



This section covers the core interactive UI components used across the Cal.diy platform, focusing on modal dialogs, complex rich text editing via Lexical, navigation structures, and user feedback mechanisms like toast notifications.

## Dialogs & Confirmation Modals

Cal.diy utilizes a robust dialog system built on top of `@radix-ui/react-dialog`. The implementation is split into generic `Dialog` structures and specialized layouts for standardized action prompts.

### Dialog Implementation
The base `Dialog` component acts as a wrapper for Radix primitives, providing consistent styling via `class-variance-authority` (CVA) [packages/ui/components/dialog/Dialog.tsx:16-31]().

Key components include:
- **DialogContent**: Supports two main modes: `creation` (standard form layout) and `confirmation` (includes an icon and side-by-side header layout) [packages/ui/components/dialog/Dialog.tsx:92-112](). It includes a `preventCloseOnOutsideClick` prop to disable closing the modal during critical background operations [packages/ui/components/dialog/Dialog.tsx:52-52]().
- **DialogHeader**: Standardized title and subtitle rendering [packages/ui/components/dialog/Dialog.tsx:125-143]().
- **DialogFooter**: A sticky or non-sticky container for action buttons, often separated by a divider [packages/ui/components/dialog/Dialog.tsx:151-165]().
- **DialogClose**: A wrapper for the `Button` component that triggers the Radix close primitive, defaulting to a "minimal" color variant [packages/ui/components/dialog/Dialog.tsx:177-201]().

### Username Change Confirmation
A practical implementation of the `confirmation` dialog type is found in the username change flow. When a user attempts to update their handle, a dialog is triggered to show the "Current Username" vs "New Username" before committing the mutation [apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx:165-192]().

**Action Confirmation Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant C as UsernameTextfield
    participant D as Dialog (type="confirmation")
    participant T as tRPC Router (viewer.me.updateProfile)

    U->>C: Click "Update" Button
    C->>D: setOpenDialogSaveUsername(true)
    D-->>U: Show Modal (Current vs New Username)
    U->>D: Click "Confirm" in Footer
    D->>C: updateUsername()
    C->>T: mutate({ username })
    T-->>C: onSuccess
    C->>D: setOpenDialogSaveUsername(false)
```
Sources: [packages/ui/components/dialog/Dialog.tsx:56-118](), [apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx:73-114](), [apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx:165-200]()

---

## Rich Text Editor (Lexical)

The platform uses a customized **Lexical** editor for all rich text input, such as event descriptions and email templates. It is configured in `Editor.tsx` [packages/ui/components/editor/Editor.tsx:59-129]().

### Core Configuration
The editor is initialized with a specific set of nodes including `HeadingNode`, `ListNode`, `LinkNode`, and a custom `VariableNode` for dynamic placeholders [packages/ui/components/editor/Editor.tsx:43-56]().

### Plugins
The editor's functionality is extended through several internal and Lexical-provided plugins:
- **ToolbarPlugin**: Provides formatting controls (Bold, Italic, Lists, Links) and the variable injector [packages/ui/components/editor/plugins/ToolbarPlugin.tsx:230-260](). It also includes a `FloatingLinkEditor` for inline link management [packages/ui/components/editor/plugins/ToolbarPlugin.tsx:85-225]().
- **AddVariablesPlugin**: Handles the logic for inserting dynamic variables into the text [packages/ui/components/editor/Editor.tsx:111-111]().
- **CustomEnterKeyPlugin**: Customizes behavior when the Enter key is pressed, particularly for list handling [packages/ui/components/editor/Editor.tsx:110-110]().
- **MarkdownShortcutPlugin**: Enables markdown-like shortcuts (e.g., typing `# ` for a heading) [packages/ui/components/editor/Editor.tsx:113-122]().

### AddVariablesDropdown
This component allows users to search and insert dynamic variables (e.g., `{EVENT_TITLE}`). It features:
- **Fuzzy Search**: Filters variables based on key, name, or info text [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx:46-55]().
- **Keyboard Navigation**: Supports `ArrowUp`, `ArrowDown`, and `Enter` for selection within the dropdown [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx:63-98]().

**Editor Variable Injection Logic**
```mermaid
graph TD
    subgraph "Lexical Editor Space"
        E["Editor Component"] --> TP["ToolbarPlugin"]
        TP --> AVD["AddVariablesDropdown"]
        AVD --> VN["VariableNode"]
    end

    subgraph "Data Space"
        V["Variables Array"] --> AVD
        T["Translation (i18n)"] --> AVD
    end

    AVD -- "props.addVariable(t(variable))" --> TP
    TP -- "editor.dispatchCommand" --> VN
```
Sources: [packages/ui/components/editor/Editor.tsx:37-57](), [packages/ui/components/editor/plugins/AddVariablesDropdown.tsx:19-100](), [packages/ui/components/editor/plugins/ToolbarPlugin.tsx:34-48]()

---

## Navigation & Tabs

Cal.diy uses vertical and horizontal tab systems for settings and complex configuration views.

### Vertical Navigation
`VerticalTabItem` is the building block for the sidebar navigation (e.g., in Settings). It supports:
- **Nested Children**: Recursive rendering of sub-navigation items [packages/ui/components/navigation/tabs/VerticalTabItem.tsx:110-112]().
- **Active State Detection**: Uses `useUrlMatchesCurrentUrl` to highlight the current route [packages/ui/components/navigation/tabs/VerticalTabItem.tsx:47-47]().
- **External Links**: Automatically appends an `external-link` icon if the link is external [packages/ui/components/navigation/tabs/VerticalTabItem.tsx:89-89]().

### CheckedTeamSelect
A specialized navigation/selection component used in team event type configuration. It allows selecting team members and immediately editing their `priority` or `weight` via secondary dialogs [packages/features/eventtypes/components/CheckedTeamSelect.tsx:137-170]().

Sources: [packages/ui/components/navigation/tabs/VerticalTabItem.tsx:37-117](), [packages/features/eventtypes/components/CheckedTeamSelect.tsx:52-187]()

---

## Toast Notifications

Cal.diy uses the `sonner` library for toast notifications, wrapped in a `showToast` utility function to enforce platform-specific styling and variants [packages/ui/components/toast/showToast.tsx:76-100]().

### Variants
Three primary variants are supported, each with distinct visual styling and icons:
| Variant | Component | Color/Icon |
| :--- | :--- | :--- |
| `success` | `SuccessToast` | Green/Inverted / `CheckIcon` |
| `warning` | `WarningToast` | Orange / `InfoIcon` |
| `error` | `ErrorToast` | Red / `InfoIcon` |

The `showToast` function defaults to a duration of 6000ms and a `bottom-center` position [packages/ui/components/toast/showToast.tsx:72-83]().

Sources: [packages/ui/components/toast/showToast.tsx:12-70](), [packages/ui/components/toast/showToast.tsx:76-100]()

---

## Username Availability Fields

The platform provides complex text fields for username selection, handling both standard and premium (paid) usernames.

- **UsernameTextfield**: Uses a debounced hook (`useDebounce`) to check availability via `fetchUsername` as the user types [apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx:51-71]().
- **PremiumTextfield**: Integrates with Stripe to handle "Reserve" actions for premium usernames. It checks if a username is "premium" via the same `fetchUsername` utility [apps/web/components/ui/UsernameAvailability/PremiumTextfield.tsx:97-100]().
- **UsernameAvailability (Wrapper)**: A dynamic component that switches between standard and premium inputs based on the `isPremium` prop [apps/web/components/ui/UsernameAvailability/index.tsx:36-42]().

**Username Validation Flow**
```mermaid
graph LR
    Input["User Input"] --> Debounce["useDebounce (600ms)"]
    Debounce --> Fetch["fetchUsername(username)"]
    Fetch --> API["/api/username"]
    API --> Available{"Is Available?"}
    Available -- "Yes" --> UI_Success["Show CheckIcon"]
    Available -- "No" --> UI_Error["Show 'Username Taken'"]
```
Sources: [apps/web/components/ui/UsernameAvailability/UsernameTextfield.tsx:32-158](), [apps/web/components/ui/UsernameAvailability/PremiumTextfield.tsx:55-181](), [apps/web/components/ui/UsernameAvailability/index.tsx:36-91]()

---

# Page: CI/CD, Testing & Observability

# CI/CD, Testing & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/cache-db-key/action.yml](.github/actions/cache-db-key/action.yml)
- [.github/actions/cache-db/action.yml](.github/actions/cache-db/action.yml)
- [.github/workflows/all-checks.yml](.github/workflows/all-checks.yml)
- [.github/workflows/api-v2-production-build.yml](.github/workflows/api-v2-production-build.yml)
- [.github/workflows/api-v2-unit-tests.yml](.github/workflows/api-v2-unit-tests.yml)
- [.github/workflows/cache-clean.yml](.github/workflows/cache-clean.yml)
- [.github/workflows/check-prisma-migrations.yml](.github/workflows/check-prisma-migrations.yml)
- [.github/workflows/check-types.yml](.github/workflows/check-types.yml)
- [.github/workflows/e2e-api-v2.yml](.github/workflows/e2e-api-v2.yml)
- [.github/workflows/e2e-app-store.yml](.github/workflows/e2e-app-store.yml)
- [.github/workflows/e2e-atoms.yml](.github/workflows/e2e-atoms.yml)
- [.github/workflows/e2e-embed-react.yml](.github/workflows/e2e-embed-react.yml)
- [.github/workflows/e2e-embed.yml](.github/workflows/e2e-embed.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/nextjs-bundle-analysis-annotation.yml](.github/workflows/nextjs-bundle-analysis-annotation.yml)
- [.github/workflows/nextjs-bundle-analysis.yml](.github/workflows/nextjs-bundle-analysis.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/production-build-without-database.yml](.github/workflows/production-build-without-database.yml)
- [.github/workflows/setup-db.yml](.github/workflows/setup-db.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [apps/api/v2/jest-e2e.ts](apps/api/v2/jest-e2e.ts)
- [apps/api/v2/jest.config.ts](apps/api/v2/jest.config.ts)
- [apps/web/playwright/apps/analytics/analyticsApps.e2e.ts](apps/web/playwright/apps/analytics/analyticsApps.e2e.ts)
- [apps/web/playwright/booking-duplicate-api-calls.e2e.ts](apps/web/playwright/booking-duplicate-api-calls.e2e.ts)
- [apps/web/playwright/booking-pages.e2e.ts](apps/web/playwright/booking-pages.e2e.ts)
- [apps/web/playwright/booking-phone-autofill.e2e.ts](apps/web/playwright/booking-phone-autofill.e2e.ts)
- [apps/web/playwright/booking-seats.e2e.ts](apps/web/playwright/booking-seats.e2e.ts)
- [apps/web/playwright/dynamic-booking-pages.e2e.ts](apps/web/playwright/dynamic-booking-pages.e2e.ts)
- [apps/web/playwright/event-types.e2e.ts](apps/web/playwright/event-types.e2e.ts)
- [apps/web/playwright/eventType/limit-tab.e2e.ts](apps/web/playwright/eventType/limit-tab.e2e.ts)
- [apps/web/playwright/fixtures/apps.ts](apps/web/playwright/fixtures/apps.ts)
- [apps/web/playwright/fixtures/regularBookings.ts](apps/web/playwright/fixtures/regularBookings.ts)
- [apps/web/playwright/fixtures/users.ts](apps/web/playwright/fixtures/users.ts)
- [apps/web/playwright/lib/fixtures.ts](apps/web/playwright/lib/fixtures.ts)
- [apps/web/playwright/lib/testUtils.ts](apps/web/playwright/lib/testUtils.ts)
- [apps/web/playwright/login.api.e2e.ts](apps/web/playwright/login.api.e2e.ts)
- [apps/web/playwright/manage-booking-questions.e2e.ts](apps/web/playwright/manage-booking-questions.e2e.ts)
- [apps/web/playwright/out-of-office.e2e.ts](apps/web/playwright/out-of-office.e2e.ts)
- [apps/web/playwright/reschedule.e2e.ts](apps/web/playwright/reschedule.e2e.ts)
- [apps/web/playwright/webhook.e2e.ts](apps/web/playwright/webhook.e2e.ts)
- [packages/platform/atoms/event-types/hooks/useTabsNavigations.tsx](packages/platform/atoms/event-types/hooks/useTabsNavigations.tsx)

</details>



This section provides an overview of the infrastructure ensuring code quality, reliability, and operational visibility for the Cal.com platform. The codebase employs a rigorous CI/CD pipeline, a multi-tiered testing strategy (Unit, Integration, and E2E), and production monitoring via Sentry and feature flags.

## CI/CD Pipeline & GitHub Actions

The CI/CD pipeline is orchestrated primarily through GitHub Actions. It utilizes a security-first "Trust Check" gate for pull requests to prevent unauthorized execution of code with access to repository secrets.

*   **Orchestration**: The `pr.yml` workflow acts as the primary entry point, filtering changes and dispatching specialized sub-workflows based on modified files (e.g., API v2, Prisma schema, or web app) [.github/workflows/pr.yml:22-32]().
*   **Efficiency**: The pipeline heavily utilizes custom actions for caching, including `cache-db` to persist database states and `cache-build` to speed up Turborepo execution [.github/workflows/e2e.yml:91-92]().
*   **Bundle Analysis**: Automated analysis of Next.js bundles ensures that pull requests do not introduce significant performance regressions or bloat [.github/workflows/nextjs-bundle-analysis.yml:1-9]().
*   **Release Management**: Changesets are used to manage versioning and automated releases across the monorepo packages.

For details, see [GitHub Actions CI/CD Workflows](#11.1).

### Workflow Orchestration Logic
Title: CI/CD Workflow Dispatch Logic
```mermaid
graph TD
    Trigger["PR Opened/Sync"] --> TrustCheck["trust-check Job"]
    TrustCheck -- "is-trusted == 'true'" --> Yes["Prepare Job"]
    TrustCheck -- "External?" --> RunCILabel["Wait for 'run-ci' label"]
    
    Yes --> Filter["filter-inclusions"]
    Filter -- "has-api-v2-changes" --> API_V2["e2e-api-v2.yml"]
    Filter -- "has-files-requiring-all-checks" --> E2E_Web["e2e.yml"]
    Filter -- "Prisma changes" --> Migrations["check-prisma-migrations.yml"]
    
    E2E_Web --> Shards["Matrix Sharding (1-8)"]
    Shards --> Playwright["yarn e2e"]
```
Sources: [.github/workflows/pr.yml:22-175](), [.github/workflows/e2e.yml:75-78]()

## End-to-End Testing (Playwright)

End-to-End (E2E) testing is the primary defense against regressions in the user-facing booking flows. Tests are written using Playwright and run against a live environment with a real PostgreSQL database.

*   **Fixtures**: The system uses custom fixtures like `users` to programmatically seed test data directly into the database via `prisma`, bypassing the UI for setup [apps/web/playwright/fixtures/users.ts:78-136]().
*   **Test Utilities**: Helpers like `selectFirstAvailableTimeSlotNextMonth` standardize interactions with the Booker UI, mitigating common race conditions [apps/web/playwright/lib/testUtils.ts:116-145]().
*   **Coverage**: Tests cover critical paths including seated bookings [apps/web/playwright/booking-seats.e2e.ts:18-28](), out-of-office logic [apps/web/playwright/out-of-office.e2e.ts:18-37](), and complex form questions [apps/web/playwright/manage-booking-questions.e2e.ts:36-55]().

For details, see [End-to-End Testing with Playwright](#11.2).

## Unit & Integration Testing

The codebase utilizes Vitest for fast, isolated testing of business logic and integration tests that verify interactions between services and the database.

*   **Unit Tests**: Focus on pure functions and isolated services, such as slot calculation logic and notification parsing.
*   **Integration Tests**: Use specialized workflows to run tests for the NestJS-based API v2 and the core `@calcom/lib` packages [.github/workflows/api-v2-unit-tests.yml:1-10](), [.github/workflows/unit-tests.yml:1-10]().
*   **Database Migrations**: Automated checks ensure that Prisma migrations are valid and do not break the schema [.github/workflows/check-prisma-migrations.yml:1-5]().

For details, see [Unit & Integration Testing](#11.3).

## Observability & Production Safety

Cal.com maintains visibility into production health through integrated error tracking, performance monitoring, and runtime configuration.

*   **Error Tracking**: Sentry is integrated across the stack (Server, Client, and Edge) to capture exceptions and performance bottlenecks.
*   **Feature Flags**: A robust flag system (`AppFlags`) allows for gradual feature rollouts. Flags can be applied globally, per-team, or per-user [apps/web/playwright/fixtures/users.ts:31-37]().
*   **Rate Limiting**: Protection mechanisms ensure the scheduling engine is protected from abuse, with tests verifying API login limits and bot detection [apps/web/playwright/login.api.e2e.ts:1-10]().

For details, see [Observability: Sentry, Feature Flags & Rate Limiting](#11.4).

### Observability and Data Flow
Title: Production Observability Stack
```mermaid
graph LR
    subgraph "Application Runtime"
        Web["apps/web"]
        API["apps/api/v2"]
    end

    subgraph "Observability & Control"
        Sentry["Sentry SDK"]
        Flags["FeaturesRepository"]
        Prisma["prisma (PostgreSQL)"]
    end

    Web -->|"captureException"| Sentry
    Web -->|"FeaturesRepository.getFlags"| Flags
    Flags -->|"query"| Prisma
    API -->|"Rate Limiting Guard"| Prisma
```
Sources: [apps/web/playwright/fixtures/users.ts:2-7](), [apps/web/playwright/fixtures/users.ts:31-37]()

## Summary of Testing Infrastructure

| Test Type | Tool | Scope | Execution Trigger |
| :--- | :--- | :--- | :--- |
| **E2E** | Playwright | Full User Flows (Web/Embed) | PR Update (Trusted) |
| **App Store E2E** | Playwright | Integration Plugins | `e2e-app-store.yml` |
| **Integration** | Vitest | Service + Database Logic | `integration-tests.yml` |
| **Unit** | Vitest | Pure Functions / Logic | `unit-tests.yml` |
| **Type Check** | TypeScript | Static Analysis | `check-types.yml` |
| **Bundle Analysis** | nextjs-bundle-analysis | Frontend Performance | `nextjs-bundle-analysis.yml` |

Sources: [.github/workflows/e2e.yml:1-10](), [.github/workflows/unit-tests.yml:1-10](), [.github/workflows/check-types.yml:1-10](), [.github/workflows/nextjs-bundle-analysis.yml:1-9](), [.github/workflows/e2e-app-store.yml:1-5]()

---

# Page: GitHub Actions CI/CD Workflows

# GitHub Actions CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/cache-db-key/action.yml](.github/actions/cache-db-key/action.yml)
- [.github/actions/cache-db/action.yml](.github/actions/cache-db/action.yml)
- [.github/actions/yarn-install/action.yml](.github/actions/yarn-install/action.yml)
- [.github/actions/yarn-playwright-install/action.yml](.github/actions/yarn-playwright-install/action.yml)
- [.github/workflows/all-checks.yml](.github/workflows/all-checks.yml)
- [.github/workflows/api-v2-production-build.yml](.github/workflows/api-v2-production-build.yml)
- [.github/workflows/api-v2-unit-tests.yml](.github/workflows/api-v2-unit-tests.yml)
- [.github/workflows/cache-clean.yml](.github/workflows/cache-clean.yml)
- [.github/workflows/check-prisma-migrations.yml](.github/workflows/check-prisma-migrations.yml)
- [.github/workflows/check-types.yml](.github/workflows/check-types.yml)
- [.github/workflows/cleanup-report.yml](.github/workflows/cleanup-report.yml)
- [.github/workflows/cleanup.yml](.github/workflows/cleanup.yml)
- [.github/workflows/draft-release.yml](.github/workflows/draft-release.yml)
- [.github/workflows/e2e-api-v2.yml](.github/workflows/e2e-api-v2.yml)
- [.github/workflows/e2e-app-store.yml](.github/workflows/e2e-app-store.yml)
- [.github/workflows/e2e-atoms.yml](.github/workflows/e2e-atoms.yml)
- [.github/workflows/e2e-embed-react.yml](.github/workflows/e2e-embed-react.yml)
- [.github/workflows/e2e-embed.yml](.github/workflows/e2e-embed.yml)
- [.github/workflows/e2e-report.yml](.github/workflows/e2e-report.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/i18n.yml](.github/workflows/i18n.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/merge-reports.yml](.github/workflows/merge-reports.yml)
- [.github/workflows/nextjs-bundle-analysis-annotation.yml](.github/workflows/nextjs-bundle-analysis-annotation.yml)
- [.github/workflows/nextjs-bundle-analysis.yml](.github/workflows/nextjs-bundle-analysis.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/production-build-without-database.yml](.github/workflows/production-build-without-database.yml)
- [.github/workflows/publish-report.yml](.github/workflows/publish-report.yml)
- [.github/workflows/setup-db.yml](.github/workflows/setup-db.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [apps/api/v2/jest-e2e.ts](apps/api/v2/jest-e2e.ts)
- [apps/api/v2/jest.config.ts](apps/api/v2/jest.config.ts)
- [apps/web/lib/pages/document/_applyThemeForDocument.test.ts](apps/web/lib/pages/document/_applyThemeForDocument.test.ts)
- [apps/web/lib/pages/document/_applyThemeForDocument.ts](apps/web/lib/pages/document/_applyThemeForDocument.ts)
- [packages/app-store-cli/package.json](packages/app-store-cli/package.json)
- [packages/config/package.json](packages/config/package.json)
- [packages/features/package.json](packages/features/package.json)
- [packages/lib/package.json](packages/lib/package.json)
- [packages/lib/server/service/lingoDotDev.ts](packages/lib/server/service/lingoDotDev.ts)
- [packages/platform/types/package.json](packages/platform/types/package.json)
- [packages/trpc/package.json](packages/trpc/package.json)
- [packages/ui/package.json](packages/ui/package.json)

</details>



The Cal.diy codebase utilizes a sophisticated CI/CD pipeline built on GitHub Actions to manage a high-scale monorepo. The system is designed around an orchestrator pattern that balances security (for external contributions) with execution efficiency through aggressive caching and conditional dispatching.

## Workflow Orchestration

The primary entry point for pull requests is the `pr.yml` workflow. It acts as an orchestrator, managing security gates and determining which specialized sub-workflows need to execute based on file changes.

### Security Gate: Trust Check
Because the CI environment handles sensitive secrets (e.g., `DATABASE_URL`, `STRIPE_PRIVATE_KEY`), a security gate called `trust-check` is implemented in `[.github/workflows/pr.yml:24-160]()`.

1.  **Trusted Associations**: PRs from `OWNER`, `MEMBER`, or `COLLABORATOR` are automatically trusted `[.github/workflows/pr.yml:82-86]()`.
2.  **Write Access Verification**: The script explicitly checks if the author has `admin`, `maintain`, or `write` permissions via the GitHub API `[.github/workflows/pr.yml:65-77]()`.
3.  **The `run-ci` Label**: For external contributors, a maintainer must apply the `run-ci` label. The workflow validates that the label was added *after* the latest commit SHA to prevent attackers from pushing malicious code to a PR that was previously approved `[.github/workflows/pr.yml:99-156]()`.

### Conditional Dispatch
The `prepare` job in `pr.yml` uses path filtering to set outputs that control subsequent jobs:
*   `has-api-v2-changes`: Triggers API v2 specific tests `[.github/workflows/pr.yml:170]()`.
*   `has-prisma-changes`: Triggers migration checks `[.github/workflows/pr.yml:171]()`.
*   `run-e2e`: Can be forced via a PR label `[.github/workflows/pr.yml:173]()`.

### CI Orchestration Data Flow
The following diagram illustrates how `pr.yml` coordinates the execution of specialized workflows.

**Workflow Dispatch Logic**
```mermaid
graph TD
    A["pull_request_target Event"] --> B["trust-check Job"]
    B -- "is-trusted == false" --> C["Stop: Await 'run-ci' label"]
    B -- "is-trusted == true" --> D["prepare Job (Path Filtering)"]
    
    D --> E{"Changed Files?"}
    
    E -- "apps/api/v2/**" --> F["e2e-api-v2.yml"]
    E -- "packages/ui/**" --> G["check-types.yml"]
    E -- "prisma/schema.prisma" --> H["check-prisma-migrations.yml"]
    E -- "Always" --> I["unit-tests.yml"]
    
    F --> J["All Checks Gate"]
    G --> J
    H --> J
    I --> J
    J -- "Success" --> K["Merge Allowed"]
```

**Sources:** `[.github/workflows/pr.yml:21-200]()`, `[.github/workflows/e2e-api-v2.yml:1-3]()`

---

## Specialized Workflows

### E2E Testing Suites
End-to-end testing is fragmented into specialized workflows to allow for parallelization and targeted debugging. Most suites utilize a matrix strategy for sharding to reduce total execution time `[.github/workflows/e2e.yml:75-78]()`.

| Workflow | Scope | Key Commands |
| :--- | :--- | :--- |
| `e2e.yml` | Core web application booking flows | `yarn e2e --shard=X/Y` `[.github/workflows/e2e.yml:94]()` |
| `e2e-app-store.yml` | Integrations and App Store logic | `yarn e2e:app-store` `[.github/workflows/e2e-app-store.yml:100]()` |
| `e2e-api-v2.yml` | NestJS-based Platform API v2 | `yarn test:e2e:ci` `[.github/workflows/e2e-api-v2.yml:95]()` |
| `e2e-embed.yml` | Vanilla JS embed package | `yarn e2e:embed` `[.github/workflows/e2e-embed.yml:93]()` |
| `e2e-embed-react.yml`| React-specific embed components | `yarn e2e:embed-react` `[.github/workflows/e2e-embed-react.yml:86]()` |

### Database and Build Caching
To minimize execution time, the repository uses custom composite actions for caching.
*   **`cache-db`**: Caches the Prisma client and local database state to avoid repeated `prisma generate` and migration overhead `[.github/actions/cache-db/action.yml]()`.
*   **`cache-build`**: Caches the `.next` output and Turborepo artifacts `[.github/workflows/production-build-without-database.yml:77]()`.
*   **`yarn-install`**: Standardizes dependency installation across all jobs with consistent caching keys `[.github/actions/yarn-install/action.yml]()`.

### Bundle Analysis
The `nextjs-bundle-analysis.yml` workflow runs on every push to `main` and on PRs. It generates a report using `nextjs-bundle-analysis` to track the impact of changes on the client-side bundle size `[.github/workflows/nextjs-bundle-analysis.yml:62-66]()`. It also includes logic to cleanup old build caches for the branch `[.github/workflows/nextjs-bundle-analysis.yml:74-82]()`.

---

## Release and Maintenance Workflows

### Draft Release Workflow
The `draft-release.yml` workflow automates the versioning and deployment of background tasks.
1.  **Authorization**: It checks the triggering user against a JSON mapping of authorized emails in `RELEASE_USER_EMAILS` `[.github/workflows/draft-release.yml:40-51]()`.
2.  **Trigger.dev Deployment**: Deploys background tasks using `yarn deploy:trigger:ci` and captures the `deploymentVersion` `[.github/workflows/draft-release.yml:65-73]()`.
3.  **Version Synchronization**: Injects the Trigger version into `trigger.version.ts` files for both `apps/web` and `apps/api/v2` to ensure runtime compatibility `[.github/workflows/draft-release.yml:84-97]()`.
4.  **GitHub Release**: Creates a draft release with auto-generated notes using `gh release create` `[.github/workflows/draft-release.yml:109-113]()`.

### Labeler
The `labeler.yml` workflow automatically categorizes PRs based on the modified files. This is critical for the `prepare` job's path-based logic and for maintainer visibility `[.github/workflows/labeler.yml]()`.

**Code Entity to Workflow Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        WEB["apps/web"]
        API["apps/api/v2"]
        SCHEMA["prisma/schema.prisma"]
        FEAT["packages/features"]
    end

    subgraph "Workflows"
        E2E_WEB["e2e.yml"]
        E2E_API["e2e-api-v2.yml"]
        MIGRATE["check-prisma-migrations.yml"]
        RELEASE["draft-release.yml"]
    end

    WEB --> E2E_WEB
    API --> E2E_API
    SCHEMA --> MIGRATE
    FEAT --> RELEASE
```

**Sources:** `[.github/workflows/e2e.yml:45-48]()`, `[.github/workflows/e2e-api-v2.yml:33-36]()`, `[.github/workflows/draft-release.yml:16-17]()`, `[.github/workflows/pr.yml:161-180]()`

---

## Environment Configuration
Workflows share a consistent set of environment variables for database access and third-party integrations. These are typically sourced from GitHub Secrets (prefixed with `CI_`) and Variables.

**Key Environment Variables in CI:**
*   `DATABASE_URL`: The primary connection string for the PostgreSQL service `[.github/workflows/e2e.yml:11]()`.
*   `NEXTAUTH_SECRET`: Used for session signing during E2E tests `[.github/workflows/e2e.yml:23]()`.
*   `TURBO_TOKEN` / `TURBO_TEAM`: Enables remote caching for Turborepo `[.github/workflows/e2e.yml:42-43]()`.
*   `GOOGLE_API_CREDENTIALS`: Used for testing calendar integrations `[.github/workflows/e2e-app-store.yml:18]()`.
*   `STRIPE_PRIVATE_KEY`: Required for testing payment-related flows `[.github/workflows/e2e.yml:37]()`.

**Sources:**
*   `[.github/workflows/pr.yml]()`
*   `[.github/workflows/e2e.yml]()`
*   `[.github/workflows/e2e-api-v2.yml]()`
*   `[.github/workflows/draft-release.yml]()`
*   `[.github/workflows/nextjs-bundle-analysis.yml]()`
*   `[.github/workflows/production-build-without-database.yml]()`
*   `[.github/workflows/e2e-embed-react.yml]()`

---

# Page: End-to-End Testing with Playwright

# End-to-End Testing with Playwright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/v2/src/platform/schedules/schedules_2024_06_11/controllers/schedules.controller.ts](apps/api/v2/src/platform/schedules/schedules_2024_06_11/controllers/schedules.controller.ts)
- [apps/docs/content/installation.mdx](apps/docs/content/installation.mdx)
- [apps/web/components/apps/paypal/Setup.tsx](apps/web/components/apps/paypal/Setup.tsx)
- [apps/web/pagesAndRewritePaths.ts](apps/web/pagesAndRewritePaths.ts)
- [apps/web/playwright/apps/analytics/analyticsApps.e2e.ts](apps/web/playwright/apps/analytics/analyticsApps.e2e.ts)
- [apps/web/playwright/availability.e2e.ts](apps/web/playwright/availability.e2e.ts)
- [apps/web/playwright/booking-duplicate-api-calls.e2e.ts](apps/web/playwright/booking-duplicate-api-calls.e2e.ts)
- [apps/web/playwright/booking-pages.e2e.ts](apps/web/playwright/booking-pages.e2e.ts)
- [apps/web/playwright/booking-phone-autofill.e2e.ts](apps/web/playwright/booking-phone-autofill.e2e.ts)
- [apps/web/playwright/booking-seats.e2e.ts](apps/web/playwright/booking-seats.e2e.ts)
- [apps/web/playwright/dynamic-booking-pages.e2e.ts](apps/web/playwright/dynamic-booking-pages.e2e.ts)
- [apps/web/playwright/event-types.e2e.ts](apps/web/playwright/event-types.e2e.ts)
- [apps/web/playwright/eventType/limit-tab.e2e.ts](apps/web/playwright/eventType/limit-tab.e2e.ts)
- [apps/web/playwright/filter-helpers.ts](apps/web/playwright/filter-helpers.ts)
- [apps/web/playwright/fixtures/apps.ts](apps/web/playwright/fixtures/apps.ts)
- [apps/web/playwright/fixtures/embeds.ts](apps/web/playwright/fixtures/embeds.ts)
- [apps/web/playwright/fixtures/regularBookings.ts](apps/web/playwright/fixtures/regularBookings.ts)
- [apps/web/playwright/fixtures/users.ts](apps/web/playwright/fixtures/users.ts)
- [apps/web/playwright/hash-my-url.e2e.ts](apps/web/playwright/hash-my-url.e2e.ts)
- [apps/web/playwright/lib/fixtures.ts](apps/web/playwright/lib/fixtures.ts)
- [apps/web/playwright/lib/testUtils.ts](apps/web/playwright/lib/testUtils.ts)
- [apps/web/playwright/login.api.e2e.ts](apps/web/playwright/login.api.e2e.ts)
- [apps/web/playwright/manage-booking-questions.e2e.ts](apps/web/playwright/manage-booking-questions.e2e.ts)
- [apps/web/playwright/out-of-office.e2e.ts](apps/web/playwright/out-of-office.e2e.ts)
- [apps/web/playwright/payment-apps.e2e.ts](apps/web/playwright/payment-apps.e2e.ts)
- [apps/web/playwright/reschedule.e2e.ts](apps/web/playwright/reschedule.e2e.ts)
- [apps/web/playwright/webhook.e2e.ts](apps/web/playwright/webhook.e2e.ts)
- [packages/app-store/_utils/stripe.ts](packages/app-store/_utils/stripe.ts)
- [packages/app-store/stripepayment/lib/customer.ts](packages/app-store/stripepayment/lib/customer.ts)
- [packages/app-store/vital/lib/reschedule.ts](packages/app-store/vital/lib/reschedule.ts)
- [packages/app-store/wipemycalother/lib/reschedule.ts](packages/app-store/wipemycalother/lib/reschedule.ts)
- [packages/app-store/wordpress/plugin.php](packages/app-store/wordpress/plugin.php)
- [packages/embeds/embed-core/playwright/tests/preview.e2e.ts](packages/embeds/embed-core/playwright/tests/preview.e2e.ts)
- [packages/embeds/embed-core/preview.html](packages/embeds/embed-core/preview.html)
- [packages/embeds/embed-core/src/ModalBox/ModalBoxHtml.ts](packages/embeds/embed-core/src/ModalBox/ModalBoxHtml.ts)
- [packages/embeds/embed-core/src/preview.ts](packages/embeds/embed-core/src/preview.ts)
- [packages/embeds/embed-core/vite.config.js](packages/embeds/embed-core/vite.config.js)
- [packages/embeds/embed-react/element-click.html](packages/embeds/embed-react/element-click.html)
- [packages/embeds/embed-react/element-click.tsx](packages/embeds/embed-react/element-click.tsx)
- [packages/embeds/embed-react/floating.tsx](packages/embeds/embed-react/floating.tsx)
- [packages/embeds/embed-react/index.html](packages/embeds/embed-react/index.html)
- [packages/embeds/embed-react/inline.html](packages/embeds/embed-react/inline.html)
- [packages/embeds/embed-snippet/src/index.ts](packages/embeds/embed-snippet/src/index.ts)
- [packages/embeds/vite.config.js](packages/embeds/vite.config.js)
- [packages/features/bookings/lib/EventManager.ts](packages/features/bookings/lib/EventManager.ts)
- [packages/features/schedules/components/ScheduleListItem.tsx](packages/features/schedules/components/ScheduleListItem.tsx)
- [packages/lib/getSafeRedirectUrl.test.ts](packages/lib/getSafeRedirectUrl.test.ts)
- [packages/lib/getSafeRedirectUrl.ts](packages/lib/getSafeRedirectUrl.ts)
- [packages/lib/getTldPlus1.ts](packages/lib/getTldPlus1.ts)
- [packages/platform/atoms/event-types/hooks/useTabsNavigations.tsx](packages/platform/atoms/event-types/hooks/useTabsNavigations.tsx)
- [packages/trpc/server/routers/viewer/availability/schedule/duplicate.handler.ts](packages/trpc/server/routers/viewer/availability/schedule/duplicate.handler.ts)
- [packages/trpc/server/routers/viewer/availability/schedule/duplicate.schema.ts](packages/trpc/server/routers/viewer/availability/schedule/duplicate.schema.ts)
- [playwright.config.ts](playwright.config.ts)

</details>



The end-to-end (E2E) testing infrastructure in Cal.diy is built on Playwright and designed to validate complex scheduling flows, including user onboarding, event type configuration, booking lifecycles, and third-party integrations. The system relies on a sophisticated fixture-based architecture to seed the database state and a custom webhook receiver pattern for verifying asynchronous notifications.

## Test Infrastructure & Configuration

The Playwright configuration is centralized in `playwright.config.ts`, defining multiple projects to cover the web application, the app store, and the various embed packages (`embed-core`, `embed-react`).

### Key Configuration Parameters
| Parameter | Description | Source |
| :--- | :--- | :--- |
| `workers` | Scaled to `os.cpus().length` unless `PWDEBUG` is active. | [playwright.config.ts:99-99]() |
| `webServer` | Starts the web app with `NEXT_PUBLIC_IS_E2E=1` on port 3000. | [playwright.config.ts:30-40]() |
| `storageState` | Injected with a default timezone cookie to prevent UI shifts. | [playwright.config.ts:71-82]() |
| `projects` | Separates `@calcom/web`, `@calcom/app-store`, and embed environments. | [playwright.config.ts:116-193]() |

### Code Entity to System Mapping
The following diagram bridges the high-level testing concepts to specific code entities within the `playwright/` directory.

**Testing Entity Map**
```mermaid
graph TD
    subgraph "Fixture Layer"
        Users["createUsersFixture (fixtures/users.ts)"]
        Bookings["bookings (fixtures/bookings.ts)"]
        Emails["emails (fixtures/emails.ts)"]
        Apps["createAppsFixture (fixtures/apps.ts)"]
    end

    subgraph "Helper Layer"
        Utils["testUtils.ts"]
        Loc["localize.ts"]
    end

    subgraph "E2E Suites"
        BookingPages["booking-pages.e2e.ts"]
        EventTypes["event-types.e2e.ts"]
        Webhooks["webhook.e2e.ts"]
        OOO["out-of-office.e2e.ts"]
    end

    Users -->|Seeds DB| BookingPages
    Users -->|Provides Auth| EventTypes
    Utils -->|Selects Slots| BookingPages
    Utils -->|Mitigates Race Conditions| EventTypes
    Webhooks -->|Uses| Utils
    Apps -->|Installs Integrations| EventTypes
```
Sources: [apps/web/playwright/fixtures/users.ts:41-41](), [apps/web/playwright/lib/testUtils.ts:116-145](), [apps/web/playwright/booking-pages.e2e.ts:7-19](), [apps/web/playwright/fixtures/apps.ts:12-12]()

## Custom Fixtures & State Seeding

The core of the testing strategy is the `users` fixture, which allows tests to programmatically create users, teams, and organizations with specific configurations (e.g., feature flags, event types) directly in the database.

### `createUsersFixture`
This fixture handles the lifecycle of test users. It includes methods for:
- **`create`**: Generates a new user with hashed passwords and default feature flags like `bookings-v3` [apps/web/playwright/fixtures/users.ts:29-38]().
- **`deleteAll`**: Used in `afterEach` hooks to maintain a clean database state between tests [apps/web/playwright/booking-pages.e2e.ts:23-25]().
- **`apiLogin`**: Simulates authentication by setting session cookies or performing login actions [apps/web/playwright/fixtures/users.ts:153-153]().

### Team and Event Type Creation
The fixture provides helpers to create complex organizational structures:
- `createTeamAndAddUser`: Configures teams or organizations with specific DNS settings and subteams [apps/web/playwright/fixtures/users.ts:138-169]().
- `createTeamEventType`: Creates event types owned by teams with specific `SchedulingType` (e.g., `COLLECTIVE`, `MANAGED`) [apps/web/playwright/fixtures/users.ts:78-136]().

### `createAppsFixture`
Handles the installation and configuration of App Store integrations during tests.
- **`installAnalyticsApp`**: Automates the installation of analytics tools like GTM to specific event types [apps/web/playwright/fixtures/apps.ts:31-59]().
- **`verifyConferencingApp`**: Validates that a video conferencing app (e.g., Daily, Zoom) is correctly assigned as a location and appears on the success page [apps/web/playwright/fixtures/apps.ts:67-83]().

## Test Utilities & Helper Functions

The `testUtils.ts` file contains critical functions for interacting with the Booker UI and mitigating race conditions during E2E runs.

### Slot Selection & Race Mitigation
One of the most complex parts of E2E testing is selecting available slots without hitting race conditions where the UI hasn't fully loaded the schedule.

- **`selectFirstAvailableTimeSlotNextMonth`**: This function waits for the `incrementMonth` button, listens for the `getSchedule` tRPC response, and ensures the "day" locator is not disabled before clicking [apps/web/playwright/lib/testUtils.ts:116-145]().
- **`bookTimeSlot`**: A high-level helper that fills out the booking form (name, email) and submits it, handling various optional fields like phone numbers or custom inputs [apps/web/playwright/lib/testUtils.ts:194-202]().

### Webhook Receiver Pattern
To test integrations that rely on webhooks, the system uses a local HTTP server created during the test.

**Webhook Flow**
```mermaid
sequenceDiagram
    participant P as Playwright Test
    participant W as WebApp (apps/web)
    participant R as createHttpServer (Receiver)

    P->>R: createHttpServer()
    P->>W: Perform Action (e.g., Create Booking)
    W->>R: POST Webhook Payload
    R->>R: Store Request in requestList
    P->>R: waitForRequestCount(1)
    R-->>P: Resolve Promise
    P->>P: expect(request.body).toMatchObject(...)
```
Sources: [apps/web/playwright/lib/testUtils.ts:45-114](), [apps/web/playwright/webhook.e2e.ts:33-40]()

The `createHttpServer` helper listens on a random port and provides a `waitForRequestCount` method that returns a promise, which resolves only when the expected number of webhooks have been received [apps/web/playwright/lib/testUtils.ts:56-81]().

## Key E2E Test Suites

### Booking Pages (`booking-pages.e2e.ts`)
Validates the public-facing booking flow.
- **SSR and OG Checks**: Ensures that meta tags for Social/OpenGraph are correctly rendered by checking the response text via JSDOM [apps/web/playwright/booking-pages.e2e.ts:27-62]().
- **Special Characters**: Tests that usernames with characters like `ß` do not result in 404s or 500s [apps/web/playwright/booking-pages.e2e.ts:66-98]().
- **Booking Constraints**: Verifies that free users cannot book the same slot multiple times [apps/web/playwright/booking-pages.e2e.ts:106-130]().

### Event Types (`event-types.e2e.ts`)
Focuses on the management interface for organizers.
- **CRUD Operations**: Validates adding, duplicating, and editing event types [apps/web/playwright/event-types.e2e.ts:54-137]().
- **Advanced Configuration**: Tests recurring event logic and multiple organizer addresses [apps/web/playwright/event-types.e2e.ts:72-101]().

### Seated Bookings (`booking-seats.e2e.ts`)
Tests the complex logic of multiple attendees per slot.
- **Owner Permissions**: Verifies that owners cannot cancel bookings without logging in [apps/web/playwright/booking-seats.e2e.ts:77-85]().
- **Individual Cancellation**: Verifies that an attendee can cancel their specific seat without cancelling the entire event, provided they have the correct `seatReferenceUid` [apps/web/playwright/booking-seats.e2e.ts:30-75]().

### Out of Office (`out-of-office.e2e.ts`)
Tests the OOO (Out of Office) management system.
- **Entry Creation**: Validates creating OOO entries with specific reasons and notes [apps/web/playwright/out-of-office.e2e.ts:18-37]().
- **Conflict Handling**: Checks that users cannot create duplicate OOO entries (expecting a 409 status) [apps/web/playwright/out-of-office.e2e.ts:129-150]().

### Booking Questions (`manage-booking-questions.e2e.ts`)
Validates the dynamic form builder for booking pages.
- **Field Variants**: Tests splitting "Full name" into "First name" and "Last name" variants [apps/web/playwright/manage-booking-questions.e2e.ts:103-130]().
- **Markdown Support**: Ensures labels support markdown links and render correctly in the UI [apps/web/playwright/manage-booking-questions.e2e.ts:77-101]().

## Embed Testing
The `@calcom/embed-core` and `@calcom/embed-react` projects in `playwright.config.ts` target the embeddable components.
- **`toBeEmbedCalLink`**: A custom matcher extending `expect` that validates if an iframe URL contains the correct namespace and expected query parameters [playwright.config.ts:202-220]().

Sources:
- [playwright.config.ts]()
- [apps/web/playwright/fixtures/users.ts]()
- [apps/web/playwright/fixtures/apps.ts]()
- [apps/web/playwright/lib/testUtils.ts]()
- [apps/web/playwright/booking-pages.e2e.ts]()
- [apps/web/playwright/webhook.e2e.ts]()
- [apps/web/playwright/event-types.e2e.ts]()
- [apps/web/playwright/out-of-office.e2e.ts]()
- [apps/web/playwright/booking-seats.e2e.ts]()
- [apps/web/playwright/manage-booking-questions.e2e.ts]()

---

# Page: Unit & Integration Testing

# Unit & Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/avatar/[uuid]/route.ts](apps/web/app/api/avatar/[uuid]/route.ts)
- [apps/web/app/api/cancel/route.ts](apps/web/app/api/cancel/route.ts)
- [apps/web/lib/daily-webhook/triggerWebhooks.ts](apps/web/lib/daily-webhook/triggerWebhooks.ts)
- [packages/app-store/_utils/oauth/updateProfilePhotoGoogle.ts](packages/app-store/_utils/oauth/updateProfilePhotoGoogle.ts)
- [packages/app-store/constants.ts](packages/app-store/constants.ts)
- [packages/features/bookings/lib/dto/BookingCancel.d.ts](packages/features/bookings/lib/dto/BookingCancel.d.ts)
- [packages/features/bookings/lib/getBookingToDelete.ts](packages/features/bookings/lib/getBookingToDelete.ts)
- [packages/features/bookings/lib/getWebhookPayloadForBooking.ts](packages/features/bookings/lib/getWebhookPayloadForBooking.ts)
- [packages/features/bookings/lib/handleCancelBooking.ts](packages/features/bookings/lib/handleCancelBooking.ts)
- [packages/features/bookings/lib/handleConfirmation.ts](packages/features/bookings/lib/handleConfirmation.ts)
- [packages/features/bookings/lib/handleNewBooking/createBooking.ts](packages/features/bookings/lib/handleNewBooking/createBooking.ts)
- [packages/features/bookings/lib/handleNewBooking/ensureAvailableUsers.ts](packages/features/bookings/lib/handleNewBooking/ensureAvailableUsers.ts)
- [packages/features/bookings/lib/handleNewBooking/findBookingQuery.ts](packages/features/bookings/lib/handleNewBooking/findBookingQuery.ts)
- [packages/features/bookings/lib/handleNewBooking/loadUsers.ts](packages/features/bookings/lib/handleNewBooking/loadUsers.ts)
- [packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts](packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts)
- [packages/features/bookings/lib/handleNewBooking/test/booking-limits.test.ts](packages/features/bookings/lib/handleNewBooking/test/booking-limits.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/buildDryRunBooking.test.ts](packages/features/bookings/lib/handleNewBooking/test/buildDryRunBooking.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/complex-schedules.test.ts](packages/features/bookings/lib/handleNewBooking/test/complex-schedules.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/date-overrides.test.ts](packages/features/bookings/lib/handleNewBooking/test/date-overrides.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/dynamic-group-booking.test.ts](packages/features/bookings/lib/handleNewBooking/test/dynamic-group-booking.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts](packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts)
- [packages/features/bookings/lib/handleNewBooking/test/reschedule.test.ts](packages/features/bookings/lib/handleNewBooking/test/reschedule.test.ts)
- [packages/features/bookings/lib/handleNewBooking/types.ts](packages/features/bookings/lib/handleNewBooking/types.ts)
- [packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts](packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts)
- [packages/features/eventtypes/lib/getDefinedBufferTimes.ts](packages/features/eventtypes/lib/getDefinedBufferTimes.ts)
- [packages/features/handleMarkNoShow.ts](packages/features/handleMarkNoShow.ts)
- [packages/features/webhooks/lib/scheduleTrigger.ts](packages/features/webhooks/lib/scheduleTrigger.ts)
- [packages/features/webhooks/lib/sendPayload.test.ts](packages/features/webhooks/lib/sendPayload.test.ts)
- [packages/features/webhooks/lib/sendPayload.ts](packages/features/webhooks/lib/sendPayload.ts)
- [packages/lib/server/avatar.ts](packages/lib/server/avatar.ts)
- [packages/prisma/zod-utils.test.ts](packages/prisma/zod-utils.test.ts)
- [packages/trpc/server/routers/loggedInViewer/markNoShow.handler.ts](packages/trpc/server/routers/loggedInViewer/markNoShow.handler.ts)
- [packages/trpc/server/routers/publicViewer/markHostAsNoShow.handler.ts](packages/trpc/server/routers/publicViewer/markHostAsNoShow.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts](packages/trpc/server/routers/viewer/bookings/confirm.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/editLocation.schema.ts](packages/trpc/server/routers/viewer/bookings/editLocation.schema.ts)
- [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts](packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/heavy/create.handler.ts](packages/trpc/server/routers/viewer/eventTypes/heavy/create.handler.ts)
- [packages/trpc/server/routers/viewer/me/updateProfile.handler.ts](packages/trpc/server/routers/viewer/me/updateProfile.handler.ts)
- [vitest.workspace.ts](vitest.workspace.ts)

</details>



The Cal.diy testing strategy focuses on high-fidelity integration tests and targeted unit tests to ensure the reliability of the scheduling engine and booking lifecycle. The codebase primarily uses **Vitest** as the test runner, leveraging a workspace configuration to manage different test environments (Node.js vs. JSDOM) and specialized test suites (Timezone-dependent, Integration, and Unit).

## Vitest Workspace Configuration

The testing infrastructure is organized into a workspace defined in `vitest.workspace.ts`. This allows the runner to execute tests with different configurations based on their directory or suffix.

| Mode | Target Files | Environment | Purpose |
| :--- | :--- | :--- | :--- |
| **Integration** | `**/*.integration-test.ts` | Node | Tests involving database interactions (via Prismock) and service orchestration [vitest.workspace.ts:35-37](). |
| **Timezone** | `**/*.timezone.test.ts` | Node | Tests that must run under specific `TZ` environment variables to verify offset logic [vitest.workspace.ts:48-51](). |
| **Unit (Lib)** | `packages/**/*.{test,spec}.ts` | Node | Logic-heavy utility tests for `@calcom/lib` [vitest.workspace.ts:59-71](). |
| **UI/Features** | `packages/features/**/*.test.tsx` | JSDOM | Component-level testing for React features and UI primitives [vitest.workspace.ts:85-90](). |

The workspace uses `pool: "forks"` to prevent "Closing rpc while fetch was pending" errors during heavy test execution [vitest.workspace.ts:16-17]().

Sources: [vitest.workspace.ts:1-153]()

---

## Booking Scenario Testing Pattern

The core of Cal.diy's integration testing is the `bookingScenario` helper. This utility allows developers to declare a system state (Users, Event Types, Existing Bookings, Credentials) and then execute a handler to verify the side effects.

### Data Flow in Booking Scenarios

The following diagram illustrates how a test case bridges the gap between a natural language scenario and the underlying code entities using the `createBookingScenario` utility.

**Diagram: Scenario to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Scenario["'Organizer has a Google Calendar and a 30min Event'"]
        Action["'Booker schedules for tomorrow at 10 AM'"]
    end

    subgraph "CodeEntitySpace"
        CBS["createBookingScenario()"]
        GO["getOrganizer()"]
        GSD["getScenarioData()"]
        PM["prismaMock (In-Memory DB)"]
        HNB["handleNewBooking()"]
    end

    Scenario --> GO
    GO --> GSD
    GSD --> CBS
    CBS --> PM
    Action --> HNB
    HNB --> EBD["expectBookingToBeInDatabase()"]
```
Sources: [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:10-32](), [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:135-176]()

### Key Helper Functions
- `createBookingScenario`: Seeds the in-memory database with the provided entities [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:135-176]().
- `getOrganizer` / `getBooker`: Factory functions to generate mock user objects with specific schedules and credentials [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:113-133]().
- `getMockRequestDataForBooking`: Constructs the raw request body expected by booking handlers [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:163-176]().

---

## Unit Testing Booking Handlers

### `handleNewBooking`
Tests for `handleNewBooking` verify the complex logic of creating or rescheduling a booking. These tests ensure that:
1. **Availability is enforced**: Users are checked for conflicts and booking limits.
2. **Integrations are triggered**: Calendar events are created and video meetings (e.g., Daily.co) are provisioned [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:149-161]().
3. **Rescheduling logic**: Old bookings are cancelled and references are updated [packages/features/bookings/lib/handleNewBooking/test/reschedule.test.ts:193-197]().

### `handleCancelBooking`
Cancellation logic focuses on permission checks, cleanup of associated resources, and webhook triggers.
- **Route Handler**: `apps/web/app/api/cancel/route.ts` parses the request using `bookingCancelWithCsrfSchema` [apps/web/app/api/cancel/route.ts:23-23]() and delegates to `handleCancelBooking` [apps/web/app/api/cancel/route.ts:52-55]().
- **Logic**: The handler ensures that already cancelled bookings cannot be cancelled again [packages/features/bookings/lib/handleCancelBooking.ts:122-127]() and verifies cancellation reasons if required by the `EventType` [packages/features/bookings/lib/handleCancelBooking.ts:143-153]().
- **Seated Events**: If a booking is a seated event, the logic handles individual attendee seat cancellation via `cancelAttendeeSeat` [packages/features/bookings/lib/handleCancelBooking.ts:50-50](), [packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts:23-41]().

Sources: [apps/web/app/api/cancel/route.ts:16-72](), [packages/features/bookings/lib/handleCancelBooking.ts:80-160](), [packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts:1-189]()

---

## Webhook & Notification Testing

Integration tests verify that the system triggers the correct side effects after booking actions.

**Diagram: Webhook Trigger Lifecycle**
```mermaid
graph LR
    subgraph "BookingLifecycle"
        HC["handleConfirmation()"]
        HCB["handleCancelBooking()"]
    end

    subgraph "WebhookSystem"
        SP["sendPayload()"]
        ST["scheduleTrigger()"]
        WBF["BookingWebhookFactory"]
    end

    subgraph "External"
        Sub["Subscriber URL"]
    end

    HC --> ST
    HCB --> SP
    ST --> SP
    SP --> Sub
```
Sources: [packages/features/bookings/lib/handleConfirmation.ts:6-7](), [packages/features/bookings/lib/handleCancelBooking.ts:22-22](), [packages/features/webhooks/lib/sendPayload.ts:217-223]()

### Key Behaviors Tested:
- **Confirmation**: `handleConfirmation` creates the calendar event via `EventManager` and triggers `BOOKING_ACCEPTED` webhooks [packages/features/bookings/lib/handleConfirmation.ts:78-81]().
- **Cancellation**: `handleCancelBooking` triggers `BOOKING_CANCELLED` and cleans up scheduled triggers [packages/features/bookings/lib/handleCancelBooking.ts:179-220]().
- **No-Show**: `handleMarkNoShow` updates attendee status and notifies external apps [packages/features/handleMarkNoShow.ts:167-217]().

---

## Testing Utilities & Assertions

Cal.diy extends the Vitest `expect` object with custom matchers found in `packages/testing`:

| Matcher | Purpose |
| :--- | :--- |
| `expectBookingToBeInDatabase` | Queries the `prismaMock` instance to verify booking status and metadata [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:49-49](). |
| `expectSuccessfulCalendarEventCreationInCalendar` | Verifies that the mock calendar service was called with correct parameters [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:54-54](). |
| `expectBookingCreatedWebhookToHaveBeenFired` | Checks if `fetch` was called with the expected webhook payload [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:45-45](). |
| `expectSuccessfulBookingCreationEmails` | Verifies that the `testEmails` global contains the expected confirmation messages [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:53-53](). |

Sources: [packages/features/bookings/lib/handleNewBooking/test/fresh-booking.test.ts:43-55](), [packages/features/bookings/lib/handleNewBooking/test/reschedule.test.ts:24-35]()

---

# Page: Observability: Sentry, Feature Flags & Rate Limiting

# Observability: Sentry, Feature Flags & Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/auth/signup/handlers/calcomSignupHandler.test.ts](apps/web/app/api/auth/signup/handlers/calcomSignupHandler.test.ts)
- [apps/web/app/api/version/route.ts](apps/web/app/api/version/route.ts)
- [apps/web/instrumentation-client.ts](apps/web/instrumentation-client.ts)
- [apps/web/instrumentation.ts](apps/web/instrumentation.ts)
- [apps/web/modules/feature-flags/hooks/useFlags.ts](apps/web/modules/feature-flags/hooks/useFlags.ts)
- [apps/web/modules/maintenance/maintenance-view.tsx](apps/web/modules/maintenance/maintenance-view.tsx)
- [apps/web/scripts/create-sentry-release.js](apps/web/scripts/create-sentry-release.js)
- [apps/web/sentry.edge.config.ts](apps/web/sentry.edge.config.ts)
- [apps/web/sentry.server.config.ts](apps/web/sentry.server.config.ts)
- [packages/features/auth/signup/lib/fetchSignup.test.ts](packages/features/auth/signup/lib/fetchSignup.test.ts)
- [packages/features/auth/signup/lib/fetchSignup.ts](packages/features/auth/signup/lib/fetchSignup.ts)
- [packages/features/bot-detection/BotDetectionService.test.ts](packages/features/bot-detection/BotDetectionService.test.ts)
- [packages/features/bot-detection/BotDetectionService.ts](packages/features/bot-detection/BotDetectionService.ts)
- [packages/features/bot-detection/index.ts](packages/features/bot-detection/index.ts)
- [packages/features/flags/config.ts](packages/features/flags/config.ts)
- [packages/lib/checkRateLimitAndThrowError.test.ts](packages/lib/checkRateLimitAndThrowError.test.ts)
- [packages/lib/checkRateLimitAndThrowError.ts](packages/lib/checkRateLimitAndThrowError.ts)
- [packages/lib/rateLimit.ts](packages/lib/rateLimit.ts)
- [packages/prisma/migrations/20240804185106_add_sms_lock_reviewed_by_admin_flag_in_user_and_team_table/migration.sql](packages/prisma/migrations/20240804185106_add_sms_lock_reviewed_by_admin_flag_in_user_and_team_table/migration.sql)
- [packages/prisma/migrations/20260212202500_add_signup_watchlist_review_feature/migration.sql](packages/prisma/migrations/20260212202500_add_signup_watchlist_review_feature/migration.sql)
- [packages/trpc/server/routers/viewer/admin/getSMSLockStateTeamsUsers.handler.ts](packages/trpc/server/routers/viewer/admin/getSMSLockStateTeamsUsers.handler.ts)
- [packages/trpc/server/routers/viewer/admin/setSMSLockState.handler.ts](packages/trpc/server/routers/viewer/admin/setSMSLockState.handler.ts)

</details>



This page details the implementation of production monitoring, dynamic configuration via feature flags, and protective measures like rate limiting and bot detection within the Cal.diy platform.

## Sentry Integration

Cal.diy uses Sentry for error tracking and performance monitoring across all execution environments: Client (Browser), Server (Node.js), and Edge (Middleware/Edge Runtime).

### Initialization and Configuration

Sentry is initialized during the Next.js `instrumentation` phase. The `register` function in `apps/web/instrumentation.ts` dynamically imports the correct configuration based on the `NEXT_RUNTIME` environment variable [apps/web/instrumentation.ts:4-13]().

*   **Server Config**: Includes `prismaIntegration` and `httpIntegration` to trace database queries and outgoing HTTP requests [apps/web/sentry.server.config.ts:14-14](). It uses the `NEXT_PUBLIC_SENTRY_DSN` and sets an `errorSource` tag to "server" [apps/web/sentry.server.config.ts:11-19]().
*   **Edge Config**: Optimized for the Edge Runtime, used in middleware and edge routes. It tags events with `errorSource: "edge"` [apps/web/sentry.edge.config.ts:15-21]().
*   **Client Config**: Configured in `apps/web/instrumentation-client.ts`. It includes logic to filter out "noisy" non-error promise rejections and specific "Object Not Found" errors [apps/web/instrumentation-client.ts:25-36]().

### Data Flow: Error Capture

| Component | Logic | File |
| :--- | :--- | :--- |
| **Global Error Handler** | `onRequestError` captures errors during request processing in production. | [apps/web/instrumentation.ts:15-19]() |
| **Tagging** | Every event is tagged with an `errorSource` (server, client, or edge). | [apps/web/sentry.server.config.ts:15-21]() |
| **Router Tracing** | Client-side router transitions are captured via `onRouterTransitionStart`. | [apps/web/instrumentation-client.ts:47-51]() |

**Sources:** [apps/web/instrumentation.ts:1-20](), [apps/web/sentry.server.config.ts:1-22](), [apps/web/sentry.edge.config.ts:1-22](), [apps/web/instrumentation-client.ts:1-51]().

---

## Feature Flags System

The feature flag system allows for enabling/disabling functionality at the application level or overriding it for specific teams.

### AppFlags Configuration
The core of the system is the `AppFlags` type, which defines all available boolean toggles in the system, such as `calendar-cache`, `emails`, `bookings-v3`, and `booker-botid` [packages/features/flags/config.ts:5-28]().

### Feature State Logic
Features exist in one of three states [packages/features/flags/config.ts:38-38]():
1.  **Enabled**: Explicitly set to true in the database.
2.  **Disabled**: Explicitly set to false in the database.
3.  **Inherit**: No database record exists; the system falls back to default logic.

### Code Entity Space: Feature Flags
The following diagram illustrates how the frontend consumes flags through the tRPC layer.

Title: Feature Flag Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["User Interface Component"]
        Logic["Conditional Logic"]
    end

    subgraph "Code Entity Space"
        Hook["useFlags() hook"]
        TRPC["trpc.viewer.features.map"]
        Config["AppFlags config.ts"]
        Repo["FeaturesRepository"]
        DB[("Database: Feature Table")]
    end

    UI --> Hook
    Hook --> TRPC
    TRPC --> Repo
    Repo --> DB
    Hook -.-> Config
    Logic -- "if(flags['bookings-v3'])" --> Hook
```
**Sources:** [packages/features/flags/config.ts:1-41](), [apps/web/modules/feature-flags/hooks/useFlags.ts:1-33]().

---

## Rate Limiting

Cal.diy implements rate limiting using **Unkey** to protect API endpoints and sensitive operations (like SMS sending or AI features).

### Rate Limit Categories
The system defines several `rateLimitingType` namespaces with different thresholds [packages/lib/rateLimit.ts:10-21]():
*   **core**: 10 requests / 60s [packages/lib/rateLimit.ts:62-63]().
*   **api**: 30 requests / 60s [packages/lib/rateLimit.ts:94-95]().
*   **common**: 200 requests / 60s [packages/lib/rateLimit.ts:78-79]().
*   **smsMonth**: 250 requests / 30d [packages/lib/rateLimit.ts:118-119]().
*   **forcedSlowMode**: 1 request / 30s (applied to banned IPs) [packages/lib/rateLimit.ts:86-87]().

### Implementation: checkRateLimitAndThrowError
The primary entry point for developers is `checkRateLimitAndThrowError`. It executes the limit check and automatically throws a `429 HttpError` with a "Retry-After" message calculated from the reset timestamp [packages/lib/checkRateLimitAndThrowError.ts:5-23]().

Title: Rate Limiting Execution
```mermaid
graph LR
    subgraph "Request Flow"
        Req["Incoming Request"]
        Check["checkRateLimitAndThrowError"]
        Logic["Business Logic"]
        Err["Throw HttpError 429"]
    end

    subgraph "Rate Limit Service"
        RL["rateLimiter()"]
        Unkey["Unkey SDK"]
        BanList["isIpInBanListString"]
    end

    Req --> Check
    Check --> RL
    RL --> BanList
    BanList -- "If Banned" --> RL
    RL --> Unkey
    Unkey -- "success: false" --> Err
    Unkey -- "success: true" --> Logic
```
**Sources:** [packages/lib/rateLimit.ts:10-134](), [packages/lib/checkRateLimitAndThrowError.ts:5-23]().

---

## Bot Detection

Bot detection is handled via `BotDetectionService`, which integrates with **BotID** to protect the booking flow.

### Detection Logic
1.  **Global Toggle**: Controlled by the `NEXT_PUBLIC_VERCEL_USE_BOTID_IN_BOOKER` environment variable [packages/features/bot-detection/BotDetectionService.ts:24-26]().
2.  **Team Override**: The service checks if the specific team owning the event type has the `booker-botid` feature flag enabled via `FeaturesRepository.checkIfTeamHasFeature` [packages/features/bot-detection/BotDetectionService.ts:56-59]().
3.  **Verification**: If enabled, it calls `checkBotId` with the request headers. If `verification.isBot` is true, it logs the event and throws a `403 Forbidden` error [packages/features/bot-detection/BotDetectionService.ts:66-88]().

### Client-Side Protection
On the client, `initBotId` is called within `instrumentation-client.ts` to monitor the `/api/book/event` POST endpoint [apps/web/instrumentation-client.ts:53-67](). Cloudflare Turnstile tokens are also utilized during the signup flow; the `fetchSignup` function sends a `cf-access-token` header to the backend for verification [packages/features/auth/signup/lib/fetchSignup.ts:54-54]().

**Sources:** [packages/features/bot-detection/BotDetectionService.ts:11-90](), [apps/web/instrumentation-client.ts:53-67](), [packages/features/auth/signup/lib/fetchSignup.ts:28-57]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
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
- [apps/web/lib/daily-webhook/triggerWebhooks.ts](apps/web/lib/daily-webhook/triggerWebhooks.ts)
- [apps/web/lib/hooks/useRouterQuery.ts](apps/web/lib/hooks/useRouterQuery.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/playwright/settings/upload-avatar.e2e.ts](apps/web/playwright/settings/upload-avatar.e2e.ts)
- [apps/web/test/lib/getSchedule.test.ts](apps/web/test/lib/getSchedule.test.ts)
- [apps/web/test/lib/getSchedule/calendarEvents.test.ts](apps/web/test/lib/getSchedule/calendarEvents.test.ts)
- [apps/web/test/lib/getSchedule/delegation-credential.test.ts](apps/web/test/lib/getSchedule/delegation-credential.test.ts)
- [apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts](apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts)
- [apps/web/test/lib/getSchedule/restrictionSchedule.test.ts](apps/web/test/lib/getSchedule/restrictionSchedule.test.ts)
- [apps/web/test/lib/getSchedule/selectedSlots.test.ts](apps/web/test/lib/getSchedule/selectedSlots.test.ts)
- [apps/web/trigger.version.ts](apps/web/trigger.version.ts)
- [example-apps/credential-sync/README.md](example-apps/credential-sync/README.md)
- [example-apps/credential-sync/package.json](example-apps/credential-sync/package.json)
- [package.json](package.json)
- [packages/app-store-cli/README.md](packages/app-store-cli/README.md)
- [packages/app-store/CONTRIBUTING.md](packages/app-store/CONTRIBUTING.md)
- [packages/app-store/constants.ts](packages/app-store/constants.ts)
- [packages/app-store/googlecalendar/api/add.ts](packages/app-store/googlecalendar/api/add.ts)
- [packages/app-store/googlecalendar/api/callback.ts](packages/app-store/googlecalendar/api/callback.ts)
- [packages/app-store/larkcalendar/api/callback.ts](packages/app-store/larkcalendar/api/callback.ts)
- [packages/app-store/office365calendar/api/callback.ts](packages/app-store/office365calendar/api/callback.ts)
- [packages/app-store/pipedrive-crm/DESCRIPTION.md](packages/app-store/pipedrive-crm/DESCRIPTION.md)
- [packages/app-store/pipedrive-crm/README.md](packages/app-store/pipedrive-crm/README.md)
- [packages/app-store/zohocalendar/DESCRIPTION.md](packages/app-store/zohocalendar/DESCRIPTION.md)
- [packages/app-store/zohocalendar/api/add.ts](packages/app-store/zohocalendar/api/add.ts)
- [packages/app-store/zohocalendar/api/callback.ts](packages/app-store/zohocalendar/api/callback.ts)
- [packages/app-store/zohocalendar/lib/CalendarService.ts](packages/app-store/zohocalendar/lib/CalendarService.ts)
- [packages/app-store/zohocalendar/types/ZohoCalendar.ts](packages/app-store/zohocalendar/types/ZohoCalendar.ts)
- [packages/embeds/embed-core/package.json](packages/embeds/embed-core/package.json)
- [packages/embeds/embed-react/package.json](packages/embeds/embed-react/package.json)
- [packages/embeds/embed-snippet/package.json](packages/embeds/embed-snippet/package.json)
- [packages/features/bookings/lib/client/booking-event-form/booking-to-mutation-input-mapper.tsx](packages/features/bookings/lib/client/booking-event-form/booking-to-mutation-input-mapper.tsx)
- [packages/features/bookings/lib/getWebhookPayloadForBooking.ts](packages/features/bookings/lib/getWebhookPayloadForBooking.ts)
- [packages/features/bookings/lib/handleCancelBooking.ts](packages/features/bookings/lib/handleCancelBooking.ts)
- [packages/features/bookings/lib/handleConfirmation.ts](packages/features/bookings/lib/handleConfirmation.ts)
- [packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts](packages/features/bookings/lib/handleNewBooking/scheduleNoShowTriggers.ts)
- [packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts](packages/features/bookings/lib/handleSeats/cancel/cancelAttendeeSeat.ts)
- [packages/features/bookings/types.ts](packages/features/bookings/types.ts)
- [packages/features/calendars/lib/CalendarManager.test.ts](packages/features/calendars/lib/CalendarManager.test.ts)
- [packages/features/calendars/lib/CalendarManager.ts](packages/features/calendars/lib/CalendarManager.ts)
- [packages/features/conferencing/lib/videoClient.ts](packages/features/conferencing/lib/videoClient.ts)
- [packages/features/eventtypes/lib/getPublicEvent.ts](packages/features/eventtypes/lib/getPublicEvent.ts)
- [packages/features/eventtypes/lib/types.ts](packages/features/eventtypes/lib/types.ts)
- [packages/features/handleMarkNoShow.ts](packages/features/handleMarkNoShow.ts)
- [packages/features/webhooks/lib/scheduleTrigger.ts](packages/features/webhooks/lib/scheduleTrigger.ts)
- [packages/features/webhooks/lib/sendPayload.test.ts](packages/features/webhooks/lib/sendPayload.test.ts)
- [packages/features/webhooks/lib/sendPayload.ts](packages/features/webhooks/lib/sendPayload.ts)
- [packages/lib/OgImages.test.ts](packages/lib/OgImages.test.ts)
- [packages/lib/OgImages.tsx](packages/lib/OgImages.tsx)
- [packages/lib/connectedCalendar.ts](packages/lib/connectedCalendar.ts)
- [packages/lib/constants.ts](packages/lib/constants.ts)
- [packages/lib/server/eventTypeSelect.ts](packages/lib/server/eventTypeSelect.ts)
- [packages/lib/test/builder.ts](packages/lib/test/builder.ts)
- [packages/platform/atoms/CHANGELOG.md](packages/platform/atoms/CHANGELOG.md)
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts](packages/platform/atoms/event-types/hooks/useEventTypeForm.ts)
- [packages/platform/atoms/hooks/useAvailableSlots.ts](packages/platform/atoms/hooks/useAvailableSlots.ts)
- [packages/platform/atoms/package.json](packages/platform/atoms/package.json)
- [packages/platform/examples/base/package.json](packages/platform/examples/base/package.json)
- [packages/platform/libraries/index.ts](packages/platform/libraries/index.ts)
- [packages/platform/libraries/package.json](packages/platform/libraries/package.json)
- [packages/platform/libraries/vite.config.js](packages/platform/libraries/vite.config.js)
- [packages/platform/types/embed.ts](packages/platform/types/embed.ts)
- [packages/prisma/schema.prisma](packages/prisma/schema.prisma)
- [packages/prisma/zod-utils.ts](packages/prisma/zod-utils.ts)
- [packages/trpc/server/routers/loggedInViewer/markNoShow.handler.ts](packages/trpc/server/routers/loggedInViewer/markNoShow.handler.ts)
- [packages/trpc/server/routers/publicViewer/markHostAsNoShow.handler.ts](packages/trpc/server/routers/publicViewer/markHostAsNoShow.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/confirm.handler.ts](packages/trpc/server/routers/viewer/bookings/confirm.handler.ts)
- [packages/trpc/server/routers/viewer/bookings/editLocation.schema.ts](packages/trpc/server/routers/viewer/bookings/editLocation.schema.ts)
- [packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts](packages/trpc/server/routers/viewer/bookings/requestReschedule.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/heavy/create.handler.ts](packages/trpc/server/routers/viewer/eventTypes/heavy/create.handler.ts)
- [packages/trpc/server/routers/viewer/eventTypes/types.ts](packages/trpc/server/routers/viewer/eventTypes/types.ts)
- [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts](packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts)
- [packages/trpc/server/routers/viewer/slots/reserveSlot.handler.test.ts](packages/trpc/server/routers/viewer/slots/reserveSlot.handler.test.ts)
- [packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts](packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts)
- [packages/trpc/server/routers/viewer/slots/types.ts](packages/trpc/server/routers/viewer/slots/types.ts)
- [packages/trpc/server/routers/viewer/slots/util.ts](packages/trpc/server/routers/viewer/slots/util.ts)
- [packages/types/Credential.d.ts](packages/types/Credential.d.ts)
- [turbo.json](turbo.json)
- [vitest.config.mts](vitest.config.mts)
- [yarn.lock](yarn.lock)

</details>



This glossary provides definitions of codebase-specific terms, jargon, abbreviations, and domain concepts that an onboarding engineer needs to know while working with the Cal.diy codebase. Each term is accompanied by technical implementation details and code pointers to facilitate deeper exploration.

## Core Domain Concepts

### 1. Booking
A `Booking` represents a scheduled meeting between an organizer (host) and attendees. It tracks the lifecycle of an appointment from `PENDING` to `ACCEPTED`, `CANCELLED`, or `REJECTED`.

*   **Implementation**: Managed primarily via `BookingRepository` for data access and `RegularBookingService` for business logic.
*   **Key Files**:
    *   `Booking` model definition: [packages/prisma/schema.prisma:243-324]()
    *   Cancellation logic: [packages/features/bookings/lib/handleCancelBooking.ts:80-160]()
    *   Status Enum: [packages/prisma/schema.prisma:34-40]()

### 2. EventType
An `EventType` is a template for meetings. It defines constraints like duration, availability, location (e.g., Cal Video, Google Meet), and custom booking fields.

*   **Implementation**: Event types can be owned by a `User` or a `Team`. They support complex configurations like `SchedulingType` (ROUND_ROBIN, COLLECTIVE).
*   **Key Files**:
    *   `EventType` model: [packages/prisma/schema.prisma:156-241]()
    *   Scheduling Types: [packages/prisma/schema.prisma:42-46]()
    *   Metadata Schema: [packages/prisma/zod-utils.ts:146-195]()

### 3. Slots
Slots are the calculated available time intervals where a booking can occur. They are derived by intersecting a host's `Availability` with their "busy times" (existing bookings and connected third-party calendars).

*   **Implementation**: The `AvailableSlotsService` aggregates availability across hosts, applies `IntervalLimit` constraints, and checks for `SelectedSlot` reservations in Redis.
*   **Key Files**:
    *   `AvailableSlotsService` class: [packages/trpc/server/routers/viewer/slots/util.ts:143-160]()
    *   Slot calculation logic: [packages/trpc/server/routers/viewer/slots/util.ts:44-44]()

### 4. App Store & Integrations
A plugin system that allows extending Cal.diy with third-party services (Calendars, Video, CRM).

*   **Implementation**: Apps are defined in `packages/app-store`. A CLI tool (`@calcom/app-store-cli`) generates the registry and type definitions.
*   **Key Files**:
    *   App Store CLI: [package.json:18-21]()
    *   Integration Types: [packages/trpc/server/routers/viewer/slots/util.ts:70-71]()

## Technical Infrastructure

### 5. Platform API (v2)
A NestJS-based REST API designed for headless scheduling. It is distinct from the tRPC API used by the web app.

*   **Implementation**: Uses `@nestjs/swagger` for OpenAPI generation and `passport-jwt` for authentication.
*   **Key Files**:
    *   API Bootstrap: [apps/api/v2/package.json:12-24]()
    *   Module dependencies: [apps/api/v2/package.json:41-89]()

### 6. Atoms
Low-level, customizable UI components (Booker, Availability, etc.) that can be embedded into other applications.

*   **Implementation**: Built using Vite and React, packaged in `@calcom/atoms`.
*   **Key Files**:
    *   Package config: [packages/platform/atoms/package.json:1-102]()
    *   Exported hooks: [packages/platform/atoms/package.json:65-78]()

### 7. Monorepo & Build Tools
Cal.diy uses a monorepo structure managed by Yarn Workspaces and Turborepo.

*   **Workspaces**: Defined in the root `package.json`. [package.json:5-16]()
*   **Turbo**: Orchestrates tasks like `build`, `dev`, and `db-seed`. [turbo.json:1-250]()
*   **DX Script**: A convenience command `yarn dx` that spins up the environment using Docker. [apps/web/package.json:14-14]()

## System Architecture Diagrams

### Diagram 1: Scheduling Engine Data Flow
This diagram bridges the natural language concept of "Finding a time" to the specific code entities involved in slot calculation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Show me when I can book'"]
        BusyTimes["'I have a doctor's appointment'"]
        Rules["'Don't allow more than 2 per day'"]
    end

    subgraph "Code Entity Space"
        T_Req["tRPC: viewer.slots.getSchedule"]
        S_Service["AvailableSlotsService"]
        R_Busy["BusyTimesService"]
        R_Limits["CheckBookingLimitsService"]
        P_DB[("Prisma / Postgres")]
        C_Redis[("Redis: Slots Cache")]
    end

    UserRequest --> T_Req
    T_Req --> S_Service
    S_Service --> R_Busy
    S_Service --> R_Limits
    R_Busy --> P_DB
    S_Service --> C_Redis
    R_Limits -->|IntervalLimit| P_DB
```

**Sources:**
- `packages/trpc/server/routers/viewer/slots/util.ts:89-102`
- `packages/trpc/server/routers/viewer/slots/util.ts:143-160`

### Diagram 2: Booking Lifecycle & Handlers
This diagram maps the "Booking Lifecycle" to the internal services and repositories that handle state transitions.

```mermaid
graph LR
    subgraph "Natural Language"
        New["Attendee Books"]
        Confirm["Host Accepts"]
        Cancel["Someone Cancels"]
    end

    subgraph "Code Entity Space"
        B_Service["RegularBookingService"]
        H_Confirm["handleConfirmation.ts"]
        H_Cancel["handleCancelBooking.ts"]
        Repo_B["BookingRepository"]
        Repo_A["PrismaBookingAttendeeRepository"]
        E_Manager["EmailManager"]
    end

    New --> B_Service
    Confirm --> H_Confirm
    Cancel --> H_Cancel
    
    B_Service --> Repo_B
    H_Confirm --> Repo_B
    H_Cancel --> Repo_B
    H_Cancel --> Repo_A
    H_Cancel --> E_Manager
```

**Sources:**
- `packages/features/bookings/lib/handleCancelBooking.ts:80-92`
- `packages/features/bookings/lib/handleConfirmation.ts`
- `packages/prisma/schema.prisma:34-40`

## Abbreviations & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **RR** | Round Robin - A scheduling type where bookings are distributed among team members. | [packages/prisma/schema.prisma:43-43]() |
| **OOO** | Out of Office - Periods where a user is unavailable, overriding their regular schedule. | [packages/trpc/server/routers/viewer/slots/util.ts:41-41]() |
| **TRPC** | Type-safe Remote Procedure Call - Used for internal communication between Web and Server. | [apps/web/package.json:46-46]() |
| **JWT** | JSON Web Token - Used for session management in NextAuth and API v2. | [apps/api/v2/package.json:56-56]() |
| **DTO** | Data Transfer Object - Schema definitions for API inputs/outputs. | [packages/features/bookings/lib/handleCancelBooking.ts:43-47]() |

**Sources:**
- `packages/prisma/schema.prisma:1-200`
- `apps/api/v2/package.json:1-100`
- `packages/trpc/server/routers/viewer/slots/util.ts:1-100`
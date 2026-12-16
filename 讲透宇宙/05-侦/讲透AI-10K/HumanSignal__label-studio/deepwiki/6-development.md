<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · page 6 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/source/guide/FAQ.md](docs/source/guide/FAQ.md)
- [docs/source/guide/active_learning.md](docs/source/guide/active_learning.md)
- [docs/source/guide/export.md](docs/source/guide/export.md)
- [docs/source/guide/frontend.md](docs/source/guide/frontend.md)
- [docs/source/guide/frontend_reference.md](docs/source/guide/frontend_reference.md)
- [docs/source/guide/index.md](docs/source/guide/index.md)
- [docs/source/guide/install.md](docs/source/guide/install.md)
- [docs/source/guide/labeling.md](docs/source/guide/labeling.md)
- [docs/source/guide/ml.md](docs/source/guide/ml.md)
- [docs/source/guide/ml_create.md](docs/source/guide/ml_create.md)
- [docs/source/guide/predictions.md](docs/source/guide/predictions.md)
- [docs/source/guide/project_settings.md](docs/source/guide/project_settings.md)
- [docs/source/guide/setup.md](docs/source/guide/setup.md)
- [docs/source/guide/signup.md](docs/source/guide/signup.md)
- [docs/source/guide/start.md](docs/source/guide/start.md)
- [docs/source/guide/storage.md](docs/source/guide/storage.md)
- [docs/source/guide/tasks.md](docs/source/guide/tasks.md)
- [images/logo.png](images/logo.png)

</details>



This page provides a high-level overview for developers who want to contribute to Label Studio. It outlines the key areas of development, including environment setup, frontend and backend development, testing infrastructure, code quality, and development workflows. For detailed instructions and technical specifics, please follow the links to the respective child pages.

This page complements the [Architecture](#3) and [Build and Deployment](#7) sections to give a comprehensive understanding of the system from development through release.

---

## Development Environment Setup

Developers can set up Label Studio for local development using Python Poetry for the backend and Yarn or Bun for the frontend, or use containerized development with Docker Compose.

- The backend is primarily a Django application, usually developed with an SQLite database, though PostgreSQL can be configured for production-like environments.
- Environment variables, `Makefile` commands, and scripts help manage running migrations, collecting static assets, and launching the development server.
- Docker Compose offers a multi-service stack that includes the Label Studio app with uWSGI, PostgreSQL database, and Nginx proxy, allowing realistic deployment testing locally.

For comprehensive instructions on dependency installation, database setup, devcontainer usage, managing the repository scripts/tools, and running development servers, see [Development Environment Setup](#6.1).

```mermaid
%% Diagram: Development Environment Setup
graph TB
    subgraph LocalBackend
        Poetry["poetry install & manage.py commands"]
        VirtualEnv["Python virtual environment (.venv)"]
        DjangoServer["Django dev server (runserver)"]
        SQLiteDB["SQLite (default dev DB)"]
        Poetry --> VirtualEnv --> DjangoServer --> SQLiteDB
    end
    
    subgraph DockerComposeStack
        Compose["docker-compose.yml"]
        Nginx["nginx"]
        App["Label Studio Django App + uWSGI"]
        Postgres["PostgreSQL DB"]
        Compose --> Nginx
        Compose --> App
        Compose --> Postgres
        Nginx --> App
        App --> Postgres
    end
```

Sources: [README.md:119-132]()

---

## Frontend Development

Label Studio’s frontend resides in the `web/` directory structured as a monorepo containing multiple libraries and apps:

- `web/apps/labelstudio`: The main React application shell for the Label Studio user interface.
- `web/libs/editor`: Label Studio Frontend (LSF), the core annotation editor built with React and MobX-State-Tree (MST).
- `web/libs/datamanager`: Data Manager UI library, providing filtering, ordering, and table/grid views for browsing labeling tasks.
- `web/libs/ui`: Shared UI components and design system used by both LSF and Data Manager, including buttons, selects, badges, and more.

The build environment uses the Bun JavaScript runtime combined with Vite for rapid development and production builds. Developers benefit from features like hot module reloading, component development with Storybook, and tightly coupled library versioning.

Integration with the backend is facilitated via global window settings (`window.APP_SETTINGS`), and NPM/Bun scripts manage build and development commands.

For details on the monorepo structure, build system, hot reload, Storybook usage, and frontend/backend integration, see [Frontend Development](#6.2).

```mermaid
%% Diagram: Frontend Monorepo Structure and Build Tools
graph LR
    subgraph FrontendMonorepo["web/"]
        LabelStudioApp["apps/labelstudio (main React app)"]
        LSF["libs/editor (Label Studio Frontend editor)"]
        DM["libs/datamanager (data browsing UI)"]
        UI["libs/ui (shared UI components)"]
        Storybook["libs/storybook (UI component dev)"]
    end

    BunVite["Bun + Vite (build tools)"]

    LabelStudioApp -->|imports| LSF
    LabelStudioApp -->|imports| DM
    LabelStudioApp -->|imports| UI
    LSF --> UI
    DM --> UI
    BunVite -->|build & watch commands| LabelStudioApp
    BunVite --> LSF
    BunVite --> DM
    BunVite --> UI
```

Sources: [web/package.json:1-52](), [CONTRIBUTING.md:88-93]()

---

## Backend Development

The backend is built as a Django REST Framework application under the `label_studio/` directory.

- It includes Django apps that define models, API endpoints (via serializers and viewsets), permissions, and business logic.
- The Data Manager has a dedicated app handling task filtering, views, and bulk operations.
- Extending the backend involves adding or modifying models, serializers, views, and permissions, along with signal handlers to handle side effects and state transitions.
- The backend integrates with PostgreSQL or SQLite database backends, and is Dockerized for production deployments.

Developers use standard Django development practices including database migrations and testing commands.

For a deeper dive into implementing API endpoints, serializers, model managers, custom permissions, and signal handling, see [Backend Development](#6.3).

```mermaid
%% Diagram: Backend Django App Structure
graph TB
    LabelStudioApp["label_studio/ Django App"]
    DataManagerApp["label_studio/data_manager/"]
    Models["Models & Managers"]
    APIs["DRF Viewsets & Serializers"]
    Permissions["Custom Permissions System"]
    Signals["Django Signal Handlers"]

    LabelStudioApp --> Models
    LabelStudioApp --> APIs
    LabelStudioApp --> Permissions
    LabelStudioApp --> Signals
    DataManagerApp --> APIs
    DataManagerApp --> Models
```

Sources: [Makefile:1-16](), [.github/CODEOWNERS:18-20]()

---

## Testing Infrastructure

Testing ensures stability and quality of Label Studio components.

- Backend employs `pytest` for unit testing and `tavern` for API integration tests.
- Frontend tests are written with Jest using the Bun runtime for fast execution, with Cypress used for end-to-end testing and visual snapshot comparisons.
- Testing helpers and fixtures are shared across suites to ease mocking and standardize setup.
- Tests can be run locally or inside Docker containers for environment parity.

Comprehensive instructions on running and extending test suites are available in [Testing Infrastructure](#6.4).

```mermaid
%% Diagram: Testing Infrastructure Overview
graph LR
    BackendTests["pytest & tavern (backend)"]
    FrontendUnit["Jest + Bun (frontend unit tests)"]
    FrontendE2E["Cypress (integration & visual tests)"]
    TestHelpers["Test Helpers & Fixtures"]

    BackendTests --> TestHelpers
    FrontendUnit --> TestHelpers
    FrontendE2E --> TestHelpers
```

Sources: [Makefile:64-74](), [Dockerfile.testing:1-20]()

---

## Code Quality and Linting

Maintaining code quality and security uses an automated toolchain integrated with `pre-commit` git hooks:

- `ruff` for Python linting, `bandit` (augmented with custom security checks) for vulnerability scanning.
- `biome` and `stylelint` for frontend linting and CSS validation.
- `gitleaks` to prevent committing secrets.
- `CodeQL` for deeper code scanning and analysis.
- Automated formatting with tools such as `black`/`blue` (Python) and frontend auto-formatters ensure consistent code style.

Makefile targets assist running linters, formatters, and setting up git pre-commit hooks.

For a full explanation of linting configuration and standards, see [Code Quality and Linting](#6.5).

```mermaid
%% Diagram: Code Quality Toolchain
graph TB
    PreCommit["pre-commit hooks"]
    Ruff["ruff (Python linting)"]
    Bandit["bandit (security checks)"]
    Biome["biome (frontend linting)"]
    Gitleaks["gitleaks (secret scanning)"]
    CodeQL["CodeQL (code analysis)"]
    Formatter["code formatters (black/blue, biome)"]

    PreCommit --> Ruff
    PreCommit --> Bandit
    PreCommit --> Biome
    PreCommit --> Gitleaks
    PreCommit --> CodeQL
    PreCommit --> Formatter
```

Sources: [Makefile:81-98]()

---

## Development Workflows

Label Studio uses sophisticated automation workflows to streamline contribution and release processes:

- A slash command system in GitHub pull requests enables maintainers and contributors to trigger operations such as frontend builds, repository merges, Docker image creation, and Jira ticket updates simply by commenting commands like `/frontend` or `/git merge`.
- Feature flags (`flag_set`) modularize experimental or performance-sensitive code paths to safely integrate changes.
- Automated changelog generation and Zendesk ticket integration help maintain release notes and user support alignment.
- Repository synchronization bots facilitate automated syncing of forks and branches to keep code current.

For in-depth documentation on these workflows, see [Development Workflows](#6.6).

```mermaid
%% Diagram: Development Workflow Automation
graph LR
    PR["Pull Request"]
    SlashCmds["Slash Commands (/frontend, /git merge, /docker, /jira)"]
    FeatureFlags["Feature Flags (flag_set)"]
    Changelog["Automated Changelog Generation"]
    Zendesk["Zendesk Integration"]
    RepoSync["Automated Repository Synchronization"]

    PR --> SlashCmds
    PR --> FeatureFlags
    PR --> Changelog
    PR --> Zendesk
    PR --> RepoSync
```

Sources: [CONTRIBUTING.md:80-85]()

---

# Summary Diagram: Linking Natural Language Space to Code Entities

```mermaid
%% Diagram: Overview Linking Key Systems to Code Entities

graph TD
    LabelStudio["Label Studio (System)"]

    %% Environment Setup
    EnvSetup["Development Environment Setup"]
    EnvSetup -->|Tools & scripts| Poetry["Poetry (Python)"]
    EnvSetup -->|Tools & scripts| DockerCompose["Docker Compose"]
    Poetry --> Django["Django dev server (label_studio/manage.py)"]
    DockerCompose --> Nginx["nginx service"]
    DockerCompose --> Postgres["PostgreSQL DB"]
    DockerCompose --> App["Django app (uWSGI)"]

    %% Frontend
    Frontend["Frontend Development (web/)"]
    Frontend --> LSF["libs/editor (Label Studio Frontend)"]
    Frontend --> DM["libs/datamanager"]
    Frontend --> UI["libs/ui"]
    Frontend --> BunVite["Bun + Vite build"]

    %% Backend
    Backend["Backend Development (label_studio/)"]
    Backend --> Models["Models & Managers (models.py etc.)"]
    Backend --> APIs["Django REST Framework views & serializers"]
    Backend --> Permissions["Permissions and signal handlers"]

    %% Testing
    Testing["Testing Infrastructure"]
    Testing --> Pytest["pytest (backend)"]
    Testing --> JestBun["Jest + Bun (frontend unit)"]
    Testing --> Cypress["Cypress (e2e + visual)"]

    %% Code Quality
    CodeQuality["Code Quality and Linting"]
    CodeQuality --> Ruff["ruff Linter"]
    CodeQuality --> Bandit["bandit Security checks"]
    CodeQuality --> Biome["biome Frontend lint"]
    CodeQuality --> PreCommit["pre-commit hooks"]

    %% Workflows
    Workflows["Development Workflows"]
    Workflows --> SlashCmds["Slash commands in PRs"]
    Workflows --> Flags["Feature Flags"]
    Workflows --> ChangelogGen["Changelog generation"]
    Workflows --> ZendeskBot["Zendesk integration"]

    LabelStudio --> EnvSetup
    LabelStudio --> Frontend
    LabelStudio --> Backend
    LabelStudio --> Testing
    LabelStudio --> CodeQuality
    LabelStudio --> Workflows
```

This diagram maps natural language concepts such as "Frontend Development" and "Backend Development" to exact code entities and tools like the Django app `label_studio/manage.py`, frontend `libs/editor`, and testing frameworks used.

---

For detailed, step-by-step technical instructions and examples on each topic, please refer to the following pages:

- [Development Environment Setup](#6.1)
- [Frontend Development](#6.2)
- [Backend Development](#6.3)
- [Testing Infrastructure](#6.4)
- [Code Quality and Linting](#6.5)
- [Development Workflows](#6.6)

Sources: [README.md:119-132](), [Makefile](), [docker-compose.yml](), [web/package.json](), [.github/CODEOWNERS](), [CONTRIBUTING.md]()

---


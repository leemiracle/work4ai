<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · page 6 Testing, Tooling & Deployment · fetched 2026-11-12 -->

# Testing, Tooling & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/deploy-star-history.yml
- .gitignore
- auth/api.py
- deploy/demo/Dockerfile.backend
- deploy/demo/Dockerfile.frontend
- deploy/demo/Dockerfile.frontend-runtime
- deploy/demo/certbot-reload-nginx.sh
- deploy/demo/docker-compose.yml
- deploy/star-history-worker/README.md
- deploy/star-history-worker/scripts/update-readme.mjs
- deploy/star-history-worker/src/index.mjs
- deploy/star-history-worker/test/index.test.mjs
- deploy/star-history-worker/wrangler.jsonc
- test/conftest.py
- test/test_models/test_usage_record.py
- web/src/pages/ShortDramaStoryboardManualScene.spec.ts
- web/src/test/setup.ts

</details>



This page provides a high-level overview of the testing strategies, development tooling, deployment mechanisms, and operational aspects of the NovelVids platform. It covers how code quality is maintained through various test suites, how the application is packaged and deployed, and the continuous integration workflows that automate these processes. For detailed information on each topic, please refer to the linked child pages.

## Backend Test Suite

The backend codebase utilizes `pytest` for its comprehensive test suite. Tests are organized into a `test/` directory, mirroring the application's structure (e.g., `test_api`, `test_auth`, `test_controllers`, `test_services`, `test_models`). This organization ensures that tests are easily discoverable and maintainable, corresponding directly to the modules they validate. The `conftest.py` file plays a crucial role by defining shared fixtures, such as an in-memory SQLite database for isolated testing and patterns for stubbing external providers to control test environments.

For details, see [Backend Test Suite](#6.1).

Sources:
- [test/conftest.py:1-262]()
- [test/test_models/test_usage_record.py:1-36]()

## Frontend Test Setup

The frontend application employs `Vitest` for its unit and component testing. The configuration for `Vitest` is set up to integrate with `@testing-library/jest-dom` for enhanced DOM assertions. A key part of the frontend test setup is `web/src/test/setup.ts`, which includes global setup logic like enabling auto-unmount for Vue test utilities, mocking browser APIs such as `localStorage` and `IntersectionObserver`, and setting the default locale for internationalization tests. Component specifications follow conventions that involve mocking the API client (`api.ts`) to ensure tests are focused on component logic rather than backend interactions.

For details, see [Frontend Test Setup](#6.2).

Sources:
- [web/src/test/setup.ts:1-50]()
- [web/src/pages/ShortDramaStoryboardManualScene.spec.ts:1-146]()

## Deployment, Scripts & Ops

Deployment of NovelVids is primarily managed through `Docker` and `docker-compose`, facilitating both local development and production-like demo environments. The `deploy/demo` directory contains `docker-compose.yml` and various `Dockerfile`s (`Dockerfile.backend`, `Dockerfile.frontend`, `Dockerfile.frontend-runtime`) that define how the application services are built and run. `Nginx` configurations are included for serving the frontend and proxying backend requests, often integrated with `Certbot` for SSL certificate management.

A notable operational component is the `star-history` worker, a Cloudflare Worker that fetches GitHub star history and renders it as an SVG card. This worker is deployed via GitHub Actions, demonstrating an example of automated deployment for auxiliary services. The `scripts/` directory houses various utility scripts for tasks like creating demo snapshots, seeding databases, and performing backfills. `GitHub Actions` workflows automate testing, building, and deployment processes across the repository.

For details, see [Deployment, Scripts & Ops](#6.3).

### Deployment Architecture Overview

```mermaid
graph TD
    subgraph "Development/Demo Environment"
        User[("Developer/User")] -->|Accesses| NginxFrontend(Nginx Frontend)
        NginxFrontend -->|Serves Static Files| DockerFrontend(Docker: Frontend)
        NginxFrontend -->|Proxies API Requests| DockerBackend(Docker: Backend)
        DockerBackend -->|Interacts With| SQLiteDB(SQLite Database)
    end

    subgraph "Auxiliary Services"
        GitHubActions(GitHub Actions) -->|Deploys| CloudflareWorker(Cloudflare Worker: Star History)
        CloudflareWorker -->|Fetches Data From| GitHubAPI(GitHub API)
        CloudflareWorker -->|Renders SVG| SVGCard(SVG Star History Card)
        GitHubActions -->|Updates| README(README.md)
    end

    subgraph "Scripts & Automation"
        ScriptsDir(scripts/ directory)
        ScriptsDir -->|Manages| DemoSnapshot(Demo Snapshot)
        ScriptsDir -->|Manages| Seeds(Database Seeds)
        ScriptsDir -->|Manages| Backfills(Data Backfills)
        GitHubActions -->|Runs Tests & Builds| DockerBackend
        GitHubActions -->|Runs Tests & Builds| DockerFrontend
    end

    style User fill:#fff,stroke:#333,stroke-width:2px
    style NginxFrontend fill:#f9f,stroke:#333,stroke-width:2px
    style DockerFrontend fill:#ccf,stroke:#333,stroke-width:2px
    style DockerBackend fill:#ccf,stroke:#333,stroke-width:2px
    style SQLiteDB fill:#cfc,stroke:#333,stroke-width:2px
    style GitHubActions fill:#fcc,stroke:#333,stroke-width:2px
    style CloudflareWorker fill:#ffc,stroke:#333,stroke-width:2px
    style GitHubAPI fill:#eee,stroke:#333,stroke-width:2px
    style SVGCard fill:#eee,stroke:#333,stroke-width:2px
    style README fill:#eee,stroke:#333,stroke-width:2px
    style ScriptsDir fill:#eef,stroke:#333,stroke-width:2px
    style DemoSnapshot fill:#eef,stroke:#333,stroke-width:2px
    style Seeds fill:#eef,stroke:#333,stroke-width:2px
    style Backfills fill:#eef,stroke:#333,stroke-width:2px
```
Sources:
- [deploy/demo/docker-compose.yml]()
- [deploy/demo/Dockerfile.backend]()
- [deploy/demo/Dockerfile.frontend]()
- [deploy/demo/Dockerfile.frontend-runtime]()
- [deploy/demo/certbot-reload-nginx.sh]()
- [deploy/star-history-worker/src/index.mjs:1-160]()
- [deploy/star-history-worker/test/index.test.mjs:1-97]()
- [deploy/star-history-worker/wrangler.jsonc:1-16]()
- [deploy/star-history-worker/README.md:1-26]()
- [deploy/star-history-worker/scripts/update-readme.mjs:1-33]()
- [.github/workflows/deploy-star-history.yml:1-57]()

### Star History Worker Workflow

```mermaid
graph TD
    A[Push to main branch or workflow_dispatch] --> B{Changes in deploy/star-history-worker/ or .github/workflows/deploy-star-history.yml?}
    B -- Yes --> C[Run GitHub Action: Deploy Star Growth Card]
    C --> D[Checkout Repository]
    D --> E[Test card renderer (node --test test/index.test.mjs)]
    E --> F[Deploy card Worker to Cloudflare (wrangler-action)]
    F --> G{Deployment URL generated?}
    G -- Yes --> H[Update README.md with new URL (update-readme.mjs)]
    H --> I[Commit README.md changes]
    I --> J[Push changes to main branch]
    B -- No --> K[Skip workflow]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#fcc,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#eee,stroke:#333,stroke-width:2px
```
Sources:
- [.github/workflows/deploy-star-history.yml:1-57]()
- [deploy/star-history-worker/test/index.test.mjs:1-97]()
- [deploy/star-history-worker/scripts/update-readme.mjs:1-33]()

## Design Docs & Superpowers Workflow

The development process for new features often follows a structured "Superpowers Workflow" documented within the `docs/superpowers` directory. This workflow emphasizes a clear progression from initial plans and specifications to verification. Each feature typically has dedicated design documents that outline its purpose, technical implementation, and testing strategy. Additionally, a `design-qa.md` document serves as a checklist or guide for quality assurance during the design and implementation phases, ensuring that new features meet defined standards and requirements.

For details, see [Design Docs & Superpowers Workflow](#6.4).

Sources:
- [docs/superpowers/README.md]()
- [docs/design-qa.md]()

---


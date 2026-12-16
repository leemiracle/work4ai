<!-- source: DeepWiki mcp.deepwiki.com · repo promptfoo/promptfoo · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AGENTS.md](.github/AGENTS.md)
- [.github/workflows/deploy-launcher.yml](.github/workflows/deploy-launcher.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/image-actions.yml](.github/workflows/image-actions.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/promptfoo-code-scan.yml](.github/workflows/promptfoo-code-scan.yml)
- [.github/workflows/release-please-format.yml](.github/workflows/release-please-format.yml)
- [.github/workflows/release-please-sha-drift.yml](.github/workflows/release-please-sha-drift.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/tusk-test-runner-app-vitest-unit-tests.yml](.github/workflows/tusk-test-runner-app-vitest-unit-tests.yml)
- [.github/workflows/tusk-test-runner-vitest-unit-tests.yml](.github/workflows/tusk-test-runner-vitest-unit-tests.yml)
- [.github/workflows/validate-pr-title.yml](.github/workflows/validate-pr-title.yml)
- [.github/workflows/validate-renovate-config.yml](.github/workflows/validate-renovate-config.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [code-scan-action/AGENTS.md](code-scan-action/AGENTS.md)
- [docs/agents/AGENTS.md](docs/agents/AGENTS.md)
- [docs/agents/pr-conventions.md](docs/agents/pr-conventions.md)
- [docs/plans/2026-05-02-multi-package-system-proposal.md](docs/plans/2026-05-02-multi-package-system-proposal.md)
- [drizzle/AGENTS.md](drizzle/AGENTS.md)
- [release-please-config.json](release-please-config.json)
- [site/AGENTS.md](site/AGENTS.md)
- [site/CLAUDE.md](site/CLAUDE.md)
- [site/docs/contributing.md](site/docs/contributing.md)
- [site/docs/red-team/AGENTS.md](site/docs/red-team/AGENTS.md)
- [src/app/AGENTS.md](src/app/AGENTS.md)
- [src/assertions/AGENTS.md](src/assertions/AGENTS.md)
- [src/assertions/toolCallF1.ts](src/assertions/toolCallF1.ts)
- [src/codeScan/AGENTS.md](src/codeScan/AGENTS.md)
- [src/commands/AGENTS.md](src/commands/AGENTS.md)
- [src/contracts/AGENTS.md](src/contracts/AGENTS.md)
- [src/database/AGENTS.md](src/database/AGENTS.md)
- [src/matchers/AGENTS.md](src/matchers/AGENTS.md)
- [src/models/AGENTS.md](src/models/AGENTS.md)
- [src/prompts/AGENTS.md](src/prompts/AGENTS.md)
- [src/providers/AGENTS.md](src/providers/AGENTS.md)
- [src/redteam/AGENTS.md](src/redteam/AGENTS.md)
- [src/redteam/plugins/AGENTS.md](src/redteam/plugins/AGENTS.md)
- [test/AGENTS.md](test/AGENTS.md)
- [test/assertions/toolCallF1.test.ts](test/assertions/toolCallF1.test.ts)
- [test/release-please.test.ts](test/release-please.test.ts)

</details>



This document provides high-level guidance for contributors to the promptfoo codebase. It covers the development environment, build processes, testing infrastructure, and quality enforcement mechanisms.

For deep technical details on specific subsystems, please refer to the child pages linked throughout this guide.

## Build System and CI/CD

The promptfoo build system is centered around a TypeScript-to-JavaScript compilation process, while the web application is bundled via Vite. The CI/CD pipeline, managed through GitHub Actions, automates testing across multiple Node.js versions (22.22, 24.x, 26.x) and operating systems (Linux, Windows, macOS) [.github/workflows/main.yml:32-60](). The repository currently uses Node 22.22.0 as the floor for engine testing [.github/workflows/main.yml:91]().

The release process is automated using `release-please`, which handles version bumping and changelog generation for both the core `promptfoo` package and the `@promptfoo/code-scan-action` [release-please-config.json:10-28](). Deployment artifacts include npm packages published with OIDC provenance [.github/workflows/release-please.yml:111-113]() and multi-architecture Docker images published to GitHub Container Registry [.github/workflows/docker.yml:64-68]().

For details, see [Build System and CI/CD](#9.1).

**Build and Release Pipeline**

```mermaid
graph LR
    subgraph "Source_Space"
        CODE["TypeScript/React Source"]
        DOCS["Docusaurus Docs (site/)"]
    end

    subgraph "CI_Workflow [main.yml]"
        TEST["npm run test"]
        BUILD["npm run build"]
        LINT["npm run lint"]
    end

    subgraph "Release_Workflow [release-please.yml]"
        RP["release-please-action"]
        NPM["npm publish --provenance"]
        DOCKER["docker.yml (Workflow Call)"]
    end

    CODE --> TEST
    TEST --> BUILD
    BUILD --> LINT
    LINT --> RP
    RP --> NPM
    RP --> DOCKER
```

Sources: [.github/workflows/main.yml:32-60](), [.github/workflows/release-please.yml:51-55](), [.github/workflows/docker.yml:64-68](), [release-please-config.json:10-28]()

## Testing Infrastructure

Promptfoo employs a multi-tiered testing strategy to ensure reliability across its core engine and web interface. The codebase utilizes **Jest** for legacy logic and **Vitest** for the React application (`src/app`) and all new test files [site/docs/contributing.md:139-169]().

Testing categories include:
- **Unit Tests**: Isolated component testing. Vitest is mandatory for new files [test/AGENTS.md:169]().
- **Integration Tests**: Cross-component workflows, such as `test:integration` and `test:redteam:integration` [AGENTS.md:65-66]().
- **Smoke Tests**: Validating the **built CLI package** (`dist/src/main.js`) using `spawnSync` to ensure end-to-end functionality [test/AGENTS.md:203-206]().
- **Parallel Execution**: Large suites are sharded in CI [.github/workflows/main.yml:132]() and can be run via the **Tusk test runner** for high-concurrency execution using `Use-Tusk/test-runner` [.github/workflows/tusk-test-runner-app-vitest-unit-tests.yml:57-79]().

For details, see [Testing Infrastructure](#9.2).

Sources: [site/docs/contributing.md:139-149](), [AGENTS.md:63-69](), [.github/workflows/main.yml:130-136](), [test/AGENTS.md:203-206]()

## Code Quality

Code quality is enforced through a combination of linting, formatting, and architectural boundary checks. The project uses **Biome** for high-performance linting and formatting of JavaScript/TypeScript, while **Prettier** remains in use for CSS, Markdown, and YAML files [site/docs/contributing.md:177-186]().

Key quality gates include:
- **Dependency Validation**: Using `npm ci` with specific version overrides (e.g., `npm@11.11.0`) to avoid lockfile compatibility bugs in newer Node versions [.github/workflows/main.yml:124]().
- **Architecture Enforcement**: The project structure separates concerns into directories like `src/providers`, `src/redteam`, `src/commands`, and `src/server` [AGENTS.md:18-35]().
- **Type Safety**: Strict TypeScript compilation via `npm run tsc` or `tsc --build` is required [AGENTS.md:51]().
- **Security Scanning**: Automated adversarial scanning of the codebase itself via the `promptfoo/code-scan-action` which checks for LLM security vulnerabilities in code [.github/workflows/promptfoo-code-scan.yml:52-53]().

For details, see [Code Quality](#9.3).

Sources: [site/docs/contributing.md:125-126](), [AGENTS.md:54-61](), [.github/workflows/main.yml:118-129](), [.github/workflows/promptfoo-code-scan.yml:52-64]()

## Self-Hosting and Deployment

Promptfoo is designed to be easily self-hosted using containerization. The `Dockerfile` provides a build that includes both the Node.js runtime and a Python environment to support various providers.

The deployment architecture is centered on an Express server serving a React frontend and a SQLite database. Key configuration points include:
- **Persistence**: Database state and local configurations are typically stored in the `.promptfoo` directory within the user's home path [AGENTS.md:24-26]().
- **Networking**: The development server runs the Express API on port `15500` and the Vite web UI on port `3000` [site/docs/contributing.md:81-84]().
- **Health Checks**: The server provides a `/health` endpoint to ensure the application and database migrations are ready [.github/workflows/docker.yml:161-167]().

For details, see [Self-Hosting and Deployment](#9.4).

**Deployment Architecture**

```mermaid
graph TD
    subgraph "Container_Runtime [Docker]"
        EXPRESS["Express_Server (src/server/index.ts)"]
        WEB_UI["React_Frontend (src/app)"]
        SQLITE["SQLite/libSQL (src/database)"]
        PYTHON["Python_Worker (src/providers/python)"]
    end

    VOL["Persistent_Storage (.promptfoo/promptfoo.db)"]
    HEALTH["Health_Check (/health)"]

    EXPRESS --> SQLITE
    EXPRESS --> WEB_UI
    EXPRESS --> PYTHON
    SQLITE --- VOL
    EXPRESS --- HEALTH
```

Sources: [site/docs/contributing.md:81-84](), [AGENTS.md:18-35](), [.github/workflows/docker.yml:161-167]()

---


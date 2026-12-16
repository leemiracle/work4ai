<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 8 Infrastructure & CI/CD · fetched 2026-11-19 -->

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/contributing-check.mjs](.claude/hooks/contributing-check.mjs)
- [.claude/hooks/contributing-check.test.mjs](.claude/hooks/contributing-check.test.mjs)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-release.yml](.github/workflows/cli-release.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cli/LICENSE](cli/LICENSE)
- [scripts/dev-bootstrap.ps1](scripts/dev-bootstrap.ps1)
- [scripts/dev-bootstrap.sh](scripts/dev-bootstrap.sh)
- [scripts/dev-bootstrap.test.mjs](scripts/dev-bootstrap.test.mjs)

</details>



This page provides an overview of the FreeLLMAPI infrastructure, covering Docker containerization, multi-architecture GitHub Actions CI/CD pipelines, release workflows, environment bootstrapping, and contribution standards [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89](), [/.github/workflows/docker.yml:1-137](). FreeLLMAPI is designed as a local-first application emphasizing low-latency SQLite storage, multi-architecture support (`linux/amd64` and `linux/arm64`), and automated delivery.

For detailed information, refer to the child pages:
- [Docker & Container Deployment](#8.1) — Multi-stage Dockerfile, multi-arch CI pipeline, docker-compose configuration, healthcheck endpoint, volume persistence, and ENCRYPTION_KEY lifecycle / key rotation script.
- [Testing Infrastructure](#8.2) — Test organization across server/client/cli/desktop, integration vs unit tests, test helpers, key patterns (idempotency, stream integrity, fallback convergence, module purity), and how to run the suite.
- [Documentation Site, Examples & Repo Tooling](#8.3) — The docs/ tree (architecture, api, env, providers, fallback, logs, testing, install guides) and its zh-CN mirror, the docs landing page and install.sh, examples/fetch-relay-worker, scripts/dev-bootstrap, repo-assets, and .claude contributing hooks.

---

## System Infrastructure & Runtime Flow

The infrastructure manages configuration generation, containerization, native dependency compilation (`better-sqlite3` via `node-gyp`), and automated lifecycle hooks [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89](), [/.github/workflows/docker.yml:1-137]().

**Build and Runtime Configuration Flow**
```mermaid
graph TD
  subgraph "Environment_&_Config"
    devBootstrapSh["scripts/dev-bootstrap.sh"] -- "generates" --> envFile[".env"]
    devBootstrapPs1["scripts/dev-bootstrap.ps1"] -- "generates" --> envFile
    envFile -- "defines" --> encKey["ENCRYPTION_KEY"]
    encKey -- "secures" --> sqliteDb["SQLite_DB"]
    pkgJson["package.json"] -- "defines" --> engines["engines"]
  end

  subgraph "Process_Lifecycle"
    dockerfile["Dockerfile"] -- "entrypoint" --> dockerEntrypoint["docker-entrypoint.sh"]
    dockerEntrypoint -- "starts" --> indexJs["index.js"]
    dockerfile -- "checks" --> healthcheck["HEALTHCHECK"]
    healthcheck -- "pings" --> pingRoute["/api/ping"]
  end

  subgraph "Storage"
    sqliteDb -- "mounted to" --> dataDir["/app/server/data"]
    betterSqlite["better-sqlite3"] -- "native build" --> nodeGyp["node-gyp"]
  end

  pkgJson -- "scripts" --> buildArtifacts["Build_Artifacts"]
  dockerfile -- "multi-stage build" --> dockerImage["Docker_Image"]
```
Sources: [/Dockerfile:1-86](), [/docker-entrypoint.sh:1-51](), [/.github/workflows/docker.yml:1-137](), [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89]().

---

## Environment Configuration & Deployment

FreeLLMAPI relies on environment variables for core configuration, most notably `ENCRYPTION_KEY`, which secures provider API keys at rest. Local environments can be bootstrapped via cross-platform shell scripts that verify Node.js and npm versions, install dependencies idempotently, and generate missing `.env` files [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89]().

- **Multi-Runtime Support**: The codebase supports Docker containers [/Dockerfile:1-86](), desktop Electron apps, and bare-metal Node.js engines `>=20.18.0 <25.0.0` [/.github/workflows/ci.yml:16-19]().
- **Health Monitoring**: Docker deployments use a built-in health check script querying `/api/ping` [/Dockerfile:83-84]().
- **Volume Persistence**: SQLite state is persisted via named volumes mapped to `/app/server/data` [/Dockerfile:55-55](), with entrypoint permission handling for unprivileged execution [/docker-entrypoint.sh:32-49]().

For detailed deployment guides, volume management, and key rotation scripts, see [Docker & Container Deployment](#8.1).

Sources: [/Dockerfile:1-86](), [/docker-entrypoint.sh:1-51](), [/.github/workflows/ci.yml:10-20](), [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89]().

---

## Multi-Arch CI/CD Pipeline

The project utilizes native GitHub Actions runners to build and publish container images and CLI packages efficiently without QEMU emulation overhead [/.github/workflows/docker.yml:17-21]().

- **Multi-Arch Docker Build**: Builds natively for `linux/amd64` and `linux/arm64` using `ubuntu-24.04` and `ubuntu-24.04-arm` runners [/.github/workflows/docker.yml:23-33]().
- **Manifest Merging**: A dedicated `merge` job stitches architecture-specific digests into a single manifest pushed to the GitHub Container Registry (`ghcr.io`) [/.github/workflows/docker.yml:88-134]().
- **CLI Publishing**: The `cli-release.yml` workflow publishes the `freellmapi` package to npm using OIDC trusted publishing and provenance generation [/.github/workflows/cli-release.yml:1-116]().
- **Continuous Integration**: The `ci.yml` workflow runs migration round-trip tests, the complete test suite across matrix Node versions (`20` and `22`), code linting, and workspace compilation [/.github/workflows/ci.yml:10-49]().

For detailed pipeline configurations, see [Docker & Container Deployment](#8.1).

Sources: [/.github/workflows/docker.yml:1-137](), [/.github/workflows/cli-release.yml:1-116](), [/.github/workflows/ci.yml:1-49]().

---

## Development & Contributing Guidelines

Contributions are governed by strict verification loops, schema migration policies, and automated developer tooling.

| Component | Responsibility | Key Command |
| :--- | :--- | :--- |
| **Bootstrap** | Sets up `.env` and checks `node_modules` against `package-lock.json`. | `./scripts/dev-bootstrap.sh` [scripts/dev-bootstrap.sh:61-65]() |
| **Migrations** | Manages incremental schema changes in `server/src/db/migrations/`. | `npm run test:migrations` [/.github/workflows/ci.yml:31-32]() |
| **Testing** | Executes test suites for server, CLI, and client workspaces. | `npm test` [/.github/workflows/ci.yml:38-41]() |
| **Linting** | Enforces style guidelines across workspaces. | `npm run lint` [/.github/workflows/ci.yml:45-46]() |

Sources: [/.github/workflows/ci.yml:31-48](), [CONTRIBUTING.md:8-13]().

- **Schema Integrity**: Database migrations must use discrete files under `server/src/db/migrations/`. Previously applied migrations must never be modified [CONTRIBUTING.md:34-36]().
- **Commit Guardrails**: The repository includes optional Claude Code hooks that read `CONTRIBUTING.md` to remind agents of contribution rules before `git commit` or `git push` [CONTRIBUTING.md:56-58](), [/.claude/hooks/contributing-check.mjs:1-292]().

For comprehensive testing patterns and helper documentation, see [Testing Infrastructure](#8.2). For documentation site structure and repo tooling, see [Documentation Site, Examples & Repo Tooling](#8.3).

Sources: [/.github/workflows/ci.yml:1-49](), [/.github/workflows/docker.yml:1-137](), [CONTRIBUTING.md:1-117](), [/.claude/hooks/contributing-check.mjs:1-292]().

---

## Code-to-Infrastructure Mapping

This diagram maps infrastructure subsystem components to their implementing files and scripts in the repository, bridging natural language concepts to concrete code entities.

**Infrastructure Mapping**
```mermaid
graph LR
  subgraph "CI/CD_Workflows"
    githubActions["GitHub_Actions"] -- "runs" --> ciYml[".github/workflows/ci.yml"]
    githubActions -- "builds" --> dockerYml[".github/workflows/docker.yml"]
    githubActions -- "publishes" --> cliReleaseYml[".github/workflows/cli-release.yml"]
    dependabot[".github/dependabot.yml"] -- "updates" --> githubActions
  end

  subgraph "Container_Runtime"
    dockerEngine["Docker_Engine"] -- "parses" --> dockerfile["Dockerfile"]
    dockerCompose["Docker_Compose"] -- "configures" --> dockerComposeYml["docker-compose.yml"]
    healthcheck["HEALTHCHECK"] -- "probes" --> pingRoute["/api/ping"]
  end

  subgraph "Local_Tooling"
    devBootstrapSh["scripts/dev-bootstrap.sh"] -- "bootstraps" --> envFile[".env"]
    devBootstrapPs1["scripts/dev-bootstrap.ps1"] -- "bootstraps" --> envFile
    contributingMd["CONTRIBUTING.md"] -- "defines rules for" --> claudeHook[".claude/hooks/contributing-check.mjs"]
    claudeHook -- "validates" --> gitCommands["git commit/push"]
  end

  dockerfile -- "pushes_to" --> ghcr["ghcr.io"]
  cliPkg["cli/package.json"] -- "publishes_to" --> npmjs["npmjs.com"]
```
Sources: [/.github/workflows/docker.yml:14-15](), [/.github/workflows/ci.yml:1-38](), [/.github/workflows/cli-release.yml:1-116](), [/Dockerfile:83-84](), [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89](), [CONTRIBUTING.md:1-117](), [/.claude/hooks/contributing-check.mjs:1-292](), [/.github/dependabot.yml:1-8]().

---


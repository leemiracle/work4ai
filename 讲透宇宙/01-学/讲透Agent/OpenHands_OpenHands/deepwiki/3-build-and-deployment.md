<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 3 Build and Deployment · fetched 2026-11-13 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [config/defaults.json](config/defaults.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)

</details>



This page serves as a high-level overview of the build, packaging, and deployment architecture for **Agent Canvas** (`@openhands/agent-canvas`). It covers how the React frontend, Python agent-server, and automation backend are unified into distributable artifacts including npm packages, container images, desktop binaries, and Kubernetes Helm charts.

For details on setting up a local development environment, see [Getting Started](#2). For details on the stack orchestration scripts, see [Stack Orchestration](#4).

## Overview

Agent Canvas uses a multi-layered build and packaging strategy to support diverse runtime environments, transitioning from source code to production-ready artifacts through automated pipelines.

### Build Artifact Mapping
The following diagram bridges natural language system components to their concrete implementation code entities and distribution channels.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI["ReactFrontend"]
        SRV["AgentServerPython"]
        AUTO["AutomationBackend"]
        CLI["CLIUnifierScript"]
    end

    subgraph "CodeEntitySpace"
        VITE_CFG["viteConfig"]
        DOCKER_FILE["dockerfile"]
        PKG_JSON["packageJson"]
        BIN_MJS["binScript"]
        HELM_CHART["helmChart"]
    end

    subgraph "DistributionArtifacts"
        NPM_PKG["npmPackage"]
        DOCKER_IMG["dockerImage"]
        HELM_DIST["helmRepo"]
    end

    UI --> VITE_CFG
    VITE_CFG --> NPM_PKG
    SRV --> DOCKER_FILE
    AUTO --> DOCKER_FILE
    DOCKER_FILE --> DOCKER_IMG
    BIN_MJS --> NPM_PKG
    HELM_CHART --> HELM_DIST
    PKG_JSON --> NPM_PKG
```
Sources: [package.json:2-18](), [docker/Dockerfile:1-20](), [config/defaults.json:1-18](), [helm/agent-canvas/Chart.yaml:1-16]()

---

## Docker Image Building

Agent Canvas is distributed as an all-in-one Docker image combining the Frontend React SPA, the Agent Server Python SDK, and the Automation Backend. 

The build pipeline leverages multi-stage compilation in `docker/Dockerfile`, extracting version pins and default values directly from `config/defaults.json` to generate runtime environments [config/defaults.json:1-18](), [docker/Dockerfile:1-155](). Local container builds are orchestrated via `scripts/docker-build.mjs` [package.json:108-108]().

For deep technical details on multi-stage layers, build arguments, and entrypoint configuration, see [Docker Image Building](#3.1).

Sources: [docker/Dockerfile:1-155](), [config/defaults.json:1-18](), [package.json:108-108]()

---

## CI/CD Pipeline

The project uses GitHub Actions workflows to automate quality checks, testing, and artifact distribution across registries.

### Key Workflows
* **CI (`ci.yml`)**: Executes linting, unit tests, and builds on pull requests [package.json:75-117]()
* **Docker (`docker.yml`)**: Builds multi-arch container images (`linux/amd64` and `linux/arm64`) and pushes them to GHCR.
* **npm Publish (`npm-publish.yml`)**: Publishes `@openhands/agent-canvas` to the npm registry with provenance.
* **Mock-LLM E2E (`mock-llm-e2e.yml`)**: Validates integration using Playwright against a Python mock LLM server.

For detailed pipeline stages, tagging strategies, and multi-arch manifest merging, see [CI/CD Pipeline](#3.2).

Sources: [package.json:75-117](), [config/defaults.json:1-18]()

---

## Release Orchestration

Agent Canvas follows a version-pinned release cycle governed by `package.json` and `config/defaults.json` [package.json:3-3](), [config/defaults.json:3-7]().

### Release Pipeline Flow
```mermaid
sequenceDiagram
    participant Main as "GitHubMainBranch"
    participant CI as "CIWorkflow"
    participant Pub as "NpmPublishWorkflow"
    participant Dkr as "DockerWorkflow"
    
    Main->>CI: "PushTagV1.34.0"
    CI->>CI: "npmRunBuildApp"
    CI->>CI: "npmRunBuildLib"
    Main->>Pub: "TriggerOnTag"
    Pub->>Pub: "VerifyVersionMatchesTag"
    Pub->>npm: "npmPublishProvenance"
    Main->>Dkr: "TriggerOnTag"
    Dkr->>GHCR: "PushMultiArchManifest"
```
Sources: [package.json:3-3](), [config/defaults.json:3-7]()

---

## Electron Desktop App

The Electron desktop application provides a native standalone experience for macOS and Windows by bundling the service stack, UI, and required Python `uv` / Node runtimes [package.json:110-116]().

* **Main Process**: Managed via `electron/main.mjs` for lifecycle and window control.
* **Packaging**: Configured via `electron-builder.config.mjs` for native binary generation.

For complete documentation on path resolution, loading screens, and bundled binaries, see [Electron Desktop App](#3.3).

Sources: [package.json:110-116]()

---

## Helm Chart and Kubernetes Deployment

For cloud-native orchestrations, the `helm/agent-canvas` chart packages Agent Canvas for enterprise Kubernetes deployments [helm/agent-canvas/Chart.yaml:1-16]().

* **Architecture**: Deploys the unified stack as a `StatefulSet` with persistent storage for conversations and workspace state.
* **Access**: Exposes the unified proxy port via configurable Ingress objects and RBAC policies.

For deployment templates, security configurations, and multi-user notes, see [Helm Chart and Kubernetes Deployment](#3.4).

Sources: [config/defaults.json:1-34]()

---

## Self-Hosting Guide

Agent Canvas supports self-hosting on private virtual machines or physical servers using either Docker images or the `agent-canvas` CLI binary [package.json:17-17]().

* **Security**: Enforces API authentication via environment variables such as `LOCAL_BACKEND_API_KEY` [playwright.mock-llm.config.ts:42-46]().
* **Proxying**: Relies on `scripts/ingress.mjs` for path-based routing under a single port.

For server provisioning guides, TLS setup, and `--public` mode instructions, see [Self-Hosting Guide](#3.5).

Sources: [package.json:17-17](), [config/defaults.json:1-34]()

---


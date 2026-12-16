<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 8 Build, Release & Deployment · fetched 2026-11-12 -->

# Build, Release & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/debug.yml
- README.md
- apps/desktop/scripts/build.ts
- apps/desktop/scripts/macXcrun.ts
- electrobun.config.ts

</details>



This page provides a high-level overview of the build and distribution processes for Toonflow, covering desktop builds and packaging, continuous integration workflows, the standalone update server, and server/Docker deployment. It also touches upon contributing and development workflows. The goal is to provide a clear understanding of how the codebase is transformed into deployable artifacts and managed through its lifecycle.

## Deployment Architecture

Toonflow's deployment architecture is designed to support various environments, from desktop applications to containerized server deployments. The following diagram illustrates the key components and their relationships in the build and release process.

```mermaid
graph TD
    subgraph "Development & Source"
        A[("Source Code<br/>(Bun Monorepo)")]
        B["electrobun.config.ts<br/>(Desktop Build Config)"]
        C["apps/desktop/scripts/build.ts<br/>(Desktop Build Script)"]
        D["apps/desktop/scripts/release.ts<br/>(Desktop Release Script)"]
        E["apps/server/scripts/buildStandalone.ts<br/>(Server Build Script)"]
        F["Dockerfile<br/>(Docker Configuration)"]
        G["compose.yaml<br/>(Docker Compose)"]
        H[".github/workflows/release.yml<br/>(CI/CD Workflow)"]
        I[".github/workflows/debug.yml<br/>(CI/CD Debug Workflow)"]
    end

    subgraph "Build & Packaging"
        J["Desktop Artifacts<br/>(.exe, .dmg, .AppImage)"]
        K["Update Manifests<br/>(-update.json)"]
        L["Patch Files<br/>(.patch)"]
        M["Server Standalone Build<br/>(apps/server/build)"]
        N["Docker Image"]
    end

    subgraph "Distribution & Deployment"
        O["Desktop End-Users"]
        P["Update Server<br/>(apps/updateServer)"]
        Q["Self-Hosted Server<br/>(Docker / Bare Metal)"]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I

    C --> J
    D --> J
    D --> K
    D --> L
    E --> M
    F --> N
    G --> N

    H --> J
    H --> K
    H --> L
    H --> M
    H --> N

    J --> O
    K --> P
    L --> P
    M --> Q
    N --> Q
```
**Sources:** [apps/desktop/scripts/build.ts:1-64](), [.github/workflows/debug.yml:1-180](), [electrobun.config.ts:1-63]()

### Build Pipeline to Code Entity Mapping

The following diagram bridges natural language deployment concepts to specific code files and scripts within the repository structure.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NLConfig["Desktop Configuration"]
        NLBuild["Desktop Build Pipeline"]
        NLNotarize["macOS Notarization Wrapper"]
        NLCICD["CI/CD Matrix Workflows"]
    end

    subgraph "Code Entity Space"
        CEConfig["electrobun.config.ts"]
        CEBuild["apps/desktop/scripts/build.ts"]
        CEMacXcrun["apps/desktop/scripts/macXcrun.ts"]
        CEDebugWorkflow[".github/workflows/debug.yml"]
    end

    NLConfig --> CEConfig
    NLBuild --> CEBuild
    NLNotarize --> CEMacXcrun
    NLCICD --> CEDebugWorkflow
```
**Sources:** [electrobun.config.ts:1-63](), [apps/desktop/scripts/build.ts:1-64](), [apps/desktop/scripts/macXcrun.ts:1-23](), [.github/workflows/debug.yml:1-180]()

---

## Deployment Options

Toonflow supports various deployment methods, each tailored for different use cases.

### Desktop Build & Packaging
The desktop application is built and packaged for Windows and macOS. This involves configuring `electrobun.config.ts` for asset copying and targeting specific platforms [electrobun.config.ts:1-63](). Scripts like `apps/desktop/scripts/build.ts` handle the compilation of the desktop application and native helpers, while `apps/desktop/scripts/release.ts` is responsible for generating version snapshots, update manifests, and patch files for incremental updates [apps/desktop/scripts/build.ts:1-72](). macOS builds include localization tools via `apps/desktop/scripts/macXcrun.ts`, and Windows builds utilize NSIS for installer creation.

For details, see [Desktop Build & Packaging](#8.1).

**Sources:** [electrobun.config.ts:1-63](), [apps/desktop/scripts/build.ts:1-72](), [apps/desktop/scripts/macXcrun.ts:1-23]()

### CI/CD Workflows
Continuous Integration and Continuous Deployment (CI/CD) are managed through GitHub Actions. The `.github/workflows/release.yml` and `.github/workflows/debug.yml` define automated build and release processes [.github/workflows/debug.yml:1-180](). These workflows are triggered by specific conditions, target platform matrices (such as `windowsX64`, `macArm64`, `macX64`, and `androidArm64`), select appropriate runners, parse version numbers from configuration or tags, handle macOS code signing and notarization, and publish final artifacts [.github/workflows/debug.yml:1-180]().

For details, see [CI/CD Workflows](#8.2).

**Sources:** [.github/workflows/debug.yml:1-180]()

### Update Server
The `apps/updateServer` module provides a standalone Bun+Express static download service for distributing updates. This server is responsible for serving release snapshots and update manifests. The publish script manages the semantics of publishing new releases, including patch retention and atomic replacement of manifest files to ensure consistent updates for desktop clients.

For details, see [Update Server](#8.3).

**Sources:** [electrobun.config.ts:51-56]()

### Standalone Server & Docker
Toonflow can be deployed as a headless server, enabling self-hosted browser access. The server build scripts under `apps/server/scripts/` are used to create a standalone server build, with `src/index.ts` acting as the main entry point. Dockerization is supported through `Dockerfile` and `compose.yaml`, allowing for easy deployment and management in containerized environments.

For details, see [Standalone Server & Docker](#8.4).

**Sources:** [README.md:1-115]()

### Contributing & Development Workflow
The project encourages contributions and provides clear guidelines for developers. Key documents like `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and `AGENTS.md` outline contribution standards. Development conventions, workflows for plugin compilation (`dev:plugins`), type checking commands, and localization contributions via `packages/i18n` are documented across the repository [apps/desktop/scripts/build.ts:14-17]().

For details, see [Contributing & Development Workflow](#8.5).

**Sources:** [README.md:1-41](), [apps/desktop/scripts/build.ts:14-17]()

---


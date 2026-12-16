<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 9 Build, Packaging and Deployment · fetched 2026-11-19 -->

# Build, Packaging and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.release-it.json](.release-it.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/promote-dist-server.mjs](scripts/promote-dist-server.mjs)
- [server/tsconfig.json](server/tsconfig.json)

</details>



This page provides an overview of the build scripts, release automation, and distribution channels for CloudCLI. CloudCLI supports multiple deployment targets including self-hosted npm packages, Electron desktop applications, and containerized Docker sandboxes.

For detailed information, refer to the child pages:
- [Build System and TypeScript Configuration](#9.1)
- [Environment Configuration](#9.2)
- [Release Automation](#9.3)
- [Desktop Application (Electron)](#9.4)
- [Docker and Sandbox Deployment](#9.5)

---

## Build and Compilation Overview

The build pipeline compiles the React frontend using Vite and the Node.js backend using TypeScript (`tsc`) with path aliases (`tsc-alias`). A dedicated promotion script ensures atomic updates to live server deployments.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        "ClientBuild"["Vite Client Build"]
        "ServerBuild"["TypeScript Server Build"]
        "PromotionScript"["Atomic Server Promotion"]
    end

    subgraph "CodeEntitySpace"
        "vite_config"["vite.config"]
        "package_json"["package.json:47-51"]
        "server_tsconfig"["server/tsconfig.json:1-40"]
        "promote_script"["scripts/promote-dist-server.mjs:1-51"]
    end

    "ClientBuild" --> "package_json"
    "ServerBuild" --> "server_tsconfig"
    "ServerBuild" --> "promote_script"
    "PromotionScript" --> "promote_script"

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [package.json:47-51](), [server/tsconfig.json:1-40](), [scripts/promote-dist-server.mjs:1-50]()

The build process is coordinated via scripts defined in `package.json`. The client is built into `dist/` [package.json:17](), while the server is compiled to `dist-server.next/` before being safely atomically moved to `dist-server/` via `scripts/promote-dist-server.mjs` [server/tsconfig.json:30](), [scripts/promote-dist-server.mjs:32-50]().

---

## Release Automation and Distribution Channels

Releases are managed via `release-it` and GitHub Actions workflows, publishing updates to npm, GitHub Releases, and packaging desktop binaries.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        "ReleaseWorkflow"["GitHub Actions Release Workflow"]
        "ReleaseIt"["Release-it Automation Tool"]
        "ElectronBuilder"["Electron Builder Packaging"]
    end

    subgraph "CodeEntitySpace"
        "workflow_yaml" [.github/workflows/release.yml:1-80]
        "release_json" [.release-it.json:1-42]
        "package_build" [package.json:67-152]
    end

    "ReleaseWorkflow" --> "workflow_yaml"
    "ReleaseIt" --> "release_json"
    "ElectronBuilder" --> "package_build"

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [.github/workflows/release.yml:1-79](), [.release-it.json:1-42](), [package.json:67-152]()

The distribution pipeline handles multiple channels:
- **npm Package**: Published via `release-it` using trusted publishing OIDC credentials [package.json:2-3](), [.github/workflows/release.yml:45-64]().
- **Electron Desktop**: Packaged via `electron-builder` with targets for macOS (`dmg`), Windows (`nsis`), and Linux (`deb`) [package.json:41-43](), [package.json:67-152]().
- **Docker and Sandbox**: Containerized deployment configurations.

---

## Child Pages

- **[Build System and TypeScript Configuration](#9.1)** — package.json scripts, client (Vite) and server (`tsc` + `tsc-alias` + `promote-dist-server`) builds, `tsconfig` layout, oxlint, husky hooks, tests.
- **[Environment Configuration](#9.2)** — `.env.example` variables, vite.config proxying, ports, subpath hosting via nginx template, CLI service options.
- **[Release Automation](#9.3)** — `release-it` configuration and changelog sections, GitHub Actions release/docker/desktop workflows, server bundle, issue templates, contributing guide.
- **[Desktop Application (Electron)](#9.4)** — `electron/main.js`, `desktopWindow`, viewHost and tabs, launcher, local server installer, cloud mode, desktop notifications, icon generation scripts, packaging targets and `cloudcli://` protocol.
- **[Docker and Sandbox Deployment](#9.5)** — `docker/claude-code` and `docker/codex` images, shared install/start scripts, docker GitHub workflow, `sbx` sandbox mode, `redirect-package`.

---


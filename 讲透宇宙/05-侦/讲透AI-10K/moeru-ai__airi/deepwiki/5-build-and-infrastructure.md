<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · page 5 Build and Infrastructure · fetched 2026-11-19 -->

# Build and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/save-turbo-cache/action.yml](.github/actions/save-turbo-cache/action.yml)
- [.github/actions/setup-workspace/action.yml](.github/actions/setup-workspace/action.yml)
- [.github/workflows/autofix.yaml](.github/workflows/autofix.yaml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/crowdin-cron-sync.yml](.github/workflows/crowdin-cron-sync.yml)
- [.github/workflows/deploy-cloudflare-workers-preview-prepare.yml](.github/workflows/deploy-cloudflare-workers-preview-prepare.yml)
- [.github/workflows/i18n-locale-check.yml](.github/workflows/i18n-locale-check.yml)
- [.github/workflows/release-docker.yaml](.github/workflows/release-docker.yaml)
- [.github/workflows/tamagotchi-linux-window-smoke.yml](.github/workflows/tamagotchi-linux-window-smoke.yml)
- [apps/stage-tamagotchi/package.json](apps/stage-tamagotchi/package.json)
- [apps/stage-web/Dockerfile](apps/stage-web/Dockerfile)
- [apps/stage-web/package.json](apps/stage-web/package.json)
- [cspell.config.yaml](cspell.config.yaml)
- [package.json](package.json)
- [packages/font-cjkfonts-allseto/package.json](packages/font-cjkfonts-allseto/package.json)
- [packages/font-departure-mono/package.json](packages/font-departure-mono/package.json)
- [packages/font-xiaolai/package.json](packages/font-xiaolai/package.json)
- [packages/memory-pgvector/package.json](packages/memory-pgvector/package.json)
- [packages/server-runtime/package.json](packages/server-runtime/package.json)
- [packages/server-sdk/package.json](packages/server-sdk/package.json)
- [packages/server-shared/package.json](packages/server-shared/package.json)
- [packages/stage-ui/package.json](packages/stage-ui/package.json)
- [packages/ui-loading-screens/package.json](packages/ui-loading-screens/package.json)
- [packages/ui-transitions/package.json](packages/ui-transitions/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/unocss-preset-fonts/package.json](packages/unocss-preset-fonts/package.json)
- [plugins/airi-plugin-web-extension/package.json](plugins/airi-plugin-web-extension/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [server/apps/api/Dockerfile](server/apps/api/Dockerfile)
- [server/apps/api/production/railway/Dockerfile](server/apps/api/production/railway/Dockerfile)
- [server/apps/auth/Dockerfile](server/apps/auth/Dockerfile)
- [turbo.json](turbo.json)

</details>



This wiki page provides an overview of the build system, packaging, and deployment infrastructure for the AIRI project. The infrastructure coordinates TypeScript package compilation, multi-platform application bundling, and continuous integration and delivery pipelines across the monorepo.

This is a parent page. Detailed technical documentation is available in the following child pages:
- [Build System Overview](#5.1) — High-level overview of Turbo, pnpm, and the build orchestration
- [Monorepo Management](#5.2) — Document pnpm workspace configuration, dependency catalogs, version bumping, and `tsdown` package building. Covers `patches/` directory for dependency patches.
- [Frontend Build Configuration](#5.3) — Document Vite and Electron-Vite configuration, UnoCSS presets, unplugin ecosystem, and bundling
- [Nix Package Management](#5.4) — Document Nix flakes, `package.nix`, development shells, asset/deps hashes, and reproducible builds
- [CI/CD Pipelines](#5.5) — Overview of GitHub Actions workflows, PR triage automation, and release automation
- [Backend Server (server/)](#5.6) — Document the Hono-based HTTP/WebSocket backend under `server/apps/api` and `server/apps/auth` including auth, billing, LLM router, observability, Redis, PostgreSQL, and Caddy dev proxy. Also covers `apps/ui-server-auth` OAuth/OIDC sign-in UI.
- [Testing Infrastructure](#5.7) — Document Vitest configuration (unit, browser, contract tests), Playwright browser mode, `vitest-plugin-fakemic`, testing-audio fixtures, and scenario-based screenshot tests.
- [Documentation Site (VitePress)](#5.8) — Document the `docs/` VitePress site: custom theme and components, localized content trees, blog/DevLog posts, sponsors generation scripts, and deployment.
- [Evaluation Harnesses (evals/)](#5.9) — Document the `evals/` directory: `asr-rewrite` evaluation of transcription post-processing and `tts-speech-formula` evaluation of math/chemistry speech transformers, including how cases are defined and scored.

Sources: [package.json:101-110](), [pnpm-workspace.yaml:30-38]()

---

## Build and Deployment Architecture

The AIRI monorepo coordinates multiple workspaces (`apps/`, `packages/`, `server/`, `docs/`) using Turborepo and pnpm scripts to build, bundle, and deploy applications across web, desktop, and mobile targets [package.json:29-33]().

### Diagram: Build and Deployment Pipeline Mapping

```mermaid
graph TB
    subgraph "Workspace Source Spaces"
        apps_web["apps/stage-web"]
        apps_tama["apps/stage-tamagotchi"]
        server_api["server/apps/api"]
        docs_site["docs/"]
    end

    subgraph "Orchestration Layer"
        root_pkg["@proj-airi/root"]
        turbo_build["turbo run build"]
        pnpm_exec["pnpm --recursive"]
    end

    subgraph "Build Tooling Layer"
        vite_bin["vite build"]
        evite_bin["electron-vite build"]
        tsdown_bin["tsdown"]
        vitepress_bin["vitepress build"]
    end

    subgraph "Deployment and Release Targets"
        cf_pages["Cloudflare Pages"]
        gh_releases["GitHub Releases"]
        npm_reg["npm Registry"]
        gh_pages["GitHub Pages"]
    end

    root_pkg --> turbo_build
    root_pkg --> pnpm_exec

    turbo_build --> apps_web & apps_tama & server_api
    pnpm_exec --> docs_site

    apps_web --> vite_bin
    apps_tama --> evite_bin
    server_api --> tsdown_bin
    docs_site --> vitepress_bin

    vite_bin --> cf_pages
    evite_bin --> gh_releases
    tsdown_bin --> npm_reg
    vitepress_bin --> gh_pages
```

This diagram maps workspace source entities defined in root configuration [package.json:101-110]() to orchestration commands (`turbo run build` [package.json:29]()), build engines (`vite`, `electron-vite`, `tsdown`, `vitepress`), and destination artifact targets.

Sources: [package.json:29-33](), [apps/stage-web/package.json:13](), [apps/stage-tamagotchi/package.json:23](), [packages/server-runtime/package.json:39]()

---

### Diagram: Monorepo Package and Workspace Orchestration

```mermaid
graph LR
    subgraph "Workspace Configuration"
        ws_yaml["pnpm-workspace.yaml"]
        root_json["package.json"]
    end

    subgraph "Shared Packages"
        pkg_shared["packages/server-shared"]
        pkg_runtime["packages/server-runtime"]
    end

    subgraph "Build Execution"
        tsdown_build["tsdown"]
        turbo_typecheck["turbo run typecheck"]
    end

    ws_yaml --> pkg_shared
    root_json --> turbo_typecheck
    turbo_typecheck --> pkg_shared & pkg_runtime
    pkg_runtime --> tsdown_build
```

This diagram illustrates how `pnpm-workspace.yaml` and root `package.json` coordinate type checking and compilation for packages like `@proj-airi/server-shared` [packages/server-shared/package.json:2]() and `@proj-airi/server-runtime` [packages/server-runtime/package.json:2]() via `tsdown` [packages/server-runtime/package.json:39]().

Sources: [pnpm-workspace.yaml:30-38](), [package.json:29-43](), [packages/server-runtime/package.json:39]()

---

## Build Tools by Workspace

| Workspace Name | Workspace Directory | Build Tool | Primary Build Command |
|-----------------|---------------------|------------|-----------------------|
| `@proj-airi/stage-web` | `apps/stage-web/` [apps/stage-web/package.json:2]() | Vite | `vite build` [apps/stage-web/package.json:13]() |
| `@proj-airi/stage-tamagotchi` | `apps/stage-tamagotchi/` [apps/stage-tamagotchi/package.json:2]() | electron-vite | `electron-vite build` [apps/stage-tamagotchi/package.json:23]() |
| `@proj-airi/server-runtime` | `packages/server-runtime/` [packages/server-runtime/package.json:2]() | tsdown | `tsdown` [packages/server-runtime/package.json:39]() |
| `@proj-airi/docs` | `docs/` | VitePress | `vitepress build` |

Sources: [apps/stage-web/package.json:2-13](), [apps/stage-tamagotchi/package.json:2-23](), [packages/server-runtime/package.json:2-39]()

---

## 5.1 Build System Overview

The build system relies on Turborepo and pnpm workspaces to parallelize task execution across packages and applications. Dependency graphs determine the correct compilation order, ensuring core libraries (`@proj-airi/server-shared`, `@proj-airi/server-sdk`, etc.) are built before dependent applications (`apps/stage-web`, `apps/stage-tamagotchi`).

For details, see [Build System Overview](#5.1).

Sources: [package.json:29-33]()

---

## 5.2 Monorepo Management

The repository uses pnpm workspaces (`pnpm-workspace.yaml`) with catalog-driven dependency versioning (`catalogMode: prefer`) to maintain consistent versions across packages [pnpm-workspace.yaml:1-58](). Third-party packages requiring modifications are overridden or patched via the `patches/` directory [pnpm-workspace.yaml:59-65]() (e.g., `pixi-live2d-display` and `@xsai-ext/responses`). Shared packages are built using `tsdown` [packages/server-shared/package.json:36]().

For details, see [Monorepo Management](#5.2).

Sources: [pnpm-workspace.yaml:1-65](), [packages/server-shared/package.json:36]()

---

## 5.3 Frontend Build Configuration

Frontend applications utilize Vite and Electron-Vite configured with UnoCSS, Vue macros, and various plugins (`@proj-airi/vite-plugin-sherpaw`, `vite-plugin-pwa`, etc.). Bundling is optimized for browser execution, Electron renderer/main processes, and service workers.

For details, see [Frontend Build Configuration](#5.3).

Sources: [apps/stage-web/package.json:12-154](), [apps/stage-tamagotchi/package.json:21-39]()

---

## 5.4 Nix Package Management

Reproducible development environments and packaging are defined using Nix flakes, `package.nix`, development shells, and locked asset/dependency hashes. This ensures consistent builds across local development machines and CI runners.

For details, see [Nix Package Management](#5.4).

Sources: [pnpm-workspace.yaml:30-38]()

---

## 5.5 CI/CD Pipelines

GitHub Actions workflows automate continuous integration, PR validation, automated dependency hash updates, desktop releases, container publishing, and documentation deployments.

### 5.5.1 Desktop Release Workflow
Automates multi-platform Electron builds (`apps/stage-tamagotchi`), code signing, artifact renaming scripts, and auto-update manifests [apps/stage-tamagotchi/package.json:23-34](). For details, see [CI/CD Pipelines](#5.5).

### 5.5.2 Web and Docker Deployment
Handles Docker image publishing to GHCR, static deployment to Cloudflare Pages, Netlify, and HuggingFace Spaces. For details, see [CI/CD Pipelines](#5.5).

### 5.5.3 Package Publishing
Manages publishing flows for npm packages (such as `@proj-airi/server-sdk` [packages/server-sdk/package.json:2]() and `@proj-airi/server-runtime` [packages/server-runtime/package.json:2]()) and VS Code extensions. For details, see [CI/CD Pipelines](#5.5).

Sources: [package.json:29-33](), [apps/stage-tamagotchi/package.json:23-34](), [packages/server-sdk/package.json:2](), [packages/server-runtime/package.json:2]()

---

## 5.6 Backend Server (`server/`)

The backend infrastructure under `server/` consists of Hono-based HTTP/WebSocket services (`server/apps/api`, `server/apps/auth`), PostgreSQL/Drizzle ORM data persistence, Redis caching, and OpenTelemetry observability. The auth UI (`apps/ui-server-auth`) provides OAuth/OIDC sign-in interfaces [package.json:20-21]().

For details, see [Backend Server (server/)](#5.6).

Sources: [package.json:20-25](), [packages/server-runtime/package.json:2-54]()

---

## 5.7 Testing Infrastructure

Testing across the monorepo is powered by Vitest (unit, browser, and contract testing configurations) alongside Playwright browser mode, `vitest-plugin-fakemic`, audio fixtures, and scenario-based screenshot tests via `vishot` [package.json:35-48]().

For details, see [Testing Infrastructure](#5.7).

Sources: [package.json:35-48](), [apps/stage-tamagotchi/package.json:34-39]()

---

## 5.8 Documentation Site (VitePress)

The `docs/` workspace hosts the project's VitePress documentation site. It features custom themes, localized content trees, blog/DevLog feeds, automated sponsor generation scripts (`sponsorkit`), and automated deployment to GitHub Pages [package.json:42]() (via `sponsors:generate`).

For details, see [Documentation Site (VitePress)](#5.8).

Sources: [package.json:42]()

---

## 5.9 Evaluation Harnesses (`evals/`)

The `evals/` directory hosts specialized evaluation harnesses for validating AI components, including `asr-rewrite` for evaluating transcription post-processing and `tts-speech-formula` for assessing math and chemistry speech transformers. These harnesses define structured test cases and scoring mechanisms to measure accuracy and output stability.

For details, see [Evaluation Harnesses (evals/)](#5.9).

Sources: [pnpm-workspace.yaml:30-38]()

---


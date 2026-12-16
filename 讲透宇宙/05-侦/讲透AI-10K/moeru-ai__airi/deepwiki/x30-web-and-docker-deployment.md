<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Web and Docker Deployment · fetched 2026-11-19 -->

# Web and Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-cloudflare-auth-ui.yml](.github/workflows/deploy-cloudflare-auth-ui.yml)
- [.github/workflows/deploy-cloudflare-workers-dev-server.yml](.github/workflows/deploy-cloudflare-workers-dev-server.yml)
- [.github/workflows/deploy-cloudflare-workers-preview-deploy.yml](.github/workflows/deploy-cloudflare-workers-preview-deploy.yml)
- [.github/workflows/deploy-cloudflare-workers.yml](.github/workflows/deploy-cloudflare-workers.yml)
- [.github/workflows/deploy-huggingface-spaces.yml](.github/workflows/deploy-huggingface-spaces.yml)
- [.github/workflows/release-pkg.yaml](.github/workflows/release-pkg.yaml)
- [.github/workflows/release-pocket-android.yml](.github/workflows/release-pocket-android.yml)
- [.github/workflows/release-pocket-ios.yml](.github/workflows/release-pocket-ios.yml)
- [.github/workflows/release-tamagotchi-steam.yml](.github/workflows/release-tamagotchi-steam.yml)
- [.github/workflows/release-vsix.yaml](.github/workflows/release-vsix.yaml)
- [apps/stage-web/index.html](apps/stage-web/index.html)
- [apps/stage-web/netlify.toml](apps/stage-web/netlify.toml)
- [apps/ui-server-auth/README.md](apps/ui-server-auth/README.md)
- [apps/ui-server-auth/public/.assetsignore](apps/ui-server-auth/public/.assetsignore)
- [apps/ui-server-auth/public/404.html](apps/ui-server-auth/public/404.html)
- [apps/ui-server-auth/public/_headers](apps/ui-server-auth/public/_headers)
- [apps/ui-server-auth/public/_redirects](apps/ui-server-auth/public/_redirects)
- [apps/ui-server-auth/public/apple-touch-icon.png](apps/ui-server-auth/public/apple-touch-icon.png)
- [apps/ui-server-auth/public/favicon.ico](apps/ui-server-auth/public/favicon.ico)
- [apps/ui-server-auth/public/favicon.svg](apps/ui-server-auth/public/favicon.svg)
- [apps/ui-server-auth/public/maskable_icon_x192.png](apps/ui-server-auth/public/maskable_icon_x192.png)
- [apps/ui-server-auth/public/maskable_icon_x512.png](apps/ui-server-auth/public/maskable_icon_x512.png)
- [apps/ui-server-auth/public/open-graph.png](apps/ui-server-auth/public/open-graph.png)
- [apps/ui-server-auth/src/cloudflare-pages-routing.test.ts](apps/ui-server-auth/src/cloudflare-pages-routing.test.ts)
- [apps/ui-server-auth/vite.config.ts](apps/ui-server-auth/vite.config.ts)
- [packages/ui-loading-screens/netlify.toml](packages/ui-loading-screens/netlify.toml)
- [packages/ui-transitions/netlify.toml](packages/ui-transitions/netlify.toml)

</details>



## Purpose and Scope

This document details the deployment workflows, build architectures, and infrastructure configurations used by AIRI's web frontend (`apps/stage-web`), authentication micro-frontend (`apps/ui-server-auth`), and containerized distribution pipelines. It covers Cloudflare Workers and Pages deployments, Netlify hosting (`apps/stage-web/netlify.toml`), HuggingFace Spaces synchronization, and Cloudflare-based preview workflows.

Sources: [apps/stage-web/netlify.toml:1-20](), [.github/workflows/deploy-cloudflare-workers.yml:1-117]()

## Deployment Targets Overview

AIRI manages multiple deployment targets triggered via GitHub Actions and OCI automation:

| Target | Trigger | Purpose | URL / Registry |
| :--- | :--- | :--- | :--- |
| Cloudflare Workers (Production) | Push to `main` | Production frontend deployment | `airi.moeru.ai` [.github/workflows/deploy-cloudflare-workers.yml:58]() |
| Cloudflare Pages (`ui-server-auth`) | Push to `main` / workflow | Hosted authentication UI | `accounts.airi.build/ui` [.github/workflows/deploy-cloudflare-auth-ui.yml:24]() |
| Cloudflare Workers (Preview) | Pull Request to `main` | Frontend preview for PR testing | `pr-{NUM}-*.workers.dev` [.github/workflows/deploy-cloudflare-workers-preview-deploy.yml:1-190]() |
| Cloudflare Workers (ServerDev) | Push to `server-dev` | Backend dev/staging environment | `server-dev-*.workers.dev` [.github/workflows/deploy-cloudflare-workers-dev-server.yml:23]() |
| HuggingFace Spaces | Version tags / manual dispatch | Community web hosting | `huggingface.co/spaces/moeru-ai/airi` [.github/workflows/deploy-huggingface-spaces.yml:1-57]() |
| Netlify (`stage-web`) | Push/PR to web branches | Static and SPA hosting | Netlify URL [apps/stage-web/netlify.toml:1-4]() |

### Diagram: Multi-Platform Deployment Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "Trigger Space"
        PushMain["PushMainEvent[.github/workflows/deploy-cloudflare-workers.yml]"]
        PushServerDev["PushServerDevEvent[.github/workflows/deploy-cloudflare-workers-dev-server.yml]"]
        VersionTag["VersionTagEvent[.github/workflows/deploy-huggingface-spaces.yml]"]
        WorkflowDispatch["WorkflowDispatchEvent"]
    end

    subgraph "Build Action Space"
        WranglerUpload["WranglerAction[cloudflare/wrangler-action@v4]"]
        PagesDeploy["PagesDeployAction[cloudflare/wrangler-action@v4]"]
        HuggingFaceDeploy["HuggingFaceDeployJob[deploy-huggingface-spaces.yml]"]
    end

    subgraph "Target Platform Space"
        CFProd["CloudflareWorkersProd[airi.moeru.ai]"]
        CFAuthProd["CloudflarePagesAuthProd[accounts.airi.build/ui]"]
        CFAuthDev["CloudflarePagesAuthDev[server-dev.airi-server-auth.pages.dev/ui]"]
        CFDev["CloudflareWorkersDev[server-dev.airi.build]"]
        HFSpace["HuggingFaceSpace[moeru-ai/airi]"]
    end

    PushMain -- "Triggers" --> WranglerUpload
    PushMain -- "Triggers" --> PagesDeploy
    PushServerDev -- "Triggers" --> WranglerUpload
    PushServerDev -- "Triggers" --> PagesDeploy
    VersionTag -- "Triggers" --> HuggingFaceDeploy
    WorkflowDispatch -- "Triggers" --> HuggingFaceDeploy

    WranglerUpload -- "Deploys" --> CFProd
    WranglerUpload -- "Deploys" --> CFDev
    PagesDeploy -- "Deploys Prod" --> CFAuthProd
    PagesDeploy -- "Deploys Dev" --> CFAuthDev
    HuggingFaceDeploy -- "Deploys" --> HFSpace
```

Sources: [.github/workflows/deploy-cloudflare-workers.yml:1-117](), [.github/workflows/deploy-cloudflare-workers-dev-server.yml:1-129](), [.github/workflows/deploy-huggingface-spaces.yml:1-57](), [.github/workflows/deploy-cloudflare-auth-ui.yml:1-61]()

## Common Build Process

AIRI utilizes a monorepo structure managed through `pnpm` workspaces. Deployment pipelines invoke shared workspace build scripts:

1.  **Package Compilation**: Shared workspace libraries are built via pnpm filters `pnpm run build:packages` [.github/workflows/deploy-cloudflare-workers.yml:90]().
2.  **Frontend Applications**: `pnpm -F @proj-airi/stage-web run build` and `pnpm -F @proj-airi/ui-server-auth run build` build the Vite applications [apps/stage-web/netlify.toml:3](), [.github/workflows/deploy-cloudflare-workers-dev-server.yml:114]().
3.  **Documentation & UI**: Documentation and storybooks are compiled and bundled into distribution assets [apps/stage-web/netlify.toml:3](), [.github/workflows/deploy-cloudflare-workers.yml:95]().

Sources: [.github/workflows/deploy-cloudflare-workers.yml:1-117](), [apps/stage-web/netlify.toml:1-20]()

## Cloudflare Workers and Pages Deployment

### Frontend (`stage-web`)
Configured via `apps/stage-web/wrangler.toml`, the production worker serves static assets from `./dist` with SPA fallbacks. The `server-dev` deployment workflow compiles assets targeting `https://api-dev.airi.build` and uploads versioned outputs [.github/workflows/deploy-cloudflare-workers-dev-server.yml:55]().

### Authentication UI (`ui-server-auth`)
The authentication micro-frontend (`apps/ui-server-auth`) is deployed to Cloudflare Pages.
-   **Production Deployment**: The `Cloudflare Pages (Auth UI)` workflow deploys to the Cloudflare Pages project `airi-accounts-ui` on the `main` branch, resulting in `https://accounts.airi.build/ui/` [.github/workflows/deploy-cloudflare-auth-ui.yml:1-61]().
-   **Development Deployment**: The `Cloudflare Workers (server-dev)` workflow also deploys `ui-server-auth` to a Cloudflare Pages branch build at `https://server-dev.airi-server-auth.pages.dev/ui/` [.github/workflows/deploy-cloudflare-workers-dev-server.yml:90-127]().
-   Vite assets are bundled with routing rules defined for Cloudflare Pages.
-   Required environment variables for production:
    ```sh
    VITE_SERVER_URL=https://api.airi.build
    VITE_WEB_APP_URL=https://airi.moeru.ai/
    ```
    [.github/workflows/deploy-cloudflare-auth-ui.yml:52-54]()
-   For `server-dev` deployments, `VITE_SERVER_URL` is set to `https://api-dev.airi.build` [.github/workflows/deploy-cloudflare-workers-dev-server.yml:116]().
-   The `apps/ui-server-auth/README.md` specifies that Vue Router owns `/ui/*` and Vite assets are served from `/assets-v2/*` to avoid cache issues with Cloudflare Pages. It also mentions `public/_redirects` for SPA rewrite and `public/404.html` for missing assets [apps/ui-server-auth/README.md:26]().

Sources: [.github/workflows/deploy-cloudflare-workers.yml:1-117](), [.github/workflows/deploy-cloudflare-workers-dev-server.yml:1-129](), [.github/workflows/deploy-cloudflare-auth-ui.yml:1-61](), [apps/ui-server-auth/README.md:1-46]()

## Netlify Deployment

Static hosting via Netlify uses `apps/stage-web/netlify.toml`:
-   **Build Command**: Executes package compilation, Vite builds, documentation site generation, and Histoire stories export [apps/stage-web/netlify.toml:3]().
-   **Publish Path**: `/apps/stage-web/dist` [apps/stage-web/netlify.toml:4]().
-   **Redirects**: Rewrites all routes (`/*`) to `/index.html` for client-side routing support while preserving static asset handlers under `/assets/*` [apps/stage-web/netlify.toml:10-20]().

Sources: [apps/stage-web/netlify.toml:1-20]()

## HuggingFace Spaces Deployment

HuggingFace Spaces hosting uses specialized workflows (`.github/workflows/deploy-huggingface-spaces.yml`) with build flags `TARGET_HUGGINGFACE_SPACE` and `VITE_APP_TARGET_HUGGINGFACE_SPACE` enabled to adapt runtime behaviors for hosted community environments. It checks out the space repository via Git LFS and commits built artifacts directly. The deployment is triggered by version tags or manual workflow dispatch [.github/workflows/deploy-huggingface-spaces.yml:4-8]().

Sources: [.github/workflows/deploy-huggingface-spaces.yml:1-57]()

## Nix-Based Build, Docker, and Asset Management

AIRI uses Nix derivations and Dockerfiles for reproducible packaging, dependency tracking, and container asset staging across targets.

Sources: [.github/workflows/ci.yml:1-199](), [.github/workflows/deploy-cloudflare-workers.yml:1-117]()

---


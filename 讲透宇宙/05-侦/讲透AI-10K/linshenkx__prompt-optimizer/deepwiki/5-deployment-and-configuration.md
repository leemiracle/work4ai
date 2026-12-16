<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · page 5 Deployment and Configuration · fetched 2026-11-19 -->

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/user/README.md](docs/user/README.md)
- [docs/user/context-mode.md](docs/user/context-mode.md)
- [docs/user/context-mode_en.md](docs/user/context-mode_en.md)
- [docs/user/deployment/cloudflare-pages.md](docs/user/deployment/cloudflare-pages.md)
- [docs/user/deployment/cloudflare-pages_en.md](docs/user/deployment/cloudflare-pages_en.md)
- [docs/user/deployment/vercel.md](docs/user/deployment/vercel.md)
- [docs/user/deployment/vercel_en.md](docs/user/deployment/vercel_en.md)
- [mkdocs/docs/en/deployment/web.md](mkdocs/docs/en/deployment/web.md)
- [mkdocs/docs/zh/deployment/web.md](mkdocs/docs/zh/deployment/web.md)
- [vercel.json](vercel.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This document provides a high-level overview of deployment options, environment configuration patterns, and security considerations across the supported platforms of the Prompt Optimizer repository [README.md:25-58](). The system supports multi-platform targets—including web applications, containerized environments, desktop runtimes, and browser extensions—while sharing a unified core architecture [README.md:25-58]().

**Scope**: This parent page summarizes high-level deployment architectures and common configuration patterns. For deep technical implementation details, refer to the dedicated child pages:
- [Docker Deployment](#5.1) — Document Docker container architecture (Nginx + web app + MCP server), docker-compose configuration, supervisord and config generation scripts, multi-arch builds, environment variables, Basic Auth, and health checks.
- [Vercel and Cloudflare Deployment](#5.2) — Explain Vercel deployment via `vercel.json`, Cloudflare Workers via `wrangler.jsonc`, branch-based control, build commands, SPA rewrites, and access-password middleware (`middleware.js`, `api/auth.js`).
- [Desktop Distribution](#5.3) — Cover GitHub Releases workflow, `electron-builder` configuration, multi-platform builds, installer vs portable versions, auto-update manifests, release-notes generation scripts, and unsigned macOS policy.
- [Environment Configuration and API Keys](#5.4) — Document environment variable patterns (`VITE_*`, `MCP_*`, `ACCESS_*`), API key configuration methods, custom API setup (`VITE_CUSTOM_API_BASE_URL_{name}`), Electron env sync, and Prompt Garden env vars.
- [Security Architecture and CORS](#5.5) — Explain the pure client-side architecture, CORS challenges and solutions (Ollama config, proxy patterns, desktop CORS bypass), mixed content policies, proxy-route removal for SSRF safety, and access-password protection.

Sources: [README.md:25-58](), [docs/user/README.md:1-30]()

---

## Deployment Target Overview

The Prompt Optimizer repository supports four primary deployment pathways, each derived from the monorepo workspace to serve specific operational needs [README.md:25-58](). The frontend static assets, desktop packaging definitions, and container images are generated through modular build pipelines.

Title: "Deployment Artifacts and Distribution Mapping"
```mermaid
graph TB
    subgraph "Monorepo Workspace"
        [MONO]:::node["Prompt Optimizer Monorepo<br/>(pnpm-workspace.yaml)"]
    end
    
    subgraph "Build Artifacts"
        [WEB_DIST]:::node["packages/web/dist<br/>(Vite SPA bundle)"]
        [MCP_DIST]:::node["packages/mcp-server/dist<br/>(Node.js server index.js)"]
        [DESKTOP_PKG]:::node["packages/desktop/dist<br/>(electron-builder package)"]
        [DOCKER_CFG]:::node["docker/ directory<br/>(Dockerfile & compose files)"]
    end
    
    subgraph "Distribution Channels"
        [VERCEL]:::node["vercel.json<br/>(Vercel CDN Edge)"]
        [CLOUDFLARE]:::node["wrangler.jsonc<br/>(Cloudflare Workers/Pages)"]
        [DOCKERHUB]:::node["Docker Hub Registry<br/>(linshen/prompt-optimizer)"]
        [GH_RELEASES]:::node["GitHub Release Workflow<br/>(GitHub Releases)"]
    end
    
    [MONO] --> [WEB_DIST]
    [MONO] --> [MCP_DIST]
    [MONO] --> [DESKTOP_PKG]
    [MONO] --> [DOCKER_CFG]
    
    [WEB_DIST] --> [VERCEL]
    [WEB_DIST] --> [CLOUDFLARE]
    [WEB_DIST] --> [DOCKERHUB]
    [MCP_DIST] --> [DOCKERHUB]
    [DESKTOP_PKG] --> [GH_RELEASES]

    classDef node border-style:solid;
```

Sources: [README.md:25-58](), [docs/user/README.md:1-30]()

---

## 5.1 Docker Deployment

Docker deployment packages the static frontend bundle alongside the Model Context Protocol (MCP) server inside a single container image. Process management is handled by `supervisord`, which coordinates an Nginx reverse proxy routing root HTTP traffic (`/`) to the static SPA assets and API requests (`/mcp`) to the Node.js MCP server runtime [mkdocs/docs/zh/deployment/web.md:9-20]().

Title: "Docker Container Internal Routing Architecture"
```mermaid
graph TB
    subgraph "Container Boundary"
        [PORT]:::node["HTTP Port 8081/28081<br/>(docker-compose.yml)"]
    end
    
    subgraph "Runtime Services"
        [SUPERVISOR]:::node["supervisord<br/>(Process Manager)"]
        [NGINX]:::node["Nginx Reverse Proxy<br/>(/etc/nginx/http.d/)"]
        [STATIC_WEB]:::node["/usr/share/nginx/html<br/>(packages/web/dist)"]
        [MCP_SERVER]:::node["Node.js Server<br/>(packages/mcp-server/dist/index.js)"]
        [HEALTHZ]:::node["/healthz Endpoint<br/>(Container Health Check)"]
    end
    
    [PORT] --> [NGINX]
    [NGINX] -->|"Route /"| [STATIC_WEB]
    [NGINX] -->|"Route /mcp"| [MCP_SERVER]
    [NGINX] -->|"Route /healthz"| [HEALTHZ]
    
    [SUPERVISOR] -.-> [NGINX]
    [SUPERVISOR] -.-> [MCP_SERVER]

    classDef node border-style:solid;
```

For detailed configuration files, container health check endpoints, environment variable injection, and multi-architecture build scripts, see [Docker Deployment](#5.1).

Sources: [README.md:141-152](), [mkdocs/docs/zh/deployment/web.md:9-20]()

---

## 5.2 Vercel and Cloudflare Deployment

The web frontend can be deployed statically to cloud edge networks such as Vercel (configured via `vercel.json`) and Cloudflare Workers/Pages (configured via `wrangler.jsonc`) [vercel.json:1-30](), [mkdocs/docs/zh/deployment/web.md:50-88](). Vercel builds the SPA bundle and redirects client-side routing back to `index.html`, while optionally enforcing password protection through edge middleware (`middleware.js` and `api/auth.js`) [vercel.json:6-14](), [mkdocs/docs/zh/deployment/web.md:73-79](). Cloudflare uses Workers Static Assets routing defined in `wrangler.jsonc` [mkdocs/docs/zh/deployment/web.md:81-88]().

Title: "Vercel Edge Routing and Middleware Architecture"
```mermaid
graph LR
    subgraph "Vercel Edge Network"
        [INCOMING_REQ]:::node["HTTP Request<br/>(Prompt Optimizer URL)"]
        [MIDDLEWARE]:::node["middleware.js<br/>(Access Password Check)"]
    end
    
    subgraph "Serverless Functions"
        [AUTH_API]:::node["api/auth.js<br/>(Password Verification Endpoint)"]
    end
    
    subgraph "Static Storage"
        [INDEX_HTML]:::node["packages/web/dist/index.html<br/>(SPA Entrypoint)"]
    end
    
    [INCOMING_REQ] --> [MIDDLEWARE]
    [MIDDLEWARE] -->|"If Unauthenticated"| [AUTH_API]
    [MIDDLEWARE] -->|"If Authenticated or Public"| [INDEX_HTML]

    classDef node border-style:solid;
```

For details on branch-based deployment controls, build scripts, SPA rewrites, environment variables, and password protection middleware, see [Vercel and Cloudflare Deployment](#5.2).

Sources: [vercel.json:1-30](), [mkdocs/docs/zh/deployment/web.md:50-88](), [docs/user/deployment/vercel.md:47-50]()

---

## 5.3 Desktop Distribution

The desktop application targets Windows, macOS, and Linux using `electron-builder` bundled with GitHub Actions workflows [README.md:25-27](). It supports auto-updates via `electron-updater` for installer formats (`.exe`, `.dmg`, `.AppImage`), while portable archives are provided as companion downloads [README.zh-CN.md:123-128]().

Title: "Desktop Release and Update Pipeline"
```mermaid
graph TB
    subgraph "GitHub Actions CI/CD"
        [RELEASE_YML]:::node["Release Workflow<br/>(Workflow Trigger on v*.*.*)"]
        [RELEASE_NOTES]:::node["scripts/release-notes.js<br/>(Release Notes Generation)"]
    end
    
    subgraph "Build Packaging"
        [ELECTRON_BUILDER]:::node["electron-builder<br/>(Multi-platform packaging)"]
    end
    
    subgraph "Distribution & Updates"
        [GH_RELEASES]:::node["GitHub Releases<br/>(.exe, .dmg, .AppImage)"]
        [ELECTRON_UPDATER]:::node["electron-updater<br/>(In-app Auto-Update)"]
    end
    
    [RELEASE_YML] --> [RELEASE_NOTES]
    [RELEASE_YML] --> [ELECTRON_BUILDER]
    [RELEASE_NOTES] --> [GH_RELEASES]
    [ELECTRON_BUILDER] --> [GH_RELEASES]
    [GH_RELEASES] -.-> [ELECTRON_UPDATER]

    classDef node border-style:solid;
```

For details on tagging strategies, installer vs portable builds, release notes generation scripts, and unsigned macOS distribution policies, see [Desktop Distribution](#5.3).

Sources: [README.md:25-27](), [README.zh-CN.md:123-128]()

---

## 5.4 Environment Configuration and API Keys

Configuration variables are organized by prefixes to dictate where and how they apply (`VITE_*` for frontend build-time injection, `MCP_*` for server-side runtime options, and `ACCESS_*` for authentication control) [mkdocs/docs/zh/deployment/web.md:65-77](), [docs/user/deployment/vercel.md:43-49](). Custom dynamic models are supported via `VITE_CUSTOM_API_KEY_{suffix}` and `VITE_CUSTOM_API_BASE_URL_{suffix}` variables processed during initialization [README.zh-CN.md:106-108]().

Title: "Environment Variable Injection Flow"
```mermaid
graph TB
    subgraph "Configuration Sources"
        [ENV_FILE]:::node[".env / .env.local<br/>(Development & Docker)"]
        [VERCEL_SETTINGS]:::node["Vercel Dashboard<br/>Environment Variables"]
        [WRANGLER]:::node["wrangler.jsonc<br/>(Cloudflare Configuration)"]
    end
    
    subgraph "Build Pipeline"
        [VITE_INJECT]:::node["Vite Build Process<br/>(import.meta.env.* replacement)"]
    end
    
    subgraph "Application Consumption"
        [MODEL_MANAGER]:::node["ModelManager<br/>(API Key Storage & CRUD)"]
        [MCP_SERVER_CFG]:::node["MCP Server<br/>(process.env.MCP_*)"]
    end
    
    [ENV_FILE] --> [VITE_INJECT]
    [VERCEL_SETTINGS] --> [VITE_INJECT]
    [WRANGLER] --> [VITE_INJECT]
    
    [VITE_INJECT] --> [MODEL_MANAGER]
    [ENV_FILE] --> [MCP_SERVER_CFG]

    classDef node border-style:solid;
```

For complete documentation on environment patterns, custom API bases, Electron environment synchronization, and Prompt Garden variables, see [Environment Configuration and API Keys](#5.4).

Sources: [README.zh-CN.md:106-108](), [docs/user/deployment/vercel.md:43-49]()

---

## 5.5 Security Architecture and CORS

The Prompt Optimizer is built around a **pure client-side processing architecture**, meaning user data, history, and configuration reside locally in browser storage (IndexedDB via Dexie) while API requests communicate directly with AI providers [README.md:55](), [mkdocs/docs/zh/deployment/web.md:3-8](). Server-side proxy routes have been removed from the web app to eliminate Server-Side Request Forgery (SSRF) risks [docs/user/deployment/vercel_en.md:85-94]().

Title: "Client-Side Security and Direct Provider Communication"
```mermaid
graph TB
    subgraph "Client Runtime"
        [WEB_BROWSER]:::node["Browser / Desktop App<br/>(Pure Client-Side Processing)"]
        [INDEXED_DB]:::node["IndexedDBStorageProvider<br/>(Local API Keys & History)"]
    end
    
    subgraph "External Providers"
        [AI_PROVIDERS]:::node["AI Service Providers<br/>(OpenAI, Gemini, Ollama, etc.)"]
    end
    
    [WEB_BROWSER] -->|"Direct HTTPS / API Request"| [AI_PROVIDERS]
    [WEB_BROWSER] -.->|"Local Read/Write"| [INDEXED_DB]

    classDef node border-style:solid;
```

For information on addressing CORS challenges (such as Ollama headers and desktop CORS bypass), mixed content policies, proxy-route removal, and access-password protection middleware, see [Security Architecture and CORS](#5.5).

Sources: [README.md:55](), [mkdocs/docs/zh/deployment/web.md:3-8](), [docs/user/deployment/vercel_en.md:85-94]()

---


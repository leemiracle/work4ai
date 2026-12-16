<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 12 Configuration & Deployment · fetched 2026-11-19 -->

# Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/workflows/build-desktop.yml](.github/workflows/build-desktop.yml)
- [.github/workflows/convex-deploy.yml](.github/workflows/convex-deploy.yml)
- [.github/workflows/deploy-gate.yml](.github/workflows/deploy-gate.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/feed-validation.yml](.github/workflows/feed-validation.yml)
- [.github/workflows/lint-code.yml](.github/workflows/lint-code.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/mcp-live-smoke.yml](.github/workflows/mcp-live-smoke.yml)
- [.github/workflows/pro-bundle-freshness.yml](.github/workflows/pro-bundle-freshness.yml)
- [.github/workflows/proto-check.yml](.github/workflows/proto-check.yml)
- [.github/workflows/publish-go.yml](.github/workflows/publish-go.yml)
- [.github/workflows/publish-python.yml](.github/workflows/publish-python.yml)
- [.github/workflows/publish-ruby.yml](.github/workflows/publish-ruby.yml)
- [.github/workflows/security-audit.yml](.github/workflows/security-audit.yml)
- [.github/workflows/test-linux-app.yml](.github/workflows/test-linux-app.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/typecheck.yml](.github/workflows/typecheck.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [SELF_HOSTING.md](SELF_HOSTING.md)
- [api/_rate-limit-fallback.js](api/_rate-limit-fallback.js)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.redis-rest](docker/Dockerfile.redis-rest)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/nginx-embed-security-headers.conf](docker/nginx-embed-security-headers.conf)
- [docker/nginx-security-headers.conf](docker/nginx-security-headers.conf)
- [docker/nginx.conf](docker/nginx.conf)
- [docker/nginx.conf.template](docker/nginx.conf.template)
- [docker/redis-rest-proxy.mjs](docker/redis-rest-proxy.mjs)
- [e2e/runtime-fetch.spec.ts](e2e/runtime-fetch.spec.ts)
- [index.html](index.html)
- [pro-test/index.html](pro-test/index.html)
- [pro-test/prerender.mjs](pro-test/prerender.mjs)
- [pro-test/src/App.tsx](pro-test/src/App.tsx)
- [pro-test/src/components/WiredBadge.tsx](pro-test/src/components/WiredBadge.tsx)
- [pro-test/src/locales/en.json](pro-test/src/locales/en.json)
- [pro-test/src/main.tsx](pro-test/src/main.tsx)
- [pro-test/src/welcome-main.tsx](pro-test/src/welcome-main.tsx)
- [pro-test/src/welcome-root.ts](pro-test/src/welcome-root.ts)
- [pro-test/welcome.html](pro-test/welcome.html)
- [public/pro/assets/index-D0F7eEoT.js](public/pro/assets/index-D0F7eEoT.js)
- [public/pro/assets/welcome-5uuD79Za.js](public/pro/assets/welcome-5uuD79Za.js)
- [public/pro/index.html](public/pro/index.html)
- [public/pro/welcome.html](public/pro/welcome.html)
- [scripts/build-content-corpus-sitemap.mjs](scripts/build-content-corpus-sitemap.mjs)
- [scripts/mcp-live-smoke.mjs](scripts/mcp-live-smoke.mjs)
- [scripts/run-seeders.sh](scripts/run-seeders.sh)
- [scripts/shared/market-hours.cjs](scripts/shared/market-hours.cjs)
- [scripts/shared/market-quote-refresh.cjs](scripts/shared/market-quote-refresh.cjs)
- [scripts/shared/stocks.json](scripts/shared/stocks.json)
- [scripts/vercel-ignore.sh](scripts/vercel-ignore.sh)
- [shared/stocks.json](shared/stocks.json)
- [tests/ci-workflow-coverage.test.mts](tests/ci-workflow-coverage.test.mts)
- [tests/deploy-config.test.mjs](tests/deploy-config.test.mjs)
- [tests/docker-compose-no-default-secrets.test.mts](tests/docker-compose-no-default-secrets.test.mts)
- [tests/market-hours.test.mjs](tests/market-hours.test.mjs)
- [tests/pro-critical-css.test.mjs](tests/pro-critical-css.test.mjs)
- [tests/pro-welcome-bootstrap.test.mts](tests/pro-welcome-bootstrap.test.mts)
- [vercel.json](vercel.json)
- [vite.config.ts](vite.config.ts)

</details>



This page documents the build system, deployment configuration, and infrastructure requirements for World Monitor. The system deploys as a multi-variant web application (Vercel), native desktop application (Tauri), and high-throughput relay services (Railway). For variant system architecture, see [Multi-Variant System](#2.2). For backend services, see [Backend Services](#9).

---

## Overview

World Monitor configuration is divided into build-time constants, environment-specific secrets, and infrastructure routing rules. The project supports five deployment variants (`full`, `tech`, `finance`, `happy`, `commodity`) targeting web, desktop, and containerized environments [vite.config.ts:9-14]().

**Deployment Infrastructure:**
*   **Web Frontend**: Vercel Edge with strict Security Headers and Brotli pre-compression [vercel.json:1-123](), [vite.config.ts:19-21]().
*   **Desktop App**: Tauri framework packaging a Node.js sidecar for local API execution [.github/workflows/build-desktop.yml:115-132]().
*   **Data Relay**: Railway-hosted services for persistent WebSocket connections (AIS maritime data) and Telegram polling [.env.example:104-108]().
*   **Pro & Marketing**: Standalone Next.js/React marketing pages for Pro features with custom prerendering [pro-test/prerender.mjs:1-65]().

**Sources:** [vercel.json:1-123](), [vite.config.ts:1-140](), [.env.example:1-187]()

---

## Build System & Vite Configuration

### Vite Pipeline & Custom Plugins

The build system uses Vite 6 to orchestrate TypeScript compilation, CSS modules, and asset optimization. A set of custom internal plugins handles the unique multi-variant requirements.

#### Build-Time Transformation Logic
```mermaid
graph TD
    "Input"["Source (TS/HTML/CSS)"] --> "Vite"["Vite 6 Build Engine"]
    "Vite" --> "P1"["htmlVariantPlugin"]
    "Vite" --> "P2"["sebufApiPlugin"]
    "Vite" --> "P3"["brotliPrecompressPlugin"]
    
    "P1" -- "Injects" --> "Meta"["Variant Meta (Title/OG/Favicons)"]
    "P2" -- "Emulates" --> "DevAPI"["Local RPC Handlers"]
    "P3" -- "Outputs" --> "Br"["Static .br Assets"]
    
    "Meta" --> "Dist"["/dist (Production Bundle)"]
    "Br" --> "Dist"
```

*   **`htmlVariantPlugin`**: Dynamically rewrites `index.html` based on the active `VARIANT_META`. It replaces SEO tags, OpenGraph properties, and switches favicon paths [vite.config.ts:9-14]().
*   **`brotliPrecompressPlugin`**: Generates `.br` versions of all text-based assets (`.js`, `.css`, `.html`, `.svg`, `.json`, `.txt`, `.xml`, `.wasm`) to ensure maximum compression efficiency [vite.config.ts:19-20]().
*   **Chunk Splitting**: The build splits the monolithic `panels` chunk into domain-specific clusters (e.g., `panels-markets`, `panels-energy`, `panels-defense`) to improve cache hit rates and prune unused code in specific variants [vite.config.ts:45-130]().

**Sources:** [vite.config.ts:1-140](), [index.html:1-100]()

---

## Vercel & Infrastructure Configuration

### Routing and Security

The `vercel.json` file defines the edge network behavior, including SPA routing rewrites and a hardened Security Header policy.

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **SPA Routing** | Rewrites all non-asset paths to `dashboard.html` | [vercel.json:52]() |
| **Variant Routing** | Host-based rewrites (e.g., `tech.worldmonitor.app` -> `dashboard-tech.html`) | [vercel.json:46-50]() |
| **Security Headers** | Hardened CSP, HSTS, and Permissions-Policy | [docker/nginx-security-headers.conf:1-14]() |
| **MCP Integration** | CORS-enabled endpoints for Model Context Protocol | [vercel.json:56-62]() |
| **Documentation** | Reverse proxy for Mintlify-hosted docs at `/docs` | [vercel.json:26]() |

### Content Security Policy (CSP)
The system implements a multi-layered CSP. A primary policy is defined for web users, while a static nonce `wm-static-bootstrap` is used to trust critical bootstrap scripts without requiring inline hashes for every build [vite.config.ts:21](), [index.html:124]().

**Sources:** [vercel.json:1-123](), [docker/nginx-security-headers.conf:1-14](), [tests/deploy-config.test.mjs:38-58]()

---

## Desktop Packaging & Distribution

### Tauri & GitHub Actions

Desktop builds are automated via GitHub Actions, targeting macOS (ARM/Intel), Windows (x64), and Linux (x64/ARM64) [.github/workflows/build-desktop.yml:31-63]().

**Desktop Component Mapping**
```mermaid
graph LR
    subgraph "Native_Host_Rust"["Native Host (Rust)"]
        "Main"["main.rs"]
        "TauriConf"["tauri.conf.json"]
    end

    subgraph "Sidecar_Runtime_Node"["Sidecar Runtime (Node.js)"]
        "LocalSrv"["local-api-server.mjs"]
        "BundledNode"["node (binary)"]
    end

    subgraph "Frontend_WebView"["Frontend (WebView)"]
        "SPA"["index.html"]
        "AuthSync"["clerk-user-state.ts"]
    end

    "Main" -- "Spawns" --> "LocalSrv"
    "SPA" -- "IPC" --> "Main"
    "LocalSrv" -- "Executes" --> "Node"
```

*   **Sidecar Management**: The build pipeline downloads a platform-specific Node.js binary and bundles it as a Tauri sidecar to run the local API gateway [.github/workflows/build-desktop.yml:115-132]().
*   **Code Signing**: macOS builds utilize Apple Developer certificates and notarization logic when secrets are available [.github/workflows/build-desktop.yml:149-187]().
*   **Clerk Integration**: Desktop builds use a specific major version of `@clerk/clerk-js` (major 6) to ensure compatibility with the runtime UI controller [vite.config.ts:30-43]().

**Sources:** [.github/workflows/build-desktop.yml:1-200](), [vite.config.ts:30-43]()

---

## Testing & Quality Assurance

The deployment process is protected by guardrail tests that validate configuration integrity before code reaches production.

*   **`deploy-config.test.mjs`**: Validates that `vercel.json` and `vite.config.ts` do not accidentally enable caching for HTML files or allow insecure script execution [tests/deploy-config.test.mjs:108-118]().
*   **Security Validation**: Checks that all required security headers (CSP, X-Content-Type-Options, etc.) are correctly configured for all subdomains [tests/deploy-config.test.mjs:38-40]().
*   **Prerendering**: A post-build script injects critical SEO content into the Pro marketing pages so search engines see content without executing JS [pro-test/prerender.mjs:1-10]().

**Sources:** [tests/deploy-config.test.mjs:1-150](), [pro-test/prerender.mjs:1-92]()

---

## Child Pages

For deep technical details on specific deployment and build topics, see the following child pages:

*   **[Build System & Vite Configuration](#12.1)** — Document `vite.config.ts`, custom plugins (htmlVariantPlugin, sebufApiPlugin, brotliPrecompressPlugin), and build pipeline.
*   **[Deployment & Infrastructure](#12.2)** — Document `vercel.json` configuration, rewrites, headers (security, caching), CDN strategy, and production optimizations.
*   **[Desktop Packaging & Distribution](#12.3)** — Document Tauri build process, platform-specific packaging (macOS/Windows/Linux), code signing, and update mechanism.
*   **[Testing & Quality Assurance](#12.4)** — Document `deploy-config.test.mjs`, security validation tests, cache policy tests, and e2e testing harnesses.

---


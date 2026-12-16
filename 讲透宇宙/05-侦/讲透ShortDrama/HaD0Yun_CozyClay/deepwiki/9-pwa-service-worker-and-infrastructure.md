<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 9 PWA, Service Worker, and Infrastructure · fetched 2026-11-12 -->

# PWA, Service Worker, and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/traffic-archive.yml
- .metrics/daily.csv
- .metrics/daily.json
- .metrics/paths.json
- .metrics/referrers.json
- public/manifest.webmanifest
- public/sw.js
- src/main.jsx
- src/result-modal.jsx
- test/verify-pwa.mjs
- tools/metrics/archive-traffic.mjs
- vite.config.js

</details>



CozyClay is built as a fully static, browser-based studio that utilizes **Progressive Web App (PWA)** technologies to enable offline functionality and high-performance asset loading. The infrastructure is managed via **Vite** and a custom build pipeline that supports both local development with AI sidecars and automated CI/CD for metrics and quality assurance.

### System Infrastructure Overview

The infrastructure bridges the gap between a standard React application and a desktop-like studio experience. It manages the lifecycle of the application from the initial build and local development proxying to the deployment of a service worker that caches heavy 3D assets and motion files.

#### Infrastructure Logic Flow
The following diagram illustrates how the build configuration, service worker, and development server interact to provide the studio environment.

**Diagram: Infrastructure & PWA Orchestration**
```mermaid
graph TD
    subgraph "Build & Dev (Vite)"
        [vite.config.js] --> |"proxy /ardy"| [ArdyBridge]
        [vite.config.js] --> |"base: /"| [BuildOutput]
    end

    subgraph "PWA Shell (sw.js)"
        [BuildOutput] --> |"Scans APP_SHELL"| [sw.js]
        [sw.js] --> |"Caches"| [CORE_ASSETS]
        [sw.js] --> |"Intercepts"| [FetchEvent]
    end

    subgraph "CI/CD & Metrics"
        [traffic-archive.yml] --> |"Runs"| [archive-traffic.mjs]
        [archive-traffic.mjs] --> |"Snapshots to"| [.metrics/daily.json]
    end

    [FetchEvent] --> |"Range Request"| [206 Partial Content]
    [FetchEvent] --> |"Navigation"| [APP_SHELL Cache]
```
**Sources:** [vite.config.js:8-37](), [public/sw.js:10-25](), [.github/workflows/traffic-archive.yml:46-50]()

---

### Progressive Web App (PWA)

The PWA implementation ensures that the studio remains functional without an internet connection once installed. The core of this system is `sw.js`, which manages a versioned cache (`cozyclay-pwa-v5`) containing both hardcoded assets and dynamically discovered dependencies from the application shell.

Key features include:
*   **Asset Caching:** A list of `CORE_ASSETS` including 3D models (`.fbx`) and motion files (`.npz`) are cached during the `install` phase [public/sw.js:11-25]().
*   **Dynamic Discovery:** The service worker fetches the `APP_SHELL` (`/app/`), parses it for script and style tags, and automatically caches those built assets to ensure the specific build version is offline-ready [public/sw.js:35-48]().
*   **Media Seeking:** To support video previews and large binary assets, the service worker simulates **HTTP 206 Partial Content** responses for range requests, allowing the browser to seek through cached media [public/sw.js:80-105]().

For implementation details on the service worker lifecycle and PWA verification, see **[Progressive Web App (PWA)](#9.1)**.

**Sources:** [public/sw.js:8-25](), [public/sw.js:80-105](), [public/manifest.webmanifest:1-16]()

---

### Build and Tooling

CozyClay uses **Vite** as its primary build tool and development server. The configuration is designed to keep the production build entirely static while providing a rich development environment through proxying.

*   **Vite Configuration:** The project uses a root-absolute base path to ensure that the studio (served from `/app/`) can correctly resolve public assets located at the root [vite.config.js:8-24]().
*   **Dev Proxying:** During development, Vite proxies requests to `/ardy` and `/generation` to local sidecar processes (e.g., the ARDY bridge on port 5181), allowing the frontend to communicate with Python-based AI models seamlessly [vite.config.js:32-35]().
*   **Infrastructure Testing:** The PWA and build integrity are verified via `test/verify-pwa.mjs`, which simulates service worker installation and validates the `manifest.webmanifest` structure [test/verify-pwa.mjs:9-50]().

For details on the dev server orchestrator and QA tools, see **[Build, Dev Server, and Tooling](#9.2)**.

**Sources:** [vite.config.js:8-37](), [test/verify-pwa.mjs:9-30]()

---

### CI/CD and Traffic Metrics

The repository includes a specialized workflow for archiving GitHub traffic statistics. Since GitHub only retains traffic data for 14 days, the `traffic-archive.yml` workflow snapshots this data into a permanent time series within the `.metrics/` directory.

*   **Metric Archiving:** The `archive-traffic.mjs` script uses the GitHub API to fetch views, clones, and referrers, merging them into `daily.json` and `daily.csv` [tools/metrics/archive-traffic.mjs:87-108]().
*   **Automation:** This job runs daily via a cron schedule, provided a `TRAFFIC_TOKEN` with repository admin rights is present [.github/workflows/traffic-archive.yml:14-16]().

**Sources:** [.github/workflows/traffic-archive.yml:1-16](), [tools/metrics/archive-traffic.mjs:18-51](), [.metrics/daily.json:1-86]()

---

### Code Entity Mapping

The following diagram maps high-level infrastructure concepts to specific files and symbols in the codebase.

**Diagram: Infrastructure Entity Map**
```mermaid
classDiagram
    class BuildConfiguration {
        vite.config.js
        base: "/"
        proxy: "/ardy"
    }
    class ServiceWorker {
        sw.js
        CACHE_NAME: "cozyclay-pwa-v5"
        APP_SHELL: "/app/"
        CORE_ASSETS: Array
    }
    class PWAManifest {
        manifest.webmanifest
        start_url: "/app/"
        display: "standalone"
    }
    class MetricsSystem {
        archive-traffic.mjs
        daily.json
        daily.csv
    }

    BuildConfiguration --> PWAManifest : "References via index.html"
    ServiceWorker --> BuildConfiguration : "Caches output"
    MetricsSystem --> "GitHub API" : "Polls traffic"
```
**Sources:** [vite.config.js:8-37](), [public/sw.js:1-25](), [public/manifest.webmanifest:1-9](), [tools/metrics/archive-traffic.mjs:87-92]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 7 Websites & Cloud Services · fetched 2026-11-19 -->

# Websites & Cloud Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release/cloudflare-token.sh](.github/release/cloudflare-token.sh)
- [.github/release/deploy-data.sh](.github/release/deploy-data.sh)
- [.github/release/deploy-files.sh](.github/release/deploy-files.sh)
- [.github/release/deploy-legacy.sh](.github/release/deploy-legacy.sh)
- [.github/release/deploy-site.sh](.github/release/deploy-site.sh)
- [.github/release/lib.sh](.github/release/lib.sh)
- [.github/release/publish-homebrew.sh](.github/release/publish-homebrew.sh)
- [.github/release/targets/data/dev/default.json](.github/release/targets/data/dev/default.json)
- [.github/release/targets/data/dev/root.json](.github/release/targets/data/dev/root.json)
- [.github/release/targets/files/dev/wrangler.json](.github/release/targets/files/dev/wrangler.json)
- [.github/release/targets/legacy/dev/root.json](.github/release/targets/legacy/dev/root.json)
- [.github/release/targets/legacy/dev/worker.json](.github/release/targets/legacy/dev/worker.json)
- [.github/release/targets/site/dev/root.json](.github/release/targets/site/dev/root.json)
- [.github/workflows/deploy-files.yml](.github/workflows/deploy-files.yml)
- [.github/workflows/deploy-site.yml](.github/workflows/deploy-site.yml)
- [.github/workflows/deploy-update.yml](.github/workflows/deploy-update.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [services/legacy/README.md](services/legacy/README.md)
- [services/legacy/cloudflare.config.ts](services/legacy/cloudflare.config.ts)
- [services/legacy/src/api.ts](services/legacy/src/api.ts)
- [services/site/script/check-client-bundle.ts](services/site/script/check-client-bundle.ts)
- [services/site/script/check-server-bundle.ts](services/site/script/check-server-bundle.ts)
- [services/site/script/fold-settings.ts](services/site/script/fold-settings.ts)
- [services/site/script/i18n-slices.ts](services/site/script/i18n-slices.ts)
- [services/site/src/app.tsx](services/site/src/app.tsx)
- [services/site/src/client/islands/changelog.ts](services/site/src/client/islands/changelog.ts)
- [services/site/src/client/islands/press.ts](services/site/src/client/islands/press.ts)
- [services/site/src/component/font/analysis.tsx](services/site/src/component/font/analysis.tsx)
- [services/site/src/component/font/construction.tsx](services/site/src/component/font/construction.tsx)
- [services/site/src/component/font/display.tsx](services/site/src/component/font/display.tsx)
- [services/site/src/component/font/exploded.tsx](services/site/src/component/font/exploded.tsx)
- [services/site/src/component/font/plate.tsx](services/site/src/component/font/plate.tsx)
- [services/site/src/component/site/analytics-choice.ts](services/site/src/component/site/analytics-choice.ts)
- [services/site/src/component/site/changelog-entry.css](services/site/src/component/site/changelog-entry.css)
- [services/site/src/component/site/changelog-entry.tsx](services/site/src/component/site/changelog-entry.tsx)
- [services/site/src/component/site/legal.tsx](services/site/src/component/site/legal.tsx)
- [services/site/src/component/site/logo-wall.tsx](services/site/src/component/site/logo-wall.tsx)
- [services/site/src/component/site/mono-fonts.ts](services/site/src/component/site/mono-fonts.ts)
- [services/site/src/component/site/preload-settings.ts](services/site/src/component/site/preload-settings.ts)
- [services/site/src/component/site/product-list.css](services/site/src/component/site/product-list.css)
- [services/site/src/component/site/products.tsx](services/site/src/component/site/products.tsx)
- [services/site/src/component/site/site-banner.tsx](services/site/src/component/site/site-banner.tsx)
- [services/site/src/component/site/site.tsx](services/site/src/component/site/site.tsx)
- [services/site/src/i18n/index.ts](services/site/src/i18n/index.ts)
- [services/site/src/routes/brand/index.tsx](services/site/src/routes/brand/index.tsx)
- [services/site/src/routes/changelog/index.tsx](services/site/src/routes/changelog/index.tsx)
- [services/site/src/routes/font/index.css](services/site/src/routes/font/index.css)
- [services/site/src/routes/index.tsx](services/site/src/routes/index.tsx)
- [services/site/src/routes/product/index.css](services/site/src/routes/product/index.css)
- [services/site/src/routes/video-editor/index.tsx](services/site/src/routes/video-editor/index.tsx)
- [services/site/src/style/ibm-plex-mono.dev.css](services/site/src/style/ibm-plex-mono.dev.css)
- [services/site/vite.config.ts](services/site/vite.config.ts)

</details>



The OpenCode public web properties and cloud services comprise a suite of Cloudflare-deployed applications, static/SolidStart sites, synchronization workflows, and supporting backend workers. These services handle marketing, user documentation, public usage and data dashboards, software release artifacts, file distribution, and legacy API shims. 

This parent page provides a high-level overview of these public web properties and edge services. Detailed technical implementations, build scripts, deployment configs, and worker mechanics are covered in the linked child pages.

**Child pages for details:**
- For marketing routes, SolidStart rendering, product/download/changelog pages, and the docs pipeline, see [Marketing & Docs Site (services/site)](#7.1).
- For usage aggregates read from R2 SQL and written to PlanetScale, Cloudflare Workflows, cron schedules, and Drizzle schemas, see [Data Site & Sync Workers](#7.2).
- For update artifacts, file storage, legacy API shimming, and GitHub release deployment workflows, see [Supporting Workers & Deployment](#7.3).

---

## Cloud Services & Architecture Overview

The codebase deploys several discrete services to Cloudflare Workers and Pages, managed via Bun build scripts and structured GitHub Actions deployment pipelines (`[.github/workflows/deploy.yml](), [.github/workflows/deploy-files.yml]()`). The ecosystem interacts as depicted below:

```mermaid
graph TB
    subgraph "Public Web Properties"
        Site["Marketing & Docs Site<br/>services/site"]
        DataSite["Data & Stats Site<br/>services/data"]
    end
    
    subgraph "Edge & Storage Workers"
        FilesWorker["Files Worker<br/>services/files"]
        UpdateWorker["Update Worker<br/>services/update"]
        LegacyWorker["Legacy API Shim<br/>services/legacy"]
    end
    
    subgraph "Cloudflare Infrastructure & Storage"
        R2["Cloudflare R2 Buckets<br/>opencode-production-files"]
        PlanetScale["PlanetScale / D1 Databases"]
        SyncWorkflow["DataSyncWorkflow<br/>Cloudflare Workflow"]
    end

    Site --> FilesWorker
    DataSite --> PlanetScale
    SyncWorkflow --> R2
    SyncWorkflow --> PlanetScale
    UpdateWorker --> PlanetScale
```

- **Marketing & Docs Site (`services/site`):** A SolidStart application deployed at `opencode.ai`, serving product descriptions, changelogs, legal pages, and the markdown documentation pipeline (`[services/site/src/app.tsx:1-96]()`, `[services/site/vite.config.ts:43-69]()`).
- **Data Site & Sync Workers (`services/data` + `packages/data`):** Public data dashboards backed by synchronization workers (`DataSyncWorkflow`) that aggregate telemetry and stats from R2 into PlanetScale or D1 databases (`[.github/workflows/deploy.yml:124-152]()`).
- **Supporting Workers (`services/files`, `services/update`, `services/legacy`):** Dedicated workers managing binary artifact distribution (`services/files`), version updates and release telemetry (`services/update`), and backward compatibility shims (`services/legacy`) (`[.github/workflows/deploy-files.yml:1-15]()`, `[.github/workflows/deploy-update.yml:1-14]()`).

Sources: `[services/site/src/app.tsx:1-96]()`, `[services/site/vite.config.ts:43-69]()`, `[.github/workflows/deploy.yml:124-152]()`, `[.github/workflows/deploy-files.yml:1-15]()`, `[.github/workflows/deploy-update.yml:1-14]()`.

---

## Natural Language to Code Entity Mapping

This diagram connects high-level cloud concepts and service names with their concrete code structures and build scripts in the monorepo:

```mermaid
graph LR
    subgraph "Natural Language Space"
        MarketingAndDocs["Marketing & Documentation"]
        TelemetrySync["Telemetry Data Sync"]
        UpdateDistribution["Release Artifacts & Updates"]
        LegacyShim["Legacy API Routing"]
    end

    subgraph "Code Entity Space"
        SiteConfig["SolidStart Config<br/>services/site/vite.config.ts"]
        DataWorkflow["Data Sync Workflow<br/>services/data"]
        UpdateService["Update Worker<br/>services/update"]
        LegacyService["Legacy Worker Config<br/>services/legacy/cloudflare.config.ts"]
    end

    MarketingAndDocs --- SiteConfig
    TelemetrySync --- DataWorkflow
    UpdateDistribution --- UpdateService
    LegacyShim --- LegacyService
```

- **Marketing & Documentation:** Built via SolidStart and Nitro with Cloudflare Module preset (`[services/site/vite.config.ts:50-62]()`).
- **Telemetry Data Sync:** Managed through scheduled Cloudflare Workers and Workflows consuming R2 metrics (`[.github/workflows/deploy.yml:124-152]()`).
- **Release Artifacts & Updates:** Deployed via restricted GitHub workflows with pinned Wrangler CLI and AWS Secrets Manager integration (`[.github/workflows/deploy-update.yml:28-112]()`).
- **Legacy API Routing:** Configured via `services/legacy/cloudflare.config.ts` and deployed with strict authorization checks (`[.github/workflows/deploy.yml:31-123]()`).

Sources: `[services/site/vite.config.ts:50-62]()`, `[.github/workflows/deploy.yml:31-152]()`, `[.github/workflows/deploy-update.yml:28-112]()`.

---

## Core Sub-Systems

### 7.1 Marketing & Docs Site (`services/site`)

The main web property at `opencode.ai` is a SolidStart application located in `services/site`. It features:
- Marketing and landing routes (`[services/site/src/routes/index.tsx:83-90]()`), product download pages (`[services/site/src/component/site/products.tsx:111-145]()`), changelogs (`[services/site/src/component/site/changelog-entry.tsx:127-156]()`), and legal documents (`[services/site/src/component/site/legal.tsx:56-117]()`).
- A markdown content pipeline for localized documentation.
- Strict bundle checks (`[services/site/script/check-client-bundle.ts:1-62]()`) ensuring development tools and server-only modules are cleanly stripped from production client bundles.

For details, see [Marketing & Docs Site (services/site)](#7.1).

Sources: `[services/site/src/routes/index.tsx:83-90]()`, `[services/site/src/component/site/products.tsx:111-145]()`, `[services/site/src/component/site/changelog-entry.tsx:127-156]()`, `[services/site/src/component/site/legal.tsx:56-117]()`, `[services/site/script/check-client-bundle.ts:1-62]().`

---

### 7.2 Data Site & Sync Workers

Located across `packages/data` and `services/data`, this sub-system aggregates, syncs, and displays usage metrics:
- Reads usage aggregates from Cloudflare R2 SQL data sources and writes normalized records to PlanetScale or D1.
- Executes synchronization via the `DataSyncWorkflow` Cloudflare Workflow and scheduled cron triggers (`[.github/workflows/deploy.yml:124-152]()`).
- Manages database schemas and migrations via Drizzle ORM.

For details, see [Data Site & Sync Workers](#7.2).

Sources: `[.github/workflows/deploy.yml:124-152]()`.

---

### 7.3 Supporting Workers & Deployment

Supporting micro-services provide edge infrastructure for the OpenCode ecosystem:
- **`services/update`:** Manages version update checks, release distribution metadata, and D1 migrations (`[.github/workflows/deploy-update.yml:1-112]()`).
- **`services/files`:** Serves static binaries and heavy media assets from R2 storage buckets (`[.github/workflows/deploy-files.yml:1-117]()`).
- **`services/legacy`:** Acts as a backward compatibility API shim (`[.github/workflows/deploy.yml:31-123]()`).
- **Deployment Pipelines:** Secured by strict two-stage build-and-deploy separation using pinned Wrangler/CF CLI binaries, OIDC token exchanges via AWS IAM roles, and secret retrieval (`[.github/release/lib.sh:1-152]()`).

For details, see [Supporting Workers & Deployment](#7.3).

Sources: `[.github/workflows/deploy.yml:31-123]()`, `[.github/workflows/deploy-files.yml:1-117]()`, `[.github/workflows/deploy-update.yml:1-112]()`, `[.github/release/lib.sh:1-152]()`.

---


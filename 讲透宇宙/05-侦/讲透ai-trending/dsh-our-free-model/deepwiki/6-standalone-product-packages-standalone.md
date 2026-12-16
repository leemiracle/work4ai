<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 6 Standalone Product (packages/standalone) · fetched 2026-12-01 -->

# Standalone Product (packages/standalone)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/v2.5.2.md](docs/releases/v2.5.2.md)
- [docs/releases/v2.5.8.md](docs/releases/v2.5.8.md)
- [docs/verification/2026-10-08-standalone-channels.md](docs/verification/2026-10-08-standalone-channels.md)
- [docs/verification/2026-10-09-standalone-model-browser.md](docs/verification/2026-10-09-standalone-model-browser.md)
- [docs/verification/2026-10-09-standalone-ui-phase1.md](docs/verification/2026-10-09-standalone-ui-phase1.md)
- [docs/verification/2026-10-10-image-pricing.md](docs/verification/2026-10-10-image-pricing.md)
- [docs/verification/2026-10-17-pr-review.md](docs/verification/2026-10-17-pr-review.md)
- [docs/verification/2026-10-18-v2.5.2-review.md](docs/verification/2026-10-18-v2.5.2-review.md)
- [docs/verification/images/standalone-fixture-warning.png](docs/verification/images/standalone-fixture-warning.png)
- [docs/verification/images/standalone-live-channels.png](docs/verification/images/standalone-live-channels.png)
- [packages/standalone/README.md](packages/standalone/README.md)
- [packages/standalone/cli.mjs](packages/standalone/cli.mjs)
- [packages/standalone/management.mjs](packages/standalone/management.mjs)
- [packages/standalone/service.mjs](packages/standalone/service.mjs)

</details>



## Purpose and Scope

The `packages/standalone` module provides a fully self-contained local service, CLI, management API, React console frontend, and channels runtime for the Our Free Model ecosystem [packages/standalone/README.md:1-4](). Operating independently of host environments like DSH, Cordis, or DSH profile credential stores, it hosts local HTTP endpoints, model catalogs, multi-account channel pools, and administrative tooling within a dedicated data directory (`~/.our-free-model`) [packages/standalone/README.md:1-3, 27-29]().

For detailed technical specifications, implementation architectures, and workflows, refer to the child pages:
- [Service, CLI & Management API](#6.1)
- [Standalone React Console](#6.2)
- [Channels Runtime & EAC Router in Standalone](#6.3)
- [Standalone UI Build & Preview Tooling](#6.4)

---

## Standalone Architecture Overview

The standalone product initializes through a command-line entry point (`cli.mjs`), which parses user flags and delegates service lifecycle management to `service.mjs` [packages/standalone/cli.mjs:1-35](). The service enforces process locking, initializes core runtime stores, mounts local HTTP inference routes, and provisions the administrative management backend (`management.mjs`) alongside the channels runtime and LAN relay [packages/standalone/service.mjs:113-160, packages/standalone/management.mjs:95-122]().

```mermaid
graph TD
    A["cli.mjs"] --> B["service.mjs"]
    B --> C["acquireServiceLock()"]
    B --> D["management.mjs"]
    B --> E["channels/runtime.mjs"]
    B --> F["forward.js"]
    D --> G["web/index.html"]
    D --> H["web/assets.json"]
    
    subgraph "Code Entity Space"
      A
      B
      C
      D
      E
      F
      G
      H
    end

    subgraph "Natural Language Space"
      style A fill:none
      style B fill:none
      style C fill:none
      style D fill:none
      style E fill:none
      style F fill:none
      style G fill:none
      style H fill:none
    end
```
Sources: [packages/standalone/cli.mjs:1-35](), [packages/standalone/service.mjs:28-110](), [packages/standalone/management.mjs:95-122]()

---

## 6.1 Service, CLI & Management API

The service layer handles process initialization, single-instance execution guards via `service.lock`, command-line flag parsing, and authenticated administrative endpoints under `/api/management` [packages/standalone/cli.mjs:18-35, packages/standalone/service.mjs:51-110, packages/standalone/management.mjs:18-126](). 

For comprehensive coverage of CLI options (`--port`, `--data-dir`, `--lan`, `--no-refresh`), process locking mechanics, lock recovery, token login terminal integrations, and management REST contracts (`summary`, `stats`, `settings`, `keys`, model testing), see [Service, CLI & Management API](#6.1).

Sources: [packages/standalone/cli.mjs:1-56](), [packages/standalone/service.mjs:1-160](), [packages/standalone/management.mjs:1-140]()

---

## 6.2 Standalone React Console

The standalone web interface (`frontend/`) provides a single-page application console built with React, Vite, and Tailwind CSS [packages/standalone/README.md:115-125](). It communicates exclusively with the local management API and renders responsive views for overview statistics, channel management, model browsing, usage metrics, and service configuration [packages/standalone/README.md:149-160]().

For details on the `frontend/app.tsx` lifecycle, `components/shell.tsx` navigation shell, TypeScript contracts, lazy-loaded feature pages, and built static assets under `web/`, see [Standalone React Console](#6.2).

Sources: [packages/standalone/management.mjs:108-122](), [packages/standalone/README.md:115-148]()

---

## 6.3 Channels Runtime & EAC Router in Standalone

The standalone service embeds multi-account channel pack capabilities and the EAC (Co-Paid) router, supporting over ten provider adapters, account credential pools, automated daily check-ins, ledger tracking, and RPC bridges [packages/standalone/README.md:96-98, 110-112](). 

For details on `packages/standalone/channels/*` runtimes, worker isolation, credential vaults, business logic modules, the `channels.mjs` RPC bridge, and shared UI virtual modules, see [Channels Runtime & EAC Router in Standalone](#6.3).

Sources: [packages/standalone/service.mjs:10-11](), [packages/standalone/README.md:96-112]()

---

## 6.4 Standalone UI Build & Preview Tooling

Building and packaging the standalone frontend and distribution assets relies on specialized build scripts and verification harnesses [packages/standalone/README.md:131-138](). These tools ensure strict output validation, bundle size measurement, and UI regression prevention.

```mermaid
graph TD
    A["build-standalone-ui.mjs"] --> B["frontend/ source files"]
    B --> C["web/ compiled assets"]
    C --> D["standalone-ui-preview.mjs"]
    C --> E["measure-standalone-ui.mjs"]
    C --> F["pack-standalone.mjs"]

    subgraph "Code Entity Space"
      A
      B
      C
      D
      E
      F
    end

    subgraph "Natural Language Space"
      style A fill:none
      style B fill:none
      style C fill:none
      style D fill:none
      style E fill:none
      style F fill:none
    end
```
Sources: [packages/standalone/README.md:131-138](), [docs/verification/2026-10-09-standalone-model-browser.md:18-28]()

For details on `scripts/build-standalone-ui.mjs`, preview server configuration, performance measurement scripts, lifecycle tests, and packaging scripts (`pack-standalone.mjs`), see [Standalone UI Build & Preview Tooling](#6.4).

Sources: [docs/verification/2026-10-09-standalone-model-browser.md:18-30](), [docs/verification/2026-10-09-standalone-ui-phase1.md:25-37]()

---


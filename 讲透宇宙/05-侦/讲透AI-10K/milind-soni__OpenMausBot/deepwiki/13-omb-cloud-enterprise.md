<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 13 OMB Cloud & Enterprise · fetched 2026-11-19 -->

# OMB Cloud & Enterprise

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [deploy/fly/Caddyfile](deploy/fly/Caddyfile)
- [deploy/fly/Caddyfile.tls](deploy/fly/Caddyfile.tls)
- [deploy/fly/Caddyfile.tunnel](deploy/fly/Caddyfile.tunnel)
- [deploy/fly/edge-routes.caddy](deploy/fly/edge-routes.caddy)
- [docs/cloud-pro.md](docs/cloud-pro.md)
- [scripts/docker-image.test.ts](scripts/docker-image.test.ts)
- [server/browser-upload-security.test.ts](server/browser-upload-security.test.ts)
- [server/browser-upload.test.ts](server/browser-upload.test.ts)
- [server/browser-upload.ts](server/browser-upload.ts)
- [server/cli-probe-env.test.ts](server/cli-probe-env.test.ts)
- [server/cloud-home-address.test.ts](server/cloud-home-address.test.ts)
- [server/cloud-home-server.test.ts](server/cloud-home-server.test.ts)
- [server/cloud-home-start.ts](server/cloud-home-start.ts)
- [server/cloud-home.test.ts](server/cloud-home.test.ts)
- [server/cloud-home.ts](server/cloud-home.ts)
- [server/moved-paths-repair.test.ts](server/moved-paths-repair.test.ts)
- [server/moved-paths-repair.ts](server/moved-paths-repair.ts)
- [server/workspace-backup-paths.ts](server/workspace-backup-paths.ts)
- [shared/upload-limits.ts](shared/upload-limits.ts)
- [src/pair/BrowserSignInPage.test.ts](src/pair/BrowserSignInPage.test.ts)
- [src/pair/BrowserSignInPage.tsx](src/pair/BrowserSignInPage.tsx)

</details>



This page provides a high-level overview of the hosted infrastructure and enterprise extension capabilities of OpenMausBot (OMB). This includes MausBot Cloud home servers, user accounts, checkout and billing flows, chat lending and team features, fleet hosting models, and the source-available enterprise licensing layer. 

As a PARENT page, this document outlines core subsystems and links to detailed child pages:
- [Cloud Home Servers & Deployment](#13.1)
- [Cloud Account, Plans & Purchase Flow](#13.2)
- [Cloud Send, Lending & Team Cloud](#13.3)
- [Enterprise Layer (enterprise/)](#13.4)

---

## 13.1. Cloud Home Servers & Deployment

MausBot Cloud home servers represent dedicated, managed instances of the OMB harness running in containerized environments (such as Fly.io or custom Docker hosts). The server lifecycle is managed by an isolated root supervisor process (`server/cloud-home-start.ts:1-50`), which secures secrets via file descriptors rather than command-line environments (`server/cloud-home-start.ts:1-5`). Configuration and environment parsing are governed by `server/cloud-home.ts:54-105`.

Data directory leases (`electron/data-dir-lease.ts:1-30`) and kernel volume locks ensure that only a single home process operates on a given storage volume. Deployment configurations include container assets (`Dockerfile:1-40`), multi-tenant Fly.io definitions (`deploy/fly/Caddyfile`), and CI/CD pipelines (`.github/workflows/docker.yml:1-35`).

For details, see [Cloud Home Servers & Deployment](#13.1).

```mermaid
graph TD
    subgraph "Supervisor & Runtime"
        Supervisor["server/cloud-home-start.ts"] -->|Spawns| Harness["server/index.ts"]
        Supervisor -->|Parses Config| Config["server/cloud-home.ts:cloudHomeConfiguration"]
    end
    subgraph "Deployment Assets"
        Docker["Dockerfile"] -->|Builds Image| CI[".github/workflows/docker.yml"]
        Deploy["deploy/fly/Caddyfile"] -->|Routes Edge| Harness
    end
    Harness -->|Health Check| Health["/api/health"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 1: Cloud Home Server Boot and Supervision Topology bridging Natural Language Space to Code Entity Space.*

Sources: `server/cloud-home-start.ts:1-50`, `server/cloud-home.ts:54-105`, `.github/workflows/docker.yml:1-35`, `Dockerfile:1-40`

---

## 13.2. Cloud Account, Plans & Purchase Flow

The desktop shell interacts with OMB Cloud via `electron/cloud-account.mjs`, managing session tokens, device authorization codes, and plan states. Account verification, email code sign-ins, and secure storage handle authentication status.

Plan purchases and subscription checkouts are brokered securely via Dodo Payments integration (`electron/cloud-account.mjs`), ensuring that redirect destinations are strictly validated. The user interface presents these states through React components like `src/components/CloudAccountSettings.tsx:1-74`, the Cloud rail, and welcome wizards.

For details, see [Cloud Account, Plans & Purchase Flow](#13.2).

```mermaid
graph TD
    subgraph "Client Layer"
        UI["src/components/CloudAccountSettings.tsx"] -->|IPC Bridge| Main["electron/cloud-account.mjs"]
    end
    subgraph "Authentication & Purchase"
        Main -->|Email Code| Signin["electron/cloud-signin.mjs"]
        Main -->|Validate & Open| Checkout["checkoutDestination()"]
    end
    Main -->|Verified Session| Admin["OMB Cloud Admin API"]

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 2: Cloud Account and Purchase Request Path.*

Sources: `electron/cloud-account.mjs`, `src/components/CloudAccountSettings.tsx:1-74`

---

## 13.3. Cloud Send, Lending & Team Cloud

Collaboration features allow users to hand off active sessions and chats to cloud infrastructure via `electron/cloud-send.mjs` and server routes (`server/cloud-send*.ts`). Cloud lending protocols store state in isolated lending memory tiers, allowing teammates or shared-computer users to access authorized bots securely.

Team environments enforce administrative boundaries, owner roles, and strict access control guards on shared hardware to prevent cross-account contamination.

For details, see [Cloud Send, Lending & Team Cloud](#13.3).

```mermaid
graph TD
    subgraph "Desktop Handoff"
        Desktop["electron/cloud-send.mjs"] -->|POST Handoff| Route["server/cloud-send*.ts"]
    end
    subgraph "Cloud & Team State"
        Route -->|Store Context| Lending["Cloud Lending Memory"]
        Team["Team Admin / Owners"] -->|Manage Guardrails| Lending
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 3: Cloud Chat Handoff and Lending Flow.*

Sources: `electron/cloud-send.mjs`, `server/cloud-send*.ts`

---

## 13.4. Enterprise Layer (enterprise/)

The source-available `enterprise/` directory encapsulates enterprise-grade licensing and advanced administrative features. Licensing is validated through cryptographically signed `OMB_LICENSE_KEY` Ed25519 claims, hooked directly into the core harness server via `server/enterprise.ts` (`hostedWorkspaceConfigured`).

Entitlement gating dynamically enables restricted features based on verified license claims, and the enterprise package is bundled directly into the distribution artifacts (`dist-server`) during the production build pipeline.

For details, see [Enterprise Layer (enterprise/)](#13.4).

```mermaid
graph TD
    subgraph "Enterprise Verification"
        Env["process.env.OMB_LICENSE_KEY"] -->|Ed25519 Claim| Validator["server/enterprise.ts:hostedWorkspaceConfigured"]
        Validator -->|Check Entitlements| Gating["Feature Entitlement Gating"]
    end
    subgraph "Packaging"
        Validator -->|Bundle Artifacts| Dist["dist-server/enterprise/"]
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 4: Enterprise License Validation and Entitlement Pipeline bridging Natural Language Space to Code Entity Space.*

Sources: `server/enterprise.ts`, `enterprise/`, `.github/workflows/docker.yml:52-72`

---


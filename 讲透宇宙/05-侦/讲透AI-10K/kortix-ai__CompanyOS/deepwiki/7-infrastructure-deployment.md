<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · page 7 Infrastructure & Deployment · fetched 2026-11-19 -->

# Infrastructure & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-staging.yml](.github/workflows/build-staging.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/db-drift.yml](.github/workflows/db-drift.yml)
- [.github/workflows/db-migrations.yml](.github/workflows/db-migrations.yml)
- [.github/workflows/deploy-dev.yml](.github/workflows/deploy-dev.yml)
- [.github/workflows/deploy-prod.yml](.github/workflows/deploy-prod.yml)
- [.github/workflows/deploy-staging.yml](.github/workflows/deploy-staging.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [.github/workflows/promote.yml](.github/workflows/promote.yml)
- [apps/desktop-electron/README.md](apps/desktop-electron/README.md)
- [apps/desktop-electron/build/background.png](apps/desktop-electron/build/background.png)
- [apps/desktop-electron/build/background@2x.png](apps/desktop-electron/build/background@2x.png)
- [apps/desktop-electron/electron-builder.yml](apps/desktop-electron/electron-builder.yml)
- [apps/desktop-electron/package.json](apps/desktop-electron/package.json)
- [apps/desktop-electron/scripts/sign-windows-azure.js](apps/desktop-electron/scripts/sign-windows-azure.js)
- [apps/desktop-electron/src/app-menu.js](apps/desktop-electron/src/app-menu.js)
- [apps/desktop-electron/src/app-menu.test.js](apps/desktop-electron/src/app-menu.test.js)
- [apps/desktop-electron/src/desktop-hardening.test.js](apps/desktop-electron/src/desktop-hardening.test.js)
- [apps/desktop-electron/src/main.js](apps/desktop-electron/src/main.js)
- [apps/desktop-electron/src/menu-state.js](apps/desktop-electron/src/menu-state.js)
- [apps/desktop-electron/src/preload.js](apps/desktop-electron/src/preload.js)
- [apps/desktop-electron/src/update-channel.js](apps/desktop-electron/src/update-channel.js)
- [apps/desktop-electron/src/update-channel.test.js](apps/desktop-electron/src/update-channel.test.js)
- [apps/desktop-electron/src/window-chrome.js](apps/desktop-electron/src/window-chrome.js)
- [apps/desktop-electron/src/window-chrome.test.js](apps/desktop-electron/src/window-chrome.test.js)
- [apps/web/src/app/globals.css](apps/web/src/app/globals.css)
- [apps/web/src/components/desktop/desktop-chrome.tsx](apps/web/src/components/desktop/desktop-chrome.tsx)
- [apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts](apps/web/src/features/workspace/project-layout/desktop-titlebar.test.ts)
- [apps/web/src/features/workspace/project-layout/project-shell.tsx](apps/web/src/features/workspace/project-layout/project-shell.tsx)
- [apps/web/src/hooks/projects/use-project-shell-shortcuts.ts](apps/web/src/hooks/projects/use-project-shell-shortcuts.ts)
- [tests/e2e/specs/27-desktop-parity.spec.ts](tests/e2e/specs/27-desktop-parity.spec.ts)

</details>



## Purpose & Scope

This page serves as the parent overview for Kortix CompanyOS infrastructure, CI/CD orchestration, cloud topology, security guards, and self-hosting capabilities. CompanyOS operates across multiple environments—development (`dev`), staging (`staging`), and production (`prod`)—utilizing GitHub Actions pipelines, Amazon ECS Fargate clusters, Cloudflare edge workers, and Docker-based self-hosting assets. 

The architecture isolates release candidate promotion, ensures stringent validation gates before infrastructure or container rollout, and provides containerized components for on-premise deployments. Below is a high-level summary of the infrastructure domains. For comprehensive technical specifications, refer to the child pages linked in each section.

```mermaid
graph TD
    title "Deployment & Promotion Pipeline Flow"
    DevWorkflow[".github/workflows/deploy-dev.yml"] -->|Builds & Deploys| DevECS["dev-api.kortix.com (ECS Fargate)"]
    StagingBuild[".github/workflows/build-staging.yml"] --> StagingDeploy[".github/workflows/deploy-staging.yml"]
    StagingDeploy -->|Rolls Out| StagingECS["staging-api-euw2.kortix.com (ECS Fargate)"]
    PromoteWorkflow[".github/workflows/promote.yml"] -->|Creates Release PR| ProdWorkflow[".github/workflows/deploy-prod.yml"]
    ProdWorkflow -->|Applies Terraform & Rolls| ProdECS["api.kortix.com (ECS Fargate)"]
```

Sources: [.github/workflows/deploy-dev.yml:1-50](), [.github/workflows/deploy-staging.yml:1-46](), [.github/workflows/promote.yml:1-30](), [.github/workflows/deploy-prod.yml:1-35]()

---

## 7.1. CI/CD Pipelines

The CI/CD subsystem coordinates automated testing, container image construction, version derivation, and environment promotion. Pull request validation is enforced through `.github/workflows/ci.yml`, which evaluates path filters to trigger targeted build and test closures [.github/workflows/ci.yml:25-50](). 

Container builds are handled natively across architectures (such as `amd64` and `arm64`) using optimized Docker Buildx registry caching [/.github/workflows/build-staging.yml:13-42](). Deployments to development are triggered via manual workflow dispatches [.github/workflows/deploy-dev.yml:32-40](), staging deploys follow successful staging artifact builds [.github/workflows/deploy-staging.yml:10-21](), and production releases are review-gated via promotion workflows [.github/workflows/promote.yml:3-15]() before deployment execution [.github/workflows/deploy-prod.yml:3-33]().

For details, see [CI/CD Pipelines](#7.1).

Sources: [.github/workflows/ci.yml:25-50](), [/.github/workflows/build-staging.yml:13-42](), [.github/workflows/deploy-dev.yml:32-40](), [.github/workflows/deploy-staging.yml:10-21](), [.github/workflows/promote.yml:3-15](), [.github/workflows/deploy-prod.yml:3-33]()

---

## 7.2. Terraform & Cloud Topology

Cloud infrastructure is defined via Infrastructure as Code (IaC) using modular Terraform roots corresponding to specific environments and regions (e.g., `staging-eu-west-2`) [/.github/workflows/deploy-staging.yml:120](). The topology provisions Amazon ECS Fargate services for backend APIs and gateways, managed database instances, and IAM roles secured via OIDC assume-role configurations [.github/workflows/deploy-prod.yml:52-55]().

At the edge, Cloudflare workers act as API routers (`infra/cloudflare/workers/api-router`) directing ingress traffic between backend origins (`api.kortix.com`, `gateway.kortix.com`) and frontend hosting providers [.github/workflows/deploy-dev.yml:13-16](), [.github/workflows/deploy-prod.yml:29-32]().

```mermaid
graph TD
    title "Cloud Topology and Edge Routing Architecture"
    Client["Client App / Browser"] -->|Requests| CloudflareWorker["Cloudflare api-router Worker"]
    CloudflareWorker -->|Routes API| ECSApi["ECS Fargate: kortix-api"]
    CloudflareWorker -->|Routes Gateway| ECSGateway["ECS Fargate: kortix-gateway"]
    CloudflareWorker -->|Routes Web| Vercel["Vercel Frontend / ECS Web"]
    TerraformRoot["infra/terraform/environments/prod"] -->|Provisions| ECSApi
    TerraformRoot -->|Provisions| ECSGateway
```

For details, see [Terraform & Cloud Topology](#7.2).

Sources: [.github/workflows/deploy-dev.yml:13-19](), [.github/workflows/deploy-prod.yml:29-34](), [.github/workflows/deploy-staging.yml:118-125]()

---

## 7.3. Security, Secrets & Compliance Guards

Security and compliance are enforced across the repository lifecycle through automated scanning and encryption mechanisms. Secrets are managed using encrypted configuration bundles (`dotenvx`), while GitHub Actions and pre-commit hooks incorporate secret scanners (`gitleaks`), dependency analyzers (`trivy`), and static analysis (`CodeQL`) to catch vulnerabilities prior to code merging. Compliance monitoring scripts ensure that access boundaries, role assumptions, and environment variable synchronization adhere to strict SOC 2 baselines.

For details, see [Security, Secrets & Compliance Guards](#7.3).

Sources: [.github/workflows/deploy-prod.yml:52-55](), [.github/workflows/deploy-staging.yml:147-166]()

---

## 7.4. Self-Hosting

CompanyOS provides first-class self-hosting assets for enterprise customers and developers looking to run instances independently of Kortix cloud infrastructure. The self-hosting bundle includes Docker Compose manifests, Caddy reverse-proxy configurations, automated updater scripts, and CLI integration commands (`kortix self-host`) [.github/workflows/ci.yml:96-108](). These assets configure isolated database schemas, local runtime execution environments, and internal secret registries.

For details, see [Self-Hosting](#7.4).

Sources: [.github/workflows/ci.yml:96-108]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/cloudflare-os · page 5 Deployment & Operations · fetched 2026-11-19 -->

# Deployment & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bonk-pr.yml](.github/workflows/bonk-pr.yml)
- [.github/workflows/bonk.yml](.github/workflows/bonk.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/github-contract.yml](.github/workflows/github-contract.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/workshop-evals-pr.yml](.github/workflows/workshop-evals-pr.yml)
- [.github/workflows/workshop-evals.yml](.github/workflows/workshop-evals.yml)
- [README.md](README.md)
- [REVIEW.md](REVIEW.md)
- [packages/configurator-ui/AGENTS.md](packages/configurator-ui/AGENTS.md)
- [packages/error-reporting/AGENTS.md](packages/error-reporting/AGENTS.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This page provides a high-level overview of the strategies, configuration options, testing harnesses, and tooling used to deploy, configure, and operate Cloudflare OS in a production environment. Cloudflare OS runs natively on the Cloudflare Workers platform, utilizing SQLite-backed Durable Objects for state, R2 buckets for content persistence, and service bindings for modular gatekeeper communication [packages/workshop-backend/wrangler.jsonc:1-81](). 

As a parent page, this overview outlines core operational domains and links to dedicated child pages for deep dives.

## Public Server & Multi-User Configuration

When deployed as a public service, Cloudflare OS shifts from local single-user defaults to a multi-user environment. Authentication is delegated to configured OAuth providers, and system limits can be enforced to manage inference costs.

*   **Authentication Gatekeepers**: Enabled via `AUTH_GATEKEEPERS`, authentication delegates to external providers like Google, GitHub, or Cloudflare [README.md:2-31](). Transient sign-in state is bridged through the short-lived `PendingLogin` Durable Object [packages/workshop-backend/wrangler.jsonc:70-74]().
*   **Billing & Limits**: The `ENABLE_CLOUDFLARE_LIMITS` configuration enforces daily allowances, letting users top up usage by connecting their own Cloudflare accounts.
*   **AI Gateway & BYOK**: Inference requests route through the Cloudflare AI Gateway, supporting both platform-managed billing tiers and Bring-Your-Own-Key (BYOK) strategies.

For details on configuring these options, see [Public Server Configuration](#5.1).

**Deployment Entity Mapping**
```mermaid
graph TD
  subgraph "Configuration Space"
    [WranglerConfig] --> [packages/workshop-backend/wrangler.jsonc]
    [EnvVars] --> [AUTH_GATEKEEPERS]
    [EnvVars] --> [ENABLE_CLOUDFLARE_LIMITS]
  end

  subgraph "Code Entity Space"
    [packages/workshop-backend/wrangler.jsonc] -- "defines" --> [UserDurableObject]
    [packages/workshop-backend/wrangler.jsonc] -- "defines" --> [PendingLogin]
    [packages/workshop-backend/wrangler.jsonc] -- "defines" --> [AdminSettings]
    [scripts/release/manifest-lib.ts] -- "generates" --> [BindingDecl]
  end

  [PendingLogin] -- "bridges" --> [GatekeeperVendor]
  [UserDurableObject] -- "manages" --> [AccountState]
```
Sources: [packages/workshop-backend/wrangler.jsonc:54-80](), [scripts/release/testdata/golden-manifest.json:20-50]().

## Testing Infrastructure

Cloudflare OS employs a two-tier testing strategy to validate worker logic, RPC contracts, and storage behavior across isolated sandboxes.

*   **Unit Tests**: Focused unit tests run via `vitest-pool-workers`, targeting individual utility modules and worker logic in a simulated Workers runtime.
*   **Integration Tests**: Integration suites execute against real Workers running in `workerd` via `createTestHarness`, exercising Cap'n Web RPC streams over WebSockets, the `NetworkInterceptor`, mock model routing, and fixture gatekeepers.

For a comprehensive guide on writing tests and configuring harnesses, see [Testing Infrastructure](#5.2).

Sources: [packages/workshop-backend/wrangler.jsonc:1-25](), [.github/workflows/ci.yml:66-101]().

## Agent Evals

The `workshop-evals` package provides automated evaluation harnesses to benchmark agent performance, accuracy, and adherence to resource budgets across standard workloads.

*   **Evaluation Harness**: Drives agent sessions programmatically against isolated workspaces.
*   **Config & Budgets**: Defines strict turn limits, cost constraints, and expected tool call sequences [.github/workflows/workshop-evals-pr.yml:57-64]().
*   **CI Integration**: Evals run via automated GitHub workflows (`workshop-evals-pr.yml`, `workshop-evals.yml`) to catch regressions in tool selection and reasoning loops [.github/workflows/workshop-evals.yml:1-52]().

For details on authoring and running evals, see [Agent Evals](#5.3).

Sources: [README.md:20-43](), [.github/workflows/workshop-evals-pr.yml:1-64](), [.github/workflows/workshop-evals.yml:1-52]().

## CI/CD, Previews & Release Tooling

Cloudflare OS uses specialized build scripts and GitHub Actions workflows to manage continuous integration, per-PR preview deployments, and production releases.

*   **Preview Deployments**: Automated workflows and scripts coordinate multi-tier deployments of preview instances (`wrangler preview`), deploying gatekeepers first, then the backend, and finally the router [.github/workflows/preview.yml:50-65]().
*   **Staging Configurations**: Dynamic configurations isolate KV namespaces, R2 buckets, and service bindings per pull request [.github/workflows/preview.yml:110-140]().
*   **Release Manifests**: Release manifest generators produce binding templates (`$ACCOUNT_ID`, `$KV_*_ID`, `$SECRET(*)`, `$WORKER_NAME(...)`) used by the deployment service [scripts/release/testdata/golden-manifest.json:20-55]().

**Preview Deployment Tier Architecture**
```mermaid
graph LR
  subgraph "Tier 1 - Gatekeepers"
    [gatekeeper-google] --> [GatekeeperVendor]
    [gatekeeper-github] --> [GatekeeperVendor]
  end

  subgraph "Tier 2 - Backend Kernel"
    [GatekeeperVendor] --> [workshop-backend]
    [workshop-backend] --> [OverseerDurableObject]
    [workshop-backend] --> [UserDurableObject]
  end

  subgraph "Tier 3 - Router"
    [workshop-backend] --> [router]
    [router] --> [BrowserClient]
  end
```
Sources: [.github/workflows/preview.yml:50-140](), [scripts/release/testdata/golden-manifest.json:20-55](), [wrangler.jsonc:1-13]().

For deep dives into workflows, preview automation, and task tooling, see [CI/CD, Previews & Release Tooling](#5.4).

***

**Child Pages:**
*   [Public Server Configuration](#5.1)
*   [Testing Infrastructure](#5.2)
*   [Agent Evals](#5.3)
*   [CI/CD, Previews & Release Tooling](#5.4)

---


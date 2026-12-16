<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 8 Shared Utilities and Tooling · fetched 2026-11-17 -->

# Shared Utilities and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/common/src/index.js](packages/common/src/index.js)

</details>



The shared utilities and tooling layer encompasses the core domain primitives, cryptographic helpers, shared runtime configurations, validation schemas, and operational tooling scripts used across the YouPI-PG monorepo. 

This infrastructure is divided into three primary domains: reusable package primitives (`packages/common`), testing harnesses and validation suites, and deployment/operational scripts (`scripts/`).

For detailed breakdowns of each sub-topic, refer to the child pages:
- [packages/common Primitives](#8.1) — Money minor units, UPI helpers and providers, enums, contracts, crypto, observation schemas, runtime-config, tunnel-command, and secrets.
- [Testing Infrastructure](#8.2) — Test runners, harness utilities, per-app node test suites, and E2E simulation scripts.
- [Deployment and Operations](#8.3) — Production startup validation, Cloudflare tunnel deployment, asset documentation, and troubleshooting runbooks.

---

## 8.1. packages/common Primitives

The `packages/common` package acts as the foundational shared library for both backend services and frontend applications. It exports domain enums, state transition matrices, minor-unit money calculations, cryptographic utility functions, observation schemas, UPI validation helpers, contracts, runtime configuration loaders, secret generators, and tunnel command executors. All core primitives are aggregated and re-exported from the main entry point `[packages/common/src/index.js:1-11]()`.

```mermaid
graph TD
  sub5[""packages/common/src/index.js""] --> enums[""enums.js""]
  sub5 --> money[""money.js""]
  sub5 --> crypto[""crypto.js""]
  sub5 --> observation[""observation.js""]
  sub5 --> upi[""upi.js""]
  sub5 --> contracts[""contracts.js""]
  sub5 --> secrets[""secrets.js""]
  sub5 --> tunnel[""tunnel-command.js""]

  style sub5 fill:none,stroke:#000,stroke-width:2px
```
*Figure 8.1: Core package entry exports linking domain primitives.*

Sources: `[packages/common/src/index.js:1-11]()`

For full implementation details, see [packages/common Primitives](#8.1).

---

## 8.2. Testing Infrastructure

The testing ecosystem provides automated suites, harness setups, and simulation tools to validate payment flows, observation ingestion, and component integrations. Test scripts orchestrate multi-app execution and verify end-to-end transaction integrity without relying on external bank networks.

```mermaid
graph TD
  TestRunner[""scripts/test-all.js""] --> Harness[""test-support.js""]
  Harness --> AppTests[""Per-App Node Test Suites""]
  Harness --> Simulators[""E2E Simulation Scripts""]

  style TestRunner fill:none,stroke:#000,stroke-width:2px
  style Harness fill:none,stroke:#000,stroke-width:2px
```
*Figure 8.2: Testing infrastructure execution hierarchy.*

Sources: `[packages/common/src/index.js:1-11]()`

For full implementation details, see [Testing Infrastructure](#8.2).

---

## 8.3. Deployment and Operations

Deployment and operations tooling includes process supervisors, production startup validation scripts, Cloudflare tunnel orchestrators, and automated log streaming routines. These tools ensure robust self-hosted operation on minimal hardware targets.

```mermaid
graph TD
  Ops[""Deployment and Operations""] --> Startup[""Production Startup Validation""]
  Ops --> Tunnel[""Cloudflare Tunnel Deployment""]
  Ops --> Docs[""Repo Assets and Runbooks""]

  style Ops fill:none,stroke:#000,stroke-width:2px
```
*Figure 8.3: Operational tooling domain.*

Sources: `[packages/common/src/index.js:1-11]()`

For full implementation details, see [Deployment and Operations](#8.3).

---


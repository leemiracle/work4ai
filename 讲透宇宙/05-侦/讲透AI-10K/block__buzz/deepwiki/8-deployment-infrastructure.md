<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 8 Deployment & Infrastructure · fetched 2026-11-19 -->

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ci/minio/README.md](.github/ci/minio/README.md)
- [.github/workflows/_ci-desktop.yml](.github/workflows/_ci-desktop.yml)
- [.github/workflows/auto-tag-on-release-pr-merge.yml](.github/workflows/auto-tag-on-release-pr-merge.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/helm-chart.yml](.github/workflows/helm-chart.yml)
- [.github/workflows/mesh-lifecycle.yml](.github/workflows/mesh-lifecycle.yml)
- [.github/workflows/mobile-release-candidate.yml](.github/workflows/mobile-release-candidate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [RELEASING.md](RELEASING.md)
- [TESTING.md](TESTING.md)
- [crates/buzz-media/src/bucket_index.rs](crates/buzz-media/src/bucket_index.rs)
- [crates/buzz-relay/src/storage_sweep.rs](crates/buzz-relay/src/storage_sweep.rs)
- [crates/buzz-relay/src/storage_sweep/postgres_tests.rs](crates/buzz-relay/src/storage_sweep/postgres_tests.rs)
- [deploy/charts/buzz/Chart.yaml](deploy/charts/buzz/Chart.yaml)
- [deploy/charts/buzz/README.md](deploy/charts/buzz/README.md)
- [deploy/charts/buzz/ci/quickstart-values.yaml](deploy/charts/buzz/ci/quickstart-values.yaml)
- [deploy/charts/buzz/examples/argocd-app.yaml](deploy/charts/buzz/examples/argocd-app.yaml)
- [deploy/charts/buzz/examples/flux-helmrelease.yaml](deploy/charts/buzz/examples/flux-helmrelease.yaml)
- [deploy/charts/buzz/templates/NOTES.txt](deploy/charts/buzz/templates/NOTES.txt)
- [deploy/charts/buzz/templates/_helpers.tpl](deploy/charts/buzz/templates/_helpers.tpl)
- [deploy/charts/buzz/templates/_operator-jobs.tpl](deploy/charts/buzz/templates/_operator-jobs.tpl)
- [deploy/charts/buzz/templates/_validate.tpl](deploy/charts/buzz/templates/_validate.tpl)
- [deploy/charts/buzz/templates/deployment.yaml](deploy/charts/buzz/templates/deployment.yaml)
- [deploy/charts/buzz/templates/hpa.yaml](deploy/charts/buzz/templates/hpa.yaml)
- [deploy/charts/buzz/templates/pairing-relay.yaml](deploy/charts/buzz/templates/pairing-relay.yaml)
- [deploy/charts/buzz/templates/pdb.yaml](deploy/charts/buzz/templates/pdb.yaml)
- [deploy/charts/buzz/templates/storage-accounting-cronjob.yaml](deploy/charts/buzz/templates/storage-accounting-cronjob.yaml)
- [deploy/charts/buzz/tests/fixtures/ha-values.yaml](deploy/charts/buzz/tests/fixtures/ha-values.yaml)
- [deploy/charts/buzz/tests/fixtures/production-existing-secret-values.yaml](deploy/charts/buzz/tests/fixtures/production-existing-secret-values.yaml)
- [deploy/charts/buzz/tests/hpa_test.yaml](deploy/charts/buzz/tests/hpa_test.yaml)
- [deploy/charts/buzz/tests/render_test.yaml](deploy/charts/buzz/tests/render_test.yaml)
- [deploy/charts/buzz/tests/storage_accounting_test.yaml](deploy/charts/buzz/tests/storage_accounting_test.yaml)
- [deploy/charts/buzz/tests/validation_test.yaml](deploy/charts/buzz/tests/validation_test.yaml)
- [deploy/charts/buzz/tests/version_label_test.yaml](deploy/charts/buzz/tests/version_label_test.yaml)
- [deploy/charts/buzz/values.schema.json](deploy/charts/buzz/values.schema.json)
- [deploy/charts/buzz/values.yaml](deploy/charts/buzz/values.yaml)
- [deploy/compose/README.md](deploy/compose/README.md)
- [deploy/compose/compose.yml](deploy/compose/compose.yml)
- [desktop/scripts/build-release-config.mjs](desktop/scripts/build-release-config.mjs)
- [docker-compose.harness.yml](docker-compose.harness.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/deployment-identity.md](docs/deployment-identity.md)
- [docs/usage-metrics.md](docs/usage-metrics.md)
- [scripts/bundle-sidecars.sh](scripts/bundle-sidecars.sh)
- [scripts/ci-apt-retry.sh](scripts/ci-apt-retry.sh)
- [scripts/ci-apt-retry.test.mjs](scripts/ci-apt-retry.test.mjs)
- [scripts/ci-mesh-lifecycle-smoke.sh](scripts/ci-mesh-lifecycle-smoke.sh)
- [scripts/ci-required-gates.test.mjs](scripts/ci-required-gates.test.mjs)
- [scripts/ci-runtime-selection.mjs](scripts/ci-runtime-selection.mjs)
- [scripts/ci-selection.test.mjs](scripts/ci-selection.test.mjs)
- [scripts/mobile-release-source.sh](scripts/mobile-release-source.sh)
- [scripts/mobile-release.sh](scripts/mobile-release.sh)
- [scripts/publish-mobile-release-candidate.sh](scripts/publish-mobile-release-candidate.sh)
- [scripts/release-rulesets.sh](scripts/release-rulesets.sh)
- [scripts/test-mobile-release-candidate-publisher.sh](scripts/test-mobile-release-candidate-publisher.sh)
- [scripts/test-mobile-release-contract.sh](scripts/test-mobile-release-contract.sh)
- [scripts/test-relay-image-eligibility-workflow.sh](scripts/test-relay-image-eligibility-workflow.sh)
- [scripts/test-release-ref-contract.sh](scripts/test-release-ref-contract.sh)

</details>



This page provides a high-level overview of all deployment paths for the Buzz platform, ranging from single-node local environments via Docker Compose to production-grade high-availability deployments on Kubernetes using the official Helm chart. It also outlines the multi-lane CI/CD release pipeline that governs desktop, relay, and mobile releases.

For deep technical details, configuration guides, and operator checklists, refer to the child pages:
- **Docker Compose & Single-Node Deployment** ([#8.1]())
- **Helm Chart & Kubernetes Deployment** ([#8.2]())
- **CI/CD & Release Pipeline** ([#8.3]())

---

## High-Level Deployment Architecture

The Buzz platform coordinates a central WebSocket and REST relay (`buzz-relay`), underlying state stores (PostgreSQL and Redis), object storage (S3-compatible buckets like MinIO or Silo), and client platforms (Desktop, Mobile, Web).

Relay deployment bifurcates into two main operational paths:
1. **Docker Compose**: Targeted at local development, testing, and small single-node instances.
2. **Helm Chart**: Targeted at production environments managed via GitOps (ArgoCD/Flux) with horizontal scaling and advanced telemetry.

### Bridge: Natural Language to Code Entities (Deployment)

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Relay Binary** | `buzz-relay` [Dockerfile:78-78]() | The core Nostr relay server built with Axum. |
| **Multicall Binary** | `sprig` [RELEASING.md:10]() | All-in-one Linux binary bundling the agent harness and tools. |
| **Sidecar Bundler** | `bundle-sidecars.sh` [.github/workflows/release.yml:95-95]() | Bundles supporting binaries into Tauri's runtime `binaries/` directory. |
| **Release Tagger** | `buzz-release-bot` [.github/workflows/auto-tag-on-release-pr-merge.yml:18-22]() | GitHub App responsible for creating immutable release tags upon merge. |
| **Admin CLI** | `buzz-admin` [Dockerfile:79-79]() | Operator utility for relay database migrations and administration. |

Sources: [Dockerfile:78-80](), [.github/workflows/release.yml:95-95](), [.github/workflows/auto-tag-on-release-pr-merge.yml:18-22](), [RELEASING.md:6-14]()

---

## Docker Compose & Single-Node Deployment

The Docker Compose configuration (`docker-compose.yml`) provides a complete "Buzz in a box" stack for local development and offline evaluation [TESTING.md:43-58]().

*   **Infrastructure Requirements**: The stack provisions PostgreSQL for event persistence, Redis for pub/sub fan-out, and MinIO for S3-compatible object storage [docker-compose.yml:4-151]().
*   **Environment Bootstrapping**: Configuration is managed via a root `.env` file derived from `.env.example`, controlling relay keys, database URLs, and storage parameters [TESTING.md:45-49]().
*   **Automation & Lifecycle**: The `Justfile` provides targets (`just setup`, `just reset`) to orchestrate container lifecycle, execute database migrations, and clean local state [TESTING.md:47-61]().

For deep dives into the `deploy/compose` bundle, Caddy TLS termination, environment variables, and backup procedures, see **[Docker Compose & Single-Node Deployment](#8.1)**.

Sources: [docker-compose.yml:4-151](), [TESTING.md:43-61]()

---

## Helm Chart & Kubernetes Deployment

The official Buzz Helm chart (`deploy/charts/buzz`) supports two explicit profiles tailored to deployment scales [deploy/charts/buzz/README.md:5-11]():

*   **Production Profile**: Designed for GitOps tools like ArgoCD and Flux. It relies on external managed databases, Redis instances, and S3-compatible object stores, requiring explicit secret binding via `secrets.existingSecret` [deploy/charts/buzz/README.md:55-72](), [deploy/charts/buzz/values.yaml:5-8]().
*   **Quickstart Profile**: Bundles in-cluster stateful subcharts (PostgreSQL, Redis, MinIO) for rapid evaluation and single-node testing [deploy/charts/buzz/README.md:12-31](), [deploy/charts/buzz/values.yaml:10-14]().
*   **High Availability & Scaling**: Multi-replica deployments (`replicaCount >= 2`) mandate Redis for `buzz-pubsub` coordination. Horizontal Pod Autoscalers (HPA) can scale based on active WebSocket connections (`buzz_ws_connections_active`) [deploy/charts/buzz/values.yaml:33-51]().
*   **Graceful Degradation**: Configurable `drainJitterMs` prevents connection stampedes and database pool exhaustion during rolling updates by scattering WebSocket disconnect frames [deploy/charts/buzz/values.yaml:110-119]().

For details on container probes, schema migration strategies, metrics endpoints, and the `buzz-push-gateway` chart, see **[Helm Chart & Kubernetes Deployment](#8.2)**.

Sources: [deploy/charts/buzz/README.md:5-72](), [deploy/charts/buzz/values.yaml:5-119]()

---

## CI/CD & Release Pipeline

Buzz utilizes GitHub Actions to execute an automated, multi-lane CI/CD pipeline managing **Desktop**, **Relay**, and **Mobile** releases independently [RELEASING.md:1-16]().

### Release Lanes Overview

| Lane | Entry Point / Trigger | Tag Prefix | Primary Artifact |
| :--- | :--- | :--- | :--- |
| **Desktop** | `just release-desktop <version>` [RELEASING.md:20-23]() | `desktop-v` [RELEASING.md:8]() | Packaged desktop app (signed/notarized macOS, unsigned Windows, and Linux) |
| **Relay** | `just release-relay` [RELEASING.md:31-32]() | `relay-v` [RELEASING.md:9]() | `ghcr.io/block/buzz` container image |
| **Mobile** | `scripts/mobile-release.sh candidate` [RELEASING.md:35-36]() | `mobile-v` [RELEASING.md:10]() | Exact `mobile-vX.Y.Z-rc.N` source identity |

### Bridge: Release Workflow to Code Symbols

Diagram: Relay Release and Build Pipeline
```mermaid
graph TD
  A["MergePRrelayrelease[RELEASING.md:78-80]"] --> B["autotagonreleaseprmergeyml[.github/workflows/auto-tag-on-release-pr-merge.yml:7-22]"]
  B --> C["PushTagrelayv[RELEASING.md:81-82]"]
  C --> D["Triggerdockeryml[RELEASING.md:83-84]"]
  D --> E["CompileDockerfile[Dockerfile:78-80]"]
  E --> F["Binarytargetreleasebuzzrelay[Dockerfile:78-78]"]
  E --> G["Staticwebwebdist[Dockerfile:127-127]"]
  F & G --> H["Containerghcrioblockbuzz[Dockerfile:135-140]"]
```
Sources: [RELEASING.md:78-84](), [.github/workflows/auto-tag-on-release-pr-merge.yml:7-22](), [Dockerfile:78-80](), [Dockerfile:127-127](), [Dockerfile:135-140]()

### Build & Packaging Highlights
*   **Sidecar Bundling**: The desktop release workflow compiles secondary Rust executables (`buzz-acp`, `buzz-agent`, `buzz-backend-kubernetes`, `buzz-dev-mcp`, `git-credential-nostr`, `buzz-cli`) and packages them into Tauri's structure via `bundle-sidecars.sh` [.github/workflows/release.yml:92-95]().
*   **Relay Variant Strategy**: The multi-stage `Dockerfile` produces both stripped production images and `debug-` variants containing DWARF line tables for performance profiling [Dockerfile:31-88]().
*   **Ref Verification**: The `verify-release-ref.sh` script enforces that release workflows compile strictly against immutable tags rather than floating branches [scripts/test-release-ref-contract.sh:19-38]().

For details on Apple notarization, Tauri auto-updater signing, the `fix-appimage.sh` Linux post-processor, and canary workflows, see **[CI/CD & Release Pipeline](#8.3)**.

Sources: [.github/workflows/release.yml:92-95](), [Dockerfile:31-88](), [RELEASING.md:1-90](), [scripts/test-release-ref-contract.sh:19-38]()

---


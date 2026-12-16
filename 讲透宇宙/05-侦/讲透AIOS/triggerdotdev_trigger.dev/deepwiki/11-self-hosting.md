<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 11 Self-Hosting · fetched 2026-11-16 -->

# Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/v3/eventRepository/effectiveEventStore.ts](apps/webapp/app/v3/eventRepository/effectiveEventStore.ts)
- [apps/webapp/app/v3/eventRepository/index.server.ts](apps/webapp/app/v3/eventRepository/index.server.ts)
- [apps/webapp/app/v3/eventRepository/resolveEventStore.server.ts](apps/webapp/app/v3/eventRepository/resolveEventStore.server.ts)
- [apps/webapp/test/effectiveEventStore.test.ts](apps/webapp/test/effectiveEventStore.test.ts)
- [apps/webapp/test/resolveEventStore.test.ts](apps/webapp/test/resolveEventStore.test.ts)
- [docs/cli-switch.mdx](docs/cli-switch.mdx)
- [docs/self-hosting/docker.mdx](docs/self-hosting/docker.mdx)
- [docs/self-hosting/env/webapp.mdx](docs/self-hosting/env/webapp.mdx)
- [docs/self-hosting/kubernetes.mdx](docs/self-hosting/kubernetes.mdx)
- [hosting/docker/.env.example](hosting/docker/.env.example)
- [hosting/docker/webapp/docker-compose.yml](hosting/docker/webapp/docker-compose.yml)
- [hosting/docker/worker/docker-compose.yml](hosting/docker/worker/docker-compose.yml)
- [hosting/k8s/helm/Chart.lock](hosting/k8s/helm/Chart.lock)
- [hosting/k8s/helm/Chart.yaml](hosting/k8s/helm/Chart.yaml)
- [hosting/k8s/helm/README.md](hosting/k8s/helm/README.md)
- [hosting/k8s/helm/templates/NOTES.txt](hosting/k8s/helm/templates/NOTES.txt)
- [hosting/k8s/helm/templates/_helpers.tpl](hosting/k8s/helm/templates/_helpers.tpl)
- [hosting/k8s/helm/templates/clickhouse.yaml](hosting/k8s/helm/templates/clickhouse.yaml)
- [hosting/k8s/helm/templates/tests/test-clickhouse.yaml](hosting/k8s/helm/templates/tests/test-clickhouse.yaml)
- [hosting/k8s/helm/templates/validate-external-config.yaml](hosting/k8s/helm/templates/validate-external-config.yaml)
- [hosting/k8s/helm/templates/webapp.yaml](hosting/k8s/helm/templates/webapp.yaml)
- [hosting/k8s/helm/values-production-example.yaml](hosting/k8s/helm/values-production-example.yaml)
- [hosting/k8s/helm/values.yaml](hosting/k8s/helm/values.yaml)

</details>



## Purpose and scope

This page summarizes the self-hosting deployment options for Trigger.dev: Docker Compose and Kubernetes with Helm. It highlights how the main services fit together and where configuration and infrastructure decisions sit; the child pages cover deployment procedures and detailed settings [docs/self-hosting/docker.mdx:6-12](), [docs/self-hosting/kubernetes.mdx:6-10]().

- [Self-Hosting Overview](#11.1) — Architecture, prerequisites, security, and deployment choice.
- [Docker Compose Deployment](#11.2) — Compose services, configuration, and combined or split deployments.
- [Kubernetes Helm Deployment](#11.3) — Chart structure, values, and deployment patterns.

Sources: [docs/self-hosting/docker.mdx:6-12](), [docs/self-hosting/kubernetes.mdx:6-10]()

---

## 11.1. Self-Hosting Overview

Self-hosting runs the Trigger.dev webapp alongside a supervisor and supporting services. The Docker Compose stack includes PostgreSQL, Redis, ClickHouse, and other services; the Helm chart describes the webapp, supervisor, datastores, object storage, registry, and realtime-stream components [hosting/docker/webapp/docker-compose.yml:10-26](), [docs/self-hosting/kubernetes.mdx:12-40]().

Docker Compose supports a combined setup or separate webapp and worker machines. Kubernetes uses the official Helm chart, which can deploy bundled datastores for evaluation or be configured to use external services. The guides caution that deployment hardening, scaling, and reliability remain operator responsibilities [docs/self-hosting/docker.mdx:29-33](), [docs/self-hosting/docker.mdx:159-166](), [docs/self-hosting/kubernetes.mdx:8-10](), [docs/self-hosting/kubernetes.mdx:134-142]().

For details, see [Self-Hosting Overview](#11.1).

### System Entity Map: Natural Language to Code

The diagram connects the self-hosting concepts to named services in the Compose configuration and Helm documentation [hosting/docker/webapp/docker-compose.yml:10-26](), [docs/self-hosting/kubernetes.mdx:12-40]().

```mermaid
flowchart TD
  webapp["webapp<br/>hosting/docker/webapp/docker-compose.yml"]
  postgres["postgres<br/>Compose service"]
  redis["redis<br/>Compose service"]
  clickhouse["clickhouse<br/>Compose service"]
  supervisor["supervisor<br/>Helm component"]
  workers["worker nodes<br/>Kubernetes task containers"]
  s2["s2 / s2-lite<br/>Helm component"]

  webapp --> postgres
  webapp --> redis
  webapp --> clickhouse
  webapp --> supervisor
  supervisor --> workers
  webapp --> s2
```

Sources: [hosting/docker/webapp/docker-compose.yml:10-26](), [docs/self-hosting/kubernetes.mdx:12-40]()

---

## 11.2. Docker Compose Deployment

Docker Compose configurations are under `hosting/docker`. The webapp Compose service connects to PostgreSQL, Redis, ClickHouse, Electric, and S2, and uses a shared volume for bootstrap data. The guide describes running webapp and worker services together or on separate machines; in a split setup, the worker must use the same `MANAGED_WORKER_SECRET` as the webapp and requires a worker token [hosting/docker/webapp/docker-compose.yml:10-30](), [hosting/docker/webapp/docker-compose.yml:43-92](), [docs/self-hosting/docker.mdx:120-166]().

The `.env.example` file groups configuration for secrets, public origins, database and analytics connections, registry, object storage, and realtime streams. The webapp Compose file also configures health checks, restart policy, and log rotation. For service details, environment variables, and deployment steps, see [Docker Compose Deployment](#11.2) [hosting/docker/.env.example:1-15](), [hosting/docker/.env.example:39-50](), [hosting/docker/.env.example:65-97](), [hosting/docker/webapp/docker-compose.yml:1-16](), [hosting/docker/webapp/docker-compose.yml:31-42]().

### Docker Compose Service Map

This map associates the Compose service names and configuration file with the major services they connect [hosting/docker/webapp/docker-compose.yml:10-26](), [hosting/docker/webapp/docker-compose.yml:43-92]().

```mermaid
flowchart LR
  compose["hosting/docker/webapp/docker-compose.yml"]
  webapp["webapp"]
  postgres["postgres"]
  redis["redis"]
  electric["electric"]
  clickhouse["clickhouse"]
  s2["s2"]

  compose --> webapp
  compose --> postgres
  compose --> redis
  compose --> electric
  compose --> clickhouse
  compose --> s2
  webapp --> postgres
  webapp --> redis
  webapp --> electric
  webapp --> clickhouse
  webapp --> s2
```

Sources: [hosting/docker/webapp/docker-compose.yml:10-26](), [hosting/docker/webapp/docker-compose.yml:43-92]()

---

## 11.3. Kubernetes Helm Deployment

The official chart is located at `hosting/k8s/helm`. Its `Chart.yaml` declares optional PostgreSQL, Redis, and MinIO dependencies; the Kubernetes guide describes the broader stack, including the webapp, supervisor, ClickHouse, registry, and S2-backed realtime streams [hosting/k8s/helm/Chart.yaml:1-33](), [docs/self-hosting/kubernetes.mdx:12-40]().

`values.yaml` exposes settings for secrets, webapp image and origins, replicas, resources, probes, and extra environment variables. Operators can bundle datastores or configure external services; chart validation checks that required external connection details are supplied when a bundled service is disabled. For chart structure, values, and production patterns, see [Kubernetes Helm Deployment](#11.3) [hosting/k8s/helm/values.yaml:12-45](), [hosting/k8s/helm/values.yaml:48-145](), [hosting/k8s/helm/templates/validate-external-config.yaml:5-43]().

### Kubernetes Helm Chart Structure

The chart values configure rendered resources, while the webapp template defines a Kubernetes Deployment and related service-account and RBAC resources. The helper templates provide shared names and image references [hosting/k8s/helm/templates/webapp.yaml:1-54](), [hosting/k8s/helm/templates/webapp.yaml:75-145](), [hosting/k8s/helm/templates/_helpers.tpl:4-24](), [hosting/k8s/helm/templates/_helpers.tpl:73-95]().

```mermaid
flowchart TD
  chart["hosting/k8s/helm/Chart.yaml"]
  values["hosting/k8s/helm/values.yaml"]
  helpers["templates/_helpers.tpl"]
  webappTemplate["templates/webapp.yaml"]
  externalValidation["templates/validate-external-config.yaml"]
  webappDeployment["webapp Deployment"]
  datastoreDependencies["PostgreSQL / Redis / MinIO dependencies"]
  externalServices["external services"]

  chart --> datastoreDependencies
  values --> webappTemplate
  values --> externalValidation
  helpers --> webappTemplate
  webappTemplate --> webappDeployment
  externalValidation --> externalServices
```

Sources: [hosting/k8s/helm/Chart.yaml:1-33](), [hosting/k8s/helm/values.yaml:12-45](), [hosting/k8s/helm/templates/_helpers.tpl:4-24](), [hosting/k8s/helm/templates/_helpers.tpl:73-95](), [hosting/k8s/helm/templates/webapp.yaml:1-54](), [hosting/k8s/helm/templates/webapp.yaml:75-145](), [hosting/k8s/helm/templates/validate-external-config.yaml:5-43]()

---

## Configuration & Environment

Configuration differs by deployment format: Docker Compose uses environment variables from the self-hosting `.env` configuration, while Helm uses chart values and Kubernetes Secrets. Shared concerns include application secrets, public origins, and connections to backing services [hosting/docker/.env.example:1-15](), [hosting/docker/.env.example:39-50](), [hosting/k8s/helm/values.yaml:12-45](), [hosting/k8s/helm/values.yaml:72-82]().

The webapp environment documentation identifies `SESSION_SECRET`, `MAGIC_LINK_SECRET`, and `ENCRYPTION_KEY` as required secrets, and lists `DATABASE_URL`, `DIRECT_URL`, and Redis settings among its infrastructure configuration. The Helm chart supports generated secrets or an existing Secret; when using `secrets.existingSecret`, the validation template checks for required keys when it can inspect that Secret [docs/self-hosting/env/webapp.mdx:8-13](), [docs/self-hosting/env/webapp.mdx:23-42](), [hosting/k8s/helm/values.yaml:12-45](), [hosting/k8s/helm/templates/validate-external-config.yaml:46-79]().

The `EVENT_REPOSITORY_DEFAULT_STORE` environment variable controls where run logs and traces are stored, with `clickhouse_v2` recommended for production [hosting/docker/.env.example:75-76](). The `effectiveEventStore` function in the webapp determines the actual store, potentially rerouting legacy `clickhouse` stores to `clickhouse_v2` if `v1RerouteEnabled` is true [apps/webapp/app/v3/eventRepository/effectiveEventStore.ts:5-11](). Warnings are logged if legacy event store configurations are detected [apps/webapp/app/v3/eventRepository/effectiveEventStore.ts:13-32](), [apps/webapp/app/v3/eventRepository/index.server.ts:22-31]().

Sources: [hosting/docker/.env.example:1-15](), [hosting/docker/.env.example:39-50](), [hosting/docker/.env.example:75-76](), [docs/self-hosting/env/webapp.mdx:8-42](), [hosting/k8s/helm/values.yaml:12-45](), [hosting/k8s/helm/templates/validate-external-config.yaml:46-79](), [apps/webapp/app/v3/eventRepository/effectiveEventStore.ts:5-11](), [apps/webapp/app/v3/eventRepository/effectiveEventStore.ts:13-32](), [apps/webapp/app/v3/eventRepository/index.server.ts:22-31]()

---


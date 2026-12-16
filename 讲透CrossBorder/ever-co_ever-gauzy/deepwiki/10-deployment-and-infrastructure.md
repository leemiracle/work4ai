<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 10 Deployment and Infrastructure · fetched 2026-11-17 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deploy/db/init-user-db.sh](.deploy/db/init-user-db.sh)
- [.editorconfig](.editorconfig)
- [.prettierrc](.prettierrc)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [README.md](README.md)
- [docker-compose.build.yml](docker-compose.build.yml)
- [docker-compose.demo.yml](docker-compose.demo.yml)
- [docker-compose.infra.yml](docker-compose.infra.yml)
- [docker-compose.yml](docker-compose.yml)
- [gauzy.code-workspace](gauzy.code-workspace)
- [lerna.json](lerna.json)
- [package.workspaces.json](package.workspaces.json)

</details>



This section covers how Ever Gauzy is packaged into container images, how those images are composed into running environments, and how CI/CD pipelines automate deployment to cloud Kubernetes clusters. It does not cover local development setup (see page [2](#2)) or environment variable configuration in depth (see page [9](#9)).

The material is organized around three layers: container image build (Docker), multi-service orchestration (Docker Compose), and production deployment (Kubernetes + GitHub Actions CI/CD).

---

## Overview

Ever Gauzy ships as a set of independently deployable container images. The two primary runtime targets are:

| Image | Source Dockerfile | Default Port | Runtime |
|---|---|---|---|
| `gauzy-api` | `.deploy/api/Dockerfile` | `3000` | Node.js (NestJS) |
| `gauzy-webapp` | `.deploy/webapp/Dockerfile` | `4200` | Nginx serving Angular bundle |
| `gauzy-mcp` | `.deploy/mcp/Dockerfile` | `3001` (HTTP), `3002` (WS) | Node.js |
| `gauzy-mcp-auth` | `.deploy/mcp-auth/Dockerfile` | `3003` | Node.js |

Kubernetes manifests and GitHub Actions workflows exist for three cloud providers (DigitalOcean, CoreWeave, Civo) across three environment tiers (prod, stage, demo). All manifests live under `.deploy/k8s/`.

---

## 10.1 Docker Multi-Stage Builds

Both the API and webapp Dockerfiles use multi-stage builds to minimize final image size and isolate build-time tools from the runtime image.

### API Dockerfile

**Stages diagram — `.deploy/api/Dockerfile`**

```mermaid
graph TD
    A["dependencies\n(node:24.14.0-alpine3.23)\ninstall ALL deps incl. devDependencies\nyarn install --frozen-lockfile"]
    B["prodDependencies\n(node:24.14.0-alpine3.23)\ninstall production deps only\nyarn install --production"]
    C["development\n(node:24.14.0-alpine3.23)\ncopy deps + full source tree"]
    D["build\n(node:24.14.0-alpine3.23)\nyarn build:api:prod:docker\nor yarn build:api:dev:docker"]
    E["production\n(node:24.14.0-alpine3.23)\nfinal runtime image\nEXPOSE API_PORT\nENTRYPOINT entrypoint.prod.sh\nCMD node main.js"]

    A -->|"node_modules"| C
    A -->|"entrypoints + wait"| E
    C -->|"source"| D
    D -->|"dist/apps/api"| E
    B -->|"prod node_modules merged"| E
```

Sources: [.deploy/api/Dockerfile:110-484]()

Key build behaviour:

- The `dependencies` stage sets `NODE_ENV=development` so devDependencies are installed even for production builds. This is required because NestJS build tools (`ts-node`, etc.) are devDependencies.
- The `build` stage runs `yarn build:api:prod:docker` when `NODE_ENV=production`, or `yarn build:api:dev:docker` otherwise. The `IS_DOCKER=true` environment variable is set to signal the build script that it is running inside Docker [.deploy/api/Dockerfile:285-296]().
- The `production` stage copies compiled output from `dist/apps/api`, merges `prodDependencies` into `node_modules`, and copies each `@gauzy/*` package's own `node_modules` in place [.deploy/api/Dockerfile:302-364]().
- `NODE_OPTIONS` defaults to `--max-old-space-size=12288` at runtime and `--max-old-space-size=30000` at build time [.deploy/api/Dockerfile:281-370]().
- A `wait` binary is copied in to block startup until dependencies (database, Redis) are reachable.

The entrypoint `entrypoint.prod.sh` is used in Kubernetes. `entrypoint.compose.sh` is used in Docker Compose; it additionally sets `WAIT_HOSTS` and calls `./wait` before starting the process [.deploy/api/Dockerfile:134]().

### Webapp Dockerfile

**Stages diagram — `.deploy/webapp/Dockerfile`**

```mermaid
graph TD
    WA["dependencies\n(node:24.14.0-alpine3.23)\nyarn install (all deps)\ncopies wait, entrypoints, replacements.sed"]
    WB["development\n(node:24.14.0-alpine3.23)\nfull source tree"]
    WC["build\n(node:24.14.0-alpine3.23)\nyarn build:gauzy:prod:docker\nor build:gauzy:dev:docker"]
    WD["production\n(nginx:alpine)\nserves dist/apps/gauzy\nENTRYPOINT entrypoint.prod.sh\nCMD nginx -g daemon off"]

    WA -->|"node_modules"| WB
    WA -->|"entrypoints"| WD
    WB -->|"source"| WC
    WC -->|"dist/apps/gauzy"| WD
```

Sources: [.deploy/webapp/Dockerfile:66-290]()

The final stage uses `nginx:alpine` rather than Node. Two nginx config templates are included:

| Template file | Used by |
|---|---|
| `.deploy/webapp/nginx.compose.conf` | `entrypoint.compose.sh` (Docker Compose) |
| `.deploy/webapp/nginx.prod.conf` | `entrypoint.prod.sh` (Kubernetes) |

#### Runtime environment variable injection

Angular compiles environment variables into static JS at build time. To allow the same image to run in different environments without rebuilding, both entrypoint scripts perform a sed replacement on the built JS files at startup:

```sh
# entrypoint.prod.sh
envsubst < replacements.sed > replacements_values.sed
sed -i -f replacements_values.sed *.js
```

This substitutes placeholder values in the compiled JS (for variables like `API_BASE_URL`, `SENTRY_DSN`) with the actual container environment variables at startup time.

Sources: [.deploy/webapp/entrypoint.prod.sh:1-16](), [.deploy/webapp/entrypoint.compose.sh:1-20]()

### MCP and MCP Auth Dockerfiles

Both follow a three-stage pattern: `dependencies → build → proddependencies → production`.

| Image | Build command | Exposed ports |
|---|---|---|
| `gauzy-mcp` | `yarn build:mcp:prod` | `MCP_HTTP_PORT` (default 3001), `MCP_WS_PORT` (default 3002) |
| `gauzy-mcp-auth` | `yarn build:mcp-auth:prod` | `MCP_AUTH_PORT` (default 3003) |

The MCP image supports two transport modes via `MCP_TRANSPORT` and `MCP_SERVER_MODE` (default `http`). WebSocket (SSE) mode uses `MCP_WS_PORT` on path `MCP_WS_PATH` (default `/sse`).

Sources: [.deploy/mcp/Dockerfile:88-270](), [.deploy/mcp-auth/Dockerfile:41-177]()

---

## 10.2 Docker Compose Setup

Four Compose files serve different purposes:

| File | Purpose | Builds images? |
|---|---|---|
| `docker-compose.yml` | Production run using prebuilt images | No |
| `docker-compose.demo.yml` | Minimal demo run (API + webapp + DB only) | No |
| `docker-compose.build.yml` | Local full build + run | Yes (via Dockerfiles) |
| `docker-compose.infra.yml` | Infrastructure dependencies only | No |

Both `docker-compose.yml` and `docker-compose.build.yml` include `docker-compose.infra.yml` via the `include:` directive.

### Service dependency graph

**Docker Compose service dependencies**

```mermaid
graph TD
    api["api\nghcr.io/ever-co/gauzy-api:latest\nport 3000\nentrypoint.compose.sh"]
    webapp["webapp\nghcr.io/ever-co/gauzy-webapp:latest\nport 4200\nentrypoint.compose.sh"]
    db["db\npostgres:17-alpine\nport 5432"]
    redis["redis\nport 6379"]
    minio["minio\nS3-compatible storage"]
    opensearch["opensearch\nsearch engine"]
    cube["cube\ncubejs/cube:latest\nports 4000 5430"]
    zipkin["zipkin\nopenzipkin/zipkin-slim:latest\nport 9411"]
    minio_buckets["minio_create_buckets\none-shot init container"]

    api -->|"depends_on healthy"| db
    api -->|"depends_on started"| redis
    api -->|"depends_on healthy"| minio
    api -->|"depends_on started"| opensearch
    api -->|"depends_on started"| cube
    api -->|"depends_on started"| zipkin
    api -->|"depends_on started"| minio_buckets
    webapp -->|"depends_on healthy"| db
    webapp -->|"depends_on started"| redis
    webapp -->|"depends_on healthy"| minio
    webapp -->|"depends_on started"| opensearch
    webapp -->|"depends_on started"| api
    minio_buckets -->|"after"| minio
```

Sources: [docker-compose.yml:1-146](), [docker-compose.infra.yml:1-100]()

### Infrastructure services summary

| Service | Image | Port(s) | Notes |
|---|---|---|---|
| `db` | `postgres:17-alpine` | `5432` | Healthcheck: `pg_isready` |
| `redis` | Redis | `6379` | Used for caching and Jitsu |
| `minio` | MinIO | `9000`, `9001` | S3-compatible; bucket init via `minio_create_buckets` |
| `opensearch` | OpenSearch | `9200` | Search engine |
| `cube` | `cubejs/cube:latest` | `4000`, `5430` | BI semantic layer |
| `zipkin` | `openzipkin/zipkin-slim:latest` | `9411` | Distributed tracing |

Sources: [docker-compose.infra.yml:1-100]()

### Demo compose

`docker-compose.demo.yml` is intentionally minimal: it runs only `db`, `api`, and `webapp` with no additional infra. It sets `DEMO=true` and uses `.env.demo.compose` as the env file. The API in demo mode runs with SQLite (no external PostgreSQL needed).

Sources: [docker-compose.demo.yml:1-146]()

---

## 10.3 Kubernetes Deployment Manifests

All Kubernetes manifests live under `.deploy/k8s/`. Each cloud provider and environment tier has its own manifest file.

### Manifest inventory

| File | Cloud | Environment | API URL | Webapp URL |
|---|---|---|---|---|
| `k8s-manifest.prod.yaml` | DigitalOcean | prod | `api.gauzy.co` | `app.gauzy.co` |
| `k8s-manifest.stage.yaml` | DigitalOcean | stage | `apistage.gauzy.co` | `stage.gauzy.co` |
| `k8s-manifest.demo.yaml` | DigitalOcean | demo | `apidemo.gauzy.co` | `demo.gauzy.co` |
| `k8s-manifest.cw.prod.yaml` | CoreWeave | prod | `apicw.gauzy.co` | `appcw.gauzy.co` |
| `k8s-manifest.cw.stage.yaml` | CoreWeave | stage | `apistagecw.gauzy.co` | `stagecw.gauzy.co` |
| `k8s-manifest.cw.demo.yaml` | CoreWeave | demo | `apidemocw.gauzy.co` | `democw.gauzy.co` |
| `k8s-manifest.civo.prod.yaml` | Civo | prod | `apicivo.gauzy.co` | `appcivo.gauzy.co` |
| `k8s-manifest.civo.stage.yaml` | Civo | stage | `apistagecivo.gauzy.co` | `stagecivo.gauzy.co` |
| `k8s-manifest.civo.demo.yaml` | Civo | demo | `apidemocivo.gauzy.co` | `democivo.gauzy.co` |

Sources: [.deploy/k8s/k8s-manifest.prod.yaml:1-416](), [.deploy/k8s/k8s-manifest.stage.yaml:1-400](), [.deploy/k8s/k8s-manifest.demo.yaml:1-225](), [.deploy/k8s/k8s-manifest.cw.stage.yaml:1-400](), [.deploy/k8s/k8s-manifest.cw.prod.yaml:1-400]()

### Kubernetes resource structure

Each manifest defines, for both the API and webapp deployments:

1. A `ClusterIP` **Service** (internal routing)
2. An **Ingress** with `nginx` ingress class, forced SSL redirect, 20MB proxy body size
3. A **Deployment** with pod security contexts

**Resource topology per manifest (DigitalOcean production example)**

```mermaid
graph LR
    ingress_web["Ingress\ngauzy-prod-web-ingress\nhost: app.gauzy.co"]
    svc_web["Service\ngauzy-prod-web-lb\nClusterIP :80 -> :4200"]
    dep_web["Deployment\ngauzy-prod-webapp\nreplicas: 2\nimage: gauzy-webapp:latest"]

    ingress_api["Ingress\ngauzy-prod-api-ingress\nhost: api.gauzy.co"]
    svc_api["Service\ngauzy-prod-api-lb\nClusterIP :80 -> :3000"]
    dep_api["Deployment\ngauzy-prod-api\nreplicas: 4\nimage: gauzy-api:latest"]

    ingress_web --> svc_web --> dep_web
    ingress_api --> svc_api --> dep_api
```

Sources: [.deploy/k8s/k8s-manifest.prod.yaml:1-120]()

### Replica counts by environment

| Cloud | Environment | API replicas | Webapp replicas |
|---|---|---|---|
| DigitalOcean | prod | 4 | 2 |
| DigitalOcean | stage | 2 | 2 |
| DigitalOcean | demo | 1 | 1 |
| CoreWeave | prod | 1 | 1 |
| CoreWeave | stage | 1 | 1 |

Sources: [.deploy/k8s/k8s-manifest.prod.yaml:84-86](), [.deploy/k8s/k8s-manifest.stage.yaml:84-86](), [.deploy/k8s/k8s-manifest.cw.prod.yaml:30-33]()

### Resource requests and limits (DigitalOcean prod API)

```
requests:
  memory: 1536Mi
  cpu: 1000m
limits:
  memory: 2048Mi
```

CoreWeave manifests specify CPU and memory ranges differently, e.g. stage API: `cpu: 0.5–2`, `memory: 2Gi–8Gi`.

Sources: [.deploy/k8s/k8s-manifest.prod.yaml:107-112](), [.deploy/k8s/k8s-manifest.cw.stage.yaml:296-303]()

### Pod security context

All pods use:

```yaml
securityContext:
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  runAsNonRoot: true
  capabilities:
    drop: ['ALL']
seccompProfile:
  type: RuntimeDefault
```

Sources: [.deploy/k8s/k8s-manifest.prod.yaml:93-106]()

### Image registry by cloud provider

| Cloud | API image | Webapp image |
|---|---|---|
| DigitalOcean | `registry.digitalocean.com/ever/gauzy-api:latest` | `registry.digitalocean.com/ever/gauzy-webapp:latest` |
| CoreWeave | `ever-registry.tenant-acb888-ever.ord1.ingress.coreweave.cloud/ever-co/gauzy-api:latest` | same registry, `gauzy-webapp:latest` |
| Civo | `ghcr.io/ever-co/gauzy-api:latest` | `ghcr.io/ever-co/gauzy-webapp:latest` |

CoreWeave manifests require `imagePullSecrets` named `ever-registry-docker-registry-credentials`. DigitalOcean and Civo manifests do not (the CI step performs `doctl registry login` or uses already-cached credentials).

Sources: [.deploy/k8s/k8s-manifest.prod.yaml:105](), [.deploy/k8s/k8s-manifest.cw.stage.yaml:79](), [.deploy/k8s/k8s-manifest.civo.prod.yaml:53]()

### CoreWeave node affinity

CoreWeave manifests pin pods to a specific hardware configuration:

```yaml
nodeAffinity:
  requiredDuringSchedulingIgnoredDuringExecution:
    nodeSelectorTerms:
      - matchExpressions:
          - key: topology.kubernetes.io/region
            operator: In
            values: [ORD1]
          - key: node.coreweave.cloud/cpu
            operator: In
            values: [intel-xeon-v3]
```

Sources: [.deploy/k8s/k8s-manifest.cw.stage.yaml:43-54]()

### TLS secret management

TLS certificates are provisioned via `kubectl create secret tls` in the CI workflow rather than being embedded in manifests. Certificate data is stored as base64-encoded GitHub secrets (`INGRESS_WEBAPP_CERT`, `INGRESS_WEBAPP_CERT_KEY`, `INGRESS_API_CERT`, `INGRESS_API_CERT_KEY`).

Each Ingress references these secrets by name (e.g. `app.gauzy.co-tls`, `api.gauzy.co-tls`).

Sources: [.github/workflows/deploy-do-prod.yml:34-41]()

---

## 10.4 CI/CD Pipeline with GitHub Actions

### Workflow overview

**CI/CD workflow chain**

```mermaid
graph TD
    build_prod["Build and Publish Docker Images Prod\n(triggered on push to master or cw or civo)"]
    build_stage["Build and Publish Docker Images Stage\n(triggered on push to stage or cw or civo)"]
    build_demo["Build and Publish Docker Images Demo\n(triggered on push to develop or cw or civo)"]

    deploy_do_prod["deploy-do-prod.yml\nDeploy to DigitalOcean Prod\n(master branch)"]
    deploy_do_stage["deploy-do-stage.yml\nDeploy to DigitalOcean Stage\n(stage branch)"]
    deploy_do_demo["deploy-do-demo.yml\nDeploy to DigitalOcean Demo\n(develop branch)"]

    deploy_cw_prod["deploy-cw-prod.yml\nDeploy to CoreWeave Prod\n(cw branch)"]
    deploy_cw_stage["deploy-cw-stage.yml\nDeploy to CoreWeave Stage\n(cw branch)"]
    deploy_cw_demo["deploy-cw-demo.yml\nDeploy to CoreWeave Demo\n(cw branch)"]

    deploy_civo_prod["deploy-civo-prod.yml\nDeploy to Civo Prod\n(civo branch)"]
    deploy_civo_stage["deploy-civo-stage.yml\nDeploy to Civo Stage\n(civo branch)"]
    deploy_civo_demo["deploy-civo-demo.yml\nDeploy to Civo Demo\n(civo branch)"]

    build_prod -->|"workflow_run completed"| deploy_do_prod
    build_prod -->|"workflow_run completed"| deploy_cw_prod
    build_prod -->|"workflow_run completed"| deploy_civo_prod

    build_stage -->|"workflow_run completed"| deploy_do_stage
    build_stage -->|"workflow_run completed"| deploy_cw_stage
    build_stage -->|"workflow_run completed"| deploy_civo_stage

    build_demo -->|"workflow_run completed"| deploy_do_demo
    build_demo -->|"workflow_run completed"| deploy_cw_demo
    build_demo -->|"workflow_run completed"| deploy_civo_demo
```

Sources: [.github/workflows/deploy-do-prod.yml:1-10](), [.github/workflows/deploy-do-stage.yml:1-10](), [.github/workflows/deploy-do-demo.yml:1-10](), [.github/workflows/deploy-cw-prod.yml:1-10](), [.github/workflows/deploy-cw-stage.yml:1-10](), [.github/workflows/deploy-cw-demo.yml:1-10](), [.github/workflows/deploy-civo-prod.yml:1-10](), [.github/workflows/deploy-civo-stage.yml:1-10](), [.github/workflows/deploy-civo-demo.yml:1-10]()

All deployment workflows run on `ubicloud-standard-4` runners with a 300-minute timeout.

### Deployment workflow steps

Each workflow follows the same sequence of steps:

1. **Checkout** repository (`actions/checkout@v4`)
2. **Authenticate with cloud provider**
   - DigitalOcean: `digitalocean/action-doctl@v2`, `doctl registry login`, `doctl kubernetes cluster kubeconfig save`
   - CoreWeave/Civo: decode base64 kubeconfig secret into `~/.kube/config`
3. **Provision TLS secrets** via `kubectl create secret tls --dry-run=client ... | kubectl apply -f -`
4. **Write PostgreSQL CA certificate** from base64-encoded GitHub secret to `~/ca-certificate.crt`
5. **Apply Kubernetes manifests** using `envsubst < k8s-manifest.yaml | kubectl apply -f -`
6. **Restart pods** via `kubectl rollout restart deployment/<name>`

The restart step in step 6 is required because all environments use the `:latest` image tag — Kubernetes does not automatically re-pull when the tag does not change.

Sources: [.github/workflows/deploy-do-prod.yml:18-164](), [.github/workflows/deploy-do-stage.yml:18-165](), [.github/workflows/deploy-cw-stage.yml:18-160]()

### Environment secrets

All sensitive values (DB credentials, JWT secrets, storage keys, OAuth secrets, etc.) are stored as GitHub Actions secrets and passed to `envsubst` during the manifest application step. The Kubernetes manifest files contain `$VARIABLE_NAME` placeholder strings that `envsubst` replaces at deploy time.

---

## 10.5 Multi-Cloud Deployment Strategy

### Environment tiers and branches

| Git branch | Environment tier | Deployed to |
|---|---|---|
| `master` | prod | DigitalOcean, CoreWeave |
| `stage` | stage | DigitalOcean |
| `cw` | prod + stage + demo | CoreWeave |
| `civo` | prod + stage + demo | Civo |
| `develop` | demo | DigitalOcean |

The `CLOUD_PROVIDER` environment variable is set in each deployment workflow to indicate which provider is active: `DO`, `CW`, or `CIVO`. The application code can read this value for provider-specific behaviour (e.g. selecting the correct S3-compatible storage endpoint).

Sources: [.github/workflows/deploy-do-prod.yml:72](), [.github/workflows/deploy-cw-prod.yml:67](), [.github/workflows/deploy-civo-prod.yml:67]()

### Cross-provider storage

All three cloud environments share the same external storage providers:

| Variable group | Purpose |
|---|---|
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_BUCKET` | AWS S3 file storage |
| `WASABI_ACCESS_KEY_ID`, `WASABI_S3_BUCKET` | Wasabi S3-compatible storage |
| `DIGITALOCEAN_ACCESS_KEY_ID`, `DIGITALOCEAN_S3_BUCKET` | DigitalOcean Spaces |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY` | Cloudinary image CDN |

The active provider is selected via the `FILE_PROVIDER` environment variable in the API container.

### Database connectivity

- DigitalOcean environments: database runs in the same DigitalOcean region. The PostgreSQL CA certificate is passed via `DB_CA_CERT` for SSL verification.
- CoreWeave and Civo environments: the PostgreSQL instance is hosted externally (different provider). They use a public hostname (`DB_HOST_CW`, `DB_HOST_CIVO` secrets) instead of an internal cluster hostname.

Sources: [.github/workflows/deploy-cw-prod.yml:51-52](), [.github/workflows/deploy-civo-prod.yml:50-51]()

---

## 10.6 Desktop Application Distribution

The desktop applications (`apps/desktop`, `apps/desktop-timer`, `apps/server`) are distributed as native installers built with Electron Builder. This is described in detail in page [2.4](#2.4) (Desktop Application Build Process) and page [6.6](#6.6) (Desktop Auto-Update System).

Key points:

- Target formats: Linux (`deb`, `rpm`, `snap`, `AppImage`), macOS (`dmg`), Windows (`nsis`)
- Architectures: `x64` and `arm64`
- Auto-update uses `electron-updater`'s `autoUpdater`; release artifacts are published to GitHub Releases
- The `DesktopUpdater` class handles update checks and the `restart_and_update` IPC event triggers installation

The `CLOUD_PROVIDER` value set to `DO` in production API deployments and the corresponding `API_BASE_URL` (`https://api.gauzy.co`) are the defaults desktop apps connect to. Users can override the server URL in desktop settings, which is documented in page [6.4](#6.4).

---

## Infrastructure at a Glance

**Full deployment topology (production)**

```mermaid
graph TD
    subgraph "GitHub Actions CI/CD"
        build["Build and Publish\nDocker Images Prod"]
        deploy_do["deploy-do-prod.yml\nenvsubst + kubectl apply"]
        deploy_cw["deploy-cw-prod.yml\nenvsubst + kubectl apply"]
    end

    subgraph "DigitalOcean k8s (do-sfo2-k8s-gauzy)"
        do_api["Deployment: gauzy-prod-api\nreplicas: 4\ngauzy-api:latest\n:3000"]
        do_web["Deployment: gauzy-prod-webapp\nreplicas: 2\ngauzy-webapp:latest\n:4200"]
        do_ing_api["Ingress: gauzy-prod-api-ingress\napi.gauzy.co -> :3000"]
        do_ing_web["Ingress: gauzy-prod-web-ingress\napp.gauzy.co -> :4200"]
    end

    subgraph "CoreWeave k8s (ORD1)"
        cw_api["Deployment: gauzy-prod-api\nreplicas: 1\ngauzy-api:latest\n:3000"]
        cw_web["Deployment: gauzy-prod-webapp\nreplicas: 1\ngauzy-webapp:latest\n:4200"]
    end

    subgraph "External Services"
        pg["PostgreSQL\nDB_HOST / DB_URI"]
        redis["Redis\nREDIS_HOST / REDIS_URL"]
        s3["S3 / Wasabi / DO Spaces\nFILE_PROVIDER"]
    end

    build -->|"workflow_run"| deploy_do
    build -->|"workflow_run"| deploy_cw

    deploy_do --> do_api
    deploy_do --> do_web
    do_ing_api --> do_api
    do_ing_web --> do_web

    deploy_cw --> cw_api
    deploy_cw --> cw_web

    do_api --> pg
    do_api --> redis
    do_api --> s3
    cw_api --> pg
    cw_api --> redis
    cw_api --> s3
```

Sources: [.github/workflows/deploy-do-prod.yml:1-164](), [.github/workflows/deploy-cw-prod.yml:1-161](), [.deploy/k8s/k8s-manifest.prod.yaml:1-416](), [.deploy/k8s/k8s-manifest.cw.prod.yaml:1-400]()

---


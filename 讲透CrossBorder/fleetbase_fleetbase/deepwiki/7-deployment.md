<!-- source: DeepWiki mcp.deepwiki.com · repo fleetbase/fleetbase · page 7 Deployment · fetched 2026-11-17 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-binaries.yml](.github/workflows/build-binaries.yml)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create-release.yml](.github/workflows/create-release.yml)
- [.github/workflows/discord-announcement.yml](.github/workflows/discord-announcement.yml)
- [.github/workflows/publish-docker-images.yml](.github/workflows/publish-docker-images.yml)
- [builds/osx/build-osx.sh](builds/osx/build-osx.sh)
- [docker-bake.hcl](docker-bake.hcl)

</details>



## Purpose and Scope

This page provides an overview of Fleetbase's deployment architecture, deployment options, and the overall deployment process. It covers the foundational concepts and workflows used to deploy Fleetbase across different environments, from local development to production cloud infrastructure.

For detailed information about specific deployment methods, see:
- CI/CD automation and workflows: [CI/CD Pipelines](#7.1)
- Docker image building and multi-platform compilation: [Build System](#7.2)
- Local and containerized deployments: [Container Deployment](#7.3)
- AWS infrastructure and ECS deployment: [Cloud Deployment (AWS)](#7.4)
- Kubernetes deployment with Helm charts: [Kubernetes with Helm](#7.5)
- Database migrations and pre-deployment hooks: [Deployment Scripts](#7.6)

For local development environment setup, see [Development Environment](#3). For configuration management details, see [Configuration Management](#3.2).

## Deployment Architecture Overview

Fleetbase supports multiple deployment strategies, each tailored to different use cases. The system is designed as a containerized application with clear separation between services, making it portable across various infrastructure platforms.

### Deployment Topology

**Deployment Topology and Service Mapping**

```mermaid
graph TB
    subgraph "Source Control"
        MainBranch["main branch"]
        DeployBranches["deploy/* branches"]
        Tags["v* tags"]
    end
    
    subgraph "GitHub Actions Workflows"
        CIWorkflow[".github/workflows/ci.yml<br/>jobs: build"]
        CDWorkflow[".github/workflows/cd.yml<br/>jobs: setup, build_service, build_frontend"]
    end
    
    subgraph "Build Configuration"
        DockerBake["docker-bake.hcl"]
        AppDockerfile["docker/Dockerfile<br/>targets: app, scheduler, events, app-release"]
        ConsoleDockerfile["console/Dockerfile"]
        HttpdDockerfile["docker/httpd/Dockerfile"]
    end
    
    subgraph "Container Images"
        ECRImages["AWS ECR<br/>$REGISTRY:app-$VERSION<br/>$REGISTRY:scheduler-$VERSION<br/>$REGISTRY:events-$VERSION"]
        DockerHubImages["Docker Hub<br/>fleetbase/fleetbase-api:$VERSION<br/>fleetbase/fleetbase-console:$VERSION"]
    end
    
    subgraph "Deployment Targets"
        LocalCompose["docker-compose.yml<br/>services: application, scheduler,<br/>queue, console, httpd"]
        ECSFargate["AWS ECS Services<br/>$PROJECT-$STACK-api<br/>$PROJECT-$STACK-scheduler<br/>$PROJECT-$STACK-events"]
        K8sHelm["Kubernetes Deployments<br/>app, events, scheduler"]
    end
    
    MainBranch --> CIWorkflow
    DeployBranches --> CDWorkflow
    Tags --> DockerHubImages
    
    CIWorkflow --> DockerBake
    CDWorkflow --> DockerBake
    
    DockerBake --> AppDockerfile
    DockerBake --> ConsoleDockerfile
    DockerBake --> HttpdDockerfile
    
    AppDockerfile --> ECRImages
    AppDockerfile --> DockerHubImages
    ConsoleDockerfile --> DockerHubImages
    
    ECRImages --> ECSFargate
    DockerHubImages --> LocalCompose
    DockerHubImages --> K8sHelm
```

**Sources:** [.github/workflows/ci.yml:3-9](), [.github/workflows/cd.yml:3-5](), [docker-bake.hcl:1-84](), [docker-compose.yml:1-115]()

### Core Deployment Services

Fleetbase deployments consist of five primary services that work together:

| docker-compose.yml service | docker-bake.hcl target | Image | Command | Purpose |
|----------------------------|------------------------|-------|---------|---------|
| `application` | `app` | `fleetbase/fleetbase-api:latest` | FrankenPHP server | Main Laravel API with Octane |
| `scheduler` | `scheduler` | `fleetbase/fleetbase-api:latest` | `go-crond --verbose root:./crontab` | Cron job execution |
| `queue` | `events` | `fleetbase/fleetbase-api:latest` | `php artisan queue:work` | Background job processing |
| `console` | `fleetbase-console` | `fleetbase/fleetbase-console:latest` | nginx serve | Ember.js frontend static assets |
| `httpd` | `app-httpd` | Custom build | nginx | Reverse proxy to application service |

Additionally, each deployment requires supporting infrastructure services defined in [docker-compose.yml:1-115]():

| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| `database` | `mysql:8.0-oracle` | 3306 | Primary data store |
| `cache` | `redis:4-alpine` | internal | Cache and queue backend |
| `socket` | `socketcluster/socketcluster:v17.4.0` | 38000 | WebSocket real-time communication |

**Sources:** [docker-compose.yml:1-115](), [docker-bake.hcl:16-84](), [.github/workflows/cd.yml:76-134]()

## Deployment Workflows

### Branch-Based Deployment Strategy

Fleetbase uses a branch-based deployment strategy where different branches trigger different workflows defined in [.github/workflows/]().

**GitHub Actions Workflow Triggers and Outputs**

```mermaid
graph TB
    subgraph "GitHub Events"
        PushMain["push to main"]
        PushDeploy["push to deploy/*"]
        PushTag["push tag v*"]
        PullRequest["pull_request to main"]
    end
    
    subgraph ".github/workflows/ci.yml"
        CIBuild["job: build<br/>steps:<br/>- Checkout Code<br/>- Set up Docker Buildx<br/>- Prepare Composer Auth<br/>- Build and Release"]
    end
    
    subgraph ".github/workflows/cd.yml"
        CDSetup["job: setup<br/>outputs: environment<br/>steps:<br/>- Extract env from branch name"]
        CDBuildService["job: build_service<br/>steps:<br/>- Configure AWS<br/>- Login to ECR<br/>- docker/bake-action<br/>- Resolve ECS Targets<br/>- Deploy images"]
        CDBuildFrontend["job: build_frontend<br/>steps:<br/>- Get infra config<br/>- Install Node/pnpm<br/>- Build console<br/>- Deploy to S3"]
    end
    
    subgraph "Build Artifacts"
        BakeApp["docker-bake.hcl<br/>target: app<br/>tags: app-$VERSION, api-$VERSION"]
        BakeScheduler["docker-bake.hcl<br/>target: scheduler<br/>tags: scheduler-$VERSION"]
        BakeEvents["docker-bake.hcl<br/>target: events<br/>tags: events-$VERSION"]
        ConsoleS3["S3 Bucket<br/>$STATIC_DEPLOY_BUCKET or<br/>$PROJECT-$STACK-console"]
    end
    
    PushMain --> CIBuild
    PullRequest --> CIBuild
    PushTag --> CIBuild
    
    PushDeploy --> CDSetup
    CDSetup --> CDBuildService
    CDSetup --> CDBuildFrontend
    
    CIBuild --> BakeApp
    CIBuild --> BakeScheduler
    CIBuild --> BakeEvents
    
    CDBuildService --> BakeApp
    CDBuildService --> BakeScheduler
    CDBuildService --> BakeEvents
    
    CDBuildFrontend --> ConsoleS3
```

**Workflow Triggers:**

| Event | Workflow | Jobs | Deployment |
|-------|----------|------|------------|
| `push` to `main` | [.github/workflows/ci.yml:3-9]() | `build` | None (validation only) |
| `pull_request` to `main` | [.github/workflows/ci.yml:3-9]() | `build` | None (validation only) |
| `push` to `deploy/*` | [.github/workflows/cd.yml:3-5]() | `setup`, `build_service`, `build_frontend` | Deploys to ECS and S3 |
| `push` tag `v*` | [.github/workflows/ci.yml:6-7]() | `build` | Triggers release workflow |

**Sources:** [.github/workflows/ci.yml:1-38](), [.github/workflows/cd.yml:1-249]()

### CD Workflow Execution Flow

**CD Pipeline Step-by-Step Execution**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub"
    participant Setup as "job: setup"
    participant BuildSvc as "job: build_service"
    participant ECR as "AWS ECR"
    participant EcsTool as "ecs-tool"
    participant ECS as "ECS Services"
    participant BuildFE as "job: build_frontend"
    participant S3 as "S3 Bucket"
    
    Dev->>GitHub: git push deploy/production
    GitHub->>Setup: trigger cd.yml
    Setup->>Setup: Extract environment from branch name<br/>(sed 's|deploy/||')
    Setup-->>BuildSvc: output: environment
    Setup-->>BuildFE: output: environment
    
    BuildSvc->>BuildSvc: Set SHORT_COMMIT=$(echo $GITHUB_SHA | cut -c -8)
    BuildSvc->>BuildSvc: Set STACK=$(basename $GITHUB_REF)
    BuildSvc->>BuildSvc: Configure AWS Credentials<br/>(role: $PROJECT-$STACK-deployer)
    BuildSvc->>ECR: Login to ECR
    BuildSvc->>BuildSvc: docker/bake-action@v2<br/>files: docker-bake.hcl<br/>env: REGISTRY, VERSION, GITHUB_AUTH_KEY
    BuildSvc->>ECR: Push app-$VERSION, scheduler-$VERSION, events-$VERSION
    
    BuildSvc->>BuildSvc: Resolve ECS Targets<br/>detect NEW_CLUSTER or legacy
    BuildSvc->>BuildSvc: wget ecs-tool_1.9.6
    BuildSvc->>EcsTool: ./ecs-tool run ./deploy.sh
    EcsTool->>ECS: Run task with deploy.sh
    BuildSvc->>EcsTool: ./ecs-tool deploy -s $API_SERVICE -s $SCHEDULER_SERVICE -s $EVENTS_SERVICE
    EcsTool->>ECS: Update services with new images
    
    par Frontend Build
        BuildFE->>BuildFE: Configure AWS Credentials
        BuildFE->>BuildFE: wget ssm-parent<br/>./ssm-parent -n /actions/$PROJECT/$STACK/configuration
        BuildFE->>BuildFE: pnpm install & pnpm build --environment production
        BuildFE->>S3: ./s3deploy -source console/dist -bucket $DEPLOY_BUCKET
    end
```

**Key Steps in build_service job:**

1. **Environment Extraction** [.github/workflows/cd.yml:22-27](): Extracts environment from branch name using `sed 's|deploy/||'`
2. **Dynamic Variables** [.github/workflows/cd.yml:47-51](): Sets `SHORT_COMMIT` (first 8 chars of SHA) and `STACK` (branch name)
3. **AWS Authentication** [.github/workflows/cd.yml:53-58](): Assumes role `arn:aws:iam::$AWS_ACCOUNT_NUMBER:role/$PROJECT-$STACK-deployer`
4. **ECR Login** [.github/workflows/cd.yml:60-62](): Uses `aws-actions/amazon-ecr-login@v1`
5. **Docker Build** [.github/workflows/cd.yml:64-74](): Executes `docker/bake-action@v2` with `docker-bake.hcl`
6. **ECS Target Resolution** [.github/workflows/cd.yml:76-112](): Detects naming scheme by checking cluster existence
7. **Download ecs-tool** [.github/workflows/cd.yml:113-115](): Fetches `ecs-tool_1.9.6_linux_amd64.tar.gz`
8. **Pre-deployment** [.github/workflows/cd.yml:117-128](): Runs `./ecs-tool run ./deploy.sh` as one-off task
9. **Service Deployment** [.github/workflows/cd.yml:130-134](): Runs `./ecs-tool deploy -s $API_SERVICE -s $SCHEDULER_SERVICE -s $EVENTS_SERVICE`

**Key Steps in build_frontend job:**

1. **Configuration Retrieval** [.github/workflows/cd.yml:164-172](): Uses `ssm-parent` to fetch `/actions/$PROJECT/$STACK/configuration`
2. **Dependency Installation** [.github/workflows/cd.yml:179-226](): Sets up Node 18, pnpm 9.5.0, creates `.npmrc` with auth tokens
3. **Build** [.github/workflows/cd.yml:228-233](): Runs `pnpm build --environment production` in `console/` directory
4. **S3 Deployment** [.github/workflows/cd.yml:235-248](): Uses `s3deploy_2.11.0` to upload `console/dist` to S3 bucket

**Sources:** [.github/workflows/cd.yml:15-134](), [.github/workflows/cd.yml:136-248]()

## Deployment Options

### Local Development Deployment

The fastest way to get Fleetbase running is using the Docker-based local installation via [scripts/docker-install.sh:1-170]():

```bash
git clone git@github.com:fleetbase/fleetbase.git  
cd fleetbase && ./scripts/docker-install.sh
```

**Installation Script Execution Flow:**

| Step | Code Reference | Action |
|------|----------------|--------|
| 1. Host Prompt | [scripts/docker-install.sh:10-12]() | `read -rp "Enter host or IP address to bind to [localhost]:"` |
| 2. Environment Prompt | [scripts/docker-install.sh:17-26]() | Accepts `development` or `production`, sets `USE_HTTPS`, `APP_DEBUG`, `SC_SECURE` |
| 3. Project Root | [scripts/docker-install.sh:40-42]() | `SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"` |
| 4. Generate APP_KEY | [scripts/docker-install.sh:51]() | `APP_KEY="base64:$(openssl rand -base64 32 | tr -d '\n')"` |
| 5. Update Override | [scripts/docker-install.sh:63-96]() | Creates or updates `docker-compose.override.yml` with `APP_KEY`, `CONSOLE_HOST`, `ENVIRONMENT`, `APP_DEBUG` |
| 6. Write Config | [scripts/docker-install.sh:105-113]() | Writes `console/fleetbase.config.json` with `API_HOST`, `SOCKETCLUSTER_HOST`, `SOCKETCLUSTER_PORT`, `SOCKETCLUSTER_SECURE` |
| 7. Start Stack | [scripts/docker-install.sh:120]() | `docker compose up -d` |
| 8. Wait for DB | [scripts/docker-install.sh:137-157]() | Polls `docker inspect -f '{{.State.Health.Status}}'` until `healthy` or timeout (60s) |
| 9. Run Migrations | [scripts/docker-install.sh:164]() | `docker compose exec application bash -c "./deploy.sh"` |
| 10. Restart | [scripts/docker-install.sh:165]() | `docker compose up -d` |

After installation, services are accessible at:
- Console: `http://localhost:4200` (service: `console`)
- API: `http://localhost:8000` (service: `httpd` → `application`)
- SocketCluster: `ws://localhost:38000` (service: `socket`)

**Sources:** [scripts/docker-install.sh:1-170](), [README.md:96-110]()

### AWS ECS Deployment

Production deployments target AWS ECS Fargate with a complete managed infrastructure stack. The deployment includes:

- **Compute**: ECS Fargate cluster with three services (api, scheduler, events)
- **Database**: RDS MySQL 8.0 with Multi-AZ
- **Cache**: ElastiCache Redis
- **Storage**: S3 with CloudFront CDN for console distribution
- **Networking**: VPC, Application Load Balancer, security groups

Deployment is triggered automatically by pushing to `deploy/qa` or `deploy/production` branches. The CD workflow handles:
- Building and pushing Docker images to ECR
- Running database migrations via `deploy.sh`
- Updating ECS service task definitions
- Deploying frontend to S3

For detailed AWS deployment architecture and setup, see [Cloud Deployment (AWS)](#7.4).

**Sources:** [README.md:148-176](), [.github/workflows/cd.yml:15-119]()

### Kubernetes Deployment

Fleetbase can be deployed to Kubernetes clusters using Helm charts. This option provides flexibility for organizations with existing Kubernetes infrastructure or multi-cloud requirements.

The deployment uses the same container images published to Docker Hub but orchestrates them using Kubernetes primitives (Deployments, Services, Ingress, ConfigMaps, Secrets).

For detailed Kubernetes deployment instructions, see [Kubernetes with Helm](#7.5).

**Sources:** [README.md:69]()

## Docker Image Build System

### Build Targets and Matrix Strategy

The [docker-bake.hcl:1-84]() configuration defines multiple build targets using a matrix strategy for building service variants from the same Dockerfile.

**docker-bake.hcl Target Definitions**

```mermaid
graph TB
    subgraph "Build Groups"
        DefaultGroup["group 'default'<br/>targets: app, app-httpd"]
        ReleaseGroup["group 'release'<br/>targets: fleetbase-console, fleetbase-api"]
    end
    
    subgraph "Target: app (Matrix)"
        AppMatrix["target 'app'<br/>matrix: tgt = ['app', 'scheduler', 'events']"]
        AppVariant["Variant: app<br/>dockerfile: docker/Dockerfile<br/>target: app<br/>tags: app-$VERSION, api-$VERSION"]
        SchedulerVariant["Variant: scheduler<br/>dockerfile: docker/Dockerfile<br/>target: scheduler<br/>tags: scheduler-$VERSION"]
        EventsVariant["Variant: events<br/>dockerfile: docker/Dockerfile<br/>target: events<br/>tags: events-$VERSION"]
    end
    
    subgraph "Target: app-httpd"
        HttpdTarget["target 'app-httpd'<br/>dockerfile: docker/httpd/Dockerfile<br/>tags: app-httpd-$VERSION"]
    end
    
    subgraph "Target: fleetbase-console"
        ConsoleTarget["target 'fleetbase-console'<br/>context: ./console<br/>dockerfile: Dockerfile<br/>platforms: linux/amd64, linux/arm64<br/>tags: fleetbase-console:$VERSION"]
    end
    
    subgraph "Target: fleetbase-api"
        APITarget["target 'fleetbase-api'<br/>dockerfile: docker/Dockerfile<br/>target: app-release<br/>platforms: linux/amd64, linux/arm64<br/>tags: fleetbase-api:$VERSION"]
    end
    
    DefaultGroup --> AppMatrix
    DefaultGroup --> HttpdTarget
    ReleaseGroup --> ConsoleTarget
    ReleaseGroup --> APITarget
    
    AppMatrix --> AppVariant
    AppMatrix --> SchedulerVariant
    AppMatrix --> EventsVariant
```

**Matrix Strategy Implementation:**

The `app` target uses a matrix to build three variants from the same configuration [docker-bake.hcl:16-50]():

```hcl
target "app" {
  name = "app-${tgt}"
  matrix = {
    tgt = ["app", "scheduler", "events"]
  }
  target = tgt  // Sets Dockerfile build stage
  tags = notequal("", REGISTRY) ? concat(
    formatlist(GCP ? "${REGISTRY}/${tgt}:%s" : "${REGISTRY}:${tgt}-%s", compact(["latest", VERSION])),
    tgt == "app" ? formatlist(GCP ? "${REGISTRY}/api:%s" : "${REGISTRY}:api-%s", compact(["latest", VERSION])) : []
  ) : []
}
```

**Build Target Details:**

| Target | Dockerfile | Build Stage | Platforms | Tag Format (AWS) | Tag Format (GCP) |
|--------|-----------|-------------|-----------|------------------|------------------|
| `app` (matrix variant) | `docker/Dockerfile` | `app` | `linux/amd64` | `$REGISTRY:app-$VERSION`, `$REGISTRY:api-$VERSION` | `$REGISTRY/app:$VERSION`, `$REGISTRY/api:$VERSION` |
| `scheduler` (matrix variant) | `docker/Dockerfile` | `scheduler` | `linux/amd64` | `$REGISTRY:scheduler-$VERSION` | `$REGISTRY/scheduler:$VERSION` |
| `events` (matrix variant) | `docker/Dockerfile` | `events` | `linux/amd64` | `$REGISTRY:events-$VERSION` | `$REGISTRY/events:$VERSION` |
| `app-httpd` | `docker/httpd/Dockerfile` | (none) | `linux/amd64` | `$REGISTRY:app-httpd-$VERSION` | `$REGISTRY/app-httpd:$VERSION` |
| `fleetbase-console` | `console/Dockerfile` | (none) | `linux/amd64`, `linux/arm64` | `$REGISTRY/fleetbase-console:$VERSION` | `$REGISTRY/fleetbase-console:$VERSION` |
| `fleetbase-api` | `docker/Dockerfile` | `app-release` | `linux/amd64`, `linux/arm64` | `$REGISTRY/fleetbase-api:$VERSION` | `$REGISTRY/fleetbase-api:$VERSION` |

**Sources:** [docker-bake.hcl:1-84]()

### Binary Compilation (FrankenPHP)

Beyond container images, Fleetbase provides standalone binaries for Linux and macOS using FrankenPHP. These are compiled via GitHub Actions:

- **Linux Build**: Uses `builds/linux/build-linux.sh` on `ubuntu-latest` [.github/workflows/build-binaries.yml:17-37]().
- **macOS Build**: Uses `builds/osx/build-osx.sh` on `macos-latest`, targeting ARM64 [.github/workflows/build-binaries.yml:38-64]().

The macOS build process [builds/osx/build-osx.sh:1-135]() involves:
1. Setting up PHP 8.4 using `asdf` or `brew`.
2. Cloning FrankenPHP and patching its build scripts.
3. Injecting `libgeos` support into the static PHP CLI builder [builds/osx/build-osx.sh:130-134]().
4. Compiling a static binary that includes the PHP runtime and Fleetbase application.

**Sources:** [.github/workflows/build-binaries.yml:1-64](), [builds/osx/build-osx.sh:1-135]()

## Service Configuration in Docker Compose

### Local Docker Compose Services

The [docker-compose.yml:1-115]() defines the complete local stack with eight services:

**docker-compose.yml Service Dependency Graph**

```mermaid
graph TB
    subgraph "Frontend Layer"
        ConsoleSvc["service: console<br/>image: fleetbase/fleetbase-console:latest<br/>ports: 4200:4200<br/>volumes: ./console/fleetbase.config.json"]
    end
    
    subgraph "Reverse Proxy"
        HttpdSvc["service: httpd<br/>build: docker/httpd/Dockerfile<br/>ports: 8000:80<br/>depends_on: application"]
    end
    
    subgraph "Application Services"
        AppSvc["service: application<br/>image: fleetbase/fleetbase-api:latest<br/>volumes: ./api/.env<br/>depends_on: database, cache, queue"]
        QueueSvc["service: queue<br/>image: fleetbase/fleetbase-api:latest<br/>command: php artisan queue:work<br/>depends_on: database, cache<br/>healthcheck: php artisan queue:status"]
        SchedulerSvc["service: scheduler<br/>image: fleetbase/fleetbase-api:latest<br/>command: go-crond --verbose root:./crontab<br/>depends_on: database, cache"]
    end
    
    subgraph "Data Layer"
        DbSvc["service: database<br/>image: mysql:8.0-oracle<br/>ports: 3306:3306<br/>volumes: ./docker/database/<br/>healthcheck: mysqladmin ping"]
        CacheSvc["service: cache<br/>image: redis:4-alpine<br/>healthcheck: redis-cli ping"]
    end
    
    subgraph "Real-Time Layer"
        SocketSvc["service: socket<br/>image: socketcluster/socketcluster:v17.4.0<br/>platform: linux/amd64<br/>ports: 38000:8000<br/>env: SOCKETCLUSTER_WORKERS=10"]
    end
    
    ConsoleSvc -->|mount config| ConsoleSvc
    HttpdSvc --> AppSvc
    AppSvc --> DbSvc
    AppSvc --> CacheSvc
    AppSvc --> QueueSvc
    QueueSvc --> DbSvc
    QueueSvc --> CacheSvc
    SchedulerSvc --> DbSvc
    SchedulerSvc --> CacheSvc
```

**Service Specifications:**

| Service Name | Image | Command Override | Ports | Health Check | depends_on |
|--------------|-------|------------------|-------|--------------|------------|
| `cache` [docker-compose.yml:2-9]() | `redis:4-alpine` | (none) | (none) | `redis-cli ping` | (none) |
| `database` [docker-compose.yml:11-26]() | `mysql:8.0-oracle` | (none) | `3306:3306` | `mysqladmin ping -h localhost` | (none) |
| `socket` [docker-compose.yml:28-39]() | `socketcluster/socketcluster:v17.4.0` | (none) | `38000:8000` | (none) | (none) |
| `scheduler` [docker-compose.yml:41-54]() | `fleetbase/fleetbase-api:latest` | `go-crond --verbose root:./crontab` | (none) | (none) | `database`, `cache` |
| `queue` [docker-compose.yml:56-74]() | `fleetbase/fleetbase-api:latest` | `php artisan queue:work` | (none) | `php artisan queue:status` | `database`, `cache` |
| `console` [docker-compose.yml:76-81]() | `fleetbase/fleetbase-console:latest` | (none) | `4200:4200` | (none) | (none) |
| `application` [docker-compose.yml:83-106]() | `fleetbase/fleetbase-api:latest` | (none, uses FrankenPHP) | (none) | (none) | `database`, `cache`, `queue` |
| `httpd` [docker-compose.yml:108-115]() | Custom build from `docker/httpd/Dockerfile` | (none, nginx) | `8000:80` | (none) | `application` |

**Sources:** [docker-compose.yml:1-115]()

## Pre-Deployment Hooks

### The `deploy.sh` Script

Before each deployment, Fleetbase runs the `deploy.sh` script to perform database migrations and other setup tasks. This ensures the database schema is up-to-date before new application code runs.

**In ECS deployments** [.github/workflows/cd.yml:117-128]():
```bash
env "ECS_RUN.SERVICE=${API_SERVICE}" "ECS_RUN.LAUNCH_TYPE=FARGATE" \
  ./ecs-tool run -l "ecs-tool" \
    --image_tag '{container_name}-${{ env.VERSION }}' \
    --cluster "${CLUSTER}" \
    --task_definition "${TASK_DEF}" \
    --container_name "${CONTAINER_NAME}" \
    ./deploy.sh
```

**In local deployments** [scripts/docker-install.sh:164]():
```bash
docker compose exec application bash -c "./deploy.sh"
```

The script is executed as a one-off task before service updates to prevent running migrations on outdated code.

**Sources:** [.github/workflows/cd.yml:117-128](), [scripts/docker-install.sh:164]()

## Service Naming Conventions

### ECS Service Resolution

The CD workflow includes intelligent service name resolution in the "Resolve ECS Targets" step [.github/workflows/cd.yml:76-112]() to support both legacy and modern naming schemes.

**Detection Logic:**

```bash
# Detect naming scheme by checking if new cluster exists
NEW_CLUSTER="${PROJECT}-${STACK}-cluster"
if aws ecs describe-clusters --region "${AWS_REGION}" --clusters "${NEW_CLUSTER}" \
    --query "clusters[?status=='ACTIVE'].clusterArn" --output text 2>/dev/null | grep -q .; then
  # New scheme: use cluster suffix and service prefixes
  CLUSTER="${NEW_CLUSTER}"
  SERVICE_PREFIX="${PROJECT}-${STACK}-"
  SERVICE_BASE="api"
else
  # Legacy scheme: no suffixes/prefixes
  CLUSTER="${PROJECT}-${STACK}"
  SERVICE_PREFIX=""
  SERVICE_BASE="app"
fi
```

**Sources:** [.github/workflows/cd.yml:76-112]()

## Next Steps

For specific deployment scenarios, refer to the following pages:

- **Automated Deployments**: See [CI/CD Pipelines](#7.1) for GitHub Actions workflows
- **Building Images**: See [Build System](#7.2) for Docker build configuration and binary compilation
- **Local Setup**: See [Container Deployment](#7.3) for Docker Compose details
- **AWS Production**: See [Cloud Deployment (AWS)](#7.4) for ECS, RDS, and infrastructure setup
- **Kubernetes**: See [Kubernetes with Helm](#7.5) for Helm chart deployment
- **Migrations**: See [Deployment Scripts](#7.6) for pre-deployment hooks and database migrations

---


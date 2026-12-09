<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 13 Self-Hosting & Deployment · fetched 2026-11-28 -->

# Self-Hosting & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPER_README.md](DEVELOPER_README.md)
- [README.md](README.md)
- [bifrost/app/blog/blogs/sam-2/metadata.json](bifrost/app/blog/blogs/sam-2/metadata.json)
- [bifrost/app/blog/blogs/sam-2/src.mdx](bifrost/app/blog/blogs/sam-2/src.mdx)
- [bifrost/app/blog/blogs/self-hosting-journey/src.mdx](bifrost/app/blog/blogs/self-hosting-journey/src.mdx)
- [bifrost/app/blog/blogs/self-hosting-launch/metadata.json](bifrost/app/blog/blogs/self-hosting-launch/metadata.json)
- [bifrost/app/blog/blogs/self-hosting-launch/src.mdx](bifrost/app/blog/blogs/self-hosting-launch/src.mdx)
- [bifrost/public/static/blog/sam-2-cover.webp](bifrost/public/static/blog/sam-2-cover.webp)
- [bifrost/public/static/blog/sam-vs-sam-2.webp](bifrost/public/static/blog/sam-vs-sam-2.webp)
- [bifrost/public/static/blog/self-hosting-launch/self-hosting.webp](bifrost/public/static/blog/self-hosting-launch/self-hosting.webp)
- [bifrost/public/static/blog/self-hosting-launch/thumbanail.webp](bifrost/public/static/blog/self-hosting-launch/thumbanail.webp)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/helicone-compose.sh](docker/helicone-compose.sh)
- [docs/getting-started/self-host/cloud.mdx](docs/getting-started/self-host/cloud.mdx)
- [docs/getting-started/self-host/docker.mdx](docs/getting-started/self-host/docker.mdx)
- [docs/getting-started/self-host/kubernetes.mdx](docs/getting-started/self-host/kubernetes.mdx)

</details>



This document covers the deployment and self-hosting options for Helicone, including Docker Compose setup, Kubernetes deployment, and cloud infrastructure configuration. It provides technical guidance for running Helicone within your own infrastructure while maintaining all core observability features.

For information about integrating applications with Helicone services, see [Gateway Integration](#12). For development and testing workflows, see [Development & Testing](#14).

## Deployment Options Overview

Helicone supports multiple deployment strategies depending on your infrastructure requirements and scale:

- **Docker Compose**: Simplified single-node deployment for development and small-scale production
- **Kubernetes**: Enterprise-scale deployment with Helm charts for horizontal scaling
- **Cloud**: Single-node cloud deployment on AWS, GCP, or other providers

## Docker Compose Deployment

### Quick Start

The simplest way to deploy Helicone is using the provided Docker Compose configuration:

```bash
git clone https://github.com/Helicone/helicone.git
cd helicone/docker
cp .env.example .env
./helicone-compose.sh helicone up
```

This launches the complete Helicone stack at `localhost:3000` with all core services.

Sources: [README.md:88-107](), [docker/helicone-compose.sh:1-138]()

### Service Architecture

```mermaid
graph TB
    subgraph "Infrastructure Services"
        db["db<br/>(PostgreSQL)"]
        clickhouse["clickhouse<br/>(ClickHouse)"]
        minio["minio<br/>(MinIO S3)"]
        mailhog["mailhog<br/>(SMTP)"]
        migrations["migrations<br/>(Flyway + CH)"]
    end
    
    subgraph "Core Services"
        jawn["jawn<br/>(Express API)"]
        web["web<br/>(Next.js)"]
    end
    
    subgraph "Worker Services"
        worker_openai["worker-openai-proxy<br/>(Port 8787)"]
        worker_api["worker-helicone-api<br/>(Port 8788)"]
        worker_gateway["worker-gateway-api<br/>(Port 8789)"]
        worker_anthropic["worker-anthropic-proxy<br/>(Port 8790)"]
        worker_generate["worker-generate-api<br/>(Port 8791)"]
    end
    
    web --> jawn
    jawn --> db
    jawn --> clickhouse
    jawn --> minio
    workers --> jawn
    migrations --> db
    migrations --> clickhouse
```

The Docker Compose configuration defines services using profiles to control which components are deployed:

- **Default profile**: Infrastructure services only (`db`, `clickhouse`, `minio`, `mailhog`, `migrations`)
- **include-helicone**: Adds core services (`jawn`, `web`)
- **dev**: Development versions with hot reload (`jawn-dev`, `web-dev`)
- **workers**: Worker proxy services
- **kafka**: Message queue infrastructure (`zookeeper`, `kafka`)

Sources: [docker/docker-compose.yml:1-439]()

### Profile Management

The `helicone-compose.sh` script simplifies profile management:

```bash
# Infrastructure only
./helicone-compose.sh infra up

# Full Helicone stack
./helicone-compose.sh helicone up

# Development mode with hot reload
./helicone-compose.sh dev up

# All services including workers
./helicone-compose.sh all up
```

Sources: [docker/helicone-compose.sh:49-76]()

### Core Service Configuration

#### Jawn Service
The `jawn` service runs the Express.js backend API on port 8585:

```mermaid
graph LR
    jawn_container["jawn<br/>(helicone-jawn)"] --> jawn_port["8585"]
    jawn_container --> db_conn["postgres://db:5432"]
    jawn_container --> ch_conn["http://clickhouse:8123"]
    jawn_container --> s3_conn["http://minio:9000"]
```

Key environment variables:
- `PORT`: 8585
- `SUPABASE_DATABASE_URL`: PostgreSQL connection
- `CLICKHOUSE_CREDS`: ClickHouse configuration JSON
- `S3_ENDPOINT`: MinIO endpoint for object storage

Sources: [docker/docker-compose.yml:109-144]()

#### Web Service
The `web` service runs the Next.js frontend on port 3000:

Environment configuration includes:
- `NEXT_PUBLIC_HELICONE_JAWN_SERVICE`: Backend API URL
- `NEXT_PUBLIC_BETTER_AUTH`: Authentication mode
- `DATABASE_URL`: Direct PostgreSQL access
- `CLICKHOUSE_HOST`: ClickHouse connection

Sources: [docker/docker-compose.yml:145-175]()

### Development Mode

Development mode provides hot reload capabilities:

```bash
./helicone-compose.sh dev up
```

This runs:
- `jawn-dev`: Express server with `yarn dev` and volume mounting
- `web-dev`: Next.js with `yarn dev:local -p 3000` and volume mounting

Development containers mount source directories for real-time code changes:
- `/app/valhalla` and `/app/shared` for `jawn-dev`
- `/app/web` for `web-dev`

Sources: [docker/docker-compose.yml:180-253](), [DEVELOPER_README.md:1-29]()

### Database Migrations

The `migrations` service handles database schema setup:

```mermaid
graph TB
    migrations["migrations"] --> postgres_mig["Flyway PostgreSQL<br/>Migration"]
    migrations --> clickhouse_mig["ClickHouse<br/>Migration"]
    
    postgres_mig --> flyway_url["jdbc:postgresql://db:5432/helicone_test"]
    clickhouse_mig --> ch_endpoint["http://clickhouse:8123"]
```

Migration volumes:
- `/app/supabase`: PostgreSQL migration files
- `/app/clickhouse`: ClickHouse migration files

Sources: [docker/docker-compose.yml:85-104]()

## Worker Services

Worker services handle LLM proxy functionality and are deployed with the `workers` profile:

### Worker Types

```mermaid
graph TB
    subgraph "Proxy Workers"
        openai["worker-openai-proxy<br/>Port 8787<br/>WORKER_TYPE=OPENAI_PROXY"]
        anthropic["worker-anthropic-proxy<br/>Port 8790<br/>WORKER_TYPE=ANTHROPIC_PROXY"]
        gateway["worker-gateway-api<br/>Port 8789<br/>WORKER_TYPE=GATEWAY_API"]
    end
    
    subgraph "API Workers"
        helicone_api["worker-helicone-api<br/>Port 8788<br/>WORKER_TYPE=HELICONE_API"]
        generate_api["worker-generate-api<br/>Port 8791<br/>WORKER_TYPE=GENERATE_API"]
    end
    
    subgraph "Backend Services"
        jawn_backend["jawn:8585"]
        clickhouse_db["clickhouse:8123"]
        minio_storage["minio:9000"]
    end
    
    openai --> jawn_backend
    anthropic --> jawn_backend
    gateway --> jawn_backend
    helicone_api --> jawn_backend
    generate_api --> jawn_backend
    
    openai --> clickhouse_db
    openai --> minio_storage
```

Each worker service shares common configuration:
- `CLICKHOUSE_HOST`: http://clickhouse:8123
- `VALHALLA_URL`: http://jawn:8585
- `S3_ENDPOINT`: http://minio:9000
- `S3_ACCESS_KEY` and `S3_SECRET_KEY`: MinIO credentials

Sources: [docker/docker-compose.yml:258-389]()

## Production Deployment

### Cloud Infrastructure

For single-node cloud deployment, recommended specifications:
- **CPU**: 8 vCPUs
- **Memory**: 32 GB RAM  
- **Storage**: 250 GB disk space
- **Instance types**: AWS m5.2xlarge or equivalent

Sources: [docs/getting-started/self-host/cloud.mdx:10-19]()

### Environment Configuration

Production deployments require proper environment configuration in `.env`:

```bash
cp .env.example .env
# Edit .env with production values
```

Key production settings:
- `VERCEL_ENV`: production
- `BETTER_AUTH_SECRET`: Secure random key
- `JAWN_PORT`: External port mapping
- `JAWN_PUBLIC_URL`: Public URL for web service communication

Sources: [docker/docker-compose.yml:141-173]()

### SSL and Load Balancing

Production deployments should include:
1. Load balancer configuration for HTTPS termination
2. Custom domain setup
3. SMTP server configuration for email notifications
4. Persistent volume configuration for data storage

Sources: [docs/getting-started/self-host/cloud.mdx:95-111]()

## Kubernetes Deployment

### Helm Chart Structure

Helicone provides Helm charts for Kubernetes deployment with multiple components:

```mermaid
graph TB
    subgraph "Helm Charts"
        core["helicone-core<br/>(web, jawn, worker)"]
        infra["helicone-infrastructure<br/>(PostgreSQL, Redis, ClickHouse)"]
        monitoring["helicone-monitoring<br/>(Grafana, Prometheus)"]
        argocd["helicone-argocd<br/>(GitOps)"]
    end
    
    subgraph "Infrastructure"
        postgres["PostgreSQL"]
        clickhouse_k8s["ClickHouse"]
        redis["Redis"]
        s3["S3/MinIO"]
    end
    
    core --> infra
    infra --> postgres
    infra --> clickhouse_k8s
    infra --> redis
    monitoring --> core
    argocd --> core
```

### Deployment Commands

Using Helm Compose (recommended):
```bash
helm compose up
```

Manual installation:
```bash
# Install dependencies
helm dependency build

# Install charts
helm upgrade --install helicone-core ./helicone-core -f values.yaml
helm upgrade --install helicone-infrastructure ./helicone-infrastructure -f values.yaml
helm upgrade --install helicone-monitoring ./helicone-monitoring -f values.yaml
helm upgrade --install helicone-argocd ./helicone-argocd -f values.yaml
```

Sources: [docs/getting-started/self-host/kubernetes.mdx:34-85]()

### Configuration Management

Kubernetes deployment uses:
- `values.example.yaml`: Configuration template
- `secrets.example.yaml`: Secret template
- `helm-compose.yaml`: Multi-chart orchestration

For Aurora database integration:
```bash
cd terraform/aurora
terraform init
terraform validate
terraform apply
```

After Aurora setup, disable PostgreSQL in Helm values to use the managed database.

Sources: [docs/getting-started/self-host/kubernetes.mdx:178-208]()

## Message Queue Infrastructure

### Kafka Setup

Optional Kafka infrastructure for high-throughput deployments:

```mermaid
graph TB
    subgraph "Kafka Infrastructure"
        zookeeper["zookeeper<br/>Port 2181"]
        kafka["kafka<br/>Ports 9092, 29092"]
    end
    
    subgraph "Kafka Configuration"
        internal["INTERNAL://kafka:19092"]
        external["EXTERNAL://127.0.0.1:9092"]
        docker_net["DOCKER://host.docker.internal:29092"]
    end
    
    kafka --> zookeeper
    kafka --> internal
    kafka --> external
    kafka --> docker_net
```

Deploy with:
```bash
./helicone-compose.sh kafka up
```

Kafka configuration includes:
- Replication factor: 1 (single broker)
- Transaction state log replication: 1
- JMX monitoring on port 9999

Sources: [docker/docker-compose.yml:394-431]()

## Configuration Reference

### Required Environment Variables

| Variable | Service | Purpose |
|----------|---------|---------|
| `SUPABASE_DATABASE_URL` | jawn | PostgreSQL connection |
| `CLICKHOUSE_CREDS` | jawn | ClickHouse configuration JSON |
| `S3_ENDPOINT` | jawn, workers | Object storage endpoint |
| `BETTER_AUTH_SECRET` | jawn, web | Authentication secret |
| `NEXT_PUBLIC_HELICONE_JAWN_SERVICE` | web | Backend API URL |

### Storage Configuration

#### PostgreSQL
- Database: `helicone_test`
- User: `postgres`
- Password: `testpassword`
- Port: 54388 (external), 5432 (internal)

#### ClickHouse
- HTTP Port: 18123 (external), 8123 (internal)
- Native Port: 19000 (external), 9000 (internal)
- User: `default`

#### MinIO
- API Port: 9000
- Console Port: 9001
- Credentials: `minioadmin/minioadmin`
- Bucket: `request-response-storage`

Sources: [docker/docker-compose.yml:8-77]()

## Troubleshooting

### Health Checks

All services include health check configurations:
- PostgreSQL: `pg_isready -U postgres`
- ClickHouse: `wget --spider http://localhost:8123/ping`
- MinIO: `curl -f http://localhost:9000/minio/health/live`

### Service Dependencies

Services start in dependency order:
1. Infrastructure services (db, clickhouse, minio)
2. Migrations
3. Core services (jawn, web)
4. Worker services

### Log Access

View service logs:
```bash
./helicone-compose.sh helicone logs [service-name]
```

### Port Conflicts

Default ports used:
- 3000: Web frontend
- 8585: Jawn API
- 54388: PostgreSQL
- 18123: ClickHouse HTTP
- 9000: MinIO API
- 8787-8791: Worker services

Sources: [docker/helicone-compose.sh:42-44]()

---


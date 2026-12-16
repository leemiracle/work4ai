<!-- source: DeepWiki mcp.deepwiki.com · repo dingdangdog/cashbook · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [.github/workflows/release-docker.yaml](.github/workflows/release-docker.yaml)
- [.github/workflows/release-mysql-docker.yaml](.github/workflows/release-mysql-docker.yaml)
- [.github/workflows/release-pgsql-docker.yaml](.github/workflows/release-pgsql-docker.yaml)
- [.github/workflows/release-sqlite-docker.yaml](.github/workflows/release-sqlite-docker.yaml)
- [.github/workflows/release-sqlserver-docker.yaml](.github/workflows/release-sqlserver-docker.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/manifest.json](public/manifest.json)

</details>



This document provides instructions for deploying the Cashbook personal finance management application using Docker. It covers system requirements, configuration options, database variants, and basic deployment procedures.

For information about the application's features and functionality, see [Core Features](#4). For administrative tasks and system management, see [Administration](#5). For development setup, see [Development Setup](#7.1).

## Prerequisites

Cashbook requires Docker and Docker Compose for deployment. The system supports multiple database backends and provides pre-built images for different architectures.

**System Requirements:**
- Docker Engine 20.10 or later
- Docker Compose 2.0 or later
- 512MB RAM minimum (1GB recommended)
- 1GB storage space

**Supported Platforms:**
- Linux (amd64, arm64)
- macOS (Intel, Apple Silicon)
- Windows (WSL2 recommended)

## Deployment Architecture

The following diagram shows the containerized deployment structure:

```mermaid
graph TB
    subgraph "Docker Environment"
        subgraph "Application Container"
            APP["Cashbook Application<br/>Port 9090<br/>dingdangdog/cashbook"]
            NUXT["Nuxt.js Server<br/>API + SSR"]
            PRISMA["Prisma ORM<br/>Database Client"]
            DATA["Data Volume<br/>/app/data"]
        end
        
        subgraph "Database Container"
            DB["PostgreSQL Database<br/>Port 5432<br/>postgres:17.4-alpine3.21"]
            DBDATA["Database Volume<br/>/var/lib/postgresql/data"]
        end
        
        subgraph "Host System"
            HOST_DATA["./data<br/>Host Directory"]
            HOST_DB["./db<br/>Host Directory"]
        end
    end
    
    APP --> DB
    NUXT --> PRISMA
    PRISMA --> APP
    DATA --> HOST_DATA
    DBDATA --> HOST_DB
    
    CLIENT["Web Browser<br/>http://localhost:9090"] --> APP
```

Sources: [docker/docker-compose.yaml:1-36](), [Dockerfile:1-57]()

## Quick Start with Docker Compose

The fastest way to deploy Cashbook is using the provided Docker Compose configuration.

### 1. Download Configuration

Create a new directory and download the Docker Compose file:

```bash
mkdir cashbook
cd cashbook
curl -O https://raw.githubusercontent.com/dingdangdog/cashbook/main/docker/docker-compose.yaml
```

### 2. Configure Environment

Edit the `docker-compose.yaml` file to customize your deployment. Key settings to modify:

| Setting | Location | Default | Description |
|---------|----------|---------|-------------|
| Database Password | `db.environment.POSTGRES_PASSWORD` | `postgres` | PostgreSQL password |
| Admin Username | `main.environment.NUXT_ADMIN_USERNAME` | `admin` | Backend admin username |
| Admin Password | `main.environment.NUXT_ADMIN_PASSWORD` | `fb35e...` | Backend admin password (encrypted) |
| Auth Secret | `main.environment.NUXT_AUTH_SECRET` | `auth_secret` | JWT signing secret |
| Application Port | `main.ports` | `9090:9090` | Host port mapping |

### 3. Deploy Application

Start the services using Docker Compose:

```bash
docker-compose up -d
```

### 4. Verify Deployment

Check that both containers are running:

```bash
docker-compose ps
```

Access the application at `http://localhost:9090` and the admin interface at `http://localhost:9090/admin`.

Sources: [docker/docker-compose.yaml:1-36]()

## Database Variants

Cashbook supports multiple database backends through different Docker image tags:

```mermaid
graph LR
    subgraph "Docker Hub Repository"
        REPO["dingdangdog/cashbook"]
    end
    
    subgraph "Database Variants"
        PGSQL["PostgreSQL<br/>latest, latest-pgsql<br/>4.2.0, 4.2.0-pgsql"]
        MYSQL["MySQL<br/>latest-mysql<br/>4.2.0-mysql"]
        SQLITE["SQLite<br/>latest-sqlite<br/>4.2.0-sqlite"]
        SQLSERVER["SQL Server<br/>latest-sqlserver<br/>4.2.0-sqlserver"]
    end
    
    subgraph "Architecture Support"
        AMD64["x86_64<br/>Standard Tags"]
        ARM64["ARM64<br/>-arm64 Suffix"]
    end
    
    REPO --> PGSQL
    REPO --> MYSQL
    REPO --> SQLITE
    REPO --> SQLSERVER
    
    PGSQL --> AMD64
    PGSQL --> ARM64
    MYSQL --> AMD64
    MYSQL --> ARM64
```

### Version Matrix

| Database | x86_64 Latest | ARM64 Latest | x86_64 Versioned | ARM64 Versioned |
|----------|---------------|--------------|------------------|-----------------|
| PostgreSQL (default) | `latest` | `latest-arm64` | `4.2.0` | `4.2.0-arm64` |
| PostgreSQL (explicit) | `latest-pgsql` | `latest-arm64-pgsql` | `4.2.0-pgsql` | `4.2.0-arm64-pgsql` |
| MySQL | `latest-mysql` | `latest-arm64-mysql` | `4.2.0-mysql` | `4.2.0-arm64-mysql` |
| SQLite | `latest-sqlite` | `latest-arm64-sqlite` | `4.2.0-sqlite` | `4.2.0-arm64-sqlite` |
| SQL Server | `latest-sqlserver` | `latest-arm64-sqlserver` | `4.2.0-sqlserver` | `4.2.0-arm64-sqlserver` |

Sources: [README.md:41-53](), [.github/workflows/release-docker.yaml:1-44](), [.github/workflows/release-mysql-docker.yaml:1-47]()

## Manual Docker Deployment

For custom deployments without Docker Compose, use the following approach:

### 1. Create Network

```bash
docker network create cashbook-network
```

### 2. Start Database

```bash
docker run -d \
  --name cashbook-db \
  --network cashbook-network \
  -e POSTGRES_PASSWORD=your-password \
  -e POSTGRES_DB=cashbook \
  -v ./db:/var/lib/postgresql/data \
  postgres:17.4-alpine3.21
```

### 3. Start Application

```bash
docker run -d \
  --name cashbook-app \
  --network cashbook-network \
  -p 9090:9090 \
  -v ./data:/app/data \
  -e DATABASE_URL="postgresql://postgres:your-password@cashbook-db:5432/cashbook?schema=public" \
  -e NUXT_ADMIN_USERNAME="admin" \
  -e NUXT_ADMIN_PASSWORD="fb35e9343a1c095ce1c1d1eb6973dc570953159441c3ee315ecfefb6ed05f4cc" \
  -e NUXT_AUTH_SECRET="your-auth-secret" \
  dingdangdog/cashbook:latest
```

Sources: [Dockerfile:38-50]()

## Environment Configuration

The following environment variables control application behavior:

### Application Settings

```mermaid
graph TD
    subgraph "Environment Variables"
        APP_VERSION["NUXT_APP_VERSION<br/>Application version string"]
        DATA_PATH["NUXT_DATA_PATH<br/>Data storage directory<br/>Default: /app/data"]
        PORT_VAR["PORT<br/>Application port<br/>Default: 9090"]
    end
    
    subgraph "Authentication"
        AUTH_SECRET["NUXT_AUTH_SECRET<br/>JWT signing key<br/>Required for security"]
        ADMIN_USER["NUXT_ADMIN_USERNAME<br/>Admin login username"]
        ADMIN_PASS["NUXT_ADMIN_PASSWORD<br/>Admin password (SHA256)"]
    end
    
    subgraph "Database"
        DB_URL["DATABASE_URL<br/>Database connection string<br/>Prisma format"]
        DB_PROVIDER["DATEBASE_PROVIDER<br/>Database type<br/>postgresql, mysql, etc."]
    end
```

### Configuration Examples

**PostgreSQL (Default):**
```bash
DATABASE_URL="postgresql://postgres:password@localhost:5432/cashbook?schema=public"
DATEBASE_PROVIDER="postgresql"
```

**MySQL:**
```bash
DATABASE_URL="mysql://user:password@localhost:3306/cashbook"
DATEBASE_PROVIDER="mysql"
```

**SQLite:**
```bash
DATABASE_URL="file:./data/cashbook.db"
DATEBASE_PROVIDER="sqlite"
```

Sources: [.env:1-11](), [Dockerfile:38-50]()

## Security Configuration

### Admin Password Generation

The admin password must be SHA256 encrypted. To generate a password hash:

1. Visit `http://your-domain/admin/GetPassword` after deployment
2. Enter your desired password to get the encrypted hash
3. Update the `NUXT_ADMIN_PASSWORD` environment variable

**Default Credentials:**
- Username: `admin`
- Password: `admin123456` (hash: `fb35e93...`)

### Authentication Secret

The `NUXT_AUTH_SECRET` is used for JWT token signing. Generate a secure random string:

```bash
openssl rand -hex 32
```

**Important:** Change all default passwords and secrets before production deployment.

Sources: [Dockerfile:43-47](), [docker/docker-compose.yaml:16-18]()

## Data Persistence

Cashbook stores data in two locations that should be persisted:

### Application Data Volume

- **Container Path:** `/app/data`
- **Contents:** Receipt images, uploaded files
- **Environment Variable:** `NUXT_DATA_PATH`

### Database Volume

- **Container Path:** `/var/lib/postgresql/data` (PostgreSQL)
- **Contents:** All application data, user accounts, transactions

**Volume Mapping Example:**
```yaml
volumes:
  - ./data:/app/data          # Application files
  - ./db:/var/lib/postgresql/data  # Database files
```

Sources: [docker/docker-compose.yaml:10-11](), [docker/docker-compose.yaml:29-30](), [Dockerfile:51]()

## Verification and Next Steps

### Health Check

After deployment, verify the system is working:

1. **Application Health:** `curl http://localhost:9090`
2. **Admin Access:** Navigate to `http://localhost:9090/admin`
3. **User Registration:** Create a user account at `http://localhost:9090`
4. **Database Connection:** Check logs for Prisma connection messages

### Container Logs

Monitor application logs:
```bash
docker-compose logs -f main  # Application logs
docker-compose logs -f db    # Database logs
```

### Next Steps

Once Cashbook is running:

- Configure user registration settings in admin panel
- Set up data import from financial platforms (see [Data Import and Export](#4.2))
- Explore analytics and reporting features (see [Analytics and Reporting](#4.3))
- Configure backup procedures (see [Backup and Restore](#5.2))

Sources: [README.md:19-22](), [public/manifest.json:1-35]()

---


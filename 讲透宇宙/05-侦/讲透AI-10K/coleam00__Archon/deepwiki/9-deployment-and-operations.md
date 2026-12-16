<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 9 Deployment and Operations · fetched 2026-11-19 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.user.example](Dockerfile.user.example)
- [deploy/.env.example](deploy/.env.example)
- [deploy/Dockerfile.user.example](deploy/Dockerfile.user.example)
- [deploy/cloud-init.yml](deploy/cloud-init.yml)
- [deploy/docker-compose.override.example.yml](deploy/docker-compose.override.example.yml)
- [deploy/docker-compose.yml](deploy/docker-compose.yml)
- [docker-compose.override.example.yml](docker-compose.override.example.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [packages/docs-web/src/content/docs/deployment/docker.md](packages/docs-web/src/content/docs/deployment/docker.md)
- [scripts/docker-entrypoint.test.ts](scripts/docker-entrypoint.test.ts)

</details>



Archon provides flexible deployment options ranging from single-binary local execution to multi-container cloud deployments with automatic HTTPS, secure authentication, and non-root execution boundaries. This page serves as a high-level overview of the deployment ecosystem, linking to specialized child pages for technical implementation details.

## Deployment Ecosystem Overview

Archon can be operated in three primary modes depending on the environment and use case:

| Mode | Target Environment | Database | Key Components |
| :--- | :--- | :--- | :--- |
| **Local Binary** | Developer Workstation | SQLite | Single `archon` binary compiled via `bun build --compile` |
| **Docker (Local)** | Workstation / Home Lab | SQLite / Postgres | `docker-compose.yml` (default profile) [docker-compose.yml:39-64]() |
| **Cloud / VPS** | Production Server | PostgreSQL | Docker Compose, Caddy (HTTPS), Auth Service [docker-compose.yml:69-128]() |

### 9.1. Docker and Cloud Deployment
For production-grade hosting, Archon utilizes a multi-container architecture managed by Docker Compose. The deployment is orchestrated via profiles in `docker-compose.yml`:
- `with-db`: Launches a PostgreSQL 17 container bound to `remote_coding_agent` [docker-compose.yml:69-89]().
- `cloud`: Provisions a Caddy reverse proxy for automatic Let's Encrypt TLS and HTTP/3 QUIC [docker-compose.yml:94-111]().
- `auth`: Enables the standalone authentication gateway [docker-compose.yml:119-128]().

A `cloud-init.yml` script is provided in `deploy/` to automate the setup of a fresh Ubuntu/Debian VPS, including Docker installation, UFW firewall rules, swapfile allocation, and repository cloning [deploy/cloud-init.yml:35-88]().

For details, see [Docker and Cloud Deployment](#9.1).

### 9.2. Auth Service
When exposed to the public internet, the Web UI and API routes can be protected by a dedicated `auth-service` sidecar. This service handles form-based login and cookie signing using HMAC secrets. It integrates with Caddy's `forward_auth` directive to intercept incoming requests and verify session tokens before they reach the main Archon HTTP server [docker-compose.yml:119-128]().

For details, see [Auth Service](#9.2).

### 9.3. Binary Distribution and Release
Archon is distributed as a standalone, zero-dependency binary for macOS, Linux, and Windows. These binaries are compiled using Bun's compilation target (`bun build --compile`). The distribution includes automated shell scripts for Unix (`install.sh`) and PowerShell (`install.ps1`), alongside an official Homebrew formula.

For details, see [Binary Distribution and Release](#9.3).

## System Component Mapping

The following diagram bridges high-level deployment concepts to specific code entities and services defined in the repository.

```mermaid
graph TD
    subgraph "External Access"
        User["User Browser / CLI"]
        Caddy["Caddy Proxy<br/>(Caddyfile.example)"]
    end

    subgraph "Docker Stack (docker-compose.yml)"
        App["Main App<br/>(Dockerfile)"]
        Auth["Auth Service<br/>(auth-service/server.js)"]
        DB[("PostgreSQL 17<br/>(postgres)")]
    end

    subgraph "Local Execution"
        Bin["Archon Binary<br/>(bun build --compile)"]
        SQLite[("SQLite DB<br/>(archon.db)")]
    end

    User --> Caddy
    Caddy -- "forward_auth" --> Auth
    Caddy -- "proxy" --> App
    App --> DB
    
    User -- "CLI Commands" --> Bin
    Bin --> SQLite
```
Sources: [docker-compose.yml:39-128](), [packages/docs-web/src/content/docs/deployment/docker.md:39-41]()

## Environment Security and Container Boot Sequence

The Archon container is engineered for secure execution, utilizing a non-root `appuser` (UID 1001) to satisfy security requirements enforced by upstream agent toolkits like Claude Code [Dockerfile:143-147](). 

```mermaid
graph TD
    subgraph "Container Boot Sequence (docker-entrypoint.sh)"
        UID["Check UID<br/>(gosu drop to appuser)"]
        Perms["Fix Permissions<br/>(chown /.archon & /home/appuser)"]
        GitSafe["Register safe.directory<br/>(git config --global)"]
        ClaudeBin["Pin CLAUDE_BIN_PATH<br/>(glibc variant)"]
        AuthSetup["Setup Auth & Provision<br/>(bun run setup-auth)"]
    end

    subgraph "Application Runtime"
        Server["Hono Server<br/>(packages/server)"]
    end

    UID --> Perms
    Perms --> GitSafe
    GitSafe --> ClaudeBin
    ClaudeBin --> AuthSetup
    AuthSetup --> Server
```
Sources: [docker-entrypoint.sh:10-127]()

- **Privilege Management**: The `docker-entrypoint.sh` script checks if execution starts as root, fixes permissions across mounted volumes using `gosu appuser`, and registers repository paths as Git safe directories to circumvent `dubious ownership` blocks [docker-entrypoint.sh:13-78]().
- **Volume Persistence**: Two primary volumes are configured: `archon_data` mapped to `/.archon` for databases and worktrees, and `archon_user_home` mapped to `/home/appuser` to preserve AI credentials and Git configuration across container rebuilds [docker-compose.yml:47-49]().
- **Extensibility**: Operators can extend the base image locally by providing a `docker-compose.override.yml` and a custom `Dockerfile.user` to install auxiliary system packages without altering the core monorepo [docker-compose.override.example.yml:1-17](), [Dockerfile.user.example:1-37]().

Sources: [docker-entrypoint.sh:1-127](), [docker-compose.yml:47-58](), [docker-compose.override.example.yml:1-17](), [Dockerfile.user.example:1-37]()

---


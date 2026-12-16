<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Railway Cloud Deployment · fetched 2026-11-19 -->

# Railway Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.railway](Dockerfile.railway)
- [railway.toml](railway.toml)
- [railway/start.sh](railway/start.sh)

</details>



## Purpose and Scope

This document covers deploying NOFX to the cloud using Railway with the unified Docker image (`Dockerfile.railway`) [Dockerfile.railway:1-40](). Railway deployment consolidates the frontend and backend into a single container where Nginx serves static assets and proxies API traffic [railway/start.sh:16-45](). This approach simplifies deployment while maintaining internal service separation and automated cryptographic key generation [railway/start.sh:8-14]().

For local multi-container setups, see [Docker Compose Deployment](#2.1.2). For fast local scripts, see [One-Click Local Installation](#2.1.1).

---

## Railway Architecture Overview

Railway deployment runs both Nginx and the backend Go binary as child processes inside a single container managed by a startup shell script [railway/start.sh:47-53]().

### Railway Deployment vs Docker Compose

| Aspect | Railway Deployment | Docker Compose Deployment |
|--------|-------------------|---------------------------|
| **Containers** | Single all-in-one container | Two separate containers (`nofx`, `nofx-frontend`) |
| **Nginx** | Runs as process inside container | Separate container with static files |
| **Backend** | Runs as process on port `8081` [railway/start.sh:48-48]() | Runs in dedicated container on port `8080` |
| **Port Binding** | Dynamic via `$PORT` environment variable [railway/start.sh:5-5]() | Fixed ports (`8080`, `3000`) |
| **Configuration** | Generated dynamically by `start.sh` [railway/start.sh:16-45]() | Static `nginx.conf` in frontend image |
| **Database** | SQLite (volume) [Dockerfile.railway:32-32]() or PostgreSQL | SQLite (volume mount) or PostgreSQL |
| **Key Generation** | Automatic via OpenSSL if missing [railway/start.sh:8-14]() | Manual via `.env` file |

```mermaid
graph TB
    subgraph "Natural Language Space: Railway All-In-One Container"
        RC["Railway Cloud Instance"]
        SS["Startup Orchestrator railway/start.sh"]
        NG["Nginx Reverse Proxy Process"]
        BE["Go Backend Process /app/nofx"]
        DB["SQLite Storage /app/data/data.db"]
    end

    RC --> SS
    SS --> NG
    SS --> BE
    NG -->|"proxy_pass /api/"| BE
    BE --> DB

    style RC fill:#ffffff,stroke:#000000,stroke-width:1px
    style SS fill:#ffffff,stroke:#000000,stroke-width:1px
    style NG fill:#ffffff,stroke:#000000,stroke-width:1px
    style BE fill:#ffffff,stroke:#000000,stroke-width:1px
    style DB fill:#ffffff,stroke:#000000,stroke-width:1px
```

Sources: [Dockerfile.railway:1-40](), [railway/start.sh:1-57](), [railway.toml:1-8]()

---

## Dockerfile Architecture

The `Dockerfile.railway` utilizes a multi-stage build pattern to merge pre-built GHCR artifacts into an Alpine base container [Dockerfile.railway:1-40]().

### Dockerfile.railway Build Stages

```mermaid
graph TB
    subgraph "Stage 1: Backend Extraction"
        BImage["ghcr.io/nofxaios/nofx/nofx-backend:latest"] --> BBin["/app/nofx"]
        BImage --> BTALib["/usr/local/lib/libta_lib*"]
    end
    
    subgraph "Stage 2: Frontend Extraction"
        FImage["ghcr.io/nofxaios/nofx/nofx-frontend:latest"] --> FStatic["/usr/share/nginx/html"]
    end
    
    subgraph "Stage 3: Final Runtime Image"
        Alpine["alpine:latest"] --> Pkgs["apk add ca-certificates, tzdata, sqlite, nginx, openssl"]
        BBin --> CopyBin["/app/nofx"]
        BTALib --> CopyLibs["/usr/local/lib/libta_lib*"]
        FStatic --> CopyStatic["/usr/share/nginx/html"]
        Pkgs --> Script["/app/start.sh"]
    end
```

Sources: [Dockerfile.railway:1-40]()

---

## Startup Script Mechanics

The `railway/start.sh` script manages runtime initialization, generating ephemeral keys if not supplied and building the Nginx configuration [railway/start.sh:1-57]().

### start.sh Execution Flow

```mermaid
sequenceDiagram
    participant Railway as "Railway Platform"
    participant Script as "railway/start.sh"
    participant OpenSSL as "openssl"
    participant NginxConf as "/etc/nginx/http.d/default.conf"
    participant Backend as "/app/nofx (Port 8081)"
    participant Nginx as "nginx process"
    
    Railway->>Script: "Execute with $PORT"
    Script->>Script: "Check $RSA_PRIVATE_KEY"
    alt Key missing
        Script->>OpenSSL: "openssl genrsa 2048"
        OpenSSL-->>Script: "RSA private key"
    end
    
    Script->>Script: "Check $DATA_ENCRYPTION_KEY"
    alt Key missing
        Script->>OpenSSL: "openssl rand -base64 32"
        OpenSSL-->>Script: "AES-256 key"
    end
    
    Script->>NginxConf: "Write server block listening on $PORT"
    Script->>Backend: "API_SERVER_PORT=8081 /app/nofx &"
    Script->>Nginx: "Start nginx in foreground"
```

Sources: [railway/start.sh:1-57]()

---

## Dynamic Nginx Configuration

Nginx configuration is generated on boot to bind to Railway's dynamic `PORT` environment variable [railway/start.sh:16-45]().

```nginx
server {
    listen $PORT;
    server_name _;
    root /usr/share/nginx/html;
    index index.html;
    gzip on;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8081/api/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /health {
        return 200 'OK';
        add_header Content-Type text/plain;
    }
}
```

Sources: [railway/start.sh:16-45]()

---

## Railway Platform Configuration

The `railway.toml` configuration file establishes build rules and health check timeouts [railway.toml:1-8]().

```toml
[build]
dockerfilePath = "Dockerfile.railway"

[deploy]
healthcheckPath = "/health"
healthcheckTimeout = 60
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 3
```

Sources: [railway.toml:1-8]()

---


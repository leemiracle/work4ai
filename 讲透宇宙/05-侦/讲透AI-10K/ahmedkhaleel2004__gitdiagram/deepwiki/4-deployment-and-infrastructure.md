<!-- source: DeepWiki mcp.deepwiki.com · repo ahmedkhaleel2004/gitdiagram · page 4 Deployment and Infrastructure · fetched 2026-11-19 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [backend/Dockerfile](backend/Dockerfile)
- [backend/deploy.sh](backend/deploy.sh)
- [backend/entrypoint.sh](backend/entrypoint.sh)
- [backend/nginx/api.conf](backend/nginx/api.conf)
- [backend/nginx/setup_nginx.sh](backend/nginx/setup_nginx.sh)
- [docker-compose.yml](docker-compose.yml)

</details>



This document covers the production deployment architecture and infrastructure configuration for GitDiagram. It includes the Nginx reverse proxy setup, Docker containerization, automated deployment pipeline, and SSL/TLS configuration. For information about the backend FastAPI application itself, see [Backend System](#2). For frontend deployment on Vercel, see [Frontend System](#3).

## Infrastructure Overview

The GitDiagram backend is deployed on AWS EC2 with Nginx as a reverse proxy, using Docker for containerization and GitHub Actions for automated deployment.

### Production Architecture

```mermaid
graph TB
    subgraph "External Traffic"
        Client["Client Requests"]
        DNS["api.gitdiagram.com"]
    end
    
    subgraph "EC2 Instance"
        subgraph "Nginx Layer"
            NginxSSL["Nginx SSL Termination<br/>:443"]
            NginxProxy["Nginx Reverse Proxy<br/>api.conf"]
        end
        
        subgraph "Docker Environment"
            DockerCompose["docker-compose.yml"]
            APIContainer["FastAPI Container<br/>:8000"]
            Entrypoint["entrypoint.sh"]
        end
        
        subgraph "File System"
            AppCode["/app (mounted volume)"]
            NginxConfig["/etc/nginx/sites-enabled/api"]
            SSLCerts["/etc/letsencrypt/"]
        end
    end
    
    subgraph "CI/CD Pipeline"
        GitHubActions["GitHub Actions<br/>deploy.yml"]
        DeployScript["deploy.sh"]
        SetupScript["setup_nginx.sh"]
    end
    
    subgraph "External Services"
        LetsEncrypt["Let's Encrypt<br/>SSL Certificates"]
        DockerHub["Docker Registry"]
    end
    
    Client --> DNS
    DNS --> NginxSSL
    NginxSSL --> NginxProxy
    NginxProxy --> APIContainer
    
    GitHubActions --> DeployScript
    DeployScript --> DockerCompose
    DeployScript --> SetupScript
    SetupScript --> NginxConfig
    
    DockerCompose --> APIContainer
    APIContainer --> Entrypoint
    APIContainer --> AppCode
    
    NginxSSL --> SSLCerts
    SSLCerts --> LetsEncrypt
    DockerCompose --> DockerHub
```

Sources: [backend/nginx/api.conf:1-56](), [docker-compose.yml:1-15](), [.github/workflows/deploy.yml:1-36]()

## Nginx Reverse Proxy Configuration

The Nginx configuration handles SSL termination, request routing, and Server-Sent Events (SSE) support for streaming diagram generation.

### Core Proxy Configuration

The main Nginx configuration is defined in `api.conf` and serves `api.gitdiagram.com`:

| Configuration Aspect | Value | Purpose |
|---------------------|-------|---------|
| Server Name | `api.gitdiagram.com` | Primary domain |
| SSL Port | 443 | HTTPS traffic |
| Backend Port | 8000 | FastAPI application |
| Allowed Methods | GET, POST, OPTIONS | API endpoint security |
| Allowed Paths | `/generate/*`, `/modify` | Endpoint whitelist |

### SSL and Security Settings

```mermaid
graph LR
    subgraph "SSL Configuration"
        CertBot["Certbot Management"]
        FullChain["/etc/letsencrypt/live/api.gitdiagram.com/fullchain.pem"]
        PrivKey["/etc/letsencrypt/live/api.gitdiagram.com/privkey.pem"]
        SSLOptions["/etc/letsencrypt/options-ssl-nginx.conf"]
        DHParam["/etc/letsencrypt/ssl-dhparams.pem"]
    end
    
    subgraph "Security Headers"
        HostValidation["Host Header Validation"]
        MethodRestriction["HTTP Method Filtering"]
        ConnectionClose["Invalid Request Handling (444)"]
    end
    
    CertBot --> FullChain
    CertBot --> PrivKey
    CertBot --> SSLOptions
    CertBot --> DHParam
    
    HostValidation --> ConnectionClose
    MethodRestriction --> ConnectionClose
```

The configuration implements several security measures:
- Host header validation at [backend/nginx/api.conf:5-7]()
- HTTP method restrictions at [backend/nginx/api.conf:11-13]()
- Invalid request rejection with status code 444 at [backend/nginx/api.conf:29-30]()

### Server-Sent Events Support

SSE configuration for streaming diagram generation:

```nginx
# Disable buffering for SSE
proxy_buffering off;
proxy_cache off;

# Required headers for SSE  
proxy_set_header Connection '';
proxy_http_version 1.1;
```

Defined at [backend/nginx/api.conf:19-25]() with extended timeout settings at [backend/nginx/api.conf:34-38]().

Sources: [backend/nginx/api.conf:1-56](), [backend/nginx/setup_nginx.sh:12-25]()

## Docker Container Setup

The FastAPI backend runs in a Docker container with environment-specific configuration for development and production modes.

### Container Configuration

```mermaid
graph TD
    subgraph "Docker Build Process"
        Dockerfile["Dockerfile"]
        BaseImage["python:3.12-slim"]
        Requirements["requirements.txt"]
        AppCode["Application Code"]
        EntrypointScript["entrypoint.sh"]
    end
    
    subgraph "Runtime Configuration"
        EnvVar["ENVIRONMENT variable"]
        DevMode["Development Mode<br/>--reload"]
        ProdMode["Production Mode<br/>--workers 2<br/>--loop uvloop"]
    end
    
    subgraph "Docker Compose"
        ComposeFile["docker-compose.yml"]
        VolumeMount["./backend:/app"]
        PortMapping["8000:8000"]
        EnvFile[".env file"]
    end
    
    Dockerfile --> BaseImage
    Dockerfile --> Requirements
    Dockerfile --> AppCode
    Dockerfile --> EntrypointScript
    
    EntrypointScript --> EnvVar
    EnvVar --> DevMode
    EnvVar --> ProdMode
    
    ComposeFile --> VolumeMount
    ComposeFile --> PortMapping
    ComposeFile --> EnvFile
```

### Environment-Specific Startup

The `entrypoint.sh` script handles different startup configurations:

| Environment | Workers | Features | Use Case |
|------------|---------|----------|----------|
| development | 1 | `--reload`, volume mounting | Local development |
| production | 2 | `--loop uvloop`, `--http httptools` | Production deployment |

Development mode startup at [backend/entrypoint.sh:5-7]():
```bash
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Production mode startup at [backend/entrypoint.sh:8-16]():
```bash
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --timeout-keep-alive 300 \
    --workers 2 \
    --loop uvloop \
    --http httptools
```

Sources: [backend/Dockerfile:1-29](), [backend/entrypoint.sh:1-20](), [docker-compose.yml:1-15]()

## Deployment Pipeline

The automated deployment pipeline uses GitHub Actions to deploy backend changes to EC2.

### CI/CD Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub Repository"
    participant Actions as "GitHub Actions"
    participant EC2 as "EC2 Instance"
    participant Docker as "Docker Containers"
    participant Nginx as "Nginx Service"
    
    Dev->>GitHub: "Push to main branch"
    GitHub->>Actions: "Trigger deploy.yml workflow"
    
    Note over Actions: "Concurrency group: production<br/>Cancel in-progress: true"
    
    Actions->>EC2: "SSH connection (ubuntu user)"
    Actions->>EC2: "cd ~/gitdiagram"
    Actions->>EC2: "git fetch & reset --hard origin/main"
    
    Actions->>EC2: "chmod +x ./backend/nginx/setup_nginx.sh"
    Actions->>EC2: "sudo ./backend/nginx/setup_nginx.sh"
    EC2->>Nginx: "Copy api.conf & reload configuration"
    
    Actions->>EC2: "chmod +x ./backend/deploy.sh"
    Actions->>EC2: "./backend/deploy.sh"
    
    EC2->>Docker: "docker-compose down"
    EC2->>Docker: "ENVIRONMENT=production docker-compose up --build -d"
    EC2->>Docker: "docker image prune -f"
    
    EC2-->>Actions: "Deployment complete"
    Actions-->>GitHub: "Workflow status"
```

### Deployment Trigger Conditions

The workflow is configured with specific trigger conditions at [.github/workflows/deploy.yml:3-8]():

- **Branch**: Only `main` branch pushes
- **Paths**: Only changes to `backend/**` or `.github/workflows/**`
- **Concurrency**: Single deployment at a time with `cancel-in-progress: true`

### Deployment Script Execution

The `deploy.sh` script performs the following operations:

1. **Code Update**: `git pull origin main` at [backend/deploy.sh:10]()
2. **Container Management**: 
   - `docker-compose down` at [backend/deploy.sh:13]()
   - `ENVIRONMENT=production docker-compose up --build -d` at [backend/deploy.sh:14]()
3. **Cleanup**: `docker image prune -f` at [backend/deploy.sh:17]()

Sources: [.github/workflows/deploy.yml:1-36](), [backend/deploy.sh:1-24]()

## Environment Configuration

The application supports two distinct environments with different configurations and startup parameters.

### Environment Variables

| Variable | Development | Production | Purpose |
|----------|-------------|-------------|---------|
| `ENVIRONMENT` | `development` | `production` | Runtime mode selection |
| Port | 8000 | 8000 | Container port mapping |
| Workers | 1 (with reload) | 2 (optimized) | Process management |

### Container Runtime Differences

```mermaid
graph TB
    subgraph "Environment Detection"
        EnvCheck["ENVIRONMENT variable check"]
        DevPath["development path"]
        ProdPath["production path"]
        ErrorPath["Invalid environment"]
    end
    
    subgraph "Development Configuration"
        DevUvicorn["uvicorn app.main:app"]
        DevHost["--host 0.0.0.0"]
        DevPort["--port 8000"]
        DevReload["--reload"]
        DevVolume["Volume mounting enabled"]
    end
    
    subgraph "Production Configuration"
        ProdUvicorn["uvicorn app.main:app"]
        ProdHost["--host 0.0.0.0"]
        ProdPort["--port 8000"]
        ProdTimeout["--timeout-keep-alive 300"]
        ProdWorkers["--workers 2"]
        ProdLoop["--loop uvloop"]
        ProdHTTP["--http httptools"]
    end
    
    EnvCheck --> DevPath
    EnvCheck --> ProdPath
    EnvCheck --> ErrorPath
    
    DevPath --> DevUvicorn
    DevUvicorn --> DevHost
    DevUvicorn --> DevPort
    DevUvicorn --> DevReload
    DevUvicorn --> DevVolume
    
    ProdPath --> ProdUvicorn
    ProdUvicorn --> ProdHost
    ProdUvicorn --> ProdPort
    ProdUvicorn --> ProdTimeout
    ProdUvicorn --> ProdWorkers
    ProdUvicorn --> ProdLoop
    ProdUvicorn --> ProdHTTP
```

The environment detection logic is implemented at [backend/entrypoint.sh:3-19]() with error handling for invalid environment values.

Sources: [backend/entrypoint.sh:1-20](), [docker-compose.yml:10-14]()

## SSL/TLS and Security Configuration

The production deployment implements comprehensive security measures including SSL/TLS encryption and request filtering.

### Certificate Management

SSL certificates are managed automatically through Let's Encrypt integration:

- **Certificate Path**: `/etc/letsencrypt/live/api.gitdiagram.com/fullchain.pem`
- **Private Key Path**: `/etc/letsencrypt/live/api.gitdiagram.com/privkey.pem`
- **SSL Options**: `/etc/letsencrypt/options-ssl-nginx.conf`
- **DH Parameters**: `/etc/letsencrypt/ssl-dhparams.pem`

Defined at [backend/nginx/api.conf:40-44]().

### Security Policies

The Nginx configuration implements multiple security layers:

| Security Feature | Implementation | Configuration |
|-----------------|----------------|---------------|
| Host Validation | Regex pattern matching | `$host !~ ^(api.gitdiagram.com)$` |
| Method Filtering | Whitelist approach | `GET\|POST\|OPTIONS` only |
| Path Restrictions | Endpoint-specific routing | `/generate/*`, `/modify` only |
| Connection Handling | Invalid request rejection | HTTP 444 (no response) |
| HTTPS Redirect | Automatic HTTP→HTTPS | 301 redirect for port 80 |

The HTTP-to-HTTPS redirect is configured at [backend/nginx/api.conf:47-55]().

Sources: [backend/nginx/api.conf:1-56](), [backend/nginx/setup_nginx.sh:1-25]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 7 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [sdk/python/agent_sandbox/browser/__init__.py](sdk/python/agent_sandbox/browser/__init__.py)
- [sdk/python/agent_sandbox/browser/types/__init__.py](sdk/python/agent_sandbox/browser/types/__init__.py)
- [sdk/python/agent_sandbox/browser/types/action.py](sdk/python/agent_sandbox/browser/types/action.py)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This document provides an overview of deployment options for the AIO Sandbox container, from local development to production cloud environments. It covers container image distribution, configuration management, and integration with various orchestration platforms.

For SDK deployment and usage, see [Python SDK](#5.1) and [TypeScript/JavaScript SDK](#5.2). For cloud provider-specific integration, see [Volcengine VEFAAS Provider](#7.4). For customizing the container image with additional dependencies, see [Custom Image Creation](#7.6).

## Deployment Architecture Overview

The AIO Sandbox is distributed as a single Docker container image that packages all required services, runtimes, and dependencies. The deployment architecture supports multiple platforms and orchestration systems.

### Natural Language to Code Entity Space: Deployment Components

```mermaid
graph TB
    subgraph "Image Distribution"
        VolcesReg["Volces China Registry<br/>enterprise-public-cn-beijing.cr.volces.com<br/>/vefaas-public/all-in-one-sandbox"]
        GHCR["GitHub Container Registry<br/>ghcr.io/agent-infra/sandbox"]
        GHActions["push-to-ghcr.yml<br/>GitHub Actions Pipeline"]
    end
    
    subgraph "Deployment Targets"
        LocalDev["Local Development<br/>docker run"]
        Compose["Docker Compose<br/>docker-compose.yaml"]
        K8sDeploy["Kubernetes<br/>Deployment + Service"]
        VEFAAS["Volcengine VEFAAS<br/>Serverless Container"]
    end
    
    subgraph "Configuration Layer [docker-compose.yaml]"
        EnvVars["Environment Variables<br/>JWT_PUBLIC_KEY, PROXY_SERVER"]
        Ports["Port Mappings<br/>8080:8080"]
        Volumes["Volume Mounts<br/>WORKSPACE: /home/gem"]
        Resources["Resource Limits<br/>mem_limit, cpus, shm_size"]
    end
    
    VolcesReg -->|"workflow_dispatch or release"| GHActions
    GHActions --> GHCR
    
    GHCR -->|"latest or :VERSION"| LocalDev
    GHCR --> Compose
    GHCR --> K8sDeploy
    VolcesReg --> VEFAAS
    
    LocalDev --> EnvVars
    Compose --> Resources
```

**Sources:** [docker-compose.yaml:1-50](), [website/docs/en/guide/start/quick-start.mdx:14-38](), [README.md:30-50]()

## Container Image Registries

The AIO Sandbox container is available from two primary registries to ensure global accessibility:

| Registry | Image Path | Region | Use Case |
|----------|-----------|--------|----------|
| GitHub Container Registry | `ghcr.io/agent-infra/sandbox` | Global | International deployments, CI/CD |
| Volces China | `enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox` | China | China region optimization |

### Image Tags
- `latest`: Most recent build from the main branch [README.md:35]().
- `VERSION` (e.g., `1.0.0.150`): Specific release version [README.md:44-50]().

**Sources:** [README.md:34-49](), [website/docs/en/guide/start/quick-start.mdx:16-38]()

## Port Mapping Architecture

The container exposes a single public port (default 8080) that multiplexes access to internal services.

### Code Entity Space: Internal Port Routing

```mermaid
graph LR
    subgraph "External Access"
        ExtPort["Host Port<br/>HOST_PORT:8080"]
    end
    
    subgraph "Container Port 8080"
        PublicPort["PUBLIC_PORT=8080"]
    end
    
    subgraph "Internal Services [docker-compose.yaml]"
        GEM["GEM_SERVER_PORT=8088"]
        MCPHub["MCP_HUB_PORT=8079"]
        SandboxSrv["SANDBOX_SRV_PORT=8091"]
        JupyterLab["JUPYTER_LAB_PORT=8888"]
        CodeServer["CODE_SERVER_PORT=8200"]
        AuthBackend["AUTH_BACKEND_PORT=8081"]
        WSProxy["WEBSOCKET_PROXY_PORT=6080"]
    end
    
    subgraph "Infrastructure"
        VNC["VNC_SERVER_PORT=5900"]
        CDP["BROWSER_REMOTE_DEBUGGING_PORT=9222"]
        TinyProxy["TINYPROXY_PORT=8118"]
    end
    
    ExtPort --> PublicPort
    PublicPort --> GEM
    PublicPort --> AuthBackend
    PublicPort --> WSProxy
    
    GEM --> MCPHub
    GEM --> SandboxSrv
    GEM --> JupyterLab
    GEM --> CodeServer
    WSProxy --> VNC
    GEM -.-> CDP
```

**Sources:** [docker-compose.yaml:13-39]()

## Environment Variables

Configuration is handled primarily via environment variables defined in `docker-compose.yaml`.

### Core Configuration
| Variable | Default | Description |
|----------|---------|-------------|
| `WORKSPACE` | `/home/gem` | Unified file system workspace path [docker-compose.yaml:19]() |
| `TZ` | `Asia/Singapore` | Container timezone [docker-compose.yaml:22]() |
| `WAIT_PORTS` | `8079,8091` | Internal ports to wait for before readiness [docker-compose.yaml:25]() |

### Authentication & Proxy
| Variable | Default | Description |
|----------|---------|-------------|
| `JWT_PUBLIC_KEY` | (empty) | Public key for JWT token validation [docker-compose.yaml:17]() |
| `PROXY_SERVER` | (empty) | Upstream HTTP proxy server URL [docker-compose.yaml:16]() |

### Package Registries
| Variable | Default | Description |
|----------|---------|-------------|
| `PIP_INDEX_URL` | `https://pypi.org/simple` | Python package index [docker-compose.yaml:40]() |
| `NPM_CONFIG_REGISTRY` | `https://registry.npmjs.org` | NPM package registry [docker-compose.yaml:42]() |

**Sources:** [docker-compose.yaml:15-49]()

## Resource Requirements

The container requires specific resource allocations and security settings for proper operation, particularly for the browser stack.

### Security Options
Browser automation requires `seccomp:unconfined` to function correctly within Docker [README.md:35](), [website/docs/en/guide/start/quick-start.mdx:18]().

### Hardware Limits
- **Memory**: Minimum 2GB [website/docs/en/guide/start/quick-start.mdx:10](), Recommended 8GB (`mem_limit: "8g"`) [docker-compose.yaml:11]().
- **CPU**: Recommended 4 cores (`cpus: "4"`) [docker-compose.yaml:12]().
- **Shared Memory**: Minimum 2GB (`shm_size: "2gb"`) required for Chrome rendering [docker-compose.yaml:10]().

**Sources:** [docker-compose.yaml:5-12](), [website/docs/en/guide/start/quick-start.mdx:7-10]()

## Deployment Options Comparison

| Deployment Type | Best For | Complexity | Scalability |
|----------------|----------|------------|-------------|
| **Docker Run** | Quick testing, demos | Low | Single instance |
| **Docker Compose** | Local development | Low | Manual |
| **Kubernetes** | Production, multi-tenant | High | Automatic |
| **VEFAAS** | Serverless scaling | Medium | Automatic |

**Sources:** [README.md:30-50](), [docker-compose.yaml:1-50](), [website/docs/en/guide/start/quick-start.mdx:14-38]()

## Network & Persistence

### Host Access
The container can access services running on the host machine via `host.docker.internal` using the `host-gateway` [docker-compose.yaml:7-8]().

### Persistence
To persist data across container restarts, mount a volume to the `WORKSPACE` path (default `/home/gem`) [docker-compose.yaml:19]().

## Next Steps

For detailed implementation guides, refer to the following child pages:

- **[Docker Deployment](#7.1)**: Detailed `docker run` commands and port mapping logic.
- **[Docker Compose](#7.2)**: Multi-service configuration and resource tuning using `docker-compose.yaml`.
- **[Kubernetes Deployment](#7.3)**: Deployment manifests, health checks, and service discovery.
- **[Volcengine VEFAAS Provider](#7.4)**: Managing sandboxes via the Volcengine cloud provider integration.
- **[Image Registries & CI/CD](#7.5)**: Understanding the automated mirroring pipeline and versioning.
- **[Custom Image Creation](#7.6)**: Building specialized images with custom tools and layers.

---


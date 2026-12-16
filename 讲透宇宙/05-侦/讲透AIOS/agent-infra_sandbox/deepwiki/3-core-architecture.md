<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [sdk/python/agent_sandbox/browser/__init__.py](sdk/python/agent_sandbox/browser/__init__.py)
- [sdk/python/agent_sandbox/browser/types/__init__.py](sdk/python/agent_sandbox/browser/types/__init__.py)
- [sdk/python/agent_sandbox/browser/types/action.py](sdk/python/agent_sandbox/browser/types/action.py)
- [website/docs/en/_nav.json](website/docs/en/_nav.json)
- [website/docs/en/blog/announcing-0.mdx](website/docs/en/blog/announcing-0.mdx)
- [website/docs/en/blog/index.mdx](website/docs/en/blog/index.mdx)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/public/images/blog/announcing-0/0.png](website/docs/public/images/blog/announcing-0/0.png)
- [website/docs/public/images/blog/announcing-0/1.png](website/docs/public/images/blog/announcing-0/1.png)
- [website/docs/public/images/blog/announcing-0/10.png](website/docs/public/images/blog/announcing-0/10.png)
- [website/docs/public/images/blog/announcing-0/11.png](website/docs/public/images/blog/announcing-0/11.png)
- [website/docs/public/images/blog/announcing-0/12.png](website/docs/public/images/blog/announcing-0/12.png)
- [website/docs/public/images/blog/announcing-0/13.png](website/docs/public/images/blog/announcing-0/13.png)
- [website/docs/public/images/blog/announcing-0/14.png](website/docs/public/images/blog/announcing-0/14.png)
- [website/docs/zh/blog/announcing-0.mdx](website/docs/zh/blog/announcing-0.mdx)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This document describes the internal architecture and design principles of the AIO Sandbox system. It explains how the Docker container is structured, how services are organized, and how different protocols (REST, MCP, CDP) coexist within a single unified environment.

**Scope**: This page covers architectural patterns and the overall system design. For detailed information about individual components, see [System Components](#3.1). For API structure, see [REST API Overview](#3.2). For MCP integration, see [Model Context Protocol (MCP)](#3.3). For file system details, see [Unified File System](#3.4).

---

## Design Principles

The AIO Sandbox follows several core architectural principles:

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **All-in-One** | Browser, Shell, File, Code Execution, and Dev Tools in single container | Eliminates cross-environment data transfer overhead |
| **Unified File System** | Shared `/home/gem/` workspace across all services | Seamless data flow between components |
| **Multi-Protocol** | REST APIs, MCP, and CDP exposed simultaneously | Different integration patterns for different use cases |
| **Convention-Based** | Services auto-mount from `/opt/gem/supervisord/` and `/opt/gem/nginx/` | Enables customization without modifying core image |
| **Stateless Core** | JWT-based authentication with no server-side session storage | Horizontal scalability for cloud deployments |

Sources: [website/docs/en/blog/announcing-0.mdx:111-124](), [README.md:58-75]()

---

## Container Architecture Overview

The following diagram illustrates the process hierarchy and service relationships within the `aio-sandbox` container.

**Container Architecture Diagram**
```mermaid
graph TB
    subgraph "Docker Container :8080"
        subgraph "Gateway Layer"
            Nginx["Nginx Gateway<br/>/opt/gem/nginx/*.conf<br/>Port 8080"]
            AuthBackend["Auth Backend<br/>JWT Validation<br/>Port 8081"]
        end
        
        subgraph "Service Layer"
            GemServer["GemServer (FastAPI)<br/>Main REST API<br/>Port 8088"]
            MCPHub["MCP Hub<br/>Server Aggregator<br/>Port 8079"]
            SandboxSrv["Sandbox Service<br/>Kernel Management<br/>Port 8091"]
            CodeServer["VSCode Server<br/>code-server<br/>Port 8200"]
            JupyterLab["Jupyter Lab<br/>Notebook Interface<br/>Port 8888"]
            MCPServers["MCP Servers<br/>browser/file/shell/markitdown<br/>Ports 8100-8102"]
        end
        
        subgraph "Runtime Layer"
            Chrome["Chrome Browser<br/>CDP Port 9222"]
            BashShell["Bash + tmux<br/>Session Manager"]
            PythonKernels["Python 3.10/3.11/3.12<br/>Jupyter Kernels"]
            NodeRuntime["Node.js v22<br/>Runtime"]
        end
        
        subgraph "System Layer"
            Supervisord["Supervisord<br/>Process Manager<br/>/opt/gem/supervisord/*.conf"]
            TinyProxy["TinyProxy<br/>Forward Proxy<br/>Port 8118"]
            VNC["VNC Server<br/>Port 5900"]
            WebSockify["WebSockify<br/>VNC Proxy<br/>Port 6080"]
        end
        
        FileSystem[("Unified File System<br/>/home/gem/")]
    end
    
    Client["External Clients"] --> Nginx
    Nginx --> AuthBackend
    Nginx --> GemServer
    Nginx --> MCPHub
    Nginx --> CodeServer
    Nginx --> JupyterLab
    Nginx --> WebSockify
    
    GemServer --> Chrome
    GemServer --> BashShell
    GemServer --> PythonKernels
    GemServer --> NodeRuntime
    GemServer --> SandboxSrv
    
    MCPHub --> MCPServers
    MCPServers --> Chrome
    MCPServers --> BashShell
    
    SandboxSrv --> PythonKernels
    SandboxSrv --> NodeRuntime
    
    JupyterLab --> PythonKernels
    CodeServer --> BashShell
    
    Chrome --> FileSystem
    BashShell --> FileSystem
    PythonKernels --> FileSystem
    NodeRuntime --> FileSystem
    CodeServer --> FileSystem
    JupyterLab --> FileSystem
    
    Supervisord -.manages.-> GemServer
    Supervisord -.manages.-> MCPHub
    Supervisord -.manages.-> SandboxSrv
    Supervisord -.manages.-> CodeServer
    Supervisord -.manages.-> JupyterLab
    Supervisord -.manages.-> MCPServers
    Supervisord -.manages.-> Chrome
    Supervisord -.manages.-> VNC
    Supervisord -.manages.-> WebSockify
    Supervisord -.manages.-> TinyProxy
```

Sources: [docker-compose.yaml:14-42](), [website/docs/en/blog/announcing-0.mdx:125-128]()

---

## Service Organization

The AIO Sandbox uses a convention-based service organization pattern that enables extensibility without modifying the core image.

### Process Management

All services are managed by **Supervisord**, which reads configuration files from `/opt/gem/supervisord/*.conf`. Each configuration defines the command, working directory, environment variables, and log locations.

Sources: [website/docs/en/blog/announcing-0.mdx:409-415]()

### Routing Configuration

**Nginx** acts as the unified gateway on port 8080. Route configurations are loaded from `/opt/gem/nginx/*.conf`.

| Path Pattern | Backend Service | Port | Purpose |
|-------------|-----------------|------|---------|
| `/v1/*` | `GemServer` | 8088 | REST API endpoints |
| `/mcp` | `MCP Hub` | 8079 | MCP protocol interface |
| `/code-server/*` | `code-server` | 8200 | VSCode Server |
| `/jupyter/*` | `Jupyter Lab` | 8888 | Notebook interface |
| `/vnc/*` | Static Files | - | VNC client HTML |
| `/websockify` | `WebSockify` | 6080 | VNC WebSocket proxy |

Sources: [docker-compose.yaml:26-38](), [README.md:52-56]()

### Convention-Based Extension

Custom services can be added by placing configuration files in the designated directories:

```dockerfile
# Add custom service process
COPY ./supervisord.custom_service.conf /opt/gem/supervisord/custom_service.conf

# Add custom routing
COPY ./nginx.custom_service.conf /opt/gem/nginx/custom_service.conf
```

Sources: [website/docs/en/blog/announcing-0.mdx:415-457]()

---

## Multi-Protocol Interface Layer

The AIO Sandbox exposes three distinct protocol layers, each serving different integration patterns.

**Multi-Protocol Interface Mapping**
```mermaid
graph LR
    subgraph "External Clients"
        SDKClient["SDK Clients<br/>Python/JS/Go"]
        HTTPClient["HTTP/REST Clients<br/>curl/fetch"]
        MCPClient["MCP Clients<br/>Claude Desktop/Custom"]
        CDPClient["CDP Frameworks<br/>Playwright/Puppeteer"]
    end
    
    subgraph "Protocol Layer :8080"
        subgraph "REST API /v1/"
            SandboxAPI["/v1/sandbox<br/>GET context"]
            ShellAPI["/v1/shell/exec<br/>POST command"]
            FileAPI["/v1/file/read<br/>POST /write"]
            BrowserAPI["/v1/browser/screenshot<br/>POST /actions"]
            JupyterAPI["/v1/jupyter/execute<br/>POST /sessions"]
            NodeJSAPI["/v1/nodejs/execute<br/>POST code"]
        end
        
        subgraph "MCP Protocol /mcp"
            MCPTransport["SSE/WebSocket<br/>Transport"]
            ToolDiscovery["tools/list"]
            ToolExec["tools/call"]
        end
        
        subgraph "CDP Protocol"
            CDPEndpoint["ws://host:8080/v1/browser/cdp<br/>Chrome DevTools Protocol"]
        end
    end
    
    subgraph "Unified Backend"
        Components["Browser | Shell | File<br/>Jupyter | Node.js"]
    end
    
    SDKClient --> SandboxAPI
    SDKClient --> ShellAPI
    SDKClient --> FileAPI
    SDKClient --> BrowserAPI
    SDKClient --> JupyterAPI
    SDKClient --> NodeJSAPI
    
    HTTPClient --> SandboxAPI
    HTTPClient --> ShellAPI
    HTTPClient --> FileAPI
    
    MCPClient --> MCPTransport
    MCPTransport --> ToolDiscovery
    MCPTransport --> ToolExec
    
    CDPClient --> CDPEndpoint
    
    SandboxAPI --> Components
    ShellAPI --> Components
    FileAPI --> Components
    BrowserAPI --> Components
    JupyterAPI --> Components
    NodeJSAPI --> Components
    ToolExec --> Components
    CDPEndpoint --> Components
```

### REST API Layer (`/v1/*`)

The REST API layer provides structured, resource-oriented endpoints implemented via the `GemServer` (FastAPI) on port 8088. All endpoints follow the OpenAPI 3.0 specification.

Sources: [README.md:269-279](), [sdk/python/agent_sandbox/browser/types/action.py:1-265]()

### MCP Protocol Layer (`/mcp`)

The MCP layer provides standardized tool discovery and execution for LLM agents. It is implemented by the `MCP Hub` on port 8079, which aggregates multiple MCP servers (browser, file, shell, markitdown).

Sources: [README.md:56](), [website/docs/en/blog/announcing-0.mdx:275-284]()

### CDP Protocol Layer

Chrome DevTools Protocol provides low-level browser automation. It is exposed via the Chrome browser on port 9222 and relayed through the `GemServer`.

Sources: [website/docs/en/blog/announcing-0.mdx:140-171](), [docker-compose.yaml:39]()

---

## Request Flow Architecture

**Request Flow Sequence**
```mermaid
sequenceDiagram
    participant Client
    participant Nginx as "Nginx Gateway<br/>:8080"
    participant Auth as "Auth Backend<br/>:8081"
    participant GemServer as "GemServer<br/>:8088"
    participant Chrome as "Chrome<br/>:9222"
    participant FileSystem as "/home/gem/"
    
    Note over Client,FileSystem: REST API Request Flow
    Client->>Nginx: POST /v1/browser/screenshot<br/>Authorization: Bearer JWT
    Nginx->>Auth: Validate JWT
    Auth-->>Nginx: Valid
    Nginx->>GemServer: Forward request
    GemServer->>Chrome: X11 screenshot via pyautogui
    Chrome-->>GemServer: PNG bytes
    GemServer-->>Nginx: Response
    Nginx-->>Client: image/png
    
    Note over Client,FileSystem: File System Access Flow
    Client->>Nginx: POST /v1/file/read<br/>{"file": "/home/gem/.bashrc"}
    Nginx->>Auth: Validate JWT
    Auth-->>Nginx: Valid
    Nginx->>GemServer: Forward request
    GemServer->>FileSystem: Read file
    FileSystem-->>GemServer: File content
    GemServer-->>Nginx: {"content": "..."}
    Nginx-->>Client: application/json
    
    Note over Client,FileSystem: Ticket-Based Access Flow (VNC)
    Client->>Nginx: POST /tickets<br/>Authorization: Bearer JWT
    Nginx->>Auth: Validate JWT
    Auth->>Auth: Generate 30s ticket
    Auth-->>Nginx: {"ticket": "abc123"}
    Nginx-->>Client: {"ticket": "abc123"}
    Client->>Nginx: GET /vnc/index.html?ticket=abc123
    Nginx->>Auth: Validate ticket
    Auth-->>Nginx: Valid (consume ticket)
    Nginx-->>Client: VNC client HTML
```

### Authentication Flow

The authentication system uses asymmetric encryption with RS256 JWT tokens. The container receives the public key via the `JWT_PUBLIC_KEY` environment variable. For connections that cannot carry headers (like VNC/WebSockify), the system issues short-lived tickets.

Sources: [docker-compose.yaml:17](), [website/docs/en/blog/announcing-0.mdx:323-403]()

### Reverse Proxy for Port Forwarding

The sandbox supports exposing internal services via reverse proxy using two methods:
1. **Subdomain pattern**: `{port}-{domain}` maps to `localhost:{port}`.
2. **Subpath pattern**: `/proxy/{port}/` or `/absproxy/{port}/` maps to `localhost:{port}`.

Sources: [website/docs/en/blog/announcing-0.mdx:309-319](), [docker-compose.yaml:7-8]()

---

## Port Allocation

| Port | Service | Environment Variable | Access |
|------|---------|---------------------|--------|
| 8080 | Nginx Gateway | `PUBLIC_PORT` | External |
| 8081 | Auth Backend | `AUTH_BACKEND_PORT` | Internal |
| 8088 | GemServer (REST API) | `GEM_SERVER_PORT` | Internal |
| 8079 | MCP Hub | `MCP_HUB_PORT` | Internal |
| 8091 | Sandbox Service | `SANDBOX_SRV_PORT` | Internal |
| 8888 | Jupyter Lab | `JUPYTER_LAB_PORT` | Internal |
| 8200 | VSCode Server | `CODE_SERVER_PORT` | Internal |
| 9222 | Chrome CDP | `BROWSER_REMOTE_DEBUGGING_PORT` | Internal |
| 8118 | TinyProxy (Forward Proxy) | `TINYPROXY_PORT` | Internal |

Sources: [docker-compose.yaml:26-42]()

---

## Environment Configuration

Key environment variables for container configuration:

| Variable | Default | Purpose |
|----------|---------|---------|
| `WORKSPACE` | `/home/gem` | Home directory for all file operations |
| `DISPLAY_WIDTH` | 1280 | Virtual display width for browser |
| `JWT_PUBLIC_KEY` | - | Base64-encoded RSA public key for authentication |
| `WAIT_PORTS` | `8079,8091` | Ports to wait for before considering container ready |

Sources: [docker-compose.yaml:15-49]()

---

## Summary

The AIO Sandbox architecture achieves its "all-in-one" design through a single Docker container, a unified file system at `/home/gem`, and multi-protocol support (REST, MCP, CDP). This enables seamless workflows where data flows naturally between components (e.g., browser downloads are immediately accessible to shell commands) without network transfer overhead.

For detailed implementation of individual components, proceed to [System Components](#3.1).

Sources: [README.md:253-265](), [website/docs/en/blog/announcing-0.mdx:111-128]()

---


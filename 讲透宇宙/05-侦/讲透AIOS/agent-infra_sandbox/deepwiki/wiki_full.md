# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [website/docs/en/_nav.json](website/docs/en/_nav.json)
- [website/docs/en/blog/announcing-0.mdx](website/docs/en/blog/announcing-0.mdx)
- [website/docs/en/blog/index.mdx](website/docs/en/blog/index.mdx)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/en/index.md](website/docs/en/index.md)
- [website/docs/public/icons/mcp.png](website/docs/public/icons/mcp.png)
- [website/docs/public/images/blog/announcing-0/0.png](website/docs/public/images/blog/announcing-0/0.png)
- [website/docs/public/images/blog/announcing-0/1.png](website/docs/public/images/blog/announcing-0/1.png)
- [website/docs/public/images/blog/announcing-0/10.png](website/docs/public/images/blog/announcing-0/10.png)
- [website/docs/public/images/blog/announcing-0/11.png](website/docs/public/images/blog/announcing-0/11.png)
- [website/docs/public/images/blog/announcing-0/12.png](website/docs/public/images/blog/announcing-0/12.png)
- [website/docs/public/images/blog/announcing-0/13.png](website/docs/public/images/blog/announcing-0/13.png)
- [website/docs/public/images/blog/announcing-0/14.png](website/docs/public/images/blog/announcing-0/14.png)
- [website/docs/zh/blog/announcing-0.mdx](website/docs/zh/blog/announcing-0.mdx)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)
- [website/docs/zh/index.md](website/docs/zh/index.md)

</details>



## Purpose and Scope

AIO Sandbox is a containerized execution environment that consolidates browser automation, shell execution, file operations, code execution, and Model Context Protocol (MCP) servers into a single Docker container. The system addresses the problem of environment fragmentation in AI agent workflows by providing a unified file system and integrated service stack, eliminating the need for data transfer between separate sandboxes [README.md:1-75]().

This document provides a high-level architectural overview of the entire repository. It serves as the primary technical entry point for understanding how the sandbox integrates diverse runtimes like Chromium, Jupyter, and Node.js into a cohesive toolset for AI agents [website/docs/en/blog/announcing-0.mdx:8-41]().

**Sources:** [README.md:1-75](), [website/docs/en/blog/announcing-0.mdx:8-41](), [website/docs/zh/blog/announcing-0.mdx:8-41]()

## Core Design Principles

### All-in-One Integration
All services share a unified file system located at `/home/gem`. This enables seamless data exchange; for example, files downloaded via the browser are instantly available for shell commands or code execution without external storage coordination [README.md:68-75]().

### Multiple Access Paradigms
The system supports three distinct interaction models to accommodate both automated agents and human developers:
- **REST API** (`/v1/*`): Programmatic control via auto-generated SDKs [README.md:109-159]().
- **MCP Protocol** (`/mcp`): Standardized tool discovery and execution for AI agents [README.md:191-200]().
- **Visual Interfaces**: Interactive UIs including VNC, VSCode Server (`/code-server`), JupyterLab (`/jupyter`), and Terminal for human takeover and debugging [website/docs/en/blog/announcing-0.mdx:67-67]().

### Stateful and Stateless Execution
- **Stateful**: Jupyter kernels maintain execution state across requests for complex data science workflows [README.md:183-183]().
- **Stateless**: Node.js and Python execution endpoints provide quick, isolated script runs [website/docs/zh/blog/announcing-0.mdx:32-33]().
- **Persistent Sessions**: Shell sessions utilize `tmux` to ensure long-running processes survive connection drops [website/docs/zh/blog/announcing-0.mdx:38-39]().

**Sources:** [README.md:58-75](), [website/docs/en/blog/announcing-0.mdx:42-46](), [website/docs/zh/blog/announcing-0.mdx:42-46]()

## System Architecture Overview

The following diagram maps the complete system from external clients through the container's gateway to the internal service mesh and shared infrastructure:

**AIO Sandbox System Map**
```mermaid
graph TB
    subgraph "ExternalAccess" ["External Access"]
        SDK_Python["Python SDK<br/>agent-sandbox"]
        SDK_TS["TypeScript SDK<br/>@agent-infra/sandbox"]
        SDK_Go["Golang SDK"]
        MCP_Clients["MCP Clients"]
        WebBrowser["Web Browsers"]
    end
    
    subgraph "DockerContainer" ["Docker Container :8080"]
        subgraph "GatewayLayer" ["Gateway Layer"]
            Nginx["Nginx<br/>PUBLIC_PORT :8080"]
            AuthBackend["auth-backend<br/>:8081"]
        end
        
        subgraph "CoreServices" ["Core Services"]
            GEM["gem-server<br/>:8088"]
            MCPHub["mcp-hub<br/>:8079"]
            SandboxSrv["sandbox-service<br/>:8091"]
        end
        
        subgraph "Runtimes" ["Execution Runtimes"]
            Chrome["Chrome + CDP<br/>:9222"]
            Jupyter["Jupyter Kernels<br/>Python 3.9-3.12"]
            NodeJS["Node.js v22"]
            Tmux["tmux sessions"]
        end
        
        subgraph "UserInterfaces" ["User Interfaces"]
            VNCServer["VNC Server<br/>:5900"]
            WSProxy["websockify<br/>:6080"]
            CodeServer["code-server<br/>:8200"]
            JupyterLab["jupyter-lab<br/>:8888"]
            Terminal["web-terminal"]
        end
        
        subgraph "Infrastructure" ["Infrastructure"]
            FileSystem["Unified FS<br/>/home/gem"]
            TinyProxy["tinyproxy<br/>:8118"]
            Display["X11 Display<br/>DISPLAY=:1"]
        end
        
        subgraph "MCPServers" ["MCP Servers"]
            MCPBrowser["mcp-browser<br/>:8100"]
            MCPMark["mcp-markitdown<br/>:8101"]
            MCPDevTools["mcp-devtools<br/>:8102"]
        end
    end
    
    SDK_Python --> Nginx
    SDK_TS --> Nginx
    SDK_Go --> Nginx
    MCP_Clients --> MCPHub
    WebBrowser --> Nginx
    
    Nginx --> GEM
    Nginx --> MCPHub
    Nginx --> AuthBackend
    Nginx --> WSProxy
    
    GEM --> SandboxSrv
    GEM --> CodeServer
    GEM --> JupyterLab
    GEM --> Terminal
    
    MCPHub --> MCPBrowser
    MCPHub --> MCPMark
    MCPHub --> MCPDevTools
    
    SandboxSrv --> Chrome
    SandboxSrv --> Jupyter
    SandboxSrv --> NodeJS
    SandboxSrv --> Tmux
    
    MCPBrowser --> Chrome
    MCPDevTools --> Chrome
    
    WSProxy --> VNCServer
    VNCServer --> Display
    Display --> Chrome
    
    Chrome --> TinyProxy
    Chrome --> FileSystem
    Jupyter --> FileSystem
    NodeJS --> FileSystem
    Tmux --> FileSystem
    CodeServer --> FileSystem
    
    AuthBackend -. "validates" .-> Nginx
```

**Sources:** [website/docs/en/blog/announcing-0.mdx:113-128](), [website/docs/zh/blog/announcing-0.mdx:113-128](), [README.md:253-265]()

## Port Mapping and Service Registry

The container exposes a single public port (8080 by default). Internal traffic is routed by Nginx to the appropriate service based on the request path:

| Service | Internal Port | Access Path | Purpose |
|---------|--------------|-------------|---------|
| **Nginx Gateway** | 8080 | `/` | Main entry point and reverse proxy [website/docs/en/blog/announcing-0.mdx:68-68]() |
| **auth-backend** | 8081 | `/tickets` | JWT validation and short-lived ticket issuance [website/docs/en/blog/announcing-0.mdx:69-69]() |
| **gem-server** | 8088 | `/v1/*` | Aggregates all REST API service endpoints [website/docs/zh/blog/announcing-0.mdx:126-128]() |
| **mcp-hub** | 8079 | `/mcp` | Aggregates multiple internal MCP servers [README.md:56-56]() |
| **sandbox-service** | 8091 | Internal | Manages shell and file system logic [website/docs/zh/blog/announcing-0.mdx:126-128]() |
| **Chrome Debug** | 9222 | `/v1/browser/info` | Direct CDP WebSocket endpoint for tools like Playwright [website/docs/zh/blog/announcing-0.mdx:148-152]() |
| **websockify** | 6080 | `/vnc/*` | Proxies WebSocket traffic to the internal VNC server [README.md:54-54]() |
| **code-server** | 8200 | `/code-server/*` | Browser-based VSCode IDE [README.md:55-55]() |
| **jupyter-lab** | 8888 | `/jupyter/*` | Interactive Jupyter Notebook interface [website/docs/zh/guide/start/quick-start.mdx:311-311]() |
| **tinyproxy** | 8118 | Internal | Forward proxy for controlled browser network access [website/docs/en/blog/announcing-0.mdx:68-68]() |

**Sources:** [README.md:52-57](), [website/docs/en/blog/announcing-0.mdx:61-70](), [website/docs/zh/blog/announcing-0.mdx:126-128]()

## Component Responsibilities

### Gateway Layer
- **Nginx**: Handles routing, subpath proxies (`/proxy/{port}`), and subdomain mapping (`${port}-${domain}`) for previewing web apps developed inside the sandbox [website/docs/en/blog/announcing-0.mdx:68-68]().
- **auth-backend**: Manages security via JWT Bearer tokens and provides "Short-Lived Tickets" for interfaces like VNC that cannot natively send HTTP headers [website/docs/en/blog/announcing-0.mdx:69-69]().

### API Layer
- **gem-server**: Acts as the primary REST interface, routing requests to specific logic handlers for browser, file, and code operations [website/docs/zh/blog/announcing-0.mdx:126-128]().
- **mcp-hub**: Implements the Model Context Protocol, allowing agents to discover tools from various internal servers (e.g., `mcp-browser`, `mcp-shell`) through a single endpoint [README.md:191-200]().

### Execution Layer
- **sandbox-service**: Executes system-level commands and file manipulations, often interacting with `tmux` for session persistence [website/docs/zh/blog/announcing-0.mdx:126-128]().
- **Chrome/X11**: Provides the browser runtime. Supports both standard CDP commands and high-level "GUI actions" (simulated human-like mouse/keyboard events) via the X11 display [website/docs/zh/blog/announcing-0.mdx:131-135]().

**Sources:** [README.md:58-75](), [website/docs/en/blog/announcing-0.mdx:61-70](), [website/docs/zh/blog/announcing-0.mdx:131-210]()

## Deployment and Runtime

### Container Distribution
The sandbox is distributed as a single Docker image:
- **GHCR**: `ghcr.io/agent-infra/sandbox:latest` [README.md:35-35]().
- **Volces (China Mirror)**: `enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest` [README.md:41-41]().

### Launch Requirements
```bash
docker run --security-opt seccomp=unconfined \
  --rm -it -p 8080:8080 \
  ghcr.io/agent-infra/sandbox:latest
```
- **Security Options**: `--security-opt seccomp=unconfined` is mandatory for the Chrome sandbox to initialize correctly inside the container [README.md:35-35]().
- **Resources**: A minimum of 2GB RAM is required for stable operation of the full service stack [website/docs/en/guide/start/quick-start.mdx:10-10]().

**Sources:** [README.md:30-50](), [website/docs/en/guide/start/quick-start.mdx:7-19]()

## Intent-to-Code Mapping

The following diagram bridges the "Natural Language Space" (agent intents) to the "Code Entity Space" (specific SDK and API components):

**Mapping Agent Intent to Code Entities**
```mermaid
graph LR
    subgraph "AgentIntents" ["Natural Language Space (Agent)"]
        Intent_Shell["'List files in home'"]
        Intent_File["'Read .bashrc content'"]
        Intent_Browser["'Take a screenshot'"]
        Intent_Code["'Convert HTML to MD'"]
    end
    
    subgraph "CodeEntities" ["Code Entity Space (Sandbox)"]
        SDK_Shell["client.shell.exec_command()"]
        SDK_File["client.file.read_file()"]
        SDK_Browser["client.browser.screenshot()"]
        SDK_Jupyter["client.jupyter.execute_code()"]
        
        API_Shell["POST /v1/shell/exec"]
        API_File["POST /v1/file/read"]
        API_Browser["GET /v1/browser/screenshot"]
        API_Jupyter["POST /v1/jupyter/execute"]
    end
    
    Intent_Shell --> SDK_Shell
    Intent_File --> SDK_File
    Intent_Browser --> SDK_Browser
    Intent_Code --> SDK_Jupyter
    
    SDK_Shell --> API_Shell
    SDK_File --> API_File
    SDK_Browser --> API_Browser
    SDK_Jupyter --> API_Jupyter
```

**Sources:** [README.md:76-159](), [website/docs/en/guide/start/quick-start.mdx:66-154]()

## Capabilities Matrix

| Category | Key Features | Primary Endpoints | SDK Module |
|----------|--------------|-------------------|------------|
| **Browser** | CDP, GUI actions, VNC, Screenshots | `/v1/browser/*` | `client.browser` |
| **Shell** | Tmux sessions, command execution | `/v1/shell/*` | `client.shell` |
| **File** | CRUD, search, str_replace_editor | `/v1/file/*` | `client.file` |
| **Code** | Jupyter (Stateful), Node.js | `/v1/jupyter/*` | `client.jupyter` |
| **MCP** | Tool discovery, Server aggregation | `/mcp` | `client.mcp` |

**Sources:** [README.md:161-200](), [website/docs/en/guide/start/quick-start.mdx:303-312]()

---

# Page: Getting Started

# Getting Started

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



This guide provides an overview of deploying and accessing the AIO Sandbox environment. The sandbox is distributed as a Docker container that runs all components in a unified environment with a shared file system at `/home/gem`.

Getting started involves three main steps:
1. **Deployment** - Running the Docker container locally or on cloud platforms
2. **Access** - Connecting through SDKs, REST APIs, web interfaces, or MCP protocol
3. **Verification** - Executing commands to confirm functionality

**Navigation:**
- For detailed installation steps, see [Quick Start](#2.1)
- For security configuration, see [Authentication](#2.2)
- For production deployment options, see [Deployment](#7)

This page covers system requirements, installation options, and access patterns. For internal architecture details, see [Core Architecture](#3). For individual feature documentation, see [Features & Services](#4).

**Sources:** [README.md:30-76](), [website/docs/en/guide/start/quick-start.mdx:1-11]()

## System Requirements

The AIO Sandbox requires Docker and sufficient system resources to run browser automation with Chrome, code execution environments (Jupyter, Node.js), and development tools (VSCode Server).

### Resource Requirements

| Resource | Minimum | Recommended | Notes |
|----------|---------|-------------|-------|
| Docker | 19.03+ | Latest stable | Required for `--security-opt seccomp=unconfined` |
| RAM | 2 GB | 4-8 GB | Browser automation requires additional memory |
| CPU | 2 cores | 4+ cores | Concurrent operations benefit from more cores |
| Disk | 5 GB | 10+ GB | For Docker image, runtime data, and file operations |
| Network Port | 8080 (default) | - | Configurable via `-p` host port mapping |

### Security Configuration

The container requires `--security-opt seccomp=unconfined` to enable Chrome browser features. This security option is mandatory and included in all deployment commands: [README.md:35-35](), [website/docs/en/guide/start/quick-start.mdx:18-18]().

For production environments, the sandbox also supports JWT-based authentication. See [Authentication](#2.2) for configuration details.

**Sources:** [README.md:30-50](), [docker-compose.yaml:5-12](), [website/docs/en/guide/start/quick-start.mdx:8-11]()

## Installation Options

The AIO Sandbox supports three deployment methods, each optimized for different use cases.

### Overview of Deployment Methods

| Method | Use Case | Command | Details |
|--------|----------|---------|---------|
| **Docker Run** | Quick testing, development | `docker run --security-opt seccomp=unconfined -p 8080:8080 ghcr.io/agent-infra/sandbox:latest` | See [Quick Start](#2.1) |
| **Docker Compose** | Persistent configuration, production | `docker-compose up` | See [Docker Compose](#7.2) |
| **Cloud Platforms** | Remote provisioning, scaling | Python SDK with providers | See [Volcengine VEFAAS Provider](#7.4) |

### Container Registries

The sandbox image is available from two registries:

**International (GitHub Container Registry):**
```bash
ghcr.io/agent-infra/sandbox:latest
ghcr.io/agent-infra/sandbox:1.0.0.150  # Specific version
```
[README.md:35-47](), [website/docs/en/guide/start/quick-start.mdx:18-34]()

**China Mainland (Volcengine Registry):**
```bash
enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest
enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:1.0.0.150
```
[README.md:41-49](), [website/docs/en/guide/start/quick-start.mdx:26-37]()

The registries are synchronized via GitHub Actions workflow. See [Image Registries & CI/CD](#7.5) for details.

### Container Startup Output

After starting the container, the following banner appears in the terminal:

```
🚀 AIO(All-in-One) Agent Sandbox Environment
📦 Image Version: 1.0.0.93
🌈 Dashboard: http://localhost:8080/index.html
🔌 MCP: http://localhost:8080/mcp
📚 Documentation: http://localhost:8080/v1/docs
```
[website/docs/en/guide/start/quick-start.mdx:59-64]()

The container is ready when all services report as started. Internal services run on ports defined in [docker-compose.yaml:25-42]() but are exposed through a unified Nginx gateway on port 8080.

**Sources:** [README.md:30-50](), [website/docs/en/guide/start/quick-start.mdx:14-64](), [docker-compose.yaml:1-42]()

## Container Architecture Overview

The AIO Sandbox container packages multiple services into a single unified environment. Understanding this architecture helps when choosing access methods.

**Title: AIO Sandbox Container Structure**

```mermaid
graph TB
    subgraph Container["AIO Sandbox Container"]
        subgraph Gateway["Gateway Layer :8080"]
            Nginx["nginx<br/>HTTP router and auth"]
        end
        
        subgraph APIs["REST API Endpoints"]
            SandboxAPI["/v1/sandbox<br/>get_context()"]
            ShellAPI["/v1/shell/exec<br/>exec_command()"]
            FileAPI["/v1/file/read, /v1/file/write<br/>read_file(), write_file()"]
            BrowserAPI["/v1/browser/screenshot<br/>screenshot()"]
            JupyterAPI["/v1/jupyter/execute<br/>execute_code()"]
            NodeAPI["/v1/nodejs/execute<br/>execute_nodejs_code()"]
        end
        
        subgraph Web["Web Interfaces"]
            Dashboard["/index.html<br/>Unified dashboard"]
            VNC["/vnc/<br/>Remote desktop"]
            CodeServer["/code-server/<br/>VSCode IDE"]
            JupyterUI["/jupyter/<br/>Jupyter Lab"]
        end
        
        subgraph MCP["MCP Protocol"]
            MCPHub["/mcp<br/>MCP server aggregator"]
        end
        
        subgraph Runtime["Execution Environment"]
            Chrome["Chrome Browser<br/>:9222 BROWSER_REMOTE_DEBUGGING_PORT"]
            Tmux["tmux<br/>Shell sessions"]
            JupyterKernel["Jupyter Kernels<br/>:8888 JUPYTER_LAB_PORT"]
            NodeRuntime["Node.js v22<br/>JavaScript execution"]
            FileSystem["/home/gem<br/>Shared file system WORKSPACE"]
        end
    end
    
    Nginx --> APIs
    Nginx --> Web
    Nginx --> MCP
    
    APIs --> Runtime
    Web --> Runtime
    MCP --> Runtime
    
    Runtime --> FileSystem
```

**Key architectural features:**

1. **Single Port Exposure**: All services are accessed through port 8080 (defined as `PUBLIC_PORT` in [docker-compose.yaml:27-27]()) via Nginx reverse proxy.
2. **Unified File System**: `/home/gem` (defined as `WORKSPACE` in [docker-compose.yaml:19-19]()) is shared across all components (Browser downloads, Shell operations, Jupyter execution, File API).
3. **Multiple Protocols**: REST API (`/v1/*`), WebSocket (MCP), and CDP (Chrome DevTools Protocol).
4. **Integrated Services**: Browser, Shell, File, Jupyter, Node.js, and development tools run in the same container.

This unified architecture eliminates data transfer complexity between separate sandboxes. Files downloaded by the browser are immediately accessible to shell commands, Jupyter notebooks, and the File API.

**Sources:** [README.md:58-76](), [docker-compose.yaml:1-50](), [website/docs/en/guide/start/quick-start.mdx:148-151]()

## Access Methods

The AIO Sandbox provides four distinct access methods, each optimized for different use cases.

**Title: Access Methods and Integration Patterns**

```mermaid
graph TB
    subgraph Clients["Client Applications"]
        PythonApp["Python Scripts<br/>agent_sandbox.Sandbox"]
        JSApp["JavaScript/TypeScript Apps<br/>@agent-infra/sandbox"]
        HTTPClient["HTTP Clients<br/>curl, Postman"]
        WebBrowser["Web Browser<br/>Human interaction"]
        AIAgent["AI Agents<br/>LangChain, OpenAI"]
    end
    
    subgraph AccessLayer["Access Layer :8080"]
        SDK["SDK Layer<br/>pip install agent-sandbox<br/>npm install @agent-infra/sandbox"]
        REST["REST API<br/>/v1/shell/exec<br/>/v1/file/read<br/>/v1/browser/screenshot"]
        WebUI["Web Interfaces<br/>/index.html<br/>/vnc/<br/>/code-server/"]
        MCPProto["/mcp Protocol<br/>WebSocket connection<br/>JSON-RPC tools"]
    end
    
    subgraph Container["Sandbox Container"]
        NginxGateway["nginx :8080<br/>Reverse proxy + JWT auth"]
        APIServices["API Services<br/>Shell, File, Browser<br/>Jupyter, Node.js"]
        WebServers["Web Servers<br/>VNC, Code Server<br/>Jupyter Lab"]
        MCPHub["MCP Hub :8079 MCP_HUB_PORT"]
    end
    
    PythonApp --> SDK
    JSApp --> SDK
    HTTPClient --> REST
    WebBrowser --> WebUI
    AIAgent --> MCPProto
    AIAgent --> SDK
    
    SDK --> REST
    REST --> NginxGateway
    WebUI --> NginxGateway
    MCPProto --> NginxGateway
    
    NginxGateway --> APIServices
    NginxGateway --> WebServers
    NginxGateway --> MCPHub
```

### 1. SDK-Based Access (Recommended for Applications)

Type-safe client libraries provide programmatic access with IDE autocomplete and compile-time validation.

**Available SDKs:**

| Language | Package | Installation | Client Class |
|----------|---------|--------------|--------------|
| Python | `agent-sandbox` | `pip install agent-sandbox` | `Sandbox`, `AsyncSandbox` |
| JavaScript/TypeScript | `@agent-infra/sandbox` | `npm install @agent-infra/sandbox` | `Sandbox` |
| Go | `sandbox-sdk-go` | `go get github.com/agent-infra/sandbox-sdk-go` | `Client` |

[README.md:78-107](), [website/docs/en/guide/start/quick-start.mdx:66-83]()

**Python Example:**
```python
from agent_sandbox import Sandbox

client = Sandbox(base_url="http://localhost:8080")
result = client.shell.exec_command(command="ls -la")
```
[README.md:116-125](), [website/docs/en/guide/start/quick-start.mdx:109-112]()

The Python SDK includes modules for `browser`, `shell`, `file`, `jupyter`, `nodejs`, and `mcp` operations. See [Python SDK](#5.1) for complete documentation.

**TypeScript Example:**
```typescript
import { Sandbox } from '@agent-infra/sandbox';

const client = new Sandbox({ baseURL: 'http://localhost:8080' });
const result = await client.shell.exec({ command: 'ls -la' });
```
[README.md:139-147](), [website/docs/en/guide/start/quick-start.mdx:79-79]()

The JavaScript SDK provides dual CJS/ESM support and includes the `providers` module for cloud deployment. See [TypeScript/JavaScript SDK](#5.2) for details.

### 2. REST API Access (Direct HTTP Integration)

The REST API is exposed at `/v1/*` endpoints with OpenAPI specification available at `http://localhost:8080/v1/docs`.

**Core Endpoints:**

| Endpoint | Method | SDK Method | Purpose |
|----------|--------|------------|---------|
| `/v1/sandbox` | GET | `sandbox.get_context()` | Retrieve environment info |
| `/v1/shell/exec` | POST | `shell.exec_command()` | Execute shell command |
| `/v1/file/read` | POST | `file.read_file()` | Read file contents |
| `/v1/file/write` | POST | `file.write_file()` | Write file contents |
| `/v1/browser/screenshot` | GET | `browser.screenshot()` | Capture browser screenshot |
| `/v1/browser/info` | GET | `browser.get_info()` | Get CDP URL and viewport |
| `/v1/jupyter/execute` | POST | `jupyter.execute_code()` | Execute Python code |
| `/v1/nodejs/execute` | POST | `nodejs.execute_nodejs_code()` | Execute JavaScript code |

[website/docs/en/guide/start/quick-start.mdx:118-236]()

**Example with curl:**
```bash
curl -X POST http://localhost:8080/v1/shell/exec \
  -H 'Content-Type: application/json' \
  -d '{"command": "ls -la"}'
```
[website/docs/en/guide/start/quick-start.mdx:118-125]()

See [REST API Overview](#3.2) for complete endpoint documentation and request/response schemas.

### 3. Web Interface Access (Human Interaction)

Browser-based interfaces provide visual interaction and debugging capabilities.

| URL Path | Service | Purpose |
|----------|---------|---------|
| `/index.html` | Dashboard | Unified tabbed interface |
| `/v1/docs` | API Documentation | Interactive OpenAPI/Swagger UI |
| `/vnc/index.html?autoconnect=true` | VNC Client | Remote desktop with Chrome browser |
| `/code-server/` | VSCode Server | Full IDE with file system access |
| `/jupyter/` | Jupyter Lab | Notebook interface for Python |
| `/terminal` | Web Terminal | Terminal emulator in browser |
| `/mcp` | MCP Hub | Directory of MCP servers |

[README.md:52-56](), [website/docs/en/guide/start/quick-start.mdx:303-312]()

The Dashboard at `/index.html` provides tabs for Code, Browser, Terminal, and Jupyter, allowing quick switching between development modes. See [Dashboard UI](#4.8) for details.

### 4. Model Context Protocol (MCP) Access (AI Agent Integration)

The Model Context Protocol hub at `/mcp` aggregates multiple MCP servers, providing tool-based access for AI agents.

**Pre-configured MCP Servers:**

| Server Name | Port | Purpose |
|-------------|------|---------|
| `browser` | 8100 | `MCP_SERVER_BROWSER_PORT` for web automation |
| `markitdown` | 8101 | `MCP_SERVER_MARKITDOWN_PORT` for doc processing |
| `chrome-devtools` | 8102 | `MCP_SERVER_CHROME_DEVTOOLS_PORT` for CDP tools |

[docker-compose.yaml:35-38](), [README.md:191-200]()

The MCP Hub uses JSON-RPC over WebSocket and supports tool filtering by namespace. See [Model Context Protocol (MCP)](#3.3) for architecture and [MCP Client Usage](#6.4) for integration examples.

**Sources:** [README.md:76-159](), [README.md:267-287](), [website/docs/en/guide/start/quick-start.mdx:66-323](), [docker-compose.yaml:1-50]()

## Getting Started Workflow

The typical workflow for getting started with AIO Sandbox follows these steps:

**Title: Getting Started Process Flow**

```mermaid
graph TD
    Start["Start: Install Docker"] --> Deploy["Deploy Container<br/>docker run or docker-compose up"]
    Deploy --> Verify["Verify Container<br/>Check banner output<br/>Access http://localhost:8080"]
    Verify --> InstallSDK["Install SDK<br/>pip install agent-sandbox"]
    InstallSDK --> InitClient["Initialize Client<br/>Sandbox(base_url='...')"]
    InitClient --> TestOps["Test Operations<br/>shell.exec_command()<br/>file.read_file()<br/>browser.screenshot()"]
    TestOps --> UseCase["Choose Integration Path"]
    
    UseCase --> DirectSDK["Direct SDK Usage<br/>Python/JS applications"]
    UseCase --> RESTAPI["REST API Integration<br/>Custom HTTP clients"]
    UseCase --> WebUI["Web Interface<br/>Manual interaction"]
    UseCase --> MCPTools["MCP Tools<br/>AI agent frameworks"]
    
    DirectSDK --> Develop["Develop Application"]
    RESTAPI --> Develop
    WebUI --> Debug["Debug & Monitor"]
    MCPTools --> Develop
    
    Debug --> Develop
    Develop --> Production["Production Deployment<br/>Docker Compose or Cloud"]
```

### Step 1: Deploy the Container

Run the Docker container to start all services. For detailed instructions, see [Quick Start](#2.1).

**Minimal deployment:**
```bash
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 \
  ghcr.io/agent-infra/sandbox:latest
```
[README.md:35-35](), [website/docs/en/guide/start/quick-start.mdx:18-18]()

### Step 2: Verify Container Status

Confirm the container is running by:
1. Checking the ASCII banner output in the terminal [website/docs/en/guide/start/quick-start.mdx:52-57]()
2. Accessing `http://localhost:8080/index.html` in a browser [website/docs/en/guide/start/quick-start.mdx:61-61]()
3. Verifying the API documentation at `http://localhost:8080/v1/docs` [website/docs/en/guide/start/quick-start.mdx:63-63]()

### Step 3: Install SDK and Test Operations

Install the SDK for your preferred language and execute test commands:

**Python:**
```python
from agent_sandbox import Sandbox

client = Sandbox(base_url="http://localhost:8080")
# Test shell execution
result = client.shell.exec_command(command="echo 'Hello from sandbox'")
print(result.data.output)
```
[website/docs/en/guide/start/quick-start.mdx:91-112]()

**TypeScript:**
```typescript
import { Sandbox } from '@agent-infra/sandbox';

const client = new Sandbox({ baseURL: 'http://localhost:8080' });
// Test file operations
const content = await client.file.read({ path: '/home/gem/.bashrc' });
```
[README.md:140-151]()

### Step 4: Choose Integration Path

Based on your use case, select the appropriate access method:
- **Application Development**: Use SDK for type-safe programmatic access
- **Custom Integration**: Use REST API for language-agnostic HTTP integration
- **Debugging/Monitoring**: Use Web UI for visual interaction
- **AI Agent Tools**: Use MCP protocol for standardized tool interfaces

For detailed examples, see:
- [Quick Start](#2.1) for step-by-step setup
- [SDK Reference](#5) for SDK documentation
- [AI Agent Integration](#6) for framework-specific examples

**Sources:** [README.md:30-159](), [website/docs/en/guide/start/quick-start.mdx:1-330]()

## Next Steps

After completing initial setup and verification:

- **Step-by-step deployment:** See [Quick Start](#2.1) for detailed installation instructions
- **Security configuration:** See [Authentication](#2.2) for JWT setup and VNC ticketing
- **Feature exploration:** See [Features & Services](#4) for detailed capability documentation
- **SDK integration:** See [SDK Reference](#5) for complete API documentation
- **AI agent integration:** See [AI Agent Integration](#6) for framework-specific examples
- **Production deployment:** See [Deployment](#7) for Kubernetes and cloud platform setup

## Interaction Pattern Summary

```mermaid
graph TB
    subgraph "User Actions"
        Deploy["1. Deploy Container<br/>docker run or docker-compose up"]
        Install["2. Install SDK<br/>pip install agent-sandbox"]
        Initialize["3. Initialize Client<br/>Sandbox(base_url='http://localhost:8080')"]
        Verify["4. Verify Operations<br/>shell.exec_command('ls')"]
    end
    
    subgraph "Sandbox Container"
        Startup["Container Startup<br/>Port 8080 exposed"]
        Services["Services Ready<br/>Shell, Browser, File, Jupyter"]
        RESTAPI["REST API<br/>/v1/* endpoints"]
        WebUI["Web Interfaces<br/>Dashboard, VNC, VSCode"]
    end
    
    subgraph "Development Workflow"
        Iterate["Iterate on Tasks<br/>Execute commands<br/>Automate browser<br/>Run code"]
        Data["Persistent Data<br/>Files in /home/gem<br/>Shared across services"]
        Integration["Integration<br/>Connect to AI agents<br/>Wrap in tools<br/>Use with frameworks"]
    end
    
    Deploy --> Startup
    Startup --> Services
    Install --> Initialize
    Initialize --> RESTAPI
    Initialize --> WebUI
    Services --> RESTAPI
    Services --> WebUI
    Verify --> Iterate
    RESTAPI --> Iterate
    WebUI --> Iterate
    Iterate --> Data
    Data --> Integration
```

**Sources:** [README.md:1-473](), [docker-compose.yaml:1-50](), [website/docs/en/guide/start/quick-start.mdx:1-331]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [sdk/python/README.md](sdk/python/README.md)
- [website/docs/en/guide/basic/browser.mdx](website/docs/en/guide/basic/browser.mdx)
- [website/docs/en/guide/basic/code-execution.mdx](website/docs/en/guide/basic/code-execution.mdx)
- [website/docs/en/guide/basic/file.mdx](website/docs/en/guide/basic/file.mdx)
- [website/docs/en/guide/basic/sandbox.mdx](website/docs/en/guide/basic/sandbox.mdx)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/zh/guide/basic/browser.mdx](website/docs/zh/guide/basic/browser.mdx)
- [website/docs/zh/guide/basic/sandbox.mdx](website/docs/zh/guide/basic/sandbox.mdx)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This page provides step-by-step instructions for running AIO Sandbox, accessing its web interfaces, and executing your first operations via REST API and SDK. By the end of this guide, you will have a running sandbox instance and will have executed shell commands, file operations, and browser automation tasks.

For authentication configuration and JWT setup, see **Authentication (2.2)**. For detailed SDK documentation, see **Python SDK (5.1)** and **TypeScript/JavaScript SDK (5.2)**. For deployment options beyond local Docker, see **Docker Deployment (7.1)**.

## Prerequisites

Before starting, ensure you have:

- [Docker](https://www.docker.com/get-started/) installed on your system [website/docs/en/guide/start/quick-start.mdx:9]()
- At least 2GB of available RAM [website/docs/en/guide/start/quick-start.mdx:10]()
- Port 8080 available (or ability to map to an alternative port) [website/docs/en/guide/start/quick-start.mdx:40-45]()

**Sources:** [README.md:1-28](), [website/docs/en/guide/start/quick-start.mdx:8-10]()

## Installation

### Pull and Run the Container

The quickest way to start AIO Sandbox is with a single Docker command. The `--security-opt seccomp=unconfined` flag is required for proper browser and shell functionality.

**For global users:**
```bash
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 ghcr.io/agent-infra/sandbox:latest
```

**For users in mainland China (faster mirror):**
```bash
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest
```

### Version-Specific Installation

To use a specific version (e.g., `1.0.0.150`):

```bash
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 ghcr.io/agent-infra/sandbox:1.0.0.150

# or China mirror
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:1.0.0.150
```

### Alternative Port Mapping

If port 8080 is occupied, use the `-p` flag to map to a different host port:

```bash
docker run --security-opt seccomp=unconfined --rm -it -p 3000:8080 ghcr.io/agent-infra/sandbox:latest
# Access via http://localhost:3000
```

**Sources:** [README.md:29-50](), [website/docs/en/guide/start/quick-start.mdx:14-45]()

## Startup Verification

Upon successful startup, you will see the ASCII logo in your terminal:

```
 █████╗ ██╗ ██████╗     ███████╗ █████╗ ███╗   ██╗██████╗ ██████╗  ██████╗ ██╗  ██╗
██╔══██╗██║██╔═══██╗    ██╔════╝██╔══██╗████╗  ██║██╔══██╗██╔══██╗██╔═══██╗╚██╗██╔╝
███████║██║██║   ██║    ███████╗███████║██╔██╗ ██║██║  ██║██████╔╝██║   ██║ ╚███╔╝
██╔══██║██║██║   ██║    ╚════██║██╔══██║██║╚██╗██║██║  ██║██╔══██╗██║   ██║ ██╔██╗
██║  ██║██║╚██████╔╝    ███████║██║  ██║██║ ╚████║██████╔╝██████╔╝╚██████╔╝██╔╝ ██╗
╚═╝  ╚═╝╚═╝ ╚═════╝     ╚══════╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═════╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═╝

🚀 AIO(All-in-One) Agent Sandbox Environment
📦 Image Version: 1.0.0.150
🌈 Dashboard: http://localhost:8080/index.html
🔌 MCP: http://localhost:8080/mcp
📚 Documentation: http://localhost:8080/v1/docs
```

### Container Initialization Sequence

When the container starts, internal orchestration manages multiple services. An Nginx gateway at port 8080 acts as the reverse proxy routing requests to internal services.

**Natural Language to Code Entity Space: Startup Flow**

```mermaid
graph TB
    START["docker run command"] --> PULL["Pull from registry:<br/>ghcr.io/agent-infra/sandbox"]
    PULL --> INIT["Container init:<br/>user=gem, workspace=/home/gem"]
    INIT --> SUPER["supervisord starts services"]
    
    SUPER --> NGINX["nginx :8080<br/>Gateway & reverse proxy"]
    SUPER --> X11["Xvfb :99<br/>X11 virtual framebuffer"]
    SUPER --> VNC["x11vnc :5900<br/>VNC server on X11"]
    SUPER --> CHROME["chromium --remote-debugging-port=9222<br/>CDP-enabled browser"]
    SUPER --> JUPYTER["jupyter-lab :8888<br/>Python kernels 3.9-3.12"]
    SUPER --> CODESERVER["code-server :8200<br/>VSCode in browser"]
    SUPER --> MCPHUB["mcp-hub :8079<br/>Aggregates MCP servers"]
    SUPER --> TINYPROXY["tinyproxy :8118<br/>Forward proxy"]
    
    NGINX --> ROUTES["Route mapping:<br/>/vnc/* → x11vnc<br/>/code-server/* → :8200<br/>/jupyter/* → :8888<br/>/mcp → :8079<br/>/cdp → :9222"]
    ROUTES --> READY["Service health checks pass"]
    READY --> LOGO["ASCII banner displayed<br/>Container ready"]
```

**Sources:** [README.md:52-63](), [website/docs/en/guide/start/quick-start.mdx:47-64](), [website/docs/en/guide/basic/sandbox.mdx:135-160]()

## Access Points

Once running, the following interfaces are available:

| Service | URL | Description |
|---------|-----|-------------|
| **OpenAPI Documentation** | `http://localhost:8080/v1/docs` | Interactive API documentation [website/docs/en/guide/start/quick-start.mdx:53]() |
| **Dashboard** | `http://localhost:8080/index.html` | Unified web dashboard [website/docs/en/guide/start/quick-start.mdx:61]() |
| **VNC Browser** | `http://localhost:8080/vnc/index.html?autoconnect=true` | Remote desktop access to Chromium [README.md:54]() |
| **VSCode Server** | `http://localhost:8080/code-server/` | Full IDE experience in browser [README.md:55]() |
| **MCP Services** | `http://localhost:8080/mcp` | Model Context Protocol aggregation point [README.md:56]() |
| **Jupyter Lab** | `http://localhost:8080/jupyter` | Interactive Python environment [website/docs/zh/guide/start/quick-start.mdx:311]() |

**Sources:** [README.md:51-56](), [website/docs/en/guide/start/quick-start.mdx:303-312]()

## SDK Installation

### Python SDK

```bash
pip install agent-sandbox
```

### TypeScript/JavaScript SDK

```bash
npm install @agent-infra/sandbox
```

**Sources:** [README.md:75-106](), [website/docs/en/guide/start/quick-start.mdx:66-83]()

## First API Calls

### SDK Client Configuration

#### Python Client Setup

```python
from agent_sandbox import Sandbox

# Initialize synchronous client
client = Sandbox(base_url="http://localhost:8080")

# Get sandbox context to verify connection
context = client.sandbox.get_context()
print(f"Home directory: {context.data.home_dir}")  # Typically /home/gem
```

The `Sandbox` client class provides access to several API modules including `shell`, `file`, `browser`, and `jupyter` [README.md:116-133]().

#### TypeScript Client Setup

```typescript
import { Sandbox } from '@agent-infra/sandbox';

// Initialize client
const sandbox = new Sandbox({ baseURL: 'http://localhost:8080' });

// Verify connection by executing a command
const result = await sandbox.shell.exec({ command: 'ls -la' });
console.log(result.output);
```

**Sources:** [README.md:108-158](), [website/docs/en/guide/start/quick-start.mdx:85-97]()

### REST API Endpoint Structure

The sandbox exposes RESTful endpoints under the `/v1/` namespace.

**Natural Language to Code Entity Space: API Route Map**

```mermaid
graph TB
    BASE["http://localhost:8080"]
    
    BASE --> DOCS["/v1/docs<br/>OpenAPI 3.0 spec"]
    BASE --> SHELL_EP["/v1/shell"]
    BASE --> FILE_EP["/v1/file"]
    BASE --> BROWSER_EP["/v1/browser"]
    BASE --> MCP_EP["/mcp"]
    
    SHELL_EP --> POST_EXEC["POST /exec<br/>→ ExecResult"]
    
    FILE_EP --> POST_READ["POST /read<br/>→ FileContent"]
    FILE_EP --> POST_WRITE["POST /write<br/>→ WriteResult"]
    
    BROWSER_EP --> GET_SCREENSHOT["GET /screenshot<br/>→ image/png"]
    BROWSER_EP --> POST_ACTION["POST /actions<br/>→ ActionResult"]
    BROWSER_EP --> GET_INFO_B["GET /info<br/>→ BrowserInfo"]
```

**Sources:** [website/docs/en/guide/start/quick-start.mdx:118-236](), [website/docs/en/guide/basic/file.mdx:9-100]()

### Shell Command Execution

Execute shell commands using the SDK or direct `curl` calls.

#### Using Python SDK
```python
shell_res = client.shell.exec_command(command="ls -la")
print(shell_res.data.output) # /home/gem
```

#### Using curl
```bash
curl -X 'POST' \
  'http://127.0.0.1:8080/v1/shell/exec' \
  -H 'Content-Type: application/json' \
  -d '{"command": "ls -la"}'
```

**Sources:** [website/docs/en/guide/start/quick-start.mdx:104-128]()

### File Operations

Read and write files in the unified file system at `/home/gem`.

#### Read File
```python
file_res = client.file.read_file(file="/home/gem/.bashrc")
print(file_res.data.content)
```

#### Write File
```python
client.file.write_file(file="/home/gem/test.txt", content="Hello Sandbox")
```

**Sources:** [website/docs/en/guide/start/quick-start.mdx:130-154](), [website/docs/en/guide/basic/file.mdx:58-85]()

### Browser Operations

#### Screenshot Capture
```python
screenshot = client.browser.screenshot()
# Returns raw image/png bytes
```

#### GUI Actions
Perform low-level mouse and keyboard actions. Available actions include `MOVE_TO`, `CLICK`, `TYPING`, and `HOTKEY`.

```python
# Using Python SDK
action_res = client.browser.execute_action_actions_post(
    request=Action_MoveTo(x=100, y=100)
)
```

**Sources:** [website/docs/en/guide/start/quick-start.mdx:156-208](), [website/docs/en/guide/basic/browser.mdx:233-307]()

## Complete Example Workflow

This example demonstrates the unified environment: browser automation via CDP downloads HTML, Jupyter converts it to Markdown, and shell lists the results.

**Data Flow: Unified Environment Integration**

```mermaid
sequenceDiagram
    participant Client
    participant Browser["Browser<br/>(Chromium)"]
    participant FS["Unified File System<br/>(/home/gem)"]
    participant Jupyter["Jupyter Kernel<br/>(Python)"]
    participant Shell["Shell Service"]
    
    Client->>Browser: connect_over_cdp(cdp_url)
    Browser->>Browser: Navigate & Get Content
    Browser-->>Client: HTML Content
    
    Client->>Jupyter: execute_code(markdownify_script)
    Jupyter->>FS: Write site.md
    Jupyter-->>Client: Success
    
    Client->>Shell: exec_command("ls -lh")
    Shell->>FS: Read directory
    Shell-->>Client: File list
```

**Python Implementation:**
```python
import asyncio
from playwright.async_api import async_playwright
from agent_sandbox import Sandbox

async def site_to_markdown():
    c = Sandbox(base_url="http://localhost:8080")
    home_dir = c.sandbox.get_context().data.home_dir

    # 1. Browser: Use Playwright via CDP
    async with async_playwright() as p:
        browser_info = c.browser.get_info().data
        page = await (await p.chromium.connect_over_cdp(browser_info.cdp_url)).new_page()
        await page.goto("https://example.com")
        html = await page.content()

    # 2. Jupyter: Convert HTML to Markdown in-sandbox
    c.jupyter.execute_code(code=f"""
from markdownify import markdownify
with open('{home_dir}/site.md', 'w') as f:
    f.write(markdownify('''{html}'''))
""")

    # 3. Shell: Verify file existence
    res = c.shell.exec_command(command=f"ls -lh {home_dir}/site.md")
    print(res.data.output)

asyncio.run(site_to_markdown())
```

**Sources:** [README.md:202-250](), [website/docs/en/guide/start/quick-start.mdx:238-309]()

## Next Steps

- **Authentication**: Set up JWT tokens for secure access - see **Authentication (2.2)**
- **Unified File System**: Learn how data is shared across services - see **Unified File System (3.4)**
- **MCP Integration**: Use pre-configured tools for AI agents - see **Model Context Protocol (3.3)**
- **SDK Reference**: Deep dive into programmatic control - see **SDK Reference (5)**

**Sources:** [README.md:58-75](), [website/docs/en/guide/start/quick-start.mdx:314-318]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/python/publish.sh](sdk/python/publish.sh)
- [website/docs/en/_nav.json](website/docs/en/_nav.json)
- [website/docs/en/blog/announcing-0.mdx](website/docs/en/blog/announcing-0.mdx)
- [website/docs/en/blog/index.mdx](website/docs/en/blog/index.mdx)
- [website/docs/en/guide/basic/authentication.md](website/docs/en/guide/basic/authentication.md)
- [website/docs/public/images/blog/announcing-0/0.png](website/docs/public/images/blog/announcing-0/0.png)
- [website/docs/public/images/blog/announcing-0/1.png](website/docs/public/images/blog/announcing-0/1.png)
- [website/docs/public/images/blog/announcing-0/10.png](website/docs/public/images/blog/announcing-0/10.png)
- [website/docs/public/images/blog/announcing-0/11.png](website/docs/public/images/blog/announcing-0/11.png)
- [website/docs/public/images/blog/announcing-0/12.png](website/docs/public/images/blog/announcing-0/12.png)
- [website/docs/public/images/blog/announcing-0/13.png](website/docs/public/images/blog/announcing-0/13.png)
- [website/docs/public/images/blog/announcing-0/14.png](website/docs/public/images/blog/announcing-0/14.png)
- [website/docs/zh/blog/announcing-0.mdx](website/docs/zh/blog/announcing-0.mdx)
- [website/docs/zh/guide/basic/_meta.json](website/docs/zh/guide/basic/_meta.json)
- [website/docs/zh/guide/basic/authentication.md](website/docs/zh/guide/basic/authentication.md)
- [website/docs/zh/guide/basic/file.mdx](website/docs/zh/guide/basic/file.mdx)

</details>



This page documents the JWT-based authentication system used to secure all AIO Sandbox endpoints and services. Authentication is optional but recommended for production deployments where user data privacy and access control are required.

## Overview

AIO Sandbox implements a centralized authentication system based on **asymmetric JWT encryption (RS256)**. This design provides unified access control across all sandbox capabilities—REST APIs, MCP servers, WebSocket connections, and web interfaces—without requiring modifications to individual service endpoints. [website/docs/en/blog/announcing-0.mdx:69-69]()

The authentication system supports two access patterns:
1. **Bearer token authentication** via HTTP `Authorization` header for standard API requests. [website/docs/en/guide/basic/authentication.md:36-41]()
2. **Short-lived ticket authentication** via query parameters for scenarios where headers cannot be used, such as VNC or WebSocket connections. [website/docs/en/guide/basic/authentication.md:43-46]()

Sources: [website/docs/en/blog/announcing-0.mdx:69-69](), [website/docs/en/guide/basic/authentication.md:36-46]()

## Architecture

The authentication architecture consists of three main components that work together to validate requests before they reach backend services. The system is implemented at the Nginx reverse proxy layer using the `lua-resty-jwt` module for JWT validation.

### Nginx Gateway Authentication Flow

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        HTTPClient["HTTP Client<br/>curl, SDK, Browser"]
        WSClient["WebSocket Client<br/>wscat, CDP client"]
        VNCClient["VNC Browser Client<br/>noVNC UI"]
    end
    
    subgraph NginxGateway["Nginx Gateway Layer :8080"]
        JWTValidator["lua-resty-jwt Module<br/>RS256 Validation"]
        TicketEndpoint["POST /tickets<br/>Auth Backend Service"]
        PublicKeyEnv["JWT_PUBLIC_KEY<br/>Environment Variable"]
    end
    
    subgraph ProtectedServices["Protected Backend Services"]
        GemServer["GEM Server :8088"]
        SandboxSrv["Sandbox Service :8091"]
        MCPHub["MCP Hub :8079"]
        VNCServer["VNC Server :5900"]
        CodeServer["Code Server :8200"]
    end
    
    subgraph BusinessBackend["Business Backend"]
        PrivateKey["private_key.pem<br/>RSA 2048-bit"]
        JWTIssuer["JWT Token Issuer"]
    end
    
    HTTPClient -->|"Authorization: Bearer JWT"| JWTValidator
    WSClient -->|"?ticket=TICKET"| JWTValidator
    VNCClient -->|"?ticket=TICKET"| JWTValidator
    
    JWTValidator -->|"reads"| PublicKeyEnv
    JWTValidator -->|"valid token"| GemServer
    JWTValidator -->|"valid token"| SandboxSrv
    JWTValidator -->|"valid token/ticket"| MCPHub
    JWTValidator -->|"valid ticket"| VNCServer
    JWTValidator -->|"valid token/ticket"| CodeServer
    
    HTTPClient -->|"POST /tickets + JWT Header"| TicketEndpoint
    TicketEndpoint -->|"validates JWT"| PublicKeyEnv
    TicketEndpoint -->|"JSON response"| HTTPClient
    
    PrivateKey --> JWTIssuer
    JWTIssuer -->|"distributes"| HTTPClient
```

**Component Descriptions:**

| Component | Port | Implementation Detail | Purpose |
|-----------|------|----------------------|---------|
| **lua-resty-jwt** | N/A | Nginx Lua module | Intercepts all incoming requests at port 8080 and validates JWT signatures using RS256. |
| **JWT_PUBLIC_KEY** | N/A | Environment variable | Stores RSA public key (base64-encoded PEM) used to verify token signatures. [website/docs/en/guide/basic/authentication.md:3-3]() |
| **Auth Backend** | N/A | Internal service | Handles `POST /tickets` endpoint for exchanging valid JWTs for short-lived tickets. [website/docs/en/guide/basic/authentication.md:63-71]() |
| **Protected Routes** | Various | Nginx location blocks | Services like `/v1/*`, `/vnc/*`, and `/mcp` that receive requests only after successful validation. [website/docs/en/blog/announcing-0.mdx:63-69]() |

Sources: [website/docs/en/guide/basic/authentication.md:3-3](), [website/docs/en/guide/basic/authentication.md:63-71](), [website/docs/en/blog/announcing-0.mdx:63-69]()

## JWT Token Structure

AIO Sandbox uses **RS256 (RSA Signature with SHA-256)** for asymmetric JWT validation. This allows the business backend to sign tokens with a private key while the sandbox validates them with only the public key. [website/docs/en/guide/basic/authentication.md:22-32]()

### Token Format

**Header:**
```json
{
  "alg": "RS256",
  "typ": "JWT"
}
```

**Payload:**
```json
{
  "exp": 1234567890
}
```
The `exp` (expiration) claim is required. The gateway rejects tokens where `current_time >= exp`. [website/docs/en/guide/basic/authentication.md:28-29]()

Sources: [website/docs/en/guide/basic/authentication.md:22-32]()

## Authentication Flows

The system supports two distinct authentication flows depending on the client's capability to send HTTP headers.

```mermaid
sequenceDiagram
    participant Backend as Business Backend<br/>(Private Key)
    participant Client as HTTP/SDK Client
    participant Gateway as Nginx JWT Gateway<br/>(Public Key Validation)
    participant API as Protected API<br/>/v1/sandbox
    participant Ticket as Ticket Service<br/>/tickets
    participant VNC as VNC Service<br/>/vnc/index.html
    
    Note over Backend,VNC: Flow 1: Header-Based Authentication
    
    Backend->>Client: Issue JWT token
    Client->>Gateway: GET /v1/sandbox<br/>Authorization: Bearer JWT
    Gateway->>Gateway: Validate JWT signature
    alt Valid JWT
        Gateway->>API: Forward request
        API->>Client: 200 OK
    else Invalid
        Gateway->>Client: 401 Unauthorized
    end
    
    Note over Backend,VNC: Flow 2: Ticket-Based Authentication
    
    Backend->>Client: Issue JWT token
    Client->>Ticket: POST /tickets<br/>Authorization: Bearer JWT
    Ticket->>Client: {"ticket": "abc123", "expires_in": 30}
    Client->>VNC: GET /vnc/index.html?ticket=abc123
    Gateway->>Gateway: Validate ticket
    alt Valid Ticket
        Gateway->>VNC: Forward request
        VNC->>Client: Render VNC interface
    else Invalid
        Gateway->>Client: 401 Unauthorized
    end
```

### Flow 1: Header-Based Authentication
Used for standard HTTP API requests. The client includes the token in the `Authorization: Bearer <token>` header. [website/docs/en/guide/basic/authentication.md:36-41]()

### Flow 2: Ticket-Based Authentication
Used for scenarios where headers cannot be sent (e.g., direct browser navigation to VNC or WebSocket connections). 
1. Client exchanges a valid JWT for a short-lived ticket via `POST /tickets`. [website/docs/en/guide/basic/authentication.md:70-71]()
2. Ticket service returns a ticket valid for a short duration (default 30s, configurable via `TICKET_TTL_SECONDS`). [website/docs/en/guide/basic/authentication.md:65-65]()
3. Client appends the ticket as a query parameter: `?ticket=<ticket>`. [website/docs/en/guide/basic/authentication.md:85-85]()

**VNC Double Ticket Requirement:**
VNC requires the ticket to appear twice:
- Main URL: `http://localhost:8080/vnc/index.html?ticket=<ticket>`
- WebSocket path: `&path=websockify%3Fticket%3D${ticket}` [website/docs/en/guide/basic/authentication.md:85-85]()

Sources: [website/docs/en/guide/basic/authentication.md:36-41](), [website/docs/en/guide/basic/authentication.md:63-91]()

## Configuration

### Enabling Authentication

**Step 1: Generate RSA Key Pair** [website/docs/en/guide/basic/authentication.md:7-11]()
```bash
openssl genrsa -out private_key.pem 2048
openssl rsa -in private_key.pem -pubout -out public_key.pem
```

**Step 2: Configure Sandbox with Public Key** [website/docs/en/guide/basic/authentication.md:15-18]()
```bash
export JWT_PUBLIC_KEY=$(cat public_key.pem | base64)
# Start container with this environment variable
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `JWT_PUBLIC_KEY` | None | Base64-encoded RSA public key. If unset, auth is disabled. [website/docs/en/guide/basic/authentication.md:3-3]() |
| `TICKET_TTL_SECONDS` | 30 | Lifetime of tickets issued by `/tickets`. [website/docs/en/guide/basic/authentication.md:65-65]() |

Sources: [website/docs/en/guide/basic/authentication.md:3-18](), [website/docs/en/guide/basic/authentication.md:65-65]()

## Usage Examples

### Making Authenticated API Requests

**Using curl:** [website/docs/en/guide/basic/authentication.md:39-41]()
```bash
curl -X GET "http://localhost:8080/cdp/json/version" \
     -H "Authorization: Bearer ${jwt}"
```

### Using Tickets for VNC Access

**Step 1: Exchange JWT for Ticket** [website/docs/en/guide/basic/authentication.md:70-71]()
```bash
ticket_response=$(curl -X POST "http://localhost:8080/tickets" \
     -H "Authorization: Bearer ${jwt}")
ticket=$(echo "$ticket_response" | jq -r .ticket)
```

**Step 2: Build VNC URL** [website/docs/en/guide/basic/authentication.md:85-85]()
```bash
vnc_url="http://localhost:8080/vnc/index.html?ticket=${ticket}&path=websockify%3Fticket%3D${ticket}"
```

Sources: [website/docs/en/guide/basic/authentication.md:39-41](), [website/docs/en/guide/basic/authentication.md:70-85]()

---

# Page: Core Architecture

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

# Page: System Components

# System Components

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



This document provides a comprehensive overview of the AIO Sandbox's internal architecture, detailing the layered component structure that enables unified execution of browser, shell, file, code execution, and MCP operations within a single container. This page focuses on the static architecture and component relationships.

## Architectural Overview

AIO Sandbox implements a layered architecture where all components run within a single Docker container and share a unified file system at `/home/gem` [docker-compose.yaml:19](). This design eliminates the need for data transfer between separate sandboxes, addressing environment fragmentation.

### Component Hierarchy

```mermaid
graph TB
    subgraph External["External Access :8080"]
        Client["Client Applications<br/>(SDK, HTTP, WebSocket)"]
    end
    
    subgraph Gateway["Gateway Layer"]
        Nginx["Nginx Reverse Proxy"]
        JWTAuth["JWT Authentication Module<br/>JWT_PUBLIC_KEY"]
    end
    
    subgraph APILayer["Core API Services Layer (GEM Server :8088)"]
        SandboxAPI["/v1/sandbox<br/>get_context()"]
        ShellAPI["/v1/shell/*<br/>exec_command()"]
        FileAPI["/v1/file/*<br/>read_file()"]
        JupyterAPI["/v1/jupyter/*<br/>execute_code()"]
        BrowserAPI["/v1/browser/*<br/>screenshot(), actions()"]
    end
    
    subgraph MCPLayer["MCP Layer"]
        MCPHub["MCP Hub :8079<br/>/mcp endpoint"]
        MCPServers["Pre-configured MCP Servers<br/>browser, file, shell, markitdown"]
    end
    
    subgraph Execution["Execution Environments"]
        Chrome["Chrome Browser<br/>CDP :9222"]
        Tmux["Tmux Shell Sessions"]
        JupyterKernels["Jupyter Kernels<br/>Python 3.10+"]
        X11["X11 Display Server"]
    end
    
    subgraph Infrastructure["Infrastructure Layer"]
        FileSystem["Unified File System<br/>WORKSPACE: /home/gem"]
        TinyProxy["TinyProxy :8118<br/>Forward Proxy"]
        VNCServer["VNC Server :5900"]
    end
    
    subgraph WebUI["Web Interfaces Layer"]
        Dashboard["/index.html<br/>Unified Dashboard"]
        VNCWeb["/vnc/<br/>noVNC Web Client"]
        CodeServer["/code-server/<br/>VSCode Server :8200"]
        JupyterWeb["/jupyter/<br/>Jupyter Lab :8888"]
    end
    
    Client --> Nginx
    Nginx --> JWTAuth
    JWTAuth --> SandboxAPI
    JWTAuth --> ShellAPI
    JWTAuth --> FileAPI
    JWTAuth --> JupyterAPI
    JWTAuth --> BrowserAPI
    JWTAuth --> MCPHub
    JWTAuth --> Dashboard
    JWTAuth --> VNCWeb
    JWTAuth --> CodeServer
    JWTAuth --> JupyterWeb
    
    MCPHub --> MCPServers
    
    BrowserAPI --> Chrome
    ShellAPI --> Tmux
    FileAPI --> FileSystem
    JupyterAPI --> JupyterKernels
    
    Chrome --> X11
    X11 --> VNCServer
    VNCServer --> VNCWeb
    
    Tmux --> FileSystem
    JupyterKernels --> FileSystem
    
    Chrome --> TinyProxy
```
Sources: [README.md:52-64](), [docker-compose.yaml:14-39]()

## Gateway Layer

The Gateway Layer provides a unified entry point, routing, and authentication for all sandbox services through an Nginx reverse proxy.

### Nginx Gateway Configuration

Nginx maps external paths to internal service ports. All HTTP/WebSocket traffic enters through port `8080` [docker-compose.yaml:14]().

| Internal Service | External Path | Internal Port | Environment Variable |
|-----------------|---------------|---------------|---------------------|
| Core APIs (GEM) | `/v1/*` | 8088 | `GEM_SERVER_PORT` [docker-compose.yaml:30]() |
| MCP Hub | `/mcp` | 8079 | `MCP_HUB_PORT` [docker-compose.yaml:31]() |
| VNC Web Client | `/vnc/` | 6080 | `WEBSOCKET_PROXY_PORT` [docker-compose.yaml:29]() |
| Code Server | `/code-server/` | 8200 | `CODE_SERVER_PORT` [docker-compose.yaml:34]() |
| Jupyter Lab | `/jupyter/` | 8888 | `JUPYTER_LAB_PORT` [docker-compose.yaml:33]() |
| Dashboard | `/index.html` | 8088 | `GEM_SERVER_PORT` [docker-compose.yaml:30]() |

### Authentication System

The Gateway Layer implements JWT-based access control. When `JWT_PUBLIC_KEY` is set [docker-compose.yaml:17](), the system validates incoming requests. For services like VNC that cannot carry headers, the system provides short-lived tickets via an internal auth backend on port `8081` [docker-compose.yaml:28]().

Sources: [docker-compose.yaml:17, 28-34](), [website/docs/en/guide/start/quick-start.mdx:303-312]()

## Core API Services Layer (GEM Server)

The Core API Services provide programmatic access to all sandbox capabilities. These are primarily served by the GEM Server on port `8088` [docker-compose.yaml:30]().

### API Service Catalog

| API Group | SDK Module | Primary Methods | Purpose |
|-----------|------------|-----------------|---------|
| **Sandbox** | `client.sandbox` | `get_context()` | Retrieve environment context like `home_dir` [README.md:121]() |
| **Shell** | `client.shell` | `exec_command()` | Execute shell commands via tmux sessions [README.md:124]() |
| **File** | `client.file` | `read_file()` | Unified file system I/O at `/home/gem` [README.md:128]() |
| **Browser** | `client.browser` | `screenshot()`, `actions()` | Visual GUI operations and capture [README.md:132]() |
| **Jupyter** | `client.jupyter` | `execute_code()` | Stateful code execution in kernels [website/docs/en/guide/start/quick-start.mdx:275]() |

Sources: [README.md:117-133](), [docker-compose.yaml:19, 30]()

## MCP Layer

The MCP (Model Context Protocol) Layer aggregates multiple tool servers into a single endpoint for AI agents.

### MCP Hub Architecture

```mermaid
graph TB
    subgraph Hub["MCP Hub :8079"]
        Aggregator["MCP Aggregator /mcp"]
    end
    
    subgraph MCPServers["Internal MCP Servers"]
        BrowserMCP["Browser MCP :8100<br/>mcp-server-browser"]
        MarkitdownMCP["Markitdown MCP :8101<br/>mcp-server-markitdown"]
        CDTMCP["Chrome DevTools MCP :8102<br/>mcp-server-chrome-devtools"]
        FileMCP["File MCP Server"]
        ShellMCP["Shell MCP Server"]
    end
    
    Aggregator --> BrowserMCP
    Aggregator --> MarkitdownMCP
    Aggregator --> CDTMCP
    Aggregator --> FileMCP
    Aggregator --> ShellMCP
```
Sources: [docker-compose.yaml:31, 35-38](), [README.md:191-200]()

## Execution Environments

### Browser Stack
Integrates a full browser providing CDP, screenshots, and visual GUI operations.
- **CDP Port**: 9222 (`BROWSER_REMOTE_DEBUGGING_PORT`) [docker-compose.yaml:39]()
- **GUI Actions**: Simulated human behavior (click, scroll, typing) via `client.browser.execute_action_actions_post()` [website/docs/en/guide/start/quick-start.mdx:186]().
- **Display**: Virtual X11 server with resolution controlled by `DISPLAY_WIDTH` and `DISPLAY_HEIGHT` [docker-compose.yaml:23-24]().

### Code Execution
- **Jupyter**: Stateful execution with session persistence on port 8888 [docker-compose.yaml:33]().
- **Shell**: Command execution via `exec_command` [README.md:124]() with persistence in the `/home/gem` workspace [docker-compose.yaml:19]().

### Browser Action Space
The SDK defines the unified action space for GUI operations through specific class entities:

| Action Class | Action Type | Functionality |
|--------------|-------------|---------------|
| `Action_MoveTo` | `MOVE_TO` | Move cursor to `x`, `y` [sdk/python/agent_sandbox/browser/types/action.py:12-15]() |
| `Action_Click` | `CLICK` | Click at `x`, `y` with specific `button` [sdk/python/agent_sandbox/browser/types/action.py:42-47]() |
| `Action_Typing` | `TYPING` | Input `text`, optionally via clipboard [sdk/python/agent_sandbox/browser/types/action.py:162-165]() |
| `Action_Scroll` | `SCROLL` | Scroll by `dx`, `dy` [sdk/python/agent_sandbox/browser/types/action.py:148-150]() |
| `Action_Hotkey` | `HOTKEY` | Press a combination of `keys` [sdk/python/agent_sandbox/browser/types/action.py:219-221]() |

Sources: [sdk/python/agent_sandbox/browser/types/action.py:12-221](), [website/docs/en/guide/start/quick-start.mdx:186-205]()

## Infrastructure & Port Mappings

All services are orchestrated within the container, with critical ports exposed or mapped via Nginx.

| Component | Internal Port | Environment Variable | Purpose |
|-----------|---------------|----------------------|---------|
| Nginx Gateway | 8080 | `PUBLIC_PORT` | Primary external access port [docker-compose.yaml:27]() |
| MCP Hub | 8079 | `MCP_HUB_PORT` | Tool discovery and execution [docker-compose.yaml:31]() |
| GEM Server | 8088 | `GEM_SERVER_PORT` | Core REST API and Dashboard [docker-compose.yaml:30]() |
| TinyProxy | 8118 | `TINYPROXY_PORT` | Forward proxy for browser traffic [docker-compose.yaml:36]() |
| Code Server | 8200 | `CODE_SERVER_PORT` | VSCode IDE interface [docker-compose.yaml:34]() |
| Jupyter Lab | 8888 | `JUPYTER_LAB_PORT` | Interactive notebook environment [docker-compose.yaml:33]() |
| VNC Server | 5900 | `VNC_SERVER_PORT` | Remote desktop for human takeover [docker-compose.yaml:26]() |
| CDP | 9222 | `BROWSER_REMOTE_DEBUGGING_PORT` | Chrome DevTools Protocol [docker-compose.yaml:39]() |

Sources: [docker-compose.yaml:26-39]()

---

# Page: REST API Overview

# REST API Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/js/src/Client.ts](sdk/js/src/Client.ts)
- [sdk/js/src/api/resources/index.ts](sdk/js/src/api/resources/index.ts)
- [sdk/js/src/api/types/index.ts](sdk/js/src/api/types/index.ts)
- [sdk/python/agent_sandbox/__init__.py](sdk/python/agent_sandbox/__init__.py)
- [sdk/python/agent_sandbox/client.py](sdk/python/agent_sandbox/client.py)
- [sdk/python/agent_sandbox/types/__init__.py](sdk/python/agent_sandbox/types/__init__.py)
- [sdk/python/agent_sandbox/types/sandbox_response.py](sdk/python/agent_sandbox/types/sandbox_response.py)
- [sdk/python/agent_sandbox/types/system_env.py](sdk/python/agent_sandbox/types/system_env.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [website/docs/public/v1/openapi.json](website/docs/public/v1/openapi.json)

</details>



This document describes the REST API structure, endpoint organization, and OpenAPI specification that provides programmatic control over the AIO Sandbox environment. For information about MCP protocol integration, see [Model Context Protocol (MCP)](#3.3). For SDK usage details, see [Python SDK](#5.1), [TypeScript/JavaScript SDK](#5.2), and [SDK Architecture](#5.3).

## Purpose and Design

The REST API is the primary programmatic interface for controlling the AIO Sandbox. It exposes HTTP endpoints for shell command execution, file operations, browser automation, code execution, and environment management. All endpoints follow REST conventions and return structured JSON responses with consistent success/error patterns.

The API is versioned under the `/v1/` prefix and documented using OpenAPI 3.1.0 specification, enabling automatic SDK generation for multiple programming languages.

**Sources:** [website/docs/public/v1/openapi.json:1-7](), [sdk/python/pyproject.toml:5-8]()

## API Architecture

### Base URL Structure

```
http://localhost:8080/v1/{resource}/{action}
```

All REST API endpoints are prefixed with `/v1/` to support future versioning. The sandbox container serves the REST API, and additional interfaces such as Jupyter and MCP are also available via specific paths.

**Sources:** [website/docs/public/v1/openapi.json:1-7](), [website/docs/public/v1/openapi.json:9-29]()

### API Version and Metadata

The REST API is implemented as a FastAPI application with OpenAPI 3.1.0 specification. The version is synchronized with the system release.

Title: API Infrastructure Relationship
```mermaid
graph LR
    "FastAPI_Application"["FastAPI Application"]
    "OpenAPI_Spec"["openapi.json v1.4.2"]
    "Endpoints"["/v1/* Endpoints"]
    "Python_SDK"["Python SDK v0.0.27"]
    
    "FastAPI_Application" -->|"generates"| "OpenAPI_Spec"
    "FastAPI_Application" -->|"serves"| "Endpoints"
    "OpenAPI_Spec" -->|"documents"| "Endpoints"
    "OpenAPI_Spec" -->|"defines"| "Python_SDK"
```

**Sources:** [website/docs/public/v1/openapi.json:1-7](), [sdk/python/pyproject.toml:7-8]()

## Endpoint Organization

The REST API is organized into functional domains, each handling a specific aspect of sandbox operations:

| Domain | Prefix | Purpose | Example Endpoints |
|--------|--------|---------|-------------------|
| **Sandbox** | `/v1/sandbox` | Environment info, package listing | `/v1/sandbox`, `/v1/sandbox/packages/python` |
| **Shell** | `/v1/shell` | Command execution, session management | `/v1/shell/exec`, `/v1/shell/kill` |
| **File** | `/v1/file` | File CRUD, search, replace | `/v1/file/read`, `/v1/file/write` |
| **Browser** | `/v1/browser` | Browser control and state | `/v1/browser/info`, `/v1/browser/page/navigate` |
| **Jupyter** | `/v1/jupyter` | Interactive Python execution | `/v1/jupyter/execute`, `/v1/jupyter/sessions` |
| **Node.js** | `/v1/nodejs` | JavaScript code execution | `/v1/nodejs/execute`, `/v1/nodejs/sessions` |
| **MCP** | `/v1/mcp` | Model Context Protocol aggregation | `/v1/mcp/list_tools`, `/v1/mcp/call_tool` |

**Sources:** [website/docs/public/v1/openapi.json:8-220](), [sdk/python/agent_sandbox/client.py:84-102]()

### Endpoint-to-SDK Mapping

The OpenAPI specification uses Fern annotations (`x-fern-sdk-group-name`, `x-fern-sdk-method-name`) to map REST endpoints directly to SDK methods.

Title: Code Entity Space Mapping (API to Python SDK)
```mermaid
graph TB
    subgraph "FastAPI_Routes_openapi_json"
        "SandboxRoute"["/v1/sandbox<br/>group: sandbox<br/>method: get_context"]
        "ShellRoute"["/v1/shell/exec<br/>group: shell<br/>method: exec_command"]
        "NodejsRoute"["/v1/nodejs/execute<br/>group: nodejs<br/>method: execute"]
    end
    
    subgraph "Python_SDK_agent_sandbox_client_py"
        "Sandbox_Client"["Sandbox.sandbox<br/>SandboxClient"]
        "Shell_Client"["Sandbox.shell<br/>ShellClient"]
        "Nodejs_Client"["Sandbox.nodejs<br/>NodejsClient"]
    end
    
    "SandboxRoute" -.->|"maps_to"| "Sandbox_Client"
    "ShellRoute" -.->|"maps_to"| "Shell_Client"
    "NodejsRoute" -.->|"maps_to"| "Nodejs_Client"
```

**Sources:** [sdk/python/agent_sandbox/client.py:105-158](), [website/docs/public/v1/openapi.json:9-27](), [website/docs/public/v1/openapi.json:69-103]()

## OpenAPI Specification

### Specification Location

The complete API specification is available as a static file: [website/docs/public/v1/openapi.json:1-7]().

The specification follows OpenAPI 3.1.0 standard and includes:
- All endpoint paths and HTTP methods.
- Request/response schemas with type definitions.
- Operation IDs for SDK method generation.
- Fern SDK generation annotations.

**Sources:** [website/docs/public/v1/openapi.json:1-7]()

### Fern SDK Generation Annotations

The OpenAPI specification includes Fern-specific extensions that control SDK method generation. For example, the shell execution endpoint:

```json
{
  "/v1/shell/exec": {
    "post": {
      "x-fern-sdk-group-name": "shell",
      "x-fern-sdk-method-name": "exec_command"
    }
  }
}
```

This configuration ensures the Python SDK generates `Sandbox.shell.exec_command()` and the TypeScript SDK generates `SandboxClient.shell.execCommand()`.

**Sources:** [website/docs/public/v1/openapi.json:69-103](), [sdk/python/agent_sandbox/client.py:113-118](), [sdk/js/src/Client.ts:73-75]()

## Core Endpoints by Domain

### Sandbox Domain

Provides environment information and package management. The `SandboxResponse` includes system details like `home_dir` and `version`.

| Endpoint | Method | Purpose | SDK Method |
|----------|--------|---------|------------|
| `/v1/sandbox` | GET | Get sandbox environment context | `get_context()` |
| `/v1/sandbox/packages/python` | GET | List installed Python packages | `get_python_packages()` |
| `/v1/sandbox/packages/nodejs` | GET | List installed Node.js packages | `get_nodejs_packages()` |

**Sources:** [website/docs/public/v1/openapi.json:9-68](), [sdk/python/agent_sandbox/types/sandbox_response.py:10-34]()

### Shell Domain

Manages shell command execution and session lifecycle. Supports multiple sessions and process control.

| Endpoint | Method | Purpose | SDK Method |
|----------|--------|---------|------------|
| `/v1/shell/exec` | POST | Execute command in shell session | `exec_command()` |
| `/v1/shell/view` | POST | View output of shell session | `view()` |
| `/v1/shell/wait` | POST | Wait for process to return | `wait_for_process()` |
| `/v1/shell/kill` | POST | Kill a running process | `kill_process()` |

**Sources:** [website/docs/public/v1/openapi.json:69-220]()

### Response Data Models

All responses are standardized using the `Response` schema, which wraps the actual result data with status information.

Title: Response Schema Hierarchy
```mermaid
graph TD
    "Response_T"["Response[T]"]
    "Response_T" -->|"success"| "Bool"["boolean"]
    "Response_T" -->|"message"| "Str"["string"]
    "Response_T" -->|"data"| "T_Data"["Generic Type T"]
    
    "T_Data" --> "ShellResult"["ShellCommandResult"]
    "T_Data" --> "SandboxData"["SandboxResponse"]
    "T_Data" --> "JupyterResult"["JupyterExecuteResponse"]
```

**Sources:** [sdk/python/agent_sandbox/types/sandbox_response.py:10-25](), [sdk/python/agent_sandbox/types/__init__.py:87-115](), [website/docs/public/v1/openapi.json:83-91]()

### Streaming Responses

The API supports Server-Sent Events (SSE) for real-time output. If the `Accept` header contains `text/event-stream`, the following endpoints provide streaming:

- **Shell execution**: `/v1/shell/exec` streams standard output and error.
- **Shell view**: `/v1/shell/view` streams existing buffer output.

**Sources:** [website/docs/public/v1/openapi.json:73](), [website/docs/public/v1/openapi.json:109]()

---

# Page: Model Context Protocol (MCP)

# Model Context Protocol (MCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/zh/404.md](website/docs/zh/404.md)
- [website/docs/zh/examples/agent.md](website/docs/zh/examples/agent.md)
- [website/docs/zh/examples/index.md](website/docs/zh/examples/index.md)
- [website/docs/zh/examples/terminal.md](website/docs/zh/examples/terminal.md)
- [website/docs/zh/guide/basic/mcp.md](website/docs/zh/guide/basic/mcp.md)
- [website/docs/zh/guide/basic/proxy.md](website/docs/zh/guide/basic/proxy.md)
- [website/docs/zh/guide/basic/shell.md](website/docs/zh/guide/basic/shell.md)
- [website/docs/zh/guide/start/introduction.md](website/docs/zh/guide/start/introduction.md)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



The Model Context Protocol (MCP) implementation in AIO Sandbox provides a standardized interface for AI agents to discover and invoke tools across multiple pre-configured servers. The MCP Hub aggregates browser automation, file operations, shell execution, and document processing capabilities into a unified protocol endpoint at `/mcp` [website/docs/zh/guide/start/introduction.md:10-22]().

For information about direct REST API access to individual services, see [3.2 REST API Overview](). For integration patterns with AI frameworks, see [6.4 MCP Client Usage]().

## Purpose and Architecture

### MCP Hub Service

The MCP Hub acts as a centralized aggregator that unifies multiple specialized MCP servers into a single connection point. It supports both WebSocket and streamable HTTP protocols for real-time communication [website/docs/zh/guide/basic/mcp.md:3-40]().

```mermaid
graph TB
    subgraph "External AI Agents"
        Agent["AI Agent / MCP Client"]
    end
    
    subgraph "AIO Sandbox Container :8080"
        subgraph "Gateway Layer"
            PublicPort["Public Port :8080"]
            Nginx["Nginx Reverse Proxy"]
        end
        
        subgraph "MCP Hub :8079"
            MCPHub["MCP Hub Service<br/>(Aggregator)"]
            ToolRegistry["Tool Registry"]
        end
        
        subgraph "MCP Server Implementations"
            MCPBrowser["MCP Browser Server"]
            MCPShell["MCP Shell Server"]
            MCPFile["MCP File Server"]
            MCPMark["Markitdown Server"]
        end
        
        subgraph "Execution Backends"
            ChromeDebug["Chrome CDP :9222"]
            ShellSessions["Shell Sessions / pty"]
            FileSystem["File System<br/>/home/gem"]
        end
    end
    
    Agent -->|"WS/HTTP /mcp"| PublicPort
    PublicPort --> Nginx
    Nginx --> MCPHub
    
    MCPHub --> ToolRegistry
    
    MCPHub --> MCPBrowser
    MCPHub --> MCPShell
    MCPHub --> MCPFile
    MCPHub --> MCPMark
    
    MCPBrowser --> ChromeDebug
    MCPShell --> ShellSessions
    MCPFile --> FileSystem
    MCPMark --> FileSystem
```
**MCP Hub Architecture and Data Flow**

Sources: [website/docs/zh/guide/basic/mcp.md:3-32](), [website/docs/zh/guide/start/introduction.md:71-85]()

### Service Port Mapping

While the Hub aggregates these services, they are backed by internal components:

| Service | Internal Port | External Path | Purpose |
|---------|--------------|---------------|---------|
| **MCP Hub** | `:8079` | `/mcp` | Aggregated endpoint for all tools [website/docs/zh/guide/start/introduction.md:28-32]() |
| **Terminal WS** | `:8080` | `/v1/shell/ws` | Raw WebSocket Terminal access [website/docs/zh/guide/basic/shell.md:12]() |
| **Chrome CDP** | `:9222` | N/A | Browser automation backend [website/docs/en/guide/start/quick-start.mdx:221-224]() |
| **Code Server** | `:8080` | `/code-server/` | VSCode IDE interface [website/docs/zh/guide/start/quick-start.mdx:309]() |

Sources: [website/docs/zh/guide/start/introduction.md:28-40](), [website/docs/zh/guide/basic/shell.md:7-13](), [website/docs/en/guide/start/quick-start.mdx:221-224]()

## Pre-configured MCP Servers

### Available Toolsets

The AIO Sandbox includes several pre-configured servers available through the Hub [website/docs/zh/guide/basic/mcp.md:11-32]():

| Server | Key Tools | Description |
|--------|-----------|-------------|
| **Browser** | `browser_navigate`, `browser_click`, `browser_screenshot`, `browser_extract` | Web browsing, interaction, and content extraction [website/docs/zh/guide/basic/mcp.md:94-99]() |
| **File** | `file_read`, `file_write`, `file_list`, `file_search`, `file_replace` | Filesystem operations on `/home/gem` [website/docs/zh/guide/basic/mcp.md:101-107]() |
| **Terminal** | `terminal_execute`, `terminal_session`, `terminal_kill` | Shell command execution and process management [website/docs/zh/guide/basic/mcp.md:108-112]() |
| **Markitdown** | `markitdown_convert`, `markitdown_extract` | Document conversion to Markdown [website/docs/zh/guide/basic/mcp.md:113-116]() |

Sources: [website/docs/zh/guide/basic/mcp.md:92-116](), [website/docs/zh/examples/index.md:280-307]()

### Browser Tool Architecture

The browser server provides high-level abstractions over the Chrome DevTools Protocol (CDP) [website/docs/en/guide/start/quick-start.mdx:221-224]().

```mermaid
graph LR
    subgraph "MCP Client Space"
        Agent["AI Agent"]
    end

    subgraph "Code Entity Space"
        MCP_Hub["MCP Hub (/mcp)"]
        Browser_Tool["browser_navigate"]
        Browser_Action["browser_click"]
        CDP_Client["CDP Connection"]
    end

    subgraph "Sandbox Environment"
        Chrome["Chromium Process"]
        VNC["VNC Server (:5900)"]
    end

    Agent --> MCP_Hub
    MCP_Hub --> Browser_Tool
    MCP_Hub --> Browser_Action
    Browser_Tool --> CDP_Client
    Browser_Action --> CDP_Client
    CDP_Client --> Chrome
    Chrome --> VNC
```
**Browser Tool Integration (NL to Code Entity)**

Sources: [website/docs/zh/guide/basic/mcp.md:94-99](), [website/docs/en/guide/start/quick-start.mdx:221-224]()

## Tool Discovery and Interaction

### Discovery Protocol

Agents discover capabilities by querying the Hub. The Hub responds with a list of all tools from all sub-servers [website/docs/zh/examples/agent.md:86-108]().

```python
# Example: Listing tools via JSON-RPC over WebSocket
# website/docs/zh/examples/agent.md:97-107
message = {
    "jsonrpc": "2.0",
    "method": "tools/list",
    "params": {"server": "browser"}, # Optional server filter
    "id": 2
}
```
Sources: [website/docs/zh/examples/agent.md:97-107](), [website/docs/zh/examples/index.md:270-307]()

### Unified File System Integration

A critical feature of the MCP implementation is the shared filesystem. Tools from different servers can interact with the same data at `/home/gem` [website/docs/zh/guide/start/introduction.md:25-27]().

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant Hub as MCP Hub (/mcp)
    participant FS as Filesystem (/home/gem)

    Agent->>Hub: call_tool("browser_navigate", {url: "..."})
    Hub->>Hub: Download file via browser
    Hub->>FS: Write to /home/gem/data.csv
    Agent->>Hub: call_tool("file_read", {path: "data.csv"})
    Hub->>FS: Read /home/gem/data.csv
    FS-->>Hub: File Content
    Hub-->>Agent: Data for analysis
```
**Cross-Server Data Flow**

Sources: [website/docs/zh/guide/start/introduction.md:25-40](), [website/docs/zh/guide/basic/mcp.md:101-107]()

## Implementation Examples

### Python Agent Integration

Agents can interact with the sandbox using standard HTTP/WebSocket clients or the provided SDK [website/docs/zh/examples/agent.md:68-144]().

```python
# website/docs/zh/examples/agent.md:109-123
async def call_tool(self, server_name: str, tool_name: str, arguments: Dict) -> Dict:
    """Execute a tool on a specific MCP server"""
    message = {
        "jsonrpc": "2.0",
        "method": "tools/call",
        "params": {
            "server": server_name,
            "name": tool_name,
            "arguments": arguments
        },
        "id": 3
    }
    await self.websocket.send(json.dumps(message))
    response = await self.websocket.recv()
    return json.loads(response)
```
Sources: [website/docs/zh/examples/agent.md:109-123](), [website/docs/zh/guide/basic/mcp.md:48-63]()

### Shell Session Management

The Terminal MCP server allows for persistent shell interactions and session management [website/docs/zh/guide/basic/shell.md:140-174]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Terminal_Tool["terminal_execute"]
        Session_Tool["terminal_session"]
        WS_Endpoint["/v1/shell/ws"]
        Session_ID["session_id (abc123)"]
    end

    subgraph "System Space"
        PTY["Pseudo-Terminal (PTY)"]
        Bash["Bash Process"]
    end

    Session_Tool --> Session_ID
    Terminal_Tool --> Session_ID
    Session_ID --> WS_Endpoint
    WS_Endpoint --> PTY
    PTY --> Bash
```
**Terminal Session Persistence (NL to Code Entity)**

Sources: [website/docs/zh/guide/basic/shell.md:15-23](), [website/docs/zh/guide/basic/mcp.md:108-112]()

## Error Handling and Performance

### Robustness Patterns

The MCP implementation supports retries and connection pooling to ensure reliable agent workflows [website/docs/zh/guide/basic/mcp.md:168-224]().

- **Timeout Management**: Default 30s timeout for tool execution is recommended [website/docs/zh/guide/basic/mcp.md:185]().
- **Exponential Backoff**: Implementation of retry logic for transient failures [website/docs/zh/guide/basic/mcp.md:212-224]().
- **Connection Pooling**: Use of `httpx.AsyncClient` limits for concurrent tool calls [website/docs/zh/guide/basic/mcp.md:233-252]().

Sources: [website/docs/zh/guide/basic/mcp.md:168-252]()

---

# Page: Unified File System

# Unified File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/en/index.md](website/docs/en/index.md)
- [website/docs/public/icons/mcp.png](website/docs/public/icons/mcp.png)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)
- [website/docs/zh/index.md](website/docs/zh/index.md)

</details>



## Purpose and Scope

The Unified File System is a shared filesystem architecture rooted at `/home/gem` that enables seamless data sharing between all components within the AIO Sandbox container [README.md:70-71](). In traditional agent environments, separate sandboxes for browsing, code execution, and shell operations often require complex data transfer mechanisms like NAS or OSS [README.md:66-69](). 

The AIO Sandbox eliminates this overhead by ensuring that all execution environments—including the Chromium browser, shell sessions, Jupyter kernels, Node.js runtimes, and the VSCode IDE—read from and write to this common filesystem [README.md:163-164](). Files created or downloaded by one component are immediately visible to all others without explicit synchronization [website/docs/en/index.md:25-27]().

## Filesystem Architecture

### Base Directory Structure

The unified file system is primarily located at `/home/gem`, which serves as the default workspace and the home directory for the `gem` user [README.md:121-122]().

```mermaid
graph TB
    subgraph "AIO-Sandbox-Container"
        Root["/"]
        HomeGem["/home/gem (WORKSPACE)"]
        OptGem["/opt/gem (System Binaries)"]
        
        Root --> HomeGem
        Root --> OptGem
    end
    
    subgraph "Shared-Workspace-home-gem"
        UserFiles["User Scripts & Data"]
        BrowserDownloads["Browser Downloads"]
        JupyterOutputs["Jupyter Notebooks/Outputs"]
        VSCConfig[".vscode Settings"]
        
        HomeGem --> UserFiles
        HomeGem --> BrowserDownloads
        HomeGem --> JupyterOutputs
        HomeGem --> VSCConfig
    end
```

**Sources:** [README.md:70-71](), [website/docs/en/guide/start/quick-start.mdx:257](), [website/docs/en/index.md:25-27]()

### Component Access Pattern

The following diagram associates the system components with their corresponding code entities and execution runtimes to illustrate how they interact with the shared storage.

```mermaid
graph LR
    subgraph "Execution-Runtimes"
        Browser["Chromium (CDP)"]
        Shell["Shell (tmux/bash)"]
        Jupyter["Jupyter (ipykernel)"]
        NodeJS["Node.js (v22)"]
        VSCode["Code-Server (IDE)"]
    end
    
    subgraph "Code-Entity-Space"
        FileAPI["client.file.read_file()"]
        ShellAPI["client.shell.exec_command()"]
        JupyterAPI["client.jupyter.execute_code()"]
        BrowserAPI["client.browser.get_info()"]
    end
    
    subgraph "Unified-File-System"
        HomeGem["/home/gem"]
    end
    
    Browser -- "Writes Downloads" --> HomeGem
    Shell -- "Read/Write" --> HomeGem
    Jupyter -- "Persistence" --> HomeGem
    VSCode -- "Edit Workspace" --> HomeGem
    
    FileAPI -- "v1/file/read" --> HomeGem
    ShellAPI -- "CWD: /home/gem" --> HomeGem
    JupyterAPI -- "CWD: /home/gem" --> HomeGem
```

**Sources:** [README.md:116-159](), [website/docs/en/guide/start/quick-start.mdx:100-155](), [website/docs/en/index.md:25-27]()

## Configuration and Persistence

### Environment Variables

The primary working directory is referenced throughout the codebase as the `home_dir` [README.md:121-122](). In a standard deployment, this is fixed to `/home/gem`.

### Volume Mounting for Persistence

To persist data across container restarts, the `/home/gem` directory is typically mounted to a host volume. This allows developers to maintain their workspace, installed dependencies, and generated assets [website/docs/en/index.md:37-39]().

```bash
# Example persistence mount
docker run -v /path/to/local/workdir:/home/gem ...
```

**Sources:** [website/docs/en/index.md:37-42](), [README.md:30-36]()

## Component Integration Details

### Browser File Access
The browser is configured so that any files downloaded via automation or manual interaction are saved directly into the shared workspace [README.md:70-71](). This allows an agent to download a CSV in the browser and immediately process it using a Python script in Jupyter [README.md:203-247]().

### Shell and Terminal Integration
The terminal and shell execution services (`/v1/shell/exec`) default their working directory to `/home/gem` [website/docs/en/guide/start/quick-start.mdx:111-112](). 

### Jupyter & Code Execution
The Jupyter service maintains stateful sessions where the kernel's working directory is the shared filesystem [website/docs/en/guide/start/quick-start.mdx:254-288](). This enables multi-step data science workflows where data is fetched via the browser and analyzed via Python [README.md:203-247]().

```python
# Code execution targeting the shared filesystem
c.jupyter.execute_code(
    code=f"""
with open('{home_dir}/site.md', 'w') as f:
    f.write(md)
"""
)
```

**Sources:** [website/docs/en/guide/start/quick-start.mdx:275-288](), [README.md:121-122]()

### VSCode Server
The integrated Code Server (VSCode) opens `/home/gem` as the default workspace folder, providing a visual interface for managing the files that agents interact with via API [README.md:181-189]().

## Cross-Component Workflow Patterns

The unified filesystem enables complex "Chain of Thought" execution where data flows between different tool categories.

### Workflow: Web Scraping to Markdown
The following sequence shows how the `Sandbox` client coordinates different services using the shared filesystem as a bridge.

```mermaid
sequenceDiagram
    participant Agent as "Agent/SDK"
    participant Browser as "Browser Service"
    participant FS as "/home/gem"
    participant Jupyter as "Jupyter Service"
    participant File as "File Service"

    Agent->>Browser: Navigate & Get HTML
    Browser-->>Agent: HTML Content
    Agent->>Jupyter: Execute markdownify(html)
    Note over Jupyter: Kernel runs in /home/gem
    Jupyter->>FS: Write 'site.md'
    Agent->>File: Read 'site.md'
    FS-->>File: File Data
    File-->>Agent: Markdown content
```

**Sources:** [README.md:203-247](), [website/docs/en/guide/start/quick-start.mdx:240-308]()

## Summary of Shared Access

| Component | Code Reference | Default Path | Access Type |
|-----------|----------------|--------------|-------------|
| **File API** | `client.file` [README.md:128]() | `/home/gem` | CRUD |
| **Shell** | `client.shell` [README.md:124]() | `/home/gem` | Execution CWD |
| **Jupyter** | `client.jupyter` [README.md:275]() | `/home/gem` | Execution CWD |
| **Browser** | `client.browser` [README.md:132]() | `/home/gem` | Download Dir |
| **VSCode** | `code-server` [README.md:55]() | `/home/gem` | Workspace Root |

**Sources:** [README.md:58-74](), [website/docs/en/guide/start/quick-start.mdx:303-312]()

---

# Page: Features & Services

# Features & Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [sdk/python/README.md](sdk/python/README.md)
- [website/docs/en/guide/basic/browser.mdx](website/docs/en/guide/basic/browser.mdx)
- [website/docs/en/guide/basic/code-execution.mdx](website/docs/en/guide/basic/code-execution.mdx)
- [website/docs/en/guide/basic/file.mdx](website/docs/en/guide/basic/file.mdx)
- [website/docs/en/guide/basic/sandbox.mdx](website/docs/en/guide/basic/sandbox.mdx)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/zh/guide/basic/browser.mdx](website/docs/zh/guide/basic/browser.mdx)
- [website/docs/zh/guide/basic/sandbox.mdx](website/docs/zh/guide/basic/sandbox.mdx)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This document provides an overview of the features and services available in the AIO Sandbox. Each service is exposed through REST API endpoints and accessible via the Python, JavaScript, and Go SDKs. For detailed information about individual services, refer to the corresponding child pages: [Shell Execution](#4.1), [File Operations](#4.2), [Browser Automation](#4.3), [Code Execution](#4.4), [Code Server (VSCode)](#4.5), [Proxy Services](#4.6), [Skills System](#4.7), and [Dashboard UI](#4.8).

For information about the REST API structure and authentication, see [REST API Overview](#3.2) and [Authentication](#2.2).

## Service Architecture

The AIO Sandbox integrates multiple development and automation services into a unified container. All services share a common file system at `/home/gem` and communicate through standardized HTTP endpoints under the `/v1` prefix.

### System Mapping Diagram

The following diagram bridges the high-level service names with their specific code identifiers and port mappings.

```mermaid
graph TB
    subgraph "REST API Space (Sandbox Service)"
        SandboxAPI["/v1/sandbox<br/>(get_context)"]
        ShellAPI["/v1/shell/*<br/>(exec_command)"]
        FileAPI["/v1/file/*<br/>(read_file/write_file)"]
        BrowserAPI["/v1/browser/*<br/>(get_info/actions)"]
        JupyterAPI["/v1/jupyter/*<br/>(execute_code)"]
        NodeJSAPI["/v1/nodejs/*<br/>(execute_nodejs_code)"]
    end
    
    subgraph "Internal Entity Space"
        BashSession["Bash Shell<br/>(SessionManager)"]
        ChromeCDP["Chromium<br/>(:9222/cdp)"]
        JupyterKernels["JupyterLab<br/>(:8888)"]
        NodeRuntime["Node.js v22.19.0<br/>(Isolated)"]
        VSCode["Code Server<br/>(:8080/code-server/)"]
        MCPHub["MCP Hub<br/>(:8080/mcp)"]
    end
    
    subgraph "UI Space"
        Dashboard["Dashboard<br/>(/index.html)"]
        VNCUI["noVNC<br/>(/vnc/index.html)"]
        WebTerm["Xterm.js<br/>(/terminal)"]
    end
    
    GemHome[("/home/gem<br/>Unified FS")]
    
    SandboxAPI --> GemHome
    ShellAPI --> BashSession
    FileAPI --> GemHome
    BrowserAPI --> ChromeCDP
    JupyterAPI --> JupyterKernels
    NodeJSAPI --> NodeRuntime
    
    BashSession --> GemHome
    ChromeCDP --> GemHome
    JupyterKernels --> GemHome
    VSCode --> GemHome
    MCPHub --> GemHome
    
    Dashboard --> SandboxAPI
    VNCUI --> ChromeCDP
    WebTerm --> ShellAPI
```

**Sources:** [README.md:58-75](), [website/docs/en/guide/start/quick-start.mdx:303-312](), [website/docs/en/guide/basic/sandbox.mdx:1-96](), [sdk/python/README.md:93-101]()

## Core Services

### Sandbox Information Service

The sandbox information service provides environment metadata, system configuration, and package management capabilities through the `/v1/sandbox` endpoint family.

**Key Endpoints:**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/sandbox` | GET | Retrieve environment context and system info |
| `/v1/sandbox/packages/python` | GET | List installed Python packages |
| `/v1/sandbox/packages/nodejs` | GET | List installed Node.js packages |

**Response Structure:**
The `get_context()` call returns a `SandboxResponse` containing:
- **System Environment**: Kernel version, architecture, and internet status [website/docs/en/guide/basic/sandbox.mdx:138-143]().
- **Development Tools**: Versions for `python3`, `node`, `git`, `gh`, and `uv` [website/docs/en/guide/basic/sandbox.mdx:145-150]().
- **Home Directory**: Standardized at `/home/gem` [website/docs/en/guide/basic/sandbox.mdx:141]().

**Sources:** [website/docs/en/guide/basic/sandbox.mdx:97-220](), [README.md:116-130](), [sdk/python/README.md:14-23]()

### Shell Execution Service

The shell execution service enables command-line operations through Bash shell sessions. It supports both one-off command execution and persistent session management for stateful interactions.

**Key Features:**
- **Stateless Execution**: Using `exec_command` for quick utilities [website/docs/en/guide/start/quick-start.mdx:110-112]().
- **Session Management**: Maintain environment variables and working directories across multiple calls.
- **WebSocket Terminal**: Interactive access via `/terminal` [website/docs/en/guide/basic/sandbox.mdx:39-46]().

For details, see [Shell Execution](#4.1).

**Sources:** [website/docs/en/guide/start/quick-start.mdx:104-128](), [README.md:123-125](), [website/docs/en/guide/basic/sandbox.mdx:38-46]()

### File Operations Service

The file operations service provides comprehensive file system management through REST endpoints at `/v1/file/*`.

**Key Capabilities:**
- **Read/Write**: Basic CRUD with line range support [website/docs/en/guide/basic/file.mdx:11-85]().
- **Search & Find**: Regex-based content searching and glob-based file finding [website/docs/en/guide/basic/file.mdx:114-172]().
- **Shared Access**: Files created via API are immediately visible in the Terminal, VSCode, and Jupyter [website/docs/en/guide/basic/file.mdx:292-303]().

For advanced file manipulation including the `str_replace_editor` tool, see [File Operations](#4.2).

**Sources:** [website/docs/en/guide/basic/file.mdx:1-303](), [README.md:126-129]()

### Browser Automation Service

The browser automation service provides multiple interfaces for controlling a Chrome/Chromium browser instance.

```mermaid
graph LR
    subgraph "API Space"
        InfoCall["client.browser.get_info()"]
        ActionCall["client.browser.execute_action()"]
        ScreenshotCall["client.browser.screenshot()"]
    end
    
    subgraph "Protocol Space"
        CDP["CDP (:9222)"]
        VNC["VNC (:5900)"]
    end
    
    subgraph "Code Entity"
        Playwright["Playwright/Puppeteer"]
        GUIAction["Action_MoveTo/Click/Typing"]
    end
    
    InfoCall --> CDP
    ActionCall --> GUIAction
    GUIAction --> VNC
    CDP --> Playwright
```

**Access Methods:**
1. **CDP**: Connect tools like Playwright via the `cdp_url` [website/docs/en/guide/basic/browser.mdx:19-41]().
2. **GUI Actions**: Visual-based interactions like `MOVE_TO`, `CLICK`, and `TYPING` [website/docs/en/guide/basic/browser.mdx:233-308]().
3. **VNC Access**: Remote desktop at `/vnc/index.html` [website/docs/en/guide/basic/browser.mdx:313-318]().

For details, see [Browser Automation](#4.3).

**Sources:** [website/docs/en/guide/basic/browser.mdx:1-393](), [README.md:170-178](), [website/docs/en/guide/start/quick-start.mdx:156-236]()

### Code Execution Service

The sandbox provides two separate code execution environments: Jupyter kernels for Python and Node.js runtime for JavaScript.

- **Python (Jupyter)**: Supports persistent sessions and rich output (plots, HTML). Available kernels include `python3.9` through `python3.12` [website/docs/en/guide/basic/code-execution.mdx:16-198]().
- **JavaScript (Node.js)**: Stateless execution using Node.js v22.19.0 [website/docs/en/guide/basic/code-execution.mdx:12-14]().

For details, see [Code Execution](#4.4).

**Sources:** [website/docs/en/guide/basic/code-execution.mdx:1-248](), [README.md:226-242]()

### Integrated Development Tools

1. **Code Server (VSCode)**: A full VSCode instance accessible at `/code-server/` [website/docs/en/guide/basic/sandbox.mdx:21-28]().
2. **Dashboard UI**: A unified interface at `/index.html` combining Code, Browser, Terminal, and Jupyter views [website/docs/en/guide/basic/sandbox.mdx:11-96]().
3. **MCP Integration**: Pre-configured Model Context Protocol servers for `browser`, `file`, `shell`, and `markitdown` [README.md:191-201]().

For details, see [Code Server (VSCode)](#4.5), [Dashboard UI](#4.8), and [Skills System](#4.7).

**Sources:** [README.md:181-201](), [website/docs/en/guide/basic/sandbox.mdx:11-96]()

## Service Integration Pattern

The power of the AIO Sandbox lies in the **Unified File System**. Data flows seamlessly between services without serialization overhead.

```mermaid
graph TB
    subgraph "Integrated Workflow"
        Step1["1. Browser: page.goto('site.com')"]
        Step2["2. Jupyter: markdownify(html)"]
        Step3["3. File: write_file('site.md')"]
        Step4["4. Shell: ls -lh /home/gem"]
    end
    
    SharedFS[("/home/gem")]
    
    Step1 -- "Save HTML" --> SharedFS
    SharedFS -- "Read HTML" --> Step2
    Step2 -- "Save MD" --> SharedFS
    SharedFS -- "Verify" --> Step4
```

This pattern is demonstrated in the `site_to_markdown` example where Playwright downloads HTML, Jupyter converts it, and Shell verifies the output [README.md:202-247]().

**Sources:** [README.md:202-247](), [website/docs/en/guide/start/quick-start.mdx:239-309]()

## Next Steps

- For SDK usage, see [Python SDK](#5.1) and [TypeScript/JavaScript SDK](#5.2).
- For AI agent integration, see [Integration Patterns](#6.1).
- For deployment details, see [Docker Deployment](#7.1).

---

# Page: Shell Execution

# Shell Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sdk-ci.yml](.github/workflows/sdk-ci.yml)
- [.github/workflows/sdk-publish.yml](.github/workflows/sdk-publish.yml)
- [sdk/js/__test__/fern-customizations.test.ts](sdk/js/__test__/fern-customizations.test.ts)
- [sdk/js/src/api/resources/shell/client/Client.ts](sdk/js/src/api/resources/shell/client/Client.ts)
- [sdk/js/src/api/resources/shell/client/index.ts](sdk/js/src/api/resources/shell/client/index.ts)
- [sdk/js/src/api/resources/shell/client/requests/ShellCreateSessionRequest.ts](sdk/js/src/api/resources/shell/client/requests/ShellCreateSessionRequest.ts)
- [sdk/js/src/api/resources/shell/client/requests/ShellExecRequest.ts](sdk/js/src/api/resources/shell/client/requests/ShellExecRequest.ts)
- [sdk/python/agent_sandbox/shell/client.py](sdk/python/agent_sandbox/shell/client.py)
- [sdk/python/agent_sandbox/shell/raw_client.py](sdk/python/agent_sandbox/shell/raw_client.py)
- [sdk/python/agent_sandbox/types/active_shell_sessions_result.py](sdk/python/agent_sandbox/types/active_shell_sessions_result.py)
- [sdk/python/agent_sandbox/types/response_active_shell_sessions_result.py](sdk/python/agent_sandbox/types/response_active_shell_sessions_result.py)
- [sdk/python/agent_sandbox/types/response_shell_create_session_response.py](sdk/python/agent_sandbox/types/response_shell_create_session_response.py)
- [sdk/python/agent_sandbox/types/shell_create_session_response.py](sdk/python/agent_sandbox/types/shell_create_session_response.py)
- [sdk/python/agent_sandbox/types/shell_session_info.py](sdk/python/agent_sandbox/types/shell_session_info.py)
- [website/docs/en/api/index.scss](website/docs/en/api/index.scss)
- [website/public/index.html](website/public/index.html)

</details>



Shell Execution provides persistent terminal sessions with command execution capabilities in the AIO Sandbox environment. The system uses tmux-based sessions to maintain shell state across multiple command executions, enabling complex workflows that require stateful terminal interactions.

This page covers shell session management, command execution modes, output handling, and session lifecycle.

## Architecture Overview

The shell execution system operates through a REST API that manages persistent shell sessions. Each session maintains its own working directory, environment variables, and process state.

The following diagram maps the high-level shell concepts to the specific classes and methods found in the SDKs.

Title: Shell Execution Code Entity Map
```mermaid
graph TB
    subgraph "Client SDK Layer"
        ShellClient["ShellClient (Python)"]
        RawShellClient["RawShellClient (Python)"]
        ShellJS["Shell (TypeScript)"]
    end
    
    subgraph "API Operations"
        ExecOp["exec_command() / execCommand()"]
        ViewOp["view()"]
        WaitOp["wait_for_process()"]
        WriteOp["write_to_process()"]
        KillOp["kill_process()"]
        SessionOp["create_session() / list_sessions()"]
    end
    
    subgraph "Data Models"
        CommandResult["ResponseShellCommandResult"]
        SessionInfo["ShellSessionInfo"]
        ActiveSessions["ActiveShellSessionsResult"]
    end
    
    ShellClient -->|"wraps"| RawShellClient
    RawShellClient -->|"POST /v1/shell/exec"| ExecOp
    RawShellClient -->|"POST /v1/shell/view"| ViewOp
    RawShellClient -->|"POST /v1/shell/wait"| WaitOp
    RawShellClient -->|"POST /v1/shell/write"| WriteOp
    RawShellClient -->|"POST /v1/shell/kill"| KillOp
    
    ExecOp -->|"returns"| CommandResult
    SessionOp -->|"returns"| ActiveSessions
    ActiveSessions -->|"contains"| SessionInfo
```
Sources: [sdk/python/agent_sandbox/shell/client.py:22-120](), [sdk/python/agent_sandbox/shell/raw_client.py:28-136](), [sdk/js/src/api/resources/shell/client/Client.ts:14-101](), [sdk/python/agent_sandbox/types/active_shell_sessions_result.py:10-15]()

## Session Management

Shell sessions provide persistent terminal environments. Each session is identified by a unique ID and tracks its own lifecycle, including creation time and last usage.

### Session State and Metadata
The `ShellSessionInfo` class encapsulates the state of a single session, including:
* `working_dir`: The current absolute path of the session [sdk/python/agent_sandbox/types/shell_session_info.py:15-18]().
* `status`: Current operational status of the session [sdk/python/agent_sandbox/types/shell_session_info.py:35-38]().
* `current_command`: The command currently being executed, if any [sdk/python/agent_sandbox/types/shell_session_info.py:40-43]().
* `age_seconds`: Total duration since session creation [sdk/python/agent_sandbox/types/shell_session_info.py:30-33]().

### Session Lifecycle
Sessions can be managed using the following methods in `ShellClient`:
* `create_session`: Explicitly initializes a new session with a specific working directory [sdk/python/agent_sandbox/types/shell_create_session_response.py:9-23]().
* `list_sessions`: Returns an `ActiveShellSessionsResult` containing a map of all currently active session IDs to their `ShellSessionInfo` [sdk/python/agent_sandbox/types/active_shell_sessions_result.py:10-18]().

Title: Session Lifecycle Data Flow
```mermaid
sequenceDiagram
    participant C as ShellClient
    participant R as RawShellClient
    participant S as Sandbox API
    
    C->>R: create_session(id, exec_dir)
    R->>S: POST /v1/shell/sessions/create
    S-->>R: ResponseShellCreateSessionResponse
    R-->>C: ShellCreateSessionResponse
    
    Note over C,S: Session is now active and persistent
    
    C->>R: list_sessions()
    R->>S: GET /v1/shell/sessions
    S-->>R: ResponseActiveShellSessionsResult
    R-->>C: ActiveShellSessionsResult (Map of IDs to ShellSessionInfo)
```
Sources: [sdk/python/agent_sandbox/shell/client.py:266-413](), [sdk/python/agent_sandbox/shell/raw_client.py:378-587](), [sdk/python/agent_sandbox/types/response_active_shell_sessions_result.py:10-22]()

## Command Execution

The `exec_command` method (or `execCommand` in TypeScript) is the core function for interacting with the shell. It supports multiple execution modes and timeout configurations.

### Execution Parameters
The `exec_command` method accepts several critical parameters that control behavior:
* `command`: The string to execute in the shell [sdk/python/agent_sandbox/shell/client.py:58-59]().
* `async_mode`: If `True`, the command starts and returns immediately without waiting for completion [sdk/python/agent_sandbox/shell/client.py:67-68]().
* `timeout`: The maximum time (seconds) the HTTP request will wait for the command to finish before returning a "running" status [sdk/python/agent_sandbox/shell/client.py:70-71]().
* `hard_timeout`: Unlike `timeout`, this forcefully terminates the process in the sandbox if it exceeds the limit [sdk/python/agent_sandbox/shell/client.py:79-81]().
* `no_change_timeout`: Automatically terminates the command if no new output is detected for the specified duration [sdk/python/agent_sandbox/shell/client.py:76-78]().

### Streaming Output
The API supports Server-Sent Events (SSE) streaming for real-time output. This is triggered when the client sends an `Accept: text/event-stream` header [sdk/python/agent_sandbox/shell/client.py:54-55]().

Sources: [sdk/python/agent_sandbox/shell/client.py:37-87](), [sdk/js/src/api/resources/shell/client/Client.ts:33-64]()

## Process Control and Output Viewing

Once a command is running (especially in `async_mode`), users can monitor and interact with it using specific session-based methods.

### Viewing and Waiting
* **View Output**: The `view()` method allows retrieving the current console output of a session without interrupting the process [sdk/python/agent_sandbox/shell/client.py:122-152]().
* **Wait for Process**: The `wait_for_process()` method blocks the client until the command in the specified session finishes or a `max_wait_seconds` threshold is reached [sdk/python/agent_sandbox/shell/client.py:154-194]().

### Interactive Input and Termination
* **Write to Process**: Input can be sent to a running process (e.g., responding to a prompt) using `write_to_process()` [sdk/python/agent_sandbox/shell/raw_client.py:256-319]().
* **Kill Process**: To stop a hanging or unneeded process, `kill_process()` sends a termination signal to the session's active command [sdk/python/agent_sandbox/shell/raw_client.py:321-376]().

Title: Command Interaction Pattern
```mermaid
flowchart LR
    Start["exec_command(async_mode=True)"] --> Poll["view(id)"]
    Poll --> Decision{"Is finished?"}
    Decision -- "No" --> Input["write_to_process(input='y')"]
    Input --> Poll
    Decision -- "No (Hanging)" --> Kill["kill_process(id)"]
    Decision -- "Yes" --> End["Process Result"]
```
Sources: [sdk/python/agent_sandbox/shell/client.py:107-264](), [sdk/python/agent_sandbox/shell/raw_client.py:32-376]()

---

# Page: File Operations

# File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/js/src/api/resources/file/client/requests/StrReplaceEditorRequest.ts](sdk/js/src/api/resources/file/client/requests/StrReplaceEditorRequest.ts)
- [sdk/js/src/api/resources/file/types/StrReplaceEditorRequestReplaceMode.ts](sdk/js/src/api/resources/file/types/StrReplaceEditorRequestReplaceMode.ts)
- [sdk/js/src/api/resources/file/types/index.ts](sdk/js/src/api/resources/file/types/index.ts)
- [sdk/js/src/api/types/Tool.ts](sdk/js/src/api/types/Tool.ts)
- [sdk/js/src/api/types/ToolExecution.ts](sdk/js/src/api/types/ToolExecution.ts)
- [sdk/js/src/api/types/ToolExecutionTaskSupport.ts](sdk/js/src/api/types/ToolExecutionTaskSupport.ts)
- [sdk/python/agent_sandbox/file/__init__.py](sdk/python/agent_sandbox/file/__init__.py)
- [sdk/python/agent_sandbox/file/client.py](sdk/python/agent_sandbox/file/client.py)
- [sdk/python/agent_sandbox/file/raw_client.py](sdk/python/agent_sandbox/file/raw_client.py)

</details>



## Purpose and Scope

This document covers the File Operations subsystem of AIO Sandbox, which provides comprehensive RESTful API endpoints for programmatic file system management across the sandbox environment. File operations enable reading, writing, searching, and manipulating files through HTTP requests at `/v1/file/*` endpoints. 

The system supports both standard text manipulation and binary data handling via base64 encoding. It also includes specialized tools like the `str_replace_editor` for AI-agent-friendly file editing, which supports complex file types like PDF, Excel, and PPTX.

---

## System Architecture

### File API Request Flow

The following diagram illustrates the flow from a client request (using either the Python SDK or direct HTTP) through the API layer to the Unified File System.

"File API Request Flow"
```mermaid
graph TB
    subgraph "Client Layer"
        HTTPClient["HTTP Client<br/>(curl / fetch)"]
        FileClient["FileClient<br/>(sdk/python/agent_sandbox/file/client.py)"]
        RawFileClient["RawFileClient<br/>(sdk/python/agent_sandbox/file/raw_client.py)"]
    end
    
    subgraph "REST API Layer (FastAPI)"
        Router["Router: /v1/file/*"]
        
        subgraph "Endpoint Handlers"
            ReadEP["POST /v1/file/read"]
            WriteEP["POST /v1/file/write"]
            ReplaceEP["POST /v1/file/replace"]
            SearchEP["POST /v1/file/search"]
            FindEP["POST /v1/file/find"]
            UploadEP["POST /v1/file/upload"]
            ListEP["POST /v1/file/list"]
            EditorEP["POST /v1/file/str_replace_editor"]
        end
    end
    
    subgraph "Execution & Storage"
        UnifiedFS["Unified File System<br/>(/home/gem/)"]
    end
    
    FileClient -->|"calls"| RawFileClient
    RawFileClient -->|"HTTP POST"| Router
    HTTPClient -->|"HTTP POST"| Router
    
    Router --> ReadEP
    Router --> WriteEP
    Router --> ReplaceEP
    Router --> SearchEP
    Router --> FindEP
    Router --> UploadEP
    Router --> ListEP
    Router --> EditorEP
    
    ReadEP --> UnifiedFS
    WriteEP --> UnifiedFS
    ReplaceEP --> UnifiedFS
    SearchEP --> UnifiedFS
    FindEP --> UnifiedFS
    UploadEP --> UnifiedFS
    ListEP --> UnifiedFS
    EditorEP --> UnifiedFS
```

**Sources:** [sdk/python/agent_sandbox/file/client.py:27-32]() (Python Client), [sdk/python/agent_sandbox/file/raw_client.py:72-85]() (Raw implementation and endpoints).

### Code Entity Space Mapping

This diagram bridges natural language operations to the specific SDK classes and response types used in the codebase.

"Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        ReadOp["Read File Content"]
        WriteOp["Write/Append Data"]
        EditOp["AI Editor Commands"]
        SearchOp["Regex Search"]
    end

    subgraph "Code Entity Space (Python SDK)"
        FileClient["class FileClient"]
        
        ReadMethod["read_file()"]
        WriteMethod["write_file()"]
        EditorMethod["str_replace_editor()"]
        SearchMethod["search_in_file()"]
        
        ReadResult["ResponseFileReadResult"]
        WriteResult["ResponseFileWriteResult"]
        EditorResult["ResponseStrReplaceEditorResult"]
        SearchResult["ResponseFileSearchResult"]
    end

    ReadOp --> ReadMethod
    WriteOp --> WriteMethod
    EditOp --> EditorMethod
    SearchOp --> SearchMethod

    FileClient -.-> ReadMethod
    FileClient -.-> WriteMethod
    FileClient -.-> EditorMethod
    FileClient -.-> SearchMethod

    ReadMethod --> ReadResult
    WriteMethod --> WriteResult
    EditorMethod --> EditorResult
    SearchMethod --> SearchResult
```

**Sources:** [sdk/python/agent_sandbox/file/client.py:42-90](), [sdk/python/agent_sandbox/file/client.py:92-163](), [sdk/python/agent_sandbox/file/raw_client.py:20-25]() (Response types).

---

## Core File Operations

### Read File
The `read_file` method allows reading specific line ranges from absolute paths.

*   **Function:** `read_file(file, start_line, end_line, sudo, ...)` [sdk/python/agent_sandbox/file/client.py:42-89]()
*   **Data Flow:** Parameters are sent to `v1/file/read` [sdk/python/agent_sandbox/file/raw_client.py:72]().
*   **Return Type:** `ResponseFileReadResult` [sdk/python/agent_sandbox/file/client.py:50]().

### Write File
Supports both text (`utf-8`) and binary (`base64`) data.

*   **Function:** `write_file(file, content, encoding, append, ...)` [sdk/python/agent_sandbox/file/client.py:92-162]()
*   **Encodings:** Defined in `FileContentEncoding` (typically `utf-8` or `base64`) [sdk/python/agent_sandbox/file/client.py:97]().
*   **Newline Control:** Includes `leading_newline` and `trailing_newline` flags for text mode [sdk/python/agent_sandbox/file/client.py:99-100]().

### Search and Replace
The system provides optimized methods for finding and modifying content without reading the entire file into memory.

| Operation | SDK Method | Implementation Detail |
| :--- | :--- | :--- |
| **Search** | `search_in_file` | Uses regex patterns [sdk/python/agent_sandbox/file/client.py:221](). |
| **Replace** | `replace_in_file` | Replaces `old_str` with `new_str` [sdk/python/agent_sandbox/file/client.py:169-170](). |
| **Find** | `find_files` | Uses glob patterns to locate files in a directory [sdk/python/agent_sandbox/file/raw_client.py:16-17](). |

**Sources:** [sdk/python/agent_sandbox/file/client.py:165-224](), [sdk/python/agent_sandbox/file/raw_client.py:16-22]()

---

## Advanced File Operations

### String Replace Editor (`str_replace_editor`)
The `str_replace_editor` is a high-level tool designed for AI agents, mimicking the interface used by models like Claude. It supports complex operations through a unified command structure.

**Request Structure (`StrReplaceEditorRequest`):**
*   **command:** One of `view`, `create`, `str_replace`, `insert`, `undo_edit` [sdk/js/src/api/resources/file/client/requests/StrReplaceEditorRequest.ts:13-14]().
*   **path:** Absolute path to file or directory [sdk/js/src/api/resources/file/client/requests/StrReplaceEditorRequest.ts:16]().
*   **replace_mode:** Controls occurrences (`ALL`, `FIRST`, `LAST`) [sdk/js/src/api/resources/file/client/requests/StrReplaceEditorRequest.ts:27-28]().
*   **Specialized View Parameters:** Supports `page_range` (PDF), `sheet_name`/`row_range` (Excel), and `slide_range` (PPTX) [sdk/js/src/api/resources/file/client/requests/StrReplaceEditorRequest.ts:29-36]().

**Replace Modes:**
Defined in `StrReplaceEditorRequestReplaceMode`:
- `ALL`: Replaces all occurrences [sdk/js/src/api/resources/file/types/StrReplaceEditorRequestReplaceMode.ts:4]().
- `FIRST`: Replaces only the first occurrence [sdk/js/src/api/resources/file/types/StrReplaceEditorRequestReplaceMode.ts:5]().
- `LAST`: Replaces only the last occurrence [sdk/js/src/api/resources/file/types/StrReplaceEditorRequestReplaceMode.ts:6]().

**Sources:** [sdk/js/src/api/resources/file/client/requests/StrReplaceEditorRequest.ts:12-39](), [sdk/js/src/api/resources/file/types/StrReplaceEditorRequestReplaceMode.ts:3-9]()

---

## SDK Implementation Details

### Synchronous vs Asynchronous Clients
The SDK provides dual implementations for all file operations.

1.  **SyncClient (`FileClient`):** Uses `SyncClientWrapper` and returns data directly [sdk/python/agent_sandbox/file/client.py:27-29]().
2.  **AsyncClient (`AsyncFileClient`):** Uses `AsyncClientWrapper` for non-blocking I/O [sdk/python/agent_sandbox/file/raw_client.py:9]().

### Raw Response Handling
Both clients provide access to the raw HTTP response (status codes, headers) via the `.with_raw_response` property [sdk/python/agent_sandbox/file/client.py:32-40]().

**Sources:** [sdk/python/agent_sandbox/file/client.py:27-40](), [sdk/python/agent_sandbox/file/raw_client.py:33-110]()

---

## Error Handling

The file operations system uses standardized error types for predictable failure handling:

*   **ApiError:** Generic failure with status code and body [sdk/python/agent_sandbox/file/raw_client.py:109]().
*   **UnprocessableEntityError:** Specifically for 422 validation errors (e.g., invalid line ranges or malformed paths) [sdk/python/agent_sandbox/file/raw_client.py:97-106]().

**Sources:** [sdk/python/agent_sandbox/file/raw_client.py:8-15](), [sdk/python/agent_sandbox/file/raw_client.py:96-106]()

---

# Page: Browser Automation

# Browser Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yaml](docker-compose.yaml)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/agent_sandbox/browser/__init__.py](sdk/python/agent_sandbox/browser/__init__.py)
- [sdk/python/agent_sandbox/browser/types/__init__.py](sdk/python/agent_sandbox/browser/types/__init__.py)
- [sdk/python/agent_sandbox/browser/types/action.py](sdk/python/agent_sandbox/browser/types/action.py)
- [website/docs/en/_nav.json](website/docs/en/_nav.json)
- [website/docs/en/blog/announcing-0.mdx](website/docs/en/blog/announcing-0.mdx)
- [website/docs/en/blog/index.mdx](website/docs/en/blog/index.mdx)
- [website/docs/en/guide/basic/browser.mdx](website/docs/en/guide/basic/browser.mdx)
- [website/docs/en/guide/basic/code-execution.mdx](website/docs/en/guide/basic/code-execution.mdx)
- [website/docs/en/guide/basic/file.mdx](website/docs/en/guide/basic/file.mdx)
- [website/docs/en/guide/basic/sandbox.mdx](website/docs/en/guide/basic/sandbox.mdx)
- [website/docs/public/images/blog/announcing-0/0.png](website/docs/public/images/blog/announcing-0/0.png)
- [website/docs/public/images/blog/announcing-0/1.png](website/docs/public/images/blog/announcing-0/1.png)
- [website/docs/public/images/blog/announcing-0/10.png](website/docs/public/images/blog/announcing-0/10.png)
- [website/docs/public/images/blog/announcing-0/11.png](website/docs/public/images/blog/announcing-0/11.png)
- [website/docs/public/images/blog/announcing-0/12.png](website/docs/public/images/blog/announcing-0/12.png)
- [website/docs/public/images/blog/announcing-0/13.png](website/docs/public/images/blog/announcing-0/13.png)
- [website/docs/public/images/blog/announcing-0/14.png](website/docs/public/images/blog/announcing-0/14.png)
- [website/docs/zh/blog/announcing-0.mdx](website/docs/zh/blog/announcing-0.mdx)
- [website/docs/zh/guide/basic/browser.mdx](website/docs/zh/guide/basic/browser.mdx)
- [website/docs/zh/guide/basic/sandbox.mdx](website/docs/zh/guide/basic/sandbox.mdx)

</details>



## Purpose and Scope

This document covers the browser automation capabilities in AIO Sandbox, including the architecture of browser components, multiple access methods (CDP, GUI Actions, VNC, MCP), and integration patterns with external automation frameworks. The browser environment runs Chrome/Chromium with remote debugging enabled and provides both low-level programmatic control and high-level visual automation.

For shell command execution, see [Shell Execution](#4.1). For file operations related to browser downloads, see [File Operations](#4.2). For the VSCode web interface, see [Code Server (VSCode)](#4.5).

---

## Architecture Overview

The browser automation stack consists of multiple interconnected components that provide different levels of access and control.

Title: Browser Automation Architecture
```mermaid
graph TB
    subgraph "External Access Points"
        VNC_Client["VNC Client<br/>/vnc/index.html"]
        CDP_Client["CDP Client<br/>Playwright/Puppeteer"]
        GUI_Client["GUI Actions Client<br/>/v1/browser/actions"]
        MCP_Client["MCP Client<br/>/mcp"]
    end
    
    subgraph "AIO Sandbox Container :8080"
        subgraph "Nginx Gateway Layer"
            VNC_Route["/vnc/* route"]
            Browser_Route["/v1/browser/* route"]
            MCP_Route["/mcp route"]
            CDP_Route["/json/* route"]
        end
        
        subgraph "Service Layer"
            VNC_WebSocket["noVNC WebSocket<br/>:6080"]
            Browser_API["Browser API Service<br/>uvicorn<br/>:8091"]
            MCP_Browser["MCP Browser Server<br/>@agent-infra/mcp-server-browser<br/>:8100"]
        end
        
        subgraph "Display & Rendering"
            X11["X11 Display Server<br/>:0 DISPLAY"]
            VNC_Server["VNC Server<br/>TigerVNC<br/>:5900"]
        end
        
        subgraph "Browser Runtime"
            Chrome["Chrome Browser<br/>--remote-debugging-port=9222<br/>--proxy-server=localhost:8118"]
            CDP_WS["CDP WebSocket<br/>ws://...devtools/browser/..."]
        end
        
        subgraph "Network Layer"
            TinyProxy["TinyProxy<br/>Forward Proxy<br/>:8118"]
        end
    end
    
    VNC_Client -->|RFB Protocol| VNC_Route
    GUI_Client -->|HTTP POST| Browser_Route
    CDP_Client -->|WebSocket| CDP_Route
    MCP_Client -->|HTTP| MCP_Route
    
    VNC_Route --> VNC_WebSocket
    Browser_Route --> Browser_API
    MCP_Route --> MCP_Browser
    CDP_Route --> Browser_API
    
    VNC_WebSocket -->|RFB| VNC_Server
    VNC_Server --> X11
    Browser_API -->|PyAutoGUI| X11
    Browser_API -->|CDP Relay| CDP_WS
    MCP_Browser -->|CDP| CDP_WS
    
    X11 --> Chrome
    Chrome --> CDP_WS
    Chrome -->|HTTP/HTTPS| TinyProxy
    
    TinyProxy -->|External Network| Internet["Internet"]
```

**Key Components:**

| Component | Port/Path | Purpose |
|-----------|-----------|---------|
| Chrome Browser | `:9222` | Chromium with remote debugging |
| X11 Display | `:0` | Framebuffer rendering for GUI |
| VNC Server | `:5900` | Remote desktop protocol server |
| noVNC WebSocket | `:6080` | WebSocket-to-RFB bridge |
| Browser API | `:8091` | REST API for browser operations |
| MCP Browser Server | `:8100` | Model Context Protocol tools |
| TinyProxy | `:8118` | Forward proxy with auth support |

Sources: `[docker-compose.yaml:26-39]()`, `[website/docs/en/guide/basic/browser.mdx:1-16]()`

---

## Access Methods Comparison

AIO Sandbox provides four distinct approaches to browser control, each optimized for different use cases.

Title: Access Methods Mapping
```mermaid
graph LR
    subgraph "Use Cases"
        Human["Human Interaction<br/>Debugging & Takeover"]
        Visual["Visual AI Agents<br/>Screenshot-based"]
        Programmatic["Traditional Automation<br/>DOM-based"]
        Semantic["LLM-friendly Tools<br/>High-level Operations"]
    end
    
    subgraph "Access Methods"
        VNC["VNC Access<br/>/vnc/index.html"]
        GUI["GUI Actions API<br/>/v1/browser/actions"]
        CDP["Chrome DevTools Protocol<br/>/json/version"]
        MCP["MCP Browser Server<br/>/mcp browser_* tools"]
    end
    
    subgraph "Target"
        Browser["Chrome Browser<br/>X11 Display<br/>CDP :9222"]
    end
    
    Human --> VNC
    Visual --> GUI
    Programmatic --> CDP
    Semantic --> MCP
    
    VNC -->|"RFB Protocol<br/>Full Desktop"| Browser
    GUI -->|"PyAutoGUI<br/>Screenshot + Mouse/Kbd"| Browser
    CDP -->|"WebSocket<br/>DevTools Protocol"| Browser
    MCP -->|"CDP + GUI<br/>Hybrid Approach"| Browser
```

**Method Selection Guide:**

| Method | Best For | Protocol | Access Level | Anti-Bot Resistance |
|--------|----------|----------|--------------|---------------------|
| **VNC** | Human takeover, debugging | RFB | Full desktop with tabs | High (manual) |
| **GUI Actions** | Computer-use agents, visual models | HTTP + PyAutoGUI | Window-level GUI | Very High |
| **CDP** | Traditional web scraping, testing | WebSocket | Page-level DOM | Low |
| **MCP** | LLM-based agents | HTTP + CDP/GUI | Semantic operations | Configurable |

Sources: `[website/docs/en/guide/basic/browser.mdx:9-16]()`, `[website/docs/en/guide/basic/browser.mdx:202-204]()`, `[website/docs/en/blog/announcing-0.mdx:174-185]()`

---

## Chrome DevTools Protocol (CDP)

CDP provides low-level, programmatic access to the browser's internal APIs through a WebSocket connection.

### Obtaining CDP URL

The Browser API provides endpoints to retrieve the CDP WebSocket URL.

Title: CDP Connection Flow
```mermaid
sequenceDiagram
    participant Client
    participant BrowserAPI as "Browser API<br/>/v1/browser/info"
    participant Chrome as "Chrome :9222"
    
    Client->>BrowserAPI: GET /v1/browser/info
    BrowserAPI->>Chrome: GET /json/version
    Chrome-->>BrowserAPI: {webSocketDebuggerUrl: "ws://..."}
    BrowserAPI-->>Client: {cdp_url: "ws://...", viewport: {...}}
    
    Note over Client,Chrome: Alternative: Direct access
    Client->>Chrome: GET /json/version
    Chrome-->>Client: {webSocketDebuggerUrl: "ws://..."}
```

**Method 1: Via Browser API (Recommended)**
```bash
curl 'http://localhost:8080/v1/browser/info' | jq '.data.cdp_url'
```
Source: `[website/docs/en/guide/basic/browser.mdx:24-31]()`

**Method 2: Direct CDP Endpoint**
```bash
curl 'http://localhost:8080/json/version' | jq '.webSocketDebuggerUrl'
```
Source: `[website/docs/en/guide/basic/browser.mdx:34-41]()`

### Python SDK Integration

The `agent_sandbox.browser` module provides typed access to browser operations.

```python
from agent_sandbox import Sandbox

client = Sandbox(base_url="http://localhost:8080")

# Get browser info including CDP URL
browser_info = client.browser.get_info()
cdp_url = browser_info.cdp_url
```
Sources: `[website/docs/en/guide/basic/browser.mdx:63-76]()`

### Playwright Integration

Playwright can connect to the sandbox's Chrome instance using `connect_over_cdp()`:

```python
from playwright.async_api import async_playwright
from agent_sandbox import Sandbox

client = Sandbox(base_url="http://localhost:8080")

async with async_playwright() as p:
    browser_info = client.browser.get_info()
    cdp_url = browser_info.cdp_url

    browser = await p.chromium.connect_over_cdp(cdp_url)
    page = await browser.new_page()
    await page.goto("https://example.com")
```
Sources: `[website/docs/en/guide/basic/browser.mdx:168-191]()`

---

## GUI Actions API

The GUI Actions API provides visual, screenshot-based browser control that simulates human interaction at the operating system level (X11).

### Architecture

Title: GUI Action Data Flow
```mermaid
graph TB
    subgraph "Client"
        Request["HTTP POST /v1/browser/actions<br/>{action_type: 'MOVE_TO', x: 100, y: 100}"]
    end
    
    subgraph "Browser API Service :8091"
        ActionHandler["Action Handler<br/>uvicorn server"]
        PyAutoGUI["PyAutoGUI / X11 Control"]
    end
    
    subgraph "Display Stack"
        X11["X11 Display Server<br/>:0 DISPLAY"]
        Chrome["Chrome Browser<br/>Rendering to X11"]
    end
    
    Request --> ActionHandler
    ActionHandler --> PyAutoGUI
    PyAutoGUI -->|"OS-level Events"| X11
    X11 --> Chrome
    
    ActionHandler -.->|"Screenshot via X11"| X11
    ActionHandler -.->|"Return image/png"| Request
```

### Available Action Types

Actions are mapped to human-like behaviors to minimize anti-automation detection.

| action_type | Description | Required Parameters |
|-------------|-------------|---------------------|
| `MOVE_TO` | Move mouse to absolute coordinates | `x`, `y` |
| `CLICK` | Click at current or specified position | `x`, `y` (optional) |
| `TYPING` | Type text string | `text` |
| `SCROLL` | Scroll viewport | `dx`, `dy` |
| `HOTKEY` | Key combination (e.g., `["ctrl", "c"]`) | `keys` |
| `DRAG_TO` | Drag to specified coordinates | `x`, `y` |

Sources: `[website/docs/en/blog/announcing-0.mdx:189-206]()`, `[website/docs/zh/guide/basic/browser.mdx:290-305]()`

### Python SDK Usage

```python
from agent_sandbox.browser import Action_Click, Action_MoveTo, Action_Typing

# Execute GUI actions
client.browser.execute_action(request=Action_MoveTo(x=500, y=300))
client.browser.execute_action(request=Action_Click())
client.browser.execute_action(request=Action_Typing(text="Hello World"))
```
Sources: `[website/docs/en/guide/basic/browser.mdx:83-97]()`

### Screenshot Capture

Unlike CDP screenshots which capture a specific page, GUI screenshots capture the entire browser window including tabs.

```python
# Capture full browser window
screenshot_data = client.browser.take_screenshot()
with open("screenshot.png", "wb") as f:
    for chunk in screenshot_data:
        f.write(chunk)
```
Sources: `[website/docs/en/blog/announcing-0.mdx:176-181]()`, `[website/docs/en/guide/basic/browser.mdx:117-121]()`

---

## VNC Access

VNC (Virtual Network Computing) provides remote desktop access to the X11 display environment, facilitating Human-in-the-loop (HITL) scenarios.

### Accessing VNC Interface

The VNC web interface is available at `/vnc/index.html`.

```bash
# Local access
http://localhost:8080/vnc/index.html?autoconnect=true
```
Source: `[website/docs/en/guide/basic/browser.mdx:313-327]()`

### Takeover Scenarios

Human takeover is essential when agents encounter complex tasks like CAPTCHAs or MFA logins.
1. **VNC Access**: Full interactive desktop. `[website/docs/en/blog/announcing-0.mdx:212-214]()`
2. **Dashboard Browser Tab**: Integrated view within the sandbox dashboard at `/index.html`. `[website/docs/en/guide/basic/sandbox.mdx:29-36]()`

---

## MCP Browser Server

The Model Context Protocol (MCP) Browser Server provides high-level browser tools for LLM agents, abstracting both CDP and GUI operations.

### Tool Categories

All tools with the `browser_` prefix are provided by the browser MCP server (port `:8100`).

- **Navigation**: `browser_navigate`, `browser_go_back`
- **Interaction**: `browser_click`, `browser_fill`
- **Information**: `browser_get_markdown`, `browser_screenshot`

Sources: `[website/docs/en/guide/basic/browser.mdx:193-199]()`, `[docker-compose.yaml:35]()`

---

## Proxy Configuration

The sandbox includes TinyProxy to handle network routing and authentication.

- **Forward Proxy**: TinyProxy runs on port `:8118`. `[docker-compose.yaml:36]()`
- **Upstream Proxy**: Configured via the `PROXY_SERVER` environment variable. `[docker-compose.yaml:16]()`

The browser is typically configured to use this local proxy to handle upstream authentication transparently.

---

## Summary of Ports

| Port | Service | Environment Variable |
|------|---------|----------------------|
| `9222` | Chrome Remote Debugging | `BROWSER_REMOTE_DEBUGGING_PORT` |
| `8100` | MCP Browser Server | `MCP_SERVER_BROWSER_PORT` |
| `8091` | Browser API (Sandbox Srv) | `SANDBOX_SRV_PORT` |
| `6080` | noVNC WebSocket Proxy | `WEBSOCKET_PROXY_PORT` |
| `8118` | TinyProxy | `TINYPROXY_PORT` |

Sources: `[docker-compose.yaml:29-39]()`

---

# Page: Code Execution

# Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/js/src/api/resources/code/client/requests/CodeExecuteRequest.ts](sdk/js/src/api/resources/code/client/requests/CodeExecuteRequest.ts)
- [sdk/js/src/api/resources/jupyter/client/requests/JupyterCreateSessionRequest.ts](sdk/js/src/api/resources/jupyter/client/requests/JupyterCreateSessionRequest.ts)
- [sdk/js/src/api/resources/jupyter/client/requests/JupyterExecuteRequest.ts](sdk/js/src/api/resources/jupyter/client/requests/JupyterExecuteRequest.ts)
- [sdk/js/src/api/types/CodeExecuteResponse.ts](sdk/js/src/api/types/CodeExecuteResponse.ts)
- [sdk/python/agent_sandbox/code/client.py](sdk/python/agent_sandbox/code/client.py)
- [sdk/python/agent_sandbox/code/raw_client.py](sdk/python/agent_sandbox/code/raw_client.py)
- [sdk/python/agent_sandbox/jupyter/client.py](sdk/python/agent_sandbox/jupyter/client.py)
- [sdk/python/agent_sandbox/jupyter/raw_client.py](sdk/python/agent_sandbox/jupyter/raw_client.py)
- [sdk/python/agent_sandbox/nodejs/client.py](sdk/python/agent_sandbox/nodejs/client.py)
- [sdk/python/agent_sandbox/nodejs/raw_client.py](sdk/python/agent_sandbox/nodejs/raw_client.py)
- [sdk/python/agent_sandbox/types/code_execute_response.py](sdk/python/agent_sandbox/types/code_execute_response.py)
- [sdk/python/agent_sandbox/types/jupyter_execute_response.py](sdk/python/agent_sandbox/types/jupyter_execute_response.py)
- [sdk/python/agent_sandbox/types/node_js_execute_response.py](sdk/python/agent_sandbox/types/node_js_execute_response.py)
- [sdk/python/agent_sandbox/types/node_js_runtime_info.py](sdk/python/agent_sandbox/types/node_js_runtime_info.py)

</details>



The AIO Sandbox provides code execution capabilities through two distinct runtime environments: **Jupyter kernels** for stateful Python execution and **Node.js runtime** for JavaScript execution. This system enables programmatic code execution with comprehensive session management, timeout control, and structured output handling.

For shell command execution and terminal access, see [4.1 Shell Execution](). For file operations that support code workflows, see [4.2 File Operations]().

## Architecture Overview

The code execution system operates through multiple service layers with distinct REST API endpoints at `/v1/jupyter/*` and `/v1/nodejs/*`, plus a unified `/v1/code/execute` endpoint that dispatches to the appropriate runtime.

Title: Code Execution Architecture
```mermaid
graph TB
    subgraph "Client Layer"
        PySDK["Python SDK<br/>agent_sandbox"]
        JsSDK["TypeScript SDK<br/>@agent-infra/sandbox"]
    end
    
    subgraph "API Layer :8080"
        UnifiedAPI["/v1/code/execute<br/>Unified Code API"]
        JupyterAPI["/v1/jupyter/*<br/>Jupyter Endpoints"]
        NodeAPI["/v1/nodejs/*<br/>Node.js Endpoints"]
    end
    
    subgraph "Service Layer :8091"
        SandboxSrv["Sandbox Service<br/>FastAPI"]
        JupyterMgr["JupyterManager<br/>Session Management"]
        NodeMgr["NodeExecutor<br/>Process Management"]
    end
    
    subgraph "Runtime Layer"
        subgraph "Jupyter Kernels"
            Py310["python3.10<br/>Kernel"]
            Py311["python3.11<br/>Kernel"]
            Py312["python3.12<br/>Kernel"]
            PyDefault["python3<br/>Default Kernel"]
        end
        
        subgraph "Node.js"
            NodeRuntime["Node.js<br/>v20, v22, v24"]
        end
    end
    
    subgraph "Storage"
        FileSystem["/home/gem<br/>Unified File System"]
    end
    
    PySDK --> UnifiedAPI
    PySDK --> JupyterAPI
    PySDK --> NodeAPI
    JsSDK --> UnifiedAPI
    JsSDK --> NodeAPI
    
    UnifiedAPI --> SandboxSrv
    JupyterAPI --> SandboxSrv
    NodeAPI --> SandboxSrv
    
    SandboxSrv --> JupyterMgr
    SandboxSrv --> NodeMgr
    
    JupyterMgr --> Py310
    JupyterMgr --> Py311
    JupyterMgr --> Py312
    JupyterMgr --> PyDefault
    
    NodeMgr --> NodeRuntime
    
    Py310 --> FileSystem
    Py311 --> FileSystem
    Py312 --> FileSystem
    PyDefault --> FileSystem
    NodeRuntime --> FileSystem
```

**Sources:** [sdk/python/agent_sandbox/jupyter/client.py:18-20](), [sdk/python/agent_sandbox/code/client.py:16-18](), [sdk/python/agent_sandbox/nodejs/client.py:20-22]()

## Jupyter Python Execution

The Jupyter execution system provides stateful Python code execution through managed kernel sessions. The implementation supports multiple Python versions and maintains variable state across executions within the same session.

### Jupyter Client Architecture

Title: Jupyter Service Implementation
```mermaid
graph TB
    subgraph "SDK Client Classes"
        JupyterClient["JupyterClient<br/>Sync Operations"]
        AsyncJupyterClient["AsyncJupyterClient<br/>Async Operations"]
        RawJupyterClient["RawJupyterClient<br/>HTTP Response Wrapper"]
        AsyncRawJupyterClient["AsyncRawJupyterClient<br/>Async HTTP Wrapper"]
    end
    
    subgraph "Core Methods"
        ExecuteCode["execute_code()<br/>code, timeout, kernel_name, session_id, cwd"]
        GetInfo["get_info()<br/>Returns available kernels"]
        ListSessions["list_sessions()<br/>Active session enumeration"]
        DeleteSessions["delete_sessions()<br/>Cleanup all sessions"]
        DeleteSession["delete_session(session_id)<br/>Remove specific session"]
        CreateSession["create_session(kernel_name)<br/>Explicit session creation"]
    end
    
    subgraph "Response Types"
        ResponseJupyterExecuteResponse["ResponseJupyterExecuteResponse<br/>status, outputs, execution_count"]
        ResponseJupyterInfoResponse["ResponseJupyterInfoResponse<br/>available_kernels, session_timeout"]
        ResponseActiveSessionsResult["ResponseActiveSessionsResult<br/>sessions list"]
    end
    
    subgraph "API Endpoints"
        PostExecute["/v1/jupyter/execute<br/>POST"]
        GetJupyterInfo["/v1/jupyter/info<br/>GET"]
        GetSessions["/v1/jupyter/sessions<br/>GET"]
        DeleteAllSessions["/v1/jupyter/sessions<br/>DELETE"]
        DeleteSessionEP["/v1/jupyter/sessions/{id}<br/>DELETE"]
        PostCreateSession["/v1/jupyter/sessions/create<br/>POST"]
    end
    
    JupyterClient --> RawJupyterClient
    AsyncJupyterClient --> AsyncRawJupyterClient
    
    RawJupyterClient --> ExecuteCode
    RawJupyterClient --> GetInfo
    RawJupyterClient --> ListSessions
    RawJupyterClient --> DeleteSessions
    RawJupyterClient --> DeleteSession
    RawJupyterClient --> CreateSession
    
    ExecuteCode --> PostExecute
    GetInfo --> GetJupyterInfo
    ListSessions --> GetSessions
    DeleteSessions --> DeleteAllSessions
    DeleteSession --> DeleteSessionEP
    CreateSession --> PostCreateSession
    
    PostExecute --> ResponseJupyterExecuteResponse
    GetJupyterInfo --> ResponseJupyterInfoResponse
    GetSessions --> ResponseActiveSessionsResult
```

**Sources:** [sdk/python/agent_sandbox/jupyter/client.py:18-212](), [sdk/python/agent_sandbox/jupyter/raw_client.py:24-212]()

### Kernel Specifications

The sandbox provides multiple Jupyter kernels. Users can check available kernels via `get_info()` [sdk/python/agent_sandbox/jupyter/client.py:97-122]().

| Kernel Name | Python Version | Description |
|------------|----------------|-------------|
| `python3` | Default | Standard Python 3 kernel |
| `python3.10` | 3.10.x | Stable release support |
| `python3.11` | 3.11.x | Modern features |
| `python3.12` | 3.12.x | Latest features |

**Sources:** [sdk/python/agent_sandbox/jupyter/client.py:59-60](), [sdk/js/src/api/resources/jupyter/client/requests/JupyterCreateSessionRequest.ts:10-11]()

### Execution Flow

Title: Stateful Python Execution Flow
```mermaid
sequenceDiagram
    participant Client as JupyterClient
    participant RawClient as RawJupyterClient
    participant API as /v1/jupyter/execute
    participant Manager as JupyterManager
    participant Kernel as Python Kernel
    
    Client->>RawClient: execute_code(code, session_id, timeout)
    RawClient->>API: POST /v1/jupyter/execute
    
    alt session_id provided
        Note over API,Manager: Lookup existing session
    else No session_id
        Note over API,Manager: Create new kernel session
    end
    
    API->>Kernel: Execute code string
    Kernel->>Kernel: Run code in kernel context
    
    alt Execution completes
        Kernel-->>API: Return outputs, status='ok'
    else Timeout exceeded
        Kernel-->>API: Return status='timeout'
    else Error occurred
        Kernel-->>API: Return traceback, status='error'
    end
    
    API-->>RawClient: ResponseJupyterExecuteResponse
    RawClient-->>Client: ResponseJupyterExecuteResponse data
```

**Sources:** [sdk/python/agent_sandbox/jupyter/raw_client.py:28-95](), [sdk/python/agent_sandbox/types/jupyter_execute_response.py:10-48]()

### Session Management

Sessions automatically expire after 30 minutes of inactivity [sdk/python/agent_sandbox/jupyter/client.py:49](). Explicit session management is available through the SDK:

```python
# List active sessions
sessions = client.jupyter.list_sessions()

# Cleanup specific session
client.jupyter.delete_session(session_id="my_session")

# Cleanup all sessions
client.jupyter.delete_sessions()
```

**Sources:** [sdk/python/agent_sandbox/jupyter/client.py:123-203]()

## Node.js Execution

The Node.js execution system provides both stateless and stateful JavaScript execution. The SDK provides a `NodejsClient` to interact with these endpoints [sdk/python/agent_sandbox/nodejs/client.py:20-22]().

### Execute Parameters

The `execute_code()` method supports multiple Node.js versions and execution modes [sdk/python/agent_sandbox/nodejs/raw_client.py:30-91]().

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `code` | `str` | Yes | JavaScript code string to execute |
| `stateful` | `bool` | No | Enable persistent REPL session (maintains state) |
| `session_id` | `str` | No | Reuse existing session ID for stateful execution |
| `version` | `str` | No | "node20", "node22", "node24" or aliases |
| `files` | `Dict[str, str]` | No | Additional files to create in execution directory |
| `stdin` | `str` | No | Standard input for the process |

**Sources:** [sdk/python/agent_sandbox/nodejs/raw_client.py:58-83](), [sdk/python/agent_sandbox/nodejs/client.py:35-119]()

## Unified Code API

The unified code API at `/v1/code/execute` provides a single endpoint that dispatches to the appropriate runtime based on the `language` parameter [sdk/python/agent_sandbox/code/raw_client.py:25-66]().

### Unified Client Interface

Title: Unified Code Client Entities
```mermaid
graph TB
    subgraph "SDK Classes"
        CodeClient["CodeClient<br/>Sync Unified Interface"]
        AsyncCodeClient["AsyncCodeClient<br/>Async Unified Interface"]
        RawCodeClient["RawCodeClient<br/>HTTP Wrapper"]
    end
    
    subgraph "Core Method"
        ExecuteCode["execute_code()<br/>language, code, timeout, stateful, session_id"]
        GetCodeInfo["get_info()<br/>Supported runtimes"]
    end
    
    subgraph "Enum Types"
        Language["Language enum<br/>'python' | 'javascript' | 'nodejs'"]
    end
    
    subgraph "Response Types"
        CodeExecuteResponse["CodeExecuteResponse<br/>language, status, outputs, stdout, stderr"]
        ResponseCodeInfoResponse["ResponseCodeInfoResponse<br/>metadata about runtimes"]
    end
    
    subgraph "API Endpoint"
        PostCodeExecute["/v1/code/execute<br/>POST - Dispatches to runtime"]
        GetCodeInfoEP["/v1/code/info<br/>GET - Runtime metadata"]
    end
    
    CodeClient --> RawCodeClient
    AsyncCodeClient --> RawCodeClient
    
    RawCodeClient --> ExecuteCode
    RawCodeClient --> GetCodeInfo
    
    ExecuteCode --> Language
    ExecuteCode --> PostCodeExecute
    GetCodeInfo --> GetCodeInfoEP
    
    PostCodeExecute --> CodeExecuteResponse
    GetCodeInfoEP --> ResponseCodeInfoResponse
```

**Sources:** [sdk/python/agent_sandbox/code/client.py:16-213](), [sdk/python/agent_sandbox/code/raw_client.py:21-146](), [sdk/python/agent_sandbox/types/code_execute_response.py:10-58]()

### Stateful Execution via Unified API

The unified API supports stateful execution by setting `stateful=True`. When enabled, it routes the request through the Jupyter kernel (for Python) or Node.js REPL (for JavaScript) and maintains state using the provided `session_id` [sdk/python/agent_sandbox/code/raw_client.py:53-57]().

### Unified Response Model

The `CodeExecuteResponse` provides a normalized interface across runtimes:

```python
class CodeExecuteResponse(UniversalBaseModel):
    language: Language
    status: str
    outputs: Optional[List[Dict[str, Optional[Any]]]]
    code: str
    stdout: Optional[str]
    stderr: Optional[str]
    exit_code: Optional[int]
    traceback: Optional[List[str]]
    session_id: Optional[str]
```

**Sources:** [sdk/python/agent_sandbox/types/code_execute_response.py:10-58](), [sdk/js/src/api/types/CodeExecuteResponse.ts:8-27]()

---

# Page: Code Server (VSCode)

# Code Server (VSCode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/zh/_nav.json](website/docs/zh/_nav.json)
- [website/docs/zh/examples/browser.md](website/docs/zh/examples/browser.md)
- [website/docs/zh/guide/_meta.json](website/docs/zh/guide/_meta.json)
- [website/docs/zh/guide/basic/code-server.md](website/docs/zh/guide/basic/code-server.md)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This document describes the integrated VSCode Server (Code Server) component in the AIO Sandbox, which provides a full-featured Visual Studio Code development environment accessible through a web browser. For information about code execution capabilities, see [Code Execution](#4.4). For web-based terminal access, see [Shell Execution](#4.1).

## Purpose and Architecture

Code Server is an integrated development environment within the AIO Sandbox that allows for a complete IDE experience. It is built to solve the "single-purpose" limitation of traditional sandboxes by sharing a unified file system with the browser, shell, and MCP components [README.md:66-74]().

### System Integration

The Code Server service is one of the core "Multiple Interfaces" provided by the sandbox, alongside VNC and Jupyter [README.md:180-189](). It is proxied through the main sandbox entry point to provide a seamless web-based experience.

```mermaid
graph TB
    subgraph "External Access"
        Browser["Web Browser"]
    end
    
    subgraph "Container Gateway"
        GEM["GEM Server / Nginx Proxy"]
        PublicPort["Public Port :8080"]
    end
    
    subgraph "Code Server Service"
        CodeServerInternal["Code Server :8200"]
        VSCodeCore["VSCode Server Core"]
        ExtensionSystem["Extension Marketplace"]
        TerminalIntegration["Integrated Terminal"]
    end
    
    subgraph "Shared Resources"
        FileSystem["Unified File System /home/gem"]
        NodeRuntime["Node.js Runtime"]
        PythonRuntime["Python Interpreters"]
        GitSystem["Git Version Control"]
    end
    
    Browser -->|"http://localhost:8080/code-server/"| PublicPort
    PublicPort --> GEM
    GEM -->|"Proxy Pass /code-server/"| CodeServerInternal
    CodeServerInternal --> VSCodeCore
    VSCodeCore --> ExtensionSystem
    VSCodeCore --> TerminalIntegration
    
    CodeServerInternal --> FileSystem
    TerminalIntegration --> NodeRuntime
    TerminalIntegration --> PythonRuntime
    TerminalIntegration --> GitSystem
    VSCodeCore --> FileSystem
```

**Sources:** [README.md:52-57](), [README.md:68-74](), [website/docs/zh/guide/basic/code-server.md:7-12](), [website/docs/zh/guide/basic/code-server.md:26-31]()

### Port Configuration

Code Server operates on an internal port within the container, mapped and exposed via the unified dashboard [README.md:44-50]().

| Component | Internal Port | External Access URL |
|-----------|--------------|---------------------|
| Code Server | 8200 | `http://localhost:8080/code-server/` |
| GEM Server (Proxy) | 8080 | Routes `/code-server/*` |
| Dashboard UI | 8080 | `http://localhost:8080/index.html` |

**Sources:** [README.md:52-57](), [website/docs/zh/guide/basic/code-server.md:9-12](), [website/docs/zh/guide/start/quick-start.mdx:61-64]()

## Access and Authentication

### HTTP Access Flow

The sandbox is designed for rapid deployment and ease of use. By default, the Code Server instance is configured for immediate access without additional password prompts [website/docs/zh/guide/basic/code-server.md:14-14]().

```mermaid
graph LR
    Client["Client Request"]
    Nginx["Nginx Reverse Proxy"]
    CodeServerAuth["Code Server Auth Layer"]
    IDE["VSCode Interface"]
    
    Client -->|"GET /code-server/"| Nginx
    Nginx -->|"Proxy to Internal Port"| CodeServerAuth
    CodeServerAuth -->|"Bypass/Token Auth"| IDE
```

**Access URL:**
```
http://localhost:8080/code-server/
```

**Sources:** [README.md:55-55](), [website/docs/zh/guide/basic/code-server.md:9-14]()

## Features and Capabilities

### Core VSCode Features

Code Server provides the complete Visual Studio Code feature set adapted for the browser [website/docs/zh/guide/basic/code-server.md:18-24]():

| Feature Category | Capabilities |
|-----------------|--------------|
| **Editor** | Full VSCode interface, syntax highlighting, IntelliSense |
| **Extensions** | Access to the Open VSX / Extension Marketplace |
| **Terminal** | Integrated WebSocket terminal with shell access |
| **Debugging** | Built-in debugging for Node.js and Python |
| **Source Control** | Native Git integration and UI |

**Sources:** [README.md:180-189](), [website/docs/zh/guide/basic/code-server.md:18-24]()

### Unified File System Integration

A key differentiator of the AIO Sandbox is that the Code Server shares the same `/home/gem` filesystem used by the Browser, Shell, and File APIs [README.md:68-74](). This allows for a "Natural Language Space" to "Code Entity Space" bridge where agent actions are immediately visible in the IDE.

```mermaid
graph TB
    subgraph "Code Entity Space (Unified Filesystem)"
        ProjectDir["/home/gem/projects/"]
        DownloadDir["/home/gem/Downloads/"]
        WorkspaceDir["/home/gem/workspace/"]
        ConfigDir["/home/gem/.config/"]
    end
    
    subgraph "Natural Language & Agent Tools"
        VSCode["VSCode Editor Interface"]
        FileAPI["file.read_file / file.write_file"]
        BrowserMCP["browser_navigate / browser_screenshot"]
        ShellAPI["shell.exec_command"]
    end
    
    VSCode -- "Visual Edit" --> ProjectDir
    FileAPI -- "Programmatic I/O" --> WorkspaceDir
    BrowserMCP -- "Downloads Assets to" --> DownloadDir
    ShellAPI -- "Command Context" --> ProjectDir
```

**Sources:** [README.md:123-133](), [website/docs/zh/guide/basic/code-server.md:26-31](), [website/docs/zh/guide/basic/code-server.md:43-51]()

### Pre-installed Development Tools

The environment is pre-configured with essential runtimes [website/docs/zh/guide/basic/code-server.md:33-39]():
- **Node.js**: Includes `npm` and `yarn` package managers.
- **Python**: Includes `pip` and multiple interpreter versions.
- **Version Control**: Full `git` installation.

**Sources:** [website/docs/zh/guide/basic/code-server.md:33-39]()

## Workspace Organization

### Recommended Directory Structure

The sandbox environment defaults to the `/home/gem` directory for all operations [website/docs/zh/guide/basic/code-server.md:43-51]():

| Path | Purpose |
|------|---------|
| `/home/gem/projects/` | Primary location for user-created development projects |
| `/home/gem/Downloads/` | Target directory for files downloaded via the browser |
| `/home/gem/workspace/` | General workspace for transient tasks |
| `/home/gem/.config/` | Tool and extension configuration storage |

**Sources:** [website/docs/zh/guide/basic/code-server.md:43-51]()

### Project Management Workflow

Users can manage projects using the integrated terminal or the VSCode UI [website/docs/zh/guide/basic/code-server.md:53-72]():

1. **Create Project**: Use the terminal to initialize directories.
   ```bash
   mkdir -p /home/gem/projects/new-app
   cd /home/gem/projects/new-app
   npm init -y
   ```
2. **Open in IDE**: Use `File -> Open Folder` in the browser interface and select `/home/gem/projects/new-app`.
3. **Collaborate**: Agents can write code to these paths via `client.file.write_file`, and changes appear instantly in the Code Server editor.

**Sources:** [website/docs/zh/guide/basic/code-server.md:53-72](), [website/docs/zh/guide/start/quick-start.mdx:135-154]()

## Integration Patterns

### Multi-Tool Pipeline Example

Code Server serves as the visual anchor for pipelines where an agent uses the Browser to find information and the IDE to implement it.

```mermaid
sequenceDiagram
    participant Agent as AI Agent (SDK)
    participant Browser as Browser Service
    participant FS as Unified File System (/home/gem)
    participant IDE as Code Server (VSCode)
    
    Agent->>Browser: browser.get_info() / navigate
    Browser->>FS: Download documentation to /home/gem/Downloads
    Agent->>FS: file.write_file(/home/gem/projects/app.py)
    Note over IDE: Human reviews generated code in VSCode
    IDE->>FS: Manual polish and save
    Agent->>Agent: shell.exec_command("python3 app.py")
```

**Sources:** [README.md:116-133](), [README.md:206-215](), [website/docs/zh/guide/basic/code-server.md:27-31]()

---

# Page: Proxy Services

# Proxy Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/js/src/api/resources/proxy/client/Client.ts](sdk/js/src/api/resources/proxy/client/Client.ts)
- [sdk/js/src/api/resources/proxy/client/addExclude.ts](sdk/js/src/api/resources/proxy/client/addExclude.ts)
- [sdk/js/src/api/resources/proxy/client/addMapping.ts](sdk/js/src/api/resources/proxy/client/addMapping.ts)
- [sdk/js/src/api/resources/proxy/client/diagnose.ts](sdk/js/src/api/resources/proxy/client/diagnose.ts)
- [sdk/js/src/api/resources/proxy/client/index.ts](sdk/js/src/api/resources/proxy/client/index.ts)
- [sdk/js/src/api/resources/proxy/client/listExcludes.ts](sdk/js/src/api/resources/proxy/client/listExcludes.ts)
- [sdk/js/src/api/resources/proxy/client/listMappings.ts](sdk/js/src/api/resources/proxy/client/listMappings.ts)
- [sdk/js/src/api/resources/proxy/client/removeExclude.ts](sdk/js/src/api/resources/proxy/client/removeExclude.ts)
- [sdk/python/agent_sandbox/proxy/client.py](sdk/python/agent_sandbox/proxy/client.py)
- [sdk/python/agent_sandbox/proxy/raw_client.py](sdk/python/agent_sandbox/proxy/raw_client.py)
- [website/docs/en/_nav.json](website/docs/en/_nav.json)
- [website/docs/en/blog/announcing-0.mdx](website/docs/en/blog/announcing-0.mdx)
- [website/docs/en/blog/index.mdx](website/docs/en/blog/index.mdx)
- [website/docs/public/images/blog/announcing-0/0.png](website/docs/public/images/blog/announcing-0/0.png)
- [website/docs/public/images/blog/announcing-0/1.png](website/docs/public/images/blog/announcing-0/1.png)
- [website/docs/public/images/blog/announcing-0/10.png](website/docs/public/images/blog/announcing-0/10.png)
- [website/docs/public/images/blog/announcing-0/11.png](website/docs/public/images/blog/announcing-0/11.png)
- [website/docs/public/images/blog/announcing-0/12.png](website/docs/public/images/blog/announcing-0/12.png)
- [website/docs/public/images/blog/announcing-0/13.png](website/docs/public/images/blog/announcing-0/13.png)
- [website/docs/public/images/blog/announcing-0/14.png](website/docs/public/images/blog/announcing-0/14.png)
- [website/docs/zh/blog/announcing-0.mdx](website/docs/zh/blog/announcing-0.mdx)

</details>



## Purpose and Scope

This document describes the proxy services provided by AIO Sandbox to enable network access control and service exposure. The system provides two distinct proxy mechanisms:

1.  **Forward Proxy (TinyProxy)**: Enables outbound network access from the browser with proxy authentication support [website/docs/en/blog/announcing-0.mdx:68-68]().
2.  **Reverse Proxy (Nginx)**: Exposes internal sandbox services to external clients for preview and access via wildcard domains or specific path mappings [website/docs/en/blog/announcing-0.mdx:68-68]().

For information about authentication mechanisms that work with these proxy services, see **2.2 Authentication**. For browser-specific usage of the forward proxy, see **4.3 Browser Automation**.

---

## System Overview

AIO Sandbox integrates both forward and reverse proxy capabilities to support common Agent workflows. The forward proxy allows Agents to access external resources (including those behind corporate proxies or geographic restrictions), while the reverse proxy enables external access to services developed or running inside the sandbox [website/docs/en/blog/announcing-0.mdx:42-46]().

### Architecture Overview

The following diagram illustrates the relationship between external clients, internal proxy layers, and the sandbox services.

```mermaid
graph TB
    subgraph External["External Network"]
        Client["External Client"]
        ProxyServer["External Proxy Server<br/>(with auth)"]
        Internet["Internet Resources"]
    end
    
    subgraph Container["AIO Sandbox Container :8080"]
        subgraph Services["Internal Services"]
            Chrome["Chrome Browser<br/>:9222"]
            DevApp["Development Service<br/>e.g., :3000, :8000"]
        end
        
        subgraph ProxyLayer["Proxy Layer"]
            TinyProxy["TinyProxy<br/>:8118<br/>(Forward Proxy)"]
            Nginx["Nginx Gateway<br/>(Reverse Proxy)"]
        end
    end
    
    Client -->|"http://8000-sandbox.example.com"| Nginx
    Client -->|"/proxy/8000"| Nginx
    
    Nginx -->|"Route to internal port"| DevApp
    
    Chrome -->|"Outbound via proxy"| TinyProxy
    TinyProxy -->|"HTTP CONNECT"| ProxyServer
    ProxyServer --> Internet
```

Sources: [website/docs/en/blog/announcing-0.mdx:42-70](), [website/docs/en/blog/announcing-0.mdx:111-135]()

---

## Forward Proxy (TinyProxy)

### Purpose and Architecture

The forward proxy service uses **TinyProxy** to enable outbound network access from the Chrome browser inside the sandbox. TinyProxy is a lightweight HTTP/HTTPS proxy daemon that runs within the container [website/docs/en/blog/announcing-0.mdx:68-68]().

#### Why TinyProxy is Required

Chrome's `--remote-debugging-port` and standard proxy flags do not natively support proxy authentication credentials embedded in the URL format `http://user:pass@host:port` in all contexts. AIO Sandbox solves this by routing browser traffic through TinyProxy, which handles the upstream authentication headers [website/docs/en/blog/announcing-0.mdx:36-36]().

TinyProxy provides:
1.  **Authentication Handling**: Accepts outbound connections from the browser and injects `Proxy-Authorization` headers for the upstream server [website/docs/en/blog/announcing-0.mdx:68-68]().
2.  **Protocol Tunneling**: Supports HTTP CONNECT for secure HTTPS traffic.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Chrome as "Chrome Browser"
    participant Tiny as "TinyProxy<br/>:8118"
    participant ExtProxy as "External Proxy<br/>(with auth)"
    participant Target as "Target Website"
    
    Agent->>Chrome: Navigate to URL
    Chrome->>Tiny: HTTP CONNECT request
    Note over Chrome,Tiny: No auth needed locally
    
    Tiny->>ExtProxy: HTTP CONNECT with<br/>Proxy-Authorization header
    Note over Tiny,ExtProxy: TinyProxy handles credentials
    
    ExtProxy->>Target: Forward request
    Target-->>ExtProxy: Response
    ExtProxy-->>Tiny: Response
    Tiny-->>Chrome: Response
    Chrome-->>Agent: Page loaded
```

Sources: [website/docs/en/blog/announcing-0.mdx:66-69](), [website/docs/en/blog/announcing-0.mdx:36-37]()

### Configuration and Diagnostics

The forward proxy behavior can be diagnosed and modified via the Sandbox API and SDKs. Users can define bypass patterns (excludes) for internal or trusted domains [sdk/python/agent_sandbox/proxy/client.py:128-132]().

| Feature | Method / Endpoint | Description |
| :--- | :--- | :--- |
| **Diagnose** | `diagnose(url=...)` | Checks how a URL would be routed (direct vs proxy) [sdk/python/agent_sandbox/proxy/client.py:216-220]() |
| **Excludes** | `add_exclude(pattern=...)` | Adds a domain or CIDR pattern to bypass the proxy [sdk/python/agent_sandbox/proxy/client.py:154-161]() |
| **List** | `list_excludes()` | Lists all active bypass patterns [sdk/python/agent_sandbox/proxy/client.py:128-132]() |

Sources: [sdk/python/agent_sandbox/proxy/client.py:128-232](), [sdk/js/src/api/resources/proxy/client/Client.ts:222-250]()

---

## Reverse Proxy (Nginx)

### Purpose and Architecture

The reverse proxy enables external clients to access services running inside the sandbox. This is essential for previewing web applications developed by Agents or accessing integrated tools [website/docs/en/blog/announcing-0.mdx:68-68]().

The gateway provides two distinct access patterns:

1.  **Subdomain-based routing**: Uses wildcard DNS pattern `{port}-{domain}` [website/docs/en/blog/announcing-0.mdx:68-68]().
2.  **Path-based routing**: Uses URL path prefixes `/proxy|/absproxy/{port}` [website/docs/en/blog/announcing-0.mdx:68-68]().

### Programmable Mappings

Mappings between external host patterns and internal ports can be managed dynamically via the API [sdk/python/agent_sandbox/proxy/client.py:61-66]().

```mermaid
graph LR
    subgraph ProxyClient["ProxyClient (Python/JS SDK)"]
        add_mapping["add_mapping(source, target)"]
        list_mappings["list_mappings()"]
        remove_mapping["remove_mapping(source)"]
    end

    subgraph NginxConfig["Nginx Proxy Logic"]
        SourcePattern["Source Pattern<br/>(*.myapp.com)"]
        TargetPort["Target Port<br/>(:3000)"]
    end

    add_mapping -->|POST v1/proxy/mappings| NginxConfig
    list_mappings -->|GET v1/proxy/mappings| NginxConfig
```

*   **Source Pattern**: Supports wildcards (e.g., `*.example.com`) and specific protocols/paths [sdk/python/agent_sandbox/proxy/client.py:69-70]().
*   **Target Address**: Typically a port (e.g., `:3000`) mapping to `127.0.0.1` inside the container [sdk/python/agent_sandbox/proxy/client.py:72-73]().

Sources: [sdk/python/agent_sandbox/proxy/client.py:61-126](), [sdk/js/src/api/resources/proxy/client/Client.ts:80-160]()

---

## Integration and Usage

### Common Access Patterns

| Pattern | Example URL | Internal Resolution |
| :--- | :--- | :--- |
| **Subdomain** | `http://3000-sandbox.example.com` | `localhost:3000` |
| **Path Proxy** | `http://sandbox.example.com/proxy/8000` | `localhost:8000` |
| **Absolute Proxy** | `http://sandbox.example.com/absproxy/3000` | `localhost:3000` (for absolute asset paths) |

Sources: [website/docs/en/blog/announcing-0.mdx:68-68](), [sdk/python/agent_sandbox/proxy/client.py:61-94]()

### Example: Dynamic Port Mapping via SDK

An agent can start a service and immediately expose it via the `ProxyClient` [sdk/python/agent_sandbox/proxy/client.py:18-20]().

```python
from agent_sandbox import Sandbox

client = Sandbox(base_url="http://localhost:8080")

# Map an external domain to an internal port
client.proxy.add_mapping(
    source="my-web-app.com",
    target=":3000"
)

# Verify routing
diagnosis = client.proxy.diagnose(url="http://my-web-app.com")
print(f"Routing to: {diagnosis.target}")
```

Sources: [sdk/python/agent_sandbox/proxy/client.py:85-94](), [sdk/python/agent_sandbox/proxy/client.py:216-232]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/python/agent_sandbox/types/skill_metadata.py](sdk/python/agent_sandbox/types/skill_metadata.py)
- [sdk/python/agent_sandbox/types/skill_registration_result.py](sdk/python/agent_sandbox/types/skill_registration_result.py)

</details>



The Skills System provides a framework for packaging, registering, and managing reusable capabilities within AIO Sandbox. Skills are self-contained units that bundle executable code with metadata, dependency specifications, and documentation. This system enables modular extension of sandbox functionality and provides a standardized way to distribute and execute pre-packaged operations.

For information about Model Context Protocol integration, see [Model Context Protocol (MCP)](#3.3). For general code execution capabilities, see [Code Execution](#4.4).

## Overview

Skills are directory-based packages stored in the filesystem that contain:
- Executable code (Python, JavaScript, or shell scripts)
- Metadata defined in `SKILL.md` front matter
- Dependency specifications
- Documentation and examples

The Skills System provides REST API endpoints for skill discovery, registration, and execution, allowing AI agents and applications to dynamically load and utilize pre-packaged capabilities.

## Architecture

### Skills API and Data Flow

The following diagram illustrates how the Skills System processes requests from the `SkillsClient` and maps them to the underlying filesystem and Pydantic models.

```mermaid
graph TB
    subgraph "REST API Endpoints"
        ListSkills["GET /v1/skills/metadatas<br/>list_metadata"]
        RegisterSkills["POST /v1/skills/register<br/>register_skills"]
        GetContent["GET /v1/skills/{name}<br/>get_content"]
        DeleteSkill["DELETE /v1/skills/{name}<br/>delete_skill"]
        ClearSkills["DELETE /v1/skills<br/>clear_skills"]
    end
    
    subgraph "File System Storage"
        SkillsDir["/home/gem/.skills/ or custom path"]
        SkillMD["SKILL.md<br/>YAML front matter + markdown"]
        MainCode["main.py or index.js<br/>Executable entry point"]
        Dependencies["requirements.txt or package.json<br/>Dependency specifications"]
    end
    
    subgraph "Processing Layer"
        YAMLParser["YAML front matter parser<br/>Extracts metadata dict"]
        DependencyInstaller["pip install or npm install<br/>Returns DependencyCommandResult"]
        FileReader["File content reader<br/>Returns raw content"]
    end
    
    subgraph "Response Types (Pydantic)"
        ResponseSkillMetadataCollection["ResponseSkillMetadataCollection<br/>data: List[SkillMetadata]"]
        ResponseSkillRegistrationResult["ResponseSkillRegistrationResult<br/>data: SkillRegistrationResult"]
        ResponseSkillContentResult["ResponseSkillContentResult<br/>data: SkillContentResult"]
        ResponseSkillMetadata["ResponseSkillMetadata<br/>data: SkillMetadata"]
    end
    
    ListSkills --> YAMLParser
    RegisterSkills --> YAMLParser
    RegisterSkills --> DependencyInstaller
    GetContent --> FileReader
    
    YAMLParser --> SkillsDir
    DependencyInstaller --> SkillsDir
    FileReader --> SkillsDir
    
    SkillsDir --> SkillMD
    SkillsDir --> MainCode
    SkillsDir --> Dependencies
    
    ListSkills --> ResponseSkillMetadataCollection
    RegisterSkills --> ResponseSkillRegistrationResult
    GetContent --> ResponseSkillContentResult
    DeleteSkill --> ResponseSkillMetadata
```

**Sources:** [sdk/python/agent_sandbox/types/skill_metadata.py:10-30](), [sdk/python/agent_sandbox/types/skill_registration_result.py:10-20]()

## Skill Package Structure

A skill is a directory containing specific files that define its behavior and metadata:

| File | Purpose | Required |
|------|---------|----------|
| `SKILL.md` | Markdown file with YAML front matter containing metadata | Yes |
| `main.py` or `index.js` | Primary executable script | Yes |
| `requirements.txt` | Python dependencies (for Python skills) | No |
| `package.json` | Node.js dependencies (for JS skills) | No |

### Metadata Structure

The `SKILL.md` file uses YAML front matter (delimited by `---`) to define skill metadata. The front matter is parsed into a dictionary and stored in the `SkillMetadata.metadata` field.

The `SkillMetadata` class is the primary container for this information:
- `name`: The unique identifier for the skill [sdk/python/agent_sandbox/types/skill_metadata.py:11-14]().
- `path`: The absolute path where the skill is located [sdk/python/agent_sandbox/types/skill_metadata.py:16-19]().
- `metadata`: A dictionary of key-value pairs parsed from the `SKILL.md` front matter [sdk/python/agent_sandbox/types/skill_metadata.py:21-24]().
- `dependency_commands`: A list of results from executing dependency installation commands [sdk/python/agent_sandbox/types/skill_metadata.py:26-29]().

**Sources:** [sdk/python/agent_sandbox/types/skill_metadata.py:10-30]()

## Skills Registration

### Registration Flow

Registration involves uploading skill files (often as a `.zip` or `.tar.gz` archive) to the sandbox. The system extracts the files, parses the metadata, and installs necessary dependencies.

```mermaid
sequenceDiagram
    participant Client as "SDK Client"
    participant RawClient as "RawSkillsClient"
    participant API as "Sandbox API (GEM Server)"
    participant FS as "File System"
    
    Client->>RawClient: register_skills(file, path, name)
    RawClient->>API: POST /v1/skills/register (multipart/form-data)
    
    Note over API: 1. Extract archive to path
    API->>FS: Write skill files
    
    Note over API: 2. Parse SKILL.md
    FS-->>API: Read YAML front matter
    
    Note over API: 3. Install dependencies
    API->>FS: Run pip install / npm install
    
    API-->>RawClient: 200 OK (SkillRegistrationResult)
    RawClient-->>Client: SkillRegistrationResult object
```

### Registration Response Structure

The `SkillRegistrationResult` model provides the status of the registration operation:
- `count`: Total number of skills successfully registered [sdk/python/agent_sandbox/types/skill_registration_result.py:11-14]().
- `registered`: A list of `SkillMetadata` objects for the newly registered skills [sdk/python/agent_sandbox/types/skill_registration_result.py:16-19]().

**Sources:** [sdk/python/agent_sandbox/types/skill_registration_result.py:10-20](), [sdk/python/agent_sandbox/types/skill_metadata.py:10-30]()

## Dependency Management

When a skill is registered, the system attempts to resolve its dependencies based on files like `requirements.txt`. The result of these operations is returned in the `dependency_commands` field of the metadata.

### Dependency Results

The system tracks the execution of dependency commands via the `DependencyCommandResult` model (referenced in `SkillMetadata`).
- `command`: The specific command executed (e.g., `pip install`).
- `success`: Boolean indicating if the installation succeeded.
- `stdout`/`stderr`: Output logs from the installation process.

**Sources:** [sdk/python/agent_sandbox/types/skill_metadata.py:26-29]()

## Relationship with MCP Tools

While Skills provide the packaging and lifecycle management, they are often exposed as tools via the Model Context Protocol (MCP). The sandbox automatically bridges registered skills into the MCP ecosystem, allowing agents to discover them as tools.

```mermaid
graph LR
    subgraph "Code Entity: Skills System"
        S1["SkillMetadata: 'web_search'"]
        S2["SkillMetadata: 'file_edit'"]
    end
    
    subgraph "Code Entity: MCP Hub"
        M1["MCP Tool: 'web_search'"]
        M2["MCP Tool: 'file_edit'"]
    end
    
    S1 -.->|"Registered via"| M1
    S2 -.->|"Registered via"| M2
    
    Agent["AI Agent"] -->|"execute_mcp_tool()"| M1
    M1 -->|"Executes code in"| S1
```

**Sources:** [sdk/python/agent_sandbox/types/skill_metadata.py:10-30](), [sdk/python/agent_sandbox/types/skill_registration_result.py:10-20]()

## SDK Usage Examples

### Python Skill Registration

```python
from agent_sandbox import Sandbox

client = Sandbox(base_url="http://localhost:8080")

# Register a skill from a zip file
with open("my_skill.zip", "rb") as f:
    result = client.skills.register_skills(
        file=f,
        path="/home/gem/skills/custom",
        name="custom_processor"
    )

print(f"Registered {result.count} skills.")
for skill in result.registered:
    print(f"Skill Name: {skill.name}")
    print(f"Metadata: {skill.metadata}")
```

### Listing Metadata

```python
# List all skills
collection = client.skills.list_metadata()
for skill in collection.data:
    print(f"Name: {skill.name}, Path: {skill.path}")
```

**Sources:** [sdk/python/agent_sandbox/types/skill_registration_result.py:10-20](), [sdk/python/agent_sandbox/types/skill_metadata.py:10-30]()

---

# Page: Dashboard UI

# Dashboard UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/public/aio-icon.png](website/docs/public/aio-icon.png)
- [website/docs/public/aio-light-logo.png](website/docs/public/aio-light-logo.png)
- [website/docs/public/images/browser-mcp.png](website/docs/public/images/browser-mcp.png)
- [website/docs/public/images/browser-screenshot.png](website/docs/public/images/browser-screenshot.png)
- [website/docs/public/images/code-jupyterlab.png](website/docs/public/images/code-jupyterlab.png)
- [website/docs/public/images/sandbox-dashboard.png](website/docs/public/images/sandbox-dashboard.png)
- [website/docs/public/images/sandbox_llms.png](website/docs/public/images/sandbox_llms.png)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



## Purpose and Scope

The Dashboard UI is the unified web interface for the AIO Sandbox, accessible at `/index.html`. It provides a browser-based development environment integrating four core views: Code, Browser, Terminal, and Jupyter. This page documents the dashboard's architecture, tab structure, URL routing, and integration with backend services.

The dashboard serves as the primary visual entry point for human users, while AI agents typically interact via the **Model Context Protocol (MCP)** or the **REST API**.

Sources: [README.md:52-57](), [website/docs/en/guide/start/quick-start.mdx:61-64](), [website/docs/zh/guide/start/quick-start.mdx:50-53]()

---

## Dashboard Architecture

The dashboard acts as a frontend aggregator, routing user interactions to multiple backend services running within the single AIO Sandbox Docker container. All services are unified under a shared filesystem at `/home/gem`.

### URL Routing and Entity Mapping

The following diagram maps the logical Dashboard components to the specific code entities and ports defined in the system architecture.

**System Entity Mapping**
```mermaid
graph TB
    User["User Browser"]
    
    subgraph "Entry Point (Nginx/GEM Server)"
        PublicPort["Port :8080"]
        Nginx["Nginx Reverse Proxy"]
    end
    
    subgraph "Dashboard UI Entities"
        Dashboard["index.html<br/>Dashboard Root"]
        VNCUI["/vnc/index.html<br/>noVNC Client"]
        VSCodeUI["/code-server/<br/>VSCode Web"]
        TermUI["/terminal<br/>Web Terminal"]
        JupyterUI["/jupyter<br/>Jupyter Lab"]
    end
    
    subgraph "Backend Service Entities"
        GEM["GEM Server"]
        CodeSrv["code-server"]
        JLab["jupyter-lab"]
        Wsproxy["websockify"]
        Xvnc["Xvnc"]
        Chrome["Chromium/Chrome"]
    end
    
    User --> PublicPort
    PublicPort --> Nginx
    
    Nginx --> Dashboard
    Nginx --> VNCUI
    Nginx --> VSCodeUI
    Nginx --> TermUI
    Nginx --> JupyterUI
    
    VNCUI --> Wsproxy
    Wsproxy --> Xvnc
    Xvnc --> Chrome
    
    VSCodeUI --> CodeSrv
    TermUI --> GEM
    JupyterUI --> JLab
```

**Dashboard Service Mapping Table**

| Dashboard Path | Service Entity | Port Mapping | Description |
|----------|----------------|------|---------|
| `/index.html` | Dashboard Assets | 8080 | Static frontend files [README.md:52-57]() |
| `/vnc/` | `noVNC` / `websockify` | 8080 | Visual browser interaction [README.md:171-174]() |
| `/code-server/` | `VSCode Server` | 8080 | Full IDE experience [README.md:181-185]() |
| `/terminal` | `Terminal` | 8080 | WebSocket-based shell access [README.md:181-185]() |
| `/jupyter` | `Jupyter Notebook` | 8080 | Interactive Python environment [README.md:181-185]() |
| `/v1/docs` | `API Documentation` | 8080 | OpenAPI specification [README.md:53]() |
| `/mcp` | `MCP Services` | 8080 | Model Context Protocol entry [README.md:56]() |

Sources: [README.md:52-57](), [website/docs/en/guide/start/quick-start.mdx:303-312](), [website/docs/zh/guide/start/quick-start.mdx:303-312]()

---

## Dashboard Tab Structure

The dashboard provides four primary tabs, each offering access to different development workflows. These tabs share a unified environment where files created in one interface are instantly accessible in others.

### Functional Data Flow

```mermaid
graph LR
    subgraph "Dashboard Tabs"
        CodeTab["Code (VSCode)"]
        BrowserTab["Browser (VNC)"]
        TermTab["Terminal (Bash)"]
        JupyterTab["Jupyter (Py3)"]
    end
    
    subgraph "Shared Infrastructure"
        FS["/home/gem<br/>Unified File System"]
        Env["Environment Variables"]
        Net["Proxy Services"]
    end
    
    CodeTab <--> FS
    BrowserTab <--> FS
    TermTab <--> FS
    JupyterTab <--> FS
    
    BrowserTab -.-> Net
    TermTab -.-> Env
```

Sources: [README.md:68-74](), [README.md:163-168](), [website/docs/en/guide/start/quick-start.mdx:257]()

---

## Code Tab (VSCode)

The Code Tab provides a full IDE experience powered by **VSCode Server**. It is configured to manage the project workspace within the sandbox.

### Implementation Details
- **Service:** `code-server`
- **URL Path:** `/code-server/`
- **Features:** Multi-file editing, integrated terminal, and full extension support.

Sources: [README.md:55](), [README.md:181-185](), [website/docs/zh/guide/start/quick-start.mdx:309]()

---

## Browser Tab (VNC/CDP)

The Browser Tab provides a visual window into the sandbox's Chromium instance. It supports both manual interaction via VNC and programmatic control via the Chrome DevTools Protocol (CDP).

### Component Interaction
The dashboard uses `noVNC` to render the remote desktop buffer in the browser.

```mermaid
graph TD
    subgraph "Frontend"
        UI["Browser Tab"]
        NoVNC["noVNC Client"]
    end
    
    subgraph "Service Stack"
        Proxy["Websockify"]
        VNC["Xvnc Server"]
        Chrome["Chromium Browser"]
    end
    
    UI --> NoVNC
    NoVNC --> Proxy
    Proxy --> VNC
    VNC --> Chrome
```

### Browser Actions
Users can perform manual actions, while agents use high-level tools or CDP.
- **Screenshot:** Programmatic access via `/v1/browser/screenshot` [website/docs/en/guide/start/quick-start.mdx:172-175]().
- **CDP URL:** Programmatic connection via `/v1/browser/info` [website/docs/en/guide/start/quick-start.mdx:230-233]().
- **Remote Desktop:** Visual access via `/vnc/index.html?autoconnect=true` [README.md:54]().

Sources: [README.md:170-174](), [website/docs/en/guide/start/quick-start.mdx:212-236](), [website/docs/zh/guide/start/quick-start.mdx:145-167]()

---

## Terminal Tab (Web Shell)

The Terminal Tab provides a persistent shell session.

### Technical Flow
1. **Frontend:** Captured via a web-based terminal emulator.
2. **Transport:** WebSocket connection to the backend shell service.
3. **Backend:** Command execution within the `/home/gem` directory.

Sources: [README.md:181-185](), [website/docs/en/guide/start/quick-start.mdx:308](), [website/docs/zh/guide/start/quick-start.mdx:111]()

---

## Jupyter Tab (Notebooks)

The Jupyter Tab integrates **Jupyter Lab** for interactive data science and Python code execution.

### Configuration
- **URL Path:** `/jupyter`
- **Execution:** Supports stateful code execution where variables and state persist across cells.
- **Persistence:** Notebooks saved in `/home/gem` are persistent.

Sources: [README.md:181-185](), [website/docs/en/guide/start/quick-start.mdx:274-288](), [website/docs/zh/guide/start/quick-start.mdx:311]()

---

## Summary of Integrated Workflow

The dashboard's primary strength is the **Unified Environment** where all tools operate on the same filesystem.

| Action | Tab | Result in Other Tabs |
|--------|-----|----------------------|
| `pip install package` | **Terminal** | `import package` works in **Jupyter** [website/docs/en/guide/start/quick-start.mdx:274-288]() |
| `git clone repo` | **Terminal** | Files appear in **Code** explorer [website/docs/en/guide/start/quick-start.mdx:291-292]() |
| `browser.download()` | **Browser** | File is editable in **Code** [README.md:70-71]() |
| `c.file.read_file()` | **API** | Accesses files created in any Tab [website/docs/en/guide/start/quick-start.mdx:295]() |

Sources: [README.md:68-74](), [website/docs/en/guide/start/quick-start.mdx:240-298](), [website/docs/zh/guide/start/quick-start.mdx:228-287]()

---

# Page: SDK Reference

# SDK Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [sdk/js/__test__/cjs.test.ts](sdk/js/__test__/cjs.test.ts)
- [sdk/js/__test__/esm.test.mjs](sdk/js/__test__/esm.test.mjs)
- [sdk/js/src/Client.ts](sdk/js/src/Client.ts)
- [sdk/js/src/api/resources/index.ts](sdk/js/src/api/resources/index.ts)
- [sdk/js/src/api/types/index.ts](sdk/js/src/api/types/index.ts)
- [sdk/js/src/index.ts](sdk/js/src/index.ts)
- [sdk/python/agent_sandbox/__init__.py](sdk/python/agent_sandbox/__init__.py)
- [sdk/python/agent_sandbox/client.py](sdk/python/agent_sandbox/client.py)
- [sdk/python/agent_sandbox/types/__init__.py](sdk/python/agent_sandbox/types/__init__.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [website/docs/public/v1/openapi.json](website/docs/public/v1/openapi.json)

</details>



This section documents the official Software Development Kits (SDKs) for programmatic interaction with AIO Sandbox. The SDKs provide language-idiomatic interfaces that abstract the underlying REST API, offering type-safe operations for sandbox management, shell execution, file operations, browser automation, code execution, and MCP integration.

For detailed documentation of individual SDKs, see:
- [Python SDK](#5.1) — Document Python SDK installation, usage patterns, sync/async clients, and all service modules
- [TypeScript/JavaScript SDK](#5.2) — Document TypeScript SDK installation, usage patterns, and API methods
- [SDK Architecture](#5.3) — Explain the internal architecture of SDKs including raw clients, high-level clients, type system, and response handling
- [SDK Generation with Fern](#5.4) — Explain how SDKs are auto-generated from OpenAPI specifications using Fern

For REST API documentation without SDK abstraction, see [REST API Overview](#3.2).

---

## Available SDKs

AIO Sandbox provides two primary official client libraries, both auto-generated from the OpenAPI specification to ensure consistent alignment with the Sandbox Service.

| Language | Package Name | Registry | Python Version | Node Version |
|----------|--------------|----------|----------------|--------------|
| **Python** | `agent-sandbox` | PyPI | >=3.8 | N/A |
| **JavaScript/TypeScript** | `@agent-infra/sandbox` | npm | N/A | >=18.0.0 |

All SDKs are **auto-generated from the OpenAPI specification** using Fern, ensuring consistent interfaces and guaranteed alignment with the REST API at [website/docs/public/v1/openapi.json:1-6]().

Sources: [sdk/python/pyproject.toml:5-26](), [sdk/js/package.json:2-54]()

---

## SDK Architecture Overview

The following diagram illustrates how SDKs provide layered abstractions over the REST API, mapping high-level client classes to the underlying service modules.

### SDK to Code Entity Mapping
```mermaid
graph TB
    subgraph "Application Layer"
        App["User Application<br/>(Python/JS code)"]
    end
    
    subgraph "SDK Layer (Code Entities)"
        subgraph "Python: agent_sandbox"
            PyClient["Class: Sandbox / AsyncSandbox"]
            PyWrapper["Class: SyncClientWrapper"]
            
            subgraph "Service Clients"
                PyShell["Class: ShellClient"]
                PyFile["Class: FileClient"]
                PyBrowser["Class: BrowserClient"]
                PyJupyter["Class: JupyterClient"]
            end
        end
        
        subgraph "JS: @agent-infra/sandbox"
            JSClient["Class: SandboxClient"]
            JSProvider["Class: VolcengineProvider"]
        end
    end
    
    subgraph "Service Layer (Sandbox Container)"
        FastAPI["FastAPI App<br/>(openapi.json)"]
    end
    
    App --> PyClient
    App --> JSClient
    
    PyClient --> PyWrapper
    PyWrapper --> PyShell
    PyWrapper --> PyFile
    PyWrapper --> PyBrowser
    
    PyShell --> FastAPI
    JSClient --> FastAPI
    JSProvider --> FastAPI
```

**Key Architecture Principles:**

1. **Separation of Concerns**: Each SDK module maps to a specific API endpoint group (e.g., `shell` maps to `/v1/shell/*`) [sdk/python/agent_sandbox/client.py:85-102]().
2. **Type Safety**: Over 170 types (like `ShellCommandResult` or `FileReadResult`) are generated from OpenAPI schema definitions [sdk/python/agent_sandbox/types/__init__.py:9-178]().
3. **Transport Abstraction**: SDKs handle HTTP details (headers, authentication via `SyncClientWrapper`, and serialization) internally [sdk/python/agent_sandbox/client.py:74-83]().

Sources: [sdk/python/agent_sandbox/client.py:31-100](), [sdk/python/agent_sandbox/types/__init__.py:9-178](), [website/docs/public/v1/openapi.json:9-106]()

---

## SDK Module Organization

The SDKs are organized into modules that correspond to the functional areas of the sandbox.

### Service Module Mapping
```mermaid
graph LR
    subgraph "Python SDK (agent_sandbox)"
        S_Client["Class: Sandbox"]
        S_Shell["Property: shell"]
        S_File["Property: file"]
        S_Browser["Property: browser"]
        S_Jupyter["Property: jupyter"]
    end
    
    subgraph "REST API Operation IDs"
        Op_Shell["exec_command_v1_shell_exec_post"]
        Op_File["read_file_v1_file_read_post"]
        Op_Ctx["get_sandbox_context_v1_sandbox_get"]
    end
    
    S_Client -->|"sandbox.get_context()"| Op_Ctx
    S_Shell -->|"shell.exec_command()"| Op_Shell
    S_File -->|"file.read()"| Op_File
```

**Module Responsibilities:**

- **`sandbox`**: Context retrieval and package listings [website/docs/public/v1/openapi.json:9-68]().
- **`shell`**: Command execution and session management [website/docs/public/v1/openapi.json:69-182]().
- **`file`**: File I/O, search, and `str_replace_editor` operations [sdk/python/agent_sandbox/client.py:129-134]().
- **`browser`**: Screenshot capture, GUI actions, and CDP access [sdk/python/agent_sandbox/client.py:161-167]().
- **`jupyter` / `nodejs`**: Stateful and stateless code execution [sdk/python/agent_sandbox/client.py:137-150]().
- **`mcp`**: Model Context Protocol tool listing and invocation [sdk/python/agent_sandbox/client.py:152-158]().

Sources: [sdk/python/agent_sandbox/client.py:83-100](), [website/docs/public/v1/openapi.json:9-220]()

---

## Type System and Code Generation

All SDK types are auto-generated from the OpenAPI specification to ensure type safety. The Python SDK utilizes Pydantic for validation, while the TypeScript SDK provides full interface definitions.

- **Python Types**: Includes models such as `ShellCommandResult`, `FileReadResult`, and `SandboxResponse` [sdk/python/agent_sandbox/types/__init__.py:9-178]().
- **TypeScript Types**: Exported from `@agent-infra/sandbox/api/types` [sdk/js/src/api/types/index.ts:1-163]().

Sources: [sdk/python/agent_sandbox/types/__init__.py:1-178](), [sdk/js/src/api/types/index.ts:1-163]()

---

## Provider System for Cloud Deployment

The JavaScript SDK includes a specialized **provider system** for managing remote sandbox instances on cloud platforms, specifically Volcengine VEFAAS.

- **`VolcengineProvider`**: Manages the lifecycle of sandboxes (create, delete, get, list) via the Volcengine API.
- **`SandboxClient`**: The main entry point for interacting with an active sandbox instance [sdk/js/src/Client.ts:32-52]().

**Example Usage (JS):**
```typescript
import { SandboxClient } from '@agent-infra/sandbox';

const client = new SandboxClient({
  baseUrl: 'http://localhost:8080'
});

const context = await client.sandbox.getContext();
```

Sources: [sdk/js/src/Client.ts:32-144](), [sdk/js/__test__/esm.test.mjs:22-26]()

---

## Package Dependencies

### Python SDK (`agent-sandbox`)
| Dependency | Purpose |
|------------|---------|
| `httpx[socks]` | Async HTTP client with proxy support [sdk/python/pyproject.toml:28-28]() |
| `pydantic` | Data validation and settings management [sdk/python/pyproject.toml:29-29]() |
| `volcengine-python-sdk` | Integration with Volcengine cloud services [sdk/python/pyproject.toml:31-31]() |

### JavaScript SDK (`@agent-infra/sandbox`)
- **Runtime**: Zero-dependency for the core API (uses native `fetch`).
- **Engines**: Requires Node.js versions compatible with modern fetch API.
- **Module Support**: Provides both CommonJS and ESM exports [sdk/js/__test__/cjs.test.ts:8-17](), [sdk/js/__test__/esm.test.mjs:5-13]().

Sources: [sdk/python/pyproject.toml:27-32](), [sdk/js/__test__/cjs.test.ts:1-30]()

---

## Next Steps

For detailed information on using each SDK:

- **[Python SDK](#5.1)**: Installation, API reference, and async usage.
- **[TypeScript/JavaScript SDK](#5.2)**: Installation and provider configuration.
- **[SDK Architecture](#5.3)**: Deep dive into the `ClientWrapper` and generated types.
- **[SDK Generation with Fern](#5.4)**: How to update SDKs when the API changes.

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/js/src/Client.ts](sdk/js/src/Client.ts)
- [sdk/js/src/api/resources/code/client/requests/CodeExecuteRequest.ts](sdk/js/src/api/resources/code/client/requests/CodeExecuteRequest.ts)
- [sdk/js/src/api/resources/index.ts](sdk/js/src/api/resources/index.ts)
- [sdk/js/src/api/resources/jupyter/client/requests/JupyterCreateSessionRequest.ts](sdk/js/src/api/resources/jupyter/client/requests/JupyterCreateSessionRequest.ts)
- [sdk/js/src/api/resources/jupyter/client/requests/JupyterExecuteRequest.ts](sdk/js/src/api/resources/jupyter/client/requests/JupyterExecuteRequest.ts)
- [sdk/js/src/api/types/CodeExecuteResponse.ts](sdk/js/src/api/types/CodeExecuteResponse.ts)
- [sdk/js/src/api/types/index.ts](sdk/js/src/api/types/index.ts)
- [sdk/python/agent_sandbox/__init__.py](sdk/python/agent_sandbox/__init__.py)
- [sdk/python/agent_sandbox/client.py](sdk/python/agent_sandbox/client.py)
- [sdk/python/agent_sandbox/code/client.py](sdk/python/agent_sandbox/code/client.py)
- [sdk/python/agent_sandbox/code/raw_client.py](sdk/python/agent_sandbox/code/raw_client.py)
- [sdk/python/agent_sandbox/file/client.py](sdk/python/agent_sandbox/file/client.py)
- [sdk/python/agent_sandbox/file/raw_client.py](sdk/python/agent_sandbox/file/raw_client.py)
- [sdk/python/agent_sandbox/jupyter/client.py](sdk/python/agent_sandbox/jupyter/client.py)
- [sdk/python/agent_sandbox/jupyter/raw_client.py](sdk/python/agent_sandbox/jupyter/raw_client.py)
- [sdk/python/agent_sandbox/shell/client.py](sdk/python/agent_sandbox/shell/client.py)
- [sdk/python/agent_sandbox/shell/raw_client.py](sdk/python/agent_sandbox/shell/raw_client.py)
- [sdk/python/agent_sandbox/types/__init__.py](sdk/python/agent_sandbox/types/__init__.py)
- [sdk/python/agent_sandbox/types/code_execute_response.py](sdk/python/agent_sandbox/types/code_execute_response.py)
- [sdk/python/publish.sh](sdk/python/publish.sh)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [website/docs/en/api/index.scss](website/docs/en/api/index.scss)
- [website/docs/en/guide/basic/authentication.md](website/docs/en/guide/basic/authentication.md)
- [website/docs/public/v1/openapi.json](website/docs/public/v1/openapi.json)
- [website/docs/zh/guide/basic/_meta.json](website/docs/zh/guide/basic/_meta.json)
- [website/docs/zh/guide/basic/authentication.md](website/docs/zh/guide/basic/authentication.md)
- [website/docs/zh/guide/basic/file.mdx](website/docs/zh/guide/basic/file.mdx)
- [website/public/index.html](website/public/index.html)

</details>



The Python SDK (`agent-sandbox`) provides a programmatic interface for interacting with the AIO Sandbox REST API. This document covers the SDK's architecture, installation, core client classes, module-based API structure, comprehensive type system with Pydantic models, and service modules. The SDK supports both synchronous and asynchronous programming patterns.

For information about the Node.js/TypeScript SDK, see [5.2 TypeScript/JavaScript SDK](). For details on SDK generation from OpenAPI specifications, see [5.4 SDK Generation with Fern]().

---

## Installation and Requirements

### Package Information

The Python SDK is distributed via PyPI as `agent-sandbox`.

| Property | Value |
|----------|-------|
| **Package Name** | `agent-sandbox` |
| **Current Version** | `0.0.27` |
| **Python Support** | `>=3.8` |
| **Repository** | `https://github.com/agent-infra/sandbox-sdk` |

**Sources:** [sdk/python/pyproject.toml:6-7](), [sdk/python/pyproject.toml:26]()

### Dependencies

The SDK requires the following core dependencies:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `httpx[socks]` | `>=0.23.0,<1` | HTTP client with SOCKS proxy support |
| `pydantic` | `>=1.9.0,<3` | Data validation and type system |
| `typing_extensions` | `>=4.0.0` (Python <3.10) | Backported typing features |
| `volcengine-python-sdk` | `>=4.0.17` | Volcengine cloud provider integration |

**Sources:** [sdk/python/pyproject.toml:27-32]()

---

## Core Client Architecture

### Client Classes

The SDK provides two primary entry points located in `agent_sandbox.client`:

- **`Sandbox`**: Synchronous client for blocking I/O operations. [sdk/python/agent_sandbox/client.py:32-60]()
- **`AsyncSandbox`**: Asynchronous client for `async/await` patterns. [sdk/python/agent_sandbox/client.py:11-28]()

Both clients expose a module-based API structure where each service (shell, file, browser, etc.) is accessed as a property of the main client.

**Client Initialization and Data Flow**

The following diagram bridges the Natural Language concepts to the Code Entity Space by showing how the high-level `Sandbox` class delegates to internal wrappers and specific service clients.

**Diagram: SDK Code Entity Mapping**
```mermaid
graph TB
    subgraph "Client Layer (agent_sandbox.client)"
        Sandbox["Sandbox (Sync)"]
        AsyncSandbox["AsyncSandbox (Async)"]
    end
    
    subgraph "Internal Wrapper (agent_sandbox.core.client_wrapper)"
        SyncWrapper["SyncClientWrapper"]
        AsyncWrapper["AsyncClientWrapper"]
    end
    
    subgraph "Service Modules (agent_sandbox.*.client)"
        Shell["ShellClient"]
        File["FileClient"]
        Browser["BrowserClient"]
        Jupyter["JupyterClient"]
        Mcp["McpClient"]
    end
    
    subgraph "Raw Implementation (agent_sandbox.*.raw_client)"
        RawShell["RawShellClient"]
        RawFile["RawFileClient"]
    end

    Sandbox --> SyncWrapper
    AsyncSandbox --> AsyncWrapper
    
    Sandbox --"Property Access"--> Shell
    Sandbox --"Property Access"--> File
    
    Shell --> RawShell
    File --> RawFile
    
    RawShell --"HTTP Request"--> SyncWrapper
    RawFile --"HTTP Request"--> SyncWrapper
```

**Sources:** [sdk/python/agent_sandbox/client.py:62-102](), [sdk/python/agent_sandbox/shell/client.py:22-25](), [sdk/python/agent_sandbox/shell/raw_client.py:28-30]()

### Usage Patterns

**Synchronous Client:**

```python
from agent_sandbox import Sandbox

client = Sandbox(base_url="http://localhost:8080")

# Accessing the shell module
result = client.shell.exec_command(command="ls -la")
print(result.data.output)
```

**Asynchronous Client:**

```python
from agent_sandbox import AsyncSandbox
import asyncio

async def main():
    client = AsyncSandbox(base_url="http://localhost:8080")
    result = await client.shell.exec_command(command="ls -la")
    print(result.data.output)

asyncio.run(main())
```

**Sources:** [sdk/python/agent_sandbox/client.py:53-59](), [sdk/python/agent_sandbox/shell/client.py:97-106]()

---

## Service Modules

The SDK is organized into modules that correspond to the backend services defined in the OpenAPI specification. Each module typically consists of a high-level `Client` and a `RawClient` that returns the underlying `HttpResponse` object.

| Module | Purpose | Key Methods |
|--------|---------|-------------|
| `shell` | Command execution and session management | `exec_command`, `view`, `wait_for_process`, `write_to_process` |
| `file` | File system operations | `read_file`, `write_file`, `replace_in_file`, `search_in_file`, `str_replace_editor` |
| `jupyter` | Persistent Python execution | `execute_code`, `create_session`, `list_sessions`, `delete_session` |
| `browser` | Playwright/CDP based browser control | `get_info`, `screenshot`, `execute_action` |
| `mcp` | Model Context Protocol tools | `list_mcp_tools`, `call_mcp_tool`, `list_servers` |
| `code` | Stateless code execution | `execute`, `get_info` |

**Sources:** [sdk/python/agent_sandbox/client.py:104-180](), [website/docs/public/v1/openapi.json:9-102]()

### Shell Module Implementation
The `ShellClient` provides methods for interacting with shell sessions. It supports both synchronous execution and asynchronous streaming via SSE by sending the `Accept: text/event-stream` header.

```python
# Executing a command in a specific directory
result = client.shell.exec_command(
    command="npm install",
    exec_dir="/home/gem/project",
    timeout=60.0
)
```

**Sources:** [sdk/python/agent_sandbox/shell/client.py:37-51](), [sdk/python/agent_sandbox/shell/raw_client.py:32-46](), [website/docs/public/v1/openapi.json:73-74]()

### File Module Implementation
The `FileClient` handles both text and binary data. It supports advanced editing features like `str_replace_editor` for AI-driven file modifications.

```python
# Reading a specific range of lines
result = client.file.read_file(
    file="/home/gem/app.py",
    start_line=10,
    end_line=20
)
```

**Sources:** [sdk/python/agent_sandbox/file/client.py:22-24](), [sdk/python/agent_sandbox/__init__.py:191]()

---

## Type System

The SDK uses a robust type system built on Pydantic. All API responses are wrapped in a generic `Response` or a specialized response type.

### Response Structure and Entity Mapping

This diagram maps the SDK's type entities to the response structure returned by the API.

**Diagram: Response Type Entity Mapping**
```mermaid
classDiagram
    class Response_ShellCommandResult_ {
        +bool success
        +str message
        +ShellCommandResult data
    }
    class ShellCommandResult {
        +str id
        +str output
        +int exit_code
        +CommandStatus status
    }
    class CommandStatus {
        <<enumeration>>
        RUNNING
        COMPLETED
        FAILED
        TIMEOUT
    }
    Response_ShellCommandResult_ *-- ShellCommandResult
    ShellCommandResult *-- CommandStatus
```

**Sources:** [sdk/python/agent_sandbox/shell/raw_client.py:112-121](), [sdk/python/agent_sandbox/types/__init__.py:153](), [website/docs/public/v1/openapi.json:88]()

### Type Imports
All models and types are exported from the root `agent_sandbox` package and the `agent_sandbox.types` sub-package.

```python
from agent_sandbox import (
    ShellCommandResult, 
    FileReadResult, 
    JupyterExecuteResponse,
    Action_Click
)
```

**Sources:** [sdk/python/agent_sandbox/__init__.py:9-178](), [sdk/python/agent_sandbox/types/__init__.py:9-157]()

---

## Implementation Details

### Raw vs. High-Level Clients
Every service module includes a `with_raw_response` property. While the high-level client returns the `data` field directly, the raw client returns an `HttpResponse` object containing headers and status codes.

```python
# High-level
data = client.shell.exec_command(command="ls")

# Raw
response = client.shell.with_raw_response.exec_command(command="ls")
print(response.status_code)
print(response.data.success)
```

**Sources:** [sdk/python/agent_sandbox/shell/client.py:26-35](), [sdk/python/agent_sandbox/shell/raw_client.py:121]()

### Dynamic Imports
To improve initial load time, the SDK utilizes a dynamic import system in `__init__.py`. Types and clients are only loaded into memory when accessed.

```python
# Internal dynamic import mapping in agent_sandbox/__init__.py
_dynamic_imports: typing.Dict[str, str] = {
    "Action": ".browser",
    "Sandbox": ".client",
    "ShellCommandResult": ".types",
}
```

**Sources:** [sdk/python/agent_sandbox/__init__.py:223-241]()

### Error Handling
The SDK defines specific error classes like `UnprocessableEntityError` for 422 validation errors, which include the detailed `HttpValidationError` body from the API.

**Sources:** [sdk/python/agent_sandbox/shell/raw_client.py:122-132](), [sdk/python/agent_sandbox/__init__.py:179]()

---

# Page: TypeScript/JavaScript SDK

# TypeScript/JavaScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [sdk/js/__test__/cjs.test.ts](sdk/js/__test__/cjs.test.ts)
- [sdk/js/__test__/core/fetcher.test.ts](sdk/js/__test__/core/fetcher.test.ts)
- [sdk/js/__test__/core/form-data-utils.test.ts](sdk/js/__test__/core/form-data-utils.test.ts)
- [sdk/js/__test__/core/makeRequest.test.ts](sdk/js/__test__/core/makeRequest.test.ts)
- [sdk/js/__test__/esm.test.mjs](sdk/js/__test__/esm.test.mjs)
- [sdk/js/__test__/integration.test.ts](sdk/js/__test__/integration.test.ts)
- [sdk/js/__test__/types/fetch.test.ts](sdk/js/__test__/types/fetch.test.ts)
- [sdk/js/package.json](sdk/js/package.json)
- [sdk/js/src/api/resources/browser/client/Client.ts](sdk/js/src/api/resources/browser/client/Client.ts)
- [sdk/js/src/api/resources/code/client/Client.ts](sdk/js/src/api/resources/code/client/Client.ts)
- [sdk/js/src/api/resources/file/client/Client.ts](sdk/js/src/api/resources/file/client/Client.ts)
- [sdk/js/src/api/resources/jupyter/client/Client.ts](sdk/js/src/api/resources/jupyter/client/Client.ts)
- [sdk/js/src/index.ts](sdk/js/src/index.ts)
- [sdk/js/src/providers/README.md](sdk/js/src/providers/README.md)
- [sdk/js/src/providers/sign.ts](sdk/js/src/providers/sign.ts)
- [sdk/js/src/providers/volcengine.e2e.test.ts](sdk/js/src/providers/volcengine.e2e.test.ts)
- [sdk/js/src/providers/volcengine.ts](sdk/js/src/providers/volcengine.ts)
- [sdk/js/tsconfig.json](sdk/js/tsconfig.json)
- [sdk/js/vitest.config.ts](sdk/js/vitest.config.ts)

</details>



The TypeScript/JavaScript SDK (`@agent-infra/sandbox`) provides a Promise-based client for programmatic interaction with AIO Sandbox instances. This page covers installation, usage patterns, API methods, and the cloud provider system for managing sandbox lifecycle.

For Python SDK documentation, see [Python SDK](). For SDK architecture and code generation details, see [SDK Architecture]() and [SDK Generation with Fern]().

---

## Purpose and Scope

This SDK enables TypeScript and JavaScript developers to:
- Execute shell commands and manage terminal sessions via `bash` and `shell` resources.
- Perform file operations (read, write, search, replace) through the `file` resource.
- Control browser automation via CDP and GUI actions using `browser`.
- Execute code in Jupyter and Node.js environments via `jupyter` and `code`.
- Manage sandbox instances via cloud providers (Volcengine VEFAAS).

The SDK is distributed as both CommonJS and ES modules with full TypeScript type definitions.

Sources: [sdk/js/src/Client.ts:1-30](), [sdk/js/package.json:1-55](), [sdk/js/src/index.ts:1-6]()

---

## Installation

Install via npm or yarn:

```bash
npm install @agent-infra/sandbox
```

The package requires Node.js version 18.0.0 or higher. The SDK supports both ESM and CommonJS environments.

| Export Type | Path | Description |
|-------------|------|-------------|
| CommonJS | `./dist/cjs/index.js` | For Node.js `require()` |
| ES Module | `./dist/esm/index.mjs` | For ES6 `import` |
| TypeScript | `./dist/types/index.d.ts` | Type definitions |

Sources: [sdk/js/package.json:1-14](), [sdk/js/package.json:52-54](), [sdk/js/__test__/esm.test.mjs:1-28](), [sdk/js/__test__/cjs.test.ts:1-31]()

---

## Basic Usage

### Client Initialization

The `SandboxClient` is the primary entry point. It requires a `baseUrl` or `environment` to connect to the sandbox services.

```typescript
import { SandboxClient } from '@agent-infra/sandbox';

const client = new SandboxClient({ 
  baseUrl: 'http://localhost:8080' 
});
```

### Shell Execution

The SDK provides a `bash` namespace for executing commands. It supports both synchronous and asynchronous modes.

```typescript
// Execute a command synchronously
const response = await client.bash.exec({ 
  command: 'ls -la',
  timeout: 30
});

if (response.ok) {
  console.log(response.body.stdout);
}
```

### File Operations

```typescript
// Read file contents
const fileResponse = await client.file.read({ 
  path: '/home/gem/app.py' 
});

// Write file
await client.file.write({
  path: '/home/gem/test.txt',
  content: 'Hello from SDK'
});
```

Sources: [sdk/js/src/Client.ts:31-65](), [sdk/js/src/api/resources/bash/client/Client.ts:38-43](), [sdk/js/__test__/integration.test.ts:1-50]()

---

## SDK Architecture

### Code Entity Mapping

The following diagram bridges the high-level SDK namespaces to the internal class implementations and their respective REST endpoints.

```mermaid
graph TB
    subgraph "SandboxClient [Client.ts]"
        C["SandboxClient"]
        C --> B["bash: Bash"]
        C --> F["file: File_"]
        C --> BR["browser: Browser"]
        C --> J["jupyter: Jupyter"]
        C --> CD["code: Code"]
    end

    subgraph "Resource Implementation [api/resources/*/client/Client.ts]"
        B_Impl["Bash.exec()"]
        F_Impl["File_.read()"]
        BR_Impl["Browser.screenshot()"]
        CD_Impl["Code.execute()"]
    end

    subgraph "Network Layer [core/fetcher.ts]"
        PostBash["POST /v1/bash/exec"]
        PostFile["POST /v1/file/read"]
        PostCode["POST /v1/code/execute"]
    end

    B --> B_Impl
    F --> F_Impl
    BR --> BR_Impl
    CD --> CD_Impl

    B_Impl -.-> PostBash
    F_Impl -.-> PostFile
    CD_Impl -.-> PostCode

    style C stroke-width:4px
```

**SDK Entity Mapping**: Shows the relationship between the `SandboxClient` properties and the underlying resource classes that perform network requests.

Sources: [sdk/js/src/Client.ts:31-138](), [sdk/js/src/api/resources/bash/client/Client.ts:51-55](), [sdk/js/src/api/resources/code/client/Client.ts:1-50]()

---

## Provider System

The SDK includes a provider system for managing the lifecycle of sandboxes on cloud platforms like Volcengine.

```mermaid
graph LR
    subgraph "Provider Interface [providers/base.ts]"
        Base["BaseProvider"]
    end

    subgraph "Implementations [providers/volcengine.ts]"
        Volc["VolcengineProvider"]
    end

    subgraph "Auth & Signing [providers/sign.ts]"
        HMAC["hmacSha256"]
        Sign["request() with SigV4"]
    end

    Volc -- "inherits" --> Base
    Volc -- "calls" --> Sign
    Sign -- "uses" --> HMAC
    Sign -- "fetches" --> API["open.volcengineapi.com"]
```

**Provider Architecture**: Shows the inheritance and utility structure for cloud-based sandbox management.

Sources: [sdk/js/src/providers/volcengine.ts:23-44](), [sdk/js/src/providers/sign.ts:110-237](), [sdk/js/src/providers/index.js:1-5]()

### VolcengineProvider

The `VolcengineProvider` manages VEFAAS (Volcengine Function as a Service) instances. It handles the complex SigV4 signing required for Volcengine APIs.

**Key Operations:**
- **Create**: Provisions a new sandbox via `createSandbox` with specific CPU/Memory limits.
- **Lifecycle**: Updates timeouts to keep sandboxes alive via `setSandboxTimeout`.
- **Retrieval**: Fetches sandbox details and associated API Gateway domains via `getSandbox`.
- **Cleanup**: Explicitly kills sandboxes via `deleteSandbox`.

```typescript
import { providers } from '@agent-infra/sandbox';

const provider = new providers.VolcengineProvider({
  accessKey: process.env.VOLCENGINE_ACCESS_KEY,
  secretKey: process.env.VOLCENGINE_SECRET_KEY,
  region: 'cn-beijing'
});

const result = await provider.createSandbox('my-function-id', 60);
const sandboxId = result.Result.SandboxId;
```

Sources: [sdk/js/src/providers/volcengine.ts:54-91](), [sdk/js/src/providers/volcengine.ts:101-129](), [sdk/js/src/providers/volcengine.ts:218-246](), [sdk/js/src/providers/README.md:19-44]()

---

## Build and Module Support

The SDK is built using `rslib` and `tsc`. It targets multiple module systems to ensure compatibility across the JS ecosystem.

| Target | Entry Point | File Extension |
|--------|-------------|----------------|
| **ESM** | `dist/esm/index.mjs` | `.mjs` |
| **CommonJS** | `dist/cjs/index.js` | `.js` |
| **Types** | `dist/types/index.d.ts` | `.d.ts` |

The `SandboxClient` uses a custom `fetcher` in the `core` module to handle cross-runtime HTTP requests, ensuring it works in both Node.js and browser-like environments. Testing is handled via `vitest` with specific configurations for Node environments.

Sources: [sdk/js/package.json:5-13](), [sdk/js/package.json:15-23](), [sdk/js/vitest.config.ts:1-21](), [sdk/js/tsconfig.json:1-28]()

---

# Page: SDK Architecture

# SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/js/src/Client.ts](sdk/js/src/Client.ts)
- [sdk/js/src/api/resources/index.ts](sdk/js/src/api/resources/index.ts)
- [sdk/js/src/api/types/index.ts](sdk/js/src/api/types/index.ts)
- [sdk/python/agent_sandbox/__init__.py](sdk/python/agent_sandbox/__init__.py)
- [sdk/python/agent_sandbox/client.py](sdk/python/agent_sandbox/client.py)
- [sdk/python/agent_sandbox/types/__init__.py](sdk/python/agent_sandbox/types/__init__.py)
- [sdk/python/agent_sandbox/util/__init__.py](sdk/python/agent_sandbox/util/__init__.py)
- [sdk/python/agent_sandbox/util/client.py](sdk/python/agent_sandbox/util/client.py)
- [sdk/python/agent_sandbox/util/raw_client.py](sdk/python/agent_sandbox/util/raw_client.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [website/docs/public/v1/openapi.json](website/docs/public/v1/openapi.json)

</details>



## Purpose and Scope

This document describes the internal architecture of the Python and TypeScript SDKs for the AIO Sandbox API. It covers the multi-layered client design, type system, response handling patterns, and code generation strategy. For SDK usage examples and installation instructions, see [Python SDK](5.1) and [TypeScript/JavaScript SDK](5.2). For information about how SDKs are generated from the OpenAPI specification, see [SDK Generation with Fern](5.4).

---

## High-Level Architecture

The SDK architecture follows a layered design pattern with clear separation between raw HTTP operations and developer-friendly abstractions.

```mermaid
graph TB
    subgraph "SDK Entry Points"
        SandboxSync["Sandbox<br/>(Sync Client)"]
        SandboxAsync["AsyncSandbox<br/>(Async Client)"]
    end
    
    subgraph "Service Clients Layer"
        ShellClient["ShellClient"]
        FileClient["FileClient"]
        JupyterClient["JupyterClient"]
        CodeClient["CodeClient"]
        BrowserClient["BrowserClient"]
        MCPClient["McpClient"]
        SkillsClient["SkillsClient"]
        SandboxClient["SandboxClient"]
    end
    
    subgraph "Raw Client Layer"
        RawShellClient["RawShellClient"]
        RawFileClient["RawFileClient"]
        RawJupyterClient["RawJupyterClient"]
        RawCodeClient["RawCodeClient"]
        RawBrowserClient["RawBrowserClient"]
        RawMCPClient["RawMcpClient"]
        RawSkillsClient["RawSkillsClient"]
        RawSandboxClient["RawSandboxClient"]
    end
    
    subgraph "Core Infrastructure"
        ClientWrapper["SyncClientWrapper / AsyncClientWrapper"]
        HttpxClient["httpx.Client / httpx.AsyncClient"]
        RequestOptions["RequestOptions"]
        ApiError["ApiError / UnprocessableEntityError"]
    end
    
    subgraph "Type System"
        Types["Pydantic Models<br/>ResponseShellCommandResult<br/>ResponseJupyterExecuteResponse<br/>etc."]
        Response["Response[T]<br/>HttpResponse[T]"]
    end
    
    SandboxSync --> ShellClient
    SandboxSync --> FileClient
    SandboxSync --> JupyterClient
    SandboxAsync --> ShellClient
    
    ShellClient --> RawShellClient
    FileClient --> RawFileClient
    JupyterClient --> RawJupyterClient
    CodeClient --> RawCodeClient
    
    RawShellClient --> ClientWrapper
    RawFileClient --> ClientWrapper
    RawJupyterClient --> ClientWrapper
    RawCodeClient --> ClientWrapper
    
    ClientWrapper --> HttpxClient
    ClientWrapper --> RequestOptions
    
    RawShellClient --> Response
    RawShellClient --> Types
    RawShellClient --> ApiError
    
    ShellClient -.extracts .data.-> Types
```

**Diagram: SDK Layered Architecture**

The SDK consists of three primary layers:

1. **Service Clients** - Developer-facing API that returns typed data objects.
2. **Raw Clients** - Low-level API that returns `HttpResponse` wrappers with metadata.
3. **Core Infrastructure** - HTTP client wrapper, error handling, and request configuration.

Sources: [sdk/python/agent_sandbox/client.py:32-102](), [sdk/python/agent_sandbox/util/client.py:14-58](), [sdk/python/agent_sandbox/util/raw_client.py:19-78]()

---

## Client Architecture

### Two-Layer Client Pattern

The SDK implements a dual-client pattern where each service module provides both a high-level client and a raw client. This design allows developers to choose between convenience and control.

| Client Type | Returns | Use Case | Access Method |
|------------|---------|----------|---------------|
| **High-Level Client** | Typed data objects (e.g., `Response`) | Standard usage, automatic response extraction | Direct module access (e.g., `client.util.convert_to_markdown()`) |
| **Raw Client** | `HttpResponse[T]` with response metadata | Advanced scenarios requiring headers, status codes | Via `.with_raw_response` property |

```mermaid
graph LR
    subgraph "High-Level Client"
        UtilClient["UtilClient"]
        convert_to_markdown["convert_to_markdown()"]
    end
    
    subgraph "Raw Client"
        RawUtilClient["RawUtilClient"]
        raw_convert["convert_to_markdown()"]
    end
    
    subgraph "Response Types"
        DataOnly["Response"]
        WithMetadata["HttpResponse[Response]<br/>- response: httpx.Response<br/>- data: Response"]
    end
    
    UtilClient --> convert_to_markdown
    convert_to_markdown --> RawUtilClient
    raw_convert --> WithMetadata
    convert_to_markdown -.extracts.-> DataOnly
    
    RawUtilClient --> raw_convert
```

**Diagram: High-Level vs Raw Client Flow**

Sources: [sdk/python/agent_sandbox/util/client.py:18-27](), [sdk/python/agent_sandbox/util/raw_client.py:23-63]()

### High-Level Client Implementation

High-level clients delegate to raw clients and extract the `.data` attribute from responses. This pattern is consistent across all service modules.

**Example: UtilClient**

[sdk/python/agent_sandbox/util/client.py:14-58]()

```python
class UtilClient:
    def __init__(self, *, client_wrapper: SyncClientWrapper):
        self._raw_client = RawUtilClient(client_wrapper=client_wrapper)
    
    def convert_to_markdown(self, *, uri: str, ...) -> Response:
        _response = self._raw_client.convert_to_markdown(uri=uri, ...)
        return _response.data  # Extract data from HttpResponse
```

Sources: [sdk/python/agent_sandbox/util/client.py:14-58](), [sdk/python/agent_sandbox/client.py:104-210]()

### Raw Client Implementation

Raw clients handle HTTP communication, serialization, error handling, and response wrapping. They interact directly with the `ClientWrapper`.

**Example: RawUtilClient.convert_to_markdown**

[sdk/python/agent_sandbox/util/raw_client.py:23-78]()

```python
class RawUtilClient:
    def convert_to_markdown(self, *, uri: str, ...) -> HttpResponse[Response]:
        _response = self._client_wrapper.httpx_client.request(
            "v1/util/convert_to_markdown",
            method="POST",
            json={"uri": uri},
            ...
        )
        if 200 <= _response.status_code < 300:
            _data = parse_obj_as(type_=Response, object_=_response.json())
            return HttpResponse(response=_response, data=_data)
        if _response.status_code == 422:
            raise UnprocessableEntityError(...)
```

Sources: [sdk/python/agent_sandbox/util/raw_client.py:19-78](), [sdk/python/agent_sandbox/core/client_wrapper.py:1-20]()

---

## Type System

### Model Hierarchy

All API request and response types are modeled as strongly typed entities (Pydantic in Python, Interfaces in TypeScript), providing automatic validation and serialization.

```mermaid
graph TB
    subgraph "Response Wrappers"
        Response["Response<br/>- success: bool<br/>- message: str"]
        ResponseT["Response[T]<br/>- data: T"]
    end
    
    subgraph "Service-Specific Types"
        JupyterTypes["ResponseJupyterExecuteResponse<br/>JupyterExecuteResponse<br/>JupyterOutput"]
        FileTypes["ResponseFileReadResult<br/>FileReadResult<br/>FileInfo"]
        ShellTypes["ResponseShellCommandResult<br/>ShellCommandResult"]
    end
    
    Response --> ResponseT
    ResponseT --> JupyterTypes
    ResponseT --> FileTypes
    ResponseT --> ShellTypes
```

**Diagram: Type System Hierarchy**

Sources: [sdk/python/agent_sandbox/types/__init__.py:8-178](), [sdk/js/src/api/types/index.ts:1-163]()

### Response Wrapping Pattern

The SDK uses a consistent three-level response wrapping pattern:

1. **HttpResponse[T]** (Raw Client Layer) - Contains HTTP metadata (headers, status) + parsed data.
2. **Response[T]** (API Response Envelope) - Standard API envelope with success/message fields.
3. **T** (Domain Model) - The actual data (e.g., `JupyterExecuteResponse`).

Sources: [sdk/python/agent_sandbox/util/raw_client.py:55-63](), [sdk/python/agent_sandbox/types/response.py:1-20]()

---

## Module Organization

The SDK is organized into service-specific modules that mirror the API endpoint structure.

### Module-to-Endpoint Mapping

Each SDK module corresponds to a specific API endpoint group defined in the OpenAPI specification:

| SDK Module | API Endpoints | Primary Classes |
|-----------|---------------|-----------------|
| **shell** | `/v1/shell/*` | `ShellClient`, `RawShellClient` |
| **file** | `/v1/file/*` | `FileClient`, `RawFileClient` |
| **jupyter** | `/v1/jupyter/*` | `JupyterClient`, `RawJupyterClient` |
| **nodejs** | `/v1/nodejs/*` | `NodejsClient`, `RawNodejsClient` |
| **browser** | `/v1/browser/*` | `BrowserClient`, `RawBrowserClient` |
| **util** | `/v1/util/*` | `UtilClient`, `RawUtilClient` |

Sources: [website/docs/public/v1/openapi.json:9-212](), [sdk/python/agent_sandbox/client.py:104-210]()

---

## Request and Response Flow

### Synchronous Request Lifecycle (Python)

```mermaid
sequenceDiagram
    participant User
    participant UtilClient
    participant RawUtilClient
    participant ClientWrapper
    participant API as AIO Sandbox API
    
    User->>UtilClient: convert_to_markdown(uri="...")
    UtilClient->>RawUtilClient: convert_to_markdown(uri="...")
    RawUtilClient->>ClientWrapper: httpx_client.request(...)
    ClientWrapper->>API: POST /v1/util/convert_to_markdown
    API-->>ClientWrapper: HTTP 200 + JSON
    ClientWrapper-->>RawUtilClient: httpx.Response
    RawUtilClient->>RawUtilClient: parse_obj_as(Response)
    RawUtilClient-->>UtilClient: HttpResponse[Response]
    UtilClient-->>User: Response
```

**Diagram: Synchronous Request Flow**

Sources: [sdk/python/agent_sandbox/util/client.py:29-58](), [sdk/python/agent_sandbox/util/raw_client.py:42-78]()

### Error Handling Flow

The SDK distinguishes between validation errors (422) and other API errors.

```mermaid
graph TB
    RawClient["RawClient Method"]
    HTTPCall["httpx_client.request()"]
    StatusCheck{Status Code?}
    Success["200-299<br/>Parse JSON → Model"]
    Unprocessable["422<br/>Raise UnprocessableEntityError"]
    OtherError["Other<br/>Raise ApiError"]
    
    RawClient --> HTTPCall
    HTTPCall --> StatusCheck
    StatusCheck --> Success
    StatusCheck --> Unprocessable
    StatusCheck --> OtherError
```

**Diagram: Error Handling Logic**

Sources: [sdk/python/agent_sandbox/util/raw_client.py:64-78](), [sdk/python/agent_sandbox/core/api_error.py:1-10]()

---

## Code Generation and Consistency

### Fern SDK Generator

All SDK code is auto-generated from the OpenAPI specification using [Fern](https://buildwithfern.com/). This ensures type safety and consistency across languages.

**Key Fern Directives in OpenAPI:**
- `x-fern-sdk-group-name`: Determines the module/resource grouping.
- `x-fern-sdk-method-name`: Sets the function name in the SDK.

Sources: [website/docs/public/v1/openapi.json:25-26](), [sdk/python/agent_sandbox/__init__.py:1-3](), [sdk/js/src/Client.ts:1-2]()

### Dynamic Imports

To optimize performance and avoid circular dependencies, the Python SDK uses a dynamic import mechanism for its top-level exports in `__init__.py`.

Sources: [sdk/python/agent_sandbox/__init__.py:223-241]()

---

# Page: SDK Generation with Fern

# SDK Generation with Fern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [sdk/fern/fern.config.json](sdk/fern/fern.config.json)
- [sdk/fern/generators.yml](sdk/fern/generators.yml)
- [sdk/go/README.md](sdk/go/README.md)
- [sdk/python/agent_sandbox/code/__init__.py](sdk/python/agent_sandbox/code/__init__.py)
- [sdk/python/agent_sandbox/types/response_str.py](sdk/python/agent_sandbox/types/response_str.py)

</details>



## Purpose and Scope

This document explains how client SDKs for the AIO Sandbox are automatically generated from OpenAPI specifications using the Fern framework. It covers the Fern configuration structure, generator specifications, output locations, and the generation workflow.

For usage documentation of the generated SDKs, see [Python SDK]() (Section 5.1), [TypeScript/JavaScript SDK]() (Section 5.2), and [SDK Architecture]() (Section 5.3). For the REST API that these SDKs wrap, see [REST API Overview]() (Section 3.2).

## Overview

The AIO Sandbox uses [Fern](https://buildwithfern.com/) to auto-generate type-safe client SDKs in multiple languages from a single OpenAPI specification. This approach ensures SDK consistency with the REST API, reduces maintenance burden, and provides idiomatic interfaces for each target language.

**Key Benefits:**
- **Single source of truth**: All SDKs derive from `openapi.json` [sdk/fern/generators.yml:4]().
- **Type-safe client generation**: Includes Pydantic models for Python [sdk/python/agent_sandbox/types/response_str.py:9-31]() and strict types for TypeScript.
- **Idiomatic code**: Generators handle language-specific naming conventions and patterns.
- **Automatic synchronization**: Changes in the API spec can be instantly propagated to all clients.

### Natural Language to Code Entity Mapping: Generation Flow

The following diagram bridges the high-level concept of "SDK Generation" to the specific files and generator versions used in the codebase.

| Natural Language Concept | Code Entity / Tool |
| :--- | :--- |
| **API Definition** | `website/docs/public/v1/openapi.json` |
| **Fern Project Root** | `sdk/fern/` |
| **Python SDK Generator** | `fernapi/fern-python-sdk` v4.28.0 |
| **TypeScript SDK Generator** | `fernapi/fern-typescript-sdk` v3.28.4 |
| **Go SDK Generator** | `fernapi/fern-go-sdk` v1.12.4 |

Title: SDK Generation Pipeline
```mermaid
graph LR
    subgraph "Source_Space"
        ["OpenAPI"]["openapi.json<br/>/website/docs/public/v1/"]
        ["FernConfig"]["generators.yml<br/>/sdk/fern/"]
    end
    
    subgraph "Fern_Framework"
        ["FernCLI"]["fern generate"]
        ["PythonGen"]["fernapi/fern-python-sdk<br/>v4.28.0"]
        ["TSGen"]["fernapi/fern-typescript-sdk<br/>v3.28.4"]
        ["GoGen"]["fernapi/fern-go-sdk<br/>v1.12.4"]
    end
    
    subgraph "Output_SDKs"
        ["PythonSDK"]["agent_sandbox/<br/>/sdk/python/"]
        ["TSSDK"]["js/src/<br/>/sdk/js/"]
        ["GoSDK"]["sandbox-sdk-go/<br/>/sandbox-sdk-go/"]
    end
    
    ["OpenAPI"] --> ["FernCLI"]
    ["FernConfig"] --> ["FernCLI"]
    ["FernCLI"] --> ["PythonGen"]
    ["FernCLI"] --> ["TSGen"]
    ["FernCLI"] --> ["GoGen"]
    ["PythonGen"] --> ["PythonSDK"]
    ["TSGen"] --> ["TSSDK"]
    ["GoGen"] --> ["GoSDK"]
```

Sources: [sdk/fern/generators.yml:1-49](), [sdk/fern/fern.config.json:1-4]()

## Configuration Architecture

Fern configuration is located in the `sdk/fern/` directory and consists of two primary files:

### Fern Project Configuration

The `fern.config.json` file defines the Fern project metadata and pinned CLI version [sdk/fern/fern.config.json:1-4]().

| Field | Value | Purpose |
|-------|-------|---------|
| `organization` | `"sandbox"` | Fern organization identifier [sdk/fern/fern.config.json:2]() |
| `version` | `"0.85.1"` | Fern CLI version used for generation [sdk/fern/fern.config.json:3]() |

### Generator Configuration

The `generators.yml` file is the core configuration file that specifies the API source and target SDK groups [sdk/fern/generators.yml:1-49]().

Title: Generator Configuration Mapping
```mermaid
graph TB
    subgraph "Global_Config"
        ["API"]["api.specs[0]<br/>openapi: ../../website/docs/public/v1/openapi.json"]
        ["DefaultGroup"]["default-group: python-sdk"]
    end
    
    subgraph "python-sdk_Group"
        ["PythonGen"]["name: fernapi/fern-python-sdk"]
        ["PythonConfig"]["config:<br/>package_name: agent_sandbox<br/>client_class_name: Sandbox"]
        ["PythonOut"]["output:<br/>path: ../python/agent_sandbox"]
    end
    
    subgraph "js-sdk_Group"
        ["JSGen"]["name: fernapi/fern-typescript-sdk"]
        ["JSConfig"]["config:<br/>namespaceExport: Sandbox<br/>allowCustomFetcher: true"]
        ["JSOut"]["output:<br/>path: ../js/src"]
    end

    subgraph "sdk-go_Group"
        ["GoGen"]["name: fernapi/fern-go-sdk"]
        ["GoConfig"]["config:<br/>module: github.com/agent-infra/sandbox-sdk-go"]
        ["GoOut"]["output:<br/>path: ../../sandbox-sdk-go"]
    end
    
    ["API"] --> ["DefaultGroup"]
    ["DefaultGroup"] --> ["PythonGen"]
    ["DefaultGroup"] --> ["JSGen"]
    ["DefaultGroup"] --> ["GoGen"]
```

Sources: [sdk/fern/generators.yml:2-49]()

## Python SDK Generation

The `python-sdk` group is the default generator [sdk/fern/generators.yml:5-6](). It produces the `agent_sandbox` package.

### Configuration Details
- **Generator**: `fernapi/fern-python-sdk` version `4.28.0` [sdk/fern/generators.yml:9-10]().
- **Validation**: `skip_validation: false` ensures Pydantic models validate data at runtime [sdk/fern/generators.yml:14]().
- **Smart Unions**: `smart_union: true` is enabled for complex API response types [sdk/fern/generators.yml:15]().
- **Client Class**: The main entry point is named `Sandbox` [sdk/fern/generators.yml:16-18]().

### Generated Entity Example
The generator creates Pydantic models like `ResponseStr` in `sdk/python/agent_sandbox/types/response_str.py`, which includes fields for `success`, `message`, `data`, and `hint` [sdk/python/agent_sandbox/types/response_str.py:9-28](). It supports both Pydantic v1 and v2 through `IS_PYDANTIC_V2` checks [sdk/python/agent_sandbox/types/response_str.py:30-37]().

Sources: [sdk/fern/generators.yml:7-21](), [sdk/python/agent_sandbox/types/response_str.py:1-38]()

## TypeScript/JS SDK Generation

The `js-sdk` group targets the Node.js/TypeScript environment.

### Configuration Details
- **Generator**: `fernapi/fern-typescript-sdk` version `3.28.4` [sdk/fern/generators.yml:24-25]().
- **Optimization**: `noSerdeLayer: true` and `omitUndefined: true` are used to keep the generated code lightweight [sdk/fern/generators.yml:31-32]().
- **Error Handling**: `neverThrowErrors: true` is set to ensure the SDK returns result objects rather than throwing exceptions for API errors [sdk/fern/generators.yml:34]().
- **Output**: The source is generated directly into `sdk/js/src` [sdk/fern/generators.yml:38]().

Sources: [sdk/fern/generators.yml:22-38]()

## Go SDK Generation

The Go SDK is unique because its output is directed to a separate repository path outside the main `sdk/` directory.

### Configuration Details
- **Generator**: `fernapi/fern-go-sdk` version `1.12.4` [sdk/fern/generators.yml:41-42]().
- **Module Path**: Configured as `github.com/agent-infra/sandbox-sdk-go` [sdk/fern/generators.yml:48]().
- **Output**: Located at `../../sandbox-sdk-go` relative to the fern config [sdk/fern/generators.yml:45]().

Sources: [sdk/fern/generators.yml:39-49](), [sdk/go/README.md:3]()

## Generation Workflow

The typical workflow for updating SDKs follows these steps:

1. **Update OpenAPI Spec**: Modify `website/docs/public/v1/openapi.json`.
2. **Run Fern**: Execute the generation command from the `sdk/fern/` directory.
3. **Validate Output**: Check the generated files in `sdk/python/`, `sdk/js/src/`, or `../../sandbox-sdk-go/`.

### Command Reference

| Action | Command |
| :--- | :--- |
| **Generate Default (Python)** | `fern generate` |
| **Generate TypeScript** | `fern generate --group js-sdk` |
| **Generate Go** | `fern generate --group sdk-go` |
| **Check API Definition** | `fern check` |

### Code Structure Post-Generation
The generators create a structured hierarchy in the target directories. For example, in the Python SDK:
- `core/`: Internal utilities like Pydantic helpers [sdk/python/agent_sandbox/types/response_str.py:6]().
- `types/`: Data models representing API schemas [sdk/python/agent_sandbox/types/response_str.py:9]().
- `resources/` (e.g., `code/`): Service-specific client modules [sdk/python/agent_sandbox/code/__init__.py:1]().

Sources: [sdk/fern/generators.yml:1-49](), [sdk/python/agent_sandbox/code/__init__.py:1](), [sdk/python/agent_sandbox/types/response_str.py:1-6]()

---

# Page: AI Agent Integration

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/playwright-integration/.env.example](examples/playwright-integration/.env.example)
- [examples/playwright-integration/README.md](examples/playwright-integration/README.md)
- [examples/playwright-integration/main.py](examples/playwright-integration/main.py)
- [examples/playwright-integration/pyproject.toml](examples/playwright-integration/pyproject.toml)
- [website/docs/zh/404.md](website/docs/zh/404.md)
- [website/docs/zh/examples/agent.md](website/docs/zh/examples/agent.md)
- [website/docs/zh/examples/index.md](website/docs/zh/examples/index.md)
- [website/docs/zh/examples/terminal.md](website/docs/zh/examples/terminal.md)
- [website/docs/zh/guide/basic/mcp.md](website/docs/zh/guide/basic/mcp.md)
- [website/docs/zh/guide/basic/proxy.md](website/docs/zh/guide/basic/proxy.md)
- [website/docs/zh/guide/basic/shell.md](website/docs/zh/guide/basic/shell.md)
- [website/docs/zh/guide/start/introduction.md](website/docs/zh/guide/start/introduction.md)

</details>



This document provides guidance for integrating AIO Sandbox with AI agent frameworks and LLM-based applications. It covers the available integration approaches, protocol options, and design patterns for building agent tools that leverage sandbox capabilities.

For specific integration examples, see:
- **LangChain Integration** ([#6.2]())
- **OpenAI Assistant Integration** ([#6.3]())
- **MCP Client Usage** ([#6.4]())
- **Browser-Use Framework Integration** ([#6.5]())

For SDK reference documentation, see **SDK Reference** ([#5]())

---

## Integration Approaches

AIO Sandbox provides three primary integration approaches, each serving different agent architectures:

| Approach | Protocol | Use Case | Complexity |
|----------|----------|----------|------------|
| **Direct SDK** | REST/HTTP | Custom agent tools, function calling | Low |
| **MCP Protocol** | WebSocket/SSE | Standardized tool discovery, Claude Desktop | Medium |
| **Hybrid** | REST + CDP + MCP | Advanced browser automation, computer use agents | High |

### Approach Selection Logic

The following diagram illustrates how to choose the appropriate integration method based on agent capabilities.

Title: Integration Selection Logic
```mermaid
graph TD
    ["Start: Select Integration Approach"] --> NeedsMCP{"Agent supports<br/>MCP protocol?"}
    
    NeedsMCP -->|Yes| UseMCP["Use MCP Protocol Integration"]
    NeedsMCP -->|No| NeedsCDP{"Requires direct<br/>browser CDP control?"}
    
    NeedsCDP -->|Yes| UseHybrid["Use Hybrid Integration"]
    NeedsCDP -->|No| CustomTools{"Need custom<br/>tool orchestration?"}
    
    CustomTools -->|Yes| UseSDK["Use SDK-Based Integration"]
    CustomTools -->|No| UseMCP
    
    UseMCP --> MCPEndpoint["/mcp endpoint<br/>tool filtering<br/>namespacing"]
    UseSDK --> SDKClient["Python: Sandbox<br/>JavaScript: SandboxClient"]
    UseHybrid --> MultiProtocol["SDK + CDP WebSocket<br/>GUI Actions API<br/>Screenshot analysis"]
```

**Sources:** [website/docs/zh/guide/start/introduction.md:14-20](), [website/docs/zh/guide/basic/mcp.md:117-166](), [website/docs/zh/examples/agent.md:68-144]()

---

## Protocol Layer

### REST API

The REST API exposes sandbox capabilities through HTTP endpoints under `/v1/*`. Each functional domain has dedicated endpoints that map to SDK methods.

Title: REST API to SDK Mapping
```mermaid
graph LR
    subgraph "REST API Endpoints"
        SandboxEP["/v1/sandbox<br/>GET context"]
        ShellEP["/v1/shell/exec<br/>POST command"]
        FileEP["/v1/file/read<br/>/v1/file/write"]
        BrowserEP["/v1/browser/screenshot<br/>/v1/browser/actions"]
        JupyterEP["/v1/jupyter/execute<br/>POST code"]
    end
    
    subgraph "SDK Abstraction"
        PyClient["client.sandbox.get_context()"]
        PyShell["client.shell.exec_command()"]
        PyFile["client.file.read_file()"]
        PyBrowser["client.browser.screenshot()"]
        PyJupyter["client.jupyter.execute_code()"]
    end
    
    SandboxEP -.-> PyClient
    ShellEP -.-> PyShell
    FileEP -.-> PyFile
    BrowserEP -.-> PyBrowser
    JupyterEP -.-> PyJupyter
```

**API Endpoint Groups:**

| Endpoint Group | Purpose | Key Operations |
|----------------|---------|----------------|
| `/v1/sandbox` | Sandbox metadata | `get_context` (home_dir, workspace) |
| `/v1/shell/*` | Shell execution | `exec_command`, `ws` (WebSocket) |
| `/v1/file/*` | File operations | `read_file`, `write_file`, `list_files`, `search` |
| `/v1/browser/*` | Browser control | `screenshot`, `actions`, `info` (CDP URL) |
| `/v1/jupyter/*` | Python execution | `execute_code` (Stateful Jupyter) |

**Sources:** [website/docs/zh/guide/basic/shell.md:9-23](), [website/docs/zh/examples/index.md:111-205](), [website/docs/zh/examples/agent.md:29-51]()

### MCP Protocol

The MCP (Model Context Protocol) Hub at `/mcp` aggregates multiple internal servers (Browser, File, Shell, Markitdown), providing AI agents with a single standardized entry point.

Title: MCP Hub Architecture
```mermaid
graph TB
    subgraph "External MCP Clients"
        ["Claude Desktop"]
        ["Python mcp.ClientSession"]
    end
    
    subgraph "AIO Sandbox Hub"
        MCPHub["/mcp<br/>Tool aggregation"]
        
        subgraph "Internal MCP Servers"
            BrowserMCP["browser server<br/>browser_navigate<br/>browser_screenshot"]
            FileMCP["file server<br/>file_read<br/>file_write"]
            ShellMCP["shell server<br/>terminal_execute"]
            MarkitdownMCP["markitdown server<br/>markitdown_convert"]
        end
    end
    
    ["Claude Desktop"] -->|"SSE /mcp"| MCPHub
    ["Python mcp.ClientSession"] -->|"SSE /mcp"| MCPHub
    
    MCPHub --> BrowserMCP
    MCPHub --> FileMCP
    MCPHub --> ShellMCP
    MCPHub --> MarkitdownMCP
```

**Sources:** [website/docs/zh/guide/basic/mcp.md:11-32](), [website/docs/zh/guide/basic/mcp.md:92-116](), [website/docs/zh/examples/agent.md:77-123]()

---

## SDK-Based Integration

SDKs provide language-idiomatic clients that abstract the REST API, handling authentication and response parsing.

### Python SDK: `agent-sandbox`

```python
from agent_sandbox import Sandbox

# Initialize client
client = Sandbox(base_url="http://localhost:8080")

# Execute operations
shell_result = client.shell.exec(command="ls -la")
file_content = client.file.read(file="/tmp/test.txt")
screenshot = client.mcp.execute_tool(
    server_name="browser", 
    tool_name="screenshot", 
    arguments={"url": "https://example.com"}
)
```

**Sources:** [website/docs/zh/examples/index.md:99-109](), [website/docs/zh/examples/index.md:116-123](), [website/docs/zh/examples/index.md:288-296]()

### JavaScript SDK: `@agent-infra/sandbox`

The JavaScript SDK mirrors the Python functionality for Node.js environments.
```javascript
const result = await client.shell.exec({ command: 'ls -la' });
const content = await client.file.read({ file: '/tmp/test.txt' });
```

**Sources:** [website/docs/zh/examples/index.md:111-150](), [website/docs/zh/examples/index.md:152-205]()

---

## Agent Tool Design Patterns

### Pattern 1: Basic REST Wrapper
Simple agents can interact directly via the REST API using standard HTTP clients like `aiohttp`.

```python
async def execute_shell(self, command: str):
    url = f"{self.base_url}/v1/shell/exec"
    payload = {"command": command}
    async with self.session.post(url, json=payload) as response:
        return await response.json()
```
**Sources:** [website/docs/zh/examples/agent.md:29-35]()

### Pattern 2: Persistent Shell Sessions
For workflows requiring state (e.g., changing directories), use the `session_id` parameter to maintain process context across multiple requests.

```python
# Create or reuse session
payload = {
    "command": "cd /workspace && ls",
    "id": self.shell_session_id
}
```
**Sources:** [website/docs/zh/examples/agent.md:213-242](), [website/docs/zh/guide/basic/shell.md:15-23]()

### Pattern 3: Hybrid Browser Automation
Combining high-level MCP actions with low-level CDP (Chrome DevTools Protocol) control via Playwright.

```python
# 1. Get CDP URL from Sandbox info
cdp_url = sandbox.browser.get_info().data.cdp_url

# 2. Connect via Playwright
browser = await playwright.chromium.connect_over_cdp(cdp_url)
```
**Sources:** [examples/playwright-integration/main.py:10-18](), [website/docs/zh/guide/basic/browser.md:1-10]()

---

## Best Practices

### Unified File System Usage
All components (Browser, Shell, Jupyter, VSCode) share the same filesystem, typically centered at `/home/gem` or `/workspace`. 
- **Workflow:** Download a file via the browser MCP, process it with a Python script via `shell.exec`, and verify the output.

**Sources:** [website/docs/zh/guide/start/introduction.md:25-27](), [website/docs/zh/guide/basic/shell.md:212-226]()

### Error Handling & Retries
When integrating with LLMs, implement robust error handling for network timeouts or tool-specific failures.

```python
if response.status_code != 200:
    raise Exception(f"MCP Call Failed: {response.status_code}")

result = response.json()
if "error" in result:
    raise Exception(f"Tool Error: {result['error']}")
```
**Sources:** [website/docs/zh/guide/basic/mcp.md:173-204]()

---

## Next Steps

- For LangChain-specific patterns, see **LangChain Integration** ([#6.2]())
- For OpenAI function calling examples, see **OpenAI Assistant Integration** ([#6.3]())
- For MCP client setup and usage, see **MCP Client Usage** ([#6.4]())
- For browser automation frameworks, see **Browser-Use Framework Integration** ([#6.5]())

---

# Page: Integration Patterns

# Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push-to-ghcr.yml](.github/workflows/push-to-ghcr.yml)
- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [website/docs/en/examples/agent.md](website/docs/en/examples/agent.md)
- [website/docs/en/examples/index.md](website/docs/en/examples/index.md)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/zh/404.md](website/docs/zh/404.md)
- [website/docs/zh/examples/agent.md](website/docs/zh/examples/agent.md)
- [website/docs/zh/examples/index.md](website/docs/zh/examples/index.md)
- [website/docs/zh/examples/terminal.md](website/docs/zh/examples/terminal.md)
- [website/docs/zh/guide/basic/mcp.md](website/docs/zh/guide/basic/mcp.md)
- [website/docs/zh/guide/basic/proxy.md](website/docs/zh/guide/basic/proxy.md)
- [website/docs/zh/guide/basic/shell.md](website/docs/zh/guide/basic/shell.md)
- [website/docs/zh/guide/start/introduction.md](website/docs/zh/guide/start/introduction.md)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This document describes common patterns for integrating AI agents and applications with AIO Sandbox. It covers three primary approaches: direct SDK/API usage, MCP protocol integration, and hybrid patterns that combine multiple access methods.

For framework-specific implementations, see **6.2 LangChain Integration**, **6.3 OpenAI Assistant Integration**, and **6.5 Browser-Use Framework Integration**.

## Overview of Integration Patterns

AIO Sandbox supports three primary integration patterns, each suited to different use cases and technical requirements:

### Natural Language to Code Entity Mapping (Integration Overview)

The following diagram maps high-level integration concepts to specific classes and endpoints within the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Direct["Direct API Integration"]
        NL_MCP["MCP Tool Integration"]
        NL_CDP["Browser Automation (CDP)"]
    end

    subgraph "Code Entity Space"
        CE_SDK["Sandbox Class / AioClient"]
        CE_MCP["/mcp (MCP Hub)"]
        CE_Shell["/v1/shell/exec"]
        CE_File["/v1/file/read"]
        CE_CDP["/v1/browser/info (cdp_url)"]
    end

    NL_Direct -.-> CE_SDK
    CE_SDK --> CE_Shell
    CE_SDK --> CE_File
    NL_MCP -.-> CE_MCP
    NL_CDP -.-> CE_CDP

    style CE_SDK stroke-dasharray: 5 5
    style CE_MCP stroke-dasharray: 5 5
```
Sources: [website/docs/zh/guide/start/introduction.md:73-85](), [website/docs/en/guide/start/quick-start.mdx:91-93](), [website/docs/zh/guide/basic/mcp.md:33-41](), [website/docs/en/guide/start/quick-start.mdx:230-233]()

## Pattern 1: Direct SDK/API Integration

The direct SDK pattern involves applications using language-specific client libraries to invoke sandbox capabilities through REST APIs. This is the most straightforward approach for custom applications requiring full programmatic control.

### Implementation Flow

```mermaid
sequenceDiagram
    participant App as "AI Agent / App"
    participant SDK as "Sandbox (Python SDK)"
    participant API as "Sandbox API (/v1/*)"
    participant FS as "Unified File System (/home/gem)"

    App->>SDK: "client.shell.exec_command(command='ls')"
    SDK->>API: "POST /v1/shell/exec"
    API-->>SDK: "ShellResult(output='...')"
    SDK-->>App: "result.data.output"
    
    App->>SDK: "client.file.write_file(file='/tmp/test.py', content='...')"
    SDK->>API: "POST /v1/file/write"
    API->>FS: "Write to /home/gem/tmp/test.py"
    FS-->>API: "Success"
    API-->>App: "FileWriteResponse"
```
Sources: [README.md:116-133](), [website/docs/en/guide/start/quick-start.mdx:109-112](), [website/docs/zh/guide/start/introduction.md:25-27]()

### Key Classes and Functions
- **`Sandbox` (Python)**: The primary entry point for SDK interaction. It organizes services into `shell`, `file`, `browser`, `jupyter`, and `mcp` modules [README.md:117-121]().
- **`shell.exec_command`**: Executes commands in the sandbox. Supports persistent sessions for stateful interactions [website/docs/en/guide/start/quick-start.mdx:109-112]().
- **`file.read_file` / `file.write_file`**: Performs I/O operations on the shared `/home/gem` filesystem [README.md:128-129](), [website/docs/en/guide/start/quick-start.mdx:135-138]().

## Pattern 2: MCP Protocol Integration

The MCP (Model Context Protocol) pattern enables AI frameworks to discover and invoke sandbox capabilities as semantic tools. The `/mcp` endpoint in AIO Sandbox acts as a Hub, aggregating multiple internal servers (Browser, File, Terminal, Markitdown) into a single interface [website/docs/zh/guide/basic/mcp.md:7-11]().

### MCP Tool Discovery and Execution

Agents connect to the Hub to list available tools and call them using a standardized JSON-RPC 2.0 format.

| MCP Server | Key Tools | Purpose |
| :--- | :--- | :--- |
| **browser** | `browser_navigate`, `browser_screenshot` | Web interaction and visual feedback [website/docs/zh/guide/basic/mcp.md:94-99]() |
| **file** | `file_read`, `file_write`, `file_search` | Persistent data management [website/docs/zh/guide/basic/mcp.md:101-106]() |
| **terminal** | `terminal_execute`, `terminal_session` | Direct shell access via MCP [website/docs/zh/guide/basic/mcp.md:108-112]() |
| **markitdown** | `markitdown_convert` | Converting files to LLM-friendly Markdown [website/docs/zh/guide/basic/mcp.md:114-115]() |

### Code Mapping: MCP Hub to Tools

```mermaid
graph LR
    subgraph "Agent Space"
        Agent["AI Agent (e.g. Claude/GPT-4)"]
    end

    subgraph "Sandbox MCP Hub (/mcp)"
        Hub["MCP Hub Aggregator"]
        T1["browser_navigate"]
        T2["file_read"]
        T3["terminal_execute"]
    end

    Agent -- "JSON-RPC tools/call" --> Hub
    Hub --> T1
    Hub --> T2
    Hub --> T3
    
    T1 -- "Calls" --> B["Browser Service"]
    T2 -- "Accesses" --> F["File API"]
    T3 -- "Spawns" --> S["Shell Session"]
```
Sources: [website/docs/zh/guide/basic/mcp.md:3-9](), [website/docs/zh/examples/agent.md:135-144]()

## Pattern 3: CDP and Hybrid Approaches

For advanced browser automation, agents often use the **Chrome DevTools Protocol (CDP)** directly. This allows frameworks like Playwright or `browser-use` to control the browser instance inside the sandbox with high precision.

### Hybrid Data Flow (Playwright Integration)

1. **Initialization**: The agent uses the Sandbox SDK to fetch the `cdp_url` from the browser info service [website/docs/en/guide/start/quick-start.mdx:220-221]().
2. **Connection**: The agent connects a local Playwright instance to the remote sandbox browser via the `cdp_url` [website/docs/en/guide/start/quick-start.mdx:222-224]().
3. **Execution**: Automation commands (click, type, navigate) are sent over the CDP WebSocket.
4. **Synchronization**: Files downloaded by the browser or generated via code execution are immediately accessible via the SDK's `file` API because of the **Unified File System** [website/docs/zh/guide/start/introduction.md:25-27]().

### Example: Playwright over CDP
```python
# Connect to the sandbox browser via CDP
browser_info = client.browser.get_info()
cdp_url = browser_info.data.cdp_url
playwright = sync_playwright().start()
browser = playwright.chromium.connect_over_cdp(cdp_url)
```
Sources: [website/docs/en/guide/start/quick-start.mdx:220-224](), [README.md:218-221]()

## Comparison of Integration Methods

| Feature | Direct API / SDK | MCP Hub | CDP (Hybrid) |
| :--- | :--- | :--- | :--- |
| **Primary Use Case** | Custom App Logic | LLM Tool Calling | Heavy Browser Automation |
| **Protocol** | REST / WebSocket | JSON-RPC 2.0 | WebSocket (CDP) |
| **Statefulness** | Manual (session_id) | Managed by Hub | Browser-native |
| **Ease of Use** | High (SDKs available) | Very High (Standardized) | Medium (Requires Playwright/Puppeteer) |
| **Endpoint** | `/v1/*` | `/mcp` | Derived from `get_info()` |

Sources: [website/docs/zh/guide/start/introduction.md:28-40](), [website/docs/zh/examples/agent.md:5-144](), [website/docs/en/guide/start/quick-start.mdx:220-233]()

---

# Page: LangChain Integration

# LangChain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/langgraph-deepagents-integration/.env.example](examples/langgraph-deepagents-integration/.env.example)
- [examples/langgraph-deepagents-integration/README.md](examples/langgraph-deepagents-integration/README.md)
- [examples/langgraph-deepagents-integration/main.py](examples/langgraph-deepagents-integration/main.py)
- [examples/langgraph-deepagents-integration/pyproject.toml](examples/langgraph-deepagents-integration/pyproject.toml)
- [examples/langgraph-deepagents-integration/sandbox_backend.py](examples/langgraph-deepagents-integration/sandbox_backend.py)
- [examples/langgraph-deepagents-integration/uv.lock](examples/langgraph-deepagents-integration/uv.lock)

</details>



This document covers the integration of AIO Sandbox with the LangChain framework, focusing on tool wrapper implementations, agent executor configurations, and the use of the `deepagents` protocol to bridge LangChain models with sandbox capabilities.

## Overview

LangChain integration enables AI agents to execute commands, manage files, and control execution environments within AIO Sandbox. The repository provides a specialized integration path:
1. **DeepAgents Protocol Integration**: Implementation of the `BaseSandbox` protocol which allows LangChain-based agents (via `deepagents`) to use AIO Sandbox as a native backend for code execution and file management. [examples/langgraph-deepagents-integration/README.md:1-10]()
2. **Custom Tool Wrappers**: Manual implementation of tools that wrap the Sandbox SDK for use in LangChain `AgentExecutor` or LangGraph nodes. [examples/langgraph-deepagents-integration/sandbox_backend.py:26-49]()

## Architecture

### LangChain-Sandbox Data Flow

The following diagram illustrates how a LangChain agent interacts with the Sandbox via the `AIOSandboxBackend` implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent"]
        LLM["init_chat_model<br/>(langchain_openai)"]
    end

    subgraph "Code Entity Space"
        Agent["DeepAgent (LangGraph)"]
        Backend["AIOSandboxBackend (BaseSandbox)"]
        SDK["agent_sandbox.Sandbox"]
    end

    subgraph "Sandbox Infrastructure"
        ShellSvc["Shell Service (Session ID)"]
        FileSvc["File Service (/home/gem)"]
    end

    User --> Agent
    Agent --> LLM
    LLM -- "Tool Call / Action" --> Agent
    
    Agent -- "execute / read / write" --> Backend
    Backend -- "shell.exec_command" --> SDK
    Backend -- "file.write_file" --> SDK
    
    SDK -- "HTTP POST /shell/exec" --> ShellSvc
    SDK -- "HTTP POST /file/write" --> FileSvc
```
Sources: [examples/langgraph-deepagents-integration/main.py:19-34](), [examples/langgraph-deepagents-integration/sandbox_backend.py:51-65](), [examples/langgraph-deepagents-integration/README.md:61-70]()

### Sequence: Persistent Shell Execution

AIO Sandbox provides persistent shell sessions, which `AIOSandboxBackend` leverages to maintain state across multiple LangChain tool calls.

```mermaid
sequenceDiagram
    participant A as LangChain Agent
    participant B as AIOSandboxBackend
    participant S as Sandbox API (Shell)
    
    Note over B: __init__ calls create_session()
    B->>S: POST /shell/session
    S-->>B: session_id
    
    A->>B: execute("pip install requests")
    B->>S: POST /shell/exec (session_id)
    S-->>B: exit_code: 0
    B-->>A: ExecuteResponse
    
    A->>B: execute("python script.py")
    Note right of S: Uses same session environment
    B->>S: POST /shell/exec (session_id)
    S-->>B: stdout: "Success"
    B-->>A: ExecuteResponse
```
Sources: [examples/langgraph-deepagents-integration/sandbox_backend.py:66-75](), [examples/langgraph-deepagents-integration/sandbox_backend.py:89-108]()

## Implementation: AIOSandboxBackend

The `AIOSandboxBackend` class implements the `deepagents.backends.sandbox.BaseSandbox` protocol. This allows any LangChain agent built with `deepagents` to interact with the sandbox.

### Key Functions and Mappings

| Protocol Method | Sandbox SDK Call | Description |
| :--- | :--- | :--- |
| `execute()` | `client.shell.exec_command()` | Runs commands in a persistent session. [examples/langgraph-deepagents-integration/sandbox_backend.py:89-108]() |
| `read()` | `client.file.read_file()` | Reads file content with line numbering. [examples/langgraph-deepagents-integration/sandbox_backend.py:131-153]() |
| `write()` | `client.file.write_file()` | Writes content after checking for existence. [examples/langgraph-deepagents-integration/sandbox_backend.py:157-174]() |
| `edit()` | `client.file.str_replace_editor()` | Performs atomic string replacement. [examples/langgraph-deepagents-integration/sandbox_backend.py:176-195]() |
| `ls_info()` | `client.file.list_path()` | Lists directory contents with metadata. [examples/langgraph-deepagents-integration/sandbox_backend.py:112-127]() |

Sources: [examples/langgraph-deepagents-integration/sandbox_backend.py:1-207]()

## Usage Example

The following example demonstrates initializing a LangChain model and connecting it to the AIO Sandbox via the backend implementation.

### 1. Environment Setup
Dependencies required include `langchain`, `langchain-openai`, and the `agent-sandbox` SDK.
Sources: [examples/langgraph-deepagents-integration/pyproject.toml:7-14]()

### 2. Agent Initialization
The agent is configured to use `/home/gem` as its working directory.

```python
from agent_sandbox import Sandbox
from deepagents import create_deep_agent
from langchain.chat_models.base import init_chat_model
from sandbox_backend import AIOSandboxBackend

async def main():
    client = Sandbox(base_url="http://localhost:8080")
    
    with AIOSandboxBackend(client) as backend:
        model = init_chat_model(
            model="openai:gpt-4o",
            api_key=os.getenv("OPENAI_API_KEY")
        )

        agent = create_deep_agent(
            system_prompt="You are a coding assistant...",
            model=model,
            backend=backend,
        )
```
Sources: [examples/langgraph-deepagents-integration/main.py:19-34]()

## Best Practices

### 1. Persistent Sessions
Initialize the `AIOSandboxBackend` within a context manager or ensure `close()` is called. This manages the lifecycle of the underlying shell session on the GEM Server.
Sources: [examples/langgraph-deepagents-integration/sandbox_backend.py:76-81]()

### 2. Proxy Handling
When running locally, ensure `NO_PROXY` includes `localhost` and `127.0.0.1` to prevent the LangChain agent from attempting to route sandbox API calls through external proxies.
Sources: [examples/langgraph-deepagents-integration/main.py:11-12]()

### 3. Error Handling
The backend implementation should catch `ApiError` from the SDK and translate them into meaningful messages for the LLM (e.g., "File not found" instead of a raw 404 stack trace).
Sources: [examples/langgraph-deepagents-integration/sandbox_backend.py:196-207]()

### 4. Security Configuration
For browser-based LangChain tools, the sandbox container must be run with `--security-opt seccomp=unconfined` to allow the underlying Chromium instance to function correctly.
Sources: [examples/langgraph-deepagents-integration/README.md:23-23]()

---

# Page: MCP Client Usage

# MCP Client Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/js/src/Client.ts](sdk/js/src/Client.ts)
- [sdk/js/src/api/resources/index.ts](sdk/js/src/api/resources/index.ts)
- [sdk/js/src/api/types/index.ts](sdk/js/src/api/types/index.ts)
- [sdk/python/agent_sandbox/__init__.py](sdk/python/agent_sandbox/__init__.py)
- [sdk/python/agent_sandbox/client.py](sdk/python/agent_sandbox/client.py)
- [sdk/python/agent_sandbox/types/__init__.py](sdk/python/agent_sandbox/types/__init__.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [website/docs/public/v1/openapi.json](website/docs/public/v1/openapi.json)
- [website/docs/zh/404.md](website/docs/zh/404.md)
- [website/docs/zh/examples/agent.md](website/docs/zh/examples/agent.md)
- [website/docs/zh/examples/index.md](website/docs/zh/examples/index.md)
- [website/docs/zh/examples/terminal.md](website/docs/zh/examples/terminal.md)
- [website/docs/zh/guide/basic/mcp.md](website/docs/zh/guide/basic/mcp.md)
- [website/docs/zh/guide/basic/proxy.md](website/docs/zh/guide/basic/proxy.md)
- [website/docs/zh/guide/basic/shell.md](website/docs/zh/guide/basic/shell.md)
- [website/docs/zh/guide/start/introduction.md](website/docs/zh/guide/start/introduction.md)

</details>



This document explains how AI agents and developers can discover and use MCP (Model Context Protocol) tools within the AIO Sandbox. It covers implementation details for connecting to the unified MCP Hub, filtering tools, and handling namespaced services.

## Overview

The AIO Sandbox provides a centralized **MCP Hub** that aggregates multiple specialized MCP servers into a single interface. This allows AI agents to access browser automation, file operations, shell execution, and document processing through a unified protocol [website/docs/zh/guide/basic/mcp.md:3-9]().

### MCP Hub Architecture

The Hub acts as a proxy and aggregator, routing JSON-RPC 2.0 requests to the appropriate underlying service.

**MCP Hub Aggregation and Discovery Flow**

```mermaid
graph TB
    subgraph "AI_Agent_Client_Space"
        Agent["AI Agent Loop"]
        SDK["agent_sandbox.client.Sandbox"]
    end
    
    subgraph "AIO_Sandbox_Service_Space"
        Hub["MCP Hub<br/>/mcp or /v1/mcp"]
        
        subgraph "Aggregated_MCP_Servers"
            Browser["Browser Server<br/>(Playwright/CDP)"]
            File["File Server<br/>(/home/gem)"]
            Terminal["Terminal Server<br/>(Shell)"]
            Markitdown["Markitdown Server<br/>(Doc Conversion)"]
        end
    end
    
    Agent --> SDK
    SDK -->|"POST /v1/mcp/execute"| Hub
    Hub -->|"Route Request"| Browser
    Hub -->|"Route Request"| File
    Hub -->|"Route Request"| Terminal
    Hub -->|"Route Request"| Markitdown
```
**Sources:** [website/docs/zh/guide/basic/mcp.md:3-32](), [website/docs/zh/guide/start/introduction.md:73-85](), [website/docs/public/v1/openapi.json:5-6]()

## Discovery and Tool Categories

Agents can discover available tools by querying the `/mcp` endpoint. Tools are categorized by the service they provide [website/docs/zh/guide/basic/mcp.md:92-116]().

| Category | Prefix | Key Tools | Purpose |
| :--- | :--- | :--- | :--- |
| **Browser** | `browser_` | `navigate`, `screenshot`, `click`, `extract` | Web scraping and UI automation |
| **File** | `file_` | `read`, `write`, `list`, `search`, `replace` | Workspace data management |
| **Terminal** | `terminal_` | `execute`, `session`, `kill` | System administration and builds |
| **Document** | `markitdown_` | `convert`, `extract` | Converting files to Markdown |

**Sources:** [website/docs/zh/guide/basic/mcp.md:92-116]()

## Implementation: Calling Tools

The sandbox supports standard MCP JSON-RPC calls over HTTP POST or streamable HTTP [website/docs/zh/guide/basic/mcp.md:35-40]().

### Python Implementation
Using the `httpx` library to invoke a tool through the Hub [website/docs/zh/guide/basic/mcp.md:48-63]():

```python
async def query_mcp_hub():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8080/mcp",
            json={
                "method": "tools/call",
                "params": {
                    "name": "browser_navigate",
                    "arguments": {
                        "url": "https://example.com"
                    }
                }
            }
        )
        return response.json()
```

### TypeScript Implementation
Direct fetch call to the MCP endpoint [website/docs/zh/guide/basic/mcp.md:68-84]():

```javascript
async function callMCPTool(toolName, args) {
    const response = await fetch('http://localhost:8080/mcp', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            method: 'tools/call',
            params: { name: toolName, arguments: args }
        })
    });
    return await response.json();
}
```

**Sources:** [website/docs/zh/guide/basic/mcp.md:44-90]()

## SDK Integration

The Python and JS SDKs provide structured types and clients for interacting with MCP services.

### Data Flow and Type System
When a tool is executed via the SDK, the response is encapsulated in a `ResponseCallToolResultModel` [sdk/python/agent_sandbox/__init__.py:95](), which contains a `CallToolResult` [sdk/python/agent_sandbox/__init__.py:27]().

**SDK Response Structure**

```mermaid
classDiagram
    class ResponseCallToolResultModel {
        +bool success
        +str message
        +CallToolResult data
    }
    class CallToolResult {
        +List content
        +bool isError
    }
    class TextContent {
        +str type
        +str text
    }
    ResponseCallToolResultModel *-- CallToolResult
    CallToolResult *-- TextContent
```
**Sources:** [sdk/python/agent_sandbox/__init__.py:26-101](), [sdk/js/src/api/types/index.ts:18-154]()

### Using the McpClient
The `McpClient` in the Python SDK simplifies server and tool management [sdk/python/agent_sandbox/client.py:153-158]().

*   **List Servers**: `client.mcp.list_servers()` returns all configured MCP servers [website/docs/zh/examples/agent.md:86-95]().
*   **List Tools**: `client.mcp.list_tools(server_name="browser")` retrieves tools for a specific namespace [website/docs/zh/examples/index.md:281-286]().
*   **Execute Tool**: `client.mcp.execute_tool(server_name, tool_name, arguments=...)` performs the actual invocation [website/docs/zh/examples/index.md:288-296]().

**Sources:** [sdk/python/agent_sandbox/client.py:153-158](), [website/docs/zh/examples/index.md:275-307]()

## Error Handling and Retries

Robust agent integration requires handling network timeouts and tool-specific errors.

### Pattern: Exponential Backoff
Since sandbox operations (like browser rendering) can be resource-intensive, implementing retries with jitter is recommended [website/docs/zh/guide/basic/mcp.md:212-224]().

```python
async def retry_mcp_call(tool_name, max_retries=3, **kwargs):
    for attempt in range(max_retries):
        try:
            return await robust_mcp_call(tool_name, **kwargs)
        except Exception as e:
            if attempt == max_retries - 1: raise e
            # Exponential backoff with jitter
            delay = (2 ** attempt) + random.uniform(0, 1)
            await asyncio.sleep(delay)
```

### Common Error States
*   **ConnectError**: Sandbox container is down or port 8080 is blocked [website/docs/zh/guide/basic/mcp.md:200-201]().
*   **TimeoutException**: Tool execution exceeded the client-side timeout (default recommended 30s) [website/docs/zh/guide/basic/mcp.md:185-199]().
*   **Tool Error**: The request reached the tool, but the operation failed (e.g., file not found) [website/docs/zh/guide/basic/mcp.md:193-194]().

**Sources:** [website/docs/zh/guide/basic/mcp.md:173-224]()

## Performance Optimization

For high-frequency agent tasks, use connection pooling and batching to minimize overhead [website/docs/zh/guide/basic/mcp.md:233-247]().

1.  **Connection Pooling**: Reuse `httpx.AsyncClient` instances to maintain persistent connections to the Hub [website/docs/zh/guide/basic/mcp.md:233-239]().
2.  **Concurrent Execution**: Use `asyncio.gather` to execute multiple independent tool calls simultaneously [website/docs/zh/guide/basic/mcp.md:241-247]().

**Sources:** [website/docs/zh/guide/basic/mcp.md:233-247]()

---

# Page: Browser-Use Framework Integration

# Browser-Use Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/browser-use-cua/.env.example](examples/browser-use-cua/.env.example)
- [examples/browser-use-cua/.gitignore](examples/browser-use-cua/.gitignore)
- [examples/browser-use-cua/.python-version](examples/browser-use-cua/.python-version)
- [examples/browser-use-cua/README.md](examples/browser-use-cua/README.md)
- [examples/browser-use-cua/main.py](examples/browser-use-cua/main.py)
- [examples/browser-use-cua/pyproject.toml](examples/browser-use-cua/pyproject.toml)
- [examples/browser-use-cua/uv.lock](examples/browser-use-cua/uv.lock)

</details>



This document describes how the [browser-use](https://github.com/browser-use/browser-use) framework integrates with the AIO Sandbox to enable AI-driven browser automation. It covers both standard CDP-based integration and advanced Computer Use API (CUA) integration for complex GUI interactions.

---

## Overview

The browser-use framework is an AI-powered browser automation library that enables agents to interact with web browsers through natural language commands. The AIO Sandbox provides two integration approaches:

1. **CDP-based Integration**: Standard browser automation using Chrome DevTools Protocol.
2. **CUA-based GUI Fallback**: Advanced visual automation using OpenAI's Computer Use API for complex interactions that bypass the DOM.

The integration example is located in the `examples/browser-use-cua/` directory.

**Sources:** [examples/browser-use-cua/README.md:1-42](), [examples/browser-use-cua/main.py:1-42]()

---

## Integration Architecture

The following diagram illustrates how `browser-use` connects to the AIO Sandbox and the two integration pathways available:

**Title: Browser-Use Integration Pathways**
```mermaid
graph TB
    subgraph "AI Agent Layer"
        BrowserUseAgent["browser_use.Agent"]
        LLM["LLM (ChatOpenAI)"]
        Tools["browser_use.Tools"]
        
        BrowserUseAgent --> LLM
        BrowserUseAgent --> Tools
    end
    
    subgraph "Browser Session Layer"
        BrowserSession["browser_use.browser.BrowserSession"]
        BrowserProfile["browser_use.browser.BrowserProfile"]
        
        BrowserSession --> BrowserProfile
    end
    
    subgraph "Integration Pathways"
        CDPPath["CDP Path<br/>(Standard Automation)"]
        CUAPath["CUA Path<br/>(GUI Fallback Tool)"]
        
        CDPPath -.->|"ws://sandbox:9222"| CDPEndpoint
        CUAPath -.->|"/v1/browser/execute_action"| SandboxAPI
    end
    
    subgraph "AIO Sandbox Container"
        SandboxClient["agent_sandbox.Sandbox SDK"]
        CDPEndpoint["Chrome CDP Endpoint"]
        SandboxAPI["Sandbox Browser Service"]
        ChromeBrowser["Google Chrome"]
        
        SandboxAPI --> ChromeBrowser
        CDPEndpoint --> ChromeBrowser
    end
    
    BrowserSession -->|"cdp_url"| CDPPath
    Tools -->|"sandbox_gui_fallback"| CUAPath
    
    CUAPath --> SandboxClient
    SandboxClient -->|"browser.screenshot()"| SandboxAPI
    SandboxClient -->|"browser.execute_action()"| SandboxAPI
```

**Sources:** [examples/browser-use-cua/main.py:35-42](), [examples/browser-use-cua/pyproject.toml:7-11](), [examples/browser-use-cua/main.py:5-8]()

---

## CDP-Based Integration

The standard integration uses CDP to connect `browser-use` to the sandbox browser. The sandbox exposes its Chrome instance via CDP, and the URL is retrieved dynamically using the SDK.

**Title: CDP Connection Sequence**
```mermaid
sequenceDiagram
    participant App as "main.py"
    participant SDK as "agent_sandbox.Sandbox"
    participant BUse as "browser_use.BrowserSession"
    participant Chrome as "Chrome (CDP)"
    
    App->>SDK: "browser.get_info()"
    SDK-->>App: "returns cdp_url"
    App->>BUse: "BrowserSession(BrowserProfile(cdp_url))"
    BUse->>Chrome: "Connect via WebSocket"
    Note over BUse, Chrome: "Standard Playwright/CDP automation"
```

**Implementation Details:**
The `cdp_url` is obtained from the `Sandbox` instance and passed to the `BrowserProfile`.

[examples/browser-use-cua/main.py:35-41]()

**Sources:** [examples/browser-use-cua/main.py:35-41]()

---

## CUA-Based GUI Fallback

The CUA (Computer Use API) integration provides a fallback for interactions where DOM selectors are unreliable (e.g., Canvas elements, complex Flash-like UIs, or pixel-perfect dragging).

### Action Type Mapping

The `handle_cua_action` function maps OpenAI Computer Action responses to the `agent_sandbox` browser action types.

| CUA Action | Sandbox Action Class | Logic |
|------------|----------------------|-------|
| `click` | `Action_Click` | Maps "left/right/middle" to `Button` enum. [examples/browser-use-cua/main.py:77-106]() |
| `double_click` | `Action_DoubleClick` | Direct coordinate mapping. [examples/browser-use-cua/main.py:108-124]() |
| `scroll` | `Action_MoveTo` + `Action_Scroll` | Moves cursor first, then scrolls. [examples/browser-use-cua/main.py:125-153]() |
| `keypress` | `Action_Press` | Maps key names like "enter" to "Return". [examples/browser-use-cua/main.py:155-181]() |
| `type` | `Action_Typing` | Inputs text string. [examples/browser-use-cua/main.py:183-198]() |
| `drag` | `Action_MoveTo` + `Action_DragTo` | Moves to start, then drags to end. [examples/browser-use-cua/main.py:200-226]() |

**Sources:** [examples/browser-use-cua/main.py:67-277](), [examples/browser-use-cua/main.py:16-25]()

### Screenshot Processing

To ensure coordinate accuracy, the screenshot captured from the sandbox must match the viewport dimensions expected by the CUA model.

**Title: Visual Feedback Loop**
```mermaid
graph LR
    subgraph "Sandbox"
        RawSS["Raw Screenshot"]
        ViewInfo["Viewport Info"]
    end
    
    subgraph "Processing (main.py)"
        TakeSS["take_screenshot()"]
        Resize["PIL.Image.resize()"]
    end
    
    subgraph "OpenAI CUA"
        Model["gpt-5-2025-08-07"]
        Coords["Coordinates (X, Y)"]
    end
    
    RawSS --> TakeSS
    ViewInfo --> Resize
    TakeSS --> Resize
    Resize --> Model
    Model --> Coords
    Coords -->|"execute_action()"| Sandbox
```

**Sources:** [examples/browser-use-cua/main.py:51-65](), [examples/browser-use-cua/.env.example:4]()

---

## Implementation Reference

### Custom Tool Registration
The fallback is registered as a `browser_use` action using the `@tools.registry.action` decorator. This allows the LLM to choose between standard DOM actions and the GUI fallback.

[examples/browser-use-cua/main.py:283-300]() (Note: Reference is to standard decorator pattern used in browser-use).

### Environment Configuration
The integration relies on `python-dotenv` to load API keys and sandbox connection strings.

[examples/browser-use-cua/.env.example:1-8]()

**Sources:** [examples/browser-use-cua/main.py:32-36](), [examples/browser-use-cua/pyproject.toml:7-11]()

---

## Running the Example

To run the integration:

1. Ensure a sandbox instance is running at `http://localhost:8080`.
2. Configure `.env` with your `OPENAI_API_KEY`.
3. Execute the script using `uv`:

```bash
uv run main.py
```

The agent will attempt to navigate to DuckDuckGo and perform a search, utilizing the `sandbox_gui_fallback` tool if standard navigation fails or if visual confirmation is required.

**Sources:** [examples/browser-use-cua/README.md:11-19]()

---

# Page: Deployment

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

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/.gitkeep](docker/.gitkeep)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This page documents the basic Docker deployment of AIO Sandbox, including the `docker run` command, port mappings, environment variables, and container configuration options. For orchestrated deployments, see [Docker Compose](#7.2). For Kubernetes deployments, see [Kubernetes Deployment](#7.3). For cloud provider integrations, see [Volcengine VEFAAS Provider](#7.4).

## Overview

AIO Sandbox is distributed as a single Docker container image that packages all services (browser, shell, file operations, code execution, MCP servers, VSCode, and Jupyter) into one unified runtime. The container exposes a single public port (default 8080) and can be deployed with a simple `docker run` command.

**Sources:** [README.md:34-57](), [website/docs/en/guide/start/quick-start.mdx:14-19]()

## Basic Docker Run Command

### Minimal Deployment

The simplest deployment requires only the container image and port mapping:

```bash
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 ghcr.io/agent-infra/sandbox:latest
```

This command:
- Uses `--security-opt seccomp=unconfined` to allow browser and shell operations [README.md:35]()
- Maps host port 8080 to container port 8080 [website/docs/en/guide/start/quick-start.mdx:18]()
- Runs in interactive mode with TTY (`-it`) [README.md:35]()
- Automatically removes the container on exit (`--rm`) [README.md:35]()

**Sources:** [README.md:34-36](), [website/docs/en/guide/start/quick-start.mdx:16-19]()

### Image Registry Selection

**Global users** should use the GitHub Container Registry:
```bash
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 \
  ghcr.io/agent-infra/sandbox:latest
```

**China mainland users** should use the Volces mirror for faster downloads:
```bash
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 \
  enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest
```

**Sources:** [README.md:38-42](), [website/docs/en/guide/start/quick-start.mdx:21-27]()

### Version Selection

Images are tagged with semantic versions in the format `MAJOR.MINOR.PATCH.BUILD`:

```bash
# Use latest version
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 \
  ghcr.io/agent-infra/sandbox:latest

# Use specific version (e.g., 1.0.0.150)
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 \
  ghcr.io/agent-infra/sandbox:1.0.0.150
```

**Sources:** [README.md:44-50](), [website/docs/en/guide/start/quick-start.mdx:29-38]()

## Docker Configuration Options

### Security Options

```bash
--security-opt seccomp=unconfined
```

This option is **required** to allow the container to execute browser operations and shell commands. Without it, Chrome and certain system calls will fail.

**Sources:** [README.md:35](), [website/docs/en/guide/start/quick-start.mdx:18]()

### Port Mappings

The container exposes **port 8080** externally by default. All internal services are accessible through this single port via path routing:

| Path | Description |
|------|-------------|
| `/v1/*` | REST API endpoints [website/docs/en/guide/start/quick-start.mdx:63]() |
| `/mcp` | MCP protocol listing/access [website/docs/en/guide/start/quick-start.mdx:62]() |
| `/vnc/*` | noVNC browser interface [README.md:54]() |
| `/code-server/*` | Web-based IDE (VSCode) [README.md:55]() |
| `/jupyter` | Jupyter Notebook interface [website/docs/zh/guide/start/quick-start.mdx:311]() |
| `/terminal` | Web terminal interface [website/docs/zh/guide/start/quick-start.mdx:308]() |
| `/index.html` | Unified Dashboard [website/docs/en/guide/start/quick-start.mdx:61]() |

**Sources:** [README.md:52-56](), [website/docs/en/guide/start/quick-start.mdx:303-312]()

### Volume Mounting

Mount host directories to persist data or share files:

```bash
docker run --security-opt seccomp=unconfined --rm -it \
  -p 8080:8080 \
  -v /path/on/host:/home/gem \
  ghcr.io/agent-infra/sandbox:latest
```

The default workspace directory inside the container is `/home/gem`. Files placed here are accessible to all services (browser downloads, shell operations, code execution).

**Sources:** [README.md:121](), [website/docs/en/guide/start/quick-start.mdx:136]()

### Resource Limits

For optimal performance, especially when using the browser, the following limits are recommended:

| Option | Recommended | Purpose |
|--------|-------------|---------|
| `--memory` | `2gb+` | Minimum memory requirement [website/docs/en/guide/start/quick-start.mdx:10]() |
| `--shm-size` | `2gb` | Shared memory for Chrome rendering stability |

**Sources:** [website/docs/en/guide/start/quick-start.mdx:10]()

## Service Entry Points

The following diagram bridges the external port access to the internal logical services within the container.

### Service Entry Point Diagram
```mermaid
graph TB
    subgraph "External Access"
        "HostPort:8080"
    end

    subgraph "Sandbox Container (Internal Routing)"
        "PublicPort:8080"
        
        subgraph "Core Services"
            "REST_API [/v1/*]"
            "MCP_HUB [/mcp]"
            "Dashboard [/index.html]"
        end

        subgraph "Interactive UIs"
            "Jupyter_Lab [/jupyter]"
            "VSCode_Server [/code-server/]"
            "VNC_Browser [/vnc/*]"
            "Web_Terminal [/terminal]"
        end
    end

    "HostPort:8080" --> "PublicPort:8080"
    "PublicPort:8080" --> "REST_API [/v1/*]"
    "PublicPort:8080" --> "MCP_HUB [/mcp]"
    "PublicPort:8080" --> "Dashboard [/index.html]"
    "PublicPort:8080" --> "Jupyter_Lab [/jupyter]"
    "PublicPort:8080" --> "VSCode_Server [/code-server/]"
    "PublicPort:8080" --> "VNC_Browser [/vnc/*]"
    "PublicPort:8080" --> "Web_Terminal [/terminal]"
```

**Sources:** [README.md:52-57](), [website/docs/zh/guide/start/quick-start.mdx:303-312]()

## Data Flow: Environment to Runtime

This diagram illustrates how Docker configuration (Natural Language/CLI space) maps to internal code entities and system behaviors.

### Environment Data Flow Diagram
```mermaid
graph LR
    subgraph "Input Space (Docker CLI)"
        "PortMapping [-p 8080:8080]"
        "VolumeMount [-v /data:/home/gem]"
        "SecurityOpt [--security-opt seccomp=unconfined]"
    end

    subgraph "Code Entity Space (Internal Runtime)"
        "UnifiedFS [/home/gem]"
        "ShellService [client.shell.exec_command]"
        "BrowserEngine [chromium.connect_over_cdp]"
    end

    "PortMapping [-p 8080:8080]" -- "Exposes" --> "Dashboard"
    "VolumeMount [-v /data:/home/gem]" -- "Populates" --> "UnifiedFS [/home/gem]"
    "SecurityOpt [--security-opt seccomp=unconfined]" -- "Enables" --> "ShellService [client.shell.exec_command]"
    "SecurityOpt [--security-opt seccomp=unconfined]" -- "Enables" --> "BrowserEngine [chromium.connect_over_cdp]"
```

**Sources:** [README.md:70-74](), [website/docs/en/guide/start/quick-start.mdx:104-112](), [website/docs/en/guide/start/quick-start.mdx:212-224]()

## Container Access Points

Once the container is running, access different interfaces through the main port:

| Interface | URL Pattern | Description |
|-----------|-------------|-------------|
| **API Documentation** | `http://localhost:8080/v1/docs` | OpenAPI/Swagger documentation |
| **Dashboard** | `http://localhost:8080/index.html` | Unified web dashboard |
| **VNC Browser** | `http://localhost:8080/vnc/index.html?autoconnect=true` | noVNC remote desktop |
| **Terminal** | `http://localhost:8080/terminal` | Web-based terminal |
| **VSCode Server** | `http://localhost:8080/code-server/` | Web-based IDE |
| **Jupyter Lab** | `http://localhost:8080/jupyter` | Notebook interface |
| **MCP Hub** | `http://localhost:8080/mcp` | MCP server listing |

**Sources:** [README.md:52-56](), [website/docs/en/guide/start/quick-start.mdx:303-312]()

## Troubleshooting

### Port Already in Use
**Symptom:** `Error starting userland proxy: listen tcp4 0.0.0.0:8080: bind: address already in use`.
**Solution:** Use a different host port (e.g., `-p 3000:8080`).

```bash
docker run --security-opt seccomp=unconfined --rm -it -p 3000:8080 ghcr.io/agent-infra/sandbox:latest
```

**Sources:** [website/docs/en/guide/start/quick-start.mdx:40-45]()

### Memory Issues
**Symptom:** Container crashes or browser tabs crash frequently.
**Solution:** Ensure the host has at least 2GB of available RAM.

**Sources:** [website/docs/en/guide/start/quick-start.mdx:10]()

---

# Page: Docker Compose

# Docker Compose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yaml](docker-compose.yaml)
- [sdk/python/agent_sandbox/browser/__init__.py](sdk/python/agent_sandbox/browser/__init__.py)
- [sdk/python/agent_sandbox/browser/types/__init__.py](sdk/python/agent_sandbox/browser/types/__init__.py)
- [sdk/python/agent_sandbox/browser/types/action.py](sdk/python/agent_sandbox/browser/types/action.py)

</details>



This document describes the Docker Compose deployment configuration for AIO Sandbox. It covers service definition, resource allocation, environment variables, and orchestration settings for running sandboxes via Docker Compose.

For basic Docker deployment using `docker run` commands, see [Docker Deployment](#7.1). For deploying on Kubernetes, see [Kubernetes Deployment](#7.3). For building custom images with additional services, see [Custom Image Creation](#7.6).

## Overview

Docker Compose provides a declarative YAML configuration for running AIO Sandbox with pre-defined resource limits, environment variables, and networking settings. The configuration supports single-container deployment with comprehensive environment customization for production and development scenarios.

**Sources:** [docker-compose.yaml:1-50]()

## Service Architecture

The following diagram illustrates the Docker Compose service structure and its configuration layers:

```mermaid
graph TB
    subgraph DockerCompose["docker-compose.yaml"]
        [Service]
    end
    
    subgraph ServiceConfig["Service Configuration"]
        [Image]
        [ContainerName]
        [SecurityOpt]
    end
    
    subgraph ResourceLimits["Resource Limits"]
        [SHM]
        [Memory]
        [CPU]
    end
    
    subgraph NetworkConfig["Network Configuration"]
        [Ports]
        [ExtraHosts]
    end
    
    subgraph EnvConfig["Environment Variables"]
        [CoreEnv]
        [PortEnv]
        [PackageEnv]
        [FeatureEnv]
    end
    
    [Service] --> ServiceConfig
    [Service] --> ResourceLimits
    [Service] --> NetworkConfig
    [Service] --> EnvConfig
    
    [ServiceConfig] --- Image["image: ghcr.io/agent-infra/sandbox:latest"]
    [ServiceConfig] --- ContainerName["container_name: aio-sandbox"]
    [ServiceConfig] --- SecurityOpt["security_opt: seccomp:unconfined"]
    
    [ResourceLimits] --- SHM["shm_size: 2gb"]
    [ResourceLimits] --- Memory["mem_limit: 8g"]
    [ResourceLimits] --- CPU["cpus: 4"]
    
    [NetworkConfig] --- Ports["ports: 8080:8080"]
    [NetworkConfig] --- ExtraHosts["extra_hosts: host.docker.internal"]
    
    [EnvConfig] --- CoreEnv["Core Config: JWT_PUBLIC_KEY, WORKSPACE, TZ"]
    [EnvConfig] --- PortEnv["Port Config: VNC_SERVER_PORT, MCP_HUB_PORT"]
    [EnvConfig] --- PackageEnv["Package Managers: PIP_INDEX_URL, NPM_CONFIG_REGISTRY"]
    [EnvConfig] --- FeatureEnv["Feature Flags: DISABLE_JUPYTER, DISABLE_CODE_SERVER"]
```

**Sources:** [docker-compose.yaml:1-50]()

## Basic Service Definition

The compose file defines a single service named `sandbox` with the following base configuration:

| Property | Value | Description |
|----------|-------|-------------|
| `container_name` | `aio-sandbox` | Fixed container name for easy reference [docker-compose.yaml:3-3]() |
| `image` | `ghcr.io/agent-infra/sandbox:latest` | Container image from GitHub Container Registry [docker-compose.yaml:4-4]() |
| `restart` | `unless-stopped` | Automatic restart on failure, manual stop persists [docker-compose.yaml:9-9]() |

**Sources:** [docker-compose.yaml:2-9]()

### Security Configuration

The service requires `seccomp:unconfined` security option to enable Chrome browser functionality and system-level operations:

```yaml
security_opt:
  - seccomp:unconfined
```

This configuration disables secure computing mode restrictions, necessary for browser automation and full sandbox capabilities.

**Sources:** [docker-compose.yaml:5-6]()

## Resource Allocation

The following diagram shows resource limit configuration and their purposes:

```mermaid
graph LR
    subgraph ResourceConfiguration["Resource Configuration"]
        [SHM]
        [MEM]
        [CPU]
    end
    
    subgraph Usage["Resource Usage"]
        [ChromeProc]
        [JupyterProc]
        [ServicesProc]
    end
    
    SHM["shm_size: 2gb"] --> ChromeProc["Chrome Browser"]
    MEM["mem_limit: 8g"] --> ChromeProc
    MEM --> JupyterProc["Jupyter Kernels"]
    MEM --> ServicesProc["Background Services"]
    CPU["cpus: 4"] --> ChromeProc
    CPU --> JupyterProc
```

**Sources:** [docker-compose.yaml:10-12]()

### Resource Limits Table

| Resource | Configuration | Purpose |
|----------|---------------|---------|
| `shm_size` | `2gb` | Chrome browser requires large shared memory for tab rendering and IPC [docker-compose.yaml:10-10]() |
| `mem_limit` | `8g` | Total container memory cap including all services [docker-compose.yaml:11-11]() |
| `cpus` | `4` | CPU cores allocated for concurrent execution [docker-compose.yaml:12-12]() |

These values are production-oriented. For development, reduce to `shm_size: 512m`, `mem_limit: 4g`, `cpus: 2`.

**Sources:** [docker-compose.yaml:10-12]()

## Port Mapping

The service exposes a single port with environment variable override:

```yaml
ports:
  - "${HOST_PORT:-8080}:8080"
```

The `HOST_PORT` environment variable defaults to `8080` if not specified. All sandbox services (VNC, Code Server, MCP, API) are accessible through this single port via nginx routing.

**Sources:** [docker-compose.yaml:13-14]()

## Network Configuration

The `extra_hosts` directive adds a host-gateway mapping:

```yaml
extra_hosts:
  - "host.docker.internal:host-gateway"
```

This enables the sandbox to access services running on the Docker host machine, useful for:
- Connecting to proxy servers on the host
- Accessing development databases
- Forwarding requests to host-based API servers

**Sources:** [docker-compose.yaml:7-8]()

## Environment Variables

### Configuration Categories

The following diagram categorizes the 30+ environment variables:

```mermaid
graph TB
    subgraph EnvVars["Environment Variables"]
        direction TB
        
        subgraph CoreConfig["Core Configuration"]
            JWT["JWT_PUBLIC_KEY"]
            WORKSPACE["WORKSPACE"]
            TZ["TZ"]
            PROXY["PROXY_SERVER"]
        end
        
        subgraph DisplayConfig["Display Configuration"]
            WIDTH["DISPLAY_WIDTH"]
            HEIGHT["DISPLAY_HEIGHT"]
            HOMEPAGE["HOMEPAGE"]
        end
        
        subgraph PortConfig["Internal Port Configuration"]
            VNC["VNC_SERVER_PORT"]
            MCP["MCP_HUB_PORT"]
            JUPYTER["JUPYTER_LAB_PORT"]
            CODE["CODE_SERVER_PORT"]
        end
        
        subgraph PackageConfig["Package Manager Configuration"]
            PIP["PIP_INDEX_URL"]
            UV["UV_DEFAULT_INDEX"]
            NPM["NPM_CONFIG_REGISTRY"]
        end
        
        subgraph FeatureConfig["Feature Flags"]
            DisJupyter["DISABLE_JUPYTER"]
            DisCode["DISABLE_CODE_SERVER"]
        end
    end
```

**Sources:** [docker-compose.yaml:15-50]()

### Core Configuration Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PROXY_SERVER` | (empty) | HTTP proxy for browser traffic [docker-compose.yaml:16-16]() |
| `JWT_PUBLIC_KEY` | (empty) | RSA public key for JWT authentication [docker-compose.yaml:17-17]() |
| `DNS_OVER_HTTPS_TEMPLATES` | `"https://cloudflare-dns.com/dns-query{?dns}"` | DNS-over-HTTPS resolver template [docker-compose.yaml:18-18]() |
| `WORKSPACE` | `"/home/gem"` | Home directory path for sandbox user [docker-compose.yaml:19-19]() |
| `HOMEPAGE` | (empty) | Default URL opened in browser on startup [docker-compose.yaml:20-20]() |
| `BROWSER_EXTRA_ARGS` | (empty) | Additional Chrome command-line arguments [docker-compose.yaml:21-21]() |
| `TZ` | `"Asia/Singapore"` | Container timezone setting [docker-compose.yaml:22-22]() |

**Sources:** [docker-compose.yaml:16-22]()

### Display Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DISPLAY_WIDTH` | `1280` | Virtual display width in pixels [docker-compose.yaml:23-23]() |
| `DISPLAY_HEIGHT` | `1024` | Virtual display height in pixels [docker-compose.yaml:24-24]() |

These settings control the X11 virtual display resolution for VNC and browser viewport.

**Sources:** [docker-compose.yaml:23-24]()

### Internal Port Configuration

The compose file explicitly defines all internal service ports:

```yaml
WAIT_PORTS: "8079,8091"
VNC_SERVER_PORT: 5900
PUBLIC_PORT: 8080
AUTH_BACKEND_PORT: 8081
WEBSOCKET_PROXY_PORT: 6080
GEM_SERVER_PORT: 8088
MCP_HUB_PORT: 8079
SANDBOX_SRV_PORT: 8091
JUPYTER_LAB_PORT: 8888
CODE_SERVER_PORT: 8200
MCP_SERVER_BROWSER_PORT: 8100
TINYPROXY_PORT: 8118
MCP_SERVER_MARKITDOWN_PORT: 8101
MCP_SERVER_CHROME_DEVTOOLS_PORT: 8102
BROWSER_REMOTE_DEBUGGING_PORT: 9222
```

| Port | Service | Description |
|------|---------|-------------|
| `8080` | `PUBLIC_PORT` | Nginx gateway [docker-compose.yaml:27-27]() |
| `8079` | `MCP_HUB_PORT` | MCP Hub aggregation server [docker-compose.yaml:31-31]() |
| `8091` | `SANDBOX_SRV_PORT` | Sandbox context API [docker-compose.yaml:32-32]() |
| `8100` | `MCP_SERVER_BROWSER_PORT` | Browser MCP server [docker-compose.yaml:35-35]() |
| `8101` | `MCP_SERVER_MARKITDOWN_PORT` | Markitdown MCP server [docker-compose.yaml:37-37]() |
| `8102` | `MCP_SERVER_CHROME_DEVTOOLS_PORT` | Chrome DevTools MCP server [docker-compose.yaml:38-38]() |
| `8118` | `TINYPROXY_PORT` | Forward proxy for browser [docker-compose.yaml:36-36]() |
| `8200` | `CODE_SERVER_PORT` | VSCode Server [docker-compose.yaml:34-34]() |
| `8888` | `JUPYTER_LAB_PORT` | Jupyter Lab interface [docker-compose.yaml:33-33]() |
| `9222` | `BROWSER_REMOTE_DEBUGGING_PORT` | Chrome CDP debug port [docker-compose.yaml:39-39]() |

**Sources:** [docker-compose.yaml:25-39]()

### Package Manager Configuration

Configure alternative package registries for improved performance in restricted networks:

| Variable | Default | Purpose |
|----------|---------|---------|
| `PIP_INDEX_URL` | `https://pypi.org/simple` | Python package index for pip [docker-compose.yaml:40-40]() |
| `UV_DEFAULT_INDEX` | `https://pypi.org/simple` | Python package index for uv [docker-compose.yaml:41-41]() |
| `NPM_CONFIG_REGISTRY` | `https://registry.npmjs.org` | JavaScript package registry for npm [docker-compose.yaml:42-42]() |

**Sources:** [docker-compose.yaml:40-42]()

### Feature Flags

| Variable | Default | Description |
|----------|---------|-------------|
| `DISABLE_JUPYTER` | `false` | Set to `true` to disable Jupyter Lab service [docker-compose.yaml:48-48]() |
| `DISABLE_CODE_SERVER` | `false` | Set to `true` to disable VSCode Server [docker-compose.yaml:49-49]() |

Disabling unused services reduces memory footprint.

**Sources:** [docker-compose.yaml:47-50]()

## Configuration Flow

The following diagram shows how Docker Compose configuration translates to runtime container state:

```mermaid
graph LR
    subgraph ComposeFile["docker-compose.yaml"]
        [EnvDef]
        [ResourceDef]
        [PortDef]
    end
    
    subgraph DockerEngine["Docker Engine"]
        [ContainerCreation]
        [EnvInjection]
        [CgroupLimits]
    end
    
    subgraph SandboxContainer["AIO Sandbox Container"]
        [StartupScript]
        [ServiceMon]
        [Services]
    end
    
    [ComposeFile] --> [DockerEngine]
    [EnvDef] --> [EnvInjection]
    [ResourceDef] --> [CgroupLimits]
    [PortDef] --> [ContainerCreation]
    
    [DockerEngine] --> [SandboxContainer]
    [EnvInjection] --> [StartupScript]
    [CgroupLimits] --> [Services]
    [ContainerCreation] --> [Services]
    
    [StartupScript] --> [ServiceMon]
    [ServiceMon] --> [Services]
```

**Sources:** [docker-compose.yaml:1-50]()

## Service Lifecycle Management

### Starting Services

```bash
docker-compose up -d          # Start in background
docker-compose up             # Start with logs
```

### Monitoring

```bash
docker-compose logs -f        # Follow logs
docker-compose ps             # Check status
```

### Stopping Services

```bash
docker-compose stop           # Stop container
docker-compose down           # Stop and remove container
```

**Sources:** [docker-compose.yaml:9-9]()

## Troubleshooting

### Port Conflicts

If port 8080 is occupied:

```bash
HOST_PORT=3000 docker-compose up -d
```

**Sources:** [docker-compose.yaml:13-14]()

### Memory Issues

If Chrome crashes due to insufficient memory, increase `shm_size` and `mem_limit`:

```yaml
shm_size: "4gb"  # Increase shared memory
mem_limit: "16g" # Increase total memory
```

**Sources:** [docker-compose.yaml:10-11]()

### Service Startup Timeout

The `WAIT_PORTS` variable controls which ports must be ready before initialization completes:

```yaml
WAIT_PORTS: "8079,8091"  # Wait for MCP Hub and Sandbox API
```

**Sources:** [docker-compose.yaml:25-25]()

---

**Complete Configuration Reference:** [docker-compose.yaml:1-50]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [website/docs/en/guide/start/quick-start.mdx](website/docs/en/guide/start/quick-start.mdx)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This document provides comprehensive guidance for deploying AIO Sandbox on Kubernetes clusters. It covers deployment configurations, resource management, networking, security contexts, and production best practices for running sandbox containers in orchestrated environments.

For local development using Docker, see [Quick Start](website/docs/en/guide/start/quick-start.mdx:14-19). For cloud-managed deployments, see [Volcengine VEFAAS Provider](#7.4).

## Purpose and Scope

This page covers Kubernetes-specific deployment configurations including:
- Deployment and Service manifests based on standard container requirements [website/docs/en/guide/start/quick-start.mdx:18-19]().
- Resource allocation and limits for intensive workloads like browser automation and code execution.
- Health probes and readiness checks targeting internal services.
- Security contexts required for browser and shell functionality.
- Persistent storage configuration for the `/home/gem` workspace.
- Networking and service exposure for the multi-port architecture [website/docs/zh/guide/start/quick-start.mdx:303-312]().

## Container Image Sources

The AIO Sandbox container is distributed through two primary registries:

| Registry | Image Path | Region | Use Case |
|----------|------------|--------|----------|
| **GHCR** | `ghcr.io/agent-infra/sandbox:latest` | Global | International deployments [website/docs/en/guide/start/quick-start.mdx:18]() |
| **Volces China** | `enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest` | China | China mainland deployments [website/docs/en/guide/start/quick-start.mdx:26]() |

### Image Distribution Architecture

```mermaid
graph TB
    subgraph "Source Registry"
        Volces["Volces China<br/>enterprise-public-cn-beijing.cr.volces.com"]
    end
    
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions Pipeline"]
        Trigger1["Manual Trigger"]
        Trigger2["Release Event"]
    end
    
    subgraph "Distribution Registry"
        GHCR["GitHub Container Registry<br/>ghcr.io/agent-infra/sandbox"]
        Latest["Tag: latest"]
        Versioned["Tag: 1.0.0.x"]
    end
    
    subgraph "Kubernetes Clusters"
        K8sDev["Development Cluster"]
        K8sProd["Production Cluster"]
    end
    
    Volces --> GHA
    Trigger1 --> GHA
    Trigger2 --> GHA
    GHA --> GHCR
    GHCR --> Latest
    GHCR --> Versioned
    Latest --> K8sDev
    Versioned --> K8sProd
```

Sources: [website/docs/en/guide/start/quick-start.mdx:18-38](), [README.md:35-50]()

## Basic Deployment Configuration

A minimal Kubernetes deployment requires a Deployment resource specifying the container image, ports, and security context.

### Minimal Deployment Manifest

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: aio-sandbox
spec:
  replicas: 1
  selector:
    matchLabels:
      app: aio-sandbox
  template:
    metadata:
      labels:
        app: aio-sandbox
    spec:
      containers:
      - name: aio-sandbox
        image: ghcr.io/agent-infra/sandbox:latest
        ports:
        - containerPort: 8080
          name: public-http
        securityContext:
          seccompProfile:
            type: Unconfined
```

The `seccomp:unconfined` security opt is **required** for browser automation (Chromium) to function correctly within the container [website/docs/en/guide/start/quick-start.mdx:18]().

## Resource Management

The sandbox is a resource-intensive environment containing multiple services including a browser, Jupyter kernels, and VSCode server.

### Resource Requirements

| Resource | Recommended | Purpose |
|----------|-------------|---------|
| **Memory** | 2Gi (Min) / 8Gi (Rec) | Browser, Jupyter kernels, and file operations [website/docs/en/guide/start/quick-start.mdx:10]() |
| **CPU** | 2.0 (Min) / 4.0 (Rec) | Code execution and browser rendering |
| **Shared Memory** | 2Gi | Chromium IPC and rendering requirements |

### Shared Memory Volume

Chromium requires shared memory for IPC. In Kubernetes, this is configured using an `emptyDir` volume mounted at `/dev/shm`:

```yaml
spec:
  template:
    spec:
      containers:
      - name: aio-sandbox
        volumeMounts:
        - name: dshm
          mountPath: /dev/shm
      volumes:
      - name: dshm
        emptyDir:
          medium: Memory
          sizeLimit: 2Gi
```

Sources: [website/docs/en/guide/start/quick-start.mdx:10](), [README.md:68-74]()

## Service Configuration

The sandbox exposes multiple internal services. These should be mapped correctly in Kubernetes Services to allow access to the Dashboard, VNC, and API.

### Service Port Mapping

| Service | Port | Description |
|---------|------|-------------|
| **API/Dashboard** | 8080 | Main entry point for SDKs and UI [website/docs/zh/guide/start/quick-start.mdx:306]() |
| **VNC Browser** | 5900/8080 | Visual browser interaction [website/docs/zh/guide/start/quick-start.mdx:307]() |
| **Code Server** | 8200/8080 | Integrated VSCode experience [website/docs/zh/guide/start/quick-start.mdx:309]() |
| **Jupyter** | 8888/8080 | Interactive Python environment [website/docs/zh/guide/start/quick-start.mdx:311]() |

### Service Architecture Diagram

```mermaid
graph LR
    subgraph "Kubernetes Service"
        K8sSvc["aio-sandbox-svc:80"]
    end
    
    subgraph "Sandbox Pod"
        Gateway["Public Gateway :8080"]
        Terminal["Terminal Service"]
        VNC["VNC/noVNC"]
        CodeSrv["VSCode Server"]
        Jupyter["Jupyter Kernel"]
    end
    
    K8sSvc --> Gateway
    Gateway --> Terminal
    Gateway --> VNC
    Gateway --> CodeSrv
    Gateway --> Jupyter
```

Sources: [website/docs/zh/guide/start/quick-start.mdx:303-312](), [README.md:52-56]()

## Health Checks and Probes

It is recommended to use the main HTTP gateway (8080) for health checks.

### Liveness and Readiness Probes

```yaml
livenessProbe:
  httpGet:
    path: /v1/docs
    port: 8080
  initialDelaySeconds: 30
  periodSeconds: 30
readinessProbe:
  httpGet:
    path: /index.html
    port: 8080
  initialDelaySeconds: 15
  periodSeconds: 10
```

Sources: [website/docs/zh/guide/start/quick-start.mdx:305-306]()

## Storage and Volumes

The sandbox relies on a unified file system at `/home/gem` [website/docs/en/guide/start/quick-start.mdx:111](). For persistence in Kubernetes, use a PersistentVolumeClaim (PVC).

### Persistent Volume Configuration

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: sandbox-workspace-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
---
# In Deployment spec
volumeMounts:
- name: workspace-storage
  mountPath: /home/gem
volumes:
- name: workspace-storage
  persistentVolumeClaim:
    claimName: sandbox-workspace-pvc
```

Sources: [website/docs/en/guide/start/quick-start.mdx:136-150](), [README.md:121]()

## Security Considerations

### Seccomp Profile
As noted in the quick start guide, the sandbox requires an unconfined seccomp profile to allow Chromium's sandbox mechanism to work [website/docs/en/guide/start/quick-start.mdx:18]().

### Network Policies
The sandbox exposes many internal ports. In a production Kubernetes environment, use NetworkPolicies to restrict access to the public port (8080) and isolate the pod from sensitive internal cluster resources.

## Debugging with SDK Entities

When debugging deployment, refer to the following SDK entities that interact with the deployed infrastructure:

```mermaid
graph TD
    subgraph "SDK Logic (Python)"
        SandboxClient["Sandbox(base_url=...)"]
        ShellExec["client.shell.exec_command()"]
        FileRead["client.file.read_file()"]
    end
    
    subgraph "Kubernetes Networking"
        SvcEndpoint["http://aio-sandbox-svc:8080"]
        ShellRoute["/v1/shell/exec"]
        FileRoute["/v1/file/read"]
    end
    
    SandboxClient -->|Connects to| SvcEndpoint
    ShellExec -->|POST| ShellRoute
    FileRead -->|POST| FileRoute
```

Sources: [website/docs/en/guide/start/quick-start.mdx:91-150](), [README.md:117-133]()

---

# Page: Volcengine VEFAAS Provider

# Volcengine VEFAAS Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/js/package.json](sdk/js/package.json)
- [sdk/js/src/providers/README.md](sdk/js/src/providers/README.md)
- [sdk/js/src/providers/sign.ts](sdk/js/src/providers/sign.ts)
- [sdk/js/src/providers/volcengine.e2e.test.ts](sdk/js/src/providers/volcengine.e2e.test.ts)
- [sdk/js/src/providers/volcengine.ts](sdk/js/src/providers/volcengine.ts)
- [sdk/js/tsconfig.json](sdk/js/tsconfig.json)
- [sdk/js/vitest.config.ts](sdk/js/vitest.config.ts)
- [sdk/python/uv.lock](sdk/python/uv.lock)

</details>



The Volcengine VEFAAS Provider is a cloud integration module that enables programmatic management of AIO Sandbox instances on Volcengine's serverless platform. This provider allows users to create, manage, and destroy sandbox instances through Volcengine's VEFAAS (Volcengine Function as a Service) and APIG (API Gateway) services.

This document covers the provider implementation in the TypeScript SDK. For general deployment options, see [Deployment](#7). For SDK usage patterns, see [TypeScript/JavaScript SDK](#5.2).

## Architecture Overview

The Volcengine provider implements a complete lifecycle management system for sandbox instances, integrating with multiple Volcengine services to provision and route traffic to sandbox containers.

**Provider System Context**
```mermaid
graph TB
    subgraph "SDK Layer"
        JsProvider["VolcengineProvider (TypeScript)<br/>sdk/js/src/providers/volcengine.ts"]
    end
    
    subgraph "Request Signing"
        JsSign["sign.ts<br/>HMAC-SHA256 Signing"]
    end
    
    subgraph "Volcengine Services"
        VEFAAS["VEFAAS API<br/>open.volcengineapi.com"]
        APIG["APIG API<br/>open.volcengineapi.com"]
    end
    
    subgraph "Resources"
        Function["VEFAAS Function<br/>(Container Template)"]
        Sandbox["Sandbox Instance<br/>(Running Container)"]
        Trigger["APIG Trigger<br/>(UpstreamId)"]
        Route["APIG Route<br/>(Path + Domains)"]
    end
    
    JsProvider --> JsSign
    
    JsSign --> VEFAAS
    JsSign --> APIG
    
    VEFAAS --> Function
    VEFAAS --> Sandbox
    APIG --> Trigger
    APIG --> Route
    
    Function --> Sandbox
    Trigger --> Route
    Route --> Sandbox
```

**Sources:** [sdk/js/src/providers/volcengine.ts:1-6](), [sdk/js/src/providers/sign.ts:20-43](), [sdk/js/src/providers/README.md:5-8]()

### Service Integration Flow

The provider orchestrates multiple Volcengine services to enable sandbox access:

**Interaction Sequence**
```mermaid
sequenceDiagram
    participant Client as "SDK Client"
    participant Provider as "VolcengineProvider"
    participant Sign as "Request Signer (request function)"
    participant VEFAAS as "VEFAAS API (vefaas service)"
    participant APIG as "APIG API (apig service)"
    
    Client->>Provider: createSandbox(functionId, timeout)
    Provider->>Sign: request('POST', ..., 'CreateSandbox', body)
    Sign->>VEFAAS: POST / (Action=CreateSandbox)
    VEFAAS-->>Provider: {Result: {SandboxId}}
    
    Client->>Provider: getSandbox(functionId, sandboxId)
    Provider->>Sign: request('POST', ..., 'DescribeSandbox', body)
    Sign->>VEFAAS: POST / (Action=DescribeSandbox)
    VEFAAS-->>Provider: {Result: {Status, Metadata, ...}}
    
    Provider->>Provider: getApigDomains(functionId)
    Provider->>Sign: request('POST', ..., 'ListTriggers', body)
    Sign->>VEFAAS: POST / (Action=ListTriggers)
    VEFAAS-->>Provider: {Result: {Items: [{DetailedConfig}]}}
    
    Provider->>Sign: request('POST', ..., 'ListRoutes', body)
    Sign->>APIG: POST / (Action=ListRoutes)
    APIG-->>Provider: {Result: {Items: [{Domains, MatchRule}]}}
    
    Provider->>Provider: appendInstanceQueryStruct(domains, sandboxId)
    Provider-->>Client: {Result: {domains: [{domain, type}]}}
```

**Sources:** [sdk/js/src/providers/volcengine.ts:54-91](), [sdk/js/src/providers/volcengine.ts:170-207](), [sdk/js/src/providers/sign.ts:110-122]()

## Provider Implementation

The TypeScript implementation extends a common `BaseProvider` abstract class.

### Class Structure

**Code Entity Mapping**
```mermaid
classDiagram
    class BaseProvider {
        <<abstract>>
        +createSandbox(functionId, ...kwargs)*
        +deleteSandbox(functionId, sandboxId, ...kwargs)*
        +getSandbox(functionId, sandboxId, ...kwargs)*
        +listSandboxes(functionId, ...kwargs)*
    }
    
    class VolcengineProvider {
        -accessKey: string
        -secretKey: string
        -region: string
        -clientSideValidation: boolean
        +createSandbox(functionId, timeout, ...kwargs)
        +deleteSandbox(functionId, sandboxId, ...kwargs)
        +getSandbox(functionId, sandboxId, ...kwargs)
        +listSandboxes(functionId, ...kwargs)
        +setSandboxTimeout(functionId, sandboxId, timeout)
        +getApigDomains(functionId)
        -getApigTrigger(functionId)
        -getApigDomainsFromUpstream(upstreamId)
        -appendInstanceQueryStruct(domainsInfo, instanceName)
    }
    
    BaseProvider <|-- VolcengineProvider
```

**Sources:** [sdk/js/src/providers/volcengine.ts:23-44](), [sdk/js/src/providers/README.md:63-85]()

### Core Methods Mapping

| Method | VEFAAS API Action | Purpose |
|--------|------------------|---------|
| `createSandbox()` | `CreateSandbox` | Provision new sandbox instance |
| `deleteSandbox()` | `KillSandbox` | Terminate running sandbox |
| `getSandbox()` | `DescribeSandbox` | Retrieve sandbox details and status |
| `listSandboxes()` | `ListSandboxes` | Query all sandboxes for a function |
| `setSandboxTimeout()` | `SetSandboxTimeout` | Update sandbox idle timeout |
| `getApigTrigger()` | `ListTriggers` | Get APIG upstream ID |
| `getApigDomains()` | `ListRoutes` | Get domain mappings for routes |

**Sources:** [sdk/js/src/providers/volcengine.ts:54-246](), [sdk/js/src/providers/sign.ts:33-43]()

## Sandbox Lifecycle Operations

### Create Sandbox

The `createSandbox` method provisions a new sandbox instance with configurable resources and metadata.

**Implementation:** [sdk/js/src/providers/volcengine.ts:54-91]()

**Creation Data Flow**
```mermaid
graph LR
    Input["Parameters<br/>functionId, timeout, kwargs"]
    Build["Build JSON Body<br/>FunctionId, Timeout, Metadata,<br/>Envs, CpuMilli, MemoryMB"]
    Sign["request() function<br/>HMAC-SHA256 Sign"]
    API["POST CreateSandbox<br/>open.volcengineapi.com"]
    Response["JSON Response<br/>{Result: {SandboxId}}"]
    
    Input --> Build
    Build --> Sign
    Sign --> API
    API --> Response
```

**Request Parameters:**
- `functionId` (required): VEFAAS function identifier [sdk/js/src/providers/volcengine.ts:55]()
- `timeout` (optional): Idle timeout in seconds (default: 60) [sdk/js/src/providers/volcengine.ts:56]()
- `kwargs[0].metadata`: Custom key-value pairs for sandbox tagging [sdk/js/src/providers/volcengine.ts:64]()
- `kwargs[0].envs`: Environment variables for the container [sdk/js/src/providers/volcengine.ts:66]()
- `kwargs[0].cpuMilli`: CPU allocation in milli-cores [sdk/js/src/providers/volcengine.ts:68]()
- `kwargs[0].memoryMB`: Memory allocation in megabytes [sdk/js/src/providers/volcengine.ts:69]()

**Sources:** [sdk/js/src/providers/volcengine.ts:54-91]()

### Get Sandbox Details

The `getSandbox` method retrieves sandbox status and automatically resolves access domains.

**Implementation:** [sdk/js/src/providers/volcengine.ts:170-207]()

**Domain Resolution Logic**
```mermaid
graph TD
    Request["getSandbox(functionId, sandboxId)"]
    Describe["DescribeSandbox API<br/>Get Status, Metadata"]
    GetDomains["getApigDomains(functionId)"]
    Append["appendInstanceQueryStruct<br/>Add ?faasInstanceName=sandboxId"]
    Merge["Merge domains into response.Result"]
    Return["Return response object"]
    
    Request --> Describe
    Request --> GetDomains
    Describe --> Merge
    GetDomains --> Append
    Append --> Merge
    Merge --> Return
```

**Response Modification:**
The provider automatically injects a `domains` array into the `Result` object, where each domain URL is appended with `?faasInstanceName={sandboxId}` or `&faasInstanceName={sandboxId}` to ensure sticky routing to the specific instance via the `appendInstanceQueryStruct` helper. [sdk/js/src/providers/volcengine.ts:194-201](), [sdk/js/src/providers/volcengine.ts:134-160]()

**Sources:** [sdk/js/src/providers/volcengine.ts:170-207](), [sdk/js/src/providers/volcengine.ts:134-160]()

### List Sandboxes

The `listSandboxes` method supports pagination and filtering with automatic domain attachment for each instance in the list.

**Implementation:** [sdk/js/src/providers/volcengine.ts:255-306]()

**Filter Parameters:**
- `pageNumber`: Page number for pagination (default: 1) [sdk/js/src/providers/volcengine.ts:262]()
- `pageSize`: Items per page (default: 10) [sdk/js/src/providers/volcengine.ts:263]()
- `metadata`: Filter by metadata key-value pairs [sdk/js/src/providers/volcengine.ts:261]()

**Sources:** [sdk/js/src/providers/volcengine.ts:255-306]()

### Delete Sandbox

The `deleteSandbox` method terminates a running sandbox instance using the `KillSandbox` API action.

**Implementation:** [sdk/js/src/providers/volcengine.ts:101-129]()

**Sources:** [sdk/js/src/providers/volcengine.ts:101-129]()

## Domain Resolution

A critical feature of the Volcengine provider is automatic domain resolution, which enables clients to access sandbox instances through the APIG gateway.

### Domain Resolution Architecture

```mermaid
graph TB
    Function["VEFAAS Function<br/>functionId"]
    Trigger["APIG Trigger<br/>Action: ListTriggers<br/>DetailedConfig.UpstreamId"]
    Upstream["APIG Upstream<br/>upstreamId"]
    Routes["APIG Routes<br/>Action: ListRoutes<br/>MatchRule.Path.MatchContent"]
    Domains["Domain List<br/>Domain + PathPrefix"]
    Instance["Sandbox Instance Access<br/>?faasInstanceName=sandboxId"]
    
    Function -->|getApigTrigger| Trigger
    Trigger -->|Extract UpstreamId| Upstream
    Upstream -->|getApigDomainsFromUpstream| Routes
    Routes -->|Parse Domains| Domains
    Domains -->|appendInstanceQueryStruct| Instance
```

**Sources:** [sdk/js/src/providers/volcengine.ts:314-431]()

### Domain Resolution Process

The provider executes a multi-step process to resolve instance-specific access URLs:

1.  **Get APIG Trigger**: The `getApigTrigger` method calls `ListTriggers` and parses the `DetailedConfig` JSON string to extract the `UpstreamId`. [sdk/js/src/providers/volcengine.ts:314-353]()
2.  **Get APIG Routes**: The `getApigDomainsFromUpstream` method calls `ListRoutes` on the `apig` service to retrieve domains and path prefixes. [sdk/js/src/providers/volcengine.ts:361-416]()
3.  **Append Instance Query**: The `appendInstanceQueryStruct` method adds the `faasInstanceName` query parameter to the domain strings. [sdk/js/src/providers/volcengine.ts:134-160]()

**Sources:** [sdk/js/src/providers/volcengine.ts:134-431]()

## Authentication and Signing

All requests to Volcengine APIs use HMAC-SHA256 signature authentication following the Volcengine OpenAPI signature specification.

### Signing Implementation

The `request` function in `sign.ts` handles the complete signing process:

1.  **Canonical Request**: Builds a canonical string including Method, Path, Query (sorted), and Headers (Host, Content-Type, X-Date, X-Content-Sha256). [sdk/js/src/providers/sign.ts:179-191]()
2.  **String to Sign**: Combines the algorithm (HMAC-SHA256), timestamp, credential scope, and the hash of the canonical request. [sdk/js/src/providers/sign.ts:199-204]()
3.  **Signing Key**: Derives a signing key through a chain of HMAC operations: `HMAC(SecretKey, Date) -> HMAC(Region) -> HMAC(Service) -> HMAC('request')`. [sdk/js/src/providers/sign.ts:207-213]()
4.  **Authorization Header**: Generates the final header containing the credential scope and the calculated signature. [sdk/js/src/providers/sign.ts:216]()

**Sources:** [sdk/js/src/providers/sign.ts:110-237]()

### Service Configuration

The `ACTION_CONFIG_MAP` defines the service name and API version for each supported action:

| Action | Service | Version |
|--------|---------|---------|
| `CreateSandbox` | `vefaas` | `2024-06-06` |
| `KillSandbox` | `vefaas` | `2024-06-06` |
| `DescribeSandbox` | `vefaas` | `2024-06-06` |
| `SetSandboxTimeout` | `vefaas` | `2024-06-06` |
| `ListSandboxes` | `vefaas` | `2024-06-06` |
| `ListTriggers` | `vefaas` | `2024-06-06` |
| `ListRoutes` | `apig` | `2022-11-12` |

**Sources:** [sdk/js/src/providers/sign.ts:33-43]()

## Configuration and Usage

### Initialization

The `VolcengineProvider` requires an `accessKey` and `secretKey`. The `region` defaults to `cn-beijing`.

```typescript
import { providers } from '@agent-infra/sandbox';

const provider = new providers.VolcengineProvider({
  accessKey: 'your-access-key',
  secretKey: 'your-secret-key',
  region: 'cn-beijing',
});
```

**Sources:** [sdk/js/src/providers/volcengine.ts:38-44](), [sdk/js/src/providers/README.md:23-28]()

### Usage Example

```typescript
// Create a sandbox
const createResult = await provider.createSandbox('my-function-id', 60);
const sandboxId = createResult.Result.SandboxId;

// Get details (including domains)
const sandbox = await provider.getSandbox('my-function-id', sandboxId);
const accessUrl = sandbox.Result.domains[0].domain;

// Use the accessUrl to interact with the sandbox services (Shell, File, etc.)
```

**Sources:** [sdk/js/src/providers/README.md:31-44]()

### End-to-End Testing

The provider includes comprehensive E2E tests in `volcengine.e2e.test.ts` which validate:
- Sandbox creation with custom resources (CPU/Memory). [sdk/js/src/providers/volcengine.e2e.test.ts:76-99]()
- Domain resolution and query parameter appending. [sdk/js/src/providers/volcengine.e2e.test.ts:112-133]()
- Pagination and metadata filtering in `listSandboxes`. [sdk/js/src/providers/volcengine.e2e.test.ts:145-187]()
- Timeout updates and lifecycle termination. [sdk/js/src/providers/volcengine.e2e.test.ts:190-209]()

**Sources:** [sdk/js/src/providers/volcengine.e2e.test.ts:1-306]()

---

# Page: Image Registries & CI/CD

# Image Registries & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push-to-ghcr.yml](.github/workflows/push-to-ghcr.yml)
- [.prettierignore](.prettierignore)
- [.prettierrc](.prettierrc)
- [biome.json](biome.json)
- [package.json](package.json)
- [website/docs/en/examples/agent.md](website/docs/en/examples/agent.md)
- [website/docs/en/examples/index.md](website/docs/en/examples/index.md)

</details>



## Purpose and Scope

This document describes the Docker image distribution infrastructure and CI/CD pipeline for the AIO Sandbox. It covers the dual-registry architecture that serves both Chinese and global users, the automated mirroring process via GitHub Actions, and the version tagging strategy.

The AIO Sandbox uses a mirroring strategy to ensure that the same containerized environment—including the GEM Server, MCP Hub, and browser stack—is available globally with high performance.

---

## Registry Architecture

The AIO Sandbox uses a two-tier registry architecture to ensure global accessibility while maintaining optimal download speeds for users in mainland China.

### Dual Registry System

```mermaid
graph LR
    subgraph "Source Registry (China)"
        VolcEngine["Volcengine Registry<br/>enterprise-public-cn-beijing.cr.volces.com<br/>/vefaas-public/all-in-one-sandbox"]
    end
    
    subgraph "CI/CD Pipeline"
        GHActions["GitHub Actions<br/>.github/workflows/push-to-ghcr.yml"]
        Trigger{Trigger Type}
        Release["Release Published<br/>github.event.release"]
        Manual["Manual Dispatch<br/>workflow_dispatch"]
    end
    
    subgraph "Distribution Registry (Global)"
        GHCR["GitHub Container Registry<br/>ghcr.io/agent-infra/sandbox"]
    end
    
    subgraph "Users"
        ChinaUsers["China Users<br/>Direct pull from Volcengine"]
        GlobalUsers["Global Users<br/>Pull from GHCR"]
    end
    
    Release --> Trigger
    Manual --> Trigger
    Trigger --> GHActions
    VolcEngine -->|"Pull source image"| GHActions
    GHActions -->|"docker buildx imagetools create"| GHCR
    VolcEngine -.->|"Direct access"| ChinaUsers
    GHCR -->|"docker pull"| GlobalUsers
```

**Sources:** [.github/workflows/push-to-ghcr.yml:8-11](), [website/docs/en/examples/index.md:31-31]()

| Registry | URL | Purpose | Region |
|----------|-----|---------|--------|
| **Volcengine (Source)** | `enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox` | Primary build registry, optimized for China | China (Beijing) |
| **GHCR (Distribution)** | `ghcr.io/agent-infra/sandbox` | Global distribution via GitHub infrastructure | Global |

The source images are built and published to Volcengine's registry, then mirrored to GHCR for global accessibility. This architecture provides:

- **Low latency** for Chinese users accessing Volcengine directly.
- **Global availability** through GitHub's CDN infrastructure.
- **Redundancy** with two independent registries.

**Sources:** [.github/workflows/push-to-ghcr.yml:43-46](), [website/docs/en/examples/index.md:31-31]()

---

## CI/CD Pipeline

### GitHub Actions Workflow

The image mirroring process is fully automated through the `push-to-ghcr.yml` workflow.

#### Workflow Triggers

```mermaid
graph TB
    subgraph "Trigger Events"
        ReleaseEvent["Release Published<br/>on.release.types: [published]"]
        ManualEvent["Manual Dispatch<br/>on.workflow_dispatch"]
    end
    
    subgraph "Workflow Execution"
        Checkout["Checkout repository<br/>actions/checkout@v4"]
        SetupBuildx["Setup Docker Buildx<br/>docker/setup-buildx-action"]
        Login["Login to GHCR<br/>docker/login-action<br/>registry: ghcr.io<br/>username: github.actor<br/>password: GITHUB_TOKEN"]
        PullImage["Pull Source Image<br/>docker pull<br/>enterprise-public-cn-beijing..."]
        Mirror["Mirror to GHCR<br/>docker buildx imagetools create"]
    end
    
    subgraph "Tag Strategy"
        VersionTag["Version Tag<br/>e.g., 1.0.0.150"]
        LatestTag["latest tag"]
    end
    
    ReleaseEvent --> Checkout
    ManualEvent --> Checkout
    Checkout --> SetupBuildx
    SetupBuildx --> Login
    Login --> PullImage
    PullImage --> Mirror
    Mirror --> VersionTag
    Mirror --> LatestTag
```

**Sources:** [.github/workflows/push-to-ghcr.yml:1-67]()

#### Workflow Steps Detail

| Step | Action | Purpose | Key Configuration |
|------|--------|---------|-------------------|
| **Checkout** | `actions/checkout@v4` | Clone repository | Required for workflow context [.github/workflows/push-to-ghcr.yml:22-23]() |
| **Setup Buildx** | `docker/setup-buildx-action` | Enable multi-arch support | Enables `imagetools create` command [.github/workflows/push-to-ghcr.yml:25-26]() |
| **Login** | `docker/login-action` | Authenticate to GHCR | Uses `GITHUB_TOKEN` secret [.github/workflows/push-to-ghcr.yml:28-33]() |
| **Pull Source** | Shell script | Retrieve image from Volcengine | Conditional on release vs manual [.github/workflows/push-to-ghcr.yml:35-48]() |
| **Mirror** | `docker buildx imagetools create` | Copy image to GHCR | Preserves multi-arch manifests [.github/workflows/push-to-ghcr.yml:50-67]() |

**Sources:** [.github/workflows/push-to-ghcr.yml:21-67]()

#### Version Detection Logic

The workflow determines which image version to mirror based on the trigger type:

```mermaid
graph TD
    Start{Event Type?}
    Start -->|release| ReleaseFlow["Extract Version from Tag<br/>github.event.release.tag_name<br/>Remove 'v' prefix"]
    Start -->|workflow_dispatch| ManualFlow["Use latest tag"]
    
    ReleaseFlow --> PullVersion["Pull: all-in-one-sandbox:VERSION"]
    ManualFlow --> PullLatest["Pull: all-in-one-sandbox:latest"]
    
    PullVersion --> TagBoth["Tag both:<br/>- ghcr.io/agent-infra/sandbox:VERSION<br/>- ghcr.io/agent-infra/sandbox:latest"]
    PullLatest --> TagLatest["Tag:<br/>- ghcr.io/agent-infra/sandbox:latest"]
```

**Sources:** [.github/workflows/push-to-ghcr.yml:39-48]()

The version extraction logic removes the `v` prefix from GitHub release tags (e.g., `v1.0.0.1` becomes `1.0.0.1`) to maintain consistency with the image tagging scheme used in Volcengine [.github/workflows/push-to-ghcr.yml:40-42]().

---

## Tagging Strategy

### Tag Types

The AIO Sandbox uses two types of image tags:

| Tag Type | Format | Example | Use Case |
|----------|--------|---------|----------|
| **Version Tag** | Semantic version without `v` prefix | `1.0.0.1` | Production deployments requiring version pinning |
| **Latest Tag** | `latest` | `latest` | Development, testing, always-current deployments |

**Sources:** [.github/workflows/push-to-ghcr.yml:59-64](), [package.json:3-3]()

### Tagging Flow

```mermaid
graph LR
    subgraph "Release Event"
        GitHubRelease["GitHub Release<br/>Tag: v1.0.0.1"]
    end
    
    subgraph "Source Registry Tags"
        VolcVersion["enterprise-public-cn-beijing...<br/>:1.0.0.1"]
        VolcLatest["enterprise-public-cn-beijing...<br/>:latest"]
    end
    
    subgraph "Distribution Registry Tags"
        GHCRVersion["ghcr.io/agent-infra/sandbox<br/>:1.0.0.1"]
        GHCRLatest["ghcr.io/agent-infra/sandbox<br/>:latest"]
    end
    
    GitHubRelease -->|"Trigger workflow"| VolcVersion
    VolcVersion -->|"Mirror"| GHCRVersion
    VolcVersion -->|"Also tag as"| GHCRLatest
    
    VolcLatest -.->|"Manual dispatch"| GHCRLatest
```

**Sources:** [.github/workflows/push-to-ghcr.yml:38-64]()

The workflow automatically tags version releases with both the specific version and `latest`:

```bash
# Logic from .github/workflows/push-to-ghcr.yml:59-64
TAG_ARGS=(-t "${DEST_IMAGE}:latest")
if [[ "${{ github.event_name }}" == "release" ]]; then
  VERSION="${{ github.event.release.tag_name }}"
  VERSION="${VERSION#v}"
  TAG_ARGS+=(-t "${DEST_IMAGE}:${VERSION}")
fi
```

This ensures that:
- Users can pin to specific versions for stability.
- The `latest` tag always points to the most recent release.
- Manual dispatches update only the `latest` tag.

**Sources:** [.github/workflows/push-to-ghcr.yml:59-64]()

---

## Image Access Patterns

### User-Facing Commands

The dual registry system provides region-optimized access for various deployment scenarios including Docker Compose and Kubernetes.

#### Global Users (GHCR)

```yaml
# Example from website/docs/en/examples/index.md:31
services:
  aio-sandbox:
    image: ghcr.io/agent-infra/sandbox:latest
    ports:
      - "8080:8080"
```

**Sources:** [website/docs/en/examples/index.md:30-33](), [website/docs/en/examples/index.md:60-60]()

#### China Users (Volcengine)

Users in China should use the Volcengine Beijing registry to avoid network latency:
`enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest`

**Sources:** [.github/workflows/push-to-ghcr.yml:43-43]()

---

## Workflow Configuration

### Environment Variables

The workflow uses the following environment variables:

| Variable | Scope | Value | Purpose |
|----------|-------|-------|---------|
| `REGISTRY` | Workflow env | `ghcr.io` | Target registry domain [.github/workflows/push-to-ghcr.yml:9]() |
| `IMAGE_NAME` | Workflow env | `${{ github.repository }}` | Resolves to `agent-infra/sandbox` [.github/workflows/push-to-ghcr.yml:10]() |
| `SOURCE_TAG` | Step output | `latest` or version number | Tag to pull from source [.github/workflows/push-to-ghcr.yml:44-47]() |
| `DEST_IMAGE` | Shell variable | `ghcr.io/agent-infra/sandbox` | Full target image name [.github/workflows/push-to-ghcr.yml:57]() |

**Sources:** [.github/workflows/push-to-ghcr.yml:8-57]()

### Permissions

The workflow requires specific GitHub token permissions to interact with the packages registry:

```yaml
# From .github/workflows/push-to-ghcr.yml:15-19
permissions:
  contents: read
  packages: write
  attestations: write
  id-token: write
```

These permissions enable:
- Reading the repository for workflow files.
- Authenticating to and pushing images to GHCR.
- Creating build attestations for security verification.

**Sources:** [.github/workflows/push-to-ghcr.yml:15-19]()

---

## Mirror Process Details

### Multi-Architecture Support

The workflow uses `docker buildx imagetools create` rather than traditional `docker tag` and `docker push` to preserve multi-architecture manifests:

```bash
# From .github/workflows/push-to-ghcr.yml:66
docker buildx imagetools create "${TAG_ARGS[@]}" "${SOURCE_IMAGE}"
```

This command:
- Copies the entire manifest list (e.g., amd64, arm64).
- Preserves layer sharing across architectures.
- Applies multiple tags atomically without rebuilding.

**Sources:** [.github/workflows/push-to-ghcr.yml:50-67]()

### Manual Deployment Process

Administrators can manually trigger the mirroring workflow through the GitHub Actions UI using `workflow_dispatch`. This is useful for refreshing the `latest` tag without a formal release.

**Sources:** [.github/workflows/push-to-ghcr.yml:4-4]()

---

# Page: Custom Image Creation

# Custom Image Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.gitkeep](docker/.gitkeep)
- [website/docs/en/_nav.json](website/docs/en/_nav.json)
- [website/docs/en/blog/announcing-0.mdx](website/docs/en/blog/announcing-0.mdx)
- [website/docs/en/blog/index.mdx](website/docs/en/blog/index.mdx)
- [website/docs/public/images/blog/announcing-0/0.png](website/docs/public/images/blog/announcing-0/0.png)
- [website/docs/public/images/blog/announcing-0/1.png](website/docs/public/images/blog/announcing-0/1.png)
- [website/docs/public/images/blog/announcing-0/10.png](website/docs/public/images/blog/announcing-0/10.png)
- [website/docs/public/images/blog/announcing-0/11.png](website/docs/public/images/blog/announcing-0/11.png)
- [website/docs/public/images/blog/announcing-0/12.png](website/docs/public/images/blog/announcing-0/12.png)
- [website/docs/public/images/blog/announcing-0/13.png](website/docs/public/images/blog/announcing-0/13.png)
- [website/docs/public/images/blog/announcing-0/14.png](website/docs/public/images/blog/announcing-0/14.png)
- [website/docs/zh/blog/announcing-0.mdx](website/docs/zh/blog/announcing-0.mdx)

</details>



This document explains how to create custom Docker images based on the AIO Sandbox to add domain-specific tools, dependencies, and services. For information about deploying pre-built images, see [7.1 Docker Deployment](). For configuring cloud-based sandbox instances, see [7.4 Volcengine VEFAAS Provider]().

## Purpose and Scope

AIO Sandbox provides a base image with browser, shell, file operations, code execution, and development tools. However, different AI agents and use cases require specialized dependencies and services. This page covers:

- The convention-based architecture that enables image customization.
- How to extend the base image with additional packages and tools.
- How to add custom services with automatic process management and routing.
- How to remove unwanted components to reduce image size.
- Deployment and testing strategies for custom images.

## Why Create Custom Images

The standard AIO Sandbox image includes general-purpose tools, but specific agent workflows often require specialized stacks. Custom images allow you to pre-install these dependencies, reducing agent startup time and ensuring consistent environments across deployments.

| Use Case | Required Additions | Example Packages |
|----------|-------------------|------------------|
| **Data Science Agents** | Statistical libraries, visualization tools | `scipy`, `matplotlib`, `pandas` |
| **Computer Vision Agents** | Image processing libraries, ML frameworks | `opencv-python`, `torch`, `pillow` |
| **Document Processing** | PDF/Office manipulation, OCR | `poppler-utils`, `tesseract-ocr` |
| **Web Development** | Additional language runtimes, databases | `postgresql-client`, `redis-tools` |

**Sources:** [website/docs/en/blog/announcing-0.mdx:29-32](), [website/docs/en/blog/announcing-0.mdx:115-121]()

## Convention-Based Architecture

AIO Sandbox automatically discovers and loads services using a convention-based directory structure. This enables customization without modifying core system files. At container startup, `supervisord` scans `/opt/gem/supervisord/*.conf` for process definitions, and `nginx` includes all configurations from `/opt/gem/nginx/*.conf` for HTTP routing.

### Service Discovery and Port Mapping

The following diagram shows how the convention-based directories map to actual services running in the container, with port numbers from the environment configuration:

**Diagram: Convention-Based Service Discovery**
```mermaid
graph TB
    subgraph ContainerStartup["Container Startup Process"]
        Init["supervisord<br/>/etc/supervisord.conf"]
        NginxMain["nginx<br/>/etc/nginx/nginx.conf"]
    end
    
    subgraph ConventionDirs["Convention Directories"]
        SupervisordConf["/opt/gem/supervisord/<br/>*.conf"]
        NginxConf["/opt/gem/nginx/<br/>*.conf"]
    end
    
    Init -->|"includes"| SupervisordConf
    NginxMain -->|"includes"| NginxConf
    
    subgraph BuiltInServices["Built-in Service Configurations"]
        direction TB
        CodeServerSup["supervisord.code_server.conf<br/>→ CODE_SERVER_PORT: 8200"]
        JupyterSup["supervisord.jupyter.conf<br/>→ JUPYTER_LAB_PORT: 8888"]
        MCPHubSup["supervisord.mcp_hub.conf<br/>→ MCP_HUB_PORT: 8079"]
        SandboxSrvSup["supervisord.sandbox_srv.conf<br/>→ SANDBOX_SRV_PORT: 8091"]
        
        CodeServerNginx["code_server.conf<br/>location /code-server/"]
        JupyterNginx["jupyter.conf<br/>location /jupyter/"]
        MCPHubNginx["mcp_hub.conf<br/>location /mcp"]
        SandboxSrvNginx["sandbox_srv.conf<br/>location /v1/*"]
    end
    
    SupervisordConf -.->|"loads"| CodeServerSup
    SupervisordConf -.->|"loads"| JupyterSup
    SupervisordConf -.->|"loads"| MCPHubSup
    SupervisordConf -.->|"loads"| SandboxSrvSup
    
    NginxConf -.->|"includes"| CodeServerNginx
    NginxConf -.->|"includes"| JupyterNginx
    NginxConf -.->|"includes"| MCPHubNginx
    NginxConf -.->|"includes"| SandboxSrvNginx
    
    subgraph CustomExtension["Custom Image Extension"]
        direction LR
        CustomSupConf["COPY custom.conf<br/>/opt/gem/supervisord/<br/>→ PORT: 8300"]
        CustomNginxConf["COPY custom.nginx.conf<br/>/opt/gem/nginx/<br/>location /custom/"]
    end
    
    CustomSupConf -->|"auto-loaded"| SupervisordConf
    CustomNginxConf -->|"auto-included"| NginxConf
```

**Sources:** [website/docs/en/blog/announcing-0.mdx:115-121](), [website/docs/en/blog/announcing-0.mdx:44-46]()

### Directory Structure and Installation Paths

| Path | Purpose | File Format | Installation Method |
|------|---------|-------------|-------------------|
| `/opt/gem/supervisord/*.conf` | Service process definitions | Supervisord INI format | `COPY` in Dockerfile |
| `/opt/gem/nginx/*.conf` | HTTP routing configurations | Nginx location blocks | `COPY` in Dockerfile |
| `/usr/bin/*` | System-level binaries | Executable binaries | `apt-get install` |
| `/usr/local/bin/*` | Python CLI executables | Python scripts | `pip install` |
| `/usr/local/lib/node_modules/` | Global npm packages | Node.js modules | `npm install -g` |

### Environment Variables for Port Configuration

Services use environment variables for port allocation. Custom services should use unused ports (e.g., 8300+) and be added to the `WAIT_PORTS` list to ensure proper startup sequencing.

| Environment Variable | Default Port | Service |
|---------------------|--------------|---------|
| `PUBLIC_PORT` | 8080 | Main nginx entry point |
| `CODE_SERVER_PORT` | 8200 | VSCode Server |
| `JUPYTER_LAB_PORT` | 8888 | Jupyter Lab |
| `MCP_HUB_PORT` | 8079 | MCP Hub aggregator |
| `SANDBOX_SRV_PORT` | 8091 | Main sandbox API service |
| `BROWSER_REMOTE_DEBUGGING_PORT` | 9222 | Chrome CDP endpoint |
| `VNC_SERVER_PORT` | 5900 | VNC server for GUI access |

**Sources:** [website/docs/en/blog/announcing-0.mdx:63-69](), [website/docs/zh/blog/announcing-0.mdx:63-69]()

## Building Custom Images

### Base Dockerfile Structure

The image building process follows a layered approach, starting from the `ghcr.io/agent-infra/sandbox` base.

**Diagram: Customization Layers**
```mermaid
graph LR
    BaseImage["Base Image<br/>ghcr.io/agent-infra/sandbox"]
    
    subgraph "Customization Layers"
        SystemDeps["System Dependencies<br/>apt-get install"]
        PythonPkgs["Python Packages<br/>pip install"]
        NodePkgs["Node.js Packages<br/>npm install -g"]
        CustomServices["Custom Services<br/>supervisord + nginx configs"]
        ServiceRemoval["Service Removal<br/>rm -rf configs"]
    end
    
    BaseImage --> SystemDeps
    SystemDeps --> PythonPkgs
    PythonPkgs --> NodePkgs
    NodePkgs --> CustomServices
    CustomServices --> ServiceRemoval
    
    ServiceRemoval --> FinalImage["Custom Sandbox Image"]
```

### Adding Custom Services

Custom services require two configuration files to integrate with the AIO Sandbox's infrastructure.

#### 1. Supervisord Configuration
Create `custom_service.supervisord.conf` for process management:

```ini
[program:custom_service]
command=/usr/local/bin/python3 /opt/custom_service/server.py
directory=/opt/custom_service
autostart=true
autorestart=true
stderr_logfile=/var/log/custom_service.err.log
stdout_logfile=/var/log/custom_service.out.log
environment=PORT="8300",HOME="/home/gem",WORKSPACE="/home/gem"
```

#### 2. Nginx Routing Configuration
Create `custom_service.nginx.conf` for HTTP routing:

```nginx
location /custom_service/ {
    proxy_pass http://127.0.0.1:8300/;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
}
```

**Sources:** [website/docs/en/blog/announcing-0.mdx:115-121](), [website/docs/zh/blog/announcing-0.mdx:115-121]()

## Removing Built-in Services

To reduce resource usage or image size, remove unwanted services by deleting their configuration files from the convention directories.

### Compile-Time Removal (Dockerfile)

```dockerfile
# Remove Code Server (VSCode) to reduce image size
RUN rm -f /opt/gem/supervisord/supervisord.code_server.conf && \
    rm -f /opt/gem/nginx/code_server.conf

# Remove Jupyter Lab if not needed
RUN rm -f /opt/gem/supervisord/supervisord.jupyter.conf && \
    rm -f /opt/gem/nginx/jupyter.conf
```

### Runtime Disabling (Environment Variables)

Alternatively, disable services at runtime using environment variables:

| Variable | Effect |
|----------|--------|
| `DISABLE_JUPYTER` | Prevents Jupyter Lab from starting |
| `DISABLE_CODE_SERVER` | Prevents Code Server from starting |

**Sources:** [website/docs/en/blog/announcing-0.mdx:65-67](), [website/docs/zh/blog/announcing-0.mdx:65-67]()

## Summary

Custom AIO Sandbox images enable domain-specific optimization by baking tools and private services into the environment. The convention-based architecture using `/opt/gem/supervisord/` and `/opt/gem/nginx/` ensures that these extensions are automatically managed by the system's lifecycle and routing layers.

For local execution of custom images, use:
```bash
docker run --security-opt seccomp=unconfined --rm -it -p 8080:8080 your-custom-image:latest
```

**Sources:** [website/docs/en/blog/announcing-0.mdx:100-107](), [website/docs/zh/blog/announcing-0.mdx:100-107]()

---

# Page: Documentation Website

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-lock.yaml](pnpm-lock.yaml)
- [website/docs/en/api/index.tsx](website/docs/en/api/index.tsx)
- [website/docs/zh/api/index.tsx](website/docs/zh/api/index.tsx)
- [website/i18n.json](website/i18n.json)
- [website/package.json](website/package.json)
- [website/rspress.config.ts](website/rspress.config.ts)
- [website/theme/index.tsx](website/theme/index.tsx)

</details>



The AIO Sandbox documentation website is a static site built with Rspress v2.0.0-beta.35, accessible at https://sandbox.agent-infra.com. The system combines markdown-based content with React components to deliver both prose documentation and an interactive OpenAPI reference powered by Scalar.

**Sources:** [website/rspress.config.ts:18-149](), [website/package.json:1-34]()

## Architecture Overview

The documentation system consists of four primary subsystems documented in the following pages:

- **[Website Architecture](#8.1)**: Rspress configuration, plugin ecosystem, and build pipeline.
- **[API Reference UI](#8.2)**: Scalar API Reference React integration for interactive OpenAPI documentation.
- **[Content Processing Pipeline](#8.3)**: Markdown-to-React transformation with Shiki syntax highlighting and transformers.
- **[Internationalization](#8.4)**: Multi-language support system for English and Chinese locales.

## Core Technology Stack

The documentation website is built on the following foundation:

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| Static Site Generator | Rspress | 2.0.0-beta.35 | Markdown-to-static-site transformation |
| Build System | Rsbuild | via Rspress | Build orchestration and bundling |
| UI Framework | React | 19.2.14 | Component rendering |
| API Documentation | Scalar API Reference | 0.8.6 | Interactive OpenAPI viewer |
| Syntax Highlighting | Shiki | via Rspress | Code block highlighting |

**Sources:** [website/package.json:13-33](), [pnpm-lock.yaml:45-98]()

## System Component Diagram

**Diagram: Documentation Website Build and Runtime Architecture**

```mermaid
graph TB
    subgraph "Source_Files"
        MD_EN["docs/en/*.md"]
        MD_ZH["docs/zh/*.md"]
        API_COMP["docs/en/api/index.tsx<br/>docs/zh/api/index.tsx"]
        RSPRESS_CFG["rspress.config.ts"]
        I18N_JSON["i18n.json"]
        PUBLIC["public/index.html<br/>public/aio-icon.png"]
    end
    
    subgraph "Build_Pipeline"
        RSPRESS["@rspress/core<br/>defineConfig()"]
        SHIKI["Shiki<br/>syntax highlighting"]
        TRANSFORMERS["@shikijs/transformers<br/>code annotations"]
        RSBUILD["Rsbuild<br/>asset bundling"]
        PLUGINS["Plugins:<br/>pluginTwoslash()<br/>pluginSitemap()<br/>pluginLlms()<br/>pluginSass()<br/>pluginGoogleAnalytics()"]
    end
    
    subgraph "Runtime_Components"
        THEME["@rspress/theme-default"]
        SCALAR["ApiReferenceReact<br/>from @scalar/api-reference-react"]
        OPENAPI_SPEC["/v1/openapi.json<br/>from sandbox container"]
        USE_DARK["useDark() hook"]
        USE_I18N["useI18n() hook"]
    end
    
    subgraph "Output"
        DOC_BUILD["doc_build/<br/>static HTML/CSS/JS"]
        SITEMAP["sitemap.xml"]
    end
    
    MD_EN --> RSPRESS
    MD_ZH --> RSPRESS
    API_COMP --> RSPRESS
    RSPRESS_CFG --> RSPRESS
    I18N_JSON --> RSPRESS
    PUBLIC --> RSPRESS
    
    RSPRESS --> SHIKI
    SHIKI --> TRANSFORMERS
    TRANSFORMERS --> RSBUILD
    RSPRESS --> PLUGINS
    PLUGINS --> RSBUILD
    
    RSBUILD --> DOC_BUILD
    PLUGINS --> SITEMAP
    
    DOC_BUILD --> THEME
    DOC_BUILD --> SCALAR
    SCALAR -. "fetches" .-> OPENAPI_SPEC
    THEME --> USE_DARK
    THEME --> USE_I18N
```

**Sources:** [website/rspress.config.ts:20-83](), [website/docs/en/api/index.tsx:5-65](), [website/package.json:13-33]()

## Build Pipeline Flow

**Diagram: Source-to-Deployment Pipeline**

```mermaid
graph LR
    subgraph "Development"
        EDIT["Edit Markdown<br/>docs/en/*.md<br/>docs/zh/*.md"]
        DEV_SERVER["npm run dev<br/>rspress dev"]
        HOT_RELOAD["Hot Module<br/>Replacement"]
    end
    
    subgraph "Build_Process"
        BUILD_CMD["npm run build<br/>rspress build"]
        HIGHLIGHT["Syntax Highlighting<br/>Shiki + transformers"]
        BUNDLE["Asset Bundling<br/>Rsbuild"]
    end
    
    subgraph "Output_Artifacts"
        STATIC_HTML["Static HTML files<br/>doc_build/*.html"]
        STATIC_JS["JavaScript bundles<br/>doc_build/static/js"]
        SITEMAP_XML["SEO sitemap<br/>doc_build/sitemap.xml"]
    end
    
    subgraph "Deployment"
        PREVIEW["npm run preview<br/>rspress preview"]
        HOSTING["Static Hosting<br/>sandbox.agent-infra.com"]
    end
    
    EDIT --> DEV_SERVER
    DEV_SERVER --> HOT_RELOAD
    HOT_RELOAD --> EDIT
    
    EDIT --> BUILD_CMD
    BUILD_CMD --> HIGHLIGHT
    HIGHLIGHT --> BUNDLE
    
    BUNDLE --> STATIC_HTML
    BUNDLE --> STATIC_JS
    BUNDLE --> SITEMAP_XML
    
    STATIC_HTML --> PREVIEW
    PREVIEW --> HOSTING
```

**Sources:** [website/package.json:5-12](), [website/rspress.config.ts:18-64]()

## Directory Structure

The documentation source files follow a hierarchical structure with locale-specific branches:

```
website/
├── docs/
│   ├── en/                      # English documentation
│   │   ├── api/
│   │   │   ├── index.tsx        # Scalar API Reference component
│   │   │   └── index.scss       # Custom styling
│   │   └── index.md             # Homepage
│   └── zh/                      # Chinese documentation
│       ├── api/
│       │   └── index.tsx        # Reuses EN component
│       └── index.md
├── theme/
│   ├── index.tsx                # Theme customization & LLM buttons
│   └── components/
│       └── HomeLayout.tsx       # Custom homepage layout
├── rspress.config.ts            # Main configuration
├── package.json                 # Dependencies
├── i18n.json                    # Shared translations
└── doc_build/                   # Build output (generated)
```

**Sources:** [website/rspress.config.ts:21-31](), [website/docs/en/api/index.tsx:1-65](), [website/theme/index.tsx:1-45]()

## Key Configuration File

The `rspress.config.ts` file controls all aspects of the documentation system:

**Diagram: Configuration Structure**

```mermaid
graph TB
    subgraph "rspress_config_ts"
        DEFINE["defineConfig()"]
        
        subgraph "Basic_Settings"
            ROOT["root: docs"]
            LANG["lang: 'en'"]
            TITLE["title: 'AIO Sandbox'"]
            OUT["outDir: 'doc_build'"]
        end
        
        subgraph "Markdown_Config"
            SHIKI["shiki: { transformers, langAlias }"]
        end
        
        subgraph "Plugins_Array"
            P_TWOSLASH["pluginTwoslash()"]
            P_SITEMAP["pluginSitemap()"]
            P_LLMS["pluginLlms()"]
        end
        
        subgraph "Builder_Config"
            P_SASS["pluginSass()"]
            P_GA["pluginGoogleAnalytics()"]
            P_OG["pluginOpenGraph()"]
        end
        
        subgraph "Locales_Array"
            LOC_EN["en: English"]
            LOC_ZH["zh: 简体中文"]
        end
    end
    
    DEFINE --> Basic_Settings
    DEFINE --> Markdown_Config
    DEFINE --> Plugins_Array
    DEFINE --> Builder_Config
    DEFINE --> Locales_Array
```

**Sources:** [website/rspress.config.ts:20-149]()

### Core Configuration Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `root` | `path.join(__dirname, 'docs')` | Source directory for markdown files [website/rspress.config.ts:21]() |
| `outDir` | `'doc_build'` | Build output directory [website/rspress.config.ts:64]() |
| `themeDir` | `path.join(__dirname, 'theme')` | Custom theme components directory [website/rspress.config.ts:31]() |
| `markdown.shiki` | `transformers: [...]` | Code block highlighting logic [website/rspress.config.ts:36-50]() |
| `locales` | `en`, `zh` | Multi-language support configuration [website/rspress.config.ts:84-97]() |

**Sources:** [website/rspress.config.ts:21-97]()

## NPM Scripts

The documentation build and development workflow is managed through npm scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `rspress dev` | Start development server with hot reload [website/package.json:8]() |
| `build` | `rspress build` | Generate production-ready static site to `doc_build/` [website/package.json:6]() |
| `preview` | `rspress preview` | Preview production build locally [website/package.json:10]() |
| `format` | `prettier --write .` | Format all files with Prettier [website/package.json:9]() |
| `check` | `biome check --write` | Lint and auto-fix code with Biome [website/package.json:7]() |

**Sources:** [website/package.json:5-12]()

## Plugin System

The documentation website extends Rspress functionality through integrated plugins:

**Diagram: Plugin Architecture**

```mermaid
graph TB
    subgraph "Rspress_Plugins"
        P_TWOSLASH["pluginTwoslash()"]
        P_SITEMAP["pluginSitemap()"]
        P_LLMS["pluginLlms()"]
    end
    
    subgraph "Rsbuild_Plugins"
        P_SASS["pluginSass()"]
        P_GA["pluginGoogleAnalytics()"]
        P_OG["pluginOpenGraph()"]
        P_SVGR["pluginSvgr()"]
    end
    
    subgraph "Core_System"
        RSPRESS["defineConfig()"]
        BUILDER["builderConfig"]
    end
    
    P_TWOSLASH --> RSPRESS
    P_SITEMAP --> RSPRESS
    P_LLMS --> RSPRESS
    
    P_SASS --> BUILDER
    P_GA --> BUILDER
    P_OG --> BUILDER
    P_SVGR --> BUILDER
    
    BUILDER --> RSPRESS
```

**Sources:** [website/rspress.config.ts:55-82](), [website/package.json:21-32]()

## Subsystem Details

For detailed technical information on specific subsystems, refer to the following pages:

- **[Website Architecture](#8.1)**: Deep dive into Rspress configuration, custom theme layouts in `website/theme/index.tsx`, and build pipeline implementation.
- **[API Reference UI](#8.2)**: Technical details of the `ApiReferenceReact` integration in `website/docs/en/api/index.tsx`, including Scalar configuration and OpenAPI spec consumption.
- **[Content Processing Pipeline](#8.3)**: In-depth explanation of markdown processing with Shiki syntax highlighting, transformers (diff, highlight, focus), and language aliasing defined in `rspress.config.ts`.
- **[Internationalization](#8.4)**: Complete documentation of the i18n system supporting English and Chinese, including `i18n.json` mappings and locale-specific metadata.

**Sources:** [website/rspress.config.ts:1-149](), [website/docs/en/api/index.tsx:1-65](), [website/i18n.json:1-54]()

---

# Page: Website Architecture

# Website Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-lock.yaml](pnpm-lock.yaml)
- [website/docs/en/api/index.tsx](website/docs/en/api/index.tsx)
- [website/docs/zh/api/index.tsx](website/docs/zh/api/index.tsx)
- [website/i18n.json](website/i18n.json)
- [website/package.json](website/package.json)
- [website/rspress.config.ts](website/rspress.config.ts)
- [website/theme/index.tsx](website/theme/index.tsx)

</details>



## Purpose and Scope

This document describes the technical architecture of the AIO Sandbox documentation website built with Rspress. It covers the core framework configuration, plugin ecosystem, content processing pipeline, and API reference integration. The website serves as the central documentation hub for the AIO Sandbox project, providing both manual guides and automated API references.

---

## Technology Stack Overview

The documentation website is built on **Rspress 2.0.0-beta.35**, a static site generator based on Rsbuild and Rspack. The stack provides markdown-based documentation with TypeScript support, syntax highlighting, and interactive API references.

Title: Website Technology Stack
```mermaid
graph TB
    subgraph "Core Framework"
        Rspress["@rspress/core<br/>v2.0.0-beta.35"]
        RspressRuntime["@rspress/runtime"]
        RspressShared["@rspress/shared"]
    end
    
    subgraph "Build System"
        Rsbuild["@rsbuild/core<br/>v1.5.17"]
        Rspack["@rspack/core"]
    end
    
    subgraph "Content Processing"
        MdxRs["@rspress/mdx-rs"]
        Shiki["Shiki<br/>Syntax Highlighting"]
        ShikiTransformers["@shikijs/transformers<br/>v3.13.0"]
    end
    
    subgraph "UI Components"
        ThemeDefault["@rspress/theme-default<br/>v2.0.0-beta.35"]
        ScalarReact["@scalar/api-reference-react<br/>v0.8.6"]
        React["React 19.x"]
    end
    
    Rspress --> Rsbuild
    Rsbuild --> Rspack
    
    Rspress --> MdxRs
    Rspress --> Shiki
    Shiki --> ShikiTransformers
    
    Rspress --> ThemeDefault
    Rspress --> RspressRuntime
    ThemeDefault --> React
    ScalarReact --> React
```

**Sources:** [website/package.json:13-18](), [website/package.json:20-32](), [pnpm-lock.yaml:47-92]()

| Package Category | Key Dependencies | Version |
|-----------------|------------------|---------|
| Core Framework | `@rspress/core` | 2.0.0-beta.35 |
| UI Components | `@rspress/theme-default`, React | 2.0.0-beta.35, 19.x |
| API Reference | `@scalar/api-reference-react` | 0.8.6 |
| Syntax Highlighting | `@shikijs/transformers` | 3.13.0 |

---

## Configuration Architecture

The website configuration is defined in `website/rspress.config.ts` using the `defineConfig` function from `@rspress/core`.

Title: Configuration Logic Flow
```mermaid
graph LR
    subgraph "rspress.config.ts"
        DefineConfig["defineConfig()"]
        
        subgraph "Core Config"
            Root["root: docs/"]
            Lang["lang: 'en'"]
            Title["title: 'AIO Sandbox'"]
            OutDir["outDir: 'doc_build'"]
        end
        
        subgraph "Markdown Config"
            ShikiConfig["markdown.shiki"]
            LangAlias["langAlias"]
            Transformers["transformers[]"]
        end
        
        subgraph "Plugin Config"
            PluginArray["plugins[]"]
            PluginTwoslash["pluginTwoslash()"]
            PluginSitemap["pluginSitemap()"]
            PluginLlms["pluginLlms()"]
            PluginFont["pluginFontOpenSans()"]
        end
        
        subgraph "Builder Config"
            BuilderConfig["builderConfig"]
            BuilderPlugins["plugins[]"]
            PluginSass["pluginSass()"]
            PluginGA["pluginGoogleAnalytics()"]
        end
        
        subgraph "Theme Config"
            ThemeConfig["themeConfig"]
            SocialLinks["socialLinks[]"]
            Footer["footer"]
        end
    end
    
    DefineConfig --> Root
    DefineConfig --> ShikiConfig
    DefineConfig --> PluginArray
    DefineConfig --> BuilderConfig
    DefineConfig --> ThemeConfig
    
    ShikiConfig --> LangAlias
    ShikiConfig --> Transformers
    
    PluginArray --> PluginTwoslash
    PluginArray --> PluginSitemap
    PluginArray --> PluginLlms
    
    BuilderConfig --> BuilderPlugins
    BuilderPlugins --> PluginSass
    BuilderPlugins --> PluginGA
```

**Sources:** [website/rspress.config.ts:20-149]()

### Core Configuration Properties

The root configuration object contains essential site metadata and build settings:

| Property | Value | Purpose |
|----------|-------|---------|
| `root` | `path.join(__dirname, 'docs')` | Source directory for markdown files [website/rspress.config.ts:21]() |
| `lang` | `'en'` | Default language [website/rspress.config.ts:22]() |
| `title` | `'AIO Sandbox'` | Site title [website/rspress.config.ts:23]() |
| `outDir` | `'doc_build'` | Build output directory [website/rspress.config.ts:64]() |
| `base` | `process.env.BASE_URL ?? '/'` | Base URL path [website/rspress.config.ts:63]() |

---

## Plugin System

The documentation site utilizes two layers of plugins: Rspress plugins for content and Rsbuild plugins for the build pipeline.

### Rspress-Level Plugins

These plugins extend the documentation functionality directly.

| Plugin | Package | Purpose |
|--------|---------|---------|
| `pluginTwoslash()` | `@rspress/plugin-twoslash` | Enables TypeScript code hover with type information [website/rspress.config.ts:56]() |
| `pluginFontOpenSans()` | `rspress-plugin-font-open-sans` | Optimizes Open Sans font loading [website/rspress.config.ts:57]() |
| `pluginSitemap()` | `@rspress/plugin-sitemap` | Generates XML sitemap for SEO [website/rspress.config.ts:58-60]() |
| `pluginLlms()` | `@rspress/plugin-llms` | Generates LLM-friendly content formats [website/rspress.config.ts:61]() |

### Rsbuild-Level Plugins

Configured within `builderConfig.plugins`, these handle asset processing and analytics.

| Plugin | Configuration | Purpose |
|--------|--------------|---------|
| `pluginSass()` | N/A | Enables SASS/SCSS compilation [website/rspress.config.ts:70]() |
| `pluginSvgr()` | `{ exportType: 'default' }` | Allows importing SVGs as React components [website/rspress.config.ts:71]() |
| `pluginGoogleAnalytics()` | `{ id: 'G-VDPJE6PYSN' }` | Injects GA4 tracking script [website/rspress.config.ts:72]() |
| `pluginOpenGraph()` | Meta metadata | Generates OG and Twitter card tags [website/rspress.config.ts:73-81]() |

---

## Markdown Processing

The `markdown` configuration object defines how Rspress handles source content, specifically syntax highlighting via Shiki.

### Language Aliases
The configuration maps common names to Shiki-supported identifiers to ensure correct highlighting for agent-related code snippets:
- `Bash` / `Shell` -> `shellscript`
- `Dockerfile` -> `docker`
- `Python` -> `python`

**Sources:** [website/rspress.config.ts:37-43]()

### Code Block Transformers
The system uses `@shikijs/transformers` to provide rich code block features:
- `transformerNotationDiff`: Line-level diff markers (`+` / `-`) [website/rspress.config.ts:45]()
- `transformerNotationErrorLevel`: Error/warning highlighting [website/rspress.config.ts:46]()
- `transformerNotationHighlight`: Manual line highlighting [website/rspress.config.ts:47]()
- `transformerNotationFocus`: Dims non-focused lines [website/rspress.config.ts:48]()

---

## API Reference Integration

The API reference is implemented as a custom React page using `@scalar/api-reference-react`.

Title: API Page Component Relationship
```mermaid
graph TD
    subgraph "File: website/docs/en/api/index.tsx"
        APIPage["APIPage Component"]
        ScalarComp["ApiReferenceReact"]
        Runtime["@rspress/core/runtime"]
    end

    subgraph "External Entities"
        OpenAPI["/v1/openapi.json"]
        Sandbox["Sandbox API Server"]
    end

    APIPage -->|uses| Runtime
    APIPage -->|renders| ScalarComp
    ScalarComp -->|fetches| OpenAPI
    ScalarComp -->|points to| Sandbox
```

**Sources:** [website/docs/en/api/index.tsx:12-65]()

### Implementation Details
The `APIPage` component leverages Rspress runtime hooks `useDark` and `useI18n` to synchronize the UI state.

- **Theme Sync**: The `darkMode` property in Scalar is bound to Rspress's `dark` state via `useDark()`. [website/docs/en/api/index.tsx:13-51]()
- **Data Source**: It points to `/v1/openapi.json` for the specification and assumes a base server at `http://127.0.0.1:8080`. [website/docs/en/api/index.tsx:48-49]()
- **Customization**: Buttons for downloading, client generation, and testing are hidden to maintain a clean documentation focus. [website/docs/en/api/index.tsx:52-56]()
- **Multi-language Support**: The Chinese version of the API page reuses the implementation from the English version. [website/docs/zh/api/index.tsx:5-7]()

---

## Custom Theme & UI

The site uses a custom theme directory located at `website/theme`.

### Home Layout & Footer
The `HomeFooter` component uses the `useI18n` hook to display a localized message defined in `website/i18n.json` under the `footerMessage` key.

**Sources:** [website/theme/index.tsx:11-26](), [website/i18n.json:50-54]()

### MDX Component Customization
The `getCustomMDXComponent` function wraps the standard `h1` element to inject LLM-related UI components from `@rspress/plugin-llms/runtime`, such as the `LlmsContainer`, `LlmsCopyButton`, and `LlmsViewOptions`.

**Sources:** [website/theme/index.tsx:28-45]()

---

## Build and Lifecycle

The website is managed via `pnpm` (as indicated by the lockfile) and defined in `website/package.json`.

| Script | Command | Description |
|--------|---------|-------------|
| `dev` | `rspress dev` | Starts development server [website/package.json:8]() |
| `build` | `rspress build` | Compiles static site to `doc_build` [website/package.json:6]() |
| `preview` | `rspress preview` | Previews the production build [website/package.json:10]() |
| `deploy` | `npm run build && npm run preview` | Sequential build and preview [website/package.json:11]() |
| `check` | `biome check --write` | Lints and formats code using Biome [website/package.json:7]() |

**Sources:** [website/package.json:5-12](), [website/rspress.config.ts:64](), [pnpm-lock.yaml:45-61]()

---

# Page: API Reference UI

# API Reference UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-lock.yaml](pnpm-lock.yaml)
- [sdk/js/src/Client.ts](sdk/js/src/Client.ts)
- [sdk/js/src/api/resources/index.ts](sdk/js/src/api/resources/index.ts)
- [sdk/js/src/api/types/index.ts](sdk/js/src/api/types/index.ts)
- [sdk/python/agent_sandbox/__init__.py](sdk/python/agent_sandbox/__init__.py)
- [sdk/python/agent_sandbox/client.py](sdk/python/agent_sandbox/client.py)
- [sdk/python/agent_sandbox/types/__init__.py](sdk/python/agent_sandbox/types/__init__.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [website/docs/en/api/index.tsx](website/docs/en/api/index.tsx)
- [website/docs/public/v1/openapi.json](website/docs/public/v1/openapi.json)
- [website/package.json](website/package.json)

</details>



## Purpose and Scope

The API Reference UI provides an interactive, web-based interface for exploring the AIO Sandbox REST API documentation. This page describes the implementation of the Scalar-based API reference viewer integrated into the documentation website. It details how the React component `APIPage` consumes the OpenAPI specification to provide a live documentation experience, mapping high-level API concepts to the underlying code entities.

**Sources:** [website/docs/en/api/index.tsx:1-66](), [website/package.json:17-17]()

---

## Architecture Overview

The API Reference UI is a React-based component that renders interactive API documentation using the `@scalar/api-reference-react` library. It integrates into the Rspress documentation site while maintaining theme consistency and data synchronization with the sandbox's core OpenAPI definition.

### Component Stack

```mermaid
graph TB
    subgraph "Documentation Site [Rspress]"
        Rspress["@rspress/core"]
        Theme["@rspress/theme-default"]
        Runtime["@rspress/core/runtime"]
    end
    
    subgraph "API Reference Page [website/docs/en/api/index.tsx]"
        APIPage["APIPage Component"]
        Suspense["React Suspense"]
        ScalarReact["ApiReferenceReact<br/>@scalar/api-reference-react"]
    end
    
    subgraph "Data Sources"
        OpenAPISpec["/v1/openapi.json"]
        BaseServer["http://127.0.0.1:8080"]
    end
    
    subgraph "Styling"
        ScalarCSS["@scalar/api-reference-react/style.css"]
        CustomSCSS["index.scss"]
    end
    
    Rspress --> Runtime
    Runtime --> APIPage
    APIPage --> Suspense
    Suspense --> ScalarReact
    ScalarReact --> OpenAPISpec
    ScalarReact --> BaseServer
    ScalarReact --> ScalarCSS
    APIPage --> CustomSCSS
    Theme --> APIPage
```

**Sources:** [website/docs/en/api/index.tsx:5-10](), [website/package.json:14-17](), [website/docs/en/api/index.tsx:48-49]()

---

## Component Implementation

### Main Component Structure

The `APIPage` component is defined with `pageType: 'custom'` in its frontmatter, allowing it to bypass standard Markdown rendering and utilize the full power of the React ecosystem.

```mermaid
graph TB
    subgraph "APIPage Logic [website/docs/en/api/index.tsx]"
        useDark["useDark() Hook"]
        useI18n["useI18n() Hook"]
        
        SuspenseWrapper["Suspense"]
        FallbackUI["Loading Fallback<br/>(Spinner + t('loadingApiReference'))"]
        
        ScalarComp["ApiReferenceReact"]
        
        Config["Configuration Object"]
        ConfigProps["baseServerURL: 'http://127.0.0.1:8080'<br/>url: '/v1/openapi.json'<br/>darkMode: dark<br/>hideTestRequestButton: true<br/>hideModels: true"]
    end
    
    useDark --> ScalarComp
    useI18n --> FallbackUI
    APIPage --> SuspenseWrapper
    SuspenseWrapper --> FallbackUI
    SuspenseWrapper --> ScalarComp
    ScalarComp --> Config
    Config --> ConfigProps
```

**Sources:** [website/docs/en/api/index.tsx:1-3](), [website/docs/en/api/index.tsx:12-63]()

### Key Implementation Details

| Aspect | Implementation | Purpose |
|--------|----------------|---------|
| **Page Type** | `pageType: 'custom'` | Enables full React control and custom layout [website/docs/en/api/index.tsx:1-3]() |
| **Theme Sync** | `key={dark ? 'dark' : 'light'}` | Forces Scalar re-mount on theme toggle to refresh styles [website/docs/en/api/index.tsx:46-46]() |
| **Data Fetching** | `url: '/v1/openapi.json'` | Points to the static OpenAPI spec located in the public directory [website/docs/en/api/index.tsx:49-49]() |
| **Server Target** | `baseServerURL: 'http://127.0.0.1:8080'` | Default local sandbox address for generated code snippets [website/docs/en/api/index.tsx:48-48]() |
| **UI Constraints** | `hideModels: true`, `telemetry: false` | Streamlines UI for agent developers by focusing on endpoints [website/docs/en/api/index.tsx:56-57]() |

**Sources:** [website/docs/en/api/index.tsx:45-60](), [website/docs/public/v1/openapi.json:1-10]()

---

## Data Flow and OpenAPI Integration

The UI serves as a visual representation of the models and endpoints defined in the system. The documentation is driven by the `openapi.json` file, which mirrors the structure of the auto-generated SDKs.

### Natural Language to Code Entity Mapping

The following diagrams map UI concepts seen in the API Reference to the actual code entities and types used in the SDK and backend.

#### Sandbox Context Mapping
```mermaid
graph LR
    subgraph "UI Concept [Scalar Reference]"
        UIMethod["GET /v1/sandbox<br/>(Get Sandbox Context)"]
        UIResponse["SandboxResponse Schema"]
    end

    subgraph "Code Entities [sdk/python/agent_sandbox/]"
        ClientMethod["Sandbox.sandbox.get_context()"]
        ResponseClass["SandboxResponse"]
        DetailClass["SandboxDetail"]
    end

    UIMethod -- "Programmatic Access" --> ClientMethod
    UIMethod -- "Returns" --> ResponseClass
    ResponseClass -- "Contains" --> DetailClass
```

#### Shell Execution Mapping
```mermaid
graph LR
    subgraph "UI Concept [Scalar Reference]"
        UIExec["POST /v1/shell/exec"]
        UIReqBody["ShellExecRequest"]
        UIResBody["Response_ShellCommandResult_"]
    end

    subgraph "Code Entities [sdk/python/agent_sandbox/]"
        ShellClient["Shell.exec_command()"]
        ShellReq["ShellExecRequest"]
        ShellRes["ShellCommandResult"]
    end

    UIExec -- "Implementation" --> ShellClient
    UIReqBody -- "Type Definition" --> ShellReq
    UIResBody -- "Data Model" --> ShellRes
```

**Sources:** [website/docs/public/v1/openapi.json:9-27](), [website/docs/public/v1/openapi.json:69-104](), [sdk/python/agent_sandbox/client.py:105-110](), [sdk/python/agent_sandbox/client.py:113-118](), [sdk/python/agent_sandbox/types/__init__.py:149-153]()

---

## Scalar Configuration

The `ApiReferenceReact` component is configured to provide a clean, documentation-focused experience rather than a "Try It Out" API client, ensuring performance and clarity.

| Setting | Value | Rationale |
|---------|-------|-----------|
| `hideTestRequestButton` | `true` | Prevents confusion with authentication requirements in local vs cloud [website/docs/en/api/index.tsx:52-52]() |
| `hideDownloadButton` | `true` | Keeps users within the documentation context [website/docs/en/api/index.tsx:53-53]() |
| `hideDarkModeToggle` | `true` | Prevents conflicting with Rspress theme toggle [website/docs/en/api/index.tsx:54-54]() |
| `documentDownloadType` | `'json'` | Standardizes on JSON format for documentation export [website/docs/en/api/index.tsx:58-58]() |

**Sources:** [website/docs/en/api/index.tsx:47-59]()

---

## Styling and Animations

The UI includes a custom loading state to bridge the gap while the Scalar bundle is initialized. This is critical for perceived performance as the OpenAPI specification can be large.

### Loading Spinner Flow

```mermaid
graph LR
    Start["React Suspense Trigger"]
    Fallback["Fallback Div<br/>display: flex"]
    Spinner["Spinner Div<br/>borderTop: #3498db"]
    Text["t('loadingApiReference')"]

    Start --> Fallback
    Fallback --> Spinner
    Fallback --> Text
```

The spinner uses a standard CSS keyframe animation defined in the associated SCSS file to provide a smooth rotation effect during the loading phase.

**Sources:** [website/docs/en/api/index.tsx:17-43](), [website/docs/en/api/index.scss:1-11]()

---

## Dependencies

The API Reference UI relies on the following key packages:

- **`@scalar/api-reference-react` (v0.8.6)**: The core documentation engine for rendering OpenAPI specs [website/package.json:17-17]().
- **`@rspress/core`**: Provides the documentation framework and runtime hooks (`useDark`, `useI18n`) [website/package.json:14-14]().
- **`core-js`**: Used for polyfills to ensure compatibility across browsers [website/package.json:18-18]().
- **`pydantic`**: Used in the Python SDK (which mirrors these API types) for data validation [sdk/python/pyproject.toml:29-29]().

**Sources:** [website/package.json:14-18](), [pnpm-lock.yaml:47-61](), [sdk/python/pyproject.toml:27-32]()

---

# Page: Content Processing Pipeline

# Content Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/docs/en/blog/_meta.json](website/docs/en/blog/_meta.json)
- [website/docs/zh/api/index.tsx](website/docs/zh/api/index.tsx)
- [website/docs/zh/blog/_meta.json](website/docs/zh/blog/_meta.json)
- [website/i18n.json](website/i18n.json)
- [website/rspress.config.ts](website/rspress.config.ts)
- [website/theme/components/HomeLayout.scss](website/theme/components/HomeLayout.scss)
- [website/theme/components/HomeLayout.tsx](website/theme/components/HomeLayout.tsx)
- [website/theme/components/icons/arrow.svg](website/theme/components/icons/arrow.svg)
- [website/theme/components/icons/browser.svg](website/theme/components/icons/browser.svg)
- [website/theme/components/icons/feat-agent.svg](website/theme/components/icons/feat-agent.svg)
- [website/theme/index.tsx](website/theme/index.tsx)

</details>



## Purpose and Scope

This document describes the content processing pipeline in the AIO Sandbox documentation website, detailing how Markdown files, MDX components, and custom themes are transformed into rendered HTML pages. The pipeline encompasses Markdown parsing, Shiki-based syntax highlighting with custom transformers, and a localized React-based layout system.

For the overall website architecture and build system, see [Website Architecture](8.1). For the API documentation rendering system, see [API Reference UI](8.2).

---

## System Overview

The content processing pipeline transforms source Markdown files through multiple stages to produce the final documentation website. The pipeline is built on **Rspress** (a Rsbuild-based static site generator) and integrates **Shiki** for syntax highlighting and various transformers for enhanced code presentation.

### Content to Code Entity Mapping

The following diagram bridges the natural language documentation concepts to the specific code entities responsible for processing them.

**Entity Mapping Diagram**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Markdown Content"]
        CodeSnippet["Code Examples"]
        Styles["Visual Theme"]
        i18n["Translations"]
    end

    subgraph "Code Entity Space"
        RspressConfig["rspress.config.ts"]
        I18nJSON["i18n.json"]
        ThemeIndex["theme/index.tsx"]
        HomeLayout["theme/components/HomeLayout.tsx"]
        ShikiTrans["@shikijs/transformers"]
    end

    Doc -.->|Configures| RspressConfig
    CodeSnippet -.->|Processed by| ShikiTrans
    Styles -.->|Implemented in| HomeLayout
    i18n -.->|Stored in| I18nJSON
    RspressConfig -->|Loads| ThemeIndex
    ThemeIndex -->|Uses| HomeLayout
```

**Sources:** [website/rspress.config.ts:1-149](), [website/theme/index.tsx:1-46](), [website/i18n.json:1-54]()

---

## Markdown Configuration

The markdown processing system is configured through the `markdown` section in `rspress.config.ts`. Rspress uses a custom markdown parser that supports extended syntax and integrations.

### Language Aliases

To support various naming conventions in code blocks, language aliases map common identifiers to canonical Shiki language names:

| Alias | Canonical Language |
|-------|-------------------|
| `Bash` | `shellscript` |
| `Shell` | `shellscript` |
| `Dockerfile` | `docker` |
| `Python` | `python` |

**Configuration Location:** [website/rspress.config.ts:37-42]()

### Link Processing

The link resolver is configured with `checkDeadLinks: false` to allow flexibility during development, especially when referencing external resources or dynamically generated API paths.

**Configuration Location:** [website/rspress.config.ts:51-53]()

**Sources:** [website/rspress.config.ts:35-54]()

---

## Shiki Syntax Highlighting Engine

Shiki provides syntax highlighting by tokenizing code blocks using TextMate grammars. The engine runs at build time, generating pre-highlighted HTML with CSS classes for styling.

**Shiki Processing Flow**

```mermaid
graph LR
    subgraph "Input"
        CodeBlock["Code Fence<br/>'```python'"]
    end
    
    subgraph "Shiki Engine"
        Tokenizer["TextMate Tokenizer"]
        Grammar["Language Grammar<br/>python.tmLanguage"]
    end
    
    subgraph "Transformers Pipeline"
        T1["transformerNotationDiff"]
        T2["transformerNotationErrorLevel"]
        T3["transformerNotationHighlight"]
        T4["transformerNotationFocus"]
    end
    
    subgraph "Output"
        HighlightedHTML["Pre-highlighted HTML"]
    end
    
    CodeBlock --> Tokenizer
    Tokenizer --> Grammar
    Grammar --> T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> HighlightedHTML
```

### Supported Languages

The configuration explicitly includes three primary languages for the codebase:
- **`shellscript`**: For CLI examples.
- **`docker`**: For container setup.
- **`python`**: For SDK usage.

**Configuration Location:** [website/rspress.config.ts:43]()

**Sources:** [website/rspress.config.ts:36-50]()

---

## Content Transformers

The pipeline applies four transformers from `@shikijs/transformers` to enhance code block presentation. These transformers process special comment annotations (e.g., `// [!code ++]`) to add visual indicators like diffs or highlights.

### Transformer Functions

| Transformer | Purpose | Annotation Syntax |
|------------|---------|-------------------|
| `transformerNotationDiff` | Show added/removed lines | `// [!code --]` or `// [!code ++]` |
| `transformerNotationErrorLevel` | Indicate errors/warnings | `// [!code error]` or `// [!code warning]` |
| `transformerNotationHighlight` | Emphasize specific lines | `// [!code highlight]` |
| `transformerNotationFocus` | Focus/blur code sections | `// [!code focus]` |

**Imports:** [website/rspress.config.ts:8-13]()
**Implementation:** [website/rspress.config.ts:44-49]()

**Sources:** [website/rspress.config.ts:8-49]()

---

## MDX and Custom Components

The pipeline supports MDX, allowing React components to be embedded in Markdown. This is used extensively for custom layouts and specialized UI elements like the LLM-friendly copy buttons.

### Custom MDX Components

The function `getCustomMDXComponent` wraps standard headers (like `h1`) with additional functionality. For instance, every `h1` is augmented with `LlmsContainer`, `LlmsCopyButton`, and `LlmsViewOptions` to support the "LLM-friendly" documentation feature provided by `@rspress/plugin-llms`.

**Implementation:** [website/theme/index.tsx:28-45]()

### Home Layout Processing

The landing page uses a specialized `HomeLayout` component which renders a simulated code editor (`CodeWindow`) and feature cards. This component uses localized strings from the i18n system. The `CodeWindow` component simulates a code editor UI with syntax-colored lines for `sandbox.py`.

**Home Layout Logic:** [website/theme/components/HomeLayout.tsx:158-211]()
**Code Window Implementation:** [website/theme/components/HomeLayout.tsx:50-132]()

**Sources:** [website/theme/index.tsx:28-45](), [website/theme/components/HomeLayout.tsx:50-132](), [website/rspress.config.ts:5, 61]()

---

## Internationalization (i18n) Pipeline

The site uses a dual-layer i18n approach:
1.  **File-based routing**: Content is separated into `/en/` and `/zh/` directories.
2.  **String-based lookup**: UI elements use `i18n.json` for small UI strings via the `useI18n` hook.

**i18n Data Flow**

```mermaid
graph TD
    subgraph "Storage"
        JSON["i18n.json"]
        Config["rspress.config.ts (locales)"]
    end

    subgraph "Processing"
        useI18n["useI18n() Hook"]
        TFunc["t('key') Function"]
    end

    subgraph "UI Components"
        Footer["HomeFooter"]
        Hero["HomeLayout Hero"]
    end

    JSON -->|Loaded by| useI18n
    Config -->|Defines| useI18n
    useI18n --> TFunc
    TFunc -->|footerMessage| Footer
    TFunc -->|oneLineCommand| Hero
```

### Key Translation Entities
- **`HomeFooter`**: Uses `t('footerMessage')` to display localized copyright info. [website/theme/index.tsx:11-26]()
- **`i18n.json`**: Contains shared strings like `oneLineCommand` for Docker instructions. [website/i18n.json:2-5]()
- **`locales` config**: Defines site titles, descriptions, and search placeholders for English and Chinese. [website/rspress.config.ts:84-143]()

**Sources:** [website/i18n.json:1-54](), [website/rspress.config.ts:84-143](), [website/theme/index.tsx:11-26]()

---

## Build and Compilation

The final stage of the pipeline involves **Rsbuild** compiling assets and generating the static site.

- **Sass Processing**: Custom styles in `HomeLayout.scss` are compiled via `pluginSass`. [website/rspress.config.ts:2, 70]()
- **SVG Transformation**: Icons (e.g., `BrowserIcon`, `TerminalIcon`) are converted to React components using `pluginSvgr`. [website/rspress.config.ts:3, 71]()
- **Static Asset Generation**: The output is placed in `doc_build/` as specified in the configuration. [website/rspress.config.ts:64]()
- **Plugin System**: The pipeline includes plugins for Google Analytics, OpenGraph metadata, and Open Sans fonts. [website/rspress.config.ts:14-16, 72-81]()

**Sources:** [website/rspress.config.ts:63-83](), [website/theme/components/HomeLayout.scss:1-44](), [website/theme/components/HomeLayout.tsx:2-17]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/docs/zh/_nav.json](website/docs/zh/_nav.json)
- [website/docs/zh/api/index.tsx](website/docs/zh/api/index.tsx)
- [website/docs/zh/examples/browser.md](website/docs/zh/examples/browser.md)
- [website/docs/zh/guide/_meta.json](website/docs/zh/guide/_meta.json)
- [website/docs/zh/guide/basic/code-server.md](website/docs/zh/guide/basic/code-server.md)
- [website/i18n.json](website/i18n.json)
- [website/rspress.config.ts](website/rspress.config.ts)
- [website/theme/index.tsx](website/theme/index.tsx)

</details>



This document describes the internationalization (i18n) system used by the AIO Sandbox documentation website, including locale configuration, content translation structure, navigation management, and runtime language switching mechanisms. The i18n system enables the website to serve content in multiple languages with language-specific theme customization and localized Docker registry endpoints.

For information about the overall website architecture and build pipeline, see [8.1 Website Architecture](). For API reference UI implementation details, see [8.2 API Reference UI]().

## Purpose and Scope

The AIO Sandbox documentation website supports English and Chinese locales through the Rspress i18n framework. This system handles:

- **Static Locale Configuration**: Defined in the main build configuration [website/rspress.config.ts:84-97]().
- **Content Organization**: Language-specific directories for Markdown and navigation in `website/docs/en/` and `website/docs/zh/`.
- **Dynamic UI Strings**: Centralized translation keys for theme components [website/i18n.json:1-54]().
- **Localized Navigation**: Independent sidebar and navbar structures per language [website/docs/zh/_nav.json:1-26]().
- **Registry Optimization**: Directing users to geographically appropriate Docker registries (GHCR vs. Volcengine) [website/i18n.json:2-5]().

## Locale Configuration Architecture

The i18n system is configured through a two-tier architecture: site-level metadata and theme-level UI overrides.

### Site-Level Configuration

The `locales` array in `rspress.config.ts` defines available languages and their root metadata:

| Property | English (`en`) | Chinese (`zh`) | Purpose |
|----------|--------------|---------------|---------|
| `lang` | `en` | `zh` | Locale identifier and route prefix [website/rspress.config.ts:86-92]() |
| `label` | `English` | `简体中文` | Language switcher display text [website/rspress.config.ts:87-93]() |
| `title` | `AIO Sandbox` | `AIO Sandbox` | HTML title tag [website/rspress.config.ts:88-94]() |
| `description`| `All-in-One...` | `面向 AI Agents...` | Meta description [website/rspress.config.ts:89-95]() |

Sources: [website/rspress.config.ts:84-97]()

### Theme-Level Configuration

The `themeConfig.locales` section provides localized UI strings for the Rspress theme, such as search placeholders and edit links.

**Theme Config Hierarchy**
```mermaid
graph TD
    subgraph "rspress.config.ts"
        TC["themeConfig.locales"]
        EN_T["EN Theme Config"]
        ZH_T["ZH Theme Config"]
    end

    subgraph "Search UI Strings"
        EN_Search["searchPlaceholderText: 'Search'"]
        ZH_Search["searchPlaceholderText: '搜索'"]
    end

    subgraph "Edit Link Settings"
        EN_Edit["text: '📝 Edit this page...'"]
        ZH_Edit["text: '📝 在 GitHub 上...'"]
    end

    TC --> EN_T
    TC --> ZH_T
    EN_T --> EN_Search
    EN_T --> EN_Edit
    ZH_T --> ZH_Search
    ZH_T --> ZH_Edit
```

Sources: [website/rspress.config.ts:110-142]()

## Content and Navigation Management

Content is managed through mirrored directory structures, while navigation is controlled by locale-specific JSON files.

### Directory Layout

The `docs` directory is partitioned by language code:
- `website/docs/en/`: Primary English documentation.
- `website/docs/zh/`: Chinese translations and localized guides, such as `website/docs/zh/examples/browser.md` [website/docs/zh/examples/browser.md:1-30]() and `website/docs/zh/guide/basic/code-server.md` [website/docs/zh/guide/basic/code-server.md:1-15]().

### Navigation Structure (`_nav.json`)

Each locale maintains its own navigation bar configuration to allow for language-specific links or ordering.

**Chinese Navigation** [website/docs/zh/_nav.json:1-26]():
- Links to `/guide/start/introduction` with label "指南".
- Links to `/api` with label "API".
- Links to `/blog/index` with label "博客".

### Metadata and Sidebar (`_meta.json`)

Sidebars are localized via `_meta.json` files within specific directories. For example, the Chinese guide sidebar defines localized labels for directory-type entries:
- `start` directory labeled as "快速开始" [website/docs/zh/guide/_meta.json:4-5]().
- `basic` directory labeled as "特性" [website/docs/zh/guide/_meta.json:9-10]().

Sources: [website/docs/zh/_nav.json:1-26](), [website/docs/zh/guide/_meta.json:1-13]()

### Shared Page Logic

For complex pages like the API Reference, the Chinese version often imports and re-exports the English implementation to ensure functional parity while maintaining localized routing.

**Example: API Page Re-use** [website/docs/zh/api/index.tsx:5-7]():
```typescript
import { APIPage } from '../../en/api/index';
export default APIPage;
```

## Localized Content Injection

The system uses a centralized `i18n.json` file to store strings that are injected into custom components or theme layouts at runtime.

### The `i18n.json` Schema

This file maps keys to language-specific values [website/i18n.json:1-54]().

| Key | English Value | Chinese Value |
|-----|---------------|---------------|
| `oneLineCommand` | `ghcr.io/agent-infra/sandbox...` | `enterprise-public-cn-beijing.cr.volces.com...` |
| `gettingStarted` | `Getting Started` | `开始` |
| `footerMessage` | `Built with ❤️ for AI Agents...` | `为 AI Agents 打造...` |

Sources: [website/i18n.json:1-54]()

### Runtime Translation Hook

Custom components use the `useI18n` hook from `@rspress/core/runtime` to access these strings.

**Example: Footer Localization** [website/theme/index.tsx:11-26]():
```tsx
export function HomeFooter() {
  const t = useI18n();
  const message = t('footerMessage'); // Resolves based on current locale
  if (!message) return null;
  return (
    <footer className="rp-absolute rp-bottom-0 ...">
      <div className="..." dangerouslySetInnerHTML={{ __html: message }} />
    </footer>
  );
}
```

Sources: [website/theme/index.tsx:3-26]()

## Registry-Specific Documentation

A critical feature of the i18n system is the redirection of Chinese users to domestic Docker registries to avoid latency issues with GHCR.

**Locale-to-Registry Mapping**
```mermaid
graph LR
    User["User Accessing Docs"]
    Locale{"Locale Detection (useI18n)"}
    
    subgraph "English Context (i18n.json)"
        EN_CMD["oneLineCommand: 'en'"]
        GHCR["ghcr.io/agent-infra/sandbox"]
    end
    
    subgraph "Chinese Context (i18n.json)"
        ZH_CMD["oneLineCommand: 'zh'"]
        VOLC["enterprise-public-cn-beijing.cr.volces.com"]
    end

    User --> Locale
    Locale -- "en" --> EN_CMD
    EN_CMD --> GHCR
    Locale -- "zh" --> ZH_CMD
    ZH_CMD --> VOLC
```

This logic is encapsulated in the `oneLineCommand` key within `i18n.json` [website/i18n.json:2-5]().

Sources: [website/i18n.json:2-5]()

## Language Parity and Build Settings

The project configures `languageParity` to manage the relationship between primary and translated content.

- **Parity Status**: Disabled (`enabled: false`) [website/rspress.config.ts:145](). This allows the Chinese documentation to be a subset of the English documentation without triggering build errors for missing translations.
- **Base URL**: Configurable via `process.env.BASE_URL` [website/rspress.config.ts:63]().
- **Default Language**: Set to `en` [website/rspress.config.ts:22]().

Sources: [website/rspress.config.ts:22-148]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/.env.example](evaluation/.env.example)
- [evaluation/.gitignore](evaluation/.gitignore)
- [evaluation/.python-version](evaluation/.python-version)
- [evaluation/README.md](evaluation/README.md)
- [evaluation/README_zh.md](evaluation/README_zh.md)
- [evaluation/agent_loop.py](evaluation/agent_loop.py)
- [evaluation/dataset/README.md](evaluation/dataset/README.md)
- [evaluation/dataset/evaluation_basic.xml](evaluation/dataset/evaluation_basic.xml)
- [evaluation/dataset/evaluation_browser.xml](evaluation/dataset/evaluation_browser.xml)
- [evaluation/dataset/evaluation_browser_advanced.xml](evaluation/dataset/evaluation_browser_advanced.xml)

</details>



The **Evaluation Framework** is a comprehensive testing suite designed to validate the capabilities of MCP (Model Context Protocol) tools and AI agent integration within the AIO Sandbox. Inspired by industry standards like Anthropic's "Writing Tools for Agents" [evaluation/README.md:7-7](), it provides a structured way to measure how effectively agents can utilize the sandbox's shell, file system, browser, and code execution environments to solve complex tasks.

The framework automates the process of task execution, tool calling, and response validation, generating detailed reports to help developers identify regressions or areas for improvement in agent reasoning [evaluation/README.md:95-98]().

### System Overview

The evaluation system bridges the gap between high-level natural language requirements and low-level sandbox operations. It uses a structured XML dataset to define tasks and an agent loop to orchestrate the interaction between an LLM and the MCP servers.

**Natural Language to Code Entity Mapping**

The following table illustrates how natural language tasks are translated into sandbox operations through the evaluation components:

| Natural Language Concept | Code Entity / Symbol | File Reference |
|:---|:---|:---|
| **Task Definition** | `task` (XML element) | [evaluation/dataset/evaluation_basic.xml:7-12]() |
| **Agent Loop** | `BaseAgentLoop` / `AzureOpenAIAgentLoop` | [evaluation/agent_loop.py:63-114]() |
| **Tool Execution** | `mcp_session` (`ClientSession`) | [evaluation/agent_loop.py:85-86]() |
| **Dataset Parsing** | `dataset_parser.py` | [evaluation/README.md:87-87]() |
| **Orchestration** | `main.py` | [evaluation/README.md:85-85]() |

**Evaluation Workflow Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["XML Dataset (evaluation_*.xml)"] --> B["Task Prompt"]
        B --> C["Expected Response/Pattern"]
    end

    subgraph "Evaluation Engine"
        D["main.py (Orchestrator)"] --> E["AzureOpenAIAgentLoop"]
        E --> F["ClientSession (MCP)"]
    end

    subgraph "Code Entity Space (Sandbox)"
        F --> G["MCP Hub / Server"]
        G --> H["execute_bash"]
        G --> I["execute_code"]
        G --> J["browser_element_click"]
    end

    E -- "Validates Output" --> C
    E -- "Generates Report" --> K["result/YYYYMMDD/*.md"]
```
Sources: [evaluation/README.md:83-98](), [evaluation/agent_loop.py:63-106](), [evaluation/dataset/evaluation_basic.xml:1-12]()

---

### Core Components

The framework consists of three primary layers: the dataset, the agent loop, and the orchestration logic.

#### 1. Evaluation Datasets
Datasets are defined in XML format within the `evaluation/dataset/` directory [evaluation/README.md:90-94](). Each file targets specific capabilities, such as `evaluation_browser.xml` for web automation [evaluation/dataset/evaluation_browser.xml:1-8]() or `evaluation_basic.xml` for file and shell operations [evaluation/dataset/evaluation_basic.xml:23-28](). Tasks include a natural language prompt, a complexity rating, and validation criteria—either exact `<response>` matches or `<response_pattern>` regexes [evaluation/dataset/evaluation_basic.xml:17-20]().

For details on the dataset schema and available test categories, see [Evaluation Datasets & Agent Loop](#9.2).

#### 2. Agent Loop
The `agent_loop.py` module implements the strategy pattern via the `BaseAgentLoop` class [evaluation/agent_loop.py:63-71](). It manages the conversation state with the LLM, handles tool call requests from the model, executes those tools via the `mcp_session`, and returns the results to the model until a final answer is reached [evaluation/agent_loop.py:184-207](). It uses a specialized `DEFAULT_SYSTEM_PROMPT` to enforce structured output including `<summary>`, `<feedback>`, and `<response>` tags [evaluation/agent_loop.py:22-55]().

For details on the agent implementations and system prompts, see [Evaluation Datasets & Agent Loop](#9.2).

#### 3. Execution & Reporting
The framework is executed via `main.py`, which supports running the entire suite or specific categories using the `--eval` flag [evaluation/README.md:55-62](). Results are persisted in the `evaluation/result/` directory, organized by date, providing a markdown-based summary of successes, failures, and tool-use metrics [evaluation/README.md:95-98]().

For details on running evaluations and interpreting results, see [Evaluation Setup & Usage](#9.1).

---

### Key Evaluation Categories

The framework covers a wide range of sandbox functionalities to ensure robust agent performance:

| Category | Target Capabilities | Source File |
|:---|:---|:---|
| **Ping** | Basic connectivity and system version checks | [evaluation/dataset/README.md:3-5]() |
| **Basic** | File I/O, Python package checks, simple Shell commands | [evaluation/dataset/evaluation_basic.xml:1-80]() |
| **Browser** | Navigation, DOM manipulation, form filling, tab management | [evaluation/dataset/evaluation_browser.xml:1-120]() |
| **Browser Advanced** | Click, hover, keyboard events, scroll, and history | [evaluation/dataset/evaluation_browser_advanced.xml:1-141]() |
| **Collaboration** | Multi-step workflows (e.g., browser navigation + file write) | [evaluation/dataset/README.md:158-196]() |
| **Editor** | Advanced file editing using `str_replace_editor` (insert, undo, etc.) | [evaluation/dataset/README.md:197-231]() |
| **Advanced Code** | Async JavaScript, Python error handling, complex data structures | [evaluation/dataset/README.md:108-157]() |

**Tool Interaction Mapping**

```mermaid
graph LR
    subgraph "Agent Actions (MCP Tools)"
        direction TB
        T1["execute_bash"]
        T2["file_operations (write)"]
        T3["browser_navigate"]
        T4["evaluate (JS)"]
        T5["str_replace_editor"]
    end

    subgraph "Sandbox Resources"
        direction TB
        R1["/home/gem (Shared FS)"]
        R2["Jupyter Kernel"]
        R3["Puppeteer/CDP Session"]
        R4["Shell Session"]
    end

    T1 --> R4
    T2 --> R1
    T3 --> R3
    T4 --> R3
    T5 --> R1
    R4 --> R1
    R2 --> R1
```
Sources: [evaluation/dataset/README.md:1-279](), [evaluation/agent_loop.py:22-55](), [evaluation/dataset/evaluation_basic.xml:23-28]()

---

### Child Pages

*   **[Evaluation Setup & Usage](#9.1)**: Practical guide on environment configuration (`.env`), installation via `uv`, and running specific evaluation suites.
*   **[Evaluation Datasets & Agent Loop](#9.2)**: Deep dive into the XML task structure, the `AzureOpenAIAgentLoop` implementation, and instructions for extending the framework with custom tasks.

---

# Page: Evaluation Setup & Usage

# Evaluation Setup & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/.env.example](evaluation/.env.example)
- [evaluation/.gitignore](evaluation/.gitignore)
- [evaluation/.python-version](evaluation/.python-version)
- [evaluation/README.md](evaluation/README.md)
- [evaluation/README_zh.md](evaluation/README_zh.md)
- [evaluation/agent_loop.py](evaluation/agent_loop.py)
- [evaluation/dataset/README.md](evaluation/dataset/README.md)
- [evaluation/dataset/evaluation_basic.xml](evaluation/dataset/evaluation_basic.xml)
- [evaluation/dataset/evaluation_browser.xml](evaluation/dataset/evaluation_browser.xml)
- [evaluation/dataset/evaluation_browser_advanced.xml](evaluation/dataset/evaluation_browser_advanced.xml)

</details>



The AIO Sandbox includes a comprehensive evaluation framework designed to test the capabilities of AI agents interacting with Model Context Protocol (MCP) tools. This framework automates the execution of complex tasks across various domains—such as browser automation, code execution, and file system operations—to verify the reliability and accuracy of the sandbox environment.

## 1. Environment Setup

The evaluation framework is built using Python 3.13 and leverages the `uv` package manager for dependency management [evaluation/.python-version:1-1]().

### 1.1 Prerequisites
- **Python**: Version 3.13 or higher [evaluation/README.md:11-12]().
- **Package Manager**: [uv](https://github.com/astral-sh/uv) [evaluation/README.md:13-13]().
- **LLM Access**: Credentials for Azure OpenAI (default provider) [evaluation/README.md:34-38]().

### 1.2 Installation & Configuration
To set up the evaluation environment:

1.  **Install Dependencies**:
    Run `uv sync` in the `evaluation/` directory [evaluation/README.md:23-26]().
2.  **Environment Variables**:
    Copy `.env.example` to `.env` and configure your API credentials and the sandbox MCP URL [evaluation/README.md:28-41]().

| Variable | Description | Default/Example |
| :--- | :--- | :--- |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI API endpoint | `https://your-endpoint.openai.azure.com` |
| `AZURE_OPENAI_API_KEY` | Your API key | `your-api-key` |
| `AZURE_OPENAI_DEPLOYMENT` | The model deployment name | `gpt-4` |
| `MCP_SERVER_URL` | The URL of the Sandbox MCP server | `http://localhost:8080/mcp` |

**Sources:** [evaluation/README.md:9-46](), [evaluation/.env.example:1-9]()

## 2. Evaluation Categories

The framework organizes tests into XML-based datasets located in the `evaluation/dataset/` directory. These datasets cover a spectrum of complexity, from simple connectivity pings to multi-step collaborative workflows.

### 2.1 Available Categories
| Category | Dataset File | Scope |
| :--- | :--- | :--- |
| `ping` | `evaluation_ping.xml` | Basic connectivity and version checks [evaluation/dataset/README.md:3-5](). |
| `basic` | `evaluation_basic.xml` | Single tool tests for file ops, shell, and code [evaluation/dataset/README.md:7-30](). |
| `browser` | `evaluation_browser.xml` | Navigation, DOM extraction, and form filling [evaluation/dataset/README.md:31-47](). |
| `browser_advanced` | `evaluation_browser_advanced.xml` | Mouse hover, clicks, scrolling, and tab management [evaluation/dataset/README.md:48-107](). |
| `code_advanced` | `evaluation_code_advanced.xml` | Async JS, Python regex, error handling, and data structures [evaluation/dataset/README.md:108-157](). |
| `collaboration` | `evaluation_collaboration.xml` | Multi-tool interaction (e.g., Shell + File + Code) [evaluation/dataset/README.md:158-196](). |
| `editor` | `evaluation_editor.xml` | Testing the `str_replace_editor` for complex refactoring [evaluation/dataset/README.md:197-231](). |
| `packages` | `evaluation_packages.xml` | Node.js and Python package management and statistics [evaluation/dataset/README.md:237-264](). |
| `util` | `evaluation_util.xml` | Utility functions like Markdown conversion [evaluation/dataset/README.md:265-269](). |
| `error` | `evaluation_error.xml` | Error handling for non-existent files or math errors [evaluation/dataset/README.md:232-236](). |
| `workflow` | `evaluation_workflow.xml` | Real-world scenarios like code review pipelines [evaluation/dataset/README.md:270-279](). |
| `nextjs` | `evaluation_nextjs.xml` | Next.js project initialization and startup [evaluation/README.md:79-79](). |

**Sources:** [evaluation/dataset/README.md:1-279](), [evaluation/README.md:64-80]()

## 3. Execution & Data Flow

The evaluation is orchestrated by `main.py`, which utilizes a `DatasetParser` to load tasks and an `AgentLoop` to execute them.

### 3.1 Execution Logic
The agent follows a strict reasoning loop defined in the `DEFAULT_SYSTEM_PROMPT`. It must provide a `<summary>` of its steps, `<feedback>` on the tools, and a final `<response>` [evaluation/agent_loop.py:22-55]().

**Agent Execution Diagram**
```mermaid
graph TD
    subgraph "Evaluation Runner"
        MAIN["main.py (Entry)"]
        PARSER["DatasetParser (dataset_parser.py)"]
    end

    subgraph "Agent Logic"
        LOOP["AzureOpenAIAgentLoop (agent_loop.py)"]
        CLIENT["AzureOpenAI (SDK Client)"]
    end

    subgraph "Sandbox Infrastructure"
        MCP["MCP Server (Sandbox)"]
    end

    MAIN -->|"1. Load Tasks"| PARSER
    MAIN -->|"2. Initialize"| LOOP
    LOOP -->|"3. Prompt + Tools"| CLIENT
    CLIENT -->|"4. Tool Call Request"| LOOP
    LOOP -->|"5. Execute Tool"| MCP
    MCP -->|"6. Tool Result"| LOOP
    LOOP -->|"7. Final Response"| MAIN
```
**Sources:** [evaluation/main.py:85-98](), [evaluation/agent_loop.py:114-160](), [evaluation/agent_loop.py:22-55]()

### 3.2 Running Evaluations
- **Run All**: `uv run main.py` [evaluation/README.md:52-53]().
- **Run Specific Category**: `uv run main.py --eval basic` [evaluation/README.md:58-62]().

## 4. Dataset Implementation

Tasks are defined in XML format, allowing for structured descriptions, prompts, and expected responses (using exact match or regex patterns).

### 4.1 XML Task Structure
A typical task includes a category, complexity level, and validation criteria:
[evaluation/dataset/evaluation_basic.xml:7-12]()
```xml
<task category="environment" complexity="simple">
    <description>Test get_packages tool</description>
    <prompt>Check if the Python package 'fastapi' is installed...</prompt>
    <response>YES</response>
</task>
```

For non-deterministic or numeric outputs, `response_pattern` and `validation` tags are used:
[evaluation/dataset/evaluation_basic.xml:14-20]()
```xml
<task category="environment" complexity="simple">
    <description>Count installed packages</description>
    <prompt>Get the list of installed Python packages and count them...</prompt>
    <response_pattern>^\d+$</response_pattern>
    <validation>Response should be a positive integer greater than 10</validation>
</task>
```

**Sources:** [evaluation/dataset/evaluation_basic.xml:1-80](), [evaluation/dataset/evaluation_browser.xml:1-120]()

## 5. Interpreting Results

Results are automatically generated in the `evaluation/result/` directory, organized by date in subdirectories formatted as `YYYYMMDD` [evaluation/README.md:95-98]().

### 5.1 Result Mapping (Code to Logic)
The framework maps LLM outputs to the XML dataset expectations to calculate success rates. The `BaseAgentLoop` returns a tuple containing the full response text and a dictionary of execution metrics [evaluation/agent_loop.py:89-106]().

**Validation Mapping Diagram**
```mermaid
graph LR
    subgraph "Natural Language Output (Agent Loop)"
        RAW["LLM Response Content"]
        TAG["&lt;response&gt; Tag Content"]
    end

    subgraph "Code Entity Space (Validation)"
        PARSER["dataset_parser.py (XML Definitions)"]
        METRICS["tool_metrics (agent_loop.py)"]
        VALIDATOR["main.py (Validation Logic)"]
    end

    RAW -->|"Extracted by"| TAG
    TAG -->|"Compared against"| PARSER
    PARSER -->|"Matches &lt;response&gt;"| VALIDATOR
    PARSER -->|"Matches &lt;response_pattern&gt;"| VALIDATOR
    VALIDATOR -->|"Logs to"| METRICS
```

**Sources:** [evaluation/agent_loop.py:63-106](), [evaluation/agent_loop.py:161-181](), [evaluation/README.md:95-98]()

---

# Page: Evaluation Datasets & Agent Loop

# Evaluation Datasets & Agent Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/.env.example](evaluation/.env.example)
- [evaluation/.gitignore](evaluation/.gitignore)
- [evaluation/.python-version](evaluation/.python-version)
- [evaluation/README.md](evaluation/README.md)
- [evaluation/README_zh.md](evaluation/README_zh.md)
- [evaluation/agent_loop.py](evaluation/agent_loop.py)
- [evaluation/dataset/README.md](evaluation/dataset/README.md)
- [evaluation/dataset/evaluation_basic.xml](evaluation/dataset/evaluation_basic.xml)
- [evaluation/dataset/evaluation_browser.xml](evaluation/dataset/evaluation_browser.xml)
- [evaluation/dataset/evaluation_browser_advanced.xml](evaluation/dataset/evaluation_browser_advanced.xml)
- [examples/langgraph-deepagents-integration/.env.example](examples/langgraph-deepagents-integration/.env.example)
- [examples/langgraph-deepagents-integration/README.md](examples/langgraph-deepagents-integration/README.md)
- [examples/langgraph-deepagents-integration/main.py](examples/langgraph-deepagents-integration/main.py)
- [examples/langgraph-deepagents-integration/pyproject.toml](examples/langgraph-deepagents-integration/pyproject.toml)
- [examples/langgraph-deepagents-integration/sandbox_backend.py](examples/langgraph-deepagents-integration/sandbox_backend.py)
- [examples/langgraph-deepagents-integration/uv.lock](examples/langgraph-deepagents-integration/uv.lock)

</details>



The AIO Sandbox includes a comprehensive evaluation framework designed to test the capabilities of AI agents interacting with Model Context Protocol (MCP) tools. This framework automates the execution of complex tasks across various domains—such as browser automation, code execution, and file system operations—to benchmark agent reasoning and tool usage accuracy.

## XML-Based Evaluation Datasets

The evaluation framework uses a structured XML format to define test cases. This format allows for declarative definitions of tasks, expected responses, and validation logic.

### Dataset Structure
Each dataset file is located in the `evaluation/dataset/` directory and follows a standard schema [evaluation/README.md:90-94]().

| Element | Description |
|:---|:---|
| `<task>` | The root container for a single test case. Attributes include `category`, `complexity`, and `requires_network` [evaluation/dataset/evaluation_browser.xml:2-2](). |
| `<description>` | A human-readable summary of what the test verifies [evaluation/dataset/evaluation_basic.xml:8-8](). |
| `<prompt>` | The actual instruction sent to the AI agent [evaluation/dataset/evaluation_basic.xml:9-10](). |
| `<response>` | The exact expected string for simple equality validation [evaluation/dataset/evaluation_basic.xml:11-11](). |
| `<response_pattern>` | A Regular Expression used to validate the agent's output when the exact string is dynamic (e.g., counting files) [evaluation/dataset/evaluation_basic.xml:18-18](). |
| `<validation>` | Documentation of the validation logic applied to the result [evaluation/dataset/evaluation_basic.xml:19-19](). |

### Core Dataset Categories
The framework categorizes tests into specialized files to target specific sandbox features [evaluation/dataset/README.md:1-279]():

*   **`evaluation_basic.xml`**: Tests single-tool capabilities like `get_packages`, `file_operations`, and `execute_code` [evaluation/dataset/evaluation_basic.xml:1-80]().
*   **`evaluation_browser.xml`**: Focuses on navigation, DOM extraction, and form filling [evaluation/dataset/evaluation_browser.xml:1-120]().
*   **`evaluation_browser_advanced.xml`**: Tests complex interactions like mouse hovers, keyboard events, and tab management [evaluation/dataset/evaluation_browser_advanced.xml:1-148]().
*   **`evaluation_collaboration.xml`**: Evaluates the agent's ability to chain multiple tools (e.g., reading a file and then executing its contents) [evaluation/dataset/README.md:158-196]().
*   **`evaluation_editor.xml`**: Specifically targets the `str_replace_editor` tool for precise file editing and undo operations [evaluation/dataset/README.md:197-231]().

**Sources:** [evaluation/dataset/README.md:1-279](), [evaluation/dataset/evaluation_basic.xml:1-80](), [evaluation/dataset/evaluation_browser.xml:1-120](), [evaluation/dataset/evaluation_browser_advanced.xml:1-148]().

---

## Agent Loop Implementations

The "Agent Loop" is the core orchestration logic that manages the conversation between the LLM and the MCP tools. It implements a reasoning loop where the LLM can call tools, receive observations, and iterate until a final answer is produced.

### Architecture: Strategy Pattern
The framework uses a Strategy Pattern via the `BaseAgentLoop` abstract class, allowing different LLM providers or orchestration frameworks to be swapped in [evaluation/agent_loop.py:63-106]().

#### Data Flow: Agent Reasoning Loop
The following diagram illustrates how the `AzureOpenAIAgentLoop` interacts with the `ClientSession` to execute tools.

Title: "Agent Loop Execution Flow"
```mermaid
graph TD
    subgraph "Agent_Environment"
        [main.py] -- "orchestrates" --> [AzureOpenAIAgentLoop]
        [AzureOpenAIAgentLoop] -- "manages" --> [messages_list]
    end

    subgraph "Reasoning_Iteration"
        [AzureOpenAIAgentLoop] -- "chat.completions.create" --> LLM["AzureOpenAI_API"]
        LLM -- "tool_calls" --> [AzureOpenAIAgentLoop]
        [AzureOpenAIAgentLoop] -- "call_tool" --> MCP["mcp.ClientSession"]
        MCP -- "observation" --> [AzureOpenAIAgentLoop]
        [AzureOpenAIAgentLoop] -- "append_to_messages" --> [messages_list]
    end

    [messages_list] -- "final_response" --> [Result_Parser]
```
**Sources:** [evaluation/agent_loop.py:114-207](), [evaluation/main.py:85-86]().

### Azure OpenAI Agent Loop
The primary implementation is `AzureOpenAIAgentLoop` [evaluation/agent_loop.py:114](). 

1.  **Initialization**: Loads configuration from environment variables like `AZURE_OPENAI_DEPLOYMENT` and `AZURE_OPENAI_API_KEY` [evaluation/agent_loop.py:141-152]().
2.  **System Prompt**: Injects a `DEFAULT_SYSTEM_PROMPT` that enforces the use of `<summary>`, `<feedback>`, and `<response>` tags for structured output [evaluation/agent_loop.py:22-55]().
3.  **Tool Mapping**: Converts MCP tool definitions into the OpenAI function-calling format.
4.  **Execution**: Runs a `while` loop up to `max_iterations` (default 50), handling multiple tool calls per turn [evaluation/agent_loop.py:184-207]().

### LangGraph Integration
For advanced research tasks, the framework integrates with LangGraph via the `aio-deepagents` example [examples/langgraph-deepagents-integration/README.md:1-10](). This implementation uses `AIOSandboxBackend` to implement the `BaseSandbox` protocol [examples/langgraph-deepagents-integration/sandbox_backend.py:26-49]().

1.  **Backend Implementation**: `AIOSandboxBackend` maps `execute`, `read`, and `write` methods to the `agent-sandbox` SDK [examples/langgraph-deepagents-integration/sandbox_backend.py:89-174]().
2.  **Session Persistence**: It creates a persistent shell session via `client.shell.create_session` to maintain state across commands [examples/langgraph-deepagents-integration/sandbox_backend.py:66-74]().
3.  **Agent Creation**: The `create_deep_agent` function from the `deepagents` library is used to initialize the agent with the custom backend [examples/langgraph-deepagents-integration/main.py:30-34]().

**Sources:** [evaluation/agent_loop.py:1-207](), [examples/langgraph-deepagents-integration/README.md:1-83](), [examples/langgraph-deepagents-integration/sandbox_backend.py:1-174](), [examples/langgraph-deepagents-integration/main.py:1-49]().

---

## Extending the Framework

The framework is designed for easy extension by adding new test categories or custom agent loops.

### Adding New Test Categories
To add a new category of tests (e.g., testing a new MCP server):
1.  **Create XML**: Add a file `evaluation/dataset/evaluation_new_feature.xml` [evaluation/README.md:102-107]().
2.  **Define Tasks**: Use the `<task>` schema to define the prompt and validation criteria.
3.  **Run Evaluation**: Execute the specific category using the `--eval` flag:
    ```bash
    uv run main.py --eval new_feature
    ```
    [evaluation/README.md:109-112]()

### Mapping Code Entities to Evaluation Concepts
The following diagram bridges the conceptual "Evaluation Task" to the specific Python classes and files responsible for execution.

Title: "Evaluation System Entity Mapping"
```mermaid
classDiagram
    class "DatasetParser" {
        +parse_file(xml_path)
        +tasks: List[Task]
    }
    class "BaseAgentLoop" {
        <<abstract>>
        +run(prompt, tools)
    }
    class "AzureOpenAIAgentLoop" {
        +client: AzureOpenAI
        +mcp_session: ClientSession
        +run()
    }
    class "MainOrchestrator" {
        +main.py
        +run_eval_category()
    }

    "MainOrchestrator" --> "DatasetParser" : "uses"
    "MainOrchestrator" --> "BaseAgentLoop" : "executes"
    "DatasetParser" ..> "evaluation_basic.xml" : "parses"
    "AzureOpenAIAgentLoop" --|> "BaseAgentLoop" : "implements"
    "AzureOpenAIAgentLoop" --> "mcp.ClientSession" : "calls tools via"
```
**Sources:** [evaluation/main.py:85-87](), [evaluation/agent_loop.py:63-114](), [evaluation/dataset_parser.py:1-20]().

### Implementation Details: `main.py`
The `main.py` file serves as the entry point and orchestrator [evaluation/README.md:85](). It performs the following steps:
1.  Connects to the MCP server via `MCP_SERVER_URL` [evaluation/README.md:41]().
2.  Parses the selected XML datasets using `dataset_parser.py` [evaluation/README.md:87]().
3.  Initializes the `AzureOpenAIAgentLoop`.
4.  Executes tasks concurrently (limited by `MAX_CONCURRENT_TASKS`) [evaluation/README.md:44]().
5.  Generates Markdown reports in the `result/YYYYMMDD/` directory [evaluation/README.md:95-97]().

**Sources:** [evaluation/main.py:1-100](), [evaluation/README.md:1-139](), [evaluation/agent_loop.py:1-207]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [examples/browser-use-integration/uv.lock](examples/browser-use-integration/uv.lock)
- [sdk/js/package.json](sdk/js/package.json)
- [sdk/js/src/Client.ts](sdk/js/src/Client.ts)
- [sdk/js/src/api/resources/index.ts](sdk/js/src/api/resources/index.ts)
- [sdk/js/src/api/types/index.ts](sdk/js/src/api/types/index.ts)
- [sdk/js/src/providers/README.md](sdk/js/src/providers/README.md)
- [sdk/js/src/providers/sign.ts](sdk/js/src/providers/sign.ts)
- [sdk/js/src/providers/volcengine.e2e.test.ts](sdk/js/src/providers/volcengine.e2e.test.ts)
- [sdk/js/src/providers/volcengine.ts](sdk/js/src/providers/volcengine.ts)
- [sdk/js/tsconfig.json](sdk/js/tsconfig.json)
- [sdk/js/vitest.config.ts](sdk/js/vitest.config.ts)
- [sdk/python/agent_sandbox/__init__.py](sdk/python/agent_sandbox/__init__.py)
- [sdk/python/agent_sandbox/browser/__init__.py](sdk/python/agent_sandbox/browser/__init__.py)
- [sdk/python/agent_sandbox/browser/types/__init__.py](sdk/python/agent_sandbox/browser/types/__init__.py)
- [sdk/python/agent_sandbox/browser/types/action.py](sdk/python/agent_sandbox/browser/types/action.py)
- [sdk/python/agent_sandbox/client.py](sdk/python/agent_sandbox/client.py)
- [sdk/python/agent_sandbox/types/__init__.py](sdk/python/agent_sandbox/types/__init__.py)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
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
- [website/docs/public/v1/openapi.json](website/docs/public/v1/openapi.json)
- [website/docs/zh/blog/announcing-0.mdx](website/docs/zh/blog/announcing-0.mdx)
- [website/docs/zh/guide/start/quick-start.mdx](website/docs/zh/guide/start/quick-start.mdx)

</details>



This page defines codebase-specific terms, jargon, and architectural concepts used within the AIO Sandbox. It serves as a reference for engineers to map domain concepts to their specific implementations and code entities.

## Core Concepts

### Sandbox Context
The `SandboxContext` is the set of environment information that defines the current execution state of the container. This includes the home directory (typically `/home/gem`), system environment variables, and runtime versions for Python and Node.js.

*   **Implementation**: Accessed via the `/v1/sandbox` GET endpoint [website/docs/public/v1/openapi.json:9-27]().
*   **Code Entity**: `get_context` in the Python SDK [sdk/python/agent_sandbox/client.py]().
*   **Default Path**: The workspace is defined by the `WORKSPACE` environment variable, defaulting to `/home/gem` [docker-compose.yaml:19]().

### MCP (Model Context Protocol)
A standard protocol that allows AI agents to interact with tools. The AIO Sandbox acts as an MCP aggregator, exposing multiple internal services (Shell, File, Browser) through a unified MCP hub.

*   **Implementation**: The MCP Hub runs on port `8079` [docker-compose.yaml:31]().
*   **Access**: Available at the `/mcp` or `/v1/mcp` routes [website/docs/public/v1/openapi.json:5]().
*   **Code Entity**: `mcp` module in the SDK [sdk/python/agent_sandbox/__init__.py:193]().

### Unified File System
All services within the sandbox (Browser, Shell, Jupyter, VSCode) share the same underlying filesystem. This enables a "download-then-process" workflow where a file downloaded via the browser is immediately visible to the shell or code execution services [README.md:70]().

*   **Sources**: [README.md:68-75](), [docker-compose.yaml:19]()

---

## Service Architecture

The following diagram maps high-level system components to their internal ports and primary code-facing entities as defined in the system configuration.

### System Entity Mapping
```mermaid
graph TD
    subgraph "External Access (Port 8080)"
        Dashboard["Dashboard UI (/index.html)"]
        API["REST API (/v1)"]
        VNC["noVNC (/vnc)"]
    end

    subgraph "Internal Services"
        GS["GEM Server (Port 8088)"]
        MH["MCP Hub (Port 8079)"]
        SS["Sandbox Service (Port 8091)"]
        CS["Code Server (Port 8200)"]
        JL["Jupyter Lab (Port 8888)"]
    end

    API --> SS
    Dashboard --> GS
    MH --> SS
    
    class API,Dashboard,VNC,GS,MH,SS,CS,JL internalCode
```
**Sources**: [docker-compose.yaml:27-39](), [README.md:52-56](), [website/docs/en/guide/start/quick-start.mdx:61-64]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Used for programmatic browser control via WebSockets. | [website/docs/zh/blog/announcing-0.mdx:139-152]() |
| **GEM Server** | The backend service supporting the Dashboard and internal orchestration. | [docker-compose.yaml:30]() |
| **Short-Lived Ticket** | A temporary authentication token for WebSocket/VNC links that cannot carry HTTP headers. | [website/docs/en/blog/announcing-0.mdx:69]() |
| **Skill** | A high-level tool or automated task registered in the sandbox via `SKILL.md`. | [sdk/python/agent_sandbox/__init__.py:198]() |
| **vefaas** | Volcengine Function as a Service. The cloud provider used for remote sandbox hosting. | [sdk/js/src/providers/volcengine.ts:4-6]() |
| **Action Space** | A set of unified GUI atomic actions (click, type, scroll) used for visual browser automation. | [website/docs/zh/blog/announcing-0.mdx:186-207]() |
| **Fern** | The tool used to auto-generate the SDKs from the OpenAPI specification. | [sdk/python/agent_sandbox/__init__.py:1]() |

---

## Data Flow: Browser Automation

AIO Sandbox provides two distinct ways to interact with the browser: **CDP-based** (DOM/Protocol level) and **GUI-based** (Visual/Human-like level).

### Browser Interaction Flow
```mermaid
sequenceDiagram
    participant Agent as "AI Agent / SDK"
    participant SS as "Sandbox Service (:8091)"
    participant CDP as "Chrome DevTools (:9222)"
    participant X11 as "X11 / Virtual Display"

    rect "CDP Path (Programmatic)"
        Agent->>SS: GET /v1/browser/info
        SS-->>Agent: Returns cdp_url
        Agent->>CDP: Connect via WebSocket
    end

    rect "GUI Path (Visual)"
        Agent->>SS: POST /v1/browser/actions
        Note over SS,X11: Uses PyAutoGUI/X11
        SS->>X11: Simulate Mouse/Keyboard
        Agent->>SS: GET /v1/browser/screenshot
        SS->>X11: Capture Framebuffer
    end
```
**Sources**: [website/docs/en/guide/start/quick-start.mdx:212-236](), [website/docs/zh/blog/announcing-0.mdx:174-184](), [docker-compose.yaml:39]()

---

## SDK Abbreviations & Components

*   **SSE**: Server-Sent Events, used for streaming output in shell execution [website/docs/public/v1/openapi.json:73]().
*   **AK/SK**: Access Key and Secret Key, used for authenticating with cloud providers like Volcengine [sdk/js/src/providers/volcengine.ts:33-34]().
*   **CDP URL**: The WebSocket address used by libraries like Playwright to connect to the browser [website/docs/en/guide/start/quick-start.mdx:221-224]().
*   **Action Types**: Specific command identifiers for GUI automation such as `MOVE_TO`, `CLICK`, and `TYPING` [website/docs/zh/blog/announcing-0.mdx:189-206]().

**Sources**:
- Port configurations: [docker-compose.yaml:27-39]()
- API definitions: [website/docs/public/v1/openapi.json:1-105]()
- Browser implementation details: [website/docs/zh/blog/announcing-0.mdx:130-210]()
- Cloud provider logic: [sdk/js/src/providers/volcengine.ts:23-91]()
- SDK types: [sdk/python/agent_sandbox/types/__init__.py:9-178]()
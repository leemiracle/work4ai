<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 2 Getting Started · fetched 2026-11-16 -->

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


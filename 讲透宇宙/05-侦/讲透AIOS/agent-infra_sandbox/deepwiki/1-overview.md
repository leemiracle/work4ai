<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 1 Overview · fetched 2026-11-16 -->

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


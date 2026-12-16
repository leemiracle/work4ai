<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 4 Features & Services · fetched 2026-11-16 -->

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


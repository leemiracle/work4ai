<!-- source: DeepWiki mcp.deepwiki.com · repo FoundationAgents/OpenManus · page 7 Sandbox System · fetched 2026-11-19 -->

# Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/sandbox_agent.py](app/agent/sandbox_agent.py)
- [app/daytona/README.md](app/daytona/README.md)
- [app/daytona/sandbox.py](app/daytona/sandbox.py)
- [app/daytona/tool_base.py](app/daytona/tool_base.py)

</details>



## Purpose and Scope

The Sandbox System provides isolated, containerized execution environments for running potentially untrusted code and browser automation tasks. Built on the Daytona platform, it enables secure execution of shell commands, file operations, browser automation, and visual analysis within ephemeral cloud-based sandboxes.

This document covers the overall architecture and components of the sandbox system. For detailed information about specific subsystems, see:
- Daytona platform integration and sandbox creation: [7.1](#7.1)
- Sandbox lifecycle management and state transitions: [7.2](#7.2)
- SandboxManus agent implementation: [7.3](#7.3)

For information about individual sandbox tools (browser, files, shell, vision), see [5.8](#5.8).

## System Architecture

The following diagram illustrates the overall sandbox system architecture and how components interact:

```mermaid
graph TB
    subgraph "Agent Layer"
        SandboxManus["SandboxManus"]
        BrowserContextHelper["BrowserContextHelper"]
    end
    
    subgraph "Sandbox Tool Layer"
        SandboxToolsBase["SandboxToolsBase<br/>(abstract base)"]
        SandboxBrowserTool["SandboxBrowserTool"]
        SandboxFilesTool["SandboxFilesTool"]
        SandboxShellTool["SandboxShellTool"]
        SandboxVisionTool["SandboxVisionTool"]
    end
    
    subgraph "Daytona Client Layer"
        DaytonaClient["Daytona<br/>(client instance)"]
        DaytonaConfig["DaytonaConfig<br/>(api_key, server_url)"]
        SandboxFunctions["create_sandbox()<br/>delete_sandbox()<br/>start_supervisord_session()"]
    end
    
    subgraph "Daytona Platform"
        SandboxInstance["Sandbox<br/>(container instance)"]
        
        subgraph "Sandbox Services"
            Supervisord["supervisord<br/>(process manager)"]
            Chrome["Chrome Browser<br/>port 9222"]
            VNCServer["VNC Server<br/>port 6080"]
            WebPreview["Web Preview<br/>port 8080"]
            Workspace["/workspace<br/>(file system)"]
        end
    end
    
    subgraph "Configuration"
        ConfigToml["config.toml"]
        DaytonaSettings["config.daytona<br/>(settings model)"]
    end
    
    SandboxManus --> BrowserContextHelper
    SandboxManus --> SandboxBrowserTool
    SandboxManus --> SandboxFilesTool
    SandboxManus --> SandboxShellTool
    SandboxManus --> SandboxVisionTool
    
    SandboxBrowserTool --> SandboxToolsBase
    SandboxFilesTool --> SandboxToolsBase
    SandboxShellTool --> SandboxToolsBase
    SandboxVisionTool --> SandboxToolsBase
    
    SandboxToolsBase --> DaytonaClient
    SandboxFunctions --> DaytonaClient
    
    DaytonaClient --> DaytonaConfig
    DaytonaClient --> SandboxInstance
    
    SandboxInstance --> Supervisord
    SandboxInstance --> Chrome
    SandboxInstance --> VNCServer
    SandboxInstance --> WebPreview
    SandboxInstance --> Workspace
    
    ConfigToml --> DaytonaSettings
    DaytonaSettings --> DaytonaConfig
    
    Supervisord -.->|manages| Chrome
    Supervisord -.->|manages| VNCServer
    Supervisord -.->|manages| WebPreview
```

**Sources:** [app/agent/sandbox_agent.py:1-224](), [app/daytona/tool_base.py:1-139](), [app/daytona/sandbox.py:1-166]()

## Sandbox Environment Components

Each sandbox is a containerized environment provisioned from the Docker image `whitezxj/sandbox:0.1.0` (configurable) with pre-configured services and resources.

### Environment Configuration

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **Image** | `sandbox_image_name` | Base Docker image with Chrome, VNC, supervisord |
| **Resources** | 2 CPU, 4GB RAM, 5GB disk | Allocated compute resources |
| **Supervisord** | `/etc/supervisor/conf.d/supervisord.conf` | Process manager for Chrome, VNC, web server |
| **Chrome** | Port 9222, debugging enabled | Browser automation target |
| **VNC** | Port 6080, password-protected | Visual access to desktop |
| **Web Preview** | Port 8080 | Preview generated HTML/content |
| **Workspace** | `/workspace` directory | Isolated file system for operations |

### Environment Variables

The sandbox is initialized with specific environment variables to configure services:

```
CHROME_PERSISTENT_SESSION=true
RESOLUTION=1024x768x24
VNC_PASSWORD=<configured_password>
CHROME_DEBUGGING_PORT=9222
CHROME_DEBUGGING_HOST=localhost
```

**Sources:** [app/daytona/sandbox.py:102-147](), [app/daytona/README.md:1-58]()

## Sandbox Tools Hierarchy

The following diagram shows the inheritance structure and capabilities of sandbox tools:

```mermaid
graph TB
    BaseTool["BaseTool<br/>(app/tool/base.py)"]
    SandboxToolsBase["SandboxToolsBase<br/>(app/daytona/tool_base.py)"]
    
    SandboxBrowserTool["SandboxBrowserTool<br/>Browser automation"]
    SandboxFilesTool["SandboxFilesTool<br/>File operations"]
    SandboxShellTool["SandboxShellTool<br/>Shell commands"]
    SandboxVisionTool["SandboxVisionTool<br/>Screenshot analysis"]
    
    Capabilities["Capabilities:<br/>• _ensure_sandbox()<br/>• sandbox property<br/>• clean_path()<br/>• state management"]
    
    BaseTool --> SandboxToolsBase
    SandboxToolsBase --> SandboxBrowserTool
    SandboxToolsBase --> SandboxFilesTool
    SandboxToolsBase --> SandboxShellTool
    SandboxToolsBase --> SandboxVisionTool
    
    SandboxToolsBase -.-> Capabilities
```

### SandboxToolsBase Responsibilities

The `SandboxToolsBase` class [app/daytona/tool_base.py:50-139]() provides common functionality for all sandbox tools:

| Method | Purpose |
|--------|---------|
| `_ensure_sandbox()` | Retrieves or creates sandbox instance, handles state transitions |
| `sandbox` (property) | Provides access to the `Sandbox` instance |
| `sandbox_id` (property) | Returns the current sandbox ID |
| `clean_path()` | Normalizes paths relative to `/workspace` |

The class maintains shared state including:
- `_sandbox`: The `Sandbox` instance reference
- `_urls_printed`: Class-level flag to print VNC/preview URLs once
- `workspace_path`: Default `/workspace` directory

**Sources:** [app/daytona/tool_base.py:50-139]()

## SandboxManus Agent

The `SandboxManus` agent [app/agent/sandbox_agent.py:21-224]() orchestrates sandbox-based task execution with integrated MCP tool support.

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Factory as "SandboxManus.create()"
    participant Agent as "SandboxManus instance"
    participant Daytona as "Daytona Platform"
    participant MCP as "MCP Servers"
    
    User->>Factory: create(**kwargs)
    Factory->>Agent: __init__(**kwargs)
    Factory->>Agent: initialize_mcp_servers()
    Agent->>MCP: connect to configured servers
    MCP-->>Agent: return remote tools
    
    Factory->>Agent: initialize_sandbox_tools()
    Agent->>Daytona: create_sandbox(password)
    Daytona-->>Agent: Sandbox instance
    Agent->>Daytona: start_supervisord_session()
    Agent->>Daytona: get_preview_link(6080)
    Agent->>Daytona: get_preview_link(8080)
    Daytona-->>Agent: VNC and website URLs
    
    Agent->>Agent: create sandbox tools<br/>(Browser, Files, Shell, Vision)
    Agent->>Agent: available_tools.add_tools()
    
    Factory-->>User: initialized SandboxManus
```

### Tool Collection

SandboxManus initializes with the following tools:

| Tool Type | Tools | Source |
|-----------|-------|--------|
| **Base Tools** | `AskHuman`, `Terminate` | [app/agent/sandbox_agent.py:37-45]() |
| **Sandbox Tools** | `SandboxBrowserTool`, `SandboxFilesTool`, `SandboxShellTool`, `SandboxVisionTool` | [app/agent/sandbox_agent.py:101-107]() |
| **MCP Tools** | Dynamic from configured servers | [app/agent/sandbox_agent.py:113-136]() |

**Sources:** [app/agent/sandbox_agent.py:21-224]()

## Access Methods

Sandboxes provide two HTTP-accessible interfaces for monitoring and interaction:

### VNC Access

The VNC interface provides real-time visual access to the sandbox desktop environment:

| Attribute | Value |
|-----------|-------|
| **Port** | 6080 |
| **Protocol** | noVNC (browser-based VNC client) |
| **Authentication** | Password from `config.daytona.VNC_password` |
| **URL Format** | `https://6080-sandbox-{id}.{region}.daytona.work` |
| **Use Case** | Monitor browser automation, debug visual issues |

### Web Preview

The web preview interface serves content from the sandbox's `/workspace` directory:

| Attribute | Value |
|-----------|-------|
| **Port** | 8080 |
| **Protocol** | HTTP |
| **Root Directory** | `/workspace` |
| **URL Format** | `https://8080-sandbox-{id}.{region}.daytona.work` |
| **Use Case** | View generated HTML, test web applications |

Both URLs are logged during sandbox initialization [app/daytona/tool_base.py:78-95]() and stored in `SandboxManus.sandbox_link` dictionary [app/agent/sandbox_agent.py:92-99]().

**Sources:** [app/agent/sandbox_agent.py:83-99](), [app/daytona/tool_base.py:78-95]()

## Sandbox Lifecycle Overview

The sandbox lifecycle consists of four primary phases:

```mermaid
stateDiagram-v2
    [*] --> Creating: create_sandbox()
    Creating --> Running: start_supervisord_session()
    Running --> Running: tool operations
    Running --> Stopped: auto_stop (15 min idle)
    Running --> Archived: auto_archive (24 hrs)
    Stopped --> Running: _ensure_sandbox()
    Archived --> Running: _ensure_sandbox()
    Running --> Deleted: cleanup()
    Deleted --> [*]
```

### State Transitions

| State | Description | Trigger |
|-------|-------------|---------|
| **Creating** | Sandbox is being provisioned | `create_sandbox()` called |
| **Running** | Sandbox is active and executing | supervisord started |
| **Stopped** | Sandbox paused to save resources | 15 minutes of inactivity |
| **Archived** | Sandbox hibernated | 24 hours since creation |
| **Deleted** | Sandbox permanently removed | `cleanup()` or manual deletion |

### Automatic State Management

`SandboxToolsBase._ensure_sandbox()` [app/daytona/tool_base.py:71-116]() automatically handles state transitions:

1. If `_sandbox` is `None`, creates new sandbox via `create_sandbox()`
2. If sandbox is `STOPPED` or `ARCHIVED`, calls `daytona.start()` and `start_supervisord_session()`
3. Returns ready-to-use `Sandbox` instance

This ensures tools can operate without manual state management.

**Sources:** [app/daytona/tool_base.py:71-116](), [app/daytona/sandbox.py:45-78]()

## Cleanup and Resource Management

The `SandboxManus.cleanup()` method [app/agent/sandbox_agent.py:188-196]() performs orderly shutdown:

```python
async def cleanup(self):
    """Clean up Manus agent resources."""
    if self.browser_context_helper:
        await self.browser_context_helper.cleanup_browser()
    if self._initialized:
        await self.disconnect_mcp_server()
        await self.delete_sandbox(self.sandbox.id if self.sandbox else "unknown")
        self._initialized = False
```

### Cleanup Sequence

1. **Browser Context**: Closes any active browser sessions
2. **MCP Servers**: Disconnects from all connected MCP servers
3. **Sandbox**: Deletes the sandbox instance via `delete_sandbox()` [app/daytona/sandbox.py:150-165]()
4. **State Reset**: Sets `_initialized` flag to `False`

This ensures no orphaned resources remain after agent termination.

**Sources:** [app/agent/sandbox_agent.py:188-196](), [app/daytona/sandbox.py:150-165]()

## Configuration

Sandbox behavior is controlled through the `[daytona]` section of `config.toml`:

| Setting | Default | Description |
|---------|---------|-------------|
| `daytona_api_key` | (required) | Authentication for Daytona platform |
| `daytona_server_url` | `https://app.daytona.io/api` | Daytona API endpoint |
| `daytona_target` | `us` | Region (us, eu) |
| `sandbox_image_name` | `whitezxj/sandbox:0.1.0` | Docker image with pre-configured services |
| `VNC_password` | `123456` | Password for VNC access |

Additional parameters set programmatically in `create_sandbox()` [app/daytona/sandbox.py:102-147]():

- `auto_stop_interval`: 15 minutes
- `auto_archive_interval`: 1440 minutes (24 hours)
- `resources`: 2 CPU, 4GB RAM, 5GB disk

**Sources:** [app/daytona/sandbox.py:102-147](), [app/daytona/README.md:14-32]()

## Integration with Other Systems

The Sandbox System integrates with multiple OpenManus components:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| **MCP Clients** | `SandboxManus.mcp_clients` | Exposes remote tools alongside sandbox tools |
| **Browser Context Helper** | `SandboxManus.browser_context_helper` | Tracks browser state for intelligent prompting |
| **Tool Collection** | `available_tools.add_tools()` | Dynamically adds sandbox and MCP tools |
| **LLM Integration** | Inherited from `ToolCallAgent` | Enables tool calling and reasoning |

The sandbox system is designed to be modular: sandbox tools can be used independently or combined with MCP tools for hybrid execution environments where some operations run locally and others in isolated sandboxes.

**Sources:** [app/agent/sandbox_agent.py:21-224]()

---


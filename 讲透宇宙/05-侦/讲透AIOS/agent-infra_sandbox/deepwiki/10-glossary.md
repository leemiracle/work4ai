<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 10 Glossary · fetched 2026-11-16 -->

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
<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 6 AI Agent Integration · fetched 2026-11-16 -->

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


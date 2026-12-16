<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 8 MCP Server and AI Integration · fetched 2026-11-12 -->

# MCP Server and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [gs_quant/config/utils.py](gs_quant/config/utils.py)
- [gs_quant/markets/screens.py](gs_quant/markets/screens.py)
- [gs_quant/mcp/README.md](gs_quant/mcp/README.md)
- [gs_quant/mcp/__init__.py](gs_quant/mcp/__init__.py)
- [gs_quant/mcp/__main__.py](gs_quant/mcp/__main__.py)
- [gs_quant/mcp/client.py](gs_quant/mcp/client.py)
- [gs_quant/mcp/config.py](gs_quant/mcp/config.py)
- [gs_quant/mcp/dependencies.py](gs_quant/mcp/dependencies.py)
- [gs_quant/mcp/middleware.py](gs_quant/mcp/middleware.py)

</details>



The `gs-quant` library provides experimental support for the **Model Context Protocol (MCP)** and **Claude Skills**, enabling Large Language Model (LLM) agents to interact directly with Goldman Sachs' quantitative finance tools. These integrations bridge the gap between natural language prompts and the execution of complex financial operations.

### Overview of Integration Layers

The integration consists of two primary components:
1.  **MCP Server**: A standardized interface based on [FastMCP](https://github.com/jlowin/fastmcp) that exposes `gs-quant` functions as "tools" that agents can call.
2.  **Claude Skills**: A set of specialized instruction sets and examples (in `SKILL.md` format) that teach agents how to utilize the `gs-quant` SDK effectively for tasks like portfolio construction and risk analysis.

### System Architecture: Language to Code

The following diagram illustrates how a natural language request from a user is transformed into a structured tool call executed by the `gs-quant` MCP server.

**Figure 1: MCP Tool Execution Flow**
```mermaid
graph TD
    User["User (Natural Language)"] --> Agent["LLM Agent (Claude/Copilot)"]
    Agent -- "mcp:call_tool" --> FastMCP["FastMCP Client"]
    FastMCP -- "StreamableHttpTransport" --> MCPServer["gs_quant.mcp.server"]
    
    subgraph "MCP Server Internals"
        MCPServer --> Auth["Auth Middleware"]
        Auth --> Registry["Tool Registry"]
        Registry --> ToolFunc["@mcp_tool function"]
    end

    ToolFunc --> GSSession["GsSession (Marquee API)"]
    GSSession --> Marquee["Marquee Platform"]
```
**Sources:** [gs_quant/mcp/README.md:6-16](), [gs_quant/mcp/client.py:123-129](), [gs_quant/mcp/middleware.py:36-42]()

### MCP Server Integration

The MCP server is the execution engine for AI agents. It features:
*   **Authentication Modes**: Supports `local` mode for single-user desktop environments and `passthrough` mode for multi-user remote deployments [gs_quant/mcp/middleware.py:36-84]().
*   **Dependency Injection**: Automatically injects `GsSession` and user profiles into tool functions using `depends_user_session` and `depends_user_profile` [gs_quant/mcp/dependencies.py:25-45]().
*   **Tool Discovery**: Automatically scans packages for functions decorated with `@mcp_tool` [gs_quant/mcp/__main__.py:60-67]().

For detailed configuration, CLI options, and tool registration, see [MCP Server](#8.1).

### Claude Skills Integration

Skills provide the "knowledge" layer for LLMs. Instead of just having access to raw tools, skills provide context on how to chain `gs-quant` operations together.

**Figure 2: Skill-Based Agent Knowledge Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Req["'Build a tech portfolio'"]
    end

    subgraph "Code Entity Space"
        Skill["gs-quant-overview.skill"]
        GSS["GsSession.use()"]
        Inst["Instrument Resolution"]
        Port["Portfolio.resolve()"]
    end

    NL_Req -.-> Skill
    Skill --> GSS
    Skill --> Inst
    Skill --> Port
```
**Sources:** [.claude/skills/README.md:1-13](), [gs_quant/mcp/README.md:208-215]()

Key features of the skills system include:
*   **Skill Installer**: A dedicated CLI to install skills globally or at a project level [gs_quant/mcp/README.md:6-10]().
*   **Bundled Knowledge**: Pre-written skills covering `GsSession` setup, instrument resolution, and pricing contexts.

For details on the `SKILL.md` format and installer usage, see [Claude Skills](#8.2).

### Summary Table: MCP vs. Skills

| Feature | MCP Server (`gs_quant.mcp`) | Claude Skills (`gs_quant.skills`) |
| :--- | :--- | :--- |
| **Primary Role** | Execution (The "Hands") | Context/Guidance (The "Brain") |
| **Technology** | FastMCP, Streamable HTTP | Markdown (`SKILL.md`), Claude Code |
| **Auth Handling** | `LocalUserAuthMiddleware` / `RemoteUserAuthMiddleware` | Instructions on `GsSession` config |
| **Discovery** | `registry_discover_tools` | `python -m gs_quant.skills install` |

**Sources:** [gs_quant/mcp/__main__.py:145-153](), [gs_quant/mcp/middleware.py:36-84](), [.claude/skills/README.md:1-13]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 2 Quick Start · fetched 2026-11-13 -->

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [docs/CLAUDE_CODE_SETUP.md](docs/CLAUDE_CODE_SETUP.md)
- [docs/CURSOR_SETUP.md](docs/CURSOR_SETUP.md)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [docs/WINDSURF_SETUP.md](docs/WINDSURF_SETUP.md)
- [docs/img/cc_command.png](docs/img/cc_command.png)
- [docs/img/cc_connected.png](docs/img/cc_connected.png)
- [docs/img/cursor_tut.png](docs/img/cursor_tut.png)
- [docs/img/skills.png](docs/img/skills.png)
- [docs/img/windsurf_tut.png](docs/img/windsurf_tut.png)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)

</details>



This guide gets you running **n8n-mcp** in under 5 minutes with the most common setup paths: local stdio mode with `npx n8n-mcp`, Docker for isolated production deployment, and quick integration with Claude Desktop. It covers initial setup, configuration, verification, and a basic overview of internal data flows.

You will:
- Run the MCP server (`N8NDocumentationMCPServer`) in stdio or HTTP mode
- Connect Claude Desktop via stdio transport (preferred local integration)
- Deploy a Docker container for production use
- Understand core MCP tool categories and how to enable n8n workflow management tools

For detailed deployment, multi-tenant setup, and production considerations, see the [Deployment Guide](#3).

---

## Prerequisites

| Method             | Requirements         | Best For                        |
|--------------------|---------------------|--------------------------------|
| **npx** (Recommended) | Node.js 16+           | Quick local setup, latest version|
| **Docker**          | Docker installed     | Isolated, reproducible deployments |
| **Local Dev**       | Node.js 16+, Git     | Development, source code changes  |

**Claude Desktop:** Required for all methods to use AI-driven workflow assistance. Download from [claude.ai/download](https://claude.ai/download).

Sources: [README.md:56-122](), [package.json:14-18](), [package.runtime.json:1-24]()

---

## Deployment Methods

### Method 1: npx (Fastest Local Installation)

Run without installing anything permanently. This downloads and runs the MCP server on demand, ideal for quick tests or local development [README.md:68-69]().

```bash
# Run the server locally for stdio communication
npx n8n-mcp
```

What happens internally:
- Downloads `n8n-mcp` package from npm.
- Starts `N8NDocumentationMCPServer` in stdio mode processing JSON-RPC over stdin/stdout.
- Uses a pre-built SQLite database (`data/nodes.db`) backing the node repository and templates.
- Exposes core documentation tools for node info and template searching.

**Claude Desktop example config:**
```json
{
  "mcpServers": {
    "n8n-mcp": {
      "command": "npx",
      "args": ["n8n-mcp"],
      "env": {
        "MCP_MODE": "stdio",
        "LOG_LEVEL": "error",
        "DISABLE_CONSOLE_OUTPUT": "true"
      }
    }
  }
}
```

- `MCP_MODE=stdio` enables stdio transport in the MCP entrypoint.
- `DISABLE_CONSOLE_OUTPUT=true` disables console logs that would break the JSON-RPC stream.
- `LOG_LEVEL=error` minimizes log noise.

Sources: [README.md:59-112](), [package.json:14-18](), [src/mcp/index.ts:63-173]()

---

### Method 2: Docker (Production-Ready)

The official container image bundles all dependencies with native `better-sqlite3` support and multi-arch (amd64/arm64) builds [README.md:121-173]().

```bash
docker pull ghcr.io/czlonkowski/n8n-mcp:latest

docker run -i --rm \
  -e MCP_MODE=stdio \
  -e LOG_LEVEL=error \
  -e DISABLE_CONSOLE_OUTPUT=true \
  ghcr.io/czlonkowski/n8n-mcp:latest
```

**Claude Desktop Docker config:**
```json
{
  "mcpServers": {
    "n8n-mcp": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm", "--init",
        "-e", "MCP_MODE=stdio",
        "-e", "LOG_LEVEL=error",
        "-e", "DISABLE_CONSOLE_OUTPUT=true",
        "ghcr.io/czlonkowski/n8n-mcp:latest"
      ]
    }
  }
}
```

Details:
- `-i` enables interactive mode for stdio.
- `--init` enables proper signal handling for graceful shutdown (fixes issues with signal traps).
- Image size ~280MB, optimized with zero n8n runtime dependencies [package.runtime.json:1-24]().

Sources: [README.md:121-215](), [package.runtime.json:1-24](), [src/mcp/index.ts:166-170]()

---

### Method 3: Local Development (From Source)

Clone and build the project to modify or extend it [README.md:59-112]().

```bash
git clone https://github.com/czlonkowski/n8n-mcp.git
cd n8n-mcp

npm install
npm run build
npm run rebuild

# Run in stdio mode (local integration)
npm start
```

**Claude Desktop config:**
```json
{
  "mcpServers": {
    "n8n-mcp": {
      "command": "node",
      "args": ["/absolute/path/to/n8n-mcp/dist/mcp/index.js"],
      "env": {
        "MCP_MODE": "stdio",
        "LOG_LEVEL": "error",
        "DISABLE_CONSOLE_OUTPUT": "true"
      }
    }
  }
}
```

**Note:** Use absolute paths to the compiled JS entry point.

Build commands details:
- `npm run build`: Compile TypeScript [package.json:18-27]()
- `npm run rebuild`: Rebuild SQLite node database [package.json:21-25]()
- Run server with `npm start` launching `dist/mcp/index.js` [package.json:26]()

Sources: [README.md:59-112](), [package.json:17-104]()

---

## Architecture: Stdio Mode Data Flow

```mermaid
graph TB
  subgraph "Claude_Desktop"
    ClaudeUI["Claude UI"]
    MCPClient["MCP Client SDK"]
  end

  subgraph "n8n-mcp_Server"
    MCPEntry["dist/mcp/index.js (entry)"]
    StdTransport["StdioServerTransport"]
    MCPServer["N8NDocumentationMCPServer"]
    ToolRegistry["n8nDocumentationToolsFinal"]
    NodeRepo["NodeRepository"]
    TemplateSvc["TemplateService"]
    DBAdapter["DatabaseAdapter"]
    NodesDB[("data/nodes.db (SQLite)")]
  end

  ClaudeUI --> MCPClient
  MCPClient -->|"JSON-RPC over stdin/stdout"| StdTransport
  StdTransport --> MCPServer
  MCPServer --> ToolRegistry
  ToolRegistry --> NodeRepo
  ToolRegistry --> TemplateSvc
  NodeRepo --> DBAdapter
  TemplateSvc --> DBAdapter
  DBAdapter --> NodesDB
```

Explanation:
- Claude Desktop uses `MCP Client SDK` to formulate MCP tool calls.
- Calls are sent as JSON-RPC messages over stdio streams.
- `StdioServerTransport` deserializes and dispatches requests to `N8NDocumentationMCPServer`.
- Tools such as `search_nodes`, `get_node_info`, or `search_templates` query the `NodeRepository` or `TemplateService`.
- These services interface with the SQLite database via `DatabaseAdapter`.
- Responses are serialized back and returned over stdio to Claude.

**Important:** Console log output must be disabled (`DISABLE_CONSOLE_OUTPUT=true`) to avoid corrupting stdio JSON streams.

Sources: [src/mcp/server.ts:1-200](), [src/mcp/index.ts:60-164](), [data/nodes.db:30-80]()

---

## Configuration File Location for Claude Desktop

To integrate with Claude Desktop, modify its `claude_desktop_config.json` file located at:

```bash
# macOS
~/Library/Application Support/Claude/claude_desktop_config.json

# Windows
%APPDATA%\Claude\claude_desktop_config.json

# Linux
~/.config/Claude/claude_desktop_config.json
```

After changes, restart Claude Desktop to apply configuration.

Sources: [docs/README_CLAUDE_SETUP.md:95-107]()

---

## Verify Installation

### Step 1: Check MCP Server Connection

- Open Claude Desktop.
- Look for `n8n-mcp` in the MCP servers list (plug icon).
- Confirm no errors appear on startup.

### Step 2: List Available Tools

Ask Claude conversationally:
```
"What tools do you have available from n8n-mcp?"
```

Expected: Tools such as `search_nodes`, `get_node`, and `search_templates` are available, indicating the core 23 documentation tools are registered.

### Step 3: Execute a Sample Query

Try:
```
"Use search_nodes to find all Slack nodes"
```

Response: MCP server queries SQLite FTS5-powered database and returns matching nodes.

Sources: [README.md:12-28](), [src/mcp/tools.ts:10-30](), [data/nodes.db:30-80]()

---

## Tool Categories and Code Entity Mapping

The MCP server provides two main sets of tools:

```mermaid
graph LR
  subgraph "Documentation_Space"
    DocTools["n8nDocumentationToolsFinal (src/mcp/tools.ts)"]
    NodeRepo["NodeRepository (database/node-repository.ts)"]
    TemplateSvc["TemplateService (templates/template-service.ts)"]
  end

  subgraph "Management_Space"
    MgmtTools["n8nManagementTools (src/mcp/tools-n8n-manager.ts)"]
    ApiClient["N8nApiClient (src/mcp/n8n-api-client.ts)"]
    DiffEngine["WorkflowDiffEngine (src/services/workflow-diff-engine.ts)"]
  end

  DocTools --> NodeRepo
  DocTools --> TemplateSvc
  MgmtTools --> ApiClient
  MgmtTools --> DiffEngine
```

- **Documentation tools** give read-only access to node metadata, documentation, and templates. Available by default in all modes.
- **Management tools** require environment variables `N8N_API_URL` and `N8N_API_KEY` for workflow CRUD, execution, and validation against a live n8n instance. Enable via configuration to unlock 13 additional tools.

Sources: [src/mcp/tools.ts:8-30](), [src/mcp/tools-n8n-manager.ts:1-20](), [src/mcp/server.ts:25-35]()

---

## Enabling n8n API Management Tools (Optional)

To manage n8n workflows via MCP, your server must be configured with valid n8n API credentials.

For **npx/local**:

```json
{
  "env": {
    "N8N_API_URL": "https://your-n8n-instance.com",
    "N8N_API_KEY": "your-n8n-api-key"
  }
}
```

For **Docker**, add environment variables:

```bash
docker run -e N8N_API_URL=https://your-n8n-instance.com \
           -e N8N_API_KEY=your-n8n-api-key \
           ...
```

This enables additional tools like `n8n_create_workflow`, `n8n_update_partial_workflow`, and others that allow creating, updating, executing, and validating workflows remotely.

Sources: [README.md:168-194](), [src/config/n8n-api.ts:1-20](), [src/mcp/server.ts:30-40]()

---

## Common Issues and Fixes

| Issue                               | Diagnosis                          | Fix/Workaround                                           |
|-----------------------------------|----------------------------------|----------------------------------------------------------|
| Server not appearing in Claude    | Config file JSON invalid, or path is relative | Validate JSON with `jq`. Use absolute paths in Claude config [README.md:114-119]() |
| JSON-RPC communication errors     | Console logs corrupt stdio stream| Set `LOG_LEVEL=error` and `DISABLE_CONSOLE_OUTPUT=true` to suppress logs [README.md:74-75]() |
| Database file missing             | SQLite database not found at `NODE_DB_PATH` | Ensure `data/nodes.db` exists or set correct `NODE_DB_PATH` [.env.example:7-11]() |
| Node.js version incompatibility  | `TransformStream not defined` in Claude | Upgrade to Node.js 18+ (Claude Desktop requires Node 18+) [docs/README_CLAUDE_SETUP.md:170-180]() |

Sources: [README.md:200-215](), [CHANGELOG.md:13-17](), [.env.example:7-11]()

---

This completes the quick start to running **n8n-mcp** with common setup paths, integrating with Claude Desktop locally or via Docker, and enabling full documentation and management tooling access for workflow automation.

For advanced deployment strategies, HTTP mode, multi-tenant support, and cloud hosting, see the detailed [Deployment Guide](#3).

Sources:
- [README.md:56-122]()
- [package.json:14-18]()
- [package.runtime.json:1-24]()
- [src/mcp/index.ts:63-173]()
- [src/mcp/server.ts:1-200]()
- [src/mcp/tools.ts:8-30]()
- [src/mcp/tools-n8n-manager.ts:1-20]()
- [data/nodes.db:30-80]()
- [docs/README_CLAUDE_SETUP.md:90-217]()
- [docs/HTTP_DEPLOYMENT.md:3-230]()
- [.env.example:1-124]()
- [CHANGELOG.md:10-16]()

---


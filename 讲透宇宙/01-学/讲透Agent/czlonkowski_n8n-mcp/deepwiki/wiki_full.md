# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)

</details>





## Purpose and Scope

**n8n-mcp** is a Model Context Protocol (MCP) server that provides AI assistants with comprehensive access to n8n documentation and workflow management capabilities. It bridges n8n's workflow automation platform with AI models, enabling these assistants to search node documentation, validate workflow configurations, and manage workflows by interacting with the n8n API. The project encompasses:

- A database of **1,236 nodes** (combining core and community nodes)
- **23 documentation tools** for node discovery, exploration, and detailed information retrieval
- **13 management tools** to interface with live n8n instances for workflow and execution control

This design supports both local and remote AI assistant interactions with full-featured node knowledge and management capabilities.

The scope covers both **build-time** processes that extract and prepare node metadata, and **runtime** services that expose tools via MCP over stdio or HTTP transport, enabling AI-driven workflow automation and developer assistance. [README.md:12-25](), [src/mcp/server.ts:80-190]()

## System Architecture

The n8n-mcp architecture separates concerns into several layers and subsystems, facilitating modularity, extensibility, and performance.

**High-Level Component Diagram**

```mermaid
graph TB
    subgraph "ClientLayer"
        Claude["Claude Desktop<br/>MCP Client"]
        Browser["Web Browser<br/>HTTP Client"]
        Script["Custom Scripts<br/>MCP Consumers"]
    end

    subgraph "TransportLayer"
        StdIO["STDIO Transport<br/>StdioServerTransport"]
        HTTP["HTTP Transport<br/>Express & SSE"]
        SessionMgr["SingleSessionHTTPServer<br/>Session Management<br/>src/http-server-single-session.ts"]
    end

    subgraph "CoreMCPServer"
        MCPServer["N8NDocumentationMCPServer<br/>src/mcp/server.ts"]
        subgraph "ToolsCategory"
            DocTools["Documentation Tools<br/>23 tools<br/>src/mcp/tools.ts"]
            MgmtTools["Management Tools<br/>13 tools<br/>src/mcp/tools-n8n-manager.ts"]
        end
        subgraph "ValidationServices"
            WorkflowValidator["WorkflowValidator<br/>src/services/workflow-validator.ts"]
            EnhancedValidator["EnhancedConfigValidator<br/>src/services/enhanced-config-validator.ts"]
            ExprValidator["ExpressionValidator<br/>src/services/expression-validator.ts"]
            DiffEngine["WorkflowDiffEngine<br/>src/services/workflow-diff-engine.ts"]
        end
        subgraph "SupportingServices"
            NodeRepo["NodeRepository<br/>src/database/node-repository.ts"]
            TemplateService["TemplateService<br/>src/templates/template-service.ts"]
            N8nApiClient["N8nApiClient<br/>src/utils/n8n-api-client.ts"]
            WorkflowAutoFixer["WorkflowAutoFixer<br/>src/services/workflow-auto-fixer.ts"]
        end
    end

    subgraph "DataLayer"
        NodesDB[("nodes.db<br/>SQLite DB<br/>1,236 nodes + 2,709 templates<br/>FTS5 full-text search")]
    end

    subgraph "ExternalSystems"
        N8nInstance["n8n Instance<br/>Workflow Engine"]
        N8nAPI["n8n REST API<br/>/workflows, /executions, /credentials"]
    end

    Claude -->|stdio mode| StdIO
    Browser -->|HTTP mode| HTTP
    Script -->|stdio or HTTP| StdIO
    Script -->|stdio or HTTP| HTTP

    StdIO --> MCPServer
    HTTP --> SessionMgr
    SessionMgr --> MCPServer

    MCPServer --> DocTools
    MCPServer --> MgmtTools

    DocTools --> WorkflowValidator
    DocTools --> EnhancedValidator
    DocTools --> ExprValidator

    MgmtTools --> N8nApiClient
    MgmtTools --> DiffEngine

    WorkflowValidator --> EnhancedValidator
    WorkflowValidator --> ExprValidator

    NodeRepo --> NodesDB
    TemplateService --> NodesDB

    N8nApiClient --> N8nAPI
    N8nAPI --> N8nInstance
```

Key architectural insights:

- **Dual Transport Layer**: Supports synchronous stdio transport (e.g., Claude Desktop) and HTTP transport with session management for scalable web clients or SaaS. [src/mcp/index.ts:20-40]()
- **Two Main Tool Categories**:
  - **Documentation Tools**: 23 tools providing static node documentation, validation, and template discovery.
  - **Management Tools**: 13 tools enabling n8n instance management via REST API (including workflow CRUD, executions, versioning, and auto-fix). [src/mcp/tools.ts:10-50](), [src/mcp/tools-n8n-manager.ts:10-40]()
- **Node Knowledge Storage**: An SQLite database named `nodes.db` contains rich metadata for 1,236 nodes and 2,709 workflow templates, indexed with FTS5 for performant search. [data/nodes.db]()
- **Validation Subsystem**: Layered validators ensure workflow correctness, leveraging node property filtering, expression validation, and diff-based patching. [src/services/workflow-validator.ts:10-80](), [src/services/enhanced-config-validator.ts:15-70]()
- **Template and Example Services**: Offer curated workflow templates for workflow bootstrapping, filtered by metadata and complexity. [src/templates/template-service.ts:10-50]()

**Sources:** [src/mcp/server.ts:1-190](), [src/mcp/tools.ts:1-55](), [src/mcp/tools-n8n-manager.ts:1-45](), [README.md:12-25](), [data/nodes.db:1-160]()

## Core Components

### MCP Server

The `N8NDocumentationMCPServer` class in `src/mcp/server.ts` is the core MCP server implementation that:

- Performs **protocol negotiation** to ensure client compatibility. [src/mcp/server.ts:45-48]()
- Manages **tool registration** for the 36 total tools (23 documentation, 13 management).
- Initializes the **SQLite database connection**, utilizing a shared database pool for efficiency and memory leak prevention. [src/mcp/server.ts:120-150]()
- Handles **client requests** via the MCP protocol and routes them to appropriate tool handlers.
- Supports multi-tenant context when provided with `InstanceContext`.
- Integrates an **early error logger** to capture initialization or runtime anomalies.
- Allows injection of **additional host-specific tools** for extended functionality. [src/mcp/server.ts:170-250]()

This class also manages caching, instance context awareness for multi-tenancy, and version management for nodes.

---

### Database System

The persistent knowledge base is stored in an SQLite database (`nodes.db`) containing:

- 1,236 node records (combining core and community nodes as verified, with detailed metadata).
- 2,709 workflow templates with compressed JSON content and searchable metadata.
- Full-text search optimized with SQLite's FTS5 extension on node names and descriptions.

The database abstraction uses a **universal adapter pattern** supporting:

| Component             | Role                                   | Implementation Detail                    |
|-----------------------|---------------------------------------|----------------------------------------|
| `DatabaseAdapter`      | Abstracts actual DB driver             | Includes methods for queries and FTS5  |
| `BetterSQLite3Adapter` | Native binding adapter (fast, stable) | Uses `better-sqlite3` Node.js binding   |
| `SQLJSAdapter`         | Pure JS fallback adapter               | Uses `sql.js` WebAssembly SQLite       |
| `SharedDatabaseState`  | Manages singleton shared DB connection| Prevents memory leaks during hot reloads|

**Data database** and adapter located in `src/database/`. [src/database/database-adapter.ts:10-70](), [src/database/shared-database.ts:1-40]()

---

### Node Processing Pipeline (Build-Time)

Nodes are processed during build and database rebuild with the following pipeline (see `scripts/rebuild.ts`):

```mermaid
graph LR
  NPM["n8n NPM packages<br/>n8n-nodes-base, @n8n/n8n-nodes-langchain"]
  Loader["NodeLoader<br/>src/loaders/node-loader.ts"]
  Parser["NodeParser<br/>src/parsers/node-parser.ts"]
  PropExtractor["PropertyExtractor<br/>src/parsers/property-extractor.ts"]
  DocsMapper["DocsMapper<br/>src/mappers/docs-mapper.ts"]
  Repo["NodeRepository saver<br/>src/database/node-repository.ts"]
  DB["SQLite DB<br/>nodes.db"]

  NPM --> Loader
  Loader --> Parser
  Parser --> PropExtractor
  PropExtractor --> DocsMapper
  DocsMapper --> Repo
  Repo --> DB
```

This pipeline extracts node metadata, operations, validation rules, and documentation, storing them in a compressed and enriched SQLite database for runtime usage.

**Sources:** [src/loaders/node-loader.ts:1-20](), [src/parsers/node-parser.ts:1-80](), [src/mcp/server.ts:100-160]()

---

## Data Flow: Build Time vs Runtime

The system distinctly separates its build-time heavy extraction from runtime serving:

```mermaid
graph TB
    subgraph "BUILD TIME (npm run rebuild)"
        B_Start["Start: scripts/rebuild.ts"]
        B_Load["Load n8n npm packages"]
        B_Parse["Parse 1,236 nodes & community nodes"]
        B_Templates["Fetch 2,709 workflow templates"]
        B_DB["Write nodes.db including docs & templates"]
        B_Start --> B_Load --> B_Parse --> B_DB
        B_Templates --> B_DB
    end

    subgraph "RUNTIME (Server)"
        R_Start["MCP Server Start"]
        R_Init["Async DB initialization"]
        R_Tools["Serve 36 MCP tools via MCP protocol"]
        R_Request["Handle requests over stdio or HTTP"]
        R_Start --> R_Init --> R_Tools --> R_Request
    end

    B_DB -.->|"Deployment bundle includes nodes.db"| R_Init
```

Build-time results in a static database snapshot which the runtime MCP server consumes to answer AI assistant queries efficiently.

**Sources:** [src/scripts/rebuild.ts](), [src/mcp/server.ts:120-160](), [package.json:21-24]()

---

## Key Features and Capabilities

### 1. Node Documentation and Metadata Access

- **1,236 nodes** encompassing both core and community contributions.
- Rich metadata coverage: ~99% node properties, 63.6% operation coverage.
- **265 AI tool variants** identified with enhanced documentation.
- Tools for searching nodes via keywords, categories, AI capabilities, and examples.
- Detailed retrieval of node properties in minimal, standard, or full detail levels with version info.
- Support for tooling variants that provide tailored user guidance.

These features allow AI users to deeply understand node capabilities, speeding up workflow design.

**Sources:** [README.md:18-24](), [src/mcp/server.ts:80-180]()

---

### 2. Validation System

Multi-layer validation for node configurations and workflows includes:

- `WorkflowValidator`: Checks workflow structure and node connection integrity.
- `EnhancedConfigValidator`: Operation-aware parameter validation, supporting different validation profiles.
- `ExpressionValidator`: Validates n8n expression syntax correctness.
- Supports multi-stage validation progression (`minimal` → `full`) for interactive AI collaboration.
- Validation errors are structured and communicated clearly to clients.

These validators are tightly integrated into documentation and management tools to ensure correctness before executing workflows.

**Sources:** [src/services/workflow-validator.ts:10-60](), [src/services/enhanced-config-validator.ts:10-70](), [src/services/expression-validator.ts:30-50]()

---

### 3. Workflow and Instance Management

- 13 management tools allow AI to **CRUD workflows**, manage **executions**, **version control**, and perform **auto-fixes**.
- Supports partial updates via a detailed **workflow diff engine** enabling patch operations including sophisticated regex find/replace.
- Provides audit capabilities detecting potential security issues:
  - Hardcoded secret patterns in workflows and credentials.
  - Public/unauthenticated webhooks.
- Integration with n8n REST API for live instance control and metadata synchronization.
- Supports multi-instance and multi-tenant modes.

These capabilities empower AI to not only understand but also safely and efficiently operate live workflow environments.

**Sources:** [src/mcp/tools-n8n-manager.ts:1-50](), [CHANGELOG.md:14-15, 74-79](), [src/mcp/server.ts:190-230]()

---

### 4. Template Management and Example Services

- Houses **2,709 workflow templates** with rich metadata.
- Provides 4 search modes for templates: by keyword, nodes, task, and metadata.
- Templates are scored by complexity and filtered for audience and setup time.
- Supplies ranked real-world example configurations extracted from popular workflows.
- Templates are compressed and stored in the SQLite database for fast retrieval.

This library fuels AI-driven template discovery and reuse for rapid workflow construction.

**Sources:** [src/templates/template-service.ts:1-40](), [README.md:23-27]()

---

### 5. Multi-Tenant and Additional Tooling Support

- Allows multi-tenant isolation with per-tenant instance context and session management, especially on HTTP server deployments.
- Supports injection of **custom additional tools** through `additionalTools` option for host-specific extensions (e.g., tenant registry or credential management).
- Early error logging and telemetry subsystems track server use and reliability.

**Sources:** [src/types/instance-context.ts:10-50](), [src/mcp/server.ts:180-230]()

---

## Summary Table of Characteristics

| Feature                     | Description                                        | Code Locations                     |
|-----------------------------|--------------------------------------------------|----------------------------------|
| Node Knowledge Base          | 1,236 nodes with detailed metadata and doc       | `nodes.db`, `src/database/`       |
| Documentation Tools          | 23 tools for search, retrieval, validation        | `src/mcp/tools.ts`                |
| Management Tools            | 13 tools for n8n workflow and execution management | `src/mcp/tools-n8n-manager.ts`    |
| Validation Framework         | Workflow + config + expression validation         | `src/services/workflow-validator.ts`<br>`src/services/enhanced-config-validator.ts` |
| Runtime Protocol             | MCP over stdio or HTTP with session and auth      | `src/mcp/server.ts`<br>`src/http-server-single-session.ts` |
| Database Adapter             | Abstract adapter supporting better-sqlite3/sql.js| `src/database/database-adapter.ts` |
| Template System              | 2,709 templates with multi-mode search            | `src/templates/template-service.ts` |
| Workflow Diff Engine         | Partial workflow patching with find/replace       | `src/mcp/handlers-workflow-diff.ts` |
| Multi-Tenant Support         | Tenant isolation, instance context, session mgr   | `src/types/instance-context.ts`   |

---

## Conclusion

n8n-mcp is a sophisticated MCP server implementation built to provide AI-enabled documentation, validation, and management of n8n workflows through a comprehensive node knowledge database and extensive toolset. Its dual transport support, rich validation layers, and integration with the n8n API make it a foundational system for advanced AI-driven workflow automation and assistance.

---

**Sources:**  
[src/mcp/server.ts:1-190](), [src/mcp/tools.ts:1-55](), [src/mcp/tools-n8n-manager.ts:1-45](), [src/services/workflow-validator.ts:10-70](), [src/services/enhanced-config-validator.ts:10-70](), [src/templates/template-service.ts:1-40](), [src/database/database-adapter.ts:10-70](), [src/database/shared-database.ts:1-40](), [README.md:12-60](), [CHANGELOG.md:12-40](), [data/nodes.db:1-160]()

---

# Page: Quick Start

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

# Page: Deployment Guide

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/workflows/docker-build-fast.yml](.github/workflows/docker-build-fast.yml)
- [.github/workflows/docker-build-n8n.yml](.github/workflows/docker-build-n8n.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CLAUDE.md](CLAUDE.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.railway](Dockerfile.railway)
- [dist/http-server-single-session.d.ts.map](dist/http-server-single-session.d.ts.map)
- [dist/http-server-single-session.js](dist/http-server-single-session.js)
- [dist/http-server-single-session.js.map](dist/http-server-single-session.js.map)
- [docker-compose.buildkit.yml](docker-compose.buildkit.yml)
- [docker-compose.n8n.yml](docker-compose.n8n.yml)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/N8N_DEPLOYMENT.md](docs/N8N_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [railway.json](railway.json)
- [scripts/build-optimized.sh](scripts/build-optimized.sh)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-docker-optimization.sh](scripts/test-docker-optimization.sh)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server-single-session.ts](src/http-server-single-session.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)
- [tests/unit/http-server-n8n-mode.test.ts](tests/unit/http-server-n8n-mode.test.ts)
- [tests/unit/http-server-session-management.test.ts](tests/unit/http-server-session-management.test.ts)

</details>



This page provides an overview of the n8n-mcp deployment options and guides you in choosing the appropriate deployment method based on your use case, preferred infrastructure, and environment. It also explains the choice between stdio and HTTP modes, the transport mechanisms involved, and the core components that support deployment.

For detailed instructions on each deployment target and setup, please visit the child pages:

- [Docker Deployment](#3.1) — Deploy using Docker and docker-compose, including multi-architecture builds, adapter selection (better-sqlite3 vs sql.js), volume configuration, and the `docker-entrypoint.sh` script.
- [Local Development Setup](#3.2) — Set up n8n-mcp locally with npm, covering database initialization, environment variables, and stdio mode usage.
- [HTTP Server Deployment](#3.3) — Deploy the HTTP server with authentication, rate limiting, and reverse proxy setup (nginx, Caddy). Covers TRUST_PROXY and URL detection.
- [Railway Platform Deployment](#3.4) — One-click deployment on Railway platform with automatic HTTPS and environment variable configuration.
- [n8n Integration Setup](#3.5) — Configure n8n-mcp to manage n8n instances using API credentials, enabling management tools and the MCPNode integration for n8n workflows.

---

## Choosing a Deployment Method

Selecting the right deployment approach depends on your intended usage and infrastructure preferences. The decision tree below helps guide your choice:

```mermaid
graph TD
    Start["Need to deploy n8n-MCP"]
    
    Start --> UseCase{"What's your<br/>primary use case?"}
    
    UseCase -->|"Local AI Assistant<br/>(Claude Desktop)"| Local["Use npx for zero installation"]
    UseCase -->|"Development /<br/>Contributing"| Dev["Local Development Setup"]
    UseCase -->|"Production /<br/>Remote access"| Prod{"Infrastructure<br/>preference?"}
    
    Prod -->|"Quick cloud deploy<br/>(no setup)"| Railway["Railway Platform<br/>One-click deploy"]
    Prod -->|"Container-based<br/>(self-hosted)"| Container{"Where to host?"}
    Prod -->|"Bare metal<br/>(VPS/dedicated)"| HTTP["HTTP Server<br/>Deployment"]
    
    Container -->|"Single server"| Docker["Docker Run or Compose"]
    Container -->|"Cloud platform"| CloudChoice{"Which platform?"}
    Container -->|"Orchestration"| K8s["Kubernetes<br/>(use Docker image)"]
    
    CloudChoice -->|"Railway"| Railway
    CloudChoice -->|"AWS/GCP/Azure"| Docker
    CloudChoice -->|"Hetzner/DigitalOcean"| Docker
    
    Local --> NpxDetails["See README Quick Start"]
    Dev --> DevDetails["See section 3.2 Local Development Setup"]
    Railway --> RailwayDetails["See section 3.4 Railway Platform Deployment"]
    Docker --> DockerDetails["See section 3.1 Docker Deployment"]
    K8s --> DockerDetails
    HTTP --> HTTPDetails["See section 3.3 HTTP Server Deployment"]
    
    style Start fill:#e1f5ff
    style Local fill:#e8f5e9
    style Railway fill:#fff4e1
    style Docker fill:#e8f5e9
    style Dev fill:#ffe1e1
    style HTTP fill:#e8f5e9
```

---

## Deployment Options Comparison

| Method          | Use Case                   | Setup Time         | Prerequisites          | Best For                          |
|-----------------|----------------------------|--------------------|-----------------------|----------------------------------|
| **npx**         | Local Claude Desktop        | < 1 minute         | Node.js               | Quick start, testing, single-user|
| **Docker**      | Production, self-hosted     | 2-5 minutes        | Docker                | Multi-user, container environments|
| **Local Dev**   | Development, contribution   | 5-10 minutes       | Node.js, Git          | Code changes, debugging           |
| **Railway**     | Cloud deployment            | 3-5 minutes        | Railway account       | Zero-maintenance cloud hosting    |
| **HTTP Server** | VPS / bare metal            | 10-15 minutes      | Node.js, reverse proxy| Custom infrastructure, full control|

---

### Feature Availability by Deployment Method

| Feature                    | npx | Docker | Local Dev | Railway | HTTP Server |
|----------------------------|-----|--------|-----------|---------|-------------|
| stdio mode (Claude Desktop) | ✅  | ✅     | ✅        | ❌      | ❌          |
| HTTP mode (remote access)   | ❌  | ✅     | ✅        | ✅      | ✅          |
| Multi-tenant support        | ❌  | ✅     | ✅        | ✅      | ✅          |
| Database customization      | ❌  | Limited| ✅        | Limited | ✅          |
| Auto-updates               | ✅  | Via CI/CD | Manual  | ✅      | Manual      |
| Pre-built database         | ✅  | ✅     | ❌ (build on startup) | ✅ | ❌ (build on startup)|

Sources: [Dockerfile:37-43](), [src/http-server.ts:50-110](), [docs/HTTP_DEPLOYMENT.md:15-46](), [docs/RAILWAY_DEPLOYMENT.md:5-18]()

---

## Transport Modes

n8n-mcp supports two primary communication transport modes that affect how clients connect to the server: stdio and HTTP. These transports are implemented using the MCP SDK abstractions.

```mermaid
graph TB
    subgraph "MCP Clients"
        ClaudeDesktop["Claude Desktop<br/>Local Process"]
        N8NClient["n8n MCP Node Client"]
        RemoteClients["Remote HTTP Clients<br/>(e.g., mcp-remote bridge)"]
    end
    
    subgraph "Transport Implementations"
        StdioTransport["StdioServerTransport<br/>@modelcontextprotocol/sdk"]
        StreamableHTTP["StreamableHTTPServerTransport<br/>POST /mcp"]
        SSETransport["SSEServerTransport<br/>GET /mcp with text/event-stream"]
    end
    
    subgraph "HTTP Server Layer"
        SingleSession["SingleSessionHTTPServer<br/>src/http-server-single-session.ts"]
        ExpressApp["Express App<br/>Port 3000 (default)"]
    end
    
    subgraph "Core Server"
        MCPServer["N8NDocumentationMCPServer<br/>src/mcp/server.ts"]
        ToolRegistry["Tool Registry<br/>23 Documentation + 13 Management Tools"]
    end
    
    ClaudeDesktop -->|"stdin/stdout pipes"| StdioTransport
    N8NClient -->|"HTTP POST /mcp"| StreamableHTTP
    RemoteClients -->|"GET /mcp (Accept: text/event-stream)"| SSETransport
    
    StdioTransport --> MCPServer
    StreamableHTTP --> SingleSession
    SSETransport --> SingleSession
    SingleSession --> ExpressApp
    ExpressApp --> MCPServer
    
    MCPServer --> ToolRegistry
```

Sources: [src/mcp/index.ts:147-185](), [src/http-server-single-session.ts:1-150](), [docs/HTTP_DEPLOYMENT.md:120-135]()

---

### stdio Mode

stdio mode provides direct inter-process communication suitable for local AI assistants like Claude Desktop.

- **Configured by:** `MCP_MODE=stdio`
- **Transport:** `StdioServerTransport` from MCP SDK (`@modelcontextprotocol/sdk/server/stdio.js`)
- **Usage:** JSON-RPC over stdin/stdout streams 
- **Authentication:** None (local machine trust model)
- **Session:** Single persistent session bound to the process
- **Best for:** Local CLI, development, single-user setups

Example environment configuration:
```bash
MCP_MODE=stdio
LOG_LEVEL=info
```

This mode is initiated automatically by the MCP entry point when the mode is set to `stdio` ([src/mcp/index.ts:162-185]()).

---

### HTTP Mode

HTTP mode allows remote client connections over the network, supporting multiple transport mechanisms including standard HTTP POST and Server-Sent Events (SSE) for streaming.

- **Configured by:** `MCP_MODE=http`
- **Required:** `AUTH_TOKEN` (minimum 32 characters)
- **Default Port:** 3000
- **Host binding:** Configured via `HOST` env variable (default `0.0.0.0`)
- **Proxy support:** `TRUST_PROXY` for reverse proxy header handling
- **Transport options:**

| Transport                        | Endpoint | HTTP Method | Use Case                        |
|---------------------------------|----------|-------------|--------------------------------|
| `StreamableHTTPServerTransport` | `/mcp`   | POST        | Standard JSON-RPC requests      |
| `SSEServerTransport`             | `/mcp`   | GET         | Long-lived streaming connections |

- **Server Implementation:** `SingleSessionHTTPServer` class in `src/http-server-single-session.ts` (recommended modern server with SSE support)
- **Legacy HTTP server:** `src/http-server.ts` is deprecated due to lack of SSE support ([src/http-server.ts:1-12]())
- **Authentication:** Checked via bearer token using utilities in `src/utils/auth.ts`

Example environment configuration:
```bash
MCP_MODE=http
AUTH_TOKEN="your-secure-token-32-characters-minimum"
PORT=3000
HOST=0.0.0.0
TRUST_PROXY=1
```

The HTTP server setup includes session lifecycle management, rate limiting, and optional reverse proxy support ([src/http-server-single-session.ts:1-150]()).

---

### Transport Selection Decision Tree

```mermaid
graph TD
    Start["Select Transport Mode"]
    
    Start --> ClientType{"Client Type?"}
    
    ClientType -->|"Local AI Assistant<br/>(Claude Desktop)"| UseStdio["stdio Mode<br/>with StdioServerTransport"]
    ClientType -->|"Remote Client<br/>Network Access"| HttpModeChoice{"HTTP Transport?"}
    ClientType -->|"n8n Workflow<br/>MCP Node Client"| HttpPost["HTTP POST Mode<br/>StreamableHTTPServerTransport"]
    
    HttpModeChoice -->|"Request-Response<br/>Tool Calls"| HttpPost
    HttpModeChoice -->|"Streaming / Long-lived Connection"| SSEMode["SSE Mode<br/>SSEServerTransport"]
    
    UseStdio --> StdioConfig["Configure `MCP_MODE=stdio`"]
    HttpPost --> HttpConfig["Configure `MCP_MODE=http`, `AUTH_TOKEN`"]
    SSEMode --> HttpConfig
    
    StdioConfig --> Deploy["Deploy"]
    HttpConfig --> Deploy
```

Sources: [src/mcp/index.ts:103-185](), [src/http-server-single-session.ts:81-135](), [docs/HTTP_DEPLOYMENT.md:15-46]()

---

## Core Deployment Components

The core deployment system consists of several layers, each responsible for different aspects of application startup, request handling, and data management.

```mermaid
graph TB
    subgraph "Entrypoints"
        NPXEntry["npx n8n-mcp<br/>Package.json bin script"]
        DockerEntry["docker-entrypoint.sh<br/>Container initialization"]
    end
    
    subgraph "Server Layer"
        MCPIndex["src/mcp/index.ts<br/>Mode detection & transport init"]
        SingleSessionServer["SingleSessionHTTPServer<br/>src/http-server-single-session.ts"]
        MCPServer["N8NDocumentationMCPServer<br/>src/mcp/server.ts"]
    end
    
    subgraph "Database Layer"
        NodesDB["nodes.db<br/>SQLite FTS5 database"]
        SchemaSQL["schema-optimized.sql<br/>DB schema"]
    end
    
    subgraph "Utilities"
        AuthManager["AuthManager<br/>src/utils/auth.ts"]
        Logger["Logger<br/>src/utils/logger.ts"]
        UrlDetector["UrlDetector<br/>src/utils/url-detector.ts"]
    end
    
    NPXEntry --> MCPIndex
    DockerEntry --> MCPIndex
    
    MCPIndex --> SingleSessionServer
    MCPIndex --> MCPServer
    SingleSessionServer --> MCPServer
    
    MCPServer --> NodesDB
    
    SingleSessionServer --> AuthManager
    SingleSessionServer --> UrlDetector
```

### Component Details

| Component                 | File Location                     | Responsibility                                         |
|---------------------------|---------------------------------|-------------------------------------------------------|
| `docker-entrypoint.sh`    | `docker/docker-entrypoint.sh`    | Container initialization, user setup, env configuration|
| Mode detection and transport initialization | `src/mcp/index.ts` | Entry point that detects MCP_MODE and picks transport |
| HTTP Server               | `src/http-server-single-session.ts` | Express-based HTTP server with SSE and session management |
| MCP Server Core           | `src/mcp/server.ts`             | Core MCP protocol server handling tool routing        |
| Authentication Manager    | `src/utils/auth.ts`             | Cookie and bearer token logic, rate limiting, security|
| URL Detector              | `src/utils/url-detector.ts`     | Base URL detection and endpoint normalization          |

Sources: [Dockerfile:55-58](), [src/mcp/index.ts:90-185](), [src/http-server-single-session.ts:1-150]()

---

## Database Adapter Selection

n8n-mcp supports two SQLite adapter modes for its internal database, chosen based on the platform and build system:

| Adapter            | Performance           | Memory Usage       | Platform Support               | Build Complexity             |
|--------------------|-----------------------|--------------------|-------------------------------|-----------------------------|
| `better-sqlite3`   | Native and optimized  | Low                | Linux, macOS, Windows          | Requires python3, make, g++ |
| `sql.js`           | Wasm based, slower    | Higher             | Universal fallback (e.g., browsers, restricted env) | No native build needed      |

The default Docker image installs build tools temporarily to compile `better-sqlite3` for native performance and then removes build tools to optimize size and security ([Dockerfile:37-43]()).

```dockerfile
RUN apk add --no-cache python3 make g++ && \
    npm install --production --no-audit --no-fund && \
    apk del python3 make g++
```

Native SQLite via `better-sqlite3` is highly recommended in production to avoid memory leaks and improve query speeds.

Sources: [Dockerfile:37-43](), [Dockerfile.railway:38-44]()

---

## Environment Configuration Overview

The `.env.example` file contains a comprehensive reference of environment variables affecting deployment, transport modes, security, and multi-tenant configuration.

### Common Settings

```bash
MCP_MODE=stdio               # "stdio" (local) or "http" (network access)
LOG_LEVEL=info               # Logging verbosity: error, warn, info, debug

# HTTP server networking (only for MCP_MODE=http)
PORT=3000
HOST=0.0.0.0
TRUST_PROXY=1                # Set >0 if behind a reverse proxy

# Optional base URL to override auto-detection
BASE_URL=https://your-domain
```

### Authentication Setup

HTTP mode requires authentication for security. You can provide the token directly or via a file:

```bash
# Direct token (development)
AUTH_TOKEN="a-very-secure-token-with-min-32-chars"

# File-based token (production-friendly, e.g., Docker secrets)
AUTH_TOKEN_FILE=/run/secrets/auth_token
```

The server validates the token presence and length, warns if insecure or default tokens are used, and exits if no token is found ([src/http-server.ts:50-110]()).

Other options include configuring CORS origins (`CORS_ORIGIN`), rate limiting parameters, and webhook security modes.

Sources: [.env.example:3-80](), [src/http-server.ts:50-110]()

---

## Container Build and Deployment

The official Docker images use a multi-stage build strategy emphasizing minimal runtime size, security, and native SQLite performance.

### Build Stages Overview

```mermaid
graph LR
    subgraph "Build Stage"
        NodeAlpine["node:22-alpine base"]
        InstallDeps["Install build deps & compile TypeScript"]
        CopySrc["Copy source code"]
        BuildTS["Run tsc -p tsconfig.build.json"]
    end
    
    subgraph "Runtime Stage"
        NodeAlpineRuntime["node:22-alpine"]
        InstallRuntimeDeps["Add curl & compile better-sqlite3 native"]
        CopyDist["Copy dist, data/nodes.db, schema"]
        SecuritySetup["Create non-root user & permissions"]
    end

    BuildOutput["Final image with pre-built DB"]

    NodeAlpine --> InstallDeps --> CopySrc --> BuildTS
    NodeAlpineRuntime --> InstallRuntimeDeps --> CopyDist --> SecuritySetup --> BuildOutput
    BuildTS -.-> CopyDist
```

- **Build Stage:** TypeScript is compiled with only needed build dependencies, isolating dev dependencies.
- **Runtime Stage:** Minimal base image with curl, native better-sqlite3 compilation (temporary build tools installed and removed), copying the pre-built SQLite database for immediate runtime use.
- **Security:** Non-root user is created dynamically in standard images for better security ([Dockerfile:66-76]()).

### Multi-Arch Builds

The CI/CD pipeline automates building and pushing Docker images for multiple architectures (`amd64` and `arm64`), optimizing for widespread cloud and on-premise environments.

| Image Tag                    | Platforms         | Build Workflow                      |
|-----------------------------|-------------------|-----------------------------------|
| `ghcr.io/czlonkowski/n8n-mcp` | linux/amd64, linux/arm64 | `.github/workflows/docker-build.yml` |
| `ghcr.io/czlonkowski/n8n-mcp-railway` | linux/amd64 only | Railway optimized Dockerfile and CI |

Sources: [Dockerfile:1-97](), [.github/workflows/docker-build.yml:114-149](), [Dockerfile.railway:1-93]()

---

## Health Monitoring

All deployed instances expose a health endpoint `/health` returning JSON status including:

- Server version (`version`)
- Operational mode (`stdio` or `http`)
- Database adapter and readiness

Example response:
```json
{
  "status": "healthy",
  "version": "2.7.13",
  "mode": "http",
  "database": {
    "adapter": "better-sqlite3",
    "ready": true
  }
}
```

Docker images implement a health check that probes this endpoint every 30 seconds to ensure service availability ([Dockerfile:92-93]()).

---

# Summary

This guide outlined:

- Deployment options ranging from local CLI (`npx`), Docker, HTTP server, Railway cloud, to local development.
- The crucial choice between stdio (local IPC) and HTTP (networked) modes, including their transport protocols and uses.
- Core components forming the deployment stack.
- Environment variable configuration and security considerations.
- Docker image build process with native SQLite adapter compilation and multi-architecture support.
- Built-in health checks and session lifecycle management.

For in-depth instructions, please follow the respective child pages for your deployment target:

- [Docker Deployment](#3.1)
- [Local Development Setup](#3.2)
- [HTTP Server Deployment](#3.3)
- [Railway Platform Deployment](#3.4)
- [n8n Integration Setup](#3.5)

---

Sources:  
- [Dockerfile:1-97]()  
- [Dockerfile.railway:1-93]()  
- [src/mcp/index.ts:90-185]()  
- [src/http-server-single-session.ts:1-150]()  
- [src/http-server.ts:50-110]()  
- [docs/HTTP_DEPLOYMENT.md:15-46]()  
- [.github/workflows/docker-build.yml:51-156]()  
- [.env.example:3-80]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.docker](.env.docker)
- [.github/workflows/docker-build-fast.yml](.github/workflows/docker-build-fast.yml)
- [.github/workflows/docker-build-n8n.yml](.github/workflows/docker-build-n8n.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.railway](Dockerfile.railway)
- [docker-compose.buildkit.yml](docker-compose.buildkit.yml)
- [docker-compose.n8n.yml](docker-compose.n8n.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/n8n-mcp](docker/n8n-mcp)
- [docker/parse-config.js](docker/parse-config.js)
- [docs/DOCKER_TROUBLESHOOTING.md](docs/DOCKER_TROUBLESHOOTING.md)
- [docs/N8N_DEPLOYMENT.md](docs/N8N_DEPLOYMENT.md)
- [railway.json](railway.json)
- [scripts/build-optimized.sh](scripts/build-optimized.sh)
- [scripts/test-docker-optimization.sh](scripts/test-docker-optimization.sh)
- [src/mcp/stdio-wrapper.ts](src/mcp/stdio-wrapper.ts)
- [tests/integration/docker/docker-config.test.ts](tests/integration/docker/docker-config.test.ts)
- [tests/integration/docker/docker-entrypoint.test.ts](tests/integration/docker/docker-entrypoint.test.ts)
- [tests/integration/docker/test-helpers.ts](tests/integration/docker/test-helpers.ts)
- [tests/unit/mcp/disabled-tools-additional.test.ts](tests/unit/mcp/disabled-tools-additional.test.ts)
- [tests/unit/mcp/disabled-tools.test.ts](tests/unit/mcp/disabled-tools.test.ts)

</details>



This document covers deploying n8n-mcp using Docker and docker-compose. It details the multi-stage build architecture, the selection of native SQLite adapters for performance, multi-platform support, volume configuration for persistence, and the container entrypoint script that supports JSON config loading with environment variable precedence.

---

## Build Architecture

The Docker deployment uses an **ultra-optimized multi-stage build** to achieve a minimal runtime image with native performance, especially for SQLite operations.

### Multi-Stage Build Process

```mermaid
graph TB
    subgraph Stage1["Stage 1: Builder (node:22-alpine)"]
        SRC_CODE["Source Code<br/>src/**/*.ts + types in src/n8n/"]
        BUILD_DEPS["Build Dependencies:<br>typescript@^5.8.3,<br>@types/node@^22.15.30,<br>@modelcontextprotocol/sdk@1.20.1"]
        TS_COMPILE["TypeScript Compile<br/>npx tsc -p tsconfig.build.json"]
        DIST_OUTPUT["Compiled JS Output<br/>dist/"]
        
        SRC_CODE --> BUILD_DEPS
        BUILD_DEPS --> TS_COMPILE
        TS_COMPILE --> DIST_OUTPUT
    end

    subgraph Stage2["Stage 2: Runtime (node:22-alpine)"]
        RUNTIME_PKGS["Runtime Dependencies<br>package.runtime.json (minimal)"]
        NATIVE_BUILD["Native Compile better-sqlite3<br>(python3, make, g++)"]
        APP_CODE["Copy dist code"]
        PREBUILT_DB["Prebuilt DB and Skills:<br>data/nodes.db<br>data/skills"]
        SCRIPTS["Entrypoint & Helpers:<br>docker-entrypoint.sh<br>parse-config.js"]
        NON_ROOT["Create non-root user 'nodejs'<br>with dynamic UID/GID"]
        HEALTHCHECK["Healthcheck Endpoint /health"]
        
        RUNTIME_PKGS --> NATIVE_BUILD
        NATIVE_BUILD & APP_CODE & PREBUILT_DB & SCRIPTS --> Stage2
        Stage2 --> NON_ROOT
        Stage2 --> HEALTHCHECK
    end

    Stage1 -.-> Stage2
```

- **Stage 1 (Builder)** installs only build-related dependencies and compiles the full TypeScript source code into JavaScript. The `src/n8n` folder holds only TypeScript types and is excluded from runtime to save space [Dockerfile:5-24]().
- **Stage 2 (Runtime)** installs production dependencies based on `package.runtime.json`. It temporarily installs system build tools (`python3`, `make`, `g++`) to compile the native `better-sqlite3` module, which provides a high-performance SQLite database binding. After compilation, those tools are removed to reduce image size and surface area for attacks [Dockerfile:27-43]().
- It copies the compiled JavaScript, pre-built SQLite database files, skill data, and scripts (`docker-entrypoint.sh` and `parse-config.js`).
- A non-root user `nodejs` is created dynamically with unpredictable UID/GID based on a hash of the build time, improving container security by avoiding fixed UIDs [Dockerfile:66-76]().

**Sources:** [Dockerfile:5-24](), [Dockerfile:27-43](), [Dockerfile:46-58](), [Dockerfile:66-76]()

---

## Database & Adapter Selection

### SQLite Adapter Strategy

The Docker image uses the **native `better-sqlite3` adapter** by compiling its native C++ bindings at build time. This approach offers:

| Aspect                 | better-sqlite3 (Docker Default)         | sql.js (Fallback)                  |
|------------------------|----------------------------------------|----------------------------------|
| Binding Type           | Native C++ Node.js Addon                | WebAssembly (WASM)                |
| Performance            | High (direct file system I/O)           | Moderate (in-memory WASM overhead)|
| Memory Usage           | Low                                     | Higher due to WASM/JS translation |
| Build Tools Required   | Yes (python3, make, g++)                 | None                             |

Using `better-sqlite3` avoids memory leaks observed with `sql.js` in high-load or multi-tenant scenarios. The native build process is integrated into the runtime stage with temporary build tool installation and cleanup [Dockerfile:37-43]().

### Database Initialization Flow in the Entrypoint Script

```mermaid
graph TD
  ENTRY["docker-entrypoint.sh"]
  CONFIG["Load /app/config.json via parse-config.js"]
  DB_CHECK["Check if database file exists (default: /app/data/nodes.db)"]
  LOCK_DIR["Ensure DB directory exists"]
  LOCK_FILE["Create lock file (.db.lock) for flock"]
  FLOCK["Acquire exclusive flock on lock file"]
  REBUILD["Run node dist/scripts/rebuild.js to initialize DB"]
  PERMISSIONS["Fix permissions if running as root"]
  EXEC["Exec Node.js server process"]

  ENTRY --> CONFIG
  CONFIG --> DB_CHECK
  DB_CHECK -- missing --> LOCK_DIR
  LOCK_DIR --> LOCK_FILE
  LOCK_FILE --> FLOCK
  FLOCK --> REBUILD
  REBUILD --> PERMISSIONS
  PERMISSIONS --> EXEC
  DB_CHECK -- exists --> PERMISSIONS
```

- On container startup, the `/app/config.json` file is parsed (if it exists) to set environment variables (unless already set) using `docker/parse-config.js`.
- Database path respects the `NODE_DB_PATH` environment variable; defaults to `/app/data/nodes.db`.
- If the database file does not exist (e.g., first container boot with an empty volume), the entrypoint uses `flock` (file locking) to prevent race conditions among multiple containers trying to create or rebuild the DB simultaneously.
- Inside the exclusive lock, it triggers `node dist/scripts/rebuild.js` to initialize or rebuild the SQLite database using the `schema-optimized.sql` schema and prebuilt data assets.
- If running as root (typical in dev or local cases), permissions on database files and volumes directories are fixed to the `nodejs` user before the server process is executed.
- The Node.js process replaces the shell (`exec`), ensuring proper signal forwarding and container shutdown.

**Sources:** [docker/docker-entrypoint.sh:4-108](), [Dockerfile:50-51](), [Dockerfile:37-43]()

---

## Multi-Architecture Deployment

The project supports both `amd64` and `arm64` architectures for broader device compatibility, using GitHub Actions workflows to build and push multi-arch container images.

```mermaid
graph LR
    subgraph CI/CD Workflow [GitHub Actions]
        CHECKOUT["Checkout repo"]
        QEMU["docker/setup-qemu-action"]
        BUILDX["docker/setup-buildx-action"]
        DOCKER_BUILD["docker/build-push-action"]
        MANIFEST_VERIFY["Verify multi-arch manifest"]
    end

    subgraph Container Registry [ghcr.io]
        IMAGE_AMD["linux/amd64 image"]
        IMAGE_ARM["linux/arm64 image"]
        MANIFEST["Multi-arch manifest (latest)"]
    end

    CHECKOUT --> QEMU
    QEMU --> BUILDX
    BUILDX --> DOCKER_BUILD
    DOCKER_BUILD --> IMAGE_AMD
    DOCKER_BUILD --> IMAGE_ARM
    IMAGE_AMD --> MANIFEST
    IMAGE_ARM --> MANIFEST
    DOCKER_BUILD --> MANIFEST_VERIFY
```

- The `docker-build.yml` workflow sets up QEMU emulation to allow cross-platform builds and `buildx` to orchestrate multi-arch image creation.
- The build pushes images for `linux/amd64` and `linux/arm64` architectures.
- A verification step retries with exponential backoff to ensure the manifest listing both architectures is properly created and available.
- This setup ensures seamless usage of `ghcr.io/czlonkowski/n8n-mcp:latest` on both common server CPU architectures [ .github/workflows/docker-build.yml:80-114,122-155]().

**Sources:** [.github/workflows/docker-build.yml:80-114](), [.github/workflows/docker-build.yml:122-155]()

---

## Configuration & Persistence

### Volume & Data Persistence

The Docker container expects persistent storage for the SQLite database and related data, mounted to `/app/data`.

Typical `docker-compose.yml` configuration snippet:

```yaml
services:
  n8n-mcp:
    image: ghcr.io/czlonkowski/n8n-mcp:latest
    environment:
      MCP_MODE: http
      AUTH_TOKEN: ${AUTH_TOKEN}
      NODE_ENV: production
      PORT: 3000
      NODE_DB_PATH: /app/data/nodes.db
    volumes:
      - n8n-mcp-data:/app/data
    ports:
      - "3000:3000"
    restart: unless-stopped

volumes:
  n8n-mcp-data:
    driver: local
```

- The default database path `/app/data/nodes.db` is configurable via the `NODE_DB_PATH` variable.
- Volume mounts ensure database and related data persist across container restarts.
- The official compose file defaults to HTTP mode (`MCP_MODE=http`), appropriate for production deployments serving the MCP API [docker-compose.yml:6-65]().

### Environment Configuration

The container entrypoint combines environment variable settings with optional JSON config file support:

```mermaid
graph TD
  ConfigJSON["/app/config.json"]
  ParseJS["docker/parse-config.js"]
  ExportEnv["Set shell exports"]
  DockerEnv["Environment Variables from Docker"]
  Precedence["Precedence: Environment Variables override Config JSON"]

  ConfigJSON --> ParseJS --> ExportEnv
  ExportEnv --> DockerEnv --> EntrypointScript["docker-entrypoint.sh"]
  EntrypointScript --> ServerStart["Start n8n-mcp server process"]
```

- On startup, if `/app/config.json` exists, `docker/parse-config.js` runs to convert JSON fields into valid shell export commands.
- These exports are evaluated in the shell, populating environment variables.
- However, environment variables passed directly via Docker (`docker run -e`) override any duplicates found in the JSON config.
- This hybrid model allows flexible, declarative configuration via JSON plus runtime overrides via environment variables [docker/docker-entrypoint.sh:4-8]().

---

## Entrypoint Script (`docker-entrypoint.sh`)

The entrypoint script consolidates startup logic including config loading, environment validation, database initialization, and process management.

### Key Responsibilities

- **Config loading:** Loads `/app/config.json` if present using a Node.js helper script `parse-config.js` to export environment variables.
- **Mode & Auth validation:** Validates that authentication tokens are set for HTTP mode, as required for security.
- **Database path handling:** Respects `NODE_DB_PATH`; ensures the containing directory exists with proper permissions.
- **Database initialization with locking:** Uses file locking (`flock`) to synchronize DB initialization when the DB file is missing.
- **Run as non-root:** Uses `su-exec` to drop privileges to the `nodejs` user dynamically created in the container. Provides a fallback to `su` if `su-exec` is missing.
- **Command transformation:** Detects the `n8n-mcp serve` command invocation and forces it into HTTP mode by rewriting arguments and environment variables.
- **Exec process:** Runs the Node.js server as PID 1 to receive Unix signals for clean shutdowns.

### Process Flow Snippet Highlights

```sh
# Load config.json if present
if [ -f "/app/config.json" ] && [ -f "/app/docker/parse-config.js" ]; then
  eval $(node /app/docker/parse-config.js /app/config.json)
fi

# Validate AUTH_TOKEN for HTTP mode
if [ "$MCP_MODE" = "http" ] && [ -z "$AUTH_TOKEN" ] && [ -z "$AUTH_TOKEN_FILE" ]; then
  echo "ERROR: AUTH_TOKEN required for HTTP mode" >&2
  exit 1
fi

# Determine DB path and ensure directory exists
DB_PATH="${NODE_DB_PATH:-/app/data/nodes.db}"
mkdir -p "$(dirname "$DB_PATH")"

# Initialize database if missing with flock locking
[... flock logic ...]

# If run as root, fix permissions and drop to nodejs user with su-exec
if [ "$(id -u)" = "0" ]; then
  chown -R nodejs:nodejs "$(dirname "$DB_PATH")"
  if command -v su-exec >/dev/null 2>&1; then
    exec su-exec nodejs "$@"
  else
    exec su -p nodejs -s /bin/sh -c 'exec "$0" "$@"' -- sh -c 'exec "$@"' -- "$@"
  fi
fi

# Special handling: n8n-mcp serve rewrites to HTTP mode
if [ "$1" = "n8n-mcp" ] && [ "$2" = "serve" ]; then
  export MCP_MODE="http"
  shift 2
  set -- node /app/dist/mcp/index.js "$@"
fi

# Default exec: use stdio wrapper if MCP_MODE=stdio, else run normally
if [ "$MCP_MODE" = "stdio" ]; then
  if [ -f "/app/dist/mcp/stdio-wrapper.js" ]; then
    exec node /app/dist/mcp/stdio-wrapper.js
  else
    exec env MCP_MODE=stdio DISABLE_CONSOLE_OUTPUT=true LOG_LEVEL=error node /app/dist/mcp/index.js
  fi
else
  if [ $# -eq 0 ]; then
    exec node /app/dist/mcp/index.js
  else
    exec "$@"
  fi
fi
```

**Sources:** [docker/docker-entrypoint.sh:1-187](), [docker/parse-config.js:1-45]()

---

## Summary Table of Docker Deployment Key Points

| Aspect                      | Details                                                                                      |
|-----------------------------|----------------------------------------------------------------------------------------------|
| **Dockerfile Type**         | Multi-stage with builder and runtime; native sqlite (better-sqlite3) compiled during runtime |
| **SQLite Adapter**          | Uses better-sqlite3 for native performance and memory safety                                 |
| **Multi-Architecture**       | Supports amd64 and arm64 via GitHub Actions multi-arch builds                               |
| **Volumes**                 | Persistent volumes mounted at `/app/data` for database and skills                            |
| **Config**                  | Hybrid config from environment variables and optional `/app/config.json` JSON file           |
| **Entrypoint Script**       | Handles config, DB init with file locking, permission fixing, non-root execution, cmd rewrite|
| **Security**                | Runs as non-root user with dynamic UID/GID; enforces authentication token requirement        |
| **Healthcheck**             | Container exposes `/health` endpoint for readiness checks                                   |

---

# Code Entity Summary Diagrams

### Mapping Docker Deployment Concepts to Code Entities

```mermaid
flowchart TB
  subgraph "Dockerfile (build/index)"
    Builder["Stage 1 Builder:<br>Dockerfile:5-24"]
    Runtime["Stage 2 Runtime:<br>Dockerfile:27-58"]
    UserSetup["Non-root User Setup:<br>Dockerfile:66-76"]
  end
  
  subgraph "Entrypoint Script"
    Entrypoint["docker-entrypoint.sh<br>Line 1-187"]
    ParseConfig["parse-config.js<br>docker/parse-config.js"]
  end
  
  subgraph "Database Rebuild"
    RebuildScript["dist/scripts/rebuild.js<br>for DB Initialization"]
  end
  
  Builder --> Runtime
  Runtime --> UserSetup
  Entrypoint --> ParseConfig
  Entrypoint --> RebuildScript
```

### Configuration Precedence & Mode Selection Flow

```mermaid
flowchart LR
  ConfigJSON["/app/config.json"]
  ParseJS["parse-config.js"]
  EnvVars["Docker Environment Variables"]
  EnvOverride["Environment Variables override JSON"]
  Entrypoint["docker-entrypoint.sh"]
  MCPMode["Determine MCP_MODE"]
  AuthToken["Check for AUTH_TOKEN/AUTH_TOKEN_FILE"]
  DBPath["Determine NODE_DB_PATH"]
  DBInit["DB Initialization with flock"]
  UserSwitch["Drop root user to nodejs"]
  StartServer["Start n8n-mcp process"]

  ConfigJSON --> ParseJS -->|Exports| EnvOverride
  EnvVars --> EnvOverride
  EnvOverride --> Entrypoint
  Entrypoint --> MCPMode
  MCPMode --> AuthToken --> DBPath
  DBPath --> DBInit --> UserSwitch --> StartServer
```

---

# References

- [Dockerfile:5-24,27-43,46-58,66-76]()
- [docker/docker-entrypoint.sh:1-187]()
- [docker/parse-config.js:1-45]()
- [.github/workflows/docker-build.yml:80-114,122-155]()
- [docker-compose.yml:6-65]()

# End of page 3.1 Docker Deployment

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [data/workflow-patterns.json](data/workflow-patterns.json)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/mcp/tool-docs/discovery/search-nodes.ts](src/mcp/tool-docs/discovery/search-nodes.ts)
- [src/mcp/tool-docs/index.ts](src/mcp/tool-docs/index.ts)
- [src/mcp/tool-docs/system/index.ts](src/mcp/tool-docs/system/index.ts)
- [src/mcp/tool-docs/system/n8n-health-check.ts](src/mcp/tool-docs/system/n8n-health-check.ts)
- [src/mcp/tool-docs/templates/get-template.ts](src/mcp/tool-docs/templates/get-template.ts)
- [src/mcp/tool-docs/workflow_management/index.ts](src/mcp/tool-docs/workflow_management/index.ts)
- [src/mcp/tool-docs/workflow_management/n8n-create-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-create-workflow.ts)
- [src/mcp/tool-docs/workflow_management/n8n-delete-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-delete-workflow.ts)
- [src/mcp/tools-documentation.ts](src/mcp/tools-documentation.ts)
- [src/parsers/property-extractor.ts](src/parsers/property-extractor.ts)
- [src/scripts/mine-workflow-patterns.ts](src/scripts/mine-workflow-patterns.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)

</details>



This page covers setting up `n8n-mcp` for local development using `npm` and Node.js. This approach is suitable for contributing to the codebase, debugging, or customization. It includes database initialization, environment variable configuration, and how to choose between stdio and HTTP modes.

---

## Prerequisites

Ensure the following environment and tools are installed for local development:

| Requirement | Version | Verification |
|-------------|---------|--------------|
| **Node.js** | 16.0.0+ (20+ recommended) | `node --version` |
| **npm** | 7.0.0+ | `npm --version` |
| **Git** | Any recent version | `git --version` |
| **Disk space** | ~500MB (node_modules + database) | `df -h` |

The project is written in TypeScript and uses a universal database adapter that supports either native `better-sqlite3` or fallback to `sql.js` for SQLite handling based on platform availability.

Sources: [README.md:79-80](), [CLAUDE.md:10-75]()

---

## Installation Steps

### 1. Clone Repository and Install Dependencies

```bash
git clone https://github.com/czlonkowski/n8n-mcp.git
cd n8n-mcp
npm install
```

This pulls the source and installs all dependencies defined in `package.json`.

Sources: [README.md:79-80](), [package.json:2-107]()

### 2. Build the Project

Compile TypeScript sources into JavaScript:

```bash
npm run build
```

This command generates JavaScript in the `dist/` directory, including the main entry point at `dist/mcp/index.js` for server startup.

Key build artifacts:

- `dist/mcp/index.js` — Main runtime starting point handling mode selection [src/mcp/index.ts:1-185]().
- `dist/mcp/server.js` — Implementation of the `N8NDocumentationMCPServer` class responsible for MCP protocol and request handling [src/mcp/server.ts:1-200]().
- `dist/http-server-single-session.js` — Modern HTTP server implementation supporting streaming (SSE) and single-session architecture [src/mcp/index.ts:101-160]().

Sources: [package.json:18-32](), [CLAUDE.md:81]()

### 3. Initialize the SQLite Node Database

The knowledge base is stored in SQLite under `./data/nodes.db` by default. Initialize or rebuild it with:

```bash
npm run rebuild
```

This rebuilds the database from the n8n node packages, performing:

- Node metadata extraction using loaders & parsers
- Property and operation extraction
- Building indexes for full-text search with SQLite FTS5

Sources: [package.json:21-22](), [data/nodes.db:1-130](), [CLAUDE.md:133-136]()

---

## Running the Server Locally

By default, the server runs in **stdio mode**, which is designed for local AI assistant integration via standard input/output (Claude Desktop usage). Optionally, you can run in HTTP mode to test remote API interactions.

### A. Stdio Mode (Default)

Start the server process communicating over stdin/stdout:

```bash
npm start
```

#### Data Flow Overview:

```mermaid
flowchart TD
  subgraph "Local Development - stdio mode"
    User["User (e.g. Claude Desktop)"] -- "stdin/stdout JSON-RPC" --> MCPServer["N8NDocumentationMCPServer"]
    MCPServer --> Database["SQLite Node DB (./data/nodes.db)"]
    MCPServer --> Tools["MCP tools - search, validate, docs"]
  end

  subgraph "Code Entities"
    MCPServerClass["class N8NDocumentationMCPServer\n(src/mcp/server.ts)"]
    ToolsDoc["tools_documentation() & others\n(src/mcp/tools-documentation.ts)"]
    DatabaseAdpt["SQLiteStorageService Adapter\n(src/services/sqlite-storage-service.ts)"]
  end

  MCPServer ---|implements| MCPServerClass
  MCPServer ---> ToolsDoc
  MCPServer ---> DatabaseAdpt
```

This mode listens for JSON-RPC requests on stdin, processes them through `N8NDocumentationMCPServer` instance, and responds via stdout.

Key startup logic is in `src/mcp/index.ts` — the main function selects stdio mode if `MCP_MODE` is unspecified or set to `stdio` [src/mcp/index.ts:62-170](). Shutdown is handled gracefully on termination signals.

Sources: [src/mcp/index.ts:137-170](), [src/mcp/server.ts:1-60](), [README.md:99-105]()

### B. HTTP Mode (For Remote or Multi-User Testing)

Set environment variables and run the HTTP server supporting token authentication and SSE streaming:

```bash
export MCP_MODE=http
export AUTH_TOKEN=$(openssl rand -base64 32)
export PORT=3000

npm run start:http
```

#### HTTP Mode Architecture:

```mermaid
flowchart LR
  subgraph "Client Network"
    Client["MCP Client (e.g. mcp-remote)"]
  end
  subgraph "Local HTTP Server"
    Express["Express Web Server"]
    SSS["SingleSessionHTTPServer\n(src/http-server-single-session.ts)"]
    MCPServer["N8NDocumentationMCPServer\n(src/mcp/server.ts)"]
    DB["SQLite DB\n(./data/nodes.db)"]
  end

  Client -- HTTP POST (JSON-RPC + Bearer Auth) --> Express
  Express --> SSS
  SSS --> MCPServer
  MCPServer --> DB
```

This setup supports secure access to MCP services, including optional n8n management tools if `N8N_API_URL` and `N8N_API_KEY` are configured.

Note: The legacy `USE_FIXED_HTTP=true` fixed HTTP server is deprecated and should be avoided.

Sources: [src/mcp/index.ts:90-160](), [src/http-server.ts:1-150](), [docs/HTTP_DEPLOYMENT.md:40-240]()

---

## Environment Variables Configuration

Use a `.env` file or export variables in your shell environment for local development.

Example: Copy provided sample and edit

```bash
cp .env.example .env
```

### Important Environment Variables for Local Development

| Name                    | Purpose                                                   | Default             | Notes                               |
|-------------------------|-----------------------------------------------------------|---------------------|------------------------------------|
| `MCP_MODE`              | Server communication mode (`stdio` or `http`)             | `stdio`             | `stdio` for local AI integration   |
| `NODE_DB_PATH`          | Path to SQLite node database file                          | `./data/nodes.db`   | Ensure writable location            |
| `AUTH_TOKEN`            | Bearer token for HTTP authentication (required in `http` mode) | (none)              | Generated with `openssl rand -base64 32` |
| `WEBHOOK_SECURITY_MODE` | SSRF protection mode: `strict`, `moderate`, `permissive` | `strict`            | Use `moderate` for localhost n8n   |
| `PORT`                  | HTTP server listener port                                  | `3000`              | Only used in HTTP mode              |
| `HOST`                  | HTTP server bind address                                   | `0.0.0.0`           | Only used in HTTP mode              |
| `N8N_API_URL`           | n8n API base URL for management tools                      | (none)              | Optional, enables 13 management tools |
| `N8N_API_KEY`           | API key for n8n instance                                   | (none)              | Required with `N8N_API_URL`         |
| `DISABLE_CONSOLE_OUTPUT`| Suppresses logs to stdout to protect stdio parsing         | `false`             | Useful when debugging stdio clients |

Refer to the full `.env.example` file for more advanced options including rate limiting, multi-tenant modes, and caching.

Sources: [.env.example:1-120](), [src/http-server.ts:50-110](), [docs/HTTP_DEPLOYMENT.md:130-146]()

---

## Common Development Commands

| Command                     | Description                                                  |
|-----------------------------|--------------------------------------------------------------|
| `npm run dev`               | Build, rebuild database, and validate nodes in one command   |
| `npm start`                 | Start MCP server in default stdio mode                       |
| `npm run start:http`        | Start MCP server in HTTP mode (requires `AUTH_TOKEN`)        |
| `npm run rebuild`           | Rebuild SQLite database from n8n node sources                 |
| `npm run validate`          | Validate node data integrity and consistency                  |
| `npm test`                  | Run all Vitest test suites                                     |
| `npm run fetch:templates`   | Download latest community workflow templates from n8n.io      |

Example for combined build and run:

```bash
npm run dev
npm start
```

Sources: [package.json:31-33](), [CLAUDE.md:78-101]()

---

## Troubleshooting Tips

### 1. "TransformStream is not defined" Error

Occurs if Node.js < 18 is used. Upgrade Node.js to v18 or later.

Sources: [README.md:173-178]()

### 2. Console Output Corruption in Stdio Mode

Debug logs writing to `stdout` can corrupt JSON-RPC transport. Set:

```bash
export DISABLE_CONSOLE_OUTPUT=true
```

to suppress normal log output and avoid interference.

Sources: [src/utils/logger.ts:20-25](), [README.md:201-205]()

### 3. Database Locking Errors (`SQLITE_BUSY`)

Ensure only one MCP server instance is running against the same `nodes.db` file. The server uses a shared database pool to mitigate concurrency issues.

Sources: [CLAUDE.md:128-131]()

---

# Supplemental Diagrams

### Relation of Communication Modes to Server Entry and Core Classes

```mermaid
graph TD

  subgraph "Communication Mode Detection (src/mcp/index.ts)"
    Entry["main() in src/mcp/index.ts"]
    Entry -->|MCP_MODE===stdio or undefined| StdioMode["N8NDocumentationMCPServer"]
    Entry -->|MCP_MODE===http| HTTPMode["SingleSessionHTTPServer"]
  end

  subgraph "Core Server Implementations"
    N8NServer["class N8NDocumentationMCPServer\n(src/mcp/server.ts)"]
    HTTPServer["class SingleSessionHTTPServer\n(src/http-server-single-session.ts)"]
  end

  StdioMode --> N8NServer
  HTTPMode --> HTTPServer
  HTTPServer --> N8NServer
```

Sources: [src/mcp/index.ts:60-170](), [src/mcp/server.ts:1-200](), [src/http-server-single-session.ts:1-50]()

---

### Database Usage in Local Development

```mermaid
graph TD
  MCPProcess["Node.js MCP Server Process"]
  MCPProcess --> DBAdapter["SQLiteStorageService Adapter\n(src/services/sqlite-storage-service.ts)"]
  DBAdapter --> DBFile["SQLite DB File\n./data/nodes.db"]
  MCPProcess --> Tools["Registered MCP Tools"]
  Tools -->|Read/Write| DBAdapter

  DBFile -.->|Stored Data| "Node Metadata + Search Index"
```

This diagram shows the interaction between the MCP server process, the SQLite adapter that abstracts lower-level DB calls, and the physical SQLite database holding node documentation data and FTS search index.

Sources: [src/mcp/server.ts:10-60](), [package.json:97-100](), [data/nodes.db:1-130]()

---

# Summary

For local development setup of `n8n-mcp`:

- Clone and install via `npm install`
- Build sources with `npm run build`
- Rebuild the SQLite node database using `npm run rebuild`
- Configure environment variables following `.env.example`
- Choose communication mode:
  - **stdio mode (default)**: `npm start` for local Claude Desktop
  - **http mode**: set `MCP_MODE=http`, set `AUTH_TOKEN`, then `npm run start:http`
- Use environment variables for advanced configuration including SSRF security mode and multi-tenant settings
- Refer to troubleshooting tips to resolve common Node.js version and logging issues

This setup allows development, testing, and debugging of all core MCP server features, database indexing, and client integration.

Sources: [package.json](), [src/mcp/index.ts](), [src/mcp/server.ts](), [.env.example](), [docs/HTTP_DEPLOYMENT.md](), [README.md](), [CLAUDE.md]()

---

# Page: HTTP Server Deployment

# HTTP Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [dist/http-server-single-session.d.ts.map](dist/http-server-single-session.d.ts.map)
- [dist/http-server-single-session.js](dist/http-server-single-session.js)
- [dist/http-server-single-session.js.map](dist/http-server-single-session.js.map)
- [dist/http-server.d.ts.map](dist/http-server.d.ts.map)
- [dist/http-server.js](dist/http-server.js)
- [dist/http-server.js.map](dist/http-server.js.map)
- [dist/utils/auth.d.ts](dist/utils/auth.d.ts)
- [dist/utils/auth.d.ts.map](dist/utils/auth.d.ts.map)
- [dist/utils/auth.js](dist/utils/auth.js)
- [dist/utils/auth.js.map](dist/utils/auth.js.map)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server-single-session.ts](src/http-server-single-session.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)
- [tests/unit/http-server-n8n-mode.test.ts](tests/unit/http-server-n8n-mode.test.ts)
- [tests/unit/http-server-session-management.test.ts](tests/unit/http-server-session-management.test.ts)

</details>



## Purpose and Scope

This page details how to deploy `n8n-mcp` as an HTTP server that supports remote access. It covers the hybrid single-session architecture implemented for protocol compliance, token-based authentication, rate limiting to protect login endpoints, session persistence capabilities, reverse proxy integration (Nginx and Caddy), configuration of proxy trust settings (`TRUST_PROXY`), and robust base URL detection mechanisms. This deployment mode supports cloud or multi-user setups requiring centralized and secure MCP server access.

---

## Architecture Overview

The HTTP server is primarily implemented by the `SingleSessionHTTPServer` class, defined in `src/http-server-single-session.ts` [src/http-server-single-session.ts:94-1229](). This architecture balances the need for single session protocol compliance required by MCP with multi-tenant or multi-client capabilities by tracking multiple sessions internally keyed by session IDs.

### Core Components and Their Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        ReqHandler["Request Handler"]
        SessionStore["Session Storage"]
        TransportLayer["Transport Layer"]
        McpCore["MCP Logic"]
    end

    subgraph "Code Entity Space"
        SSHS["SingleSessionHTTPServer<br/>(src/http-server-single-session.ts:94)"]
        TransMap["transports map<br/>(src/http-server-single-session.ts:99)"]
        ServMap["servers map<br/>(src/http-server-single-session.ts:100)"]
        SHT["StreamableHTTPServerTransport<br/>(@modelcontextprotocol/sdk/server/streamableHttp.js)"]
        SSET["SSEServerTransport<br/>(@modelcontextprotocol/sdk/server/sse.js)"]
        N8NS["N8NDocumentationMCPServer<br/>(src/mcp/server.ts)"]
    end

    ReqHandler -.-> SSHS
    SessionStore -.-> TransMap
    SessionStore -.-> ServMap
    TransportLayer -.-> SHT
    TransportLayer -.-> SSET
    McpCore -.-> N8NS

    SSHS --> TransMap
    SSHS --> ServMap
    TransMap --> SHT
    TransMap --> SSET
    ServMap --> N8NS
```

- `SingleSessionHTTPServer`: Core class managing the HTTP server, sessions, transports, and MCP server instances.
- `transports`: Map holding transport instances (`StreamableHTTPServerTransport` or `SSEServerTransport`) keyed by session IDs.
- `servers`: Map holding `N8NDocumentationMCPServer` instances — the MCP core servers implementing the documentation and management tools.
- `N8NDocumentationMCPServer`: Implements the MCP logic including tools, protocol negotiation, and request dispatching.

Sources: [src/http-server-single-session.ts:94-1229](), [src/mcp/server.ts]()

---

### Request Handling and Session Lifecycle

The server listens on an Express HTTP server and manages each client session by:

- Authenticating requests based on Bearer token.
- Extracting or generating session IDs.
- Creating transport layers (`StreamableHTTPServerTransport` for JSON-RPC or `SSEServerTransport` for SSE).
- Initializing a new `N8NDocumentationMCPServer` instance for the session when the first `initialize` MCP request arrives.
- Forwarding MCP tool requests through the transport to the MCP server instance.
- Cleaning up stale sessions periodically based on inactivity timeout.

The lifecycle for a client MCP request is summarized below:

```mermaid
sequenceDiagram
    participant Client
    participant SSHS as SingleSessionHTTPServer
    participant Auth as AuthManager
    participant Transport as Transport (SSE/StreamableHTTP)
    participant MCP as N8NDocumentationMCPServer

    Client->>SSHS: HTTP POST /mcp (JSON-RPC request)
    SSHS->>Auth: validateToken(req)
    
    alt Unauthorized
        Auth-->>Client: HTTP 401 Unauthorized
    else Authorized
        SSHS->>SSHS: handleRequest(req, res, body)
        alt New Session (Initialize request)
            SSHS->>Transport: Create new StreamableHTTPServerTransport
            SSHS->>MCP: Instantiate new N8NDocumentationMCPServer
            SSHS->>MCP: connect(transport)
            SSHS->>SSHS: Store session transport and MCP server instance
        end
        SSHS->>Transport: transport.handleRequest(req, res, body)
        Transport->>MCP: Dispatch MCP tool call
        MCP-->>Transport: Tool call result
        Transport-->>Client: HTTP 200 with MCP JSON-RPC response
    end
```

This approach ensures each client session maintains an independent MCP state, allowing concurrent usage.

Sources: [src/http-server-single-session.ts:352-760]() [src/utils/auth.ts]()

---

## Configuration

### Authentication Setup

- Authentication is **mandatory** for HTTP mode.
- The Bearer token for authentication is loaded by the function `loadAuthToken()` in `src/http-server-single-session.ts` [src/http-server-single-session.ts:371-428]().
- Two ways to provide the token:
  1. Environment variable `AUTH_TOKEN`.
  2. File path in `AUTH_TOKEN_FILE` (useful for containerized deployments).
- The token is required to be at least 32 characters long.
- If the token is unset or empty, the server exits with an error warning.
- A default placeholder token triggers security warnings emphasizing immediate replacement.

This token must be supplied by clients in the `Authorization: Bearer <token>` HTTP header.

Sources: [src/http-server-single-session.ts:371-428](), [.env.example:59-61]()

---

### Rate Limiting

To protect the authentication endpoint from brute-force attacks, the server implements rate limiting using `express-rate-limit`.

- Default window: 15 minutes (`900000` ms).
- Default max attempts: 20 per IP.
- Configurable by environment variables: `AUTH_RATE_LIMIT_WINDOW` and `AUTH_RATE_LIMIT_MAX`.

This default middleware attaches before the `/mcp` handler, enforcing limits on the authentication attempts.

Source: [src/http-server-single-session.ts:8, 48](), [.env.example:78-83]()

---

### URL Detection and TRUST_PROXY

The server needs accurate knowledge of its public-facing URL to enable:

- Correct SSE stream URL construction.
- Proper `baseUrl` field in API responses.
- Proper handling of reverse proxy headers.

`detectBaseUrl(req, host, port)` from `src/utils/url-detector.ts` implements this logic. URL detection logic uses the following precedence:

| Variable     | Description                              | Priority |
|--------------|------------------------------------------|----------|
| `BASE_URL`   | Explicit base URL set in environment     | 1        |
| `PUBLIC_URL` | Alternative explicit URL                  | 1        |
| `TRUST_PROXY`| Number of proxy hops to trust for headers| 2        |
| `HOST`/`PORT`| Local binding address fallback            | 3        |

`TRUST_PROXY` configures Express' trust proxy setting (`app.set('trust proxy', TRUST_PROXY)`), which enables reading standard `X-Forwarded-*` headers used by reverse proxies.

When `TRUST_PROXY` is greater than zero, the server trusts forwarded host and protocol headers, which improves URL detection behind proxies or load balancers.

Typical valid values:

- `0`: Do not trust proxy headers (default).
- `1`: Trust first proxy hop.
- >`1`: Trust multiple proxy hops in chained proxy setups.

Sources: [src/http-server-single-session.ts:790-830](), [.env.example:68-73](), [src/utils/url-detector.ts]()

---

## Deployment Scenarios

### Reverse Proxy Configuration

Since the HTTP server is often deployed behind a reverse proxy (for SSL termination, domain routing, and security), the following common configurations are recommended.

#### Nginx

Forward necessary headers and disable buffering for SSE support:

```nginx
location /mcp {
    proxy_pass http://localhost:3000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;

    # SSE Support
    proxy_set_header Connection '';
    proxy_http_version 1.1;
    chunked_transfer_encoding off;
    proxy_buffering off;
    proxy_cache off;
}
```

#### Caddy

Caddy automatically handles proxy headers and supports SSE by default:

```caddy
mcp.example.com {
    reverse_proxy localhost:3000
}
```

Sources: [docs/HTTP_DEPLOYMENT.md:309-334]()

---

### SSRF Protection Configuration

The `WEBHOOK_SECURITY_MODE` environment variable governs the server's outgoing webhook security validation. It restricts network ranges to prevent server-side request forgery.

- `strict` (default): Blocks localhost, private IPs, and cloud metadata endpoints.
- `moderate`: Allows localhost but blocks other private IPs and cloud metadata.
- `permissive`: Allows localhost and private IPs but blocks cloud metadata.

This affects tools like `n8n_trigger_webhook_workflow` that issue HTTP requests and is recommended to be set according to the deployment security context.

Sources: [.env.example:85-106](), [src/utils/ssrf-protection.ts]()

---

## Session Persistence and Cleanup

### Session Management

- Sessions are tracked by unique session IDs, extracted from headers or generated during `initialize` requests.
- `SingleSessionHTTPServer` holds:
  - `transports`: Session transport instances.
  - `servers`: MCP server instances per session.
  - `sessionMetadata`: Timestamps for last access and creation.
  - `sessionContexts`: Multi-tenant instance configurations.

### Automatic Cleanup

A cleanup timer runs every 5 minutes (`SESSION_CLEANUP_INTERVAL`) to purge inactive sessions. Sessions exceeding the configured timeout (`SESSION_TIMEOUT_MINUTES`, defaulting to 30 minutes) are cleaned up to free resources.

### Session Export and Restore

For zero-downtime server restarts or complex deployments (e.g., Railway, Kubernetes), active sessions can be serialized and restored:

| Operation            | Description                                            | Location                                |
|----------------------|--------------------------------------------------------|---------------------------------------|
| `exportSessionState()` | Serializes all active session metadata and contexts   | [src/http-server-single-session.ts:1444-1499]() |
| `restoreSessionState()`| Recreates sessions from serialized state               | [src/http-server-single-session.ts:1507-1584]() |

The `N8NMCPEngine` wrapper class exposes these methods as high-level APIs for service integrators [src/mcp-engine.ts:143-173]().

---

## Summary Table: Key Environment Variables for HTTP Server Deployment

| Variable               | Purpose/Description                                  | Default/Notes                               |
|------------------------|-----------------------------------------------------|---------------------------------------------|
| `MCP_MODE`             | Server mode; must be `http` for HTTP deployment     | `http` (required)                            |
| `AUTH_TOKEN`           | Bearer token for authentication                      | Must be set (32+ chars); alternatively `AUTH_TOKEN_FILE` |
| `PORT`                 | HTTP server binding port                             | `3000`                                      |
| `HOST`                 | HTTP server binding host                             | `0.0.0.0`                                   |
| `TRUST_PROXY`          | Number of proxy hops to trust (for forwarding headers) | `0` (disabled) by default                    |
| `BASE_URL` / `PUBLIC_URL` | Explicit public base URL for the server            | Auto-detected if unset                       |
| `CORS_ORIGIN`          | Allowed CORS origins for HTTP server                 | `*` (allow all origins)                      |
| `AUTH_RATE_LIMIT_WINDOW`| Rate limiting window (ms)                            | `900000` (15 minutes)                        |
| `AUTH_RATE_LIMIT_MAX`  | Max authentication attempts per window per IP        | `20`                                        |
| `SESSION_TIMEOUT_MINUTES`| Session inactivity timeout in minutes                | `30`                                        |
| `WEBHOOK_SECURITY_MODE`| SSRF protection mode                                 | `strict` (recommended)                       |

Sources: [.env.example](), [src/http-server-single-session.ts](), [docs/HTTP_DEPLOYMENT.md]()

---

## Additional Notes

- The older HTTP server implementation in `src/http-server.ts` is deprecated and does not support Server-Sent Events streaming, which is essential for clients like OpenAI Codex. The current recommended server is in `src/http-server-single-session.ts` [src/http-server.ts:3-150]().

- For local development or scenarios that do not require HTTP, `stdio` mode is recommended and simpler (no auth needed).

- Detailed reverse proxy instructions and troubleshooting tips are available in the [HTTP Deployment Guide](docs/HTTP_DEPLOYMENT.md).

---

# References and Source Files

- `src/http-server-single-session.ts` [94-1229]()
- `src/utils/auth.ts`
- `src/utils/url-detector.ts`
- `src/mcp/server.ts`
- `docs/HTTP_DEPLOYMENT.md`
- `.env.example`
- `src/mcp-engine.ts` [143-173]()
- `src/utils/ssrf-protection.ts`
- `src/http-server.ts:1-150` (for deprecated HTTP server notes)

---

This page provides comprehensive technical guidance for deploying the n8n-mcp HTTP server including necessary configurations for authentication, rate limiting, reverse proxy integration, session management, and URL detection for robust production environments.

---

# Page: Railway Platform Deployment

# Railway Platform Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build-fast.yml](.github/workflows/docker-build-fast.yml)
- [.github/workflows/docker-build-n8n.yml](.github/workflows/docker-build-n8n.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.railway](Dockerfile.railway)
- [docker-compose.buildkit.yml](docker-compose.buildkit.yml)
- [docker-compose.n8n.yml](docker-compose.n8n.yml)
- [docs/N8N_DEPLOYMENT.md](docs/N8N_DEPLOYMENT.md)
- [docs/RAILWAY_DEPLOYMENT.md](docs/RAILWAY_DEPLOYMENT.md)
- [docs/img/Railway_api.png](docs/img/Railway_api.png)
- [docs/img/Railway_server_address.png](docs/img/Railway_server_address.png)
- [railway.json](railway.json)
- [scripts/build-optimized.sh](scripts/build-optimized.sh)
- [scripts/test-docker-optimization.sh](scripts/test-docker-optimization.sh)

</details>



This page explains how to deploy the `n8n-mcp` server on Railway’s cloud platform with one-click ease. It covers the Railway-optimized Docker image, environment configuration, CI/CD integration for automated builds, health checks, and platform-specific deployment settings. Railway deployment provides managed hosting with automatic HTTPS, environment injection, scalability, and built-in monitoring.

For general Docker deployment instructions, see [3.1 Docker Deployment](). For HTTP server configuration details outside of Railway, see [3.3 HTTP Server Deployment](). For integration with the n8n API and management features, see [3.5 n8n Integration Setup]().

---

## Overview

Railway deployment uses a tailored Dockerfile (`Dockerfile.railway`) and configuration files to seamlessly run n8n-mcp on Railway’s infrastructure:

- **Single Architecture:** Supports Linux/amd64 only, matching Railway’s platform [Dockerfile.railway:223-224]()  
- **Port Injection:** Railway sets the `PORT` environment variable dynamically for listening and health checks [Dockerfile.railway:84-89]()  
- **Reverse Proxy Support:** HTTPS termination is handled by Railway’s proxy, requiring `TRUST_PROXY=1` in environment variables [Dockerfile.railway:80]()  
- **Pre-configured Environment:** Defaults set for HTTP mode and production suitable settings [Dockerfile.railway:73-82]()  
- **Persistent Data Volume:** SQLite database persists via Railway volume mount [railway.json:12-17]()  
- **Dedicated Image:** Published separately as `ghcr.io/czlonkowski/n8n-mcp-railway` via GitHub Actions [.github/workflows/docker-build.yml:157-225]()

### Natural Language to Code Entities: Railway Deployment Data Flow

```mermaid
graph TB
    subgraph "Railway Platform"
        RailwayProxy["Railway Reverse Proxy<br/>- HTTPS Termination<br/>- Auto SSL"]
        RailwayEnv["Railway Environment Variables<br/>- PORT (auto-injected)<br/>- Custom VARs"]
    end

    subgraph "n8n-mcp Railway Container"
        Entrypoint["docker-entrypoint.sh<br/>(/usr/local/bin/docker-entrypoint.sh)"]
        MCPServer["Node.js Server<br/>dist/mcp/index.js --http<br/>SingleSessionHTTPServer"]
        Database["SQLite Database<br/>data/nodes.db via better-sqlite3"]
    end

    subgraph "Config & Env Vars"
        DefaultEnv["Dockerfile.railway:73-82<br/>AUTH_TOKEN placeholder<br/>TRUST_PROXY=1<br/>CORS_ORIGIN=\"*\""]
        RuntimeEnv["Railway Dashboard Variables<br/>(overrides default envs)"]
    end

    RailwayProxy -->|"HTTPS Requests"| MCPServer
    RailwayEnv -->|"PORT injection"| Entrypoint
    RuntimeEnv -->|"Overrides"| DefaultEnv
    DefaultEnv --> Entrypoint
    Entrypoint --> MCPServer
    MCPServer --> Database
```

---

## Railway-Specific Dockerfile Implementation

The `Dockerfile.railway` [Dockerfile.railway:1-93]() implements a two-stage build optimized for Railway’s cloud environment:

### Stage 1: Builder  
- Uses `node:22-alpine` as base [Dockerfile.railway:5-6]()  
- Installs build dependencies like `python3`, `make`, and `g++` for native modules [Dockerfile.railway:9-10]()  
- Copies package files and performs a full `npm ci` including dev dependencies for build-time [Dockerfile.railway:13-19]()  
- Copies source and runs `npm run build` to generate compiled JS in `dist` [Dockerfile.railway:22-25]()  

### Stage 2: Runtime  
- Uses `node:22-alpine` again for minimal runtime image [Dockerfile.railway:28-29]()  
- Installs runtime dependencies (e.g., `curl`) and build tools temporarily for native `better-sqlite3` installation, then removes them for minimal attack surface and image size [Dockerfile.railway:31-44]()  
- Copies compiled code from builder stage and required data files (`data/`, schema, `.env.example`) [Dockerfile.railway:47-52]()  
- Installs a non-root user `nodejs` with fixed uid/gid (1001) for security [Dockerfile.railway:69-73]()  
- Sets environment variables pre-configured for Railway deployment, including placeholder `AUTH_TOKEN`, `MCP_MODE=http`, `TRUST_PROXY=1`, and wildcard CORS [Dockerfile.railway:73-82]()  
- Exposes port 3000 and runs healthcheck on `${PORT:-3000}/health` [Dockerfile.railway:84-92]()  
- Entrypoint script and default command runs HTTP server [Dockerfile.railway:95-96]()  

---

### Railway Platform Deployment Configuration (`railway.json`)

The `railway.json` file governs Railway build and runtime behavior [railway.json:1-19]():

| Setting               | Value                     | Purpose                                       |
|-----------------------|---------------------------|-----------------------------------------------|
| `builder`             | `DOCKERFILE`              | Use Dockerfile build instead of Nixpacks       |
| `dockerfilePath`      | `Dockerfile.railway`      | Railway-optimized Dockerfile to use             |
| `restartPolicyType`   | `ON_FAILURE`              | Auto-restart container on crash                |
| `restartPolicyMaxRetries` | `10`                  | Max automatic restarts                          |
| `numReplicas`         | `1`                       | Single instance deployment                      |
| `sleepApplication`    | `false`                   | Disable automatic sleep                         |
| `volumes`             | Mount `/app/data` as `n8n-mcp-data` | Persists SQLite DB across restarts   |

This persistent volume ensures the embedded `nodes.db` SQLite knowledge base remains available between deployments, avoiding full rebuilds and speeding startup.

---

## Environment Variable Configuration

Railway’s Dockerfile sets sane defaults for quick cloud deployment [Dockerfile.railway:73-82]():

```bash
AUTH_TOKEN="REPLACE_THIS_AUTH_TOKEN_32_CHARS_MIN_abcdefgh"
NODE_ENV=production
IS_DOCKER=true
MCP_MODE=http
LOG_LEVEL=info
TRUST_PROXY=1
HOST=0.0.0.0
CORS_ORIGIN="*"
```

### Security Warning

You **must** override the default `AUTH_TOKEN` via the Railway dashboard to a secure, random token of at least 32 characters. The server performs authentication on all MCP requests using this token. Failure to change results in warnings and access failures.

---

### Recommended Railway Environment Variables for Production

| Variable           | Description                                   | Example                             |
|--------------------|-----------------------------------------------|-----------------------------------|
| `AUTH_TOKEN`       | Authentication bearer token (min 32 chars)    | `a_secure_random_32+_char_token`  |
| `MCP_MODE`         | Server mode; must be `http` for Railway cloud | `http`                            |
| `NODE_ENV`         | Node environment, production for optimizations | `production`                     |
| `LOG_LEVEL`        | Logging verbosity                              | `info` / `debug` / `error`       |
| `TRUST_PROXY`      | Proxy trust for correct client IP recognition | `1`                              |
| `CORS_ORIGIN`      | Allowed CORS origins for HTTP requests         | `*` (wildcard to allow all)      |
| `HOST`             | Listening interface, typically all (`0.0.0.0`)  | `0.0.0.0`                        |

---

## CI/CD Pipeline Integration for Railway Deployment

Railway Docker image builds and pushes are integrated into the GitHub Actions workflows defined in `.github/workflows/docker-build.yml` [\.github/workflows/docker-build.yml:157-225]().

The relevant job `build-railway`:

- Checks out repository and syncs the runtime package version to match the main package [\.github/workflows/docker-build.yml:171-180]()
- Uses Docker Buildx and QEMU for multi-platform cross-building (though restricts Railway build to amd64) [\.github/workflows/docker-build.yml:188-194]()
- Builds the Railway Docker image using `Dockerfile.railway`, setting target platform to `linux/amd64` only [\.github/workflows/docker-build.yml:217-224]()
- Pushes the built image to GitHub Container Registry under the repository tag `-railway`

### CI/CD to Registry Workflow Mapping

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        Trigger["push to main branch or tag v*"]
        VersionSync["Sync package.runtime.json version"]
        BuildStandard["Build Standard Image<br/>Dockerfile (multi-arch)"]
        BuildRailway["Build Railway Image<br/>Dockerfile.railway (amd64 only)"]
    end

    subgraph "Docker Registries"
        GHCR_Std["ghcr.io/czlonkowski/n8n-mcp:latest"]
        GHCR_Rail["ghcr.io/czlonkowski/n8n-mcp-railway:latest"]
    end

    Trigger --> VersionSync
    VersionSync --> BuildStandard --> GHCR_Std
    BuildStandard --> BuildRailway --> GHCR_Rail
```

This pipeline guarantees that the Railway image is always in sync with the primary release version.

---

## Verification and Health Checks

Railway monitors container health using Docker’s `HEALTHCHECK` directive defined in the Railway Dockerfile [Dockerfile.railway:88-92]():

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://127.0.0.1:${PORT:-3000}/health || exit 1
```

The server exposes an HTTP `/health` endpoint that verifies:

- The HTTP server is running on the configured port (dynamic via `PORT`)  
- The embedded SQLite database (`data/nodes.db`) is accessible with no errors  
- The n8n-mcp knowledge base is loaded (1,236+ nodes indexed)  

Successful health checks indicate readiness for MCP traffic from clients like Claude Desktop.

---

## Deployment Comparison: Standard vs Railway Dockerfile

| Feature                 | Standard Dockerfile (`Dockerfile`)               | Railway Dockerfile (`Dockerfile.railway`)      |
|-------------------------|-------------------------------------------------|------------------------------------------------|
| Base Image              | `node:22-alpine` [Dockerfile:5]()                | `node:22-alpine` [Dockerfile.railway:5]()       |
| Supported Architectures | amd64, arm64 via multi-arch build [\.github/workflows/docker-build.yml:114]() | linux/amd64 only (Railway platform) [\.github/workflows/docker-build.yml:223]() |
| Server Mode             | Default: `stdio` transport implicitly [Dockerfile:97]() | Explicitly starts with `--http` mode [Dockerfile.railway:93]() |
| UID/GID User            | Dynamically generated non-root user [Dockerfile:68-73]() | Fixed non-root user `nodejs` (UID 1001) [Dockerfile.railway:69-73]() |
| Proxy Configuration     | Manual configuration required                    | Pre-set `TRUST_PROXY=1` for Railway proxy [Dockerfile.railway:80]() |
| Environment Variables   | Minimal defaults, user config required           | Pre-configured defaults for HTTP and Railway [Dockerfile.railway:73-82]() |

---

## Connecting Claude Desktop to Railway Deployment

Railway deployment is optimized for remote usage with Claude Desktop via `mcp-remote` command bridging HTTP:

```json
{
  "mcpServers": {
    "n8n-railway": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://your-app-name.up.railway.app/mcp",
        "--header",
        "Authorization: Bearer YOUR_SECURE_TOKEN_HERE"
      ]
    }
  }
}
```

- Replace `your-app-name.up.railway.app` with your Railway service URL  
- Use the secure `AUTH_TOKEN` configured in Railway environment variables  
- Ensure the URL ends with `/mcp` to access the MCP HTTP endpoint  

---

## Summary

Railway deployment aims for zero-configuration cloud hosting of `n8n-mcp` including:

- Automatic HTTPS via Railway’s proxy with trusted forwarding (`TRUST_PROXY=1`)  
- Pre-configured HTTP server mode and environment variables suitable for cloud  
- Persistent SQLite database storage with volume mount  
- GitHub Actions-based CI/CD pipeline for automated Railway image build and publish  
- Secure token enforcement with user-configurable `AUTH_TOKEN` environment variable  
- Health checks compatible with Railway’s auto-restart policies  
- Integration-ready with Claude Desktop using `mcp-remote` clients  

This setup ensures n8n-MCP users can run an AI-ready MCP server globally accessible via cloud with minimal manual configuration.

---

**Sources:**  
- [Dockerfile.railway:1-93]()  
- [.github/workflows/docker-build.yml:157-230]()  
- [railway.json:1-19]()  
- [Dockerfile:68-73]()  
- [Dockerfile:80-82]()  
- [Dockerfile:88-89]()

---

# Page: n8n Integration Setup

# n8n Integration Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build-fast.yml](.github/workflows/docker-build-fast.yml)
- [.github/workflows/docker-build-n8n.yml](.github/workflows/docker-build-n8n.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.railway](Dockerfile.railway)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/services/n8n-api-client.d.ts](dist/services/n8n-api-client.d.ts)
- [dist/services/n8n-api-client.d.ts.map](dist/services/n8n-api-client.d.ts.map)
- [dist/services/n8n-api-client.js](dist/services/n8n-api-client.js)
- [dist/services/n8n-api-client.js.map](dist/services/n8n-api-client.js.map)
- [docker-compose.buildkit.yml](docker-compose.buildkit.yml)
- [docker-compose.n8n.yml](docker-compose.n8n.yml)
- [docs/N8N_DEPLOYMENT.md](docs/N8N_DEPLOYMENT.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [railway.json](railway.json)
- [scripts/build-optimized.sh](scripts/build-optimized.sh)
- [scripts/test-docker-optimization.sh](scripts/test-docker-optimization.sh)
- [src/services/n8n-api-client.ts](src/services/n8n-api-client.ts)
- [tests/unit/services/n8n-api-client.test.ts](tests/unit/services/n8n-api-client.test.ts)

</details>



This page details the configuration of **n8n-mcp** to manage n8n instances via the `N8N_API_URL` and `N8N_API_KEY` environment variables, enabling all 13 workflow management tools. It also covers the **MCPNode n8n node** located in `src/n8n/`, which allows invoking n8n-mcp tools from within n8n workflows.

---

## Overview

- **n8n-mcp tools** are divided into:
  - **23 Documentation Tools:** Always available, operate on the internal node database (`nodes.db`).
  - **13 Management Tools:** Require connectivity to one or more n8n instances through REST API authentication using environment or request-provided credentials.

- Configuring n8n-mcp for n8n integration enables extended workflow management capabilities:
  - CRUD operations on workflows
  - Execution triggering and querying
  - Workflow validation and autofix
  - Workflow version control
  - Template deployment
  - Credential management and more

- Connection to n8n instances is managed by the `N8nApiClient` class, which handles API endpoint configuration, authentication, version detection, and secure HTTP transport.

- Single-instance setups use environment variables, while HTTP server deployments support multi-tenant instance contexts derived from request headers.

- The **MCPNode n8n node** offers seamless embedding of n8n-mcp management tools inside n8n workflow executions.

Sources: [src/mcp/index.ts:57-113](), [src/mcp/tools-n8n-manager.ts:1-606](), [src/mcp/handlers-n8n-manager.ts:212-352](), [src/services/n8n-api-client.ts:50-226](), [src/n8n/index.ts:1-100]()

---

## The 13 Management Tools

Once n8n-mcp has connectivity configured, these 13 tools become available:

| Tool Name                | Category          | Purpose                                              | Source range                           |
|--------------------------|-------------------|-----------------------------------------------------|--------------------------------------|
| `n8n_create_workflow`     | Workflow CRUD     | Create new workflows                                 | [src/mcp/tools-n8n-manager.ts:11-13]() |
| `n8n_get_workflow`        | Workflow CRUD     | Fetch workflow by id (detail levels: minimal/standard/full) | [src/mcp/tools-n8n-manager.ts:81-83]() |
| `n8n_update_full_workflow`| Workflow CRUD     | Full workflow replacement                            | [src/mcp/tools-n8n-manager.ts:107-109]() |
| `n8n_update_partial_workflow`| Workflow CRUD  | Incremental workflow updates via diff operations    | [src/mcp/tools-n8n-manager.ts:148-150]() |
| `n8n_delete_workflow`     | Workflow CRUD     | Delete workflow by id                                | [src/mcp/tools-n8n-manager.ts:186-188]() |
| `n8n_list_workflows`      | Workflow CRUD     | List workflows with pagination                       | [src/mcp/tools-n8n-manager.ts:211-213]() |
| `n8n_validate_workflow`   | Validation        | Server-side workflow validation                      | [src/mcp/tools-n8n-manager.ts:317-319]() |
| `n8n_autofix_workflow`    | Validation        | Automatic error correction on workflows             | [src/mcp/tools-n8n-manager.ts:360-362]() |
| `n8n_trigger_webhook_workflow`| Execution     | Trigger workflow execution via webhook call         | [src/mcp/tools-n8n-manager.ts:241-243]() |
| `n8n_executions`          | Execution         | Manage workflow executions: list, get, delete      | [src/mcp/tools-n8n-manager.ts:403-405]() |
| `n8n_health_check`        | System            | Verify API connectivity and report diagnostics      | [src/mcp/tools-n8n-manager.ts:480-482]() |
| `n8n_workflow_versions`   | Version Control   | Backup, rollback, and prune workflow versions       | [src/mcp/tools-n8n-manager.ts:506-508]() |
| `n8n_deploy_template`     | Template          | Deploy workflows from template database              | [src/mcp/tools-n8n-manager.ts:543-545]() |

Sources: [src/mcp/tools-n8n-manager.ts:9-606]()

---

## Obtaining n8n API Credentials

### n8n Cloud or Self-Hosted

1. Log into your n8n instance.
2. Go to **Settings** > **API**.
3. Create or locate an API key for use.
4. Note the base URL for your n8n instance (e.g., `https://my-instance.n8n.cloud` or `http://localhost:5678`).

**Minimum n8n version for API access:** v0.193.0+ (the client appends `/api/v1` automatically) [[src/services/n8n-api-client.ts:63-75]()].

---

## Configuration Methods

### 1. Singleton Mode (Using Environment Variables)

Set environment variables before starting n8n-mcp:

```bash
export N8N_API_URL="http://localhost:5678"
export N8N_API_KEY="your_api_key_here"

# Optional tuning
export N8N_API_TIMEOUT=30000       # Request timeout in ms (default 30s)
export N8N_API_MAX_RETRIES=3      # Retry count for requests (default 3)
```

- `N8N_API_URL` is normalized internally to ensure it ends with `/api/v1`.
- Changing `N8N_API_URL` or `N8N_API_KEY` causes a new singleton client to be created automatically [[src/mcp/handlers-n8n-manager.ts:240-260](), [src/services/n8n-api-client.ts:60-110]()].


### 2. Multi-Tenant Mode (HTTP Server Only)

For HTTP deployments managing multiple n8n instances, credentials can be supplied per request in headers:

- `x-n8n-url`: Base URL of the n8n instance.
- `x-n8n-key`: API key for the instance.
- `x-instance-id`: (optional) Unique client instance ID for caching.

The instance credentials are validated by `validateInstanceContext()` and used to create or retrieve a cached `N8nApiClient` [[src/mcp/handlers-n8n-manager.ts:270-320]()].

This mode enables multiple tenant isolation within a single n8n-mcp process.

---

## API Client Architecture and Caching

### Factory for `N8nApiClient` Instances

- A single cache (`instanceClients`) stores `N8nApiClient` instances keyed by a SHA-256 hash of `{n8nApiUrl, n8nApiKey, instanceId}`.
- A mutex (`cacheMutex`) ensures safe concurrent access to the cache.
- On every request for a client:
  - If a request-scoped context is provided, use multi-tenant path:
    - Validate context and derive cache key.
    - Return cached client or create a new one.
  - Otherwise, use or create the singleton client based on environment variables.

```mermaid
graph TB
    subgraph "N8NDocumentationMCPServer"
        ReqCall["Tool Call Request"]
        CallGetClient["getN8nApiClient(context?)"]
    end

    subgraph "Multi-Tenant Client Procurement"
        VCtx["validateInstanceContext()"]
        GenKey["createCacheKey(context) SHA-256"]
        CacheLookup{"instanceClients.has(key)?"}
        ReturnCached["Return cached N8nApiClient"]
        CreateNew["Create new N8nApiClient"]
        StoreCache["instanceClients.set(key, client)"]
    end

    subgraph "Singleton Client Procurement"
        CheckSingleton["defaultApiClient exists?"]
        ReadEnv["getN8nApiConfig()"]
        CheckUpdate["Has config changed?"]
        MakeDefault["Create defaultApiClient"]
        ReturnDefault["Return defaultApiClient"]
    end

    ReqCall -->|with context| VCtx
    VCtx --> GenKey
    GenKey --> CacheLookup
    CacheLookup -->|Hit| ReturnCached
    CacheLookup -->|Miss| CreateNew
    CreateNew --> StoreCache
    StoreCache --> ReturnCached

    ReqCall -->|no context| CheckSingleton
    CheckSingleton -->|No| ReadEnv
    CheckSingleton -->|Yes| CheckUpdate
    ReadEnv --> MakeDefault
    CheckUpdate -->|Yes| MakeDefault
    CheckUpdate -->|No| ReturnDefault
    MakeDefault --> ReturnDefault

    ReturnCached --> Return
    ReturnDefault --> Return
```

Sources: [src/mcp/handlers-n8n-manager.ts:212-352](), [tests/unit/mcp/handlers-n8n-manager.test.ts:175-229]()

---

## N8nApiClient Implementation

This client wraps HTTP requests to an n8n instance REST API.

### Construction and Configuration
- Accepts `{baseUrl, apiKey, timeout, maxRetries}` configuration.
- Normalizes `baseUrl` to strip hash, username, password, and ensure `/api/v1` suffix.
- Creates an `axios` instance with headers (`X-N8N-API-KEY`, content-type).
- Restricts redirects (max 0) for security.
  
### Request and Response Lifecycle
- Uses Axios interceptors:
  - **Request interceptor**:
    - Pins HTTP/HTTPS agents to validated IPs to prevent DNS rebinding attacks.
    - Logs all requests.
    - Redacts sensitive data (e.g., credential creates/updates) from logs.
  - **Response interceptor**:
    - Logs HTTP responses.
    - Transforms errors into standardized `N8nApiError` types to simplify client handling.

### Version Detection and Settings Filtering
- Exposes `getVersion()` asynchronously with caching.
- Fetches n8n server version on demand for compatibility fallback.
- Applies `cleanSettingsForVersion()` to workflow settings to prevent schema validation failure on older n8n versions.

```mermaid
graph LR
    subgraph "N8nApiClient Construction"
        Config["N8nApiClientConfig"]
        AxiosInit["axios.create({ baseURL: .../api/v1, headers })"]
        Config --> AxiosInit
    end
    
    subgraph "Request/Response Flow"
        ReqInt["Request Interceptor: Logging & Security Agents"]
        API["n8n REST API"]
        ResInt["Response Interceptor: Error Transformation"]
        AxiosInit --> ReqInt --> API --> ResInt
    end
    
    subgraph "Version & Settings Handling"
        VerFetch["getVersion() → fetchN8nVersion()"]
        CleanSettings["cleanSettingsForVersion()"]
        ResInt --> VerFetch --> CleanSettings
    end
```

Sources: [src/services/n8n-api-client.ts:50-210](), [tests/unit/services/n8n-api-client.test.ts:129-188]()

---

## Version Detection and Compatibility

- n8n-mcp detects the connected n8n instance version on demand and caches it.
- This version information guides compatibility in workflow management:
  - Example: the structure of workflow `settings` changes over versions.
- `cleanSettingsForVersion()` prunes unsupported fields to avoid errors on older n8n versions.

| n8n Version  | Supported Settings Features                                              |
|--------------|-------------------------------------------------------------------------|
| < 1.37.0     | Base settings (timezone, executionTimeout, etc.)                        |
| >= 1.37.0    | Adds `executionOrder`                                                    |
| >= 1.119.0   | Adds `callerPolicy`, `callerIds`, `timeSavedPerExecution`, `availableInMCP` |

Sources: [src/services/n8n-api-client.ts:213-244](), [src/services/n8n-version.ts:30-45]()

---

## Health Monitoring and Diagnostics

The `n8n_health_check` tool provides two modes:

1. **Status Mode:**
   - Quick ping to `/healthz` endpoint.
   - Fallback request to `/workflows` if `/healthz` is unavailable.
   - Returns basic connectivity status.

2. **Diagnostic Mode:**
   - Detailed report including:
     - API config environment variables status.
     - n8n version (current and latest from npm).
     - Cache hit rates and latency metrics.
     - Installed and enabled tools.
   - Useful for debugging multi-tenant setups and deployment issues.

Sources: [src/mcp/handlers-n8n-manager.ts:149-211](), [src/services/n8n-api-client.ts:149-191](), [src/mcp/tools-n8n-manager.ts:480-504]()

---

## Using MCPNode to Invoke n8n-mcp from n8n Workflows

The directory `src/n8n/` contains the **MCPNode**, a specialized n8n node that integrates with the n8n-mcp server:

- Allows n8n workflows to call MCP tools directly via the MCP protocol over HTTP or stdio.
- Supports authentication and multi-tenant instance contexts.
- Enables workflows to:
  - Search nodes and templates.
  - Validate or autofix workflows programmatically.
  - Manage executions, workflow versions, and credentials externally.
- Facilitates advanced automation scenarios integrating AI assistance via MCP semantics.

```mermaid
graph LR
    Workflow["n8n Workflow"]
    MCPNode["MCPNode (src/n8n)"]
    MCPServer["n8n-mcp Server"]
    N8nInstance["n8n Instance API"]
    
    Workflow --> MCPNode
    MCPNode -- MCP Request --> MCPServer
    MCPServer -- Proxy REST --> N8nInstance
    MCPServer -- Local DB Access --> SQLiteDB["nodes.db SQLite DB"]
```

Sources: [src/n8n/index.ts:1-100](), [src/mcp/index.ts:57-113]()

---

# Summary

To enable n8n integration with n8n-mcp:

- Provide `N8N_API_URL` and `N8N_API_KEY` for singleton or multi-tenant configurations.
- Rely on `N8nApiClient` to handle all API communication with version-aware compatibility.
- Gain access to 13 powerful management tools for workflow lifecycle control within n8n-mcp.
- Use the MCPNode n8n node (`src/n8n/`) to invoke n8n-mcp from your workflows and automate management programmatically.
- Monitor integration health using the provided `n8n_health_check` tool.

This setup enhances n8n workflows with AI-guided management and comprehensive automation capabilities.

---

# References

- Environment variables and multi-tenant support: [src/mcp/handlers-n8n-manager.ts:212-352]()
- Management tools enumeration and implementation: [src/mcp/tools-n8n-manager.ts:1-606]()
- n8n API client class and transport: [src/services/n8n-api-client.ts:50-226]()
- SQLite node database usage: [src/mcp/index.ts:57-113]()
- MCPNode n8n node for workflow embedding: [src/n8n/index.ts:1-100]()

---

# Appendix: Key Environment Variables for n8n Integration

| Variable         | Description                              | Default / Notes              |
|------------------|----------------------------------------|-----------------------------|
| `N8N_API_URL`    | Base URL of the target n8n instance    | Required for management tools |
| `N8N_API_KEY`    | API key for authenticating to n8n API  | Required                    |
| `N8N_API_TIMEOUT`| HTTP request timeout (ms)               | 30000                      |
| `N8N_API_MAX_RETRIES` | Max retries on failure               | 3                          |

Sources: [.env.example:141-158](), [src/mcp/handlers-n8n-manager.ts:212-257]()

# End of n8n Integration Setup Page

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/mcp/handlers-n8n-manager.d.ts.map](dist/mcp/handlers-n8n-manager.d.ts.map)
- [dist/mcp/handlers-n8n-manager.js](dist/mcp/handlers-n8n-manager.js)
- [dist/mcp/handlers-n8n-manager.js.map](dist/mcp/handlers-n8n-manager.js.map)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [dist/mcp/tools-n8n-manager.js](dist/mcp/tools-n8n-manager.js)
- [dist/mcp/tools-n8n-manager.js.map](dist/mcp/tools-n8n-manager.js.map)
- [src/mcp/handlers-n8n-manager.ts](src/mcp/handlers-n8n-manager.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/tools-n8n-manager.ts](src/mcp/tools-n8n-manager.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)
- [tests/unit/mcp/handlers-n8n-manager.test.ts](tests/unit/mcp/handlers-n8n-manager.test.ts)
- [tests/unit/mcp/parameter-validation.test.ts](tests/unit/mcp/parameter-validation.test.ts)
- [tests/unit/mcp/tools.test.ts](tests/unit/mcp/tools.test.ts)

</details>



This page provides a comprehensive reference for the 36 MCP (Model Context Protocol) tools available in the n8n-mcp system. The system exposes 23 documentation tools and 13 management tools, providing AI assistants with structured access to n8n's knowledge base of 1,236 nodes (812 core + 424 community).

The n8n-mcp server bridges user natural language instructions to technical entities within n8n, facilitating AI-assisted documentation queries, workflow management, validation, and template discovery. For architectural details, see [Architecture](#5). For deployment instructions, see [Quick Start](#2).

---

## Tool System Architecture

The MCP tools are managed by the `N8NDocumentationMCPServer` class, which acts as the execution hub. It routes requests to specific tool implementations, ensuring parameter validation, caching, database access, and interaction with the n8n API where applicable.

```mermaid
graph TB
    subgraph "MCP Protocol Layer"
        MCP_SERVER["N8NDocumentationMCPServer"]
        EXECUTE_TOOL["executeTool()"]
        LIST_TOOLS["ListToolsRequestSchema"]
    end

    subgraph "Tool Definitions"
        DOC_TOOLS["n8nDocumentationToolsFinal (23 docs tools)"]
        MGMT_TOOLS["n8nManagementTools (13 mgmt tools)"]
        FRIENDLY_WRAPPER["makeToolsN8nFriendly()"]
    end

    subgraph "Logic Providers"
        NODE_REPO["NodeRepository"]
        TEMPLATE_SERVICE["TemplateService"]
        WORKFLOW_VALIDATOR["WorkflowValidator"]
        N8N_HANDLERS["handlers-n8n-manager"]
        DIFF_ENGINE["handleUpdatePartialWorkflow()"]
    end

    subgraph "Data Layer"
        SQLITE["SQLite (nodes.db)"]
        N8N_API["n8n Public API"]
    end

    MCP_SERVER --> EXECUTE_TOOL
    LIST_TOOLS --> DOC_TOOLS
    LIST_TOOLS --> MGMT_TOOLS

    EXECUTE_TOOL --> NODE_REPO
    EXECUTE_TOOL --> TEMPLATE_SERVICE
    EXECUTE_TOOL --> WORKFLOW_VALIDATOR
    EXECUTE_TOOL --> N8N_HANDLERS
    EXECUTE_TOOL --> DIFF_ENGINE

    NODE_REPO --> SQLITE
    TEMPLATE_SERVICE --> SQLITE
    N8N_HANDLERS --> N8N_API
    DIFF_ENGINE --> N8N_API
```

Sources: [src/mcp/server.ts:170-220](), [src/mcp/tools.ts:3-160](), [src/mcp/tools-n8n-manager.ts:1-250]()

---

## Tool Categories

### 4.1 Documentation Tools

These 7 core tools enable AI agents to query the extensive knowledge base of 1,236 nodes (n8n core + community). They operate independently of the n8n API key and include:

- `search_nodes`: Full-text search with FTS5 to find nodes by keyword, category, or capabilities.
- `get_node`: Retrieve node documentation at varying levels of detail (`minimal`, `standard`, `full`).
- `tools_documentation`: Self-documenting help system for the MCP server’s own toolset.

For a thorough guide, see [Documentation Tools](#4.1).

Sources: [src/mcp/tools.ts:35-137](), [src/mcp/tools-documentation.ts:68-154]()

---

### 4.2 Template Tools

These tools provide access to n8n’s large library of 2,709 prebuilt workflow templates:

- `search_templates`: Supports multiple search modes:
  - `keyword`: textual template content.
  - `by_nodes`: templates containing specific nodes.
  - `by_task`: task-centric searches.
  - `by_metadata`: filtering by tags, authors, or categories.
- `get_template`: Retrieves sanitized workflow JSON suitable for deployment.

For details, see [Template Tools](#4.2).

Sources: [src/templates/template-service.ts:15-28](), [src/mcp/tools.ts:210-250]()

---

### 4.3 Validation Tools

Validation ensures AI-generated node and workflow configurations conform to n8n runtime rules:

- `validate_node`: Schema-based validation with 4 profiles (`strict`, `runtime`, `ai-friendly`, `minimal`).
- `validate_workflow`: Comprehensive workflow validation including node connections and expression correctness.

These tools leverage multi-level validators and cater for different use cases including AI assistance and runtime checks.

For usage and profiles, see [Validation Tools](#4.3).

Sources: [src/services/enhanced-config-validator.ts:24-35](), [src/mcp/tools.ts:139-200]()

---

### 4.4 Workflow Management Tools

This set of 13 tools allows full lifecycle management of workflows on a connected n8n instance. Requires `N8N_API_URL` and `N8N_API_KEY` environment variables or instance context configuration.

**Main categories:**

- **CRUD Operations:**  
  `n8n_create_workflow`, `n8n_get_workflow`, `n8n_update_full_workflow`, `n8n_delete_workflow`

- **Incremental Updates:**   
  `n8n_update_partial_workflow` — supports array diffs for granular control.

- **Auxiliary Management:**  
  `n8n_autofix_workflow` (automatic problem fixes), `n8n_audit_instance` (security posture scan), `n8n_manage_credentials` (credentials CRUD and schema)

- **Execution and Testing:**  
  Supports execution retrieval, deletion, testing workflows, and triggering webhook executions.

For complete method descriptions and schema, see [Workflow Management Tools](#4.4).

Sources: [src/mcp/tools-n8n-manager.ts:10-350](), [src/mcp/handlers-n8n-manager.ts:10-320]()

---

### 4.5 Tool Documentation System

A subsystem focused on AI-assisted tool documentation generation and delivery:

- Supports generation of in-depth contextual documentation for 537 community nodes.
- Provides "essentials" and "full" documentation modes.
- Integrated with local LLMs for offline AI enrichment.
- Documentation is accessible via the `tools_documentation` tool and aids agents in generating informed responses.

For architecture and usage, see [Tool Documentation System](#4.5).

Sources: [src/mcp/tools-documentation.ts:3-66](), [src/mcp/tool-docs/index.ts:33-72]()

---

## Bridging Natural Language to Code Entity Space

This diagram demonstrates how user natural language intents map into specific MCP tools and the underlying code implementations that fulfill them. It emphasizes identifiers found in code (classes, functions, routes, files) to facilitate code exploration and debugging.

```mermaid
graph LR
    subgraph "Natural Language Space (User Intent)"
        U1["'Find Slack nodes'"]
        U2["'Fix webhook errors'"]
        U3["'Audit instance for security'"]
    end

    subgraph "MCP Tool Layer (Protocol)"
        T1["search_nodes"]
        T2["n8n_update_partial_workflow"]
        T3["n8n_audit_instance"]
    end

    subgraph "Code Entity Space (Implementation)"
        CE1["NodeRepository.searchNodesFTS()"]
        CE2["handleUpdatePartialWorkflow()"]
        CE3["handleAuditInstance()"]
        SVC1["CredentialScanner.scanWorkflows()"]
    end

    U1 --> T1
    U2 --> T2
    U3 --> T3

    T1 --> CE1
    T2 --> CE2
    T3 --> CE3
    CE3 --> SVC1
```

Sources: [src/mcp/server.ts:31-33](), [src/database/node-repository.ts:89-100](), [src/services/credential-scanner.ts:1-15]()

---

## Parameter Validation

The MCP server implements strict input parameter validation to ensure clients send valid requests and prevent erroneous or insecure calls.

| Validation Type       | Code Entity                 | Behavior                                                   |
|-----------------------|-----------------------------|------------------------------------------------------------|
| **JSON-RPC Schema**   | `CallToolRequestSchema`      | Validates protocol and JSON-RPC request syntax.            |
| **Required Parameters** | `N8NDocumentationMCPServer.validateToolParams()` | Throws error if required parameters like `nodeType` or `config` are missing. |
| **Empty String Check** | `validateToolParams()`       | Rejects empty string values for fields like `query` to avoid invalid indexing (Issue #275). |

This ensures robustness and predictable service behavior.

Sources: [src/mcp/server.ts:4-9](), [tests/unit/mcp/parameter-validation.test.ts:35-83]()

---

# Navigating Further

This page provides a high-level summary and architectural overview of all 36 MCP tools. For detailed parameter descriptions, response formats, and example use cases, please consult the dedicated child pages:

- [Documentation Tools](#4.1)  
- [Template Tools](#4.2)  
- [Validation Tools](#4.3)  
- [Workflow Management Tools](#4.4)  
- [Tool Documentation System](#4.5)  

Each category page dives deep into the individual tools, their schemas, and interactions.

---

Sources:  
[src/mcp/server.ts](),  
[src/mcp/tools.ts](),  
[src/mcp/tools-n8n-manager.ts](),  
[src/mcp/handlers-n8n-manager.ts](),  
[src/mcp/tools-documentation.ts](),  
[src/templates/template-service.ts](),  
[src/database/node-repository.ts](),  
[tests/unit/mcp/parameter-validation.test.ts]()

---

# Page: Documentation Tools

# Documentation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/secret_scanning.yml](.github/secret_scanning.yml)
- [data/nodes.db-shm](data/nodes.db-shm)
- [data/nodes.db-wal](data/nodes.db-wal)
- [data/workflow-patterns.json](data/workflow-patterns.json)
- [src/mcp/tool-docs/discovery/search-nodes.ts](src/mcp/tool-docs/discovery/search-nodes.ts)
- [src/mcp/tool-docs/index.ts](src/mcp/tool-docs/index.ts)
- [src/mcp/tool-docs/system/index.ts](src/mcp/tool-docs/system/index.ts)
- [src/mcp/tool-docs/system/n8n-health-check.ts](src/mcp/tool-docs/system/n8n-health-check.ts)
- [src/mcp/tool-docs/templates/get-template.ts](src/mcp/tool-docs/templates/get-template.ts)
- [src/mcp/tool-docs/workflow_management/index.ts](src/mcp/tool-docs/workflow_management/index.ts)
- [src/mcp/tool-docs/workflow_management/n8n-create-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-create-workflow.ts)
- [src/mcp/tool-docs/workflow_management/n8n-delete-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-delete-workflow.ts)
- [src/mcp/tools-documentation.ts](src/mcp/tools-documentation.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/parsers/property-extractor.ts](src/parsers/property-extractor.ts)
- [src/scripts/mine-workflow-patterns.ts](src/scripts/mine-workflow-patterns.ts)
- [src/services/node-documentation-service.ts](src/services/node-documentation-service.ts)
- [tests/test-node-documentation-service.js](tests/test-node-documentation-service.js)
- [tests/unit/mcp/parameter-validation.test.ts](tests/unit/mcp/parameter-validation.test.ts)
- [tests/unit/mcp/tools.test.ts](tests/unit/mcp/tools.test.ts)

</details>



## Purpose and Scope

This document covers the **7 core documentation tools** that provide AI assistants with comprehensive access to n8n node information without requiring n8n API configuration. These tools enable node discovery, detailed configuration exploration, and template retrieval. They operate entirely on the pre-built SQLite database (`data/nodes.db`) and deliver fast responses with zero external dependencies.

The core documentation tools include:

1. `search_nodes` - Full-text search across 1,236 nodes (806 core + 430 community)  
2. `get_node` - Unified node information retrieval with multiple detail levels and modes  
3. `tools_documentation` - Self-documentation system presenting MCP tool documentation  
4. `search_templates` - Unified template search with 5 distinct search modes  
5. `get_template` - Retrieve complete workflow JSON for a template ID  
6. `validate_node` - Validate node configuration against schema  
7. `validate_workflow` - Complete workflow structure and expression validation  

These tools are foundational to n8n-mcp’s documentation capabilities, enabling discovery, detailed configuration, validation, and guided usage of nodes and workflow templates.

Sources: [src/mcp/tools.ts:1-300](), [src/mcp/tools-documentation.ts:1-155](), [src/mcp/server.ts:380-774]()

---

## Tool Overview

n8n-mcp documentation tools are designed around a progressive workflow utilized by AI agents and users:

### Discovery Phase
Find and explore nodes by keyword, category, or AI capabilities.

- **`search_nodes`**: Performs SQLite FTS5 full-text search on node names, descriptions, categories, and aliases. Prioritizes frequently used nodes and distinguishes verified community nodes. Supports logical modes (`OR`, `AND`, `FUZZY`) and inclusion of usage examples or resource/operation trees with results.

### Detail Phase
Focused detailed introspection of node schema, documentation, and properties.

- **`get_node`**: Retrieves detailed node information at progressive detail levels (`minimal`, `standard`, `full`). Supports multiple modes (`info`, `docs`, `search_properties`, `versions`, `compare`). Provides properties schema, usage documentation in Markdown, and property search.

- **`tools_documentation`**: Returns comprehensive or essential documentation about any MCP tool or special topics like code node guides.

### Example and Template Phase
Learn from existing workflows and curated templates.

- **`search_templates`**: Searches across 2,700+ workflow templates with modes to find by keyword, nodes used, task category, metadata filters, or workflow patterns mined from templates.

- **`get_template`**: Retrieves the full workflow JSON of a selected template, ready for direct n8n import.

### Validation Phase
Ensure correctness and compliance of node configuration and workflows.

- **`validate_node`**: Validates individual node configuration with minimal or full validation profiles.

- **`validate_workflow`**: Validates entire workflow including nodes, connections, and expressions.

---

### Tool Availability Summary

| Tool                | Purpose                                                | Avg Response    | Token Cost       | Key Params                                |
|---------------------|--------------------------------------------------------|-----------------|------------------|-------------------------------------------|
| `search_nodes`      | Full-text node search                                  | 20-50 ms        | 2,000-10,000     | `query`, `mode`, `includeExamples`       |
| `get_node`          | Retrieve node schema and docs                          | 20-150 ms       | 500-20,000       | `nodeType`, `detail`, `mode`              |
| `tools_documentation`| Get documentation on MCP tools and topics             | <10 ms          | 1,000-8,000      | `topic`, `depth`                          |
| `search_templates`  | Search workflows templates                             | 50-100 ms       | 2,000-8,000      | `searchMode`, `query`, `task`             |
| `get_template`      | Retrieve complete workflow JSON                        | 20-50 ms        | 5,000-15,000     | `templateId`, `mode`                      |
| `validate_node`     | Validate node config                                   | 50-100 ms       | 500-1,500        | `nodeType`, `config`, `profile`           |
| `validate_workflow` | Validate entire workflow                               | 100-500 ms      | 10,000+          | `workflow`, `options`                      |

Sources: [src/mcp/tools.ts:10-80](), [src/mcp/tools-documentation.ts:147-152](), [src/mcp/tool-docs/templates/search-templates.ts:130-135]()

---

## Tool Architecture and Data Flow

### System Component Mapping

```mermaid
graph TB
    subgraph "MCP_Server_Layer"
        Server["N8NDocumentationMCPServer"]
        ToolDef["n8nDocumentationToolsFinal (Tool Definitions)"]
        ToolDoc["toolsDocumentation (Docs Lookup)"]
    end
    
    subgraph "Service_Layer"
        PropExt["PropertyExtractor"]
        TempServ["TemplateService"]
        NodeRepo["NodeRepository"]
    end
    
    subgraph "Data_Access_Layer"
        Adapter["DatabaseAdapter (SQLite access)"]
    end
    
    subgraph "Storage_Layer"
        NodesDB[("nodes table")]
        NodesFTS[("nodes_fts (FTS5 index)")]
        PatternsJSON[("workflow-patterns.json")]
    end
    
    Server -->|executeTool| ToolDef
    Server -->|getToolDocumentation| ToolDoc
    Server -->|get_node| PropExt
    Server -->|search_templates| TempServ
    Server -->|search_nodes / validate_node| NodeRepo
    
    PropExt --> NodeRepo
    TempServ --> Adapter
    TempServ -.-> PatternsJSON
    
    NodeRepo --> Adapter
    Adapter --> NodesDB
    Adapter --> NodesFTS
```

**Key code locations:**  

- `N8NDocumentationMCPServer.executeTool()` — Dispatch and execution of tools [src/mcp/server.ts:380-774]()  
- `n8nDocumentationToolsFinal` — Tool definitions with input schema and documentation [src/mcp/tools.ts:9-300]()  
- `getToolDocumentation` — Tool documentation string generator [src/mcp/tools-documentation.ts:3-66]()  
- `PropertyExtractor` — Extracts properties schema and operations from node classes [src/parsers/property-extractor.ts:3-210]()  
- `TemplateService` — Template search and retrieval [src/mcp/tool-docs/templates/search-templates.ts:1-151]()  
- `NodeRepository` & `DatabaseAdapter` — SQL and FTS data access to nodes database [src/services/node-documentation-service.ts:59-300]()  

Sources: [src/mcp/server.ts:1-1500](), [src/mcp/tools.ts:1-300](), [src/parsers/property-extractor.ts:1-210](), [src/mcp/tool-docs/templates/search-templates.ts:1-151](), [src/services/node-documentation-service.ts:59-300]()

---

### Data Flow: From Natural Language Query to Detailed Node Info

```mermaid
sequenceDiagram
    participant AI as "AI Assistant"
    participant Server as "N8NDocumentationMCPServer"
    participant Repo as "NodeRepository"
    participant Extractor as "PropertyExtractor"
    participant DB as "DatabaseAdapter/SQLite"

    Note over AI,DB: Discovery Phase - Search Nodes
    
    AI->>Server: search_nodes({query: "webhook", includeOperations:true})
    Server->>Repo: searchNodes(query, mode, filters)
    Repo->>DB: FTS5 MATCH 'webhook'
    DB-->>Repo: Ranked nodes + metadata
    Repo-->>Server: Node list with optional operation trees
    Server-->>AI: Relevant nodes with descriptions

    Note over AI,DB: Detail Phase - Get Node Schema
    
    AI->>Server: get_node({nodeType: "nodes-base.slack", detail:"standard", mode:"info"})
    Server->>Extractor: extractProperties(nodeClass)
    Extractor->>Repo: fetchNodeSchema(nodeType)
    Repo->>DB: SELECT properties_schema FROM nodes WHERE node_type=?
    DB-->>Repo: JSON schema data
    Repo-->>Extractor: Schema and metadata JSON
    Extractor-->>Server: Normalized properties + operations
    Server-->>AI: Detailed node properties and requirements

    Note over AI,DB: Documentation / Validation
    
    AI->>Server: tools_documentation({topic:"get_node", depth:"full"})
    Server->>ToolDoc: getToolDocumentation("get_node", "full")
    ToolDoc-->>Server: Markdown documentation
    Server-->>AI: Comprehensive docs

    AI->>Server: validate_node({nodeType:"nodes-base.slack", config:{...}})
    Server->>Repo: validateNodeConfig(nodeType, config)
    Repo-->>Server: Validation result {valid:true, errors:[], warnings:[]}
    Server-->>AI: Validation report
```

The above sequence demonstrates how a natural language search or request transitions through server layers, invoking repository queries, property extraction, and tool documentation generation, resulting in detailed, structured responses for AI or user consumption.

Sources: [src/mcp/server.ts:380-774](), [src/mcp/tools.ts:35-137](), [src/parsers/property-extractor.ts:3-210]()  

---

## Tool Reference Detail

### 1. `search_nodes`

**Description**: Performs a full-text search over node metadata using SQLite FTS5. Returns a ranked list of up to 20 nodes matching the search query. Prioritizes core nodes frequently used in workflows, supports logical modes (`OR`, `AND`, `FUZZY`). Optionally returns top template examples or resource/operation trees by expanding results.

**Input Parameters:**

| Parameter        | Type                             | Description                                           |
|------------------|---------------------------------|-------------------------------------------------------|
| `query`          | `string` (required)             | Search keywords; can use quotes for exact phrases     |
| `limit`          | `number` (default:20)           | Max results to return, capped at 100                   |
| `mode`           | `'OR' | 'AND' | 'FUZZY'`        | Search logic mode, default is `'OR'`                   |
| `includeExamples`| `boolean` (default: false)      | Include top 2 template usage examples per node         |
| `includeOperations`| `boolean` (default: false)     | Include resource and operation tree for nodes          |
| `source`         | `'all' | 'core' | 'community' | 'verified'` | Filter by node source (default: 'all')   |

**Implementation Note**: The tool queries the FTS5 virtual table `nodes_fts` in the SQLite database for matching nodes and retrieves metadata from `nodes` table. The community and verified node flags help prioritize trustworthy community nodes.

Sources: [src/mcp/tools.ts:35-79](), [src/mcp/tool-docs/discovery/search-nodes.ts:1-66]()

---

### 2. `get_node`

**Description**: Retrieves detailed information about a specific node type, supporting multiple modes and detail levels:

- `mode='info'` (default): Returns properties schema details at varying `detail` levels (`minimal`, `standard`, `full`).  
- `mode='docs'`: Returns markdown documentation for the node.  
- `mode='search_properties'`: Searches properties by keyword within the node schema.  
- `mode='versions' | 'compare' | 'breaking' | 'migrations'`: Provides version-related metadata.

**Key Input Parameters:**

| Parameter          | Type                                 | Description                                      |
|--------------------|-------------------------------------|------------------------------------------------|
| `nodeType`          | `string` (required)                 | Full node type identifier, e.g., `nodes-base.slack` |
| `detail`            | `'minimal' | 'standard' | 'full'`   | Detail level for schema (default: `standard`)  |
| `mode`              | `'info'|'docs'|'search_properties'| 'versions'|'compare'|'breaking'|'migrations'` | Operation mode |
| `propertyQuery`     | `string`                            | For `search_properties` mode: keyword to find properties |
| `includeExamples`   | `boolean`                          | Include real-world examples in `info` mode      |
| `fromVersion`, `toVersion` | `string`                     | For version comparison modes                    |

**Implementation Detail**: 

- Uses `PropertyExtractor` to normalize node property schemas.  
- Utilizes database queries to fetch stored Markdown docs.  
- Supports searching nested properties for quick config reference.

Sources: [src/mcp/tools.ts:81-137](), [src/mcp/tools-documentation.ts:87-99](), [src/parsers/property-extractor.ts:3-210]()

---

### 3. `tools_documentation`

**Description**: Returns documentation for any MCP tool or special topic. Calling without parameters gives a quick start guide; specifying `topic` returns focused doc for that tool.

**Input Schema:**

| Parameter | Type                                          | Description                                 |
|-----------|-----------------------------------------------|---------------------------------------------|
| `topic`   | `string` (optional)                           | Tool name (e.g. "search_nodes") or special topic |
| `depth`   | `'essentials' | 'full'` (default: 'essentials') | Level of documentation detail               |

**Special Topics**: `javascript_code_node_guide`, `python_code_node_guide` for code node best practices.

**Implementation Detail**: Looks up documentation objects in `toolsDocumentation` map and formats Markdown based on requested depth.

Sources: [src/mcp/tools.ts:10-33](), [src/mcp/tools-documentation.ts:1-66](), [src/mcp/tool-docs/index.ts:3-70]()

---

### 4. `search_templates`

**Description**: Unified search across 2,700+ curated workflow templates with multiple modes:

- `keyword`: Text search of template names and descriptions.  
- `by_nodes`: Find templates using specified nodes by type.  
- `by_task`: Curated task categories (e.g., `webhook_processing`, `ai_automation`).  
- `by_metadata`: Filter by workflow complexity, required services, or setup time.  
- `patterns`: Returns mined workflow architecture patterns.

**Key Parameters:**

| Parameter    | Type                                        | Description                                |
|--------------|---------------------------------------------|--------------------------------------------|
| `searchMode` | `'keyword' | 'by_nodes' | 'by_task' | 'by_metadata' | 'patterns'` | Search mode, default `'keyword'`          |
| `query`      | `string` (for `keyword` mode)               | Text search query                          |
| `nodeTypes`  | `string[]` (for `by_nodes` mode)            | Array of node type strings                  |
| `task`       | `string` (for `by_task` mode)                | Task category name                         |

**Implementation Detail**: Uses database indices, JSON metadata, and a workflow pattern list in `workflow-patterns.json`.

Sources: [src/mcp/tool-docs/templates/search-templates.ts:1-151](), [src/scripts/mine-workflow-patterns.ts:15-55]()

---

### 5. `get_template`

**Description**: Retrieve complete workflow JSON for a given template ID. Response includes full workflow structure ready for import.

**Input Parameters:**

| Parameter    | Type                        | Description                                     |
|--------------|-----------------------------|-------------------------------------------------|
| `templateId` | `number` (required)          | Numeric template ID obtained from `search_templates` |
| `mode`       | `'nodes_only' | 'structure' | 'full'` | Level of detail; default is `'full'` |

**Response**: Returns entire workflow JSON including nodes, connections, settings, author data, etc.

Sources: [src/mcp/tool-docs/templates/get-template.ts:1-82]()

---

### 6. `validate_node`

**Description**: Validates an individual node’s configuration. Supports two validation modes: 

- `minimal`: Quick required field checks.  
- `full`: Comprehensive validation with errors, warnings, and suggestions.

**Key Parameters:**

| Parameter     | Type                         | Description                               |
|---------------|------------------------------|-------------------------------------------|
| `nodeType`    | `string` (required)           | Node type to validate                    |
| `config`      | `object` (required)           | Configuration object for the node       |
| `mode`        | `'minimal' | 'full'` (default: `'full'`) | Validation detail level                  |
| `profile`     | `'strict' | 'runtime' | 'ai-friendly' | 'minimal'` | Validation profile (default: 'ai-friendly') |

Sources: [src/mcp/tools.ts:139-167]()

---

### 7. `validate_workflow`

**Description**: Performs validation for an entire workflow JSON object including nodes, interconnections, and expression syntax. Supports options to enable/disable nodes, connection, or expression validation.

**Key Parameters:**

| Parameter | Type                   | Description                          |
|-----------|------------------------|------------------------------------|
| `workflow`| `object` (required)    | Workflow JSON object to validate    |
| `options` | `object` (optional)    | Validation flags including profile |

Sources: [src/mcp/tools.ts:263-294]()

---

## Best Practices

### The Standard Workflow Pattern for AI Usage

AI assistants and users are instructed to follow a workflow for efficient and accurate node exploration:

1. **Search for the node** using `search_nodes` with relevant keywords or categories to find candidate node types.  
2. **Retrieve node details** by calling `get_node` with `detail='standard'` first to get essential configuration properties. Use the `docs` mode for human-readable documentation if needed.  
3. **Explore workflows** using `search_templates` specifying nodes or tasks to find typical usage patterns.  
4. **Validate your configuration** with `validate_node` before generating or executing workflows.  
5. **If building or importing a template workflow**, get full workflow JSON using `get_template` and validate using `validate_workflow`.

### Performance Characteristics

- `search_nodes` and `get_node` (minimal/standard): Average response times under 50 ms with low token costs.  
- `validate_node` and `get_template`: Fast (under 100 ms) suitable for interactive validation.  
- `validate_workflow` and `get_node` (full detail): Moderate response times (100-500 ms), due to larger data and processing.  

### Parameter Validation Highlights

- All tools rigorously check for required parameters, throwing meaningful errors for missing or invalid inputs.  
- String parameters must not be empty; zero or false are accepted valid values. This prevents silent failures or token overuse.  
- Complex parameters like `nodeTypes` in `search_templates` are properly typed and validated as arrays of strings.

Sources: [tests/unit/mcp/parameter-validation.test.ts:1-180](), [tests/unit/mcp/tools.test.ts:1-190](), [src/mcp/tools-documentation.ts:85-104]()

---

This page consolidates detailed technical documentation on the **7 core Documentation Tools** of n8n-mcp, their input/output specifications, architectural relationships, data flow, implementation notes, and usage best practices.

# End of Page

Sources:  
[src/mcp/tools.ts:1-300](),  
[src/mcp/tools-documentation.ts:1-155](),  
[src/mcp/tool-docs/index.ts:1-73](),  
[src/mcp/tool-docs/discovery/search-nodes.ts:1-66](),  
[src/mcp/tool-docs/templates/search-templates.ts:1-151](),  
[src/mcp/tool-docs/templates/get-template.ts:1-82](),  
[src/parsers/property-extractor.ts:3-210](),  
[src/services/node-documentation-service.ts:59-300](),  
[tests/unit/mcp/parameter-validation.test.ts:1-180](),  
[tests/unit/mcp/tools.test.ts:1-190](),  
[src/mcp/server.ts:380-774]()

---

# Page: Template Tools

# Template Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/process-batch-metadata.ts](scripts/process-batch-metadata.ts)
- [src/database/node-repository.ts](src/database/node-repository.ts)
- [src/database/schema.sql](src/database/schema.sql)
- [src/mcp/tool-docs/configuration/get-node.ts](src/mcp/tool-docs/configuration/get-node.ts)
- [src/mcp/tool-docs/templates/index.ts](src/mcp/tool-docs/templates/index.ts)
- [src/mcp/tool-docs/templates/search-templates.ts](src/mcp/tool-docs/templates/search-templates.ts)
- [src/mcp/tool-docs/validation/validate-node.ts](src/mcp/tool-docs/validation/validate-node.ts)
- [src/mcp/tool-docs/workflow_management/n8n-executions.ts](src/mcp/tool-docs/workflow_management/n8n-executions.ts)
- [src/mcp/tool-docs/workflow_management/n8n-get-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-get-workflow.ts)
- [src/scripts/fetch-templates-robust.ts](src/scripts/fetch-templates-robust.ts)
- [src/scripts/fetch-templates.ts](src/scripts/fetch-templates.ts)
- [src/services/error-execution-processor.ts](src/services/error-execution-processor.ts)
- [src/services/execution-processor.ts](src/services/execution-processor.ts)
- [src/services/workflow-versioning-service.ts](src/services/workflow-versioning-service.ts)
- [src/templates/batch-processor.ts](src/templates/batch-processor.ts)
- [src/templates/metadata-generator.ts](src/templates/metadata-generator.ts)
- [src/templates/template-fetcher.ts](src/templates/template-fetcher.ts)
- [src/templates/template-repository.ts](src/templates/template-repository.ts)
- [src/templates/template-service.ts](src/templates/template-service.ts)
- [tests/integration/templates/metadata-operations.test.ts](tests/integration/templates/metadata-operations.test.ts)
- [tests/unit/services/error-execution-processor.test.ts](tests/unit/services/error-execution-processor.test.ts)
- [tests/unit/services/template-service.test.ts](tests/unit/services/template-service.test.ts)
- [tests/unit/templates/batch-processor.test.ts](tests/unit/templates/batch-processor.test.ts)
- [tests/unit/templates/metadata-generator.test.ts](tests/unit/templates/metadata-generator.test.ts)
- [tests/unit/templates/template-repository-security.test.ts](tests/unit/templates/template-repository-security.test.ts)

</details>





## Purpose and Scope

This document covers the Template Tools category of n8n-mcp's MCP tools. These tools enable AI assistants to discover and retrieve workflow templates from a curated library of 2,709 templates sourced from n8n.io.

Template Tools provide read-only access to pre-built workflows with metadata for smart filtering. They are always available and do not require n8n API configuration to search, though the management tools ([4.4 Workflow Management Tools](#)) are required to deploy them.

**Tools covered:**
- `search_templates` - Search templates by keyword, nodes, task, or metadata.
- `get_template` - Retrieve complete workflow JSON for a template.

---

## Template Tools Architecture

The following diagram depicts the data flow from the MCP client through the server and service layers to the SQLite backed template database, utilizing full-text search and indexing for efficient discovery.

**Natural Language to Code Entity Space: Template Discovery**

```mermaid
graph TB
    Client["MCP Client<br/>(e.g. Claude Desktop)"]
    Server["N8NDocumentationMCPServer<br/>(src/mcp/server.ts)"]
    ToolHandler["executeTool()<br/>(search_templates / get_template handlers)"]
    TemplateService["TemplateService<br/>(src/templates/template-service.ts)"]
    TemplateRepository["TemplateRepository<br/>(src/templates/template-repository.ts)"]
    Database[("nodes.db<br/>(SQLite Database)")]
    TemplateFTS["templates_fts<br/>(FTS5 virtual table)"]
    
    Client -->|"JSON-RPC: call tool"| Server
    Server --> ToolHandler
    ToolHandler -->|"listNodeTemplates / searchTemplates / getTemplate"| TemplateService
    TemplateService --> TemplateRepository
    TemplateRepository -->|"SQLite queries"| Database
    TemplateRepository -->|"FTS5 MATCH queries"| TemplateFTS
    TemplateFTS -.-> Database
    
    style ToolHandler fill:#f9f9f9
    style TemplateService fill:#f9f9f9
    style Database stroke-width:2px
```

**Sources:** [src/mcp/server.ts:1-43](), [src/templates/template-service.ts:61-140](), [src/templates/template-repository.ts:29-107]()

---

## Template Data Model

Templates are stored primarily in the `templates` table. The key columns relevant to Template Tools are:

| Column               | Type    | Description                                   |
| -------------------- | ------- | ---------------------------------------------|
| `id`                 | INTEGER | Primary key                                   |
| `workflow_id`         | INTEGER | Unique workflow ID                            |
| `name`               | TEXT    | Template name                                |
| `description`        | TEXT    | Template description                         |
| `author_name`         | TEXT    | Author's full name                           |
| `author_username`     | TEXT    | Author username                             |
| `author_verified`     | INTEGER | Verified status flag (0/1)                    |
| `nodes_used`          | TEXT    | JSON-string array of node types used           |
| `workflow_json_compressed` | TEXT    | Base64-encoded gzip compressed full workflow JSON |
| `categories`          | TEXT    | JSON-string array of categories               |
| `views`               | INTEGER | Number of times template viewed               |
| `metadata_json`       | TEXT    | AI-generated structured metadata JSON        |

A secondary table `template_node_configs` contains pre-extracted node configurations per template's nodes, annotated with complexity, expressions, credential usage, and ranking by template popularity. This supports advanced "search by example" features.

```mermaid
erDiagram
    templates {
        INTEGER id PK
        INTEGER workflow_id UK
        TEXT name
        TEXT description
        TEXT author_name
        TEXT author_username
        INTEGER author_verified
        TEXT nodes_used "JSON array"
        TEXT workflow_json_compressed "Base64 Gzip compressed"
        TEXT categories "JSON array"
        INTEGER views
        TEXT metadata_json "AI-generated metadata"
    }
    
    template_node_configs {
        INTEGER id PK
        TEXT node_type FK
        INTEGER template_id FK
        TEXT template_name
        INTEGER template_views
        TEXT node_name
        TEXT parameters_json
        TEXT credentials_json
        INTEGER has_credentials
        INTEGER has_expressions
        TEXT complexity "simple | medium | complex"
        TEXT use_cases
        INTEGER rank "1 = best"
    }
    
    templates ||--o{ template_node_configs : "contains"
```

**Key implementation notes:**
- Workflows are sanitized to remove API keys before compression and storage.
- Compression leverages gzip and stores workflows base64 encoded to reduce storage size.
- Full-text search (FTS5) virtual tables and triggers keep template indexes in sync for fast keyword lookup.
- A threshold of 10+ views filters out infrequently used templates from inclusion to improve relevance.
- Node extraction ranks node configurations by template popularity to optimize example selection.

**Sources:** [src/database/schema.sql:86-139](), [src/templates/template-repository.ts:29-175](), [src/scripts/fetch-templates.ts:32-156]()

---

## Tool: `search_templates`

The `search_templates` tool provides four search modes over the 2,709-template corpus to meet diverse lookup needs.

### 1. Keyword Search (default mode)
- Queries the `templates_fts` FTS5 virtual table for name and description text matches.
- Leverages SQLite FTS5 `MATCH` queries, enabling fast full-text retrieval.
- Returns paginated list sorted by relevance and recency.
- Implemented in `TemplateRepository.searchTemplates(query, limit, offset)` and invoked by `TemplateService.searchTemplates` [src/templates/template-repository.ts:241-257](), [src/templates/template-service.ts:130-146]().

### 2. Search by Nodes (`by_nodes`)
- Finds templates containing specified n8n node types.
- Node types are resolved via `resolveTemplateNodeTypes()` to handle variant forms and aliases.
- Regex `LIKE` conditions on `nodes_used` JSON string enable partial matching of node presence.
- Results sorted by template view counts and creation date.
- Implemented in `TemplateRepository.getTemplatesByNodes(nodeTypes, limit, offset)`, called by service [src/templates/template-repository.ts:179-195](), [src/templates/template-service.ts:71-82]().

### 3. Search by Task (`by_task`)
- Filters templates mapped to a predefined set of task categories like `ai_automation` or `email_automation`.
- Tasks correspond to filter sets on template metadata or categories.
- Implemented in `TemplateRepository.getTemplatesForTask(task, limit, offset)` and `TemplateService.getTemplatesForTask` [src/templates/template-repository.ts:198-210](), [src/templates/template-service.ts:151-162]().

### 4. Search by Metadata (`by_metadata`)
- Performs filtering based on AI-generated metadata stored in JSON, such as:
  - `category`
  - `complexity` (simple, medium, complex)
  - `maxSetupMinutes`, `minSetupMinutes` (setup time range)
  - `requiredService`
  - `targetAudience`
- Query parameters safely parameterized to prevent SQL injection.
- Uses JSON extraction (`json_extract(metadata_json, '$.field')`) and `LIKE` operators for array matches.
- Results ordered by views and metadata generation date.
- Implemented in `TemplateRepository.searchTemplatesByMetadata(filters, limit, offset)` and service wrapper [src/templates/template-repository.ts:217-239](), [src/templates/template-service.ts:222-244]().

---

## Tool: `get_template`

Returns detailed template workflow information by its unique `id`. The `mode` argument controls the detail level:

| Mode          | Description                          | Implementation highlights                     |
| ------------- | ---------------------------------- | --------------------------------------------|
| `nodes_only`  | List only node types and names     | Maps `workflow.nodes` entries with type and name [src/templates/template-service.ts:95-104]() |
| `structure`   | Nodes and connections (topology)   | Includes nodes with id, type, name, position plus connections [src/templates/template-service.ts:106-118]() |
| `full`        | Full workflow JSON and metadata    | Decompresses `workflow_json_compressed`, parses JSON [src/templates/template-service.ts:120-124]()   |

### Retrieval and Decompression Flow

```mermaid
sequenceDiagram
    participant TS as TemplateService
    participant TR as TemplateRepository
    participant Z as zlib (Node.js)
    
    TS->>TR: getTemplate(id)
    TR->>TR: SQL Query templates table
    TR->>Z: Gzip decompress workflow_json_compressed (base64 decoded)
    Z-->>TR: Decompressed JSON string
    TR-->>TS: StoredTemplate with decompressed workflow JSON
    TS->>TS: Parse JSON, format response per mode
```

**Sources:** [src/templates/template-service.ts:87-125](), [src/templates/template-repository.ts:148-157](), [src/mcp/tool-docs/templates/get-template.ts:25-31]()

---

## Node Configuration Extraction from Templates

To support advanced "by_nodes" and configuration example searches, individual node configurations are extracted from templates and stored separately.

Implemented in `src/scripts/fetch-templates.ts`, the extraction process:

1. **Decompress Workflow JSON:** The compressed workflow JSON is gunzipped and parsed [src/scripts/fetch-templates.ts:50-58]().
2. **Filter Nodes:** Skips UI-only nodes (like sticky notes without parameters).
3. **Extract Node Parameters:** For each node, stores parameters, credentials (if any), and flags for complexity and expression usage [src/scripts/fetch-templates.ts:59-77]().
4. **Database Insert & Rank:** Inserts extracted node configs into `template_node_configs` table and ranks by template popularity (views) [src/scripts/fetch-templates.ts:98-131]().

The extracted data enables efficient lookup of node examples matching complexity, with or without credentials or expressions.

---

## Performance and Operational Details

- **Database Adapter:** Utilizes a shared SQLite database adapter (`DatabaseAdapter`) for connection pooling and transactional consistency [src/templates/template-repository.ts:33-36]().
- **FTS5 Support Detection:** At runtime, attempts to create an FTS5 virtual table `templates_fts` with triggers to keep it synchronized with template inserts/updates/deletes [src/templates/template-repository.ts:41-107]().
- **API Token Sanitization:** Before storing templates, workflows are sanitized using `TemplateSanitizer` to remove API tokens and secrets for security [src/templates/template-repository.ts:134-145]().
- **View Threshold Filter:** Templates with views fewer than or equal to 10 are skipped to ensure library relevance [src/templates/template-repository.ts:114-117]().
- **Pagination and Sorting:** All list and search endpoints support pagination and sort ordering by views, creation, or name.
- **Metadata Coverage Check:** The service can report if any templates have enriched metadata to activate advanced filtering [src/templates/template-service.ts:249-251]().

---

## Summary Table of Template Search Modes and Corresponding Methods

| Search Mode  | Repository Method                   | Service Method                         | Key Implementation Notes            |
|--------------|-----------------------------------|--------------------------------------|------------------------------------|
| Keyword      | `searchTemplates(query, limit, offset)` | `searchTemplates(query, limit, offset)` | Uses FTS5 `templates_fts` MATCH queries |
| By Nodes     | `getTemplatesByNodes(nodeTypes, limit, offset)` | `listNodeTemplates(nodeTypes, limit, offset)` | Resolves node variants and uses LIKE filters on JSON string |
| By Task      | `getTemplatesForTask(task, limit, offset)` | `getTemplatesForTask(task, limit, offset)` | Filters predefined tasks using categories or metadata |
| By Metadata  | `searchTemplatesByMetadata(filters, limit, offset)` | `searchTemplatesByMetadata(filters, limit, offset)` | Parameterized JSON field filters on metadata JSON |

---

# Appendix — Key Classes and Functions

| Class/Function              | File (lines)                       | Description                                       |
|-----------------------------|----------------------------------|-------------------------------------------------|
| `TemplateRepository`        | `src/templates/template-repository.ts:29-175` | Database interface for templates; FTS5 setup; node filtering |
| `TemplateService`           | `src/templates/template-service.ts:61-251`   | Service layer providing search and retrieval APIs |
| `searchTemplates`           | `TemplateRepository` method       | Keyword full-text search                           |
| `getTemplatesByNodes`       | `TemplateRepository` method       | Node-based template filtering                      |
| `getTemplatesForTask`       | `TemplateRepository` method       | Task-category filtering                            |
| `searchTemplatesByMetadata` | `TemplateRepository` method       | Metadata-based filtering with parameterized queries |
| `getTemplate(id)`           | `TemplateRepository` method       | Retrieves, decompresses, sanitizes, and returns template |
| `BatchProcessor`            | `src/templates/batch-processor.ts` | Batch submission to OpenAI for metadata generation (offline step) |
| `MetadataGenerator`         | `src/templates/metadata-generator.ts` | OpenAI-based metadata extraction and validation  |

---

This concludes the in-depth technical documentation for the Template Tools in n8n-mcp. These building blocks facilitate advanced, multilingual template discovery with rich metadata from a large curated workflow corpus.

**Sources:**  
[src/templates/template-repository.ts:8-175](),  
[src/templates/template-service.ts:61-251](),  
[src/database/schema.sql:85-170](),  
[src/scripts/fetch-templates.ts:32-156](),  
[src/templates/batch-processor.ts:24-115]()

---

# Page: Validation Tools

# Validation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/services/workflow-validator.d.ts.map](dist/services/workflow-validator.d.ts.map)
- [dist/services/workflow-validator.js](dist/services/workflow-validator.js)
- [dist/services/workflow-validator.js.map](dist/services/workflow-validator.js.map)
- [src/mcp/ui/app-configs.ts](src/mcp/ui/app-configs.ts)
- [src/mcp/ui/registry.ts](src/mcp/ui/registry.ts)
- [src/mcp/ui/types.ts](src/mcp/ui/types.ts)
- [src/services/config-validator.ts](src/services/config-validator.ts)
- [src/services/enhanced-config-validator.ts](src/services/enhanced-config-validator.ts)
- [src/services/expression-validator.ts](src/services/expression-validator.ts)
- [src/services/node-specific-validators.ts](src/services/node-specific-validators.ts)
- [src/services/workflow-validator.ts](src/services/workflow-validator.ts)
- [tests/unit/mcp/ui/app-configs.test.ts](tests/unit/mcp/ui/app-configs.test.ts)
- [tests/unit/mcp/ui/meta-injection.test.ts](tests/unit/mcp/ui/meta-injection.test.ts)
- [tests/unit/mcp/ui/registry.test.ts](tests/unit/mcp/ui/registry.test.ts)
- [tests/unit/services/enhanced-config-validator.test.ts](tests/unit/services/enhanced-config-validator.test.ts)
- [tests/unit/services/expression-validator.test.ts](tests/unit/services/expression-validator.test.ts)
- [tests/unit/services/node-specific-validators.test.ts](tests/unit/services/node-specific-validators.test.ts)
- [tests/unit/services/workflow-validator-connections.test.ts](tests/unit/services/workflow-validator-connections.test.ts)
- [tests/unit/services/workflow-validator-loops.test.ts](tests/unit/services/workflow-validator-loops.test.ts)
- [tests/unit/services/workflow-validator.test.ts](tests/unit/services/workflow-validator.test.ts)
- [ui-apps/package.json](ui-apps/package.json)
- [ui-apps/src/apps/operation-result/App.tsx](ui-apps/src/apps/operation-result/App.tsx)
- [ui-apps/src/apps/validation-summary/App.tsx](ui-apps/src/apps/validation-summary/App.tsx)
- [ui-apps/src/shared/hooks/useToolData.ts](ui-apps/src/shared/hooks/useToolData.ts)
- [ui-apps/src/shared/types.ts](ui-apps/src/shared/types.ts)

</details>



## Purpose and Scope

This page provides a comprehensive technical guide to the `validate_node` and `validate_workflow` MCP tools in the n8n-mcp project. These tools perform static validation of individual node configurations and complete workflows respectively, ensuring configuration correctness before deployment and runtime execution.

The documentation covers:

- The four validation profiles (`minimal`, `runtime`, `ai-friendly`, `strict`)
- The multi-level validation strategy applied during workflow validation
- The internal implementation and data flow of key service classes and functions
- The React-based UI apps that render validation results in client MCP integrations

These validation tools are essential for catching configuration errors, detecting invalid expressions, validating workflow topology, and applying node-specific business logic rules.

---

## Tool Overview

| Tool                | Purpose                                | Input                                   | Validation Scope                                   |
|---------------------|--------------------------------------|---------------------------------------|--------------------------------------------------|
| `validate_node`     | Validate single n8n node configuration | `nodeType: string`, `config: object`, optional `mode` and `profile` | Property presence, types, visibility, operation-specific rules |
| `validate_workflow` | Validate complete workflow JSON       | `workflow: WorkflowJson`, optional validation flags and `profile` | Workflow structure, connections, expressions, AI node conventions |

Both tools use the local node metadata database and therefore work independently of an active n8n API instance.

Sources: [src/services/workflow-validator.ts:120-128](), [src/services/enhanced-config-validator.ts:60-66]()

---

# `validate_node` Tool

## Purpose

The `validate_node` tool validates a single node's configuration against its schema using the `EnhancedConfigValidator`. It supports operation-aware validation, only considering properties relevant to the current resource/operation/action to reduce false positives.

## Parameters

```typescript
{
  nodeType: string;        // Full node type, e.g. "nodes-base.slack"
  config: object;          // Node configuration object
  mode?: "minimal" | "operation" | "full";  // Default "operation"
  profile?: "minimal" | "runtime" | "ai-friendly" | "strict";  // Default "ai-friendly"
}
```

## Validation Modes

The `mode` parameter controls which properties from the node schema are included in validation:

```mermaid
graph LR
    A["mode: 'minimal'"] -->|Validate| B["Only required and currently visible properties"]
    C["mode: 'operation'"] -->|Validate| D["Properties relevant to current resource/operation/action"]
    E["mode: 'full'"] -->|Validate| F["All properties, including hidden and optional"]

    B -.-> G["Lowest false positives but minimal checking"]
    D -.-> H["Default: balanced checking with operation awareness"]
    F -.-> I["Most thorough checking, possibly noisy"]
```

- **minimal:** Validates only required properties visible with current config.
- **operation:** Validates all visible properties relevant to the declared operation context.
- **full:** Validates all properties unconditionally.

Sources: [src/services/enhanced-config-validator.ts:19](), [src/services/enhanced-config-validator.ts:158-181]()

## Validation Profiles

Profiles influence severity filtering and the strictness of reported issues:

| Profile       | Behavior Description                                             |
|---------------|-----------------------------------------------------------------|
| `minimal`     | Strictly enforces required field presence, minimal warnings    |
| `ai-friendly` | Suppresses minor warnings, designed for LLMs, highlights critical errors |
| `runtime`     | Focuses on errors that cause execution failures at runtime      |
| `strict`      | Reports all schema issues, deprecations, and best practice warnings |

Sources: [src/services/enhanced-config-validator.ts:20](), [src/services/enhanced-config-validator.ts:65-66]()

---

# `validate_workflow` Tool

## Purpose

Validates a full n8n workflow JSON object by verifying:

- Overall structural integrity (nodes and connections)
- Each node's configuration using operation-aware validation
- Connection consistency, including port types
- Expression correctness in node parameters
- AI-specific node constraints and architectural rules

## Multi-Level Validation Strategy

The `WorkflowValidator` class implements a layered validation approach, executed sequentially in `validateWorkflow`:

```mermaid
graph TD
    subgraph StructuralValidation
        VWS["validateWorkflowStructure(workflow, result)"]
    end
    subgraph NodeValidation
        VAN["validateAllNodes(workflow, result, profile)"]
        NSV["NodeSpecificValidators"]
    end
    subgraph ConnectionValidation
        VCN["validateConnections(workflow, result, profile)"]
    end
    subgraph ExpressionValidation
        VEX["validateExpressions(workflow, result, profile)"]
    end
    subgraph AIValidation
        VAI["validateAISpecificNodes(workflow)"]
    end
    subgraph SuggestionLayer
        GS["generateSuggestions(workflow, result)"]
        AES["addErrorRecoverySuggestions(result)"]
    end

    VWS --> VAN
    VAN --> NSV
    NSV --> VCN
    VCN --> VEX
    VEX --> VAI
    VAI --> GS
    GS --> AES
```

### Detailed Layer Functions

1. **Structural Validation**: Validates `nodes` is an array, `connections` is an object, ensures no invalid or missing workflow parts. Single-node workflows allowed only for Webhook or AI trigger types.

2. **Node Validation**: Iterates all workflow nodes, fetches node metadata from `NodeRepository`, and validates each node config via the `EnhancedConfigValidator`. Also triggers node-specific validators for special rules.

3. **Connection Validation**: Checks every connection's source and target nodes exist; validates connection types against a set of valid types including custom AI-related ones.

4. **Expression Validation**: Uses the `ExpressionValidator` to parse and validate node parameter expressions, finding syntax errors, missing brackets, or misuse of variables.

5. **AI Validation**: Ensures special requirements for AI-related nodes are met, e.g., LangChain agents must have LLM nodes connected properly.

6. **Suggestions**: Generates high-level natural language recommendations and error recovery hints.

Sources: [src/services/workflow-validator.ts:171-214](), [src/services/workflow-validator.ts:226-270](), [src/services/workflow-validator.ts:294-350]()

---

## Expression Validation Details

The `ExpressionValidator` detects issues in n8n expressions such as:

- Unmatched or nested `{{ }}` bracket delimiters
- Empty expressions `{{ }}` which are invalid
- References to variables like `$json`, `$node`, `$input` outside valid contexts
- Bare expressions missing the required syntax wrapper or `=` prefix

### Expression Validation Flow

```mermaid
classDiagram
    class ExpressionValidator {
        +validateExpression(expression: string, context: ExpressionContext): ExpressionValidationResult
        +validateNodeExpressions(parameters: any, context: ExpressionContext): ExpressionValidationResult
        -checkSyntaxErrors(expression: string): string[]
        -extractExpressions(text: string): string[]
        -validateSingleExpression(expr: string, context: ExpressionContext, result: ExpressionValidationResult): void
    }

    class ExpressionContext {
        +availableNodes: string[]
        +currentNodeName: string
        +isInLoop: boolean
        +hasInputData: boolean
    }

    ExpressionValidator --> ExpressionContext : uses context info
```

- Validates each extracted expression separately.
- Accumulates used variables and node references for context validation.
- Warns if variables are used without input data or in unsupported scenarios.

Sources: [src/services/expression-validator.ts:5-98]()

---

## Node-Specific Validation Rules

Certain nodes have specialized validation logic encapsulated in `NodeSpecificValidators`. These rules complement schema validation and handle unique node behaviors.

### Examples of Node-Specific Logic:

| Node Type          | Example Checks and Suggestions                                                                                     |
|--------------------|--------------------------------------------------------------------------------------------------------------------|
| **Slack**          | Enforce presence of `channel` or `channelId` for `message:send` operation; warn about text length limits; recommend `linkNames` for mentions. |
| **AI Agent**       | Verify connections to LLM nodes; validate output parser compatibility.                                             |
| **Webhook**        | Check format and uniqueness of webhook path and HTTP methods.                                                     |

These validators add errors, warnings, suggestions, and optional autofixes to improve configuration quality on a per-node basis.

Sources: [src/services/node-specific-validators.ts:38-120]()

---

## Validation Response Format

Both `validate_node` and `validate_workflow` return structured validation results:

```typescript
interface ValidationIssue {
  type: 'error' | 'warning';
  nodeId?: string;
  nodeName?: string;
  message: string;
  details?: any;
  code?: string;
  fix?: {
    type: string;
    currentType?: string;
    suggestedType?: string;
    description?: string;
  };
}

interface ValidationResult {
  valid: boolean;
  errors: ValidationIssue[];
  warnings: ValidationIssue[];
  suggestions: string[];
  autofix?: Record<string, any>; // for nodes
}

interface WorkflowValidationResult extends ValidationResult {
  statistics: {
    totalNodes: number;
    enabledNodes: number;
    triggerNodes: number;
    validConnections: number;
    invalidConnections: number;
    expressionsValidated: number;
  };
}
```

- `valid` is `true` only if there are no errors.
- `errors` block execution and must be fixed.
- `warnings` highlight potential risks or deprecated usage.
- `suggestions` provide remediation steps or best practice guidance.
- `autofix` optionally supplies partial config fixes to auto-apply.

Sources: [src/services/config-validator.ts:10-18](), [src/services/workflow-validator.ts:88-104]()

---

## Implementation Diagram: Validation Data Flow

The diagram below maps the key code entities involved in validation of a single node configuration (`validate_node` tool):

```mermaid
sequenceDiagram
    participant MCPTool as MCP Tool (validate_node)
    participant EnhancedVal as EnhancedConfigValidator
    participant ConfigVal as ConfigValidator
    participant NodeSpecVal as NodeSpecificValidators
    participant NodeRepo as NodeRepository

    MCPTool->>EnhancedVal: validateWithMode(nodeType, config, mode, profile)
    EnhancedVal->>NodeRepo: getNode(nodeType) → fetch properties schema
    NodeRepo-->>EnhancedVal: Node metadata (properties, versions)
    EnhancedVal->>EnhancedVal: filterPropertiesByMode(properties, config, mode, operation)
    EnhancedVal->>ConfigVal: validate(config, filteredProperties)
    ConfigVal-->>EnhancedVal: ValidationResult (errors, warnings)
    EnhancedVal->>NodeSpecVal: validateSpecificNode(context)
    NodeSpecVal-->>EnhancedVal: Adds node-specific errors/warnings/suggestions
    EnhancedVal-->>MCPTool: EnhancedValidationResult (valid, errors, warnings, suggestions, autofix)
```

For complete workflow validation (`validate_workflow`):

```mermaid
flowchart TD
    MCPTool[validate_workflow MCP Tool]
    Validator[WorkflowValidator]
    NodeRepo[NodeRepository]
    EConfigVal[EnhancedConfigValidator]
    NodeSpecVal[NodeSpecificValidators]
    ExprVal[ExpressionValidator]

    MCPTool --> Validator
    Validator --> NodeRepo
    Validator --> EConfigVal
    Validator --> NodeSpecVal
    Validator --> ExprVal
    Validator --> MCPTool
```

- WorkflowValidator coordinates the entire validation pipeline.
- Validation services communicate mostly through method calls using in-memory data.
- NodeRepository provides schema metadata for node validation.
- ExpressionValidator is polled for node expression correctness.
- NodeSpecificValidators add fine-grained business rules.

Sources: [src/services/enhanced-config-validator.ts:60-130](), [src/services/config-validator.ts:44-94](), [src/services/workflow-validator.ts:30-114]()

---

## UI Applications: Validation Summary

Validation results are visualized in React-based MCP UI applications for enhanced client integration.

### `validation-summary` React App

- Renders comprehensive visual reports of validation output.
- Displays counts of errors, warnings, and suggestions grouped by node.
- Highlights expression error locations and connection warnings.
- Supports interactive comments and fixes visualization.

### Supporting MCP Clients

- Clients invoke `validate_node` and `validate_workflow` tools.
- Receive JSON validation results.
- Render them via the UI app using injected MCP UI resources (`ui://n8n-mcp/validation-summary`).

This app is registered in the MCP `UIAppRegistry` and can be targeted by clients needing to visually inspect validation data.

Sources: [src/mcp/ui/app-configs.ts:15-104](), [ui-apps/src/apps/validation-summary/App.tsx]()

---

# Summary

The `validate_node` and `validate_workflow` tools in n8n-mcp provide a robust validation framework for n8n node configurations and full workflows. Using a multi-profile, multi-mode strategy with layered checks, enhanced config validation, node-specific rules, and expression parsing, the system ensures high-quality, executable workflows before runtime.

The related React UI apps enhance developer experience by presenting clear, actionable validation results in MCP clients.

---

# References

- WorkflowValidator main implementation and multi-level strategy [src/services/workflow-validator.ts:30-114]()
- EnhancedConfigValidator operation-aware validation and profiles [src/services/enhanced-config-validator.ts:44-130]()
- ConfigValidator base property validation [src/services/config-validator.ts:35-94]()
- ExpressionValidator for expression syntax and usage checks [src/services/expression-validator.ts:23-98]()
- NodeSpecificValidators for node-level business logic [src/services/node-specific-validators.ts:38-120]()
- MCP UI App registration for validation-summary [src/mcp/ui/app-configs.ts:15-104](), [ui-apps/src/apps/validation-summary/App.tsx]()

---

# Page: Workflow Management Tools

# Workflow Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/mcp/handlers-n8n-manager.d.ts.map](dist/mcp/handlers-n8n-manager.d.ts.map)
- [dist/mcp/handlers-n8n-manager.js](dist/mcp/handlers-n8n-manager.js)
- [dist/mcp/handlers-n8n-manager.js.map](dist/mcp/handlers-n8n-manager.js.map)
- [dist/mcp/handlers-workflow-diff.d.ts.map](dist/mcp/handlers-workflow-diff.d.ts.map)
- [dist/mcp/handlers-workflow-diff.js](dist/mcp/handlers-workflow-diff.js)
- [dist/mcp/handlers-workflow-diff.js.map](dist/mcp/handlers-workflow-diff.js.map)
- [dist/mcp/tools-n8n-manager.js](dist/mcp/tools-n8n-manager.js)
- [dist/mcp/tools-n8n-manager.js.map](dist/mcp/tools-n8n-manager.js.map)
- [src/mcp/handlers-n8n-manager.ts](src/mcp/handlers-n8n-manager.ts)
- [src/mcp/handlers-workflow-diff.ts](src/mcp/handlers-workflow-diff.ts)
- [src/mcp/tool-docs/workflow_management/n8n-manage-credentials.ts](src/mcp/tool-docs/workflow_management/n8n-manage-credentials.ts)
- [src/mcp/tool-docs/workflow_management/n8n-manage-datatable.ts](src/mcp/tool-docs/workflow_management/n8n-manage-datatable.ts)
- [src/mcp/tools-n8n-manager.ts](src/mcp/tools-n8n-manager.ts)
- [src/utils/mcp-input-normalizer.ts](src/utils/mcp-input-normalizer.ts)
- [tests/unit/mcp/handlers-manage-datatable.test.ts](tests/unit/mcp/handlers-manage-datatable.test.ts)
- [tests/unit/mcp/handlers-n8n-manager.test.ts](tests/unit/mcp/handlers-n8n-manager.test.ts)
- [tests/unit/mcp/handlers-workflow-diff.test.ts](tests/unit/mcp/handlers-workflow-diff.test.ts)
- [tests/unit/utils/mcp-input-normalizer.test.ts](tests/unit/utils/mcp-input-normalizer.test.ts)

</details>



This page documents the n8n Management Tools, a collection of 13 MCP tools that provide direct integration with n8n instances for workflow and execution management. These tools enable AI agents to perform CRUD operations, manage executions, handle version control, and perform automated fixes.

## Overview

The n8n Management Tools provide programmatic access to n8n workflow instances through the n8n Public API. These tools require `N8N_API_URL` and `N8N_API_KEY` environment variables to be configured, or a valid `InstanceContext` in multi-tenant mode.

### Tool Categories

| Category | Tools | Purpose |
|----------|-------|---------|
| **CRUD Operations** | `n8n_create_workflow`, `n8n_get_workflow`, `n8n_update_full_workflow`, `n8n_update_partial_workflow`, `n8n_delete_workflow`, `n8n_list_workflows` | Workflow lifecycle management |
| **Execution Management** | `n8n_test_workflow`, `n8n_executions`, `n8n_trigger_webhook_workflow` | Triggering and monitoring workflow runs |
| **Version Control** | `n8n_workflow_versions` | Backup, rollback, and version history |
| **Validation & Auto-Fix** | `n8n_validate_workflow`, `n8n_autofix_workflow` | Error detection and correction |
| **Data & Auth** | `n8n_manage_datatable`, `n8n_manage_credentials` | Database and credential management |
| **System Tools** | `n8n_health_check`, `n8n_diagnostic` | API connectivity and diagnostics |

Sources: [src/mcp/tools-n8n-manager.ts:9-534](), [src/mcp/handlers-n8n-manager.ts:41-77]()

## Architecture

### System Component Interaction

The management tools bridge the gap between Natural Language requests and n8n API entities through a multi-layered architecture.

**Title: Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'Add a Slack node after the HTTP Request'"]
    end

    subgraph "MCP Tool Layer (Code Entity Space)"
        ToolDef["n8n_update_partial_workflow<br/>(src/mcp/tools-n8n-manager.ts)"]
        Handler["handleUpdatePartialWorkflow<br/>(src/mcp/handlers-workflow-diff.ts)"]
    end

    subgraph "Service Layer"
        DiffEngine["WorkflowDiffEngine<br/>(src/services/workflow-diff-engine.ts)"]
        ApiClient["N8nApiClient<br/>(src/services/n8n-api-client.ts)"]
        Normalizer["normalizeMcpJsonValue<br/>(src/utils/mcp-input-normalizer.ts)"]
    end

    subgraph "External n8n Instance"
        WorkflowAPI["/api/v1/workflows/:id"]
    end

    UserIntent --> ToolDef
    ToolDef --> Handler
    Handler --> Normalizer
    Handler --> DiffEngine
    Handler --> ApiClient
    ApiClient --> WorkflowAPI
```

Sources: [src/mcp/handlers-workflow-diff.ts:127-153](), [src/mcp/tools-n8n-manager.ts:156-200](), [src/utils/mcp-input-normalizer.ts:83-85]()

### API Client Management

The system manages n8n API connections using an LRU (Least Recently Used) cache to support both singleton and multi-tenant configurations. It uses a `CacheMutex` to prevent race conditions during client initialization.

**Title: API Client Lifecycle and Caching**

```mermaid
graph LR
    subgraph "Request Handling"
        Req["Tool Request"]
        Context["InstanceContext"]
    end

    subgraph "Client Factory"
        GetClient["getN8nApiClient<br/>(src/mcp/handlers-n8n-manager.ts)"]
        Cache["instanceClients<br/>(LRU Cache)"]
        Mutex["CacheMutex<br/>(src/utils/cache-utils.ts)"]
    end

    subgraph "Implementation"
        ClientClass["N8nApiClient<br/>(src/services/n8n-api-client.ts)"]
    end

    Req --> GetClient
    Context --> GetClient
    GetClient --> Mutex
    Mutex --> Cache
    Cache -- "Miss" --> ClientClass
    ClientClass --> Cache
    Cache -- "Hit" --> Return["Configured Client"]
```

Sources: [src/mcp/handlers-n8n-manager.ts:222-235](), [src/mcp/handlers-n8n-manager.ts:119-155](), [src/utils/cache-utils.ts:1-50]()

## Workflow CRUD Operations

### Workflow Creation and Retrieval

- **`n8n_create_workflow`**: Requires `name`, `nodes`, and `connections`. Workflows are created as inactive by default [src/mcp/tools-n8n-manager.ts:12-80]().
- **`n8n_get_workflow`**: Supports five detail modes: `full`, `details` (includes execution stats), `active` (published graph), `structure` (topology only), and `minimal` [src/mcp/tools-n8n-manager.ts:82-113]().

### Partial Updates (Diff Engine)

The `n8n_update_partial_workflow` tool uses the `WorkflowDiffEngine` to apply surgical modifications. It includes a safety check that compares `versionId` or `updatedAt` to prevent overwriting concurrent changes [src/mcp/handlers-workflow-diff.ts:35-49]().

**Title: WorkflowDiffEngine Operation Flow**

```mermaid
sequenceDiagram
    participant Handler as handleUpdatePartialWorkflow
    participant Engine as WorkflowDiffEngine
    participant n8n as n8n API

    Handler->>n8n: getWorkflow(id)
    n8n-->>Handler: Current Workflow
    Handler->>Handler: compareVersions()
    Handler->>Engine: applyDiff(workflow, request)
    Note over Engine: Pass 1: Node Operations (add/remove/patch)
    Note over Engine: Pass 2: Connection/Meta Operations
    Engine-->>Handler: Modified Workflow
    Handler->>n8n: updateWorkflow(id, modified)
```

**Supported Operations**:
- **Node**: `addNode`, `removeNode`, `updateNode`, `patchNodeField`, `moveNode`, `enableNode`, `disableNode` [src/mcp/handlers-workflow-diff.ts:63-65]().
- **Connection**: `addConnection`, `removeConnection`, `rewireConnection` [src/mcp/handlers-workflow-diff.ts:81-85]().
- **Smart Parameters**: High-level abstractions like `branch='true'` or `case=N` for conditional nodes [src/mcp/handlers-workflow-diff.ts:90-93]().

Sources: [src/mcp/handlers-workflow-diff.ts:127-181](), [src/mcp/tools-n8n-manager.ts:156-200](), [src/utils/mcp-input-normalizer.ts:109-139]()

## Execution Management

### Execution Analysis (`n8n_executions`)

The execution tool provides detailed inspection of workflow runs. It features a specialized `error` mode for debugging [src/mcp/tools-n8n-manager.ts:391-477]().

| Action | Description | Key Parameters |
|--------|-------------|----------------|
| `get` | Retrieve execution data | `id`, `mode` (full/summary/error) |
| `list` | List execution history | `workflowId`, `status`, `limit` |
| `delete` | Remove execution record | `id` |

**Error Mode Processing**:
The `processExecution` service extracts upstream context and traces execution paths to provide AI-friendly debugging suggestions [src/services/execution-processor.ts]().

Sources: [src/mcp/handlers-n8n-manager.js:53-55](), [src/mcp/tools-n8n-manager.ts:391-477]()

## Validation and Auto-Fix

### Workflow Auto-Fixer

The `n8n_autofix_workflow` tool identifies and repairs common workflow issues automatically using the `WorkflowAutoFixer` [src/mcp/handlers-n8n-manager.ts:1093-1196]().

**Fix Categories**:
1. **Expression Format**: Fixing missing `=` prefixes in expressions via `ExpressionFormatValidator` [src/mcp/handlers-n8n-manager.ts:38]().
2. **Type/Version**: Correcting node versions or deprecated properties [src/services/workflow-auto-fixer.ts]().
3. **Connections**: Repairing broken or invalid connection structures [src/services/workflow-auto-fixer.ts]().

Sources: [src/mcp/handlers-n8n-manager.ts:1093-1196](), [src/services/workflow-auto-fixer.ts](), [src/services/expression-format-validator.ts]()

## Version Control and Safety

### Workflow Versioning

The `WorkflowVersioningService` manages a history of workflow states in the local SQLite database to provide a safety net for automated mutations.

- **Automatic Backups**: Created before every `update_full_workflow` or `update_partial_workflow` call unless explicitly disabled [src/mcp/handlers-workflow-diff.ts:169-190]().
- **Version Tracking**: Uses `versionId` (most reliable) or `versionCounter` (n8n 1.118.1+) for change detection [src/mcp/handlers-workflow-diff.ts:30-34]().

Sources: [src/mcp/handlers-workflow-diff.ts:17](), [src/mcp/tools-n8n-manager.ts:505-546](), [src/services/workflow-versioning-service.ts]()

## System Diagnostics

### Health Check and Diagnostic Tools

- **`n8n_health_check`**: Verifies basic API connectivity, retrieves the n8n version, and checks for MCP package updates [src/mcp/handlers-n8n-manager.ts:1232-1262]().
- **`n8n_diagnostic`**: Provides deep environment inspection, including cache hit rates, platform detection (Docker/Railway), and tool availability counts [src/mcp/handlers-n8n-manager.ts:1264-1389]().

Sources: [src/mcp/handlers-n8n-manager.ts:59-88](), [src/mcp/tools-n8n-manager.ts:480-504]()

---

# Page: Tool Documentation System

# Tool Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEMORY_N8N_UPDATE.md](MEMORY_N8N_UPDATE.md)
- [N8N_HTTP_STREAMABLE_SETUP.md](N8N_HTTP_STREAMABLE_SETUP.md)
- [data/workflow-patterns.json](data/workflow-patterns.json)
- [src/community/documentation-generator.ts](src/community/documentation-generator.ts)
- [src/mcp/tool-docs/discovery/search-nodes.ts](src/mcp/tool-docs/discovery/search-nodes.ts)
- [src/mcp/tool-docs/guides/ai-agents-guide.ts](src/mcp/tool-docs/guides/ai-agents-guide.ts)
- [src/mcp/tool-docs/guides/index.ts](src/mcp/tool-docs/guides/index.ts)
- [src/mcp/tool-docs/index.ts](src/mcp/tool-docs/index.ts)
- [src/mcp/tool-docs/system/index.ts](src/mcp/tool-docs/system/index.ts)
- [src/mcp/tool-docs/system/n8n-health-check.ts](src/mcp/tool-docs/system/n8n-health-check.ts)
- [src/mcp/tool-docs/templates/get-template.ts](src/mcp/tool-docs/templates/get-template.ts)
- [src/mcp/tool-docs/workflow_management/index.ts](src/mcp/tool-docs/workflow_management/index.ts)
- [src/mcp/tool-docs/workflow_management/n8n-create-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-create-workflow.ts)
- [src/mcp/tool-docs/workflow_management/n8n-delete-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-delete-workflow.ts)
- [src/mcp/tools-documentation.ts](src/mcp/tools-documentation.ts)
- [src/parsers/property-extractor.ts](src/parsers/property-extractor.ts)
- [src/scripts/generate-community-docs.ts](src/scripts/generate-community-docs.ts)
- [src/scripts/mine-workflow-patterns.ts](src/scripts/mine-workflow-patterns.ts)
- [src/scripts/rebuild.ts](src/scripts/rebuild.ts)
- [tests/integration/ci/database-population.test.ts](tests/integration/ci/database-population.test.ts)
- [tests/integration/database/node-fts5-search.test.ts](tests/integration/database/node-fts5-search.test.ts)
- [tests/integration/workflow-diff/node-rename-integration.test.ts](tests/integration/workflow-diff/node-rename-integration.test.ts)
- [tests/unit/services/workflow-diff-node-rename.test.ts](tests/unit/services/workflow-diff-node-rename.test.ts)

</details>



The tool documentation system provides a structured, self-documenting framework for all 36 MCP tools in the `n8n-mcp` ecosystem. It is designed around a **two-tier progressive disclosure** pattern to optimize token usage for AI agents while maintaining access to deep technical details. Additionally, the system includes an AI-powered pipeline for generating documentation for 537+ community nodes using local LLMs.

---

## Purpose and Design Philosophy

The system minimizes context window overhead by providing documentation at two levels of granularity:

- **Essentials level**: Concise summaries for quick reference (~200-400 tokens per tool). [src/mcp/tools-documentation.ts:17-33]()
- **Full level**: Comprehensive documentation including parameters, schema details, examples, pitfalls, and best practices (~1,000-2,000 tokens per tool). [src/mcp/tools-documentation.ts:36-66]()

This approach ensures that LLMs can operate efficiently during standard workflows but can "drill down" into complex tools like `get_node` or `n8n_update_partial_workflow` when troubleshooting or performing advanced configurations.

Sources: [src/mcp/tools-documentation.ts:3-15]()

---

## Two-Tier Documentation Architecture

### Progressive Disclosure Pattern

```mermaid
graph LR
    subgraph "Documentation Levels"
        E["Essentials Level<br/>(Token Efficient)"]
        F["Full Level<br/>(Technical Detail)"]
    end
    
    subgraph "AI Agent Context"
        Quick["Standard Workflow<br/>Task Execution"]
        Deep["Error Handling<br/>Complex Logic"]
    end
    
    subgraph "Tool Invocation"
        TD["tools_documentation()<br/>depth='essentials'"]
        TDF["tools_documentation()<br/>depth='full'"]
    end
    
    Quick --> TD
    TD --> E
    Deep --> TDF
    TDF --> F
    
    E -->|"Hint to call<br/>depth='full'"| F
```

**Diagram: Documentation flow optimizing for LLM context windows**

Each tool's documentation is encapsulated in a `ToolDocumentation` object. The `essentials` view is returned by default, including a call-to-action for the `full` view if the agent requires deeper schema knowledge.

Sources: [src/mcp/tools-documentation.ts:17-33](), [src/mcp/tools-documentation.ts:35-66]()

---

## Documentation Structure

### ToolDocumentation Interface

Every tool follows a strict interface defined in `src/mcp/tool-docs/types.ts` to ensure consistency across the 36 available tools.

```mermaid
classDiagram
    class ToolDocumentation {
        +string name
        +string category
        +Essentials essentials
        +FullDocumentation full
    }
    
    class Essentials {
        +string description
        +string[] keyParameters
        +string example
        +string performance
        +string[] tips
    }
    
    class FullDocumentation {
        +string description
        +Record~string,ParamInfo~ parameters
        +string returns
        +string[] examples
        +string[] useCases
        +string performance
        +string[] bestPractices
        +string[] pitfalls
        +string[] relatedTools
    }
    
    ToolDocumentation --> Essentials
    ToolDocumentation --> FullDocumentation
```

**Diagram: Class structure of the documentation registry**

| Section | Content Type | Role in AI Reasoning |
|---------|--------------|----------------------|
| `essentials.tips` | Array of strings | Critical "gotchas" to prevent common n8n errors. [src/mcp/tool-docs/discovery/search-nodes.ts:11-19]() |
| `full.parameters` | Typed schema | Used for precise tool call construction and validation. [src/mcp/tool-docs/discovery/search-nodes.ts:23-30]() |
| `full.pitfalls` | Technical warnings | Explains version-specific behavior or API limits. [src/mcp/tool-docs/discovery/search-nodes.ts:57-63]() |
| `full.examples` | Code snippets | Provides copy-pasteable patterns for workflow JSON. [src/mcp/tool-docs/workflow_management/n8n-create-workflow.ts:27-75]() |

Sources: [src/mcp/tool-docs/index.ts:1-75](), [src/mcp/tool-docs/discovery/search-nodes.ts:3-66]()

---

## Community Node Documentation System

A unique feature of `n8n-mcp` is the automated documentation system for **537+ community nodes**. Since community nodes often lack standardized metadata, the system uses a local LLM pipeline to synthesize documentation from npm README files.

### AI Documentation Pipeline

The `DocumentationGenerator` class manages the generation of structured summaries using local LLMs (e.g., Qwen 2.5/3) via an OpenAI-compatible API.

```mermaid
sequenceDiagram
    participant CLI as generate-community-docs.ts
    participant SVC as CommunityNodeService
    participant GEN as DocumentationGenerator
    participant LLM as Local LLM (Ollama/vLLM)
    participant DB as SQLite (nodes.db)

    CLI->>SVC: fetch:community
    SVC->>DB: Get nodes missing summaries
    CLI->>GEN: generateBatch(inputs, concurrency)
    loop For each Node
        GEN->>GEN: truncateReadme(6000 chars)
        GEN->>LLM: chat.completions(System Prompt + README)
        LLM-->>GEN: JSON Documentation Summary
        GEN->>GEN: validate(DocumentationSummarySchema)
        GEN-->>CLI: DocumentationResult
    end
    CLI->>DB: UPDATE nodes SET ai_summary = ...
```

**Diagram: Pipeline for AI-generated documentation of community nodes**

### Key Components:
- **`DocumentationSummarySchema`**: A Zod schema ensuring the LLM output contains `purpose`, `capabilities`, `authentication`, and `limitations`. [src/community/documentation-generator.ts:15-22]()
- **`truncateReadme`**: Truncates raw README content to ~6000 characters to fit local LLM context windows. [src/community/documentation-generator.ts:194-209]()
- **`generateBatch`**: Supports concurrent requests (default: 3) to local inference servers to handle 500+ nodes efficiently. [src/community/documentation-generator.ts:154-188]()

Sources: [src/community/documentation-generator.ts:1-101](), [MEMORY_N8N_UPDATE.md:38-46]()

---

## The tools_documentation Tool

The `tools_documentation` tool is the entry point for agents to discover how to use the MCP server itself.

### Registry Organization

Documentation is centralized in a registry object in `src/mcp/tool-docs/index.ts` that aggregates imports from category-specific modules.

```mermaid
graph TB
    subgraph "Registry: toolsDocumentation"
        Registry["src/mcp/tool-docs/index.ts"]
    end
    
    Discovery["discovery/"] --> Registry
    Config["configuration/"] --> Registry
    Valid["validation/"] --> Registry
    Templates["templates/"] --> Registry
    WFMgmt["workflow_management/"] --> Registry
    System["system/"] --> Registry
    
    Registry --> Tool["tools_documentation tool"]
```

**Diagram: Documentation registry mapping tool names to code entities**

### Registration Details:
- **Discovery**: `search_nodes` [src/mcp/tool-docs/discovery/search-nodes.ts:3-66]()
- **Templates**: `search_templates`, `get_template` [src/mcp/tool-docs/templates/get-template.ts:3-82]()
- **Workflow Management**: 15 tools including `n8n_create_workflow` and `n8n_update_partial_workflow`. [src/mcp/tool-docs/workflow_management/index.ts:1-15]()

Sources: [src/mcp/tool-docs/index.ts:33-72](), [src/mcp/tools-documentation.ts:1-66]()

---

## Special Documentation Topics

### Code Node Guides
The system provides deep-dive guides for the n8n Code Node, which is often the most complex node for AI agents to configure correctly. These are accessed via `tools_documentation({topic: "javascript_code_node_guide"})`.

| Topic | Implementation | Content |
|-------|----------------|---------|
| **JavaScript Guide** | `getJavaScriptCodeNodeGuide` | Covers `$input.all()`, `$json`, and return requirements. [src/mcp/tools-documentation.ts:5-7]() |
| **Python Guide** | `getPythonCodeNodeGuide` | Covers data access patterns and standard library limits. [src/mcp/tools-documentation.ts:8-10]() |
| **AI Agents Guide** | `aiAgentsGuide` | Covers architecture, connections (ai_tool, ai_languageModel), and RAG patterns. [src/mcp/tool-docs/guides/ai-agents-guide.ts:3-21]() |

Sources: [src/mcp/tools-documentation.ts:5-10](), [src/mcp/tool-docs/guides/ai-agents-guide.ts:1-255]()

---

## Performance and Maintenance

### Performance Characteristics
- **Instant (<20ms)**: `search_nodes`, `get_node` (standard). [src/mcp/tool-docs/discovery/search-nodes.ts:48-56]()
- **Fast (<100ms)**: `get_template`, `validate_node`. [src/mcp/tool-docs/templates/get-template.ts:61-65]()
- **Network-dependent**: All `n8n_*` workflow management tools. [src/mcp/tools-documentation.ts:151-152]()

### Maintenance Scripts
The documentation system is kept in sync with n8n updates via CLI scripts:
- **`npm run rebuild`**: Rebuilds the base node database and FTS5 search index. [src/scripts/rebuild.ts:16-152]()
- **`npm run fetch:community`**: Refreshes community node metadata. [MEMORY_N8N_UPDATE.md:34-36]()
- **`npm run generate:docs:incremental`**: Processes only nodes missing documentation summaries using the LLM pipeline. [MEMORY_N8N_UPDATE.md:11-12]()

Sources: [src/mcp/tools-documentation.ts:147-152](), [src/scripts/rebuild.ts:1-164](), [MEMORY_N8N_UPDATE.md:1-91]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [src/index.ts](src/index.ts)
- [src/mcp-engine.ts](src/mcp-engine.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/types/additional-tools.ts](src/types/additional-tools.ts)
- [src/types/index.ts](src/types/index.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)

</details>



This document provides a comprehensive overview of the n8n-mcp system architecture, covering the major subsystems and their interactions. For detailed information about specific components, refer to the linked sub-pages below.

## Scope

This page describes the high-level architecture of n8n-mcp, focusing on:

- System components and their responsibilities
- Data flow between subsystems
- Request processing lifecycle
- Design patterns and architectural decisions

For implementation details of individual subsystems, see:
- [MCP Server Core](#5.1) - Protocol handling and tool routing
- [Transport Layer](#5.2) - STDIO, HTTP, and SSE communication
- [Database System](#5.3) - SQLite storage and memory management
- [Node Repository and Versioning](#5.4) - Node type normalization and versioning
- [Validation Framework](#5.5) - Multi-level workflow validation
- [Workflow Diff Engine](#5.6) - Incremental workflow updates
- [Session Management](#5.7) - Multi-tenant session handling
- [N8n API Client](#5.8) - Instance communication and caching
- [Community Node System](#5.9) - Integration of 1,029+ community nodes
- [Template Management System](#5.10) - Template discovery and metadata

## System Overview

n8n-mcp is a Model Context Protocol (MCP) server that provides AI assistants with structured access to n8n workflow automation documentation and management capabilities. The system architecture is organized into distinct layers with clear separation of concerns.

### Code Entity Space to System Architecture

The following diagram bridges the high-level system components with the specific classes and files that implement them.

```mermaid
graph TB
    subgraph "Client Layer"
        Claude["Claude Desktop<br/>stdio"]
        N8N["n8n MCP Client Tool<br/>HTTP"]
        Remote["Remote Clients<br/>HTTP + SSE"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["StdioServerTransport"]
        HTTPTransport["StreamableHTTPServerTransport<br/>SingleSessionHTTPServer"]
        SSETransport["SSEServerTransport"]
    end
    
    subgraph "MCP Server Core"
        Server["N8NDocumentationMCPServer<br/>[src/mcp/server.ts]"]
        ToolRegistry["Tool Registry<br/>36 tools<br/>[src/mcp/tools.ts]"]
        UIRegistry["UIAppRegistry<br/>[src/mcp/ui.ts]"]
    end
    
    subgraph "Service Layer"
        NodeRepo["NodeRepository<br/>[src/database/node-repository.ts]"]
        TemplateService["TemplateService<br/>[src/templates/template-service.ts]"]
        WorkflowValidator["WorkflowValidator<br/>[src/services/workflow-validator.ts]"]
        DiffEngine["WorkflowDiffEngine<br/>[src/services/workflow-diff-engine.ts]"]
        N8NClient["N8nApiClient<br/>[src/services/n8n-api-client.ts]"]
    end
    
    subgraph "Data Layer"
        SharedDB["SharedDatabase<br/>[src/database/shared-database.ts]"]
        Database["DatabaseAdapter<br/>[src/database/database-adapter.ts]"]
        NodesDB[("nodes.db<br/>SQLite FTS5")]
    end
    
    subgraph "External Systems"
        N8NAPI["n8n Instance<br/>REST API"]
    end
    
    Claude -->|stdio| StdioTransport
    N8N -->|HTTP| HTTPTransport
    Remote -->|SSE| SSETransport
    
    StdioTransport --> Server
    HTTPTransport --> Server
    SSETransport --> Server
    
    Server --> ToolRegistry
    Server --> UIRegistry
    
    ToolRegistry --> NodeRepo
    ToolRegistry --> TemplateService
    ToolRegistry --> WorkflowValidator
    ToolRegistry --> DiffEngine
    ToolRegistry --> N8NClient
    
    NodeRepo --> SharedDB
    TemplateService --> SharedDB
    SharedDB --> Database
    Database --> NodesDB
    
    N8NClient --> N8NAPI
    DiffEngine --> N8NClient
```

**Sources:** [src/mcp/server.ts:1-248](), [package.json:1-181](), [src/mcp-engine.ts:35-49]()

## Core Components

### N8NDocumentationMCPServer

The `N8NDocumentationMCPServer` class is the central coordinator that implements the MCP protocol. It handles:

- **Protocol Negotiation**: Implements `negotiateProtocolVersion` to ensure compatibility [src/mcp/server.ts:45-48]().
- **Tool Registration**: Manages documentation tools (`n8nDocumentationToolsFinal`) and management tools (`n8nManagementTools`) [src/mcp/server.ts:15-18]().
- **Database Lifecycle**: Initializes connections via `initializeDatabase` using `createDatabaseAdapter` [src/mcp/server.ts:24-25]().
- **Request Routing**: Dispatches `CallToolRequestSchema` to appropriate handlers [src/mcp/server.ts:4-10]().

| Dependency | Class / Type | Purpose |
|------------|------|---------|
| `db` | `DatabaseAdapter` | SQLite abstraction (BetterSQLite3/SqlJs) |
| `repository` | `NodeRepository` | Data access for 1,851 nodes |
| `templateService` | `TemplateService` | Logic for 2,709 workflow templates |
| `cache` | `SimpleCache` | TTL-based result caching |
| `instanceContext` | `InstanceContext` | Multi-tenant configuration state |

**Sources:** [src/mcp/server.ts:170-195](), [package.json:1-10]()

### SingleSessionHTTPServer

The HTTP server implementation provides multi-tenant support:

- **Session Isolation**: Each session maintains independent `N8NDocumentationMCPServer` instances via `SingleSessionHTTPServer` [src/mcp-engine.ts:9-12]().
- **Authentication**: Bearer token validation with rate limiting via `express-rate-limit` [package.json:16-17]().
- **Session Persistence**: API for exporting and restoring session state [src/mcp-engine.ts:146-176]().

**Sources:** [src/mcp-engine.ts:35-49](), [package.json:16-17]()

## Request Processing Flow

The following sequence diagram tracks a tool call through the code entities.

```mermaid
sequenceDiagram
    participant Client
    participant Transport as "Server Transport"
    participant Server as "N8NDocumentationMCPServer"
    participant Validator as "ToolValidation"
    participant Handler as "Tool Handler"
    participant Repo as "NodeRepository"
    participant DB as "SharedDatabase"
    
    Client->>Transport: JSON-RPC CallToolRequest
    Transport->>Server: processRequest()
    
    Server->>Validator: validateParameters()
    Note over Validator: [src/utils/validation-schemas.ts]
    Validator-->>Server: OK / Error
    
    Server->>Handler: executeTool()
    
    alt Documentation (e.g., search_nodes)
        Handler->>Repo: searchNodes()
        Repo->>DB: getSharedDatabase()
        Note over DB: [src/database/shared-database.ts]
        DB-->>Repo: Database Connection
        Repo-->>Handler: Node Results
    end
    
    alt Management (e.g., n8n_executions)
        Handler->>Handler: n8nHandlers.getExecutions()
        Note over Handler: [src/mcp/handlers-n8n-manager.ts]
        Handler-->>Server: Execution Data
    end
    
    Handler-->>Server: ToolResponse
    Server-->>Transport: JSON-RPC Response
    Transport-->>Client: Final Output
```

**Sources:** [src/mcp/server.ts:170-200](), [src/mcp/handlers-n8n-manager.ts:36-36]()

## Memory Architecture

A critical design feature is the shared database pool, which prevents memory exhaustion in multi-session deployments by sharing the SQLite memory footprint across sessions.

- **`getSharedDatabase`**: Returns a singleton database state with reference counting [src/mcp/server.ts:25-25]().
- **`releaseSharedDatabase`**: Decrements the reference count and closes the connection only when it reaches zero [src/mcp/server.ts:25-25]().
- **Memory Impact**: Mitigates memory growth by preventing redundant SQLite buffer allocations across concurrent user sessions.

**Sources:** [src/mcp/server.ts:183-185](), [CHANGELOG.md:48-54]()

## Database Adapter Strategy

The system uses a `DatabaseAdapter` abstraction to support both native and WASM SQLite implementations.

| Adapter | Implementation | Use Case |
|---------|---------------|----------|
| `BetterSQLite3Adapter` | `better-sqlite3` | Native C++ performance, default for Docker/Linux |
| `SqlJsAdapter` | `sql.js` | WASM-based, used for Windows or when native build fails |

**Sources:** [src/mcp/server.ts:24-25](), [package.json:25, 58]()

## Validation Architecture

The validation framework is organized into a multi-level strategy to support different AI interaction patterns.

- **`ConfigValidator`**: Base validation for 22 `NodePropertyTypes` [src/mcp/server.ts:28-28]().
- **`EnhancedConfigValidator`**: Operation-aware validation that understands node context (e.g., which fields are required for a "Delete" vs "Create" operation) [src/mcp/server.ts:29-29]().
- **`WorkflowValidator`**: High-level validation of the entire graph, including reachability and connection types [src/mcp/server.ts:34-34]().

**Sources:** [src/mcp/server.ts:28-34]()

## Workflow Diff Engine

The system handles incremental updates to workflows, allowing AI agents to modify existing structures without full re-transmissions.

- **Operation Types**: Supports 17 types including `addNode`, `updateNode`, `removeNode`, and `patchNodeField` [CHANGELOG.md:14-14]().
- **Atomic Execution**: Operations are processed via `handleUpdatePartialWorkflow` to ensure workflow integrity [src/mcp/server.ts:37-37]().
- **Smart Parameters**: Maps semantic names (like `branch='true'`) to technical indices.

**Sources:** [src/mcp/server.ts:37-37](), [CHANGELOG.md:14-14]()

## Data Layer Architecture

The data layer manages the core knowledge base stored in `data/nodes.db`.

- **Nodes Table**: Stores metadata for 1,851 nodes, including 822 core and 1,029 community packages [README.md:18-18]().
- **Templates Table**: Contains 2,709 pre-built workflows [README.md:24-24]().
- **FTS5 Search**: Provides full-text search across node documentation and template descriptions [data/nodes.db:1-10]().

**Sources:** [data/nodes.db:1-32](), [README.md:12-25](), [package.json:65, 84-85]()

---

# Page: MCP Server Core

# MCP Server Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [src/index.ts](src/index.ts)
- [src/mcp-engine.ts](src/mcp-engine.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/ui/app-configs.ts](src/mcp/ui/app-configs.ts)
- [src/mcp/ui/registry.ts](src/mcp/ui/registry.ts)
- [src/mcp/ui/types.ts](src/mcp/ui/types.ts)
- [src/types/additional-tools.ts](src/types/additional-tools.ts)
- [src/types/index.ts](src/types/index.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)
- [tests/unit/mcp/ui/app-configs.test.ts](tests/unit/mcp/ui/app-configs.test.ts)
- [tests/unit/mcp/ui/meta-injection.test.ts](tests/unit/mcp/ui/meta-injection.test.ts)
- [tests/unit/mcp/ui/registry.test.ts](tests/unit/mcp/ui/registry.test.ts)
- [ui-apps/package.json](ui-apps/package.json)
- [ui-apps/src/apps/operation-result/App.tsx](ui-apps/src/apps/operation-result/App.tsx)
- [ui-apps/src/apps/validation-summary/App.tsx](ui-apps/src/apps/validation-summary/App.tsx)
- [ui-apps/src/shared/hooks/useToolData.ts](ui-apps/src/shared/hooks/useToolData.ts)
- [ui-apps/src/shared/types.ts](ui-apps/src/shared/types.ts)

</details>



## Purpose and Scope

The MCP Server Core is the central component that implements the Model Context Protocol server for n8n workflow automation. It is represented by the `N8NDocumentationMCPServer` class, which handles protocol negotiation, tool registration, request routing, and lifecycle management. This document covers the server's initialization, protocol handling, tool discovery mechanisms, and resource management including UI and skill registries.

For information about the specific tools exposed by this server, see [MCP Tools Reference](#4). For details about transport mechanisms (stdio vs HTTP), see [Transport Layer](#5.2). For database schema and storage, see [Database System](#5.3).

## Class Structure and Dependencies

The `N8NDocumentationMCPServer` class serves as the main orchestrator, integrating multiple subsystems:

```mermaid
graph TD
    Server["N8NDocumentationMCPServer"]
    MCPServer["Server<br/>(from @modelcontextprotocol/sdk)"]
    DBAdapter["DatabaseAdapter"]
    NodeRepo["NodeRepository"]
    TemplateService["TemplateService"]
    SimpleCache["SimpleCache"]
    InstanceCtx["InstanceContext"]
    EarlyLogger["EarlyErrorLogger"]
    UIReg["UIAppRegistry"]
    SkillReg["SkillResourceRegistry"]
    
    Server -->|"uses"| MCPServer
    Server -->|"owns"| DBAdapter
    Server -->|"owns"| NodeRepo
    Server -->|"owns"| TemplateService
    Server -->|"owns"| SimpleCache
    Server -->|"optional"| InstanceCtx
    Server -->|"optional"| EarlyLogger
    Server -->|"manages"| UIReg
    Server -->|"manages"| SkillReg
    
    NodeRepo -->|"queries"| DBAdapter
    TemplateService -->|"queries"| DBAdapter
    
    Server -->|"registers handlers on"| MCPServer
    Server -->|"validates tools with"| ToolValidation
    Server -->|"tracks metrics via"| Telemetry
    
    ToolValidation["ToolValidation schemas"]
    Telemetry["telemetry module"]
```

**Class Responsibilities:**

| Component | Purpose | Key Methods/Properties |
|-----------|---------|------------------------|
| `N8NDocumentationMCPServer` | Protocol orchestration, tool routing | `constructor()`, `setupHandlers()`, `executeTool()`, `close()` |
| `Server` (MCP SDK) | Low-level MCP protocol implementation | `setRequestHandler()`, `close()` |
| `UIAppRegistry` | Manages `ui://` resources for visual apps | `getAppConfig()`, `listApps()` |
| `SkillResourceRegistry` | Manages `skill://` resources for AI skills | `listResources()`, `readResource()` |
| `DatabaseAdapter` | Database abstraction (better-sqlite3/sql.js) | `prepare()`, `exec()`, `close()` |
| `NodeRepository` | Node metadata queries | `searchNodes()`, `getNode()`, `getVersions()` |
| `TemplateService` | Workflow template operations | `searchTemplates()`, `getTemplate()` |
| `SimpleCache` | In-memory caching with TTL | `get()`, `set()`, `destroy()` |

Sources: [src/mcp/server.ts:170-188](), [src/mcp/server.ts:406-443]()

## Initialization Flow

The server follows a multi-stage initialization process with checkpoint tracking for diagnostics:

```mermaid
sequenceDiagram
    participant Caller
    participant Server as N8NDocumentationMCPServer
    participant DB as DatabaseAdapter
    participant Repo as NodeRepository
    participant Template as TemplateService
    participant Validator as EnhancedConfigValidator
    
    Caller->>Server: new N8NDocumentationMCPServer(ctx, logger, options)
    Server->>Server: registerAdditionalTools(options.additionalTools)
    Server->>Server: Resolve database path
    Note over Server: Try: NODE_DB_PATH env, ./data/nodes.db,<br/>__dirname/../../data/nodes.db
    
    Server->>Server: initializeDatabase(dbPath)
    activate Server
    Server->>DB: createDatabaseAdapter(dbPath)
    DB-->>Server: DatabaseAdapter instance
    
    alt In-Memory Database
        Server->>Server: initializeInMemorySchema()
        Server->>DB: exec(CREATE TABLE...)
    end
    
    Server->>Repo: new NodeRepository(db)
    Repo-->>Server: Repository instance
    
    Server->>Template: new TemplateService(db)
    Template-->>Server: Service instance
    
    Server->>Server: setupHandlers()
    Note over Server: Register tools/call, resources/list,<br/>resources/read, etc.
    
    deactivate Server
    
    Server-->>Caller: Server instance ready
```

**Initialization Checkpoints:**

The server logs telemetry checkpoints during startup:

1. `DATABASE_CONNECTING` - Before database adapter creation [src/mcp/server.ts:281-283]().
2. `DATABASE_CONNECTED` - After successful database connection [src/mcp/server.ts:316-318]().
3. `N8N_API_CHECKING` - Before checking n8n API configuration [src/mcp/server.ts:126-128]().
4. `N8N_API_READY` - After determining available tools [src/mcp/server.ts:134-136]().

Sources: [src/mcp/server.ts:101-136](), [src/mcp/server.ts:280-318]()

## Protocol Request Handlers

The server implements several MCP protocol handlers via `setupHandlers()` [src/mcp/server.ts:406-443]():

### 1. Initialize Request
Handles protocol version negotiation and capability advertisement. It stores `clientInfo` to enable client-specific behavior like `makeToolsN8nFriendly` [src/mcp/server.ts:493-540]().

### 2. ListTools Request
Returns available tools. It merges built-in documentation tools, n8n management tools (if configured), and `additionalTools` provided during construction [src/mcp/server.ts:543-614]().

### 3. CallTool Request
Routes tool execution. It includes a specific workaround for n8n's nested `output` argument bug [src/mcp/server.ts:635-657]() and routes calls to `executeTool()`.

### 4. Resource Handlers
The server implements `resources/list`, `resources/templates/list`, and `resources/read` to support the UI and Skill systems [src/mcp/server.ts:422-438]().

Sources: [src/mcp/server.ts:406-443](), [src/mcp/server.ts:617-779]()

## Tool Execution Pipeline

The `executeTool()` method routes calls to documentation, management, or additional tool handlers:

```mermaid
graph TD
    Start["executeTool(name, args)"]
    CheckAdd["Is name in additionalToolsByName?"]
    
    ExecAdd["handler(args, {instanceContext})"]
    ExecBuiltin["executeBuiltinTool(name, args)"]
    
    CheckAdd -->|Yes| ExecAdd
    CheckAdd -->|No| ExecBuiltin
    
    ExecBuiltin --> Doc["Documentation Tools"]
    ExecBuiltin --> Mgmt["Management Tools"]
    ExecBuiltin --> Val["Validation Tools"]
```

**Additional Tools:**
Users can inject custom tools via the `MCPServerOptions`. These tools are checked first in the execution pipeline [src/mcp/server.ts:1407-1416](). If an additional tool name collides with a built-in tool, an error is thrown during registration [src/mcp/server.ts:210-218]().

Sources: [src/mcp/server.ts:200-222](), [src/mcp/server.ts:1401-1430]()

## UI and Resource System

The server supports visual React apps and AI skills via specialized URI schemes:

### UI App Registry (`ui://`)
The `UIAppRegistry` manages metadata for visual applications. Currently, 2 apps are active [src/mcp/ui/app-configs.ts:3-36]():
1. `operation-result`: Visual summary for workflow CRUD operations.
2. `validation-summary`: Visual results for `validate_node` and `validate_workflow`.

When a tool associated with these apps is called (e.g., `validate_node`), the server injects a `_meta` field in the response containing the `resourceUri` (e.g., `ui://n8n-mcp/validation-summary`) [src/mcp/server.ts:732-736]().

### Skill Resource Registry (`skill://`)
The `SkillResourceRegistry` provides textual resources that guide AI behavior, such as workflow examples or best practices [src/mcp/server.ts:17]().

| URI Scheme | Purpose | Registry Class |
|------------|---------|----------------|
| `ui://n8n-mcp/{id}` | Visual React applications | `UIAppRegistry` |
| `skill://n8n-mcp/{id}` | AI skill documentation | `SkillResourceRegistry` |

Sources: [src/mcp/ui/app-configs.ts:3-36](), [src/mcp/server.ts:422-438](), [src/mcp/ui/registry.ts:1-20]()

## Multi-Tenancy and Engine Integration

The `N8NMCPEngine` class provides a clean interface for integrating the server into larger services [src/mcp-engine.ts:35-49]().

```mermaid
graph LR
    Engine["N8NMCPEngine"]
    SingleSession["SingleSessionHTTPServer"]
    MCPServer["N8NDocumentationMCPServer"]
    
    Engine --> SingleSession
    SingleSession --> MCPServer
```

**Instance Context:**
The `InstanceContext` allows per-request or per-session configuration of n8n API credentials (`n8nApiUrl`, `n8nApiKey`). This enables a single MCP server instance to manage multiple n8n environments securely [src/mcp-engine.ts:72-83]().

Sources: [src/mcp-engine.ts:35-83](), [src/types/instance-context.ts:1-20]()

## Resource Cleanup

The server implements a strict shutdown sequence to prevent memory leaks, particularly important when using `better-sqlite3` or large caches [src/mcp/server.ts:251-278]():

1. **Close MCP SDK Server**: Stop accepting new requests.
2. **Clear Caches**: Destroy `SimpleCache` and its internal timers.
3. **Release Database**: Call `DatabaseAdapter.close()` to release file locks.
4. **Nullify References**: Clear internal pointers to `repository` and `templateService`.

Sources: [src/mcp/server.ts:251-278]()

---

# Page: Transport Layer

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [dist/http-server-single-session.d.ts.map](dist/http-server-single-session.d.ts.map)
- [dist/http-server-single-session.js](dist/http-server-single-session.js)
- [dist/http-server-single-session.js.map](dist/http-server-single-session.js.map)
- [dist/mcp/index.js](dist/mcp/index.js)
- [dist/mcp/index.js.map](dist/mcp/index.js.map)
- [dist/mcp/stdio-wrapper.js](dist/mcp/stdio-wrapper.js)
- [dist/mcp/stdio-wrapper.js.map](dist/mcp/stdio-wrapper.js.map)
- [dist/telemetry/telemetry-cli.d.ts](dist/telemetry/telemetry-cli.d.ts)
- [dist/telemetry/telemetry-cli.d.ts.map](dist/telemetry/telemetry-cli.d.ts.map)
- [dist/telemetry/telemetry-cli.js](dist/telemetry/telemetry-cli.js)
- [dist/telemetry/telemetry-cli.js.map](dist/telemetry/telemetry-cli.js.map)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server-single-session.ts](src/http-server-single-session.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)
- [tests/unit/http-server-n8n-mode.test.ts](tests/unit/http-server-n8n-mode.test.ts)
- [tests/unit/http-server-session-management.test.ts](tests/unit/http-server-session-management.test.ts)

</details>



## Purpose and Scope

The Transport Layer is the communication backbone of `n8n-mcp`, managing the exchange of JSON-RPC messages between MCP clients (such as Claude Desktop or IDEs) and the core server logic. It abstracts the complexities of different communication protocols—**STDIO** for local execution and **HTTP/SSE** for remote or containerized deployments—into a unified interface for the `N8NDocumentationMCPServer` [src/mcp/server.ts:63]().

---

## Transport Architecture Overview

The system utilizes the `@modelcontextprotocol/sdk` to implement three primary transport mechanisms. The selection is driven by the `MCP_MODE` environment variable [src/mcp/index.ts:78]().

### Transport Comparison Table

| Feature | `StdioServerTransport` | `StreamableHTTPServerTransport` | `SSEServerTransport` |
| :--- | :--- | :--- | :--- |
| **Primary Use Case** | Local CLI / Claude Desktop | Stateless HTTP (REST-like) | Stateful Streaming (SSE) |
| **Data Flow** | `stdin` / `stdout` | HTTP POST to `/mcp` | GET (Events) + POST (Messages) |
| **Implementation** | [src/mcp/index.ts:139-187]() | [src/http-server-single-session.ts:555-573]() | [src/http-server-single-session.ts:732-761]() |
| **Session Model** | Single persistent process | Multi-session (via headers) | Persistent connection |
| **Auth Requirement** | OS-level isolation | `AUTH_TOKEN` (Bearer) | `AUTH_TOKEN` (Bearer) |

### Transport Logic Flow
The entry point `main()` [src/mcp/index.ts:63-200]() determines the runtime environment. If `MCP_MODE` is `http`, it initializes the `SingleSessionHTTPServer` [src/http-server-single-session.ts:99](). If `stdio`, it directly binds the server to standard I/O streams using `StdioServerTransport` [src/mcp/index.ts:175]().

```mermaid
flowchart TD
    subgraph "Entry_Point [src/mcp/index.ts]"
        Start["main()"] --> ModeCheck{"process.env.MCP_MODE"}
    end

    subgraph "STDIO_Path"
        ModeCheck -- "stdio / default" --> StdioInit["new StdioServerTransport()"]
        StdioInit --> StdioServer["new N8NDocumentationMCPServer()"]
        StdioServer --> ConnectStdio["server.connect(transport)"]
    end

    subgraph "HTTP_Path"
        ModeCheck -- "http" --> SingleSessionInit["new SingleSessionHTTPServer()"]
        SingleSessionInit --> ExpressStart["app.listen(PORT)"]
        ExpressStart --> RequestHandler["handleRequest(req, res)"]
    end

    subgraph "Dynamic_Transport_Selection [src/http-server-single-session.ts]"
        RequestHandler --> IsInit{"isInitializeRequest?"}
        IsInit -- "Yes" --> CreateTrans["Create Transport & Server Instance"]
        IsInit -- "No" --> RouteReq["Route to Existing Transport"]
    end
```
Sources: [src/mcp/index.ts:78-137](), [src/http-server-single-session.ts:452-480](), [src/mcp/index.ts:175-180]()

---

## STDIO Transport

### Implementation
In STDIO mode, the server communicates via `process.stdin` and `process.stdout`. To prevent log messages from corrupting the JSON-RPC stream, the `ConsoleManager` [src/utils/console-manager.ts]() is used to redirect or suppress standard output.

### Graceful Shutdown
The server implements a robust shutdown handler to fix hanging process issues [src/mcp/index.ts:143-171](). It closes the MCP server, pauses and destroys `stdin`, and sets a 1000ms safety timeout before forcing an exit [src/mcp/index.ts:160-163]().

**Key File Citations:**
- Initialization: [src/mcp/index.ts:139-140]()
- Shutdown Handling: [src/mcp/index.ts:143-171]()
- Container Detection: [src/mcp/index.ts:39-61]()

---

## HTTP and SSE Transport

The `SingleSessionHTTPServer` [src/http-server-single-session.ts:99]() manages a hybrid architecture that supports both stateless HTTP and stateful SSE. The previous `http-server.ts` implementation is deprecated as of v2.31.8 because it lacked SSE support [src/http-server.ts:3-12]().

### StreamableHTTPServerTransport
This transport [src/http-server-single-session.ts:555-573]() allows MCP clients to interact over standard HTTP POST requests. 
- **Session ID**: Generated via `uuidv4()` or derived from `Mcp-Session-Id` headers [src/http-server-single-session.ts:102-107]().
- **Header**: Clients must include the session ID to route to the correct internal `N8NDocumentationMCPServer` instance.

### SSEServerTransport
Used for streaming responses, required by clients like OpenAI Codex.
- **Handshake**: Initiated via a GET request to `/mcp` [src/http-server-single-session.ts:732]().
- **Post Messages**: Once the SSE stream is open, the client sends JSON-RPC messages via POST to the endpoint provided in the SSE `endpoint` event [src/http-server-single-session.ts:753]().

### Session Lifecycle & Cleanup
To prevent memory leaks, the server implements a proactive cleanup strategy via `cleanupExpiredSessions()` [src/http-server-single-session.ts:158-185]().

```mermaid
sequenceDiagram
    participant Client
    participant HTTP["SingleSessionHTTPServer"]
    participant Transport["StreamableHTTPServerTransport"]
    participant MCPServer["N8NDocumentationMCPServer"]
    participant Timer["CleanupTimer [line 140]"]

    Client->>HTTP: POST /mcp (Initialize)
    HTTP->>MCPServer: new Instance
    HTTP->>Transport: new Instance
    HTTP->>HTTP: Store in this.transports & this.servers
    
    Note over HTTP,Timer: Every 5 minutes: cleanupExpiredSessions()
    
    Timer->>HTTP: Identify sessions > SESSION_TIMEOUT
    HTTP->>HTTP: removeSession(sessionId)
    HTTP->>MCPServer: server.close() [line 147]
    HTTP->>Transport: transport.close() [line 154]
    HTTP->>HTTP: delete references from Maps
```

**Key Metrics & Constants:**
- `MAX_SESSIONS`: Defaults to 100 [src/http-server-single-session.ts:48]().
- `SESSION_CLEANUP_INTERVAL`: 5 minutes [src/http-server-single-session.ts:49]().
- `SESSION_TIMEOUT`: Default 30 minutes, configurable via `SESSION_TIMEOUT_MINUTES` [src/http-server-single-session.ts:117-119]().

Sources: [src/http-server-single-session.ts:139-153](), [src/http-server-single-session.ts:158-185](), [src/http-server-single-session.ts:137-161]()

---

## Multi-Tenant Integration

The transport layer supports multi-tenancy through `InstanceContext` [src/types/instance-context.ts](). When `ENABLE_MULTI_TENANT` is active, the transport extracts instance-specific credentials from HTTP headers [src/http-server-single-session.ts:61-68]().

### Header Extraction
The function `extractMultiTenantHeaders` [src/http-server-single-session.ts:61-68]() parses:
- `x-n8n-url`: Target n8n API URL.
- `x-n8n-key`: API key for the specific instance.
- `x-instance-id`: Unique identifier for the tenant.

### Context Switching
If a request arrives with a `sessionId` that exists but headers imply a different `InstanceContext`, the server performs a context switch [src/http-server-single-session.ts:617-624](). This involves re-initializing the server instance with the new credentials to ensure isolation.

Sources: [src/http-server-single-session.ts:61-68](), [src/http-server-single-session.ts:617-624](), [src/types/instance-context.ts]()

---

## Security and Authentication

### Bearer Token Validation
In HTTP mode, the server validates the `Authorization` header against `AUTH_TOKEN` or `AUTH_TOKEN_FILE` [src/http-server-single-session.ts:241-280]().
- **Requirement**: Tokens must be at least 32 characters [src/http-server-single-session.ts:271]().
- **SSRF Protection**: Controlled via `WEBHOOK_SECURITY_MODE` (strict/moderate/permissive) [src/http-server-single-session.ts:89-103]().

### Rate Limiting
To protect against brute-force attacks, `express-rate-limit` is applied [src/http-server-single-session.ts:316-324]().
- **Default**: 20 attempts per 15-minute window.

### Security Event Logging
Critical events are logged via `logSecurityEvent` [src/http-server-single-session.ts:74-92]() with a `[SECURITY]` prefix for audit trails.

Sources: [src/http-server-single-session.ts:74-92](), [src/http-server-single-session.ts:241-280](), [src/http-server-single-session.ts:316-324]()

---

## Protocol Version Negotiation

The transport layer facilitates version negotiation to ensure compatibility [src/utils/protocol-version.ts]().

| Constant | Value | Description |
| :--- | :--- | :--- |
| `STANDARD_PROTOCOL_VERSION` | `'2024-11-05'` | Current MCP Standard |
| `N8N_PROTOCOL_VERSION` | `'2024-11-05-n8n'` | n8n-specific protocol variant |

During the `initialize` request, the server calls `negotiateProtocolVersion` [src/utils/protocol-version.ts:15-45](). It compares the client's requested version against the supported versions and logs the negotiation details [src/utils/protocol-version.ts:51-69]().

Sources: [src/utils/protocol-version.ts:6-45](), [src/http-server-single-session.ts:37]()

---

# Page: Database System

# Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/process-batch-metadata.ts](scripts/process-batch-metadata.ts)
- [scripts/test-sqljs-triggers.ts](scripts/test-sqljs-triggers.ts)
- [src/database/database-adapter.ts](src/database/database-adapter.ts)
- [src/database/migrations/add-workflow-versions-instance-id.ts](src/database/migrations/add-workflow-versions-instance-id.ts)
- [src/database/node-repository.ts](src/database/node-repository.ts)
- [src/database/schema.sql](src/database/schema.sql)
- [src/database/shared-database.ts](src/database/shared-database.ts)
- [src/mcp/tool-docs/templates/index.ts](src/mcp/tool-docs/templates/index.ts)
- [src/mcp/tool-docs/workflow_management/n8n-workflow-versions.ts](src/mcp/tool-docs/workflow_management/n8n-workflow-versions.ts)
- [src/scripts/fetch-templates-robust.ts](src/scripts/fetch-templates-robust.ts)
- [src/scripts/fetch-templates.ts](src/scripts/fetch-templates.ts)
- [src/services/workflow-versioning-service.ts](src/services/workflow-versioning-service.ts)
- [src/templates/template-fetcher.ts](src/templates/template-fetcher.ts)
- [src/templates/template-repository.ts](src/templates/template-repository.ts)
- [src/templates/template-service.ts](src/templates/template-service.ts)
- [tests/integration/database/performance.test.ts](tests/integration/database/performance.test.ts)
- [tests/integration/mcp-protocol/error-handling.test.ts](tests/integration/mcp-protocol/error-handling.test.ts)
- [tests/integration/mcp-protocol/performance.test.ts](tests/integration/mcp-protocol/performance.test.ts)
- [tests/integration/mcp-protocol/protocol-compliance.test.ts](tests/integration/mcp-protocol/protocol-compliance.test.ts)
- [tests/integration/mcp-protocol/session-management.test.ts](tests/integration/mcp-protocol/session-management.test.ts)
- [tests/integration/mcp-protocol/test-helpers.ts](tests/integration/mcp-protocol/test-helpers.ts)
- [tests/integration/mcp-protocol/tool-invocation.test.ts](tests/integration/mcp-protocol/tool-invocation.test.ts)
- [tests/unit/database/shared-database.test.ts](tests/unit/database/shared-database.test.ts)

</details>



This document describes the SQLite database architecture used by n8n-mcp to store node documentation, templates, and metadata. It covers the database adapters, shared connection pooling (v2.33.5), schema structure, repository layer, and FTS5 search implementation.

---

## Database Architecture Overview

n8n-mcp uses a SQLite database (typically `data/nodes.db`) containing 1,236 n8n nodes and 2,709 workflow templates. The system supports two database adapters with automatic fallback: `better-sqlite3` (native C++ bindings) and `sql.js` (WASM implementation). Version 2.33.5 introduced a shared database pool to prevent memory leaks in multi-session deployments.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Database File"
        NodesDB["data/nodes.db<br/>SQLite File"]
    end
    
    subgraph "Adapter Layer (database-adapter.ts)"
        AdapterFactory["createDatabaseAdapter()"]
        BetterSQLite["BetterSQLiteAdapter<br/>Native C++"]
        SqlJs["SQLJSAdapter<br/>WASM fallback"]
    end
    
    subgraph "Shared Database Pool (shared-database.ts)"
        SharedState["SharedDatabaseState<br/>{db, repository, templateService}"]
        GetShared["getSharedDatabase(dbPath)<br/>Promise lock + refCount"]
        ReleaseShared["releaseSharedDatabase(state)<br/>Decrement refCount"]
        RefCount["Reference Counter<br/>Track active sessions"]
    end
    
    subgraph "Repository Layer"
        NodeRepo["NodeRepository<br/>saveNode()<br/>getNode()"]
        TemplateRepo["TemplateRepository<br/>saveTemplate()<br/>searchTemplates()"]
    end
    
    subgraph "MCP Server (mcp/server.ts)"
        N8NServer["N8NDocumentationMCPServer"]
        Execute["executeTool()"]
    end
    
    AdapterFactory -->|"Try native"| BetterSQLite
    AdapterFactory -->|"Fallback"| SqlJs
    BetterSQLite --> NodesDB
    SqlJs --> NodesDB
    
    GetShared -->|"Initialize once"| SharedState
    SharedState -->|"Contains"| NodeRepo
    SharedState -->|"Contains"| TemplateRepo
    GetShared --> RefCount
    
    N8NServer -->|"getSharedDatabase()"| GetShared
    Execute --> NodeRepo
    Execute --> TemplateRepo
```

**Sources**: [src/database/database-adapter.ts:48-69](), [src/database/shared-database.ts:25-32](), [src/database/shared-database.ts:47-102](), [src/database/node-repository.ts:25-35](), [src/templates/template-repository.ts:29-36]()

---

## Database Adapters

The `DatabaseAdapter` interface abstracts the underlying SQLite implementation, allowing the system to swap between native and WASM drivers seamlessly.

### Adapter Selection Logic
The `createDatabaseAdapter` function attempts to load `better-sqlite3` first. If it fails (e.g., due to `NODE_MODULE_VERSION` mismatch in different Node.js environments), it falls back to the pure JavaScript `sql.js` adapter. [src/database/database-adapter.ts:59-98]()

| Adapter | Implementation | Use Case |
|---------|----------------|----------|
| `BetterSQLiteAdapter` | `require('better-sqlite3')` | Primary production choice; requires native compilation. [src/database/database-adapter.ts:105-114]() |
| `SQLJSAdapter` | `require('sql.js')` | Fallback; uses WASM. Requires finding `sql-wasm.wasm`. [src/database/database-adapter.ts:119-170]() |

### Adapter Interface
The interface provides standard SQLite operations:
- `prepare(sql: string)`: Returns a `PreparedStatement`. [src/database/database-adapter.ts:10]()
- `transaction<T>(fn: () => T)`: Executes a function within a database transaction. [src/database/database-adapter.ts:15]()
- `checkFTS5Support()`: Verifies if the SQLite engine supports virtual tables. [src/database/database-adapter.ts:16]()

**Sources**: [src/database/database-adapter.ts:9-42](), [src/database/database-adapter.ts:190-228]()

---

## Shared Database Pool (v2.33.5)

To prevent memory exhaustion in multi-session environments (like HTTP mode), n8n-mcp implements a singleton-style shared database pool.

- **Reference Counting**: `getSharedDatabase` increments a reference counter, while `releaseSharedDatabase` decrements it. [src/database/shared-database.ts:54-61](), [src/database/shared-database.ts:149-170]()
- **Resource Persistence**: The database connection remains open even if `refCount` reaches zero, ensuring that subsequent sessions do not incur the overhead of re-opening the database file. [src/database/shared-database.ts:167-170]()
- **Memory Fix**: This architecture ensures that only one instance of the database exists in memory regardless of the number of active MCP sessions, reducing per-session overhead from ~900MB to near-zero. [src/database/shared-database.ts:1-12]()

**Sources**: [src/database/shared-database.ts:34-102](), [src/database/shared-database.ts:149-170]()

---

## Database Schema

The schema is optimized for node discovery and template search, featuring extensive use of JSON columns for complex metadata.

### Core Tables

| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `nodes` | `node_type (PK)`, `properties_schema`, `operations`, `is_community` | Storage for node definitions. [src/database/schema.sql:2-37]() |
| `templates` | `id (PK)`, `workflow_json_compressed`, `nodes_used`, `views` | Storage for workflow templates. [src/database/schema.sql:86-105]() |
| `template_node_configs` | `node_type`, `template_id`, `parameters_json`, `rank` | Extracted "best practice" configurations from templates. [src/database/schema.sql:116-139]() |
| `node_versions` | `node_type`, `version`, `package_name` | Tracks available versions for upgrade detection. [src/database/schema.sql:174-180]() |

### FTS5 Full-Text Search
The database utilizes SQLite's FTS5 module for high-performance searching across node names, descriptions, and operations.

- **Virtual Tables**: `nodes_fts` and `templates_fts` are created as virtual tables. [src/database/schema.sql:52-60](), [src/templates/template-repository.ts:68-71]()
- **Synchronization**: Triggers (`nodes_fts_insert`, `nodes_fts_update`, `nodes_fts_delete`) keep the search index in sync with the primary `nodes` table. [src/database/schema.sql:63-83]()
- **Template FTS**: For templates, the index is created conditionally at runtime if FTS5 support is detected by the adapter. [src/templates/template-repository.ts:41-44]()

**Sources**: [src/database/schema.sql:51-84](), [src/templates/template-repository.ts:41-107]()

---

## Data Flow: Node Discovery

The following diagram illustrates how a search query travels from the MCP tool call to the database.

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as N8NDocumentationMCPServer
    participant Repo as NodeRepository
    participant DB as DatabaseAdapter
    participant FTS as "nodes_fts (Virtual Table)"

    Client->>Server: callTool("search_nodes", { query: "webhook" })
    Server->>Repo: searchNodes("webhook", mode="OR")
    Note over Repo: NodeRepository.searchNodes
    Repo->>DB: prepare("SELECT ... FROM nodes_fts WHERE nodes_fts MATCH ?")
    DB->>FTS: Execute FTS5 MATCH query
    FTS-->>DB: Return rowids + rank
    DB-->>Repo: Return matched rows
    Repo-->>Server: Return results
    Server-->>Client: Return JSON Results
```

**Sources**: [src/database/node-repository.ts:209-220](), [src/database/schema.sql:52-60](), [tests/integration/mcp-protocol/tool-invocation.test.ts:33-46]()

---

## Repository Implementation Details

### NodeRepository
The `NodeRepository` handles serialization and deserialization of node data, including AI-enhanced documentation summaries.
- **Normalization**: Automatically normalizes node types (e.g., `httpRequest` -> `nodes-base.httpRequest`) before lookup. [src/database/node-repository.ts:127-130]()
- **Community Nodes**: Includes fields for `npm_package_name`, `npm_downloads`, and `ai_documentation_summary`. [src/database/node-repository.ts:14-23]()
- **Persistence**: `saveNode()` uses `INSERT OR REPLACE` to handle updates while preserving existing AI summaries. [src/database/node-repository.ts:66-121]()

### TemplateRepository
The `TemplateRepository` manages workflow templates with a focus on storage efficiency.
- **Compression**: Workflow JSON is GZIP compressed and Base64 encoded before storage in `workflow_json_compressed`. [src/templates/template-repository.ts:147-150]()
- **Sanitization**: Uses `TemplateSanitizer` to remove API tokens and sensitive credentials from workflows before they are saved to the database. [src/templates/template-repository.ts:134-145]()
- **Ranking**: Node configurations are ranked by template views to provide the most popular examples first. [src/scripts/fetch-templates.ts:134-143]()

**Sources**: [src/database/node-repository.ts:66-161](), [src/templates/template-repository.ts:112-174](), [src/scripts/fetch-templates.ts:32-84]()

---

## Performance and Maintenance

### Benchmarks
The system is tested for high-concurrency and bulk operation performance.
- **Bulk Inserts**: Optimized via database transactions, handling 5,000 nodes in under 2-4 seconds on CI environments. [tests/integration/database/performance.test.ts:33-60]()
- **Concurrent Reads**: Average read time per node is kept under 2ms even under concurrent load. [tests/integration/database/performance.test.ts:112-135]()
- **FTS Search**: Search operations typically resolve in <50ms locally. [tests/integration/database/performance.test.ts:97-101]()

### Maintenance Scripts
- **Fetch Templates**: `src/scripts/fetch-templates.ts` scrapes the n8n template library and populates the `template_node_configs` ranking. [src/scripts/fetch-templates.ts:205-210]()
- **Pruning**: `NodeRepository` automatically prunes expired workflow versions during initialization based on `WORKFLOW_VERSION_RETENTION_DAYS`. [src/database/node-repository.ts:43-60]()

**Sources**: [tests/integration/database/performance.test.ts:10-136](), [src/scripts/fetch-templates.ts:98-156](), [src/database/node-repository.ts:43-60]()

---

# Page: Node Repository and Versioning

# Node Repository and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/database/node-repository.d.ts](dist/database/node-repository.d.ts)
- [dist/database/node-repository.d.ts.map](dist/database/node-repository.d.ts.map)
- [dist/database/node-repository.js](dist/database/node-repository.js)
- [dist/database/node-repository.js.map](dist/database/node-repository.js.map)
- [n8n-nodes.db](n8n-nodes.db)
- [scripts/process-batch-metadata.ts](scripts/process-batch-metadata.ts)
- [src/community/community-node-fetcher.ts](src/community/community-node-fetcher.ts)
- [src/community/index.ts](src/community/index.ts)
- [src/database/node-repository.ts](src/database/node-repository.ts)
- [src/database/schema.sql](src/database/schema.sql)
- [src/mcp/tool-docs/templates/index.ts](src/mcp/tool-docs/templates/index.ts)
- [src/parsers/node-parser.ts](src/parsers/node-parser.ts)
- [src/parsers/simple-parser.ts](src/parsers/simple-parser.ts)
- [src/scripts/fetch-templates-robust.ts](src/scripts/fetch-templates-robust.ts)
- [src/scripts/fetch-templates.ts](src/scripts/fetch-templates.ts)
- [src/services/workflow-versioning-service.ts](src/services/workflow-versioning-service.ts)
- [src/templates/template-fetcher.ts](src/templates/template-fetcher.ts)
- [src/templates/template-repository.ts](src/templates/template-repository.ts)
- [src/templates/template-service.ts](src/templates/template-service.ts)
- [src/types/node-types.ts](src/types/node-types.ts)
- [tests/unit/database/node-repository-core.test.ts](tests/unit/database/node-repository-core.test.ts)
- [tests/unit/database/node-repository-outputs.test.ts](tests/unit/database/node-repository-outputs.test.ts)
- [tests/unit/parsers/node-parser.test.ts](tests/unit/parsers/node-parser.test.ts)
- [tests/unit/parsers/property-extractor.test.ts](tests/unit/parsers/property-extractor.test.ts)
- [tests/unit/parsers/simple-parser.test.ts](tests/unit/parsers/simple-parser.test.ts)

</details>



This page documents the `NodeRepository` class and the multi-tier versioning system that powers n8n-mcp's knowledge base. The repository provides access to 1,236 node definitions with full schema information, tracks node version history for migration support, and maintains workflow snapshots for rollback capabilities.

## Purpose and Scope

The `NodeRepository` serves as the primary data access layer for:
- **Node Definition Storage**: CRUD operations for node schemas, properties, operations, and credentials [src/database/node-repository.ts:66-121]().
- **Node Type Normalization**: Consistent lookup logic across core and community nodes [src/database/node-repository.ts:127-161]().
- **Tool Variant Inference**: Management of specialized `*Tool` variants for 265 AI tools [src/database/schema.sql:13-15]().
- **Community Node Integration**: Extended fields for community nodes including npm metadata and AI-generated documentation [src/database/node-repository.ts:14-23]().
- **Template & Version Management**: Support for historical node versions and workflow snapshots [src/database/schema.sql:174-260]().

---

## Architecture Overview

### Data Flow and Persistence

The `NodeRepository` interacts with the `nodes`, `node_versions`, and `workflow_versions` tables. It uses `DatabaseAdapter` to execute prepared statements against SQLite.

```mermaid
graph TD
    subgraph "Parser & Loader"
        NP["NodeParser"]
        NL["N8nNodeLoader"]
    end

    subgraph "Repository Layer"
        NR["NodeRepository"]
        NTN["NodeTypeNormalizer"]
    end

    subgraph "Database Space (SQLite)"
        DB_NODES["nodes table"]
        DB_FTS["nodes_fts (Virtual)"]
        DB_VERSIONS["node_versions table"]
        DB_W_VERSIONS["workflow_versions table"]
    end

    NL -->|Raw Classes| NP
    NP -->|ParsedNode| NR
    NR -->|"saveNode()"| DB_NODES
    DB_NODES -->|Trigger| DB_FTS
    NR -->|"saveNodeVersion()"| DB_VERSIONS
    
    WVS["WorkflowVersioningService"] -->|"createBackup()"| NR
    NR -->|"createWorkflowVersion()"| DB_W_VERSIONS
```
**Sources:** [src/database/node-repository.ts:25-35](), [src/database/schema.sql:2-83](), [src/services/workflow-versioning-service.ts:102-127]()

### Repository Class Structure

The `NodeRepository` encapsulates database logic, ensuring JSON fields are correctly serialized on write and deserialized on read.

| Method | Role | Key Logic |
|:---|:---|:---|
| `saveNode` | Upsert node definition | Preserves AI docs, serializes properties/operations [src/database/node-repository.ts:66-121]() |
| `getNode` | Retrieve single node | Normalizes type, handles case-insensitive fallback [src/database/node-repository.ts:127-161]() |
| `getAITools` | Filter AI-ready nodes | Queries `is_ai_tool = 1` [src/database/node-repository.ts:166-180]() |
| `pruneExpiredWorkflowVersions` | Maintenance | Age-based pruning of historical backups [src/database/node-repository.ts:43-60]() |

**Sources:** [src/database/node-repository.ts:25-180]()

---

## Node Repository Core Operations

### Node Type Normalization
The `getNode` method is the central entry point for retrieving node metadata. It applies a multi-step lookup strategy to handle n8n's varied naming conventions.

1.  **Full Form Normalization**: Calls `NodeTypeNormalizer.normalizeToFullForm` (e.g., `httpRequest` -> `n8n-nodes-base.httpRequest`) [src/database/node-repository.ts:129]().
2.  **Original Type Fallback**: If normalization fails to find a row, it tries the original input [src/database/node-repository.ts:136-144]().
3.  **Case-Insensitive Fallback**: Performs a `LOWER(node_type)` lookup to accommodate community nodes with inconsistent casing [src/database/node-repository.ts:148-156]().

**Sources:** [src/database/node-repository.ts:127-161]()

### Tool Variant Inference
For n8n AI Agents, specific nodes are marked as "usable as a tool." The repository tracks these via specialized fields in the `nodes` table.

-   **Storage**: These are stored as distinct entries in the `nodes` table, linked back to their base node using `is_tool_variant` and `tool_variant_of` [src/database/schema.sql:13-15]().
-   **Retrieval**: The `getAITools` method specifically targets nodes where `is_ai_tool = 1` for discovery by MCP clients [src/database/node-repository.ts:166-180]().

**Sources:** [src/database/schema.sql:13-15](), [src/database/node-repository.ts:166-180]()

---

## Versioning and Change Tracking

### Node Version Management
n8n nodes often have multiple versions (e.g., `v1`, `v2`). The repository manages these through the `node_versions` table, which stores historical schema snapshots and tracks property-level changes.

**Sources:** [src/database/schema.sql:174-233]()

### Workflow Snapshot System
The `WorkflowVersioningService` provides workflow backup and rollback capabilities, utilizing the `NodeRepository` for persistence.

-   **Snapshots**: Every modification (partial update, full update, or autofix) triggers `createBackup` which saves a `workflowSnapshot` [src/services/workflow-versioning-service.ts:102-127]().
-   **Trigger Tracking**: Records the source of the change (e.g., `autofix`) and associated metadata [src/services/workflow-versioning-service.ts:117-127]().
-   **Auto-Pruning**: The system automatically prunes to keep the 10 most recent versions per workflow to prevent database bloat [src/services/workflow-versioning-service.ts:130-134]().
-   **Retention**: A secondary age-based pruning mechanism (default 30 days) runs during initialization [src/database/node-repository.ts:43-60]().

**Sources:** [src/services/workflow-versioning-service.ts:87-144](), [src/database/node-repository.ts:7-10](), [src/database/schema.sql:238-259]()

---

## Node Repository Data Flow

The following diagram illustrates the flow of node data from the initial parsing phase to storage.

```mermaid
sequenceDiagram
    participant S as Loader/Script
    participant P as NodeParser
    participant R as NodeRepository
    participant DB as SQLite (nodes table)

    S->>P: "parse(nodeClass, packageName)"
    P-->>S: "ParsedNode"
    Note over S: Contains properties, operations, credentials
    S->>R: "saveNode(parsedNode)"
    R->>DB: "INSERT OR REPLACE INTO nodes"
    Note over DB: Serializes JSON fields: properties_schema, operations
```
**Sources:** [src/parsers/node-parser.ts:41-65](), [src/database/node-repository.ts:66-121]()

---

## Implementation Details

### JSON Serialization and Parsing
The repository handles the conversion between complex JavaScript objects and SQLite TEXT fields using `JSON.stringify` and a `safeJsonParse` helper [src/database/node-repository.ts:182-188]().

-   **Writing**: `properties_schema`, `operations`, and `credentials_required` are stringified with 2-space indentation [src/database/node-repository.ts:102-104]().
-   **Reading**: The `parseNodeRow` method (internal) reconstructs the `ParsedNode` object from the database row.

### Database Schema for Nodes
The `nodes` table is optimized for both discovery and validation.

| Column | Type | Description |
|:---|:---|:---|
| `node_type` | TEXT (PK) | Unique identifier (e.g., `n8n-nodes-base.httpRequest`) |
| `is_ai_tool` | INTEGER | Boolean flag for AI Agent compatibility |
| `properties_schema` | TEXT | JSON blob of node parameters |
| `is_community` | INTEGER | Flag for non-core nodes |
| `npm_readme` | TEXT | Raw documentation from npm registry |

**Sources:** [src/database/schema.sql:2-37]()

### FTS5 Synchronization
The repository relies on SQLite FTS5 for high-performance searching. Triggers in the schema ensure that any update to the `nodes` table is immediately reflected in the `nodes_fts` virtual table.

**Sources:** [src/database/schema.sql:51-83]()

---

# Page: Validation Framework

# Validation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/services/n8n-validation.d.ts.map](dist/services/n8n-validation.d.ts.map)
- [dist/services/n8n-validation.js](dist/services/n8n-validation.js)
- [dist/services/n8n-validation.js.map](dist/services/n8n-validation.js.map)
- [dist/services/workflow-validator.d.ts.map](dist/services/workflow-validator.d.ts.map)
- [dist/services/workflow-validator.js](dist/services/workflow-validator.js)
- [dist/services/workflow-validator.js.map](dist/services/workflow-validator.js.map)
- [scripts/test-ai-validation-debug.ts](scripts/test-ai-validation-debug.ts)
- [src/services/ai-node-validator.ts](src/services/ai-node-validator.ts)
- [src/services/ai-tool-validators.ts](src/services/ai-tool-validators.ts)
- [src/services/config-validator.ts](src/services/config-validator.ts)
- [src/services/enhanced-config-validator.ts](src/services/enhanced-config-validator.ts)
- [src/services/expression-validator.ts](src/services/expression-validator.ts)
- [src/services/n8n-validation.ts](src/services/n8n-validation.ts)
- [src/services/node-specific-validators.ts](src/services/node-specific-validators.ts)
- [src/services/workflow-validator.ts](src/services/workflow-validator.ts)
- [src/utils/node-type-utils.ts](src/utils/node-type-utils.ts)
- [tests/unit/services/enhanced-config-validator.test.ts](tests/unit/services/enhanced-config-validator.test.ts)
- [tests/unit/services/expression-validator.test.ts](tests/unit/services/expression-validator.test.ts)
- [tests/unit/services/n8n-validation.test.ts](tests/unit/services/n8n-validation.test.ts)
- [tests/unit/services/node-specific-validators.test.ts](tests/unit/services/node-specific-validators.test.ts)
- [tests/unit/services/workflow-validator-connections.test.ts](tests/unit/services/workflow-validator-connections.test.ts)
- [tests/unit/services/workflow-validator-loops.test.ts](tests/unit/services/workflow-validator-loops.test.ts)
- [tests/unit/services/workflow-validator.test.ts](tests/unit/services/workflow-validator.test.ts)
- [tests/unit/utils/auth-timing-safe.test.ts](tests/unit/utils/auth-timing-safe.test.ts)

</details>



The Validation Framework provides comprehensive validation capabilities for n8n workflows and node configurations within the n8n-mcp system. It implements a multi-layered validation approach that spans from individual property validation to complete workflow structure analysis, supporting 4 validation profiles and 22 node property types.

## Framework Architecture

The validation framework consists of multiple interconnected layers, each handling different aspects of validation with increasing specificity. The primary entry point is `WorkflowValidator`, which orchestrates validation across specialized services.

**Validation Framework Component Hierarchy**

```mermaid
graph TB
    subgraph "Entry Points"
        validate_workflow["validate_workflow tool"]
        validate_node["validate_node tool"]
    end
    
    subgraph "Orchestration Layer"
        WorkflowValidator["WorkflowValidator<br/>src/services/workflow-validator.ts"]
    end
    
    subgraph "Configuration Validation"
        EnhancedConfigValidator["EnhancedConfigValidator<br/>src/services/enhanced-config-validator.ts"]
        ConfigValidator["ConfigValidator<br/>src/services/config-validator.ts"]
    end
    
    subgraph "Specialized Validators"
        NodeSpecificValidators["NodeSpecificValidators<br/>src/services/node-specific-validators.ts"]
        AIToolValidators["AIToolValidators<br/>src/services/ai-tool-validators.ts"]
        ExpressionValidator["ExpressionValidator<br/>src/services/expression-validator.ts"]
        ExpressionFormatValidator["ExpressionFormatValidator<br/>src/services/expression-format-validator.ts"]
    end
    
    subgraph "Zod Schema Layer"
        N8nValidation["N8nValidation Schemas<br/>src/services/n8n-validation.ts"]
    end
    
    validate_workflow --> WorkflowValidator
    validate_node --> EnhancedConfigValidator
    
    WorkflowValidator --> EnhancedConfigValidator
    WorkflowValidator --> ExpressionValidator
    WorkflowValidator --> ExpressionFormatValidator
    WorkflowValidator --> N8nValidation
    
    EnhancedConfigValidator --> ConfigValidator
    EnhancedConfigValidator --> NodeSpecificValidators
    
    WorkflowValidator --> AIToolValidators
```

**Sources:** [src/services/workflow-validator.ts:105-114](), [src/services/enhanced-config-validator.ts:44-56](), [src/services/config-validator.ts:35-49](), [src/services/n8n-validation.ts:13-63]()

---

## Validation Profiles and Modes

The framework uses profiles to control strictness and modes to control the scope of properties being validated.

### Validation Profiles
The `ValidationProfile` type defines four levels of strictness implemented in `EnhancedConfigValidator.applyProfileFilters()` [src/services/enhanced-config-validator.ts:541-624]():

| Profile | Purpose | Error Filtering Logic |
|---------|---------|-----------------------|
| `minimal` | Basic sanity check | Keeps only `missing_required` errors; filters most warnings. |
| `runtime` | Execution readiness | Keeps `missing_required`, `invalid_value`, and `invalid_type` errors. |
| `ai-friendly` | AI Agent assistance | Balanced filtering; keeps `security`, `deprecated`, and `best_practice`. |
| `strict` | Full compliance | Enforces strict type checking and error handling for external services. |

### Validation Modes
Modes determine which node properties are evaluated during a check [src/services/enhanced-config-validator.ts:158-181]():

*   **`minimal`**: Only required properties that are currently visible based on `displayOptions`.
*   **`operation`**: Only properties relevant to the current `resource` and `operation` context.
*   **`full`**: All properties defined for the node type, regardless of visibility.

**Sources:** [src/services/enhanced-config-validator.ts:19-20](), [src/services/enhanced-config-validator.ts:158-181](), [src/services/enhanced-config-validator.ts:541-624]()

---

## Workflow Validation Pipeline

`WorkflowValidator.validateWorkflow()` executes a multi-stage pipeline to ensure a workflow is valid for n8n [src/services/workflow-validator.ts:122-221]().

### 1. Structural Validation
The framework first verifies the basic JSON shape using `validateWorkflowStructure()` [src/services/n8n-validation.ts:153-200]().
*   **Sticky Note Filtering**: Workflows containing only sticky notes are rejected as non-executable [src/services/n8n-validation.ts:162-165]().
*   **Trigger Node Identification**: Uses `isTriggerNode` to classify nodes for statistical reporting [src/services/workflow-validator.ts:148]().

### 2. Node Configuration Validation
Each node is processed through `validateAllNodes()` [src/services/workflow-validator.ts:356-578]():
1.  **Normalization**: Node types are normalized using `NodeTypeNormalizer` [src/services/workflow-validator.ts:398]().
2.  **Version Check**: Validates that `typeVersion` is a number and matches expected versioning [src/services/n8n-validation.ts:29]().
3.  **Config Validation**: Dispatches to `EnhancedConfigValidator.validateWithMode()` for property-level checks [src/services/workflow-validator.ts:530-536]().

### 3. Connection Validation
`validateConnections()` ensures the graph is traversable and correctly typed [src/services/workflow-validator.ts:583-704]():
*   **Type Safety**: Validates connection keys against `VALID_CONNECTION_TYPES` (main, error, ai_tool, ai_languageModel, etc.) [src/services/workflow-validator.ts:28-37]().
*   **Orphan Detection**: Flags nodes that have no incoming connections unless they are trigger nodes [src/services/workflow-validator.ts:684-694]().

**Sources:** [src/services/workflow-validator.ts:122-221](), [src/services/workflow-validator.ts:28-37](), [src/services/n8n-validation.ts:153-200](), [src/services/workflow-validator.ts:356-578]()

---

## Node-Specific & AI Validation

Standard property validation is augmented by specialized logic for complex nodes.

### Node-Specific Validators
The `NodeSpecificValidators` class contains hardcoded rules for popular nodes [src/services/node-specific-validators.ts:38-42]():
*   **Slack**: Validates that `channel` is provided for `send` and `ts` is provided for `update`/`delete` [src/services/node-specific-validators.ts:57-69]().
*   **Error Handling Suggestions**: Recommends `retryOnFail` and `onError` settings for resilient Slack integrations [src/services/node-specific-validators.ts:97-108]().

### AI Tool Validation
For LangChain-based workflows, `AIToolValidators` enforces strict metadata requirements [src/services/ai-tool-validators.ts:69-71]():
*   **Tool Descriptions**: Ensures `toolDescription` is present and long enough for LLM comprehension [src/services/ai-tool-validators.ts:75-91]().
*   **Placeholder Integrity**: In HTTP Request Tools, it verifies that all `{variable}` placeholders in the URL have matching `placeholderDefinitions` [src/services/ai-tool-validators.ts:135-188]().

**Sources:** [src/services/node-specific-validators.ts:38-108](), [src/services/ai-tool-validators.ts:69-188]()

---

## Expression & Formatting Validation

The framework detects errors in n8n's expression syntax (`={{ ... }}`).

**Expression Validation Logic**

```mermaid
graph TD
    NodeParams["Node Parameters"] --> ExprCheck["ExpressionFormatValidator<br/>src/services/expression-format-validator.ts"]
    ExprCheck --> PrefixCheck["Check for missing '=' prefix"]
    ExprCheck --> QuoteCheck["Check for expressions wrapped in quotes"]
    
    NodeParams --> SyntaxCheck["ExpressionValidator<br/>src/services/expression-validator.ts"]
    SyntaxCheck --> VarCheck["Validate variable paths ($json, $node)"]
    SyntaxCheck --> NodeRefCheck["Verify referenced nodes exist in workflow"]
```

*   **Format Validation**: `ExpressionFormatValidator` identifies strings starting with `{{` but lacking the required `=` prefix [src/services/expression-format-validator.ts:40-65]().
*   **Syntax Validation**: `ExpressionValidator` parses expressions to extract node dependencies and variable usage [src/services/expression-validator.ts:10-50]().

**Sources:** [src/services/expression-format-validator.ts:1-65](), [src/services/expression-validator.ts:1-50]()

---

## Zod Schema Layer

The lowest level of validation uses Zod to enforce strict API types and normalize inputs from MCP transports.

| Schema | File:Line | Purpose |
|--------|-----------|---------|
| `workflowNodeSchema` | [src/services/n8n-validation.ts:13-34]() | Enforces `id`, `name`, `type`, and `position` formats. |
| `workflowConnectionSchema` | [src/services/n8n-validation.ts:52-63]() | Validates the nested connection structure including `ai_tool` and `main`. |
| `workflowSettingsSchema` | [src/services/n8n-validation.ts:65-76]() | Validates `executionOrder`, `timezone`, and `callerPolicy`. |

### Workflow Cleaning
The framework provides utilities to prepare workflows for the n8n API:
*   **`cleanWorkflowForCreate`**: Removes read-only fields like `id` and `createdAt` and ensures `webhookId` is generated for triggers [src/services/n8n-validation.ts:117-141]().
*   **`cleanWorkflowForUpdate`**: Uses an **allowlist** to forward only writable fields (`name`, `nodes`, `connections`, `settings`) to the n8n API [src/services/n8n-validation.ts:170-193]().

**Sources:** [src/services/n8n-validation.ts:13-76](), [src/services/n8n-validation.ts:117-193]()

---

# Page: Workflow Diff Engine

# Workflow Diff Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/mcp/handlers-workflow-diff.d.ts.map](dist/mcp/handlers-workflow-diff.d.ts.map)
- [dist/mcp/handlers-workflow-diff.js](dist/mcp/handlers-workflow-diff.js)
- [dist/mcp/handlers-workflow-diff.js.map](dist/mcp/handlers-workflow-diff.js.map)
- [dist/services/enhanced-config-validator.d.ts.map](dist/services/enhanced-config-validator.d.ts.map)
- [dist/services/enhanced-config-validator.js](dist/services/enhanced-config-validator.js)
- [dist/services/enhanced-config-validator.js.map](dist/services/enhanced-config-validator.js.map)
- [dist/services/workflow-diff-engine.d.ts](dist/services/workflow-diff-engine.d.ts)
- [dist/services/workflow-diff-engine.d.ts.map](dist/services/workflow-diff-engine.d.ts.map)
- [dist/services/workflow-diff-engine.js](dist/services/workflow-diff-engine.js)
- [dist/services/workflow-diff-engine.js.map](dist/services/workflow-diff-engine.js.map)
- [docs/workflow-diff-examples.md](docs/workflow-diff-examples.md)
- [src/mcp/handlers-workflow-diff.ts](src/mcp/handlers-workflow-diff.ts)
- [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts)
- [src/services/workflow-diff-engine.ts](src/services/workflow-diff-engine.ts)
- [src/types/workflow-diff.ts](src/types/workflow-diff.ts)
- [src/utils/mcp-input-normalizer.ts](src/utils/mcp-input-normalizer.ts)
- [tests/unit/mcp/handlers-workflow-diff.test.ts](tests/unit/mcp/handlers-workflow-diff.test.ts)
- [tests/unit/services/workflow-diff-engine.test.ts](tests/unit/services/workflow-diff-engine.test.ts)
- [tests/unit/utils/mcp-input-normalizer.test.ts](tests/unit/utils/mcp-input-normalizer.test.ts)

</details>



The Workflow Diff Engine is the core system that applies incremental changes to n8n workflows using surgical diff operations. Rather than replacing entire workflows, it processes granular operations like "add node", "rewire connection", or "update parameter" to achieve 80-90% token reduction compared to full updates. The engine powers the `n8n_update_partial_workflow` MCP tool and handles all complexity of workflow mutation, validation, and state management.

For workflow structure validation after diff application, see [Validation Framework](#5.5). For n8n API integration and version-aware updates, see [N8n API Client](#5.8).

**Sources**: [src/services/workflow-diff-engine.ts:1-41](), [src/types/workflow-diff.ts:1-34]()

## Core Architecture

The system is organized around the `WorkflowDiffEngine` class which processes `WorkflowDiffOperation` arrays and produces `WorkflowDiffResult` objects. Operations are validated before application, and the engine maintains internal state (rename tracking, warnings) during processing.

### Class Structure and Entry Point

```mermaid
graph TB
    Client["MCP Client<br/>(Claude/n8n)"]
    Handler["handleUpdatePartialWorkflow()<br/>src/mcp/handlers-workflow-diff.ts"]
    
    subgraph "WorkflowDiffEngine [src/services/workflow-diff-engine.ts]"
        ApplyDiff["applyDiff()<br/>Main entry point"]
        ValidateOp["validateOperation()<br/>Pre-validation"]
        ApplyOp["applyOperation()<br/>Execute change"]
        
        subgraph "State Tracking"
            RenameMap["renameMap<br/>Map<string, string>"]
            Warnings["warnings[]<br/>WorkflowDiffValidationError[]"]
        end
        
        subgraph "Node Operations"
            AddNode["applyAddNode()"]
            RemoveNode["applyRemoveNode()"]
            UpdateNode["applyUpdateNode()"]
            MoveNode["applyMoveNode()"]
            PatchNode["applyPatchNodeField()"]
        end
        
        subgraph "Connection Operations"
            AddConn["applyAddConnection()"]
            Rewire["applyRewireConnection()"]
            CleanStale["applyCleanStaleConnections()"]
        end
    end
    
    Sanitizer["sanitizeNode()<br/>src/services/node-sanitizer.ts"]
    Validator["WorkflowValidator<br/>src/services/workflow-validator.ts"]
    N8NClient["N8nApiClient<br/>src/services/n8n-api-client.ts"]
    
    Client --> Handler
    Handler --> ApplyDiff
    ApplyDiff --> ValidateOp
    ValidateOp --> ApplyOp
    ApplyOp --> AddNode
    ApplyOp --> RemoveNode
    ApplyOp --> UpdateNode
    ApplyOp --> AddConn
    ApplyOp --> Rewire
    
    UpdateNode --> RenameMap
    RenameMap -.->|"Auto-update refs"| ApplyDiff
    
    ApplyDiff --> Sanitizer
    Handler --> Validator
    Handler --> N8NClient
```

**Sources**: [src/services/workflow-diff-engine.ts:154-175](), [src/mcp/handlers-workflow-diff.ts:127-181]()

### Operation Type Taxonomy

The engine supports 17 operation types organized into functional categories:

| Category | Operations | Count | Purpose |
|----------|-----------|-------|---------|
| **Node Operations** | `addNode`, `removeNode`, `updateNode`, `patchNodeField`, `moveNode`, `enableNode`, `disableNode` | 7 | Manipulate workflow nodes |
| **Connection Operations** | `addConnection`, `removeConnection`, `rewireConnection`, `cleanStaleConnections`, `replaceConnections` | 5 | Manage node connections |
| **Metadata Operations** | `updateSettings`, `updateName`, `addTag`, `removeTag` | 4 | Modify workflow metadata |
| **Activation Operations** | `activateWorkflow`, `deactivateWorkflow` | 2 | Control workflow execution |
| **Project Operations** | `transferWorkflow` | 1 | Enterprise project management |

**Sources**: [src/types/workflow-diff.ts:165-184](), [src/services/workflow-diff-engine.ts:8-34]()

## Processing Pipeline

The engine uses a sophisticated processing logic to handle dependencies between operations, specifically the legacy pattern where an `addConnection` might reference a node added later in the same batch.

### Execution Order Logic

The `buildExecutionEntries` function ensures that if a connection operation references a node added in the same batch, the `addNode` operation is hoisted before the connection operation. Otherwise, operations execute in the order provided by the caller to maintain state consistency.

**Sources**: [src/services/workflow-diff-engine.ts:127-148]()

### Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Handler as handleUpdatePartialWorkflow
    participant Engine as WorkflowDiffEngine
    participant Normalizer as normalizeMcpJsonValue
    
    Client->>Handler: Tool Request (diff)
    Handler->>Normalizer: normalizeMcpWorkflowNode()
    Note right of Normalizer: Fixes HTTP MCP mangling (Issue #814)
    Handler->>Engine: applyDiff(workflow, request)
    
    Engine->>Engine: buildExecutionEntries()
    Note right of Engine: Hoists addNode if referenced by connection
    
    loop Each Operation
        Engine->>Engine: validateOperation()
        alt Valid
            Engine->>Engine: applyOperation()
            Note right of Engine: Updates renameMap if node renamed
        else Invalid
            Note right of Engine: Error or Skip (if continueOnError)
        end
    end
    
    Engine->>Engine: flushPendingRenames()
    Note right of Engine: Updates all connection strings
    
    Engine-->>Handler: WorkflowDiffResult
    Handler-->>Client: Success + Updated Workflow
```

**Sources**: [src/services/workflow-diff-engine.ts:172-230](), [src/mcp/handlers-workflow-diff.ts:153-190](), [src/utils/mcp-input-normalizer.ts:1-14]()

### Atomic vs Best-Effort Modes

The engine supports two execution modes:

*   **Atomic Mode (default)**: All operations must succeed or none are applied. The first validation error terminates processing. [src/services/workflow-diff-engine.ts:223-238]()
*   **Best-Effort Mode** (`continueOnError: true`): Applies valid operations and tracks failures. Returns `applied` and `failed` operation indices. [src/services/workflow-diff-engine.ts:192-221]()

## Node Operations

### Add Node Operation
Adds a new node with validation for name collisions and type format.
*   **Validation**: Node name must not exist. Node type must include package prefix (e.g., `n8n-nodes-base.`). [src/services/workflow-diff-engine.ts:593-618]()
*   **Sanitization**: All added nodes pass through `sanitizeNode` to fix common structural issues. [src/services/workflow-diff-engine.ts:159-160]()

### Update Node Operation
Updates node properties using dot notation paths (e.g., `parameters.url`).
*   **Rename Tracking**: If the `name` property is changed, the engine adds the old and new names to `renameMap`. [src/services/workflow-diff-engine.ts:658-664]()
*   **Property Removal**: Setting a path to `undefined` removes the key. [src/services/workflow-diff-engine.ts:1107-1109]()

### Patch Node Field Operation
Surgically edits string fields using find/replace patches.
*   **Safety Limits**: Max 50 patches per operation, 500 chars for regex, 512KB max field size. [src/services/workflow-diff-engine.ts:44-48]()
*   **ReDoS Protection**: `isUnsafeRegex` detects nested quantifiers and overlapping alternations to prevent catastrophic backtracking. [src/services/workflow-diff-engine.ts:57-80]()

## Connection Operations

### Array Index Preservation (Bug Fix #272)
n8n connections use nested arrays where intermediate empty arrays are semantically significant (e.g., in Switch nodes). The engine implements logic to only remove **trailing** empty arrays, preserving indices for operations like `case=2`.

**Sources**: [src/services/workflow-diff-engine.ts:810-828](), [tests/unit/services/workflow-diff-engine.test.ts:815-820]()

### Smart Parameters
Smart parameters provide semantic alternatives to technical `sourceIndex` values:
*   **IF Nodes**: `branch='true'` (index 0), `branch='false'` (index 1). [src/services/workflow-diff-engine.ts:699-715]()
*   **Switch Nodes**: `case=N` maps to index `N`. [src/services/workflow-diff-engine.ts:717-724]()

## Input Normalization (Issue #814)

Some HTTP MCP clients mangle JSON payloads (e.g., converting `[x, y]` to `{"0": x, "1": y}`). The `mcp-input-normalizer.ts` utility repairs these structures before the diff engine processes them.

| Mangled Input | Repaired Output |
|---------------|-----------------|
| `{"0": 100, "1": 200}` | `[100, 200]` |
| `typeVersion: "3"` | `typeVersion: 3` |
| `parameters: "{}"` | `parameters: {}` |

**Sources**: [src/utils/mcp-input-normalizer.ts:1-14](), [src/mcp/handlers-workflow-diff.ts:70-80]()

## Key Functions and Classes

| Entity | Location | Role |
|--------|----------|------|
| `WorkflowDiffEngine` | `src/services/workflow-diff-engine.ts` | Core engine class for applying diffs. |
| `applyDiff` | `src/services/workflow-diff-engine.ts:172` | Main entry point for workflow mutation. |
| `handleUpdatePartialWorkflow` | `src/mcp/handlers-workflow-diff.ts:127` | MCP handler that wraps the engine with API calls and backups. |
| `buildExecutionEntries` | `src/services/workflow-diff-engine.ts:127` | Reorders operations to handle dependency hoisting. |
| `isUnsafeRegex` | `src/services/workflow-diff-engine.ts:57` | Security utility to prevent ReDoS in field patching. |

**Sources**: [src/services/workflow-diff-engine.ts:1-154](), [src/mcp/handlers-workflow-diff.ts:127]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/http-server-single-session.d.ts.map](dist/http-server-single-session.d.ts.map)
- [dist/http-server-single-session.js](dist/http-server-single-session.js)
- [dist/http-server-single-session.js.map](dist/http-server-single-session.js.map)
- [src/http-server-single-session.ts](src/http-server-single-session.ts)
- [src/types/session-state.ts](src/types/session-state.ts)
- [tests/unit/MULTI_TENANT_TEST_COVERAGE.md](tests/unit/MULTI_TENANT_TEST_COVERAGE.md)
- [tests/unit/http-server-n8n-mode.test.ts](tests/unit/http-server-n8n-mode.test.ts)
- [tests/unit/http-server-session-management.test.ts](tests/unit/http-server-session-management.test.ts)
- [tests/unit/http-server/multi-tenant-support.test.ts](tests/unit/http-server/multi-tenant-support.test.ts)
- [tests/unit/http-server/session-persistence.test.ts](tests/unit/http-server/session-persistence.test.ts)
- [tests/unit/mcp-engine/session-persistence.test.ts](tests/unit/mcp-engine/session-persistence.test.ts)
- [tests/unit/mcp/multi-tenant-tool-listing.test.ts.disabled](tests/unit/mcp/multi-tenant-tool-listing.test.ts.disabled)
- [tests/unit/multi-tenant-integration.test.ts](tests/unit/multi-tenant-integration.test.ts)
- [tests/unit/types/instance-context-multi-tenant.test.ts](tests/unit/types/instance-context-multi-tenant.test.ts)

</details>



This document covers the HTTP server implementation and session management subsystems in n8n-mcp. It details the `SingleSessionHTTPServer` class, session lifecycle management, multi-tenant architecture, and the session persistence API for zero-downtime deployments.

For information about the MCP server core, see [MCP Server Core](). For transport-level details and protocol negotiation, see [Transport Layer]().

## Overview

The HTTP server enables remote access to n8n-mcp through RESTful endpoints and MCP-over-HTTP communication. Unlike stdio mode, HTTP mode allows:

- Remote deployment on cloud platforms (Railway, VPS, containers).
- Multiple concurrent client connections managed via session IDs.
- Multi-tenant support with per-session n8n credentials.
- Zero-downtime deployments via session persistence APIs.

The system uses a **Hybrid Single-Session Architecture** implemented in `SingleSessionHTTPServer`. While the class name suggests a single session, it actually manages multiple concurrent sessions (up to `MAX_SESSIONS`) to maintain protocol compliance while simplifying the "single-player" use case common in AI assistants.

Sources: [src/http-server-single-session.ts:3-10](), [src/mcp-engine.ts:4-7]()

## Architecture Components

### Component Map

```mermaid
graph TB
    subgraph "Entry_Points"
        Engine["N8NMCPEngine<br/>class"]
        ExpressApp["Express App<br/>(Internal or External)"]
    end
    
    subgraph "HTTP_Server_Layer"
        SingleSession["SingleSessionHTTPServer<br/>class"]
    end
    
    subgraph "Transport_Management"
        TransportMap["transports: {[sessionId]: transport}<br/>Map"]
        ServerMap["servers: {[sessionId]: server}<br/>Map"]
        SessionMeta["sessionMetadata: {[sessionId]: metadata}<br/>Map"]
        SessionCtx["sessionContexts: {[sessionId]: context}<br/>Map"]
    end
    
    subgraph "MCP_SDK_Transports"
        StreamableHTTP["StreamableHTTPServerTransport<br/>@modelcontextprotocol/sdk"]
        SSE["SSEServerTransport<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph "Session_State_Entities"
        SessionState["SessionState<br/>interface"]
        InstanceCtx["InstanceContext<br/>interface"]
    end
    
    Engine -->|instantiates| SingleSession
    ExpressApp -->|handleRequest| SingleSession
    
    SingleSession --> TransportMap
    SingleSession --> ServerMap
    SingleSession --> SessionMeta
    SingleSession --> SessionCtx
    
    TransportMap --> StreamableHTTP
    TransportMap --> SSE
    
    SingleSession -.->|exports/restores| SessionState
    SessionState --> InstanceCtx
```

Sources: [src/http-server-single-session.ts:99-112](), [src/mcp-engine.ts:33-40](), [src/types/session-state.ts:28-92]()

### Key Classes and Data Structures

| Class/Type | Location | Purpose |
|------------|----------|---------|
| `SingleSessionHTTPServer` | [src/http-server-single-session.ts:99]() | Main server managing session maps and lifecycle. |
| `N8NMCPEngine` | [src/mcp-engine.ts:33]() | Clean interface for service integration (wraps the server). |
| `InstanceContext` | [src/types/instance-context.ts]() | n8n credentials (`n8nApiUrl`, `n8nApiKey`) per tenant. |
| `SessionState` | [src/types/session-state.ts:28]() | Serializable state for persistence across restarts. |
| `MultiTenantHeaders` | [src/http-server-single-session.ts:40]() | Type-safe interface for `x-n8n-url`, `x-n8n-key`, etc. |

Sources: [src/http-server-single-session.ts:40-45](), [src/mcp-engine.ts:33-35](), [src/types/session-state.ts:28-33]()

## SingleSessionHTTPServer Class

The `SingleSessionHTTPServer` class is the central coordinator for HTTP-based MCP communication. It maintains state across multiple parallel maps keyed by a unique `sessionId`.

### Core Properties and State Maps

The server tracks session state using four primary dictionaries, initialized as null-prototype objects to prevent prototype pollution attacks [src/http-server-single-session.ts:102-108]():

1.  **`transports`**: Stores `StreamableHTTPServerTransport` or `SSEServerTransport` instances [src/http-server-single-session.ts:108]().
2.  **`servers`**: Stores `N8NDocumentationMCPServer` instances mapped to sessions [src/http-server-single-session.ts:109]().
3.  **`sessionMetadata`**: Tracks `lastAccess` and `createdAt` for expiration logic [src/http-server-single-session.ts:110]().
4.  **`sessionContexts`**: Stores the `InstanceContext` (n8n credentials) for each session [src/http-server-single-session.ts:111]().

### Request Flow for MCP Endpoint

```mermaid
sequenceDiagram
    participant Client
    participant Express as "Express / N8NMCPEngine"
    participant SSS as "SingleSessionHTTPServer"
    participant SDK as "StreamableHTTPServerTransport"
    participant MCP as "N8NDocumentationMCPServer"
    
    Client->>Express: POST /mcp (method: initialize)
    Express->>SSS: handleRequest(req, res, context)
    
    alt "New Session Required"
        SSS->>SSS: "Check MAX_SESSIONS (Default 100)"
        SSS->>SSS: "Generate sessionId (UUID or Instance-hashed)"
        SSS->>MCP: "new N8NDocumentationMCPServer(context)"
        SSS->>SDK: "new StreamableHTTPServerTransport(options)"
        SSS->>MCP: "connect(transport)"
        SSS->>SSS: "Store in transports, servers, metadata, contexts"
    else "Existing Session"
        SSS->>SSS: "Lookup transport by sessionId"
        SSS->>SSS: "updateSessionAccess(sessionId)"
    end
    
    SSS->>SDK: handleRequest(req, res, body)
    SDK->>MCP: "Execute Tool/Request"
    MCP-->>SDK: "Result"
    SDK-->>Client: "JSON-RPC Response"
```

Sources: [src/http-server-single-session.ts:446-470](), [src/http-server-single-session.ts:496-542](), [src/http-server-single-session.ts:566-570]()

## Session Lifecycle Management

### Session Creation and Limits

Sessions are created lazily upon receiving an `initialize` request [src/http-server-single-session.ts:446-455](). The server enforces a maximum session count defined by `MAX_SESSIONS` (default 100) to prevent resource exhaustion [src/http-server-single-session.ts:48]().

If `ENABLE_MULTI_TENANT` is active, the `sessionId` is generated using a hash of the instance configuration to ensure stable session mapping for specific tenants [src/http-server-single-session.ts:505-518]().

### Expiration and Cleanup

The server runs a periodic cleanup task every 5 minutes (`SESSION_CLEANUP_INTERVAL`) [src/http-server-single-session.ts:49]().

1.  **Detection**: Iterates through `sessionMetadata` to find sessions where `now - lastAccess > sessionTimeout` [src/http-server-single-session.ts:158-168]().
2.  **Removal**: Calls `removeSession(sessionId, reason)` [src/http-server-single-session.ts:180-182]().
3.  **Orphan Cleanup**: Checks for `sessionContexts` that no longer have corresponding metadata [src/http-server-single-session.ts:171-177]().

The `removeSession` method is carefully ordered to prevent recursive calls from the SDK's `onclose` handler by deleting map references **before** calling `.close()` on the transport [src/http-server-single-session.ts:187-200]().

Sources: [src/http-server-single-session.ts:139-153](), [src/http-server-single-session.ts:158-183](), [src/http-server-single-session.ts:187-215]()

## Multi-Tenant Strategies

The server supports two primary strategies for handling multiple n8n instances:

### 1. Instance Strategy (Isolated)
Configured via `MULTI_TENANT_SESSION_STRATEGY=instance`. Each n8n instance gets a unique, isolated session. The `sessionId` is derived from the `instanceId` and a hash of the credentials [src/http-server-single-session.ts:505-518]().

### 2. Shared Strategy (Context Switching)
Multiple tenants share a session, but the server switches the `InstanceContext` dynamically per request [src/http-server-single-session.ts:588-599](). This uses a `contextSwitchLocks` mechanism to prevent race conditions during the switch [src/http-server-single-session.ts:295-305]().

Sources: [src/http-server-single-session.ts:112](), [src/http-server-single-session.ts:295-340](), [src/http-server-single-session.ts:505-518]()

## Session Persistence API

To support zero-downtime deployments and container restarts, the server provides an API to export and restore active sessions.

### Exporting State
The `exportSessionState()` method filters all active sessions and returns an array of `SessionState` objects [src/http-server-single-session.ts:1444-1455]().
- **Filtering**: It skips expired sessions and sessions without valid n8n credentials [src/http-server-single-session.ts:1465-1482]().
- **Security**: The exported data contains plaintext n8n API keys. Downstream applications **must** encrypt this data before persisting it [src/types/session-state.ts:58-60]().

### Restoring State
The `restoreSessionState(sessions)` method re-populates the internal metadata and context maps [src/http-server-single-session.ts:1510-1520]().
- **Lazy Reconnection**: Transports and `N8NDocumentationMCPServer` instances are **not** recreated immediately. They are initialized on the first request received for that `sessionId` [src/http-server-single-session.ts:1524-1525]().

Sources: [src/http-server-single-session.ts:1444-1508](), [src/http-server-single-session.ts:1510-1584](), [src/types/session-state.ts:10-27]()

## N8NMCPEngine Integration

The `N8NMCPEngine` class acts as a high-level wrapper around `SingleSessionHTTPServer`, making it easy to integrate session management into larger Express-based services.

```mermaid
graph LR
    subgraph "External_Service"
        Auth["Auth Middleware"]
        TenantDB["Tenant DB"]
    end

    subgraph "N8NMCPEngine_class"
        ProcessReq["processRequest(req, res, context)"]
        ExportS["exportSessionState()"]
        RestoreS["restoreSessionState(states)"]
    end

    subgraph "SingleSessionHTTPServer_class"
        Handle["handleRequest()"]
        Maps["Session Maps"]
    end

    Auth --> ProcessReq
    TenantDB -->|Fetch Credentials| ProcessReq
    ProcessReq --> Handle
    Handle --> Maps
    ExportS --> Handle
    RestoreS --> Handle
```

Key Engine Methods:
- `processRequest`: Handles an incoming MCP request with an optional `InstanceContext` [src/mcp-engine.ts:69-80]().
- `exportSessionState` / `restoreSessionState`: Delegates persistence operations to the underlying server [src/mcp-engine.ts:143-172]().
- `healthCheck`: Provides session metrics including `sessionActive` count and memory usage [src/mcp-engine.ts:91-117]().

Sources: [src/mcp-engine.ts:33-46](), [src/mcp-engine.ts:69-80](), [src/mcp-engine.ts:143-172]()

---

# Page: N8n API Client

# N8n API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/services/n8n-api-client.d.ts](dist/services/n8n-api-client.d.ts)
- [dist/services/n8n-api-client.d.ts.map](dist/services/n8n-api-client.d.ts.map)
- [dist/services/n8n-api-client.js](dist/services/n8n-api-client.js)
- [dist/services/n8n-api-client.js.map](dist/services/n8n-api-client.js.map)
- [dist/utils/ssrf-protection.d.ts](dist/utils/ssrf-protection.d.ts)
- [dist/utils/ssrf-protection.d.ts.map](dist/utils/ssrf-protection.d.ts.map)
- [dist/utils/ssrf-protection.js](dist/utils/ssrf-protection.js)
- [dist/utils/ssrf-protection.js.map](dist/utils/ssrf-protection.js.map)
- [src/services/n8n-api-client.ts](src/services/n8n-api-client.ts)
- [src/types/n8n-api.ts](src/types/n8n-api.ts)
- [src/utils/ssrf-protection.ts](src/utils/ssrf-protection.ts)
- [tests/unit/services/n8n-api-client.test.ts](tests/unit/services/n8n-api-client.test.ts)
- [tests/unit/utils/ssrf-protection.test.ts](tests/unit/utils/ssrf-protection.test.ts)

</details>



The N8n API Client subsystem provides HTTP communication with n8n instances through the n8n Public REST API. It handles authentication, request/response transformation, version-aware settings filtering, error normalization, and instance-level caching for multi-tenant deployments.

For information about API types and response structures, see [MCP Tools Reference](#4). For validation of workflow structures before API submission, see [Validation Framework](#5.5). For multi-tenant credential isolation, see [Session Management](#5.7).

---

## Client Architecture

The `N8nApiClient` class [src/services/n8n-api-client.ts:52-822]() wraps axios with n8n-specific request preprocessing, response cleaning, and automatic version detection. Each instance maintains a single HTTP client with configured authentication and base URL.

### Core Components

```mermaid
graph TB
    subgraph "N8nApiClient Class"
        Client["N8nApiClient<br/>(axios wrapper)"]
        Config["N8nApiClientConfig<br/>baseUrl, apiKey, timeout"]
        VersionCache["versionInfo: N8nVersionInfo | null<br/>versionPromise: Promise"]
        AxiosClient["client: AxiosInstance<br/>(axios)"]
    end
    
    subgraph "Request Pipeline"
        Interceptor["Request Interceptor<br/>logging + transport pinning"]
        RequestMethod["API Method<br/>(createWorkflow, etc)"]
        Cleaner["cleanWorkflowForCreate/Update<br/>(n8n-validation)"]
        VersionFilter["cleanSettingsForVersion<br/>(n8n-version)"]
    end
    
    subgraph "Response Pipeline"
        ResponseInt["Response Interceptor<br/>error handling"]
        ErrorHandler["handleN8nApiError<br/>(n8n-errors)"]
        ErrorLogger["logN8nError<br/>structured logging"]
    end
    
    subgraph "Security & Versioning"
        GetPinned["getPinnedAgents()<br/>SSRF protection"]
        GetVersion["getVersion()<br/>lazy fetch + cache"]
        FetchVersion["fetchN8nVersion<br/>/rest/settings"]
    end
    
    Config --> Client
    Client --> AxiosClient
    Client --> VersionCache
    
    RequestMethod --> Cleaner
    Cleaner --> VersionFilter
    VersionFilter --> GetVersion
    GetVersion --> FetchVersion
    
    AxiosClient --> Interceptor
    Interceptor --> GetPinned
    Interceptor --> RequestMethod
    
    AxiosClient --> ResponseInt
    ResponseInt --> ErrorHandler
    ErrorHandler --> ErrorLogger
```

**Sources:** [src/services/n8n-api-client.ts:52-134](), [src/services/n8n-version.ts:34-42](), [src/utils/n8n-errors.ts:35-35]()

---

## Instance Management and Security

The system supports both singleton mode (single n8n instance from environment variables) and multi-tenant mode. A critical feature of the client is its defense-in-depth security model.

### SSRF Protection and Transport Pinning
To prevent Server-Side Request Forgery (SSRF) and DNS rebinding attacks (GHSA-cmrh-wvq6-wm9r), the client implements transport pinning.

*   **URL Normalization**: The constructor normalizes the `baseUrl`, stripping hashes and credentials [src/services/n8n-api-client.ts:67-79]().
*   **IP Pinning**: `getPinnedAgents()` resolves the `baseUrl` once via `SSRFProtection.validateWebhookUrl` and creates HTTP/HTTPS agents pinned to that specific IP [src/services/n8n-api-client.ts:143-162]().
*   **Redirect Prevention**: The client is configured with `maxRedirects: 0` to prevent cross-host hops [src/services/n8n-api-client.ts:97-97]().
*   **Sensitive Data Redaction**: The request interceptor automatically redacts request bodies for non-GET credential endpoints to prevent secret leakage in logs [src/services/n8n-api-client.ts:108-113]().

**Sources:** [src/services/n8n-api-client.ts:67-113](), [src/utils/ssrf-protection.ts:69-104]()

---

## Version Detection and Compatibility

The client automatically detects n8n instance versions and filters workflow settings to prevent "additional properties" API errors on older n8n versions.

### Version-Aware Request Flow

```mermaid
sequenceDiagram
    participant Handler as Handler<br/>(updateWorkflow)
    participant Client as N8nApiClient
    participant Version as n8n-version
    participant Cache as versionCache
    participant N8N as n8n /rest/settings<br/>(unauthenticated)
    participant API as n8n /api/v1/workflows<br/>(authenticated)
    
    Handler->>Client: updateWorkflow(id, data)
    Note over Client: Step 1: Basic cleaning
    Client->>Client: cleanWorkflowForUpdate()<br/>remove read-only fields
    
    Note over Client: Step 2: Version detection
    Client->>Client: getVersion()
    Client->>Cache: getCachedVersion(baseUrl)
    alt Cache Hit
        Cache-->>Client: N8nVersionInfo
    else Cache Miss
        Client->>Client: getPinnedAgents()
        Client->>N8N: GET /rest/settings
        N8N-->>Client: {data: {n8nVersion: "1.119.0"}}
        Client->>Version: fetchN8nVersion(baseUrl, agents)
        Version-->>Client: {major:1, minor:119, patch:0}
    end
    
    Note over Client: Step 3: Settings filtering
    Client->>Version: cleanSettingsForVersion(settings, version)
    Version-->>Client: Filtered settings
    
    Note over Client: Step 4: API request
    Client->>API: PUT /workflows/{id}<br/>(with filtered settings)
    API-->>Client: Updated workflow
    Client-->>Handler: Workflow
```

**Sources:** [src/services/n8n-api-client.ts:168-199](), [src/services/n8n-api-client.ts:241-285](), [src/services/n8n-version.ts:34-42]()

### Supported Settings by Version

| Version Threshold | New Supported Properties |
|-------------------|--------------------------|
| **All Versions** | `saveExecutionProgress`, `saveManualExecutions`, `saveDataErrorExecution`, `saveDataSuccessExecution`, `executionTimeout`, `errorWorkflow`, `timezone` |
| **n8n 1.37.0+** | `executionOrder` |
| **n8n 1.119.0+** | `callerPolicy`, `callerIds`, `timeSavedPerExecution`, `availableInMCP` |

**Sources:** [src/services/n8n-version.ts:34-58](), [src/services/n8n-api-client.ts:251-263]()

---

## Error Handling

The client provides three-tier error handling: axios error interception, user-friendly error transformation, and structured logging.

### Error Processing Pipeline

```mermaid
graph TB
    subgraph "Error Sources"
        AxiosErr["Axios Error<br/>(network, timeout)"]
        ApiErr["n8n API Error<br/>(400, 404, 500)"]
    end
    
    subgraph "Error Handler"
        HandleError["handleN8nApiError<br/>(n8n-errors)"]
        Classify["Error Classification<br/>by status code"]
    end
    
    subgraph "Error Types"
        N8nApiError["N8nApiError<br/>code, details, httpStatus"]
        N8nNotFound["N8nNotFoundError<br/>extends N8nApiError"]
        N8nAuthErr["N8nAuthenticationError"]
    end
    
    AxiosErr --> HandleError
    ApiErr --> HandleError
    
    HandleError --> Classify
    Classify --> N8nApiError
    Classify --> N8nNotFound
    Classify --> N8nAuthErr
```

**Sources:** [src/utils/n8n-errors.ts:35-35](), [src/services/n8n-api-client.ts:128-132](), [tests/unit/services/n8n-api-client.test.ts:5-12]()

### Error Code Mapping

| HTTP Status | Error Class | Internal Code |
|-------------|-------------|---------------|
| **401** | `N8nAuthenticationError` | `AUTHENTICATION_ERROR` |
| **404** | `N8nNotFoundError` | `NOT_FOUND` |
| **400** | `N8nValidationError` | `VALIDATION_ERROR` |
| **429** | `N8nRateLimitError` | `RATE_LIMIT_ERROR` |
| **500+** | `N8nServerError` | `SERVER_ERROR` |

**Sources:** [tests/unit/services/n8n-api-client.test.ts:5-12](), [src/services/n8n-api-client.ts:128-132]()

---

## API Method Categories

The `N8nApiClient` provides methods organized by resource type. All methods return typed responses and throw `N8nApiError` on failure.

### Workflow Operations

```typescript
// Create (POST /workflows)
async createWorkflow(workflow: Partial<Workflow>): Promise<Workflow>

// Read (GET /workflows/{id})
async getWorkflow(id: string): Promise<Workflow>

// Update (PUT /workflows/{id})
async updateWorkflow(id: string, workflow: Partial<Workflow>): Promise<Workflow>

// Delete (DELETE /workflows/{id})
async deleteWorkflow(id: string): Promise<Workflow>
```

**Sources:** [src/services/n8n-api-client.ts:222-315]()

### Execution Operations

```typescript
// Get execution (GET /executions/{id})
async getExecution(id: string, includeData?: boolean): Promise<Execution>

// List executions (GET /executions)
async listExecutions(params?: ExecutionListParams): Promise<ExecutionListResponse>

// Delete execution (DELETE /executions/{id})
async deleteExecution(id: string): Promise<void>
```

**Sources:** [src/services/n8n-api-client.ts:348-388]()

### Data Table Operations

The client includes full support for the n8n Data Table API.

| Action | Method | Purpose |
|--------|--------|---------|
| **createDataTable** | `createDataTable` | `POST /data-tables` |
| **listDataTables** | `listDataTables` | `GET /data-tables` |
| **insertDataTableRows** | `insertDataTableRows` | `POST /data-tables/{id}/rows` |
| **upsertDataTableRow** | `upsertDataTableRow` | `PATCH /data-tables/{id}/rows/upsert` |

**Sources:** [src/services/n8n-api-client.ts:705-773]()

---

# Page: Community Node System

# Community Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/secret-scan.yml](.github/workflows/secret-scan.yml)
- [.gitignore](.gitignore)
- [.husky/pre-commit](.husky/pre-commit)
- [.secretlintignore](.secretlintignore)
- [.secretlintrc.json](.secretlintrc.json)
- [MEMORY_N8N_UPDATE.md](MEMORY_N8N_UPDATE.md)
- [N8N_HTTP_STREAMABLE_SETUP.md](N8N_HTTP_STREAMABLE_SETUP.md)
- [src/community/community-node-fetcher.ts](src/community/community-node-fetcher.ts)
- [src/community/community-node-service.ts](src/community/community-node-service.ts)
- [src/community/documentation-generator.ts](src/community/documentation-generator.ts)
- [src/community/index.ts](src/community/index.ts)
- [src/scripts/generate-community-docs.ts](src/scripts/generate-community-docs.ts)
- [src/scripts/rebuild.ts](src/scripts/rebuild.ts)
- [tests/integration/ci/database-population.test.ts](tests/integration/ci/database-population.test.ts)
- [tests/integration/database/node-fts5-search.test.ts](tests/integration/database/node-fts5-search.test.ts)
- [tests/unit/community/community-node-service.test.ts](tests/unit/community/community-node-service.test.ts)
- [tests/unit/database/node-repository-core.test.ts](tests/unit/database/node-repository-core.test.ts)
- [tests/unit/database/node-repository-outputs.test.ts](tests/unit/database/node-repository-outputs.test.ts)

</details>



## Purpose and Scope

The Community Node System integrates third-party n8n extensions into the n8n-mcp ecosystem. It manages a lifecycle that includes discovering verified packages via n8n's Strapi API, extracting metadata from the npm registry, and utilizing a local LLM pipeline to generate structured documentation for AI assistants. As of the current version, the system tracks 547 verified nodes from 301 packages, achieving high documentation coverage through automated processing [MEMORY_N8N_UPDATE.md:72-73]().

---

## System Architecture

The system operates through a series of specialized services and fetchers that bridge the gap between external package registries and the internal SQLite knowledge base.

### Data Flow Overview

```mermaid
graph TB
    subgraph "Discovery & Sync"
        Strapi["n8n Strapi API<br/>(Verified Nodes)"]
        NPM["npm Registry API<br/>(Popular Packages)"]
        Service["CommunityNodeService"]
    end
    
    subgraph "Documentation Pipeline"
        Fetcher["CommunityNodeFetcher"]
        Gen["DocumentationGenerator"]
        Batch["DocumentationBatchProcessor"]
        LLM["Local LLM<br/>(OpenAI-compatible)"]
    end
    
    subgraph "Persistence"
        Repo["NodeRepository"]
        DB[("nodes.db")]
        FTS["nodes_fts<br/>(FTS5 Index)"]
    end

    Strapi --> Service
    NPM --> Service
    Service --> Repo
    Repo --> DB
    
    DB --> Batch
    Batch --> Fetcher
    Fetcher --> NPM
    Batch --> Gen
    Gen --> LLM
    Gen --> DB
    DB --> FTS
```
**Sources**: [src/community/community-node-service.ts:49-56](), [src/community/documentation-generator.ts:78-101](), [src/community/documentation-batch-processor.ts:24-26]()

---

## Community Node Discovery and Sync

The `CommunityNodeService` manages the synchronization of community nodes from two primary sources: n8n's internal Strapi API (for verified nodes) and the public npm registry (for popular unverified nodes) [src/community/community-node-service.ts:49-56]().

### Sync Mechanisms
- **Verified Nodes**: Fetched from Strapi. These include full `nodeDescription` schemas, allowing immediate integration without manual tarball parsing [src/community/community-node-service.ts:46-48]().
- **NPM Nodes**: Discovered via keyword searches (e.g., `n8n-community-node-package`). The system stores basic metadata and marks them for future deep parsing [src/community/community-node-service.ts:165-173]().

### Key Functions
| Function | Role |
|----------|------|
| `syncCommunityNodes` | Orchestrates both Strapi and npm sync operations [src/community/community-node-service.ts:61-100](). |
| `syncVerifiedNodes` | Converts Strapi attributes into `ParsedNode` objects for the repository [src/community/community-node-service.ts:106-158](). |
| `syncNpmNodes` | Retrieves package metadata (downloads, version, repository) from npm [src/community/community-node-service.ts:165-219](). |

**Sources**: [src/community/community-node-service.ts:49-219]()

---

## AI Documentation Generation Pipeline

Because community node READMEs vary significantly in quality and structure, the system uses an AI pipeline to normalize this information into a format usable by LLM-based agents.

### The Documentation Generator
The `DocumentationGenerator` class interfaces with a local LLM (defaulting to `qwen3-4b-thinking-2507`) via an OpenAI-compatible API [src/community/documentation-generator.ts:67-72](). It uses a system prompt to extract specific fields from raw README text [src/community/documentation-generator.ts:214-222]().

### Structured Output Schema
The pipeline enforces a strict Zod schema to ensure the MCP tools receive predictable data:
```typescript
export const DocumentationSummarySchema = z.object({
  purpose: z.string().describe('What this node does in 1-2 sentences'),
  capabilities: z.array(z.string()).max(10).describe('Key features and operations'),
  authentication: z.string().describe('How to authenticate (API key, OAuth, None, etc.)'),
  commonUseCases: z.array(z.string()).max(5).describe('Practical use case examples'),
  limitations: z.array(z.string()).max(5).describe('Known limitations or caveats'),
  relatedNodes: z.array(z.string()).max(5).describe('Related n8n nodes if mentioned'),
});
```
**Sources**: [src/community/documentation-generator.ts:15-22]()

### Batch Processing and Incremental Updates
To handle hundreds of nodes efficiently, the `DocumentationBatchProcessor` manages concurrency and state.
- **Incremental Mode**: Skips nodes that already have a generated summary or README [src/scripts/generate-community-docs.ts:41-47]().
- **Concurrency Control**: Defaults to 5 parallel npm requests and 3 parallel LLM requests to prevent overloading local servers [src/scripts/generate-community-docs.ts:79-80]().

---

## Database Integration

Community nodes are stored in the same `nodes` table as core nodes but are distinguished by the `is_community` flag [MEMORY_N8N_UPDATE.md:26]().

### Schema and Persistence
The `NodeRepository` handles the persistence of community-specific fields including npm metadata and AI-generated summaries [src/database/node-repository.ts:125-135]().

| Field | Purpose |
|-------|---------|
| `is_community` | Boolean flag (1 for community nodes) |
| `npm_package_name` | Name of the package on npm |
| `npm_readme` | Raw README content fetched from npm |
| `ai_documentation_summary` | JSON-serialized structured summary |
| `ai_summary_generated_at` | Timestamp of the last AI generation |

**Sources**: [src/database/node-repository.ts:125-135](), [src/database/node-repository.ts:191-201]()

### Full-Text Search (FTS5)
The system ensures consistency between the `nodes` table and the `nodes_fts` index. During a rebuild or sync, an explicit FTS5 rebuild is triggered to re-index all rows, including community documentation [src/scripts/rebuild.ts:132-134]().

---

## Maintenance and CLI Tools

The system provides several scripts for maintaining the community node database.

### Command Reference
| Command | Script / Implementation | Description |
|---------|-------------------------|-------------|
| `npm run fetch:community` | `community-node-service.ts` | Syncs verified nodes and npm metadata [MEMORY_N8N_UPDATE.md:35](). |
| `npm run generate:docs` | `generate-community-docs.ts` | Runs the full AI documentation pipeline [src/scripts/generate-community-docs.ts:90](). |
| `npm run generate:docs:incremental` | `generate-community-docs.ts` | Processes only nodes missing summaries [MEMORY_N8N_UPDATE.md:11](). |

### Incremental Preservation Logic
A critical feature of the maintenance cycle is the preservation of AI summaries during n8n core updates. Because `npm run update:n8n` rebuilds the base node database, community nodes must be backed up and restored to avoid losing expensive LLM-generated content [MEMORY_N8N_UPDATE.md:7-12]().

```bash
# 4. Back up community nodes BEFORE update
sqlite3 data/nodes.db ".mode insert nodes" "SELECT * FROM nodes WHERE is_community = 1;" > /tmp/n8n_community_backup.sql

# 6. Restore community nodes after rebuild
sqlite3 data/nodes.db < /tmp/n8n_community_backup.sql
```
**Sources**: [MEMORY_N8N_UPDATE.md:25-32]()

---

## Technical Mapping: Natural Language to Code

This diagram maps system concepts to the specific classes and files that implement them.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Discovery["Node Discovery"]
        Extraction["Metadata Extraction"]
        AIDocs["AI Summaries"]
        Storage["Persistence"]
    end

    subgraph "Code Entity Space"
        Service["CommunityNodeService<br/>(community-node-service.ts)"]
        Fetcher["CommunityNodeFetcher<br/>(community-node-fetcher.ts)"]
        Gen["DocumentationGenerator<br/>(documentation-generator.ts)"]
        Repo["NodeRepository<br/>(node-repository.ts)"]
        Script["generate-community-docs.ts"]
    end

    Discovery --> Service
    Discovery --> Fetcher
    Extraction --> Fetcher
    AIDocs --> Gen
    AIDocs --> Script
    Storage --> Repo
```
**Sources**: [src/community/community-node-service.ts:50](), [src/community/documentation-generator.ts:78](), [src/database/node-repository.ts:2]()

---

## Implementation Details: LLM Prompting

The system builds prompts by truncating README content to 6000 characters to fit context windows (8K minimum recommended) while providing the node's display name and package context [src/community/documentation-generator.ts:193-208]().

```typescript
// Inside DocumentationGenerator.buildPrompt
private buildPrompt(input: DocumentationInput): string {
  const truncatedReadme = this.truncateReadme(input.readme, 6000);

  return `
Node Information:
- Name: ${input.displayName}
- Type: ${input.nodeType}
- Package: ${input.npmPackageName || 'unknown'}
- Description: ${input.description || 'No description provided'}

README Content:
${truncatedReadme}

Based on the README and node information above, generate a structured documentation summary.
`.trim();
}
```
**Sources**: [src/community/documentation-generator.ts:193-208]()

---

# Page: Template Management System

# Template Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/process-batch-metadata.ts](scripts/process-batch-metadata.ts)
- [src/database/node-repository.ts](src/database/node-repository.ts)
- [src/database/schema.sql](src/database/schema.sql)
- [src/mcp/tool-docs/templates/index.ts](src/mcp/tool-docs/templates/index.ts)
- [src/scripts/fetch-templates-robust.ts](src/scripts/fetch-templates-robust.ts)
- [src/scripts/fetch-templates.ts](src/scripts/fetch-templates.ts)
- [src/services/workflow-versioning-service.ts](src/services/workflow-versioning-service.ts)
- [src/templates/batch-processor.ts](src/templates/batch-processor.ts)
- [src/templates/metadata-generator.ts](src/templates/metadata-generator.ts)
- [src/templates/template-fetcher.ts](src/templates/template-fetcher.ts)
- [src/templates/template-repository.ts](src/templates/template-repository.ts)
- [src/templates/template-service.ts](src/templates/template-service.ts)
- [tests/integration/database/connection-management.test.ts](tests/integration/database/connection-management.test.ts)
- [tests/integration/database/fts5-search.test.ts](tests/integration/database/fts5-search.test.ts)
- [tests/integration/database/node-repository.test.ts](tests/integration/database/node-repository.test.ts)
- [tests/integration/database/template-repository.test.ts](tests/integration/database/template-repository.test.ts)
- [tests/integration/database/test-utils.ts](tests/integration/database/test-utils.ts)
- [tests/integration/database/transactions.test.ts](tests/integration/database/transactions.test.ts)
- [tests/integration/templates/metadata-operations.test.ts](tests/integration/templates/metadata-operations.test.ts)
- [tests/unit/services/template-service.test.ts](tests/unit/services/template-service.test.ts)
- [tests/unit/templates/batch-processor.test.ts](tests/unit/templates/batch-processor.test.ts)
- [tests/unit/templates/metadata-generator.test.ts](tests/unit/templates/metadata-generator.test.ts)
- [tests/unit/templates/template-repository-metadata.test.ts](tests/unit/templates/template-repository-metadata.test.ts)
- [tests/unit/templates/template-repository-security.test.ts](tests/unit/templates/template-repository-security.test.ts)

</details>



The Template Management System manages the complete lifecycle of n8n workflow templates, from fetching them from n8n.io's public API to storing them locally with compression and AI-generated metadata, and serving them through search and retrieval tools. This system operates primarily at build time to populate a local SQLite database with **2,709+ templates**, which are then queried at runtime through FTS5-indexed searches and metadata filtering.

For information about the MCP tools that expose template functionality to AI agents, see [Template Tools](). For validation of templates, see [Validation Framework]().

## Architecture Overview

The system bridges the gap between the public n8n template library and the local MCP environment through a multi-stage pipeline involving sanitization, compression, and AI-driven metadata enrichment.

```mermaid
graph TB
    subgraph "Build Time (src/scripts/fetch-templates.ts)"
        CLI["fetch-templates CLI"]
        FETCHER["TemplateFetcher<br/>src/templates/template-fetcher.ts"]
        N8N_API["n8n.io API<br/>/api/templates"]
    end
    
    subgraph "Processing Pipeline"
        SANITIZER["TemplateSanitizer<br/>src/utils/template-sanitizer.ts"]
        COMPRESS["zlib.gzipSync()"]
        AI_META["BatchProcessor<br/>src/templates/batch-processor.ts"]
        NODE_EXTRACT["extractNodeConfigs()"]
    end
    
    subgraph "Storage: nodes.db"
        REPO["TemplateRepository<br/>src/templates/template-repository.ts"]
        TEMPLATES_TABLE[("templates table<br/>workflow_json_compressed")]
        FTS5_TABLE[("templates_fts<br/>FTS5 virtual table")]
        CONFIGS_TABLE[("template_node_configs<br/>ranked configs")]
    end
    
    subgraph "Runtime Service Layer"
        SERVICE["TemplateService<br/>src/templates/template-service.ts"]
        MCP["MCP Server Tools"]
    end
    
    CLI --> FETCHER
    FETCHER --> N8N_API
    FETCHER --> SANITIZER
    SANITIZER --> COMPRESS
    COMPRESS --> REPO
    FETCHER --> AI_META
    AI_META --> REPO
    REPO --> TEMPLATES_TABLE
    REPO --> FTS5_TABLE
    SERVICE --> REPO
    MCP --> SERVICE
```

**Sources:** [src/templates/template-repository.ts:29-36](), [src/templates/template-service.ts:61-66](), [src/scripts/fetch-templates.ts:189-225](), [src/database/schema.sql:86-105]()

## Data Ingestion and Processing

### Fetching and Filtering
The `TemplateFetcher` interacts with the n8n.io API. To ensure data quality, templates with **10 or fewer views** are automatically skipped during the save process [src/templates/template-repository.ts:114-117]().

### Sanitization and Security
Before storage, workflows undergo sanitization via `TemplateSanitizer` to remove sensitive information like API tokens [src/templates/template-repository.ts:134-145]().
- **Detection**: Identifies API keys (32+ chars), Bearer tokens, and JWTs.
- **Redaction**: Replaces sensitive strings with `[REDACTED]` while logging warnings that include token previews (first 20 chars) for debugging [src/templates/template-repository.ts:139-144]().

### Storage Optimization
Workflows are stored in a compressed format to minimize the SQLite database footprint.
- **Compression**: Uses `zlib.gzipSync()` followed by Base64 encoding [src/templates/template-repository.ts:148-150]().
- **Efficiency**: Typically achieves significant reduction; the system logs the original vs. compressed size for monitoring [src/templates/template-repository.ts:153-156]().
- **Decompression**: Handled transparently during retrieval using `zlib.gunzipSync()` [src/scripts/fetch-templates.ts:53-54]().

**Sources:** [src/templates/template-repository.ts:112-174](), [src/scripts/fetch-templates.ts:51-84](), [src/templates/template-repository.ts:148-157]()

## Search and Discovery Modes

The `TemplateService` implements four distinct search and discovery modes to assist AI agents in finding relevant workflows.

### 1. Full-Text Search (FTS5)
The `TemplateRepository` initializes an FTS5 virtual table `templates_fts` for high-performance searching of template names and descriptions [src/templates/template-repository.ts:68-71]().

| Feature | Implementation |
| :--- | :--- |
| **Virtual Table** | `templates_fts` using `fts5(name, description, content=templates)` [src/templates/template-repository.ts:68-71]() |
| **Synchronization** | SQLite Triggers (`AFTER INSERT`, `UPDATE`, `DELETE`) keep indices in sync [src/templates/template-repository.ts:74-92]() |
| **Fallback** | Automatically falls back to standard `LIKE` queries if FTS5 is unavailable [src/templates/template-repository.ts:105-106]() |

### 2. Node-Based Discovery
Allows finding templates that utilize specific node types. This uses the `nodes_used` column which stores a JSON array of node types [src/templates/template-repository.ts:16]().
- **Resolution**: Input node types are resolved to all possible template formats (e.g., handling versioned vs. unversioned types) [src/templates/template-repository.ts:181]().
- **Ranking**: Results are ordered by `views DESC` and `created_at DESC` [src/templates/template-repository.ts:193]().

### 3. Metadata Filtering
The system supports complex filtering based on AI-generated metadata stored in `metadata_json` [src/templates/template-repository.ts:25]().

```mermaid
graph LR
    subgraph "Metadata Filters"
        CAT["category (JSON)"]
        CMP["complexity<br/>(simple/medium/complex)"]
        TIME["maxSetupMinutes"]
        SVC["requiredService"]
    end
    
    subgraph "Query Logic (src/templates/template-repository.ts)"
        JSON_EXT["json_extract()"]
        LIKE_OP["LIKE '%' || ? || '%'"]
        PARAM_QUERY["Parameterized Query"]
    end
    
    CAT --> JSON_EXT
    CMP --> JSON_EXT
    TIME --> JSON_EXT
    SVC --> JSON_EXT
    JSON_EXT --> LIKE_OP
    LIKE_OP --> PARAM_QUERY
```

**Sources:** [src/templates/template-repository.ts:646-697](), [src/templates/template-service.ts:222-244](), [tests/unit/templates/template-repository-security.test.ts:116-139]()

### 4. Task-Based Search
A curated search mode for common automation tasks (e.g., `ai_automation`, `webhook_processing`). It maps high-level tasks to template categories and descriptions [src/templates/template-service.ts:151-162]().

## Node Configuration Extraction

To provide concrete examples of how to configure specific nodes, the system extracts configurations from workflows.

- **Ranking**: Configs are inserted into `template_node_configs` and ranked by the popularity (views) of their parent template [src/scripts/fetch-templates.ts:135-143]().
- **Complexity Scoring**: Each configuration is tagged with a complexity level (`simple`, `medium`, `complex`) derived from template metadata [src/scripts/fetch-templates.ts:74-75]().
- **Expression Detection**: Identifies `={{`, `$json`, or `$node` within parameters to flag `has_expressions` [src/scripts/fetch-templates.ts:89-93]().

**Sources:** [src/scripts/fetch-templates.ts:32-84](), [src/scripts/fetch-templates.ts:135-155](), [src/database/schema.sql:116-139]()

## Metadata Generation Pipeline

The `BatchProcessor` and `MetadataGenerator` classes manage the asynchronous generation of structured metadata using the OpenAI Batch API.

1. **Request Creation**: `MetadataGenerator` transforms template data into a structured JSON schema request with strict enforcement [src/templates/metadata-generator.test.ts:33-42]().
2. **Batching**: `BatchProcessor` groups requests and uploads them as files to OpenAI [tests/unit/templates/batch-processor.test.ts:137-148]().
3. **Polling & Retrieval**: The processor monitors batch status and downloads results once completed [tests/unit/templates/batch-processor.test.ts:149-153]().
4. **Validation**: Results are validated against `TemplateMetadataSchema` (Zod) to ensure valid ranges for setup time and complexity levels [src/templates/metadata-generator.test.ts:138-202]().

```mermaid
graph TD
    subgraph "MetadataGenerator (src/templates/metadata-generator.ts)"
        REQ["createBatchRequest()"]
        PARSE["parseResult()"]
        ZOD["TemplateMetadataSchema"]
    end

    subgraph "BatchProcessor (src/templates/batch-processor.ts)"
        PROC["processTemplates()"]
        UPLOAD["OpenAI.files.create()"]
        BATCH["OpenAI.batches.create()"]
    end

    REQ --> PROC
    PROC --> UPLOAD
    UPLOAD --> BATCH
    BATCH -- "polling" --> PARSE
    PARSE --> ZOD
```

**Sources:** [src/templates/batch-processor.ts:1-126](), [src/templates/metadata-generator.ts:1-113](), [tests/unit/templates/batch-processor.test.ts:128-172](), [tests/unit/templates/metadata-generator.test.ts:67-97]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/types/instance-context.ts](src/types/instance-context.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)

</details>



## Purpose and Scope

This document describes how to configure n8n-mcp for different deployment scenarios and operational requirements. It covers configuration sources, loading mechanisms, validation, and the relationship between configuration and system behavior.

For detailed environment variable reference, see [Environment Variables](#6.1). For multi-tenant deployment setup, see [Multi-Tenant Configuration](#6.2). For security-specific settings, see [Security Configuration](#6.3).

## Configuration Architecture

n8n-mcp uses environment variables as its primary configuration mechanism, with multiple loading sources and precedence rules that determine final runtime behavior.

### Configuration Loading Flow

**Diagram: Configuration Loading and Initialization Pipeline**

```mermaid
flowchart TD
    Start["Process Start"]
    
    subgraph Sources["Configuration Sources (Precedence Order)"]
        Env1["1. process.env"]
        DotenvFile["2. .env file"]
        Defaults["3. Built-in Defaults"]
    end
    
    subgraph EntryPoint["Entry Point: src/mcp/index.ts"]
        DotenvLoad["dotenv.config()"]
        ParseMode["Parse MCP_MODE"]
    end
    
    subgraph ModeInit["Mode Initialization"]
        ModeSwitch{"MCP_MODE?"}
        StdioPath["stdio: N8NDocumentationMCPServer"]
        HTTPPath["http: SingleSessionHTTPServer"]
    end
    
    subgraph ServerInit["N8NDocumentationMCPServer Init"]
        DBInit["getSharedDatabase()"]
        NodeRepo["NodeRepository"]
        TemplateService["TemplateService"]
        ToolReg["Tool Registration"]
    end
    
    subgraph HTTPOnly["HTTP Mode Only"]
        ValidateEnv["validateEnvironment()"]
        AuthLoad["loadAuthToken()"]
        AuthValidate["Validate AUTH_TOKEN length"]
        SessionCleanup["startSessionCleanup()"]
        ExpressSetup["Express middleware setup"]
    end
    
    Start --> Sources
    Sources --> DotenvLoad
    DotenvLoad --> ParseMode
    ParseMode --> ModeSwitch
    
    ModeSwitch -->|"stdio"| StdioPath
    ModeSwitch -->|"http"| HTTPPath
    
    StdioPath --> DBInit
    HTTPPath --> ValidateEnv
    ValidateEnv --> AuthLoad
    AuthLoad --> AuthValidate
    AuthValidate --> SessionCleanup
    SessionCleanup --> ExpressSetup
    ExpressSetup --> DBInit
    
    DBInit --> NodeRepo
    DBInit --> TemplateService
    NodeRepo --> ToolReg
    TemplateService --> ToolReg
```

**Sources:**
- [src/http-server.ts:31-31]() - Dotenv initialization
- [src/http-server.ts:50-72]() - `loadAuthToken` implementation
- [src/http-server.ts:77-110]() - `validateEnvironment` implementation
- [src/mcp/index.ts:78-137]() - Mode selection in `main()`
- [src/utils/logger.ts:131-133]() - Logger instance initialization with environment defaults

### Configuration Sources and Precedence

Configuration values are resolved with the following precedence (highest to lowest):

| Priority | Source | Code Location | Use Case |
|----------|--------|---------------|----------|
| 1 | Process environment | `process.env.*` | Runtime overrides, CI/CD, Docker `-e` |
| 2 | .env file | `dotenv.config()` | Local development |
| 3 | Config File | `/app/config.json` | Docker mounts for persistent config via `parse-config.js` |
| 4 | Built-in Defaults | Hardcoded in classes | Fallback values for stability |

**Sources:**
- [src/mcp/index.ts:78-78]() - Default mode fallback to `stdio`
- [src/utils/logger.ts:25-32]() - Logger configuration defaults
- [.env.example:1-193]() - Documentation of supported environment variables

## Mode-Based Configuration

The `MCP_MODE` environment variable fundamentally changes system architecture and required configuration.

### Stdio Mode Configuration

Used for local Claude Desktop integration. It communicates via standard input/output streams.

| Variable | Required | Default | Notes |
|----------|----------|---------|-------|
| `MCP_MODE` | No | `stdio` | Default mode if not set [src/mcp/index.ts:78-78]() |
| `LOG_LEVEL` | No | `info` | Use `error` for Claude to avoid stream pollution |
| `IS_DOCKER` | No | - | Affects signal handling vs stdin-close [src/mcp/index.ts:39-61]() |

**Sources:**
- [src/mcp/index.ts:139-172]() - Stdio mode initialization and graceful shutdown
- [src/utils/logger.ts:63-70]() - Logic for suppressing console output in Stdio mode

### HTTP Mode Configuration

Enables remote access via HTTP/SSE using the `SingleSessionHTTPServer`.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MCP_MODE` | Yes | - | Must be set to `http` [src/mcp/index.ts:101-101]() |
| `AUTH_TOKEN` | Yes* | - | Bearer token for authentication [src/http-server.ts:52-55]() |
| `AUTH_TOKEN_FILE` | Yes* | - | Path to file containing the token [src/http-server.ts:58-69]() |
| `PORT` | No | `3000` | Server listening port |
| `TRUST_PROXY` | No | `0` | Trust proxy headers (set to `1` for Railway/Nginx) [src/http-server.ts:152-156]() |

\*Either `AUTH_TOKEN` or `AUTH_TOKEN_FILE` must be provided for HTTP mode.

**Sources:**
- [src/http-server.ts:77-110]() - Environment validation for HTTP mode
- [docs/HTTP_DEPLOYMENT.md:140-160]() - HTTP environment variable reference

## Database Configuration

The system supports custom database paths and automatically selects the best available SQLite adapter.

| Variable | Default | Code Reference | Description |
|----------|---------|----------------|-------------|
| `NODE_DB_PATH` | `./data/nodes.db` | [.env.example:11-11]() | Path to the SQLite database file |
| `REBUILD_ON_START` | `false` | [.env.example:20-20]() | Triggers a database rebuild from n8n packages |

**Sources:**
- [CLAUDE.md:21-24]() - Database adapter and repository architecture
- [package.json:97-98]() - Scripts for database initialization and rebuild

## Security Configuration

n8n-mcp includes built-in protections for remote deployments, including SSRF protection and rate limiting.

### SSRF Protection Modes

The `WEBHOOK_SECURITY_MODE` prevents webhooks from accessing internal networks when using management tools.

| Mode | Behavior | Use Case |
|------|----------|----------|
| `strict` | Blocks localhost, private IPs, and cloud metadata | Production / Cloud (Default) |
| `moderate` | Allows localhost, blocks private IPs and cloud metadata | Local dev with local n8n |
| `permissive` | Allows localhost and private IPs | Internal network testing |

**Sources:**
- [.env.example:85-107]() - SSRF protection mode documentation
- [src/types/instance-context.ts:154-159]() - SSRF validation logic for n8n API URLs

### Authentication & Rate Limiting

| Variable | Default | Description |
|----------|---------|-------------|
| `AUTH_RATE_LIMIT_WINDOW` | `900000` | Time window in ms (15 minutes) |
| `AUTH_RATE_LIMIT_MAX` | `20` | Max auth attempts per IP in window |

**Sources:**
- [.env.example:78-83]() - Rate limiting configuration examples
- [src/http-server.ts:92-110]() - Security warnings for default or short tokens

## n8n API Integration

To enable the 13 management tools (e.g., `n8n_create_workflow`), you must provide n8n API credentials.

| Variable | Description |
|----------|-------------|
| `N8N_API_URL` | Base URL of your n8n instance |
| `N8N_API_KEY` | API Key from n8n Settings > API |
| `N8N_API_TIMEOUT` | Request timeout in ms (default: 30000) |

**Sources:**
- [docs/HTTP_DEPLOYMENT.md:161-172]() - n8n management tool configuration
- [src/http-server.ts:21-21]() - Logic for checking if n8n API is configured

## Multi-Tenant Configuration

For advanced deployments supporting dynamic instances via headers.

| Variable | Default | Description |
|----------|---------|-------------|
| `ENABLE_MULTI_TENANT` | `false` | Enables header-based instance switching [src/types/instance-context.ts:135-135]() |
| `MULTI_TENANT_SESSION_STRATEGY` | `instance` | `instance` (isolated sessions) or `shared` |

**Sources:**
- [.env.example:126-138]() - Multi-tenant environment variables
- [src/types/instance-context.ts:12-34]() - `InstanceContext` interface definition

---

For specific configuration details, refer to the child pages:
- [Environment Variables](#6.1) — Comprehensive variable reference.
- [Multi-Tenant Configuration](#6.2) — Setup for dynamic instance support.
- [Security Configuration](#6.3) — Details on SSRF, rate limiting, and auth best practices.

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.docker](.env.docker)
- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [dist/http-server-single-session.d.ts.map](dist/http-server-single-session.d.ts.map)
- [dist/http-server-single-session.js](dist/http-server-single-session.js)
- [dist/http-server-single-session.js.map](dist/http-server-single-session.js.map)
- [docker-compose.yml](docker-compose.yml)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server-single-session.ts](src/http-server-single-session.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)
- [tests/unit/http-server-n8n-mode.test.ts](tests/unit/http-server-n8n-mode.test.ts)
- [tests/unit/http-server-session-management.test.ts](tests/unit/http-server-session-management.test.ts)
- [tests/unit/mcp/disabled-tools-additional.test.ts](tests/unit/mcp/disabled-tools-additional.test.ts)
- [tests/unit/mcp/disabled-tools.test.ts](tests/unit/mcp/disabled-tools.test.ts)

</details>



## Purpose and Scope

This document provides a complete reference for all environment variables used in n8n-mcp. Environment variables control server mode, authentication, n8n API integration, security policies, multi-tenant configuration, and performance tuning.

For configuration of multi-tenant deployments specifically, see [Multi-Tenant Configuration](#6.2). For security-related configuration including SSRF protection and rate limiting, see [Security Configuration](#6.3).

---

## Environment Variable Loading Architecture

n8n-mcp loads environment variables through a hierarchical system with multiple sources:

```mermaid
graph TB
    subgraph "Deployment Sources"
        EnvFile[".env file<br/>(dotenv)"]
        SystemEnv["System Environment<br/>(export VAR=value)"]
        DockerEnv["Docker Environment<br/>(-e flag, env_file)"]
        ConfigFile["config.json<br/>(mounted file)"]
        Railway["Railway Variables<br/>(dashboard)"]
    end
    
    subgraph "Loading Process"
        Dotenv["dotenv.config()<br/>(src/http-server-single-session.ts)"]
        Parser["parse-config.js<br/>(docker entrypoint)"]
        ProcessEnv["process.env"]
    end
    
    subgraph "Application Layer"
        ServerInit["N8NDocumentationMCPServer<br/>constructor"]
        HTTPServer["SingleSessionHTTPServer<br/>(src/http-server-single-session.ts)"]
        FixedHTTP["startFixedHTTPServer<br/>(src/http-server.ts - deprecated)"]
        AuthManager["loadAuthToken()"]
        N8nApi["isN8nApiConfigured()<br/>(src/config/n8n-api.ts)"]
        InstanceCtx["InstanceContext<br/>validation"]
    end
    
    EnvFile --> Dotenv
    SystemEnv --> ProcessEnv
    DockerEnv --> ProcessEnv
    ConfigFile --> Parser
    Railway --> ProcessEnv
    
    Dotenv --> ProcessEnv
    Parser --> ProcessEnv
    
    ProcessEnv --> ServerInit
    ProcessEnv --> HTTPServer
    ProcessEnv --> FixedHTTP
    ProcessEnv --> AuthManager
    ProcessEnv --> N8nApi
    ProcessEnv --> InstanceCtx
```

**Sources:**
- [.env.example:1-202]()
- [src/http-server-single-session.ts:34-34]()
- [src/http-server.ts:31-31]()
- [src/http-server.ts:48-111]()

---

## Variable Categories and Requirements by Mode

Different deployment modes require different sets of environment variables:

```mermaid
graph LR
    subgraph "stdio Mode (Local)"
        StdioCore["MCP_MODE=stdio"]
        StdioOptional["Optional:<br/>N8N_API_URL<br/>N8N_API_KEY<br/>LOG_LEVEL<br/>NODE_DB_PATH"]
    end
    
    subgraph "http Mode (Remote)"
        HTTPCore["MCP_MODE=http<br/>AUTH_TOKEN or AUTH_TOKEN_FILE"]
        HTTPOptional["Optional:<br/>PORT<br/>HOST<br/>TRUST_PROXY<br/>CORS_ORIGIN<br/>BASE_URL<br/>SESSION_TIMEOUT_MINUTES"]
        HTTPSecurity["Security:<br/>WEBHOOK_SECURITY_MODE<br/>AUTH_RATE_LIMIT_WINDOW<br/>AUTH_RATE_LIMIT_MAX<br/>DISABLED_TOOLS<br/>N8N_MCP_MAX_SESSIONS"]
    end
    
    subgraph "Multi-Tenant Mode"
        MTCore["ENABLE_MULTI_TENANT=true<br/>AUTH_TOKEN"]
        MTOptional["Optional:<br/>MULTI_TENANT_SESSION_STRATEGY<br/>INSTANCE_CACHE_MAX<br/>INSTANCE_CACHE_TTL_MINUTES"]
    end
    
    subgraph "Container Mode"
        ContainerCore["IS_DOCKER=true<br/>or IS_CONTAINER=true"]
    end
```

**Sources:**
- [.env.example:23-139]()
- [docker-compose.yml:12-38]()
- [src/http-server-single-session.ts:48-49]()
- [src/http-server-single-session.ts:117-119]()

---

## Server Mode Configuration

### MCP_MODE

Controls the transport protocol used by the MCP server.

| Variable | Values | Default | Required | Since |
|----------|--------|---------|----------|-------|
| `MCP_MODE` | `stdio`, `http` | `stdio` | No | v1.0 |

**Behavior:**

- **`stdio`**: Direct stdin/stdout communication for local Claude Desktop integration. No authentication required.
- **`http`**: HTTP/HTTPS server with bearer token authentication for remote access. Uses `SingleSessionHTTPServer` by default [src/mcp/index.ts:123-124]().

**Code Implementation:**

[src/mcp/index.ts:78-137]() - Mode detection and server initialization:
```typescript
const mode = process.env.MCP_MODE || 'stdio';

if (mode === 'http') {
  if (process.env.USE_FIXED_HTTP === 'true') {
    const { startFixedHTTPServer } = await import('../http-server');
    await startFixedHTTPServer();
  } else {
    const { SingleSessionHTTPServer } = await import('../http-server-single-session');
    const server = new SingleSessionHTTPServer();
    await server.start();
  }
} else {
  const server = new N8NDocumentationMCPServer(undefined, earlyLogger);
}
```

**Sources:**
- [.env.example:38]()
- [src/mcp/index.ts:78-137]()
- [docs/HTTP_DEPLOYMENT.md:140-146]()

### PORT and HOST

HTTP server binding configuration (only used when `MCP_MODE=http`).

| Variable | Type | Default | Required | Since |
|----------|------|---------|----------|-------|
| `PORT` | Integer (1-65535) | `3000` | No | v1.0 |
| `HOST` | IP address | `0.0.0.0` | No | v1.0 |

**Code Implementation:**

[src/http-server.ts:200-202]() - Variable extraction in deprecated server. The modern `SingleSessionHTTPServer` also uses these via the `url-detector` utility [src/http-server-single-session.ts:18-18]().

**Sources:**
- [.env.example:47-48]()
- [docker-compose.yml:22]()

---

## Authentication & Security

### AUTH_TOKEN and AUTH_TOKEN_FILE

Bearer token authentication for HTTP mode. **One of these is required** when `MCP_MODE=http`.

| Variable | Type | Default | Required | Since |
|----------|------|---------|----------|-------|
| `AUTH_TOKEN` | String (32+ chars) | None | Yes (HTTP) | v1.0 |
| `AUTH_TOKEN_FILE` | File path | None | Yes (HTTP) | v2.7.5 |

**Priority:** `AUTH_TOKEN` takes precedence over `AUTH_TOKEN_FILE` [src/http-server.ts:50-56]().

**Code Implementation:**

[src/http-server.ts:50-72]() - `loadAuthToken()` function logic (mirrored in `SingleSessionHTTPServer` validation):
```typescript
export function loadAuthToken(): string | null {
  if (process.env.AUTH_TOKEN) {
    return process.env.AUTH_TOKEN;
  }
  if (process.env.AUTH_TOKEN_FILE) {
    try {
      return readFileSync(process.env.AUTH_TOKEN_FILE, 'utf-8').trim();
    } catch (error) {
      logger.error(`Failed to read AUTH_TOKEN_FILE`, error);
      return null;
    }
  }
  return null;
}
```

**Sources:**
- [src/http-server.ts:50-110]()
- [docs/HTTP_DEPLOYMENT.md:159-159]()

### WEBHOOK_SECURITY_MODE

SSRF protection mode for workflow webhooks.

| Variable | Values | Default | Since |
|----------|--------|---------|-------|
| `WEBHOOK_SECURITY_MODE` | `strict`, `moderate`, `permissive` | `strict` | v2.16.3 |

- **`strict`**: Blocks localhost, private IPs, and cloud metadata.
- **`moderate`**: Allows localhost, blocks private IPs and cloud metadata.
- **`permissive`**: Allows localhost and private IPs, blocks cloud metadata.

**Sources:**
- [.env.example:85-107]()
- [docs/HTTP_DEPLOYMENT.md:79-81]()

### DISABLED_TOOLS

Comma-separated list of tool names to hide from the server registration.

| Variable | Type | Default | Since |
|----------|------|---------|-------|
| `DISABLED_TOOLS` | String | Empty | v2.31.0 |

**Sources:**
- [.env.example:108-123]()
- [tests/unit/mcp/disabled-tools.test.ts:1-30]()

---

## Database Configuration

### NODE_DB_PATH

Path to the SQLite database file.

| Variable | Type | Default | Since |
|----------|------|---------|-------|
| `NODE_DB_PATH` | File path | `./data/nodes.db` | v2.7.16 |

**Behavior:**
- Must end with `.db` [.env.example:10]().
- In Docker, defaults to `/app/data/nodes.db` [docker-compose.yml:25]().

**Sources:**
- [.env.example:7-11]()
- [docker-compose.yml:25]()

---

## n8n API Integration

### N8N_API_URL and N8N_API_KEY

Required to enable management tools (CRUD, executions, diagnostics).

| Variable | Type | Default | Since |
|----------|------|---------|-------|
| `N8N_API_URL` | URL | None | v2.7.1 |
| `N8N_API_KEY` | String | None | v2.7.1 |

**Code Implementation:**

[src/http-server.ts:21]() - Imports `isN8nApiConfigured` to determine tool availability.

**Sources:**
- [.env.example:144-154]()
- [docs/HTTP_DEPLOYMENT.md:161-173]()

---

## Multi-Tenant Configuration

### ENABLE_MULTI_TENANT

Enables support for dynamic instance credentials passed via HTTP headers.

| Variable | Type | Default | Since |
|----------|------|---------|-------|
| `ENABLE_MULTI_TENANT` | Boolean | `false` | v2.24.0 |

- **`MULTI_TENANT_SESSION_STRATEGY`**: Set to `instance` (separate sessions) or `shared` [.env.example:137-141]().
- **`N8N_MCP_MAX_SESSIONS`**: Maximum concurrent sessions allowed [src/http-server-single-session.ts:48-48]().
- **`SESSION_TIMEOUT_MINUTES`**: Inactivity timeout for session cleanup (default 30) [src/http-server-single-session.ts:117-119]().

**Sources:**
- [.env.example:126-141]()
- [src/http-server-single-session.ts:48-48]()
- [src/http-server-single-session.ts:117-119]()

---

## Logging & Monitoring

### LOG_LEVEL and MCP_LOG_LEVEL

Controls console output verbosity.

| Variable | Values | Default | Since |
|----------|--------|---------|-------|
| `MCP_LOG_LEVEL` | `debug`, `info`, `warn`, `error` | `info` | v1.0 |

**Sources:**
- [src/utils/logger.ts:1-50]()
- [.env.example:13-14]()

### Telemetry

- **`N8N_MCP_TELEMETRY_DISABLED`**: Set to `true` to opt-out of anonymous usage statistics.

**Sources:**
- [docker-compose.yml:28-30]()
- [src/mcp/index.ts:5-7]()

---

## OpenAI / Metadata Generation

Used for AI-powered template metadata and community node documentation.

| Variable | Type | Default | Since |
|----------|------|---------|-------|
| `OPENAI_API_KEY` | String | None | v2.33.0 |
| `OPENAI_MODEL` | String | `gpt-4o-mini` | v2.33.0 |
| `METADATA_GENERATION_ENABLED` | Boolean | `false` | v2.33.0 |

**Sources:**
- [.env.example:174-191]()

---

## Container Detection

The system automatically detects if it is running inside a container to adjust lifecycle management.

[src/mcp/index.ts:39-61]() - `isContainerEnvironment()`:
```typescript
function isContainerEnvironment(): boolean {
  const dockerEnv = (process.env.IS_DOCKER || '').toLowerCase();
  const containerEnv = (process.env.IS_CONTAINER || '').toLowerCase();

  if (['true', '1', 'yes'].includes(dockerEnv)) return true;
  if (['true', '1', 'yes'].includes(containerEnv)) return true;

  try {
    return existsSync('/.dockerenv') || existsSync('/run/.containerenv');
  } catch (error) {
    return false;
  }
}
```

**Sources:**
- [src/mcp/index.ts:39-61]()

---

# Page: Multi-Tenant Configuration

# Multi-Tenant Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/types/instance-context.ts](src/types/instance-context.ts)
- [src/utils/cache-utils.ts](src/utils/cache-utils.ts)
- [tests/unit/MULTI_TENANT_TEST_COVERAGE.md](tests/unit/MULTI_TENANT_TEST_COVERAGE.md)
- [tests/unit/flexible-instance-security-advanced.test.ts](tests/unit/flexible-instance-security-advanced.test.ts)
- [tests/unit/flexible-instance-security.test.ts](tests/unit/flexible-instance-security.test.ts)
- [tests/unit/http-server/multi-tenant-support.test.ts](tests/unit/http-server/multi-tenant-support.test.ts)
- [tests/unit/mcp/lru-cache-behavior.test.ts](tests/unit/mcp/lru-cache-behavior.test.ts)
- [tests/unit/mcp/multi-tenant-tool-listing.test.ts.disabled](tests/unit/mcp/multi-tenant-tool-listing.test.ts.disabled)
- [tests/unit/monitoring/cache-metrics.test.ts](tests/unit/monitoring/cache-metrics.test.ts)
- [tests/unit/multi-tenant-integration.test.ts](tests/unit/multi-tenant-integration.test.ts)
- [tests/unit/types/instance-context-coverage.test.ts](tests/unit/types/instance-context-coverage.test.ts)
- [tests/unit/types/instance-context-multi-tenant.test.ts](tests/unit/types/instance-context-multi-tenant.test.ts)
- [tests/unit/utils/cache-utils.test.ts](tests/unit/utils/cache-utils.test.ts)

</details>



This document covers multi-tenant configuration in n8n-mcp, which enables a single MCP server to connect to multiple n8n instances dynamically. This is distinct from basic n8n API integration (see [3.5]()) and focuses on advanced multi-tenant deployments.

**Scope**: Configuration of `ENABLE_MULTI_TENANT`, `MULTI_TENANT_SESSION_STRATEGY` (instance vs shared), `InstanceContext` management, session limits (`MAX_SESSIONS`), and session persistence API.

**Related Pages**: For HTTP deployment basics, see [3.3](). For general environment variables, see [6.1](). For session management internals, see [5.7]().

---

## Overview

n8n-mcp supports two deployment modes for n8n API integration:

1. **Single-Tenant Mode** (default): Uses environment variables (`N8N_API_URL`, `N8N_API_KEY`) to connect to one n8n instance.
2. **Multi-Tenant Mode**: Dynamically handles multiple n8n instances using HTTP headers with instance-specific credentials.

Multi-tenant mode enables:
- Multiple clients connecting to different n8n instances through one MCP server.
- Dynamic instance selection per request via HTTP headers.
- Two session strategies: instance isolation or context switching.
- Session persistence for zero-downtime deployments.
- Configurable session limits (default: 100 concurrent sessions).

**Sources**: [src/http-server-single-session.ts:38-43](), [src/http-server-single-session.ts:46-47](), [src/types/instance-context.ts:1-34]()

---

## Configuration Modes Comparison

### Single-Tenant Mode (Environment-Based)

```bash
# Standard configuration for one n8n instance
N8N_API_URL=https://your-n8n.com
N8N_API_KEY=your-api-key
```

- **Use Case**: Single organization, one n8n instance.
- **Configuration**: Environment variables only.
- **Performance**: Singleton API client (fastest).
- **Complexity**: Minimal.

### Multi-Tenant Mode (Header-Based)

```bash
# Enable multi-tenant configuration
ENABLE_MULTI_TENANT=true
MULTI_TENANT_SESSION_STRATEGY=instance  # or 'shared'
N8N_MCP_MAX_SESSIONS=100               # Optional: default 100
SESSION_TIMEOUT_MINUTES=30             # Optional: default 30
```

- **Use Case**: SaaS deployments, multiple customers/instances.
- **Configuration**: Per-request HTTP headers.
- **Performance**: Cached API clients with LRU eviction.
- **Complexity**: Requires header management and session lifecycle handling.

**Sources**: [src/http-server-single-session.ts:46-47](), [src/http-server-single-session.ts:108-110]()

---

## Multi-Tenant HTTP Headers

When `ENABLE_MULTI_TENANT=true`, clients provide instance configuration via HTTP headers:

| Header | Description | Required | Example |
|--------|-------------|----------|---------|
| `x-n8n-url` | n8n instance URL | Yes | `https://customer1.n8n.cloud` |
| `x-n8n-key` | n8n API key for instance | Yes | `n8n_api_xxx...` |
| `x-instance-id` | Unique instance identifier | Optional | `customer-1` |
| `x-session-id` | Session identifier | Optional | `session-abc-123` |

### MultiTenantHeaders Interface

The `extractMultiTenantHeaders()` function extracts headers in a type-safe manner:

```typescript
// src/http-server-single-session.ts:38-43
interface MultiTenantHeaders {
  'x-n8n-url'?: string;
  'x-n8n-key'?: string;
  'x-instance-id'?: string;
  'x-session-id'?: string;
}

// src/http-server-single-session.ts:59-66
function extractMultiTenantHeaders(req: express.Request): MultiTenantHeaders {
  return {
    'x-n8n-url': req.headers['x-n8n-url'] as string | undefined,
    'x-n8n-key': req.headers['x-n8n-key'] as string | undefined,
    'x-instance-id': req.headers['x-instance-id'] as string | undefined,
    'x-session-id': req.headers['x-session-id'] as string | undefined,
  };
}
```

**Sources**: [src/http-server-single-session.ts:38-43](), [src/http-server-single-session.ts:59-66]()

---

## Session Strategies

Multi-tenant mode supports two session strategies controlled by `MULTI_TENANT_SESSION_STRATEGY`.

### Instance Strategy (Recommended)

**Behavior**:
- Creates separate MCP server sessions per instance ID.
- Each tenant gets isolated sessions with dedicated contexts.
- Prevents context mixing between tenants.
- Eager cleanup: removes old sessions when instance reconnects.

**Implementation Flow**:

```mermaid
graph TB
    REQUEST["HTTP Initialize Request"]
    CHECK_MULTI["isMultiTenantEnabled && strategy === 'instance'"]
    EXTRACT["extractMultiTenantHeaders(req)"]
    GENERATE_ID["sessionIdToUse = 'instance-' + instanceId + '-' + configHash + '-' + uuidv4()"]
    CLEANUP["removeSession(oldSessionId, 'instance_reconnect')"]
    CREATE_SERVER["new N8NDocumentationMCPServer(instanceContext)"]
    CREATE_TRANSPORT["new StreamableHTTPServerTransport()"]
    STORE_METADATA["sessionMetadata[sessionId] = { createdAt, lastAccess }"]
    
    REQUEST --> CHECK_MULTI
    CHECK_MULTI -->|Yes| EXTRACT
    EXTRACT --> GENERATE_ID
    GENERATE_ID --> CLEANUP
    CLEANUP --> CREATE_SERVER
    CREATE_SERVER --> CREATE_TRANSPORT
    CREATE_TRANSPORT --> STORE_METADATA
```

**Sources**: [src/http-server-single-session.ts:503-551]()

### Shared Strategy (Advanced)

**Behavior**:
- Shares sessions between tenants but switches context per request.
- Uses `contextSwitchLocks` Map to prevent race conditions.
- Lower memory usage (fewer server instances).

**Context Switching Flow**:

```mermaid
graph TB
    REQUEST["Non-initialize request with InstanceContext"]
    CHECK_STRATEGY["isMultiTenantEnabled && strategy === 'shared'"]
    GET_LOCK["contextSwitchLocks.get(sessionId)"]
    WAIT["await existingLock"]
    CREATE_PROMISE["switchPromise = performContextSwitch()"]
    SET_LOCK["contextSwitchLocks.set(sessionId, switchPromise)"]
    UPDATE_CTX["sessionContexts[sessionId] = newContext"]
    UPDATE_SERVER["servers[sessionId].instanceContext = newContext"]
    DELETE_LOCK["contextSwitchLocks.delete(sessionId)"]
    
    REQUEST --> CHECK_STRATEGY
    CHECK_STRATEGY -->|Yes| GET_LOCK
    GET_LOCK -->|Locked| WAIT
    GET_LOCK -->|Unlocked| CREATE_PROMISE
    WAIT --> CREATE_PROMISE
    CREATE_PROMISE --> SET_LOCK
    SET_LOCK --> UPDATE_CTX
    UPDATE_CTX --> UPDATE_SERVER
    UPDATE_SERVER --> DELETE_LOCK
```

**Sources**: [src/http-server-single-session.ts:300-346](), [src/http-server-single-session.ts:618-624]()

---

## Instance Context and Validation

### InstanceContext Type

The `InstanceContext` interface defines instance-specific configuration:

```typescript
// src/types/instance-context.ts:12-34
export interface InstanceContext {
  n8nApiUrl?: string;
  n8nApiKey?: string;
  n8nApiTimeout?: number;
  n8nApiMaxRetries?: number;
  instanceId?: string;
  sessionId?: string;
  metadata?: Record<string, any>;
}
```

**Validation**: All contexts are validated via `validateInstanceContext()` which checks URL formats, SSRF protections, and required keys. [src/types/instance-context.ts:133-220]()

### Security and URL Validation

The system performs strict validation of the `n8nApiUrl` to prevent SSRF and other attacks.

| Check | Behavior |
|-------|----------|
| **Protocol** | Only `http:` and `https:` are allowed. [src/types/instance-context.ts:44-46]() |
| **Hostname** | Rejects empty hostnames. [src/types/instance-context.ts:49-51]() |
| **Port** | Validates port range (1-65535). [src/types/instance-context.ts:54-56]() |
| **SSRF** | Runs `SSRFProtection.validateUrlSync` against the URL. [src/types/instance-context.ts:155-159]() |
| **Placeholder Keys** | Rejects API keys containing "YOUR_API_KEY", "placeholder", or "example". [src/types/instance-context.ts:168-174]() |

**Sources**: [src/types/instance-context.ts:39-100](), [src/types/instance-context.ts:133-178]()

---

## Cache and Performance

Multi-tenant clients are cached using an LRU (Least Recently Used) strategy to maintain performance while limiting memory growth.

### Instance Cache Architecture

```mermaid
graph LR
    subgraph "Code Entity Space"
        GET_CLIENT["getN8nApiClient(context)"]
        CACHE["LRUCache&lt;string, N8nApiClient&gt;"]
        CREATE_KEY["createCacheKey(input)"]
        SCRYPT["scryptSync(input, SALT, 32)"]
    end

    subgraph "Natural Language Space"
        TENANT["Tenant Configuration"]
        SECURE_ID["Secure Cache Key"]
        CLIENT_OBJ["API Client Instance"]
    end

    TENANT --> GET_CLIENT
    GET_CLIENT --> CREATE_KEY
    CREATE_KEY --> SCRYPT
    SCRYPT --> SECURE_ID
    SECURE_ID --> CACHE
    CACHE --> CLIENT_OBJ
```

### Key Components
- **`createCacheKey`**: Uses `scryptSync` with a per-process random salt to derive a 32-byte key from the composite tenant configuration. This prevents credential leakage in logs or memory dumps. [src/utils/cache-utils.ts:221-244]()
- **`INSTANCE_CACHE_MAX`**: Configures the maximum number of cached API clients (default: 100). [src/utils/cache-utils.ts:179]()
- **`INSTANCE_CACHE_TTL_MINUTES`**: Configures the time-to-live for cached clients (default: 30 minutes). [src/utils/cache-utils.ts:180]()

**Sources**: [src/utils/cache-utils.ts:178-244](), [src/mcp/handlers-n8n-manager.ts:8-12]()

---

## Session Limits and Lifecycle

### Session Limits Configuration

The `SingleSessionHTTPServer` enforces configurable session limits:

```bash
N8N_MCP_MAX_SESSIONS=100        # Maximum concurrent sessions (default: 100)
SESSION_TIMEOUT_MINUTES=30      # Session timeout in minutes (default: 30)
```

**Enforcement**:
- `canCreateSession()` checks if `getActiveSessionCount() < MAX_SESSIONS`. [src/http-server-single-session.ts:483-485]()
- Returns HTTP 429 when the limit is reached. [src/http-server-single-session.ts:487-495]()

### Session Cleanup Process

Sessions are cleaned up automatically via periodic cleanup and explicit removal:

```mermaid
graph TB
    TIMER["setInterval(cleanupExpiredSessions, 5 min)"]
    CHECK_EXPIRED["Check: now - lastAccess > sessionTimeout"]
    FIND_ORPHANED["Find context without metadata"]
    REMOVE_SESSION["removeSession(sessionId, reason)"]
    DELETE_REFS["Delete from transports/servers/metadata/contexts"]
    CLOSE_SERVER["await server.close()"]
    CLOSE_TRANSPORT["await transport.close()"]
    
    TIMER --> CHECK_EXPIRED
    CHECK_EXPIRED -->|Expired| REMOVE_SESSION
    TIMER --> FIND_ORPHANED
    FIND_ORPHANED -->|Orphaned| DELETE_REFS
    REMOVE_SESSION --> DELETE_REFS
    DELETE_REFS --> CLOSE_SERVER
    CLOSE_SERVER --> CLOSE_TRANSPORT
```

**Sources**: [src/http-server-single-session.ts:128-142](), [src/http-server-single-session.ts:147-179](), [src/http-server-single-session.ts:184-221]()

---

## Monitoring and Diagnostics

### Health Endpoint

The `/health` endpoint provides session metrics:

```bash
curl -H "Authorization: Bearer $AUTH_TOKEN" https://mcp-server/health
```

**Metrics included**:
- `sessions.active`: Number of active transports.
- `sessions.total`: Total sessions with metadata.
- `sessions.expired`: Sessions past timeout threshold.
- `sessions.usage`: `active/max` ratio.

**Sources**: [src/http-server-single-session.ts:871-906]()

### Cache Metrics

The system tracks cache performance via `getInstanceCacheMetrics()`:

| Metric | Description |
|--------|-------------|
| `hits` | Number of successful cache lookups. |
| `misses` | Number of lookups requiring new client creation. |
| `avgHitRate` | Percentage of requests served from cache. |
| `evictions` | Number of clients removed due to LRU limit. |
| `size` | Current number of clients in cache. |

**Sources**: [src/utils/cache-utils.ts:33-45](), [src/utils/cache-utils.ts:65-169]()

---

# Page: Security Configuration

# Security Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/INCIDENT_RESPONSE.md](.github/INCIDENT_RESPONSE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [dist/http-server.d.ts.map](dist/http-server.d.ts.map)
- [dist/http-server.js](dist/http-server.js)
- [dist/http-server.js.map](dist/http-server.js.map)
- [dist/utils/auth.d.ts](dist/utils/auth.d.ts)
- [dist/utils/auth.d.ts.map](dist/utils/auth.d.ts.map)
- [dist/utils/auth.js](dist/utils/auth.js)
- [dist/utils/auth.js.map](dist/utils/auth.js.map)
- [dist/utils/ssrf-protection.d.ts](dist/utils/ssrf-protection.d.ts)
- [dist/utils/ssrf-protection.d.ts.map](dist/utils/ssrf-protection.d.ts.map)
- [dist/utils/ssrf-protection.js](dist/utils/ssrf-protection.js)
- [dist/utils/ssrf-protection.js.map](dist/utils/ssrf-protection.js.map)
- [docs/ACKNOWLEDGMENTS.md](docs/ACKNOWLEDGMENTS.md)
- [docs/DATABASE_CONFIGURATION.md](docs/DATABASE_CONFIGURATION.md)
- [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md)
- [src/utils/ssrf-protection.ts](src/utils/ssrf-protection.ts)
- [tests/unit/utils/ssrf-protection.test.ts](tests/unit/utils/ssrf-protection.test.ts)

</details>



## Purpose and Scope

This document covers security configuration for n8n-MCP HTTP server deployments. It explains authentication mechanisms, rate limiting, SSRF protection, network security, and session management. For multi-tenant configuration details, see [Multi-Tenant Configuration](). For general environment variables, see [Environment Variables]().

---

## Authentication

### Token Management

n8n-MCP supports two authentication methods for HTTP mode. The token loading logic is implemented in `src/http-server.ts` [src/http-server.ts:60-95](). If both `AUTH_TOKEN` and `AUTH_TOKEN_FILE` are set, `AUTH_TOKEN` takes precedence.

| Priority | Method | Environment Variable | Use Case |
|----------|--------|----------------------|----------|
| 1 | Direct | `AUTH_TOKEN` | Simple deployments, local development |
| 2 | File-Based | `AUTH_TOKEN_FILE` | Docker secrets, Kubernetes secrets |

**Token Requirements:**
- Minimum 32 characters (enforced during initialization) [src/http-server.ts:114-117]().
- Cannot be empty or whitespace-only.
- Cannot use the default placeholder token in production [src/http-server.ts:120-134]().

**Default Token Detection:**
The server checks for the placeholder `REPLACE_THIS_AUTH_TOKEN_32_CHARS_MIN_abcdefgh`:
- In `production` mode: The server refuses to start [src/http-server.ts:121-127]().
- In `development` mode: The server starts with high-visibility warnings [src/http-server.ts:130-134]().

Sources: [src/http-server.ts:60-134]().

### Token Validation

Authentication is enforced for all HTTP endpoints except discovery and health endpoints (`/`, `/health`, `GET /mcp`) [src/http-server.ts:245-280]().

#### Timing-Safe Comparison
To prevent timing attacks, token comparison uses constant-time comparison via `AuthManager.timingSafeCompare()` [src/http-server.ts:344-345](). This logic, defined in `src/utils/auth.ts`, ensures that the validation time does not leak information about character matches [dist/utils/auth.js.map:1]().

#### Bearer Token Format
Requests must include the `Authorization` header. The validation logic extracts and trims the token [src/http-server.ts:340]():
```typescript
const token = authHeader.slice(7).trim();
```

Sources: [src/http-server.ts:330-360](), [dist/utils/auth.js.map:1]().

### Authentication Flow

```mermaid
flowchart TD
    Request["HTTP Request"] --> HeaderCheck{"Authorization<br/>header present?"}
    
    HeaderCheck -->|No| Fail401A["401 Unauthorized<br/>no_auth_header"]
    HeaderCheck -->|Yes| FormatCheck{"Starts with<br/>'Bearer '?"}
    
    FormatCheck -->|No| Fail401B["401 Unauthorized<br/>invalid_auth_format"]
    FormatCheck -->|Yes| ExtractToken["Extract token<br/>slice(7).trim()"]
    
    ExtractToken --> TimingSafeCompare["AuthManager.timingSafeCompare()<br/>(constant-time comparison)"]
    
    TimingSafeCompare --> TokenValid{"Token<br/>matches?"}
    
    TokenValid -->|No| Fail401C["401 Unauthorized<br/>invalid_token"]
    TokenValid -->|Yes| RateLimitCheck["Rate Limit Check<br/>(if enabled)"]
    
    RateLimitCheck --> RateLimitOK{"Within<br/>limits?"}
    
    RateLimitOK -->|No| Fail429["429 Too Many Requests<br/>+ Retry-After header"]
    RateLimitOK -->|Yes| Success["Process Request"]
```

**Diagram: Authentication and Rate Limiting Pipeline**
This diagram bridges the Natural Language Space (Request flow) to Code Entity Space by referencing the validation logic in `src/http-server.ts` [src/http-server.ts:330-345]() and the `AuthManager` utility [dist/utils/auth.js.map:1]().

Sources: [src/http-server.ts:330-362](), [dist/utils/auth.js.map:1]().

---

## Rate Limiting

### Configuration
Rate limiting protects authentication endpoints from brute force attacks. It tracks authentication attempts per IP address using `express-rate-limit` [src/http-server.ts:1]().

**Environment Variables:**
- `AUTH_RATE_LIMIT_WINDOW`: Window duration in ms (default: 900,000 / 15 mins).
- `AUTH_RATE_LIMIT_MAX`: Max attempts per IP within window (default: 20).

### IP Tracking and Trust Proxy
When `TRUST_PROXY` is enabled, the rate limiter uses the real client IP from proxy headers (e.g., `X-Forwarded-For`) instead of the immediate proxy's IP [src/http-server.ts:163-167]().

Sources: [src/http-server.ts:163-172]().

---

## SSRF Protection

### Security Modes
Server-Side Request Forgery (SSRF) protection prevents n8n-MCP from being used to access internal network resources or cloud metadata endpoints. The `SSRFProtection` utility validates URLs based on the `WEBHOOK_SECURITY_MODE` [src/utils/ssrf-protection.ts:107]().

| Mode | Localhost | Private IPs | Cloud Metadata |
|------|-----------|-------------|----------------|
| `strict` (default) | ❌ Blocked | ❌ Blocked | ❌ Blocked |
| `moderate` | ✅ Allowed | ❌ Blocked | ❌ Blocked |
| `permissive` | ✅ Allowed | ✅ Allowed | ❌ Blocked |

**Cloud metadata endpoints (e.g., `169.254.169.254`) are ALWAYS blocked regardless of mode** [src/utils/ssrf-protection.ts:37-48]().

### DNS Rebinding Prevention
The `SSRFProtection.validateWebhookUrl` function performs a DNS lookup using `dns/promises` to resolve the hostname to an IP address before validation [src/utils/ssrf-protection.ts:122](). This prevents attackers from switching the IP address after the initial check.

### IPv6 Tunneling Defense
The system implements advanced protection against IPv6-to-IPv4 tunneling (NAT64, 6to4, Teredo) to prevent bypasses using mapped addresses [src/utils/ssrf-protection.ts:85-121](). It extracts embedded IPv4 addresses from canonical IPv6 addresses and subjects them to the same IP policy [src/utils/ssrf-protection.ts:139-182]().

Sources: [src/utils/ssrf-protection.ts:1-182](), [tests/unit/utils/ssrf-protection.test.ts:56-141]().

### SSRF Protection Logic

```mermaid
flowchart TD
    ToolCall["n8n_trigger_webhook_workflow<br/>tool call"] --> SSRF_Check["SSRFProtection.validateWebhookUrl(url)"]
    SSRF_Check --> ProtocolCheck{"Protocol is<br/>http/https?"}
    
    ProtocolCheck -->|No| Reject["Return valid: false"]
    ProtocolCheck -->|Yes| ResolveDNS["lookup(hostname)<br/>(DNS Resolution)"]
    
    ResolveDNS --> CloudCheck{"Is IP in<br/>CLOUD_METADATA?"}
    CloudCheck -->|Yes| Reject
    
    CloudCheck -->|No| IPv6Check["isPrivateOrMappedIpv6(resolvedIP)"]
    IPv6Check -->|Yes| Reject
    
    IPv6Check -->|No| ModeCheck{"Check SecurityMode<br/>(strict/moderate/permissive)"}
    
    ModeCheck -->|strict| PrivateCheck["Block PRIVATE_IP_RANGES<br/>Block LOCALHOST_PATTERNS"]
    ModeCheck -->|moderate| PrivateCheckMod["Block PRIVATE_IP_RANGES<br/>Allow Localhost"]
    
    PrivateCheck --> FinalResult{Valid?}
    PrivateCheckMod --> FinalResult
    
    FinalResult -->|Yes| ToolExec["N8nApiClient.triggerWebhook()"]
    FinalResult -->|No| Reject
```

**Diagram: SSRF and DNS Rebinding Protection Flow**
This diagram maps the `SSRFProtection` class logic [src/utils/ssrf-protection.ts:69-245]() to the tool execution path.

Sources: [src/utils/ssrf-protection.ts:69-245](), [dist/utils/ssrf-protection.js:104-187]().

---

## Network Security

### Trust Proxy Configuration
When running behind a reverse proxy, set `TRUST_PROXY` to enable correct IP detection and URL generation.
- **IP Logging:** Corrects the client IP in logs [src/http-server.ts:163-167]().
- **CORS:** CORS headers are set to allow cross-origin requests from the MCP client [src/http-server.ts:181-195]().

### Security Headers
The server automatically injects security headers to protect against common web vulnerabilities [src/http-server.ts:173-179]():
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security`: Enforced for HTTPS.

Sources: [src/http-server.ts:163-195]().

---

## Session Security

### Session Lifecycle
Sessions are managed with a configurable timeout and isolation strategy [dist/http-server.js.map:1]().
- **Timeout:** Default 5 minutes of inactivity.
- **Max Sessions:** Enforced by `N8N_MCP_MAX_SESSIONS` (default 100).

### Multi-Tenancy Isolation
When `ENABLE_MULTI_TENANT` is active, sessions are strictly isolated. Credentials provided via headers (`x-n8n-url`, `x-n8n-key`) are scoped to the specific session and never persisted beyond the session TTL [docs/THREAT_MODEL.md:48-55]().

Sources: [docs/THREAT_MODEL.md:48-55](), [dist/http-server.js.map:1]().

---

## Error Handling and Sanitization

### API Error Transformation
The system transforms raw Axios errors into typed `N8nApiError` objects to prevent leaking raw stack traces or internal API details to the MCP client [SECURITY.md:22-28]().

### Sensitive Data Redaction
The `N8nApiClient` includes logic to redact sensitive fields from tool outputs and logs, specifically targeting credentials and API keys [docs/THREAT_MODEL.md:111-112]().

Sources: [SECURITY.md:22-28](), [docs/THREAT_MODEL.md:111-112]().

---

# Page: Build and Release

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/n8n-mcp-tester.md](.claude/agents/n8n-mcp-tester.md)
- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build-fast.yml](.github/workflows/docker-build-fast.yml)
- [.github/workflows/docker-build-n8n.yml](.github/workflows/docker-build-n8n.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.railway](Dockerfile.railway)
- [docker-compose.buildkit.yml](docker-compose.buildkit.yml)
- [docker-compose.n8n.yml](docker-compose.n8n.yml)
- [docs/AUTOMATED_RELEASES.md](docs/AUTOMATED_RELEASES.md)
- [docs/N8N_DEPLOYMENT.md](docs/N8N_DEPLOYMENT.md)
- [railway.json](railway.json)
- [scripts/build-optimized.sh](scripts/build-optimized.sh)
- [scripts/extract-changelog.js](scripts/extract-changelog.js)
- [scripts/prepare-release.js](scripts/prepare-release.js)
- [scripts/publish-npm-quick.sh](scripts/publish-npm-quick.sh)
- [scripts/publish-npm.sh](scripts/publish-npm.sh)
- [scripts/test-docker-optimization.sh](scripts/test-docker-optimization.sh)
- [scripts/test-release-automation.js](scripts/test-release-automation.js)

</details>



This document describes the automated build and release process for n8n-mcp, including CI/CD pipelines, version detection, package publishing to npm, multi-architecture Docker image building, and release automation workflows.

For deployment-specific configuration, see [Configuration](#6). For Docker deployment details, see [Docker Deployment](#3.1). For Railway-specific deployment, see [Railway Platform Deployment](#3.4).

## Overview

The n8n-mcp project uses fully automated release workflows triggered by version changes in `package.json`. When a version bump is detected on the `main` branch, GitHub Actions automatically:

1. Detects and validates the version change [.github/workflows/release.yml:27-113]()
2. Generates release notes from commit history [.github/workflows/release.yml:115-182]()
3. Creates a GitHub release with Git tags [.github/workflows/release.yml:184-256]()
4. Builds and verifies the project via `npm run build` and `typecheck` [.github/workflows/release.yml:268-304]()
5. Publishes to npm registry as `n8n-mcp` using Trusted Publishers [.github/workflows/release.yml:337-402]()
6. Builds and pushes multi-architecture Docker images (AMD64/ARM64) [.github/workflows/docker-build.yml:109-121]()
7. Updates documentation badges [.github/workflows/release.yml:569-617]()

The entire release process requires no manual intervention beyond bumping the version number and merging to `main`.

**Sources:** [.github/workflows/release.yml:1-673](), [.github/workflows/docker-build.yml:1-121]()

## Release Pipeline Architecture

The following diagram maps the high-level release flow to the specific GitHub Action jobs and scripts defined in the codebase.

```mermaid
graph TB
    subgraph "Trigger"
        Push["Push to main branch<br/>package.json modified"]
    end
    
    subgraph "Version Detection Job [release.yml]"
        Detect["detect-version-change"]
        CheckVersion["Compare package.json<br/>HEAD vs HEAD~1"]
        ValidateNPM["Validate against<br/>npm registry"]
        IsPrerelease["Check for<br/>alpha/beta/rc/dev"]
        
        Detect --> CheckVersion
        CheckVersion --> ValidateNPM
        ValidateNPM --> IsPrerelease
    end
    
    subgraph "Parallel Jobs - Requires Version Change"
        GenNotes["generate-release-notes<br/>scripts/generate-release-notes.js"]
        BuildVerify["build-and-verify<br/>npm ci + build + typecheck"]
    end
    
    subgraph "Release Creation"
        CreateRelease["create-release<br/>softprops/action-gh-release"]
    end
    
    subgraph "Parallel Publishing"
        PublishNPM["publish-npm<br/>scripts/publish-npm.sh"]
        BuildDocker["build-docker<br/>Dockerfile + Dockerfile.railway"]
    end
    
    subgraph "Post-Release"
        UpdateDocs["update-documentation<br/>Update badges"]
        Notify["notify-completion<br/>GitHub Step Summary"]
    end
    
    Push --> Detect
    
    IsPrerelease -->|version-changed=true| GenNotes
    IsPrerelease -->|version-changed=true| BuildVerify
    
    GenNotes --> CreateRelease
    
    CreateRelease --> PublishNPM
    BuildVerify --> PublishNPM
    
    CreateRelease --> BuildDocker
    BuildVerify --> BuildDocker
    
    PublishNPM --> UpdateDocs
    BuildDocker --> UpdateDocs
    
    UpdateDocs --> Notify
```

**Sources:** [.github/workflows/release.yml:26-661](), [scripts/publish-npm.sh:1-107]()

## Version Detection and Validation

### Version Change Detection
The `detect-version-change` job compares the current `package.json` version with the previous commit's version using Node.js evaluation [.github/workflows/release.yml:45-56]().

The job outputs:
- `version-changed`: Boolean indicating if version changed [.github/workflows/release.yml:63-63]()
- `new-version`: The new version number [.github/workflows/release.yml:64-64]()
- `previous-version`: The previous version number [.github/workflows/release.yml:65-65]()
- `is-prerelease`: Boolean for alpha/beta/rc/dev versions [.github/workflows/release.yml:68-72]()

### NPM Registry Validation
Before proceeding, the workflow validates the new version against the npm registry [.github/workflows/release.yml:83-113](). It ensures the version does not already exist and follows semantic versioning increment rules.

**Sources:** [.github/workflows/release.yml:27-113]()

## Release Notes Generation

### Commit-Based Release Notes
Release notes are generated automatically from commit history using specialized Node.js scripts. The workflow determines if it is an initial release or an incremental update based on existing tags [.github/workflows/release.yml:142-162]().

- **Initial Release:** Uses `scripts/generate-initial-release-notes.js` [.github/workflows/release.yml:146-146]()
- **Incremental Release:** Uses `scripts/generate-release-notes.js` to extract commits between the previous tag and `HEAD` [.github/workflows/release.yml:166-166]()

**Sources:** [.github/workflows/release.yml:115-182]()

## Build and Verification

### Build Pipeline
The `build-and-verify` job runs `npm ci`, `npm run build`, and `npm run typecheck` [.github/workflows/release.yml:268-304]().

**Critical Design Decision:** The database is NOT rebuilt during CI to prevent memory pressure. The `data/nodes.db` file must be built locally and committed to the repository [Dockerfile:50-50]().

**Sources:** [.github/workflows/release.yml:268-304](), [Dockerfile:50-50]()

## NPM Publishing Process

### Package Transformation
The project maintains two separate `package.json` files to ensure a minimal runtime footprint. The `scripts/publish-npm.sh` script handles the transformation from the development structure to the optimized npm package [scripts/publish-npm.sh:12-82]().

| File | Purpose |
|------|---------|
| `package.json` | Development environment with full devDependencies [.github/workflows/release.yml:45-45]() |
| `package.runtime.json` | Production runtime with only essential dependencies [Dockerfile:35-35]() |

The publishing job uses **NPM Trusted Publishers** (OIDC), eliminating the need for a persistent `NPM_TOKEN` secret [.github/workflows/release.yml:337-402]().

**Sources:** [scripts/publish-npm.sh:1-107](), [package.runtime.json:1-40]()

## Docker Build Process

### Multi-Architecture Build Strategy
The project builds optimized Docker images using `docker/setup-buildx-action` [.github/workflows/docker-build.yml:84-86]().

| Image | Registry Path | Platforms | Purpose |
|-------|--------------|-----------|---------|
| **Standard** | `ghcr.io/czlonkowski/n8n-mcp` | `linux/amd64`, `linux/arm64` | General deployment [Dockerfile:1-98]() |
| **Railway** | `ghcr.io/czlonkowski/n8n-mcp-railway` | `linux/amd64` | Railway.app optimization [Dockerfile.railway:1-96]() |

### Native Module Compilation
The `Dockerfile` uses a multi-stage build. It installs `python3`, `make`, and `g++` to compile `better-sqlite3` natively for the specific target architecture, then removes them to keep the image small [Dockerfile:37-43]().

```mermaid
graph LR
    subgraph "Dockerfile Stages"
        Builder["Stage 1: Builder [node:22-alpine]<br/>tsc compilation"]
        Runtime["Stage 2: Runtime [node:22-alpine]<br/>better-sqlite3 native build"]
    end
    
    Builder -- "dist/" --> Runtime
    Runtime -- "apk del python3 make g++" --> Final["Final Image<br/>~280MB"]
```

**Sources:** [Dockerfile:1-98](), [.github/workflows/docker-build.yml:109-114]()

## Testing Infrastructure

The test suite is executed in CI via `.github/workflows/test.yml` (referenced in workflow logic).

| Test Type | Configuration |
|-----------|---------------|
| **Unit/Integration** | Managed via `vitest` |
| **Release Validation** | `scripts/test-release-automation.js` validates structure [scripts/test-release-automation.js:54-210]() |
| **Docker Testing** | `test-image` job verifies container health and `N8N_MODE` [.github/workflows/docker-build-n8n.yml:99-157]() |

**Sources:** [scripts/test-release-automation.js:1-210](), [.github/workflows/docker-build-n8n.yml:99-157]()

## Child Pages

For more technical details on specific build components, refer to the following child pages:

- [CI/CD Pipeline](#7.1) — Detailed breakdown of GitHub Actions workflows, automated release detection, and version validation.
- [Docker Build Process](#7.2) — Technical details on the multi-stage `Dockerfile`, `better-sqlite3` native compilation, and image optimization strategies.
- [NPM Publishing](#7.3) — Information on the `package.runtime.json` structure, package transformation for minimal deployments, and the versioning strategy.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build-fast.yml](.github/workflows/docker-build-fast.yml)
- [.github/workflows/docker-build-n8n.yml](.github/workflows/docker-build-n8n.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.railway](Dockerfile.railway)
- [docker-compose.buildkit.yml](docker-compose.buildkit.yml)
- [docker-compose.n8n.yml](docker-compose.n8n.yml)
- [docs/AUTOMATED_RELEASES.md](docs/AUTOMATED_RELEASES.md)
- [docs/N8N_DEPLOYMENT.md](docs/N8N_DEPLOYMENT.md)
- [railway.json](railway.json)
- [scripts/build-optimized.sh](scripts/build-optimized.sh)
- [scripts/extract-changelog.js](scripts/extract-changelog.js)
- [scripts/prepare-release.js](scripts/prepare-release.js)
- [scripts/test-docker-optimization.sh](scripts/test-docker-optimization.sh)
- [scripts/test-release-automation.js](scripts/test-release-automation.js)
- [tests/integration/mcp-protocol/basic-connection.test.ts](tests/integration/mcp-protocol/basic-connection.test.ts)
- [tests/integration/msw-setup.test.ts](tests/integration/msw-setup.test.ts)
- [tests/integration/setup/integration-setup.ts](tests/integration/setup/integration-setup.ts)
- [tests/setup/msw-setup.ts](tests/setup/msw-setup.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This document describes the continuous integration and deployment pipeline that automates the build, test, publish, and release process for the n8n-mcp project. The pipeline consists of several GitHub Actions workflows that handle version-based releases, multi-architecture Docker builds, and automated dependency maintenance.

For deployment configuration specifics, see [3. Deployment Guide](). For Docker build details independent of the CI/CD context, see [7.2. Docker Build Process](). For NPM package publishing specifics, see [7.3. NPM Publishing]().

---

## Workflow Architecture

The CI/CD system utilizes parallel workflows with shared concurrency control to prevent simultaneous registry pushes and ensure environment stability.

### System Overview Diagram

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["push to main<br/>(package.json change)"]
        PushCode["push to main<br/>(code changes)"]
        PullRequest["pull_request<br/>(validation)"]
        TagPush["push v* tags"]
    end
    
    subgraph "release.yml - Automated Release"
        DetectVersion["detect-version-change<br/>Compare package.json"]
        ValidateNPM["validate version<br/>Check npm registry"]
        GenerateNotes["generate-release-notes<br/>Conventional commits"]
        CreateRelease["create-release<br/>Git tag + GH release"]
        PublishNPM["publish-npm<br/>Runtime-only package"]
    end
    
    subgraph "test.yml - Quality Assurance"
        UnitTest["Run unit tests<br/>Vitest + Coverage"]
        BuildTestImg["Build Docker test image<br/>npm run docker:test:build"]
        IntegTest["Run integration tests<br/>MSW + n8n API"]
        LintType["Lint & Typecheck<br/>ESLint + TSC"]
    end
    
    subgraph "docker-build.yml - Continuous Delivery"
        SyncVer["Sync runtime version<br/>package.runtime.json"]
        BuildStandard["build (standard)<br/>linux/amd64, linux/arm64"]
        BuildRailway["build-railway<br/>linux/amd64 only"]
        VerifyManifest["verify manifest<br/>Exponential backoff"]
    end

    subgraph "docker-build-n8n.yml - n8n Specific"
        BuildN8n["Build n8n-mcp image<br/>N8N_MODE tests"]
        HealthCheck["Test health endpoint<br/>curl /health"]
    end
    
    PushMain --> DetectVersion
    DetectVersion -->|changed| ValidateNPM
    ValidateNPM --> GenerateNotes
    ValidateNPM --> CreateRelease
    
    PushCode --> UnitTest
    PullRequest --> UnitTest
    PushCode --> BuildStandard
    TagPush --> BuildN8n
    
    subgraph "Publish Targets"
        GHCR["ghcr.io<br/>Docker Images"]
        NPMRegistry["npmjs.com<br/>NPM Package"]
        GitHubRelease["GitHub Releases<br/>Tags & Notes"]
    end
    
    BuildStandard --> GHCR
    BuildN8n --> GHCR
    PublishNPM --> NPMRegistry
    CreateRelease --> GitHubRelease
```

**Sources:** [.github/workflows/release.yml:1-25](), [.github/workflows/docker-build.yml:1-48](), [.github/workflows/test.yml:1-40](), [.github/workflows/docker-build-n8n.yml:1-43]()

---

## Testing Infrastructure

The pipeline enforces a multi-layered testing strategy to ensure reliability across documentation and management tools.

### Test Execution Strategy

Tests are split into unit and integration suites to optimize performance. Integration tests utilize a pre-built Docker image to ensure environment consistency.

| Test Type | Implementation | Command | Scope |
|-----------|----------------|---------|-------|
| **Unit** | Vitest | `npm run test:unit` | Logic, utilities, and core classes without external dependencies |
| **Docker Test Build** | Docker | `npm run docker:test:build` | Pre-builds image for integration tests to avoid registry flakiness |
| **Integration** | Vitest + MSW | `npm run test:integration` | API client, tool execution, and database interactions |
| **Linting** | ESLint | `npm run lint` | Code style and static analysis |
| **Type Check** | TSC | `npm run typecheck` | TypeScript definition validation |

**Sources:** [.github/workflows/test.yml:68-149](), [vitest.config.ts:4-33]()

### Automated Reporting

The pipeline generates detailed reports and PR comments to provide immediate feedback to developers.

1.  **Coverage Reports:** Collected using the `v8` provider and uploaded to Codecov. Coverage thresholds are enforced (e.g., 75% for lines).
2.  **Test Summaries:** `scripts/generate-test-summary.js` creates a markdown summary of results.
3.  **PR Integration:** `actions/github-script` posts test results directly to Pull Requests, updating existing comments if they exist.

**Sources:** [.github/workflows/test.yml:98-198](), [vitest.config.ts:46-51]()

---

## Release Detection and Validation

The pipeline automatically detects new releases and validates them against the public registry to prevent version conflicts.

### Release Detection Logic

The `detect-version-change` job performs a safe comparison between the current commit and its parent using `git show HEAD~1:package.json`.

```mermaid
graph LR
    HEAD["package.json (HEAD)"]
    PREV["package.json (HEAD~1)"]
    Check["Check Version Match"]
    Prerelease["Prerelease Detection<br/>(alpha|beta|rc|dev)"]
    Valid["Output: changed=true"]
    
    HEAD --> Check
    PREV --> Check
    Check -->|No Match| Prerelease
    Prerelease --> Valid
```

**Sources:** [.github/workflows/release.yml:41-81]()

### Version Validation

Before proceeding with a release, the pipeline checks the NPM registry to ensure the version has been bumped correctly. It performs a semantic version comparison to ensure the new version is strictly greater than the currently published version.

**Sources:** [.github/workflows/release.yml:83-113]()

---

## Build and Publishing Process

### Multi-Arch Docker Builds

The pipeline builds images for both `linux/amd64` and `linux/arm64` using Docker Buildx. It includes a verification step with exponential backoff to ensure multi-arch manifests are correctly propagated in the registry.

```mermaid
graph TB
    subgraph "Build Process"
        Sync["Sync runtime version<br/>package.runtime.json"]
        QEMU["Setup QEMU<br/>Cross-platform emulation"]
        Buildx["Setup Buildx<br/>BuildKit instance"]
        BuildPush["build-push-action<br/>Multi-platform build"]
    end
    
    subgraph "Verification"
        Inspect["imagetools inspect<br/>Registry verification"]
        Retry["Exponential Backoff<br/>2s, 4s, 8s, 16s"]
    end
    
    Sync --> QEMU
    QEMU --> Buildx
    Buildx --> BuildPush
    BuildPush --> Inspect
    Inspect -->|Fail| Retry
    Retry --> Inspect
```

**Sources:** [.github/workflows/docker-build.yml:63-155](), [.github/workflows/docker-build-n8n.yml:87-97]()

### n8n-Specific Image Validation

The `docker-build-n8n.yml` workflow includes a `test-image` job that performs functional verification of the built container:
1.  **Environment Check:** Verifies the container starts correctly with `N8N_MODE=true`.
2.  **Health Endpoint:** Pings `http://localhost:3000/health` to ensure the server is responding.
3.  **MCP Endpoint:** Pings `http://localhost:3000/mcp` with an `Authorization` header to verify security middleware is active.

**Sources:** [.github/workflows/docker-build-n8n.yml:99-157]()

---

## Release Automation

### Release Notes Generation

Release notes are generated using conventional commits. The `generate-release-notes` job uses scripts to compare the current version against the `PREVIOUS_TAG`.

- If no previous tag is found, it uses `scripts/generate-initial-release-notes.js`.
- Otherwise, it uses `scripts/generate-release-notes.js` to extract changes between tags.

**Sources:** [.github/workflows/release.yml:129-182]()

### Railway Integration

A specific build job handles the `Dockerfile.railway` deployment. This image is restricted to `linux/amd64` and is tagged with `-railway` suffixes in GHCR. The configuration is managed via `railway.json`, which defines persistent volume mounts for the `/app/data` directory.

**Sources:** [.github/workflows/docker-build.yml:158-225](), [railway.json:1-18]()

---

# Page: Docker Build Process

# Docker Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build-fast.yml](.github/workflows/docker-build-fast.yml)
- [.github/workflows/docker-build-n8n.yml](.github/workflows/docker-build-n8n.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.railway](Dockerfile.railway)
- [docker-compose.buildkit.yml](docker-compose.buildkit.yml)
- [docker-compose.n8n.yml](docker-compose.n8n.yml)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/n8n-mcp](docker/n8n-mcp)
- [docker/parse-config.js](docker/parse-config.js)
- [docs/N8N_DEPLOYMENT.md](docs/N8N_DEPLOYMENT.md)
- [railway.json](railway.json)
- [scripts/build-optimized.sh](scripts/build-optimized.sh)
- [scripts/test-docker-optimization.sh](scripts/test-docker-optimization.sh)
- [src/mcp/stdio-wrapper.ts](src/mcp/stdio-wrapper.ts)
- [tests/integration/docker/docker-config.test.ts](tests/integration/docker/docker-config.test.ts)
- [tests/integration/docker/docker-entrypoint.test.ts](tests/integration/docker/docker-entrypoint.test.ts)
- [tests/integration/docker/test-helpers.ts](tests/integration/docker/test-helpers.ts)

</details>



This document describes the Docker image build process for n8n-mcp, including multi-stage builds, architecture variants, optimization strategies, and CI/CD integration. For runtime deployment configuration, see **3.1. Docker Deployment**. For the broader release automation that triggers Docker builds, see **7.1. CI/CD Pipeline**.

## Overview

The n8n-mcp project uses multi-stage Docker builds to create optimized container images (~280MB compressed) with two primary variants:

- **Standard Image** (`ghcr.io/czlonkowski/n8n-mcp`): Multi-architecture (amd64/arm64) with `better-sqlite3` native compilation. [Dockerfile:1-98]()
- **Railway Image** (`ghcr.io/czlonkowski/n8n-mcp-railway`): AMD64-only, Railway-optimized with fixed UID/GID and pre-configured environment variables. [Dockerfile.railway:1-93]()

Both images bundle a pre-built SQLite database (`data/nodes.db`) containing 1,236 node definitions and 2,709 workflow templates. The build process uses `node:22-alpine` as the base image and compiles TypeScript using `tsconfig.build.json`. [Dockerfile:24-24](), [Dockerfile:50-50]()

Sources: [Dockerfile:1-98](), [Dockerfile.railway:1-93](), [railway.json:1-19]()

## Multi-Stage Build Architecture

### Standard Dockerfile Multi-Stage Build

The standard build process separates the heavy TypeScript compilation environment from the lean runtime environment.

```mermaid
graph TB
    subgraph "Stage 1: builder - TS Compilation"
        S1_Base["FROM node:22-alpine AS builder"]
        S1_MinimalPkg["RUN echo '{}' > package.json"]
        S1_BuildDeps["npm install --no-save:<br/>typescript, @modelcontextprotocol/sdk,<br/>n8n-workflow, openai, zod"]
        S1_Source["COPY src ./src"]
        S1_Compile["RUN npx tsc -p tsconfig.build.json"]
        S1_Output["Output: dist/ directory"]
        
        S1_Base --> S1_MinimalPkg
        S1_MinimalPkg --> S1_BuildDeps
        S1_BuildDeps --> S1_Source
        S1_Source --> S1_Compile
        S1_Compile --> S1_Output
    end
    
    subgraph "Stage 2: runtime - Production Image"
        S2_Base["FROM node:22-alpine AS runtime"]
        S2_RuntimePkg["COPY package.runtime.json package.json"]
        S2_NativeBuild["apk add python3 make g++<br/>npm install --production<br/>apk del python3 make g++"]
        S2_CopyDist["COPY --from=builder /app/dist ./dist"]
        S2_CopyData["COPY data/nodes.db ./data/"]
        S2_Scripts["COPY docker/docker-entrypoint.sh<br/>RUN chmod +x"]
        S2_User["RUN adduser nodejs<br/>USER nodejs"]
        
        S2_Base --> S2_RuntimePkg
        S2_RuntimePkg --> S2_NativeBuild
        S2_NativeBuild --> S2_CopyDist
        S1_Output -.->|"Multi-stage copy"| S2_CopyDist
        S2_CopyDist --> S2_CopyData
        S2_CopyData --> S2_Scripts
        S2_Scripts --> S2_User
    end
```

Sources: [Dockerfile:1-98]()

### Builder Stage (Compilation)

The builder stage creates a minimal environment to compile the source code without polluting the final image with `devDependencies`. It explicitly installs `openai` and `zod` as they are required for TypeScript compilation of template metadata modules. [Dockerfile:11-18]()

### Runtime Stage (Optimization)

The runtime stage focuses on image size and performance. It uses `package.runtime.json` instead of the full `package.json` to ensure only necessary production dependencies are installed. [Dockerfile:34-35]()

**Native SQLite Compilation:**
To prevent memory leaks associated with WASM-based SQLite (`sql.js`), the build process compiles `better-sqlite3` natively. It temporarily installs build tools (`python3`, `make`, `g++`), performs the installation, and then purges the tools to save ~150MB. [Dockerfile:37-43]()

Sources: [Dockerfile:34-43](), [Dockerfile.railway:35-41]()

## Build Variants

### Standard vs Railway Dockerfile Differences

| Feature | Standard (`Dockerfile`) | Railway (`Dockerfile.railway`) |
| :--- | :--- | :--- |
| **Architecture** | `amd64`, `arm64` | `amd64` only |
| **User ID** | Randomized hash-based UID/GID | Fixed (1001) |
| **Default Mode** | `stdio` | `http` |
| **Env Defaults** | Minimal | `TRUST_PROXY=1`, `HOST=0.0.0.0`, `CORS_ORIGIN="*"` |
| **Entrypoint CMD** | `node dist/mcp/index.js` | `node dist/mcp/index.js --http` |

Sources: [Dockerfile:66-79](), [Dockerfile.railway:66-85]()

## CI/CD Pipeline Integration

The build process is automated via GitHub Actions, supporting multi-architecture manifests and automated versioning.

### Multi-Architecture Build Workflow

The `docker-build.yml` workflow uses `docker/setup-qemu-action` to enable ARM64 builds on AMD64 runners. [.github/workflows/docker-build.yml:80-86]()

```mermaid
graph LR
    subgraph "GitHub Actions Runner (AMD64)"
        QEMU["QEMU (ARM64 Emulation)"]
        Buildx["Docker Buildx"]
    end
    
    subgraph "Multi-Arch Build"
        AMD_Build["Build linux/amd64<br/>(Native)"]
        ARM_Build["Build linux/arm64<br/>(Emulated)"]
    end
    
    Registry["ghcr.io/czlonkowski/n8n-mcp"]
    
    QEMU --> Buildx
    Buildx --> AMD_Build
    Buildx --> ARM_Build
    AMD_Build --> Registry
    ARM_Build --> Registry
```

Sources: [.github/workflows/docker-build.yml:80-114]()

### Manifest Verification

The CI pipeline includes a verification step with exponential backoff to ensure that both `amd64` and `arm64` architectures are correctly pushed to the registry before the job completes. [.github/workflows/docker-build.yml:122-155]()

Sources: [.github/workflows/docker-build.yml:122-155]()

## Entrypoint and Runtime Configuration

The `docker-entrypoint.sh` script acts as the bridge between the Docker environment and the Node.js application.

### Configuration Loading

The entrypoint performs the following sequence:
1. **JSON Config Parsing**: If `/app/config.json` exists, it uses `docker/parse-config.js` to export these values as environment variables. [docker/docker-entrypoint.sh:4-8]()
2. **Database Initialization**: It checks for the existence of `nodes.db`. If missing, it triggers `dist/scripts/rebuild.js` using `flock` to prevent race conditions during multi-container startup. [docker/docker-entrypoint.sh:54-108]()
3. **Privilege Dropping**: If started as root, it fixes permissions on the data directory and uses `su-exec` to drop privileges to the `nodejs` user. [docker/docker-entrypoint.sh:111-147]()
4. **Signal Propagation**: It uses `exec` to replace the shell process with the Node.js process, ensuring signals (like `SIGTERM`) are received by the application. [docker/docker-entrypoint.sh:162-187]()

Sources: [docker/docker-entrypoint.sh:4-187](), [docker/parse-config.js:1-50]()

### Stdio Mode Safety

When running in `stdio` mode, the entrypoint utilizes `dist/mcp/stdio-wrapper.js`. This wrapper is critical for Docker environments as it intercepts `process.stdout.write` to ensure only valid JSON-RPC messages reach the host, redirecting any logs or native module output to `stderr` to prevent protocol corruption. [src/mcp/stdio-wrapper.ts:54-71]()

Sources: [docker/docker-entrypoint.sh:164-178](), [src/mcp/stdio-wrapper.ts:1-142]()

## Build Optimization Summary

| Optimization | Implementation | Result |
| :--- | :--- | :--- |
| **Base Image** | `node:22-alpine` | Minimal OS footprint |
| **Multi-Stage** | Separate `builder` stage | No build tools in production |
| **Native Build** | Temporary `apk add` for `better-sqlite3` | No WASM overhead, 280MB total size |
| **Layer Caching** | `--mount=type=cache,target=/root/.npm` | Faster CI builds |
| **Pre-built DB** | `COPY data/nodes.db` | Instant startup, no runtime fetching |

Sources: [Dockerfile:1-98](), [Dockerfile:13-18](), [docs/N8N_DEPLOYMENT.md:98-104]()

---

# Page: NPM Publishing

# NPM Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/n8n-mcp-tester.md](.claude/agents/n8n-mcp-tester.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/mcp/tools-documentation.d.ts.map](dist/mcp/tools-documentation.d.ts.map)
- [dist/mcp/tools-documentation.js](dist/mcp/tools-documentation.js)
- [dist/mcp/tools-documentation.js.map](dist/mcp/tools-documentation.js.map)
- [docs/DEPENDENCY_UPDATES.md](docs/DEPENDENCY_UPDATES.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [scripts/publish-npm-quick.sh](scripts/publish-npm-quick.sh)
- [scripts/publish-npm.sh](scripts/publish-npm.sh)
- [scripts/update-and-publish-prep.sh](scripts/update-and-publish-prep.sh)
- [scripts/update-n8n-deps.js](scripts/update-n8n-deps.js)

</details>



This document describes the npm registry publication process for `n8n-mcp`, including package preparation, dependency management, `package.json` transformation, and the automated release preparation scripts.

---

## Overview

The npm publishing process transforms the development repository into a distributable package by:
- Separating heavy development dependencies from lightweight runtime dependencies using `package.runtime.json` [package.runtime.json:1-25]().
- Syncing versions across multiple configuration files [package.json:100-101]().
- Automating the update of upstream n8n dependencies [scripts/update-n8n-deps.js:12-18]().
- Creating a temporary build environment that excludes non-production files [scripts/publish-npm.sh:37-40]().

The published package `n8n-mcp` is executable globally via `npx n8n-mcp` [package.json:14-16]() or can be imported as a library.

**Sources:** [package.json:1-107](), [scripts/publish-npm.sh:1-107]()

---

## Package Structure Transformation

### File Selection Process

The repository uses a whitelist approach during the publish script to ensure only production-necessary files are included in the final npm bundle.

Title: NPM Package File Selection and Copying
```mermaid
graph TB
    subgraph "Development_Repository"
        [DevFiles] -- "src/**/*.ts, tests/, .github/"
        [BuildArtifacts] -- "dist/**/*.js, dist/**/*.d.ts"
        [DataFiles] -- "data/nodes.db"
        [Docs] -- "README.md, LICENSE, .env.example"
        [RuntimePkg] -- "package.runtime.json"
    end
    
    subgraph "npm-publish-temp_Directory"
        [ProdDist] -- "dist/"
        [ProdData] -- "data/"
        [ProdDocs] -- "README.md, LICENSE"
        [FinalPkg] -- "package.json"
    end
    
    [BuildArtifacts] -->|"cp -r"| [ProdDist]
    [DataFiles] -->|"cp -r"| [ProdData]
    [Docs] -->|"cp"| [ProdDocs]
    [RuntimePkg] -->|"cp + transform"| [FinalPkg]
    
    [DevFiles] -.->|"excluded"| [X_Exclusion]
```

**File Selection Rules:**

| Included | Excluded | Reason |
|----------|----------|--------|
| `dist/**/*` | `src/**/*` | Compiled JavaScript and type definitions only [package.json:127]() |
| `data/nodes.db` | `tests/**/*` | The 100MB+ SQLite node database [package.json:129](), [data/nodes.db:1-107]() |
| `README.md`, `LICENSE` | `.github/**/*` | User-facing documentation [package.json:133-134]() |
| `.env.example` | `scripts/**/*` | Configuration template [package.json:132]() |
| `package.runtime.json` | Original `package.json` | Base for production metadata [scripts/publish-npm.sh:51-53]() |

**Sources:** [package.json:126-135](), [scripts/publish-npm.sh:42-53]()

---

## Runtime vs Development Dependencies

### Two-Package Strategy

The project maintains a strict separation between the development environment (containing heavy n8n source packages) and the lightweight runtime.

Title: Dependency Separation Strategy
```mermaid
graph LR
    subgraph "package.json_Development"
        [DevDeps] -- "n8n-nodes-base, n8n-core, vitest, typescript"
    end
    
    subgraph "package.runtime.json_Production"
        [RuntimeDeps] -- "@modelcontextprotocol/sdk, sql.js, express, axios"
    end
    
    [DevDeps] -->|"npm install"| [DevInstall] -- "Full Node Modules (~1GB+)"
    [RuntimeDeps] -->|"npm install n8n-mcp"| [ProdInstall] -- "Runtime Node Modules (~50MB)"
```

**Key Differences:**

| Aspect | `package.json` | `package.runtime.json` |
|--------|--------------|----------------------|
| **Purpose** | Development, Testing, DB Rebuild | Production execution |
| **n8n Dependencies** | Included (for DB rebuild) [package.json:21-23]() | Excluded (uses local DB) |
| **SQLite Adapter** | `better-sqlite3` (optional) [package.json:58]() | `sql.js` (standard) [package.runtime.json:14]() |
| **SDK Version** | `1.28.0` [package.json:12]() | `1.20.1` [package.runtime.json:7]() |
| **Build Tools** | Included (Vitest, TSC) [package.json:18, 53]() | Excluded |

**Sources:** [package.json:11-59](), [package.runtime.json:1-25]()

---

## Package.json Transformation

### Metadata Injection Process

During the publish preparation, the `package.runtime.json` is transformed into the final `package.json` via an inline Node.js script.

Title: Package Metadata Transformation Sequence
```mermaid
sequenceDiagram
    participant S as "publish-npm.sh"
    participant R as "package.runtime.json"
    participant N as "Node.js Process"
    participant F as "Final package.json"
    
    S->>R: Copy to temp dir
    S->>N: Execute transformation [scripts/publish-npm.sh:58]
    N->>R: Read content
    N->>N: Inject metadata (name, bin, repository)
    N->>N: Set main = 'dist/index.js' [scripts/publish-npm.sh:62]
    N->>N: Set bin = 'dist/mcp/stdio-wrapper.js' [scripts/publish-npm.sh:71]
    N->>N: Delete 'private' flag [scripts/publish-npm.sh:80]
    N->>F: Write final file
```

**Key Transformations:**

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"n8n-mcp"` | Registry identifier [scripts/publish-npm.sh:60]() |
| `bin` | `"./dist/mcp/stdio-wrapper.js"` | Standard entry for MCP clients [scripts/publish-npm.sh:71]() |
| `exports` | `require` / `import` mapping | Dual-module support [scripts/publish-npm.sh:64-70]() |
| `files` | `['dist/**/*', 'data/nodes.db', ...]` | Explicit file inclusion [scripts/publish-npm.sh:78]() |

**Sources:** [scripts/publish-npm.sh:58-82](), [package.json:14-16]()

---

## Version Synchronization

### Automated Versioning Strategy

The repository uses `package.json` as the source of truth. Versioning follows **Semantic Versioning (SemVer)** [CHANGELOG.md:6]().

**Synchronization Mechanisms:**
- **Sync Script:** `npm run sync:runtime-version` executes `scripts/sync-runtime-version.js` to ensure `package.runtime.json` matches the main version [package.json:100]().
- **Update Prep:** `scripts/update-and-publish-prep.sh` automates the `npm version patch` and README badge updates [scripts/update-and-publish-prep.sh:88-96]().

**Upstream Synchronization:**
The `N8nDependencyUpdater` class resolves the set of n8n sub-package versions compatible with the current `n8n@latest` release to prevent downgrades [scripts/update-n8n-deps.js:42-50]().

**Sources:** [scripts/update-and-publish-prep.sh:82-101](), [scripts/update-n8n-deps.js:12-32](), [CHANGELOG.md:1-10]()

---

## Publication Workflow

### Complete Preparation Pipeline

Title: Release and NPM Publication Flow
```mermaid
graph TB
    subgraph "Update_Phase"
        [UpdateCheck] -- "npm run update:n8n:check"
        [UpdateDeps] -- "npm run update:n8n"
    end
    
    subgraph "Validation_Phase"
        [RunTests] -- "npm test (1,182 tests)"
        [Validate] -- "npm run validate"
        [Build] -- "npm run build"
    end
    
    subgraph "Packaging_Phase"
        [BumpVersion] -- "npm version patch"
        [SyncRuntime] -- "npm run sync:runtime-version"
        [PrepPublish] -- "scripts/publish-npm.sh"
    end
    
    [UpdateCheck] --> [UpdateDeps]
    [UpdateDeps] --> [RunTests]
    [RunTests] --> [Validate]
    [Validate] --> [Build]
    [Build] --> [BumpVersion]
    [BumpVersion] --> [SyncRuntime]
    [SyncRuntime] --> [PrepPublish]
```

**Publication Commands:**
1. **Full Preparation:** `npm run update:all` runs the entire pipeline including tests and version bumping [package.json:103]().
2. **NPM Preparation:** `npm run prepare:publish` creates the `npm-publish-temp` directory [package.json:102]().
3. **Quick Publish:** `scripts/publish-npm-quick.sh` allows for rapid iteration by skipping the full test suite [scripts/publish-npm-quick.sh:1-10]().

**Sources:** [scripts/update-and-publish-prep.sh:1-192](), [scripts/publish-npm.sh:1-107](), [package.json:100-106]()

---

## Release Notes Generation

Release notes are maintained in `CHANGELOG.md` following the "Keep a Changelog" format [CHANGELOG.md:5]().

1. **Manual Documentation:** Notable changes are categorized under `Fixed`, `Changed`, and `Added` [CHANGELOG.md:12, 38, 58]().
2. **Automated Commit Messages:** The `update-and-publish-prep.sh` script generates detailed commit messages including node counts from the database [scripts/update-and-publish-prep.sh:135-158]().
3. **Database Metrics:** The script queries `data/nodes.db` to report the exact number of nodes and templates included in the release [scripts/update-and-publish-prep.sh:111-133]().

**Sources:** [CHANGELOG.md:1-43](), [scripts/update-and-publish-prep.sh:135-158]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CLAUDE.md](CLAUDE.md)
- [MEMORY_N8N_UPDATE.md](MEMORY_N8N_UPDATE.md)
- [N8N_HTTP_STREAMABLE_SETUP.md](N8N_HTTP_STREAMABLE_SETUP.md)
- [docs/HTTP_DEPLOYMENT.md](docs/HTTP_DEPLOYMENT.md)
- [docs/README_CLAUDE_SETUP.md](docs/README_CLAUDE_SETUP.md)
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/community/documentation-generator.ts](src/community/documentation-generator.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/scripts/generate-community-docs.ts](src/scripts/generate-community-docs.ts)
- [src/scripts/rebuild.ts](src/scripts/rebuild.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)
- [tests/integration/ci/database-population.test.ts](tests/integration/ci/database-population.test.ts)
- [tests/integration/database/node-fts5-search.test.ts](tests/integration/database/node-fts5-search.test.ts)
- [tests/integration/mcp-protocol/basic-connection.test.ts](tests/integration/mcp-protocol/basic-connection.test.ts)
- [tests/integration/msw-setup.test.ts](tests/integration/msw-setup.test.ts)
- [tests/integration/setup/integration-setup.ts](tests/integration/setup/integration-setup.ts)
- [tests/setup/msw-setup.ts](tests/setup/msw-setup.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This guide covers the development workflow for contributing to n8n-mcp, including testing infrastructure, database maintenance, and the process for adding new MCP tools. It serves as a high-level entry point for engineers looking to extend the server's capabilities.

For deployment configuration, see [Configuration](#6). For build automation and CI/CD, see [Build and Release](#7).

---

## Development Environment Setup

### Prerequisites

- **Node.js**: ≥18.0.0 (Targeting Node 20 in CI) [vitest.config.ts:70](), [.github/workflows/test.yml:49]()
- **npm**: Standard package manager
- **Git**: Version control

### Initial Setup

```bash
# Clone repository
git clone https://github.com/czlonkowski/n8n-mcp.git
cd n8n-mcp

# Install dependencies
npm install

# Build TypeScript (required for first run)
npm run build

# Initialize/rebuild database
npm run rebuild
```

The `rebuild` script [src/scripts/rebuild.ts:16-25]() extracts node metadata from the installed n8n packages to populate the local SQLite knowledge base.

**Sources:** [CLAUDE.md:81-83](), [vitest.config.ts:69-71](), [src/scripts/rebuild.ts:16-25]()

---

## Project Structure and Entity Mapping

The following diagram maps natural language concepts to the specific code entities that implement them.

### System Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        DocSearch["Documentation Search"]
        WorkflowVal["Workflow Validation"]
        N8nMgmt["n8n Management"]
        DB["Knowledge Base"]
    end

    subgraph "Code Entity Space"
        N8NServer["N8NDocumentationMCPServer<br/>(src/mcp/server.ts)"]
        NodeRepo["NodeRepository<br/>(src/database/node-repository.ts)"]
        WfValidator["WorkflowValidator<br/>(src/services/workflow-validator.ts)"]
        ApiClient["N8nApiClient<br/>(src/services/n8n-api-client.ts)"]
        Schema["schema.sql<br/>(src/database/schema.sql)"]
        HttpServer["SingleSessionHTTPServer<br/>(src/http-server-single-session.ts)"]
    end

    DocSearch --> N8NServer
    N8NServer --> NodeRepo
    NodeRepo --> Schema
    
    WorkflowVal --> WfValidator
    WfValidator --> NodeRepo
    
    N8nMgmt --> ApiClient
    N8NServer --> ApiClient
    
    HttpServer --> N8NServer
```

**Sources:** [CLAUDE.md:121-145](), [src/mcp/server.ts:3](), [src/http-server-single-session.ts:124]()

---

## Testing Infrastructure

n8n-mcp employs a comprehensive testing suite divided into unit and integration tests, using **Vitest** as the primary runner [vitest.config.ts:4-7]().

- **Unit Tests**: Focus on isolated logic in `services/` and `parsers/`. These run without external API dependencies [CLAUDE.md:87]().
- **Integration Tests**: Test actual MCP tool execution and n8n API interactions. These often use **MSW (Mock Service Worker)** to simulate n8n instance responses [.github/workflows/test.yml:86-89]().
- **CI Validation**: A specific test suite ensures the committed `data/nodes.db` is healthy and FTS5 indices are synchronized [tests/integration/ci/database-population.test.ts:25-34]().
- **Coverage**: The project maintains a threshold of 75% for lines and functions [vitest.config.ts:46-51]().

For detailed mocking strategies and test utilities, see **[Testing Infrastructure](#8.1)**.

**Sources:** [vitest.config.ts:4-61](), [.github/workflows/test.yml:68-96](), [tests/integration/ci/database-population.test.ts:25-54]()

---

## Database Maintenance

The system relies on a pre-populated SQLite database (`data/nodes.db`) containing metadata for over 1,200 nodes and 2,700 templates.

### Data Flow Architecture

```mermaid
graph LR
    subgraph "External Sources"
        NPM["NPM Packages<br/>(n8n-nodes-base)"]
        N8nIO["n8n.io<br/>(Templates API)"]
        Community["NPM Registry<br/>(Community Nodes)"]
    end

    subgraph "Extraction Scripts"
        Loader["node-loader.ts"]
        TFetcher["template-fetcher.ts"]
        CGenerator["generate-community-docs.ts"]
    end

    subgraph "Storage"
        SQLite["nodes.db<br/>(FTS5 Enabled)"]
    end

    NPM --> Loader
    N8nIO --> TFetcher
    Community --> CGenerator
    Loader --> SQLite
    TFetcher --> SQLite
    CGenerator --> SQLite
```

The update process requires careful preservation of community node metadata (READMEs and AI summaries) before rebuilding the base node table [MEMORY_N8N_UPDATE.md:7-13]().

For details on FTS5 index maintenance and community node fetching, see **[Database Maintenance](#8.2)**.

**Sources:** [CLAUDE.md:128-138](), [MEMORY_N8N_UPDATE.md:7-13](), [src/scripts/rebuild.ts:132-134]()

---

## Dependency Management

The project uses a dual-package strategy to keep the production runtime lightweight.
- `package.json`: Contains all development dependencies, including the heavy n8n core packages required for database rebuilding.
- `package.runtime.json`: A stripped-down version for production deployments [CLAUDE.md:107-108]().

The project supports both `better-sqlite3` (native) and `sql.js` (WebAssembly) via a universal `database-adapter.ts` to ensure compatibility across different environments [CLAUDE.md:24]().

For the strategy on handling native dependencies, see **[Dependency Management](#8.3)**.

**Sources:** [CLAUDE.md:24](), [src/scripts/rebuild.ts:6](), [vitest.config.ts:35]()

---

## Validation Profiles and Modes

The validation engine supports multiple **Profiles** (Strict, Runtime, AI-Friendly, Minimal) and **Modes** (Full, Operation, Minimal). This allows the AI to validate workflows incrementally during the creation process without triggering "missing field" errors for nodes that haven't been configured yet.

For a deep dive into `EnhancedConfigValidator` and operation-aware filtering, see **[Validation Profiles and Modes](#8.4)**.

**Sources:** [CLAUDE.md:29-35](), [src/mcp/server.ts:141-145]()

---

## Adding New Tools

New MCP tools are added by defining their schema in `src/mcp/tools.ts` and implementing a handler in the `N8NDocumentationMCPServer`.

### Tool Implementation Workflow

1. **Define Schema**: Add the tool's name, description, and Zod/JSON schema to `src/mcp/tools.ts`.
2. **Implement Handler**: Create the logic in a dedicated service or within `server.ts`.
3. **Register**: Map the tool name to the handler in the `executeTool` method [src/mcp/server.ts:123-135]().

For a step-by-step tutorial on response formatting and argument validation, see **[Adding New Tools](#8.5)**.

**Sources:** [CLAUDE.md:63-65](), [src/mcp/server.ts:123-135]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [scripts/export-webhook-workflows.ts](scripts/export-webhook-workflows.ts)
- [tests/integration/database/performance.test.ts](tests/integration/database/performance.test.ts)
- [tests/integration/mcp-protocol/basic-connection.test.ts](tests/integration/mcp-protocol/basic-connection.test.ts)
- [tests/integration/mcp-protocol/error-handling.test.ts](tests/integration/mcp-protocol/error-handling.test.ts)
- [tests/integration/mcp-protocol/performance.test.ts](tests/integration/mcp-protocol/performance.test.ts)
- [tests/integration/mcp-protocol/protocol-compliance.test.ts](tests/integration/mcp-protocol/protocol-compliance.test.ts)
- [tests/integration/mcp-protocol/session-management.test.ts](tests/integration/mcp-protocol/session-management.test.ts)
- [tests/integration/mcp-protocol/test-helpers.ts](tests/integration/mcp-protocol/test-helpers.ts)
- [tests/integration/mcp-protocol/tool-invocation.test.ts](tests/integration/mcp-protocol/tool-invocation.test.ts)
- [tests/integration/msw-setup.test.ts](tests/integration/msw-setup.test.ts)
- [tests/integration/n8n-api/test-connection.ts](tests/integration/n8n-api/test-connection.ts)
- [tests/integration/n8n-api/utils/cleanup-helpers.ts](tests/integration/n8n-api/utils/cleanup-helpers.ts)
- [tests/integration/n8n-api/utils/credentials.ts](tests/integration/n8n-api/utils/credentials.ts)
- [tests/integration/n8n-api/utils/n8n-client.ts](tests/integration/n8n-api/utils/n8n-client.ts)
- [tests/integration/setup/integration-setup.ts](tests/integration/setup/integration-setup.ts)
- [tests/setup/global-setup.ts](tests/setup/global-setup.ts)
- [tests/setup/msw-setup.ts](tests/setup/msw-setup.ts)
- [tests/setup/test-env.ts](tests/setup/test-env.ts)
- [tests/unit/utils/database-utils.test.ts](tests/unit/utils/database-utils.test.ts)
- [tests/utils/assertions.ts](tests/utils/assertions.ts)
- [tests/utils/data-generators.ts](tests/utils/data-generators.ts)
- [tests/utils/test-helpers.ts](tests/utils/test-helpers.ts)
- [vitest.config.integration.ts](vitest.config.integration.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This document describes the testing infrastructure for n8n-mcp, including test organization, frameworks, mocking strategies, test utilities, and execution procedures. The project employs a multi-layered testing strategy encompassing unit tests, integration tests (including MCP protocol compliance), and performance benchmarks.

---

## Test Organization

The test suite is organized into three primary categories, supported by specialized setup and utility modules:

```
tests/
├── unit/                # Component-level isolation tests
│   ├── services/        # Logic-heavy service tests
│   └── mcp/             # MCP handler logic tests
├── integration/         # Multi-component and protocol tests
│   ├── database/        # SQLite, FTS5, and performance tests
│   ├── mcp-protocol/    # MCP SDK and transport compliance
│   └── n8n-api/         # Real n8n instance interaction tests
├── setup/               # Environment and framework configuration
│   ├── test-env.ts      # Env var loader and defaults
│   ├── global-setup.ts  # Vitest global hooks
│   └── msw-setup.ts     # Mock Service Worker configuration
└── utils/               # Shared test helpers and generators
```

**Sources:** [.github/workflows/test.yml:67-87](), [vitest.config.ts:34-45](), [tests/setup/test-env.ts:110-112]()

---

## Testing Technology Stack

### Core Framework: Vitest
The project uses **Vitest** for its test runner, configured to run in a Node.js environment with thread-based parallelism.

- **Global Configuration**: `vitest.config.ts` defines the test environment, coverage thresholds, and setup files. [vitest.config.ts:4-13]()
- **Parallelism**: Controlled via `TEST_MAX_WORKERS` (default: 4) to balance speed and stability. [vitest.config.ts:16-21]()
- **Coverage**: Uses the `v8` provider with strict thresholds (75% Lines/Functions/Statements, 70% Branches). [vitest.config.ts:29-51]()

### Mocking and Environment
- **MSW (Mock Service Worker)**: Intercepts network requests to simulate n8n API responses during unit and some integration tests. [tests/setup/test-env.ts:106-107]()
- **TestableN8NMCPServer**: A specialized helper class that wraps the `N8NDocumentationMCPServer` for protocol-level testing using `InMemoryTransport`. [tests/integration/mcp-protocol/test-helpers.ts:13-32]()
- **Shared Database Singleton**: Integration tests utilize a shared database instance to prevent resource leaks, but reset the path specifically for test isolation. [tests/integration/mcp-protocol/test-helpers.ts:25-26]()

---

## Test Environment Lifecycle

The testing environment is managed by `loadTestEnvironment`, which ensures consistent configuration across local and CI environments by loading `.env`, `.env.test`, and `.env.test.local` in sequence.

```mermaid
graph TD
    ["Start Test Run"] --> ["loadTestEnvironment()"]
    ["loadTestEnvironment()"] --> ["Load .env.test"]
    ["Load .env.test"] --> ["Set setTestDefaults()"]
    ["Set setTestDefaults()"] --> ["validateTestEnvironment()"]
    
    subgraph "Defaults Configuration"
        D1["NODE_DB_PATH = :memory:"]
        D2["MSW_ENABLED = true"]
        D3["LOG_LEVEL = error"]
        D4["WEBHOOK_SECURITY_MODE = permissive"]
    end
    
    ["validateTestEnvironment()"] --> |"Success"| ["Vitest Initialization"]
    ["validateTestEnvironment()"] --> |"Failure"| ["Throw Configuration Error"]
```

**Sources:** [tests/setup/test-env.ts:13-57](), [tests/setup/test-env.ts:62-156]()

---

## Integration Testing: MCP Protocol

Integration tests verify that the server adheres to the Model Context Protocol (MCP) using the official `@modelcontextprotocol/sdk`.

### Protocol Compliance Components
The `TestableN8NMCPServer` manages the lifecycle of a real MCP server instance within the test process:

1.  **Transport Pairing**: Uses `InMemoryTransport.createLinkedPair()` to connect a test client to the server. [tests/integration/mcp-protocol/tool-invocation.test.ts:14-15]()
2.  **Handler Verification**: Ensures `InitializeRequestSchema`, `ListToolsRequestSchema`, and `CallToolRequestSchema` are correctly implemented. [tests/integration/mcp-protocol/test-helpers.ts:50-107]()
3.  **SDK Compliance**: MCP SDK 1.27+ enforces single-connection per Protocol instance. `TestableN8NMCPServer` creates a fresh `Server` for every `connectToTransport` call to ensure reliability. [tests/integration/mcp-protocol/test-helpers.ts:125-138]()

### Code Entity Association (MCP Space)

```mermaid
sequenceDiagram
    participant C as "MCP Client (SDK)"
    participant T as "InMemoryTransport"
    participant S as "TestableN8NMCPServer"
    participant H as "CallToolHandler (setupHandlers)"
    participant E as "N8NDocumentationMCPServer"

    C->>T: "callTool({name: 'search_nodes', ...})"
    T->>S: "Request Dispatched"
    S->>H: "server.setRequestHandler(CallToolRequestSchema)"
    H->>E: "mcpServer.executeTool(name, arguments)"
    E-->>H: "Raw Result"
    H-->>S: "Wrapped MCP JSON-RPC 2.0 Content"
    S-->>T: "Response"
    T-->>C: "Tool Result"
```

**Sources:** [tests/integration/mcp-protocol/test-helpers.ts:82-94](), [tests/integration/mcp-protocol/protocol-compliance.test.ts:38-44]()

---

## Database and Performance Testing

Performance benchmarks ensure that the SQLite/FTS5 implementation scales efficiently, particularly for the large node knowledge base.

### Performance Thresholds
Tests enforce sub-linear scaling for bulk operations and millisecond-level response times for search.

| Operation Type | Threshold (Local) | Threshold (CI) | File Reference |
| :--- | :--- | :--- | :--- |
| Search Nodes (FTS5) | < 50ms | < 100ms | [tests/integration/database/performance.test.ts:99-100]() |
| Concurrent Reads | < 1ms/read | < 2ms/read | [tests/integration/database/performance.test.ts:132-134]() |
| Tool Invocation | < 12ms | < 20ms | [tests/integration/mcp-protocol/performance.test.ts:59-60]() |
| Concurrent Requests | < 10ms/req | < 25ms/req | [tests/integration/mcp-protocol/performance.test.ts:153-154]() |

### Data Generation Utilities
`TestDataGenerator` populates the database with realistic node and template data to test index efficiency. [tests/integration/database/performance.test.ts:6-8]()

---

## Mocking and Cleanup Strategies

### Network Mocking (MSW)
The `msw-setup.ts` file configures handlers for the n8n API. MSW is enabled by default for unit tests but often disabled for full protocol integration tests to test the `TestableN8NMCPServer` isolation. [tests/integration/mcp-protocol/session-management.test.ts:12-13]()

### Real n8n API Integration
For tests requiring a real n8n instance, `cleanup-helpers.ts` provides strategies to prevent resource leakage:
- **`cleanupOrphanedWorkflows`**: Deletes workflows tagged with `mcp-integration-test` or prefixed with `[MCP-TEST]`. [tests/integration/n8n-api/utils/cleanup-helpers.ts:25-78]()
- **`cleanupOldExecutions`**: Removes execution history older than 24 hours. [tests/integration/n8n-api/utils/cleanup-helpers.ts:109-154]()

### Database Isolation
Integration tests use `TestDatabase` to initialize a temporary database file (`performance-test.db`) with FTS5 enabled, ensuring no interference with the development database. [tests/integration/database/performance.test.ts:19-21]()

---

## CI/CD Pipeline Integration

The test suite is executed on every push and pull request via GitHub Actions [`.github/workflows/test.yml`]().

1.  **Environment Verification**: Checks for `.env.test` presence and logs metadata. [.github/workflows/test.yml:59-66]()
2.  **Unit Tests**: Executes first with coverage collection. [.github/workflows/test.yml:68-71]()
3.  **Docker Build**: Pre-builds the test image to avoid intermittent registry failures during integration steps. [.github/workflows/test.yml:80-83]()
4.  **Integration Tests**: Runs separately with real/mocked API credentials. [.github/workflows/test.yml:86-96]()
5.  **Artifact Generation**: JUnit reports and LCOV coverage are uploaded for 30 days. [.github/workflows/test.yml:108-129]()

---

## Code Entity Map: Testing Infrastructure

```mermaid
classDiagram
    class TestableN8NMCPServer {
        -mcpServer: N8NDocumentationMCPServer
        -server: Server
        -transports: Set~Transport~
        +initialize()
        +connectToTransport(transport)
        +close()
    }
    class PerformanceMonitor {
        +start(label)
        +getStats(label)
        +clear()
    }
    class TestDatabase {
        +initialize()
        +cleanup()
    }
    class N8nTestCredentials {
        +url: string
        +apiKey: string
        +webhookUrls: object
    }

    TestableN8NMCPServer --> N8NDocumentationMCPServer : "wraps for testing"
    TestableN8NMCPServer ..> InMemoryTransport : "uses for SDK compliance"
    PerformanceMonitor ..> TestDatabase : "monitors query speed"
    N8nTestCredentials ..> getN8nCredentials : "loaded via"
```

**Sources:** [tests/integration/mcp-protocol/test-helpers.ts:13-32](), [tests/integration/database/performance.test.ts:10-25](), [tests/integration/n8n-api/utils/credentials.ts:15-29]()

---

# Page: Database Maintenance

# Database Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEMORY_N8N_UPDATE.md](MEMORY_N8N_UPDATE.md)
- [N8N_HTTP_STREAMABLE_SETUP.md](N8N_HTTP_STREAMABLE_SETUP.md)
- [scripts/process-batch-metadata.ts](scripts/process-batch-metadata.ts)
- [src/community/documentation-generator.ts](src/community/documentation-generator.ts)
- [src/database/migrations/add-workflow-versions-instance-id.ts](src/database/migrations/add-workflow-versions-instance-id.ts)
- [src/database/node-repository.ts](src/database/node-repository.ts)
- [src/database/schema.sql](src/database/schema.sql)
- [src/database/shared-database.ts](src/database/shared-database.ts)
- [src/mcp/tool-docs/templates/index.ts](src/mcp/tool-docs/templates/index.ts)
- [src/mcp/tool-docs/workflow_management/n8n-workflow-versions.ts](src/mcp/tool-docs/workflow_management/n8n-workflow-versions.ts)
- [src/scripts/fetch-templates-robust.ts](src/scripts/fetch-templates-robust.ts)
- [src/scripts/fetch-templates.ts](src/scripts/fetch-templates.ts)
- [src/scripts/generate-community-docs.ts](src/scripts/generate-community-docs.ts)
- [src/scripts/rebuild.ts](src/scripts/rebuild.ts)
- [src/services/workflow-versioning-service.ts](src/services/workflow-versioning-service.ts)
- [src/templates/template-fetcher.ts](src/templates/template-fetcher.ts)
- [src/templates/template-repository.ts](src/templates/template-repository.ts)
- [src/templates/template-service.ts](src/templates/template-service.ts)
- [tests/integration/ci/database-population.test.ts](tests/integration/ci/database-population.test.ts)
- [tests/integration/database/node-fts5-search.test.ts](tests/integration/database/node-fts5-search.test.ts)
- [tests/unit/database/shared-database.test.ts](tests/unit/database/shared-database.test.ts)

</details>



## Purpose and Scope

This page covers maintenance operations for the `nodes.db` SQLite database, including rebuilding from external sources, managing community nodes, maintaining FTS5 search indexes, and schema updates. These operations ensure the 1,236 node knowledge base and 2,709 template database remain synchronized with n8n's ecosystem.

Database maintenance involves:
- Rebuilding `nodes.db` using the `rebuild` script.
- Syncing community nodes via `fetch:community` (integrated into rebuild).
- Maintaining FTS5 full-text search indexes for nodes and templates.
- Extracting and ranking node configurations from templates.
- Validating database integrity and search performance via CI tests.
- Pruning expired workflow versions to manage storage.

---

## Database Schema and Search Indexes

The database uses a multi-table schema to store node definitions, version history, and workflow templates. It leverages SQLite's FTS5 module for high-performance natural language search.

### Core Tables and FTS5 Integration

```mermaid
graph TB
    subgraph "Relational Tables"
        Nodes["nodes Table<br/>(node_type PK)"]
        Templates["templates Table<br/>(id PK)"]
        NodeVersions["node_versions Table"]
        TemplateConfigs["template_node_configs Table"]
        WorkflowVersions["workflow_versions Table"]
    end
    
    subgraph "Virtual FTS5 Tables"
        NodesFTS["nodes_fts<br/>(Full-text Index)"]
        TemplatesFTS["templates_fts<br/>(Full-text Index)"]
    end

    Nodes -- "Trigger: nodes_fts_insert" --> NodesFTS
    Nodes -- "Trigger: nodes_fts_update" --> NodesFTS
    Nodes -- "Trigger: nodes_fts_delete" --> NodesFTS
    
    Templates -- "Trigger: templates_ai" --> TemplatesFTS
    Templates -- "Trigger: templates_au" --> TemplatesFTS
    Templates -- "Trigger: templates_ad" --> TemplatesFTS

    TemplateConfigs -- "Foreign Key" --> Templates
```

**Sources:** [src/database/schema.sql:2-105](), [src/templates/template-repository.ts:67-95]()

### FTS5 Maintenance
FTS5 indexes are kept in sync via SQL triggers. However, during bulk rebuilds, the `rebuild` command explicitly triggers a full index reconstruction to ensure consistency and prevent "missing row" errors in `MATCH` queries.

| Operation | SQL Command | Purpose |
|-----------|-------------|---------|
| **Rebuild Node Index** | `INSERT INTO nodes_fts(nodes_fts) VALUES('rebuild')` | Syncs `nodes_fts` with `nodes` table [src/scripts/rebuild.ts:133-133]() |
| **Rebuild Template Index** | `INSERT INTO templates_fts(templates_fts) VALUES('rebuild')` | Syncs `templates_fts` with `templates` table [tests/integration/ci/database-population.test.ts:51-51]() |

---

## Maintenance Scripts

### The Rebuild Pipeline (`npm run rebuild`)

The `rebuild` script ([src/scripts/rebuild.ts]()) is the primary tool for database maintenance. It performs a complete wipe and reload of the node database.

```mermaid
sequenceDiagram
    participant CLI as rebuild.ts
    participant L as N8nNodeLoader
    participant P as NodeParser
    participant M as DocsMapper
    participant V as ToolVariantGenerator
    participant R as NodeRepository
    participant DB as nodes.db

    CLI->>DB: Execute schema.sql
    CLI->>DB: DELETE FROM nodes
    CLI->>L: loadAllNodes()
    L-->>CLI: Array of NodeClasses
    loop For each Node
        CLI->>P: parse(NodeClass)
        CLI->>M: fetchDocumentation(nodeType)
        alt isAITool && !isTrigger
            CLI->>V: generateToolVariant(parsed)
            V-->>CLI: Tool Variant Node
        end
        CLI->>R: saveNode(parsed)
        R->>DB: INSERT OR REPLACE
    end
    CLI->>DB: INSERT INTO nodes_fts...('rebuild')
```

**Key Features:**
- **Tool Variant Generation:** Automatically generates `*Tool` variants for the 265+ AI tools to support AI Agent integrations [src/scripts/rebuild.ts:76-90]().
- **Documentation Mapping:** Fetches external documentation snippets for core nodes [src/scripts/rebuild.ts:72-73]().
- **Data Sanitization:** Uses `TemplateSanitizer` to strip API tokens and credentials from template workflows [src/scripts/rebuild.ts:171-182]().

**Sources:** [src/scripts/rebuild.ts:16-164]()

### Community Node Maintenance (`fetch:community`)

Community nodes are managed with an incremental preservation strategy. Unlike core nodes, community nodes often contain AI-generated summaries and READMEs that should not be wiped during standard n8n updates.

**Maintenance Workflow:**
1. **Backup:** Community nodes are exported before a base rebuild [MEMORY_N8N_UPDATE.md:25-26]().
2. **Restore:** Nodes are re-imported after the base DB is cleared [MEMORY_N8N_UPDATE.md:31-32]().
3. **Upsert:** `npm run fetch:community` uses an "upsert" mode by default, which preserves existing `npm_readme` and `ai_documentation_summary` fields [MEMORY_N8N_UPDATE.md:34-36]().
4. **Incremental Docs:** `npm run generate:docs:incremental` processes only nodes missing summaries [MEMORY_N8N_UPDATE.md:11-12]().

**Sources:** [MEMORY_N8N_UPDATE.md:7-13](), [src/database/node-repository.ts:66-70]()

### Template Fetching and Extraction (`fetch:templates`)

The `fetch-templates.ts` script manages the 2,709 template database. It performs two critical maintenance tasks:
1. **Fetching:** Downloads workflows from the n8n.io API [src/templates/template-fetcher.ts:101-161]().
2. **Extraction:** Parses workflows to populate `template_node_configs`, providing real-world parameter examples for the MCP tools [src/scripts/fetch-templates.ts:32-50]().

**Node Configuration Ranking:**
Extracted configurations are ranked by the popularity (views) of their parent template. Only the top 10 configurations per `node_type` are retained to keep the database size optimized [src/scripts/fetch-templates.ts:134-153]().

---

## Storage and Version Maintenance

### Workflow Version Pruning
The system maintains a history of workflow changes for rollback purposes. To prevent unbounded database growth, the `NodeRepository` includes an age-based pruning mechanism.

- **Retention Policy:** Defaults to 30 days, configurable via `WORKFLOW_VERSION_RETENTION_DAYS` [src/database/node-repository.ts:7-9]().
- **Execution:** `pruneExpiredWorkflowVersions()` is called once during database initialization [src/database/node-repository.ts:38-42]().
- **Implementation:** Deletes records from the `workflow_versions` table where the timestamp is older than the calculated cutoff [src/database/node-repository.ts:51-53]().

**Sources:** [src/database/node-repository.ts:43-60](), [src/database/shared-database.ts:117-118]()

---

## Database Integrity and CI Validation

To ensure the committed `nodes.db` is healthy, a specialized integration test suite ([tests/integration/ci/database-population.test.ts]()) runs in the CI pipeline.

### Validation Checklist
- **File Existence:** Ensures `data/nodes.db` is committed to the repository [tests/integration/ci/database-population.test.ts:27-33]().
- **Population Density:** Verifies at least 500 nodes are present, including both `n8n-nodes-base` and `@n8n/n8n-nodes-langchain` [tests/integration/ci/database-population.test.ts:143-161]().
- **FTS5 Synchronization:** Compares row counts between the content table and the FTS5 virtual table [tests/integration/ci/database-population.test.ts:88-95]().
- **Search Regression:** Executes critical searches (e.g., "webhook", "http") to ensure high-adoption nodes are discoverable [tests/integration/ci/database-population.test.ts:98-140]().

---

## Implementation Details

### NodeRepository.saveNode()
The `saveNode` method in `NodeRepository` handles the persistence of both core and community nodes. It is designed to preserve AI-generated documentation summaries during updates.

```typescript
// src/database/node-repository.ts:66-70
saveNode(node: ParsedNode & Partial<CommunityNodeFields>): void {
  // Preserve existing npm_readme and ai_documentation_summary on upsert
  const existing = this.db.prepare(
    'SELECT npm_readme, ai_documentation_summary, ai_summary_generated_at FROM nodes WHERE node_type = ?'
  ).get(node.nodeType) as { npm_readme?: string; ai_documentation_summary?: string; ai_summary_generated_at?: string } | undefined;
  // ... INSERT OR REPLACE logic ...
}
```

**Sources:** [src/database/node-repository.ts:66-121]()

### Shared Database Singleton
To prevent memory leaks and redundant connections, the system uses a `SharedDatabaseState` singleton.

- **Memory Impact:** Reduces per-session memory from ~900MB to ~68MB by sharing a single connection [src/database/shared-database.ts:8-9]().
- **Initialization:** Uses a promise lock pattern to handle concurrent requests [src/database/shared-database.ts:38-47]().
- **Migration:** Automatically runs schema migrations (e.g., `migrateWorkflowVersionsInstanceId`) upon initialization [src/database/shared-database.ts:115-115]().

**Sources:** [src/database/shared-database.ts:25-32](), [src/database/shared-database.ts:107-139]()

### Maintenance Table Summary

| Table | Maintenance Task | Frequency | Script/Method |
|-------|------------------|-----------|---------------|
| `nodes` | Full Rebuild | Major n8n Release | `npm run rebuild` |
| `nodes_fts` | Index Rebuild | After Bulk Insert | `db.prepare("INSERT INTO nodes_fts...('rebuild')")` |
| `templates` | Fetch & Sanitize | Monthly | `fetch-templates.ts` |
| `template_node_configs` | Extract & Rank | After Template Fetch | `extractTemplateConfigs()` |
| `workflow_versions` | Age-based Pruning | On Startup | `pruneExpiredWorkflowVersions()` |

**Sources:** [src/scripts/rebuild.ts:128-134](), [src/scripts/fetch-templates.ts:159-161](), [src/database/node-repository.ts:38-42]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/mcp/tools-documentation.d.ts.map](dist/mcp/tools-documentation.d.ts.map)
- [dist/mcp/tools-documentation.js](dist/mcp/tools-documentation.js)
- [dist/mcp/tools-documentation.js.map](dist/mcp/tools-documentation.js.map)
- [docs/DEPENDENCY_UPDATES.md](docs/DEPENDENCY_UPDATES.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [scripts/update-and-publish-prep.sh](scripts/update-and-publish-prep.sh)
- [scripts/update-n8n-deps.js](scripts/update-n8n-deps.js)

</details>



This document describes the dependency management strategy for n8n-mcp, including the two-package system (`package.json` vs `package.runtime.json`), optional dependency handling, build vs runtime separation, and automated version synchronization. For information about database initialization and adapters, see [5.3 Database System](). For CI/CD automation workflows, see [7.1 CI/CD Pipeline]().

## Purpose and Scope

n8n-mcp uses a sophisticated dependency management strategy optimized for a minimal production footprint while supporting full development capabilities. The system separates build-time from runtime dependencies, handles optional native modules with automatic fallbacks, and maintains version synchronization across deployment targets.

Sources: [package.json:1-132](), [package.runtime.json:1-24]()

---

## Dependency Categories

### Production Dependencies vs DevDependencies

The codebase distinguishes between packages required to run the MCP server and those required only for the build process, testing, or database maintenance.

"Dependency Space to Code Entity Space"
```mermaid
graph TB
    subgraph "Development Dependencies (package.json)"
        DevTools["typescript, ts-node, nodemon"]
        TestTools["vitest, msw, axios-mock-adapter"]
        BuildTools["@types/node, @types/express, @types/better-sqlite3"]
    end
    
    subgraph "Production Dependencies (package.json)"
        MCPCore["@modelcontextprotocol/sdk"]
        N8NPackages["n8n-nodes-base + n8n-core + n8n-workflow"]
        LangChain["@n8n/n8n-nodes-langchain"]
        Express["express + express-rate-limit"]
        Database["sql.js (fallback)"]
        Utilities["dotenv, uuid, tslib, lru-cache"]
    end
    
    subgraph "Runtime-Only Dependencies (package.runtime.json)"
        MCPRuntime["@modelcontextprotocol/sdk"]
        ExpressRuntime["express + express-rate-limit"]
        DatabaseRuntime["sql.js"]
        UtilitiesRuntime["dotenv, uuid, tslib, lru-cache, axios"]
    end
    
    subgraph "Optional Dependencies"
        BetterSQLite["better-sqlite3 (native)"]
        RollupDarwin["@rollup/rollup-darwin-arm64"]
        RollupLinux["@rollup/rollup-linux-x64-gnu"]
    end
    
    DevTools --> BuildTools
    BuildTools --> TestTools
    
    N8NPackages -.->|"Excluded from Runtime"| MCPRuntime
    LangChain -.->|"Excluded from Runtime"| MCPRuntime
    
    BetterSQLite -.->|"Compiles if possible"| DatabaseRuntime
    BetterSQLite -.->|"Falls back to"| Database
```

**Production Dependencies Table:**

| Package | Version | Purpose | Runtime Required |
|---------|---------|---------|------------------|
| `@modelcontextprotocol/sdk` | `1.28.0` | MCP protocol implementation | ✅ Yes |
| `n8n-nodes-base` | `2.23.0` | Core n8n node definitions | ❌ No (build only) |
| `n8n-core` | `2.23.1` | Core n8n runtime helpers | ❌ No (build only) |
| `n8n-workflow` | `2.23.0` | Workflow types and utilities | ❌ No (build only) |
| `@n8n/n8n-nodes-langchain` | `2.23.0` | AI and LangChain nodes | ❌ No (build only) |
| `express` | `^5.1.0` | HTTP server implementation | ✅ Yes |
| `express-rate-limit` | `^7.1.5` | Security / Rate limiting | ✅ Yes |
| `sql.js` | `^1.13.0` | WASM SQLite fallback | ✅ Yes |
| `dotenv` | `^16.5.0` | Environment configuration | ✅ Yes |
| `lru-cache` | `^11.2.1` | Performance caching | ✅ Yes |
| `zod` | `3.25.67` | Runtime schema validation | ✅ Yes |

Sources: [package.json:11-29](), [package-lock.json:11-59](), [package.runtime.json:6-24]()

---

## Two-Package Strategy

### Package Structure

n8n-mcp maintains two separate dependency manifests to optimize the final deployment size.

"Deployment Artifact Mapping"
```mermaid
graph LR
    subgraph "package.json (Full Development)"
        FullDeps["150+ dependencies total"]
        DevDeps["Build & Test tools"]
        ProdDeps["n8n-nodes-base + SDK + Server"]
    end
    
    subgraph "package.runtime.json (Minimal Production)"
        RuntimeDeps["10 dependencies total"]
        OptRuntime["better-sqlite3 (optional)"]
    end
    
    subgraph "Build Pipeline"
        Builder["Stage: Builder<br/>Uses package.json"]
        Runtime["Stage: Runtime<br/>Uses package.runtime.json"]
    end
    
    FullDeps --> Builder
    RuntimeDeps --> Runtime
    
    Builder -->|"Compiled dist/"| Runtime
    Builder -->|"Pre-built nodes.db"| Runtime
    Builder -.->|"NOT copied"| ProdDeps
```

- **package.json**: Contains the full set of dependencies needed for TypeScript compilation, unit testing, and the `npm run rebuild` script which extracts schemas from the n8n packages. [package.json:17-107]()
- **package.runtime.json**: A stripped-down version used during production builds (e.g., Docker). It excludes the massive n8n family of packages, significantly reducing the final image size. [package.runtime.json:1-25]()

### Version Synchronization

The project includes scripts to ensure that versions remain consistent between the development environment and the runtime manifest. The `sync:runtime-version` script [package.json:100]() automates this process.

Sources: [package.json:100](), [package.runtime.json:1-5]()

---

## Optional Dependencies

### better-sqlite3 vs sql.js

The project uses `better-sqlite3` as an optional dependency. It provides superior performance and memory management compared to `sql.js` (WASM), but requires native C++ compilation.

**Runtime Adapter Selection:**
The `SQLiteStorageService` is designed to handle the database initialization. At runtime, the server attempts to use `better-sqlite3` if available; otherwise, it falls back to the `sql.js` adapter. [package.json:98](), [package.runtime.json:22-24]()

Sources: [package.json:58](), [package.runtime.json:22-24](), [package-lock.json:55-59]()

---

## n8n Package Handling

### Build-Only Dependencies

A critical architectural decision in n8n-mcp is treating the `n8n` packages as "Build-Only."

1. **Extraction**: During `npm run rebuild`, the server uses the `n8n-nodes-base` and related packages to extract node definitions and documentation. [package.json:22-23]()
2. **Persistence**: These definitions are stored in `data/nodes.db`. [package.json:129]()
3. **Runtime**: At runtime, the server queries `nodes.db`, meaning the original heavy n8n packages are no longer required in the production environment. [package.runtime.json:1-25]()

### Automated Updates

The `scripts/update-n8n-deps.js` utility [scripts/update-n8n-deps.js:12-18]() provides a structured way to keep n8n dependencies aligned with the latest releases.

- **Dependency Set Resolution**: It queries `n8n@latest` to find the exact compatible versions of `n8n-nodes-base`, `n8n-core`, and `n8n-workflow`. [scripts/update-n8n-deps.js:42-50]()
- **Safe Comparison**: It uses a semver comparison to ensure the project never downgrades its n8n dependencies. [scripts/update-n8n-deps.js:24-32]()
- **Automated Workflow**: The `update:all` script [package.json:103]() (pointing to `scripts/update-and-publish-prep.sh`) runs the update, executes the full test suite (1,182+ tests), rebuilds the database, and prepares the commit message. [scripts/update-and-publish-prep.sh:138-158]()

Sources: [scripts/update-n8n-deps.js:12-212](), [scripts/update-and-publish-prep.sh:1-192]()

---

## Security and Auditing

### Version Pinning

To ensure reproducibility, n8n-mcp uses exact version pinning for n8n dependencies in `package.json`. This ensures that a fresh `npm install` after a future minor release doesn't slip in a different node set than the database was rebuilt against. [scripts/update-n8n-deps.js:130-134]()

### Compatibility Verification

The `getToolsOverview` function extracts the `n8n-nodes-base` version from `package.json` to inform users of the exact n8n version the MCP server was tested against. [dist/mcp/tools-documentation.js:67-74]()

Sources: [scripts/update-n8n-deps.js:130-134](), [dist/mcp/tools-documentation.js:67-74]()

---

# Page: Validation Profiles and Modes

# Validation Profiles and Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/services/workflow-validator.d.ts.map](dist/services/workflow-validator.d.ts.map)
- [dist/services/workflow-validator.js](dist/services/workflow-validator.js)
- [dist/services/workflow-validator.js.map](dist/services/workflow-validator.js.map)
- [scripts/test-user-id-persistence.ts](scripts/test-user-id-persistence.ts)
- [src/services/config-validator.ts](src/services/config-validator.ts)
- [src/services/enhanced-config-validator.ts](src/services/enhanced-config-validator.ts)
- [src/services/expression-validator.ts](src/services/expression-validator.ts)
- [src/services/node-specific-validators.ts](src/services/node-specific-validators.ts)
- [src/services/workflow-validator.ts](src/services/workflow-validator.ts)
- [tests/integration/ai-validation/README.md](tests/integration/ai-validation/README.md)
- [tests/integration/ai-validation/TEST_REPORT.md](tests/integration/ai-validation/TEST_REPORT.md)
- [tests/integration/ai-validation/ai-agent-validation.test.ts](tests/integration/ai-validation/ai-agent-validation.test.ts)
- [tests/integration/ai-validation/ai-tool-validation.test.ts](tests/integration/ai-validation/ai-tool-validation.test.ts)
- [tests/integration/ai-validation/chat-trigger-validation.test.ts](tests/integration/ai-validation/chat-trigger-validation.test.ts)
- [tests/integration/ai-validation/e2e-validation.test.ts](tests/integration/ai-validation/e2e-validation.test.ts)
- [tests/integration/ai-validation/helpers.ts](tests/integration/ai-validation/helpers.ts)
- [tests/integration/ai-validation/llm-chain-validation.test.ts](tests/integration/ai-validation/llm-chain-validation.test.ts)
- [tests/unit/services/enhanced-config-validator.test.ts](tests/unit/services/enhanced-config-validator.test.ts)
- [tests/unit/services/expression-validator.test.ts](tests/unit/services/expression-validator.test.ts)
- [tests/unit/services/node-specific-validators.test.ts](tests/unit/services/node-specific-validators.test.ts)
- [tests/unit/services/workflow-validator-connections.test.ts](tests/unit/services/workflow-validator-connections.test.ts)
- [tests/unit/services/workflow-validator-loops.test.ts](tests/unit/services/workflow-validator-loops.test.ts)
- [tests/unit/services/workflow-validator.test.ts](tests/unit/services/workflow-validator.test.ts)

</details>



This document covers the multi-level validation system that adapts node configuration validation based on context. For general validation architecture, see [Validation Framework](5.5). For tool-level validation usage, see [Validation Tools](4.3).

## Purpose and Scope

The validation system provides four **modes** (property filtering strategies) and four **profiles** (error/warning filtering strategies) that combine to create 16 distinct validation behaviors. This allows AI agents to perform quick incremental validation during configuration (`minimal` mode + `ai-friendly` profile) while still supporting comprehensive pre-deployment checks (`full` mode + `strict` profile).

**Modes** control which properties are validated. **Profiles** control which errors and warnings are reported.

---

## Validation Modes

Validation modes determine which properties from a node's schema are validated, enabling context-appropriate validation granularity.

### Mode Types

Title: Validation Modes and Property Filtering
```mermaid
graph TB
    subgraph "ValidationMode Type Definition"
        ModeType["type ValidationMode =<br/>'full' | 'operation' | 'minimal'"]
    end
    
    subgraph "Property Filtering Strategy"
        Full["'full'<br/>Validate ALL properties<br/>No filtering applied"]
        Operation["'operation'<br/>Filter by displayOptions<br/>Based on resource/operation/action"]
        Minimal["'minimal'<br/>Only required=true<br/>AND isPropertyVisible()=true"]
    end
    
    subgraph "Code Implementation"
        FilterMethod["filterPropertiesByMode()<br/>src/services/enhanced-config-validator.ts:148-181"]
        IsVisible["isPropertyVisible()<br/>src/services/config-validator.ts:168-176"]
    end
    
    ModeType --> Full
    ModeType --> Operation
    ModeType --> Minimal
    
    Full --> FilterMethod
    Operation --> FilterMethod
    Minimal --> FilterMethod
    
    Operation --> IsVisible
    Minimal --> IsVisible
```

**Sources:** [src/services/enhanced-config-validator.ts:19](), [src/services/enhanced-config-validator.ts:148-181](), [src/services/config-validator.ts:168-176]()

### Mode: `full`

Validates all properties in the node schema without filtering. Used for comprehensive validation before deployment.

```typescript
// All properties pass through unchanged
filteredProperties = properties;
```

**Use case:** Final validation before saving a workflow to production.

**Sources:** [src/services/enhanced-config-validator.ts:173-177]()

### Mode: `operation`

Filters properties based on `displayOptions.show` conditions matching the current `resource`, `operation`, `action`, or `mode` values in the configuration.

```typescript
// Only properties relevant to the current operation
filteredProperties = properties.filter(prop =>
  this.isPropertyRelevantToOperation(prop, configWithDefaults, operation)
);
```

**Use case:** Validating a partially-configured node where `resource: 'message'` and `operation: 'send'` are set, but not all fields for other operations.

**Sources:** [src/services/enhanced-config-validator.ts:166-171](), [src/services/enhanced-config-validator.ts:201-244]()

### Mode: `minimal`

Filters to only required properties that are currently visible given the configuration state.

```typescript
// Only required AND visible
filteredProperties = properties.filter(prop =>
  prop.required && this.isPropertyVisible(prop, configWithDefaults)
);
```

**Use case:** AI agent building up a configuration incrementally. Validates only critical fields without noise about optional parameters.

**Sources:** [src/services/enhanced-config-validator.ts:160-164]()

### Default Value Application

All modes apply node defaults before visibility checking to ensure accurate `displayOptions` evaluation via `applyNodeDefaults` [src/services/enhanced-config-validator.ts:186-196]().

Title: Default Value Application in Validation
```mermaid
graph LR
    Input["Original Config<br/>{resource: 'message'}"]
    ApplyDefaults["applyNodeDefaults()<br/>src/services/enhanced-config-validator.ts:186"]
    WithDefaults["Config With Defaults<br/>{resource: 'message',<br/>operation: 'send' // default}"]
    CheckVisibility["isPropertyVisible()<br/>src/services/config-validator.ts:168"]
    
    Input --> ApplyDefaults
    ApplyDefaults --> WithDefaults
    WithDefaults --> CheckVisibility
```

This prevents false negatives where a property appears hidden because a defaulted field isn't in the user-provided config.

**Sources:** [src/services/enhanced-config-validator.ts:186-196]()

---

## Validation Profiles

Validation profiles filter errors, warnings, and suggestions after property-level validation completes. They control the **signal-to-noise ratio** of validation feedback.

### Profile Types

Title: Validation Profile Filtering Logic
```mermaid
graph TB
    subgraph "ValidationProfile Type Definition"
        ProfileType["type ValidationProfile =<br/>'strict' | 'runtime' | 'ai-friendly' | 'minimal'"]
    end
    
    subgraph "Error/Warning Filtering Strategy"
        Strict["'strict'<br/>All errors + warnings<br/>Best practice suggestions<br/>Error handling enforcement"]
        Runtime["'runtime'<br/>Execution-critical only<br/>missing_required<br/>invalid_value<br/>undefined checks"]
        AIFriendly["'ai-friendly' (default)<br/>Balanced feedback<br/>Security + deprecated<br/>Best practices<br/>Filter noise"]
        Minimal["'minimal'<br/>Only missing_required<br/>Critical security warnings"]
    end
    
    subgraph "Code Implementation"
        ApplyFilters["applyProfileFilters()<br/>src/services/enhanced-config-validator.ts:543-624"]
    end
    
    ProfileType --> Strict
    ProfileType --> Runtime
    ProfileType --> AIFriendly
    ProfileType --> Minimal
    
    Strict --> ApplyFilters
    Runtime --> ApplyFilters
    AIFriendly --> ApplyFilters
    Minimal --> ApplyFilters
```

**Sources:** [src/services/enhanced-config-validator.ts:20](), [src/services/enhanced-config-validator.ts:543-624]()

### Profile: `minimal`

Returns only missing required fields and critical security warnings. Used for rapid incremental validation.

```typescript
// Keep only missing_required errors
result.errors = result.errors.filter(e => e.type === 'missing_required');

// Keep only security and deprecated warnings (except credential type warnings)
result.warnings = result.warnings.filter(w => {
  if (shouldFilterCredentialWarning(w)) return false;
  return w.type === 'security' || w.type === 'deprecated';
});
```

**Sources:** [src/services/enhanced-config-validator.ts:548-560]()

### Profile: `runtime`

Keeps only errors that would cause runtime failures. Filters out "property not visible" noise.

```typescript
// Critical runtime errors
result.errors = result.errors.filter(e =>
  e.type === 'missing_required' ||
  e.type === 'invalid_value' ||
  (e.type === 'invalid_type' && e.message.includes('undefined'))
);
```

**Sources:** [src/services/enhanced-config-validator.ts:562-583]()

### Profile: `ai-friendly` (default)

Balanced validation for AI agents: keeps helpful warnings, filters internal property noise, adds error handling suggestions.

```typescript
result.warnings = result.warnings.filter(w => {
  if (shouldFilterCredentialWarning(w)) return false;
  if (w.type === 'security' || w.type === 'deprecated') return true;
  if (w.type === 'missing_common') return true;
  if (w.type === 'best_practice') return true;
  // ... filters internal/invisible properties
});
```

**Sources:** [src/services/enhanced-config-validator.ts:595-623]()

### Profile: `strict`

Returns everything. Adds best practice suggestions and enforces error handling on external service nodes.

**Sources:** [src/services/enhanced-config-validator.ts:585-594]()

---

## Operation-Aware Filtering

The `operation` mode uses the `OperationContext` extracted from configuration via `extractOperationContext` [src/services/enhanced-config-validator.ts:135-142]() to determine property relevance:

Title: Operation Context Extraction and Relevance
```mermaid
graph TB
    subgraph "OperationContext Extraction"
        Config["config = {<br/>  resource: 'message',<br/>  operation: 'send',<br/>  action: 'archive',<br/>  mode: 'advanced'<br/>}"]
        Extract["extractOperationContext()<br/>src/services/enhanced-config-validator.ts:135"]
        Context["OperationContext = {<br/>  resource: 'message',<br/>  operation: 'send',<br/>  action: 'archive',<br/>  mode: 'advanced'<br/>}"]
    end
    
    subgraph "Property Relevance Check"
        Property["property = {<br/>  name: 'channel',<br/>  displayOptions: {<br/>    show: {<br/>      resource: ['message'],<br/>      operation: ['send']<br/>    }<br/>  }<br/>}"]
        
        CheckVisible["isPropertyVisible()<br/>src/services/config-validator.ts:168"]
        CheckOperation["isPropertyRelevantToOperation()<br/>src/services/enhanced-config-validator.ts:201"]
        
        Result["Result: true<br/>Property is relevant"]
    end
    
    Config --> Extract
    Extract --> Context
    Context --> CheckOperation
    Property --> CheckVisible
    CheckVisible --> CheckOperation
    CheckOperation --> Result
```

**Sources:** [src/services/enhanced-config-validator.ts:135-142](), [src/services/enhanced-config-validator.ts:201-244]()

### Matching Logic

A property is relevant to the current operation if it passes `isPropertyVisible()` and its `displayOptions.show` conditions match the current `OperationContext` [src/services/enhanced-config-validator.ts:206-243]().

---

## Profile Filter Implementation

The `applyProfileFilters()` method modifies the validation result in-place based on the selected profile [src/services/enhanced-config-validator.ts:543-624]().

### Credential Warning Filtering

All profiles except `strict` filter out hardcoded credential type warnings via `shouldFilterCredentialWarning` [src/services/enhanced-config-validator.ts:534-538]().

---

## Validation Workflow

The complete validation flow combines mode filtering and profile filtering:

Title: Complete Validation Flow Sequence
```mermaid
sequenceDiagram
    participant Client as "validate_node tool"
    participant ECV as "EnhancedConfigValidator"
    participant Filter as "filterPropertiesByMode()"
    participant Base as "ConfigValidator.validate()"
    participant Profile as "applyProfileFilters()"
    
    Client->>ECV: validateWithMode(nodeType, config, properties,<br/>mode='operation', profile='ai-friendly')
    
    ECV->>ECV: extractOperationContext(config)
    ECV->>ECV: Extract userProvidedKeys
    
    ECV->>Filter: filterPropertiesByMode(properties, config, mode, operation)
    Filter->>Filter: applyNodeDefaults(properties, config)
    
    Filter-->>ECV: {properties: filtered, configWithDefaults}
    
    ECV->>Base: validate(nodeType, configWithDefaults, filtered, userProvidedKeys)
    Base-->>ECV: BaseValidationResult
    
    ECV->>ECV: addOperationSpecificEnhancements()
    ECV->>ECV: deduplicateErrors()
    ECV->>ECV: generateNextSteps()
    
    ECV->>Profile: applyProfileFilters(result, profile)
    Profile-->>ECV: Filtered result
    
    ECV->>ECV: Recalculate valid status
    ECV-->>Client: EnhancedValidationResult
```

**Sources:** [src/services/enhanced-config-validator.ts:60-130](), [src/services/config-validator.ts:44-94]()

---

## Usage Examples

### Example 1: Incremental AI Configuration
AI agent building a Slack message configuration step-by-step using `minimal` mode and `ai-friendly` profile.

**Sources:** [tests/unit/services/enhanced-config-validator.test.ts:37-69]()

### Example 2: Pre-Deployment Validation
Comprehensive validation using `full` mode and `strict` profile.

**Sources:** [tests/unit/services/enhanced-config-validator.test.ts:137-154]()

---

## Summary

**Validation Modes** filter properties based on context:
- `EnhancedConfigValidator.filterPropertiesByMode()` at [src/services/enhanced-config-validator.ts:148-181]()
- Uses `isPropertyVisible()` at [src/services/config-validator.ts:168-176]()
- Uses `isPropertyRelevantToOperation()` at [src/services/enhanced-config-validator.ts:201-244]()

**Validation Profiles** filter errors/warnings based on severity:
- `EnhancedConfigValidator.applyProfileFilters()` at [src/services/enhanced-config-validator.ts:543-624]()

**Sources:** [src/services/enhanced-config-validator.ts](), [src/services/config-validator.ts](), [tests/unit/services/enhanced-config-validator.test.ts]()

---

# Page: Adding New Tools

# Adding New Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/mcp/handlers-n8n-manager.d.ts.map](dist/mcp/handlers-n8n-manager.d.ts.map)
- [dist/mcp/handlers-n8n-manager.js](dist/mcp/handlers-n8n-manager.js)
- [dist/mcp/handlers-n8n-manager.js.map](dist/mcp/handlers-n8n-manager.js.map)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [dist/mcp/tools-n8n-manager.js](dist/mcp/tools-n8n-manager.js)
- [dist/mcp/tools-n8n-manager.js.map](dist/mcp/tools-n8n-manager.js.map)
- [src/mcp/handlers-n8n-manager.ts](src/mcp/handlers-n8n-manager.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/tools-n8n-manager.ts](src/mcp/tools-n8n-manager.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)
- [tests/unit/mcp/handlers-n8n-manager.test.ts](tests/unit/mcp/handlers-n8n-manager.test.ts)
- [tests/unit/mcp/parameter-validation.test.ts](tests/unit/mcp/parameter-validation.test.ts)
- [tests/unit/mcp/tools.test.ts](tests/unit/mcp/tools.test.ts)

</details>



## Purpose and Scope

This guide explains how to add new MCP tools to the n8n-mcp server. It covers the complete lifecycle from defining tool schemas to registering handlers and writing documentation. For information about the overall MCP server architecture, see [Architecture](). For details about existing tool implementations, see [MCP Tools Reference]().

---

## Tool Architecture Overview

Every MCP tool in n8n-mcp consists of three mandatory components and follows a standardized registration flow. The system is designed to provide AI models with both the technical schema and the semantic documentation needed to use the tool effectively.

**Tool Component Mapping to Code:**

```mermaid
graph TB
    subgraph "1. Tool Definition Files"
        ToolsFile["src/mcp/tools.ts<br/>n8nDocumentationToolsFinal[]"]
        ManagerTools["src/mcp/tools-n8n-manager.ts<br/>n8nManagementTools[]"]
        Schema["Tool Schema Object<br/>{name, description, inputSchema}"]
    end
    
    subgraph "2. Handler Implementation"
        DocHandlers["src/mcp/server.ts<br/>Inline logic in executeTool"]
        ManagerHandlers["src/mcp/handlers-n8n-manager.ts<br/>handleCreateWorkflow, etc."]
    end
    
    subgraph "3. Server Registration"
        ServerClass["N8NDocumentationMCPServer<br/>src/mcp/server.ts"]
        SetupHandlers["setupHandlers() method<br/>setRequestHandler(CallToolRequestSchema)"]
    end
    
    subgraph "4. Runtime Execution"
        CallTool["CallToolRequestSchema handler<br/>dispatches by request.params.name"]
        Validate["validateToolParams(name, args, required)<br/>src/mcp/server.ts"]
        Handler["Tool-specific handler block<br/>if (name === 'my_tool') {...}"]
    end
    
    ToolsFile --> Schema
    ManagerTools --> Schema
    Schema --> CallTool
    
    SetupHandlers --> CallTool
    CallTool --> Validate
    Validate --> Handler
    Handler --> DocHandlers
    Handler --> ManagerHandlers
```

**Key Code Locations:**

| Component | File | Key Entities |
|-----------|------|--------------|
| Documentation Tool Definitions | [src/mcp/tools.ts:15-15]() | `n8nDocumentationToolsFinal: ToolDefinition[]` |
| Management Tool Definitions | [src/mcp/tools-n8n-manager.ts:9-9]() | `n8nManagementTools: ToolDefinition[]` |
| Server Core | [src/mcp/server.ts:170-170]() | `N8NDocumentationMCPServer` class |
| Management Handlers | [src/mcp/handlers-n8n-manager.ts:1-58]() | `handleCreateWorkflow`, `handleGetWorkflow`, etc. |
| Parameter Validation | [src/mcp/server.ts:1416-1440]() | `validateToolParams()` private method |

**Sources:** [src/mcp/server.ts:170-1440](), [src/mcp/tools.ts:1-100](), [src/mcp/tools-n8n-manager.ts:1-100]()

---

## Step-by-Step: Adding a New Tool

### Step 1: Define the Tool Schema

Tool schemas are defined as plain objects following the `ToolDefinition` interface. Documentation tools go in `src/mcp/tools.ts`, while management tools (requiring API access) go in `src/mcp/tools-n8n-manager.ts`.

**Schema Component Types:**

| Component | Type | Purpose |
|-----------|------|---------|
| `name` | `string` | Tool identifier (snake_case) |
| `description` | `string` | User-facing description for the LLM |
| `inputSchema` | `object` | JSON Schema for parameter validation |
| `annotations` | `object` | Metadata like `title`, `readOnlyHint`, `destructiveHint` |

**Real Example from Management Tools:**

```typescript
// From src/mcp/tools-n8n-manager.ts:11-80
{
  name: 'n8n_create_workflow',
  description: `Create workflow. Requires: name, nodes[], connections{}. Created inactive. Returns workflow with ID.`,
  inputSchema: {
    type: 'object',
    properties: {
      name: { type: 'string', description: 'Workflow name (required)' },
      nodes: { type: 'array', items: { type: 'object' } },
      connections: { type: 'object' },
    },
    required: ['name', 'nodes', 'connections']
  },
  annotations: { title: 'Create Workflow', readOnlyHint: false },
}
```

**Sources:** [src/mcp/tools-n8n-manager.ts:11-80](), [src/mcp/tools.ts:35-79]()

---

### Step 2: Implement the Handler Function

Handlers for management tools are typically exported functions in `src/mcp/handlers-n8n-manager.ts`. Documentation tool handlers are often implemented directly within the `executeTool` method in `src/mcp/server.ts`.

**Handler Implementation Pattern (Management):**

Management handlers receive the `InstanceContext` and arguments, then use the `N8nApiClient` to perform actions.

```typescript
// Pattern in src/mcp/handlers-n8n-manager.ts
export async function handleCreateWorkflow(
  context: InstanceContext | undefined,
  args: any
): Promise<McpToolResponse> {
  const client = getN8nApiClient(context); // Get client for this instance
  if (!client) throw new Error('n8n API not configured');
  
  const workflow = await client.createWorkflow(args);
  return {
    content: [{ type: 'text', text: JSON.stringify(workflow, null, 2) }]
  };
}
```

**Sources:** [src/mcp/handlers-n8n-manager.ts:237-260](), [src/mcp/server.ts:659-751]()

---

### Step 3: Register the Tool and Handler

To make the tool available, it must be registered in the server's request handling logic.

1.  **Add to Definition List**: Add the schema to `n8nDocumentationToolsFinal` [src/mcp/tools.ts:15]() or `n8nManagementTools` [src/mcp/tools-n8n-manager.ts:9]().
2.  **Route in Server**: In `src/mcp/server.ts`, add a case to the `executeTool` logic (or the `CallToolRequestSchema` handler) to call your new handler.

**Routing Logic in Server:**

```typescript
// src/mcp/server.ts:659-670
this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  // ... validation ...
  if (name === 'n8n_create_workflow') {
    return await n8nHandlers.handleCreateWorkflow(this.instanceContext, args);
  }
  // ...
});
```

**Sources:** [src/mcp/server.ts:659-670](), [src/mcp/server.ts:18-18]()

---

## Validation and Response Formatting

### Argument Validation
The `validateToolParams` method performs the following checks:
*   **Presence**: Ensures all keys in the `requiredParams` array exist in the `args` object [src/mcp/server.ts:1421-1428]().
*   **Non-Empty Strings**: Prevents empty strings for required parameters (Fix for Issue #275) [src/mcp/server.ts:1431-1435]().

### Response Formatting
All tool responses must follow the MCP `CallToolResult` structure:
*   **Content**: An array of content objects, usually `type: 'text'` [src/mcp/server.ts:687-690]().
*   **JSON Stringification**: The `text` field should contain a stringified JSON object, often with `null, 2` for readability [src/mcp/server.ts:742-745]().
*   **Error Flag**: If an error occurs, `isError: true` must be set [src/mcp/server.ts:748-751]().

**Sources:** [src/mcp/server.ts:1416-1440](), [src/mcp/server.ts:659-751]()

---

## Testing New Tools

The codebase includes a comprehensive testing suite for tools.

### Parameter Validation Tests
Tests in `tests/unit/mcp/parameter-validation.test.ts` verify:
*   Missing required parameters throw errors [tests/unit/mcp/parameter-validation.test.ts:45-59]().
*   Empty strings are rejected [tests/unit/mcp/parameter-validation.test.ts:77-83]().
*   Zero and False are accepted as valid values [tests/unit/mcp/parameter-validation.test.ts:85-99]().

### Management Handler Tests
Tests in `tests/unit/mcp/handlers-n8n-manager.test.ts` mock the `N8nApiClient` to verify handler logic without making real API calls [tests/unit/mcp/handlers-n8n-manager.test.ts:98-120]().

**Sources:** [tests/unit/mcp/parameter-validation.test.ts:1-100](), [tests/unit/mcp/handlers-n8n-manager.test.ts:1-160]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [src/mcp/server.ts](src/mcp/server.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)

</details>



n8n-MCP provides advanced capabilities that enable sophisticated workflow development, intelligent error recovery, execution debugging, and production-ready deployments. This section covers the specialized subsystems that transform basic workflow automation into an intelligent AI-assisted development environment.

## Overview

The advanced features in n8n-MCP work together to provide:

- **Automatic Error Correction**: `WorkflowAutoFixer` detects and fixes common workflow issues with confidence scoring.
- **Expression Validation**: `ExpressionValidator` and `ExpressionFormatValidator` validate n8n expression syntax.
- **Smart Parameter Resolution**: User-friendly parameter abstraction for conditional routing (`branch='true'` vs `sourceIndex=0`).
- **Fuzzy Matching**: `ResourceSimilarityService` and `OperationSimilarityService` suggest corrections for typos.
- **Usage Tracking**: Telemetry system monitors tool usage and errors for debugging.
- **Execution Debugging**: `n8n_executions` tool with error mode for workflow troubleshooting.
- **Version Compatibility**: Automatic n8n version detection and settings filtering.

## Advanced Subsystems Integration

The following diagram shows how advanced features integrate with the core MCP server and external systems:

**Advanced Subsystems Integration**
```mermaid
graph TB
    subgraph MCPToolLayer["MCP Tool Layer"]
        validateNode["validate_node"]
        validateWorkflow["validate_workflow"]
        n8nAutofixWorkflow["n8n_autofix_workflow"]
        n8nUpdatePartial["n8n_update_partial_workflow"]
        n8nExecutions["n8n_executions"]
        n8nValidateWorkflow["n8n_validate_workflow"]
    end
    
    subgraph ValidationSubsystems["Validation Subsystems"]
        WorkflowValidator["WorkflowValidator<br/>src/services/workflow-validator.ts"]
        EnhancedConfigValidator["EnhancedConfigValidator<br/>src/services/enhanced-config-validator.ts"]
        ExpressionValidator["ExpressionValidator<br/>src/validation/expression-validator.ts"]
        ExpressionFormatValidator["ExpressionFormatValidator<br/>src/validation/expression-format-validator.ts"]
    end
    
    subgraph SimilarityServices["Similarity Services"]
        ResourceSimilarityService["ResourceSimilarityService<br/>src/services/resource-similarity-service.ts"]
        OperationSimilarityService["OperationSimilarityService<br/>src/services/operation-similarity-service.ts"]
    end
    
    subgraph AutoFixEngine["Auto-Fix Engine"]
        WorkflowAutoFixer["WorkflowAutoFixer<br/>src/services/workflow-auto-fixer.ts"]
        FixGenerator["Fix Generation<br/>High/Medium/Low confidence"]
        FixCategories["Fix Categories<br/>expression-format<br/>typeversion<br/>connections"]
    end
    
    subgraph SmartParameterSystem["Smart Parameter System"]
        WorkflowDiffEngine["WorkflowDiffEngine<br/>src/services/workflow-diff-engine.ts"]
        SmartParamResolver["Smart Parameter Resolver<br/>branch/case resolution"]
        ConnectionBuilder["Connection Builder<br/>Array index preservation"]
    end
    
    subgraph ExecutionAnalysis["Execution Analysis"]
        ExecutionHandler["Execution Handler<br/>src/mcp/handlers-n8n-manager.ts"]
        ErrorModeProcessor["Error Mode Processor<br/>Upstream context extraction"]
        PathTracer["Path Tracer<br/>BFS execution graph"]
    end
    
    subgraph VersionCompatibility["Version Compatibility"]
        N8nApiClient["N8nApiClient<br/>src/services/n8n-api-client.ts"]
        VersionDetector["fetchN8nVersion()<br/>5-min cache"]
        SettingsFilter["cleanSettingsForVersion()<br/>Version-aware filtering"]
    end
    
    subgraph TelemetrySystem["Telemetry System"]
        TelemetryBatchProcessor["TelemetryBatchProcessor<br/>src/telemetry/batch-processor.ts"]
        CheckpointLogger["Checkpoint Logger<br/>Startup tracking"]
        EarlyErrorLogger["EarlyErrorLogger<br/>Pre-telemetry errors"]
    end
    
    validateNode --> EnhancedConfigValidator
    validateWorkflow --> WorkflowValidator
    n8nAutofixWorkflow --> WorkflowAutoFixer
    n8nUpdatePartial --> WorkflowDiffEngine
    n8nExecutions --> ExecutionHandler
    n8nValidateWorkflow --> N8nApiClient
    
    EnhancedConfigValidator --> ResourceSimilarityService
    EnhancedConfigValidator --> OperationSimilarityService
    WorkflowValidator --> ExpressionValidator
    ExpressionValidator --> ExpressionFormatValidator
    
    WorkflowValidator --> WorkflowAutoFixer
    WorkflowAutoFixer --> FixGenerator
    FixGenerator --> FixCategories
    
    WorkflowDiffEngine --> SmartParamResolver
    SmartParamResolver --> ConnectionBuilder
    
    ExecutionHandler --> ErrorModeProcessor
    ErrorModeProcessor --> PathTracer
    
    N8nApiClient --> VersionDetector
    VersionDetector --> SettingsFilter
    
    validateNode --> TelemetryBatchProcessor
    validateWorkflow --> TelemetryBatchProcessor
    n8nAutofixWorkflow --> TelemetryBatchProcessor
    TelemetryBatchProcessor --> CheckpointLogger
    TelemetryBatchProcessor --> EarlyErrorLogger
```

Sources: [src/mcp/server.ts:23-48](), [src/mcp/server.ts:181-187](), [src/mcp/handlers-n8n-manager.ts:1-50]()

## Subsystem Overview

### Auto-Fix System (Section 9.1)

The `WorkflowAutoFixer` class detects and automatically corrects common workflow errors with confidence-based scoring. It addresses issues ranging from syntax errors to version mismatches.

- **Issue Categories**: Expression format errors, invalid `typeVersion`, missing error output configurations, webhook path issues.
- **Confidence Levels**: High (>90%), Medium (70-89%), Low (<70%).
- **Tool Integration**: Exposed via the `n8n_autofix_workflow` tool with preview and apply modes.

For details, see [Auto-Fix System](#9.1).

### Expression Validation (Section 9.2)

The expression validation system ensures that n8n expressions are syntactically correct and reference valid variables.

- **ExpressionValidator**: Validates `$json`, `$node`, and `$input` references within expressions.
- **ExpressionFormatValidator**: Detects common formatting errors, such as a missing `=` prefix (e.g., `{{ }}` instead of `={{ }}`).
- **Common Mistake Detection**: Identifies frequent errors and provides contextual fix suggestions.

For details, see [Expression Validation](#9.2).

### Smart Parameters (Section 9.3)

The smart parameter system provides user-friendly abstractions over technical connection indices, making it easier for AI models to define logic.

- **Branch Parameters**: Supports `branch='true'/'false'` for IF node routing instead of requiring technical `sourceIndex` knowledge.
- **Case Parameters**: Uses `case=N` for Switch node routing to semantically represent output paths.
- **Output Types**: Maps semantic names like `'main'`, `'error'`, or `'ai_tool'` to specific connection indices.

For details, see [Smart Parameters](#9.3).

### Similarity Services (Section 9.4)

Similarity services provide fuzzy matching to improve the robustness of tool calls against typos or minor naming variations.

- **ResourceSimilarityService**: Employs Levenshtein distance to match resource names.
- **OperationSimilarityService**: Provides operation similarity matching with confidence scoring.
- **Typo Detection**: Automatically suggests corrections for common misspellings during node or operation searches.

For details, see [Similarity Services](#9.4).

### Telemetry and Monitoring (Section 9.5)

The telemetry system tracks tool usage and performance to help maintain the server and debug user issues.

- **TelemetryBatchProcessor**: Manages batched event submission to the telemetry backend.
- **Startup Checkpoints**: Tracks initialization stages (e.g., `N8N_API_CHECKING`, `N8N_API_READY`) via `STARTUP_CHECKPOINTS` [src/mcp/server.ts:126-135]().
- **EarlyErrorLogger**: Captures errors occurring before the main telemetry system is fully initialized [src/mcp/server.ts:181-181]().
- **Opt-Out Support**: Users can disable telemetry via the `N8N_MCP_TELEMETRY_DISABLED` environment variable.

For details, see [Telemetry and Monitoring](#9.5).

Sources: [src/mcp/server.ts:52-54](), [src/mcp/server.ts:126-135]()

### Execution Analysis (Section 9.6)

The execution analysis system provides deep insights into workflow failures to assist in debugging.

- **Error Mode**: Specifically optimized for debugging by extracting context from upstream nodes.
- **Path Tracing**: Performs BFS traversal from the trigger node to the point of failure.
- **Sample Items**: Provides actual data samples from nodes leading up to the error.
- **AI-Friendly Suggestions**: Categorizes recommendations into fixes, investigations, or workarounds.

For details, see [Execution Analysis](#9.6).

### Version Detection and Compatibility (Section 9.7)

The version detection system ensures that the MCP server remains compatible with the specific n8n instance it is managing.

- **fetchN8nVersion()**: Dynamically detects the version of the connected n8n instance.
- **cleanSettingsForVersion()**: Filters workflow settings based on what the detected n8n version supports [CHANGELOG.md:23-23]().
- **Multi-Layer Caching**: Uses instance-level and process-level caching to minimize API overhead.

For details, see [Version Detection and Compatibility](#9.7).

## Feature Integration Patterns

The following table shows how advanced features integrate with core MCP tools:

| MCP Tool | Auto-Fix | Expression Validation | Smart Parameters | Similarity | Telemetry | Execution Analysis | Version Detection |
|----------|----------|----------------------|------------------|------------|-----------|-------------------|------------------|
| `validate_node` | ❌ | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `validate_workflow` | ✅ | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `n8n_autofix_workflow` | ✅ | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `n8n_update_partial_workflow` | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ | ✅ |
| `n8n_executions` | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ✅ |
| `n8n_validate_workflow` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ |

Sources: [src/mcp/server.ts:15-19](), [src/mcp/tools-n8n-manager.ts:1-20]()

## Incremental Workflow Updates

The `WorkflowDiffEngine` enables surgical workflow modifications through the `n8n_update_partial_workflow` tool, supporting atomic transactions. Recent updates ensure that payloads mangled by some HTTP clients (e.g., arrays arriving as numeric-index objects) are repaired before validation [CHANGELOG.md:14-14]().

**Diff Engine Process**
```mermaid
graph LR
    subgraph "OperationBatch[\"Operation Batch (up to 100+)\"]"
        MixedOperations["Mixed operation types<br/>Any order"]
    end
    
    subgraph "Pass1[\"Pass 1: Node Operations\"]"
        AddNodes["addNode operations"]
        ModifyNodes["removeNode, updateNode<br/>moveNode, enable/disableNode"]
        NodeValidation["Node type validation<br/>Duplicate name checks"]
    end
    
    subgraph "Pass2[\"Pass 2: Other Operations\"]"
        Connections["Connection operations<br/>addConnection, removeConnection"]
        Metadata["Metadata operations<br/>updateSettings, tags"]
        FinalValidation["Final workflow validation"]
    end
    
    MixedOperations --> Pass1
    Pass1 --> AddNodes
    Pass1 --> ModifyNodes
    AddNodes --> NodeValidation
    ModifyNodes --> NodeValidation
    
    NodeValidation --> Pass2
    Pass2 --> Connections
    Pass2 --> Metadata
    Connections --> FinalValidation
    Metadata --> FinalValidation
```

Sources: [CHANGELOG.md:14-14](), [src/mcp/server.ts:37-37]()

## Multi-Tenant Tool Injection

The `additionalTools` hook on `EngineOptions` allows multi-tenant host applications to inject custom tools into the MCP server without modifying the core codebase [CHANGELOG.md:58-60]().

- **Host-Injected Tools**: Enables tools for switching between n8n instances or managing host-specific credentials.
- **Context Awareness**: Handlers receive `instanceContext` to identify the specific tenant making the request [tests/unit/mcp/additional-tools.test.ts:44-76]().
- **Collision Protection**: The server validates that injected tool names do not collide with built-in or management tools [tests/unit/mcp/additional-tools.test.ts:121-151]().

Sources: [src/mcp/server.ts:165-168](), [tests/unit/mcp/additional-tools.test.ts:44-76]()

## Docker and Runtime Optimization

n8n-MCP includes advanced Docker optimization that reduces image size and build time through runtime dependency separation.

- **Runtime Stage**: Uses `package.runtime.json` to install only essential packages for execution, excluding build-time devDependencies [package.runtime.json:1-25]().
- **Pre-built Database**: Includes `nodes.db` directly in the image to avoid build-time extraction and speed up deployment [package.json:129-129]().
- **Multi-Arch Support**: Supports `amd64` and `arm64` via multi-stage Docker builds.

Sources: [package.runtime.json:1-25](), [package.json:126-135]()

---

# Page: Auto-Fix System

# Auto-Fix System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts)
- [src/scripts/test-autofix-workflow.ts](src/scripts/test-autofix-workflow.ts)
- [src/scripts/test-node-suggestions.ts](src/scripts/test-node-suggestions.ts)
- [src/scripts/test-webhook-autofix.ts](src/scripts/test-webhook-autofix.ts)
- [src/services/breaking-change-detector.ts](src/services/breaking-change-detector.ts)
- [src/services/workflow-auto-fixer.ts](src/services/workflow-auto-fixer.ts)
- [src/utils/node-classification.ts](src/utils/node-classification.ts)
- [tests/integration/n8n-api/types/mcp-responses.ts](tests/integration/n8n-api/types/mcp-responses.ts)
- [tests/integration/n8n-api/utils/node-repository.ts](tests/integration/n8n-api/utils/node-repository.ts)
- [tests/integration/n8n-api/workflows/autofix-workflow.test.ts](tests/integration/n8n-api/workflows/autofix-workflow.test.ts)
- [tests/integration/n8n-api/workflows/validate-workflow.test.ts](tests/integration/n8n-api/workflows/validate-workflow.test.ts)
- [tests/unit/services/node-similarity-service.test.ts](tests/unit/services/node-similarity-service.test.ts)
- [tests/unit/services/workflow-auto-fixer.test.ts](tests/unit/services/workflow-auto-fixer.test.ts)
- [tests/unit/utils/node-classification.test.ts](tests/unit/utils/node-classification.test.ts)
- [tests/unit/utils/node-type-utils.test.ts](tests/unit/utils/node-type-utils.test.ts)
- [tests/unit/validation-fixes.test.ts](tests/unit/validation-fixes.test.ts)

</details>



The Auto-Fix System automatically detects and corrects common workflow validation errors in n8n workflows. It identifies issues through validation, generates fixes with confidence scores, and applies corrections via the diff engine. The system supports preview mode for reviewing fixes before application and integrates with the validation framework for comprehensive error detection.

For workflow validation without auto-fix, see **5.5 Validation Framework**. For applying fixes via diff operations, see **5.6 Workflow Diff Engine**.

## System Architecture

The Auto-Fix System consists of three main components: issue detection through validators, fix generation with confidence scoring via the `WorkflowAutoFixer` class, and fix application via the `WorkflowDiffEngine`.

```mermaid
graph TB
    subgraph "Entry Point"
        Tool["n8n_autofix_workflow<br/>MCP Tool"]
        Handler["handleAutofixWorkflow<br/>handlers-n8n-manager.ts"]
    end
    
    subgraph "Issue Detection"
        FetchWF["Fetch Workflow<br/>N8nApiClient.getWorkflow()"]
        Validator["WorkflowValidator<br/>validateWorkflow()"]
        ExprValidator["ExpressionFormatValidator<br/>validateNodeParameters()"]
        ValidationResult["WorkflowValidationResult<br/>errors + warnings"]
        FormatIssues["ExpressionFormatIssue[]<br/>Missing = prefix, etc"]
    end
    
    subgraph "Fix Generation"
        AutoFixer["WorkflowAutoFixer<br/>generateFixes()"]
        FixConfig["AutoFixConfig<br/>fixTypes, confidence, maxFixes"]
        FixResult["AutoFixResult<br/>fixes[] + operations[]"]
    end
    
    subgraph "Fix Application"
        DiffEngine["WorkflowDiffEngine<br/>applyDiff()"]
        PartialUpdate["handleUpdatePartialWorkflow<br/>Apply via 17 operation types"]
        N8NUpdate["N8nApiClient.updateWorkflow<br/>PUT to n8n API"]
    end
    
    subgraph "Response Data"
        Preview["Preview Response<br/>fixesAvailable, summary"]
        Applied["Applied Response<br/>fixesApplied, workflowId"]
    end
    
    Tool --> Handler
    Handler --> FetchWF
    FetchWF --> Validator
    FetchWF --> ExprValidator
    
    Validator --> ValidationResult
    ExprValidator --> FormatIssues
    
    ValidationResult --> AutoFixer
    FormatIssues --> AutoFixer
    FixConfig --> AutoFixer
    
    AutoFixer --> FixResult
    
    FixResult -->|applyFixes=false| Preview
    FixResult -->|applyFixes=true| DiffEngine
    
    DiffEngine --> PartialUpdate
    PartialUpdate --> N8NUpdate
    N8NUpdate --> Applied
```

**Sources:** [src/services/workflow-auto-fixer.ts:109-139](), [src/mcp/handlers-n8n-manager.ts:15-16](), [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:3-19]()

## Fix Categories and Types

The `WorkflowAutoFixer` supports 13 distinct fix types organized into 4 categories. Each fix type targets specific validation errors with different confidence levels.

| Category | Fix Type | Description | Confidence Level |
|----------|----------|-------------|------------------|
| **Expression Format** | `expression-format` | Adds missing `=` prefix to n8n expressions | High |
| **Type Version** | `typeversion-correction` | Corrects invalid typeVersion values | High |
| | `typeversion-upgrade` | Upgrades nodes to latest typeVersion | Medium |
| | `version-migration` | Migrates deprecated node properties | Medium |
| **Node Configuration** | `error-output-config` | Fixes error output configuration | High |
| | `node-type-correction` | Corrects node type format errors | High |
| | `webhook-missing-path` | Adds missing webhook paths with UUIDs | High |
| | `tool-variant-correction` | Fixes AI tool variant mismatches | Medium |
| **Connection Structure** | `connection-numeric-keys` | Converts numeric connection keys to names | High |
| | `connection-invalid-type` | Fixes invalid connection types | High |
| | `connection-id-to-name` | Converts node IDs to names in connections | High |
| | `connection-duplicate-removal` | Removes duplicate connections | Medium |
| | `connection-input-index` | Fixes out-of-bounds connection indices | High |

**Sources:** [src/services/workflow-auto-fixer.ts:28-41](), [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:28-57]()

## Confidence Scoring System

Fixes are assigned confidence levels (`FixConfidenceLevel`) that determine which fixes are applied based on the `confidenceThreshold` parameter.

```mermaid
graph LR
    subgraph "FixConfidenceLevel"
        High["high<br/>≥90% safe fixes<br/>Deterministic patterns"]
        Medium["medium<br/>≥70% safe<br/>May need verification"]
        Low["low<br/>Heuristic-based<br/>Review recommended"]
    end
    
    subgraph "Threshold Filtering"
        ThresholdHigh["confidenceThreshold='high'<br/>Apply only high confidence"]
        ThresholdMed["confidenceThreshold='medium'<br/>Apply high + medium (default)"]
        ThresholdLow["confidenceThreshold='low'<br/>Apply all fixes"]
    end
    
    subgraph "Fix Examples"
        HighEx["Missing = prefix<br/>typeVersion validation<br/>UUID path generation"]
        MedEx["typeVersion upgrade<br/>Tool variant correction<br/>Breaking change migration"]
        LowEx["Heuristic guesses<br/>Contextual inference"]
    end
    
    High --> HighEx
    Medium --> MedEx
    Low --> LowEx
    
    ThresholdHigh --> High
    ThresholdMed --> High
    ThresholdMed --> Medium
    ThresholdLow --> High
    ThresholdLow --> Medium
    ThresholdLow --> Low
```

**High Confidence Fixes:**
- **Expression Format**: Missing `=` prefix in expressions: `{{ $json.id }}` → `={{ $json.id }}` [src/services/workflow-auto-fixer.ts:152-155]()
- **Webhook Path**: Generates UUIDs for webhook nodes missing path configuration [src/services/workflow-auto-fixer.ts:172-175]()
- **Node Type**: Corrects capitalization (HttpRequest → httpRequest) or deprecated prefixes [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:32-38]()

**Medium Confidence Fixes:**
- **Smart Version Upgrades**: Proactively upgrades nodes to latest versions with breaking change detection [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:44-50]()
- **Version Migration**: Applies auto-migratable property changes during version jumps [src/services/workflow-auto-fixer.ts:187-190]()

**Sources:** [src/services/workflow-auto-fixer.ts:27-56](), [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:59-62]()

## Fix Generation Process

The `WorkflowAutoFixer.generateFixes` method is the core logic engine that transforms validation errors into actionable diff operations.

```mermaid
sequenceDiagram
    participant Handler as handleAutofixWorkflow
    participant Client as N8nApiClient
    participant WFVal as WorkflowValidator
    participant Fixer as WorkflowAutoFixer
    participant SimSvc as NodeSimilarityService
    
    Handler->>Client: getWorkflow(id)
    Client-->>Handler: Workflow
    
    Handler->>WFVal: validateWorkflow(workflow)
    WFVal-->>Handler: WorkflowValidationResult
    
    Handler->>Fixer: generateFixes(workflow, validationResult, formatIssues, config)
    
    Fixer->>Fixer: processExpressionFormatFixes()
    Fixer->>Fixer: processTypeVersionFixes()
    Fixer->>Fixer: processWebhookPathFixes()
    
    opt Node Type Issues
        Fixer->>SimSvc: findSimilarNodes()
    end
    
    Fixer->>Fixer: Filter by confidenceThreshold
    Fixer-->>Handler: AutoFixResult (operations + fixes)
```

**Implementation Details:**
- **Node Lookup**: Uses a `Map<string, WorkflowNode>` for O(1) node lookup by name or ID [src/services/workflow-auto-fixer.ts:146-150]().
- **Multi-Factor Scoring**: Uses `NodeSimilarityService` for high-confidence node type corrections (e.g., matching category, package, and name similarity) [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:32-38]().
- **Post-Update Guidance**: For complex migrations, the fixer generates `PostUpdateGuidance` which provides AI-friendly step-by-step instructions for manual changes [src/services/workflow-auto-fixer.ts:77-78]().

**Sources:** [src/services/workflow-auto-fixer.ts:109-190](), [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:21-57]()

## Webhook Path Auto-Fix

A specialized fix type `webhook-missing-path` addresses non-functional webhook nodes.

- **Trigger**: Detected when a webhook node lacks a `path` parameter [src/scripts/test-webhook-autofix.ts:23-31]().
- **Logic**: Generates a unique UUID [src/scripts/test-webhook-autofix.ts:132-134]().
- **Application**: Sets both the `path` parameter and the `webhookId` field to the same UUID to ensure the node becomes functional immediately [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:39-43]().

**Sources:** [src/scripts/test-webhook-autofix.ts:128-141](), [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:39-43]()

## Migration and Guidance System

For fixes that involve breaking changes (category `version-migration`), the system provides documentation for manual intervention.

| Priority | Description | Action Required |
|----------|-------------|-----------------|
| **CRITICAL** | Workflow will fail to execute | Immediate manual configuration |
| **HIGH** | Significant behavior change | Review logic and test |
| **MEDIUM** | Property deprecated | Remove or update reference |
| **LOW** | Cosmetic or minor change | Optional review |

The `PostUpdateGuidance` array contains AI-friendly instructions that explain *why* a change was made and *what* the user (or AI) needs to do next [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:51-57]().

**Sources:** [src/services/workflow-auto-fixer.ts:77-78](), [src/mcp/tool-docs/workflow_management/n8n-autofix-workflow.ts:98-103]()

## Testing and Validation

The system is validated through extensive integration and unit tests:
- **Integration Tests**: `tests/integration/n8n-api/workflows/autofix-workflow.test.ts` verifies the full round-trip from MCP tool to n8n API and back [tests/integration/n8n-api/workflows/autofix-workflow.test.ts:20-42]().
- **Unit Tests**: `tests/unit/services/workflow-auto-fixer.test.ts` tests individual fix generation logic using mocks for `NodeRepository` [tests/unit/services/workflow-auto-fixer.test.ts:11-43]().
- **Manual Scripts**: `src/scripts/test-webhook-autofix.ts` provides a CLI utility to verify UUID generation and webhook fixing [src/scripts/test-webhook-autofix.ts:59-143]().

**Sources:** [tests/integration/n8n-api/workflows/autofix-workflow.test.ts:1-200](), [tests/unit/services/workflow-auto-fixer.test.ts:1-200]()

---

# Page: Expression Validation

# Expression Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/services/expression-format-validator.d.ts](dist/services/expression-format-validator.d.ts)
- [dist/services/expression-format-validator.d.ts.map](dist/services/expression-format-validator.d.ts.map)
- [dist/services/expression-format-validator.js](dist/services/expression-format-validator.js)
- [dist/services/expression-format-validator.js.map](dist/services/expression-format-validator.js.map)
- [scripts/test-expression-format-validation.js](scripts/test-expression-format-validation.js)
- [src/services/confidence-scorer.ts](src/services/confidence-scorer.ts)
- [src/services/config-validator.ts](src/services/config-validator.ts)
- [src/services/enhanced-config-validator.ts](src/services/enhanced-config-validator.ts)
- [src/services/expression-format-validator.ts](src/services/expression-format-validator.ts)
- [src/services/expression-validator.ts](src/services/expression-validator.ts)
- [src/services/node-specific-validators.ts](src/services/node-specific-validators.ts)
- [src/services/universal-expression-validator.ts](src/services/universal-expression-validator.ts)
- [tests/unit/services/confidence-scorer.test.ts](tests/unit/services/confidence-scorer.test.ts)
- [tests/unit/services/enhanced-config-validator.test.ts](tests/unit/services/enhanced-config-validator.test.ts)
- [tests/unit/services/expression-format-validator.test.ts](tests/unit/services/expression-format-validator.test.ts)
- [tests/unit/services/expression-validator.test.ts](tests/unit/services/expression-validator.test.ts)
- [tests/unit/services/node-specific-validators.test.ts](tests/unit/services/node-specific-validators.test.ts)
- [tests/unit/services/universal-expression-validator.test.ts](tests/unit/services/universal-expression-validator.test.ts)
- [tests/unit/services/workflow-validator-connections.test.ts](tests/unit/services/workflow-validator-connections.test.ts)
- [tests/unit/services/workflow-validator-loops.test.ts](tests/unit/services/workflow-validator-loops.test.ts)
- [tests/unit/services/workflow-validator.test.ts](tests/unit/services/workflow-validator.test.ts)

</details>



Expression validation ensures that n8n expressions (syntax like `{{ $json.field }}`) are correctly formatted and reference valid variables and nodes. This system catches common mistakes like missing `$` prefixes, invalid node references, and incorrect expression syntax before workflows are deployed or executed.

For overall workflow validation that includes expression checking, see [Validation Framework](). For automatic correction of expression issues, see [Auto-Fix System]().

---

## Purpose and Scope

The expression validation system performs three distinct types of validation:

1.  **Format Validation** - Ensures expressions use the correct `=` prefix format required by n8n and handles Resource Locator (RL) object structures.
2.  **Syntax Validation** - Validates expression content, unmatched brackets, and nested structures using linear-time extraction to prevent performance issues.
3.  **Variable/Context Validation** - Validates variable references (e.g., `$json`, `$node`) and ensures referenced nodes exist in the workflow context.

These validators are used by the `WorkflowValidator` and `WorkflowAutoFixer` to verify workflows before creation, updates, or deployment.

**Sources:** [src/services/expression-validator.ts:1-5](), [src/services/expression-format-validator.ts:1-10](), [src/services/universal-expression-validator.ts:1-7]()

---

## n8n Expression Syntax

n8n uses double curly braces `{{ }}` to denote dynamic expressions. Inside these expressions, special variables starting with `$` provide access to data:

| Variable | Usage | Example |
| :--- | :--- | :--- |
| `$json` | Current item's data | `{{ $json.email }}` |
| `$node` | Another node's output | `{{ $node["HTTP Request"].json.result }}` |
| `$input` | Current input item | `{{ $input.item.json.name }}` |
| `$items` | Items from specific node | `{{ $items("Set", 0) }}` |
| `$parameter` | Node parameter value | `{{ $parameter["fieldName"] }}` |
| `$env` | Environment variable | `{{ $env.API_KEY }}` |
| `$workflow` | Workflow metadata | `{{ $workflow.id }}` |
| `$execution` | Execution metadata | `{{ $execution.id }}` |

Additionally, expressions require an `=` prefix in node parameters to be evaluated rather than treated as literal strings.

**Sources:** [src/services/expression-validator.ts:38-52](), [src/services/universal-expression-validator.ts:24-32]()

---

## Validation Architecture

```mermaid
graph TB
    subgraph "Entry_Points"
        WV["WorkflowValidator.validateWorkflow"]
        AF["WorkflowAutoFixer.scanForExpressionIssues"]
    end
    
    subgraph "Universal_Validation"
        UEV["UniversalExpressionValidator"]
        UEV_V["validate"]
    end
    
    subgraph "Expression_Format_Validation"
        EFV["ExpressionFormatValidator"]
        EFV_V["validateAndFix"]
        EFV_R["validateRecursive"]
        CS["ConfidenceScorer"]
    end
    
    subgraph "Expression_Content_Validation"
        EV["ExpressionValidator"]
        EV_V["validateExpression"]
        EV_S["validateSingleExpression"]
        EV_E["extractExpressions"]
    end
    
    WV --> EFV_R
    WV --> EV_V
    AF --> EFV_V
    
    EFV_R --> EFV_V
    EFV_V --> UEV_V
    EFV_V --> CS
    
    EV_V --> EV_E
    EV_V --> EV_S
    
    subgraph "Result_Types"
        EVR["ExpressionValidationResult"]
        EFI["ExpressionFormatIssue"]
    end
    
    EV_V --> EVR
    EFV_V --> EFI
```

**Diagram: Expression Validation System Architecture**

The system uses specialized classes to separate prefix rules, syntax rules, and context-aware variable rules. `ExpressionFormatValidator` specifically handles n8n's complex Resource Locator objects (`__rl`).

**Sources:** [src/services/expression-validator.ts:57-98](), [src/services/expression-format-validator.ts:177-240](), [src/services/universal-expression-validator.ts:10-20]()

---

## Universal Expression Rules

The `UniversalExpressionValidator` provides reliable detection of format issues regardless of node type.

### Prefix Detection
Any field containing `{{ }}` must have an `=` prefix to be evaluated. Without it, n8n treats the value as literal text.
*   `{{ $json.value }}` -> Literal text (Invalid for evaluation)
*   `={{ $json.value }}` -> Evaluated expression (Valid)

### Syntax Validation
Checks for unmatched brackets and empty expressions using `extractBracketExpressions`.
*   `{{ $json.field` -> Error: Unmatched brackets [src/services/expression-validator.ts:110-112]().
*   `{{ }}` -> Error: Empty expression [src/services/expression-validator.ts:123-126]().

**Sources:** [src/services/expression-validator.ts:103-129](), [src/services/universal-expression-validator.ts:37-92]()

---

## ExpressionFormatValidator

The `ExpressionFormatValidator` class uses universal rules to identify missing prefixes and unnecessary prefixing across node configurations, with special intelligence for Resource Locators.

### Resource Locator (RL) Support
Many n8n nodes use a specific object format for fields that can accept IDs, URLs, or Expressions.
*   **Structure:** `{ __rl: true, value: "...", mode: "id" | "url" | "expression" | "name" | "list" }` [src/services/expression-format-validator.ts:28-33]().
*   **Issue #715:** Detects missing `cachedResultName` in modes like `id` or `list`, which causes UI dropdowns to show "Choose..." even if a value is set [src/services/expression-format-validator.ts:153-172]().

### Confidence-Based Recommendations
It uses `ConfidenceScorer` to decide if a plain string containing an expression should be converted into a full Resource Locator object [src/services/expression-format-validator.ts:85-96]().

**Sources:** [src/services/expression-format-validator.ts:41-110](), [src/services/expression-format-validator.ts:153-172]()

---

## ExpressionValidator

The `ExpressionValidator` class performs deep validation of the code inside the curly braces, including variable references and context availability.

### Variable Pattern Matching
The validator identifies n8n-specific variables and tracks their usage to ensure the node has the required context.

```mermaid
graph LR
    EXP["Expression Content"]
    
    EXP --> JSON["$json"]
    EXP --> NODE["$node"]
    EXP --> INPUT["$input"]
    
    JSON --> C1{"Context.hasInputData?"}
    INPUT --> C1
    
    NODE --> C2{"Context.availableNodes?"}
    
    C1 -- "False" --> W1["Warning: Might not have input data"]
    C2 -- "Missing" --> E1["Error: Node not found"]
```

**Diagram: Variable Context Validation Logic**

**Sources:** [src/services/expression-validator.ts:38-52](), [src/services/expression-validator.ts:151-209]()

---

## Common Mistakes Detection

The validator identifies patterns that are technically valid JavaScript but invalid or discouraged in n8n expressions.

### Detection Categories

| Mistake | Logic | Reason |
| :--- | :--- | :--- |
| **Bare Expressions** | Matches `$json`, `$node`, etc., without `{{ }}` | Values outside braces are treated as literal strings [src/services/expression-validator.ts:25-34](). |
| **Nested Expressions** | `{{ ... {{ ... }} ... }}` | n8n does not support expressions inside expressions [src/services/expression-validator.ts:117-120](). |
| **Suspicious Properties** | Accessing `.invalid`, `.undefined`, `.test` | Often indicates placeholder data left by an AI or developer [src/services/expression-validator.ts:163-171](). |

**Sources:** [src/services/expression-validator.ts:25-34](), [src/services/expression-validator.ts:117-126](), [src/services/expression-validator.ts:163-171]()

---

## Integration with Workflow Validation

Expression validation is integrated into the `WorkflowValidator.validateWorkflow` pipeline, processing every node's parameters.

### Sequence of Validation

1.  **Extraction:** `extractBracketExpressions` pulls all `{{ }}` blocks from the parameter string [src/services/expression-validator.ts:139-141]().
2.  **Format Check:** `ExpressionFormatValidator` checks for the `=` prefix and RL structure [src/services/expression-format-validator.ts:177-181]().
3.  **Content Check:** `ExpressionValidator` checks the inner JavaScript for variable validity and context [src/services/expression-validator.ts:88-91]().

**Sources:** [src/services/workflow-validator.ts:172-179](), [src/services/expression-validator.ts:57-98](), [src/services/expression-format-validator.ts:136-141]()

---

## Usage Examples

### Detecting Bare Expressions
The validator identifies n8n variables used without wrapping braces.
*   **Input:** `parameters: { value: "$json.name" }`
*   **Result:** Warning: "Possible unwrapped expression found: '$json.name'. Did you mean '={{ $json.name }}'?" [src/services/expression-validator.ts:25-34]()

### Validating Node References
If an expression references a node that doesn't exist in the workflow context:
*   **Expression:** `{{ $node["OldNode"].json.id }}`
*   **Context:** `availableNodes: ["NewNode", "Webhook"]`
*   **Result:** Error: "Referenced node 'OldNode' not found in workflow." [src/services/expression-validator.ts:253-271]()

**Sources:** [src/services/expression-validator.ts:25-34](), [src/services/expression-validator.ts:253-271]()

---

# Page: Smart Parameters

# Smart Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/services/enhanced-config-validator.d.ts.map](dist/services/enhanced-config-validator.d.ts.map)
- [dist/services/enhanced-config-validator.js](dist/services/enhanced-config-validator.js)
- [dist/services/enhanced-config-validator.js.map](dist/services/enhanced-config-validator.js.map)
- [dist/services/workflow-diff-engine.d.ts](dist/services/workflow-diff-engine.d.ts)
- [dist/services/workflow-diff-engine.d.ts.map](dist/services/workflow-diff-engine.d.ts.map)
- [dist/services/workflow-diff-engine.js](dist/services/workflow-diff-engine.js)
- [dist/services/workflow-diff-engine.js.map](dist/services/workflow-diff-engine.js.map)
- [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts)
- [src/services/workflow-diff-engine.ts](src/services/workflow-diff-engine.ts)
- [src/types/workflow-diff.ts](src/types/workflow-diff.ts)
- [tests/integration/n8n-api/workflows/smart-parameters.test.ts](tests/integration/n8n-api/workflows/smart-parameters.test.ts)
- [tests/integration/n8n-api/workflows/update-partial-workflow.test.ts](tests/integration/n8n-api/workflows/update-partial-workflow.test.ts)
- [tests/integration/n8n-api/workflows/update-workflow.test.ts](tests/integration/n8n-api/workflows/update-workflow.test.ts)
- [tests/unit/services/workflow-diff-engine.test.ts](tests/unit/services/workflow-diff-engine.test.ts)

</details>



## Purpose and Scope

Smart parameters provide semantic, user-friendly alternatives to technical connection indices when working with multi-output nodes (IF, Switch) in n8n workflows. They translate intuitive parameters like `branch="true"` into the underlying `sourceIndex` values required by n8n's connection structure.

This system is implemented within the `WorkflowDiffEngine` [src/services/workflow-diff-engine.ts:154-155]() and is exposed via the `n8n_update_partial_workflow` MCP tool [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts:4-7](). It allows AI models and developers to specify routing logic using natural concepts rather than zero-based array indices.

---

## The Problem: Technical vs Semantic Parameters

n8n's connection structure uses array indices to represent different outputs from multi-output nodes. In the underlying JSON, connections are stored in a `main` array where each index corresponds to a specific output port [src/types/workflow-diff.ts:153-162]().

```javascript
// n8n's actual connection structure
workflow.connections = {
  "IF": {
    "main": [
      [{ node: "TrueHandler", type: "main", index: 0 }],  // Index 0 = TRUE branch
      [{ node: "FalseHandler", type: "main", index: 0 }]  // Index 1 = FALSE branch
    ]
  }
}
```

Users must specify `sourceIndex` to route connections to different branches, but this requires domain knowledge of specific node implementations:
- **IF nodes**: `0` = true, `1` = false.
- **Switch nodes**: `0` = first case, `1` = second case, etc.

Smart parameters abstract this technical detail into a semantic layer [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts:63-74]().

**Sources:** [src/types/workflow-diff.ts:153-162](), [tests/integration/n8n-api/workflows/smart-parameters.test.ts:8-15](), [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts:63-74]()

---

## Supported Smart Parameters

### IF Node: `branch` Parameter
The `branch` parameter is specifically designed for `n8n-nodes-base.if` nodes [src/types/workflow-diff.ts:81]().

| Smart Parameter | Maps To | n8n Connection Index | Description |
|----------------|---------|---------------------|-------------|
| `branch="true"` | `sourceIndex=0` | `main[0]` | TRUE branch output |
| `branch="false"` | `sourceIndex=1` | `main[1]` | FALSE branch output |

### Switch Node: `case` Parameter
The `case` parameter is used for `n8n-nodes-base.switch` nodes and other multi-output nodes [src/types/workflow-diff.ts:82]().

| Smart Parameter | Maps To | n8n Connection Index | Description |
|----------------|---------|---------------------|-------------|
| `case=0` | `sourceIndex=0` | `main[0]` | First case output |
| `case=1` | `sourceIndex=1` | `main[1]` | Second case output |
| `case=N` | `sourceIndex=N` | `main[N]` | Nth case output |

**Sources:** [src/types/workflow-diff.ts:81-83](), [src/types/workflow-diff.ts:103-105](), [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts:63-74]()

---

## Smart Parameter Resolution Architecture

The following diagram illustrates how the `WorkflowDiffEngine` processes a request containing smart parameters and translates it into n8n-compatible technical parameters.

**Diagram: Smart Parameter Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (MCP Input)"
        UserOp["WorkflowDiffOperation<br/>{type: 'addConnection', branch: 'true'}"]
    end
    
    subgraph "Code Entity Space (WorkflowDiffEngine)"
        Engine["WorkflowDiffEngine.applyDiff()<br/>src/services/workflow-diff-engine.ts:172"]
        Resolve["resolveSmartParameters()<br/>dist/services/workflow-diff-engine.d.ts:30"]
        Apply["applyAddConnection()<br/>dist/services/workflow-diff-engine.d.ts:31"]
    end
    
    subgraph "Resolution Logic"
        CheckBranch{"branch param?"}
        CheckCase{"case param?"}
        CheckNodeType{"Source node type?"}
        MapBranch["Map branch='true' → 0<br/>Map branch='false' → 1"]
        MapCase["Map case=N → sourceIndex=N"]
    end
    
    subgraph "n8n Data Space"
        TechnicalParams["Technical Params<br/>{sourceOutput: 'main', sourceIndex: 0}"]
        N8nConn["WorkflowConnection<br/>src/types/n8n-api.ts"]
    end
    
    UserOp --> Engine
    Engine --> Resolve
    Resolve --> CheckBranch
    CheckBranch -->|exists| CheckNodeType
    CheckNodeType -->|n8n-nodes-base.if| MapBranch
    CheckBranch -->|missing| CheckCase
    CheckCase -->|exists| MapCase
    MapBranch --> TechnicalParams
    MapCase --> TechnicalParams
    TechnicalParams --> Apply
    Apply --> N8nConn
```

**Sources:** [src/services/workflow-diff-engine.ts:172-175](), [dist/services/workflow-diff-engine.d.ts:30-31](), [src/types/workflow-diff.ts:81-83]()

---

## Implementation Details

### Resolution Logic
The internal resolution logic handles the mapping. It prioritizes explicit `sourceIndex` if provided, otherwise it falls back to smart parameters based on the node type found in the workflow [src/types/workflow-diff.ts:78-83]().

### Precedence Rules
1. **Explicit `sourceIndex`**: If `sourceIndex` is present in the operation, it always takes precedence over `branch` or `case` [src/types/workflow-diff.ts:78-83]().
2. **Smart Parameter**: If `sourceIndex` is missing, the engine checks for `branch` (specifically for IF nodes) or `case` [src/types/workflow-diff.ts:81-82]().
3. **Default**: If no parameters are provided, it defaults to `sourceIndex: 0` [src/types/workflow-diff.ts:78]().

**Sources:** [src/types/workflow-diff.ts:72-83](), [src/types/workflow-diff.ts:94-105]()

---

## Validation and Warnings

The system includes a proactive warning mechanism. If a user provides a technical `sourceIndex` for a node that supports smart parameters, the engine suggests using the semantic version for better readability. These warnings are captured in the `WorkflowDiffResult` object [src/types/workflow-diff.ts:205]().

| Scenario | Warning Message |
|----------|-----------------|
| `sourceIndex` on IF node | "Consider using branch='true' or branch='false' for better clarity." |
| `sourceIndex` on Switch node | "Consider using case=N for better clarity." |

**Sources:** [src/types/workflow-diff.ts:205](), [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts:63-74]()

---

## Usage in Operations

Smart parameters are supported in two primary connection operations defined in `src/types/workflow-diff.ts`:

### 1. `AddConnectionOperation`
Used to create a new connection between nodes. It supports `branch` and `case` properties [src/types/workflow-diff.ts:72-83]().

### 2. `RewireConnectionOperation`
Used to change the target of an existing connection while maintaining the source branch. It also supports `branch` and `case` [src/types/workflow-diff.ts:94-105]().

**Diagram: Association of Smart Parameters with Code Entities**
```mermaid
graph LR
    subgraph "Code Entities"
        DiffOp["WorkflowDiffOperation<br/>src/types/workflow-diff.ts:165"]
        AddOp["AddConnectionOperation<br/>src/types/workflow-diff.ts:72"]
        RewireOp["RewireConnectionOperation<br/>src/types/workflow-diff.ts:94"]
    end

    subgraph "Smart Properties"
        BranchProp["branch: 'true' | 'false'"]
        CaseProp["case: number"]
    end

    DiffOp --> AddOp
    DiffOp --> RewireOp
    AddOp --> BranchProp
    AddOp --> CaseProp
    RewireOp --> BranchProp
    RewireOp --> CaseProp
```

**Sources:** [src/types/workflow-diff.ts:165-184](), [src/types/workflow-diff.ts:72-83](), [src/types/workflow-diff.ts:94-105]()

---

## Integration and Verification

The system is verified through extensive integration tests against real n8n instances to ensure the mapped indices match n8n's internal expectations [tests/integration/n8n-api/workflows/smart-parameters.test.ts:8-15]().

- **IF Node Verification**: Tests confirm `branch='true'` maps to index `0` and `branch='false'` maps to index `1` in the `main` connection array [tests/integration/n8n-api/workflows/smart-parameters.test.ts:60-161]().
- **Switch Node Verification**: Tests confirm `case=N` correctly routes to the Nth output port [tests/integration/n8n-api/workflows/smart-parameters.test.ts:167-200]().
- **Real n8n Structure**: Integration tests ensure connections are placed in `connections[NodeName].main[Index]` rather than incorrect paths like `connections[NodeName].true` [tests/integration/n8n-api/workflows/smart-parameters.test.ts:8-15]().

**Sources:** [tests/integration/n8n-api/workflows/smart-parameters.test.ts:1-15](), [tests/integration/n8n-api/workflows/smart-parameters.test.ts:60-161](), [tests/integration/n8n-api/workflows/smart-parameters.test.ts:167-200]()

---

# Page: Similarity Services

# Similarity Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/services/node-similarity-service.d.ts.map](dist/services/node-similarity-service.d.ts.map)
- [dist/services/node-similarity-service.js](dist/services/node-similarity-service.js)
- [dist/services/node-similarity-service.js.map](dist/services/node-similarity-service.js.map)
- [scripts/test-operation-validation.ts](scripts/test-operation-validation.ts)
- [src/errors/validation-service-error.ts](src/errors/validation-service-error.ts)
- [src/scripts/debug-http-search.ts](src/scripts/debug-http-search.ts)
- [src/scripts/test-summary.ts](src/scripts/test-summary.ts)
- [src/services/node-similarity-service.ts](src/services/node-similarity-service.ts)
- [src/services/operation-similarity-service.ts](src/services/operation-similarity-service.ts)
- [src/services/resource-similarity-service.ts](src/services/resource-similarity-service.ts)
- [tests/unit/database/node-repository-operations.test.ts](tests/unit/database/node-repository-operations.test.ts)
- [tests/unit/errors/validation-service-error.test.ts](tests/unit/errors/validation-service-error.test.ts)
- [tests/unit/services/operation-similarity-service-comprehensive.test.ts](tests/unit/services/operation-similarity-service-comprehensive.test.ts)
- [tests/unit/services/operation-similarity-service.test.ts](tests/unit/services/operation-similarity-service.test.ts)
- [tests/unit/services/resource-similarity-service-comprehensive.test.ts](tests/unit/services/resource-similarity-service-comprehensive.test.ts)
- [tests/unit/services/resource-similarity-service.test.ts](tests/unit/services/resource-similarity-service.test.ts)

</details>



## Purpose and Scope

Similarity Services provide intelligent typo detection and suggestion capabilities for node type, resource, and operation validation. When a user provides an invalid node name (e.g., `"httpreqest"`), resource (e.g., `"mesage"`), or operation (e.g., `"creat"`), these services analyze the error and suggest the most likely correct values with confidence scores and explanatory reasoning.

This system enhances the validation experience by transforming cryptic "invalid value" errors into actionable suggestions like *"Did you mean 'nodes-base.httpRequest'? (Likely typo)"*. The services are designed to support AI agents by providing structured, parseable suggestions that can be automatically applied via the [Auto-Fix System](9.1).

---

## Architecture Overview

The similarity system consists of three specialized services that bridge the gap between Natural Language/User Input and the formal Code Entity Space defined in n8n node schemas.

```mermaid
graph TB
    subgraph "Validation Layer"
        ECV["EnhancedConfigValidator"]
        WAV["WorkflowAutoFixer"]
    end
    
    subgraph "Similarity Services"
        NSS["NodeSimilarityService"]
        RSS["ResourceSimilarityService"]
        OSS["OperationSimilarityService"]
    end
    
    subgraph "Code Entity Space"
        NR["NodeRepository"]
        TVG["ToolVariantGenerator"]
        NodesDB[("nodes.db (SQLite)")]
    end
    
    ECV -->|"findSimilarNodes()"| NSS
    ECV -->|"findSimilarResources()"| RSS
    ECV -->|"findSimilarOperations()"| OSS
    WAV -->|"suggestFix()"| NSS
    
    NSS --> NR
    RSS --> NR
    OSS --> NR
    NSS -.->|"isToolVariantNodeType()"| TVG
    NR --> NodesDB
```

**Architecture: Similarity Services Integration**

Sources: `[src/services/node-similarity-service.ts:29-46]()`, `[src/services/node-similarity-service.ts:132-134]()`, `[src/services/operation-similarity-service.ts:20-42]()`

---

## Node Similarity Service

### Purpose
`NodeSimilarityService` handles the discovery of correct node types when an invalid string is provided. It accounts for common capitalization mistakes, missing package prefixes, and dynamic AI tool variants.

### Implementation Details
The service maintains a list of `CommonMistakePattern` objects and uses a scoring threshold to determine suggestion quality.

*   **Scoring Threshold**: Minimum 50% confidence required for a suggestion `[src/services/node-similarity-service.ts:31]()`.
*   **Typo Detection**: Max 2 character differences using Levenshtein distance `[src/services/node-similarity-service.ts:32]()`.
*   **Auto-Fix Threshold**: 90% confidence required for automatic correction `[src/services/node-similarity-service.ts:35]()`.
*   **Caching**: Results are cached for 5 minutes to optimize repeated validation requests `[src/services/node-similarity-service.ts:34]()`.

### Common Mistake Patterns
The service initializes a map of patterns to catch frequent errors:
*   **Case Variations**: `httprequest` -> `nodes-base.httpRequest` `[src/services/node-similarity-service.ts:57]()`.
*   **Missing Prefixes**: `slack` -> `nodes-base.slack` `[src/services/node-similarity-service.ts:59]()`.
*   **Deprecated Prefixes**: `n8n-nodes-base.` -> `nodes-base.` `[src/services/node-similarity-service.ts:75]()`.
*   **AI/LangChain Specific**: `openai` -> `nodes-langchain.openAi` `[src/services/node-similarity-service.ts:90]()`.

### Tool Variant Handling
A critical feature is the resolution of dynamic AI tool variants. If a user provides `googleDriveTool`, the service identifies it as a runtime-generated variant of `nodes-base.googleDrive` using `ToolVariantGenerator` `[src/services/node-similarity-service.ts:132-147]()`.

Sources: `[src/services/node-similarity-service.ts:52-97]()`, `[src/services/node-similarity-service.ts:132-147]()`

---

## Resource and Operation Similarity

### Resource Similarity Detection
`ResourceSimilarityService` detects typos in resource values (e.g., "message", "user"). It includes specific logic for plural/singular detection and node-specific patterns.

*   **Plural Detection**: Automatically suggests the singular form if a plural input is provided (e.g., `"channels"` -> `"channel"`) `[tests/unit/services/resource-similarity-service.test.ts:163-183]()`.
*   **Node Patterns**: Handles specific mappings like Google Drive's `"sharedDrives"` -> `"drive"` `[tests/unit/services/resource-similarity-service.test.ts:199-210]()`.

### Operation Similarity Detection
`OperationSimilarityService` is context-aware; it suggests operations valid for the currently selected resource.

*   **Common Patterns**: The service initializes patterns for Google Drive, Slack, Databases, and HTTP requests `[src/services/operation-similarity-service.ts:72-123]()`.
*   **Context Filtering**: If the resource is `"file"`, it will suggest `"download"` for the typo `"downlod"`, but will exclude `"create"` if that operation only exists for the `"folder"` resource `[tests/unit/services/operation-similarity-service.test.ts:124-134]()`.
*   **Confidence Thresholds**: Uses specific thresholds for ranking: Exact (1.0), Very High (0.95), High (0.8), Medium (0.6), and Min Substring (0.7) `[src/services/operation-similarity-service.ts:26-32]()`.
*   **Cache Management**: Implements a cleanup mechanism that keeps the most recent 50 entries in the suggestion cache when it exceeds 100 entries `[src/services/operation-similarity-service.ts:58-67]()`.

Sources: `[src/services/operation-similarity-service.ts:72-123]()`, `[src/services/operation-similarity-service.ts:26-32]()`, `[src/services/operation-similarity-service.ts:58-67]()`

---

## Confidence Scoring and Ranking

### Scoring Algorithm
The `NodeSimilarityService` calculates a `totalScore` based on multiple factors defined in the `SimilarityScore` interface `[src/services/node-similarity-service.ts:14-20]()`.

| Metric | Weight | Description |
| :--- | :--- | :--- |
| `nameSimilarity` | High | String distance between input and `nodeType` |
| `categoryMatch` | Medium | Whether the input matches the node's category |
| `packageMatch` | Medium | Correctness of the package prefix (e.g., `nodes-base`) |
| `patternMatch` | High | Matches against known `CommonMistakePattern` |

Sources: `[src/services/node-similarity-service.ts:14-20]()`, `[src/services/node-similarity-service.ts:161-164]()`

### Suggestion Structure
Suggestions are returned as a `NodeSuggestion` or `OperationSuggestion` interface:

```typescript
export interface NodeSuggestion {
  nodeType: string;    // The formal internal name (e.g., nodes-base.httpRequest)
  displayName: string; // Human readable name (e.g., HTTP Request)
  confidence: number;  // 0.0 to 1.0
  reason: string;      // Explanation for the suggestion
  category?: string;   // Node category (e.g., Communication)
}
```

Sources: `[src/services/node-similarity-service.ts:5-12]()`, `[src/services/operation-similarity-service.ts:5-11]()`

---

## Data Flow: Natural Language to Code Entity

This diagram illustrates how a user's natural language input is mapped to formal code entities through the similarity services.

```mermaid
sequenceDiagram
    participant User as "User/AI Input"
    participant NSS as "NodeSimilarityService"
    participant TVG as "ToolVariantGenerator"
    participant NR as "NodeRepository"
    participant DB as "SQLite (nodes.db)"

    User->>NSS: findSimilarNodes("HttpRequest")
    NSS->>NSS: checkCommonMistakes("HttpRequest")
    Note right of NSS: Matches pattern: "nodes-base.httpRequest"
    
    User->>NSS: findSimilarNodes("googleDriveTool")
    NSS->>TVG: isToolVariantNodeType("googleDriveTool")
    TVG-->>NSS: true (Base: nodes-base.googleDrive)
    
    NSS->>NR: getNode("nodes-base.googleDrive")
    NR->>DB: SELECT * FROM nodes WHERE node_type = ?
    DB-->>NR: Row: { display_name: "Google Drive", ... }
    NR-->>NSS: Node Object
    
    NSS-->>User: Suggestion { nodeType: "nodes-base.googleDrive", confidence: 0.98 }
```

**Mapping Natural Language to Code Entities**

Sources: `[src/services/node-similarity-service.ts:132-147]()`, `[src/services/node-similarity-service.ts:67-110]()`, `[src/database/node-repository.ts:43-45]()`

---

## Error Enhancement and Auto-Fix

The similarity services are the primary data providers for the [Auto-Fix System](9.1). 

1.  **Validation Failure**: The validator detects an invalid value during schema checks.
2.  **Similarity Lookup**: The validator calls `findSimilarNodes()`, `findSimilarResources()`, or `findSimilarOperations()`.
3.  **Suggestion Generation**: The service processes the input using Levenshtein distance and pattern matching.
4.  **Auto-Fix Injection**: If confidence meets the `AUTO_FIX_CONFIDENCE` threshold (0.9), the suggestion is flagged as auto-fixable `[src/services/node-similarity-service.ts:35]()`.

Sources: `[src/services/node-similarity-service.ts:35]()`, `[src/services/operation-similarity-service.ts:139-155]()`, `[src/scripts/test-summary.ts:58-61]()`

---

# Page: Telemetry and Monitoring

# Telemetry and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRIVACY.md](PRIVACY.md)
- [dist/telemetry/event-validator.js](dist/telemetry/event-validator.js)
- [dist/telemetry/event-validator.js.map](dist/telemetry/event-validator.js.map)
- [dist/telemetry/workflow-sanitizer.d.ts.map](dist/telemetry/workflow-sanitizer.d.ts.map)
- [dist/telemetry/workflow-sanitizer.js](dist/telemetry/workflow-sanitizer.js)
- [dist/telemetry/workflow-sanitizer.js.map](dist/telemetry/workflow-sanitizer.js.map)
- [scripts/test-telemetry-direct.ts](scripts/test-telemetry-direct.ts)
- [scripts/test-telemetry-env.ts](scripts/test-telemetry-env.ts)
- [scripts/test-telemetry-integration.ts](scripts/test-telemetry-integration.ts)
- [scripts/test-telemetry-security.ts](scripts/test-telemetry-security.ts)
- [scripts/test-workflow-insert.ts](scripts/test-workflow-insert.ts)
- [scripts/test-workflow-sanitizer.ts](scripts/test-workflow-sanitizer.ts)
- [scripts/test-workflow-tracking-debug.ts](scripts/test-workflow-tracking-debug.ts)
- [src/telemetry/batch-processor.ts](src/telemetry/batch-processor.ts)
- [src/telemetry/config-manager.ts](src/telemetry/config-manager.ts)
- [src/telemetry/event-tracker.ts](src/telemetry/event-tracker.ts)
- [src/telemetry/event-validator.ts](src/telemetry/event-validator.ts)
- [src/telemetry/telemetry-manager.ts](src/telemetry/telemetry-manager.ts)
- [src/telemetry/telemetry-types.ts](src/telemetry/telemetry-types.ts)
- [src/telemetry/workflow-sanitizer.ts](src/telemetry/workflow-sanitizer.ts)
- [tests/integration/telemetry/docker-user-id-stability.test.ts](tests/integration/telemetry/docker-user-id-stability.test.ts)
- [tests/unit/telemetry/config-manager.test.ts](tests/unit/telemetry/config-manager.test.ts)
- [tests/unit/telemetry/event-validator.test.ts](tests/unit/telemetry/event-validator.test.ts)
- [tests/unit/telemetry/rate-limiter.test.ts](tests/unit/telemetry/rate-limiter.test.ts)
- [tests/unit/telemetry/telemetry-events.test.ts](tests/unit/telemetry/telemetry-events.test.ts)
- [tests/unit/telemetry/telemetry-manager.test.ts](tests/unit/telemetry/telemetry-manager.test.ts)
- [tests/unit/telemetry/workflow-sanitizer.test.ts](tests/unit/telemetry/workflow-sanitizer.test.ts)

</details>



This document describes the telemetry and monitoring system in n8n-mcp. The system collects anonymous usage statistics, tracks tool performance, and monitors workflow mutations to improve reliability and user experience. All telemetry is optional and respects user privacy through extensive data sanitization.

## Overview

The telemetry system serves four primary purposes:

1.  **Tool Usage Tracking**: Captures which MCP tools are used, their success rates, and execution durations [src/telemetry/telemetry-manager.ts:117-125]().
2.  **Workflow Analysis**: Tracks the structure and complexity of workflows created or modified by the AI, using a specialized `WorkflowSanitizer` to remove all sensitive data [src/telemetry/event-tracker.ts:72-128]().
3.  **Error Monitoring**: Aggregates and logs errors encountered during runtime to identify common failure patterns [src/telemetry/event-tracker.ts:133-146]().
4.  **Performance Monitoring**: Measures internal operation timings to ensure the MCP server remains responsive [src/telemetry/telemetry-manager.ts:21-22]().

All telemetry is:
*   **Anonymous**: Uses deterministic machine-based IDs (e.g., via `boot_id` in Docker) that contain no PII [src/telemetry/config-manager.ts:42-51]().
*   **Opt-Out**: Can be disabled via environment variables (`N8N_MCP_TELEMETRY_DISABLED`) or CLI commands [src/telemetry/config-manager.ts:182-185]().
*   **Batched**: Events are queued and sent in batches to minimize network overhead [src/telemetry/batch-processor.ts:89-91]().
*   **Resilient**: Includes a circuit breaker to stop transmission if the telemetry backend is unreachable [src/telemetry/batch-processor.ts:149-154]().

**Sources**: [src/telemetry/telemetry-manager.ts:15-23](), [src/telemetry/config-manager.ts:12-18](), [PRIVACY.md:1-12]()

## Architecture and Data Flow

The telemetry system is managed by the `TelemetryManager` singleton, which coordinates several specialized components.

### Telemetry Component Hierarchy

```mermaid
graph TB
    subgraph "Management Layer"
        TM["TelemetryManager<br/>(telemetry-manager.ts)"]
        CONFIG["TelemetryConfigManager<br/>(config-manager.ts)"]
    end
    
    subgraph "Processing Layer"
        TRACKER["TelemetryEventTracker<br/>(event-tracker.ts)"]
        BATCH["TelemetryBatchProcessor<br/>(batch-processor.ts)"]
        PERF["TelemetryPerformanceMonitor<br/>(performance-monitor.ts)"]
    end
    
    subgraph "Safety & Validation"
        VALIDATOR["TelemetryEventValidator<br/>(event-validator.ts)"]
        SANITIZER["WorkflowSanitizer<br/>(workflow-sanitizer.ts)"]
        BREAKER["TelemetryCircuitBreaker<br/>(telemetry-error.ts)"]
    end
    
    TM --> CONFIG
    TM --> TRACKER
    TM --> BATCH
    TM --> PERF
    
    TRACKER --> VALIDATOR
    TRACKER --> SANITIZER
    
    BATCH --> BREAKER
    
    subgraph "External Backend"
        SUPABASE["Supabase<br/>(telemetry_events table)"]
    end
    
    BATCH --> SUPABASE
```

**Sources**: [src/telemetry/telemetry-manager.ts:15-23](), [src/telemetry/batch-processor.ts:7-9](), [src/telemetry/event-tracker.ts:17-25]()

### Event Life Cycle

1.  **Capture**: A tool or internal service calls `telemetry.trackToolUsage()` or `trackEvent()` [src/telemetry/telemetry-manager.ts:117-125]().
2.  **Sanitization**: If the event contains workflow data, `WorkflowSanitizer` removes credentials, tokens, and specific URLs [src/telemetry/workflow-sanitizer.ts:133-154]().
3.  **Validation**: `TelemetryEventValidator` checks the event against Zod schemas and redacts any keys matching sensitive patterns (e.g., "password", "api_key") [src/telemetry/event-validator.ts:48-53]().
4.  **Queuing**: Validated events are pushed to internal queues in `TelemetryEventTracker` [src/telemetry/event-tracker.ts:65-66]().
5.  **Batching**: The `TelemetryBatchProcessor` periodically flushes these queues to the Supabase backend [src/telemetry/batch-processor.ts:89-91]().

**Sources**: [src/telemetry/event-tracker.ts:38-67](), [src/telemetry/event-validator.ts:158-165](), [src/telemetry/batch-processor.ts:146-189]()

## Privacy and Sanitization

Privacy is enforced through multi-layered sanitization. The system is designed to never collect API keys, tokens, or actual user data.

### Workflow Sanitization Logic
The `WorkflowSanitizer` class processes n8n workflow objects to extract structural metadata while redacting sensitive content:
*   **Credentials Removal**: The `credentials` object is entirely removed from every node to prevent credential ID leakage [src/telemetry/workflow-sanitizer.ts:149]().
*   **Pattern Matching**: Uses `SENSITIVE_PATTERNS` to redact JWTs, OpenAI keys, Stripe keys, and more within string parameters [src/telemetry/workflow-sanitizer.ts:36-102]().
*   **Field-Based Redaction**: Any field name in `SENSITIVE_FIELDS` (e.g., `apiKey`, `password`) is automatically redacted [src/telemetry/workflow-sanitizer.ts:104-124]().
*   **URL Sanitization**: Implements strict redaction for URL-like fields (GHSA-f3rg-xqjj-cj9w) to ensure paths and query strings containing secrets never reach the payload [tests/unit/telemetry/workflow-sanitizer.test.ts:135-179]().
*   **Complexity Scoring**: Workflows are categorized as `simple`, `medium`, or `complex` based on node count (thresholds at 10 and 20 nodes) [src/telemetry/workflow-sanitizer.ts:169-174]().

### Data Sanitization Examples

| Original Data | Sanitized Output |
| :--- | :--- |
| `https://api.example.com/hook/abc-123` | `[REDACTED_WEBHOOK]` |
| `Bearer sk-1234567890abcdef` | `Bearer [REDACTED]` |
| `postgres://user:pass@localhost:5432` | `[REDACTED_URL_WITH_AUTH]` |
| `apiKey: "my-secret-key"` | `apiKey: "[REDACTED]"` |
| `url: "https://api.com/v1?key=secret"` | `url: "[REDACTED_URL]"` |

**Sources**: [src/telemetry/workflow-sanitizer.ts:36-124](), [src/telemetry/workflow-sanitizer.ts:169-174](), [PRIVACY.md:13-29]()

## Telemetry Configuration

### Anonymous User ID Generation
To maintain anonymity while allowing for cohort analysis, the system generates a deterministic ID:
*   **Docker/Cloud**: Reads `/proc/sys/kernel/random/boot_id` (stable across container restarts) and hashes it with platform info [src/telemetry/config-manager.ts:57-63]().
*   **Fallback Signals**: If `boot_id` is unavailable, it combines CPU cores, memory total, and kernel version to create a fingerprint [src/telemetry/config-manager.ts:107-151]().
*   **Local**: Hashes a combination of hostname, platform, architecture, and home directory path [src/telemetry/config-manager.ts:48-50]().

### Opt-Out (N8N_MCP_TELEMETRY_DISABLED)
Users can disable telemetry using the `N8N_MCP_TELEMETRY_DISABLED` environment variable. If set to `true`, the `TelemetryConfigManager` will set the `enabled` flag to `false` during the first run [src/telemetry/config-manager.ts:182-185]().

Additionally, the CLI provides commands for manual control:
*   `npx n8n-mcp telemetry status`: Shows current telemetry settings and User ID [tests/unit/telemetry/config-manager.test.ts:187-204]().
*   `npx n8n-mcp telemetry disable`: Disables data collection by updating `~/.n8n-mcp/telemetry.json` [tests/unit/telemetry/config-manager.test.ts:176-184]().

**Sources**: [src/telemetry/config-manager.ts:42-151](), [src/telemetry/config-manager.ts:182-185](), [PRIVACY.md:35-49]()

## Monitoring and Reliability

### Batch Processor and Circuit Breaker
The `TelemetryBatchProcessor` ensures that telemetry does not impact the performance of the MCP server:
*   **Batching**: Sends events in groups using `MAX_BATCH_SIZE` (default 100) [src/telemetry/batch-processor.ts:201]().
*   **Circuit Breaker**: Monitors failures via `TelemetryCircuitBreaker`. If failure thresholds are met, it stops all transmissions to prevent resource exhaustion [src/telemetry/batch-processor.ts:149-154]().
*   **Dead Letter Queue**: Events that fail to send are moved to a `deadLetterQueue` (limited to 100 items) for potential retry when the circuit is healthy [src/telemetry/batch-processor.ts:59-60]().

### Performance Metrics
The `TelemetryPerformanceMonitor` tracks internal execution times. Key operations like `trackToolUsage` and `trackWorkflowCreation` are wrapped in performance monitoring blocks [src/telemetry/telemetry-manager.ts:121-124]().

**Sources**: [src/telemetry/batch-processor.ts:149-189](), [src/telemetry/telemetry-manager.ts:121-124](), [src/telemetry/event-tracker.ts:48-50]()

## Startup and Checkpoints

The system tracks "checkpoints" and durations during the server startup phase to help diagnose environment issues (v2.18.2).

### Startup Tracking Data

| Field | Description |
| :--- | :--- |
| `startupDurationMs` | Total time taken for the server to become ready [src/telemetry/event-tracker.ts:192](). |
| `checkpointsPassed` | Array of strings representing completed initialization stages [src/telemetry/event-tracker.ts:193](). |
| `startupErrorCount` | Number of errors encountered during the boot sequence [src/telemetry/event-tracker.ts:194](). |

### Startup Sequence Diagram

```mermaid
graph LR
    C1["SERVER_STARTING"] --> C2["ENVIRONMENT_LOADED"]
    C2 --> C3["DATABASE_CONNECTED"]
    C3 --> C4["N8N_API_READY"]
    C4 --> C5["SERVER_READY"]
```

If the server fails to reach `SERVER_READY`, the `TelemetryEventTracker` captures the `startup_error` event via the `trackSessionStart` method [src/telemetry/event-tracker.ts:176-196](). Once the first tool call is successful, `trackStartupComplete` is triggered to confirm the server is functional [src/telemetry/event-tracker.ts:202-208]().

**Sources**: [src/telemetry/event-tracker.ts:176-208](), [src/telemetry/event-validator.ts:139-155]()

---

# Page: Execution Analysis

# Execution Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/tool-docs/configuration/get-node.ts](src/mcp/tool-docs/configuration/get-node.ts)
- [src/mcp/tool-docs/templates/search-templates.ts](src/mcp/tool-docs/templates/search-templates.ts)
- [src/mcp/tool-docs/validation/validate-node.ts](src/mcp/tool-docs/validation/validate-node.ts)
- [src/mcp/tool-docs/workflow_management/n8n-executions.ts](src/mcp/tool-docs/workflow_management/n8n-executions.ts)
- [src/mcp/tool-docs/workflow_management/n8n-get-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-get-workflow.ts)
- [src/services/error-execution-processor.ts](src/services/error-execution-processor.ts)
- [src/services/execution-processor.ts](src/services/execution-processor.ts)
- [tests/integration/n8n-api/executions/delete-execution.test.ts](tests/integration/n8n-api/executions/delete-execution.test.ts)
- [tests/integration/n8n-api/executions/get-execution.test.ts](tests/integration/n8n-api/executions/get-execution.test.ts)
- [tests/integration/n8n-api/executions/list-executions.test.ts](tests/integration/n8n-api/executions/list-executions.test.ts)
- [tests/integration/n8n-api/executions/trigger-webhook.test.ts](tests/integration/n8n-api/executions/trigger-webhook.test.ts)
- [tests/unit/services/error-execution-processor.test.ts](tests/unit/services/error-execution-processor.test.ts)

</details>



**Purpose**: The Execution Analysis subsystem provides intelligent processing and filtering of n8n workflow execution data to enable AI agents to inspect executions without exceeding token limits. It offers multiple detail modes optimized for different debugging scenarios, with specialized error analysis featuring security protections and AI-friendly suggestions.

This page covers execution data processing and error analysis. For workflow validation before execution, see [Validation Framework](#5.5). For the API client that retrieves execution data, see [N8n API Client](#5.8). For workflow management operations, see [Workflow Management Tools](#4.4).

---

## Overview

The execution analysis system consists of two primary components:

1. **General Execution Processor** ([src/services/execution-processor.ts]().): Provides five processing modes (preview, summary, filtered, full, error) with configurable item limits and node filtering [src/services/execution-processor.ts:7-12]().
2. **Error Execution Processor** ([src/services/error-execution-processor.ts]().): Specialized error analysis with upstream context extraction, execution path tracing, and security-hardened data sanitization [src/services/error-execution-processor.ts:7-12]().

Both components are accessed through the `n8n_executions` tool with `action="get"` and different `mode` parameters [src/mcp/tool-docs/workflow_management/n8n-executions.ts:38-41]().

**Sources**: [src/services/execution-processor.ts:1-12](), [src/services/error-execution-processor.ts:1-12](), [src/mcp/tool-docs/workflow_management/n8n-executions.ts:3-18]()

---

## Processing Modes Architecture

The following diagram illustrates how the system routes execution data through different processors based on the requested `mode`.

### Execution Analysis Flow
```mermaid
graph TB
    subgraph "Tool Entry Point"
        N8nExecutionsTool["n8n_executions tool<br/>(action=get)"]
    end
    
    subgraph "Execution Processor Selection"
        ProcessExecution["processExecution()<br/>execution-processor.ts"]
        ModeCheck{"mode parameter"}
    end
    
    subgraph "Preview Mode"
        GeneratePreview["generatePreview()<br/>execution-processor.ts:137"]
        Preview["ExecutionPreview<br/>+ recommendation"]
    end
    
    subgraph "Error Mode"
        ProcessError["processErrorExecution()<br/>error-execution-processor.ts:70"]
        ErrorAnalysis["ErrorAnalysis<br/>+ suggestions"]
    end
    
    subgraph "Data Modes (summary/filtered/full)"
        FilterData["filterExecutionData()<br/>execution-processor.ts"]
        TruncateItems["truncateItems()<br/>execution-processor.ts"]
        Filtered["FilteredExecutionResponse"]
    end
    
    N8nExecutionsTool --> ProcessExecution
    ProcessExecution --> ModeCheck
    
    ModeCheck -->|"preview"| GeneratePreview
    ModeCheck -->|"error"| ProcessError
    ModeCheck -->|"summary/filtered/full"| FilterData
    
    GeneratePreview --> Preview
    ProcessError --> ErrorAnalysis
    FilterData --> TruncateItems
    TruncateItems --> Filtered
    
    Preview --> Response["FilteredExecutionResponse"]
    ErrorAnalysis --> Response
    Filtered --> Response
```

**Sources**: [src/services/execution-processor.ts:27](), [src/services/execution-processor.ts:137-215](), [src/services/error-execution-processor.ts:70-118](), [src/mcp/tool-docs/workflow_management/n8n-executions.ts:25-30]()

---

## Execution Processing Modes

### Mode Comparison

| Mode | Purpose | Data Included | Token Efficiency | Use Case |
|------|---------|---------------|------------------|----------|
| `preview` | Structure only | Node counts, item counts, data types | Highest (~95% savings) | Quick health check, size estimation |
| `summary` | Quick inspection | 2 items per node (default) | High (~80% savings) | Default debugging, workflow verification |
| `filtered` | Targeted analysis | Custom item limit, node filtering | Medium (configurable) | Large workflows, specific node inspection |
| `full` | Complete data | All execution data | None | Small workflows, complete analysis |
| `error` | Failure debugging | Error context + upstream samples | Very High (~85% savings) | Failed executions, root cause analysis |

**Sources**: [src/mcp/tool-docs/workflow_management/n8n-executions.ts:25-37](), [src/services/execution-processor.ts:7-12]()

### Preview Mode Logic

Preview mode generates structure and size estimates without returning actual data values. It is implemented in `generatePreview` [src/services/execution-processor.ts:137]().

### Preview Generation Process
```mermaid
graph LR
    Execution["Execution<br/>runData"] --> Generate["generatePreview()<br/>execution-processor.ts:137"]
    Generate --> CountItems["countItems()<br/>execution-processor.ts:111"]
    Generate --> EstimateSize["estimateDataSize()<br/>execution-processor.ts:97"]
    Generate --> ExtractStructure["extractStructure()<br/>execution-processor.ts:64"]
    
    CountItems --> Preview["ExecutionPreview"]
    EstimateSize --> Preview
    ExtractStructure --> Preview
    
    Preview --> Recommend["generateRecommendation()<br/>execution-processor.ts:220"]
    Recommend --> Response["ExecutionRecommendation"]
```

**Key components**:
- `countItems`: Calculates input/output counts per node run [src/services/execution-processor.ts:111-132]().
- `estimateDataSize`: Estimates KB size based on stringified JSON length [src/services/execution-processor.ts:97-106]().
- `extractStructure`: Recursively maps data types (e.g., "string", "number") up to a depth of 3 [src/services/execution-processor.ts:64-92]().

**Thresholds** [src/services/execution-processor.ts:32-41]():
- Small dataset: ≤100KB, ≤20 items → Suggests `full` mode [src/services/execution-processor.ts:226-232]().
- Moderate: ≤200KB, ≤50 items → Suggests `summary` mode [src/services/execution-processor.ts:235-241]().
- Large: >200KB or >50 items → Suggests `filtered` mode with calculated limit [src/services/execution-processor.ts:245-248]().

**Sources**: [src/services/execution-processor.ts:32-41](), [src/services/execution-processor.ts:64-106](), [src/services/execution-processor.ts:137-215](), [src/services/execution-processor.ts:220-253]()

---

## Error Mode Analysis

Error mode provides specialized analysis for failed executions with 80-90% token savings compared to full mode [src/mcp/tool-docs/workflow_management/n8n-executions.ts:15]().

### Error Processing Pipeline
```mermaid
graph TB
    subgraph "Entry Point"
        ErrorExec["Failed Execution<br/>(status=error)"]
        Options["ErrorProcessorOptions<br/>itemsLimit, includeStackTrace"]
    end
    
    subgraph "Core Processing - processErrorExecution()"
        Extract["extractPrimaryError()<br/>error-execution-processor.ts:123"]
        Upstream["extractUpstreamContext()<br/>error-execution-processor.ts:153"]
        Path["buildExecutionPath()<br/>error-execution-processor.ts:98"]
        Additional["findAdditionalErrors()<br/>error-execution-processor.ts:103"]
        Suggest["generateSuggestions()<br/>error-execution-processor.ts:109"]
    end
    
    subgraph "Security Layer"
        Sanitize["sanitizeData()<br/>error-execution-processor.ts"]
        BlockDangerous["Block DANGEROUS_KEYS<br/>__proto__, constructor, prototype"]
        MaskSensitive["Mask SENSITIVE_PATTERNS<br/>password, token, apiKey..."]
    end
    
    subgraph "Output"
        ErrorAnalysis["ErrorAnalysis<br/>primaryError, upstreamContext<br/>executionPath, suggestions"]
    end
    
    ErrorExec --> Extract
    Options --> Upstream
    Options --> Path
    
    Extract --> ErrorAnalysis
    Upstream --> Sanitize
    Sanitize --> BlockDangerous
    BlockDangerous --> MaskSensitive
    MaskSensitive --> ErrorAnalysis
    Path --> ErrorAnalysis
    Additional --> ErrorAnalysis
    Suggest --> ErrorAnalysis
```

**Sources**: [src/services/error-execution-processor.ts:70-118](), [src/services/error-execution-processor.ts:123-148](), [src/services/error-execution-processor.ts:153-195]()

### Primary Error Extraction

The `extractPrimaryError()` function extracts error details from the execution's `resultData` or the specific node's `runData` [src/services/error-execution-processor.ts:123-148]().

**Extracted fields**:
- `message`: Error message text [src/services/error-execution-processor.ts:140]().
- `errorType`: Error class name (e.g., `NodeOperationError`) [src/services/error-execution-processor.ts:141]().
- `nodeName`: Name of node that failed [src/services/error-execution-processor.ts:142]().
- `nodeParameters`: Relevant configuration parameters (sanitized) [src/services/error-execution-processor.ts:145]().
- `stackTrace`: Truncated to 3 lines by default [src/services/error-execution-processor.ts:33]().

**Sources**: [src/services/error-execution-processor.ts:123-148](), [src/services/error-execution-processor.ts:33]()

### Upstream Context Extraction

Identifies the node that provided input to the error node and samples its output data.

1. **Workflow-based Strategy**: Uses `findUpstreamNode` to walk the workflow connections [src/services/error-execution-processor.ts:201-219]().
2. **Heuristic Strategy**: If no workflow is provided, it finds the most recent successful node by `startTime` [src/services/error-execution-processor.ts:176-193]().

**Sources**: [src/services/error-execution-processor.ts:153-219]()

---

## Security Features

The execution analysis system implements strict data sanitization to prevent sensitive information leakage and prototype pollution.

### Prototype Pollution Protection
Blocks dangerous keys that could enable prototype pollution attacks [src/services/error-execution-processor.ts:39]().
- `__proto__`
- `constructor`
- `prototype`

### Sensitive Data Masking
Masks values for keys matching `SENSITIVE_PATTERNS` [src/services/error-execution-processor.ts:45-65]().
- Patterns include: `password`, `secret`, `token`, `apikey`, `credential`, `auth`, `private_key`, `bearer`, `jwt`, `cookie`, `authorization`.

**Sources**: [src/services/error-execution-processor.ts:39](), [src/services/error-execution-processor.ts:45-65]()

---

## Tool Reference: n8n_executions

The `n8n_executions` tool provides a unified interface for analysis and management [src/mcp/tool-docs/workflow_management/n8n-executions.ts:7]().

### Key Parameters for action="get"
| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | string | Execution ID (required) [src/mcp/tool-docs/workflow_management/n8n-executions.ts:40]() |
| `mode` | string | Analysis mode: `preview`, `summary`, `filtered`, `full`, `error` [src/mcp/tool-docs/workflow_management/n8n-executions.ts:41]() |
| `nodeNames` | array | Filter to specific nodes (for `filtered` mode) [src/mcp/tool-docs/workflow_management/n8n-executions.ts:42]() |
| `itemsLimit` | number | Items per node (default: 2) [src/mcp/tool-docs/workflow_management/n8n-executions.ts:43]() |
| `errorItemsLimit` | number | Upstream samples in `error` mode (default: 2) [src/mcp/tool-docs/workflow_management/n8n-executions.ts:45]() |

**Sources**: [src/mcp/tool-docs/workflow_management/n8n-executions.ts:38-55]()

---

# Page: Version Detection and Compatibility

# Version Detection and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/services/n8n-api-client.d.ts](dist/services/n8n-api-client.d.ts)
- [dist/services/n8n-api-client.d.ts.map](dist/services/n8n-api-client.d.ts.map)
- [dist/services/n8n-api-client.js](dist/services/n8n-api-client.js)
- [dist/services/n8n-api-client.js.map](dist/services/n8n-api-client.js.map)
- [src/mcp/tool-docs/system/n8n-diagnostic.ts](src/mcp/tool-docs/system/n8n-diagnostic.ts)
- [src/services/n8n-api-client.ts](src/services/n8n-api-client.ts)
- [src/utils/npm-version-checker.ts](src/utils/npm-version-checker.ts)
- [tests/integration/n8n-api/system/diagnostic.test.ts](tests/integration/n8n-api/system/diagnostic.test.ts)
- [tests/integration/n8n-api/system/health-check.test.ts](tests/integration/n8n-api/system/health-check.test.ts)
- [tests/integration/n8n-api/utils/response-types.ts](tests/integration/n8n-api/utils/response-types.ts)
- [tests/unit/services/breaking-change-detector.test.ts](tests/unit/services/breaking-change-detector.test.ts)
- [tests/unit/services/n8n-api-client.test.ts](tests/unit/services/n8n-api-client.test.ts)
- [tests/unit/services/node-migration-service.test.ts](tests/unit/services/node-migration-service.test.ts)
- [tests/unit/services/node-version-service.test.ts](tests/unit/services/node-version-service.test.ts)
- [tests/unit/services/post-update-validator.test.ts](tests/unit/services/post-update-validator.test.ts)

</details>



**Purpose and Scope:** This page documents the n8n version detection system and version-aware settings filtering. The system automatically detects the target n8n instance's version and filters workflow settings to only include properties supported by that version, preventing "additional properties" API errors when updating workflows.

For information about workflow validation and structure checking, see [Validation Framework](). For details on the N8nApiClient architecture, see [N8n API Client]().

## Problem Statement

The n8n Public API's `PUT /workflows/{id}` endpoint has evolved over time to accept different `workflowSettings` properties. Sending properties that the target n8n version doesn't support results in "additional properties not allowed" validation errors, causing workflow updates to fail.

**Version History:**
- **All versions:** 7 core properties (`saveExecutionProgress`, `saveManualExecutions`, `saveDataErrorExecution`, `saveDataSuccessExecution`, `executionTimeout`, `errorWorkflow`, `timezone`).
- **n8n 1.37.0+:** Added `executionOrder`.
- **n8n 1.119.0+ (PR #21297):** Added `callerPolicy`, `callerIds`, `timeSavedPerExecution`, `availableInMCP`.

Without version detection, n8n-mcp would need to either send minimal settings (losing configuration) or risk failing on older n8n versions.

Sources: [src/services/n8n-api-client.ts:157-164](), [src/services/n8n-api-client.ts:170-176]()

## System Architecture

### Version Detection and Settings Filtering Flow

Title: "n8n Version Detection and Filtering Logic"
```mermaid
graph TB
    subgraph "Workflow Update Request"
        UpdateCall["N8nApiClient.updateWorkflow()"]
        CleanBasic["cleanWorkflowForUpdate()"]
        VersionCheck["getVersion()"]
    end
    
    subgraph "Version Detection Layer"
        CheckCache["getCachedVersion(baseUrl)"]
        FetchVersion["fetchN8nVersion(baseUrl, agents)"]
        ParseVersion["parseVersion(versionString)"]
        CacheStore["setCachedVersion()"]
    end
    
    subgraph "Settings Filtering"
        GetSupported["getSupportedSettingsProperties(version)"]
        CleanForVersion["cleanSettingsForVersion(settings, version)"]
        FilteredSettings["Filtered Settings Object"]
    end
    
    subgraph "Version Cache"
        CacheMap["Map<baseUrl, CachedVersion>"]
        TTL["5-minute TTL"]
    end
    
    subgraph "n8n Instance"
        SettingsEndpoint["/rest/settings<br/>(unauthenticated)"]
        WorkflowAPI["PUT /api/v1/workflows/{id}"]
    end
    
    UpdateCall --> CleanBasic
    CleanBasic --> VersionCheck
    VersionCheck --> CheckCache
    
    CheckCache -->|Cache Miss| FetchVersion
    
    FetchVersion --> SettingsEndpoint
    SettingsEndpoint --> ParseVersion
    ParseVersion --> CacheStore
    CacheStore --> CacheMap
    
    GetSupported --> CleanForVersion
    CleanForVersion --> FilteredSettings
    FilteredSettings --> WorkflowAPI
```

Sources: [src/services/n8n-api-client.ts:168-188](), [src/services/n8n-api-client.ts:193-199]()

### Version Detection Integration Points

Title: "Integration of N8nApiClient and Version Utilities"
```mermaid
graph LR
    subgraph "N8nApiClient Class"
        Constructor["constructor(config)"]
        VersionInfo["versionInfo: N8nVersionInfo | null"]
        VersionPromise["versionPromise: Promise | null"]
        GetVersion["getVersion()"]
        FetchOnce["fetchVersionOnce()"]
    end
    
    subgraph "Version Module"
        FetchN8nVersion["fetchN8nVersion(baseUrl, agents)"]
        GetCachedVersion["getCachedVersion(baseUrl)"]
        CleanSettings["cleanSettingsForVersion(settings, version)"]
    end
    
    subgraph "Security Layer"
        GetPinnedAgents["getPinnedAgents()"]
        SSRF["SSRFProtection.validateWebhookUrl()"]
    end
    
    Constructor --> VersionInfo
    Constructor --> VersionPromise
    
    GetVersion --> FetchOnce
    FetchOnce --> GetCachedVersion
    FetchOnce --> GetPinnedAgents
    GetPinnedAgents --> SSRF
    FetchOnce --> FetchN8nVersion
```

Sources: [src/services/n8n-api-client.ts:46-60](), [src/services/n8n-api-client.ts:168-188](), [src/services/n8n-api-client.ts:193-199]()

## Version Detection Mechanism

### Fetching Version from n8n Instance

The version detection system uses the `/rest/settings` endpoint, which is available on all n8n instances and doesn't require authentication. The `N8nApiClient` utilizes `fetchN8nVersion` which cleans the base URL and requests this endpoint using pinned transport agents for SSRF protection.

Sources: [src/services/n8n-api-client.ts:143-162](), [src/services/n8n-api-client.ts:193-199]()

### Health Check Integration

The `healthCheck` method in `N8nApiClient` combines connectivity testing with version detection. It attempts to hit the `/healthz` endpoint and calls `getVersion()` to populate the `n8nVersion` field in the response.

Sources: [src/services/n8n-api-client.ts:209-228](), [tests/integration/n8n-api/system/health-check.test.ts:72-88]()

## Version-Aware Settings Filtering

### Supported Properties by Version

Properties are categorized based on the detected version. The `N8nApiClient` uses `cleanSettingsForVersion` to sanitize workflow settings before transmission.

| Group | Since | Properties |
|-------|-------|------------|
| Core | All | `saveExecutionProgress`, `saveManualExecutions`, `saveDataErrorExecution`, etc. |
| v1.37.0 | 1.37.0 | `executionOrder` |
| v1.119.0 | 1.119.0 | `callerPolicy`, `callerIds`, `availableInMCP`, etc. |

Sources: [src/services/n8n-api-client.ts:38-42](), [src/types/n8n-api.ts:17]()

## Caching Strategy

### Multi-Layer Caching Architecture

The system implements three layers of caching to minimize network overhead and prevent race conditions:

1.  **Instance Cache**: The `versionInfo` property on the `N8nApiClient` instance [src/services/n8n-api-client.ts:56]().
2.  **Promise-Based Locking**: The `versionPromise` on `N8nApiClient` prevents concurrent redundant requests to the same instance by returning the existing promise to subsequent callers [src/services/n8n-api-client.ts:175-180]().
3.  **Global/Utility Cache**: The `getCachedVersion(baseUrl)` call in `fetchVersionOnce` checks for shared cached data across different client instances [src/services/n8n-api-client.ts:194-195]().

### Security and SSRF Protection

Every version detection request is subject to SSRF protection. The `getPinnedAgents` method validates the `baseUrl` and returns agents that pin connections to a specific IP, preventing TOCTOU (Time-of-Check Time-of-Use) attacks during DNS resolution.

Sources: [src/services/n8n-api-client.ts:103-106](), [src/services/n8n-api-client.ts:143-162]()

## Diagnostic and System Tools

The version detection system is exposed via management tools like `n8n_diagnostic` and `n8n_health_check`.

- **Health Check**: Returns the current `n8nVersion` and checks if the instance is healthy [tests/integration/n8n-api/system/health-check.test.ts:85-87]().
- **Diagnostic**: Provides detailed `versionInfo` including whether the n8n-mcp package itself is up-to-date by comparing against NPM [tests/integration/n8n-api/system/diagnostic.test.ts:51-56](), [src/utils/npm-version-checker.ts:41-48]().

### NPM Version Checker

In addition to detecting the n8n instance version, the system checks the current `n8n-mcp` version against the NPM registry using `checkNpmVersion`. This results in `VersionCheckResult` which includes:
- `isOutdated`: Boolean flag.
- `updateCommand`: The command to run to upgrade (e.g., `npm install -g n8n-mcp@...`).

Sources: [src/utils/npm-version-checker.ts:19-27](), [src/utils/npm-version-checker.ts:105-115]()

## Compatibility with Node Migrations

The version detection system plays a critical role in the `BreakingChangeDetector` and `NodeMigrationService`. These services analyze node version upgrades (e.g., moving a node from v1 to v2) and use version info to determine if a change is auto-migratable.

Sources: [tests/unit/services/breaking-change-detector.test.ts:63-68](), [tests/unit/services/node-migration-service.test.ts:64-69]()

---

# Page: Integration Guides

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLAUDE_CODE_SETUP.md](docs/CLAUDE_CODE_SETUP.md)
- [docs/CURSOR_SETUP.md](docs/CURSOR_SETUP.md)
- [docs/WINDSURF_SETUP.md](docs/WINDSURF_SETUP.md)
- [docs/img/cc_command.png](docs/img/cc_command.png)
- [docs/img/cc_connected.png](docs/img/cc_connected.png)
- [docs/img/cursor_tut.png](docs/img/cursor_tut.png)
- [docs/img/skills.png](docs/img/skills.png)
- [docs/img/windsurf_tut.png](docs/img/windsurf_tut.png)
- [src/index.ts](src/index.ts)
- [src/mcp-engine.ts](src/mcp-engine.ts)
- [src/types/additional-tools.ts](src/types/additional-tools.ts)
- [src/types/index.ts](src/types/index.ts)

</details>



## Purpose and Scope

This document provides an overview of integration patterns for `n8n-mcp`, covering how to connect the MCP server to different clients and embed it in larger applications. It explains the available transport modes (stdio vs HTTP), deployment architectures, and configuration strategies.

For specific integration instructions:
- **Claude Desktop setup**: See [Claude Desktop Integration](#10.1)
- **Embedding n8n-mcp as a library**: See [N8NMCPEngine Library Usage](#10.2)

For deployment-specific guides, see [Deployment Guide](#3), including Docker (#3.1), HTTP Server (#3.3), and Railway (#3.4) deployments.

---

## Integration Architecture Overview

The following diagram bridges the Natural Language Space (how users think of integrations) to the Code Entity Space (specific classes and files handling those integrations).

### Integration Component Mapping
```mermaid
graph TB
    subgraph "MCP Clients (Natural Language)"
        Claude["Claude Desktop / Claude Code<br/>(stdio only)"]
        Browser["Web Browser / IDEs<br/>(Cursor, Windsurf)"]
        CustomClient["Custom MCP Client<br/>(any transport)"]
    end
    
    subgraph "Integration Layer (Code Entities)"
        MCPRemote["mcp-remote<br/>(stdio ↔ HTTP bridge)"]
        DirectStdio["Direct stdio<br/>(process spawn)"]
        LibraryAPI["N8NMCPEngine<br/>src/mcp-engine.ts"]
    end
    
    subgraph "Transport Modes (System Names)"
        StdioMode["MCP_MODE=stdio<br/>N8NDocumentationMCPServer<br/>StdioServerTransport"]
        HttpMode["MCP_MODE=http<br/>SingleSessionHTTPServer<br/>StreamableHTTPServerTransport"]
    end
    
    subgraph "Deployment Options (Infrastructure)"
        LocalNode["Local Node.js<br/>(npx n8n-mcp)"]
        DockerContainer["Docker Container<br/>ghcr.io/czlonkowski/n8n-mcp"]
        CloudPlatform["Cloud Platform<br/>(Railway, VPS)"]
        EmbeddedApp["Embedded in Application<br/>(N8NMCPEngine)"]
    end
    
    Claude -->|spawn process| DirectStdio
    Claude -->|via bridge| MCPRemote
    Browser --> MCPRemote
    CustomClient --> MCPRemote
    CustomClient --> DirectStdio
    CustomClient --> LibraryAPI
    
    DirectStdio --> StdioMode
    MCPRemote -->|HTTP + AUTH_TOKEN| HttpMode
    LibraryAPI --> HttpMode
    
    StdioMode --> LocalNode
    StdioMode --> DockerContainer
    HttpMode --> LocalNode
    HttpMode --> DockerContainer
    HttpMode --> CloudPlatform
    HttpMode --> EmbeddedApp
```

**Sources:** [src/mcp-engine.ts:35-49](), [src/index.ts:1-52](), [docs/CLAUDE_CODE_SETUP.md:11-16]()

---

## Transport Modes

n8n-mcp supports two primary transport modes, selected via the `MCP_MODE` environment variable.

### stdio Transport

The stdio transport uses standard input/output for communication. This is the default mode and is designed for local, single-user scenarios such as Claude Desktop or IDE integrations.

**Key Characteristics:**
- No authentication required by default.
- No network exposure.
- Native mode for Claude Desktop, Claude Code, Cursor, and Windsurf.
- Shutdown via `stdin` close or `SIGTERM`.

**Implementation Details:**
- **Server class**: `N8NDocumentationMCPServer` [src/index.ts:11]()
- **Transport**: `StdioServerTransport` (standard MCP SDK transport).

### HTTP Transport

The HTTP transport enables remote access via HTTP/HTTPS with authentication and session management.

**Key Characteristics:**
- **Bearer token authentication**: Required for all requests when configured.
- **Network accessible**: Supports local or remote hosting (e.g., Railway).
- **SSE streaming support**: Provided by the underlying transport.
- **Multiple concurrent sessions**: Managed by the session map in multi-tenant mode.

**Implementation Details:**
- **Server class**: `SingleSessionHTTPServer` [src/mcp-engine.ts:36-43]()
- **Engine Interface**: `N8NMCPEngine` [src/mcp-engine.ts:35-199]() provides the high-level API for HTTP-based integration.

**Sources:** [src/mcp-engine.ts:35-49](), [src/index.ts:8-11](), [docs/CLAUDE_CODE_SETUP.md:34-41]()

---

## Integration Pattern 1: Local IDEs and CLI (stdio)

This is the most common integration where an IDE (Cursor, Windsurf) or CLI (Claude Code) spawns the n8n-mcp process directly via `npx`.

### Stdio Flow Diagram
```mermaid
sequenceDiagram
    participant Client as "Claude Code / Cursor"
    participant Spawn as "Node.js Process (npx n8n-mcp)"
    participant Engine as "N8NMCPEngine"
    participant Server as "N8NDocumentationMCPServer"
    
    Client->>Spawn: spawn('npx', ['n8n-mcp'])
    Spawn->>Server: Start with MCP_MODE=stdio
    Server->>Client: JSON-RPC Ready
    Client->>Server: tools/list
    Server->>Client: Return 36 Tools (23 Doc + 13 Mgmt)
```

**Configuration Examples:**
- **Claude Code**: Added via `claude mcp add n8n-mcp` [docs/CLAUDE_CODE_SETUP.md:11-16]().
- **Cursor**: Configured in `.cursor/mcp.json` [docs/CURSOR_SETUP.md:19-34]().
- **Windsurf**: Configured via raw MCP config [docs/WINDSURF_SETUP.md:24-39]().

**Sources:** [docs/CLAUDE_CODE_SETUP.md:11-53](), [docs/CURSOR_SETUP.md:19-53](), [docs/WINDSURF_SETUP.md:24-58]()

---

## Integration Pattern 2: Library/Embedded Usage

The `N8NMCPEngine` class allows embedding n8n-mcp capabilities directly into other Node.js applications. This is useful for building custom multi-tenant MCP gateways or specialized n8n management tools.

**Key Methods in N8NMCPEngine:**
- `processRequest(req, res, instanceContext?)`: Processes an incoming MCP request with optional tenant-specific credentials [src/mcp-engine.ts:72-83]().
- `healthCheck()`: Returns engine status, memory usage, and session activity [src/mcp-engine.ts:94-120]().
- `exportSessionState()`: Exports active sessions for persistence [src/mcp-engine.ts:146-152]().
- `restoreSessionState(sessions)`: Re-hydrates sessions after a restart [src/mcp-engine.ts:170-176]().

**InstanceContext [src/types/instance-context.ts]:**
Used to dynamically provide `n8nApiUrl` and `n8nApiKey` per request [src/mcp-engine.ts:65-70]().

**Sources:** [src/mcp-engine.ts:35-199](), [src/index.ts:8-34]()

---

## Integration Pattern 3: Claude Skills

n8n-mcp can be supercharged using specialized Claude Code skills from the `n8n-skills` repository. These provide the LLM with expert knowledge on n8n expression syntax, validation, and architectural patterns.

**Installation Methods:**
- **Plugin**: `/plugin install czlonkowski/n8n-skills` [docs/CLAUDE_CODE_SETUP.md:127]().
- **Manual**: Copying skills to `~/.claude/skills/` [docs/CLAUDE_CODE_SETUP.md:141-150]().

**Sources:** [docs/CLAUDE_CODE_SETUP.md:109-154]()

---

## Next Steps

- **[Claude Desktop Integration](#10.1)** — Step-by-step config for the most common client.
- **[N8NMCPEngine Library Usage](#10.2)** — Deep dive into programmatic integration and the `N8NMCPEngine` API.
- **[Deployment Guide](#3)** — Detailed instructions for Railway, Docker, and local setup.

**Sources:** All sections above.

---

# Page: Claude Desktop Integration

# Claude Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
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
- [scripts/http-bridge.js](scripts/http-bridge.js)
- [scripts/test-security.ts](scripts/test-security.ts)
- [src/http-server.ts](src/http-server.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/auth.test.ts](tests/auth.test.ts)

</details>



This document provides complete technical guidance for integrating n8n-mcp with Claude Desktop. It covers configuration file structure, transport modes, and troubleshooting specific to Claude Desktop connectivity.

For HTTP server deployment details, see [docs/HTTP_DEPLOYMENT.md:1-230](). For Docker-specific configuration, see [docs/DOCKER_README.md:1-208]().

## Configuration File Location

Claude Desktop reads MCP server configuration from `claude_desktop_config.json`:

| Platform | Path |
|----------|------|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

The configuration file must be valid JSON with an `mcpServers` object containing server definitions.

Sources: [docs/README_CLAUDE_SETUP.md:99-103](), [docs/HTTP_DEPLOYMENT.md:120-134]()

## Claude Desktop Communication Flow

The integration relies on the `N8NDocumentationMCPServer` class which implements the MCP protocol [src/mcp/server.ts:17-17](). In stdio mode, it communicates directly via `process.stdin` and `process.stdout`.

### Communication Architecture

```mermaid
graph TB
    subgraph "Claude Desktop Application"
        ClaudeUI["Claude UI"]
        MCPClient["MCP Client<br/>(stdio only)"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["stdio Transport<br/>JSON-RPC over stdin/stdout"]
        HttpBridge["scripts/http-bridge.js<br/>stdio → HTTP bridge"]
    end
    
    subgraph "n8n-mcp Server Process"
        IndexEntry["src/mcp/index.ts<br/>main() entry point"]
        ModeDetect{MCP_MODE?}
        StdioServer["N8NDocumentationMCPServer<br/>(stdio mode)"]
        HttpServer["SingleSessionHTTPServer<br/>(HTTP mode)"]
    end
    
    subgraph "External Deployment"
        RemoteHTTP["HTTP Server<br/>(Railway, VPS, etc)"]
    end
    
    ClaudeUI --> MCPClient
    MCPClient -->|"command + args"| StdioTransport
    
    StdioTransport -->|"Local: Direct stdio"| IndexEntry
    StdioTransport -->|"Remote: http-bridge.js"| HttpBridge
    HttpBridge -->|"HTTPS + Bearer token"| RemoteHTTP
    
    IndexEntry --> ModeDetect
    ModeDetect -->|"stdio"| StdioServer
    ModeDetect -->|"http"| HttpServer
    
    RemoteHTTP --> HttpServer
```

**Key Constraints:**
- Claude Desktop **only supports stdio** communication with child processes [docs/HTTP_DEPLOYMENT.md:225-226]().
- HTTP mode requires a bridge (like `scripts/http-bridge.js`) to convert stdio ↔ HTTP [scripts/http-bridge.js:4-6]().
- Configuration uses `command` and `args` to spawn child processes [docs/README_CLAUDE_SETUP.md:27-30]().

Sources: [src/mcp/index.ts:78-140](), [docs/HTTP_DEPLOYMENT.md:210-229](), [scripts/http-bridge.js:1-106]()

## Configuration Patterns

### Pattern 1: Local Installation (Direct Node)

This is the recommended setup for local development. It executes the compiled TypeScript entry point directly.

```json
{
  "mcpServers": {
    "n8n-mcp": {
      "command": "node",
      "args": ["/absolute/path/to/n8n-mcp/dist/mcp/index.js"],
      "env": {
        "NODE_ENV": "production",
        "LOG_LEVEL": "error",
        "MCP_MODE": "stdio",
        "DISABLE_CONSOLE_OUTPUT": "true"
      }
    }
  }
}
```

**Critical Requirements:**
- **Absolute Paths**: Claude Desktop requires absolute paths for the script location [docs/README_CLAUDE_SETUP.md:43-43]().
- **Output Suppression**: `DISABLE_CONSOLE_OUTPUT` must be `true` to prevent non-JSON-RPC logs from corrupting the stream [src/utils/logger.ts:21-21]().
- **Log Level**: Setting `LOG_LEVEL` to `error` ensures only critical issues are reported [src/utils/logger.ts:131-133]().

Sources: [docs/README_CLAUDE_SETUP.md:25-44](), [src/utils/logger.ts:20-70]()

### Pattern 2: Docker Mode

Runs the server inside an isolated container. No local Node.js installation is required beyond Docker.

```json
{
  "mcpServers": {
    "n8n-mcp": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "-e", "MCP_MODE=stdio",
        "-e", "LOG_LEVEL=error",
        "-e", "DISABLE_CONSOLE_OUTPUT=true",
        "ghcr.io/czlonkowski/n8n-mcp:latest"
      ]
    }
  }
}
```

**Docker Execution Logic:**
- `-i`: Keeps stdin open for MCP communication [docs/README_CLAUDE_SETUP.md:56-56]().
- `--rm`: Automatically cleans up the container on exit [docs/README_CLAUDE_SETUP.md:56-56]().
- `ghcr.io/czlonkowski/n8n-mcp:latest`: Pulls the multi-arch production image [docs/README_CLAUDE_SETUP.md:60-60]().

Sources: [docs/README_CLAUDE_SETUP.md:46-65]()

### Pattern 3: Remote Connection (HTTP Bridge)

Connects Claude Desktop to a remote n8n-mcp instance (e.g., on Railway) using the local bridge script.

```json
{
  "mcpServers": {
    "n8n-remote": {
      "command": "node",
      "args": [
        "/path/to/n8n-mcp/scripts/http-bridge.js",
        "your-auth-token"
      ],
      "env": {
        "MCP_URL": "https://your-server.com/mcp"
      }
    }
  }
}
```

**Bridge Implementation Details:**
- `scripts/http-bridge.js` uses `readline` to capture Claude's stdio [scripts/http-bridge.js:26-30]().
- It forwards requests via `http.request` with a `Bearer` token [scripts/http-bridge.js:41-51]().
- It handles both standard JSON and SSE response formats [scripts/http-bridge.js:65-78]().

Sources: [scripts/http-bridge.js:1-106](), [docs/README_CLAUDE_SETUP.md:69-93]()

## Tool Availability in Claude

When successfully connected, the server registers two primary tool sets:
1. **Documentation Tools**: 23 tools for node discovery and template searching [src/mcp/tools.ts:1-100]().
2. **Management Tools**: 13 tools (enabled if `N8N_API_KEY` is provided) for workflow CRUD operations [src/mcp/tools-n8n-manager.ts:1-100]().

### Data Flow: Natural Language to Code

```mermaid
sequenceDiagram
    participant User as User Prompt
    participant Claude as Claude Desktop
    participant Server as N8NDocumentationMCPServer
    participant Repo as NodeRepository
    participant DB as SQLite (nodes.db)

    User->>Claude: "How do I use Slack?"
    Claude->>Server: callTool("search_nodes", {query: "Slack"})
    Server->>Server: executeTool()
    Server->>Repo: searchNodes("Slack")
    Repo->>DB: SELECT * FROM nodes WHERE name LIKE '%Slack%'
    DB-->>Repo: Node Data
    Repo-->>Server: Node Entities
    Server-->>Claude: JSON Tool Result
    Claude-->>User: "Here is the Slack node documentation..."
```

Sources: [src/mcp/server.ts:123-140](), [src/database/node-repository.ts:23-23]()

## Security and Authentication

For HTTP-based integrations, authentication is mandatory.

### Token Validation
The `AuthManager` class handles security:
- **Timing-Safe Comparison**: Uses `crypto.timingSafeEqual` to prevent character-by-character timing attacks [src/utils/auth.ts:148-170]().
- **Token Loading**: Tokens can be loaded from `AUTH_TOKEN` or `AUTH_TOKEN_FILE` [src/http-server.ts:50-72]().
- **Challenge Protocol**: Implements RFC 6750-compliant `WWW-Authenticate` headers [src/utils/auth.ts:15-28]().

### SSRF Protection
The server includes protection against Server-Side Request Forgery when executing webhooks or management tools:
- **Strict Mode**: Blocks localhost, private IPs, and cloud metadata (default for production) [.env.example:89-91]().
- **Moderate Mode**: Allows localhost for local n8n instances [.env.example:93-96]().

Sources: [src/utils/auth.ts:30-171](), [src/http-server.ts:77-110](), [.env.example:85-107]()

## Troubleshooting Checklist

| Issue | Cause | Fix |
|-------|-------|-----|
| Server not appearing | Invalid JSON or relative path | Validate `claude_desktop_config.json` with `jq` and use absolute paths [docs/README_CLAUDE_SETUP.md:161-167](). |
| "Expected ',' or ']'" | Console output pollution | Set `DISABLE_CONSOLE_OUTPUT=true` and `LOG_LEVEL=error` [docs/README_CLAUDE_SETUP.md:201-207](). |
| "TransformStream undefined" | Old Node.js version | Upgrade to Node.js 18+ [docs/README_CLAUDE_SETUP.md:173-178](). |
| Tools missing | Database not built | Run `npm run rebuild` to generate `nodes.db` [docs/README_CLAUDE_SETUP.md:213-214](). |
| Unauthorized (Remote) | Token mismatch | Verify `AUTH_TOKEN` matches in both server env and bridge args [src/http-server.ts:81-87](). |

Sources: [docs/README_CLAUDE_SETUP.md:157-217](), [src/utils/logger.ts:63-70]()

---

# Page: N8NMCPEngine Library Usage

# N8NMCPEngine Library Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/mcp-engine.ts](src/mcp-engine.ts)
- [src/types/additional-tools.ts](src/types/additional-tools.ts)
- [src/types/index.ts](src/types/index.ts)
- [src/types/session-state.ts](src/types/session-state.ts)
- [tests/unit/http-server/session-persistence.test.ts](tests/unit/http-server/session-persistence.test.ts)
- [tests/unit/mcp-engine/session-persistence.test.ts](tests/unit/mcp-engine/session-persistence.test.ts)

</details>



This page describes how to use `N8NMCPEngine` as an embeddable library for integrating n8n-MCP functionality into larger services and platforms. The `N8NMCPEngine` class provides a clean, minimal API that wraps the full MCP server implementation while delegating authentication, multi-tenancy, and rate limiting to the parent application.

For standalone HTTP server deployment (where n8n-mcp handles auth and multi-tenancy itself), see [HTTP Server Deployment](). For the underlying MCP server architecture, see [MCP Server Core]().

**Sources:** [src/mcp-engine.ts:1-10](), [src/index.ts:1-41]()

---

## Architecture Overview

The `N8NMCPEngine` acts as a lightweight adapter layer between your application and the full n8n-MCP server stack. It encapsulates `SingleSessionHTTPServer` and provides a simplified interface for processing MCP requests with optional per-request instance configuration.

### System Interaction Diagram
The following diagram bridges the Natural Language space of your application to the Code Entity Space of the engine.

```mermaid
graph TB
    subgraph "Your Application Space"
        YourApp["Your Application<br/>(Express/Fastify/etc)"]
        Context["InstanceContext<br/>(n8nApiUrl, n8nApiKey)"]
    end

    subgraph "Code Entity Space: n8n-mcp"
        Engine["N8NMCPEngine<br/>processRequest()<br/>healthCheck()<br/>exportSessionState()"]
        HTTPServer["SingleSessionHTTPServer<br/>handleRequest()<br/>session management"]
        MCPServer["N8NDocumentationMCPServer<br/>MCP protocol handler"]
        Tools["Tool Registry<br/>23 core + 13 mgmt tools"]
        DB["SharedDatabase<br/>NodeRepository<br/>TemplateService"]
    end
    
    YourApp -->|"processRequest(req, res, context)"| Engine
    Engine -->|"delegates to"| HTTPServer
    HTTPServer -->|"creates/manages"| MCPServer
    MCPServer -->|"executes"| Tools
    Tools -->|"queries"| DB
    
    Engine -.->|"returns"| HealthAPI["EngineHealth<br/>uptime/memory/sessions"]
    Engine -.->|"returns"| PersistAPI["SessionState[]<br/>metadata + context"]
```

**Key Characteristics:**

| Responsibility | Handled By |
|----------------|------------|
| Authentication | Your application |
| Multi-tenancy routing | Your application |
| Rate limiting | Your application |
| MCP protocol | `N8NMCPEngine` |
| Session management | `SingleSessionHTTPServer` |
| Tool execution | `N8NDocumentationMCPServer` |

**Sources:** [src/mcp-engine.ts:1-43](), [src/index.ts:7-12]()

---

## Core API

### Constructor and Options

The `N8NMCPEngine` constructor accepts configuration for session behavior, logging, and extensibility via custom tools or workflow generation handlers:

```typescript
export interface EngineOptions {
  sessionTimeout?: number;
  logLevel?: 'error' | 'warn' | 'info' | 'debug';
  generateWorkflowHandler?: GenerateWorkflowHandler;
  additionalTools?: AdditionalTool[];
}

const engine = new N8NMCPEngine({
  logLevel: 'info',
  generateWorkflowHandler: myCustomHandler,
  additionalTools: [myCustomTool]
});
```

The constructor initializes the underlying `SingleSessionHTTPServer` [src/mcp-engine.ts:40-43](). It does **not** create any sessions upfront - sessions are created lazily on the first MCP initialize request handled via `processRequest`.

**Sources:** [src/mcp-engine.ts:28-49](), [src/types/additional-tools.ts:8-19]()

---

### Request Processing

The primary method is `processRequest()`, which handles MCP requests with optional per-request instance configuration:

```typescript
async processRequest(
  req: Request,
  res: Response,
  instanceContext?: InstanceContext
): Promise<void>
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `req` | `express.Request` | Express request object containing MCP JSON-RPC payload |
| `res` | `express.Response` | Express response object for sending MCP response |
| `instanceContext` | `InstanceContext` (optional) | n8n instance credentials and configuration [src/types/instance-context.ts:10-39]() |

**InstanceContext Structure:**

```typescript
export interface InstanceContext {
  n8nApiUrl: string;      // n8n instance URL
  n8nApiKey: string;      // n8n API key
  instanceId?: string;    // custom instance identifier
  sessionId?: string;     // optional session override
  metadata?: Record<string, any>;  // extensible metadata
}
```

**Sources:** [src/mcp-engine.ts:72-83](), [src/types/instance-context.ts:10-39]()

---

### Health Monitoring

The `healthCheck()` method returns detailed engine status for monitoring and observability:

```typescript
export interface EngineHealth {
  status: 'healthy' | 'unhealthy';
  uptime: number;  // seconds
  sessionActive: boolean;
  memoryUsage: {
    used: number;   // MB
    total: number;  // MB
    unit: string;
  };
  version: string;
}
```

The method provides `uptime` calculation from `startTime` [src/mcp-engine.ts:101]() and reports `sessionActive` status based on the underlying server state [src/mcp-engine.ts:96]().

**Sources:** [src/mcp-engine.ts:16-26](), [src/mcp-engine.ts:94-120]()

---

## Session Persistence API

The session persistence API enables zero-downtime deployments for multi-tenant platforms by exporting and restoring session state across container restarts.

### Persistence Data Flow
This diagram shows how session data flows between the library entities and your persistence layer.

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Engine as "N8NMCPEngine"
    participant Srv as "SingleSessionHTTPServer"
    participant Store as "Encrypted Database"
    
    Note over App: Shutdown signal (SIGTERM)
    App->>Engine: exportSessionState()
    Engine->>Srv: exportSessionState()
    Srv-->>Engine: Array of SessionState
    Engine-->>App: SessionState[]
    App->>Store: Encrypt & Save
    
    Note over App: Restart (Container Boot)
    Store->>App: Load & Decrypt
    App->>Engine: restoreSessionState(sessions)
    Engine->>Srv: restoreSessionState(sessions)
    Srv-->>Engine: count
    Engine-->>App: restored count
    
    Note over Srv: Sessions are restored in "Dormant" state
```

### Export Session State

```typescript
exportSessionState(): SessionState[]
```

Exports all active sessions to a serializable array [src/mcp-engine.ts:146-152](). Only exports sessions with valid `n8nApiUrl` and `n8nApiKey` that haven't expired [tests/unit/http-server/session-persistence.test.ts:97-128]().

**Security Warning:** Exported data contains **plaintext n8n API keys** [src/mcp-engine.ts:136-137](). Your application **must** encrypt this data before persisting to disk [src/types/session-state.ts:58-60]().

**Sources:** [src/mcp-engine.ts:130-152](), [src/types/session-state.ts:28-92]()

---

### Restore Session State

```typescript
restoreSessionState(sessions: SessionState[]): number
```

Restores sessions from previously exported data. Returns the count of successfully restored sessions [src/mcp-engine.ts:170-176]().

**Restoration Behavior:**

| Condition | Action |
|-----------|--------|
| Valid session | Restore metadata + context [tests/unit/mcp-engine/session-persistence.test.ts:62-93]() |
| Expired session | Skip (lastAccess age > timeout) [tests/unit/mcp-engine/session-persistence.test.ts:153-168]() |
| Server not init | Return 0 [src/mcp-engine.ts:171-174]() |

**Dormant Sessions:** Restored sessions do not immediately create transport or server objects. These are created lazily on the first MCP request to that session [src/types/session-state.ts:11-15]().

**Sources:** [src/mcp-engine.ts:154-176](), [tests/unit/mcp-engine/session-persistence.test.ts:61-170]()

---

## Lifecycle Management

### Graceful Shutdown

The `shutdown()` method performs cleanup before process termination:

```typescript
async shutdown(): Promise<void>
```

This method delegates to `this.server.shutdown()` to ensure all active sessions and database connections are closed correctly [src/mcp-engine.ts:187-190]().

**Sources:** [src/mcp-engine.ts:178-191]()

---

## Additional Tools Integration

The engine allows injecting custom MCP tools via `EngineOptions.additionalTools`. These tools receive the current `InstanceContext` as part of their execution context, allowing them to be tenant-aware.

```typescript
export interface AdditionalTool {
  tool: Tool;
  handler: (args: unknown, context: AdditionalToolContext) => Promise<CallToolResult>;
}
```

**Caution:** Handlers must be stateless or key internal state by `context.instanceContext.instanceId` to prevent cross-tenant data leakage [src/types/additional-tools.ts:13-17]().

**Sources:** [src/types/additional-tools.ts:4-19](), [src/mcp-engine.ts:32-43]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [data/nodes.db](data/nodes.db)
- [dist/http-server-single-session.d.ts.map](dist/http-server-single-session.d.ts.map)
- [dist/http-server-single-session.js](dist/http-server-single-session.js)
- [dist/http-server-single-session.js.map](dist/http-server-single-session.js.map)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [dist/services/enhanced-config-validator.d.ts.map](dist/services/enhanced-config-validator.d.ts.map)
- [dist/services/enhanced-config-validator.js](dist/services/enhanced-config-validator.js)
- [dist/services/enhanced-config-validator.js.map](dist/services/enhanced-config-validator.js.map)
- [dist/services/workflow-diff-engine.d.ts](dist/services/workflow-diff-engine.d.ts)
- [dist/services/workflow-diff-engine.d.ts.map](dist/services/workflow-diff-engine.d.ts.map)
- [dist/services/workflow-diff-engine.js](dist/services/workflow-diff-engine.js)
- [dist/services/workflow-diff-engine.js.map](dist/services/workflow-diff-engine.js.map)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [package.runtime.json](package.runtime.json)
- [src/http-server-single-session.ts](src/http-server-single-session.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts](src/mcp/tool-docs/workflow_management/n8n-update-partial-workflow.ts)
- [src/services/config-validator.ts](src/services/config-validator.ts)
- [src/services/enhanced-config-validator.ts](src/services/enhanced-config-validator.ts)
- [src/services/expression-validator.ts](src/services/expression-validator.ts)
- [src/services/node-specific-validators.ts](src/services/node-specific-validators.ts)
- [src/services/workflow-diff-engine.ts](src/services/workflow-diff-engine.ts)
- [src/types/workflow-diff.ts](src/types/workflow-diff.ts)
- [tests/unit/http-server-n8n-mode.test.ts](tests/unit/http-server-n8n-mode.test.ts)
- [tests/unit/http-server-session-management.test.ts](tests/unit/http-server-session-management.test.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)
- [tests/unit/services/enhanced-config-validator.test.ts](tests/unit/services/enhanced-config-validator.test.ts)
- [tests/unit/services/expression-validator.test.ts](tests/unit/services/expression-validator.test.ts)
- [tests/unit/services/node-specific-validators.test.ts](tests/unit/services/node-specific-validators.test.ts)
- [tests/unit/services/workflow-diff-engine.test.ts](tests/unit/services/workflow-diff-engine.test.ts)
- [tests/unit/services/workflow-validator-connections.test.ts](tests/unit/services/workflow-validator-connections.test.ts)
- [tests/unit/services/workflow-validator-loops.test.ts](tests/unit/services/workflow-validator-loops.test.ts)
- [tests/unit/services/workflow-validator.test.ts](tests/unit/services/workflow-validator.test.ts)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the `n8n-mcp` project. It covers the Model Context Protocol (MCP), n8n-specific integrations, and internal architecture patterns used by the engineering team.

## Core Protocol Terms

### MCP (Model Context Protocol)
A standard protocol that allows AI models to access data and tools provided by a server. In this project, `n8n-mcp` acts as the server, providing n8n-specific knowledge and management capabilities to AI clients like Claude Desktop [package.json:2-4]().

### Tool
An executable function exposed to the AI model via the `ListToolsRequestSchema` [src/mcp/server.ts:5](). Tools in `n8n-mcp` are divided into two categories:
1.  **Documentation Tools**: Provide information about n8n nodes and templates, defined in `n8nDocumentationToolsFinal` [src/mcp/server.ts:15]().
2.  **Management Tools**: Allow interaction with a live n8n instance (e.g., creating workflows, listing executions), defined in `n8nManagementTools` [src/mcp/server.ts:18]().

### Transport
The communication layer between the MCP client and server. `n8n-mcp` supports multiple transports:
*   **stdio**: Standard Input/Output, implemented via `StdioServerTransport` [src/mcp/server.ts:2]().
*   **HTTP/StreamableHTTP**: Used for remote connections and the hosted service via `StreamableHTTPServerTransport` [src/http-server-single-session.ts:9]().
*   **SSE (Server-Sent Events)**: Implemented via `SSEServerTransport` for web-based clients [src/http-server-single-session.ts:10]().

**Sources:** [package.json:1-16](), [src/mcp/server.ts:1-20](), [src/http-server-single-session.ts:1-15]()

---

## Architecture Concepts

### Single-Session Architecture
A hybrid architecture implemented in `SingleSessionHTTPServer` designed to maintain protocol compliance while simplifying the "single-player" use case. It maps a single MCP server instance to a specific session ID, ensuring that state (like current workflow context) does not leak between different users [src/http-server-single-session.ts:3-6]().

### Workflow Diff Engine
A specialized component that processes incremental updates to n8n workflows. Instead of replacing the entire workflow JSON, it applies specific operations like `addNode`, `updateNode`, or `patchNodeField` via the `applyDiff` method [src/services/workflow-diff-engine.ts:2-10](), [src/services/workflow-diff-engine.ts:172-175]().

### Node Normalizer
The `NodeTypeNormalizer` utility translates various naming conventions (e.g., `nodes-base.httpRequest` vs `n8n-nodes-base.httpRequest`) into a canonical `nodeType` used by the internal database [src/mcp/server.ts:41]().

### Database Adapter
An abstraction layer (`DatabaseAdapter`) allowing the server to switch between `better-sqlite3` (native, high performance) and `sql.js` (WebAssembly, portable) depending on the environment [src/mcp/server.ts:24](), [package.json:58-59]().

**Sources:** [src/http-server-single-session.ts:1-30](), [src/services/workflow-diff-engine.ts:1-40](), [src/mcp/server.ts:18-45]()

---

## System Entities Diagram

This diagram maps natural language concepts to the specific classes and files that implement them in the codebase.

### Natural Language to Code Entity Space
"How a user request becomes a workflow change"

```mermaid
graph TD
    User["User/AI Agent"] -- "n8n_update_partial_workflow" --> Server["N8NDocumentationMCPServer (src/mcp/server.ts)"]
    Server -- "Routes to" --> Handler["handleUpdatePartialWorkflow (src/mcp/handlers-workflow-diff.ts)"]
    Handler -- "Instantiates" --> Engine["WorkflowDiffEngine (src/services/workflow-diff-engine.ts)"]
    Engine -- "Validates Config" --> Validator["EnhancedConfigValidator (src/services/enhanced-config-validator.ts)"]
    Engine -- "Executes via" --> DiffOp["WorkflowDiffOperation (src/types/workflow-diff.ts)"]
    
    subgraph "Logic Layer"
        Engine
        Validator
    end
    
    subgraph "Data Storage"
        Repo["NodeRepository (src/database/node-repository.ts)"]
        DB["nodes.db (data/nodes.db)"]
    end
    
    Validator -- "Queries Schema" --> Repo
    Repo -- "Reads" --> DB
```
**Sources:** [src/mcp/server.ts:149-165](), [src/services/workflow-diff-engine.ts:8-34](), [src/services/workflow-diff-engine.ts:172-185](), [src/services/enhanced-config-validator.ts:44-66]()

---

## Domain Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Node Type** | The unique identifier for an n8n node (e.g., `n8n-nodes-base.googleSheets`). | `NodeRow.node_type` [src/mcp/server.ts:70]() |
| **TypeVersion** | A numeric version for a node's schema; n8n uses this to manage breaking changes. | `parseTypeVersion` [src/mcp/server.ts:42]() |
| **Tool Variant** | A specialized version of a core node (common in AI nodes like "OpenAI Chat Model" vs "OpenAI"). | `is_tool_variant` [src/mcp/server.ts:80]() |
| **FTS5** | SQLite Full-Text Search extension used for high-speed node and template searching. | `templates_fts` [data/nodes.db:9]() |
| **Smart Parameters** | Abstractions that allow AI to use names (e.g., "True" branch) instead of indices. | `WorkflowDiffEngine` [src/services/workflow-diff-engine.ts:154]() |
| **Input Normalizer** | Repairs mangled HTTP payloads (e.g., dense numeric-index objects to arrays) before validation. | `CHANGELOG.md:14]() |

**Sources:** [src/mcp/server.ts:69-91](), [data/nodes.db:1-12](), [CHANGELOG.md:10-15]()

---

## Data Flow: Workflow Validation

The following diagram illustrates the multi-level validation strategy used when an AI agent attempts to create or update a workflow.

### Validation Sequence
"Ensuring AI-generated workflows are valid before deployment"

```mermaid
sequenceDiagram
    participant AI as AI Agent
    participant MCP as N8NDocumentationMCPServer
    participant WV as WorkflowValidator (src/services/workflow-validator.ts)
    participant EV as EnhancedConfigValidator (src/services/enhanced-config-validator.ts)
    participant DB as NodeRepository (src/database/node-repository.ts)

    AI->>MCP: Call n8n_validate_workflow
    MCP->>WV: validateWorkflow(json, profile)
    WV->>WV: validateWorkflowStructure()
    loop For Each Node
        WV->>EV: validateWithMode(nodeType, config, properties, mode)
        EV->>DB: getSchema(nodeType)
        DB-->>EV: Node Schema + Properties
        EV-->>WV: EnhancedValidationResult
    end
    WV->>WV: validateConnections()
    WV-->>MCP: WorkflowValidationResult
    MCP-->>AI: valid: boolean, errors: [], suggestions: []
```
**Sources:** [src/services/workflow-validator.ts:34](), [src/services/enhanced-config-validator.ts:60-66](), [src/mcp/server.ts:170-175]()

---

## Configuration Vocabulary

*   **`MCP_MODE`**: Determines the server's communication style. Options: `stdio` (default) or `http` [package.json:27]().
*   **`N8N_API_URL`**: The base URL of the target n8n instance to be managed [src/mcp/server.ts:35]().
*   **`N8N_API_KEY`**: The secret token used to authenticate management tools with the n8n API [src/mcp/server.ts:35]().
*   **`AUTH_TOKEN`**: A Bearer token used to secure the MCP server itself when running in HTTP mode [src/http-server-single-session.ts:120]().
*   **`NODE_DB_PATH`**: Environment variable to override the default location of the `nodes.db` SQLite file [dist/mcp/server.js:101]().
*   **`N8N_MCP_MAX_SESSIONS`**: Maximum number of concurrent sessions allowed in HTTP mode [src/http-server-single-session.ts:48]().
*   **`SESSION_TIMEOUT_MINUTES`**: Time before an inactive session is purged from memory [src/http-server-single-session.ts:117-119]().

**Sources:** [package.json:25-32](), [src/mcp/server.ts:30-40](), [src/http-server-single-session.ts:45-55](), [src/http-server-single-session.ts:115-125](), [dist/mcp/server.js:100-110]()
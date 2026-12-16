<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 1 Overview · fetched 2026-11-13 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 8 Development Guide · fetched 2026-11-19 -->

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


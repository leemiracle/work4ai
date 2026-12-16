<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 6 Configuration · fetched 2026-11-13 -->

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


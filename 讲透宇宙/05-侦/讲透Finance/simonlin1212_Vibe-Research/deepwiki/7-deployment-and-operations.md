<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/Vibe-Research · page 7 Deployment and Operations · fetched 2026-11-12 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a-stock-data/LICENSE](a-stock-data/LICENSE)
- [a-stock-data/assets/.gitkeep](a-stock-data/assets/.gitkeep)
- [a-stock-data/assets/bmc-sponsor.png](a-stock-data/assets/bmc-sponsor.png)
- [backend/.env.example](backend/.env.example)
- [backend/.gitignore](backend/.gitignore)
- [docs/screenshots/daily-review.png](docs/screenshots/daily-review.png)
- [frontend/index.html](frontend/index.html)
- [frontend/vite.config.ts](frontend/vite.config.ts)

</details>



This page covers the technical considerations for deploying Vibe-Research in both local and production environments. It details the security middleware, persistent storage requirements, proxy behavior, and integration protocols for external agents like Claude Code.

## Environment Configuration

Vibe-Research uses environment variables to control its security posture and data routing. For local development, these are typically left at default values, but production deployments require explicit configuration to prevent unauthorized access.

### Core Environment Variables

| Variable | Default | Description |
|:---|:---|:---|
| `VR_API_KEY` | `""` (Empty) | The master authentication key. If set, all `/api/*` requests (except `/health`) require a Bearer token. [backend/.env.example:10-13]() |
| `VR_ALLOW_ORIGINS` | `"*"` | CORS whitelist. In production, this should be restricted to the frontend domain (e.g., `https://research.example.com`). [backend/.env.example:6-8]() |
| `VR_DATA_DIR` | `~/.vibe-research` | Base directory for persistent user data, including portfolios and notes. [backend/portfolio.py:22-25]() |
| `VR_REPORTS_DIR` | `VR_DATA_DIR/reports` | Storage location for uploaded PDF research reports. [backend/myreports.py:15-18]() |
| `VR_DATA_PROXY` | `0` | If set to `1`, forces domestic data sources (EastMoney, etc.) to use system proxies. Default is `0` to avoid connection issues with domestic financial endpoints. [backend/.env.example:20-23]() |

### Data Flow and Security Middleware

The backend utilizes FastAPI middleware to enforce security policies. When `VR_API_KEY` is active, the system validates the `Authorization` header against the environment variable.

**Authentication and CORS Logic**
```mermaid
graph TD
    subgraph "Request Entry"
        REQ["HTTP Request"] --> CORS["CORSMiddleware"]
    end

    subgraph "Security Layer"
        CORS --> KEY_CHECK{"VR_API_KEY set?"}
        KEY_CHECK -- "No" --> ROUTE["FastAPI Router"]
        KEY_CHECK -- "Yes" --> AUTH_VAL{"Valid Bearer Token?"}
        AUTH_VAL -- "No" --> ERR["401 Unauthorized"]
        AUTH_VAL -- "Yes" --> ROUTE
    end

    subgraph "Backend Services"
        ROUTE --> PORT["Portfolio Service"]
        ROUTE --> DATA["Data Layer (astock/gstock)"]
        ROUTE --> AI["AI Orchestration"]
    end

    Sources["Sources: backend/.env.example:5-13, backend/app.py"]
```

## Persistent Storage Operations

The system relies on local filesystem persistence for user-generated content. This ensures data privacy and allows for easy backups by simply copying the `VR_DATA_DIR`.

### Directory Structure
- **Portfolio Data**: Stored in `portfolio.json` within `VR_DATA_DIR`. The `PortfolioManager` handles atomic writes to this file to prevent corruption during concurrent updates. [backend/portfolio.py:22-45]()
- **Research Reports**: Stored as physical files in `VR_REPORTS_DIR`. An `index.json` file maintains metadata (tags, industry, upload date) to allow for fast filtering without scanning the filesystem. [backend/myreports.py:15-30]()
- **Notes**: Research notes are stored as individual JSON or Markdown files within the data directory.

### Storage Architecture
```mermaid
graph LR
    subgraph "VR_DATA_DIR (~/.vibe-research/)"
        P_JSON["portfolio.json"]
        N_DIR["notes/"]
        
        subgraph "reports/ (VR_REPORTS_DIR)"
            R_IDX["index.json"]
            R_FILE["*.pdf"]
        end
    end

    API_P["PortfolioManager"] --> P_JSON
    API_R["ReportManager"] --> R_IDX
    API_R --> R_FILE

    Sources["Sources: backend/portfolio.py:22-30, backend/myreports.py:15-25"]
```

## Local Development and Proxying

The frontend is a React SPA built with Vite. To resolve Cross-Origin Resource Sharing (CORS) issues during development, Vite is configured with a reverse proxy.

### Vite Proxy Configuration
In `frontend/vite.config.ts`, the `server.proxy` block intercepts calls to `/api` and forwards them to the FastAPI backend (defaulting to `http://127.0.0.1:8900`). 

- **IP Selection**: The system explicitly uses `127.0.0.1` instead of `localhost` to avoid IPv6 resolution issues on macOS (Issue #8) where `localhost` might resolve to `::1` while the backend listens on IPv4. [frontend/vite.config.ts:9-11]()
- **Environment Overrides**: The `VITE_API_URL` variable can override the proxy target if the backend is hosted elsewhere. [frontend/vite.config.ts:11-13]()

## MCP Server Registration

Vibe-Research implements the **Model Context Protocol (MCP)**, allowing AI tools like Claude Code to directly consume the investment research engine as a set of tools.

### Registration Steps
To register the Vibe-Research backend as an MCP server for Claude Code:
1. Ensure the backend is running.
2. Add the server to the Claude config (typically `~/Library/Application Support/Claude/claude_desktop_config.json`):
   ```json
   {
     "mcpServers": {
       "vibe-research": {
         "command": "python",
         "args": ["-m", "backend.mcp_server"]
       }
     }
   }
   ```
3. The `McpServer` class handles `initialize`, `listTools`, and `callTool` requests, dynamically converting the backend's internal `TOOLS` registry into MCP-compatible schemas. [backend/mcp_server.py:10-45]()

## Production Considerations

When moving from local development to a production server:

1. **Process Management**: Use a process manager like `uvicorn` with `gunicorn` workers for the backend, and serve the frontend static files via Nginx or Caddy.
2. **TLS/SSL**: Terminate SSL at the reverse proxy level. The backend should remain behind the proxy.
3. **Throttling**: The backend includes an `em_get` throttle wrapper to prevent IP bans from data providers. In high-concurrency production environments, ensure the server IP is not shared across multiple instances to maintain these rate limits. [backend/astock.py:35-40]()
4. **Data Backups**: Implement a cron job to backup the `VR_DATA_DIR` periodically, as this contains all user portfolios and research history.

Sources: [backend/.env.example:1-27](), [frontend/vite.config.ts:7-23](), [backend/app.py:50-100](), [backend/mcp_server.py:1-60]()

---


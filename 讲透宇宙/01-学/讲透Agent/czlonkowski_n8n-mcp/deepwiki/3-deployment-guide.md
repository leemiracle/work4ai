<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 3 Deployment Guide · fetched 2026-11-13 -->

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


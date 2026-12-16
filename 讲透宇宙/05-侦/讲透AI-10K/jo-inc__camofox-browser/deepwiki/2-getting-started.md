<!-- source: DeepWiki mcp.deepwiki.com · repo jo-inc/camofox-browser · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [scripts/postinstall.js](scripts/postinstall.js)

</details>



This guide covers installation, initial setup, and running your first browser automation task with `camofox-browser`. It walks through the prerequisites, installation methods, server startup options, and a basic workflow example.

For information about the REST API endpoints, see [REST API Reference](#4). For OpenClaw plugin integration, see [OpenClaw Plugin Integration](#5). For deployment options beyond local development, see [Deployment](#7).

---

## Prerequisites

**Node.js Version**: Node.js 18 or higher is required [package.json:34-36]().

**Operating System**: Supports Linux, macOS, and Windows [scripts/postinstall.js:23-32](). Docker deployment is recommended for production [README.md:96-118]().

**Disk Space**: The Camoufox browser binary is approximately 300MB and is downloaded during installation [README.md:87]().

**Optional Dependencies**: `yt-dlp` is recommended for high-performance YouTube transcript extraction [README.md:65-69]().

**Sources:** [package.json:34-36](), [README.md:65-69](), [README.md:87](), [scripts/postinstall.js:23-32]()

---

## Installation

There are three primary installation methods depending on your use case:

### Method 1: npm Package (OpenClaw Plugin)

For using `camofox-browser` as an OpenClaw plugin:

```bash
openclaw plugins install @askjo/camofox-browser
```

This installs the package and triggers the `postinstall` hook to fetch the Camoufox binary [package.json:121]().

**Sources:** [README.md:73-76](), [package.json:121]()

### Method 2: Git Clone (Standalone/Development)

For standalone usage or development:

```bash
git clone https://github.com/jo-inc/camofox-browser
cd camofox-browser
npm install
```

The `npm install` command executes the `postinstall` script [scripts/postinstall.js:1-62](). This script cleans the environment of `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` to ensure the binary is fetched via `npx camoufox-js fetch` [scripts/postinstall.js:39-47]().

**Sources:** [README.md:83-88](), [package.json:121](), [scripts/postinstall.js:39-47]()

### Method 3: Docker

For containerized deployment, it is recommended to use the provided `Makefile` which handles architecture detection and binary pre-fetching [README.md:98-116]().

```bash
make up
```

**Sources:** [README.md:98-116](), [Dockerfile:1-48]()

### Installation Flow Diagram

```mermaid
graph TD
    Start["Installation Start"]
    Method1["npm install / openclaw plugins install"]
    Method2["git clone + npm install"]
    Method3["make up (Docker)"]
    
    PostInstall["scripts/postinstall.js"]
    FetchCmd["npx camoufox-js fetch"]
    Download["Download Camoufox binary<br/>camoufox-js@^0.8.5"]
    
    MakeFetch["make fetch"]
    DistBin["dist/camoufox binary"]
    DockerBuild["Dockerfile build"]
    
    Ready["Installation Complete"]
    
    Start --> Method1
    Start --> Method2
    Start --> Method3
    
    Method1 --> PostInstall
    Method2 --> PostInstall
    PostInstall --> FetchCmd
    FetchCmd --> Download
    Download --> Ready
    
    Method3 --> MakeFetch
    MakeFetch --> DistBin
    DistBin --> DockerBuild
    DockerBuild --> Ready
```

**Sources:** [package.json:121-124](), [scripts/postinstall.js:43-47](), [README.md:118]()

---

## Starting the Server

Once installed, you can start the server using one of these methods:

### Method 1: npm start (Basic)

```bash
npm start
```

This executes `node server.js` [package.json:111](). The server starts on the default port `9377` [README.md:90]().

**Sources:** [package.json:111](), [README.md:90]()

### Method 2: run.sh (Development with Auto-Reload)

For local development with automatic reload:

```bash
./run.sh
```

The `run.sh` script manages environment setup and uses `nodemon` for auto-restarting the server on file changes [run.sh:35-37]().

**Sources:** [run.sh:1-38](), [package.json:47]()

### Server Startup Options Diagram

```mermaid
graph LR
    NpmStart["npm start<br/>package.json:111"]
    RunSh["./run.sh<br/>run.sh:35"]
    Docker["make up"]
    
    ServerJS["server.js<br/>Express server<br/>Port 9377"]
    
    NpmStart --> ServerJS
    RunSh --> ServerJS
    Docker --> ServerJS
```

**Sources:** [package.json:111](), [run.sh:35-37](), [README.md:102]()

---

## Your First Automation Task

This section walks through a complete workflow using the REST API.

### Step 1: Verify Server Health

```bash
curl http://localhost:9377/health
```

### Step 2: Create a Tab

```bash
curl -X POST http://localhost:9377/tabs \
  -H 'Content-Type: application/json' \
  -d '{
    "userId": "agent1",
    "url": "https://example.com"
  }'
```

**Response:** Returns a `tabId` (e.g., `abc123xyz`) used for all subsequent interactions.

### Step 3: Get Accessibility Snapshot

```bash
curl "http://localhost:9377/tabs/abc123xyz/snapshot?userId=agent1"
```

The response contains a `snapshot` string where interactive elements are marked with refs like `[link e1]`. These are generated by the `buildRefs` algorithm [lib/refs.js:28-112]().

### Step 4: Interact with an Element

Click the link identified as `e1`:

```bash
curl -X POST http://localhost:9377/tabs/abc123xyz/click \
  -H 'Content-Type: application/json' \
  -d '{
    "userId": "agent1",
    "ref": "e1"
  }'
```

### Complete Workflow Diagram

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Server as "server.js"
    participant Browser as "Camoufox Engine"
    
    Client->>Server: POST /tabs (url)
    Server->>Browser: Launch Context/Page
    Browser-->>Server: Page Ready
    Server-->>Client: {"tabId": "abc123xyz"}
    
    Client->>Server: GET /tabs/abc123xyz/snapshot
    Server->>Browser: Request AX Tree
    Browser-->>Server: AX Tree Data
    Note over Server: lib/refs.js: buildRefs()
    Server-->>Client: {"snapshot": "[link e1] ..."}
    
    Client->>Server: POST /tabs/abc123xyz/click (ref: e1)
    Note over Server: lib/refs.js: refToLocator()
    Server->>Browser: click()
    Browser-->>Server: OK
    Server-->>Client: {"success": true}
```

**Sources:** [README.md:73-81](), [AGENTS.md:23-86](), [lib/refs.js:28-112]()

---

## Configuration

The server behavior is customized via environment variables and `camofox.config.json`.

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CAMOFOX_PORT` | `9377` | The port the Express server listens on. |
| `CAMOFOX_ACCESS_KEY` | (none) | Required for all API requests if set. |
| `CAMOFOX_API_KEY` | (none) | Required for sensitive operations like cookie imports. |
| `CAMOFOX_ADMIN_KEY` | (none) | Required for server control (start/stop/metrics). |
| `DEBUG_RESPONSES` | `false` | If true, includes extra debug info in API responses. |

**Sources:** [lib/config.js:1-60](), [README.md:90]()

---

## Verifying Installation

To confirm the installation is successful:

1. **Check health:** `curl http://localhost:9377/health`.
2. **Run E2E tests:**
   ```bash
   npm run test:e2e
   ```
   This executes the suite in `tests/e2e` covering tab lifecycle and interaction [package.json:113]().

**Sources:** [package.json:113](), [README.md:58]()

---

## Next Steps

- **Learn the API:** See [REST API Reference](#4).
- **Understand Sessions:** Review [Core Concepts](#3) for `userId` and `sessionKey` isolation.
- **Advanced Config:** Explore [Configuration](#2.3) for proxy and plugin settings.

---


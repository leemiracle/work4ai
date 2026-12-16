<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DONATIONS.md](DONATIONS.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [donate/DONATIONS2025.md](donate/DONATIONS2025.md)

</details>



This page provides an end-to-end overview of the setup process for `xiaohongshu-mcp`. It covers the two binaries involved, the required order of operations, and how to verify that the service is running correctly before connecting an AI client.

- For detailed installation instructions (binaries, source, Docker, platform notes), see [Installation and Setup](#2.1).
- For the full login and session management flow, see [Initial Login and Authentication](#2.2).
- For connecting AI clients (Claude, Cursor, VSCode, etc.), see [AI Client Configuration](#5.1).

---

## Setup Overview

The setup process involves exactly two binaries executed in sequence. `xiaohongshu-login` is a one-time tool that authenticates with Xiaohongshu and saves session cookies to disk. `xiaohongshu-mcp` is the long-running service that reads those cookies on each request.

**Setup flow diagram:**

```mermaid
flowchart TD
    A["Download or build binaries"] --> B["Run xiaohongshu-login\n(one-time)"]
    B --> C["Scan QR code in browser"]
    C --> D["~/.xiaohongshu/cookies.json written"]
    D --> E["Run xiaohongshu-mcp\n(long-running service)"]
    E --> F["Service listens on :18060/mcp"]
    F --> G["Verify with MCP Inspector\nor curl"]
    G --> H["Connect AI client"]
```

Sources: [README.md:64-76](), [README.md:301-305]()

---

## The Two Binaries

| Binary | Source entry point | Role |
|---|---|---|
| `xiaohongshu-login` | [cmd/login/main.go]() | One-time login; writes `~/.xiaohongshu/cookies.json` |
| `xiaohongshu-mcp` | [main.go]() | Long-running MCP + REST service on port `18060` |

The `xiaohongshu-login` binary opens a visible browser window for QR code scanning. Once the session is established, the cookies file is written and the binary exits. The `xiaohongshu-mcp` binary reads that file on every tool call — it does not maintain a persistent browser session but initializes a new one per request via `XiaohongshuService`.

Sources: [README.md:64-76](), [README.md:295-298]()

---

## Installation Methods

Three installation paths are available. Choose one:

| Method | Prerequisite | Best for |
|---|---|---|
| Pre-built binary | None | Most users; quickest start |
| Build from source | Go toolchain | Contributors; custom builds |
| Docker / Docker Compose | Docker Engine | Servers; isolated environments |

For platform-specific notes (macOS, Linux, Windows antivirus workarounds, headless browser auto-download), see [Installation and Setup](#2.1).

For Docker-specific configuration (volume mounts, environment variables, container lifecycle), see [Docker Deployment](#7.1).

---

## Quick Start (Pre-built Binary)

This is the minimal path to a running service.

**Step 1 — Run the login tool:**

```bash
# macOS Apple Silicon example; substitute your platform suffix
chmod +x xiaohongshu-login-darwin-arm64
./xiaohongshu-login-darwin-arm64
```

A browser window opens. Scan the QR code with the Xiaohongshu mobile app. When the browser closes automatically, `~/.xiaohongshu/cookies.json` has been written.

**Step 2 — Start the MCP service:**

```bash
chmod +x xiaohongshu-mcp-darwin-arm64
./xiaohongshu-mcp-darwin-arm64
```

The service starts in headless mode (no visible browser window) and listens at `http://localhost:18060/mcp`.

**Optional flags:**

| Flag | Default | Description |
|---|---|---|
| `-headless=false` | `true` | Show the Chrome window during automation |
| `XHS_PROXY=...` | (none) | Route browser traffic through an HTTP/HTTPS/SOCKS5 proxy |

```bash
# Non-headless mode
./xiaohongshu-mcp-darwin-arm64 -headless=false

# With proxy
XHS_PROXY=http://user:pass@proxy:port ./xiaohongshu-mcp-darwin-arm64
```

> **First-run note:** On the first execution of either binary, `go-rod` automatically downloads a headless Chromium browser (~150 MB). Subsequent runs reuse the cached download. The binary path can be overridden with the `ROD_BROWSER_BIN` environment variable.

Sources: [README.md:15-36](), [README.md:171-181]()

---

## Verifying the Service

**Option 1 — curl:**

```bash
curl -X POST http://localhost:18060/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"initialize","params":{},"id":1}'
```

A successful response contains a JSON-RPC result object.

**Option 2 — MCP Inspector (interactive):**

```bash
npx @modelcontextprotocol/inspector
```

Open the printed URL in a browser, set the server URL to `http://localhost:18060/mcp`, click **Connect**, then click **List Tools**. You should see the 13 tools returned by the MCP server.

Sources: [README.md:162-181]()

---

## Component Map

The diagram below maps the setup steps to the specific code entities they exercise.

**Code entity map for setup:**

```mermaid
flowchart LR
    subgraph "Login Binary"
        LM["cmd/login/main.go"]
        LA["xiaohongshu/LoginAction\nFetchQrcodeImage()\nWaitForLogin()"]
        CW["cookies/cookies.go\nCookier interface"]
    end

    subgraph "Cookies File"
        CF["~/.xiaohongshu/cookies.json"]
    end

    subgraph "MCP Service Binary"
        MM["main.go"]
        AS["app_server.go\nAppServer"]
        MS["mcp_server.go\nInitMCPServer()"]
        SVC["service.go\nXiaohongshuService"]
        BR["browser/browser.go\nNewBrowser()"]
        CR["cookies/cookies.go\nNewLoadCookie()"]
    end

    subgraph "External"
        CHROME["Headless Chrome\ngo-rod/rod"]
        XHS["xiaohongshu.com"]
        CLIENT["MCP Client\n:18060/mcp"]
    end

    LM --> LA
    LA --> CW
    CW --> CF

    MM --> AS
    AS --> MS
    MS --> SVC
    SVC --> BR
    SVC --> CR
    CR --> CF
    BR --> CHROME
    CHROME --> XHS
    CLIENT --> MS
```

Sources: [README.md:64-76](), [CONTRIBUTING.md:41-49]()

---

## Connecting an AI Client

Once the service is running, any MCP-compatible client can connect to `http://localhost:18060/mcp`.

**Example — Claude Code CLI:**

```bash
claude mcp add --transport http xiaohongshu-mcp http://localhost:18060/mcp
claude mcp list
```

**Example — Cursor (`.cursor/mcp.json`):**

```json
{
  "mcpServers": {
    "xiaohongshu-mcp": {
      "url": "http://localhost:18060/mcp"
    }
  }
}
```

> **Docker note:** If your AI client runs inside a Docker container, replace `localhost` with `host.docker.internal` to reach the host-bound service.

For the full list of supported clients and their configuration snippets, see [AI Client Configuration](#5.1).

---

## Next Steps

| Topic | Page |
|---|---|
| Platform-specific install notes, building from source, Docker | [Installation and Setup](#2.1) |
| QR code login, cookie path resolution, session expiry, `delete_cookies` | [Initial Login and Authentication](#2.2) |
| All 13 MCP tools with parameter schemas | [Available MCP Tools](#5.2) |
| Client configuration for Claude, Cursor, VSCode, Gemini, Cline, etc. | [AI Client Configuration](#5.1) |
| Running as a background system service | [System Service Setup](#7.2) |

---


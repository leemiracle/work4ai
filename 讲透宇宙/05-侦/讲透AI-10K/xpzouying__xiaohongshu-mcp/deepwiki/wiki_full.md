# Page: Overview

# Overview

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



This page describes the purpose, architecture, and capabilities of the `xiaohongshu-mcp` project at a high level. For setup instructions, see page [2.1](). For detailed architectural deep-dives, see page [3.1](). For tool parameter reference, see page [5.2]().

---

## What It Is

`xiaohongshu-mcp` is a Go service that exposes the Xiaohongshu (RedNote / 小红书) social platform as a set of programmatic tools consumable by AI clients via the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/). It lets AI assistants — Claude, Cursor, Gemini CLI, Cline, VSCode, and others — publish content, search posts, read feeds, interact with notes, and manage user sessions on Xiaohongshu, all through browser automation against the live platform.

All platform interaction goes through headless Chrome (via `go-rod/rod`) rather than direct API calls, because Xiaohongshu does not expose a public API for these operations.

Sources: [README.md:1-11](), [README_EN.md:1-13]()

---

## The Two Executables

The project produces two binaries with distinct roles:

| Binary | Entry Point | Purpose |
|---|---|---|
| `xiaohongshu-login` | [cmd/login/main.go:1-10]() | One-time interactive login; writes session cookies to `cookies.json` |
| `xiaohongshu-mcp` | [main.go:1-15]() | Long-running MCP + REST HTTP server on port `18060` |

The login binary is run once by the operator to handle the QR code authentication flow. The MCP service reads the resulting cookies and uses them to authenticate every browser session it opens.

Sources: [README.md:64-76](), [cmd/login/main.go:1-20](), [main.go:1-20]()

---

## High-Level System Topology

**Deployment topology: binaries, external dependencies, and clients**

```mermaid
graph TD
    subgraph "Deployment_Host"
        LOGIN_BIN["xiaohongshu-login\ncmd/login/main.go"]
        MCP_BIN["xiaohongshu-mcp\nmain.go :18060"]
        COOKIES["cookies.json\nCookier_interface"]
        BROWSER["Headless_Chrome\ngo-rod/rod_+_go-rod/stealth"]
        IMAGES["./images/\nImageDownloader"]
        DATA["./data/"]
    end

    subgraph "Xiaohongshu_Platform"
        XHS["xiaohongshu.com"]
    end

    subgraph "MCP_Clients"
        AI["Claude_/_Cursor_/_VSCode_/_Cline\nGemini_CLI_/_n8n_/_Cherry_Studio"]
        INSP["MCP_Inspector\ndebug"]
    end

    LOGIN_BIN -->|"writes_cookies"| COOKIES
    MCP_BIN -->|"reads_via_NewLoadCookie()"| COOKIES
    MCP_BIN -->|"drives_via_NewBrowser()"| BROWSER
    MCP_BIN -->|"downloads_remote_images"| IMAGES
    MCP_BIN -->|"reads/writes"| DATA
    BROWSER -->|"browser_automation"| XHS
    AI -->|"HTTP_POST_:18060/mcp"| MCP_BIN
    INSP -->|"HTTP_POST_:18060/mcp"| MCP_BIN
```

Sources: [README.md:13-26](), [browser/browser.go:1-10](), [cookies/cookies.go:1-15]()

---

## Internal Package Structure

The codebase is organized into a layered Go package structure. Calls flow inward from entry points to the core service and action layers.

**Go package dependency graph**

```mermaid
graph TD
    subgraph "Entry_Points"
        MAIN["main.go\ncmd/login/main.go"]
    end

    subgraph "Server_Layer"
        APP["app_server.go\nAppServer"]
        MCP_SRV["mcp_server.go\nInitMCPServer()"]
        MCP_H["mcp_handlers.go\nhandle*()"]
        API_H["handlers_api.go\nGin_HTTP_handlers"]
        ROUTES["routes.go\nsetupRoutes()"]
        MW["middleware.go\ncorsMiddleware\nerrorHandlingMiddleware"]
    end

    subgraph "Service_Layer"
        SVC["service.go\nXiaohongshuService"]
    end

    subgraph "Action_Layer"
        XHS_PKG["xiaohongshu/\nLoginAction, PublishAction\nFeedsListAction, SearchAction\nFeedDetailAction, CommentFeedAction\nLikeAction, FavoriteAction\nUserProfileAction"]
    end

    subgraph "Infrastructure"
        BROWSER["browser/browser.go\nNewBrowser()"]
        COOKIES["cookies/cookies.go\nCookier, NewLoadCookie()"]
        DL["pkg/downloader/\nImageDownloader"]
        UTIL["pkg/xhsutil/\nCalcTitleLength()"]
    end

    MAIN --> APP
    APP --> ROUTES
    APP --> MCP_SRV
    ROUTES --> MW
    ROUTES --> API_H
    ROUTES --> MCP_SRV
    MCP_SRV --> MCP_H
    MCP_H --> SVC
    API_H --> SVC
    SVC --> XHS_PKG
    SVC --> BROWSER
    SVC --> COOKIES
    SVC --> DL
    SVC --> UTIL
```

Sources: [app_server.go:1-15](), [mcp_server.go:1-20](), [mcp_handlers.go:1-20](), [handlers_api.go:1-20](), [service.go:1-25](), [routes.go:1-15](), [middleware.go:1-10]()

---

## Dual Interface Design

The service exposes two parallel interfaces on port `18060`. Both interfaces delegate to the same `XiaohongshuService` methods.

| Interface | Path | Protocol | Handler file |
|---|---|---|---|
| MCP | `/mcp` | MCP over Streamable HTTP | [mcp_handlers.go:1-10]() |
| REST API | `/api/v1/...` | JSON over HTTP (Gin) | [handlers_api.go:1-10]() |

MCP clients use the `/mcp` endpoint. The REST API is used for direct testing and integrations that do not implement the MCP protocol.

Sources: [routes.go:1-20](), [mcp_server.go:1-15](), [handlers_api.go:1-15]()

---

## The 13 MCP Tools

All 13 tools are registered in `mcp_server.go` and dispatched through handlers in `mcp_handlers.go`.

| Tool Name | Service Method | Action Type | Destructive? |
|---|---|---|---|
| `check_login_status` | `CheckLoginStatus()` | `LoginAction` | No |
| `get_login_qrcode` | `GetLoginQrcode()` | `LoginAction` | No |
| `delete_cookies` | `DeleteCookies()` | — | Yes |
| `publish_content` | `PublishContent()` | `PublishAction` | Yes |
| `publish_with_video` | `PublishVideo()` | `PublishAction` | Yes |
| `list_feeds` | `ListFeeds()` | `FeedsListAction` | No |
| `search_feeds` | `SearchFeeds()` | `SearchAction` | No |
| `get_feed_detail` | `GetFeedDetail()` | `FeedDetailAction` | No |
| `post_comment_to_feed` | `PostComment()` | `CommentFeedAction` | Yes |
| `reply_comment_in_feed` | `ReplyToComment()` | `CommentFeedAction` | Yes |
| `like_feed` | `LikeFeed()` | `LikeAction` | Yes |
| `favorite_feed` | `FavoriteFeed()` | `FavoriteAction` | Yes |
| `user_profile` | `UserProfile()` | `UserProfileAction` | No |

**Dependency Note:** Tools like `like_feed` or `get_feed_detail` require a `feed_id` and `xsec_token` which must be retrieved first from `list_feeds` or `search_feeds`.

Sources: [mcp_server.go:1-100](), [mcp_handlers.go:1-150](), [service.go:1-200](), [README.md:162-181]()

---

## Request Lifecycle

A single MCP tool call flows through the system layers before interacting with the browser.

**MCP tool call request lifecycle**

```mermaid
sequenceDiagram
    participant "Client" as "MCP Client"
    participant "SDK" as "mcp.Server\n(mcp_server.go)"
    participant "H" as "mcp_handlers.go\nhandle*()"
    participant "SVC" as "service.go\nXiaohongshuService"
    participant "ACT" as "xiaohongshu/*Action"
    participant "PAGE" as "rod.Page\n(Chrome)"
    participant "XHS" as "xiaohongshu.com"

    "Client"->>"SDK": "CallTool { name, args }"
    "SDK"->>"H": "handle*(ctx, typedArgs)"
    "H"->>"SVC": "e.g. PublishContent(ctx, req)"
    "SVC"->>"SVC": "newBrowser() + NewLoadCookie()"
    "SVC"->>"ACT": "NewPublishImageAction(page)"
    "ACT"->>"PAGE": "Navigate + interact"
    "PAGE"->>"XHS": "browser automation"
    "XHS"-->>"PAGE": "page content"
    "ACT"->>"SVC": "result / error"
    "SVC"->>"SVC": "page.Close() + b.Close()"
    "SVC"->>"H": "*Response, error"
    "H"->>"SDK": "*MCPToolResult"
    "SDK"->>"Client": "CallToolResult"
```

Sources: [mcp_handlers.go:1-100](), [service.go:1-100](), [browser/browser.go:1-20](), [cookies/cookies.go:1-20]()

---

## Browser Automation Stack

The project relies on a specialized automation stack to bypass anti-bot measures:

| Layer | Component | Role |
|---|---|---|
| Top | `browser/browser.go` | `NewBrowser()` configures headless flags and proxies. |
| Middle | `go-rod/stealth` | Anti-fingerprint plugin injected to avoid detection. |
| Bottom | `go-rod/rod` | Low-level Chrome DevTools Protocol (CDP) driver. |

Sources: [browser/browser.go:1-30](), [CONTRIBUTING.md:41-49](), [README.md:337]()

---

## Transparency Practices

The project maintains high transparency regarding its operations and community support:

1. **Donation Transparency:** All financial support is converted to charitable donations. Detailed records, including amounts and recipients (e.g., Tencent Charity), are logged in [DONATIONS.md:1-12]() and [donate/DONATIONS2025.md:1-10]().
2. **Operational Limits:** The README clearly states platform constraints, such as the 20-character title limit and 1000-character body limit [README.md:289-290](), and warns against concurrent logins which may invalidate sessions [README.md:295]().
3. **Risk Disclosure:** Explicit warnings are provided regarding real-name verification and the risk of account flags if automated in an aggressive manner [README.md:299-304]().

Sources: [DONATIONS.md:1-100](), [README.md:287-307]()

---

# Page: Getting Started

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DONATIONS.md](DONATIONS.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/windows_guide.md](docs/windows_guide.md)
- [donate/DONATIONS2025.md](donate/DONATIONS2025.md)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides comprehensive technical instructions for installing and setting up the `xiaohongshu-mcp` service across different platforms and deployment environments. It covers building from source, using pre-built binaries, and Docker-based deployment.

## Installation Paths

### 1. Pre-built Binaries (Recommended for Users)
The project provides compiled binaries for macOS (Intel/Apple Silicon), Linux (amd64/arm64), and Windows (amd64) via GitHub Releases.

1. Navigate to the [Releases](https://github.com/xpzouying/xiaohongshu-mcp/releases) page.
2. Download the archive corresponding to your OS (e.g., `xiaohongshu-mcp-windows-amd64.zip` for Windows). [docs/windows_guide.md:36-40]()
3. Extract the contents. You will find two primary executables:
    - `xiaohongshu-login`: Used for initial authentication and cookie generation.
    - `xiaohongshu-mcp`: The main service providing the MCP and HTTP interfaces.

### 2. Building from Source (Recommended for Developers)
The project requires Go 1.24.0 or higher. [go.mod:3-3]()

```bash
# Clone the repository
git clone https://github.com/xpzouying/xiaohongshu-mcp.git
cd xiaohongshu-mcp

# Install dependencies
go mod tidy

# Build the main MCP service
go build -o xhs-mcp .

# Build the login utility
go build -o xhs-login ./cmd/login/main.go
```

### 3. Docker Deployment
A Docker image is available on Docker Hub as `xpzouying/xiaohongshu-mcp`. [README.md:9-9]()

```bash
docker pull xpzouying/xiaohongshu-mcp:latest
```
Detailed Docker configuration, including volume mounts for `./data` (cookies) and `./images` (upload assets), is covered in the Deployment section.

---

## Platform-Specific Setup Notes

### Windows Installation & Environment
To avoid path and environment variable issues on Windows, it is recommended to use `winget` for dependency management. [docs/windows_guide.md:7-8]()

1. **Install Go**: `winget install GoLang.Go` [docs/windows_guide.md:20-20]()
2. **Install Node.js** (Required for MCP Inspector/NPX): `winget install OpenJS.NodeJS.LTS` [docs/windows_guide.md:29-29]()

#### Antivirus/Defender False-Positive Workaround
The browser automation library `go-rod` uses a utility called `leakless` to manage browser processes. Windows Defender often flags this as a threat. [docs/windows_guide.md:62-66]()

**Resolution Steps:** [docs/windows_guide.md:86-106]()
1. Open **Windows Security** > **Virus & threat protection**.
2. Under "Virus & threat protection settings", click **Manage settings**.
3. Scroll to **Exclusions** and click **Add or remove exclusions**.
4. Add the following folder path (replacing with your actual username):
   `C:\Users\<YourUser>\AppData\Local\Temp\leakless-amd64-...`

### macOS and Linux
Ensure the binaries have execution permissions after downloading:
```bash
chmod +x xiaohongshu-mcp-darwin-arm64
chmod +x xiaohongshu-login-darwin-arm64
```

---

## Headless Browser Initialization

The service utilizes `go-rod` for browser automation. [go.mod:8-8]() On the first run, the system will automatically detect if a compatible browser exists. If not, it triggers an auto-download of a standalone Chromium instance. [docs/windows_guide.md:60-60]()

### Implementation Flow: Browser & Data Lifecycle

The following diagram illustrates how the system initializes the browser environment and manages data flow between the automation layer and the filesystem.

**Title: Browser Initialization and Data Flow**
```mermaid
graph TD
    subgraph "Filesystem Space"
        Binary["xiaohongshu-mcp Binary"]
        CookiesFile["/data/cookies.json"]
        BrowserBin["ROD_BROWSER_BIN (Path)"]
    end

    subgraph "Code Entity Space (Go)"
        NewBrowser["NewBrowser() in xpzouying/headless_browser"]
        Rod["go-rod/rod Engine"]
        Stealth["go-rod/stealth Extension"]
    end

    Binary -->|"1. Check Config"| NewBrowser
    NewBrowser -->|"2. Locate/Download"| BrowserBin
    NewBrowser -->|"3. Initialize"| Rod
    Rod -->|"4. Apply Anti-Fingerprint"| Stealth
    Rod -.->|"5. Inject Session"| CookiesFile
```
**Sources:** [go.mod:8-14](), [docs/windows_guide.md:100-104](), [CONTRIBUTING.md:41-43]()

---

## Service Initialization Logic

The application entry point in `main.go` orchestrates the setup of the `XiaohongshuService` and the `AppServer`.

**Title: System Initialization Sequence**
```mermaid
sequenceDiagram
    participant Main as "main.go"
    participant Config as "configs package"
    participant Service as "XiaohongshuService"
    participant Server as "AppServer (Gin)"
    participant MCP as "InitMCPServer"

    Main->>Config: "InitHeadless(headlessFlag)"
    Main->>Service: "NewXiaohongshuService()"
    Main->>Server: "NewAppServer(service)"
    Server->>Server: "setupRoutes() [REST API]"
    Main->>MCP: "InitMCPServer(service)"
    Main->>Server: "Start(':18060')"
```
**Sources:** [main.go:10-27]()

### Component Association

| System Name | Code Entity | File Reference |
| :--- | :--- | :--- |
| **MCP Handler** | `InitMCPServer` | `main.go` |
| **REST Router** | `setupRoutes` | `internal/server/router.go` |
| **Browser Wrapper** | `headless_browser` | `go.mod:14` |
| **Automation Engine** | `go-rod` | `go.mod:8` |
| **Logging** | `logrus` | `go.mod:12` |

---

## Verification

After installation, verify the setup using the MCP Inspector:

```bash
npx @modelcontextprotocol/inspector ./xiaohongshu-mcp
```
This tool validates that the 13 tools (Search, Feed, Publish, etc.) are correctly registered and the JSON-RPC communication is functional. [docs/windows_guide.md:130-132]()

**Sources:** [README.md:1-11](), [docs/windows_guide.md:1-136](), [go.mod:1-15](), [CONTRIBUTING.md:41-49]()

---

# Page: Initial Login and Authentication

# Initial Login and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [browser/browser.go](browser/browser.go)
- [cmd/login/main.go](cmd/login/main.go)
- [configs/browser.go](configs/browser.go)
- [cookies/cookies.go](cookies/cookies.go)
- [mcp_handlers.go](mcp_handlers.go)
- [xiaohongshu/login.go](xiaohongshu/login.go)
- [xiaohongshu/publish_test.go](xiaohongshu/publish_test.go)

</details>



This page covers the two-step authentication flow required before using the MCP service: running the `xiaohongshu-login` tool to persist a browser session, and how the MCP server subsequently loads that session. It also documents session lifecycle concerns and the reset path via `delete_cookies`.

For information about the browser automation stack that underlies both binaries, see [6](). For Docker-specific login procedures, see [7.1]().

---

## Overview

Xiaohongshu requires an authenticated session for all operations. The project separates authentication into a one-time setup step and a runtime consumption step:

| Step | Binary | Outcome |
|------|--------|---------|
| 1. Login | `xiaohongshu-login` (`cmd/login/main.go`) | Writes `cookies.json` to disk |
| 2. Operate | `xiaohongshu-mcp` (main service) | Reads `cookies.json`, injects into every browser session |

The MCP service itself never opens a visible browser window for login; all interactive login happens through the separate login tool.

**Sources:** [cmd/login/main.go:1-79](), [browser/browser.go:38-69]()

---

## Step 1: Running the Login Tool

### What It Does

`cmd/login/main.go` runs a non-headless Chrome window so the user can interact with the Xiaohongshu login page.

**Login tool flow diagram**

```mermaid
sequenceDiagram
    participant User as "User"
    participant LoginBin as "cmd/login/main.go (main)"
    participant Browser as "browser.NewBrowser(headless=false)"
    participant LoginAction as "xiaohongshu.LoginAction"
    participant XHS as "xiaohongshu.com"
    participant CookieStore as "cookies.Cookier (SaveCookies)"

    User->>LoginBin: "Run ./xiaohongshu-login"
    LoginBin->>Browser: "NewBrowser(false, WithBinPath)"
    Browser-->>LoginBin: "*headless_browser.Browser"
    LoginBin->>LoginAction: "NewLogin(page)"
    LoginAction->>XHS: "Navigate /explore, MustWaitLoad"
    XHS-->>LoginAction: "Page HTML"
    LoginAction-->>LoginBin: "CheckLoginStatus() -> bool"
    alt "Already logged in"
        LoginBin-->>User: "Return (no action needed)"
    else "Not logged in"
        LoginBin->>LoginAction: "Login(ctx)"
        LoginAction->>XHS: "Navigate /explore (QR dialog appears)"
        User->>XHS: "Scan QR code with mobile app"
        XHS-->>LoginAction: ".user .link-wrapper .channel appears"
        LoginAction-->>LoginBin: "nil error"
        LoginBin->>CookieStore: "saveCookies(page) -> SaveCookies(data)"
        CookieStore-->>LoginBin: "Write cookies.json"
    end
```

**Sources:** [cmd/login/main.go:15-79](), [xiaohongshu/login.go:1-101]()

### The Login Binary in Detail

The entry point at [cmd/login/main.go:15-79]() does the following:

1. Parses a `-bin` flag for a custom Chrome binary path.
2. Calls `browser.NewBrowser(false, browser.WithBinPath(binPath))` — `false` forces a visible window, which is required for QR code display.
3. Creates a `xiaohongshu.LoginAction` via `NewLogin(page)`.
4. Calls `CheckLoginStatus` to see if a prior session is still active.
5. If not authenticated, calls `Login(ctx)`, which navigates to `https://www.xiaohongshu.com/explore` and blocks until the `.main-container .user .link-wrapper .channel` selector appears — indicating successful QR scan.
6. Calls `saveCookies(page)` which marshals all browser cookies to JSON and writes them through `cookies.NewLoadCookie(cookies.GetCookiesFilePath()).SaveCookies(data)`.

### QR Code Login via MCP (Headless Alternative)

When running inside Docker or another environment without a display, the MCP service exposes three tools that replicate the login flow without needing a visible browser:

| MCP Tool | Underlying method | Purpose |
|----------|-------------------|---------|
| `get_login_qrcode` | `LoginAction.FetchQrcodeImage` | Returns a Base64-encoded QR image |
| `check_login_status` | `LoginAction.CheckLoginStatus` | Returns current authentication state |
| `delete_cookies` | `Cookier.DeleteCookies` | Wipes the session, forces re-login |

`FetchQrcodeImage` at [xiaohongshu/login.go:59-83]() navigates to `/explore`, checks for the logged-in selector, and if absent, reads the `src` attribute of `.login-container .qrcode-img` — which contains a Base64 data URI.

`WaitForLogin` at [xiaohongshu/login.go:85-101]() polls every 500 ms until the logged-in element appears or the context expires.

**Sources:** [xiaohongshu/login.go:59-101](), [mcp_handlers.go:31-121]()

---

## Step 2: Cookie File Path Resolution

The `GetCookiesFilePath` function in [cookies/cookies.go:58-76]() determines where `cookies.json` is read from and written to. The resolution order is:

**Cookie path resolution diagram**

```mermaid
flowchart TD
    A["GetCookiesFilePath()"]
    B{"os.Stat /tmp/cookies.json\n== nil?"}
    C["Return /tmp/cookies.json\n(backward compat)"]
    D{"COOKIES_PATH\nenv var set?"}
    E["Return COOKIES_PATH value"]
    F["Return ./cookies.json\n(current directory)"]

    A --> B
    B -- "Yes (file exists)" --> C
    B -- "No" --> D
    D -- "Yes" --> E
    D -- "No" --> F
```

| Priority | Path | Condition |
|----------|------|-----------|
| 1 | `/tmp/cookies.json` | File exists at that path (legacy) |
| 2 | `$COOKIES_PATH` | Environment variable is set |
| 3 | `./cookies.json` | Default fallback (current directory) |

The legacy `/tmp/cookies.json` path is preserved for backward compatibility with deployments created before the path was made configurable.

**Sources:** [cookies/cookies.go:58-76]()

---

## Step 3: How the MCP Service Loads Cookies

Every method in `XiaohongshuService` that needs a browser session calls `browser.NewBrowser`, which handles cookie injection automatically.

**Cookie injection flow diagram**

```mermaid
sequenceDiagram
    participant SVC as "XiaohongshuService"
    participant NB as "browser.NewBrowser()"
    participant COOK as "cookies.NewLoadCookie"
    participant GCF as "cookies.GetCookiesFilePath()"
    participant HB as "headless_browser.New(opts...)"
    participant Page as "rod.Page"

    SVC->>NB: "newBrowser()"
    NB->>GCF: "GetCookiesFilePath()"
    GCF-->>NB: "resolved path"
    NB->>COOK: "NewLoadCookie(path)"
    COOK->>COOK: "os.ReadFile(path)"
    COOK-->>NB: "[]byte cookie JSON"
    NB->>HB: "headless_browser.WithCookies(data)"
    HB-->>NB: "*headless_browser.Browser"
    NB-->>SVC: "browser instance"
    SVC->>Page: "b.NewPage()"
    Note over Page: "Cookies pre-injected into browser context"
```

The relevant code in [browser/browser.go:38-69]() builds a slice of `headless_browser.Option` values. If `LoadCookies()` succeeds, it appends `headless_browser.WithCookies(string(data))` to the option list before creating the browser. If loading fails (e.g., file does not exist), a warning is logged and the browser starts without cookies — operations will then fail at the platform level.

**Sources:** [browser/browser.go:38-69](), [cookies/cookies.go:20-53]()

---

## The Cookier Interface

All cookie operations go through the `Cookier` interface defined in [cookies/cookies.go:10-14]():

```go
type Cookier interface {
	LoadCookies() ([]byte, error)
	SaveCookies(data []byte) error
	DeleteCookies() error
}
```

The only implementation is `localCookie`, constructed by `NewLoadCookie(path string)`. Operations map directly to `os.ReadFile`, `os.WriteFile`, and `os.Remove` respectively.

`DeleteCookies` [cookies/cookies.go:47-53]() treats a non-existent file as success (idempotent), so calling `delete_cookies` on a clean system does not return an error.

**Sources:** [cookies/cookies.go:10-53]()

---

## Session Lifecycle and Known Constraints

### Session Expiry

Cookies do not have a programmatically enforced expiry in this codebase — expiry is determined by Xiaohongshu's server-side session policy. When the session expires, `CheckLoginStatus` returns `false` and platform operations will fail. The fix is to re-run `xiaohongshu-login`.

### Concurrent Web Login Invalidation

Xiaohongshu does not allow the same account to be active in multiple web browser sessions simultaneously. If the account is signed in via any other web browser while the MCP service is running, the MCP service's session is invalidated. The mobile app does not have this restriction.

### Resetting the Session via `delete_cookies`

Calling the `delete_cookies` MCP tool invokes `Cookier.DeleteCookies()`, which removes the cookies file. The next call to any service method will attempt to load cookies, fail silently with a warning, and the browser will operate unauthenticated. To restore access, re-run the login tool or use the `get_login_qrcode` / `check_login_status` MCP tool pair.

```mermaid
stateDiagram-v2
    [*] --> "Unauthenticated": "Fresh install"
    "Unauthenticated" --> "Authenticated": "Run xiaohongshu-login\nor use get_login_qrcode flow"
    "Authenticated" --> "Unauthenticated": "Session expires\nor delete_cookies called\nor concurrent web login"
    "Authenticated" --> "Authenticated": "MCP service restarts\n(cookies.json persists)"
```

**Sources:** [cookies/cookies.go:47-53](), [cmd/login/main.go:15-79](), [mcp_handlers.go:102-121]()

---

## Summary of Code Entities

| Role | File | Symbol |
|------|------|--------|
| Login entry point | `cmd/login/main.go` | `main()`, `saveCookies()` |
| Login browser automation | `xiaohongshu/login.go` | `LoginAction`, `CheckLoginStatus`, `Login`, `FetchQrcodeImage`, `WaitForLogin` |
| Cookie file abstraction | `cookies/cookies.go` | `Cookier`, `localCookie`, `NewLoadCookie`, `GetCookiesFilePath` |
| Cookie injection into browser | `browser/browser.go` | `NewBrowser` |
| Browser path / headless config | `configs/browser.go` | `IsHeadless`, `GetBinPath` |
| MCP Handlers | `mcp_handlers.go` | `handleCheckLoginStatus`, `handleGetLoginQrcode`, `handleDeleteCookies` |

**Sources:** [cmd/login/main.go:15-79](), [xiaohongshu/login.go:11-101](), [cookies/cookies.go:1-76](), [browser/browser.go:38-69](), [configs/browser.go:1-25](), [mcp_handlers.go:31-121]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app_server.go](app_server.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)

</details>



This page provides a structural overview of the `xiaohongshu-mcp` codebase: how it is organized into binaries and packages, how those packages depend on one another, and how a request travels from an external client down to the Xiaohongshu platform and back. It is a parent page; deeper treatment of each layer is found in the child pages:

- MCP protocol details → [MCP Protocol Implementation](#3.1)
- REST API details → [HTTP API and Server Architecture](#3.2)
- Service orchestration → [Service Layer Design](#3.3)
- Shared data structures → [Data Types Reference](#3.4)

---

## Two-Binary Model

The repository produces two independent executables with distinct responsibilities.

| Binary | Entry Point | Purpose | Run Frequency |
|---|---|---|---|
| `xiaohongshu-login` | [cmd/login/main.go:1-40]() | Opens a visible browser, lets the user scan a QR code, and writes the resulting session to `~/.xiaohongshu/cookies.json` | Once (or when session expires) |
| `xiaohongshu-mcp` | [main.go:1-37]() | Long-running HTTP server on `:18060` exposing both MCP and REST interfaces | Continuously |

The two binaries communicate only through the cookies file on disk. The login binary writes it; the MCP service reads it on every tool call.

**Deployment Topology**

```mermaid
graph TD
    LOGIN_BIN["xiaohongshu-login\n(cmd/login/main.go)"]
    MCP_BIN["xiaohongshu-mcp\n(main.go, :18060)"]
    COOKIES["~/.xiaohongshu/cookies.json"]
    BROWSER["Headless Chrome\n(go-rod, auto-downloaded)"]
    IMAGES["./images/"]
    DATA["./data/"]
    XHS["xiaohongshu.com"]
    CLIENTS["MCP Clients\n(Claude / Cursor / Cline / etc.)"]
    INSP["MCP Inspector\n(npx @modelcontextprotocol/inspector)"]

    LOGIN_BIN -->|"writes"| COOKIES
    MCP_BIN -->|"reads"| COOKIES
    MCP_BIN -->|"drives via go-rod"| BROWSER
    MCP_BIN -->|"reads image files"| IMAGES
    MCP_BIN -->|"reads/writes"| DATA
    BROWSER -->|"browser automation"| XHS
    CLIENTS -->|"HTTP POST /mcp"| MCP_BIN
    INSP -->|"HTTP POST /mcp"| MCP_BIN
```

Sources: [main.go:11-37](), [app_server.go:37-71](), [go.mod:1-15]()

---

## Package Structure

The Go module is `github.com/xpzouying/xiaohongshu-mcp` [go.mod:1](). Packages are organized into four logical layers plus infrastructure helpers.

**Internal Go Package Dependency Graph**

```mermaid
graph TD
    subgraph "Entry Points"
        MAIN["main.go"]
        LOGIN["cmd/login/main.go"]
    end

    subgraph "Server Layer"
        APP["app_server.go\nAppServer"]
        ROUTES["routes.go\nsetupRoutes()"]
        MW["middleware.go\ncorsMiddleware\nerrorHandlingMiddleware"]
        MCP_SRV["mcp_server.go\nInitMCPServer()"]
        MCP_H["mcp_handlers.go\nhandle*()"]
        API_H["handlers_api.go"]
        TYPES["types.go"]
    end

    subgraph "Service Layer"
        SVC["service.go\nXiaohongshuService"]
    end

    subgraph "Action Layer"
        XHS_PKG["xiaohongshu/\n*Action types\ntypes.go"]
    end

    subgraph "Infrastructure"
        BROWSER["browser/browser.go\nNewBrowser()"]
        COOKIES["cookies/cookies.go\nCookier"]
        CONFIGS["configs/\nIsHeadless() GetBinPath()"]
        DL["pkg/downloader/\nImageDownloader"]
        UTIL["pkg/xhsutil/\nCalcTitleLength()"]
        ERRORS["errors/errors.go"]
    end

    subgraph "External Libraries"
        ROD["go-rod/rod"]
        GIN["gin-gonic/gin"]
        MCP_SDK["modelcontextprotocol/go-sdk"]
        HB["xpzouying/headless_browser"]
    end

    MAIN --> APP
    MAIN --> CONFIGS
    LOGIN --> COOKIES
    LOGIN --> CONFIGS
    APP --> ROUTES
    APP --> MCP_SRV
    ROUTES --> MW
    ROUTES --> API_H
    ROUTES --> MCP_SRV
    ROUTES --> GIN
    MCP_SRV --> MCP_H
    MCP_SRV --> MCP_SDK
    MCP_H --> SVC
    MCP_H --> TYPES
    API_H --> SVC
    API_H --> TYPES
    SVC --> XHS_PKG
    SVC --> BROWSER
    SVC --> COOKIES
    SVC --> CONFIGS
    SVC --> DL
    SVC --> UTIL
    SVC --> ERRORS
    BROWSER --> HB
    BROWSER --> CONFIGS
    HB --> ROD
    XHS_PKG --> ROD
```

Sources: [main.go:26-33](), [app_server.go:17-34](), [go.mod:1-15]()

---

## Layer Responsibilities

| Layer | Key Files | Responsibility |
|---|---|---|
| Entry Points | `main.go`, `cmd/login/main.go` | Parse CLI flags, construct `AppServer`, call `Run()` |
| Server | `app_server.go`, `routes.go`, `mcp_server.go`, `middleware.go` | HTTP routing (Gin), MCP SDK wiring, CORS and error middleware |
| Handlers | `mcp_handlers.go`, `handlers_api.go` | Deserialize incoming requests, call `XiaohongshuService`, serialize results |
| Service | `service.go` | Orchestrate browser lifecycle, cookie injection, call one Action per method |
| Actions | `xiaohongshu/` | Page-level browser automation against xiaohongshu.com via `rod.Page` |
| Infrastructure | `browser/`, `cookies/`, `configs/`, `pkg/` | Browser construction, cookie I/O, config flags, image downloading, utilities |

---

## Dual Interface Design

Both interfaces are served by a single Gin engine on port `:18060` [main.go:19](). They share the same `XiaohongshuService` instance [app_server.go:18](), so every operation is available through either surface.

**MCP and REST Interface Mapping**

```mermaid
graph LR
    SVC["XiaohongshuService\n(service.go)"]

    subgraph "MCP  /mcp"
        M1["check_login_status"]
        M2["get_login_qrcode"]
        M3["delete_cookies"]
        M4["publish_content"]
        M5["publish_with_video"]
        M6["list_feeds"]
        M7["search_feeds"]
        M8["get_feed_detail"]
        M9["user_profile"]
        M10["post_comment_to_feed"]
        M11["reply_comment_in_feed"]
        M12["like_feed"]
        M13["favorite_feed"]
    end

    subgraph "REST  /api/v1"
        R1["GET /login/status"]
        R2["GET /login/qrcode"]
        R3["DELETE /login/cookies"]
        R4["POST /publish"]
        R5["POST /publish/video"]
        R6["GET /feeds"]
        R7["GET /search"]
        R8["GET /feed/detail"]
        R9["GET /user/profile"]
        R10["POST /feed/comment"]
        R11["POST /feed/comment/reply"]
        R12["POST /feed/like"]
        R13["POST /feed/favorite"]
    end

    M1 & R1 --> SVC
    M2 & R2 --> SVC
    M3 & R3 --> SVC
    M4 & R4 --> SVC
    M5 & R5 --> SVC
    M6 & R6 --> SVC
    M7 & R7 --> SVC
    M8 & R8 --> SVC
    M9 & R9 --> SVC
    M10 & R10 --> SVC
    M11 & R11 --> SVC
    M12 & R12 --> SVC
    M13 & R13 --> SVC
```

Sources: [app_server.go:31-38](), [main.go:30-33]()

---

## Request Lifecycle

Every MCP tool call follows this path through the system. The service creates a fresh browser instance and page, injects cookies, runs the action, then tears everything down before returning.

**MCP Tool Call — End-to-End Sequence**

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant SDK as "mcp.Server (go-sdk)"
    participant H as "mcp_handlers.go"
    participant SVC as "XiaohongshuService"
    participant NB as "browser/browser.go NewBrowser()"
    participant CK as "cookies/cookies.go NewLoadCookie()"
    participant ACT as "xiaohongshu/*Action"
    participant PAGE as "rod.Page (Chrome)"
    participant XHS as "xiaohongshu.com"

    Client->>SDK: "CallTool { name, args }"
    SDK->>H: "handle*(ctx, typedArgs)"
    H->>SVC: "e.g. PublishContent(ctx, req)"
    SVC->>NB: "newBrowser()"
    NB-->>SVC: "*rod.Browser"
    SVC->>CK: "LoadCookies()"
    CK-->>SVC: "[]cookies"
    SVC->>PAGE: "b.NewPage() + inject cookies"
    SVC->>ACT: "NewPublishImageAction(page)"
    ACT->>PAGE: "Navigate + interact"
    PAGE->>XHS: "HTTP via browser automation"
    XHS-->>PAGE: "page content / response"
    ACT-->>SVC: "result / error"
    SVC->>PAGE: "page.Close()"
    SVC->>NB: "b.Close()"
    SVC-->>H: "*Response, error"
    H-->>SDK: "*MCPToolResult"
    SDK-->>Client: "CallToolResult"
```

Sources: [app_server.go:17-34](), [main.go:30-37]()

---

## Action Layer — Platform Operations

The `xiaohongshu/` package contains all code that directly drives the browser against `xiaohongshu.com`. Each action type wraps a `rod.Page` and exposes a narrow interface.

**Action Types by Category**

```mermaid
graph LR
    PAGE["rod.Page\n(browser context)"]

    subgraph "Auth"
        LOGIN["LoginAction\nCheckLoginStatus()\nFetchQrcodeImage()\nWaitForLogin()"]
    end

    subgraph "Publishing"
        PUB_IMG["PublishAction\nPublish(PublishImageContent)"]
        PUB_VID["PublishAction\nPublishVideo(PublishVideoContent)"]
    end

    subgraph "Discovery"
        FEEDS["FeedsListAction\nGetFeedsList()"]
        SEARCH["SearchAction\nSearch(keyword, FilterOption)"]
        DETAIL["FeedDetailAction\nGetFeedDetailWithConfig()"]
    end

    subgraph "Engagement"
        COMMENT["CommentFeedAction\nPostComment()\nReplyToComment()"]
        LIKE["LikeAction\nLike() / Unlike()"]
        FAV["FavoriteAction\nFavorite() / Unfavorite()"]
    end

    subgraph "User"
        PROFILE["UserProfileAction\nUserProfile()"]
    end

    PAGE --> LOGIN
    PAGE --> PUB_IMG
    PAGE --> PUB_VID
    PAGE --> FEEDS
    PAGE --> SEARCH
    PAGE --> DETAIL
    PAGE --> COMMENT
    PAGE --> LIKE
    PAGE --> FAV
    PAGE --> PROFILE
```

Sources: [go.mod:8-14]()

---

## Key External Dependencies

| Package | Version (go.mod) | Role |
|---|---|---|
| `github.com/go-rod/rod` | v0.116.2 | Core browser automation (Chrome DevTools Protocol) [go.mod:8]() |
| `github.com/go-rod/stealth` | v0.4.9 | Anti-fingerprint patches applied to the browser [go.mod:28]() |
| `github.com/xpzouying/headless_browser` | v0.3.0 | Convenience wrapper: headless flag, proxy, binary path [go.mod:14]() |
| `github.com/gin-gonic/gin` | v1.10.1 | HTTP server and routing for the REST API [go.mod:7]() |
| `github.com/modelcontextprotocol/go-sdk` | v0.7.0 | MCP protocol server, tool registration, serialization [go.mod:10]() |
| `github.com/sirupsen/logrus` | v1.9.3 | Structured logging throughout the service [go.mod:12]() |
| `github.com/avast/retry-go/v4` | v4.7.0 | Retry logic for flaky browser interactions [go.mod:6]() |

Sources: [go.mod:1-54]()

---

## Configuration Surface

Runtime behavior is controlled by a small set of flags and environment variables, read through the `configs/` package.

| Source | Name | Default | Effect |
|---|---|---|---|
| CLI flag | `-headless` | `true` | Runs Chrome with no visible window when `true` [main.go:17]() |
| CLI flag | `-bin` | `""` | Path to a pre-installed Chrome binary [main.go:18]() |
| CLI flag | `-port` | `:18060` | Port for HTTP/MCP server [main.go:19]() |
| Env var | `ROD_BROWSER_BIN` | *(auto-download)* | Fallback path for browser binary [main.go:23]() |

Sources: [main.go:12-28]()

---

# Page: MCP Protocol Implementation

# MCP Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/mcp.json](.cursor/mcp.json)
- [mcp_server.go](mcp_server.go)

</details>



This document covers the technical implementation of the Model Context Protocol (MCP) in the `xiaohongshu-mcp` service. The system uses the official MCP Go SDK to provide standardized tool access for AI clients, handling server initialization, tool registration, and the request lifecycle from SDK deserialization through handler dispatch.

## Official MCP SDK Integration

The MCP implementation leverages the official Go SDK (`github.com/modelcontextprotocol/go-sdk/mcp`) [mcp_server.go:9]() rather than implementing the JSON-RPC protocol directly. The core architecture centers around SDK-provided abstractions:

**MCP Server Architecture**
```mermaid
graph TD
    subgraph "Official_MCP_SDK_Layer"
        MCPServer["mcp.Server<br/>SDK Server Instance"]
        MCPImpl["mcp.Implementation<br/>Name: xiaohongshu-mcp<br/>Version: 2.0.0"]
        MCPTool["mcp.Tool<br/>Tool Definitions"]
        CallToolResult["mcp.CallToolResult<br/>Standardized Results"]
    end
    
    subgraph "Application_Layer"
        InitMCPServer["InitMCPServer()<br/>Server Factory"]
        RegisterTools["registerTools()<br/>Tool Registration"]
        AppServer["AppServer<br/>Business Logic"]
    end
    
    subgraph "Tool_Handlers"
        HandleCheckLogin["handleCheckLoginStatus()"]
        HandlePublishContent["handlePublishContent()"]
        HandleListFeeds["handleListFeeds()"]
        WithPanicRecovery["withPanicRecovery()<br/>Middleware Wrapper"]
    end
    
    subgraph "Internal_Types"
        MCPToolResult["MCPToolResult<br/>Internal Result Type"]
        MCPContent["MCPContent<br/>Text/Image Content"]
    end
    
    InitMCPServer --> MCPServer
    InitMCPServer --> MCPImpl
    RegisterTools --> MCPTool
    RegisterTools --> AppServer
    
    MCPServer --> MCPTool
    MCPTool --> WithPanicRecovery
    WithPanicRecovery --> HandleCheckLogin
    WithPanicRecovery --> HandlePublishContent  
    WithPanicRecovery --> HandleListFeeds
    
    HandleCheckLogin --> MCPToolResult
    HandlePublishContent --> MCPToolResult
    HandleListFeeds --> MCPToolResult
    
    MCPToolResult --> CallToolResult
    MCPContent --> CallToolResult
```

**Sources:** [mcp_server.go:103-120](), [mcp_server.go:122-152](), [mcp_server.go:154-170]()

## Server Initialization

The `InitMCPServer` function creates and configures the MCP server instance using the official SDK. It sets the implementation metadata and delegates tool registration to `registerTools` [mcp_server.go:104-120]().

**Server Initialization Flow**
```mermaid
sequenceDiagram
    participant Main as "main()"
    participant InitMCP as "InitMCPServer()"
    participant SDK as "mcp.NewServer()"
    participant Register as "registerTools()"
    
    Main->>InitMCP: "appServer instance"
    InitMCP->>SDK: "mcp.Implementation{<br/>Name: xiaohongshu-mcp<br/>Version: 2.0.0}"
    SDK->>InitMCP: "server instance"
    InitMCP->>Register: "server, appServer"
    Register->>Register: "mcp.AddTool() × 13 tools"
    Register->>InitMCP: "tools registered"
    InitMCP->>Main: "configured server"
```

The server is initialized with specific implementation metadata:
```go
server := mcp.NewServer(
    &mcp.Implementation{
        Name:    "xiaohongshu-mcp",
        Version: "2.0.0",
    },
    nil,
)
```
**Sources:** [mcp_server.go:104-112]()

## Tool Registration Pattern

The `registerTools` function populates the server with 13 tools using the `mcp.AddTool` pattern [mcp_server.go:154-212](). This pattern combines three elements: metadata, typed arguments, and a handler wrapped in panic recovery.

### Tool Metadata and Annotations
Each tool utilizes `mcp.ToolAnnotations` to provide hints to the LLM about the nature of the operation [mcp_server.go:161-164]().
*   **ReadOnlyHint**: Set to `true` for data retrieval tools like `check_login_status` or `list_feeds` [mcp_server.go:163]().
*   **DestructiveHint**: (Implicitly false unless specified) Used for operations that modify state.

### Typed Argument Structs
Tools use Go structs with `jsonschema` tags to define their input interface. These tags are automatically converted by the SDK into the JSON Schema presented to the LLM [mcp_server.go:18-101]().

| Struct | Purpose | Key Fields |
| :--- | :--- | :--- |
| `PublishContentArgs` | Image posting | `Title`, `Content`, `Images`, `Tags`, `ScheduleAt` [mcp_server.go:19-28]() |
| `PublishVideoArgs` | Video posting | `Title`, `Content`, `Video` [mcp_server.go:31-39]() |
| `SearchFeedsArgs` | Search | `Keyword`, `Filters` [mcp_server.go:42-45]() |
| `FeedDetailArgs` | Retrieval | `FeedID`, `XsecToken`, `LoadAllComments` [mcp_server.go:57-65]() |

### Panic Recovery Wrapper
All tool handlers are wrapped in `withPanicRecovery` [mcp_server.go:122-152](). This middleware captures runtime panics, logs the stack trace [mcp_server.go:135](), and returns a standardized `mcp.CallToolResult` with `IsError: true` [mcp_server.go:143]() to prevent the entire MCP server from crashing.

**Sources:** [mcp_server.go:122-152](), [mcp_server.go:157-170]()

## Request Lifecycle and Dispatch

When a client calls a tool, the request follows a structured path from the SDK to the business logic.

**Request Lifecycle**
```mermaid
graph LR
    subgraph "SDK_Ingress"
        Request["mcp.CallToolRequest"]
        Args["Typed Args Struct<br/>(e.g. PublishContentArgs)"]
    end
    
    subgraph "Dispatch_Layer"
        Wrapper["withPanicRecovery()"]
        Handler["Anonymous Handler<br/>(registerTools)"]
    end
    
    subgraph "Service_Execution"
        AppServer["AppServer Handler<br/>(e.g. handlePublishContent)"]
        XHSService["XiaohongshuService<br/>Logic"]
    end
    
    subgraph "Result_Conversion"
        InternalResult["MCPToolResult"]
        Converter["convertToMCPResult()"]
        FinalResult["mcp.CallToolResult"]
    end
    
    Request --> Args
    Args --> Wrapper
    Wrapper --> Handler
    Handler --> AppServer
    AppServer --> XHSService
    XHSService --> InternalResult
    InternalResult --> Converter
    Converter --> FinalResult
```

### Handler Dispatch Example
The registration logic bridges the SDK's generic interface with the application's specific handlers:
```go
mcp.AddTool(server,
    &mcp.Tool{Name: "publish_content", ...},
    withPanicRecovery("publish_content", func(ctx context.Context, req *mcp.CallToolRequest, args PublishContentArgs) (*mcp.CallToolResult, any, error) {
        // Map typed struct to generic map for internal service
        argsMap := map[string]interface{}{
            "title": args.Title,
            "content": args.Content,
            "images": convertStringsToInterfaces(args.Images),
            // ... other fields
        }
        result := appServer.handlePublishContent(ctx, argsMap)
        return convertToMCPResult(result), nil, nil
    }),
)
```
**Sources:** [mcp_server.go:157-212](), [mcp_server.go:245-252]()

## MCPToolResult Conversion

The system maintains an internal `MCPToolResult` type that is converted to the SDK's `mcp.CallToolResult` via the `convertToMCPResult` function [mcp_server.go:214-243]().

### Content Type Handling
The converter handles different content types, specifically performing base64 decoding for images:
1.  **Text**: Directly mapped to `mcp.TextContent` [mcp_server.go:224]().
2.  **Image**: Base64 strings are decoded using `base64.StdEncoding.DecodeString` [mcp_server.go:227]() and wrapped in `mcp.ImageContent` with the appropriate `MIMEType` [mcp_server.go:232]().

| Internal Type | SDK Representation | Data Flow |
| :--- | :--- | :--- |
| `text` | `mcp.TextContent` | `c.Text` -> `mcp.TextContent.Text` [mcp_server.go:224-225]() |
| `image` | `mcp.ImageContent` | `c.Data` (base64) -> `[]byte` -> `mcp.ImageContent.Data` [mcp_server.go:227-233]() |

**Sources:** [mcp_server.go:214-243]()

---

# Page: HTTP API and Server Architecture

# HTTP API and Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [handlers_api.go](handlers_api.go)
- [middleware.go](middleware.go)
- [routes.go](routes.go)
- [types.go](types.go)

</details>



This page documents the Gin-based HTTP server that hosts both the REST API (`/api/v1`) and the MCP protocol endpoint (`/mcp`) on port `:18060`. It covers the `AppServer` struct, route setup, middleware, response helpers, and the dual-interface design.

For details on the MCP protocol layer specifically (tool registration, typed arg structs, `MCPToolResult` conversion), see [MCP Protocol Implementation](#3.1). For the service methods that all handlers ultimately call, see [Service Layer Design](#3.3). For the data types used in request/response bodies, see [Data Types Reference](#3.4).

---

## Server Initialization

The entry point in `main.go` accepts configuration flags and delegates immediately to `AppServer`.

| Flag | Default | Environment override |
|---|---|---|
| `-headless` | `true` | — |
| `-bin` | `""` | `ROD_BROWSER_BIN` |
| `-port` | `:18060` | — |

`AppServer` is the central struct that holds all runtime state:

```go
type AppServer struct {
	xiaohongshuService *xiaohongshu.XiaohongshuService
	mcpServer          *mcp.Server
	router             *gin.Engine
	httpServer         *http.Server
}
```

[app_server.go:17-22]()

`NewAppServer` wires these together: it takes a `*XiaohongshuService`, calls `InitMCPServer(appServer)` to register all MCP tools, and returns the initialized `AppServer`. The `Start(port)` method then calls `setupRoutes`, creates the `*http.Server`, launches `ListenAndServe` in a goroutine, and blocks on `SIGINT`/`SIGTERM` for graceful shutdown with a 5-second timeout.

[app_server.go:25-71]()

**Startup sequence diagram:**

```mermaid
sequenceDiagram
    participant main as "main.go"
    participant svc as "xiaohongshu.XiaohongshuService"
    participant app as "AppServer (app_server.go)"
    participant mcp as "InitMCPServer (mcp.go)"
    participant routes as "setupRoutes (routes.go)"
    participant http as "net/http.Server"

    main->>svc: "NewXiaohongshuService()"
    svc-->>main: "*XiaohongshuService"
    main->>app: "NewAppServer(svc)"
    app->>mcp: "InitMCPServer(appServer)"
    mcp-->>app: "*mcp.Server"
    app-->>main: "*AppServer"
    main->>app: "appServer.Start(':18060')"
    app->>routes: "setupRoutes(appServer)"
    routes-->>app: "*gin.Engine"
    app->>http: "ListenAndServe(':18060')"
```

Sources: [app_server.go:1-71](), [main.go:1-37]()

---

## Route Configuration

`setupRoutes` in `routes.go` constructs the `gin.Engine` and registers all routes. Gin is started in `ReleaseMode`. The built-in `gin.Logger()` and `gin.Recovery()` are applied first, followed by the two custom middleware functions.

[routes.go:11-57]()

**Route map diagram:**

```mermaid
graph TD
    GIN["gin.Engine (gin.SetMode(gin.ReleaseMode))"]

    GIN -->|"GET"| HEALTH["/health → healthHandler"]
    GIN -->|"Any"| MCP1["/mcp → mcp.NewStreamableHTTPHandler"]
    GIN -->|"Any"| MCP2["/mcp/*path → gin.WrapH(mcpHandler)"]

    GIN --> APIG["/api/v1 group (api := router.Group)"]

    APIG -->|"GET"| R1["/login/status → checkLoginStatusHandler"]
    APIG -->|"GET"| R2["/login/qrcode → getLoginQrcodeHandler"]
    APIG -->|"DELETE"| R3["/login/cookies → deleteCookiesHandler"]
    APIG -->|"POST"| R4["/publish → publishHandler"]
    APIG -->|"POST"| R5["/publish_video → publishVideoHandler"]
    APIG -->|"GET"| R6["/feeds/list → listFeedsHandler"]
    APIG -->|"GET/POST"| R7["/feeds/search → searchFeedsHandler"]
    APIG -->|"POST"| R9["/feeds/detail → getFeedDetailHandler"]
    APIG -->|"POST"| R10["/feeds/comment → postCommentHandler"]
    APIG -->|"POST"| R11["/feeds/comment/reply → replyCommentHandler"]
    APIG -->|"POST"| R12["/user/profile → userProfileHandler"]
    APIG -->|"GET"| R13["/user/me → myProfileHandler"]
```

Sources: [routes.go:1-57]()

The MCP endpoint uses `mcp.NewStreamableHTTPHandler` with `JSONResponse: true`, wrapped via `gin.WrapH`. Both `/mcp` and `/mcp/*path` are accepted to handle all sub-paths the MCP SDK may generate.

[routes.go:27-36]()

---

## Middleware

Two custom middleware functions are registered globally in `routes.go`.

### `corsMiddleware`

Sets permissive CORS headers on every response and short-circuits `OPTIONS` preflight requests with `204 No Content`.

[middleware.go:11-24]()

| Header | Value |
|---|---|
| `Access-Control-Allow-Origin` | `*` |
| `Access-Control-Allow-Methods` | `GET, POST, PUT, DELETE, OPTIONS` |
| `Access-Control-Allow-Headers` | `Content-Type, Authorization` |

### `errorHandlingMiddleware`

Wraps `gin.CustomRecovery` to catch any unhandled panics. On recovery, it logs the error with `logrus` and calls `respondError` with `500 INTERNAL_ERROR`.

[middleware.go:27-34]()

**Middleware chain:**

```mermaid
graph LR
    REQ["Incoming Request"]
    LOG["gin.Logger()"]
    REC["gin.Recovery()"]
    ERR["errorHandlingMiddleware()"]
    CORS["corsMiddleware()"]
    HANDLER["Route Handler (handlers_api.go)"]
    RESP["Response"]

    REQ --> LOG --> REC --> ERR --> CORS --> HANDLER --> RESP
```

Sources: [middleware.go:1-34](), [routes.go:16-22]()

---

## REST API Endpoint Reference

All endpoints under `/api/v1` are methods on `*AppServer` defined in `handlers_api.go`.

| Method | Path | Handler | Request Body / Params | Notes |
|---|---|---|---|---|
| `GET` | `/health` | `healthHandler` | — | Not under `/api/v1` |
| `GET` | `/api/v1/login/status` | `checkLoginStatusHandler` | — | Calls `CheckLoginStatus` |
| `GET` | `/api/v1/login/qrcode` | `getLoginQrcodeHandler` | — | Returns Base64 QR image |
| `DELETE` | `/api/v1/login/cookies` | `deleteCookiesHandler` | — | Resets session via `DeleteCookies` |
| `POST` | `/api/v1/publish` | `publishHandler` | `PublishRequest` | Image post |
| `POST` | `/api/v1/publish_video` | `publishVideoHandler` | `PublishVideoRequest` | Video post |
| `GET` | `/api/v1/feeds/list` | `listFeedsHandler` | — | Homepage feed |
| `GET/POST` | `/api/v1/feeds/search` | `searchFeedsHandler` | `SearchFeedsRequest` | Supports `keyword` and `filters` |
| `POST` | `/api/v1/feeds/detail` | `getFeedDetailHandler` | `FeedDetailRequest` | Supports `CommentLoadConfig` |
| `POST` | `/api/v1/feeds/comment` | `postCommentHandler` | `PostCommentRequest` | |
| `POST` | `/api/v1/feeds/comment/reply` | `replyCommentHandler` | `ReplyCommentRequest` | |
| `POST` | `/api/v1/user/profile` | `userProfileHandler` | `UserProfileRequest` | |
| `GET` | `/api/v1/user/me` | `myProfileHandler` | — | Logged-in user profile |

Sources: [routes.go:39-54](), [handlers_api.go:42-255]()

Note that `/feeds/search` accepts both `GET` (keyword as query parameter) and `POST` (full `SearchFeedsRequest` JSON with filters). This dual method is handled by the same `searchFeedsHandler` function via a `switch` on `c.Request.Method`.

[handlers_api.go:138-173]()

---

## Response Helpers

All handlers use two shared functions in `handlers_api.go` instead of calling `c.JSON` directly. These helpers also emit a structured log line via `logrus`.

### `respondSuccess`

[handlers_api.go:28-39]()

Writes HTTP `200` with the `SuccessResponse` structure:

```json
{
  "success": true,
  "data":    <any>,
  "message": "<optional string>"
}
```

[types.go:15-19]()

### `respondError`

[handlers_api.go:14-25]()

Writes the caller-specified HTTP status code with the `ErrorResponse` structure:

```json
{
  "error":   "<human message>",
  "code":    "<machine code string>",
  "details": "<optional details>"
}
```

[types.go:8-12]()

**Handler pattern diagram:**

```mermaid
flowchart TD
    HANDLER["AppServer Handler Method"]
    BIND["c.ShouldBindJSON(&req)"]
    BIND_ERR["respondError(c, 400, 'INVALID_REQUEST', ...)"]
    SVC["s.xiaohongshuService.Method(ctx, ...)"]
    SVC_ERR["respondError(c, 500, 'FAILED_CODE', ...)"]
    OK["respondSuccess(c, result, message)"]

    HANDLER --> BIND
    BIND -->|"error"| BIND_ERR
    BIND -->|"ok"| SVC
    SVC -->|"error"| SVC_ERR
    SVC -->|"ok"| OK
```

Sources: [handlers_api.go:14-39](), [types.go:7-19]()

---

## Dual-Interface Design

The same `XiaohongshuService` methods are reachable through two distinct protocol interfaces, both served on port `:18060`.

```mermaid
graph TD
    PORT[":18060"]

    PORT -->|"Any /mcp"| MCPH["mcp.StreamableHTTPHandler"]
    PORT -->|"GET|POST /api/v1/*"| GINH["gin.Engine"]

    MCPH --> MCPSRV["*mcp.Server"]
    GINH --> APIHANDLERS["handlers_api.go Methods"]

    MCPSRV --> SVC["xiaohongshu.XiaohongshuService"]
    APIHANDLERS --> SVC
```

This means every capability exposed as an MCP tool (e.g., `publish_image`) is also accessible via a plain HTTP call to the corresponding `/api/v1` route (e.g., `POST /api/v1/publish`), using standard JSON request/response bodies defined in `types.go`.

Sources: [routes.go:27-54](), [app_server.go:17-22](), [handlers_api.go:1-255]()

---

## `AppServer` Code Structure Summary

| File | Responsibility |
|---|---|
| `main.go` | Entry point; parses flags and starts the `AppServer`. |
| `app_server.go` | `AppServer` struct definition and lifecycle management (Start/Stop). |
| `routes.go` | `setupRoutes`: creates `gin.Engine`, mounts middleware, and defines route groups. |
| `middleware.go` | Implements `corsMiddleware` and `errorHandlingMiddleware`. |
| `handlers_api.go` | Implements REST handlers that bridge HTTP requests to `XiaohongshuService`. |
| `types.go` | Defines common HTTP response types (`ErrorResponse`, `SuccessResponse`) and request structs. |

Sources: [main.go:1-37](), [app_server.go:1-71](), [routes.go:1-57](), [middleware.go:1-34](), [handlers_api.go:1-255](), [types.go:1-112]()

---

# Page: Service Layer Design

# Service Layer Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_handlers.go](mcp_handlers.go)
- [service.go](service.go)

</details>



This document covers the design and implementation of the service layer in the `xiaohongshu-mcp` system. The service layer acts as the core business logic orchestrator, abstracting platform-specific operations and coordinating between MCP/HTTP handlers and browser automation components.

## Service Layer Architecture

The service layer is centered around the `XiaohongshuService` struct [service.go:21-22](). It serves as the orchestration layer that manages the lifecycle of the browser, performs input validation, and maps incoming requests to specific platform actions.

### Orchestration and Dependency Graph

The `XiaohongshuService` consumes several internal packages to fulfill its role:
*   `xiaohongshu`: Provides the "Action" classes that implement platform-specific logic [service.go:18]().
*   `browser`: Handles browser instance creation and stealth configuration [service.go:13]().
*   `cookies`: Manages the persistence and retrieval of session cookies [service.go:15]().
*   `pkg/downloader`: Handles remote image processing [service.go:16]().
*   `pkg/xhsutil`: Provides utility functions like title length calculation [service.go:17]().

```mermaid
graph TB
    subgraph "Entry Points"
        MCP["MCP Handlers (mcp_handlers.go)"]
        API["HTTP API (api.go)"]
    end

    subgraph "Orchestration Layer"
        Service["XiaohongshuService (service.go)"]
    end

    subgraph "Action Layer (xiaohongshu/*)"
        LoginAction["LoginAction"]
        PublishAction["PublishImageAction"]
        VideoAction["PublishVideoAction"]
        FeedsAction["FeedsListAction"]
        SearchAction["SearchAction"]
    end

    subgraph "Infrastructure & Utils"
        Browser["browser/rod"]
        Downloader["pkg/downloader"]
        Cookies["cookies"]
        Utils["pkg/xhsutil"]
    end

    MCP --> Service
    API --> Service
    
    Service --> LoginAction
    Service --> PublishAction
    Service --> VideoAction
    Service --> FeedsAction
    Service --> SearchAction
    
    Service --> Browser
    Service --> Downloader
    Service --> Cookies
    Service --> Utils
```
**Sources:** [service.go:1-22](), [mcp_handlers.go:30-35]()

## Browser Lifecycle Management

A key responsibility of the `XiaohongshuService` is managing the `go-rod` browser lifecycle for every request. To ensure resource efficiency and session isolation, the service follows a strict **per-method lifecycle pattern**:

1.  **Initialize**: Call `newBrowser()` to get a browser instance with stealth and proxy settings [service.go:105]().
2.  **Page Creation**: Create a new page context via `b.NewPage()` [service.go:108]().
3.  **Cleanup**: Use `defer` to ensure both the page and the browser are closed, even if a panic or error occurs [service.go:106-109]().

```mermaid
sequenceDiagram
    participant S as XiaohongshuService
    participant B as Browser (rod)
    participant P as Page
    participant A as Action (xiaohongshu/*)

    S->>B: newBrowser()
    Note right of B: Loads cookies.json
    S->>B: NewPage()
    B-->>P: page instance
    S->>A: NewXXXAction(page)
    S->>A: Execute(ctx, req)
    A->>P: Perform Automation
    P-->>A: Result
    A-->>S: Data/Error
    Note over S,P: defer page.Close()
    Note over S,B: defer b.Close()
```
**Sources:** [service.go:105-111](), [service.go:249-253]()

## Input Validation and Pre-processing

Before delegating to the platform actions, the service layer performs critical business-rule validation and data transformation.

### Title Length Validation
Xiaohongshu limits titles to 20 characters. The service uses `xhsutil.CalcTitleLength` to enforce this before launching the browser [service.go:176-179]().

### Schedule Time Validation
For scheduled posts, the service validates that the `ScheduleAt` (ISO8601) time falls within the platform's allowed window:
*   **Minimum**: At least 1 hour in the future [service.go:197-203]().
*   **Maximum**: No more than 14 days in the future [service.go:198-207]().

### Image Processing
The service abstracts the difference between local file paths and remote URLs. It uses an `ImageProcessor` to download remote assets to a temporary local cache before publishing [service.go:241-245]().

**Sources:** [service.go:175-211](), [service.go:241-245]()

## Mapping to Platform Actions

Each public method in `XiaohongshuService` maps to exactly one constructor in the `xiaohongshu` package. This ensures that the service layer remains an orchestrator while the `xiaohongshu` package handles the "how-to" of browser automation.

| Service Method | Internal Action Constructor | File Pointer |
| :--- | :--- | :--- |
| `CheckLoginStatus` | `xiaohongshu.NewLogin(page)` | [service.go:111]() |
| `GetLoginQrcode` | `xiaohongshu.NewLogin(page)` | [service.go:136]() |
| `PublishContent` | `xiaohongshu.NewPublishImageAction(page)` | [service.go:254]() |
| `PublishVideo` | `xiaohongshu.NewPublishVideoAction(page)` | [service.go:297]() |
| `ListFeeds` | `xiaohongshu.NewFeedsListAction(page)` | [service.go:322]() |
| `SearchFeeds` | `xiaohongshu.NewSearchAction(page)` | [service.go:348]() |
| `GetFeedDetail` | `xiaohongshu.NewFeedDetailAction(page)` | [service.go:374]() |
| `PostCommentToFeed` | `xiaohongshu.NewCommentFeedAction(page)` | [service.go:429]() |

**Sources:** [service.go:111-429]()

## Data Flow: MCP to Service

The `AppServer` handlers in `mcp_handlers.go` act as the bridge between the MCP protocol's generic `map[string]interface{}` arguments and the service layer's typed request structs.

```mermaid
graph LR
    subgraph "Natural Language / MCP Space"
        Args["map[string]interface{}<br/>(title, content, images)"]
    end

    subgraph "Code Entity Space"
        Handler["handlePublishContent<br/>(mcp_handlers.go)"]
        ReqStruct["PublishRequest struct<br/>(service.go)"]
        ServiceMethod["PublishContent()<br/>(service.go)"]
    end

    Args --> Handler
    Handler --> ReqStruct
    ReqStruct --> ServiceMethod
```

For example, `handlePublishContent` extracts raw fields from the MCP `args` map, converts them into a `PublishRequest` pointer, and then invokes `s.xiaohongshuService.PublishContent(ctx, req)` [mcp_handlers.go:124-177]().

**Sources:** [mcp_handlers.go:124-177](), [service.go:29-39]()

---

# Page: Data Types Reference

# Data Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [types.go](types.go)
- [xiaohongshu/feeds.go](xiaohongshu/feeds.go)
- [xiaohongshu/feeds_test.go](xiaohongshu/feeds_test.go)
- [xiaohongshu/types.go](xiaohongshu/types.go)

</details>



This page catalogues every shared data structure in the codebase, covering:

- **HTTP API types** — request/response structs used by the Gin REST layer [types.go:1-112]().
- **MCP conversion types** — internal wrappers over the MCP SDK result format [types.go:21-35]().
- **Platform data models** — structs populated by browser automation [xiaohongshu/types.go:1-171]().

For how these types flow through request handlers, see **3.1 MCP Protocol Implementation** and **3.2 HTTP API and Server Architecture**. For how the platform actions produce these models, see **4.2 Feed Management and Retrieval** and **4.4 User Engagement Actions**.

---

## Type Locations Overview

**Type hierarchy by file:**

```mermaid
graph TD
    subgraph "types.go"
        ERR["ErrorResponse"]
        SUC["SuccessResponse"]
        MCPRES["MCPToolResult"]
        MCPCONT["MCPContent"]
        FDR["FeedDetailRequest"]
        FDRSP["FeedDetailResponse"]
        SFR["SearchFeedsRequest"]
        PCQ["PostCommentRequest"]
        PCRS["PostCommentResponse"]
        RCQ["ReplyCommentRequest"]
        RCRS["ReplyCommentResponse"]
        UPR["UserProfileRequest"]
        ACT["ActionResult"]
        CLC["CommentLoadConfig"]
    end

    subgraph "xiaohongshu/types.go"
        FEEDRSP["FeedResponse"]
        FEEDDATA["FeedData"]
        FEEDSVAL["FeedsValue"]
        FEED["Feed"]
        NC["NoteCard"]
        USR["User"]
        II["InteractInfo"]
        COV["Cover"]
        IMGINFO["ImageInfo"]
        VID["Video"]
        VIDCAP["VideoCapability"]
        FDDETAIL["FeedDetailResponse"]
        FDDET["FeedDetail"]
        DIMGINFO["DetailImageInfo"]
        CMTLIST["CommentList"]
        CMT["Comment"]
        UPRSP["UserProfileResponse"]
        UPDATA["UserPageData"]
        UBINFO["UserBasicInfo"]
        UINT["UserInteractions"]
    end
```

Sources: [types.go:1-112](), [xiaohongshu/types.go:1-171]()

---

## HTTP API Types

All types in this section are declared in `types.go` and are shared between the MCP handler layer and the REST API handler layer.

### Response Envelope Types

| Struct | JSON Field | Type | Notes |
|---|---|---|---|
| `ErrorResponse` | `error` | `string` | Human-readable error message [types.go:9]() |
| | `code` | `string` | Machine-readable error code [types.go:10]() |
| | `details` | `any` | Optional extra context [types.go:11]() |
| `SuccessResponse` | `success` | `bool` | Always `true` on success paths [types.go:16]() |
| | `data` | `any` | Payload; type varies by endpoint [types.go:17]() |
| | `message` | `string` | Optional human-readable message [types.go:18]() |

Sources: [types.go:7-19]()

### Feed Request/Response Types

**`FeedDetailRequest`** — used by the `get_feed_detail` tool and `POST /api/v1/feeds/:id/detail`.

| Field | JSON Key | Required | Type | Notes |
|---|---|---|---|---|
| `FeedID` | `feed_id` | yes | `string` | ID of the target feed [types.go:51]() |
| `XsecToken` | `xsec_token` | yes | `string` | Anti-CSRF token [types.go:52]() |
| `LoadAllComments` | `load_all_comments` | no | `bool` | Trigger scroll-to-load [types.go:53]() |
| `CommentConfig` | `comment_config` | no | `*CommentLoadConfig` | Fine-grained options [types.go:54]() |

**`FeedDetailResponse`** — wraps the feed ID alongside its detail payload [types.go:63-66]().

| Field | JSON Key | Type |
|---|---|---|
| `FeedID` | `feed_id` | `string` |
| `Data` | `data` | `any` |

**`SearchFeedsRequest`** — used by `search_feeds` and `POST /api/v1/feeds/search`.

| Field | JSON Key | Required | Type |
|---|---|---|---|
| `Keyword` | `keyword` | yes | `string` [types.go:58]() |
| `Filters` | `filters` | no | `xiaohongshu.FilterOption` [types.go:59]() |

Sources: [types.go:49-66]()

### Comment Request/Response Types

**`PostCommentRequest`** and **`PostCommentResponse`**:

| Struct | Field | JSON Key | Required | Notes |
|---|---|---|---|---|
| `PostCommentRequest` | `FeedID` | `feed_id` | yes | [types.go:70]() |
| | `XsecToken` | `xsec_token` | yes | [types.go:71]() |
| | `Content` | `content` | yes | The comment text [types.go:72]() |
| `PostCommentResponse` | `FeedID` | `feed_id` | — | Echoed back [types.go:77]() |
| | `Success` | `success` | — | [types.go:78]() |

**`ReplyCommentRequest`** and **`ReplyCommentResponse`**:

| Struct | Field | JSON Key | Required | Notes |
|---|---|---|---|---|
| `ReplyCommentRequest` | `CommentID` | `comment_id` | partial | Required if `UserID` is empty [types.go:86]() |
| | `UserID` | `user_id` | partial | Required if `CommentID` is empty [types.go:87]() |
| `ReplyCommentResponse` | `TargetCommentID`| `target_comment_id` | — | Omitted if empty [types.go:94]() |

Sources: [types.go:68-98]()

---

## MCP Internal Types

These types wrap the MCP SDK's tool result format for internal use by the handler layer.

**`MCPToolResult`**

| Field | JSON Key | Type | Notes |
|---|---|---|---|
| `Content` | `content` | `[]MCPContent` | One or more content blocks [types.go:25]() |
| `IsError` | `isError` | `bool` | Omitted from JSON if false [types.go:26]() |

**`MCPContent`**

| Field | JSON Key | Type | Notes |
|---|---|---|---|
| `Type` | `type` | `string` | e.g. `"text"`, `"image"` [types.go:31]() |
| `Text` | `text` | `string` | Used when `Type` is `"text"` [types.go:32]() |
| `MimeType` | `mimeType` | `string` | Used for binary content [types.go:33]() |
| `Data` | `data` | `string` | Base64 data for binary [types.go:34]() |

Sources: [types.go:21-35]()

---

## Platform Data Models (`xiaohongshu/types.go`)

These structs represent data extracted from the Xiaohongshu platform pages via JavaScript evaluation of `window.__INITIAL_STATE__` [xiaohongshu/feeds.go:32-43]().

### Feed List Data Hierarchy

The nesting mirrors the shape of the platform's internal state as read by `FeedsListAction.GetFeedsList()` [xiaohongshu/feeds.go:27-55]().

**Feed list nesting diagram:**

```mermaid
graph TD
    FDRSP["FeedResponse\n(xiaohongshu/types.go)"]
    FDDATA["FeedData\n.feed"]
    FDSVAL["FeedsValue\n.feeds"]
    FEEDARR["[]Feed\n._value"]
    FEED["Feed\n.id .xsecToken .modelType .index"]
    NC["NoteCard\n.noteCard"]
    USR["User\n.user"]
    II["InteractInfo\n.interactInfo"]
    COV["Cover\n.cover"]
    VID["Video (optional)\n.video"]
    VIDCAP["VideoCapability\n.capa"]
    IMGINFO["[]ImageInfo\n.infoList"]

    FDRSP --> FDDATA
    FDDATA --> FDSVAL
    FDSVAL --> FEEDARR
    FEEDARR --> FEED
    FEED --> NC
    NC --> USR
    NC --> II
    NC --> COV
    NC --> VID
    VID --> VIDCAP
    COV --> IMGINFO
```

Sources: [xiaohongshu/types.go:1-84](), [xiaohongshu/feeds.go:32-43]()

### `Feed`

| Field | JSON Key | Type | Notes |
|---|---|---|---|
| `XsecToken` | `xsecToken` | `string` | Required for engagement operations [xiaohongshu/types.go:22]() |
| `ID` | `id` | `string` | Feed identifier [xiaohongshu/types.go:23]() |
| `ModelType` | `modelType` | `string` | Feed type discriminator [xiaohongshu/types.go:24]() |
| `NoteCard` | `noteCard` | `NoteCard` | Content metadata [xiaohongshu/types.go:25]() |

### `NoteCard`

| Field | JSON Key | Type | Notes |
|---|---|---|---|
| `Type` | `type` | `string` | `"normal"` or `"video"` [xiaohongshu/types.go:31]() |
| `DisplayTitle` | `displayTitle` | `string` | Post title [xiaohongshu/types.go:32]() |
| `User` | `user` | `User` | Author info [xiaohongshu/types.go:33]() |
| `InteractInfo` | `interactInfo` | `InteractInfo` | Engagement counts [xiaohongshu/types.go:34]() |
| `Video` | `video` | `*Video` | Present only for video types [xiaohongshu/types.go:36]() |

### `User`

| Field | JSON Key | Type | Notes |
|---|---|---|---|
| `UserID` | `userId` | `string` | [xiaohongshu/types.go:41]() |
| `Nickname` | `nickname` | `string` | [xiaohongshu/types.go:42]() |
| `NickName` | `nickName` | `string` | Alternate casing found in API [xiaohongshu/types.go:43]() |

### `InteractInfo`

| Field | JSON Key | Type | Notes |
|---|---|---|---|
| `Liked` | `liked` | `bool` | Current user state [xiaohongshu/types.go:49]() |
| `LikedCount` | `likedCount` | `string` | String format [xiaohongshu/types.go:50]() |
| `CommentCount` | `commentCount` | `string` | [xiaohongshu/types.go:53]() |
| `Collected` | `collected` | `bool` | [xiaohongshu/types.go:56]() |

Sources: [xiaohongshu/types.go:20-84]()

---

### Feed Detail Data Hierarchy

Used by `FeedDetailAction`. Represents a fully loaded note page including comments [xiaohongshu/types.go:89-92]().

**Feed detail nesting diagram:**

```mermaid
graph TD
    FDRSP2["FeedDetailResponse\n(xiaohongshu/types.go)"]
    FDDET["FeedDetail\n.note"]
    CMTLIST["CommentList\n.comments"]
    CMT["[]Comment\n.list"]
    SUBCMT["[]Comment\n.subComments (recursive)"]
    DIIMG["[]DetailImageInfo\n.imageList"]

    FDRSP2 --> FDDET
    FDRSP2 --> CMTLIST
    CMTLIST --> CMT
    CMT --> SUBCMT
    FDDET --> DIIMG
```

Sources: [xiaohongshu/types.go:86-137]()

### `Comment`

| Field | JSON Key | Type | Notes |
|---|---|---|---|
| `ID` | `id` | `string` | [xiaohongshu/types.go:126]() |
| `Content` | `content` | `string` | [xiaohongshu/types.go:128]() |
| `SubComments` | `subComments` | `[]Comment` | Recursive structure [xiaohongshu/types.go:135]() |

Sources: [xiaohongshu/types.go:125-137]()

---

## The `XsecToken` Pattern

`XsecToken` (JSON key: `xsec_token` in requests, `xsecToken` in data models) is a mandatory field for stateful operations.

| Location | Usage |
|---|---|
| `Feed` | Source of truth from list/search [xiaohongshu/types.go:22]() |
| `FeedDetailRequest` | Required for detail lookup [types.go:52]() |
| `PostCommentRequest` | Required for commenting [types.go:71]() |
| `UserProfileRequest` | Required for profile access [types.go:103]() |

The token is extracted by the `FeedsListAction.GetFeedsList()` function from the browser's global state [xiaohongshu/feeds.go:32-43](). It must be passed back by the client to authorize interactions.

```mermaid
sequenceDiagram
    participant "FeedsListAction" as LIST
    participant "window.__INITIAL_STATE__" as STATE
    participant "Feed.XsecToken" as TOKEN
    participant "InteractAction" as ACTION

    LIST->>STATE: "evaluates JavaScript"
    STATE->>LIST: "returns JSON string"
    LIST->>TOKEN: "unmarshals into Feed struct"
    TOKEN->>ACTION: "caller provides token to tools"
```

Sources: [xiaohongshu/feeds.go:32-55](), [xiaohongshu/types.go:21-27](), [types.go:49-104]()

---

# Page: Xiaohongshu Platform Operations

# Xiaohongshu Platform Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API.md](docs/API.md)
- [xiaohongshu/comment_feed.go](xiaohongshu/comment_feed.go)
- [xiaohongshu/feed_detail.go](xiaohongshu/feed_detail.go)
- [xiaohongshu/publish.go](xiaohongshu/publish.go)
- [xiaohongshu/publish_video.go](xiaohongshu/publish_video.go)

</details>



This section documents all operations that interact with the Xiaohongshu platform. Platform operations live in the `xiaohongshu/` package as typed `*Action` structs, each constructed with a `rod.Page` and exposing one or more methods. The `XiaohongshuService` in `service.go` orchestrates these actions by creating a browser, injecting cookies, and calling the appropriate action constructor.

Child pages cover each functional area in detail:

- [Content Publishing](#4.1) — `PublishAction` for image and video posts. Covers `NewPublishImageAction` and `NewPublishVideoAction` constructors.
- [Feed Management and Retrieval](#4.2) — `FeedsListAction` and `FeedDetailAction`. Includes the complex `commentLoader` subsystem for deep comment extraction.
- [Search Functionality](#4.3) — `SearchAction` and the `FilterOption` struct for faceted search.
- [User Engagement Actions](#4.4) — `LikeAction`, `FavoriteAction`, `CommentFeedAction`, and `UserProfileAction`.

## Action Layer Overview

All platform operations in the `xiaohongshu/` package follow a constructor pattern: a `New*Action(page *rod.Page)` function returns an action struct, and the struct's method performs the operation. Each action is invoked once and discarded — there is no shared state between calls.

**Action types mapped to files and MCP tools:**

| Action Type | File | MCP Tool(s) | Returns |
|---|---|---|---|
| `LoginAction` | `xiaohongshu/login.go` | `check_login_status`, `get_login_qrcode` | login status, QR image |
| `PublishAction` | `xiaohongshu/publish.go` | `publish_content`, `publish_with_video` | publish result |
| `FeedsListAction` | `xiaohongshu/feeds.go` | `list_feeds` | `[]Feed` |
| `SearchAction` | `xiaohongshu/search.go` | `search_feeds` | `[]Feed` |
| `FeedDetailAction` | `xiaohongshu/feed_detail.go` | `get_feed_detail` | `FeedDetailResponse` |
| `CommentFeedAction` | `xiaohongshu/comment_feed.go` | `post_comment_to_feed`, `reply_comment_in_feed` | success/error |
| `LikeAction` | `xiaohongshu/like.go` | `like_feed` | success/error |
| `FavoriteAction` | `xiaohongshu/favorite.go` | `favorite_feed` | success/error |
| `UserProfileAction` | `xiaohongshu/user_profile.go` | `user_profile` | `UserProfileResponse` |

**Action layer architecture — constructors and method grouping:**

```mermaid
graph LR
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["LoginAction\n(login.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["PublishAction\n(publish.go/publish_video.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["FeedsListAction\n(feeds.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["SearchAction\n(search.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["FeedDetailAction\n(feed_detail.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["CommentFeedAction\n(comment_feed.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["LikeAction\n(like.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["FavoriteAction\n(favorite.go)"]
    ["rod.Page\n(browser context)"] -- "Constructs" --> ["UserProfileAction\n(user_profile.go)"]

    subgraph "Publishing Methods"
        ["PublishAction\n(publish.go/publish_video.go)"] --> ["Publish(PublishImageContent)"]
        ["PublishAction\n(publish.go/publish_video.go)"] --> ["PublishVideo(PublishVideoContent)"]
    end

    subgraph "Engagement Methods"
        ["CommentFeedAction\n(comment_feed.go)"] --> ["PostComment()"]
        ["CommentFeedAction\n(comment_feed.go)"] --> ["ReplyToComment()"]
    end
```

Sources: [xiaohongshu/publish.go:30-38](), [xiaohongshu/publish_video.go:28-53](), [xiaohongshu/feed_detail.go:65-71](), [xiaohongshu/comment_feed.go:14-21](), [xiaohongshu/feeds.go:1-20](), [xiaohongshu/search.go:1-20]()

## Data Model Overview

All platform data models are defined in `xiaohongshu/types.go`. They reflect the shape of data embedded in Xiaohongshu's `window.__INITIAL_STATE__` object and returned to callers via `XiaohongshuService`.

### Core Structs in `xiaohongshu/types.go`

| Struct | Purpose | Key Fields |
|---|---|---|
| `Feed` | Single content item from list or search | `ID`, `XsecToken`, `NoteCard` |
| `NoteCard` | Metadata attached to a `Feed` | `DisplayTitle`, `User`, `InteractInfo`, `Cover`, `Video` |
| `User` | Author info embedded in `NoteCard` | `UserID`, `Nickname`, `Avatar` |
| `InteractInfo` | Engagement counters | `LikedCount`, `CommentCount`, `SharedCount`, `CollectedCount` |
| `FeedDetailResponse` | Top-level detail response | `FeedDetail`, `CommentList` |
| `Comment` | Single comment or reply | `ID`, `UserInfo`, `Content`, `SubComments` |
| `UserProfileResponse` | User profile result | `UserBasicInfo`, `UserInteractions`, `Feeds []Feed` |

**Data model hierarchy — structs and nesting:**

```mermaid
graph TD
    subgraph "Feed Retrieval Path"
        ["FeedResponse"] --> ["FeedData"]
        ["FeedData"] --> ["Feed"]
        ["Feed"] --> ["NoteCard"]
        ["NoteCard"] --> ["User"]
        ["NoteCard"] --> ["InteractInfo"]
        ["NoteCard"] --> ["Cover"]
        ["NoteCard"] --> ["Video (optional)"]
    end

    subgraph "Detail & Comment Path"
        ["FeedDetailResponse"] --> ["FeedDetail"]
        ["FeedDetailResponse"] --> ["CommentList"]
        ["CommentList"] --> ["Comment"]
        ["Comment"] --> ["SubComments []Comment"]
    end
```

Sources: [xiaohongshu/types.go:1-171]()

## Common Implementation Patterns

All actions in `xiaohongshu/` use two primary techniques to extract data from or interact with the platform.

### `window.__INITIAL_STATE__` Extraction

Read-oriented actions (`FeedDetailAction`, `UserProfileAction`, `FeedsListAction`) navigate to a page and then call `page.MustEval()` to read `window.__INITIAL_STATE__`, which Xiaohongshu pre-populates with structured JSON for the current page. The extracted JSON string is then unmarshalled into the typed structs defined in `xiaohongshu/types.go`.

```mermaid
sequenceDiagram
    participant SVC as "XiaohongshuService"
    participant ACT as "*Action (xiaohongshu/)"
    participant PAGE as "rod.Page"
    participant XHS as "xiaohongshu.com"

    SVC->>ACT: "NewXxxAction(page)"
    ACT->>PAGE: "page.MustNavigate(url)"
    PAGE->>XHS: "HTTP request"
    XHS-->>PAGE: "HTML with window.__INITIAL_STATE__"
    ACT->>PAGE: "page.MustEval(JSON.stringify(__INITIAL_STATE__))"
    PAGE-->>ACT: "JSON string"
    ACT->>ACT: "json.Unmarshal() into typed struct"
    ACT-->>SVC: "typed response"
```

Sources: [xiaohongshu/feed_detail.go:79-117](), [xiaohongshu/user_profile.go:29-42]()

### DOM Interaction and Automation

Write-oriented actions (`PublishAction`, `CommentFeedAction`) navigate to the appropriate page and use `rod.Page` element selectors to click buttons and fill form fields. These use CSS selectors targeting Xiaohongshu's frontend components and call methods like `Click()`, `Input()`, and `WaitDOMStable()`.

The `commentLoader` in `feed_detail.go` implements an advanced DOM automation pattern for "infinite scroll" data extraction:
- **Stagnation Detection**: Monitors if the comment count stops increasing after scrolls [xiaohongshu/feed_detail.go:245-260]().
- **Human-like Delay**: Uses `sleepRandom` with configurable ranges (e.g., `humanDelayRange`) to avoid bot detection [xiaohongshu/feed_detail.go:38-45]().
- **Interactive Loading**: Programmatically clicks "Show More" buttons using `clickShowMoreButtonsSmart` [xiaohongshu/feed_detail.go:224-243]().

Sources: [xiaohongshu/publish.go:71-95](), [xiaohongshu/comment_feed.go:24-80](), [xiaohongshu/feed_detail.go:152-191]()

## Platform Integration Architecture

The platform operations integrate with Xiaohongshu through multiple URL endpoints, each serving different functional purposes. The operations maintain security through `xsec_token` parameters and source identifiers.

### URL Construction and Security

| Operation | URL Pattern | Security Parameters | Data Source |
|-----------|-------------|-------------------|-------------|
| Feed Detail | `xiaohongshu.com/explore/{id}` | `xsec_token`, `xsec_source=pc_feed` | `noteDetailMap` |
| User Profile | `xiaohongshu.com/user/profile/{id}` | `xsec_token`, `xsec_source=pc_note` | `userPageData` |
| Content Publishing | `creator.xiaohongshu.com/publish/...` | Session cookies | Form submission |
| Feed Listing | `xiaohongshu.com` | Session cookies | `feeds._value` |

The security model relies on:
- **xsec_token**: Per-request security tokens extracted from previous responses (e.g., from `list_feeds` or `search_feeds`).
- **Session Cookies**: Persistent authentication maintained across browser sessions, loaded from `cookies.json`.

Sources: [xiaohongshu/publish.go:34-36](), [xiaohongshu/feed_detail.go:81-83](), [xiaohongshu/comment_feed.go:28-29](), [docs/API.md:318-321]()

---

# Page: Content Publishing

# Content Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/check_login.mp4](assets/check_login.mp4)
- [assets/inspect_mcp.png](assets/inspect_mcp.png)
- [assets/inspect_mcp_publish.mp4](assets/inspect_mcp_publish.mp4)
- [assets/run_inspect.png](assets/run_inspect.png)
- [configs/image.go](configs/image.go)
- [docs/API.md](docs/API.md)
- [pkg/downloader/images.go](pkg/downloader/images.go)
- [pkg/downloader/images_test.go](pkg/downloader/images_test.go)
- [pkg/downloader/processor.go](pkg/downloader/processor.go)
- [xiaohongshu/publish.go](xiaohongshu/publish.go)
- [xiaohongshu/publish_video.go](xiaohongshu/publish_video.go)

</details>



This document details the image and video publishing pipelines within the `xiaohongshu-mcp` system. These pipelines automate the interaction with the Xiaohongshu Creator Center (`creator.xiaohongshu.com`) using browser automation via the `go-rod/rod` library.

## Publishing Architecture Overview

The system uses a unified `PublishAction` struct to manage the browser page state, while providing specialized constructors and methods for image and video content.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Image["'Publish an image post about travel'"]
        NL_Video["'Post this MP4 video file'"]
    end

    subgraph "Code Entity Space: xiaohongshu package"
        NewImg["NewPublishImageAction(page)"]
        NewVid["NewPublishVideoAction(page)"]
        
        subgraph "Data Models"
            ImgStruct["PublishImageContent"]
            VidStruct["PublishVideoContent"]
        end

        subgraph "Execution Flow"
            PA["PublishAction struct"]
            ImgMethod["PA.Publish(ctx, content)"]
            VidMethod["PA.PublishVideo(ctx, content)"]
        end
    end

    NL_Image --> NewImg
    NL_Video --> NewVid
    NewImg --> PA
    NewVid --> PA
    ImgStruct --> ImgMethod
    VidStruct --> VidMethod
    PA --> ImgMethod
    PA --> VidMethod
```

Sources: [xiaohongshu/publish.go:18-69](), [xiaohongshu/publish_video.go:16-53]()

## Content Data Structures

### `PublishImageContent`
Used for multi-image or single-image posts (Notes).
*   **`Title`**: The note title.
*   **`Content`**: The main body text.
*   **`Tags`**: String slice of topics. Max 10 are processed; extras are truncated [xiaohongshu/publish.go:83-86]().
*   **`ImagePaths`**: Slice of local file paths. Must not be empty [xiaohongshu/publish.go:72-74]().
*   **`ScheduleTime`**: `*time.Time`. If `nil`, publishes immediately [xiaohongshu/publish.go:24]().
*   **`IsOriginal`**: Boolean to trigger original content declaration [xiaohongshu/publish.go:25]().
*   **`Visibility`**: Options include `"公开可见"`, `"仅自己可见"`, `"仅互关好友可见"` [xiaohongshu/publish.go:26]().

### `PublishVideoContent`
Used for video posts.
*   **`VideoPath`**: A single local path to a video file [xiaohongshu/publish_video.go:21]().
*   **`Products`**: Keywords for binding items to the post [xiaohongshu/publish_video.go:24]().
*   *Note: Does not support the `IsOriginal` flag in the current implementation.*

Sources: [xiaohongshu/publish.go:18-28](), [xiaohongshu/publish_video.go:16-25]()

## Image Handling and Path Resolution

While the high-level API supports HTTP URLs for images, the core `PublishAction` requires local paths. The system employs an `ImageProcessor` and `ImageDownloader` to bridge this gap.

### The `ImageDownloader`
Remote images are downloaded to a temporary directory (`os.TempDir()/xiaohongshu_images`) [configs/image.go:12-14]().
*   **Anti-Hotlink Support**: The downloader sets a standard browser `User-Agent` and a `Referer` based on the image's origin domain to bypass basic hotlink protections [pkg/downloader/images.go:53-60]().
*   **Unique Naming**: Files are named using a SHA256 hash of the URL combined with a timestamp to prevent collisions [pkg/downloader/images.go:145-157]().
*   **Type Validation**: Uses the `filetype` library to verify the downloaded buffer is actually an image before saving [pkg/downloader/images.go:79-87]().

```mermaid
graph TD
    Input["Input: images []string"]
    Proc["ImageProcessor.ProcessImages"]
    Check{"Is URL?"}
    Download["ImageDownloader.DownloadImage"]
    Local["Local Path"]
    Result["[]string (Local Paths Only)"]

    Input --> Proc
    Proc --> Check
    Check -- Yes --> Download
    Check -- No --> Local
    Download --> Result
    Local --> Result
```

Sources: [pkg/downloader/images.go:41-104](), [pkg/downloader/processor.go:26-49]()

## Publishing Pipelines

### 1. Upload-then-Metadata Flow
Both pipelines follow a "File First" strategy: files are uploaded to the platform's servers before the title, content, or settings are filled.

*   **Image Pipeline**: Uses `uploadImages` which iterates through paths, sets files on the hidden `input[type="file"]`, and waits for the preview element `.img-preview-area .pr` to appear [xiaohongshu/publish.go:204-240]().
*   **Video Pipeline**: Uses `uploadVideo`. Because video processing (transcoding/auditing) takes time, the system waits up to 10 minutes for the publish button to become clickable (`.publish-page-publish-btn button.bg-red`) [xiaohongshu/publish_video.go:74-132]().

### 2. Form Completion and Submission
Once files are "ready" (uploaded/processed), the `submitPublish` (images) or `submitPublishVideo` (video) functions execute:
1.  **Title/Content**: Filled via standard `Input()` methods.
2.  **Tags**: Handled by `inputTags`, which types the `#` character and waits for the topic suggestion container `#creator-editor-topic-container` before clicking the result [xiaohongshu/publish.go:291-347]().
3.  **Settings**: Optional parameters like `ScheduleTime` and `Visibility` are set by interacting with dropdowns and date pickers [xiaohongshu/publish.go:595-690]().
4.  **Final Click**: The red "Publish" button is clicked [xiaohongshu/publish_video.go:188-190]().

## Key Implementation Details

| Feature | Implementation Detail |
| :--- | :--- |
| **Local vs Remote** | Local is recommended to avoid download overhead. Remote URLs are processed via `ImageProcessor` [pkg/downloader/processor.go:31-37](). |
| **Video Wait Step** | Uses `waitForPublishButtonClickable` with a 10-minute timeout to allow for server-side processing [xiaohongshu/publish_video.go:104-105](). |
| **Original Declaration** | Specifically for images; involves a complex JS-based interaction to click the "Original" checkbox and confirm the modal [xiaohongshu/publish.go:692-720](). |
| **Visibility** | Maps string values to specific UI elements in the `d-select` dropdown [xiaohongshu/publish.go:603-625](). |
| **Scheduling** | Toggles the `.d-switch` and inputs a formatted string `2006-01-02 15:04` into the date picker [xiaohongshu/publish.go:641-665](). |

Sources: [xiaohongshu/publish.go:595-837](), [xiaohongshu/publish_video.go:104-132](), [pkg/downloader/processor.go:9-49]()

---

# Page: Feed Management and Retrieval

# Feed Management and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xiaohongshu/comment_feed.go](xiaohongshu/comment_feed.go)
- [xiaohongshu/feed_detail.go](xiaohongshu/feed_detail.go)
- [xiaohongshu/feeds.go](xiaohongshu/feeds.go)
- [xiaohongshu/feeds_test.go](xiaohongshu/feeds_test.go)
- [xiaohongshu/types.go](xiaohongshu/types.go)

</details>



This page covers how `xiaohongshu-mcp` retrieves feed lists and feed details from the Xiaohongshu platform. The action types in scope are:

- `FeedsListAction` — fetches the homepage feed list by reading `window.__INITIAL_STATE__` after navigating to the homepage.
- `FeedDetailAction` — navigates to a specific feed page, verifies accessibility, and optionally loads all comments.
- `commentLoader` — the internal subsystem inside `FeedDetailAction` that scrolls through comments with human-like timing and stagnation detection.

For content publishing see page 4.1. For search see page 4.3. For engagement actions (like, favorite, comment posting) and user profiles see page 4.4.

## Action Type Overview

**Action types, entry points, and files**

```mermaid
graph TD
    SVC["XiaohongshuService\nservice.go"]

    subgraph "feeds.go"
        FLA["FeedsListAction"]
        GFL["GetFeedsList()"]
        NFLA["NewFeedsListAction(page)"]
    end

    subgraph "feed_detail.go"
        FDA["FeedDetailAction"]
        GFDWC["GetFeedDetailWithConfig()"]
        CL["commentLoader"]
        CPA["checkPageAccessible()"]
        EFD["extractFeedDetail()"]
    end

    SVC -->|"ListFeeds()"| NFLA
    NFLA --> FLA
    FLA --> GFL

    SVC -->|"GetFeedDetailWithConfig()"| FDA
    FDA --> GFDWC
    GFDWC --> CPA
    GFDWC -->|"loadAllComments=true"| CL
    GFDWC --> EFD
```

Sources: [xiaohongshu/feeds.go:12-24](), [xiaohongshu/feed_detail.go:65-118](), [service.go:342-418]()

## FeedsListAction

`FeedsListAction` retrieves the feed list from the Xiaohongshu homepage by reading `window.__INITIAL_STATE__` after navigation.

### Constructor

`NewFeedsListAction` [xiaohongshu/feeds.go:17-24]() performs navigation **inside the constructor**:

1. Sets a 60-second timeout on the page.
2. Navigates to `https://www.xiaohongshu.com`.
3. Calls `MustWaitDOMStable()`.
4. Returns the action with the ready page stored.

### GetFeedsList

`GetFeedsList` [xiaohongshu/feeds.go:27-55]():

1. Sleeps 1 second to allow JavaScript initialization.
2. Evaluates `window.__INITIAL_STATE__.feed.feeds`, checking both `.value` and `._value` property names via a JS function injected into the page [xiaohongshu/feeds.go:32-43]().
3. Deserializes the JSON array into `[]Feed` [xiaohongshu/feeds.go:49-54]().
4. Returns `errors.ErrNoFeeds` if the result string is empty.

Sources: [xiaohongshu/feeds.go:12-55]()

## FeedDetailAction

`FeedDetailAction` retrieves full details for a single feed, with optional loading of all comments.

### GetFeedDetailWithConfig

`GetFeedDetailWithConfig` [xiaohongshu/feed_detail.go:79-118]() is the primary method. It uses `retry.Do` for navigation to ensure the page loads correctly under network instability [xiaohongshu/feed_detail.go:88-100]().

**GetFeedDetailWithConfig execution flow**

```mermaid
flowchart TD
    A["GetFeedDetailWithConfig(ctx, feedID, xsecToken, loadAllComments, config)"]
    B["Set 10-minute page timeout"]
    C["makeFeedDetailURL(feedID, xsecToken)"]
    D["retry.Do: Navigate + WaitDOMStable\n3 attempts, 500ms base delay"]
    E["sleepRandom(1000, 1000)"]
    F["checkPageAccessible(page)"]
    G{"loadAllComments?"}
    H["loadAllCommentsWithConfig(page, config)"]
    I["extractFeedDetail(page, feedID)"]
    J["Return *FeedDetailResponse"]

    A --> B --> C --> D --> E --> F --> G
    G -->|"yes"| H --> I
    G -->|"no"| I
    I --> J
```

### URL Construction

`makeFeedDetailURL` [xiaohongshu/feed_detail.go:865-867]() produces:
`https://www.xiaohongshu.com/explore/{feedID}?xsec_token={xsecToken}&xsec_source=pc_feed`

### Data Extraction

`extractFeedDetail` [xiaohongshu/feed_detail.go:806-863]() reads the page state. It specifically looks for the `noteDetailMap` within `window.__INITIAL_STATE__` using the provided `feedID` as a key [xiaohongshu/feed_detail.go:815-827]().

Sources: [xiaohongshu/feed_detail.go:65-118](), [xiaohongshu/feed_detail.go:806-867]()

## Comment Loading Subsystem

When `loadAllComments` is `true`, `GetFeedDetailWithConfig` calls `loadAllCommentsWithConfig`, which instantiates a `commentLoader` [xiaohongshu/feed_detail.go:141-150]().

### CommentLoadConfig

`CommentLoadConfig` [xiaohongshu/feed_detail.go:49-54]() controls the loader behavior:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `ClickMoreReplies` | `bool` | `false` | Whether to click "expand replies" buttons |
| `MaxRepliesThreshold` | `int` | `10` | Skip reply expansion when reply count exceeds this value |
| `MaxCommentItems` | `int` | `0` | Stop after loading N comments; `0` means load all |
| `ScrollSpeed` | `string` | `"normal"` | Pace: `"slow"`, `"normal"`, or `"fast"` |

### load() Main Loop

`commentLoader.load()` [xiaohongshu/feed_detail.go:152-191]() manages the lifecycle of the comment expansion process.

**commentLoader.load() control flow**

```mermaid
flowchart TD
    START["load()"]
    CALC["calculateMaxAttempts()"]
    INTERVAL["getScrollInterval(config.ScrollSpeed)"]
    SCROLL_TO["scrollToCommentsArea(page)"]
    NO_COMMENTS{"checkNoComments()?"}
    LOOP["Loop: attempts < maxAttempts"]
    CHECK_END{"checkComplete()?\n.end-container THE END"}
    CLICK_BTN{"shouldClickButtons()?\nattempts % buttonClickInterval == 0"}
    DO_CLICK["clickButtonsWithRetry()"]
    UPDATE["updateState(currentCount)"]
    STOP_TARGET{"shouldStopAtTarget()?"}
    SCROLL["performScroll()"]
    STAGNATION["handleStagnation()"]
    SLEEP["time.Sleep(scrollInterval)"]
    FINAL["performFinalSprint()"]

    START --> CALC --> INTERVAL --> SCROLL_TO
    SCROLL_TO --> NO_COMMENTS
    NO_COMMENTS -->|"true"| DONE["return"]
    NO_COMMENTS -->|"false"| LOOP
    LOOP --> CHECK_END
    CHECK_END -->|"true"| DONE
    CHECK_END -->|"false"| CLICK_BTN
    CLICK_BTN -->|"true"| DO_CLICK --> UPDATE
    CLICK_BTN -->|"false"| UPDATE
    UPDATE --> STOP_TARGET
    STOP_TARGET -->|"true"| DONE
    STOP_TARGET -->|"false"| SCROLL --> STAGNATION --> SLEEP --> LOOP
    LOOP -->|"exhausted"| FINAL --> DONE
```

### Stagnation Detection

The loader tracks `stagnantChecks` [xiaohongshu/feed_detail.go:138](). If the comment count doesn't increase:
1. After `largeScrollTrigger` (5) times, it triggers larger scroll movements [xiaohongshu/feed_detail.go:27]().
2. After `stagnantLimit` (20) times, it performs a 10-push large scroll "sprint" to force lazy loading [xiaohongshu/feed_detail.go:23]().

### Human-Like Delay Configuration

Delays are randomized using `delayConfig` ranges [xiaohongshu/feed_detail.go:33-45]():

| Variable | Min (ms) | Max (ms) | Purpose |
|----------|----------|----------|---------|
| `humanDelayRange` | 300 | 700 | General pauses |
| `readTimeRange` | 500 | 1200 | Pause after clicking "more" |
| `scrollWaitRange` | 100 | 200 | Pause between scroll pushes |

Sources: [xiaohongshu/feed_detail.go:21-45](), [xiaohongshu/feed_detail.go:152-325]()

## checkPageAccessible Error Detection

`checkPageAccessible` [xiaohongshu/feed_detail.go:756-802]() identifies if a note is blocked or deleted. It looks for specific CSS classes like `.access-wrapper` or `.error-wrapper` [xiaohongshu/feed_detail.go:761-764]().

It matches element text against known patterns:
- `该内容因违规已被删除` (Deleted for violation)
- `该笔记已被删除` (Note deleted)
- `私密笔记` (Private note)
- `因用户设置，你无法查看` (Blocked by user)

If a match is found, it returns a descriptive error, preventing the system from attempting to scrape a non-existent page [xiaohongshu/feed_detail.go:782-798]().

Sources: [xiaohongshu/feed_detail.go:756-802]()

## Data Structures

### Feed List and Detail Types

The system uses a hierarchical model to represent Xiaohongshu data [xiaohongshu/types.go:6-137]().

**Feed data model hierarchy**

```mermaid
graph TD
    FR["FeedResponse"]
    FD["FeedData"]
    FV["FeedsValue"]
    F["Feed"]
    NC["NoteCard"]
    U["User"]
    II["InteractInfo"]
    CV["Cover"]
    V["Video"]

    FR --> FD --> FV --> F
    F --> NC
    NC --> U
    NC --> II
    NC --> CV
    NC --> V
```

- **InteractInfo**: Stores engagement counts as strings (e.g., "1.2k") and booleans for current user state (`Liked`, `Collected`) [xiaohongshu/types.go:48-57]().
- **NoteCard**: Contains the primary display metadata including `DisplayTitle` and `Cover` [xiaohongshu/types.go:30-37]().
- **FeedDetail**: Represents the expanded view, including `ImageList` and `IPLocation` [xiaohongshu/types.go:95-106]().

Sources: [xiaohongshu/types.go:6-137]()

---

# Page: Search Functionality

# Search Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/search_result.png](assets/search_result.png)
- [xiaohongshu/search.go](xiaohongshu/search.go)
- [xiaohongshu/search_test.go](xiaohongshu/search_test.go)

</details>



This document covers the search functionality within the `xiaohongshu-mcp` system, which enables searching for content on the Xiaohongshu platform through browser automation. The search capability allows users to query content by keywords and apply granular filters to retrieve structured feed data.

## Overview

The search functionality is implemented in the `xiaohongshu` package, providing programmatic access to Xiaohongshu's search capabilities. It leverages browser automation to navigate to search URLs, apply filters via UI interaction, and extract structured data from the platform's internal state.

## Search Architecture

The following diagram illustrates the flow from a natural language search request to the internal code entities that execute the search and filter logic.

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Search for Kimi'"]
        UserFilters["'Sort by Newest', 'Video only'"]
    end

    subgraph "Code Entity Space (xiaohongshu package)"
        SA["SearchAction [search.go:158]"]
        FO["FilterOption [search.go:21]"]
        IFO["internalFilterOption [search.go:30]"]
        FOMap["filterOptionsMap [search.go:37]"]
        SearchMethod["Search() [search.go:168]"]
    end

    UserQuery --> SA
    UserFilters --> FO
    FO -- "convertToInternalFilters" --> IFO
    IFO -- "lookup" --> FOMap
    SA --> SearchMethod
    SearchMethod -- "executes" --> IFO
```

**Sources:** [xiaohongshu/search.go:21-67](), [xiaohongshu/search.go:158-168]()

## Filter System Implementation

The search system supports complex filtering through a mapping between user-friendly strings and internal UI indices.

### FilterOption Struct
The `FilterOption` struct defines the user-facing criteria:
*   `SortBy`: "综合" (General), "最新" (Newest), "最多点赞" (Most Liked), etc. [xiaohongshu/search.go:22-22]()
*   `NoteType`: "不限" (All), "视频" (Video), "图文" (Image/Text). [xiaohongshu/search.go:23-23]()
*   `PublishTime`: "不限", "一天内" (Within 24h), "一周内" (Weekly), etc. [xiaohongshu/search.go:24-24]()
*   `SearchScope`: "不限", "已看过" (Watched), "已关注" (Following). [xiaohongshu/search.go:25-25]()
*   `Location`: "不限", "同城" (Same City), "附近" (Nearby). [xiaohongshu/search.go:26-26]()

### Internal Mapping and Conversion
User options are converted to `internalFilterOption` using `filterOptionsMap`. This map translates the category (e.g., `SortBy` is category 1) and the specific tag into indices used for CSS selectors.

| Category Index | Filter Group | Tag Indices |
| :--- | :--- | :--- |
| 1 | Sort By | 1: 综合, 2: 最新, 3: 最多点赞, 4: 最多评论, 5: 最多收藏 |
| 2 | Note Type | 1: 不限, 2: 视频, 3: 图文 |
| 3 | Publish Time | 1: 不限, 2: 一天内, 3: 一周内, 4: 半年内 |
| 4 | Search Scope | 1: 不限, 2: 已看过, 3: 未看过, 4: 已关注 |
| 5 | Location | 1: 不限, 2: 同城, 3: 附近 |

**Sources:** [xiaohongshu/search.go:37-67](), [xiaohongshu/search.go:70-119]()

## Search Execution Workflow

The `SearchAction.Search` method orchestrates the browser to perform the search and extract data.

### Workflow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant SA as SearchAction
    participant Page as rod.Page
    participant UI as Browser UI

    Client->>SA: Search(keyword, filters)
    SA->>Page: Navigate(makeSearchURL(keyword))
    Page->>Page: MustWaitStable()
    
    Note over SA, UI: If filters provided
    SA->>UI: Hover("div.filter") [search.go:198]
    SA->>Page: Wait for "div.filter-panel" [search.go:201]
    loop for each filter
        SA->>UI: Click(nth-child selector) [search.go:208]
    end
    SA->>Page: MustWaitStable()
    
    SA->>Page: MustEval("window.__INITIAL_STATE__") [search.go:217]
    Page-->>SA: JSON String (feedsData)
    SA->>SA: Unmarshal to []Feed
    SA-->>Client: []Feed
```

### Search URL Construction
The `makeSearchURL` helper constructs the target URL by encoding the keyword and setting the source to `web_explore_feed`. [xiaohongshu/search.go:242-249]()

**Sources:** [xiaohongshu/search.go:168-240](), [xiaohongshu/search.go:242-249]()

## Data Extraction Logic

The system avoids fragile HTML scraping by extracting data directly from the page's global state. It specifically looks for `window.__INITIAL_STATE__.search.feeds`.

The `MustEval` script handles variations in the internal data structure:
1.  Checks if `window.__INITIAL_STATE__.search.feeds` exists. [xiaohongshu/search.go:218-220]()
2.  Accesses the feed list via either `.value` or `._value`. [xiaohongshu/search.go:222-222]()
3.  Returns a JSON string of the raw feed data. [xiaohongshu/search.go:224-224]()

**Sources:** [xiaohongshu/search.go:217-228]()

## Error Handling

The search functionality implements specific error handling for result retrieval:

*   **`ErrNoFeeds`**: Returned if the `MustEval` script returns an empty string, indicating no results were found or the state was inaccessible. [xiaohongshu/search.go:230-232]()
*   **Validation Errors**: `validateInternalFilterOption` ensures that the requested filter indices exist within the `filterOptionsMap` before attempting UI clicks. [xiaohongshu/search.go:138-156]()
*   **Conversion Errors**: `convertToInternalFilters` returns an error if a user provides a filter text (e.g., "InvalidSort") that does not exist in the mapping. [xiaohongshu/search.go:70-119]()

**Sources:** [xiaohongshu/search.go:122-135](), [xiaohongshu/search.go:138-156](), [xiaohongshu/search.go:230-232]()

## Testing

Tests in `search_test.go` validate both the end-to-end search flow and the internal filter logic:
*   `TestSearch`: Validates basic keyword search. [xiaohongshu/search_test.go:12-36]()
*   `TestSearchWithFilters`: Validates search with `NoteType` and `PublishTime` constraints. [xiaohongshu/search_test.go:38-68]()
*   `TestFilterValidation`: Unit tests the conversion and validation logic for `FilterOption` to `internalFilterOption`. [xiaohongshu/search_test.go:70-105]()

**Sources:** [xiaohongshu/search_test.go:12-105]()

---

# Page: User Engagement Actions

# User Engagement Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [errors/errors.go](errors/errors.go)
- [xiaohongshu/comment_feed.go](xiaohongshu/comment_feed.go)
- [xiaohongshu/feed_detail.go](xiaohongshu/feed_detail.go)
- [xiaohongshu/like_favorite.go](xiaohongshu/like_favorite.go)
- [xiaohongshu/navigate.go](xiaohongshu/navigate.go)
- [xiaohongshu/user_profile.go](xiaohongshu/user_profile.go)

</details>



This page documents the action types that perform interactive operations on Xiaohongshu posts and user profiles: liking/unliking, favoriting/unfavoriting, posting comments, replying to comments, and retrieving user profile data. These actions are all implemented in the `xiaohongshu/` package.

For the browser automation infrastructure that all these actions depend on, see [6. Browser Automation](). For how these actions are invoked via MCP tools (`like_feed`, `favorite_feed`, `post_comment_to_feed`, `reply_comment_in_feed`, `user_profile`), see [5.2. Available MCP Tools](). For feed retrieval operations that supply the `feed_id` and `xsec_token` inputs required by engagement actions, see [4.2. Feed Management and Retrieval]().

---

## Action Overview

All engagement actions follow the same structural pattern: they are constructed with a `*rod.Page`, navigate to the relevant URL, manipulate the DOM, and return a result or error. The `interactAction` struct in `xiaohongshu/like_favorite.go` serves as a shared base for `LikeAction` and `FavoriteAction`.

**Action types in scope:**

| Type | File | Constructor | Methods |
|---|---|---|---|
| `LikeAction` | `like_favorite.go` | `NewLikeAction` | `Like`, `Unlike` |
| `FavoriteAction` | `like_favorite.go` | `NewFavoriteAction` | `Favorite`, `Unfavorite` |
| `CommentFeedAction` | `comment_feed.go` | `NewCommentFeedAction` | `PostComment`, `ReplyToComment` |
| `UserProfileAction` | `user_profile.go` | `NewUserProfileAction` | `UserProfile`, `GetMyProfileViaSidebar` |
| `NavigateAction` | `navigate.go` | `NewNavigate` | `ToExplorePage`, `ToProfilePage` |

**Diagram: Engagement Action Inheritance and Composition**

```mermaid
graph TD
    subgraph "xiaohongshu/like_favorite.go"
        IA["interactAction\n(page *rod.Page)"]
        LA["LikeAction\n*interactAction"]
        FA["FavoriteAction\n*interactAction"]
        IA -->|"embedded"| LA
        IA -->|"embedded"| FA
    end

    subgraph "xiaohongshu/comment_feed.go"
        CFA["CommentFeedAction\n(page *rod.Page)"]
    end

    subgraph "xiaohongshu/user_profile.go"
        UPA["UserProfileAction\n(page *rod.Page)"]
    end

    subgraph "xiaohongshu/navigate.go"
        NA["NavigateAction\n(page *rod.Page)"]
    end

    PAGE["rod.Page\n(browser context)"]

    PAGE --> IA
    PAGE --> CFA
    PAGE --> UPA
    PAGE --> NA
    UPA -->|"uses"| NA
```

Sources: [xiaohongshu/like_favorite.go:38-44](), [xiaohongshu/like_favorite.go:64-70](), [xiaohongshu/like_favorite.go:140-146](), [xiaohongshu/comment_feed.go:14-21](), [xiaohongshu/user_profile.go:12-19](), [xiaohongshu/navigate.go:9-15]()

---

## The `interactAction` Base

`interactAction` is a private struct shared by `LikeAction` and `FavoriteAction`. It provides reusable methods for interacting with feed detail pages:

- **`preparePage`**: Navigates to the feed detail URL, waits for DOM stability, and returns the page with a 60-second timeout applied. [xiaohongshu/like_favorite.go:46-56]()
- **`performClick`**: Locates a DOM element by CSS selector and clicks it. [xiaohongshu/like_favorite.go:58-61]()
- **`getInteractState`**: Reads `window.__INITIAL_STATE__.note.noteDetailMap` to determine whether the current user has already liked or collected a given feed. [xiaohongshu/like_favorite.go:216-248]()

The `getInteractState` method is the key idempotency mechanism: before performing a click, the action reads the current state from the JavaScript global and skips the click if the target state already matches.

The CSS selectors used for button targeting are defined as package-level constants:

```go
const (
	SelectorLikeButton    = ".interact-container .left .like-lottie"
	SelectorCollectButton = ".interact-container .left .reds-icon.collect-icon"
)
```

Sources: [xiaohongshu/like_favorite.go:23-26](), [xiaohongshu/like_favorite.go:38-61]()

---

## LikeAction

`LikeAction` wraps `interactAction` and exposes `Like` and `Unlike`. Both delegate to a shared `perform` method that:

1. Calls `preparePage` to navigate to the feed detail page. [xiaohongshu/like_favorite.go:88]()
2. Calls `getInteractState` to read the current liked state. [xiaohongshu/like_favorite.go:90]()
3. If the current state already matches the target, returns immediately (idempotent). [xiaohongshu/like_favorite.go:96-103]()
4. Otherwise, calls `toggleLike`, which clicks `SelectorLikeButton` and verifies the state changed afterward. [xiaohongshu/like_favorite.go:105-136]()

If the state hasn't changed after the first click, `toggleLike` retries a second click. [xiaohongshu/like_favorite.go:123]()

**Diagram: LikeAction.Like Call Flow**

```mermaid
sequenceDiagram
    participant SVC as "XiaohongshuService"
    participant LA as "LikeAction"
    participant IA as "interactAction"
    participant PAGE as "rod.Page"
    participant JS as "window.__INITIAL_STATE__"

    SVC->>LA: "Like(ctx, feedID, xsecToken)"
    LA->>IA: "perform(ctx, feedID, xsecToken, targetLiked=true)"
    IA->>PAGE: "preparePage() -> Navigate + WaitDOMStable"
    IA->>JS: "getInteractState(feedID)"
    JS-->>IA: "liked=false, collected=?"
    IA->>PAGE: "performClick(SelectorLikeButton)"
    PAGE-->>IA: "clicked"
    IA->>JS: "getInteractState(feedID) verify"
    JS-->>IA: "liked=true"
    IA-->>LA: "nil"
    LA-->>SVC: "nil"
```

Sources: [xiaohongshu/like_favorite.go:63-137]()

---

## FavoriteAction

`FavoriteAction` is structurally identical to `LikeAction` but targets the collect/favorite button. The `Favorite` and `Unfavorite` methods delegate to a `perform` method that reads the `collected` field from `getInteractState` and calls `toggleFavorite` if necessary. [xiaohongshu/like_favorite.go:149-181]()

The toggle retries once if the state does not change after the first click. Both `toggleLike` and `toggleFavorite` sleep 3 seconds after the first click and 2 seconds after the retry to allow the platform's state update to propagate before re-reading `__INITIAL_STATE__`. [xiaohongshu/like_favorite.go:185-212]()

Sources: [xiaohongshu/like_favorite.go:139-213]()

---

## State Reading via `window.__INITIAL_STATE__`

Both `LikeAction` and `FavoriteAction` share `getInteractState`, which evaluates JavaScript in the browser to extract interaction state without making a separate API call.

The relevant path in the JavaScript global object is:

```javascript
window.__INITIAL_STATE__
  .note
  .noteDetailMap[feedID]
  .note
  .interactInfo
  .liked      (bool)
  .collected  (bool)
```

If the map is absent or the `feedID` key is missing, `getInteractState` returns `errors.ErrNoFeedDetail`. [xiaohongshu/like_favorite.go:226-228](). When this error occurs, the action falls back to performing the click anyway (best-effort), logging a warning. [xiaohongshu/like_favorite.go:91-94]()

Sources: [xiaohongshu/like_favorite.go:216-248](), [errors/errors.go:6]()

---

## CommentFeedAction

`CommentFeedAction` handles posting new comments and replying to existing ones on a feed.

### PostComment

Steps:
1. Navigate to the feed detail URL. [xiaohongshu/comment_feed.go:32]()
2. Call `checkPageAccessible` to detect access-restricted notes. [xiaohongshu/comment_feed.go:37]()
3. Find the comment input placeholder element (`div.input-box div.content-edit span`) and click it. [xiaohongshu/comment_feed.go:41-50]()
4. Find the editable paragraph (`div.input-box div.content-edit p.content-input`) and call `.Input(content)`. [xiaohongshu/comment_feed.go:52-61]()
5. Find and click the submit button (`div.bottom button.submit`). [xiaohongshu/comment_feed.go:65-74]()

Sources: [xiaohongshu/comment_feed.go:24-80]()

### ReplyToComment

Replying is more complex because the target comment element must first be located by scrolling through the feed's comment section. The page timeout for `ReplyToComment` is 5 minutes. [xiaohongshu/comment_feed.go:86]()

Steps:
1. Navigate to the feed detail URL and call `checkPageAccessible`. [xiaohongshu/comment_feed.go:91-98]()
2. Call `findCommentElement(page, commentID, userID)` to locate the target comment. [xiaohongshu/comment_feed.go:104]()
3. Scroll the comment into view. [xiaohongshu/comment_feed.go:111]()
4. Find and click the reply button (`.right .interactions .reply`) inside the comment element. [xiaohongshu/comment_feed.go:117-124]()
5. Input text into the reply input box and click the submit button. [xiaohongshu/comment_feed.go:129-149]()

Sources: [xiaohongshu/comment_feed.go:83-154]()

### findCommentElement

This function scrolls through the comment section incrementally and searches for the target element after each scroll, up to 100 attempts. [xiaohongshu/comment_feed.go:160-172]()

**Diagram: findCommentElement Search Loop**

```mermaid
flowchart TD
    START["findCommentElement(page, commentID, userID)"]
    SCROLL_AREA["scrollToCommentsArea(page)"]
    LOOP["for attempt < maxAttempts (100)"]
    CHECK_END["checkEndContainer(page)"]
    END_BREAK["break — bottom reached"]
    COUNT["getCommentCount(page)"]
    STAGNANT["stagnantChecks >= 10?"]
    STAGNANT_BREAK["break — load stalled"]
    SCROLL_LAST["ScrollIntoView(last comment element)"]
    SCROLL_DOWN["window.scrollBy(0, innerHeight * 0.8)"]
    FIND_ID["page.Element('#comment-{commentID}')"]
    FOUND_ID["return element, nil"]
    FIND_USER["page.Elements('.comment-item') -> check data-user-id"]
    FOUND_USER["return element, nil"]
    NOT_FOUND["return nil, error"]

    START --> SCROLL_AREA --> LOOP
    LOOP --> CHECK_END
    CHECK_END -->|"yes"| END_BREAK --> NOT_FOUND
    CHECK_END -->|"no"| COUNT
    COUNT --> STAGNANT
    STAGNANT -->|"yes"| STAGNANT_BREAK --> NOT_FOUND
    STAGNANT -->|"no"| SCROLL_LAST --> SCROLL_DOWN
    SCROLL_DOWN --> FIND_ID
    FIND_ID -->|"found"| FOUND_ID
    FIND_ID -->|"not found"| FIND_USER
    FIND_USER -->|"found"| FOUND_USER
    FIND_USER -->|"not found"| LOOP
```

The function uses two fallback strategies. First, it tries to find the comment element by `id` attribute using the CSS selector `#comment-{commentID}`. [xiaohongshu/comment_feed.go:231-242](). If that fails, it iterates over all comment elements and checks for a child element matching `[data-user-id="{userID}"]`. [xiaohongshu/comment_feed.go:245-265]()

Sources: [xiaohongshu/comment_feed.go:157-273]()

---

## UserProfileAction

`UserProfileAction` retrieves a user's profile data, including basic info, interaction counts, and a list of their published feeds.

### extractUserProfileData

Waits until `window.__INITIAL_STATE__` is defined, then evaluates two JavaScript expressions: [xiaohongshu/user_profile.go:34-36]()

1. **User data**: reads `window.__INITIAL_STATE__.user.userPageData.value` (or `._value` as a fallback). [xiaohongshu/user_profile.go:36-47]()
2. **Notes data**: reads `window.__INITIAL_STATE__.user.notes.value` (or `._value`). The notes are a double array (`[][]Feed`); the method flattens it into `[]Feed`. [xiaohongshu/user_profile.go:54-70](), [xiaohongshu/user_profile.go:94-98]()

**Diagram: extractUserProfileData Data Extraction Path**

```mermaid
graph LR
    INITIAL["window.__INITIAL_STATE__"]
    USER["user.userPageData.value"]
    NOTES["user.notes.value"]
    BASIC["UserBasicInfo"]
    INTERACTIONS["[]UserInteractions"]
    FEEDS_NESTED["[][]Feed"]
    FEEDS_FLAT["[]Feed (flattened)"]
    RESPONSE["UserProfileResponse"]

    INITIAL --> USER
    INITIAL --> NOTES
    USER --> BASIC
    USER --> INTERACTIONS
    NOTES --> FEEDS_NESTED
    FEEDS_NESTED -->|"flatten"| FEEDS_FLAT
    BASIC --> RESPONSE
    INTERACTIONS --> RESPONSE
    FEEDS_FLAT --> RESPONSE
```

Sources: [xiaohongshu/user_profile.go:33-101]()

### GetMyProfileViaSidebar

An alternative entry point that does not require a `userID` or `xsecToken`. Instead, it uses `NavigateAction` to navigate to the explore page and then clicks the "我" (Me) sidebar link. [xiaohongshu/user_profile.go:107-122]()

---

## NavigateAction

`NavigateAction` provides reusable navigation helpers. [xiaohongshu/navigate.go:9-15]()

| Method | Destination | Mechanism |
|---|---|---|
| `ToExplorePage` | `https://www.xiaohongshu.com/explore` | Direct URL navigation, waits for `div#app`. [xiaohongshu/navigate.go:17-25]() |
| `ToProfilePage` | Current user's profile page | Calls `ToExplorePage`, then clicks the sidebar link `span.channel`. [xiaohongshu/navigate.go:27-45]() |

Sources: [xiaohongshu/navigate.go:1-46]()

---

# Page: Client Integration

# Client Integration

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



This page describes how external clients connect to the `xiaohongshu-mcp` service. It covers the transport protocol, the single endpoint that all clients share, how to verify connectivity, and a summary of each supported client type. This is a high-level overview; for detailed configuration snippets, see [AI Client Configuration](#5.1). For the full parameter schemas of every tool, see [Available MCP Tools](#5.2).

---

## Connection Model

The `xiaohongshu-mcp` service listens on port `18060` by default and exposes a single MCP endpoint using the **MCP Streamable HTTP** transport. While the service also runs a Gin-based REST API at `/api/v1` [internal/server/server.go:50-65](), MCP clients exclusively interact with the `/mcp` route [internal/server/server.go:67]().

```
http://localhost:18060/mcp
```

**Diagram: Client Connection Topology**

```mermaid
graph TD
    EP["\"http://localhost:18060/mcp\""]

    subgraph "Natural Language Space (AI Clients)"
        CC["\"Claude Code CLI\""]
        CUR["\"Cursor IDE\""]
        VS["\"VSCode\""]
        GEM["\"Gemini CLI\""]
        CLINE["\"Cline / Roo Code\""]
        OC["\"OpenCode CLI\""]
    end

    subgraph "Code Entity Space (Server Implementation)"
        S["\"server.NewServer\""]
        R["\"setupRoutes\""]
        H["\"mcpHandler\""]
        M["\"mcp.NewServer\""]
    end

    CC --> EP
    CUR --> EP
    VS --> EP
    GEM --> EP
    CLINE --> EP
    OC --> EP
    
    EP --> R
    R --> H
    H --> M
    M --> S
```

Sources: [internal/server/server.go:37-68](), [README.md:542-827]()

---

## Verifying Connectivity

Before configuring complex AI clients, verify the service is accepting JSON-RPC 2.0 requests over HTTP. A manual `initialize` call confirms the `mcpHandler` [internal/server/server.go:121-143]() is active:

```bash
curl -X POST http://localhost:18060/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"initialize","params":{},"id":1}'
```

You can also use the **MCP Inspector** for a graphical debugging interface:
```bash
npx @modelcontextprotocol/inspector http://localhost:18060/mcp
```

Sources: [README.md:479-493](), [internal/server/server.go:121-143]()

---

## Supported Clients Overview

The service supports a wide range of IDEs and CLI tools. For concrete configuration snippets for every supported client, see [AI Client Configuration](#5.1).

| Client | Connection Type | Primary Configuration File |
|---|---|---|
| **Claude Code** | Native HTTP | `claude mcp add` |
| **Cursor** | Native HTTP | `.cursor/mcp.json` |
| **VSCode** | Native HTTP | `.vscode/mcp.json` |
| **Gemini CLI** | Native HTTP | `~/.gemini/settings.json` |
| **Cline** | Streamable HTTP | Extension Settings |
| **OpenClaw** | Bridge (MCPorter) | `npx mcporter` |
| **Cherry Studio** | Native HTTP | UI Settings |

Sources: [README.md:552-827]()

---

## Tool Dependency Chain

The 13 tools exposed by the server [internal/mcp/mcp_server.go:43-145]() have an implicit data dependency. Engagement tools (like, favorite, comment) require a `feed_id` and `xsec_token` which must be retrieved from discovery tools first.

**Diagram: Tool Data Flow**

```mermaid
graph LR
    subgraph "Discovery (Input Providers)"
        LF["\"list_feeds\""]
        SF["\"search_feeds\""]
    end

    subgraph "Engagement (Data Consumers)"
        GD["\"get_feed_detail\""]
        PC["\"post_comment_to_feed\""]
        LFED["\"like_feed\""]
        FFED["\"favorite_feed\""]
    end

    subgraph "User Context"
        UP["\"user_profile\""]
    end

    LF -->|"feed_id + xsec_token"| GD
    LF -->|"feed_id + xsec_token"| PC
    LF -->|"feed_id + xsec_token"| LFED
    SF -->|"feed_id + xsec_token"| FFED
    SF -->|"user_id + xsec_token"| UP
    GD -->|"comment_id"| RC["\"reply_comment_in_feed\""]
```

Sources: [internal/mcp/mcp_server.go:43-145](), [README.md:829-867]()

For the full list of tools and their JSON schemas, see [Available MCP Tools](#5.2).

---

## Special Considerations

### Docker Host Resolution
If your AI client (e.g., Cursor or VSCode) is running in a context where `localhost` does not point to the host machine, use `host.docker.internal` to reach the `xiaohongshu-mcp` service:
`http://host.docker.internal:18060/mcp`

### Domestic Model Support
For users of **Claude Code** in mainland China who require domestic model compatibility (e.g., Kimi-K2), refer to the specialized integration guide in the `examples/` directory. For details, see [AI Client Configuration](#5.1).

Sources: [README.md:952-958](), [examples/claude-code/claude-code-kimi-k2.md:1-20]()

---

# Page: AI Client Configuration

# AI Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/mcp.json](.cursor/mcp.json)
- [.vscode/mcp.json](.vscode/mcp.json)
- [assets/cursor_mcp_check_login.png](assets/cursor_mcp_check_login.png)
- [assets/cursor_mcp_settings.png](assets/cursor_mcp_settings.png)
- [assets/vscode_mcp_config.png](assets/vscode_mcp_config.png)
- [assets/vscode_search_demo.png](assets/vscode_search_demo.png)
- [examples/anythingLLM/images/mcp-server-config.png](examples/anythingLLM/images/mcp-server-config.png)
- [examples/anythingLLM/images/workflow-execution-process.png](examples/anythingLLM/images/workflow-execution-process.png)
- [examples/anythingLLM/images/workflow-execution-results.png](examples/anythingLLM/images/workflow-execution-results.png)
- [examples/anythingLLM/readme.md](examples/anythingLLM/readme.md)
- [examples/cherrystudio/README.md](examples/cherrystudio/README.md)
- [examples/cherrystudio/images/cherrystudio-config.png](examples/cherrystudio/images/cherrystudio-config.png)
- [examples/cherrystudio/images/cherrystudio-conversation.png](examples/cherrystudio/images/cherrystudio-conversation.png)
- [examples/cherrystudio/images/cherrystudio-install.png](examples/cherrystudio/images/cherrystudio-install.png)
- [examples/claude-code/claude-code-kimi-k2.md](examples/claude-code/claude-code-kimi-k2.md)
- [examples/n8n/README.md](examples/n8n/README.md)

</details>



This page provides configuration snippets for connecting supported AI clients to the `xiaohongshu-mcp` service. The service exposes a single MCP endpoint at `http://localhost:18060/mcp` using the Streamable HTTP transport defined by the Model Context Protocol specification. All clients listed here communicate with the same server-side handler stack.

For documentation of the 13 available tools that become accessible after connecting, see [5.2 Available MCP Tools](). For service startup and login prerequisites, see [2.1 Installation and Setup]() and [2.2 Initial Login and Authentication]().

---

## Prerequisites

Before configuring any client, the service must be running and authenticated:

1. The `xiaohongshu-mcp` binary (or `go run .`) must be running and listening on `:18060`.
2. A valid session must exist at `~/.xiaohongshu/cookies.json` (written by `xiaohongshu-login`).

You can verify the service is reachable with:

```bash
curl -X POST http://localhost:18060/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"initialize","params":{},"id":1}'
```

A successful response confirms the MCP server is ready to accept client connections.

---

## Transport and Endpoint Summary

All clients connect to the same endpoint. The server does not require authentication headers.

| Detail | Value |
|---|---|
| Protocol | MCP Streamable HTTP (JSON-RPC 2.0) |
| Endpoint | `http://localhost:18060/mcp` |
| Port | `18060` |
| Auth required | No |
| Docker host substitute | `http://host.docker.internal:18060/mcp` |

> **Docker note:** When the AI client itself runs inside a Docker container (e.g., n8n in Docker), `localhost` inside the container does not resolve to the host machine. Replace `localhost` with `host.docker.internal` in all URLs.

---

## Client Configuration Reference

### Client Connection Overview

**Diagram: MCP Client Connection Topology**

```mermaid
graph TD
    EP["http://localhost:18060/mcp\n(xiaohongshu-mcp server)"]

    CC["claude mcp add\n--transport http"]
    OC["opencode mcp add\n(Remote type)"]
    CUR[".cursor/mcp.json\nmcpServers block"]
    VSC[".vscode/mcp.json\nservers block"]
    GEM["~/.gemini/settings.json\nmcpServers block"]
    CLINE["Cline MCP settings\nstreamableHttp type"]
    INSP["npx @modelcontextprotocol/inspector\n(debug)"]
    OPENCLAW["OpenClaw via MCPorter\nnpx mcporter config add"]
    N8N["n8n HTTP MCP node"]
    CHERRY["Cherry Studio MCP config"]
    ALLM["AnythingLLM MCP config"]

    CC -->|"HTTP POST"| EP
    OC -->|"HTTP POST"| EP
    CUR -->|"HTTP POST"| EP
    VSC -->|"HTTP POST"| EP
    GEM -->|"HTTP POST"| EP
    CLINE -->|"HTTP POST"| EP
    INSP -->|"HTTP POST"| EP
    OPENCLAW -->|"HTTP POST"| EP
    N8N -->|"HTTP POST"| EP
    CHERRY -->|"HTTP POST"| EP
    ALLM -->|"HTTP POST"| EP
```

---

### Claude Code CLI

The `claude mcp add` command registers the server in Claude Code's local MCP registry.

```bash
# Register the server
claude mcp add --transport http xiaohongshu-mcp http://localhost:18060/mcp

# Verify registration (service must be running)
claude mcp list
```

#### Kimi-K2 Alternative for Claude Code
For users in China who face network or access restrictions with Claude Code, a recommended alternative is using the `kimi-k2` model via `kimi-cc`.
1. Obtain an API Key from the [Kimi Open Platform](https://platform.moonshot.cn/). [examples/claude-code/claude-code-kimi-k2.md:6-16]()
2. Install `kimi-cc` using the one-click script: [examples/claude-code/claude-code-kimi-k2.md:18-32]()
   ```bash
   bash -c "$(curl -fsSL https://raw.githubusercontent.com/LLM-Red-Team/kimi-cc/refs/heads/main/install.sh)"
   ```
3. After installation, restart the shell and run `claude` to use Kimi-K2 with the same MCP tools. [examples/claude-code/claude-code-kimi-k2.md:40-54]()

---

### Cursor

Cursor reads MCP configuration from a JSON file.

**Project-level** (`.cursor/mcp.json` in project root):

```json
{
  "mcpServers": {
    "xiaohongshu-mcp": {
      "url": "http://localhost:18060/mcp"
    }
  }
}
```

Connected tools appear in the chat interface for verifying login status or searching. [assets/cursor_mcp_check_login.png:1-1]()

---

### VSCode

**Method 1 — Config file** (`.vscode/mcp.json` in workspace root):

```json
{
    "servers": {
        "xiaohongshu-mcp": {
            "url": "http://localhost:18060/mcp",
            "type": "http"
        }
    },
    "inputs": []
}
```
[ .vscode/mcp.json:1-9]()

---

### Google Gemini CLI

Edit `~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "xiaohongshu": {
      "httpUrl": "http://localhost:18060/mcp",
      "timeout": 30000
    }
  }
}
```

---

### Cline

In Cline's MCP settings, use the `streamableHttp` type:

```json
{
  "xiaohongshu-mcp": {
    "url": "http://localhost:18060/mcp",
    "type": "streamableHttp"
  }
}
```

---

### Cherry Studio

Cherry Studio supports `streamableHttp` directly through its GUI. [examples/cherrystudio/README.md:5-7]()

1. **Settings**: Go to the "MCP" tab and click "Add" -> "Quick Create". [examples/cherrystudio/README.md:43-49]()
2. **Configuration**: [examples/cherrystudio/README.md:51-59]()
   - **Name**: `xiaohongshu-mcp`
   - **Type**: `streamableHttp`
   - **URL**: `http://localhost:18060/mcp`
3. **Activation**: Enable the server and select tools in the assistant interface. [examples/cherrystudio/README.md:69-75]()

---

### n8n

n8n can automate publishing using an AI node combined with an MCP node. [examples/n8n/README.md:3-6]()

1. **Deployment**: Use Docker Compose with a localization package if needed. [examples/n8n/README.md:27-64]()
2. **MCP Node**: [examples/n8n/README.md:138-149]()
   - Double-click the MCP node.
   - Set the IP to your service (use `host.docker.internal` if n8n is in Docker).
3. **Execution**: Link a DeepSeek or OpenAI node to the MCP node to process natural language commands like "Publish a post about Chongqing". [examples/n8n/README.md:164-178]()

---

### AnythingLLM

AnythingLLM supports "Agent Flows" for complex workflows like **Local Notes → Polish → Batch Publish**. [examples/anythingLLM/readme.md:7-10]()

1. **Config File**: Locate `anythingllm_mcp_servers.json` in the storage directory. [examples/anythingLLM/readme.md:45-53]()
2. **JSON Entry**: [examples/anythingLLM/readme.md:57-68]()
   ```json
   {
     "mcpServers": {
       "xiaohongshu-mcp": {
         "type": "streamable",
         "url": "http://127.0.0.1:18060/mcp"
       }
     }
   }
   ```
3. **Usage**: Use `@agent` in the chat or define an Agent Workflow to read local files and pass them to the MCP tools. [examples/anythingLLM/readme.md:82-111]()

---

### OpenClaw (via MCPorter)

Use the MCPorter bridge to connect OpenClaw to the HTTP endpoint:

```bash
npx mcporter config add xiaohongshu-mcp http://localhost:18060/mcp
```

---

## Configuration Format Comparison

**Diagram: Config Key Differences Across Clients**

```mermaid
graph LR
    subgraph "Cursor (.cursor/mcp.json)"
        C1["mcpServers"]
        C2["url"]
        C1 --> C2
    end

    subgraph "VSCode (.vscode/mcp.json)"
        V1["servers"]
        V2["url"]
        V3["type: http"]
        V1 --> V2
        V1 --> V3
    end

    subgraph "Gemini CLI (~/.gemini/settings.json)"
        G1["mcpServers"]
        G2["httpUrl"]
        G3["timeout"]
        G1 --> G2
        G1 --> G3
    end

    subgraph "Cline (MCP settings)"
        L1["server name key"]
        L2["url"]
        L3["type: streamableHttp"]
        L1 --> L2
        L1 --> L3
    end
```

Sources: [ .vscode/mcp.json:1-9](), [examples/anythingLLM/readme.md:57-68](), [examples/cherrystudio/README.md:51-59](), [examples/n8n/README.md:138-149]()

---

## Troubleshooting

| Symptom | Likely cause | Resolution |
|---|---|---|
| Connection refused on `localhost:18060` | `xiaohongshu-mcp` not running | Start the binary or `go run .` |
| Connection refused inside Docker | `localhost` resolves inside container | Use `host.docker.internal:18060` |
| 0 tools returned by `List Tools` | Service started but MCP server not initialized | Check server logs |
| Auth/cookie errors on tool calls | No valid session | Run `go run cmd/login/main.go` |

Sources: [examples/cherrystudio/README.md:24-39](), [examples/anythingLLM/readme.md:26-41]()

---

# Page: Available MCP Tools

# Available MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_handlers.go](mcp_handlers.go)
- [mcp_server.go](mcp_server.go)

</details>



This document provides a comprehensive reference for all 13 MCP (Model Context Protocol) tools exposed by the `xiaohongshu-mcp` service. These tools enable AI clients to interact with Xiaohongshu platform functionality through standardized MCP interfaces.

For information about configuring AI clients to use these tools, see page 5.1. For details about the underlying MCP protocol implementation, see page 3.1.

## Tool Categories and Overview

The `xiaohongshu-mcp` service exposes 13 MCP tools organized into five functional categories. All tools are registered in `registerTools` inside [mcp_server.go:155-443]().

**All 13 Tools by Category**

```mermaid
graph TB
    subgraph "Authentication (3)"
        T1["check_login_status"]
        T2["get_login_qrcode"]
        T3["delete_cookies"]
    end
    subgraph "Publishing (2)"
        T4["publish_content"]
        T5["publish_with_video"]
    end
    subgraph "Discovery (3)"
        T6["list_feeds"]
        T7["search_feeds"]
        T8["get_feed_detail"]
    end
    subgraph "Engagement (4)"
        T9["post_comment_to_feed"]
        T10["reply_comment_in_feed"]
        T11["like_feed"]
        T12["favorite_feed"]
    end
    subgraph "User (1)"
        T13["user_profile"]
    end
```

**Tool Registration to Handler Mapping**

Each tool is registered via `mcp.AddTool` and dispatches to a handler method on `AppServer`, which then calls `XiaohongshuService`.

```mermaid
graph LR
    subgraph "registerTools() in mcp_server.go"
        R1["check_login_status"]
        R2["get_login_qrcode"]
        R3["delete_cookies"]
        R4["publish_content"]
        R5["publish_with_video"]
        R6["list_feeds"]
        R7["search_feeds"]
        R8["get_feed_detail"]
        R9["post_comment_to_feed"]
        R10["reply_comment_in_feed"]
        R11["like_feed"]
        R12["favorite_feed"]
        R13["user_profile"]
    end
    subgraph "AppServer handlers in mcp_handlers.go"
        H1["handleCheckLoginStatus"]
        H2["handleGetLoginQrcode"]
        H3["handleDeleteCookies"]
        H4["handlePublishContent"]
        H5["handlePublishVideo"]
        H6["handleListFeeds"]
        H7["handleSearchFeeds"]
        H8["handleGetFeedDetail"]
        H9["handlePostComment"]
        H10["handleReplyComment"]
        H11["handleLikeFeed"]
        H12["handleFavoriteFeed"]
        H13["handleUserProfile"]
    end
    R1 --> H1
    R2 --> H2
    R3 --> H3
    R4 --> H4
    R5 --> H5
    R6 --> H6
    R7 --> H7
    R8 --> H8
    R9 --> H9
    R10 --> H10
    R11 --> H11
    R12 --> H12
    R13 --> H13
```

Sources: [mcp_server.go:155-443](), [mcp_handlers.go:31-455]()

## ToolAnnotations — Read-Only vs Destructive

Every tool is annotated via `mcp.ToolAnnotations` to indicate its safety profile. Read-only tools do not mutate platform state; destructive tools do.

| Annotation | `ReadOnlyHint` | `DestructiveHint` | Tools |
|---|---|---|---|
| Read-only | `true` | — | `check_login_status`, `get_login_qrcode`, `list_feeds`, `search_feeds`, `get_feed_detail`, `user_profile` |
| Destructive | — | `true` | `delete_cookies`, `publish_content`, `publish_with_video`, `post_comment_to_feed`, `reply_comment_in_feed`, `like_feed`, `favorite_feed` |

The `boolPtr` helper [mcp_server.go:14]() is used to pass pointer values for `DestructiveHint` and `ReadOnlyHint` during registration.

Sources: [mcp_server.go:155-443]()

## xsec_token Dependency Chain

Several tools require both a `feed_id` and an `xsec_token`. These values are only available from the output of `list_feeds` or `search_feeds`. This creates an implicit prerequisite chain:

```mermaid
graph LR
    A["list_feeds\nor search_feeds"] -->|"provides feed_id + xsec_token"| B["get_feed_detail"]
    A -->|"provides feed_id + xsec_token"| C["post_comment_to_feed"]
    A -->|"provides feed_id + xsec_token"| D["reply_comment_in_feed"]
    A -->|"provides feed_id + xsec_token"| E["like_feed"]
    A -->|"provides feed_id + xsec_token"| F["favorite_feed"]
    A -->|"provides user_id + xsec_token"| G["user_profile"]
    B -->|"provides comment_id / user_id"| D
```

`reply_comment_in_feed` additionally requires either a `comment_id` or `user_id`, which come from the comment list in a `get_feed_detail` response.

Sources: [mcp_server.go:56-101](), [mcp_handlers.go:270-455]()

## Authentication Tools

### check_login_status
**Purpose**: Verifies the current authentication status with Xiaohongshu platform.
**Parameters**: None.
**Annotation**: `ReadOnlyHint: true`.
**Handler**: `handleCheckLoginStatus` [mcp_handlers.go:31-59]().

### get_login_qrcode
**Purpose**: Generates a QR code for mobile app authentication.
**Parameters**: None.
**Annotation**: `ReadOnlyHint: true`.
**Returns**: Base64-encoded PNG image and timeout information.
**Handler**: `handleGetLoginQrcode` [mcp_handlers.go:63-99]().

### delete_cookies
**Purpose**: Deletes the local `cookies.json` file, resetting login state.
**Parameters**: None.
**Annotation**: `DestructiveHint: true`.
**Handler**: `handleDeleteCookies` [mcp_handlers.go:102-121]().

Sources: [mcp_server.go:157-200](), [mcp_handlers.go:31-121]()

## Content Publishing Tools

### publish_content
**Purpose**: Publishes image-and-text content.
**Args struct**: `PublishContentArgs` [mcp_server.go:19-28]().
**Annotation**: `DestructiveHint: true`.
**Handler**: `handlePublishContent` [mcp_handlers.go:124-195]().

| Parameter | Type | Required | Description |
|---|---|---|---|
| `title` | string | ✅ | Post title (max 20 chars). |
| `content` | string | ✅ | Post body text. |
| `images` | `[]string` | ✅ | HTTP URLs or absolute local paths. |
| `tags` | `[]string` | ➖ | Hashtag labels. |
| `schedule_at`| string | ➖ | ISO8601 datetime for scheduling. |
| `is_original`| bool | ➖ | Declare as original content. |
| `visibility` | string | ➖ | `公开可见`, `仅自己可见`, `仅互关好友可见`. |
| `products` | `[]string` | ➖ | Product keywords for tagging. |

### publish_with_video
**Purpose**: Publishes a single local video file.
**Args struct**: `PublishVideoArgs` [mcp_server.go:31-39]().
**Annotation**: `DestructiveHint: true`.
**Handler**: `handlePublishVideo` [mcp_handlers.go:198-267]().

Sources: [mcp_server.go:19-39](), [mcp_handlers.go:124-267]()

## Content Discovery Tools

### list_feeds
**Purpose**: Retrieves the homepage recommendation feed.
**Parameters**: None.
**Annotation**: `ReadOnlyHint: true`.
**Handler**: `handleListFeeds` [mcp_handlers.go:270-290]().

### search_feeds
**Purpose**: Searches content by keyword with optional filters.
**Args struct**: `SearchFeedsArgs` [mcp_server.go:42-45]().
**Annotation**: `ReadOnlyHint: true`.
**Handler**: `handleSearchFeeds` [mcp_handlers.go:293-317]().

**FilterOption fields** [mcp_server.go:48-54]():
`sort_by` (Comprehensive/Latest/etc.), `note_type` (Video/Image), `publish_time`, `search_scope`, `location`.

### get_feed_detail
**Purpose**: Retrieves full post data including comments.
**Args struct**: `FeedDetailArgs` [mcp_server.go:57-65]().
**Annotation**: `ReadOnlyHint: true`.
**Handler**: `handleGetFeedDetail` [mcp_handlers.go:320-369]().

Sources: [mcp_server.go:42-65](), [mcp_handlers.go:270-369]()

## Engagement Tools

### post_comment_to_feed
**Purpose**: Posts a top-level comment.
**Args struct**: `PostCommentArgs` [mcp_server.go:74-78]().
**Annotation**: `DestructiveHint: true`.
**Handler**: `handlePostComment` [mcp_handlers.go:392-411]().

### reply_comment_in_feed
**Purpose**: Replies to a specific comment.
**Args struct**: `ReplyCommentArgs` [mcp_server.go:81-87]().
**Annotation**: `DestructiveHint: true`.
**Handler**: `handleReplyComment` [mcp_handlers.go:414-441]().
**Requirement**: Must provide `comment_id` or `user_id`.

### like_feed / favorite_feed
**Purpose**: Interaction toggles.
**Args structs**: `LikeFeedArgs` [mcp_server.go:90-94](), `FavoriteFeedArgs` [mcp_server.go:97-101]().
**Annotation**: `DestructiveHint: true`.
**Handlers**: `handleLikeFeed` [mcp_handlers.go:468-487](), `handleFavoriteFeed` [mcp_handlers.go:490-509]().

Sources: [mcp_server.go:74-101](), [mcp_handlers.go:392-509]()

## User Tools

### user_profile
**Purpose**: Retrieves user statistics and their post list.
**Args struct**: `UserProfileArgs` [mcp_server.go:68-71]().
**Annotation**: `ReadOnlyHint: true`.
**Handler**: `handleUserProfile` [mcp_handlers.go:372-389]().

Sources: [mcp_server.go:68-71](), [mcp_handlers.go:372-389]()

## Internal Data Flow

All tools wrap their handlers with `withPanicRecovery` [mcp_server.go:122-152](), which catches any panics and returns an `mcp.CallToolResult` with `IsError: true`.

The conversion from internal results to MCP SDK results is handled by `convertToMCPResult` [mcp_server.go:446-474]().

```mermaid
graph LR
    subgraph "Internal Structure"
        A["MCPToolResult"]
        B["MCPContent (text/image)"]
    end
    subgraph "MCP SDK Output"
        C["mcp.CallToolResult"]
        D["mcp.TextContent"]
        E["mcp.ImageContent"]
    end
    A -->|"convertToMCPResult"| C
    B -->|"Type: text"| D
    B -->|"Type: image (base64 decode)"| E
```

Sources: [mcp_server.go:122-152](), [mcp_server.go:446-474]()

---

# Page: Browser Automation

# Browser Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser/browser.go](browser/browser.go)
- [cmd/login/main.go](cmd/login/main.go)
- [configs/browser.go](configs/browser.go)
- [configs/username.go](configs/username.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [xiaohongshu/publish_test.go](xiaohongshu/publish_test.go)

</details>



## Purpose and Scope

The browser automation system is the core technical layer enabling `xiaohongshu-mcp` to interact with the Xiaohongshu web platform. It provides headless Chrome control for content publishing, feed retrieval, search, and authentication workflows.

**Why browser automation instead of direct API calls:** Xiaohongshu does not expose public APIs for content management or publishing. All interactions must go through the web interface. Browser automation allows the service to simulate user actions faithfully, including session authentication via cookies, file uploads, and JavaScript-driven page interactions. All platform operations are implemented as "Actions" that receive a `*rod.Page` to perform their work.

Sources: [browser/browser.go:1-10](), [cmd/login/main.go:22-30](), [xiaohongshu/publish_test.go:17-23]()

## Technical Architecture

The system is built on a multi-layered architecture that combines the **Rod** browser automation framework with **Stealth** anti-fingerprinting. It uses a wrapper, `xpzouying/headless_browser`, to simplify configuration.

### Core Technology Stack

The stack transitions from high-level business logic to low-level browser control.

**Dependency stack layers:**

```mermaid
graph TB
    subgraph "xiaohongshu/ Action Layer"
        XHSService["XiaohongshuService\n(service.go)"]
        PublishAction["NewPublishImageAction(page *rod.Page)"]
        LoginAction["NewLogin(page *rod.Page)"]
    end

    subgraph "browser/ Package"
        NewBrowser["NewBrowser(headless bool, ...Option)"]
        WithBinPath["WithBinPath(binPath string)"]
        maskProxy["maskProxyCredentials(proxyURL)"]
    end

    subgraph "xpzouying/headless_browser Wrapper"
        HBNew["headless_browser.New(opts...)"]
        HBBrowser["headless_browser.Browser"]
        HBWithProxy["WithProxy(proxy)"]
        HBWithCookies["WithCookies(data)"]
    end

    subgraph "go-rod/rod + go-rod/stealth"
        RodBrowser["rod.Browser"]
        RodPage["rod.Page"]
        StealthInject["stealth.Inject(page)"]
    end

    subgraph "Chrome/Chromium"
        ChromeBin["Chrome Binary\n(ROD_BROWSER_BIN)"]
        CDP["Chrome DevTools Protocol"]
    end

    XHSService --> NewBrowser
    PublishAction --> RodPage
    LoginAction --> RodPage

    NewBrowser --> WithBinPath
    NewBrowser --> maskProxy
    NewBrowser --> HBNew

    HBNew --> HBBrowser
    HBNew --> HBWithProxy
    HBNew --> HBWithCookies

    HBBrowser --> RodBrowser
    RodBrowser --> StealthInject
    RodBrowser --> RodPage
    RodBrowser --> CDP
    CDP --> ChromeBin
```

Sources: [go.mod:8-14](), [browser/browser.go:38-69](), [xiaohongshu/publish_test.go:17-23]()

### Browser Factory and Initialization

`NewBrowser` in `browser/browser.go` is the factory function for all browser instances. It uses a functional option pattern to configure the instance.

**`NewBrowser` initialization flow:**

```mermaid
graph TD
    Start["NewBrowser(headless bool, options ...Option)"]
    Start --> ApplyCfg["apply browserConfig via Option funcs"]
    ApplyCfg --> BuildOpts["build []headless_browser.Option"]

    BuildOpts --> AddHeadless["WithHeadless(headless)"]
    
    BuildOpts --> CheckBin["cfg.binPath != ''"]
    CheckBin --> |"Yes"| AddBin["WithChromeBinPath(cfg.binPath)"]

    BuildOpts --> CheckProxy["os.Getenv('XHS_PROXY')"]
    CheckProxy --> |"Set"| MaskLog["maskProxyCredentials(proxy)"]
    MaskLog --> AddProxy["WithProxy(proxy)"]

    BuildOpts --> GetPath["cookies.GetCookiesFilePath()"]
    GetPath --> NewLoader["cookies.NewLoadCookie(path)"]
    NewLoader --> TryLoad["cookieLoader.LoadCookies()"]
    TryLoad --> |"Success"| AddCookies["WithCookies(string(data))"]

    AddCookies --> Create["headless_browser.New(opts...)"]
    Create --> Return["*headless_browser.Browser"]
```

Sources: [browser/browser.go:38-69]()

### Configuration Options

The system supports several configuration mechanisms through environment variables and functional options.

| Configuration | Mechanism | Source | Role |
|---|---|---|---|
| **Headless Mode** | `headless` parameter | `configs.IsHeadless()` | Toggles UI visibility (Login requires `false`) |
| **Chrome Binary** | `WithBinPath` / `ROD_BROWSER_BIN` | `configs.GetBinPath()` | Overrides auto-downloaded browser path |
| **HTTP Proxy** | `XHS_PROXY` env var | `os.Getenv("XHS_PROXY")` | Routes traffic through proxy; credentials masked in logs |
| **Cookie Path** | `COOKIES_PATH` env var | `cookies.GetCookiesFilePath()` | Defines where session data is stored/read |

Sources: [browser/browser.go:12-22](), [browser/browser.go:47-55](), [configs/browser.go:1-24]()

## Authentication and Cookie Injection

Authentication is decoupled from the main service. The `xiaohongshu-login` binary captures cookies, which are then injected into the browser instances used by the MCP server.

### Cookie Injection Flow

**Lifecycle from capture to injection:**

```mermaid
sequenceDiagram
    participant Login as "cmd/login/main.go"
    participant Rod as "rod.Browser / Page"
    participant Disk as "cookies.json"
    participant MCP as "browser.NewBrowser()"
    participant HB as "headless_browser"

    Login->>Rod: Perform QR Login
    Login->>Rod: page.Browser().GetCookies()
    Rod-->>Login: []*proto.NetworkCookie
    Login->>Disk: SaveCookies(jsonData)
    
    Note over Disk: Path: cookies.GetCookiesFilePath()

    MCP->>Disk: LoadCookies()
    Disk-->>MCP: jsonData
    MCP->>HB: WithCookies(jsonData)
    HB->>Rod: Inject cookies into new session
```

Sources: [cmd/login/main.go:66-79](), [browser/browser.go:58-66]()

## Operational Patterns

### Per-Method Lifecycle

Every interaction with Xiaohongshu follows a strict lifecycle to ensure resources are cleaned up and sessions are fresh.

1.  **Initialize Browser:** Call `browser.NewBrowser` with global config [browser/browser.go:38-69]().
2.  **Create Page:** Spawn a new `*rod.Page` [xiaohongshu/publish_test.go:20-21]().
3.  **Initialize Action:** Pass the page to an action constructor (e.g., `NewPublishImageAction(page)`) [xiaohongshu/publish_test.go:23]().
4.  **Execute:** Call the action's method (e.g., `action.Publish(...)`) [xiaohongshu/publish_test.go:26-30]().
5.  **Cleanup:** Defer `b.Close()` and `page.Close()` [xiaohongshu/publish_test.go:18-21]().

### Anti-Fingerprinting (Stealth)

The system utilizes `go-rod/stealth` to bypass basic bot detection. This is integrated into the `xpzouying/headless_browser` wrapper. It modifies the browser's environment to appear as a standard user agent, masking properties like `navigator.webdriver`.

Sources: [go.mod:28](), [browser/browser.go:68]()

### Proxy Handling

Proxies are loaded from the `XHS_PROXY` environment variable. To prevent leaking sensitive information in logs, the `maskProxyCredentials` function is used to redact usernames and passwords before the proxy URL is printed to the console.

Sources: [browser/browser.go:25-36](), [browser/browser.go:52-55]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tag-release.yml](.github/workflows/tag-release.yml)
- [Dockerfile](Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



This document covers the deployment options and infrastructure for the xiaohongshu-mcp system, including automated build pipelines, distribution methods, and runtime deployment scenarios. For detailed Docker deployment instructions, see [Docker Deployment](#7.1). For system service configuration, see [System Service Setup](#7.2). For CI/CD pipeline details, see [CI/CD and Release Process](#7.3).

## Deployment Architecture Overview

The xiaohongshu-mcp system supports multiple deployment patterns designed for different use cases, from local development to production service deployment.

### Deployment Options Matrix

| Deployment Method | Use Case | Platform Support | Service Management |
|-------------------|----------|------------------|-------------------|
| Pre-compiled Binaries | Quick setup, testing | macOS, Windows, Linux | Manual or system service |
| Docker Container | Production, isolation | Linux, macOS, Windows | Docker Compose, orchestration |
| Source Compilation | Development, customization | Any Go-supported platform | Manual or system service |
| System Service | Background operation | macOS (launchctl), Linux (systemd) | Automatic startup |

### Core Deployment Components

```mermaid
graph TB
    subgraph "Build Pipeline"
        AutoBuild["Automated Build<br/>.github/workflows/release.yml"]
        ManualRelease["Manual Release<br/>.github/workflows/tag-release.yml"]
        MultiPlatform["Multi-platform Builds<br/>macOS/Windows/Linux"]
    end
    
    subgraph "Distribution Artifacts"
        MainBinary["xiaohongshu-mcp-*<br/>Main MCP Service"]
        LoginTool["xiaohongshu-login-*<br/>Authentication Tool"]
        PackagedRelease["Compressed Archives<br/>.tar.gz/.zip"]
    end
    
    subgraph "Runtime Deployment"
        DirectExecution["Direct Binary Execution<br/>./xiaohongshu-mcp-*"]
        SystemService["Background Service<br/>launchctl/systemd"]
        DockerContainer["Container Deployment<br/>Docker/Compose"]
    end
    
    subgraph "Dependencies"
        ChromeBrowser["Chrome Browser<br/>google-chrome-stable"]
        CookieStorage["Cookie Storage<br/>COOKIES_PATH"]
        DataVolumes["Data Persistence<br/>./data/ /app/images"]
    end
    
    AutoBuild --> PackagedRelease
    ManualRelease --> PackagedRelease
    MultiPlatform --> MainBinary
    MultiPlatform --> LoginTool
    
    PackagedRelease --> DirectExecution
    PackagedRelease --> SystemService
    PackagedRelease --> DockerContainer
    
    DockerContainer --> ChromeBrowser
    DockerContainer --> DataVolumes
    DockerContainer --> CookieStorage
```

**Sources:** [.github/workflows/release.yml:1-168](), [.github/workflows/tag-release.yml:1-161](), [Dockerfile:16-85](), [docker/docker-compose.yml:1-18]()

## Build and Release Pipeline

The system uses GitHub Actions for automated builds and releases, supporting both continuous deployment and manual versioned releases.

### Automated Build Workflow

```mermaid
graph LR
    subgraph "Trigger Conditions"
        PushMain["Push to main<br/>paths-ignore filters"]
        ManualDispatch["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "Build Process"
        GoSetup["Set up Go 1.24<br/>actions/setup-go@v4"]
        VersionGen["Generate version<br/>vYYYY.MM.DD.HHMM-SHA"]
        MultiplatformBuild["Multi-platform Build<br/>CGO_ENABLED=0"]
    end
    
    subgraph "Platform Targets"
        DarwinARM64["darwin-arm64<br/>Apple Silicon"]
        DarwinAMD64["darwin-amd64<br/>Intel Mac"]
        WindowsAMD64["windows-amd64<br/>.exe"]
        LinuxAMD64["linux-amd64<br/>Static binary"]
        LinuxARM64["linux-arm64<br/>Static binary"]
    end
    
    subgraph "Packaging"
        TarGZ["tar.gz archives<br/>Unix platforms"]
        ZipFile["zip archive<br/>Windows platform"]
    end
    
    subgraph "Release Management"
        CleanOld["Clean old releases<br/>Keep 10 latest"]
        CreateRelease["Create GitHub Release<br/>softprops/action-gh-release"]
    end
    
    PushMain --> GoSetup
    ManualDispatch --> GoSetup
    GoSetup --> VersionGen
    VersionGen --> MultiplatformBuild
    
    MultiplatformBuild --> DarwinARM64
    MultiplatformBuild --> DarwinAMD64
    MultiplatformBuild --> WindowsAMD64
    MultiplatformBuild --> LinuxAMD64
    MultiplatformBuild --> LinuxARM64
    
    DarwinARM64 --> TarGZ
    DarwinAMD64 --> TarGZ
    LinuxAMD64 --> TarGZ
    LinuxARM64 --> TarGZ
    WindowsAMD64 --> ZipFile
    
    TarGZ --> CleanOld
    ZipFile --> CleanOld
    CleanOld --> CreateRelease
```

**Sources:** [.github/workflows/release.yml:31-118](), [.github/workflows/release.yml:56-79]()

### Binary Build Configuration

The build process creates statically linked binaries to avoid runtime dependencies (GLIBC issues):

| Platform | GOOS | GOARCH | CGO_ENABLED | Output Pattern |
|----------|------|--------|-------------|----------------|
| macOS Apple Silicon | `darwin` | `arm64` | `0` | `xiaohongshu-mcp-darwin-arm64` |
| macOS Intel | `darwin` | `amd64` | `0` | `xiaohongshu-mcp-darwin-amd64` |
| Windows x64 | `windows` | `amd64` | `0` | `xiaohongshu-mcp-windows-amd64.exe` |
| Linux x64 | `linux` | `amd64` | `0` | `xiaohongshu-mcp-linux-amd64` |
| Linux ARM64 | `linux` | `arm64` | `0` | `xiaohongshu-mcp-linux-arm64` |

Each platform builds both the main service and the login tool:
- Main service: `xiaohongshu-mcp-*` [ .github/workflows/release.yml:61 ]()
- Login tool: `xiaohongshu-login-*` [ .github/workflows/release.yml:62 ]()

**Sources:** [.github/workflows/release.yml:56-79](), [.github/workflows/tag-release.yml:49-71]()

## Distribution Methods

### GitHub Releases

Automated releases use timestamp-based versioning:
```
v{YYYY}.{MM}.{DD}.{HHMM}-{commit-sha}
```
[ .github/workflows/release.yml:50-52 ]()

Manual releases use semantic versioning (e.g., `v1.0.0`) and generate a changelog from the previous tag. [ .github/workflows/tag-release.yml:31-91 ]()

### Package Contents

Each release package contains:
- `xiaohongshu-mcp-*`: Main MCP service binary
- `xiaohongshu-login-*`: Authentication helper tool
[ .github/workflows/release.yml:133-135 ]()

### Download Selection Guide

```mermaid
graph TD
    UserSystem["User's System"]
    
    UserSystem --> MacCheck{"macOS?"}
    UserSystem --> WinCheck{"Windows?"}
    UserSystem --> LinuxCheck{"Linux?"}
    
    MacCheck -->|Yes| MacArch{"Apple Silicon?"}
    MacArch -->|Yes| DarwinARM64["xiaohongshu-mcp-darwin-arm64.tar.gz"]
    MacArch -->|No| DarwinAMD64["xiaohongshu-mcp-darwin-amd64.tar.gz"]
    
    WinCheck -->|Yes| WindowsPackage["xiaohongshu-mcp-windows-amd64.zip"]
    
    LinuxCheck -->|Yes| LinuxArch{"ARM64?"}
    LinuxArch -->|Yes| LinuxARM64["xiaohongshu-mcp-linux-arm64.tar.gz"]
    LinuxArch -->|No| LinuxAMD64["xiaohongshu-mcp-linux-amd64.tar.gz"]
```

**Sources:** [.github/workflows/release.yml:126-131](), [.github/workflows/tag-release.yml:111-125]()

## Runtime Deployment Scenarios

### Direct Binary Execution

Simplest deployment for testing and development:

```bash
# 1. Extract package (macOS/Linux)
tar xzf xiaohongshu-mcp-darwin-arm64.tar.gz

# 2. Run login tool to generate cookies.json
./xiaohongshu-login-darwin-arm64

# 3. Start MCP service
./xiaohongshu-mcp-darwin-arm64
```
[ .github/workflows/release.yml:139-151 ]()

### Production Service Deployment

For production environments, the service should run as a background process. The Docker deployment is the recommended production path.

```mermaid
graph TB
    subgraph "Service Initialization"
        ServiceStart["Service Start Command"]
        DepCheck["Dependency Check<br/>google-chrome-stable"]
        ConfigLoad["Load Configuration<br/>ROD_BROWSER_BIN / COOKIES_PATH"]
    end
    
    subgraph "Runtime Environment"
        HTTPServer["HTTP Server<br/>Port 18060"]
        MCPEndpoint["MCP Endpoint<br/>/mcp"]
        APIEndpoint["API Endpoint<br/>/api/v1"]
    end
    
    subgraph "Persistence Layer"
        CookieStore["Cookie Storage<br/>/app/data/cookies.json"]
        DataDirectory["Data Volume<br/>./data"]
        ImageDirectory["Image Volume<br/>./images"]
    end
    
    subgraph "Browser Automation"
        ChromeInstall["Chrome Package<br/>apt-get install"]
        ProxyConfig["Proxy Support<br/>XHS_PROXY"]
    end
    
    ServiceStart --> DepCheck
    DepCheck --> ConfigLoad
    ConfigLoad --> HTTPServer
    
    HTTPServer --> MCPEndpoint
    HTTPServer --> APIEndpoint
    
    HTTPServer --> CookieStore
    HTTPServer --> DataDirectory
    HTTPServer --> ImageDirectory
    
    DepCheck --> ChromeInstall
    ConfigLoad --> ProxyConfig
```

**Sources:** [Dockerfile:16-85](), [docker/docker-compose.yml:11-18](), [docker/README.md:95-121]()

### Environment Requirements

| Component | Requirement | Configuration |
|-----------|-------------|---------------|
| Chrome Browser | Stable version required | `ROD_BROWSER_BIN` [ Dockerfile:81 ]() |
| Network Access | Internet + Optional Proxy | `XHS_PROXY` [ docker/README.md:97 ]() |
| Storage Space | Persistent volumes | `./data`, `./images` [ docker/docker-compose.yml:12-13 ]() |
| Port | TCP 18060 | `EXPOSE 18060` [ Dockerfile:83 ]() |
| Authentication | Valid cookies.json | `COOKIES_PATH` [ docker/docker-compose.yml:16 ]() |

### Service Configuration Options

The service can be configured through command-line flags and environment variables:

- **Headless mode**: `-headless=false` for visible browser (binary execution only). [ .github/workflows/tag-release.yml:137 ]()
- **Port**: Default `18060`. [ docker/docker-compose.yml:18 ]()
- **Proxy**: Supports HTTP/HTTPS/SOCKS5 via `XHS_PROXY`. [ docker/README.md:113 ]()
- **Data paths**: Custom paths for cookies and local image publishing. [ docker/README.md:7-9 ]()

**Sources:** [docker/README.md:1-138](), [docker/docker-compose.yml:1-18]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/aliyun-docker-release.yml](.github/workflows/aliyun-docker-release.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.arm64](Dockerfile.arm64)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



This document covers the complete Docker deployment process for the `xiaohongshu-mcp` service, including container setup, volume configuration, and post-deployment verification.

## Overview

The Docker deployment provides a containerized environment for running `xiaohongshu-mcp` with pre-bundled Google Chrome (AMD64) or Chromium (ARM64). The `./data` and `./images` host directories are mounted into the container to persist cookies and media files across restarts. MCP clients connect to the service on port `18060`.

Two Dockerfiles exist to support different architectures:

| File | Target Arch | Browser |
|------|-------------|---------|
| `Dockerfile` | `linux/amd64` | `google-chrome-stable` (installed at `/usr/bin/google-chrome`) |
| `Dockerfile.arm64` | `linux/arm64` | Chromium (auto-downloaded by `go-rod` from Playwright CDN on first run) |

**Sources:** [Dockerfile:1-86](), [Dockerfile.arm64:1-88](), [docker/README.md:1-9]()

## Container Architecture

The following diagram illustrates the relationship between the host filesystem, the Docker container layers, and the internal browser automation stack.

Title: Docker Deployment Architecture
```mermaid
graph TB
    subgraph "Host System"
        HostData["./data<br/>(Host Directory)"]
        HostImages["./images<br/>(Host Directory)"]
        HostPort["localhost:18060<br/>(Host Port)"]
    end
    
    subgraph "Docker Container: xiaohongshu-mcp"
        subgraph "Application Layer"
            MCPApp["./app<br/>(Go Binary)"]
            MCPService["MCP Server<br/>Port 18060"]
            HTTPService["Gin HTTP API<br/>Port 18060"]
        end
        
        subgraph "Browser Dependencies"
            ChromeBin["/usr/bin/google-chrome<br/>(Headless Browser)"]
            ChromeDeps["Chrome Dependencies<br/>(Graphics Libraries)"]
            ChineseFonts["fonts-liberation<br/>(Ubuntu Packages)"]
        end
        
        subgraph "Mounted Volumes"
            ContainerData["/app/data<br/>(Cookie Storage)"]
            ContainerImages["/app/images<br/>(Media Files)"]
        end
        
        subgraph "Environment Variables"
            BrowserBin["ROD_BROWSER_BIN<br/>=/usr/bin/google-chrome"]
            CookiesPath["COOKIES_PATH<br/>=/app/data/cookies.json"]
        end
    end
    
    subgraph "External Clients"
        MCPInspector["MCP Inspector<br/>(Testing Tool)"]
        AIClients["AI Clients<br/>(Claude, Cursor, etc.)"]
    end
    
    %% Volume mounts
    HostData --> ContainerData
    HostImages --> ContainerImages
    
    %% Port mapping
    HostPort --> MCPService
    HostPort --> HTTPService
    
    %% Application dependencies
    MCPApp --> ChromeBin
    MCPApp --> ContainerData
    MCPApp --> ContainerImages
    ChromeBin --> ChromeDeps
    ChromeBin --> ChineseFonts
    
    %% Environment configuration
    BrowserBin --> ChromeBin
    CookiesPath --> ContainerData
    
    %% External connections
    MCPInspector --> HostPort
    AIClients --> HostPort
```

**Sources:** [Dockerfile:15-86](), [docker/docker-compose.yml:1-18](), [docker/README.md:1-96]()

## Docker Image Options

### Pre-built Images (Recommended)

| Registry | Pull Command | Recommended For |
|----------|-------------|-----------------|
| Docker Hub (AMD64) | `docker pull xpzouying/xiaohongshu-mcp` | International users |
| Alibaba Cloud (AMD64) | `docker pull crpi-hocnvtkomt7w9v8t.cn-beijing.personal.cr.aliyuncs.com/xpzouying/xiaohongshu-mcp` | China users (faster) |
| Docker Hub (ARM64) | `docker pull xpzouying/xiaohongshu-mcp:latest-arm64` | ARM64 hosts (Apple Silicon, Raspberry Pi) |

Docker images are published via the `docker-release.yml` and `aliyun-docker-release.yml` GitHub Actions workflows, which perform cross-compilation for `linux/amd64` and `linux/arm64`.

**Sources:** [docker/README.md:10-31](), [.github/workflows/docker-release.yml:30-55](), [.github/workflows/aliyun-docker-release.yml:31-56]()

### Local Image Building

To build the image manually from the repository root:

```bash
# AMD64 (Standard)
docker build -t xpzouying/xiaohongshu-mcp .

# ARM64 (Apple Silicon / Raspberry Pi)
docker build -f Dockerfile.arm64 -t xpzouying/xiaohongshu-mcp:arm64 .
```

The build uses a two-stage process:
1.  **Builder Stage**: Uses `golang:1.24` to compile the static binary with `CGO_ENABLED=0`.
2.  **Runtime Stage**: Uses `ubuntu:22.04`, configures the `Asia/Shanghai` timezone, and installs `google-chrome-stable` (AMD64) or browser dependencies (ARM64).

**Sources:** [Dockerfile:1-85](), [Dockerfile.arm64:1-88](), [docker/README.md:32-41]()

## Docker Build Process Detail

Title: Docker Multi-Stage Build Pipeline
```mermaid
graph LR
    subgraph "BuilderStage [golang:1.24]"
        GoProxy["GOPROXY=goproxy.cn"]
        GoMod["go mod download"]
        GoBuild["CGO_ENABLED=0 go build -o /out/app"]
    end

    subgraph "RuntimeStage [ubuntu:22.04]"
        AptMirror["mirrors.aliyun.com APT mirror"]
        Chrome["google-chrome-stable\nat /usr/bin/google-chrome"]
        AppDir["WORKDIR /app"]
        ImagesDir["/app/images (chmod 777)"]
        EnvBin["ROD_BROWSER_BIN=/usr/bin/google-chrome"]
        EnvPort["EXPOSE 18060"]
        CMD["CMD [\"./app\"]"]
    end

    GoProxy --> GoMod --> GoBuild
    GoBuild -->|"COPY --from=builder /out/app ."| AppDir
    AptMirror --> Chrome --> AppDir --> ImagesDir --> EnvBin --> EnvPort --> CMD
```

**Sources:** [Dockerfile:1-86](), [Dockerfile.arm64:1-88]()

## Docker Compose Deployment

### Service Configuration

The `docker-compose.yml` simplifies volume management and environment configuration.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `image` | `xpzouying/xiaohongshu-mcp` | Pre-built Docker image |
| `container_name` | `xiaohongshu-mcp` | Container identifier |
| `restart` | `unless-stopped` | Automatic restart policy |
| `ports` | `18060:18060` | Maps host port to container service |
| `init` | `true` | Uses an init process to reap zombie browser processes |

**Sources:** [docker/docker-compose.yml:1-18]()

### Volume Mounts and Persistence

Critical volume mounts ensure data persistence:

```yaml
volumes:
  - ./data:/app/data      # Persistent cookie and session storage
  - ./images:/app/images  # Media file storage for publishing
```

**Warning**: If you are publishing local images, they must be copied to the host `./images/` directory. When calling the publishing tool via MCP, the file path must be specified as `/app/images/filename.jpg` (the path inside the container).

**Sources:** [docker/docker-compose.yml:11-13](), [docker/README.md:7-9]()

### Environment Variables

| Variable | Default in Compose | Purpose |
|----------|--------------------|---------|
| `ROD_BROWSER_BIN` | `/usr/bin/google-chrome` | Path to the browser binary for `go-rod` to use. |
| `COOKIES_PATH` | `/app/data/cookies.json` | Path where session cookies are stored. |
| `XHS_PROXY` | *(optional)* | HTTP/HTTPS/SOCKS5 proxy for browser traffic. |

**Sources:** [docker/docker-compose.yml:14-16](), [docker/README.md:95-121]()

## Container Lifecycle Commands

Manage the container using standard `docker compose` commands from the `docker/` directory:

```bash
# Start service in background
docker compose up -d

# View real-time logs
docker compose logs -f

# Stop the service
docker compose stop

# Update to latest version
docker compose pull && docker compose up -d

# Enter container shell
docker exec -it xiaohongshu-mcp bash
```

**Sources:** [docker/README.md:52-83]()

## Login Flow in Container

Since the container runs in headless mode, login is performed via the MCP tools using a client like **MCP-Inspector**.

Title: Containerized Login Sequence
```mermaid
sequenceDiagram
    participant Inspector as "MCP Inspector"
    participant Container as "xiaohongshu-mcp container"
    participant Chrome as "Headless Chrome"
    participant XHS as "Xiaohongshu Web"
    participant Mobile as "XHS Mobile App"

    Inspector->>Container: Call Tool: get_login_qrcode
    Container->>Chrome: Navigate to Login Page
    Chrome->>XHS: Request QR
    XHS-->>Chrome: QR Code Data
    Chrome-->>Container: QR Image
    Container-->>Inspector: Display QR Code
    Mobile->>XHS: Scan QR Code
    Inspector->>Container: Call Tool: check_login_status
    Container->>Chrome: Verify Session
    Chrome-->>Container: Login Success
    Container->>Container: Write /app/data/cookies.json
    Container-->>Inspector: Return Success
```

**Sources:** [docker/README.md:122-136](), [docker/docker-compose.yml:16]()

---

# Page: System Service Setup

# System Service Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/macos/readme.md](deploy/macos/readme.md)
- [deploy/macos/xhsmcp.fish](deploy/macos/xhsmcp.fish)
- [deploy/macos/xhsmcp.plist](deploy/macos/xhsmcp.plist)

</details>



This document covers running `xiaohongshu-mcp` as a persistent background service on macOS using `launchctl` and the provided `xhsmcp.plist` configuration, plus the optional `xhsmcp.fish` helper for Fish shell users.

For Docker-based deployment, see page 7.1. For CI/CD and release automation, see page 7.3.

## macOS Service Architecture Overview

The repository ships a ready-to-use macOS launchd configuration under `deploy/macos/`. Once installed, `launchctl` manages the process lifecycle — starting, stopping, and optionally restarting on crash.

**macOS service component layout:**

```mermaid
graph TB
    subgraph "deploy/macos/"
        plist["xhsmcp.plist\n(launchd config)"]
        fish["xhsmcp.fish\n(Fish shell helpers)"]
    end

    subgraph "launchd (macOS)"
        agents["~/Library/LaunchAgents/\nxhsmcp.plist (symlink)"]
        launchctl["launchctl\nstart / stop / list"]
    end

    subgraph "xiaohongshu-mcp Process"
        binary["xiaohongshu-mcp\nbinary (ProgramArguments)"]
        workdir["WorkingDirectory\ncontains cookies.json"]
        stdout["/tmp/xhsmcp.log\n(StandardOutPath)"]
        stderr["/tmp/xhsmcp.err\n(StandardErrorPath)"]
    end

    subgraph "Fish Functions (xhsmcp.fish)"
        fn_start["xhsmcp_start()"]
        fn_stop["xhsmcp_stop()"]
        fn_status["xhsmcp_status()"]
    end

    plist -->|"symlinked into"| agents
    agents --> launchctl
    launchctl -->|"manages"| binary
    binary --> workdir
    binary --> stdout
    binary --> stderr
    fish --> fn_start
    fish --> fn_stop
    fish --> fn_status
    fn_start -->|"launchctl start xhsmcp"| launchctl
    fn_stop -->|"launchctl stop xhsmcp"| launchctl
    fn_status -->|"launchctl list | grep xhsmcp"| launchctl
```

Sources: [deploy/macos/xhsmcp.plist:1-28](), [deploy/macos/readme.md:1-63](), [deploy/macos/xhsmcp.fish:1-43]()

## macOS Service Setup

The service is installed as a **user LaunchAgent** (not a system daemon), meaning it runs under the current user's account and does not require `sudo`.

### xhsmcp.plist Configuration

[deploy/macos/xhsmcp.plist:1-28]() defines the launchd job. Two placeholders must be replaced before use:

| Key | Required | Placeholder / Default | Description |
|-----|----------|-----------------------|-------------|
| `Label` | Yes | `xhsmcp` | Service identifier used with `launchctl` | [deploy/macos/xhsmcp.plist:5-6]() |
| `ProgramArguments` | Yes | `{二进制路径}` | Absolute path to the `xiaohongshu-mcp` binary | [deploy/macos/xhsmcp.plist:8-11]() |
| `WorkingDirectory` | Yes | `{工作路径}` | Directory that contains `cookies.json` | [deploy/macos/xhsmcp.plist:13-14]() |
| `RunAtLoad` | No | `false` | Start automatically when the plist is loaded | [deploy/macos/xhsmcp.plist:16-17]() |
| `KeepAlive` | No | `false` | Restart the process if it exits unexpectedly | [deploy/macos/xhsmcp.plist:19-20]() |
| `StandardOutPath` | No | `/tmp/xhsmcp.log` | File for stdout | [deploy/macos/xhsmcp.plist:22-23]() |
| `StandardErrorPath` | No | `/tmp/xhsmcp.err` | File for stderr | [deploy/macos/xhsmcp.plist:25-26]() |

The `WorkingDirectory` must be set to a path containing a valid `cookies.json` file [deploy/macos/readme.md:11](). The login tool (`xiaohongshu-login`) writes this file to `~/.xiaohongshu/cookies.json` by default; point `WorkingDirectory` accordingly. See page 2.2 for the authentication setup flow.

### Installation Steps

**Installation flow for macOS LaunchAgent:**

```mermaid
flowchart TD
    A["Edit deploy/macos/xhsmcp.plist"]
    B["Replace {二进制路径}\nwith absolute path to xiaohongshu-mcp binary"]
    C["Replace {工作路径}\nwith directory containing cookies.json"]
    D["Create symlink\nln -s {plist path} ~/Library/LaunchAgents/xhsmcp.plist"]
    E["Register with launchd\nlaunchctl load ~/Library/LaunchAgents/xhsmcp.plist"]
    F["Verify\nlaunchctl list | grep xhsmcp"]

    A --> B --> C --> D --> E --> F
```

Sources: [deploy/macos/readme.md:7-20](), [deploy/macos/xhsmcp.plist:1-28]()

### Service Management Commands

Once the plist is loaded, use `launchctl` commands directly or the Fish shell functions from [deploy/macos/xhsmcp.fish:1-43]():

| Action | `launchctl` command | Fish function |
|--------|---------------------|---------------|
| Start service | `launchctl start xhsmcp` | `xhsmcp_start` | [deploy/macos/xhsmcp.fish:5-7]() |
| Stop service | `launchctl stop xhsmcp` | `xhsmcp_stop` | [deploy/macos/xhsmcp.fish:1-3]() |
| Check status | `launchctl list \| grep xhsmcp` | `xhsmcp_status` | [deploy/macos/xhsmcp.fish:9-43]() |

The `xhsmcp_status` function in [deploy/macos/xhsmcp.fish:9-43]() detects the current state from the PID column in `launchctl list` output — a `-` means stopped, a numeric value means running [deploy/macos/xhsmcp.fish:14-16](). It then prompts interactively whether to start or stop accordingly.

**xhsmcp_status interactive flow:**

```mermaid
flowchart TD
    S["xhsmcp_status()"]
    Q["launchctl list | grep xhsmcp\nparse PID column"]
    R{"PID != \"-\"?"}
    RUN["Print: xhsmcp 正在运行 (PID: ...)"]
    STOP_Q["Prompt: stop service?"]
    STOPPED["Print: xhsmcp 未运行"]
    START_Q["Prompt: start service?"]
    DO_STOP["xhsmcp_stop()\nlaunchctl stop xhsmcp"]
    DO_START["xhsmcp_start()\nlaunchctl start xhsmcp"]
    CONFIRM_START["Re-check PID\nprint success or failure"]

    S --> Q --> R
    R -->|"yes"| RUN --> STOP_Q
    R -->|"no"| STOPPED --> START_Q
    STOP_Q -->|"yes"| DO_STOP
    START_Q -->|"yes"| DO_START --> CONFIRM_START
```

Sources: [deploy/macos/xhsmcp.fish:1-43](), [deploy/macos/readme.md:43-63]()

## Service Configuration Details

### Working Directory

The `WorkingDirectory` key in `xhsmcp.plist` sets the process working directory [deploy/macos/xhsmcp.plist:13-14](). The service reads `cookies.json` relative to this location. It also resolves the `./images/` and `./data/` paths from this directory when those features are used.

| Path | Role |
|------|------|
| `{WorkingDirectory}/cookies.json` | Session authentication (required) | [deploy/macos/readme.md:11]() |
| `{WorkingDirectory}/images/` | Local image staging for publish operations |
| `{WorkingDirectory}/data/` | Persistent operational data |

Sources: [deploy/macos/readme.md:11](), [deploy/macos/xhsmcp.plist:13-14]()

### Logging

Both log paths default to `/tmp/` and can be changed in `xhsmcp.plist`:

| Key | Default Path | Content |
|-----|-------------|---------|
| `StandardOutPath` | `/tmp/xhsmcp.log` | Normal operation output (startup messages, request traces) | [deploy/macos/xhsmcp.plist:22-23]() |
| `StandardErrorPath` | `/tmp/xhsmcp.err` | Error output (startup failures, panics) | [deploy/macos/xhsmcp.plist:25-26]() |

When troubleshooting a failed start, check `/tmp/xhsmcp.err` first [deploy/macos/xhsmcp.fish:35]().

Sources: [deploy/macos/xhsmcp.plist:22-26]()

### Restart and Auto-start Options

| Key | Default | Set to `true` to... |
|-----|---------|----------------------|
| `RunAtLoad` | `false` | Start the service automatically each time `launchctl load` runs (i.e., on user login if plist is in `LaunchAgents`) | [deploy/macos/xhsmcp.plist:16-17]() |
| `KeepAlive` | `false` | Have launchd restart the process automatically if it exits for any reason | [deploy/macos/xhsmcp.plist:19-20]() |

Sources: [deploy/macos/xhsmcp.plist:16-20]()

## Service Verification

After installation, verify the service is properly configured and operational:

1. **Service Registration**: Check if the service is registered with the system [deploy/macos/readme.md:39]().
2. **Process Status**: Verify the process is running and accessible [deploy/macos/xhsmcp.fish:14]().
3. **Endpoint Connectivity**: Test MCP and HTTP endpoints.
4. **Log Analysis**: Review log files for any startup errors [deploy/macos/xhsmcp.fish:35]().

```mermaid
graph LR
    verify_reg["launchctl list | grep xhsmcp"]
    verify_proc["Check PID != '-'"]
    verify_http["curl localhost:18060/api/v1/health"]
    verify_mcp["MCP client connection test"]
    verify_logs["Check /tmp/xhsmcp.log"]
    
    verify_reg --> verify_proc
    verify_proc --> verify_http
    verify_http --> verify_mcp
    verify_mcp --> verify_logs
```

Sources: [deploy/macos/readme.md:36-40](), [deploy/macos/xhsmcp.fish:14-42]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tag-release.yml](.github/workflows/tag-release.yml)

</details>



This document covers the automated build pipeline, release workflows, and deployment mechanisms for the `xiaohongshu-mcp` service. It details both the continuous integration process that runs on code changes and the manual release process for creating official versions.

For information about deployment options and configuration, see page 7.1 (Docker Deployment) and page 7.2 (System Service Setup). For development environment setup, see page 8.1 (Development Environment).

## CI/CD Pipeline Overview

The project implements a multi-workflow release strategy. Two produce binary releases (`release.yml` and `tag-release.yml`), while others handle specialized tasks like code review.

**Workflow summary:**

| Workflow file | Trigger | Tag format | Output | Platforms |
|---|---|---|---|---|
| `release.yml` | Push to `main` + `workflow_dispatch` | `vYYYY.MM.DD.HHMM-<sha>` | 5 `.tar.gz`/`.zip` packages | 5 |
| `tag-release.yml` | `workflow_dispatch` (manual) | User-supplied semver (e.g. `v1.0.0`) | 10 individual binaries | 5 |
| `claude-code-review.yml` | `pull_request` (open/sync) | N/A | Automated PR feedback | N/A |

**Diagram: Release Strategy and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Triggers (GitHub Events)"
        PushMain["push: main (path-filtered)"]
        Manual["workflow_dispatch"]
        PR["pull_request"]
    end

    subgraph "release.yml (Pre-release)"
        AutoBuild["Build and Release"]
        AutoVersion["v\${TIMESTAMP}-\${COMMIT_SHA}"]
        AutoCleanup["gh release delete (keep 10)"]
        AutoPkgs["5 .tar.gz / .zip packages"]
    end

    subgraph "tag-release.yml (Official Release)"
        TagBuild["Tag and Release"]
        SemverCheck["Validate semver + tag uniqueness"]
        Changelog["git log PREV_TAG..HEAD"]
        TagBins["10 individual binaries"]
    end

    subgraph "claude-code-review.yml"
        Review["anthropics/claude-code-action@v1"]
        ReviewPlugin["code-review@claude-code-plugins"]
    end

    PushMain --> AutoBuild
    Manual --> AutoBuild
    Manual --> TagBuild
    PR --> Review

    AutoBuild --> AutoVersion
    AutoVersion --> AutoCleanup
    AutoVersion --> AutoPkgs

    TagBuild --> SemverCheck
    SemverCheck --> Changelog
    Changelog --> TagBins
    
    Review --> ReviewPlugin
```

Sources: [.github/workflows/release.yml:1-168](), [.github/workflows/tag-release.yml:1-160](), [.github/workflows/claude-code-review.yml:1-45]()

## Automated Build Process

The automated build process triggers on every push to the `main` branch and produces timestamped development releases.

### Build Triggers and Conditions

The automated workflow (`release.yml`) runs when:
- Code is pushed to `main`, **excluding** changes to documentation, config, deploy, and asset paths [[.github/workflows/release.yml:3-25]]().
- A `workflow_dispatch` event is triggered manually [[.github/workflows/release.yml:26]]().

The excluded path prefixes include: `README.md`, `CLAUDE.md`, `.gitignore`, `Dockerfile`, `.github/**`, `assets/**`, `configs/**`, `cookies/**`, `docker/**`, `deploy/**`, `docs/**`, `examples/**` [[.github/workflows/release.yml:6-25]]().

**Diagram: `release.yml` — Version Generation and Environment**

```mermaid
graph LR
    subgraph "Environment Setup"
        Ubuntu["ubuntu-latest"]
        Go["actions/setup-go@v4\ngo-version: 1.24"]
        Checkout["actions/checkout@v4\nfetch-depth: 0"]
    end

    subgraph "Generate release name (id: version)"
        TS["date +%Y.%m.%d.%H%M"]
        SHA["git rev-parse --short HEAD"]
        VER["VERSION=v\${TIMESTAMP}-\${COMMIT_SHA}"]
        Out["GITHUB_OUTPUT: version"]
    end

    Ubuntu --> Go
    Go --> Checkout
    Checkout --> TS
    TS --> SHA
    SHA --> VER
    VER --> Out
```

Sources: [.github/workflows/release.yml:32-55]()

### Cross-Platform Compilation

Both workflows compile binaries for **5 platforms** using Go's cross-compilation. Each platform produces two binaries: the main MCP service (`xiaohongshu-mcp-*` from `.`) and the login utility (`xiaohongshu-login-*` from `./cmd/login`) [[.github/workflows/release.yml:58-78]]().

| Platform | `GOOS` | `GOARCH` | Binary suffix |
|---|---|---|---|
| macOS Apple Silicon | `darwin` | `arm64` | `-darwin-arm64` |
| macOS Intel | `darwin` | `amd64` | `-darwin-amd64` |
| Windows x64 | `windows` | `amd64` | `-windows-amd64.exe` |
| Linux x64 | `linux` | `amd64` | `-linux-amd64` |
| Linux ARM64 | `linux` | `arm64` | `-linux-arm64` |

**`CGO_ENABLED` Implementation:**
In the automated `release.yml`, `CGO_ENABLED=0` is explicitly set for all platforms to ensure static linking and avoid GLIBC dependency issues on various Linux distributions [[.github/workflows/release.yml:59-78]]().

Sources: [.github/workflows/release.yml:56-78](), [.github/workflows/tag-release.yml:49-70]()

### Packaging and Release Management

The automated pipeline bundles binaries into platform-specific archives and manages old release cleanup.

**Archive Structure:**
- **macOS/Linux**: `.tar.gz` archives created using `tar czf` [[.github/workflows/release.yml:83-87,93-96]]().
- **Windows**: `.zip` archive created using `zip` [[.github/workflows/release.yml:89-90]]().

**Cleanup Logic:**
The "Clean up old releases" step prevents release bloat by maintaining only the 10 most recent automated releases:
1. It identifies automated releases using the regex `^v[0-9]{4}\.[0-9]{2}\.[0-9]{2}\.[0-9]{4}-` [[.github/workflows/release.yml:101]]().
2. It uses `tail -n +11` to select all but the 10 newest [[.github/workflows/release.yml:101]]().
3. It executes `gh release delete "$release" --yes --cleanup-tag` for each identified old release [[.github/workflows/release.yml:106]]().

Sources: [.github/workflows/release.yml:80-110]()

## Manual Tagged Release Process (`tag-release.yml`)

The manual release workflow is triggered via `workflow_dispatch` and enforces strict semantic versioning.

### Version Validation and Metadata

The workflow validates the input version against a semver regex: `^v[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9\.]+)?$` [[.github/workflows/tag-release.yml:31]](). It also checks for tag collisions using `git rev-parse` [[.github/workflows/tag-release.yml:37]]().

**Changelog Generation:**
The workflow automatically extracts commit messages since the previous tag:
- It finds the last tag using `git describe --tags --abbrev=0` [[.github/workflows/tag-release.yml:76]]().
- It generates a list of commits in the format `- %s (%h)` [[.github/workflows/tag-release.yml:83]]().

**Prerelease Detection:**
The workflow automatically sets the `prerelease` flag on GitHub if the version string contains a hyphen (e.g., `v1.0.0-beta.1`) [[.github/workflows/tag-release.yml:99]]().

**Diagram: Manual Release Data Flow**

```mermaid
graph TB
    subgraph "Input Processing"
        InVer["inputs.version"]
        InNotes["inputs.release_notes"]
    end

    subgraph "Validation Logic"
        VFormat["Regex Validation"]
        VExist["Tag Existence Check"]
    end

    subgraph "Changelog Logic"
        GPrev["git describe --tags"]
        GLog["git log PREV..HEAD"]
    end

    subgraph "softprops/action-gh-release@v1"
        RName["name: Release \${version}"]
        RBody["body: notes + changelog"]
        RPre["prerelease: auto-detect"]
        RFiles["files: 10 binaries"]
    end

    InVer --> VFormat
    VFormat --> VExist
    VExist --> GPrev
    GPrev --> GLog
    GLog --> RBody
    InNotes --> RBody
    InVer --> RName
    InVer --> RPre
    RName & RBody & RPre --> RFiles
```

Sources: [.github/workflows/tag-release.yml:4-14](), [.github/workflows/tag-release.yml:28-43](), [.github/workflows/tag-release.yml:72-108]()

## AI-Assisted Development Workflows

The repository includes workflows specifically for integration with Claude Code.

### Automated Code Review
The `claude-code-review.yml` workflow triggers on PR events (`opened`, `synchronize`, etc.) [[.github/workflows/claude-code-review.yml:3-5]](). It uses the `anthropics/claude-code-action@v1` to perform automated reviews by calling the `code-review@claude-code-plugins` plugin [[.github/workflows/claude-code-review.yml:36-41]]().

### Interactive Claude Integration
The `claude.yml` workflow allows developers to interact with Claude via GitHub comments [[.github/workflows/claude.yml:4-11]](). It triggers when a comment contains the `@claude` handle [[.github/workflows/claude.yml:16-19]](). This workflow is granted `actions: read` permissions so Claude can inspect CI results on PRs [[.github/workflows/claude.yml:26,41]]().

Sources: [.github/workflows/claude-code-review.yml:1-45](), [.github/workflows/claude.yml:1-51]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DONATIONS.md](DONATIONS.md)
- [README_EN.md](README_EN.md)
- [donate/DONATIONS2025.md](donate/DONATIONS2025.md)
- [middleware.go](middleware.go)

</details>



This page serves as the high-level guide for contributing to the `xiaohongshu-mcp` project. It outlines the developer workflow, coding standards, and the testing strategies used to maintain the reliability of the MCP server and its browser automation capabilities.

For detailed instructions on setting up your environment, see [Development Environment](#8.1). For specifics on test implementations, see [Testing](#8.2).

## Contributor Workflow and Standards

The project follows a strict set of guidelines to ensure code quality and maintainability. Contributors are expected to follow a feature-branch workflow and adhere to specific formatting and review policies.

### Key Development Rules
*   **Code Formatting**: All Go source files must be formatted using `gofmt` after modifications [CLAUDE.md:5-5](), [CONTRIBUTING.md:53-53]().
*   **Review Policy**: The project enforces a two-gate review process: first a local review by the developer, followed by a remote Pull Request (PR) review [CLAUDE.md:9-9]().
*   **Automation Constraints**: To keep the codebase maintainable, developers must use the `go-rod` API for browser automation. Large blocks of injected JavaScript are prohibited unless absolutely necessary [CLAUDE.md:15-16](), [CONTRIBUTING.md:41-45]().
*   **Clean Workspace**: Any temporary test scripts or build artifacts generated during development should be removed before submitting code [CLAUDE.md:6-6]().

### Development Process Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["Feature Request / Bug Fix"]
        Review["PR Review Process"]
    end

    subgraph "Code Entity Space"
        Branch["Feature Branch"]
        Gofmt["gofmt / go mod tidy"]
        GoRod["go-rod API Usage"]
        McpTool["mcp.AddTool()"]
    end

    UserReq --> Branch
    Branch --> GoRod
    GoRod --> Gofmt
    Gofmt --> McpTool
    McpTool --> Review

    Sources: [CLAUDE.md:1-16](), [CONTRIBUTING.md:9-13]()
```

For details, see [Development Environment](#8.1).

## Testing Strategy

The testing suite validates the system across three main dimensions: integration with the live Xiaohongshu platform, data structure integrity, and utility logic.

### Test Categories
*   **Integration Tests**: Validates real-world actions like content publishing against a live browser instance (e.g., `publish_test.go`).
*   **Data Validation**: Ensures that complex structures returned by the platform, such as the `Feed` and `NoteCard` models, are correctly parsed and populated (e.g., `feeds_test.go`).
*   **Unit Tests**: Focuses on isolated logic, such as the `ImageDownloader`'s ability to handle anti-hotlinking and generate valid filenames (e.g., `images_test.go`).

### Testing Infrastructure Bridge

```mermaid
graph LR
    subgraph "Platform Concepts"
        PublishAction["Publishing Content"]
        FeedList["Recommendation Feed"]
        ImgDownload["Image Handling"]
    end

    subgraph "Test Entities"
        PublishTest["publish_test.go"]
        FeedsTest["feeds_test.go"]
        ImagesTest["images_test.go"]
        Testify["github.com/stretchr/testify"]
    end

    PublishAction --> PublishTest
    FeedList --> FeedsTest
    ImgDownload --> ImagesTest
    
    PublishTest --> Testify
    FeedsTest --> Testify
    ImagesTest --> Testify

    Sources: [xiaohongshu/feeds_test.go:1-10](), [go.mod:11-11]()
```

For details, see [Testing](#8.2).

## Build and Artifact Management

The project uses standard Go modules and maintains a clean repository by ignoring environment-specific files and build outputs.

| Category | Managed Entities |
| :--- | :--- |
| **Dependencies** | `github.com/go-rod/rod`, `github.com/gin-gonic/gin`, `github.com/sirupsen/logrus` [go.mod:6-12]() |
| **Ignored Files** | `cookies.json`, `*.test`, `xiaohongshu-mcp` (binary), `data/` directory [.gitignore:14-35]() |
| **CI/CD** | Automated builds for macOS, Linux, and Windows (ARM64/AMD64) via GitHub Actions. |

Sources: [go.mod:1-50](), [.gitignore:1-39]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DONATIONS.md](DONATIONS.md)
- [README_EN.md](README_EN.md)
- [donate/DONATIONS2025.md](donate/DONATIONS2025.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [middleware.go](middleware.go)

</details>



This document covers setting up a local development environment for the xiaohongshu-mcp project, including prerequisites, dependencies, development workflow, and key development components. This guide is intended for developers contributing to or extending the codebase.

For deployment and production setup information, see [7. Deployment](). For client integration and usage, see [5. Client Integration](). For test file documentation, see [8.2 Testing]().

The contributor workflow is governed by two documents: [CLAUDE.md]() (AI assistant guidelines) and [CONTRIBUTING.md]() (human contributor guidelines). Both documents share the same core policies.

## Prerequisites and Dependencies

The xiaohongshu-mcp project requires specific versions and dependencies for development:

### Go Runtime Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Go | 1.24.0+ | Core runtime environment |
| Git | Latest | Source control and dependency management |

The project uses Go modules with specific version requirements defined in [go.mod:3]().

### Core Development Dependencies

The direct dependencies declared in `go.mod` are:

| Dependency | Version | Role |
|---|---|---|
| `gin-gonic/gin` | v1.10.1 | HTTP server and routing |
| `go-rod/rod` | v0.116.2 | Browser automation (CDP) |
| `go-rod/stealth` | v0.4.9 | Anti-fingerprint patches |
| `xpzouying/headless_browser` | v0.3.0 | Browser wrapper with proxy/bin options |
| `modelcontextprotocol/go-sdk` | v0.7.0 | MCP protocol implementation |
| `sirupsen/logrus` | v1.9.3 | Structured logging |
| `h2non/filetype` | v1.1.3 | MIME type detection for uploads |
| `pkg/errors` | v0.9.1 | Error wrapping |
| `avast/retry-go/v4` | v4.7.0 | Retry logic |
| `stretchr/testify` | v1.11.1 | Test assertions |

**Dependency graph for core packages:**

```mermaid
graph TB
    subgraph "go.mod"
        GoMod["go.mod"]
    end

    subgraph "Web"
        Gin["gin-gonic/gin v1.10.1"]
    end

    subgraph "Browser Automation"
        Rod["go-rod/rod v0.116.2"]
        Stealth["go-rod/stealth v0.4.9"]
        HB["xpzouying/headless_browser v0.3.0"]
    end

    subgraph "MCP Protocol"
        MCPSDK["modelcontextprotocol/go-sdk v0.7.0"]
        JSONSchema["google/jsonschema-go v0.3.0"]
    end

    subgraph "Utilities"
        Logrus["sirupsen/logrus v1.9.3"]
        FileType["h2non/filetype v1.1.3"]
        Errors["pkg/errors v0.9.1"]
        Retry["avast/retry-go/v4 v4.7.0"]
    end

    subgraph "Testing"
        Testify["stretchr/testify v1.11.1"]
    end

    GoMod --> Gin
    GoMod --> Rod
    GoMod --> HB
    GoMod --> MCPSDK
    GoMod --> Logrus
    GoMod --> FileType
    GoMod --> Errors
    GoMod --> Retry
    GoMod --> Testify
    HB --> Rod
    Rod --> Stealth
    MCPSDK --> JSONSchema
```

Sources: [go.mod:5-15](), [go.mod:17-54]()

## Development Setup Process

The development environment setup follows a standard Go module workflow:

```mermaid
flowchart TD
    Clone["git clone repository"]
    GoVersion["verify Go 1.24.0+"]
    ModDownload["go mod download"]
    ModTidy["go mod tidy"]
    Build["go build"]
    Test["go test ./..."]
    Run["go run main.go"]
    
    Clone --> GoVersion
    GoVersion --> ModDownload
    ModDownload --> ModTidy
    ModTidy --> Build
    Build --> Test
    Test --> Run
    
    subgraph "Development Ready"
        DevMode["Development Mode<br/>go run main.go -headless=false"]
        ProdMode["Production Mode<br/>go run main.go"]
    end
    
    Run --> DevMode
    Run --> ProdMode
```

**Sources:** [go.mod:1-3]()

### Setup Commands

1. **Clone and Initialize:**
   ```bash
   git clone https://github.com/xpzouying/xiaohongshu-mcp
   cd xiaohongshu-mcp
   go mod download
   ```

2. **Build and Test:**
   ```bash
   go build
   go test ./...
   ```

3. **Run in Development Mode:**
   ```bash
   go run main.go -headless=false -port=:18060
   ```

## Contributor Workflow

The contributor workflow is strictly defined to maintain code quality and review efficiency. It is documented in [CLAUDE.md]() and [CONTRIBUTING.md]().

### Feature Branch and Review Policy

The project enforces a **two-gate review policy** and requires all changes to occur on feature branches.

```mermaid
flowchart LR
    Fork["Fork repo"] --> Branch["Create feature branch"]
    Branch --> Dev["Local dev + verify"]
    Dev --> LocalReview["Gate 1: Local review"]
    LocalReview --> PR["Open PR"]
    PR --> RemoteReview["Gate 2: PR review"]
    RemoteReview --> Merge["Merge"]
```

Key rules from [CLAUDE.md:7-9]():
- **Feature Branches:** All feature changes must use a branch [CLAUDE.md:7]().
- **Review Gates:** Mandatory local review followed by a remote PR review [CLAUDE.md:9]().
- **Verification:** Even AI-generated code must be verified locally before submission [CONTRIBUTING.md:27-29]().

### PR Requirements and Prohibition on JS Injection

The project uses [go-rod/rod](https://go-rod.github.io/) for all browser interactions. A critical policy prohibits the use of large JavaScript injection blocks in favor of native Go-Rod API calls.

| Requirement | Detail |
|---|---|
| **One PR, One Feature** | Each PR must contain exactly one feature or fix [CONTRIBUTING.md:19-21](). |
| **No Large JS Injection** | Manipulation of page elements must use `go-rod` API. Large JS injections will not be merged [CONTRIBUTING.md:41-49](), [CLAUDE.md:15-16](). |
| **Demos Required** | PRs must include screenshots or videos of the functionality [CONTRIBUTING.md:31-33](). |
| **Cleanup** | Delete test scripts and intermediate build files before PR submission [CLAUDE.md:6](). |

### Code Style and Formatting

From [CONTRIBUTING.md:51-55]() and [CLAUDE.md:5-11]():

- **Formatting:** All Go files must be formatted with `gofmt` before each commit [CLAUDE.md:5]().
- **Comments:** Use Chinese for comments; professional terms may use English [CLAUDE.md:11]().
- **Simplicity:** Avoid over-engineering; keep code concise and readable [CLAUDE.md:10]().

## Development Workflow Components

The development environment integrates several middleware and utilities for handling cross-origin requests and error states.

```mermaid
graph TB
    subgraph "middleware.go"
        CORSMiddleware["corsMiddleware()"]
        ErrorMiddleware["errorHandlingMiddleware()"]
    end

    subgraph "CORS headers set by corsMiddleware"
        AllowOrigin["Access-Control-Allow-Origin: *"]
        AllowMethods["GET POST PUT DELETE OPTIONS"]
        AllowHeaders["Content-Type Authorization"]
    end

    subgraph "Error path in errorHandlingMiddleware"
        CustomRecovery["gin.CustomRecovery"]
        LogrusError["logrus.Errorf"]
        RespondError["respondError()"]
    end

    CORSMiddleware --> AllowOrigin
    CORSMiddleware --> AllowMethods
    CORSMiddleware --> AllowHeaders

    ErrorMiddleware --> CustomRecovery
    CustomRecovery --> LogrusError
    LogrusError --> RespondError
```

**Sources:** [middleware.go:11-34]()

### Browser Development Environment

Development requires a headless browser environment. The application uses a cascading approach for browser binary detection, checking command-line flags, then the `ROD_BROWSER_BIN` environment variable, and finally falling back to the Rod framework's automatic download.

| Mode | Headless Setting | Use Case |
|------|------------------|----------|
| Development | `false` | Visual debugging, UI inspection |
| Production | `true` | Automated execution |

### Logging and Debugging

Development logging uses structured logging via `logrus`. The `errorHandlingMiddleware` utilizes `logrus.Errorf` to log internal server errors with the request path [middleware.go:27-34]().

Sources: [middleware.go:7](), [middleware.go:29](), [go.mod:12]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/search_result.png](assets/search_result.png)
- [browser/browser.go](browser/browser.go)
- [cmd/login/main.go](cmd/login/main.go)
- [configs/browser.go](configs/browser.go)
- [pkg/downloader/images_test.go](pkg/downloader/images_test.go)
- [pkg/xhsutil/title.go](pkg/xhsutil/title.go)
- [pkg/xhsutil/title_test.go](pkg/xhsutil/title_test.go)
- [xiaohongshu/feeds.go](xiaohongshu/feeds.go)
- [xiaohongshu/feeds_test.go](xiaohongshu/feeds_test.go)
- [xiaohongshu/publish_test.go](xiaohongshu/publish_test.go)
- [xiaohongshu/search.go](xiaohongshu/search.go)
- [xiaohongshu/search_test.go](xiaohongshu/search_test.go)
- [xiaohongshu/types.go](xiaohongshu/types.go)

</details>



This page documents the test files in the `xiaohongshu-mcp` project. There are two categories: browser-based integration tests in the `xiaohongshu/` package (skipped by default) and pure unit tests for the `pkg/downloader/` and `pkg/xhsutil/` packages.

For information about the development environment setup, see page 8.1. For CI/CD procedures, see page 7.3.

## Test File Overview

| File | Package | Type | Skip by default |
|------|---------|------|-----------------|
| `xiaohongshu/publish_test.go` | `xiaohongshu` | Integration (live browser) | Yes |
| `xiaohongshu/feeds_test.go` | `xiaohongshu` | Integration (live browser) | Yes |
| `xiaohongshu/search_test.go` | `xiaohongshu` | Integration (live browser) | Yes |
| `pkg/downloader/images_test.go` | `downloader` | Unit (+ one network call) | No |
| `pkg/xhsutil/title_test.go` | `xhsutil` | Unit | No |

**Test architecture — file-to-code mapping:**

```mermaid
graph TB
    subgraph "xiaohongshu/tests"
        TestPublish["TestPublish()"]
        TestGetFeedsList["TestGetFeedsList()"]
        TestSearch["TestSearch()"]
        TestSearchWithFilters["TestSearchWithFilters()"]
    end

    subgraph "pkg/downloader/images_test.go"
        TestIsImageURL["TestIsImageURL()"]
        TestAntiHotlink["TestDownloadImage_AntiHotlink()"]
        TestAntiHotlinkExt["TestDownloadImage_AntiHotlink_External()"]
    end

    subgraph "pkg/xhsutil/title_test.go"
        TestCalcTitleLength["TestCalcTitleLength()"]
    end

    subgraph "browser/browser.go"
        NewBrowser["NewBrowser()"]
    end

    subgraph "xiaohongshu/logic"
        NewPublishImageAction["NewPublishImageAction()"]
        NewFeedsListAction["NewFeedsListAction()"]
        NewSearchAction["NewSearchAction()"]
    end

    subgraph "pkg/downloader/images.go"
        IsImageURL["IsImageURL()"]
        DownloadImage["DownloadImage()"]
    end

    subgraph "pkg/xhsutil/title.go"
        CalcTitleLength["CalcTitleLength()"]
    end

    TestPublish -->|"uses"| NewBrowser
    TestPublish -->|"calls"| NewPublishImageAction

    TestGetFeedsList -->|"uses"| NewBrowser
    TestGetFeedsList -->|"calls"| NewFeedsListAction

    TestSearch -->|"calls"| NewSearchAction
    
    TestIsImageURL -->|"tests"| IsImageURL
    TestAntiHotlink -->|"tests"| DownloadImage
    TestAntiHotlinkExt -->|"tests"| DownloadImage

    TestCalcTitleLength -->|"tests"| CalcTitleLength
```

Sources: [xiaohongshu/feeds_test.go:1-86](), [xiaohongshu/publish_test.go:1-33](), [xiaohongshu/search_test.go:1-106](), [pkg/downloader/images_test.go:1-178](), [pkg/xhsutil/title_test.go:1-37]()

## Integration Tests — `xiaohongshu` Package

Both integration tests open a real Chrome browser and connect to live Xiaohongshu pages. They are unconditionally skipped via `t.Skip()` at the top of each test function, so they do not run in CI. To execute them locally, remove the `t.Skip()` call and ensure valid cookies are present (see page 2.2).

### `feeds_test.go` — `TestGetFeedsList`

`TestGetFeedsList` [xiaohongshu/feeds_test.go:13-85]() exercises the full `FeedsListAction` pipeline against the live homepage.

**`TestGetFeedsList` execution flow:**

```mermaid
graph LR
    A["browser.NewBrowser(false)"] --> B["b.NewPage()"]
    B --> C["NewFeedsListAction(page)"]
    C --> D["GetFeedsList(context.Background())"]
    D --> E["require.NotEmpty(feeds)"]
    E --> F["Per-feed field assertions"]
    F --> G["JSON round-trip check (i==0)"]

    subgraph "Field assertions (feeds_test.go:35-42)"
        FA1["feed.ID"]
        FA2["feed.ModelType"]
        FA3["feed.XsecToken"]
        FA4["feed.NoteCard.Type"]
        FA5["feed.NoteCard.DisplayTitle"]
        FA6["feed.NoteCard.User.UserID"]
        FA7["feed.NoteCard.User.Nickname"]
    end

    F --> FA1
    F --> FA2
    F --> FA3
    F --> FA4
    F --> FA5
    F --> FA6
    F --> FA7
```

Assertions performed:

| Assertion | Code location |
|-----------|--------------|
| `feeds` slice is non-empty | [xiaohongshu/feeds_test.go:28]() |
| `feed.ID` non-empty | [xiaohongshu/feeds_test.go:35]() |
| `feed.ModelType` non-empty | [xiaohongshu/feeds_test.go:36]() |
| `feed.XsecToken` non-empty | [xiaohongshu/feeds_test.go:37]() |
| `feed.NoteCard.Type` non-empty | [xiaohongshu/feeds_test.go:38]() |
| `feed.NoteCard.DisplayTitle` non-empty | [xiaohongshu/feeds_test.go:39]() |
| `feed.NoteCard.User.UserID` non-empty | [xiaohongshu/feeds_test.go:40]() |
| `feed.NoteCard.User.Nickname` non-empty | [xiaohongshu/feeds_test.go:41]() |
| Video: `NoteCard.Video` non-nil when `Type == "video"` | [xiaohongshu/feeds_test.go:44-48]() |
| Video: `Capa.Duration > 0` | [xiaohongshu/feeds_test.go:47]() |
| JSON marshal/unmarshal round-trip (first feed only) | [xiaohongshu/feeds_test.go:52-68]() |

Sources: [xiaohongshu/feeds_test.go:13-85](), [xiaohongshu/types.go:21-37]()

---

### `publish_test.go` — `TestPublish`

`TestPublish` [xiaohongshu/publish_test.go:13-32]() verifies that `NewPublishImageAction` can be constructed and that `Publish` completes without error against the live creator page.

**`TestPublish` execution flow:**

```mermaid
graph LR
    A["browser.NewBrowser(false)"] --> B["b.NewPage()"]
    B --> C["NewPublishImageAction(page)"]
    C --> D["action.Publish(ctx, PublishImageContent{...})"]
    D --> E["assert.NoError(err)"]

    subgraph "PublishImageContent (publish_test.go:26-31)"
        P1["Title: \"Hello World\""]
        P2["Content: \"Hello World\""]
        P3["ImagePaths: [\"/tmp/1.jpg\"]"]
    end

    D --> P1
    D --> P2
    D --> P3
```

Uses `assert.NoError` (non-fatal) for the publish call and `require.NoError` for action construction, so a construction failure aborts immediately while a publish failure is reported but does not panic.

Sources: [xiaohongshu/publish_test.go:13-32]()

---

### `search_test.go` — Search and Filters

This file tests the `SearchAction` including keyword search and complex filter applications.

*   **`TestSearch`**: Validates basic keyword search results [xiaohongshu/search_test.go:12-36]().
*   **`TestSearchWithFilters`**: Validates search with `FilterOption` (e.g., `NoteType: "图文"`, `PublishTime: "一天内"`) [xiaohongshu/search_test.go:38-68]().
*   **`TestFilterValidation`**: Unit tests the internal conversion logic from user-facing `FilterOption` to `internalFilterOption` [xiaohongshu/search_test.go:70-105]().

Sources: [xiaohongshu/search_test.go:12-106]()

---

## Unit Tests — `pkg/downloader` Package

`pkg/downloader/images_test.go` contains unit tests for `ImageDownloader`. These tests do **not** require a browser or authentication. 

### Test Functions

**`TestIsImageURL`** [pkg/downloader/images_test.go:14-35]()
Tests the package-level `IsImageURL` function for various protocols and local paths.

**`TestNewImageDownloader`** [pkg/downloader/images_test.go:37-56]()
Confirms the downloader correctly initializes the `savePath` and creates the directory.

**`TestImageDownloader_generateFileName`** [pkg/downloader/images_test.go:82-106]()
Validates that generated filenames start with `img_`, include the correct extension, and are unique per URL.

**`TestDownloadImage_AntiHotlink`** [pkg/downloader/images_test.go:110-151]()
Uses `httptest.NewServer` to mock a server that requires specific `User-Agent` and `Referer` headers. This verifies the downloader's ability to bypass basic anti-hotlink protections by simulating a 403 Forbidden response if headers are missing [pkg/downloader/images_test.go:120-129]().

**`TestDownloadImage_AntiHotlink_External`** [pkg/downloader/images_test.go:155-177]()
An integration test against a real external URL (`img1.mydrivers.com`). It is skipped unless the environment variable `XHS_RUN_NETWORK_TESTS=1` is set [pkg/downloader/images_test.go:156-158]().

Sources: [pkg/downloader/images_test.go:1-178]()

---

## Unit Tests — `pkg/xhsutil` Package

**`TestCalcTitleLength`** [pkg/xhsutil/title_test.go:9-36]()
Tests the custom length calculation logic for Xiaohongshu titles. It verifies that:
*   ASCII characters (English/numbers) count as 0.5 (results in 1 when odd) [pkg/xhsutil/title_test.go:17-18]().
*   Chinese characters and full-width symbols count as 1 [pkg/xhsutil/title_test.go:16,27]().
*   Emojis count as 2 [pkg/xhsutil/title_test.go:22]().

Sources: [pkg/xhsutil/title_test.go:9-36](), [pkg/xhsutil/title.go:7-18]()

---

## Browser Test Infrastructure

Both integration tests (`TestPublish`, `TestGetFeedsList`) call `browser.NewBrowser(false)` directly. Passing `false` runs Chrome in headed (visible) mode, which is useful for debugging authentication failures.

**`NewBrowser` internals relevant to tests:**

```mermaid
graph TB
    A["browser.NewBrowser(headless=false)"] --> B["headless_browser.WithHeadless(false)"]
    A --> C["cookies.GetCookiesFilePath()"]
    C --> D["cookies.NewLoadCookie(path).LoadCookies()"]
    D --> E["headless_browser.WithCookies(data)"]
    A --> F["headless_browser.New(opts...)"]
    B --> F
    E --> F
    F --> G["*headless_browser.Browser"]
    G --> H["b.NewPage()  →  *rod.Page"]
    H --> I["defer page.Close()"]
    G --> J["defer b.Close()"]
```

- Cookie loading happens inside `NewBrowser` [browser/browser.go:58-63](). If no cookies file exists, a warning is logged and the browser starts unauthenticated.
- Headed mode (`false`) means a Chrome window opens during the test run.
- Page operations inside `NewFeedsListAction` use a 60-second timeout [xiaohongshu/feeds.go:18]().

Sources: [browser/browser.go:38-69](), [xiaohongshu/feeds_test.go:17-21](), [xiaohongshu/publish_test.go:17-19]()

## Test Skip Strategy

Both `xiaohongshu` package tests call `t.Skip()` as the very first statement:

- `xiaohongshu/publish_test.go` [xiaohongshu/publish_test.go:15](): `t.Skip("SKIP: 测试发布")`
- `xiaohongshu/feeds_test.go` [xiaohongshu/feeds_test.go:15](): `t.Skip("SKIP: 测试发布")`
- `xiaohongshu/search_test.go` [xiaohongshu/search_test.go:14](): `t.Skip("SKIP: 测试发布")`

This means `go test ./...` never executes these tests. To run them:

1. Comment out the `t.Skip(...)` line.
2. Ensure `~/.xiaohongshu/cookies.json` exists with a valid session (see page 2.2).
3. Run `go test -v -run TestGetFeedsList ./xiaohongshu/` (or `TestPublish`).

Reasons these tests are skipped by default:
*   **Authentication dependency**: Requires a valid Xiaohongshu login session stored in `cookies.json`.
*   **Live platform interaction**: `TestPublish` creates a real post; `TestGetFeedsList` scrapes the live homepage.
*   **Resource cost**: Each test downloads and starts a Chrome process.

Sources: [xiaohongshu/feeds_test.go:15](), [xiaohongshu/publish_test.go:15](), [xiaohongshu/search_test.go:14]()

## Running Tests

### Test Execution Commands

| Test Category | Command | Purpose |
|---------------|---------|---------|
| All Tests | `go test ./...` | Run all tests (most will skip) |
| Package Tests | `go test ./xiaohongshu` | Run xiaohongshu package tests |
| Verbose Output | `go test -v ./xiaohongshu` | Run with detailed output |
| Specific Test | `go test -run TestGetFeedsList ./xiaohongshu` | Run single test function |
| Network Tests | `XHS_RUN_NETWORK_TESTS=1 go test ./pkg/downloader` | Run external download tests |

Sources: [pkg/downloader/images_test.go:156-158](), [xiaohongshu/feeds_test.go:13-15]()

---

# Page: Skills and Advanced Automation

# Skills and Advanced Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/post-to-xhs/SKILL.md](skills/post-to-xhs/SKILL.md)
- [skills/post-to-xhs/references/publish-workflow.md](skills/post-to-xhs/references/publish-workflow.md)

</details>



The Skills subsystem represents a high-level orchestration layer that extends the core MCP server capabilities. While the Go-based MCP tools provide atomic operations (like searching, liking, or basic publishing), Skills combine these tools with external scripts and AI agent logic to handle complex, multi-step workflows such as content extraction from URLs, long-form article formatting, and multi-account management.

### Overview of the Skills Architecture

The skills subsystem bridges the gap between raw browser automation and user-centric AI interactions. It utilizes a combination of Python-based automation via the Chrome DevTools Protocol (CDP) and natural language instructions defined in `SKILL.md` files.

**Key Components:**
*   **Agent Definitions**: Located in `SKILL.md`, these provide the "brain" for the AI agent, defining decision trees for content processing [skills/post-to-xhs/SKILL.md:1-32]().
*   **Automation Scripts**: Python scripts in the `scripts/` directory that interface directly with Chrome via CDP [skills/post-to-xhs/references/publish-workflow.md:27-36]().
*   **Account Management**: A JSON-based system for handling multiple Xiaohongshu creator profiles [skills/post-to-xhs/SKILL.md:214-252]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level user intent is translated into specific Python execution flows and browser interactions.

**Skill Execution Flow**
```mermaid
graph TD
    User["User Intent (e.g., 'Post this article')"] --> Agent["AI Agent (SKILL.md)"]
    
    subgraph "Decision Space"
        Agent --> Mode{Check Mode}
        Mode -- "Default" --> ImageMode["Image/Text Mode"]
        Mode -- "'Long Article'" --> LongMode["Long-form Article Mode"]
    end

    subgraph "Code Entity Space (Python CDP)"
        ImageMode --> Pipeline["publish_pipeline.py"]
        LongMode --> CDP["cdp_publish.py"]
        
        Pipeline --> Launcher["chrome_launcher.py"]
        CDP --> Launcher
        
        Launcher --> Chrome["Chrome Instance (Remote Debugging)"]
    end

    subgraph "Platform Space"
        Chrome --> XHS["creator.xiaohongshu.com"]
    end
```
Sources: [skills/post-to-xhs/SKILL.md:13-18](), [skills/post-to-xhs/references/publish-workflow.md:13-21]()

### Skill Subsystems

The current implementation focuses on the `post-to-xhs` skill, which provides a significantly more robust publishing experience than the standard MCP `publish_image` tool.

| Feature | Standard MCP Tool | Post-to-XHS Skill |
| :--- | :--- | :--- |
| **Automation Engine** | `go-rod` (Headless) | Python CDP (Headless/Windowed) |
| **Content Modes** | Image/Video only | Image/Text + Long-form Articles |
| **Account Support** | Single (cookies.json) | Multi-account (accounts.json) |
| **Preprocessing** | None | URL content extraction & Image downloading |
| **Formatting** | Raw text | Template-based "One-click" layout |

#### 9.1 Post-to-XHS Skill
This skill automates the entire lifecycle of a Xiaohongshu post. It supports two primary modes:
1.  **Image/Text Mode**: Standard posts with up to 9 images and a caption [skills/post-to-xhs/SKILL.md:15]().
2.  **Long-form Article Mode**: Deep content with professional layout templates and a separate summary description [skills/post-to-xhs/SKILL.md:16]().

It also includes advanced features like automatic title length validation (ensuring titles stay within the platform's 38-character limit) [skills/post-to-xhs/SKILL.md:83-89]() and a robust image downloader for remote assets [skills/post-to-xhs/references/publish-workflow.md:64]().

For details, see [Post-to-XHS Skill](#9.1).

### Technical Integration Reference

The skills interact with the system via specific CLI commands and file-based state management.

**Code Interaction Diagram**
```mermaid
sequenceDiagram
    participant AI as AI Agent
    participant FS as File System
    participant PY as Python Scripts
    participant CDP as Chrome (CDP)

    AI->>FS: Write title.txt / content.txt
    AI->>PY: Execute publish_pipeline.py --title-file ...
    PY->>CDP: DOM.setFileInputFiles (Upload Images)
    PY->>CDP: Runtime.evaluate (Fill Editor)
    CDP-->>PY: Return TEMPLATES (JSON)
    PY-->>AI: Prompt for Template Selection
    AI->>PY: Execute select-template --name "..."
    PY->>CDP: Click Publish
```
Sources: [skills/post-to-xhs/SKILL.md:120-138](), [skills/post-to-xhs/references/publish-workflow.md:60-80]()

### Key Files in the Skills Subsystem
*   `skills/post-to-xhs/SKILL.md`: High-level agent instructions and workflow logic [skills/post-to-xhs/SKILL.md:1-7]().
*   `skills/post-to-xhs/scripts/cdp_publish.py`: The core automation logic using Chrome DevTools Protocol [skills/post-to-xhs/references/publish-workflow.md:44]().
*   `skills/post-to-xhs/scripts/chrome_launcher.py`: Manages the browser lifecycle and remote debugging port [skills/post-to-xhs/references/publish-workflow.md:27-36]().
*   `skills/post-to-xhs/scripts/publish_pipeline.py`: A unified entry point for different publishing modes [skills/post-to-xhs/references/publish-workflow.md:189-206]().

---

# Page: Post-to-XHS Skill

# Post-to-XHS Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/post-to-xhs/SKILL.md](skills/post-to-xhs/SKILL.md)
- [skills/post-to-xhs/config/accounts.json](skills/post-to-xhs/config/accounts.json)
- [skills/post-to-xhs/references/publish-workflow.md](skills/post-to-xhs/references/publish-workflow.md)
- [skills/post-to-xhs/scripts/account_manager.py](skills/post-to-xhs/scripts/account_manager.py)
- [skills/post-to-xhs/scripts/cdp_publish.py](skills/post-to-xhs/scripts/cdp_publish.py)
- [skills/post-to-xhs/scripts/chrome_launcher.py](skills/post-to-xhs/scripts/chrome_launcher.py)
- [skills/post-to-xhs/scripts/content.txt](skills/post-to-xhs/scripts/content.txt)
- [skills/post-to-xhs/scripts/image_downloader.py](skills/post-to-xhs/scripts/image_downloader.py)
- [skills/post-to-xhs/scripts/publish_pipeline.py](skills/post-to-xhs/scripts/publish_pipeline.py)

</details>



The **Post-to-XHS Skill** is a high-level AI agent capability designed to automate content publishing to the Xiaohongshu (RED) Creator Center. Unlike the core Go-based MCP tools which use the `go-rod` library, this skill utilizes a specialized Python pipeline based on the **Chrome DevTools Protocol (CDP)** [skills/post-to-xhs/references/publish-workflow.md:3-3](). It supports advanced publishing modes, including standard image/text posts and long-form articles with template selection [skills/post-to-xhs/SKILL.md:4-6]().

## System Architecture and Data Flow

The skill operates by bridging natural language instructions from an AI client (like Claude) to a series of Python orchestration scripts that control a dedicated Chrome instance.

### Bridge: Natural Language to Code Entities

The following diagram maps the conceptual publishing steps to the specific Python classes and scripts responsible for execution.

**Publishing Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Publish this article to XHS'"]
        LongFormReq["'Use long article mode'"]
        AccountReq["'Use my secondary account'"]
    end

    subgraph "Code Entity Space (Python CDP Pipeline)"
        Pipeline["publish_pipeline.py (Orchestrator)"]
        Launcher["chrome_launcher.py (Process Management)"]
        Publisher["XiaohongshuPublisher (cdp_publish.py)"]
        Manager["account_manager.py (Profile Isolation)"]
        Downloader["ImageDownloader (image_downloader.py)"]
    end

    UserIntent --> Pipeline
    LongFormReq --> Publisher
    AccountReq --> Manager
    Pipeline --> Launcher
    Pipeline --> Downloader
    Launcher --> Manager
    Publisher --> Launcher
```
Sources: [skills/post-to-xhs/scripts/publish_pipeline.py:4-5](), [skills/post-to-xhs/scripts/cdp_publish.py:26-37](), [skills/post-to-xhs/scripts/account_manager.py:2-7]()

### Implementation Detail: CDP vs Go-Rod
While the main MCP server uses `go-rod` for general automation, this skill uses `websockets` and `requests` in Python to communicate directly with Chrome's remote debugging port (`9222`) [skills/post-to-xhs/scripts/cdp_publish.py:54-55](), [skills/post-to-xhs/scripts/cdp_publish.py:61-62](). This allows for more granular control over complex editors like the TipTap/ProseMirror instance used in the XHS Creator Center [skills/post-to-xhs/scripts/cdp_publish.py:81-83]().

## Publishing Pipeline Components

### 1. Chrome Management (`chrome_launcher.py`)
The `launch_chrome` function ensures a Chrome instance is available with remote debugging enabled [skills/post-to-xhs/scripts/chrome_launcher.py:89-100](). It supports:
- **Profile Isolation**: Uses a dedicated `XiaohongshuProfiles` directory to keep login sessions separate from the user's main browser [skills/post-to-xhs/scripts/chrome_launcher.py:23-23](), [skills/post-to-xhs/scripts/chrome_launcher.py:108-108]().
- **Headless Mode**: Supports `--headless=new` for background execution [skills/post-to-xhs/scripts/chrome_launcher.py:119-120]().
- **Port Detection**: Checks if port 9222 is open before attempting to launch a new process [skills/post-to-xhs/scripts/chrome_launcher.py:103-105]().

### 2. Multi-Account Management (`account_manager.py`)
The system manages multiple identities via `accounts.json` [skills/post-to-xhs/config/accounts.json:1-10]().
- **`add_account(name, alias)`**: Creates a new profile directory and entry in the config [skills/post-to-xhs/scripts/account_manager.py:138-162]().
- **`get_profile_dir(account_name)`**: Resolves the specific path for a given account's Chrome data [skills/post-to-xhs/scripts/account_manager.py:69-96]().
- **Default Account**: Allows setting a global default for the pipeline [skills/post-to-xhs/scripts/account_manager.py:105-117]().

### 3. Content Publishing (`cdp_publish.py`)
The `XiaohongshuPublisher` class contains the core logic for interacting with the web UI:
- **`_upload_images(paths)`**: Uses the CDP command `DOM.setFileInputFiles` to bypass the OS file picker dialog [skills/post-to-xhs/references/publish-workflow.md:58-61]().
- **`_fill_content(content)`**: Injects HTML into the `contenteditable` editor and triggers `input` events to ensure the React/Vue state updates [skills/post-to-xhs/scripts/cdp_publish.py:81-83](), [skills/post-to-xhs/references/publish-workflow.md:73-80]().
- **Long Article Support**: Includes specialized methods like `_click_auto_format()` and `select_template(name)` to handle the XHS "Long Article" workflow [skills/post-to-xhs/scripts/cdp_publish.py:88-95](), [skills/post-to-xhs/references/publish-workflow.md:119-132]().

### 4. Asset Handling (`image_downloader.py`)
When the AI agent receives image URLs, the `ImageDownloader` class:
- Downloads files to a temporary directory [skills/post-to-xhs/scripts/image_downloader.py:30-30]().
- Sets `Referer` headers to bypass anti-hotlinking protections [skills/post-to-xhs/scripts/image_downloader.py:67-75]().
- Automatically cleans up assets after the publishing process finishes or fails [skills/post-to-xhs/scripts/image_downloader.py:108-120]().

Sources: [skills/post-to-xhs/scripts/chrome_launcher.py](), [skills/post-to-xhs/scripts/account_manager.py](), [skills/post-to-xhs/scripts/cdp_publish.py](), [skills/post-to-xhs/scripts/image_downloader.py]()

## Publish Workflow Reference

The skill follows a strict step-by-step state machine to ensure content quality and user consent.

### Workflow Diagram: Content Extraction to Submission
```mermaid
sequenceDiagram
    participant U as User
    participant A as AI Agent (SKILL.md)
    participant P as publish_pipeline.py
    participant C as Chrome (CDP)

    U->>A: "Publish this URL to XHS"
    A->>A: WebFetch & Summarize
    A->>U: Show Preview & Ask Mode (Headless/Windowed)
    U->>A: Confirm "Headless"
    A->>P: run --headless --title-file --content-file --image-urls
    P->>C: Check Login (creator.xiaohongshu.com)
    alt Not Logged In
        P->>A: Return NOT_LOGGED_IN
        A->>U: Prompt for QR Scan (Headed Mode)
    else Logged In
        P->>C: Upload Images & Fill Form
        P->>A: Return READY_TO_PUBLISH
        A->>U: Final Confirmation
        U->>A: "Go"
        A->>P: run click-publish
        P->>C: Click "发布"
        P->>A: Return PUBLISHED
    end
```
Sources: [skills/post-to-xhs/SKILL.md:20-32](), [skills/post-to-xhs/SKILL.md:105-118](), [skills/post-to-xhs/scripts/publish_pipeline.py:154-168]()

### Publish Modes Comparison

| Feature | Upload Image/Text (Default) | Long-Form Article |
| :--- | :--- | :--- |
| **Primary Content** | Images + Short Description | Long Article + Layout Template |
| **Image Requirement** | Mandatory [skills/post-to-xhs/SKILL.md:208-208]() | Optional [skills/post-to-xhs/SKILL.md:208-208]() |
| **Editor Type** | Standard Post Editor | Specialized Long-Form Editor |
| **Templates** | N/A | Supports template selection via `select-template` [skills/post-to-xhs/SKILL.md:173-175]() |
| **Word Limit** | ~1000 characters | Supports extended length; publish-page desc. compressed to 800 [skills/post-to-xhs/SKILL.md:183-183]() |

### Command Reference

**Standard Publishing:**
```bash
python publish_pipeline.py --headless --title-file title.txt --content-file content.txt --image-urls "URL1" "URL2"
```
[skills/post-to-xhs/SKILL.md:131-133]()

**Long-Form Publishing (Step 1 - Content & Formatting):**
```bash
python cdp_publish.py long-article --title-file title.txt --content-file content.txt
```
[skills/post-to-xhs/SKILL.md:158-160]()

**Account Management:**
```bash
python cdp_publish.py list-accounts
python cdp_publish.py add-account myaccount --alias "Work Account"
python cdp_publish.py set-default-account myaccount
```
[skills/post-to-xhs/SKILL.md:221-250]()

Sources: [skills/post-to-xhs/SKILL.md](), [skills/post-to-xhs/references/publish-workflow.md]()

---

# Page: Visual Examples and Demos

# Visual Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/check_login.gif](assets/check_login.gif)
- [assets/check_login.mp4](assets/check_login.mp4)
- [assets/claude_push.gif](assets/claude_push.gif)
- [assets/claude_push.mp4](assets/claude_push.mp4)
- [assets/inspect_mcp.png](assets/inspect_mcp.png)
- [assets/inspect_mcp_publish.gif](assets/inspect_mcp_publish.gif)
- [assets/inspect_mcp_publish.mp4](assets/inspect_mcp_publish.mp4)
- [assets/publish_result.jpeg](assets/publish_result.jpeg)
- [assets/run_inspect.png](assets/run_inspect.png)
- [configs/image.go](configs/image.go)
- [pkg/downloader/images.go](pkg/downloader/images.go)

</details>



This page provides visual examples and technical demonstrations of the `xiaohongshu-mcp` system in action. It utilizes media assets from the repository to illustrate the bridge between Natural Language prompts from AI clients and the underlying Go code entities that perform browser automation.

## AI-Triggered Publishing Demo

The core value of the MCP server is allowing AI agents to perform complex browser tasks. The following animation demonstrates an AI client (Claude) receiving a request to publish content and successfully executing the `publish_note` tool.

![Claude Triggering Publish](assets/claude_push.gif)

### Implementation Data Flow
When the user sends a natural language request, the following sequence occurs within the codebase:

```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant AI as "AI Client (Claude/Cursor)"
    participant MCPServer as "MCP Server (main.go)"
    participant Tool as "publish_note (tools/publish.go)"
    participant Service as "XiaohongshuService (service.go)"
    participant Action as "PublishImageAction (publish.go)"
    participant Browser as "go-rod/rod (browser.go)"

    User->>AI: "Post this image to Xiaohongshu"
    AI->>MCPServer: CallTool("publish_note", args)
    MCPServer->>Tool: Dispatch to publishHandler
    Tool->>Service: PublishContent(ctx, params)
    Service->>Action: NewPublishImageAction(params)
    Action->>Browser: Perform browser automation (Click/Upload)
    Browser->>Action: Success/Failure
    Action-->>User: Visual confirmation on platform
```

**Sources:** [main.go:150-170](), [internal/mcp/tools/publish.go:1-50](), [internal/xiaohongshu/service.go:40-80](), [internal/xiaohongshu/publish.go:10-100]()

---

## Successful Publication Result

After the browser automation completes, the content is live on the Xiaohongshu platform. The screenshot below shows a post created entirely through the MCP toolchain.

![Successful Post](assets/publish_result.jpeg)

### Image Handling Logic
The system supports both local file paths and remote URLs. If a remote URL is provided to the `publish_note` tool, the `ImageDownloader` class handles the retrieval before passing the local path to the browser automation layer.

| Component | File Path | Key Function |
|-----------|-----------|--------------|
| **Downloader** | `pkg/downloader/images.go` | `DownloadImage(url)` [pkg/downloader/images.go:41-41]() |
| **Path Resolver** | `configs/image.go` | `GetImagesPath()` [configs/image.go:12-12]() |
| **Automation** | `internal/xiaohongshu/publish.go` | `UploadImages(paths)` [internal/xiaohongshu/publish.go:80-80]() |

**Sources:** [pkg/downloader/images.go:19-41](), [configs/image.go:8-15](), [assets/publish_result.jpeg:1-1]()

---

## Tool Connectivity & Verification

Before an AI can use the tools, developers use the **MCP Inspector** to verify connectivity and tool schemas. This ensures the Go server is correctly exposing its 13 tools to the MCP protocol.

![MCP Inspector Tools](assets/inspect_mcp.png)
![Running Inspector](assets/run_inspect.png)

### Code-to-Tool Mapping
The following diagram maps the visual tools seen in the Inspector to the internal Go structs and registration logic:

```mermaid
flowchart TD
    subgraph "Natural Language Space (Inspector)"
        UI_Search["search_feeds"]
        UI_Publish["publish_note"]
        UI_Login["check_login_status"]
    end

    subgraph "Code Entity Space (Go Source)"
        Registry["mcp.AddTool() in main.go"]
        
        SearchStruct["SearchAction struct (search.go)"]
        PublishStruct["PublishImageAction struct (publish.go)"]
        LoginFunc["CheckLoginStatus() (service.go)"]
    end

    UI_Search -.->|Maps to| SearchStruct
    UI_Publish -.->|Maps to| PublishStruct
    UI_Login -.->|Maps to| LoginFunc
    
    SearchStruct --> Registry
    PublishStruct --> Registry
    LoginFunc --> Registry
```

**Sources:** [main.go:150-180](), [internal/mcp/tools/search.go:1-30](), [internal/xiaohongshu/service.go:100-120](), [assets/inspect_mcp.png:1-1]()

---

## Login Status Verification

The `check_login_status` tool is the first step in any automated workflow. It verifies if the `cookies.json` file is valid and if the session is still active on the Xiaohongshu creator platform.

![Login Check Demo](assets/check_login.gif)

### Implementation Detail
The `CheckLoginStatus` method in `XiaohongshuService` performs a non-destructive check by navigating to the home page and looking for specific user profile elements.

```go
// Simplified logic from internal/xiaohongshu/service.go
func (s *XiaohongshuService) CheckLoginStatus(ctx context.Context) (bool, error) {
    // 1. Initialize browser with stealth
    // 2. Inject cookies from local storage
    // 3. Navigate to creator.xiaohongshu.com
    // 4. Check for presence of "login" button vs "user profile"
}
```

**Sources:** [internal/xiaohongshu/service.go:100-150](), [assets/check_login.gif:1-1](), [assets/check_login.mp4:1-1]()

---

## Technical Performance Summary

Based on the demos provided, the following table summarizes the typical data flow for a publication task:

| Step | Responsible Entity | Source Reference |
| :--- | :--- | :--- |
| **Request Parsing** | `mcp.ToolRequest` | [internal/mcp/server.go]() |
| **Asset Download** | `downloader.ImageDownloader` | [pkg/downloader/images.go:19-22]() |
| **Session Load** | `storage.CookieJar` | [internal/storage/cookies.go]() |
| **UI Interaction** | `rod.Page` / `rod.Element` | [internal/xiaohongshu/publish.go]() |
| **Result Return** | `mcp.ToolResult` | [internal/mcp/tools/utils.go]() |

**Sources:** [pkg/downloader/images.go:1-164](), [internal/xiaohongshu/service.go:1-200](), [main.go:100-200]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DONATIONS.md](DONATIONS.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [donate/DONATIONS2025.md](donate/DONATIONS2025.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [mcp_server.go](mcp_server.go)
- [service.go](service.go)
- [xiaohongshu/comment_feed.go](xiaohongshu/comment_feed.go)
- [xiaohongshu/feed_detail.go](xiaohongshu/feed_detail.go)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for understanding the `xiaohongshu-mcp` project.

## Core Concepts & MCP Protocol

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. A protocol that allows AI models to access external tools and data. | [go.mod:10-10]() |
| **Tool** | A function registered with the MCP server that an AI client can invoke. | [mcp_server.go:157-165]() |
| **MCP Server** | The backend process that implements the MCP protocol and exposes Xiaohongshu operations as tools. | [mcp_server.go:104-120]() |
| **ToolAnnotations** | Metadata for tools, such as `ReadOnlyHint` (for search/list) or `DestructiveHint` (for deleting). | [mcp_server.go:161-164]() |
| **Panic Recovery** | A wrapper used to catch runtime panics in tool handlers to prevent the entire server from crashing. | [mcp_server.go:122-152]() |

**Sources:** [mcp_server.go:10-152](), [go.mod:10-10]()

## Xiaohongshu (XHS) Platform Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Feed** | A "Note" or post on the platform. Can be image-based or video-based. | [service.go:85-85]() |
| **FeedID** | The unique identifier for a specific note. | [mcp_server.go:58-58]() |
| **xsec_token** | A security token required by Xiaohongshu's web interface for detail retrieval and interactions. | [mcp_server.go:59-59]() |
| **Interactions** | User engagement metrics: likes, favorites, shares, and comments. | [service.go:92-92]() |
| **Stagnation** | A state during comment loading where the page scroll no longer yields new data. | [xiaohongshu/feed_detail.go:23-23]() |

### Code Entity Mapping: Platform Concepts
The following diagram bridges the natural language platform concepts to the specific Go structs and functions used to manage them.

**Platform Concept to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Post/Note"]
        B["User Profile"]
        C["Security Token"]
        D["Comments"]
    end

    subgraph "Code Entity Space"
        A --> E["xiaohongshu.Feed (struct)"]
        B --> F["xiaohongshu.UserBasicInfo (struct)"]
        C --> G["xsecToken (string field)"]
        D --> H["xiaohongshu.CommentLoadConfig (struct)"]
        
        E -.-> I["xiaohongshu/feed_detail.go"]
        F -.-> J["xiaohongshu/user_profile.go"]
        H -.-> K["xiaohongshu/comment_feed.go"]
    end
```
**Sources:** [service.go:83-94](), [mcp_server.go:56-71](), [xiaohongshu/feed_detail.go:49-63]()

## Browser Automation Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Rod** | The underlying Go library used for DevTools Protocol automation. | [go.mod:8-8]() |
| **Stealth** | A plugin for Rod used to prevent browser fingerprinting and bot detection. | [go.mod:28-28]() |
| **Headless** | Running the browser without a visible GUI window. | [service.go:105-105]() |
| **DOM Stable** | A state where the Document Object Model is no longer changing, indicating the page has finished loading. | [xiaohongshu/feed_detail.go:91-91]() |
| **Action** | A pattern where complex browser interactions are encapsulated into a struct (e.g., `LoginAction`). | [service.go:111-111]() |

**Sources:** [go.mod:8-28](), [xiaohongshu/feed_detail.go:90-92](), [service.go:105-111]()

## Go Architecture Patterns

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AppServer** | The main application container that holds references to services and handles MCP/HTTP routing. | [mcp_server.go:104-104]() |
| **XiaohongshuService** | The high-level orchestration layer that validates inputs and manages browser lifecycles. | [service.go:21-22]() |
| **withPanicRecovery** | A Higher-Order Function (HOF) used to wrap MCP tool handlers with error handling. | [mcp_server.go:122-125]() |
| **respondSuccess** | A helper function used in the Gin HTTP API to standardize JSON responses. | [service.go:231-238]() |

### System Data Flow: Request to Browser
This diagram illustrates how a natural language request from an AI client flows through the system architecture into code entities.

**Request Flow: MCP to Browser Action**
```mermaid
graph LR
    subgraph "External Interface"
        Input["AI Client Request"]
    end

    subgraph "MCP Layer (mcp_server.go)"
        Handler["withPanicRecovery()"]
        Args["PublishContentArgs (struct)"]
    end

    subgraph "Service Layer (service.go)"
        Svc["XiaohongshuService.PublishContent()"]
        Val["xhsutil.CalcTitleLength()"]
    end

    subgraph "Automation Layer (xiaohongshu/)"
        Action["NewPublishImageAction()"]
        Page["rod.Page"]
    end

    Input --> Args
    Args --> Handler
    Handler --> Svc
    Svc --> Val
    Val --> Action
    Action --> Page
```
**Sources:** [mcp_server.go:19-28](), [mcp_server.go:122-152](), [service.go:175-239](), [xiaohongshu/publish_image.go]()

## CI/CD and Project Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CGO_ENABLED=0** | Environment variable used during build to ensure the binary is statically linked (no C dependencies). | [README.md:1-10]() |
| **cookies.json** | The local file where authenticated session data is stored after a successful login. | [service.go:98-101]() |
| **QR Login** | The process of generating a Xiaohongshu login QR code for the user to scan via the mobile app. | [service.go:127-145]() |
| **Donations** | The project's practice of donating all sponsorship funds to charity. | [DONATIONS.md:1-12]() |

**Sources:** [service.go:98-145](), [DONATIONS.md:1-12](), [README.md:1-10]()
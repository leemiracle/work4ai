<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 3 Architecture · fetched 2026-11-19 -->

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


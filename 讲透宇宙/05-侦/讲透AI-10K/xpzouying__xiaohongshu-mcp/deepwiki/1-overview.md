<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 1 Overview · fetched 2026-11-19 -->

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


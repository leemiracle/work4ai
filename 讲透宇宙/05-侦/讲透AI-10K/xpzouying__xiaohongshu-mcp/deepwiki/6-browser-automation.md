<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 6 Browser Automation · fetched 2026-11-19 -->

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


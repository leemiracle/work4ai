<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 4 Browser Management · fetched 2026-11-19 -->

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/puppeteer.connectoptions.md](docs/api/puppeteer.connectoptions.md)
- [packages/puppeteer-core/src/bidi/BrowserConnector.ts](packages/puppeteer-core/src/bidi/BrowserConnector.ts)
- [packages/puppeteer-core/src/cdp/BrowserConnector.ts](packages/puppeteer-core/src/cdp/BrowserConnector.ts)
- [packages/puppeteer-core/src/common/BrowserConnector.test.ts](packages/puppeteer-core/src/common/BrowserConnector.test.ts)
- [packages/puppeteer-core/src/common/BrowserConnector.ts](packages/puppeteer-core/src/common/BrowserConnector.ts)
- [packages/puppeteer-core/src/common/ConnectOptions.ts](packages/puppeteer-core/src/common/ConnectOptions.ts)
- [packages/puppeteer-core/src/common/Puppeteer.ts](packages/puppeteer-core/src/common/Puppeteer.ts)
- [packages/puppeteer-core/src/node/BrowserLauncher.ts](packages/puppeteer-core/src/node/BrowserLauncher.ts)
- [packages/puppeteer-core/src/node/FirefoxLauncher.test.ts](packages/puppeteer-core/src/node/FirefoxLauncher.test.ts)

</details>



Browser Management in Puppeteer encompasses browser installation, versioning, launching, configuration, and connection workflows across the `puppeteer`, `puppeteer-core`, and `@puppeteer/browsers` packages [packages/puppeteer-core/src/node/BrowserLauncher.ts:1-18](). This subsystem ensures that compatible browser binaries are correctly discovered, cached, configured, and spawned for automation tasks.

**Title: Browser Management Architecture**
```mermaid
graph TB
    subgraph "Puppeteer Core"
        BL["BrowserLauncher<br/>packages/puppeteer-core/src/node/BrowserLauncher.ts"]
        BC["_connectToBrowser<br/>packages/puppeteer-core/src/common/BrowserConnector.ts"]
        CO["ConnectOptions<br/>packages/puppeteer-core/src/common/ConnectOptions.ts"]
    end
    
    subgraph "Browsers Package"
        IB["InstalledBrowser<br/>@puppeteer/browsers"]
        L["launch<br/>@puppeteer/browsers"]
        EP["computeExecutablePath<br/>@puppeteer/browsers"]
    end
    
    BL -->|invokes| L
    BL -->|uses| EP
    BC -->|handles| CO
    BL -->|parses| CO
```
Sources: [packages/puppeteer-core/src/node/BrowserLauncher.ts:10-45](), [packages/puppeteer-core/src/common/BrowserConnector.ts:63-87]()

---

## 4.1. Browser Launching and Configuration

The launching and configuration subsystem is responsible for spawning browser instances, validating launch arguments, managing temporary or persistent user data directories, and establishing CDP or WebDriver BiDi connections. 

The base `BrowserLauncher` abstract class handles common launch lifecycles, including environment variable handling, signal interception (`SIGINT`, `SIGTERM`), slow motion (`slowMo`), and viewport defaults [packages/puppeteer-core/src/node/BrowserLauncher.ts:91-150](). Connection options (`ConnectOptions`) define parameters for attaching to existing browser endpoints via `_connectToBrowser`, supporting options such as `browserWSEndpoint`, `browserURL`, release channels, and URL filtering (`blocklist` and `allowlist`) [packages/puppeteer-core/src/common/ConnectOptions.ts:105-182](), [packages/puppeteer-core/src/common/BrowserConnector.ts:63-87]().

For details, see [Browser Launching and Configuration](#4.1).

Sources: [packages/puppeteer-core/src/node/BrowserLauncher.ts:91-241](), [packages/puppeteer-core/src/common/ConnectOptions.ts:105-239](), [packages/puppeteer-core/src/common/BrowserConnector.ts:63-195]()

---

## 4.2. Browser Version Management

Puppeteer maintains strict synchronization between library releases and browser versions to guarantee stability and prevent breaking changes from unverified upstream releases. Version metadata is tracked via version mapping tables and revision lists.

Browser channels (such as `chrome`, `chrome-beta`, `chrome-dev`, and `chrome-canary`) are mapped to corresponding automation targets [packages/puppeteer-core/src/common/ConnectOptions.ts:45-47](). Automated GitHub Actions workflows routinely check for upstream browser updates, executing tests against canary builds and generating automated pull requests to update version pins.

For details, see [Browser Version Management](#4.2).

Sources: [packages/puppeteer-core/src/common/ConnectOptions.ts:45-47]()

---

## 4.3. Configuration System

The configuration subsystem provides a unified mechanism for customizing Puppeteer's behavior through configuration files (such as `puppeteer.config.js` or `.puppeteerrc.cjs`), environment variables (`PUPPETEER_CACHE_DIR`, `PUPPETEER_SKIP_DOWNLOAD`), and programmatic options.

Cache directory resolution determines where downloaded browser binaries are stored across different operating systems (Linux, macOS, Windows), preventing redundant downloads during package installation.

For details, see [Configuration System](#4.3).

Sources: [packages/puppeteer-core/src/node/BrowserLauncher.ts:1-18](), [packages/puppeteer-core/src/common/BrowserConnector.ts:140-155]()

---


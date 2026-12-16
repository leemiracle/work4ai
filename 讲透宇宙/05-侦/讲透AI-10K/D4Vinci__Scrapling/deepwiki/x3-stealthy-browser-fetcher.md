<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · extra page Stealthy Browser Fetcher · fetched 2026-11-19 -->

# Stealthy Browser Fetcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [docs/assets/scrapling_shell_curl.png](docs/assets/scrapling_shell_curl.png)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/overview.md](docs/overview.md)
- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/fetchers/__init__.py](scrapling/fetchers/__init__.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/test_cloudflare_polling.py](tests/fetchers/test_cloudflare_polling.py)
- [tests/fetchers/test_cloudflare_readiness.py](tests/fetchers/test_cloudflare_readiness.py)

</details>



## Purpose and Scope

This page documents `StealthyFetcher` and `AsyncStealthyFetcher`, along with their underlying session managers (`StealthySession`, `AsyncStealthySession`, `RemoteSession`, `AsyncRemoteSession`) implemented in `scrapling/engines/_browsers/_stealth.py` [scrapling/engines/_browsers/_stealth.py:1-25]() and exposed via `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:7-115](). `StealthyFetcher` provides fully patched, stealthy browser automation designed to bypass advanced anti-bot protections (such as Cloudflare Turnstile and Interstitial challenges) through Chrome DevTools Protocol (CDP) leak patching, canvas fingerprint noise injection, WebRTC IP leak prevention, real Google Chrome integration, automated challenge solvers, and robust page action and wait workflows.

Sources: [scrapling/fetchers/stealth_chrome.py:7-115](), [scrapling/engines/_browsers/_stealth.py:1-25]()

---

## Architecture and Class Hierarchy

The stealth browser architecture separates synchronous and asynchronous static fetcher entrypoints from long-lived stateful session managers. It relies on `patchright`, a drop-in fork of Playwright that modifies the browser binary runtime to eliminate CDP detection vectors.

```mermaid
graph TB
    SF["StealthyFetcher"] -->|"instantiates"| SS["StealthySession"]
    ASF["AsyncStealthyFetcher"] -->|"instantiates"| ASS["AsyncStealthySession"]
    RS["RemoteSession"] -->|"inherits"| SS
    ARS["AsyncRemoteSession"] -->|"inherits"| ASS
    SS -->|"inherits"| SSM["StealthySessionMixin"]
    SS -->|"inherits"| SB["SyncSession"]
    ASS -->|"inherits"| SSM
    ASS -->|"inherits"| AB["AsyncSession"]
    SSM -->|"validates config via"| VAL["StealthConfig"]
    SB -->|"manages tabs via"| PP["PagePool"]
    AB -->|"manages tabs via"| PP
```
**Diagram: StealthyFetcher Class Architecture and Code Entities**

Sources: [scrapling/fetchers/stealth_chrome.py:7-115](), [scrapling/engines/_browsers/_stealth.py:16-25](), [scrapling/engines/_browsers/_base.py:48-61]()

---

## Core Classes and Methods

### Fetcher Entrypoints

- `StealthyFetcher`: Implements synchronous static methods (`fetch()`) in `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:7-64]() to execute one-off stealth browser requests by instantiating a `StealthySession`.
- `AsyncStealthyFetcher`: Implements asynchronous static methods (`async_fetch()`) in `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:67-115]() utilizing `AsyncStealthySession`.

### Session Managers and Remote CDP Connections

`StealthySession` and `AsyncStealthySession` manage persistent browser contexts using temporary user profiles or user-specified data directories (`scrapling/engines/_browsers/_stealth.py:24-106]`). 

Additionally, `RemoteSession` and `AsyncRemoteSession` connect to an already-running browser instance through the Chrome DevTools Protocol via a WebSocket or HTTP endpoint (`cdp_url`) (`scrapling/engines/_browsers/_validators.py:153-164` [scrapling/engines/_browsers/_validators.py:153-164]()).

| Class / Method | Description | Source Reference |
| -------------- | ----------- | ---------------- |
| `StealthySession.__init__` | Validates keyword arguments against `StealthConfig` and configures session parameters. | [scrapling/engines/_browsers/_stealth.py:40-81]() |
| `StealthySession.start` | Initializes `patchright`, launches persistent browser contexts, or connects over CDP (`cdp_url`). | [scrapling/engines/_browsers/_stealth.py:83-105]() |
| `RemoteSession` | Subclasses `StealthySession` to hook into external CDP endpoints with `new_context` configuration options. | [scrapling/engines/_browsers/_validators.py:153-164]() |

Sources: [scrapling/engines/_browsers/_stealth.py:24-106](), [scrapling/engines/_browsers/_validators.py:153-164]()

---

## Stealth and Anti-Detection Implementation

### Cloudflare Challenge Solver

When `solve_cloudflare=True` is passed to the fetcher, `StealthySession` [scrapling/engines/_browsers/_stealth.py:24-25]() automatically detects and interacts with Cloudflare challenges (Turnstile or Interstitial).

```mermaid
graph TD
    NAV["page.goto(url)"] --> WAIT["_wait_for_networkidle()"]
    WAIT --> DETECT{"_challenge_cleared()"}
    DETECT -- "False / Challenge Present" --> LOCATE["Locate Cloudflare Frame & Element Bounding Box"]
    DETECT -- "True / Clean Page" --> RESP["Return Response"]
    LOCATE --> CLICK["page.mouse.click(x, y)"]
    CLICK --> TIMEOUT["page.wait_for_timeout()"]
    TIMEOUT --> DETECT
```
**Diagram: Cloudflare Challenge Solving Flow**

- **Pattern Matching**: The module defines `__CF_PATTERN__` using regular expressions to identify Cloudflare challenge platform URLs (`scrapling/engines/_browsers/_stealth.py:19-20` [scrapling/engines/_browsers/_stealth.py:19-20]()).
- **Retry Capping**: Solves up to `__CF_MAX_SOLVE_ATTEMPTS__` (default 3) before terminating or raising errors (`scrapling/engines/_browsers/_stealth.py:21` [scrapling/engines/_browsers/_stealth.py:21]()).

Sources: [scrapling/engines/_browsers/_stealth.py:19-25]()

### Fingerprint Protection Options and CDP Connections

| Feature Flag | Parameter Key | Implementation Role |
| ------------ | ------------- | -------------------- |
| **Canvas Noise** | `hide_canvas` | Injects code to introduce stochastic noise into `HTMLCanvasElement` methods (`scrapling/engines/_browsers/_validators.py:141` [scrapling/engines/_browsers/_validators.py:141]()). |
| **WebRTC Blocking** | `block_webrtc` | Overrides WebRTC interfaces to respect proxy routing and prevent raw local IP address disclosures (`scrapling/engines/_browsers/_validators.py:142` [scrapling/engines/_browsers/_validators.py:142]()). |
| **WebGL Control** | `allow_webgl` | Toggles WebGL and WebGL 2.0 availability (`scrapling/engines/_browsers/_validators.py:140` [scrapling/engines/_browsers/_validators.py:140]()). |
| **Real Chrome Binary** | `real_chrome` | Launches a locally installed Google Chrome browser instance via `patchright` (`scrapling/engines/_browsers/_validators.py:85` [scrapling/engines/_browsers/_validators.py:85]()). |
| **CDP Connections** | `cdp_url` | Connects to an external browser instance via Chrome DevTools Protocol (`scrapling/engines/_browsers/_validators.py:154` [scrapling/engines/_browsers/_validators.py:154]()). |

Sources: [scrapling/engines/_browsers/_validators.py:85-164]()

---

## Page Actions, Setup, and Wait Strategies

`StealthySession` supports lifecycle hooks and precise loading controls for complex web applications:

- **`page_setup`**: A user-defined callable taking the `page` object, executed *before* navigation to register event listeners or route handlers (`scrapling/engines/_browsers/_validators.py:75` [scrapling/engines/_browsers/_validators.py:75]()).
- **`page_action`**: A user-defined callable taking the `page` object, executed *after* navigation and any Cloudflare solving for interaction automation (`scrapling/engines/_browsers/_validators.py:74` [scrapling/engines/_browsers/_validators.py:74]()).
- **Wait Mechanisms**:
  - `load_dom`: Waits for all JavaScript on the page to fully load and execute (`scrapling/engines/_browsers/_validators.py:66` [scrapling/engines/_browsers/_validators.py:66]()).
  - `network_idle`: Waits until there are no network connections for at least 500 ms (`scrapling/engines/_browsers/_validators.py:65` [scrapling/engines/_browsers/_validators.py:65]()).
  - `wait_selector` / `wait_selector_state`: Waits for a specific CSS selector to reach a given state before returning (`scrapling/engines/_browsers/_validators.py:68-69` [scrapling/engines/_browsers/_validators.py:68-69]()).
  - `wait`: Additional flat millisecond delay applied before closing the page (`scrapling/engines/_browsers/_validators.py:72` [scrapling/engines/_browsers/_validators.py:72]()).

Sources: [scrapling/engines/_browsers/_validators.py:65-75]()

---

## Configuration Parameters

`StealthySession` configuration is validated using `StealthConfig` definitions in `scrapling/engines/_browsers/_validators.py` [scrapling/engines/_browsers/_validators.py:139-152]().

| Parameter | Type | Default | Description |
| --------- | ---- | ------- | ----------- |
| `headless` | `bool` | `True` | Runs browser in headless or headful mode. |
| `solve_cloudflare` | `bool` | `False` | Automatically solve Cloudflare Turnstile/Interstitial challenges. |
| `hide_canvas` | `bool` | `False` | Apply random noise to canvas APIs. |
| `block_webrtc` | `bool` | `False` | Force WebRTC to obey proxy settings. |
| `allow_webgl` | `bool` | `True` | Keep WebGL and WebGL 2.0 active. |
| `real_chrome` | `bool` | `False` | Use local Google Chrome executable. |
| `cdp_url` | `str` | `""` | Connect to an existing browser via Chrome DevTools Protocol. |
| `page_action` | `Callable` | `None` | Custom automation function executed post-navigation. |
| `page_setup` | `Callable` | `None` | Custom setup function executed pre-navigation. |
| `proxy` | `str \| dict` | `None` | Proxy server URL or authentication dictionary. |
| `useragent` | `str` | `None` | Custom User-Agent string (auto-generated if omitted). |

Sources: [scrapling/engines/_browsers/_validators.py:59-152]()

---

## Resource Management and Page Pooling

`StealthySession` and `AsyncStealthySession` inherit page pooling mechanics from `SyncSession` and `AsyncSession` [scrapling/engines/_browsers/_base.py:48-61]().

- **Page Pooling (`PagePool`)**: Reuses open browser tabs up to `max_pages` limit to avoid overhead from reopening contexts (`scrapling/engines/_browsers/_base.py:57` [scrapling/engines/_browsers/_base.py:57]()).
- **Resource Interception**: When `disable_resources=True`, network routes intercept and drop non-essential assets (`font`, `image`, `media`, `stylesheet`, etc.) to accelerate loading times (`scrapling/engines/_browsers/_base.py:154-155` [scrapling/engines/_browsers/_base.py:154-155]()).
- **Domain Blocking**: `blocked_domains` accepts sets of domain names to block requests across sessions and subdomains (`scrapling/engines/_browsers/_base.py:139` [scrapling/engines/_browsers/_base.py:139]()).

Sources: [scrapling/engines/_browsers/_base.py:48-156]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · extra page Stealthy Browser Fetcher · fetched 2026-11-17 -->

# Stealthy Browser Fetcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/async/test_stealth_session.py](tests/fetchers/async/test_stealth_session.py)
- [tests/fetchers/sync/test_stealth_session.py](tests/fetchers/sync/test_stealth_session.py)
- [tests/fetchers/test_cloudflare_optional_widget.py](tests/fetchers/test_cloudflare_optional_widget.py)
- [tests/fetchers/test_cloudflare_solver.py](tests/fetchers/test_cloudflare_solver.py)

</details>



## Purpose and Scope

This page documents `StealthyFetcher` and `AsyncStealthyFetcher`, along with their session managers (`StealthySession`, `AsyncStealthySession`) implemented in `scrapling/engines/_browsers/_stealth.py` [scrapling/engines/_browsers/_stealth.py:1-23]() and exposed via `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:7-8](). Following the removal of the legacy `DynamicFetcher`, `StealthyFetcher` serves as Scrapling's single browser fetcher. It provides fully patched, stealthy browser automation designed to bypass advanced anti-bot protections (such as Cloudflare Turnstile/Interstitial, PerimeterX, and Akamai) through Chrome DevTools Protocol (CDP) leak patching, canvas fingerprint noise injection, WebRTC IP leak prevention, real Chrome integration, automated challenge solvers, and robust page action and wait workflows.

For low-level HTTP requests without a browser engine, see [Static HTTP Fetchers](2.3.1).

Sources: [scrapling/fetchers/stealth_chrome.py:7-11](), [scrapling/engines/_browsers/_stealth.py:23-25]()

---

## Architecture and Class Hierarchy

The stealth browser architecture separates synchronous and asynchronous static fetcher entrypoints from long-lived stateful session managers. It relies on `patchright`, a drop-in fork of Playwright that modifies the browser binary runtime to eliminate CDP detection vectors.

```mermaid
graph TB
    SF["StealthyFetcher"] -->|"instantiates"| SS["StealthySession"]
    ASF["AsyncStealthyFetcher"] -->|"instantiates"| ASS["AsyncStealthySession"]
    SS -->|"inherits"| SSM["StealthySessionMixin"]
    SS -->|"inherits"| SB["SyncSession"]
    ASS -->|"inherits"| SSM
    ASS -->|"inherits"| AB["AsyncSession"]
    SSM -->|"validates config via"| VAL["StealthConfig"]
    SB -->|"manages tabs via"| PP["PagePool"]
    AB -->|"manages tabs via"| PP
    SS -->|"launches via"| PR["patchright"]
    ASS -->|"launches via"| PR
```
**Diagram: StealthyFetcher Class Architecture and Code Entities**

Sources: [scrapling/fetchers/stealth_chrome.py:7-67](), [scrapling/engines/_browsers/_stealth.py:16-24](), [scrapling/engines/_browsers/_base.py:48-61]()

---

## Core Classes and Methods

### Fetcher Entrypoints

- `StealthyFetcher`: Implements synchronous static methods (`fetch()`) in `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:7-64]() to execute one-off stealth browser requests by instantiating a `StealthySession`.
- `AsyncStealthyFetcher`: Implements asynchronous static methods (`async_fetch()`) in `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:67-117]() utilizing `AsyncStealthySession`.

### Session Managers

`StealthySession` and `AsyncStealthySession` manage persistent browser contexts using temporary user profiles or user-specified data directories.

| Class / Method | Description | Source Reference |
| -------------- | ----------- | ---------------- |
| `StealthySession.__init__` | Validates keyword arguments against `StealthConfig` and configures session parameters. | [scrapling/engines/_browsers/_stealth.py:39-75]() |
| `StealthySession.start` | Initializes `patchright`, launches persistent browser contexts, or connects over CDP (`cdp_url`). | [scrapling/engines/_browsers/_stealth.py:83-110]() |
| `StealthySession.fetch` | Navigates to target URLs, applies page setups and actions, runs optional Cloudflare solving, and returns a `Response` object. | [scrapling/engines/_browsers/_stealth.py:107-160]() |

Sources: [scrapling/engines/_browsers/_stealth.py:23-150]()

---

## Stealth and Anti-Detection Implementation

### Cloudflare Challenge Solver

When `solve_cloudflare=True` is passed to the fetcher, `StealthySession._cloudflare_solver` [scrapling/engines/_browsers/_stealth.py:1-166]() automatically detects and interacts with Cloudflare challenges (Turnstile or Interstitial).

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
**Diagram: Cloudflare Challenge Solving Flow (`_cloudflare_solver`)**

- **Pattern Matching**: The module defines `__CF_PATTERN__` using regular expressions to identify Cloudflare challenge platform URLs (`scrapling/engines/_browsers/_stealth.py:19-20` [scrapling/engines/_browsers/_stealth.py:19-20]()).
- **Localized Challenge Detection**: Helper method `_challenge_cleared()` evaluates page content against localized strings (e.g., French "Un instant…") to determine if a challenge remains active [tests/fetchers/test_cloudflare_solver.py:16-27]().
- **Retry Capping**: Solves up to `__CF_MAX_SOLVE_ATTEMPTS__` (default 3) before terminating or raising errors [scrapling/engines/_browsers/_stealth.py:20]().

Sources: [scrapling/engines/_browsers/_stealth.py:19-21](), [tests/fetchers/test_cloudflare_solver.py:10-67]()

### Fingerprint Protection Options and CDP Connections

| Feature Flag | Parameter Key | Implementation Role |
| ------------ | ------------- | -------------------- |
| **Canvas Noise** | `hide_canvas` | Injects code to introduce stochastic noise into `HTMLCanvasElement` methods (`toDataURL`, `getImageData`) [scrapling/engines/_browsers/_stealth.py:63](). |
| **WebRTC Blocking** | `block_webrtc` | Overrides WebRTC interfaces to respect proxy routing and prevent raw local IP address disclosures [scrapling/engines/_browsers/_stealth.py:64](). |
| **WebGL Control** | `allow_webgl` | Toggles WebGL and WebGL 2.0 availability. Enabled by default because blocking WebGL entirely flags requests to strict WAFs [scrapling/engines/_browsers/_stealth.py:65](). |
| **Real Chrome Binary** | `real_chrome` | Launches a locally installed Google Chrome browser instance via `patchright` rather than bundled Chromium [scrapling/engines/_browsers/_stealth.py:62](). |
| **CDP Connections** | `cdp_url` | Connects to an external browser instance via Chrome DevTools Protocol (`ws://`, `wss://`, `http://`, `https://`) instead of launching a new instance [scrapling/engines/_browsers/_validators.py:42-50](). |
| **Locale Flags** | `locale` | Configures browser-wide launch arguments (`--lang`, `--accept-lang`) instead of detectable JS context overrides [tests/fetchers/test_cloudflare_solver.py:146-152](). |

Sources: [scrapling/engines/_browsers/_stealth.py:59-68](), [scrapling/engines/_browsers/_validators.py:42-50](), [tests/fetchers/test_cloudflare_solver.py:146-152]()

---

## Page Actions, Setup, and Wait Strategies

`StealthySession` supports lifecycle hooks and precise loading controls for complex web applications:

- **`page_setup`**: A user-defined callable taking the `page` object, executed *before* navigation. Used to register event listeners, custom request interception, or routes [scrapling/fetchers/stealth_chrome.py:31]().
- **`page_action`**: A user-defined callable taking the `page` object, executed *after* navigation and any Cloudflare solving. Used for interaction automation (clicking buttons, filling forms, scrolling) [scrapling/fetchers/stealth_chrome.py:30]().
- **Wait Mechanisms**:
  - `load_dom`: Waits for all JavaScript on the page to fully load and execute (`scrapling/engines/_browsers/_validators.py:66`).
  - `network_idle`: Waits until there are no network connections for at least 500 ms (`scrapling/engines/_browsers/_validators.py:65`).
  - `wait_selector` / `wait_selector_state`: Waits for a specific CSS selector to reach a given state (e.g., `attached`, `visible`) before returning (`scrapling/engines/_browsers/_validators.py:68-69`).
  - `wait`: Additional flat millisecond delay applied before closing the page and returning the `Response` object (`scrapling/engines/_browsers/_validators.py:72`).

Sources: [scrapling/fetchers/stealth_chrome.py:27-37](), [scrapling/engines/_browsers/_validators.py:65-79]()

---

## Configuration Parameters

`StealthySession` configuration is validated using `StealthConfig` definitions in `scrapling/engines/_browsers/_validators.py` [scrapling/engines/_browsers/_validators.py:144-156]().

| Parameter | Type | Default | Description |
| --------- | ---- | ------- | ----------- |
| `headless` | `bool` | `True` | Runs browser in headless or headful mode. |
| `solve_cloudflare` | `bool` | `False` | Automatically solve Cloudflare Turnstile/Interstitial challenges. |
| `hide_canvas` | `bool` | `False` | Apply random noise to canvas APIs. |
| `block_webrtc` | `bool` | `False` | Force WebRTC to obey proxy settings. |
| `allow_webgl` | `bool` | `True` | Keep WebGL and WebGL 2.0 active. |
| `real_chrome` | `bool` | `False` | Use local Google Chrome executable. |
| `cdp_url` | `str` | `None` | Connect to an existing browser via Chrome DevTools Protocol. |
| `page_action` | `Callable` | `None` | Custom automation function executed post-navigation. |
| `page_setup` | `Callable` | `None` | Custom setup function executed pre-navigation. |
| `proxy` | `str \| dict` | `None` | Proxy server URL or authentication dictionary. |
| `useragent` | `str` | `None` | Custom User-Agent string (auto-generated if omitted). |

Sources: [scrapling/engines/_browsers/_stealth.py:39-75](), [scrapling/engines/_browsers/_validators.py:144-156]()

---

## Resource Management and Page Pooling

`StealthySession` and `AsyncStealthySession` inherit page pooling mechanics from `SyncSession` and `AsyncSession` [scrapling/engines/_browsers/_base.py:48-61]().

- **Page Pooling (`PagePool`)**: Reuses open browser tabs up to `max_pages` limit to avoid overhead from reopening contexts (`scrapling/engines/_browsers/_page.py:46-108`).
- **Resource Interception**: When `disable_resources=True`, network routes intercept and drop non-essential assets (`font`, `image`, `media`, `stylesheet`, etc.) to accelerate loading times (`scrapling/engines/_browsers/_base.py:150-151`).
- **Domain Blocking**: `blocked_domains` accepts sets of domain names to block requests across sessions and subdomains (`scrapling/engines/_browsers/_base.py:135-141`).

Sources: [scrapling/engines/_browsers/_base.py:48-152](), [scrapling/engines/_browsers/_page.py:46-108]()

---


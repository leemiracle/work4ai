<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · extra page Playwright-Style CDP Examples · fetched 2026-11-17 -->

# Playwright-Style CDP Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/playwright/ReadMe.md](examples/cdp_mode/playwright/ReadMe.md)
- [examples/cdp_mode/playwright/raw_basic_async.py](examples/cdp_mode/playwright/raw_basic_async.py)
- [examples/cdp_mode/playwright/raw_bing_cap_async.py](examples/cdp_mode/playwright/raw_bing_cap_async.py)
- [examples/cdp_mode/playwright/raw_bing_cap_nested.py](examples/cdp_mode/playwright/raw_bing_cap_nested.py)
- [examples/cdp_mode/playwright/raw_bing_cap_sync.py](examples/cdp_mode/playwright/raw_bing_cap_sync.py)
- [examples/cdp_mode/playwright/raw_clearcote_sync.py](examples/cdp_mode/playwright/raw_clearcote_sync.py)
- [examples/cdp_mode/playwright/raw_footlocker_sync.py](examples/cdp_mode/playwright/raw_footlocker_sync.py)
- [examples/cdp_mode/playwright/raw_gas_info_async.py](examples/cdp_mode/playwright/raw_gas_info_async.py)
- [examples/cdp_mode/playwright/raw_gas_info_sync.py](examples/cdp_mode/playwright/raw_gas_info_sync.py)
- [examples/cdp_mode/playwright/raw_gitlab_async.py](examples/cdp_mode/playwright/raw_gitlab_async.py)
- [examples/cdp_mode/playwright/raw_planetmc_sync.py](examples/cdp_mode/playwright/raw_planetmc_sync.py)
- [examples/cdp_mode/playwright/raw_yc_news_async.py](examples/cdp_mode/playwright/raw_yc_news_async.py)
- [examples/cdp_mode/playwright/raw_yc_news_sync.py](examples/cdp_mode/playwright/raw_yc_news_sync.py)
- [examples/cdp_mode/raw_basic_async.py](examples/cdp_mode/raw_basic_async.py)
- [examples/cdp_mode/raw_gas_records.py](examples/cdp_mode/raw_gas_records.py)

</details>



## Purpose and Scope
This document covers **Stealthy Playwright Mode**, a specialized capability within SeleniumBase CDP Mode that attaches Microsoft's `playwright-python` framework to a stealthy, anti-bot-bypassed Chrome browser session via Chrome DevTools Protocol (CDP) remote-debugging URLs [`examples/cdp_mode/playwright/ReadMe.md:1-6`]. This architecture allows developers to combine SeleniumBase's fingerprint masking, UC Mode capabilities, and automated CAPTCHA-solving tools with Playwright's high-performance asynchronous and synchronous APIs without needing standard WebDriver (`chromedriver`) for pure CDP patterns [`examples/cdp_mode/playwright/ReadMe.md:31-133`].

---

## 1. Integration Patterns and Architecture

Stealthy Playwright Mode supports three distinct execution patterns depending on the requirements for concurrency, framework blending, and driver overhead [`examples/cdp_mode/playwright/ReadMe.md:24-95`]:

1. **Lightweight Sync Pattern (`sb_cdp`)**: Uses `sb_cdp.Chrome()` to launch a direct CDP browser instance without initializing Selenium WebDriver. Playwright connects synchronously via `connect_over_cdp()` [`examples/cdp_mode/playwright/ReadMe.md:31-46`].
2. **Full-Suite Nested Sync Pattern (`SB()`)**: Uses the SeleniumBase `SB()` context manager with `uc=True` and `sb.activate_cdp_mode()`. This provides concurrent access to Selenium WebDriver APIs, UC Mode patches, CDP methods, and Playwright methods in the same execution context [`examples/cdp_mode/playwright/ReadMe.md:48-64, 132-133`].
3. **Asynchronous Pattern (`cdp_driver`)**: Uses `cdp_driver.start_async()` in conjunction with `async_playwright()` to drive high-performance non-blocking scraping tasks using `async/await` syntax [`examples/cdp_mode/playwright/ReadMe.md:66-86`].

```mermaid
title "Playwright-Style CDP Integration Architecture"
graph TD
    A["UserScript"] --> B{"Choose Pattern"}
    B -->|sb_cdp| C["sb_cdp.Chrome()"]
    B -->|SB| D["SB(uc=True)"]
    B -->|cdp_driver| E["cdp_driver.start_async()"]
    
    C --> F["GetEndpointURL"]
    D -->|activate_cdp_mode| F
    E --> F
    
    F --> G["PlaywrightConnect"]
    G -->|sync_api| H["sync_playwright.connect_over_cdp()"]
    G -->|async_api| I["async_playwright.connect_over_cdp()"]
    
    H --> J["Playwright Page API"]
    I --> J
```
*Sources: `examples/cdp_mode/playwright/ReadMe.md:31-86`*

---

## 2. Synchronous CDP Integration (`sb_cdp` & `SB`)

### Lightweight Synchronous Pattern (`sb_cdp`)
The `sb_cdp` module provides a lightweight mechanism to launch a browser session managed directly through Chrome DevTools Protocol. The script initializes `sb_cdp.Chrome()`, extracts the WebSocket debugging endpoint via `sb.get_endpoint_url()`, and passes it to Playwright's `sync_api` [`examples/cdp_mode/playwright/ReadMe.md:31-46`]:

```python
from playwright.sync_api import sync_playwright
from seleniumbase import sb_cdp

sb = sb_cdp.Chrome(locale="en", ad_block=True)
endpoint_url = sb.get_endpoint_url()

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(endpoint_url)
    page = browser.contexts[0].pages[0]
    page.goto("https://example.com")
```
*Sources: `examples/cdp_mode/playwright/ReadMe.md:35-46`, `examples/cdp_mode/playwright/raw_footlocker_sync.py:1-14`*

### Nested Synchronous Pattern (`SB()`)
When both Selenium/SeleniumBase WebDriver APIs and Playwright selectors are required within the same test flow, the `SB` context manager initializes an Undetectable Chrome instance (`uc=True`), activates CDP mode, and exposes the debugging endpoint to Playwright [`examples/cdp_mode/playwright/ReadMe.md:48-64`]:

```python
from playwright.sync_api import sync_playwright
from seleniumbase import SB

with SB(uc=True, locale="en") as sb:
    sb.activate_cdp_mode()
    endpoint_url = sb.get_endpoint_url()

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(endpoint_url)
        page = browser.contexts[0].pages[0]
        page.goto("https://www.bing.com/turing/captcha/challenge")
        sb.solve_captcha()
        page.wait_for_timeout(2000)
```
*Sources: `examples/cdp_mode/playwright/ReadMe.md:48-64`, `examples/cdp_mode/playwright/raw_bing_cap_nested.py:1-14`*

```mermaid
title "Data Flow for Synchronous CDP Session"
graph LR
    subcode["Code Entities"]
    SBC["sb_cdp.Chrome()"] -->|GetEndpoint| URL["endpoint_url"]
    URL --> PW["sync_playwright().connect_over_cdp()"]
    PW --> Page["playwright.sync_api.Page"]
    Page --> Action["page.goto() / page.locator()"]
    
    style SBC fill:none,stroke:#000,stroke-width:1px
    style PW fill:none,stroke:#000,stroke-width:1px
```
*Sources: `examples/cdp_mode/playwright/ReadMe.md:35-46`*

---

## 3. Asynchronous CDP Integration (`cdp_driver`)

For high-throughput, non-blocking workflows, SeleniumBase provides `cdp_driver` designed for integration with Playwright's `async_api` [`examples/cdp_mode/playwright/ReadMe.md:66-86`]. 

```python
import asyncio
from playwright.async_api import async_playwright
from seleniumbase import cdp_driver

async def main():
    driver = await cdp_driver.start_async(locale="en")
    endpoint_url = driver.get_endpoint_url()

    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(endpoint_url)
        page = browser.contexts[0].pages[0]
        await page.goto("https://www.bing.com/turing/captcha/challenge")
        await driver.solve_captcha()
        await page.wait_for_timeout(2000)

if __name__ == "__main__":
    asyncio.run(main())
```
*Sources: `examples/cdp_mode/playwright/ReadMe.md:66-86`, `examples/cdp_mode/playwright/raw_bing_cap_async.py:1-19`*

---

## 4. Hybrid API Capabilities and Example Implementations

By bridging SeleniumBase CDP features with Playwright, scripts can leverage specialized methods like `sb.solve_captcha()` or `sb.save_as_pdf()` alongside Playwright's robust element locators and assertions (`expect`) [`examples/cdp_mode/playwright/ReadMe.md:128-133`].

### Fingerprint Verification Example (`raw_clearcote_sync.py`)
The `raw_clearcote_sync.py` script validates browser fingerprint integrity and exports audit logs as PDF documents by mixing SeleniumBase CDP execution with Playwright attachment [`examples/cdp_mode/playwright/raw_clearcote_sync.py:1-32`]:

- Opens target auditing URL via Playwright `page.goto()` [`examples/cdp_mode/playwright/raw_clearcote_sync.py:7-10`]
- Executes UI interactions using SeleniumBase CDP selectors [`examples/cdp_mode/playwright/raw_clearcote_sync.py:11-18`]
- Asserts success elements and exports results to PDF via `sb.save_as_pdf()` [`examples/cdp_mode/playwright/raw_clearcote_sync.py:20-31`]

Sources: `examples/cdp_mode/playwright/raw_clearcote_sync.py:1-32`

---

## Summary of Framework Differences

| Feature | `sb_cdp` (Sync) | `SB()` (Nested Sync) | `cdp_driver` (Async) |
| :--- | :--- | :--- | :--- |
| **Driver Dependency** | None (Pure CDP) | WebDriver (`uc_driver`) | None (Pure CDP async) |
| **Playwright API** | `playwright.sync_api` | `playwright.sync_api` | `playwright.async_api` |
| **Concurrency Model**| Synchronous / Blocking | Synchronous / Hybrid | Asynchronous (`async/await`) |
| **Best Used For** | Lightweight stealth scraping | Full Selenium + Playwright tests | High-concurrency async crawling |

*Sources: `examples/cdp_mode/playwright/ReadMe.md:31-95`*

---


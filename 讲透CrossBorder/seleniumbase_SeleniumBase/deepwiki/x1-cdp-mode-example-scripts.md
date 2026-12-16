<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · extra page CDP Mode Example Scripts · fetched 2026-11-17 -->

# CDP Mode Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/playwright/raw_cf_cap_sync.py](examples/cdp_mode/playwright/raw_cf_cap_sync.py)
- [examples/cdp_mode/playwright/raw_google_sync.py](examples/cdp_mode/playwright/raw_google_sync.py)
- [examples/cdp_mode/playwright/raw_nike_sync.py](examples/cdp_mode/playwright/raw_nike_sync.py)
- [examples/cdp_mode/playwright/raw_walmart_sync.py](examples/cdp_mode/playwright/raw_walmart_sync.py)
- [examples/cdp_mode/raw_ahrefs.py](examples/cdp_mode/raw_ahrefs.py)
- [examples/cdp_mode/raw_async.py](examples/cdp_mode/raw_async.py)
- [examples/cdp_mode/raw_basic_cdp.py](examples/cdp_mode/raw_basic_cdp.py)
- [examples/cdp_mode/raw_basic_mobile.py](examples/cdp_mode/raw_basic_mobile.py)
- [examples/cdp_mode/raw_bestwestern.py](examples/cdp_mode/raw_bestwestern.py)
- [examples/cdp_mode/raw_cdp.py](examples/cdp_mode/raw_cdp.py)
- [examples/cdp_mode/raw_cdp_downloads.py](examples/cdp_mode/raw_cdp_downloads.py)
- [examples/cdp_mode/raw_cdp_gitlab.py](examples/cdp_mode/raw_cdp_gitlab.py)
- [examples/cdp_mode/raw_cdp_google.py](examples/cdp_mode/raw_cdp_google.py)
- [examples/cdp_mode/raw_cdp_mobile.py](examples/cdp_mode/raw_cdp_mobile.py)
- [examples/cdp_mode/raw_cdp_nike.py](examples/cdp_mode/raw_cdp_nike.py)
- [examples/cdp_mode/raw_cdp_pixelscan.py](examples/cdp_mode/raw_cdp_pixelscan.py)
- [examples/cdp_mode/raw_cdp_planetmc.py](examples/cdp_mode/raw_cdp_planetmc.py)
- [examples/cdp_mode/raw_cdp_walmart.py](examples/cdp_mode/raw_cdp_walmart.py)
- [examples/cdp_mode/raw_cdp_with_sb.py](examples/cdp_mode/raw_cdp_with_sb.py)
- [examples/cdp_mode/raw_cdp_yc_news.py](examples/cdp_mode/raw_cdp_yc_news.py)
- [examples/cdp_mode/raw_cf.py](examples/cdp_mode/raw_cf.py)
- [examples/cdp_mode/raw_cf_captcha.py](examples/cdp_mode/raw_cf_captcha.py)
- [examples/cdp_mode/raw_cf_clearance.py](examples/cdp_mode/raw_cf_clearance.py)
- [examples/cdp_mode/raw_chatgpt.py](examples/cdp_mode/raw_chatgpt.py)
- [examples/cdp_mode/raw_fingerprint.py](examples/cdp_mode/raw_fingerprint.py)
- [examples/cdp_mode/raw_footlocker.py](examples/cdp_mode/raw_footlocker.py)
- [examples/cdp_mode/raw_gettyimages.py](examples/cdp_mode/raw_gettyimages.py)
- [examples/cdp_mode/raw_gitlab.py](examples/cdp_mode/raw_gitlab.py)
- [examples/cdp_mode/raw_glassdoor.py](examples/cdp_mode/raw_glassdoor.py)
- [examples/cdp_mode/raw_hacker_news.py](examples/cdp_mode/raw_hacker_news.py)
- [examples/cdp_mode/raw_hyatt.py](examples/cdp_mode/raw_hyatt.py)
- [examples/cdp_mode/raw_indeed.py](examples/cdp_mode/raw_indeed.py)
- [examples/cdp_mode/raw_mobile_async.py](examples/cdp_mode/raw_mobile_async.py)
- [examples/cdp_mode/raw_mobile_gitlab.py](examples/cdp_mode/raw_mobile_gitlab.py)
- [examples/cdp_mode/raw_mobile_roblox.py](examples/cdp_mode/raw_mobile_roblox.py)
- [examples/cdp_mode/raw_multi_c_async.py](examples/cdp_mode/raw_multi_c_async.py)
- [examples/cdp_mode/raw_multi_captcha.py](examples/cdp_mode/raw_multi_captcha.py)
- [examples/cdp_mode/raw_nike.py](examples/cdp_mode/raw_nike.py)
- [examples/cdp_mode/raw_pixelscan.py](examples/cdp_mode/raw_pixelscan.py)
- [examples/cdp_mode/raw_pokemon.py](examples/cdp_mode/raw_pokemon.py)
- [examples/cdp_mode/raw_priceline.py](examples/cdp_mode/raw_priceline.py)
- [examples/cdp_mode/raw_publication.py](examples/cdp_mode/raw_publication.py)
- [examples/cdp_mode/raw_req_async.py](examples/cdp_mode/raw_req_async.py)
- [examples/cdp_mode/raw_req_mod.py](examples/cdp_mode/raw_req_mod.py)
- [examples/cdp_mode/raw_req_sb.py](examples/cdp_mode/raw_req_sb.py)
- [examples/cdp_mode/raw_res_nike.py](examples/cdp_mode/raw_res_nike.py)
- [examples/cdp_mode/raw_res_sb.py](examples/cdp_mode/raw_res_sb.py)
- [examples/cdp_mode/raw_stopandshop.py](examples/cdp_mode/raw_stopandshop.py)
- [examples/cdp_mode/raw_theaters.py](examples/cdp_mode/raw_theaters.py)
- [examples/cdp_mode/raw_timezone.py](examples/cdp_mode/raw_timezone.py)
- [examples/cdp_mode/raw_timezone_sb.py](examples/cdp_mode/raw_timezone_sb.py)
- [examples/cdp_mode/raw_turnstile.py](examples/cdp_mode/raw_turnstile.py)
- [examples/cdp_mode/raw_walmart.py](examples/cdp_mode/raw_walmart.py)
- [examples/raw_cf.py](examples/raw_cf.py)
- [examples/raw_games.py](examples/raw_games.py)
- [examples/raw_order_tickets.py](examples/raw_order_tickets.py)
- [examples/raw_pixelscan.py](examples/raw_pixelscan.py)

</details>



## Purpose and Scope
This section surveys the example scripts located in the `examples/cdp_mode/` directory. These scripts demonstrate advanced automation patterns using Chrome DevTools Protocol (CDP) Mode in SeleniumBase. They cover stealth scraping of heavily protected enterprise sites (such as Walmart, Priceline, Hyatt, and Footlocker), automated CAPTCHA handling, fingerprint validation, timezone/locale manipulation, and concurrent multi-driver or asynchronous execution models.

---

## 1. Stealth Scraping and Bot Bypass
Enterprise websites employ sophisticated anti-bot systems (e.g., PerimeterX, Cloudflare, Akamai) that detect and block standard WebDriver instances. SeleniumBase CDP Mode example scripts bypass these checks by launching browsers with Undetectable Chrome (`uc=True`) and switching the protocol layer to raw CDP commands via `activate_cdp_mode()`.

For example, `examples/cdp_mode/raw_walmart.py` initializes a stealth session, removes obstructive ad overlays, and extracts product titles and pricing dynamically:

```python
from seleniumbase import SB

with SB(uc=True, test=True, ad_block=True) as sb:
    sb.activate_cdp_mode()
    sb.goto("https://www.walmart.com/")
    ...
```
*(See `examples/cdp_mode/raw_walmart.py:1-36`)*

Similarly, `examples/cdp_mode/raw_priceline.py` handles PerimeterX bot detection by setting locale and guest flags (`locale="en", guest=True, pls="none"`), interacting with dynamic input dropdowns, closing calendar/overlay elements, and iterating through hotel results:

```python
with SB(uc=True, test=True, locale="en", guest=True, pls="none") as sb:
    sb.activate_cdp_mode()
    sb.goto("https://www.priceline.com")
    ...
```
*(See `examples/cdp_mode/raw_priceline.py:1-51`)*

Hotel searches on sites like Hyatt are handled in `examples/cdp_mode/raw_hyatt.py`, which rejects cookie banners (`#onetrust-reject-all-handler`) and types destination queries into search inputs:

```python
with SB(uc=True, test=True, locale="en", guest=True) as sb:
    sb.activate_cdp_mode()
    sb.goto("https://www.hyatt.com/")
    ...
```
*(See `examples/cdp_mode/raw_hyatt.py:1-37`)*

### Diagram: Stealth Scraping Data Flow and Code Mapping
The following diagram maps high-level stealth scraping operations to their corresponding code entities in the `examples/cdp_mode/` scripts.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Initialize Stealth Browser"] --> B["Bypass Bot Detection"]
        B --> C["Remove Ad Overlays"]
        C --> D["Extract Product Data & Prices"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["SB(uc=True, ad_block=True)"] --> F["sb.activate_cdp_mode()"]
        F --> G["sb.remove_elements()"]
        G --> H["sb.find_elements() & item.query_selector()"]
    end

    A === E
    B === F
    C === G
    D === H
```

*Sources: `examples/cdp_mode/raw_walmart.py`, `examples/cdp_mode/raw_priceline.py`, `examples/cdp_mode/raw_hyatt.py`*

---

##  2. CAPTCHA Handling and Fingerprint Verification
Scripts in `examples/cdp_mode/` validate fingerprint integrity and execute automated solvers when interactive challenges appear. 

In `examples/raw_pixelscan.py`, SeleniumBase verifies that browser fingerprint masking and bot detection mechanisms show consistent status:

```python
with SB(uc=True, test=True, guest=True) as sb:
    sb.activate_cdp_mode(ad_block=True)
    sb.goto("https://pixelscan.net/fingerprint-check")
    sb.remove_element("div.header-promo")
    sb.assert_text("No automated behavior", "pxlscn-bot-detection")
    sb.assert_text("No masking detected", "pxlscn-fingerprint-masking")
```
*(See `examples/raw_pixelscan.py:1-17`)*

When navigating sites that trigger bot challenges (such as Indeed corporate search), scripts check for element presence and invoke `sb.solve_captcha()` to bypass verification walls:

```python
with SB(uc=True, test=True) as sb:
    sb.activate_cdp_mode()
    sb.goto("https://www.indeed.com/companies/search")
    sb.solve_captcha()
    search_box = "input#company-search"
    if not sb.is_element_present(search_box):
        sb.solve_captcha()
```
*(See `examples/cdp_mode/raw_indeed.py:1-34`)*

### Sources
* `examples/raw_pixelscan.py:1-17`
* `examples/cdp_mode/raw_indeed.py:1-34`

---

## 3. Asynchronous and Pure CDP Execution Patterns
SeleniumBase supports executing CDP commands directly without instantiating a full WebDriver server via `sb_cdp`. The `examples/cdp_mode/raw_async.py` script illustrates three distinct patterns: pure asynchronous execution using `cdp_driver.start_async()`, synchronous wrapping with event loops using `cdp_driver.start_sync()`, and simplified helper usage via `sb_cdp.Chrome()`.

```python
async def main():
    url = "https://seleniumbase.io/simple/login"
    driver = await cdp_driver.start_async()
    page = await driver.get(url, lang="en")
    await page.type("#username", "demo_user")
    await page.type("#password", "secret_pass")
    await page.click("#log-in")
    driver.quit()
```
*(See `examples/cdp_mode/raw_async.py:1-75`)*

### Diagram: Asynchronous CDP Driver Architecture
This diagram illustrates the relationship between async driver initializations, page navigation, and element selection routines.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        StartAsync["Start Async CDP Driver"] --> GetPage["Navigate to URL & Get Page"]
        GetPage --> Interact["Type Credentials & Click Element"]
        Interact --> QueryAsync["Query DOM Elements Asynchronously"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DriverStart["cdp_driver.start_async()"] --> PageGet["driver.get(url, lang='en')"]
        PageGet --> PageAction["await page.type() & await page.click()"]
        PageAction --> PageSelect["await page.select() & query_selector_all_async()"]
    end

    StartAsync === DriverStart
    GetPage === PageGet
    Interact === PageAction
    QueryAsync === PageSelect
```

*Sources: `examples/cdp_mode/raw_async.py`*

---

## 4. Playwright-Style CDP Integration
SeleniumBase CDP sessions can be exposed via an endpoint URL, enabling external frameworks like Playwright to attach directly to the running browser session. 

In `examples/cdp_mode/playwright/raw_walmart_sync.py`, an `sb_cdp.Chrome` instance is launched, its endpoint URL is extracted via `sb.get_endpoint_url()`, and Playwright's synchronous API connects over CDP to drive the page:

```python
from playwright.sync_api import sync_playwright
from seleniumbase import sb_cdp

sb = sb_cdp.Chrome(locale="en", guest=True)
sb.goto("https://www.walmart.com/")
endpoint_url = sb.get_endpoint_url()

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp(endpoint_url)
    page = browser.contexts[0].pages[0]
    ...
```
*(See `examples/cdp_mode/playwright/raw_walmart_sync.py:1-53`)*

### Sources
* `examples/cdp_mode/playwright/raw_walmart_sync.py:1-53`

---


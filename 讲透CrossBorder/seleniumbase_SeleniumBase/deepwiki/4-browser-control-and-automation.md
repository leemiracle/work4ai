<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 4 Browser Control and Automation · fetched 2026-11-17 -->

# Browser Control and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/ReadMe.md](examples/cdp_mode/ReadMe.md)
- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [help_docs/cdp_mode_methods.md](help_docs/cdp_mode_methods.md)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/core/detect_b_ver.py](seleniumbase/core/detect_b_ver.py)
- [seleniumbase/core/sb_cdp.py](seleniumbase/core/sb_cdp.py)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)
- [seleniumbase/undetected/__init__.py](seleniumbase/undetected/__init__.py)
- [seleniumbase/undetected/cdp_driver/browser.py](seleniumbase/undetected/cdp_driver/browser.py)
- [seleniumbase/undetected/cdp_driver/cdp_util.py](seleniumbase/undetected/cdp_driver/cdp_util.py)
- [seleniumbase/undetected/cdp_driver/config.py](seleniumbase/undetected/cdp_driver/config.py)
- [seleniumbase/undetected/cdp_driver/connection.py](seleniumbase/undetected/cdp_driver/connection.py)
- [seleniumbase/undetected/cdp_driver/element.py](seleniumbase/undetected/cdp_driver/element.py)
- [seleniumbase/undetected/cdp_driver/tab.py](seleniumbase/undetected/cdp_driver/tab.py)

</details>



This page provides a high-level overview of how SeleniumBase manages browser processes, coordinates the three operational modes (Standard, UC, and CDP), and supports multi-browser execution. 

For deep technical details, implementation specifics, and advanced usage patterns, refer to the child pages linked throughout this document.

---

## Operational Modes Architecture

SeleniumBase provides three distinct modes for driving web browsers, targeting different levels of stealth and protocol control. All modes are orchestrated via `seleniumbase/core/browser_launcher.py` [seleniumbase/core/browser_launcher.py:1-106]() and configured through pytest options [seleniumbase/plugins/pytest_plugin.py:25-115]() or context managers [seleniumbase/plugins/sb_manager.py:31-120]().

```mermaid
graph TD
  CLI["CLI / SB() Context Manager"] --> BL["browser_launcher.py"]
  BL --> |"--browser=chrome"| STD["Standard Selenium Mode\n(selenium.webdriver.*)"]
  BL --> |"--uc / --undetected"| UC["Undetectable Chrome Mode\n(undetected.Chrome)"]
  UC --> |"sb.activate_cdp_mode()"| CDP["CDP Mode\n(cdp_driver.Browser + sb_cdp.CDPMethods)"]
  CLI --> |"sb_cdp.Chrome()"| PURE_CDP["Pure CDP Mode\n(sb_cdp)"]
```

Sources: [seleniumbase/core/browser_launcher.py:1-106](), [seleniumbase/plugins/pytest_plugin.py:25-115](), [seleniumbase/plugins/sb_manager.py:31-120]()

---

## 4.1. Browser Launcher and Driver Management

The core engine responsible for launching browser processes, resolving binary paths, managing driver executables, and applying command-line options is implemented in `seleniumbase/core/browser_launcher.py`. It inspects environment variables, sets up system paths for bundled driver binaries (`DRIVER_DIR`), integrates proxy helpers (`proxy_helper`), and attaches extended automation methods to driver instances via `extend_driver()`.

For comprehensive details on driver downloading, process handling, and environment setup, see [Browser Launcher and Driver Management](#4.1).

Sources: [seleniumbase/core/browser_launcher.py:1-163](), [seleniumbase/core/proxy_helper.py:1-50]()

---

## 4.2. Standard Selenium Mode

Standard Selenium Mode uses standard WebDriver protocols to interact with supported web browsers (Chrome, Edge, Firefox, Safari, and others). Configuration options such as `--browser`, `--headless`, `--headless1`, `--headless2`, and page load strategies (`--pls`) control how WebDriver initializes and executes test instructions.

For full documentation on standard browser configuration and execution patterns, see [Standard Selenium Mode](#4.2).

Sources: [seleniumbase/plugins/pytest_plugin.py:25-78](), [seleniumbase/plugins/selenium_plugin.py:14-106]()

---

## 4.3. Undetectable Chrome Mode (UC Mode)

UC Mode patches `chromedriver` (via `patcher.py` and `undetected-chromedriver`) to evade bot detection systems such as Cloudflare and Akamai. It relies on disconnecting and reconnecting WebDriver at strategic points during navigation, utilizing specialized helper methods like `uc_open_with_reconnect()` and CAPTCHA solving hooks.

For detailed coverage of driver patching, stealth initialization, and UC navigation patterns, see [Undetectable Chrome Mode (UC Mode)](#4.3).

Sources: [seleniumbase/undetected/__init__.py:35-133](), [seleniumbase/core/browser_launcher.py:551-632]()

---

## 4.4. Chrome DevTools Protocol Mode (CDP Mode)

CDP Mode interacts directly with the browser using the Chrome DevTools Protocol via the `cdp_driver` package and `MyCDP`. It can be activated from within a UC session using `activate_cdp_mode()` or run independently via Pure CDP Mode (`sb_cdp.Chrome()`), exposing synchronous wrappers in `sb_cdp.py` for high-performance stealth automation and Playwright integration.

For a complete breakdown of the CDP architecture, tab/connection management, and helper APIs, see [Chrome DevTools Protocol Mode (CDP Mode)](#4.4).

Sources: [seleniumbase/core/sb_cdp.py:22-45](), [seleniumbase/undetected/cdp_driver/browser.py:62-145]()

---

## 4.5. Multi-Browser and Multi-Driver Support

SeleniumBase supports simultaneous multi-browser testing, remote grids (Selenium Grid, BrowserStack, Sauce Labs), browser switching within a single test run, and automatic binary version detection via `detect_b_ver.py`. 

For details on managing multiple concurrent drivers, remote capabilities, and browser version resolution, see [Multi-Browser and Multi-Driver Support](#4.5).

Sources: [seleniumbase/core/detect_b_ver.py:34-50](), [seleniumbase/core/browser_launcher.py:399-440]()

---


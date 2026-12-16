# Page: SeleniumBase Overview

# SeleniumBase Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/Workflows.md](.github/Workflows.md)
- [README.md](README.md)
- [_config.yml](_config.yml)
- [examples/ReadMe.md](examples/ReadMe.md)
- [examples/boilerplates/ReadMe.md](examples/boilerplates/ReadMe.md)
- [examples/desktop_apps/ReadMe.md](examples/desktop_apps/ReadMe.md)
- [examples/desktop_apps/recorder.py](examples/desktop_apps/recorder.py)
- [examples/example_logs/ReadMe.md](examples/example_logs/ReadMe.md)
- [examples/migration/protractor/ReadMe.md](examples/migration/protractor/ReadMe.md)
- [examples/migration/raw_selenium/ReadMe.md](examples/migration/raw_selenium/ReadMe.md)
- [help_docs/ReadMe.md](help_docs/ReadMe.md)
- [help_docs/customizing_test_runs.md](help_docs/customizing_test_runs.md)
- [help_docs/features_list.md](help_docs/features_list.md)
- [help_docs/recorder_mode.md](help_docs/recorder_mode.md)
- [help_docs/thank_you.md](help_docs/thank_you.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs_build/img/logo3a.png](mkdocs_build/img/logo3a.png)
- [mkdocs_build/img/logo3b.png](mkdocs_build/img/logo3b.png)
- [mkdocs_build/prepare.py](mkdocs_build/prepare.py)
- [seleniumbase/ReadMe.md](seleniumbase/ReadMe.md)
- [seleniumbase/utilities/selenium_ide/ReadMe.md](seleniumbase/utilities/selenium_ide/ReadMe.md)

</details>



This document introduces the SeleniumBase framework, explaining its fundamental purpose, high-level architecture, and major components. It serves as an entry point for understanding how the system is organized and how its parts interact.

For installation and setup instructions, see [Installation and Setup](#2). For detailed API reference, see [API Reference](#9). For framework internals like `BaseCase` and page actions, see [Core Framework](#3).

---

## Purpose and Design Philosophy

SeleniumBase is an all-in-one Python framework for browser automation, web crawling, testing, and scraping [README.md:14](). It is built on top of Selenium WebDriver and [pytest](https://docs.pytest.org/en/latest/) [README.md:55](). The framework's core design goals are:

1. **Reliability**: Automatic smart-waiting improves reliability and prevents flaky tests [help_docs/features_list.md:12]().
2. **Ease of use**: Simple, high-level API abstracts Selenium complexity, supporting 25 unique syntax formats [examples/ReadMe.md:9]().
3. **Flexibility**: Multiple test syntax formats and execution modes (Standard, UC, CDP) support diverse workflows [help_docs/features_list.md:8-19]().
4. **Stealth**: Advanced modes like **UC Mode** and **CDP Mode** bypass bot-detection systems and handle CAPTCHAs [README.md:57]().
5. **Productivity**: Built-in tooling for test generation (Recorder), real-time dashboards, and interactive GUIs [help_docs/features_list.md:15-35]().

The framework is distributed as a PyPI package and integrates with `pytest`, `pynose`, and `behave` test runners [help_docs/features_list.md:11]().

Sources: [README.md:1-78](), [help_docs/features_list.md:1-45]()

---

## 1.1. What is SeleniumBase

SeleniumBase is designed to address the common pain points of raw Selenium WebDriver automation, such as explicit wait boilerplate, flaky element locators, complex configuration overhead, and aggressive anti-bot protections [help_docs/features_list.md:7-12](). By wrapping WebDriver inside the `BaseCase` class (`seleniumbase/fixtures/base_case.py`) and providing an extensive suite of console commands (`seleniumbase/console_scripts/run.py`), SeleniumBase allows engineers to write concise, maintainable end-to-end tests and scraping scripts [README.md:13]().

For details, see [What is SeleniumBase](#1.1).

Sources: [README.md:13](), [seleniumbase/fixtures/base_case.py:1-50](), [seleniumbase/console_scripts/run.py:1-40]()

---

## 1.2. Key Features and Capabilities

SeleniumBase provides a rich set of built-in features that extend standard browser automation:
- **Auto-Waits**: Automatic smart-waiting on page elements to eliminate flakiness without manual `WebDriverWait` calls [help_docs/features_list.md:12]().
- **UC Mode & CDP Mode**: Specialized stealth execution modes (`--uc` and `activate_cdp_mode()`) designed to evade bot detection and solve CAPTCHAs [help_docs/features_list.md:8]().
- **Recorder Mode**: Interactive browser extension tools (`sbase mkrec`) that automatically generate Python test code from user actions [help_docs/features_list.md:10]().
- **Dashboards and Reports**: Real-time test execution summaries via `--dashboard` and `--html=report.html` [help_docs/features_list.md:15]().
- **Multi-Browser & Mobile**: Support for Chrome, Edge, Firefox, Safari, and Chromium mobile emulation via `--mobile` [help_docs/features_list.md:16-19]().
- **BDD & AI Integration**: Native integration with `behave` (BDD) and an MCP server (`mcp_servers/`) for connecting SeleniumBase to AI agent harnesses [help_docs/features_list.md:11-13]().

For details, see [Key Features and Capabilities](#1.2).

Sources: [help_docs/features_list.md:7-45](), [mcp_servers/README.md:1-30]()

---

## 1.3. Architecture and Component Overview

The codebase is organized into modular layers that separate test fixtures, browser launching logic, configuration, command-line execution, and plugin systems [seleniumbase/ReadMe.md:1-20]().

**Diagram 1: SeleniumBase Subsystem Architecture**
```mermaid
graph TB
    subgraph Distribution["Package Distribution Layer"]
        SETUP["setup.py<br/>Package Metadata"]
        PYPI["PyPI Distribution"]
        ENTRY["Console Entry Points<br/>sbase / seleniumbase"]
    end
    
    subgraph CoreFramework["Core Test Framework"]
        BASECASE["BaseCase<br/>seleniumbase/fixtures/base_case.py"]
        PAGEACTIONS["page_actions.py<br/>Element Interaction"]
        JSUTILS["js_utils.py<br/>JavaScript Execution"]
    end
    
    subgraph BrowserControl["Browser Control Layer"]
        LAUNCHER["browser_launcher.py<br/>WebDriver Setup"]
        CDP["cdp_driver / mycdp<br/>Chrome DevTools Protocol"]
        UC["UC Mode<br/>Bot Detection Bypass"]
    end
    
    subgraph CLI["Command-Line Tools"]
        CONSOLE["console_scripts/run.py<br/>Command Router"]
        RECORDER["Recorder Extension<br/>Test Generation"]
        COMMANDER["sbase gui<br/>Pytest Commander"]
    end
    
    subgraph Config["Configuration"]
        SETTINGS["config/settings.py<br/>Global Defaults"]
        CONSTANTS["config/constants.py<br/>Enums"]
    end
    
    subgraph Plugins["Plugin System"]
        PYTEST_PLUGIN["pytest_plugin.py<br/>CLI Options"]
        NOSE_PLUGINS["pynose integration"]
        BEHAVE_PLUGINS["behave_sb.py"]
    end
    
    SETUP --> PYPI
    PYPI --> ENTRY
    ENTRY --> CONSOLE
    
    BASECASE --> PAGEACTIONS
    BASECASE --> JSUTILS
    BASECASE --> LAUNCHER
    
    LAUNCHER --> CDP
    LAUNCHER --> UC
    
    PYTEST_PLUGIN --> BASECASE
    
    SETTINGS --> BASECASE
    
    CONSOLE --> RECORDER
    CONSOLE --> COMMANDER
    
    BEHAVE_PLUGINS --> BASECASE
```
Sources: [setup.py:351-364](), [README.md:1-100](), [seleniumbase/ReadMe.md:1-20]()

The following diagram bridges natural language test specifications to exact code entities within the repository:

**Diagram 2: Code Entity Mapping (API to Execution)**
```mermaid
graph LR
    subgraph UserLevel["Test Author Interface"]
        TEST["Test Class<br/>inherits BaseCase"]
        METHODS["self.open()<br/>self.click()<br/>self.type()"]
    end
    
    subgraph CoreAPI["Core API Layer"]
        BASECASE_FILE["seleniumbase/fixtures/<br/>base_case.py<br/>BaseCase class"]
        PAGE_ACTIONS["seleniumbase/fixtures/<br/>page_actions.py<br/>wait_for_element_visible"]
        JS_UTILS["seleniumbase/fixtures/<br/>js_utils.py<br/>execute_script"]
    end
    subgraph WebDriver["WebDriver Layer"]
        LAUNCHER_FILE["seleniumbase/core/<br/>browser_launcher.py<br/>get_driver()"]
        DRIVER["self.driver<br/>selenium.webdriver"]
    end
    TEST --> BASECASE_FILE
    METHODS --> PAGE_ACTIONS
    METHODS --> JS_UTILS
    BASECASE_FILE --> LAUNCHER_FILE
    LAUNCHER_FILE --> DRIVER
```
Sources: [seleniumbase/fixtures/base_case.py:1-50](), [seleniumbase/core/browser_launcher.py:1-40](), [seleniumbase/fixtures/page_actions.py:1-30]()

For details, see [Architecture and Component Overview](#1.3).

---

## 1.4. Example Suites and Learning Path

The `examples/` directory contains hundreds of demonstration scripts covering basic testing, boilerplates, migration samples, BDD features, visual testing, tours, charts, presentations, and CDP/stealth patterns [mkdocs.yml:91-139](). New users should start with basic scripts like `my_first_test.py` and progress to advanced stealth and CDP workflows [examples/ReadMe.md:20-50]().

For details, see [Example Suites and Learning Path](#1.4).

Sources: [examples/ReadMe.md:1-50](), [mkdocs.yml:91-139]()

---

# Page: What is SeleniumBase

# What is SeleniumBase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_config.yml](_config.yml)
- [examples/ReadMe.md](examples/ReadMe.md)
- [examples/example_logs/ReadMe.md](examples/example_logs/ReadMe.md)
- [help_docs/ReadMe.md](help_docs/ReadMe.md)
- [help_docs/customizing_test_runs.md](help_docs/customizing_test_runs.md)
- [help_docs/features_list.md](help_docs/features_list.md)
- [help_docs/how_it_works.md](help_docs/how_it_works.md)
- [help_docs/install.md](help_docs/install.md)
- [help_docs/js_package_manager.md](help_docs/js_package_manager.md)
- [help_docs/locale_codes.md](help_docs/locale_codes.md)
- [help_docs/recorder_mode.md](help_docs/recorder_mode.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs_build/prepare.py](mkdocs_build/prepare.py)

</details>



## Purpose and Scope

This document explains what SeleniumBase is, its core design goals, and how it extends Selenium WebDriver to provide a comprehensive browser automation and testing framework. It covers the fundamental architecture and main components that users interact with.

For detailed feature descriptions, see [Key Features and Capabilities](#1.2). For architectural details of major subsystems, see [Architecture and Component Overview](#1.3).

Sources: [README.md:1-72](), [help_docs/ReadMe.md:1-103]()

--------

## Fundamental Definition

**SeleniumBase is a Python framework for browser automation and testing that builds upon Selenium WebDriver APIs** to provide an all-in-one solution for web automation, E2E testing, and web scraping [README.md:55-57](). It incorporates test runners (pytest, behave, nose), automatic driver management, intelligent waiting mechanisms, stealth capabilities, and comprehensive reporting tools [help_docs/features_list.md:7-14]().

At its foundation, SeleniumBase wraps the standard Selenium WebDriver with enhanced functionality while maintaining backward compatibility [help_docs/features_list.md:39](). Users can access the underlying Selenium driver via `self.driver` while benefiting from higher-level abstractions that handle common automation challenges automatically.

**Core Framework Stack:**

```mermaid
graph TB
    subgraph "UserTestCode"
        TEST["Python Test Scripts (.py files)"]
    end
    
    subgraph "SeleniumBaseLayer"
        BASECASE["BaseCase Class seleniumbase/fixtures/base_case.py"]
        PAGEACTIONS["page_actions Module seleniumbase/fixtures/page_actions.py"]
        JSUTILS["js_utils Module seleniumbase/fixtures/js_utils.py"]
        PYTEST["pytest_plugin seleniumbase/plugins/pytest_plugin.py"]
    end
    
    subgraph "BrowserControl"
        LAUNCHER["browser_launcher seleniumbase/core/browser_launcher.py"]
        SBDRIVER["sb_driver Enhanced WebDriver"]
    end
    
    subgraph "SeleniumWebDriver"
        SELENIUM["selenium.webdriver Standard Selenium"]
        CHROMEDRIVER["ChromeDriver/GeckoDriver Browser Drivers"]
    end
    
    subgraph "WebBrowser"
        BROWSER["Chrome/Firefox/Edge/Safari"]
    end
    
    TEST --> BASECASE
    TEST --> PYTEST
    BASECASE --> PAGEACTIONS
    BASECASE --> JSUTILS
    BASECASE --> LAUNCHER
    PAGEACTIONS --> SBDRIVER
    PYTEST --> BASECASE
    LAUNCHER --> SBDRIVER
    SBDRIVER --> SELENIUM
    SELENIUM --> CHROMEDRIVER
    CHROMEDRIVER --> BROWSER
```

Sources: [README.md:55-60](), [help_docs/features_list.md:7-14](), [help_docs/syntax_formats.md:43-47]()

--------

## Core Design Goals

SeleniumBase was designed to solve fundamental problems with browser automation:

### 1. Reliability Through Smart Waiting
Raw Selenium tests fail when elements load slowly. SeleniumBase methods automatically wait for elements to be ready before interacting with them, eliminating flaky tests caused by timing issues [help_docs/features_list.md:12]().

### 2. Simplified API with Composite Actions
A single SeleniumBase method often combines multiple Selenium operations. For example, `self.type(selector, text)` performs waiting for visibility, clearing the field, and typing text [help_docs/syntax_formats.md:56-57]().

### 3. Stealth Capabilities for Bot Detection Evasion
Modern websites deploy bot-detection services that block standard Selenium. SeleniumBase provides multiple stealth modes:
- **UC Mode:** Patches ChromeDriver binary to remove detection signatures [README.md:57]().
- **CDP Mode:** Uses Chrome DevTools Protocol for direct browser control without WebDriver [README.md:62-68]().
- **Stealthy Playwright Mode:** Makes Playwright stealthy by using CDP [README.md:57]().

### 4. Comprehensive Testing Infrastructure
Includes dashboard generation, HTML reports, automatic screenshot capture on failures, and cloud storage support without additional configuration [help_docs/features_list.md:14-17]().

Sources: [README.md:55-69](), [help_docs/features_list.md:7-18](), [help_docs/customizing_test_runs.md:99-100]()

--------

## How SeleniumBase Extends Selenium

### Enhanced WebDriver Wrapper

```mermaid
graph LR
    subgraph "RawSelenium"
        RAW["driver.find_element('css selector', 'button').click()"]
        RAW_FAIL["Instant Failure if element not ready"]
    end
    
    subgraph "SeleniumBaseEquivalent"
        SB["self.click('button')"]
        SB_WAIT["Automatic Waiting Default timeout values Retry logic"]
        SB_SUCCESS["Reliable Execution Clean error messages"]
    end
    
    RAW --> RAW_FAIL
    SB --> SB_WAIT
    SB_WAIT --> SB_SUCCESS
```

Sources: [README.md:55-60](), [help_docs/features_list.md:7-14]()

### Key Enhancements Over Raw Selenium

| Feature | Raw Selenium | SeleniumBase |
|---------|-------------|--------------|
| **Element Waiting** | Manual `WebDriverWait` required | Automatic smart waiting built-in [help_docs/features_list.md:12]() |
| **Driver Management** | Manual driver download/setup | Automatic downloads via `sbase get` [help_docs/recorder_mode.md:17-20]() |
| **Selector Detection** | Must specify `By.CSS_SELECTOR` | Automatic detection of CSS/XPath [help_docs/syntax_formats.md:56-59]() |
| **Failure Artifacts** | Manual screenshot saving | Automatic screenshots in `latest_logs/` [examples/ReadMe.md:10-12]() |
| **Reporting** | No built-in reports | Dashboard and HTML reports [examples/ReadMe.md:140-153]() |
| **Stealth Mode** | Easily detected | UC Mode and CDP Mode [README.md:57]() |

Sources: [README.md:55-60](), [help_docs/features_list.md:7-14](), [help_docs/customizing_test_runs.md:25-55]()

--------

## Core Components and Architecture

### Primary User-Facing Classes

```mermaid
graph TB
    subgraph "MainEntryPoints"
        BASECASE["BaseCase seleniumbase/fixtures/base_case.py Inheritance-based test class"]
        SB_CONTEXT["SB Context Manager seleniumbase/fixtures/sb_manager.py with SB() as sb:"]
        DRIVER_FUNC["Driver Function seleniumbase/core/driver_manager.py driver = Driver()"]
        CDP_PURE["sb_cdp.Chrome seleniumbase/undetected/cdp_driver.py Pure CDP mode"]
    end
    
    subgraph "CoreModules"
        BROWSER_LAUNCHER["browser_launcher.py seleniumbase/core/browser_launcher.py Driver factory and management"]
        PAGE_ACTIONS["page_actions.py seleniumbase/fixtures/page_actions.py Element interaction methods"]
        JS_UTILS["js_utils.py seleniumbase/fixtures/js_utils.py JavaScript execution utilities"]
        SB_CONFIG["sb_config seleniumbase/config/sb_config.py Runtime configuration state"]
    end
    
    subgraph "PluginSystem"
        PYTEST_PLUGIN["pytest_plugin.py seleniumbase/plugins/pytest_plugin.py CLI options and fixtures"]
    end
    
    BASECASE --> PAGE_ACTIONS
    BASECASE --> JS_UTILS
    BASECASE --> BROWSER_LAUNCHER
    SB_CONTEXT --> BASECASE
    DRIVER_FUNC --> BROWSER_LAUNCHER
    
    PYTEST_PLUGIN --> BASECASE
    PYTEST_PLUGIN --> SB_CONFIG
```

Sources: [help_docs/syntax_formats.md:43-72](), [help_docs/how_it_works.md:7-8]()

### BaseCase: The Foundation Class
`BaseCase` is the primary class users inherit from when writing tests [help_docs/syntax_formats.md:43-45](). It provides:
- **150+ methods** for browser automation (navigation, interaction, assertions).
- **Lifecycle management** via `setUp()` and `tearDown()` [help_docs/syntax_formats.md:45]().
- **Access to Selenium driver** through `self.driver` [help_docs/features_list.md:39]().

Sources: [help_docs/syntax_formats.md:43-63](), [help_docs/features_list.md:39-41]()

### browser_launcher: Driver Factory
The `browser_launcher` module creates and configures WebDriver instances based on user options [help_docs/customizing_test_runs.md:25](). It handles:
- **Automatic driver configuration** (headless, mobile emulation, extensions) [help_docs/features_list.md:15-25]().
- **Multi-mode support** (Standard, UC, CDP) [help_docs/customizing_test_runs.md:12-16]().

Sources: [help_docs/customizing_test_runs.md:25-50](), [help_docs/features_list.md:15-26]()

### pytest_plugin: Command-Line Interface
Provides 100+ command-line options for pytest [help_docs/customizing_test_runs.md:25](). It registers hooks to parse options and configure the test environment [help_docs/customizing_test_runs.md:130-160]().

Sources: [help_docs/customizing_test_runs.md:25-160]()

--------

## Entry Points and Usage Patterns

### Test Execution Pathways

```mermaid
graph TB
    subgraph "Format1BaseCase"
        F1["class MyTest(BaseCase): def test_method(self): self.open(url)"]
        F1_RUN["pytest test.py / pynose test.py"]
    end
    
    subgraph "Format2Fixture"
        F2["def test_with_fixture(sb): sb.open(url)"]
        F2_RUN["pytest test.py"]
    end
    
    subgraph "Format3Context"
        F3["with SB() as sb: sb.open(url)"]
        F3_RUN["python script.py"]
    end
    
    subgraph "Format4CDP"
        F4["sb = sb_cdp.Chrome() sb.open(url)"]
        F4_RUN["python script.py"]
    end
    
    F1 --> F1_RUN
    F2 --> F2_RUN
    F3 --> F3_RUN
    F4 --> F4_RUN
    
    F1_RUN --> PYTEST_RUNNER["pytest Test Runner"]
    F2_RUN --> PYTEST_RUNNER
    F3_RUN --> DIRECT["Direct Python Execution"]
    F4_RUN --> DIRECT
```

Sources: [help_docs/syntax_formats.md:5-37](), [examples/ReadMe.md:7-13]()

SeleniumBase supports **25 distinct syntax formats** [help_docs/syntax_formats.md:5-37](). The most common are:
1. **BaseCase Inheritance:** Standard for test suites [help_docs/syntax_formats.md:43-63]().
2. **`sb` pytest fixture:** Allows using SeleniumBase without class inheritance [help_docs/syntax_formats.md:117-119]().
3. **`SB()` Context Manager:** For standalone scripts outside of a test runner [help_docs/syntax_formats.md:32]().

Sources: [help_docs/syntax_formats.md:5-63]()

--------

## Configuration and Customization

### Configuration Hierarchy

```mermaid
graph TB
    CLI["Command-Line Arguments pytest --browser=chrome --headless"]
    CUSTOM["custom_settings.py User override file --settings-file=custom_settings.py"]
    DEFAULT["settings.py seleniumbase/config/settings.py Default values"]
    
    CLI --> SB_CONFIG["sb_config Module Runtime State Container"]
    CUSTOM --> SB_CONFIG
    DEFAULT --> SB_CONFIG
    
    SB_CONFIG --> TEST_ATTRS["Test Attributes self.browser self.headless"]
```

Sources: [help_docs/customizing_test_runs.md:25-140](), [help_docs/features_list.md:28-30]()

`settings.py` defines framework defaults [help_docs/features_list.md:29](). Users can override these via:
- **CLI Options:** `--browser`, `--headless`, `--proxy`, etc [help_docs/customizing_test_runs.md:130-160]().
- **Settings File:** `--settings-file=custom_settings.py` [help_docs/customizing_test_runs.md:103]().

Sources: [help_docs/customizing_test_runs.md:25-160](), [help_docs/features_list.md:28-29]()

--------

## Summary

SeleniumBase is a comprehensive Python framework that extends Selenium WebDriver with automatic smart waiting [help_docs/features_list.md:12](), simplified APIs [help_docs/syntax_formats.md:56-59](), and advanced stealth capabilities like UC and CDP Mode [README.md:57](). It provides a full testing infrastructure including reports, dashboards, and automatic failure logging [examples/ReadMe.md:10-153]().

Sources: [README.md:55-60](), [help_docs/features_list.md:7-45](), [help_docs/syntax_formats.md:5-37]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_config.yml](_config.yml)
- [examples/ReadMe.md](examples/ReadMe.md)
- [examples/behave_bdd/ReadMe.md](examples/behave_bdd/ReadMe.md)
- [examples/capabilities/ReadMe.md](examples/capabilities/ReadMe.md)
- [examples/example_logs/ReadMe.md](examples/example_logs/ReadMe.md)
- [examples/master_qa/ReadMe.md](examples/master_qa/ReadMe.md)
- [help_docs/ReadMe.md](help_docs/ReadMe.md)
- [help_docs/customizing_test_runs.md](help_docs/customizing_test_runs.md)
- [help_docs/desired_capabilities.md](help_docs/desired_capabilities.md)
- [help_docs/features_list.md](help_docs/features_list.md)
- [help_docs/happy_customers.md](help_docs/happy_customers.md)
- [help_docs/recorder_mode.md](help_docs/recorder_mode.md)
- [integrations/behave/ReadMe.md](integrations/behave/ReadMe.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs_build/prepare.py](mkdocs_build/prepare.py)
- [seleniumbase/masterqa/ReadMe.md](seleniumbase/masterqa/ReadMe.md)
- [seleniumbase/utilities/selenium_grid/ReadMe.md](seleniumbase/utilities/selenium_grid/ReadMe.md)

</details>



This page enumerates and explains SeleniumBase's major features, mapped to the specific modules and classes that implement them. It covers what each feature does, how it operates under the hood, and where to find it in the codebase.

---

## Feature Overview

SeleniumBase is organized around a central `BaseCase` class that wraps Selenium/WebDriver, augmenting it with reliability, stealth, and productivity features. Most features are available via `BaseCase` method calls, pytest CLI flags, or standalone entry points.

The following diagram maps major user-facing feature names to the code entities that implement them.

**Feature-to-Code Entity Map**

```mermaid
graph LR
  subgraph "CoreAPI"
    BaseCase["BaseCase\n(fixtures/base_case.py)"]
    page_actions["page_actions\n(fixtures/page_actions.py)"]
    js_utils["js_utils\n(fixtures/js_utils.py)"]
  end

  subgraph "BrowserControl"
    browser_launcher["browser_launcher\n(core/browser_launcher.py)"]
    sb_driver["DriverMethods\n(core/sb_driver.py)"]
  end

  subgraph "StealthModes"
    UC["UC Mode\n(--uc / undetectable=True)"]
    CDP["CDP Mode\n(activate_cdp_mode)"]
    sb_cdp["sb_cdp.Chrome\n(Pure CDP Mode)"]
  end

  subgraph "TestRunners"
    pytest_plugin["pytest_plugin\n(plugins/pytest_plugin.py)"]
    behave["behave_sb\n(behave integration)"]
    SB_ctx["SB context manager\n(sb_manager.py)"]
  end

  subgraph "Reporting"
    dashboard["Dashboard\n(--dashboard)"]
    log_helper["log_helper\n(core/log_helper.py)"]
    visual_helper["visual_helper\n(core/visual_helper.py)"]
  end

  subgraph "ToolsAndAI"
    Recorder["Recorder\n(--recorder / sbase mkrec)"]
    MCP["MCP Server\n(mcp_servers/)"]
    Commander["Commander GUI\n(sbase gui)"]
  end

  BaseCase --> page_actions
  BaseCase --> js_utils
  BaseCase --> browser_launcher
  BaseCase --> UC
  BaseCase --> CDP
  UC --> browser_launcher
  CDP --> sb_cdp
  pytest_plugin --> BaseCase
  SB_ctx --> BaseCase
  BaseCase --> log_helper
  BaseCase --> visual_helper
  BaseCase --> dashboard
  Recorder --> pytest_plugin
  MCP --> sb_cdp
```

Sources: [seleniumbase/fixtures/base_case.py:1-106](), [seleniumbase/fixtures/page_actions.py:1-39](), [seleniumbase/fixtures/js_utils.py:1-15]()

---

## Smart Auto-Waiting

Every SeleniumBase method that interacts with a page element automatically waits for the element to be present, visible, and/or interactive before acting on it. This eliminates the need for explicit `time.sleep()` calls and raw `WebDriverWait` constructs.

**How it works:** `page_actions.wait_for_element_visible` and `page_actions.wait_for_element_present` poll the DOM at 100ms intervals up to a configurable timeout. The timeout defaults come from `seleniumbase/config/settings.py`.

| Method type | Wait behavior |
|---|---|
| `click()` | Waits for element to be visible (`wait_for_element_visible`) |
| `type()` | Waits for visibility, then interactivity |
| `assert_element()` | Waits up to timeout, fails if not visible |
| `wait_for_element()` | Explicit wait, returns element |
| `is_element_visible()` | Instant check, returns bool |

Key methods in `seleniumbase/fixtures/page_actions.py`:
- `wait_for_element_present` — polls until element exists in DOM
- `wait_for_element_visible` — polls until element is displayed
- `wait_for_element_clickable` — polls until element is displayed and enabled

`js_utils.wait_for_ready_state_complete` in `seleniumbase/fixtures/js_utils.py` waits for `document.readyState == "complete"` after page loads and clicks, controlled by `settings.WAIT_FOR_RSC_ON_PAGE_LOADS` and `settings.WAIT_FOR_RSC_ON_CLICKS`.

Sources: [seleniumbase/fixtures/page_actions.py:396-500](), [seleniumbase/fixtures/js_utils.py:23-55](), [seleniumbase/fixtures/base_case.py:401-673]()

---

## Stealth Modes: UC Mode, CDP Mode, and MCP Server

SeleniumBase provides sophisticated stealth automation modes and an MCP server integration to bypass bot-detection systems and connect with AI agent frameworks.

**Stealth Mode Architecture**

```mermaid
flowchart TD
  Standard["Standard Selenium Mode\n(WebDriver connected)"]
  UC["UC Mode\n(--uc / undetectable=True)\nbrowser_launcher patches chromedriver"]
  CDP["CDP Mode\n(activate_cdp_mode(url))\ndriver disconnects, CDP takes over"]
  PureCDP["Pure CDP Mode\n(sb_cdp.Chrome)\nNo WebDriver at all"]
  MCPServer["MCP Server\n(mcp_servers/)\nExposes Pure CDP Mode to AI"]

  Standard -->|"add --uc flag"| UC
  UC -->|"activate_cdp_mode()"| CDP
  Standard -->|"activate_cdp_mode()"| CDP
  CDP -->|"sb_cdp.Chrome()"| PureCDP
  PureCDP -->|"tool calls"| MCPServer
```

Sources: [seleniumbase/fixtures/base_case.py:226-248](), [README.md:57-83](), [help_docs/customizing_test_runs.md:99-100]()

### UC Mode
UC Mode patches `chromedriver` to avoid automation fingerprints detected by services like Cloudflare, PerimeterX, and DataDome. Enabled with `--uc` on the command line or `undetectable=True` in `SB()`. When `open()` is called in UC Mode, it can automatically trigger reconnection logic [seleniumbase/fixtures/base_case.py:231-246]().

### CDP Mode
CDP Mode uses the Chrome DevTools Protocol directly, keeping the WebDriver connection disconnected to avoid detection [README.md:57-58](). Activated via `activate_cdp_mode(url)` on `BaseCase`. When CDP Mode is active and the WebDriver is disconnected, calls are routed to CDP equivalents via `shared_utils.is_cdp_swap_needed()` [seleniumbase/core/log_helper.py:17-19]().

### Pure CDP Mode
`sb_cdp.Chrome` provides a standalone entry point that uses no WebDriver at all, for maximum stealth [README.md:73-83]().

### MCP Server for AI Agents
SeleniumBase includes an Model Context Protocol (MCP) server located in `mcp_servers/` that exposes Pure CDP Mode capabilities (`sb_cdp`) as tool functions to LLMs and AI harnesses, enabling automated browser exploration and scraping tasks.

Sources: [seleniumbase/fixtures/base_case.py:226-248](), [README.md:57-83](), [help_docs/features_list.md:13]()

---

## Supported Browsers and Multi-Driver Support

SeleniumBase supports multiple browsers via `browser_launcher.py`. Browsers are selected via command-line flags or method parameters.

| Flag | Browser |
|---|---|
| `--chrome` (default) | Google Chrome |
| `--edge` | Microsoft Edge |
| `--firefox` | Mozilla Firefox |
| `--safari` | Apple Safari |
| `--brave` | Brave Browser |
| `--remote` | Remote Selenium Grid |

Multi-driver capabilities allow instantiating and controlling multiple concurrent browser drivers within a single test execution context.

Sources: [help_docs/customizing_test_runs.md:129-137](), [seleniumbase/fixtures/constants.py:161-168]()

---

## Multiple Syntax Formats and Framework Integrations

SeleniumBase supports multiple syntax patterns and integrates seamlessly with standard test runners and BDD frameworks.

| Format / Runner | Entry point / Integration | Usage |
|---|---|---|
| `BaseCase` inheritance | `class MyTest(BaseCase)` | `pytest` or `pynose` |
| `sb` fixture | `def test_x(sb):` | `pytest` only |
| `SB()` context manager | `with SB() as sb:` | Standalone Python scripts |
| Behave BDD | `*.feature` files & `environment.py` | `behave` test execution |

Sources: [help_docs/features_list.md:11](), [help_docs/customizing_test_runs.md:12-18](), [examples/behave_bdd/ReadMe.md]()

---

## Pytest Integration and CLI Options

SeleniumBase registers a pytest plugin (`plugins/pytest_plugin.py`) via the `pytest11` entry point. This plugin adds an extensive set of command-line options [help_docs/customizing_test_runs.md:25]().

Selected options by category:
- **Stealth**: `--uc`, `--uc-cdp-events`
- **Reporting**: `--dashboard`, `--html=FILE`, `--junit-xml=FILE`
- **Session**: `--rs` (reuse-session), `--crumbs`
- **Mobile**: `--mobile`, `--metrics=W,H,R`

Sources: [help_docs/customizing_test_runs.md:127-231](), [seleniumbase/fixtures/constants.py:106-117]()

---

## Recorder Mode

Recorder Mode captures browser actions and generates Python test code automatically [help_docs/recorder_mode.md:8]().

**Recorder workflow:**
1. User starts recording via `sbase mkrec test.py --url=URL`.
2. SeleniumBase launches a browser with a custom extension.
3. Actions are saved to `sessionStorage` [help_docs/recorder_mode.md:114]().
4. Upon completion, actions are parsed and a Python script is generated in the `recordings/` folder [help_docs/recorder_mode.md:45]().

Sources: [help_docs/recorder_mode.md:1-115](), [seleniumbase/fixtures/constants.py:102-103]()

---

## Dashboard and Reporting

### SeleniumBase Dashboard
The `--dashboard` flag generates `dashboard.html`, a live-updating HTML page showing real-time test results [examples/example_logs/ReadMe.md:29](). It uses `dashboard.json` and `dashboard.lock` to manage state [seleniumbase/fixtures/constants.py:114-116]().

### Failure Artifacts
On test failure, `log_helper.py` saves artifacts to `latest_logs/` [seleniumbase/fixtures/constants.py:90]():
- `screenshot.png` [examples/example_logs/ReadMe.md:20]()
- `page_source.html` [examples/example_logs/ReadMe.md:19]()
- `basic_test_info.txt` [examples/example_logs/ReadMe.md:18]()

Sources: [examples/example_logs/ReadMe.md:1-90](), [seleniumbase/core/log_helper.py:22-52](), [seleniumbase/fixtures/constants.py:85-92]()

---

## Deferred (Soft) Assertions

SeleniumBase provides a deferred assertion system that collects failures without stopping the test, flushing them at the end.

| Method | Description |
|---|---|
| `deferred_assert_element(selector)` | Checks visibility, defers failure |
| `deferred_assert_text(text, selector)` | Checks text presence, defers failure |
| `process_deferred_asserts()` | Flushes all collected failures |

Sources: [help_docs/features_list.md:1-49](), [seleniumbase/fixtures/base_case.py:1-106]()

---

## Advanced Capabilities Summary

| Capability | Implementation / Tool |
|---|---|
| **Visual Testing** | `check_window()` comparing against `visual_baseline/` [seleniumbase/fixtures/constants.py:178-179]() |
| **Mobile Emulation** | `--mobile` flag using Chrome device metrics [help_docs/customizing_test_runs.md:94-97]() |
| **BDD Integration** | Behave support with `environment.py` and step definitions [examples/example_logs/ReadMe.md:107-113]() |
| **Chart Maker** | Highcharts-based chart generation saved to `saved_charts/` [seleniumbase/fixtures/constants.py:98-99]() |
| **MasterQA** | Human-in-the-loop validation using `verify()` [help_docs/features_list.md:42]() |
| **Database Logging** | MySQL-based test result reporting [seleniumbase/core/mysql.py:1-10]() |
| **S3 Logging** | Uploading test artifacts to Amazon S3 [seleniumbase/core/s3_manager.py:1-10]() |

Sources: [help_docs/features_list.md:1-49](), [seleniumbase/fixtures/constants.py:1-230](), [examples/example_logs/ReadMe.md:107-123]()

---

# Page: Architecture and Component Overview

# Architecture and Component Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [help_docs/how_it_works.md](help_docs/how_it_works.md)
- [help_docs/install.md](help_docs/install.md)
- [help_docs/js_package_manager.md](help_docs/js_package_manager.md)
- [help_docs/locale_codes.md](help_docs/locale_codes.md)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)

</details>



## Purpose and Scope

This document provides a technical overview of SeleniumBase's architecture, explaining how major components interact and organize the codebase. It focuses on system-level relationships between modules, classes, and subsystems—specifically `BaseCase` [seleniumbase/fixtures/base_case.py:110](), `browser_launcher` [seleniumbase/core/browser_launcher.py:1](), plugins (`pytest_plugin.py` [seleniumbase/plugins/pytest_plugin.py:1](), `selenium_plugin.py` [seleniumbase/plugins/selenium_plugin.py:1]()), console scripts, and configuration modules (`settings.py`, `constants.py` [seleniumbase/fixtures/constants.py:1]()). For detailed API method documentation, see the API Reference. For specific framework integrations, see Test Execution and Framework Integration.

## Architectural Layers

SeleniumBase is organized into distinct architectural layers that separate concerns and enable flexible test automation workflows across multiple test execution runners.

```mermaid
graph TB
    subgraph "EntryLayer"
        CLI["\"Console Commands: sbase/seleniumbase\""]
        PYTEST["\"Pytest Runner: pytest_plugin.py\""]
        PYTHON["\"Python Script: base_case.py\""]
    end
    
    subgraph "TestAPILayer"
        BASECASE["\"BaseCase Class: base_case.py:110\""]
        SBMANAGER["\"Context Manager: sb_manager.py:33\""]
        DRIVERMGR["\"Driver Manager: driver_manager.py:44\""]
    end
    
    subgraph "FrameworkIntegrationLayer"
        PYTEST_PLUGIN["\"pytest_plugin.py:pytest_addoption\""]
        SELENIUM_PLUGIN["\"selenium_plugin.py:SeleniumBrowser\""]
        BEHAVE["\"behave_sb.py:connector\""]
    end
    
    subgraph "BrowserControlLayer"
        BROWSER_LAUNCHER["\"browser_launcher.py:extend_driver\""]
        SB_DRIVER["\"sb_driver.py:DriverMethods\""]
        CDP_DRIVER["\"sb_cdp.py:CDPMethods\""]
    end
    
    subgraph "ActionAndUtilitiesLayer"
        PAGE_ACTIONS["\"page_actions.py:interactions\""]
        JS_UTILS["\"js_utils.py:execute_script\""]
    end
    
    subgraph "ConfigurationAndStateLayer"
        SETTINGS["\"config/settings.py:timeouts\""]
        CONSTANTS["\"fixtures/constants.py:Environment\""]
    end
    
    CLI --> PYTEST_PLUGIN
    PYTEST --> PYTEST_PLUGIN
    PYTHON --> BASECASE
    PYTHON --> SBMANAGER
    PYTHON --> DRIVERMGR
    
    PYTEST_PLUGIN --> BASECASE
    SELENIUM_PLUGIN --> BASECASE
    BEHAVE --> BASECASE
    
    SBMANAGER --> BASECASE
    DRIVERMGR --> BROWSER_LAUNCHER
    
    BASECASE --> BROWSER_LAUNCHER
    BASECASE --> PAGE_ACTIONS
    BASECASE --> JS_UTILS
    
    BROWSER_LAUNCHER --> SB_DRIVER
    PAGE_ACTIONS --> JS_UTILS
    SB_CDP --> CDP_DRIVER
    
    PYTEST_PLUGIN --> SETTINGS
    BROWSER_LAUNCHER --> SETTINGS
    PAGE_ACTIONS --> SETTINGS
    JS_UTILS --> CONSTANTS
```

Sources: [seleniumbase/fixtures/base_case.py:110-116](), [seleniumbase/core/browser_launcher.py:152-165](), [seleniumbase/plugins/pytest_plugin.py:25-115](), [seleniumbase/plugins/sb_manager.py:33-120]()

## Natural Language to Code Entity Mapping: Test Execution Flow

This diagram maps conceptual high-level test operations (Natural Language Space) directly to their implementing classes, functions, and modules in the codebase (Code Entity Space).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        INIT_TEST["Test Initialization"]
        LAUNCH_BROWSER["Browser Launch"]
        INTERACT["Element Interaction"]
        TEARDOWN_TEST["Test Cleanup & Reporting"]
    end
    
    subgraph "CodeEntitySpace"
        BASECASE_MAIN["\"BaseCase.main() in base_case.py\""]
        PYTEST_ADDOPTION["\"pytest_addoption() in pytest_plugin.py\""]
        GET_NEW_DRIVER["\"get_new_driver() in browser_launcher.py\""]
        EXTEND_DRIVER["\"extend_driver() in browser_launcher.py\""]
        CLICK_FUNC["\"click() in page_actions.py\""]
        TEARDOWN_FUNC["\"tearDown() in base_case.py\""]
    end
    
    INIT_TEST --> BASECASE_MAIN
    INIT_TEST --> PYTEST_ADDOPTION
    LAUNCH_BROWSER --> GET_NEW_DRIVER
    LAUNCH_BROWSER --> EXTEND_DRIVER
    INTERACT --> CLICK_FUNC
    TEARDOWN_TEST --> TEARDOWN_FUNC
```

Sources: [seleniumbase/fixtures/base_case.py:110-116](), [seleniumbase/core/browser_launcher.py:152-165](), [seleniumbase/plugins/pytest_plugin.py:25-30]()

## Core Components

### BaseCase: The Test Foundation

`BaseCase` is the central class that provides the test API [seleniumbase/fixtures/base_case.py:10-36](). It inherits Python's `unittest.TestCase` class and executes via `pytest` or `pynose` [seleniumbase/fixtures/base_case.py:11-12]().

```mermaid
graph TB
    subgraph "BaseCaseClass"
        BC_INIT["\"__init__() & __initialize_variables()\""]
        BC_SETUP["\"setUp() lifecycle method\""]
        BC_TEARDOWN["\"tearDown() cleanup method\""]
        BC_MAIN["\"main(module, file) entrypoint\""]
    end
    
    subgraph "SupportingModules"
        PA["\"page_actions.py\""]
        JS["\"js_utils.py\""]
        BL["\"browser_launcher.py\""]
    end
    
    BC_INIT --> BC_SETUP
    BC_SETUP --> BL
    BC_MAIN --> BC_INIT
    BC_TEARDOWN --> BC_INIT
    BC --> PA
    BC --> JS
```

Sources: [seleniumbase/fixtures/base_case.py:110-175](), [help_docs/how_it_works.md:7-35]()

### Browser Control and Driver Management

The browser control layer manages WebDriver instantiation, configuration, and lifecycle through `browser_launcher.py` [seleniumbase/core/browser_launcher.py:1-100](). It configures drivers, handles options, and hooks into `sb_driver.py` and `browser_launcher.py:extend_driver()` [seleniumbase/core/browser_launcher.py:152-165]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        START_BROWSER["Launch Browser Session"]
        APPLY_STEALTH["Apply Stealth Patches"]
        EXTEND_METHODS["Attach Custom Helper Methods"]
    end
    
    subgraph "CodeEntitySpace"
        LAUNCHER["\"browser_launcher.py:get_new_driver()\""]
        PATCHER["\"undetected/patcher.py:Patcher\""]
        EXTENDER["\"browser_launcher.py:extend_driver()\""]
        DRIVER_METHODS["\"sb_driver.py:DriverMethods\""]
    end
    
    START_BROWSER --> LAUNCHER
    APPLY_STEALTH --> PATCHER
    EXTEND_METHODS --> EXTENDER
    EXTENDER --> DRIVER_METHODS
```

Sources: [seleniumbase/core/browser_launcher.py:1-165](), [seleniumbase/core/sb_driver.py:1-50]()

### Page Actions and Element Interaction

The `page_actions` module provides robust element interaction methods with intelligent waiting and retry logic.

| Action Category | Core Functions | File Location |
|-----------------|----------------|---------------|
| Visibility & Presence | `is_element_visible()`, `wait_for_element()` | [seleniumbase/fixtures/page_actions.py:51-98]() |
| Text Verification | `is_text_visible()`, `assert_text()` | [seleniumbase/fixtures/page_actions.py:119-145]() |
| Click & Type | `click()`, `type()`, `slow_click()` | [seleniumbase/fixtures/page_actions.py:150-250]() |

Sources: [seleniumbase/fixtures/page_actions.py:51-250]()

### JavaScript Utilities and Execution

The `js_utils` module handles JavaScript execution, jQuery injection, and page readiness evaluation [seleniumbase/fixtures/js_utils.py:1-105]().

| Function Name | Description | File Location |
|---------------|-------------|---------------|
| `execute_script()` | Executes raw JavaScript strings | [seleniumbase/fixtures/js_utils.py:17-22]() |
| `wait_for_ready_state_complete()` | Polls `document.readyState` | [seleniumbase/fixtures/js_utils.py:23-55]() |
| `add_js_link()` | Injects CDN JavaScript packages | [help_docs/js_package_manager.md:62-77]() |
| `add_css_link()` | Injects CDN stylesheets | [help_docs/js_package_manager.md:94-108]() |

Sources: [seleniumbase/fixtures/js_utils.py:17-105](), [help_docs/js_package_manager.md:62-108]()

## Configuration and State Management

Configuration and parameters flow through command-line argument parsers into global runtime states:

| Module | Role | Key Entities |
|--------|------|--------------|
| `pytest_plugin.py` | Pytest CLI configuration | `pytest_addoption()` [seleniumbase/plugins/pytest_plugin.py:25-115]() |
| `selenium_plugin.py` | Nose CLI configuration | `SeleniumBrowser.options()` [seleniumbase/plugins/selenium_plugin.py:109-114]() |
| `settings.py` | Default timeouts and execution parameters | `settings` [seleniumbase/config/settings.py:1]() |
| `constants.py` | System enums, folders, and environment lists | `Environment`, `Files`, `Logs` [seleniumbase/fixtures/constants.py:5-92]() |

Sources: [seleniumbase/plugins/pytest_plugin.py:25-115](), [seleniumbase/plugins/selenium_plugin.py:109-114](), [seleniumbase/fixtures/constants.py:5-92]()

---

# Page: Example Suites and Learning Path

# Example Suites and Learning Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic_test.py](examples/basic_test.py)
- [examples/behave_bdd/features/steps/swag_labs.py](examples/behave_bdd/features/steps/swag_labs.py)
- [examples/boilerplates/samples/google_objects.py](examples/boilerplates/samples/google_objects.py)
- [examples/boilerplates/samples/google_test.py](examples/boilerplates/samples/google_test.py)
- [examples/boilerplates/samples/sb_swag_test.py](examples/boilerplates/samples/sb_swag_test.py)
- [examples/boilerplates/samples/swag_labs_test.py](examples/boilerplates/samples/swag_labs_test.py)
- [examples/boilerplates/samples/test_page_objects.py](examples/boilerplates/samples/test_page_objects.py)
- [examples/coffee_cart_tests.py](examples/coffee_cart_tests.py)
- [examples/github_test.py](examples/github_test.py)
- [examples/hack_the_planet.py](examples/hack_the_planet.py)
- [examples/migration/raw_selenium/flaky_messy_raw.py](examples/migration/raw_selenium/flaky_messy_raw.py)
- [examples/migration/raw_selenium/long_messy_raw.py](examples/migration/raw_selenium/long_messy_raw.py)
- [examples/migration/raw_selenium/messy_raw.py](examples/migration/raw_selenium/messy_raw.py)
- [examples/migration/raw_selenium/refined_raw.py](examples/migration/raw_selenium/refined_raw.py)
- [examples/migration/raw_selenium/simple_sbase.py](examples/migration/raw_selenium/simple_sbase.py)
- [examples/my_first_test.py](examples/my_first_test.py)
- [examples/offline_examples/demo_page.html](examples/offline_examples/demo_page.html)
- [examples/offline_examples/test_demo_page.py](examples/offline_examples/test_demo_page.py)
- [examples/offline_examples/test_user_agent.py](examples/offline_examples/test_user_agent.py)
- [examples/old_wordle_script.py](examples/old_wordle_script.py)
- [examples/parameterized_test.py](examples/parameterized_test.py)
- [examples/performance_test.py](examples/performance_test.py)
- [examples/presenter/core_presentation.py](examples/presenter/core_presentation.py)
- [examples/proxy_test.py](examples/proxy_test.py)
- [examples/test_apple_site.py](examples/test_apple_site.py)
- [examples/test_calculator.py](examples/test_calculator.py)
- [examples/test_coffee_cart.py](examples/test_coffee_cart.py)
- [examples/test_demo_site.py](examples/test_demo_site.py)
- [examples/test_download_files.py](examples/test_download_files.py)
- [examples/test_download_images.py](examples/test_download_images.py)
- [examples/test_error_page.py](examples/test_error_page.py)
- [examples/test_fail.py](examples/test_fail.py)
- [examples/test_hack_search.py](examples/test_hack_search.py)
- [examples/test_mfa_login.py](examples/test_mfa_login.py)
- [examples/test_pytest_parametrize.py](examples/test_pytest_parametrize.py)
- [examples/test_shadow_dom.py](examples/test_shadow_dom.py)
- [examples/test_suite.py](examples/test_suite.py)
- [examples/time_limit_test.py](examples/time_limit_test.py)
- [examples/translations/english_test_1.py](examples/translations/english_test_1.py)
- [examples/upgrade_chromedriver.py](examples/upgrade_chromedriver.py)
- [examples/wordle_test.py](examples/wordle_test.py)
- [examples/youtube_search_test.py](examples/youtube_search_test.py)
- [integrations/node_js/my_first_test.py](integrations/node_js/my_first_test.py)
- [integrations/node_js/test_demo_site.py](integrations/node_js/test_demo_site.py)

</details>



## Purpose and Scope
The `examples/` directory in SeleniumBase contains hundreds of reference scripts demonstrating framework features, design patterns, testing strategies, and integrations. This section maps these files into distinct functional suites—ranging from basic introductory tests to advanced anti-detection (UC mode), Chrome DevTools Protocol (CDP mode), BDD, migration samples, and visual testing—and prescribes a structured reading and learning path for developers.

Sources: `[examples/my_first_test.py:1-31]`, `[examples/test_demo_site.py:1-20]()`

---

## Example Categories and File Structure

SeleniumBase organizes its examples into specialized subdirectories and standalone scripts. The primary categories include:

1. **Basic and End-to-End Tests**: Foundational scripts demonstrating `BaseCase` usage, standard assertions, element interactions, and form submissions [examples/my_first_test.py:1-31] [examples/test_demo_site.py:1-40]().
2. **Boilerplates and Page Object Models (POM)**: Structural templates separating locators and business logic from test cases (`examples/boilerplates/samples/google_test.py`, `examples/boilerplates/samples/google_objects.py`) [examples/boilerplates/samples/google_test.py:1-27]().
3. **Advanced Automation & Scraping**: Scripts utilizing UC Mode (`--uc`), proxy routing, file downloads, and DOM manipulation (`examples/github_test.py`, `examples/proxy_test.py`, `examples/hack_the_planet.py`) [examples/hack_the_planet.py:1-33] [examples/github_test.py:1-21] [examples/proxy_test.py:1-25]().
4. **Migration Samples**: Guides and scripts showing how to transition from raw, flaky Selenium scripts to clean SeleniumBase syntax (`examples/migration/raw_selenium/`) [examples/migration/raw_selenium/messy_raw.py:1-10]().
5. **BDD and Translated Tests**: Behavior-Driven Development features using `behave_bdd` and multi-language tests (`examples/translations/`) [examples/translations/english_test_1.py:1-10]()`.

Sources: `[examples/my_first_test.py:1-150]`, `[examples/boilerplates/samples/google_test.py:1-28]`, `[examples/migration/raw_selenium/messy_raw.py:1-10]()`

---

## Architectural Mapping: Natural Language to Code Entities

The following diagram bridges conceptual example suites (Natural Language Space) to their corresponding implementation files and core classes (Code Entity Space).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BasicE2E["Basic E2E Testing"]
        POM["Page Object Boilerplates"]
        AntiDetection["Anti-Detection & UC Mode"]
        MigrationGuides["Raw Selenium Migration"]
        ComplexWorkflows["Algorithmic / Game Automation"]
    end

    subgraph "CodeEntitySpace"
        MyFirstTest["examples/my_first_test.py: MyTestClass"]
        GoogleTest["examples/boilerplates/samples/google_test.py: GoogleTests"]
        GitHubTest["examples/github_test.py: GitHubTests"]
        RawSelenium["examples/migration/raw_selenium/refined_raw.py"]
        WordleTest["examples/wordle_test.py: WordleTests"]
    end

    BasicE2E --> MyFirstTest
    POM --> GoogleTest
    AntiDetection --> GitHubTest
    MigrationGuides --> RawSelenium
    ComplexWorkflows --> WordleTest
```
Sources: `[examples/my_first_test.py:6-7]`, `[examples/boilerplates/samples/google_test.py:10-11]`, `[examples/github_test.py:5-6]`, `[examples/wordle_test.py:8-9]()`

---

## Example Test Execution and Data Flow

When an example script runs (either via pytest or directly invoking Python due to `BaseCase.main(__name__, __file__)`), the driver launches, executes page actions, and handles artifacts on failure.

```mermaid
sequenceDiagram
    participant Script as "BaseCase.main()"
    participant Launcher as "browser_launcher.py"
    participant Driver as "WebDriver / CDP Session"
    participant Page as "Target Web Page"

    Script->>Launcher: "get_new_driver()"
    Launcher->>Driver: "Initialize Browser Process"
    Driver->>Page: "goto(url)"
    Page--Y Driver: "Render DOM"
    Driver--Y Script: "Execute page_actions (type, click, assert)"
    alt Test Failure
        Script->>Script: "save_screenshot_to_logs()"
    end
    Script->>Driver: "Tear down session"
```
Sources: `[examples/my_first_test.py:1-10]`, `[examples/test_demo_site.py:6-12]`, `[examples/wordle_test.py:106-111]()`

---

## Recommended Reading Path

To gain complete proficiency in SeleniumBase, follow this ordered learning path through the example suites:

1. **Introduction & Syntax Foundations**:
   - `[examples/basic_test.py:1-15]()`: Absolute minimal SeleniumBase test structure.
   - `[examples/my_first_test.py:1-31]()`: Comprehensive e-commerce flow (`Swag Labs`) with inline annotations covering CSS selectors, timeouts, and method aliases.
   - `[examples/test_demo_site.py:1-40]`: Broad coverage of form elements, iframes, dropdowns, drag-and-drop, and demo mode.

2. **Structural Design Patterns**:
   - `[examples/boilerplates/samples/google_test.py:1-27]()` and `[examples/boilerplates/samples/google_objects.py:1-11]()`: Introduction to the Page Object Model (POM).
   - `[examples/parameterized_test.py:1-20]()`: Using `parameterized` to run data-driven tests.

3. **Advanced Interaction & Utilities**:
   - `[examples/test_download_files.py:1-25]()`: Verifying binary downloads and file integrity [examples/test_download_files.py:8-26]().
   - `[examples/proxy_test.py:1-25]()`: Configuring and verifying network proxies and IP headers [examples/proxy_test.py:6-17]().
   - `[examples/hack_the_planet.py:1-30]()`: Dynamic DOM injection, CSS style manipulation, and attribute overriding [examples/hack_the_planet.py:6-33]().

4. **Bot-Detection Bypass & Specialized Modes**:
   - `[examples/github_test.py:1-19]()`: Using Undetectable Chrome mode (`--uc`) to bypass strict bot defenses [examples/github_test.py:2-11]().
   - `[examples/wordle_test.py:1-55]`: Algorithmic puzzle solving using DOM state evaluations [examples/wordle_test.py:8-51]().

5. **Migration & BDD Frameworks**:
   - `[examples/migration/raw_selenium/messy_raw.py:1-10]()` $\rightarrow$ `[examples/migration/raw_selenium/refined_raw.py:1-15]()`: Refactoring legacy, flaky Selenium scripts into clean SeleniumBase format.
   - `[examples/behave_bdd/features/steps/swag_labs.py:1-20]()`: Gherkin BDD syntax integration.

Sources: `[examples/my_first_test.py:1-150]`, `[examples/boilerplates/samples/google_test.py:1-28]`, `[examples/migration/raw_selenium/messy_raw.py:1-10]()`

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/how_it_works.md](help_docs/how_it_works.md)
- [help_docs/install.md](help_docs/install.md)
- [help_docs/js_package_manager.md](help_docs/js_package_manager.md)
- [help_docs/locale_codes.md](help_docs/locale_codes.md)
- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [setup.py](setup.py)

</details>



This page provides a high-level overview of installing and configuring SeleniumBase. It covers the package distribution system, dependency management, driver setup, and project scaffolding.

For deep technical details on specific topics, refer to the child pages linked in each section.

## Package Installation

SeleniumBase is distributed via PyPI and can be installed using standard Python package managers. It supports multiple installation modes, including standard, editable (for development), and branch-specific installs.

```mermaid
graph TD
    subgraph "Installation Sources"
        pypi["PyPI (Standard)"]
        git_local["Git Clone (Local)"]
        git_remote["GitHub Branch"]
    end

    subgraph "Install Commands"
        pip_std["pip install seleniumbase"]
        pip_e["pip install -e ."]
        pip_branch["pip install git+url@branch"]
    end

    pypi --> pip_std
    git_local --> pip_e
    git_remote --> pip_branch

    pip_std --> installed["SeleniumBase Environment"]
    pip_e --> installed
    pip_branch --> installed
```

The versioning is managed in `seleniumbase/__version__.py` [setup.py:27-30](), and the installation process handles package metadata and entry points.

For details, see [Package Installation](#2.1).

Sources: [setup.py:27-30](), [help_docs/install.md:5-44]()

## Dependencies and Requirements

SeleniumBase manages a robust set of dependencies tailored to the user's Python version [requirements.txt:1-65](). It utilizes core requirements for basic functionality and supports optional extras groups for features like Allure reporting, Playwright integration, MCP servers, and GUI automation.

| Dependency Type | Key Packages | Purpose |
| :--- | :--- | :--- |
| **Core** | `selenium`, `pytest`, `beautifulsoup4`, `requests` | Web automation and testing |
| **CDP & Async** | `mycdp`, `trio`, `websockets` | Chrome DevTools Protocol and async execution |
| **Drivers & Display** | `sbvirtualdisplay` | Headless GUI management |
| **Optional Extras** | `allure-pytest`, `playwright`, `pyautogui` | Reporting, alternative engines, and automation helpers |

For details, see [Dependencies and Requirements](#2.2).

Sources: [requirements.txt:1-65]()

## WebDriver Installation

SeleniumBase simplifies driver management. While it can automatically download drivers as needed, users can manually trigger downloads using the CLI via `sbase get` or `seleniumbase get`.

```mermaid
graph LR
    cli["sbase get"] -- "driver_name" --> downloader["Driver Downloader"]
    downloader -- "Downloads to" --> sbase_drivers["seleniumbase/drivers/"]
    
    subgraph "Supported Drivers"
        chrome["chromedriver / cft / chs"]
        firefox["geckodriver"]
        edge["edgedriver"]
    end
    
    downloader -.-> chrome
    downloader -.-> firefox
    downloader -.-> edge
```

For details, see [WebDriver Installation](#2.3).

Sources: [setup.py:1-158](), [pyproject.toml:34-63]()

## Project Initialization

To help users get started quickly, SeleniumBase provides scaffolding commands. These commands generate the necessary directory structures and boilerplate files for a new automation project.

*   `sbase mkdir`: Creates a new project folder with configuration files (`pytest.ini`, `setup.cfg`).
*   `sbase mkfile`: Generates a boilerplate test file.

These tools ensure that `pytest` configuration and environment settings are correctly placed for test discovery [pyproject.toml:68-84]().

For details, see [Project Initialization](#2.4).

Sources: [pyproject.toml:68-84]()

## Docker Deployment

For CI/CD environments, SeleniumBase provides containerization support. This includes running tests inside Linux containers using virtual displays to support headless browser execution.

```mermaid
graph TB
    subgraph "Docker Container"
        os["Linux OS"]
        sb_pkg["SeleniumBase Package"]
        v_display["sbvirtualdisplay (Xvfb)"]
        browser["Browser (Chrome/Firefox)"]
    end

    sb_pkg --> v_display
    v_display --> browser
    browser --> tests["Test Execution"]
```

The framework is fully compatible with parallel execution drivers and container runtimes.

For details, see [Docker Deployment](#2.5).

Sources: [requirements.txt:16]()

---

# Page: Package Installation

# Package Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install.sh](install.sh)
- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [setup.py](setup.py)
- [virtualenv_install.sh](virtualenv_install.sh)
- [win_install.bat](win_install.bat)
- [win_virtualenv.bat](win_virtualenv.bat)

</details>



## Purpose and Scope

This document details the package installation mechanics of SeleniumBase, covering installation from PyPI via `pip`, editable installs from source (`setup.py` / `pyproject.toml`), optional extras groups (`extras_require`), package version management (`__version__.py`), console script entry points, and the PyPI publishing release pipeline.

Sources: `setup.py:1-158](), [pyproject.toml:1-63](), [seleniumbase/__version__.py:1-2]()`

---

## Standard Installation from PyPI

SeleniumBase is published on PyPI and can be installed via `pip`. The core installation pulls in mandatory dependencies required for browser automation, pytest integration, and utility execution.

```bash
pip install seleniumbase
```

### Installation Flow and Package Resolution

When running `pip install seleniumbase`, setuptools parses metadata defined in `setup.py` and `pyproject.toml`, resolving dependencies from `requirements.txt` or `install_requires`.

Title: Package Installation Flow and Entry Point Registration
```mermaid
graph TD
    UserTerminal["UserTerminal"] -->|"pip install seleniumbase"| PyPIRegistry["PyPIRegistry"]
    PyPIRegistry -->|"Download Distribution"| SetupPy["setup.py"]
    SetupPy -->|"Read Version"| VersionPy["seleniumbase/__version__.py"]
    SetupPy -->|"Register Scripts"| ConsoleScripts["seleniumbase.console_scripts.run:main"]
    SetupPy -->|"Register Pytest Plugin"| PytestPlugin["seleniumbase.plugins.pytest_plugin"]
    SetupPy -->|"Register Nose Plugins"| NosePlugins["seleniumbase.plugins.base_plugin:Base"]
    
    ConsoleScripts --> SbaseCLI["sbase / seleniumbase CLI"]
    PytestPlugin --> PytestEnv["pytest Integration"]
    NosePlugins --> NoseEnv["nose Integration"]
```

Sources: `setup.py:1-158](), [pyproject.toml:1-63](), [seleniumbase/__version__.py:1-2]()`

---

## Editable Installs and Source Installation

For local development and testing unreleased features, SeleniumBase supports editable installations from source using PEP 517 compliance configuration.

### Clone and Editable Install

```bash
git clone https://github.com/seleniumbase/SeleniumBase.git
cd SeleniumBase/
pip install -e . --use-pep517 --config-settings="editable_mode=compat"
```

Convenience scripts like `install.sh` and `win_install.bat` automate this exact editable install configuration:

```bash
# install.sh content
pip install -e . --use-pep517 --config-settings="editable_mode=compat"
```

Sources: `install.sh:1-2](), [win_install.bat:1-2](), [pyproject.toml:1-63]()`

---

## Package Version System

SeleniumBase maintains its version string centrally within the package source structure.

### Version Storage and Retrieval

The authoritative package version is stored in `seleniumbase/__version__.py`:

```python
__version__ = "4.56.1"
```

During setup execution, `setup.py` reads and evaluates this file dynamically without importing the entire package:

```python
about = {}
with open(
    os.path.join(this_dir, "seleniumbase", "__version__.py"), mode="rb"
) as f:
    exec(f.read().decode("utf-8"), about)
```

The version dictionary entry `about["__version__"]` is subsequently passed to the `setup()` call as `version`.

Sources: `seleniumbase/__version__.py:1-3](), [setup.py:25-31](), [setup.py:79-81]()`

---

## Console Scripts and Framework Entry Points

Upon installation, entry points defined in setup configuration register command-line executables and test runner plugins.

### Entry Point Mapping

| Entry Point Group | Target Identifier | Description |
|-------------------|-------------------|-------------|
| `console_scripts` | `seleniumbase = seleniumbase.console_scripts.run:main`<br/>`sbase = seleniumbase.console_scripts.run:main` | Exposes the `seleniumbase` and `sbase` CLI commands. |
| `pytest11` | `seleniumbase = seleniumbase.plugins.pytest_plugin` | Registers the SeleniumBase pytest plugin and fixtures (`sb`). |
| `nose.plugins.0.10` | `base_plugin = seleniumbase.plugins.base_plugin:Base`<br/>`selenium = seleniumbase.plugins.selenium_plugin:SeleniumBrowser`<br/>... | Registers nose test runner integration plugins. |

Sources: `setup.py:1-158](), [pyproject.toml:1-63]()`

---

## Publishing and Release Pipeline

`setup.py` includes a custom command handler for publishing new releases to PyPI when invoked via `python setup.py publish`.

### Publishing Sequence

Title: PyPI Publishing Workflow Pipeline
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SetupPy as setup.py
    participant Flake8 as flake8 Linter
    participant Build as python -m build
    participant Twine as twine upload
    participant PyPI as PyPI Registry

    Dev->>SetupPy: python setup.py publish
    SetupPy->>SetupPy: Verify sys.version_info >= (3, 10)
    SetupPy->>Flake8: Run flake8 code health check
    alt Lint Failure
        Flake8-->>Dev: Abort release on lint error
    end
    SetupPy->>SetupPy: Remove dist/*.whl, dist/*.tar.gz
    SetupPy->>Build: python -m build
    Build-->>SetupPy: Generate distribution artifacts
    SetupPy->>Twine: python -m twine upload dist/*
    Twine->>PyPI: Publish package release
    PyPI-->>Dev: Release PUBLISHED SUCCESSFULLY
```

Sources: `setup.py:32-77]()`

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [setup.py](setup.py)

</details>



This page documents all dependencies installed by SeleniumBase: the core dependencies pulled in by `pip install seleniumbase`, and the optional feature groups that enable specific capabilities. For instructions on how to perform the actual install, see [Package Installation](2.1). For driver binaries (chromedriver, geckodriver, etc.), see [WebDriver Installation](2.3).

---

## Python Version Requirement

SeleniumBase requires **Python 3.10 or later** (as specified in `setup.py`) [setup.py:38-42](). Several dependency version pins differ depending on whether the runtime is Python 3.10 or Python ≥ 3.11. This split is expressed via environment markers throughout `setup.py` and `requirements.txt`.

Sources: [setup.py:38-42](), [requirements.txt:1-75]()

---

## Core Dependencies (`install_requires`)

These packages are installed automatically by `pip install seleniumbase`. They are defined in `setup.py` and mirrored in `requirements.txt`.

### Dependency Map

**Dependency categories and their roles:**

```mermaid
graph TD
    SB["seleniumbase"]

    SB --> SELENIUM["selenium\n(WebDriver API)"]
    SB --> MYCDP["mycdp\n(CDP protocol types)"]
    SB --> PYTEST_GROUP["pytest ecosystem"]
    SB --> ASYNC_GROUP["async/WebSocket layer"]
    SB --> HTTP_GROUP["HTTP layer"]
    SB --> PARSE_GROUP["parsing/templating"]
    SB --> UTIL_GROUP["utilities"]
    SB --> PLATFORM_GROUP["platform-specific"]

    PYTEST_GROUP --> PYTEST["pytest"]
    PYTEST_GROUP --> PYTEST_HTML["pytest-html"]
    PYTEST_GROUP --> PYTEST_META["pytest-metadata"]
    PYTEST_GROUP --> PYTEST_ORDER["pytest-ordering"]
    PYTEST_GROUP --> PYTEST_RERUN["pytest-rerunfailures"]
    PYTEST_GROUP --> PYTEST_XDIST["pytest-xdist"]
    PYTEST_GROUP --> PLUGGY["pluggy"]
    PYTEST_GROUP --> PYNOSE["pynose"]
    PYTEST_GROUP --> BEHAVE["behave"]
    PYTEST_GROUP --> PARAM["parameterized"]

    ASYNC_GROUP --> TRIO["trio"]
    ASYNC_GROUP --> TRIO_WS["trio-websocket"]
    ASYNC_GROUP --> WEBSOCKETS["websockets"]
    ASYNC_GROUP --> WS_CLIENT["websocket-client"]
    ASYNC_GROUP --> WSPROTO["wsproto"]
    ASYNC_GROUP --> H11["h11"]
    ASYNC_GROUP --> SNIFFIO["sniffio"]
    ASYNC_GROUP --> OUTCOME["outcome"]

    HTTP_GROUP --> REQUESTS["requests"]
    HTTP_GROUP --> URLLIB3["urllib3"]
    HTTP_GROUP --> CERTIFI["certifi"]
    HTTP_GROUP --> IDNA["idna"]
    HTTP_GROUP --> CHARSET["charset-normalizer"]

    PARSE_GROUP --> BS4["beautifulsoup4"]
    PARSE_GROUP --> SOUPSIEVE["soupsieve"]
    PARSE_GROUP --> CSSSELECT["cssselect"]
    PARSE_GROUP --> JINJA2["Jinja2"]
    PARSE_GROUP --> MARKUPSAFE["MarkupSafe"]
    PARSE_GROUP --> PARSE["parse"]
    PARSE_GROUP --> PARSETYPE["parse-type"]
    PARSE_GROUP --> PYYAML["pyyaml"]

    UTIL_GROUP --> RICH["rich"]
    UTIL_GROUP --> PYGMENTS["pygments"]
    UTIL_GROUP --> COLORAMA["colorama"]
    UTIL_GROUP --> PDBP["pdbp"]
    UTIL_GROUP --> PYOTP["pyotp"]
    UTIL_GROUP --> SBVD["sbvirtualdisplay"]
    UTIL_GROUP --> FILELOCK["filelock"]
    UTIL_GROUP --> FASTENERS["fasteners"]

    PLATFORM_GROUP --> PYREADLINE["pyreadline3\n(Windows)"]
    PLATFORM_GROUP --> XLIB["python-xlib\n(Linux)"]
    PLATFORM_GROUP --> PYAUTOGUI["PyAutoGUI\n(Linux)"]
```

Sources: [setup.py:1-158](), [requirements.txt:1-66]()

---

### Full Dependency Table

| Package | Version Spec | Purpose |
|---|---|---|
| `pip` | `>=26.2.1` | Package management |
| `packaging` | `>=26.3` | Version comparison utilities |
| `setuptools` | `>=84.0.0` | Build backend |
| `wheel` | `>=0.48.0` | Wheel packaging |
| `selenium` | `==4.51.0` | Core WebDriver API |
| `mycdp` | `>=1.4.0` | Chrome DevTools Protocol type bindings |
| `pynose` | `>=1.5.5` | Nose test runner (fork) |
| `pytest` | `==8.4.2` (<3.11) / `==9.1.1` (≥3.11) | Primary test runner |
| `pytest-html` | `==4.0.2` | HTML report generation |
| `pytest-metadata` | `==3.1.1` | Metadata collection for reports |
| `pytest-ordering` | `==0.6` | Test execution order control |
| `pytest-rerunfailures` | `==16.3` (3.10) / `==16.7` (≥3.11) | Automatic failure retry |
| `pytest-xdist` | `==3.8.0` | Parallel test execution |
| `pluggy` | `==1.6.0` | Plugin system used by pytest |
| `behave` | `==1.2.6` | BDD test runner |
| `parameterized` | `==0.9.0` | Parameterized test decoration |
| `trio` | `>=0.34.0,<1` | Async I/O for CDP |
| `trio-websocket` | `~=0.12.2` | WebSocket over trio |
| `websockets` | `~=16.1.1` (3.10) / `>=16.1.1` (≥3.11) | WebSocket protocol |
| `websocket-client` | `~=1.9.2` | WebSocket client |
| `wsproto` | `~=1.3.2` | WebSocket protocol implementation |
| `h11` | `==0.16.0` | HTTP/1.1 state machine |
| `sniffio` | `==1.3.1` | Async library detection |
| `outcome` | `==1.3.0.post0` | Result object for trio |
| `requests` | `~=2.34.2` | HTTP requests |
| `urllib3` | `>=2.8.0,<3` | HTTP client |
| `certifi` | `>=2026.7.22` | Root CA certificates |
| `idna` | `>=3.20` | International domain names |
| `charset-normalizer` | `>=3.5.2,<4` | Character encoding detection |
| `beautifulsoup4` | `~=4.15.0` | HTML/XML parsing |
| `soupsieve` | `~=2.10.0` (<3.11.5) / `~=3.0.3` (≥3.11.5) | CSS selectors for BeautifulSoup |
| `cssselect` | `~=1.5.0` (<3.11) / `>=1.6.0,<2` (≥3.11) | CSS selector parsing |
| `Jinja2` | `>=3.1.6` | Template rendering |
| `MarkupSafe` | `>=3.0.4` | Safe HTML markup |
| `parse` | `>=1.22.3` | String parsing (behave) |
| `parse-type` | `>=0.6.6` | Extended parse types (behave) |
| `pyyaml` | `>=6.0.3` | YAML config parsing |
| `attrs` | `>=26.1.0` | Class decoration utilities |
| `six` | `>=1.17.0` | Python compatibility shim |
| `colorama` | `>=0.4.6` | Cross-platform terminal colors |
| `pygments` | `>=2.20.1` | Syntax highlighting |
| `rich` | `>=15.0.0,<16` | Rich terminal output |
| `markdown-it-py` | `==4.2.0` | Markdown rendering |
| `mdurl` | `==0.1.2` | URL utilities for markdown |
| `tabcompleter` | `>=1.4.1` | Tab-completion for shell |
| `pdbp` | `>=1.8.3` | Enhanced Python debugger |
| `pyotp` | `~=2.10.0` | TOTP/MFA code generation |
| `sbvirtualdisplay` | `>=1.4.0` | Virtual display (Xvfb wrapper) |
| `filelock` | `==4.1.0` (3.10) / `>=4.1.1` (≥3.11) | File-based locking |
| `fasteners` | `>=0.20` | Process-level locking |
| `typing-extensions` | `>=4.16.0` | Backported type hints |
| `exceptiongroup` | `>=1.3.1` | Exception groups (trio) |
| `sortedcontainers` | `==2.4.0` | Sorted collections |
| `execnet` | `==2.1.2` | Remote execution (pytest-xdist) |
| `iniconfig` | `~=2.3.1` | .ini config parsing (pytest) |
| `pyreadline3` | `>=3.5.4` | Readline on Windows only |
| `python-xlib` | `==0.33` | X11 bindings — Linux only |
| `PyAutoGUI` | `>=0.9.54` | GUI automation — Linux only |

Sources: [requirements.txt:1-66]()

---

### Version Split Summary

Several packages use Python version markers to adjust dependencies for Python 3.10 vs Python ≥ 3.11.

```mermaid
graph LR
    subgraph "Python 3.10"
        direction TB
        A2["pytest==8.4.2"]
        A3["websockets~=16.1.1"]
        A4["filelock==4.1.0"]
        A5["pytest-rerunfailures==16.3"]
        A6["cssselect~=1.5.0"]
    end

    subgraph "Python >= 3.11"
        direction TB
        B2["pytest==9.1.1"]
        B3["websockets>=16.1.1"]
        B4["filelock>=4.1.1"]
        B5["pytest-rerunfailures==16.7"]
        B6["cssselect>=1.6.0,<2"]
    end
```

Sources: [requirements.txt:1-66]()

---

## Testing Requirements

The file [requirements.txt:67-75]() contains additional packages used for testing the SeleniumBase codebase itself:

```
coverage>=7.16.2
pytest-cov>=7.1.0
flake8==7.4.1
mccabe==0.7.0
pyflakes==4.0.3
pycodestyle==2.15.0
```

Sources: [requirements.txt:67-75]()

---

## Documentation Build Requirements

The `mkdocs_build/requirements.txt` file contains dependencies exclusively for building the documentation website:

| Package | Version | Role |
|---|---|---|
| `mkdocs` | `1.6.1` | Documentation site builder |
| `mkdocs-material` | `9.7.7` | Material theme |
| `Markdown` | `3.11` | Markdown processor |
| `pymdown-extensions` | `12.2` | Extended Markdown syntax |
| `ghp-import` | `2.1.0` | GitHub Pages deployment |
| `watchdog` | `6.0.0` | File watching for live reload |
| `pipdeptree` | `4.2.7` | Dependency tree visualization |

Sources: [mkdocs_build/requirements.txt:1-23]()

---

## Dependency Relationships to SeleniumBase Subsystems

The diagram below maps major SeleniumBase subsystems to the third-party packages they rely on.

```mermaid
graph LR
    subgraph "seleniumbase subsystems"
        direction TB
        BC["BaseCase\n(fixtures/base_case.py)"]
        PL["pytest_plugin\n(plugins/pytest_plugin.py)"]
        CDP["cdp_driver\n(undetected/cdp_driver/)"]
        BL["browser_launcher\n(fixtures/browser_launcher.py)"]
        BHV["behave integration\n(seleniumbase/behave/)"]
        LOG["log_helper\n(core/log_helper.py)"]
    end

    BC --> selenium
    BC --> beautifulsoup4
    BC --> pyotp
    BC --> Jinja2
    BC --> requests

    PL --> pytest
    PL --> pluggy
    PL --> pytest_html["pytest-html"]
    PL --> pytest_xdist["pytest-xdist"]

    CDP --> mycdp
    CDP --> websockets
    CDP --> trio
    CDP --> trio_websocket["trio-websocket"]

    BL --> selenium
    BL --> sbvirtualdisplay

    BHV --> behave
    BHV --> parse
    BHV --> parse_type["parse-type"]

    LOG --> colorama
    LOG --> rich
```

Sources: [setup.py:1-158](), [requirements.txt:1-66]()

---

# Page: WebDriver Installation

# WebDriver Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [help_docs/webdriver_installation.md](help_docs/webdriver_installation.md)
- [seleniumbase/console_scripts/ReadMe.md](seleniumbase/console_scripts/ReadMe.md)
- [seleniumbase/console_scripts/run.py](seleniumbase/console_scripts/run.py)
- [seleniumbase/console_scripts/sb_install.py](seleniumbase/console_scripts/sb_install.py)
- [seleniumbase/console_scripts/sb_mkchart.py](seleniumbase/console_scripts/sb_mkchart.py)
- [seleniumbase/console_scripts/sb_mkdir.py](seleniumbase/console_scripts/sb_mkdir.py)
- [seleniumbase/console_scripts/sb_mkfile.py](seleniumbase/console_scripts/sb_mkfile.py)
- [seleniumbase/console_scripts/sb_mkpres.py](seleniumbase/console_scripts/sb_mkpres.py)
- [seleniumbase/console_scripts/sb_mkrec.py](seleniumbase/console_scripts/sb_mkrec.py)
- [seleniumbase/console_scripts/sb_recorder.py](seleniumbase/console_scripts/sb_recorder.py)
- [seleniumbase/drivers/ReadMe.md](seleniumbase/drivers/ReadMe.md)
- [seleniumbase/drivers/__init__.py](seleniumbase/drivers/__init__.py)
- [seleniumbase/resources/ReadMe.md](seleniumbase/resources/ReadMe.md)

</details>



## Purpose and Scope

This document details the WebDriver installation, management, and binary acquisition architecture within SeleniumBase. It explains how `seleniumbase/console_scripts/sb_install.py` automatically and manually downloads browser drivers (`chromedriver`, `geckodriver`, `edgedriver`, `uc_driver`) and specialized browser binaries (`cft`, `chs`, `chromium`), handles platform architecture detection, manages proxy configurations, and configures executable permissions.

Sources: `seleniumbase/console_scripts/sb_install.py:1-78](), [help_docs/webdriver_installation.md:1-20]()

---

## Overview

SeleniumBase manages webdrivers and browser binaries through three primary workflows:
1. **Automatic Runtime Download**: When tests are executed, if a required driver is missing from the local storage folder, SeleniumBase attempts to download it automatically [help_docs/webdriver_installation.md:5-6]().
2. **CLI Manual Installation**: Users can explicitly download drivers using `sbase get` or `sbase install` [seleniumbase/console_scripts/sb_install.py:4-8]().
3. **System PATH Fallback**: If local drivers are absent, SeleniumBase inspects the System PATH before triggering a download [help_docs/webdriver_installation.md:17-17]().

Drivers are stored within the package structure under `seleniumbase/drivers/` [seleniumbase/console_scripts/sb_install.py:55-58](). Supported drivers and binaries include `chromedriver`, `geckodriver`, `edgedriver`, `uc_driver`, `cft` (Chrome for Testing), `chs` (Chrome-Headless-Shell), and `chromium` [seleniumbase/console_scripts/sb_install.py:9-11]().

Sources: `seleniumbase/console_scripts/sb_install.py:1-38](), [help_docs/webdriver_installation.md:1-18]()

---

## Driver Installation Flow

### Logic Space to Code Entity Space: Driver Resolution

```mermaid
graph TB
    subgraph "Logic Space"
        A["Test Execution Initialization"] --> B["Search Local Driver Directory"]
        B -->|Found| C["Load Driver"]
        B -->|Not Found| D["Check System PATH"]
        D -->|Found| C
        D -->|Not Found| E["Trigger Automatic Download"]
    end

    subgraph "Code Entity Space"
        E --> F["sb_install.py"]
        F --> G["get_proxy_info()"]
        F --> H["requests_get()"]
        H --> I["make_executable()"]
        I --> J["seleniumbase/drivers/"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```

**Driver Resolution and Code Mapping**

This diagram illustrates how a test runtime request transitions from logical driver search checks into concrete code execution inside `seleniumbase/console_scripts/sb_install.py`, utilizing helper functions like `get_proxy_info()`, `requests_get()`, and `make_executable()` to populate `seleniumbase/drivers/`.

Sources: `seleniumbase/console_scripts/sb_install.py:47-160](), [help_docs/webdriver_installation.md:5-18]()

---

## Manual Driver Installation Commands

### Command Interface

The CLI runner dispatches driver requests to `sb_install.py` via `sbase get` or `sbase install` [seleniumbase/console_scripts/run.py:70-70]().

**Usage Syntax:**
```bash
sbase get [DRIVER_NAME] [VERSION] [OPTIONS]
```

**Supported Target Drivers and Binaries:**
* `chromedriver`: Standard WebDriver for Chrome automation [seleniumbase/console_scripts/sb_install.py:33-33]().
* `geckodriver`: WebDriver for Firefox automation [seleniumbase/console_scripts/sb_install.py:34-34]().
* `edgedriver`: WebDriver for Microsoft Edge automation [seleniumbase/console_scripts/sb_install.py:35-35]().
* `cft`: `Chrome for Testing` binary executable [seleniumbase/console_scripts/sb_install.py:36-36]().
* `chs`: `Chrome-Headless-Shell` binary [seleniumbase/console_scripts/sb_install.py:37-37]().
* `uc_driver`: Undetectable chromedriver patch variant [seleniumbase/console_scripts/sb_install.py:9-10]().

Sources: `seleniumbase/console_scripts/sb_install.py:1-38](), [seleniumbase/console_scripts/run.py:70-70]()

### Versioning and CLI Options

Users can specify exact versions, major versions, or milestone aliases:
* **Major Version / Exact Version**: e.g., `sbase get chromedriver 149` or `sbase get chromedriver 149.0.7827.155` [seleniumbase/console_scripts/sb_install.py:22-23]()
* **Channel Aliases**: `stable`, `beta`, `dev`, `canary` [seleniumbase/console_scripts/sb_install.py:24-25]()
* **Path Flag**: `-p` or `--path` copies the downloaded driver to `/usr/local/bin/` on Unix systems [seleniumbase/console_scripts/sb_install.py:17-17]()
* **Chromium Revisions**: `--revision=` for specific Chromium binary builds [seleniumbase/console_scripts/sb_install.py:15-16]()

Sources: `seleniumbase/console_scripts/sb_install.py:12-38](), [help_docs/webdriver_installation.md:19-31]()

---

## Chrome for Testing (CfT) Integration

### API and Version Resolution

For modern Chrome versions (115+), SeleniumBase queries CfT APIs and helper packages (`cft_drivers`, `chs_drivers`, `chromium_drivers`) to resolve compatible binaries and drivers [seleniumbase/console_scripts/sb_install.py:56-58]().

```mermaid
graph LR
    subgraph "Natural Language Requests"
        NL1["'sbase get cft 149'"]
        NL2["'sbase get chromium --revision'"]
    end

    subgraph "Code Entity Space"
        NL1 --> SB_INSTALL["sb_install.py"]
        NL2 --> SB_INSTALL
        SB_INSTALL --> CFT_MOD["cft_drivers.py"]
        SB_INSTALL --> CHS_MOD["chs_drivers.py"]
        SB_INSTALL --> CHROMIUM_MOD["chromium_drivers.py"]
        CFT_MOD --> REQ["requests_get()"]
        CHS_MOD --> REQ
        CHROMIUM_MOD --> REQ
    end

    subgraph "Data Storage"
        REQ --> DRV_DIR["seleniumbase/drivers/"]
    end

    style SB_INSTALL fill:none,stroke:#000,stroke-width:2px
    style DRV_DIR fill:none,stroke:#000,stroke-width:2px
```

**CfT and Binary Integration Mapping**

This diagram maps user CLI commands to specific driver modules (`cft_drivers`, `chs_drivers`, `chromium_drivers`), network operations via `requests_get()`, and final file deposition into `seleniumbase/drivers/`.

Sources: `seleniumbase/console_scripts/sb_install.py:56-58](), [help_docs/webdriver_installation.md:89-101]()

### Platform and Architecture Detection

The installation module inspects host environment properties at startup to determine architecture paths [seleniumbase/console_scripts/sb_install.py:61-66]():
* `platform.architecture()` via `ARCH` [seleniumbase/console_scripts/sb_install.py:61-61]()
* `shared_utils.is_arm_mac()`, `is_mac()`, `is_arm_linux()`, `is_linux()`, `is_windows()` [seleniumbase/console_scripts/sb_install.py:62-66]()

Sources: `seleniumbase/console_scripts/sb_install.py:61-66]()

---

## Implementation Details

### Proxy Handling in Driver Downloads

Manual and automatic downloads inspect system arguments for `--proxy=` via `get_proxy_info()` [seleniumbase/console_scripts/sb_install.py:126-160](). The function extracts protocol types (`http`, `https`, `socks4`, `socks5`, `socks5h`), validates proxy strings via `proxy_helper.validate_proxy_string()`, and packages authentication credentials (`username:password@hostname:port`) for use in `requests_get()` [seleniumbase/console_scripts/sb_install.py:126-168]().

Sources: `seleniumbase/console_scripts/sb_install.py:126-168]()

### File Permissions and Storage

1. **Executable Permissions**: `make_executable(file_path)` modifies file mode flags (`os.chmod`) to copy read permissions to execute permissions (`mode |= (mode & 0o444) >> 2`) [seleniumbase/console_scripts/sb_install.py:119-123]().
2. **Storage Directories**:
   * Standard drivers: `seleniumbase/drivers/` (referenced via `drivers.__file__`) [seleniumbase/console_scripts/sb_install.py:55-67]()
   * Chrome for Testing: `seleniumbase/drivers/cft_drivers/` [seleniumbase/console_scripts/sb_install.py:68-68]()
   * Chrome Headless Shell: `seleniumbase/drivers/chs_drivers/` [seleniumbase/console_scripts/sb_install.py:69-69]()
   * Chromium: `seleniumbase/drivers/chromium_drivers/` [seleniumbase/console_scripts/sb_install.py:70-72]()

Sources: `seleniumbase/console_scripts/sb_install.py:55-72](), [seleniumbase/console_scripts/sb_install.py:119-123]()

---

# Page: Project Initialization

# Project Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/master_qa/pytest.ini](examples/master_qa/pytest.ini)
- [examples/migration/raw_selenium/pytest.ini](examples/migration/raw_selenium/pytest.ini)
- [examples/pytest.ini](examples/pytest.ini)
- [examples/setup.cfg](examples/setup.cfg)
- [examples/translations/pytest.ini](examples/translations/pytest.ini)
- [help_docs/webdriver_installation.md](help_docs/webdriver_installation.md)
- [pytest.ini](pytest.ini)
- [seleniumbase/console_scripts/ReadMe.md](seleniumbase/console_scripts/ReadMe.md)
- [seleniumbase/console_scripts/run.py](seleniumbase/console_scripts/run.py)
- [seleniumbase/console_scripts/sb_install.py](seleniumbase/console_scripts/sb_install.py)
- [seleniumbase/console_scripts/sb_mkchart.py](seleniumbase/console_scripts/sb_mkchart.py)
- [seleniumbase/console_scripts/sb_mkdir.py](seleniumbase/console_scripts/sb_mkdir.py)
- [seleniumbase/console_scripts/sb_mkfile.py](seleniumbase/console_scripts/sb_mkfile.py)
- [seleniumbase/console_scripts/sb_mkpres.py](seleniumbase/console_scripts/sb_mkpres.py)
- [seleniumbase/console_scripts/sb_mkrec.py](seleniumbase/console_scripts/sb_mkrec.py)
- [seleniumbase/console_scripts/sb_recorder.py](seleniumbase/console_scripts/sb_recorder.py)
- [setup.cfg](setup.cfg)

</details>



This document covers the **project initialization** system in SeleniumBase, which provides automated scaffolding for creating new test projects with proper configuration files, example tests, and boilerplate templates. The primary tool for project initialization is the `sbase mkdir` command, which generates a production-ready directory structure for browser automation testing.

For information about creating individual test files, see [Project and File Generation Commands](#6.2). For webdriver installation, see [WebDriver Installation](#2.3).

---

## Overview

SeleniumBase provides the `sbase mkdir` command (or `seleniumbase mkdir`) to create new test project directories with pre-configured settings. This command eliminates manual setup by automatically generating configuration files for pytest, flake8, nosetests, and behave, along with example tests and boilerplate templates for various testing patterns.

Sources: [seleniumbase/console_scripts/sb_mkdir.py:1-21](), [seleniumbase/console_scripts/run.py:77-78]()

---

## Command Syntax and Options

### Basic Usage

```bash
sbase mkdir [DIRECTORY] [OPTIONS]
seleniumbase mkdir [DIRECTORY] [OPTIONS]
```

### Available Options

| Option | Description |
|--------|-------------|
| `-b` / `--basic` | Creates only configuration files without example tests |
| `--gha` | Includes GitHub Actions workflow YAML with default CI/CD settings |

### Examples

```bash
# Create a full project with examples
sbase mkdir ui_tests

# Create a basic project (config files only)
sbase mkdir ui_tests --basic

# Create a project with GitHub Actions integration
sbase mkdir ui_tests --gha
```

Sources: [seleniumbase/console_scripts/sb_mkdir.py:28-50](), [seleniumbase/console_scripts/run.py:77-78]()

---

## Command Execution Flow

The `main()` function in `seleniumbase/console_scripts/sb_mkdir.py` handles the logic for directory creation and file generation.

```mermaid
graph TB
    CLI["sbase mkdir ui_tests"]
    VALIDATE["Validate Input<br/>sb_mkdir.py: main()"]
    PARSE_OPTS["Parse Options<br/>--basic, --gha"]
    CREATE_DIR["os.mkdir(dir_name)"]
    
    GEN_REQ["Generate requirements.txt<br/>sb_mkdir.py: 110-126"]
    GEN_PYTEST["Generate pytest.ini<br/>sb_mkdir.py: 128-164"]
    GEN_SETUP["Generate setup.cfg<br/>sb_mkdir.py: 166-181"]
    GEN_INIT["Generate __init__.py<br/>sb_mkdir.py: 183-188"]
    GEN_IGNORE["Generate .gitignore<br/>sb_mkdir.py: 190-330"]
    
    BASIC_CHECK{"--basic?"}
    GEN_TESTS["Generate Example Tests<br/>sb_mkdir.py: 385-450"]
    GEN_BOILER["Generate boilerplates/<br/>sb_mkdir.py: 566-650"]
    
    GHA_CHECK{"--gha?"}
    GEN_GHA["Generate .github/workflows/<br/>python-package.yml"]
    
    SUCCESS["Print Success Message<br/>Show Directory Structure"]
    
    CLI --> VALIDATE
    VALIDATE --> PARSE_OPTS
    PARSE_OPTS --> CREATE_DIR
    CREATE_DIR --> GEN_REQ
    GEN_REQ --> GEN_PYTEST
    GEN_PYTEST --> GEN_SETUP
    GEN_SETUP --> GEN_INIT
    GEN_INIT --> GEN_IGNORE
    GEN_IGNORE --> BASIC_CHECK
    
    BASIC_CHECK -->|No| GEN_TESTS
    BASIC_CHECK -->|Yes| GHA_CHECK
    GEN_TESTS --> GEN_BOILER
    GEN_BOILER --> GHA_CHECK
    
    GHA_CHECK -->|Yes| GEN_GHA
    GHA_CHECK -->|No| SUCCESS
    GEN_GHA --> SUCCESS
```

Sources: [seleniumbase/console_scripts/sb_mkdir.py:53-110](), [seleniumbase/console_scripts/sb_mkdir.py:111-191]()

---

## Generated Directory Structure

### Basic Mode Structure

When using the `--basic` flag, only configuration files are created by the `main()` function.

```
ui_tests/
├── __init__.py
├── pytest.ini
├── requirements.txt
├── setup.cfg
└── .gitignore
```

### Full Mode Structure

Without the `--basic` flag, a complete project structure is created, including boilerplate examples.

```
ui_tests/
├── __init__.py
├── pytest.ini
├── requirements.txt
├── setup.cfg
├── .gitignore
├── my_first_test.py
├── test_demo_site.py
├── parameterized_test.py
└── boilerplates/
    ├── __init__.py
    ├── base_test_case.py
    ├── boilerplate_test.py
    ├── classic_obj_test.py
    ├── page_objects.py
    └── samples/
        ├── __init__.py
        ├── google_objects.py
        ├── sb_swag_test.py
        └── swag_labs_test.py
```

### With GitHub Actions

Adding `--gha` includes CI/CD configuration.

```
ui_tests/
├── .github/
│   └── workflows/
│       └── python-package.yml
├── __init__.py
├── pytest.ini
├── requirements.txt
├── setup.cfg
├── .gitignore
└── [additional files as above]
```

Sources: [seleniumbase/console_scripts/sb_mkdir.py:110-330]()

---

## Configuration Files

### requirements.txt

The `requirements.txt` file specifies SeleniumBase as the primary dependency. The `main()` function attempts to import `__version__` from `seleniumbase` to pin the version.

```python
seleniumbase>=VERSION
```

Sources: [seleniumbase/console_scripts/sb_mkdir.py:113-126]()

---

### pytest.ini

The `pytest.ini` file configures the test discovery and default execution options for `pytest`.

```mermaid
graph LR
    PYTEST_INI["pytest.ini"]
    
    ADDOPTS["addopts<br/>--capture=tee-sys<br/>-p no:cacheprovider"]
    NOREC["norecursedirs<br/>.* build dist<br/>recordings temp assets"]
    FILTERS["filterwarnings<br/>Suppress deprecations"]
    JUNIT["junit_family=legacy"]
    
    PY_FILES["python_files<br/>test_*.py<br/>*_test.py<br/>*_tests.py<br/>*_suite.py"]
    PY_CLASSES["python_classes<br/>Test* *Test*<br/>*Tests *Suite"]
    PY_FUNCS["python_functions<br/>test_*"]
    
    MARKERS["markers<br/>marker1, marker2<br/>local, remote<br/>smoke, deploy<br/>qa, ci, e2e"]
    
    PYTEST_INI --> ADDOPTS
    PYTEST_INI --> NOREC
    PYTEST_INI --> FILTERS
    PYTEST_INI --> JUNIT
    PYTEST_INI --> PY_FILES
    PYTEST_INI --> PY_CLASSES
    PYTEST_INI --> PY_FUNCS
    PYTEST_INI --> MARKERS
```

Sources: [seleniumbase/console_scripts/sb_mkdir.py:128-164](), [pytest.ini:1-47]()

---

### setup.cfg

The `setup.cfg` file configures `flake8`, `nosetests`, and `behave`.

| Section | Config |
|---------|--------|
| `[flake8]` | `exclude=recordings,temp`, `ignore=W503` |
| `[nosetests]` | `nocapture=1`, `logging-level=INFO` |
| `[behave]` | `show_skipped=false`, `show_timings=false` |

Sources: [seleniumbase/console_scripts/sb_mkdir.py:166-181](), [setup.cfg:1-15]()

---

### .gitignore

The `.gitignore` file includes patterns for compiled Python bytecode, virtual environments, and SeleniumBase-specific artifacts like drivers and logs.

| Category | Examples |
|----------|----------|
| Python bytecode | `*.py[cod]`, `__pycache__` |
| Virtual environments | `.env`, `.venv`, `sbase_env` |
| WebDrivers | `chromedriver`, `geckodriver`, `uc_driver` |
| Test artifacts | `logs/`, `latest_logs/`, `recordings/` |
| Reports | `report.html`, `dashboard.html`, `allure_results/` |

Sources: [seleniumbase/console_scripts/sb_mkdir.py:190-330](), [.gitignore:1-201]()

---

## File Generation Commands (`mkfile` and `mkrec`)

While `sbase mkdir` scaffolds projects, `sbase mkfile` and `sbase mkrec` scaffold individual files.

### sbase mkfile

Generates a new test file with boilerplate code. It supports various syntax formats and languages.

```bash
sbase mkfile new_test.py --uc
```

**Options:**
- `--uc`: Boilerplate for Undetectable Chrome Mode using the `SB` context manager.
- `--basic`: Minimal test with only an `open()` call.
- `--rec`: Adds a breakpoint for Recorder Mode.
- Syntax Formats: `--bc` (BaseCase), `--pf` (pytest fixture), `--cm` (Context Manager).

Sources: [seleniumbase/console_scripts/sb_mkfile.py:1-42](), [seleniumbase/console_scripts/sb_mkfile.py:49-90]()

### sbase mkrec / record

Launches a browser session to record user actions and save them as a SeleniumBase test script.

```bash
sbase mkrec new_test.py --url=wikipedia.org
```

The `main()` function in `sb_mkrec.py` handles file creation and launches the recording process. The `sb_recorder.py` module provides a Desktop GUI for this functionality.

Sources: [seleniumbase/console_scripts/sb_mkrec.py:1-31](), [seleniumbase/console_scripts/sb_recorder.py:1-17]()

---

## Boilerplate Templates

The `boilerplates/` directory contains templates for different architectural patterns.

```mermaid
graph TB
    BOILERPLATES["boilerplates/"]
    
    BASE["base_test_case.py<br/>Custom BaseCase<br/>Reusable setUp/tearDown"]
    BOILER["boilerplate_test.py<br/>Minimal test template<br/>Single test method"]
    CLASSIC["classic_obj_test.py<br/>Page Object Pattern<br/>With page_objects.py"]
    PAGE_OBJ["page_objects.py<br/>Centralized selectors<br/>SBPage class"]
    
    SAMPLES["samples/"]
    GOOGLE_OBJ["google_objects.py<br/>Google search selectors<br/>Example page objects"]
    SB_SWAG["sb_swag_test.py<br/>SB() context manager<br/>Swag Labs test"]
    SWAG_LAB["swag_labs_test.py<br/>Page Object example<br/>Using google_objects"]
    
    BOILERPLATES --> BASE
    BOILERPLATES --> BOILER
    BOILERPLATES --> CLASSIC
    BOILERPLATES --> PAGE_OBJ
    BOILERPLATES --> SAMPLES
    
    SAMPLES --> GOOGLE_OBJ
    SAMPLES --> SB_SWAG
    SAMPLES --> SWAG_LAB
```

Sources: [seleniumbase/console_scripts/sb_mkdir.py:566-650]()

---

## Implementation Details

### Input Validation in `sb_mkdir.py`

The `main()` function validates directory names to ensure they are safe and do not overwrite existing data.

```python
    if len(str(dir_name)) < 2:
        error_msg = "Directory name length must be at least 2 characters long!"
    elif any(sep in dir_name for sep in ("/", "\\")):
        error_msg = 'Directory name must not include slashes ("/", "\\")!'
    elif dir_name.startswith("-"):
        error_msg = 'Directory name cannot start with "-"!'
    elif os.path.exists(os.path.join(os.getcwd(), dir_name)):
        error_msg = (
            'Directory "%s" already exists in this directory!' % dir_name
        )
```

Sources: [seleniumbase/console_scripts/sb_mkdir.py:70-89]()

### WebDriver Installation Integration

Project initialization often requires webdrivers. The `sbase get` command (handled by `sb_install.py`) downloads drivers to the `seleniumbase/drivers/` folder.

```python
DRIVER_DIR = os.path.dirname(os.path.realpath(drivers.__file__))
```

Sources: [seleniumbase/console_scripts/sb_install.py:1-38](), [seleniumbase/console_scripts/sb_install.py:67]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [help_docs/uc_mode.md](help_docs/uc_mode.md)
- [integrations/docker/ReadMe.md](integrations/docker/ReadMe.md)
- [integrations/docker/docker-entrypoint.sh](integrations/docker/docker-entrypoint.sh)
- [integrations/docker/run_docker_test_in_chrome.sh](integrations/docker/run_docker_test_in_chrome.sh)

</details>



## Purpose and Scope

This document explains how to deploy and run SeleniumBase in Docker containers. It covers the `Dockerfile` structure, building images for different platforms, executing tests in containers, and special considerations for headless environments and UC Mode. The official SeleniumBase Docker image is designed to provide a "batteries-included" environment with all necessary Linux dependencies, fonts, and browsers pre-configured.

---

## Docker Image Architecture

The SeleniumBase Docker image is built on Ubuntu 24.04 and includes a modern Python 3.13 environment. It is engineered to support standard Selenium, UC Mode, and CDP Mode out of the box.

### Image Component Hierarchy

```mermaid
graph TB
    subgraph "Ubuntu 24.04 Base"
        Locale["Locale Configuration<br/>en_US.UTF-8<br/>TZ=America/New_York"]
        Fonts["Common Fonts<br/>liberation, noto, roboto<br/>open-sans, font-awesome"]
        LinuxDeps["Linux Dependencies<br/>libasound2t64, libatk-bridge2.0-0<br/>libnspr4, libnss3, libgbm1<br/>libdrm2, libvulkan1, etc."]
    end
    
    subgraph "Browser and Tools"
        Chrome["Google Chrome Stable<br/>google-chrome-stable_current_amd64.deb"]
        CFT["Chrome for Testing (CfT)<br/>via: seleniumbase get cft"]
        ChromeDriver["chromedriver<br/>via: seleniumbase get chromedriver --path"]
        Xvfb["Xvfb Virtual Display<br/>For headless GUI automation"]
        Utils["Utilities<br/>curl, wget, vim<br/>unzip, sudo, xdg-utils"]
    end
    
    subgraph "Python 3.13 Environment"
        Python313["Python 3.13<br/>/usr/bin/python3"]
        PipSetup["pip, setuptools, wheel<br/>Upgraded to latest"]
        SBPackage["SeleniumBase Package<br/>Installed from /SeleniumBase"]
        Requirements["requirements.txt<br/>All core dependencies"]
        PyAutoGUI["pyautogui<br/>For UC Mode GUI actions"]
        Playwright["playwright<br/>Cross-browser support"]
    end
    
    subgraph "SeleniumBase Files"
        SBaseDir["sbase/<br/>Command alias package"]
        SeleniumBaseDir["seleniumbase/<br/>Main package"]
        ExamplesDir["examples/<br/>Sample tests"]
        IntegrationsDir["integrations/<br/>Docker scripts"]
        ConfigFiles["pytest.ini, setup.cfg<br/>requirements.txt, setup.py"]
    end
    
    subgraph "Entrypoint Scripts"
        DockerEntry["docker-entrypoint.sh<br/>Main entrypoint"]
        RunTest["run_docker_test_in_chrome.sh<br/>Example test runner"]
    end
    
    Locale --> Chrome
    Fonts --> Chrome
    LinuxDeps --> Chrome
    
    Chrome --> ChromeDriver
    Utils --> Chrome
    Utils --> Xvfb
    
    Python313 --> PipSetup
    PipSetup --> Requirements
    Requirements --> SBPackage
    SBPackage --> PyAutoGUI
    SBPackage --> Playwright
    
    SBaseDir --> SBPackage
    SeleniumBaseDir --> SBPackage
    ExamplesDir --> SBPackage
    IntegrationsDir --> DockerEntry
    ConfigFiles --> SBPackage
    
    SBPackage --> ChromeDriver
    SBPackage --> CFT
    
    DockerEntry --> RunTest
```

**Sources**: [Dockerfile:1-165]()

### Key Image Components

| Component | Purpose | Implementation in Code |
|-----------|---------|-------------------------|
| **Base OS** | Modern Linux environment | `FROM ubuntu:24.04` [Dockerfile:2-2]() |
| **Python** | High-performance runtime | `python3.13` via `ppa:deadsnakes/ppa` [Dockerfile:95-98]() |
| **Chrome** | Browser for automation | `google-chrome-stable_current_amd64.deb` [Dockerfile:88-90]() |
| **CfT** | Chrome for Testing | `seleniumbase get cft` [Dockerfile:144-144]() |
| **chromedriver** | WebDriver binary | `seleniumbase get chromedriver --path` [Dockerfile:150-150]() |
| **Xvfb** | Virtual display server | `Xvfb :99 -screen 1 1920x1080x16` [Dockerfile:155-156]() |
| **PyAutoGUI** | Physical simulation | `pip install pyautogui` [Dockerfile:142-142]() |

**Sources**: [Dockerfile:1-165]()

---

## Building the Image

### Standard Build Process

The build process copies the local SeleniumBase source into the container and installs it via `setup.py` and `requirements.txt`.

```mermaid
sequenceDiagram
    participant User
    participant Docker
    participant Apt as "APT Package Manager"
    participant Py as "Python 3.13"
    participant SBase as "SeleniumBase CLI"
    
    User->>Docker: docker build -t seleniumbase .
    Docker->>Apt: Install Linux Deps & Chrome
    Apt-->>Docker: Dependencies ready
    Docker->>Py: Install requirements.txt
    Py-->>Docker: Libraries installed
    Docker->>Py: pip install .
    Py-->>Docker: SeleniumBase installed
    Docker->>SBase: seleniumbase get cft
    SBase-->>Docker: Chrome for Testing ready
    Docker->>SBase: seleniumbase get chromedriver --path
    SBase-->>Docker: Driver installed to path
    Docker-->>User: Image "seleniumbase" ready
```

**Sources**: [Dockerfile:119-151](), [integrations/docker/ReadMe.md:11-17]()

### Platform-Specific Instructions

#### Windows / Linux / Intel macOS
Standard build command:
```bash
docker build -t seleniumbase .
```
[integrations/docker/ReadMe.md:15-18]()

#### Apple Silicon (M1/M2/M3/M4)
Users must enable **Rosetta** in Docker Desktop settings to avoid `InvalidSessionIdException` when running x86_64 Chrome binaries.
```bash
export DOCKER_DEFAULT_PLATFORM=linux/amd64
docker build --platform linux/amd64 -t seleniumbase .
```
[integrations/docker/ReadMe.md:19-29]()

---

## Running Tests in Docker

### Execution Patterns

SeleniumBase provides scripts to simplify running tests inside the container environment.

| Method | Command | Description |
|--------|---------|-------------|
| **One-Shot** | `docker run seleniumbase ./run_docker_test_in_chrome.sh` | Runs a sample test and exits. [integrations/docker/ReadMe.md:31-34]() |
| **Interactive** | `docker run -i -t seleniumbase` | Enters the bash shell inside the container. [integrations/docker/ReadMe.md:35-38]() |
| **Custom Test** | `docker run -v $(pwd):/tests seleniumbase pytest /tests/my_test.py --headless` | Mounts local tests into the container for execution. |

### Entrypoint and Runner Scripts

1. **`docker-entrypoint.sh`**: The primary entrypoint that initializes the environment and echoes the startup message [integrations/docker/docker-entrypoint.sh:1-4]().
2. **`run_docker_test_in_chrome.sh`**: A helper script that executes `pytest my_first_test.py --browser=chrome --headless` from the `/SeleniumBase/examples/` directory [integrations/docker/run_docker_test_in_chrome.sh:1-6]().

**Sources**: [integrations/docker/docker-entrypoint.sh:1-4](), [integrations/docker/run_docker_test_in_chrome.sh:1-6]()

---

## UC Mode and Xvfb Configuration

UC Mode (Undetectable Chrome) often requires a display to bypass advanced bot detection. In Docker, this is handled by **Xvfb** (X Virtual Framebuffer).

### Virtual Display Setup
The Dockerfile configures a default virtual display:
- **Display ID**: `:99` [Dockerfile:155-155]()
- **Resolution**: `1920x1080x16` [Dockerfile:156-156]()

### Using UC Mode in Docker
When running UC Mode tests on a Linux server (Docker), the `SB` context manager is preferred because it handles the virtual display automatically, allowing `PyAutoGUI` to perform stealthy clicks.

```python
from seleniumbase import SB

with SB(uc=True, test=True) as sb:
    url = "https://gitlab.com/users/sign_in"
    sb.goto(url)
    sb.solve_captcha()
```

**Sources**: [help_docs/uc_mode.md:53-60](), [help_docs/uc_mode.md:113-126](), [Dockerfile:155-156]()

---

## Image Maintenance and Cleanup

Docker images for browser automation can become quite large due to cached layers and browser binaries.

### Recommended Cleanup Commands
```bash
# Remove unused containers and images
docker system prune

# Force remove all SeleniumBase containers
docker rm -f $(docker ps -a -q)

# Force remove all images
docker rmi -f $(docker images -q)
```
**Sources**: [integrations/docker/ReadMe.md:47-63]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



This page introduces the core Python API layer of SeleniumBase: the `BaseCase` class and the supporting fixture modules that provide element interaction, JavaScript utilities, configuration, and deferred assertions. Together these form the primary surface that test authors write against.

For browser launching and driver lifecycle, see [Browser Control and Automation](#4). For pytest/nose plugin integration, see [Test Execution and Framework Integration](#5). For a full API method reference, see [API Reference](#9).

---

## Module Architecture

The core framework lives primarily in `seleniumbase/fixtures/` and is anchored by `base_case.py`. `BaseCase` delegates low-level element operations to `page_actions`, JavaScript operations to `js_utils`, and reads runtime configuration from `settings` and `constants`.

**Module Dependency Graph**

```mermaid
graph TD
    BaseCase["BaseCase\n(fixtures/base_case.py)"] --> page_actions["page_actions\n(fixtures/page_actions.py)"]
    BaseCase["BaseCase\n(fixtures/base_case.py)"] --> js_utils["js_utils\n(fixtures/js_utils.py)"]
    BaseCase["BaseCase\n(fixtures/base_case.py)"] --> constants["constants\n(fixtures/constants.py)"]
    BaseCase["BaseCase\n(fixtures/base_case.py)"] --> settings["settings\n(config/settings.py)"]
    BaseCase["BaseCase\n(fixtures/base_case.py)"] --> shared_utils["shared_utils\n(fixtures/shared_utils.py)"]
    BaseCase["BaseCase\n(fixtures/base_case.py)"] --> browser_launcher["browser_launcher\n(core/browser_launcher.py)"]
    page_actions["page_actions\n(fixtures/page_actions.py)"] --> settings["settings\n(config/settings.py)"]
    page_actions["page_actions\n(fixtures/page_actions.py)"] --> constants["constants\n(fixtures/constants.py)"]
    page_actions["page_actions\n(fixtures/page_actions.py)"] --> shared_utils["shared_utils\n(fixtures/shared_utils.py)"]
    js_utils["js_utils\n(fixtures/js_utils.py)"] --> settings["settings\n(config/settings.py)"]
    js_utils["js_utils\n(fixtures/js_utils.py)"] --> constants["constants\n(fixtures/constants.py)"]
    js_utils["js_utils\n(fixtures/js_utils.py)"] --> shared_utils["shared_utils\n(fixtures/shared_utils.py)"]
```

Sources: [seleniumbase/fixtures/base_case.py:65-90](), [seleniumbase/fixtures/page_actions.py:20-38](), [seleniumbase/fixtures/js_utils.py:1-14]()

---

## Core Modules at a Glance

| Module | Path | Primary Role |
|---|---|---|
| `base_case` | `seleniumbase/fixtures/base_case.py` | Defines `BaseCase`, the main test class and public API |
| `page_actions` | `seleniumbase/fixtures/page_actions.py` | Element presence/visibility checks, waits, hover, click |
| `js_utils` | `seleniumbase/fixtures/js_utils.py` | JavaScript execution, jQuery, element highlighting, asset injection |
| `shared_utils` | `seleniumbase/fixtures/shared_utils.py` | Platform detection, time-limit enforcement, MFA, file permissions |
| `constants` | `seleniumbase/fixtures/constants.py` | CDN URLs, timeout names, and other shared constants |
| `settings` | `seleniumbase/config/settings.py` | User-adjustable timeouts, page load strategy, demo mode flags |

Sources: [seleniumbase/fixtures/base_case.py:65-90](), [seleniumbase/fixtures/page_actions.py:1-19](), [seleniumbase/fixtures/js_utils.py:1-14]()

---

## BaseCase Class

`BaseCase` in [seleniumbase/fixtures/base_case.py:106-107]() is the primary test class that inherits from `unittest.TestCase` and integrates seamlessly with pytest and pynose. It initializes configuration state, manages WebDriver lifecycles via `setUp` and `tearDown`, and provides the `main()` classmethod for executing test scripts directly.

For deep technical details on lifecycle methods, variables, and test class structure, see [BaseCase Class](#3.1).

**Class Inheritance**

```mermaid
classDiagram
    class unittest_TestCase {
        +assertEqual()
        +assertTrue()
        +fail()
        +skip()
    }
    class BaseCase {
        +driver
        +browser
        +headless
        +demo_mode
        +slow_mode
        +open(url)
        +click(selector)
        +type(selector, text)
        +assert_element(selector)
        +setUp()
        +tearDown()
        +main(name, file)
    }
    unittest_TestCase <|-- BaseCase
```

Sources: [seleniumbase/fixtures/base_case.py:106-191]()

---

## Page Actions and Element Interaction

The `page_actions.py` module supplies lower-level WebDriver utilities used by `BaseCase` for locating elements, performing visibility checks, waiting, hovering, clicking, and managing alerts [seleniumbase/fixtures/page_actions.py:1-40](). It incorporates robust fallback and synchronization mechanisms to prevent flaky test failures caused by slow-rendering DOM elements.

For detailed documentation on explicit waits, element interactions, and helper functions, see [Page Actions and Element Interaction](#3.2).

**`BaseCase.click()` Call Flow**

```mermaid
sequenceDiagram
    participant Test as "Test Method"
    participant BC as "BaseCase.click()\nbase_case.py"
    participant PA as "page_actions.wait_for_element_visible()\npage_actions.py"
    participant JS as "js_utils\njs_utils.py"
    participant WD as "WebDriver\n(selenium)"

    Test->>BC: "self.click(selector)"
    BC->>PA: "wait_for_element_visible(driver, selector, by, timeout)"
    PA->>WD: "driver.find_element(by, value)"
    WD-->>PA: "WebElement"
    PA-->>BC: "element"
    BC->>BC: "__element_click(element)"
    BC->>JS: "wait_for_ready_state_complete(driver)"
    JS->>WD: "execute_script('return document.readyState;')"
    WD-->>JS: "'complete'"
    JS-->>BC: "True"
    BC-->>Test: "(returns)"
```

Sources: [seleniumbase/fixtures/base_case.py:401-673](), [seleniumbase/fixtures/page_actions.py:454-533](), [seleniumbase/fixtures/js_utils.py:23-55]()

---

## JavaScript Utilities

`js_utils.py` handles JavaScript execution, document ready state synchronization, jQuery injection, and element highlighting [seleniumbase/fixtures/js_utils.py:1-175](). These utilities ensure that test scripts interact with fully loaded DOM environments and provide visual cues during demonstration runs.

For detailed descriptions of script execution, Angular synchronization, and asset loading helpers, see [JavaScript Utilities](#3.3).

Sources: [seleniumbase/fixtures/js_utils.py:1-950]()

---

## Configuration System

The configuration layer relies on `settings.py` for user-tunable defaults (such as default timeouts, page load strategies, and demo mode flags) and `constants.py` for internal system constants, environment definitions, and CDN URLs.

For full details on configuration files and overrides, see [Configuration System](#3.4).

Sources: [seleniumbase/fixtures/base_case.py:76-82](), [seleniumbase/fixtures/shared_utils.py:9-11]()

---

## Deferred Assertions

SeleniumBase includes a soft/deferred assertion framework that records verification failures without immediately halting test execution [seleniumbase/fixtures/base_case.py:160-161](). Test authors can collect multiple assertion errors and flush them at the end of a test run using `self.process_deferred_asserts()`.

For instructions on using soft assertions and flushing failures, see [Deferred Assertions](#3.5).

Sources: [seleniumbase/fixtures/base_case.py:156-161]()

---

## Selector Utilities and Common Helpers

The core framework also includes helper modules like `page_utils.py` for selector parsing, XPath-to-CSS conversion [seleniumbase/fixtures/page_utils.py:63-102](), encryption/obfuscation utilities, and shared exceptions in `seleniumbase/common`.

For comprehensive details on selector parsing and common helper utilities, see [Selector Utilities and Common Helpers](#3.6).

Sources: [seleniumbase/fixtures/page_utils.py:1-102]()

---

# Page: BaseCase Class

# BaseCase Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)

</details>



## Purpose and Scope
This page documents the `BaseCase` class in SeleniumBase, defined at [seleniumbase/fixtures/base_case.py:106](). `BaseCase` serves as the primary test interface class for the framework, inheriting from Python's standard `unittest.TestCase` [seleniumbase/fixtures/base_case.py:10-11](). It orchestrates the test lifecycle, manages WebDriver initialization and teardown, provides hundreds of browser automation methods, and integrates directly with test runners such as pytest, nose, and behave.

Sources: [seleniumbase/fixtures/base_case.py:10-13](), [seleniumbase/fixtures/base_case.py:106-111]()

---

## Class Definition and Inheritance

The `BaseCase` class inherits from `unittest.TestCase` [seleniumbase/fixtures/base_case.py:106]() to provide standard assertion APIs and test discovery compatibility while injecting advanced browser automation capabilities.

### Diagram: BaseCase Inheritance and Execution Flow
```mermaid
graph TB
    TestCase["unittest.TestCase"]
    BaseCase["BaseCase\nseleniumbase/fixtures/base_case.py"]
    UserTest["MyTestClass\n(User Test Code)"]

    BaseCase -->|"inherits from"| TestCase
    UserTest -->|"inherits from"| BaseCase

    BaseCase -->|"__init__()"| InitVars["__initialize_variables()\nSets instance attributes"]
    BaseCase -->|"main()"| PytestRunner["subprocess.call() -> pytest"]

    UserTest -->|"def test_*()"| TestMethods["Test methods\nself.open(), self.click(), etc."]
```
Sources: [seleniumbase/fixtures/base_case.py:10-13](), [seleniumbase/fixtures/base_case.py:106-111]()

---

## Initialization Process

### Constructor and Variable Initialization

The `BaseCase.__init__()` method [seleniumbase/fixtures/base_case.py:113-116]() invokes `__initialize_variables()` to establish default configuration states, artifact counters, and session metadata.

### Diagram: Variable Initialization Sequence
```mermaid
sequenceDiagram
    participant Test as User Test Instance
    participant Init as __init__()
    participant InitVars as __initialize_variables()
    participant Attrs as Instance Attributes
    
    Test->>Init: Create test instance
    Init->>InitVars: Call variable initialization
    InitVars->>Attrs: self.driver = None
    InitVars->>Attrs: self.environment = None
    InitVars->>Attrs: self.version_info = tuple
    InitVars->>Attrs: self.__screenshot_count = 0
    InitVars->>Attrs: self._drivers_list = []
    Init-->>Test: Initialized instance
```

**Attributes Initialized by `__initialize_variables()`** [seleniumbase/fixtures/base_case.py:113-189]():

| Attribute | Initial Value | Purpose |
|-----------|--------------|---------|
| `self.driver` | `None` | Active WebDriver instance [seleniumbase/fixtures/base_case.py:118]() |
| `self.environment` | `None` | Test environment name [seleniumbase/fixtures/base_case.py:119]() |
| `self.env` | `None` | Shortened alias for `self.environment` [seleniumbase/fixtures/base_case.py:120]() |
| `self.version_info` | tuple | Version tuple `(major, minor, patch)` [seleniumbase/fixtures/base_case.py:123]() |
| `self._default_driver` | `None` | Primary driver reference [seleniumbase/fixtures/base_case.py:118]() |
| `self._drivers_list` | `[]` | List of active driver instances for multi-driver support |
| `self._language` | `"English"` | Language setting for translated subclasses [seleniumbase/fixtures/base_case.py:171]() |

Sources: [seleniumbase/fixtures/base_case.py:113-189]()

---

## Entry Points and Test Execution

### Direct Python Execution via `BaseCase.main()`

The `BaseCase.main()` classmethod allows test files to be executed directly with Python (`python my_test.py`) rather than requiring the `pytest` command [examples/raw_parameter_script.py:2-8]().

### Diagram: Main Method Dispatch
```mermaid
graph LR
    UserFile["my_test.py<br/>Test file"]
    MainCall["BaseCase.main(__name__, __file__)"]
    CheckName{{"name == '__main__'?"}}
    PytestSubprocess["subprocess.call()<br/>pytest execution"]
    DirectRun["python my_test.py"]
    PytestRun["pytest my_test.py"]
    
    UserFile --> MainCall
    MainCall --> CheckName
    CheckName -->|Yes| PytestSubprocess
    CheckName -->|No| Skip["Skip (called via pytest)"]
    
    DirectRun -.->|triggers| CheckName
    PytestRun -.->|normal flow| Skip
```

This method checks whether the script is invoked as the primary execution target. If so, it dispatches execution to `pytest` via a subprocess [examples/raw_parameter_script.py:21-32]().

Sources: [seleniumbase/fixtures/base_case.py:17-18](), [examples/raw_parameter_script.py:21-32]()

---

## Core Component Integration

`BaseCase` delegates complex tasks across specialized subsystem modules.

### Diagram: Core Module Integration
```mermaid
graph TB
    subgraph "base_case.py"
        BaseCase["class BaseCase(unittest.TestCase)"]
        Open["open()"]
        Click["click()"]
        Type["type()"]
    end
    
    subgraph "page_actions.py"
        IsPresent["is_element_present()"]
        IsVisible["is_element_visible()"]
        IsClickable["is_element_clickable()"]
    end
    
    subgraph "js_utils.py"
        ExecuteScript["execute_script()"]
        WaitReady["wait_for_ready_state_complete()"]
        WaitAngular["wait_for_angularjs()"]
    end
    
    subgraph "browser_launcher.py"
        GetDriver["get_driver()"]
    end
    
    Open -->|"calls"| WaitReady
    Click -->|"calls"| IsVisible
    Type -->|"calls"| IsVisible
    IsVisible -->|"delegates to"| ExecuteScript
    WaitReady -->|"delegates to"| ExecuteScript
```

- **`page_actions.py`**: Handles element visibility, interactability, and waits.
- **`js_utils.py`**: Handles DOM readiness states, JavaScript execution, and injection utilities.
- **`browser_launcher.py`**: Manages browser process startup, capabilities, options, and driver instance configuration.

Sources: [seleniumbase/fixtures/base_case.py:81-93](), [seleniumbase/core/browser_launcher.py:152-163]()

---

## Test Lifecycle and Structure

Test classes extending `BaseCase` rely on standard `setUp()` and `tearDown()` methods for lifecycle management.

### Typical Test Class Structure
```python
from seleniumbase import BaseCase

class MyTestClass(BaseCase):
    def setUp(self):
        super().setUp()
        # Custom setup steps
        
    def test_workflow(self):
        self.open("https://seleniumbase.io/simple/login")
        self.type("#username", "demo_user")
        self.type("#password", "secret_pass")
        self.click('a:contains("Sign in")')
        
    def tearDown(self):
        # Custom teardown steps
        super().tearDown()
```

- **`setUp()`**: Initializes configuration overrides, sets up logging directories, and invokes `browser_launcher.py` to spawn the browser session.
- **`tearDown()`**: Captures failure diagnostics (screenshots, page sources) if an exception occurs, closes browser sessions, and resets state. Always call `super().setUp()` and `super().tearDown()` when overriding.

Sources: [seleniumbase/fixtures/base_case.py:10-36](), [seleniumbase/fixtures/base_case.py:106-111]()

---

## Key Method Summary

`BaseCase` exposes hundreds of convenience methods categorized below:

| Category | Representative Methods |
|----------|------------------------|
| **Navigation** | `open(url)`, `get(url)`, `refresh()`, `go_back()`, `go_forward()` |
| **Interaction** | `click(selector)`, `type(selector, text)`, `hover()`, `drag_and_drop()` |
| **Assertions** | `assert_element(selector)`, `assert_text(text, selector)`, `assert_title(title)` |
| **State Validation** | `is_element_visible(selector)`, `is_text_visible(text)` |
| **JavaScript Execution** | `execute_script(script)`, `js_click(selector)`, `wait_for_ready_state_complete()` |

Sources: [seleniumbase/fixtures/base_case.py:20-31](), [seleniumbase/fixtures/base_case.py:33-36]()

---

# Page: Page Actions and Element Interaction

# Page Actions and Element Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



## Purpose and Scope

The `page_actions` module (`seleniumbase/fixtures/page_actions.py`) provides the foundational layer for robust element location, state validation, and interaction in SeleniumBase. This module implements intelligent waiting mechanisms, polling strategies, and fallback patterns that make Selenium automation more reliable across different browsers and page load conditions.

This page covers the low-level mechanics of element interaction. For information about high-level test methods in `BaseCase`, see [BaseCase Class](3.1). For JavaScript-based interactions, see [JavaScript Utilities](3.3). For configuration of timeouts and waits, see [Configuration System](3.4).

Sources: `[seleniumbase/fixtures/page_actions.py:1-39]()`

---

## Architecture and Component Relationships

The `page_actions` module operates as the intermediate layer between high-level test methods, driver extensions (`sb_driver.py`), and the underlying WebDriver API.

Title: "PageActionCodeArchitecture"
```mermaid
graph TB
    BaseCase["BaseCase (base_case.py)"]
    DriverMethods["DriverMethods (sb_driver.py)"]
    PageActions["page_actions (page_actions.py)"]
    JSUtils["js_utils (js_utils.py)"]
    Driver["WebDriver / CDP Driver"]
    Browser["Browser"]
    
    BaseCase -->|"invokes actions"| DriverMethods
    DriverMethods -->|"delegates to"| PageActions
    BaseCase -->|"executes script"| JSUtils
    PageActions -->|"find_element()"| Driver
    JSUtils -->|"execute_script()"| Driver
    Driver -->|"WebDriver Protocol"| Browser
    PageActions -.->|"CDP swap check"| JSUtils
```

Sources: `[seleniumbase/fixtures/page_actions.py:1-39]()`, `[seleniumbase/core/sb_driver.py:12-48]()`

---

## Element Location Strategies

### Selector Types

SeleniumBase supports all standard Selenium selector strategies, with CSS selectors serving as the default value (`seleniumbase/fixtures/page_actions.py:7-18`).

| Selector Type | Example | Usage in Code |
|--------------|---------|---------------|
| CSS Selector | `"input.username"` | `by="css selector"` (default) |
| XPath | `"//input[@name='user']"` | `by="xpath"` or starts with `/` |
| ID | `"submit-button"` | `by="id"` |
| Name | `"email"` | `by="name"` |
| Link Text | `"Click Here"` | `by="link text"` |
| Partial Link Text | `"Click"` | `by="partial link text"` |
| Class Name | `"btn-primary"` | `by="class name"` |
| Tag Name | `"button"` | `by="tag name"` |

**Selector Normalization:** The module automatically handles reversed parameters using `swap_selector_and_by_if_reversed()` from `page_utils` (`seleniumbase/fixtures/page_utils.py:34-37`). This allows flexible calling patterns where selector and `by` parameters can be swapped without raising an exception.

Sources: `[seleniumbase/fixtures/page_actions.py:7-18]`, `[seleniumbase/fixtures/page_utils.py:34-37]`

### Special Selector Handling

#### XPath Auto-Detection
Selectors starting with `/`, `./`, or `(` are automatically identified as XPath locators (`seleniumbase/fixtures/page_utils.py:40-42`).

```python
# These are equivalent:
wait_for_element_visible(driver, "//div[@id='content']")
wait_for_element_visible(driver, "//div[@id='content']", by="xpath")
```

Sources: `[seleniumbase/fixtures/page_utils.py:40-42]`, `[seleniumbase/fixtures/page_utils.py:78-79]`

#### Recalculating Selectors
The `recalculate_selector()` function normalizes input types, validates the `by` parameter, converts custom prefixes (like `link=`, `name=`), and converts CSS `:contains()` expressions into XPath equivalents (`seleniumbase/fixtures/page_utils.py:63-102`).

Sources: `[seleniumbase/fixtures/page_utils.py:63-102]`

---

## Element State Validation

### State Checking Functions

The `page_actions` module defines core predicates to inspect element states without throwing immediate exceptions (`seleniumbase/fixtures/page_actions.py:41-117`).

Title: "ElementStateValidationFlow"
```mermaid
graph TD
    Start["is_element_visible(driver, selector, by)"]
    CheckCDP["__is_cdp_swap_needed(driver)"]
    Find["driver.find_element(by, selector)"]
    Display["element.is_displayed()"]
    Result["Return Boolean"]

    Start --> CheckCDP
    CheckCDP -->|"Yes"| CDPCall["driver.cdp.is_element_visible()"]
    CheckCDP -->|"No"| Find
    Find --> Display
    Display --> Result
    CDPCall --> Result
```

Sources: `[seleniumbase/fixtures/page_actions.py:41-117]`

#### Element Presence
`is_element_present(driver, selector, by="css selector")` returns `True` if the element exists in the DOM, regardless of visibility (`seleniumbase/fixtures/page_actions.py:41-58`).

#### Element Visibility
`is_element_visible(driver, selector, by="css selector")` returns `True` if the element is present and displayed (`seleniumbase/fixtures/page_actions.py:61-78`).

#### Element Clickability and Enablement
- `is_element_clickable(driver, selector, by="css selector")` checks if an element is both displayed and enabled (`seleniumbase/fixtures/page_actions.py:81-98`).
- `is_element_enabled(driver, selector, by="css selector")` checks the enabled status (`seleniumbase/fixtures/page_actions.py:101-117`).

Sources: `[seleniumbase/fixtures/page_actions.py:41-117]`

### Text and Attribute Validation

- `is_text_visible(driver, text, selector="html", by="css selector")` verifies substring presence within an element's text or input value (`seleniumbase/fixtures/page_actions.py:119-145`).
- `is_exact_text_visible(driver, text, selector, by="css selector")` performs an exact match with whitespace trimming (`seleniumbase/fixtures/page_actions.py:148-178`).

Sources: `[seleniumbase/fixtures/page_actions.py:119-178]`

---

## Waiting Mechanisms

### DOM Ready State Synchronization

The `js_utils` module provides `wait_for_ready_state_complete()` to ensure the document ready state becomes `"complete"` before proceeding with actions (`seleniumbase/fixtures/js_utils.py:23-55`).

```python
def wait_for_ready_state_complete(driver, timeout=settings.LARGE_TIMEOUT):
    # Polls document.readyState until complete or timeout exceeded
```

Sources: `[seleniumbase/fixtures/js_utils.py:23-55]`

---

## Element Interaction Functions and Dropdowns

Driver extensions in `sb_driver.py` wrap interaction utilities, such as dropdown option selection (`seleniumbase/core/sb_driver.py:44-143`).

- `select_option_by_text(selector, option)` uses Selenium's `Select` support class to choose dropdown values by visible text (`seleniumbase/core/sb_driver.py:88-106`).
- `select_option_by_index(selector, option)` selects by index (`seleniumbase/core/sb_driver.py:107-125`).
- `select_option_by_value(selector, option)` selects by option value attribute (`seleniumbase/core/sb_driver.py:126-143`).

Sources: `[seleniumbase/core/sb_driver.py:44-143]`

---

## CDP Mode Integration

When using Chrome DevTools Protocol (CDP) mode or Undetectable Chrome (UC) mode, `page_actions` and `shared_utils` check whether a WebDriver-to-CDP swap is required (`seleniumbase/fixtures/shared_utils.py:158-171`).

- `is_cdp_swap_needed(driver)` detects if the WebDriver instance is disconnected while CDP mode is active, automatically falling back to CDP protocol executions (`seleniumbase/fixtures/shared_utils.py:158-171`).
- `_reconnect_if_disconnected(driver)` ensures active connection states prior to executing standard WebDriver command sequences (`seleniumbase/fixtures/shared_utils.py:148-156`).

Sources: `[seleniumbase/fixtures/shared_utils.py:148-171]`

---

## Exception Handling

The framework defines custom exception classes in `seleniumbase/common/exceptions.py` to handle timeout, state, and element interaction failures (`seleniumbase/common/exceptions.py:1-63`).

| Exception Class | Description |
|-----------------|-------------|
| `TimeoutException` | Raised when a wait or runtime limit is exceeded (`seleniumbase/common/exceptions.py:57-58`) |
| `NoSuchElementException` | Thrown when an element cannot be located (`seleniumbase/common/exceptions.py:99-100`) |
| `ElementNotVisibleException` | Thrown when an element exists in the DOM but is hidden (`seleniumbase/common/exceptions.py:116-117`) |
| `NoSuchOptionException` | Raised when a select dropdown lacks a given option (`seleniumbase/common/exceptions.py:25-26`) |
| `LinkTextNotFoundException` | Raised when expected link text is absent (`seleniumbase/common/exceptions.py:17-18`) |

Sources: `[seleniumbase/common/exceptions.py:1-63]`

---

# Page: JavaScript Utilities

# JavaScript Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [sbase/steps.py](sbase/steps.py)
- [seleniumbase/behave/behave_helper.py](seleniumbase/behave/behave_helper.py)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/recorder_helper.py](seleniumbase/core/recorder_helper.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/extensions/recorder.zip](seleniumbase/extensions/recorder.zip)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/js_code/active_css_js.py](seleniumbase/js_code/active_css_js.py)
- [seleniumbase/js_code/recorder_js.py](seleniumbase/js_code/recorder_js.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



## Purpose and Scope

This page documents `seleniumbase/fixtures/js_utils.py`, the module that provides low-level JavaScript execution utilities used throughout the SeleniumBase framework. It covers script execution wrappers, page readiness synchronization, jQuery management, element highlighting, DOM injection helpers, and on-page messaging.

This module is an internal support layer — it is not directly called by test authors in most cases. Its functions are invoked by `BaseCase` methods in [seleniumbase/fixtures/base_case.py](), by `DriverMethods` in [seleniumbase/core/sb_driver.py](), and by `page_actions` in [seleniumbase/fixtures/page_actions.py](). For the BaseCase API that exposes these capabilities to test code, see [9.7](). For page-level element waiting utilities, see [3.2]().

Sources: [seleniumbase/fixtures/js_utils.py:1-15](), [seleniumbase/fixtures/base_case.py:1-50]()

---

## Module Overview

`js_utils.py` is a flat collection of module-level functions. All functions take `driver` as their first parameter. There are no classes defined in this module. [seleniumbase/fixtures/js_utils.py:1-15]()

The functions fall into these logical groups:

| Group | Functions |
|---|---|
| Script Execution | `execute_script`, `execute_async_script`, `safe_execute_script`, `call_me_later` |
| Page Readiness | `wait_for_ready_state_complete`, `wait_for_angularjs`, `wait_for_jquery_active` |
| jQuery Management | `is_jquery_activated`, `activate_jquery`, `raise_unable_to_load_jquery_exception` |
| Element Highlighting | `highlight`, `highlight_with_js`, `highlight_element_with_js`, `highlight_with_jquery`, `highlight_with_js_2` |
| DOM Injection | `add_css_link`, `add_js_link`, `add_css_style`, `add_js_code_from_link`, `add_js_code`, `add_meta_tag` |
| Selector Utilities | `convert_to_css_selector`, `escape_quotes_if_needed`, `optimize_selector`, `remove_extra_slashes`, `wait_for_css_query_selector`, `swap_selector_and_by_if_reversed`, `is_valid_by`, `is_in_frame` |
| Library Activation | `activate_jquery_confirm`, `activate_html_inspector`, `activate_messenger` |
| Messaging | `post_message`, `post_messenger_success_message`, `post_messenger_error_message`, `set_messenger_theme` |
| Browser Info | `get_active_element_css`, `get_locale_code`, `get_screen_rect`, `get_origin`, `get_user_agent`, `get_cookie_string` |
| Console Logs | `clear_out_console_logs`, `start_recording_console_logs`, `get_recorded_console_logs` |

Sources: [seleniumbase/fixtures/js_utils.py:1-1020]()

---

## Relationship to Other Modules

This diagram bridges natural language framework concepts to code entities within `js_utils.py`, `base_case.py`, `sb_driver.py`, and supporting configuration files.

Title: "Framework Call Flow to js_utils.py"

```mermaid
flowchart TD
    BaseCaseClass["BaseCase (base_case.py)"] -->|"imports and calls"| JsUtilsModule["js_utils.py"]
    DriverMethodsClass["DriverMethods (sb_driver.py)"] -->|"imports and calls"| JsUtilsModule
    PageActionsModule["page_actions.py"] -->|"imports shared_utils"| SharedUtilsModule["shared_utils.py"]
    JsUtilsModule -->|"execute_script()"| WebDriverInstance["WebDriver (Selenium)"]
    JsUtilsModule -->|"is_cdp_swap_needed()"| SharedUtilsModule
    JsUtilsModule -->|"constants"| ConstantsModule["constants.py"]
    JsUtilsModule -->|"settings"| SettingsModule["settings.py"]
```

Sources: [seleniumbase/fixtures/js_utils.py:1-14](), [seleniumbase/fixtures/base_case.py:84](), [seleniumbase/fixtures/page_actions.py:36-38]()

---

## Script Execution

### `execute_script`
The primary wrapper for synchronous JS execution. It checks whether CDP swap mode is active using `shared_utils.is_cdp_swap_needed(driver)`. If so, it routes the call to `driver.cdp.evaluate(script)` instead of `driver.execute_script(...)`. [seleniumbase/fixtures/js_utils.py:17-20]()

### `execute_async_script`
Sets the script timeout via `driver.set_script_timeout(timeout)`, then calls `driver.execute_async_script(script)`. Used by `wait_for_angularjs` to run the AngularJS testability wrapper. [seleniumbase/fixtures/js_utils.py:58-69]()

### `safe_execute_script`
Executes a script that may contain jQuery. If the script raises an exception (typically `jQuery is not defined`), it calls `activate_jquery(driver)` first, then retries. [seleniumbase/fixtures/js_utils.py:292-313]()

### `call_me_later`
Schedules a JS snippet to run after `ms` milliseconds using `window.setTimeout`. [seleniumbase/fixtures/js_utils.py:397-400]()

Sources: [seleniumbase/fixtures/js_utils.py:17-400]()

---

## Page Readiness Synchronization

### `wait_for_ready_state_complete`
Polls `document.readyState` every 100ms until it returns `"complete"`, or until `timeout` (from `settings.LARGE_TIMEOUT`) is exceeded. [seleniumbase/fixtures/js_utils.py:23-55]()

- Returns early if `settings.SKIP_JS_WAITS` is set. [seleniumbase/fixtures/js_utils.py:34-35]()
- Returns early if the driver has a `_swap_driver` attribute. [seleniumbase/fixtures/js_utils.py:32-33]()
- Checks the test time limit on each iteration via `shared_utils.check_if_time_limit_exceeded()`. [seleniumbase/fixtures/js_utils.py:39-40]()

### `wait_for_angularjs`
Runs an AngularJS testability wrapper script asynchronously to detect when AngularJS has settled. The script targets `[data-ng-app]`, `[ng-app]`, or `.ng-scope`. Controlled by `settings.WAIT_FOR_ANGULARJS`. [seleniumbase/fixtures/js_utils.py:71-110]()

Title: "Readiness Check Decision Flow"

```mermaid
flowchart TD
    Start["wait_for_ready_state_complete()"] --> CheckSkip{"SKIP_JS_WAITS?"}
    CheckSkip -- "Yes" --> ReturnEarly["return immediately"]
    CheckSkip -- "No" --> CheckSwap{"_swap_driver present?"}
    CheckSwap -- "Yes" --> ReturnEarly
    CheckSwap -- "No" --> PollState["Poll document.readyState every 100ms"]
    PollState --> CheckComplete{"readyState == complete?"}
    CheckComplete -- "Yes" --> ReturnTrue["return True"]
    CheckComplete -- "No" --> CheckTimeout{"timeout exceeded?"}
    CheckTimeout -- "Yes" --> ReturnFalse["return False (interactive)"]
    CheckTimeout -- "No" --> PollState
```

Sources: [seleniumbase/fixtures/js_utils.py:23-110]()

---

## jQuery Management

### Detection and Activation

| Function | Description |
|---|---|
| `is_jquery_activated(driver)` | Executes `jQuery('html');` — returns `True` if it succeeds. [seleniumbase/fixtures/js_utils.py:151-156]() |
| `wait_for_jquery_active(driver, timeout)` | Polls `jQuery('html');` until it succeeds. [seleniumbase/fixtures/js_utils.py:159-173]() |
| `activate_jquery(driver)` | Loads jQuery CDN link via `add_js_link`, then polls for activation. [seleniumbase/fixtures/js_utils.py:198-232]() |
| `raise_unable_to_load_jquery_exception(driver)` | Inspects browser logs for CSP violations and raises an informative error. [seleniumbase/fixtures/js_utils.py:175-196]() |

`activate_jquery` uses `constants.JQuery.MIN_JS` as the CDN URL and retries up to 36 times at 100ms intervals. [seleniumbase/fixtures/js_utils.py:198-232]()

Title: "jQuery Lifecycle Flow"

```mermaid
flowchart LR
    Activate["activate_jquery(driver)"] --> CheckActive{"is_jquery_activated()?"}
    CheckActive -- "Yes" --> Finish["return"]
    CheckActive -- "No" --> AddLink["add_js_link(driver, JQuery.MIN_JS)"]
    AddLink --> PollLoop["Poll jQuery html up to 36 times"]
    PollLoop --> CheckSuccess{"activated?"}
    CheckSuccess -- "Yes" --> Finish
    CheckSuccess -- "No, exhausted" --> RaiseEx["raise_unable_to_load_jquery_exception"]
```

Sources: [seleniumbase/fixtures/js_utils.py:151-232]()

---

## Element Highlighting

The highlighting system animates a CSS `box-shadow` on elements, cycling through multiple colors. It is used by Demo Mode and the `highlight()` family of BaseCase methods. [seleniumbase/fixtures/js_utils.py:403-594]()

Three implementations handle different contexts:

| Function | Mechanism | Selector Type |
|---|---|---|
| `highlight_with_js` | `document.querySelector(selector)` | CSS selector string |
| `highlight_element_with_js` | `arguments[0]` (WebElement reference) | WebElement |
| `highlight_with_jquery` | `jQuery(selector).css(...)` | CSS selector string |

All variants cycle through colors including red, purple, blue, green, and olive with a small sleep delay between each color mutation. [seleniumbase/fixtures/js_utils.py:433-465]()

Sources: [seleniumbase/fixtures/js_utils.py:403-594]()

---

## DOM Injection

These functions inject external resources or inline code into the live DOM.

```
add_css_link(driver, css_link)
add_js_link(driver, js_link)
add_css_style(driver, css_style)
add_js_code(driver, js_code)
add_js_code_from_link(driver, js_link)
add_meta_tag(driver, http_equiv, content)
```

- `add_css_link`: Creates a `<link rel="stylesheet">` element and appends it to `<head>`. [seleniumbase/fixtures/js_utils.py:675-689]()
- `add_js_link`: Creates a `<script src="...">` element and appends it to `<body>`. [seleniumbase/fixtures/js_utils.py:692-706]()
- `add_js_code_from_link`: Fetches the content of a URL using `requests.get`, then injects it inline via `add_js_code`. [seleniumbase/fixtures/js_utils.py:730-745]()

Title: "DOM Injection Mapping"

```mermaid
flowchart LR
    CssLink["add_css_link()"] -->|"appendChild"| Head["document.head"]
    CssStyle["add_css_style()"] -->|"appendChild"| Head
    MetaTag["add_meta_tag()"] -->|"appendChild"| Head
    JsLink["add_js_link()"] -->|"appendChild"| Body["document.body"]
    JsCode["add_js_code()"] -->|"appendChild"| Body
    JsFromLink["add_js_code_from_link()"] -->|"requests.get & add_js_code"| Body
```

Sources: [seleniumbase/fixtures/js_utils.py:675-769]()

---

## Selector Utilities

### Quote Escaping
`escape_quotes_if_needed(string)` handles string escaping across Python versions for JS snippet interpolation. [seleniumbase/fixtures/js_utils.py:243-263]()

### Selector Normalization
- `convert_to_css_selector(selector, by)`: Converts any `By.*` selector to a CSS selector string. [seleniumbase/fixtures/js_utils.py:112-141]()
- `wait_for_css_query_selector(driver, selector, timeout)`: Polls `document.querySelector(selector)` every 100ms until a non-null result is returned. [seleniumbase/fixtures/js_utils.py:357-381]()

### Frame Detection
`is_in_frame(driver)` checks if `window.frameElement` is truthy or if the driver's current URL differs from the browser's `window.location.href`. [seleniumbase/fixtures/js_utils.py:266-289]()

Sources: [seleniumbase/fixtures/js_utils.py:108-381]()

---

## Third-Party Library Activation

`js_utils.py` manages on-demand loading of third-party libraries:

- **jQuery Confirm**: `activate_jquery_confirm(driver)` [seleniumbase/fixtures/js_utils.py:780-802]()
- **HTML Inspector**: `activate_html_inspector(driver)` [seleniumbase/fixtures/js_utils.py:805-830]()
- **Messenger**: `activate_messenger(driver)` [seleniumbase/fixtures/js_utils.py:833-892]()

Title: "Third-Party Library Dependencies"

```mermaid
flowchart TD
    JQueryCDN["constants.JQuery.MIN_JS"] --> JQConfirm["activate_jquery_confirm()"]
    JQueryCDN --> Messenger["activate_messenger()"]
    JQueryCDN --> HtmlInspector["activate_html_inspector()"]
    JQConfirm --> JQC_Files["constants.JqueryConfirm.*"]
    Messenger --> MSG_Files["constants.Messenger.*"]
    Messenger --> Underscore["constants.Underscore.MIN_JS"]
    HtmlInspector --> HI_Files["constants.HtmlInspector.MIN_JS"]
```

Sources: [seleniumbase/fixtures/js_utils.py:772-892]()

---

## On-Page Messaging

Messenger provides in-browser toast notifications used by Demo Mode and framework alerts. [seleniumbase/fixtures/js_utils.py:895-1020]()

| Function | Description |
|---|---|
| `post_message` | Posts a Messenger notification with given style (`"info"`, `"success"`, `"error"`). [seleniumbase/fixtures/js_utils.py:895-927]() |
| `set_messenger_theme` | Sets Messenger display options like location and theme. [seleniumbase/fixtures/js_utils.py:982-1020]() |

Sources: [seleniumbase/fixtures/js_utils.py:895-1020]()

---

## Usage in BaseCase

`BaseCase` uses `js_utils` functions directly for internal operations:

| BaseCase call site | js_utils function |
|---|---|
| `wait_for_ready_state_complete()` | `js_utils.wait_for_ready_state_complete`. [seleniumbase/fixtures/base_case.py:1072]() |
| `activate_jquery()` | `js_utils.activate_jquery`. [seleniumbase/fixtures/base_case.py:2762]() |
| `highlight()` | `js_utils.highlight_with_js`. [seleniumbase/fixtures/base_case.py:2714]() |
| `add_js_link()` | `js_utils.add_js_link`. [seleniumbase/fixtures/base_case.py:2842]() |

Sources: [seleniumbase/fixtures/base_case.py:84](), [seleniumbase/fixtures/base_case.py:1072-2842]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom_settings.py](examples/custom_settings.py)
- [examples/dialog_boxes/dialog_box_tour.py](examples/dialog_boxes/dialog_box_tour.py)
- [examples/master_qa/basic_masterqa_test_0.py](examples/master_qa/basic_masterqa_test_0.py)
- [examples/master_qa/masterqa_test_1.py](examples/master_qa/masterqa_test_1.py)
- [examples/tour_examples/ReadMe.md](examples/tour_examples/ReadMe.md)
- [examples/tour_examples/bootstrap_google_tour.py](examples/tour_examples/bootstrap_google_tour.py)
- [examples/tour_examples/bootstrap_xkcd_tour.py](examples/tour_examples/bootstrap_xkcd_tour.py)
- [examples/tour_examples/driverjs_maps_tour.py](examples/tour_examples/driverjs_maps_tour.py)
- [examples/tour_examples/google_tour.py](examples/tour_examples/google_tour.py)
- [examples/tour_examples/hopscotch_google_tour.py](examples/tour_examples/hopscotch_google_tour.py)
- [examples/tour_examples/introjs_google_tour.py](examples/tour_examples/introjs_google_tour.py)
- [examples/tour_examples/maps_introjs_tour.py](examples/tour_examples/maps_introjs_tour.py)
- [examples/tour_examples/shepherd_google_tour.py](examples/tour_examples/shepherd_google_tour.py)
- [examples/tour_examples/xkcd_tour.py](examples/tour_examples/xkcd_tour.py)
- [seleniumbase/config/ad_block_list.py](seleniumbase/config/ad_block_list.py)
- [seleniumbase/config/proxy_list.py](seleniumbase/config/proxy_list.py)
- [seleniumbase/config/settings.py](seleniumbase/config/settings.py)
- [seleniumbase/core/settings_parser.py](seleniumbase/core/settings_parser.py)

</details>



This document describes SeleniumBase's configuration system, which manages default settings, user customizations, and runtime behavior through a hierarchical configuration architecture. The system provides centralized control over timeouts, page load strategies, demo mode parameters, proxy lists, ad blocking lists, and external service credentials.

---

## Overview and Architecture

The configuration system implements a hierarchy where settings cascade from defaults to user-defined overrides to command-line arguments. The system is designed to provide sensible defaults while enabling extensive customization without code changes.

### Configuration Hierarchy Flow

```mermaid
graph TB
    subgraph "Tier 1: Default Settings"
        SETTINGS["settings.py<br/>Default Configuration Values"]
    end
    
    subgraph "Tier 2: User Overrides"
        CUSTOM["custom_settings.py<br/>User-Defined Overrides"]
        SETTINGS_FILE["--settings-file=PATH<br/>Custom Settings File"]
    end
    
    subgraph "Tier 3: CLI Arguments"
        CLI_ARGS["Command-Line Arguments<br/>--timeout, --headless, etc."]
        PLUGIN_OPTS["Plugin Options Parser<br/>base_plugin.py / pytest_plugin.py"]
    end
    
    subgraph "Tier 4: Runtime Updates"
        PARSER["settings_parser.py<br/>set_settings() function"]
        SB_CONFIG["seleniumbase.config<br/>Runtime State"]
    end
    
    subgraph "Consumers"
        BASECASE["BaseCase Methods"]
        HELPERS["Helper Modules<br/>log_helper, report_helper, etc."]
        DRIVERS["Browser Launcher"]
    end
    
    SETTINGS --> CUSTOM
    CUSTOM --> SETTINGS_FILE
    SETTINGS_FILE --> CLI_ARGS
    CLI_ARGS --> PLUGIN_OPTS
    PLUGIN_OPTS --> PARSER
    PARSER --> SB_CONFIG
    
    SB_CONFIG --> BASECASE
    SB_CONFIG --> HELPERS
    SB_CONFIG --> DRIVERS
    
    SETTINGS -.Default Values.-> BASECASE
    SETTINGS -.Default Values.-> HELPERS
    SETTINGS -.Default Values.-> DRIVERS
```

Sources: [seleniumbase/config/settings.py:1-158](), [seleniumbase/core/settings_parser.py:5-160](), [seleniumbase/plugins/base_plugin.py:124-133]()

---

## Core Configuration Files

### settings.py - Default Configuration

The primary configuration file defines default values for all framework settings. This file is located at [seleniumbase/config/settings.py:1-158]() and organizes settings into logical groups:

- **Timeouts:** Defines `MINI_TIMEOUT` (2s), `SMALL_TIMEOUT` (7s), `LARGE_TIMEOUT` (10s), `EXTREME_TIMEOUT` (30s) [seleniumbase/config/settings.py:14-17](), `PAGE_LOAD_TIMEOUT` (120s) [seleniumbase/config/settings.py:24](), and `REMOTE_WEBDRIVER_TIMEOUT` [seleniumbase/config/settings.py:32]().
- **Page Load Strategy:** Configures `PAGE_LOAD_STRATEGY` (`"normal"`, `"eager"`, or `"none"`) [seleniumbase/config/settings.py:37]().
- **Logging & Artifacts:** Controls log archiving (`ARCHIVE_EXISTING_LOGS`), download archiving (`ARCHIVE_EXISTING_DOWNLOADS`), screenshot background inclusion (`SCREENSHOT_WITH_BACKGROUND`), and filenames (`SCREENSHOT_NAME`, `BASIC_INFO_NAME`, `PAGE_SOURCE_NAME`) [seleniumbase/config/settings.py:39-60]().
- **JS Waits & Interaction:** Manages `SWITCH_TO_NEW_TABS_ON_CLICK` [seleniumbase/config/settings.py:75](), `WAIT_FOR_RSC_ON_PAGE_LOADS`, `WAIT_FOR_RSC_ON_CLICKS`, `WAIT_FOR_ANGULARJS`, and `SKIP_JS_WAITS` [seleniumbase/config/settings.py:81-88]().
- **Demo Mode & Visuals:** Controls `DEFAULT_DEMO_MODE_TIMEOUT` (0.5s), `HIGHLIGHTS` (4 loops), `DEFAULT_MESSAGE_DURATION` (2.55s), CSP disabling flags (`DISABLE_CSP_ON_FIREFOX`, `DISABLE_CSP_ON_CHROME`), and window start dimensions [seleniumbase/config/settings.py:90-131]().
- **MasterQA & Credentials:** Houses MasterQA settings, Google Authenticator (`TOTP_KEY`), MySQL database credentials (`DB_HOST`, `DB_PORT`, `DB_USERNAME`, `DB_PASSWORD`, `DB_SCHEMA`), Amazon S3 logging buckets, and string obfuscation encryption keys [seleniumbase/config/settings.py:143-158]().

Sources: [seleniumbase/config/settings.py:1-158]()

### proxy_list.py - Proxy Server Book

The `proxy_list.py` module acts as a proxy server "phone book" where users can define frequently used proxy addresses and alias them (e.g., `"proxy1": None`, `"example1": "65.109.191.98:3080"`) so they can be invoked cleanly via the command line (e.g., `--proxy=proxy1`) [seleniumbase/config/proxy_list.py:1-32]().

Sources: [seleniumbase/config/proxy_list.py:1-32]()

### ad_block_list.py - Ad Blocking Selectors

The `ad_block_list.py` module defines a comprehensive list of CSS selectors (`AD_BLOCK_LIST`) representing ads, tracking scripts, tracking frames, and sponsored containers [seleniumbase/config/ad_block_list.py:19-117](). This list is iterated over when `self.ad_block()` is called inside a test or when `--ad_block` is passed on the command line [seleniumbase/config/ad_block_list.py:1-17]().

Sources: [seleniumbase/config/ad_block_list.py:1-117]()

---

## Configuration Processing

### settings_parser.py - Dynamic Loading

The `settings_parser.py` module is responsible for reading custom settings files (such as `custom_settings.py`) using regular expressions, converting types (handling floats, integers, Booleans, and strings), and injecting them directly into the framework's runtime `settings` module attributes [seleniumbase/core/settings_parser.py:5-160]().

```mermaid
graph TB
    subgraph "Entity: settings_parser.py"
        FILE_CHECK["set_settings(settings_file)<br/>Line: 5"]
        REGEX_MATCH["Regex Matching Patterns<br/>Lines: 19-44"]
        TYPE_CONV["Type Conversion Logic<br/>Lines: 46-64"]
        ATTR_UPDATE["settings Attribute Updates<br/>Lines: 66-160"]
    end

    subgraph "System Logic"
        READ["Read file content"]
        MATCH["Match KEY = VALUE"]
        CONVERT["Convert 'True' to True, etc."]
        INJECT["Update settings.MINI_TIMEOUT, etc."]
    end

    READ --> FILE_CHECK
    FILE_CHECK --> MATCH
    MATCH --> REGEX_MATCH
    REGEX_MATCH --> CONVERT
    CONVERT --> TYPE_CONV
    TYPE_CONV --> INJECT
    INJECT --> ATTR_UPDATE
```

Sources: [seleniumbase/core/settings_parser.py:1-160]()

### Custom Overrides via custom_settings.py

Users can override any configuration variable by creating a custom configuration file (e.g., [examples/custom_settings.py:1-124]()) and passing it at runtime using `--settings=custom_settings.py`.

Sources: [examples/custom_settings.py:1-124]()

---

---

# Page: Deferred Assertions

# Deferred Assertions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test_console_logging.py](examples/test_console_logging.py)
- [examples/test_contains_selector.py](examples/test_contains_selector.py)
- [examples/test_cycle_elements.py](examples/test_cycle_elements.py)
- [examples/test_deferred_asserts.py](examples/test_deferred_asserts.py)

</details>



Deferred assertions (also called "soft assertions") are a feature of `BaseCase` that allows a test to continue executing even after an assertion fails. Instead of stopping immediately, failures are collected into a list and reported together when `process_deferred_asserts()` is called. This page covers the full set of deferred assertion methods, the internal state that manages them, and how they differ from standard (immediate) assertions.

For standard assertions that stop a test immediately on failure, see [Assertions and Validations](#9.4). For the `BaseCase` class and its lifecycle, see [BaseCase Class](#3.1).

---

## Concept: Deferred vs. Immediate Assertions

Standard SeleniumBase assertions raise an exception the moment they fail, stopping the test. Deferred assertions catch any failure internally and allow the test to continue, so multiple checks on a single page or flow can all be evaluated in one run.

**Standard assertion (stops on first failure):**
```python
self.assert_element("#submit-button")   # raises immediately if missing
self.assert_text("Welcome", "h1")       # never reached if above fails
```

**Deferred assertion (continues after failures):**
```python
self.deferred_assert_element("#submit-button")   # failure stored, not raised
self.deferred_assert_text("Welcome", "h1")       # still executes
self.process_deferred_asserts()                  # raises combined failure report here
```

Sources: [examples/test_deferred_asserts.py:11-23]()

---

## Internal State

The deferred assertion system uses three private instance variables, initialized in `BaseCase.__initialize_variables()`:

| Variable | Type | Purpose |
|---|---|---|
| `__deferred_assert_count` | `int` | Total number of deferred assertions evaluated |
| `__deferred_assert_failures` | `list` | Collected failure messages from failed assertions |
| `__last_url_of_deferred_assert` | `str` | URL at the time of the most recent deferred assertion |

Sources: [seleniumbase/fixtures/base_case.py:142-157]()

---

## Deferred Assertion Methods

All deferred assertion methods are defined on `BaseCase`. Each method has a `delayed_` prefixed alias for backwards compatibility.

### Method Reference Table

| Primary Method | Alias | What it checks |
|---|---|---|
| `deferred_assert_element(selector, by, timeout, fs)` | `delayed_assert_element` | Element is visible |
| `deferred_assert_element_present(selector, by, timeout, fs)` | `delayed_assert_element_present` | Element is present in DOM (may be hidden) |
| `deferred_assert_text(text, selector, by, timeout, fs)` | `delayed_assert_text` | Text substring is visible in element |
| `deferred_assert_exact_text(text, selector, by, timeout, fs)` | `delayed_assert_exact_text` | Exact text matches element content |
| `deferred_assert_non_empty_text(selector, by, timeout, fs)` | `delayed_assert_non_empty_text` | Element contains any non-empty text |
| `deferred_check_window(name, level, baseline, check_domain, full_diff, fs)` | `delayed_check_window` | Visual baseline comparison |
| `process_deferred_asserts(print_only)` | `process_delayed_asserts` | Flush collected failures (raise or print) |

Sources: [help_docs/method_summary.md:640-669]()

### `fs` Parameter

The `fs=False` parameter is present on all `deferred_assert_*` methods. When `fs=True`, a failure is stored silently without taking a screenshot at the point of failure.

### `process_deferred_asserts(print_only=False)`

- When `print_only=False` (default): raises an `AssertionError` containing all failure messages if any deferred assertions failed.
- When `print_only=True`: prints failure details to stdout without raising an exception.

Sources: [seleniumbase/fixtures/base_case.py:142-157](), [help_docs/method_summary.md:640-669]()

---

## Execution Flow Diagram

Title: Deferred Assertion Lifecycle in a BaseCase Test

```mermaid
sequenceDiagram
    participant T as "Test Method"
    participant BC as "BaseCase"
    participant DF as "__deferred_assert_failures"

    T->>BC: "deferred_assert_element('#btn')"
    BC->>BC: "try assert_element()"
    alt "assertion passes"
        BC->>BC: "__deferred_assert_count += 1"
    else "assertion fails"
        BC->>DF: "append(failure_message)"
        BC->>BC: "__deferred_assert_count += 1"
    end

    T->>BC: "deferred_assert_text('OK', 'h1')"
    BC->>BC: "try assert_text()"
    alt "assertion passes"
        BC->>BC: "__deferred_assert_count += 1"
    else "assertion fails"
        BC->>DF: "append(failure_message)"
        BC->>BC: "__deferred_assert_count += 1"
    end

    T->>BC: "process_deferred_asserts()"
    BC->>DF: "read all failures"
    alt "failures exist"
        BC->>T: "raise AssertionError (combined report)"
    else "no failures"
        BC->>T: "return (test continues)"
    end
```

Sources: [seleniumbase/fixtures/base_case.py:142-157](), [help_docs/method_summary.md:640-669]()

---

## Code Entity Map

Title: Deferred Assertion System — Code Entities

```mermaid
graph TD
    BC["BaseCase\n(base_case.py)"]

    BC --> IV["__initialize_variables()"]
    IV --> DAC["__deferred_assert_count: int"]
    IV --> DAF["__deferred_assert_failures: list"]
    IV --> LU["__last_url_of_deferred_assert: str"]

    BC --> M1["deferred_assert_element()"]
    BC --> M2["deferred_assert_element_present()"]
    BC --> M3["deferred_assert_text()"]
    BC --> M4["deferred_assert_exact_text()"]
    BC --> M5["deferred_assert_non_empty_text()"]
    BC --> M6["deferred_check_window()"]
    BC --> PDA["process_deferred_asserts(print_only)"]

    M1 -->|"on failure: appends to"| DAF
    M2 -->|"on failure: appends to"| DAF
    M3 -->|"on failure: appends to"| DAF
    M4 -->|"on failure: appends to"| DAF
    M5 -->|"on failure: appends to"| DAF
    M6 -->|"on failure: appends to"| DAF

    PDA -->|"reads"| DAF
    PDA -->|"reads"| DAC

    M1 -.->|"alias"| DA1["delayed_assert_element()"]
    M2 -.->|"alias"| DA2["delayed_assert_element_present()"]
    M3 -.->|"alias"| DA3["delayed_assert_text()"]
    M4 -.->|"alias"| DA4["delayed_assert_exact_text()"]
    M5 -.->|"alias"| DA5["delayed_assert_non_empty_text()"]
    M6 -.->|"alias"| DA6["delayed_check_window()"]
    PDA -.->|"alias"| RPDA["process_delayed_asserts()"]
```

Sources: [seleniumbase/fixtures/base_case.py:142-157](), [help_docs/method_summary.md:640-669]()

---

## Relationship to Standard Assertions

Deferred assertion methods internally wrap the same underlying element and text checks used by their immediate counterparts, but catch failures rather than re-raising them.

| Deferred Method | Wraps behavior of |
|---|---|
| `deferred_assert_element` | `assert_element` / `find_element` |
| `deferred_assert_element_present` | `assert_element_present` |
| `deferred_assert_text` | `assert_text` |
| `deferred_assert_exact_text` | `assert_exact_text` |
| `deferred_assert_non_empty_text` | `assert_non_empty_text` |
| `deferred_check_window` | `check_window` |

The underlying element visibility and presence checks are provided by `page_actions.py` functions such as `is_element_visible`, `is_element_present`, `is_text_visible`, and `is_exact_text_visible`.

Sources: [seleniumbase/fixtures/page_actions.py:41-180](), [help_docs/method_summary.md:640-669]()

---

## URL Tracking

Each time a deferred assertion method is called, `__last_url_of_deferred_assert` is updated to the current page URL. This is included in the failure report produced by `process_deferred_asserts()`, so each failure message can indicate which page was being tested when it occurred.

Sources: [seleniumbase/fixtures/base_case.py:142-157]()

---

## Typical Usage Pattern

```python
from seleniumbase import BaseCase

class MyTest(BaseCase):
    def test_page_elements(self):
        self.open("https://example.com/dashboard")

        # Run several checks — none stop the test on failure
        self.deferred_assert_element("nav.main-menu")
        self.deferred_assert_text("Dashboard", "h1")
        self.deferred_assert_element_present("#logout-btn")
        self.deferred_assert_exact_text("Welcome, Admin", ".greeting")

        # Flush all failures at once; test fails here if any check failed
        self.process_deferred_asserts()
```

Calling `process_deferred_asserts()` at the end of a test (or at logical section boundaries) is the intended pattern. If there are no failures, the call is a no-op. An example implementation of this can be found in `examples/test_deferred_asserts.py`.

Sources: [examples/test_deferred_asserts.py:11-23]()

---

## Calling `process_deferred_asserts` Mid-Test

`process_deferred_asserts()` can be called multiple times within a single test — for example, after completing checks on one page before navigating to another. Each call raises (or prints) all accumulated failures up to that point and then clears the internal failure list, allowing new failures to accumulate for the next section.

Sources: [seleniumbase/fixtures/base_case.py:142-157]()

---

## `print_only` Mode

When `process_deferred_asserts(print_only=True)` is used, the failure report is written to stdout without raising an exception. The test then continues and can pass despite recorded deferred assertion failures. This is useful for diagnostic runs where you want a complete list of issues without marking the test as failed.

Sources: [seleniumbase/fixtures/base_case.py:142-157]()

---

## Integration with `deferred_check_window`

`deferred_check_window` defers the visual comparison check described in [Visual Testing and Baseline Comparison](#7.5). It stores visual diff failures in the same `__deferred_assert_failures` list and is flushed by the same `process_deferred_asserts()` call.

Sources: [help_docs/method_summary.md:662-667]()

---

# Page: Selector Utilities and Common Helpers

# Selector Utilities and Common Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/behave_gui.md](help_docs/behave_gui.md)
- [help_docs/case_plans.md](help_docs/case_plans.md)
- [help_docs/commander.md](help_docs/commander.md)
- [help_docs/html_inspector.md](help_docs/html_inspector.md)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/ReadMe.md](seleniumbase/common/ReadMe.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/encryption.py](seleniumbase/common/encryption.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/common/obfuscate.py](seleniumbase/common/obfuscate.py)
- [seleniumbase/common/unobfuscate.py](seleniumbase/common/unobfuscate.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/css_to_xpath.py](seleniumbase/fixtures/css_to_xpath.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/fixtures/xpath_to_css.py](seleniumbase/fixtures/xpath_to_css.py)
- [seleniumbase/plugins/screen_shots.py](seleniumbase/plugins/screen_shots.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



## Purpose and Scope
This section documents the underlying selector parsing logic, bidirectional CSS/XPath converters, encryption and obfuscation utilities, framework decorators, and custom exception classes located across `seleniumbase/common/` and `seleniumbase/fixtures/`. These utilities provide the robust locator translation, runtime measurement, retry handling, and error management relied upon by `BaseCase` and core page actions.

Sources: `[seleniumbase/fixtures/page_utils.py:1-102]()`, `[seleniumbase/common/exceptions.py:1-64]`, `[seleniumbase/common/decorators.py:1-191]()`

---

## Selector Parsing and Recalculation (`page_utils`)
SeleniumBase accepts varied selector formats and shorthand syntaxes (such as `link=...`, `name=...`, or XPath expressions) and normalizes them into explicit `(selector, by)` tuples via `page_utils.recalculate_selector`.

### Key Functions and Parsing Logic
* `recalculate_selector(selector, by, xp_ok=True)`: Validates input types, detects whether a selector is an XPath expression, link text shorthand, partial link text shorthand, or name selector, and converts `:contains()` pseudo-classes to XPath when required `[seleniumbase/fixtures/page_utils.py:63-102]()`.
* `is_xpath_selector(selector)`: Checks if a string starts with `/`, `./`, or `(` `[seleniumbase/fixtures/page_utils.py:40-42]()`.
* `is_link_text_selector(selector)`: Detects shorthands prefixed with `link=`, `link_text=`, or `text=` `[seleniumbase/fixtures/page_utils.py:45-48]()`.
* `is_partial_link_text_selector(selector)`: Detects partial link shorthands like `partial_link=`, `p_text=`, etc. `[seleniumbase/fixtures/page_utils.py:50-55]()`.
* `is_name_selector(selector)`: Detects name locators prefixed with `name=` or `&` `[seleniumbase/fixtures/page_utils.py:58-61]()`.
* `swap_selector_and_by_if_reversed(selector, by)`: Handles reversed arguments where users pass `by` as the first parameter and `selector` as the second `[seleniumbase/fixtures/page_utils.py:34-37]()`.

```mermaid
graph TD
    A["Input selector & by"] --> B["page_utils.recalculate_selector"]
    B --> C{"Check Type & Shorthand"}
    C -->|XPath Start / ./ (| D["Set by = By.XPATH"]
    C -->|link= / text=| E["Extract Link Text & set By.LINK_TEXT"]
    C -->|name= / &| F["Convert to CSS [name='...']"]
    C -->|Contains :contains()| G["css_to_xpath.convert_css_to_xpath"]
    D --> H["Return (selector, by) Tuple"]
    E --> H
    F --> H
    G --> H
```

Sources: `[seleniumbase/fixtures/page_utils.py:27-102]()`

---

## XPath and CSS Converters (`xpath_to_css` & `css_to_xpath`)
SeleniumBase includes internal engines to translate CSS selectors to XPath (`css_to_xpath.py`) and XPath expressions back to CSS selectors (`xpath_to_css.py`) when browser APIs or jQuery requirements demand specific locator representations.

### Converter Implementation Details
* `xpath_to_css.convert_xpath_to_css(xpath)`: Parses node structures, attributes, IDs, classes, and positional indexes (`nth`) using regular expressions (`_validation_re`) to build equivalent CSS selectors `[seleniumbase/fixtures/xpath_to_css.py:10-188]()`.
* Parent Axis Translation (`_convert_parent_axis`): Converts XPath parent axes (e.g., `//h1/parent::article`) into modern CSS4 `:has()` relational pseudo-classes (e.g., `article:has(> h1)`) `[seleniumbase/fixtures/xpath_to_css.py:46-85]()`.
* String Bracket Preservation (`_handle_brackets_in_strings`): Masks brackets inside quoted attribute values (e.g., `id="user[login]"`) during parsing to avoid splitting errors `[seleniumbase/fixtures/xpath_to_css.py:88-107]()`.

```mermaid
graph TD
    A["xpath_to_css.convert_xpath_to_css"] --> B["_handle_brackets_in_strings"]
    B --> C["_convert_parent_axis"]
    C -->|Has Parent Axis| D["Translate to :has() CSS"]
    C -->|Standard Axis| E["_get_raw_css_from_xpath"]
    E --> F["Return CSS Selector String"]
```

Sources: `[seleniumbase/fixtures/xpath_to_css.py:1-188]`, `[seleniumbase/fixtures/page_utils.py:8-9]`

---

## Framework Decorators (`decorators.py`)
`seleniumbase/common/decorators.py` provides decorators and context managers for runtime measurement, test retry logic, and rate-limiting execution.

### Key Decorators and Context Managers
* `print_runtime(description=None, limit=None)`: Measures and logs the execution duration of a method or `with`-block. Optionally raises a `TimeoutException` if the execution exceeds `limit` `[seleniumbase/common/decorators.py:17-78]()`.
* `runtime_limit(limit, description=None)`: Context manager/decorator that asserts execution finishes within `limit` seconds `[seleniumbase/common/decorators.py:80-124]()`.
* `retry_on_exception(tries=6, delay=1, backoff=2, max_delay=32)`: Implements exponential backoff retry logic around unstable flaky functions or assertion blocks `[seleniumbase/common/decorators.py:126-163]()`.
* `rate_limited(max_per_second)`: Thread-safe decorator that queues calls to restrict execution frequency `[seleniumbase/common/decorators.py:166-191]()`.

Sources: `[seleniumbase/common/decorators.py:1-191]()`

---

## Encryption and Obfuscation Helpers
SeleniumBase provides lightweight encryption (`encryption.py`) and text obfuscation (`obfuscate.py`, `unobfuscate.py`) utilities to protect sensitive credentials (such as passwords and API tokens) stored within test code or configuration files.

* `encryption.py`: Implements methods for encrypting and decrypting sensitive strings using key-based cryptographic helpers (accessible via the `sbase encrypt` and `sbase decrypt` CLI commands).
* `obfuscate.py` / `unobfuscate.py`: Provides string masking transformations to obscure plain-text strings in source scripts.

Sources: `[seleniumbase/common/encryption.py:1-1]`

---

## Custom Exception Hierarchy (`exceptions.py`)
SeleniumBase defines custom exception classes in `seleniumbase/common/exceptions.py` to handle framework-specific failure states, alongside simplified wrappers for standard `WebDriverException` types `[seleniumbase/common/exceptions.py:1-117]()`.

### Primary Custom Exceptions
* `LinkTextNotFoundException`: Raised when expected link text is not visible `[seleniumbase/common/exceptions.py:17-18]()`.
* `NoSuchFileException`: Raised when `self.assert_downloaded_file(...)` fails `[seleniumbase/common/exceptions.py:21-22]()`.
* `NoSuchOptionException`: Raised when dropdown selection methods lack the specified option `[seleniumbase/common/exceptions.py:25-26]()`.
* `NotConnectedException`: Raised when internet connectivity is required but unavailable `[seleniumbase/common/exceptions.py:29-30]()`.
* `NotUsingChromeException` / `NotUsingChromiumException`: Raised when browser-specific methods are executed outside Chrome or Chromium `[seleniumbase/common/exceptions.py:33-38]()`.
* `OutOfScopeException`: Raised when `BaseCase` methods are called without initializing `setUp()` `[seleniumbase/common/exceptions.py:41-42]()`.
* `ProxyConnectionException`: Raised on proxy connection failures `[seleniumbase/common/exceptions.py:45-46]()`.
* `TextNotVisibleException`: Raised when expected text is missing from an element `[seleniumbase/common/exceptions.py:49-50]()`.
* `TimeLimitExceededException`: Raised when exceeding the `--time-limit=SECONDS` test constraint `[seleniumbase/common/exceptions.py:53-54]()`.
* `TimeoutException`: Raised when an explicit wait or operation timeout is exceeded `[seleniumbase/common/exceptions.py:57-58]()`.
* `VisualException`: Raised on visual diff baseline comparison failures `[seleniumbase/common/exceptions.py:61-62]()`.

Sources: `[seleniumbase/common/exceptions.py:1-117]()`

---

# Page: Browser Control and Automation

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

# Page: Browser Launcher and Driver Management

# Browser Launcher and Driver Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/core/application_manager.py](seleniumbase/core/application_manager.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/core/proxy_helper.py](seleniumbase/core/proxy_helper.py)
- [seleniumbase/extensions/ReadMe.md](seleniumbase/extensions/ReadMe.md)
- [seleniumbase/extensions/__init__.py](seleniumbase/extensions/__init__.py)
- [seleniumbase/extensions/ad_block.zip](seleniumbase/extensions/ad_block.zip)
- [seleniumbase/extensions/disable_csp.zip](seleniumbase/extensions/disable_csp.zip)
- [seleniumbase/extensions/sbase_ext.zip](seleniumbase/extensions/sbase_ext.zip)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)

</details>



The Browser Launcher and Driver Management system is responsible for creating, configuring, and extending WebDriver instances for browser automation. This system handles browser detection, driver version matching, automatic driver downloads, proxy extension generation, process management, and initialization of special automation modes (UC Mode and CDP Mode).

**Scope**: This page covers the core driver creation, proxy handling, and process management infrastructure in `browser_launcher.py`. For test execution and framework integration, see [Test Execution and Framework Integration](). For CDP Mode API methods, see [Chrome DevTools Protocol Mode (CDP Mode)](). For driver installation commands, see [Driver Management Commands]().

---

## Driver Lifecycle and Launch Architecture

The driver lifecycle consists of several phases: configuration parsing, browser detection, proxy preparation, process launching, and method extension. The `browser_launcher` module orchestrates this entire process.

### Driver Launch Architecture (Code Entity Space)
```mermaid
graph TB
    subgraph "Input_Layer"
        CLI["pytest_plugin.py / sb_manager.SB()"] -->|passes options| BL["browser_launcher.get_driver()"]
    end
    
    subgraph "Helper_Modules"
        BL -->|detects version| DVB["detect_b_ver.get_browser_version_from_os()"]
        BL -->|creates proxy ext| PH["proxy_helper.create_proxy_ext()"]
    end
    
    subgraph "Process_Instantiation"
        DVB -->|version info| CS["ChromeService"]
        PH -->|proxy.zip| CS
        CS -->|spawns process| WebDriver_Instance["webdriver.Chrome()"]
    end
    
    subgraph "Extension_Phase"
        WebDriver_Instance -->|injects methods| ED["browser_launcher.extend_driver()"]
        ED -->|wraps with| DM["sb_driver.DriverMethods"]
    end
```

Sources: [seleniumbase/core/browser_launcher.py:1-200](), [seleniumbase/core/detect_b_ver.py:1-40](), [seleniumbase/core/proxy_helper.py:1-32](), [seleniumbase/core/sb_driver.py:1-30]()

---

## Browser Detection and Version Matching

The system automatically detects installed browsers and matches them with compatible driver versions. The `detect_b_ver` module provides cross-platform browser detection across Linux, macOS, and Windows.

### Detection Methods by Operating System

| Operating System | Detection Method | Primary Function |
|-----------------|------------------|------------------|
| **Linux** | Command execution (`browser --version`) | `get_browser_version_from_os()` [seleniumbase/core/detect_b_ver.py:1-50]() |
| **macOS** | Binary path inspection and plist parsing | `get_browser_version_from_os()` [seleniumbase/core/detect_b_ver.py:51-150]() |
| **Windows** | Registry queries and binary path inspection | `get_browser_version_from_os()` [seleniumbase/core/detect_b_ver.py:151-300]() |

Sources: [seleniumbase/core/detect_b_ver.py:1-400](), [seleniumbase/core/browser_launcher.py:38-45]()

### Browser Binary Detection Flow
```mermaid
graph TB
    [get_driver_Called] --> [OS_CHECK]
    
    subgraph "Linux Detection"
        [OS_CHECK] -- "Linux" --> [LINUX_PATHS]
        [LINUX_PATHS] --> [Search_PATH_Env]
    end
    
    subgraph "macOS Detection"
        [OS_CHECK] -- "macOS" --> [MAC_APP_Bundle]
        [MAC_APP_Bundle] --> [Extract_from_Plist]
    end
    
    subgraph "Windows Detection"
        [OS_CHECK] -- "Windows" --> [WIN_REGISTRY]
        [WIN_REGISTRY] --> [Check_Program_Files]
    end
    
    [Search_PATH_Env] --> [detect_b_ver]
    [Extract_from_Plist] --> [detect_b_ver]
    [Check_Program_Files] --> [detect_b_ver]
    
    [detect_b_ver] --> [Extract_Major_Version]
    [Extract_Major_Version] --> [find_chromedriver_version]
```

Sources: [seleniumbase/core/detect_b_ver.py:10-150](), [seleniumbase/core/browser_launcher.py:355-440]()

---

## Proxy Helper Integration

SeleniumBase supports authenticated proxies and PAC URLs by generating dynamic Chrome extension packages at runtime via `proxy_helper.py`.

### Proxy Pipeline Architecture (Code Entity Space)
```mermaid
graph LR
    PS["proxy_helper.validate_proxy_string()"] -->|parsed proxy| CPE["proxy_helper.create_proxy_ext()"]
    CPE -->|writes background.js| PZIP["proxy_helper.PROXY_ZIP_PATH"]
    PZIP -->|loads extension| CHO["webdriver.ChromeOptions"]
    CHO -->|configures service| CSVC["ChromeService"]
    CSVC -->|launches driver| DRV["webdriver.Chrome"]
```

The `create_proxy_ext()` function constructs a manifest v3 extension containing `background.js` with `chrome.proxy.settings` and `chrome.webRequest.onAuthRequired` listeners when authentication credentials are provided [seleniumbase/core/proxy_helper.py:19-125]().

Sources: [seleniumbase/core/proxy_helper.py:1-183](), [seleniumbase/core/browser_launcher.py:71-74]()

---

## Driver Storage, PATH Management, and Options

SeleniumBase manages driver binaries in dedicated directories and ensures proper PATH precedence and options configuration.

### Driver PATH Precedence
SeleniumBase places its internal `DRIVER_DIR` at the top of `os.environ["PATH"]` during test execution to ensure its managed drivers (`chromedriver`, `geckodriver`, `msedgedriver`, `uc_driver`) take priority over system installations [seleniumbase/core/browser_launcher.py:54-64]().

| Directory Constant | Target Path | Source |
|-------------------|-------------|--------|
| `DRIVER_DIR` | `seleniumbase/drivers/` | [seleniumbase/core/browser_launcher.py:45]() |
| `DRIVER_DIR_CFT` | `seleniumbase/drivers/cft_drivers/` | [seleniumbase/core/browser_launcher.py:46]() |
| `DRIVER_DIR_CHS` | `seleniumbase/drivers/chs_drivers/` | [seleniumbase/core/browser_launcher.py:47]() |

### Applying Browser Options
`browser_launcher.py` configures options across Chrome, Edge, Firefox, and Safari based on pytest options or `SB()` parameters. It applies:
* **Headless Modes**: `headless`, `headless1` (legacy), and `headless2` (modern with extension support) [seleniumbase/plugins/pytest_plugin.py:73-75]()
* **Arguments & Prefixes**: `chromium-arg`, `firefox-arg`, `firefox-pref` [seleniumbase/plugins/pytest_plugin.py:62-64]()
* **User Data Directories**: `user-data-dir` [seleniumbase/plugins/pytest_plugin.py:46]()

Sources: [seleniumbase/core/browser_launcher.py:45-150](), [seleniumbase/plugins/pytest_plugin.py:25-115]()

---

## Driver Extension System

After instantiating a raw WebDriver process, SeleniumBase calls `extend_driver()` to wrap native driver methods with robust, enhanced alternatives.

### Extension Architecture
```mermaid
graph TB
    subgraph "Input Objects"
        [driver] --> [extend_driver_function]
    end
    
    subgraph "Method Preservation"
        [extend_driver_function] --> [default_find_element]
        [extend_driver_function] --> [default_get_cookie]
    end
    
    subgraph "DriverMethods Class"
        [sb_driver_DriverMethods] -- "Injected into" --> [driver]
    end
    
    subgraph "Namespaces"
        [driver] -- "Add" --> [driver_page_namespace]
        [driver] -- "Add" --> [driver_js_namespace]
    end
```

The `extend_driver` function preserves original Selenium methods under `default_` prefixed attributes [seleniumbase/core/browser_launcher.py:156-167]() and injects methods from `sb_driver.DriverMethods` [seleniumbase/core/browser_launcher.py:178-200]().

Sources: [seleniumbase/core/browser_launcher.py:152-250](), [seleniumbase/core/sb_driver.py:1-42]()

---

## Special Driver Modes

### UC Mode (Undetectable Chrome)
UC Mode patches the `chromedriver` binary to evade bot detection by removing automation fingerprints. Activated via `--uc` or `undetectable=True` [seleniumbase/plugins/pytest_plugin.py:110]():
* **Binary Patching**: Managed via the underlying patcher utility.
* **Reconnection**: `uc_open_with_reconnect()` manages reconnecting disconnected sessions to bypass advanced detection checkpoints [seleniumbase/core/browser_launcher.py:635-700]().

### CDP Mode (Chrome DevTools Protocol)
CDP Mode enables direct low-level communication via the Chrome DevTools Protocol:
* **Activation**: Triggered via `sb.activate_cdp_mode()` [seleniumbase/plugins/sb_manager.py:15]().
* **Methods**: Injected into `sb.cdp` via `sb_cdp.CDPMethods` [seleniumbase/core/sb_cdp.py:1-42]().

Sources: [seleniumbase/core/browser_launcher.py:468-928](), [seleniumbase/core/sb_cdp.py:1-50](), [seleniumbase/plugins/sb_manager.py:11-26]()

---

## Error Handling and Logging

When driver initialization fails, `log_helper.py` captures diagnostic data.

### Failure Artifact Collection
* **Browser Version**: Captured using `get_browser_version(driver)` [seleniumbase/core/log_helper.py:90-102]()
* **Driver Version**: Logged via `get_driver_name_and_version()` [seleniumbase/core/log_helper.py:105-121]()
* **Failure Screenshots**: Saved via `log_screenshot()` [seleniumbase/core/log_helper.py:22-52]()

Sources: [seleniumbase/core/log_helper.py:1-200]()

---

# Page: Standard Selenium Mode

# Standard Selenium Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/raw_mfa_login.py](examples/cdp_mode/raw_mfa_login.py)
- [examples/cdp_mode/raw_proxy.py](examples/cdp_mode/raw_proxy.py)
- [examples/edge_test.py](examples/edge_test.py)
- [examples/presenter/multi_uc.py](examples/presenter/multi_uc.py)
- [examples/presenter/uc_presentation.py](examples/presenter/uc_presentation.py)
- [examples/presenter/uc_presentation_3.py](examples/presenter/uc_presentation_3.py)
- [examples/raw_call.py](examples/raw_call.py)
- [examples/raw_main_call.py](examples/raw_main_call.py)
- [examples/raw_multi_drivers.py](examples/raw_multi_drivers.py)
- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [examples/test_repeat_tests.py](examples/test_repeat_tests.py)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)

</details>



This page documents Standard Selenium Mode — the default operational mode in SeleniumBase, where the browser is driven by a standard Selenium WebDriver instance. It covers supported browsers, headless/headed configuration, pytest options, and the driver lifecycle.

For bot-detection evasion using a patched chromedriver, see [Undetectable Chrome Mode (UC Mode)](#4.3). For Chrome DevTools Protocol-based control, see [Chrome DevTools Protocol Mode (CDP Mode)](#4.4). For how `browser_launcher.py` constructs and launches the driver process, see [Browser Launcher and Driver Management](#4.1).

---

## What Standard Selenium Mode Is

Standard Selenium Mode is the default mode in SeleniumBase. It uses the official `selenium.webdriver` API to control the browser through a WebDriver process. No chromedriver patching (UC Mode) and no CDP event loop (CDP Mode) are involved.

It is activated whenever neither `--uc` nor `activate_cdp_mode()` is used. Tests written as `BaseCase` subclasses, using the `sb` pytest fixture, the `SB()` context manager, or the `Driver()` function all run in standard mode unless explicitly configured otherwise.

```
Standard Mode:  Python → Selenium WebDriver → chromedriver/geckodriver/etc → Browser
UC Mode:        Python → Patched uc_driver   → Browser (with reconnect logic)
CDP Mode:       Python → asyncio CDP loop    → Browser (WebDriver disconnected)
```

Sources: [seleniumbase/plugins/pytest_plugin.py:25-135](), [seleniumbase/plugins/sb_manager.py:5-26](), [seleniumbase/plugins/driver_manager.py:1-42]()

---

## Supported Browsers

The valid browser choices are defined in `constants.ValidBrowsers.valid_browsers` [seleniumbase/fixtures/constants.py](). The default is `constants.Browser.GOOGLE_CHROME`.

| Browser | `--browser=` value | Shortcut flag | WebDriver Service Class |
|---|---|---|---|
| Google Chrome | `chrome` | `--chrome` | `ChromeService` [seleniumbase/core/browser_launcher.py:20-20]() |
| Microsoft Edge | `edge` | `--edge` | `EdgeService` |
| Firefox | `firefox` | `--firefox` | `FirefoxService` |
| Safari | `safari` | `--safari` | `SafariService` |
| Opera | `opera` | `--opera` | `ChromeService` (via chromedriver) |
| Brave | `brave` | `--brave` | `ChromeService` (via chromedriver) |
| Comet | `comet` | `--comet` | `ChromeService` (via chromedriver) |
| Atlas | `atlas` | `--atlas` | `ChromeService` (via chromedriver) |
| Base Chromium | `chromium` | `--use-chromium` | `ChromeService` [seleniumbase/core/browser_launcher.py:20-20]() |
| Chrome for Testing | `cft` | `--cft` | `ChromeService` [seleniumbase/core/browser_launcher.py:20-20]() |
| Chrome-Headless-Shell | `chs` | `--chs` | `ChromeService` [seleniumbase/core/browser_launcher.py:20-20]() |
| Internet Explorer | `ie` | `--ie` | `IEDriverServer` (Windows only) |
| Remote | `remote` | — | Remote WebDriver |

**Diagram: Browser Selection — CLI to Code Entities**

```mermaid
flowchart LR
  subgraph "CLI Flags (pytest_plugin.py)"
    A["--browser=chrome"]
    B["--browser=firefox"]
    C["--browser=edge"]
    D["--browser=safari"]
    E["--chrome / --edge / --firefox etc."]
  end
  subgraph "constants.py"
    F["Browser.GOOGLE_CHROME"]
    G["Browser.FIREFOX"]
    H["Browser.EDGE"]
    I["ValidBrowsers.valid_browsers"]
  end
  subgraph "browser_launcher.py"
    J["ChromeService"]
    K["FirefoxService"]
    L["EdgeService"]
    M["SafariService"]
  end
  A --> F --> J
  B --> G --> K
  C --> H --> L
  D --> I --> M
  E --> I
```

Sources: [seleniumbase/plugins/pytest_plugin.py:27-38](), [seleniumbase/plugins/selenium_plugin.py:16-27](), [seleniumbase/core/browser_launcher.py:20-26]()

---

## Display Mode Options

On Linux, `--headless` is active by default in some configurations. On macOS and Windows, the browser runs headed (with a GUI) by default.

| Option | Description | Platform Notes |
|---|---|---|
| `--headless` | Default headless mode (Chrome new headless internally) | Default on Linux CI |
| `--headless1` | Chrome's old headless mode (`--headless=old`); faster, fewer features | Chrome/Edge only |
| `--headless2` | Chrome's new headless mode; supports extensions, slower | Chrome/Edge only |
| `--headed` | Force GUI mode | Useful on Linux to override default |
| `--xvfb` | Use Xvfb virtual display instead of browser headless | Linux only |
| `--xvfb-metrics=W,H` | Set Xvfb display dimensions (e.g. `"1920,1080"`) | Linux only |

Sources: [seleniumbase/plugins/pytest_plugin.py:74-79](), [seleniumbase/plugins/selenium_plugin.py:55-60](), [seleniumbase/behave/behave_sb.py:49-54]()

---

## Pytest Options Reference

All options below are registered in `pytest_addoption` inside [seleniumbase/plugins/pytest_plugin.py:25-135](). The same options are also available in the nose plugin [seleniumbase/plugins/selenium_plugin.py:109]() and the behave connector [seleniumbase/behave/behave_sb.py:1-107]().

### Browser & Driver

| Option | Default | Description |
|---|---|---|
| `--browser=BROWSER` | `chrome` | Browser to use |
| `--binary-location=PATH` | None | Path to a Chromium binary |
| `--driver-version=VER` | auto-detected | Override chromedriver/uc_driver version |
| `--user-data-dir=DIR` | None | Chrome user profile directory |

### Networking

| Option | Default | Description |
|---|---|---|
| `--proxy=SERVER:PORT` | None | HTTP proxy (format: `host:port` or `user:pass@host:port`) |
| `--proxy-bypass-list=STR` | None | Semicolon-separated hosts to bypass the proxy |
| `--proxy-pac-url=URL` | None | Proxy Auto-Config (PAC) file URL |
| `--proxy-driver` | False | Use proxy settings for driver downloads |
| `--multi-proxy` | False | Allow multiple authenticated proxies in parallel tests |
| `--agent=STRING` | None | Override the browser's User-Agent string |

### Chromium / Firefox Configuration

| Option | Default | Description |
|---|---|---|
| `--chromium-arg="ARG1,ARG2"` | None | Extra Chromium args, comma-separated |
| `--firefox-arg="ARG1,ARG2"` | None | Extra Firefox args, comma-separated |
| `--firefox-pref=PREF:VAL` | None | Firefox preference:value pairs, comma-separated |
| `--extension-zip=ZIP` | None | Chrome extension `.zip`/`.crx` files, comma-separated |
| `--extension-dir=DIR` | None | Chrome extension directory (or comma-separated list) |
| `--disable-features="F1,F2"` | None | Chromium features to disable |
| `--pls=STRATEGY` | None | `pageLoadStrategy`: `normal`, `eager`, or `none` |

### Window & Layout

| Option | Default | Description |
|---|---|---|
| `--window-size=W,H` | None | Starting window size |
| `--window-position=X,Y` | None | Starting window position |
| `--maximize` | False | Maximize window on start |
| `--locale=CODE` | None | Language locale code (e.g. `en`, `fr`) |
| `--start-page=URL` | None | Starting URL when each test begins |
| `--mobile` | False | Enable Chrome mobile emulator |
| `--metrics=W,H,PR` | None | Mobile emulator metrics: CSS width, height, pixel ratio |

### Browser Features (Chrome/Edge)

| Option | Default | Description |
|---|---|---|
| `--incognito` | False | Incognito mode |
| `--guest` | False | Guest mode |
| `--dark` | False | Dark mode |
| `--devtools` | False | Open DevTools on browser start |
| `--ad-block` | False | Block display ads |
| `--disable-csp` | False | Disable Content Security Policy |
| `--disable-js` | False | Disable JavaScript |
| `--disable-cookies` | False | Disable cookies |
| `--disable-ws` | False | Disable Web Security |
| `--enable-ws` | False | Enable Web Security |
| `--enable-sync` | False | Enable Chrome Sync |
| `--block-images` | False | Block images from loading |
| `--do-not-track` | False | Send Do-Not-Track header |
| `--external-pdf` | False | Open PDFs externally |
| `--swiftshader` | False | Use SwiftShader WebGL |
| `--enable-3d-apis` | False | Enable WebGL / 3D APIs |

### Test Execution Behavior

| Option | Default | Description |
|---|---|---|
| `--demo` | False | Slow mode with visual highlights |
| `--slow` | False | Slow mode without highlights |
| `--demo-sleep=SEC` | None | Wait time after each demo-mode action |
| `--highlights=NUM` | None | Number of highlight animations |
| `--time-limit=SEC` | None | Fail a test if it exceeds this time |
| `--timeout-multiplier=N` | None | Scale all default timeout values |
| `--sjw` | False | Skip JS waits (`wait_for_ready_state_complete`) |
| `--wfa` | False | Wait for AngularJS after each action |
| `--check-js` | False | Check for JS errors after each page load |
| `--screenshot` | False | Save a screenshot after every test |

Sources: [seleniumbase/plugins/pytest_plugin.py:25-135](), [seleniumbase/plugins/selenium_plugin.py:109-204](), [seleniumbase/behave/behave_sb.py:9-107]()

---

## Driver Lifecycle in Standard Mode

**Diagram: Standard Mode Driver Lifecycle**

```mermaid
sequenceDiagram
  participant T as "Test / BaseCase"
  participant P as "pytest_plugin.py"
  participant BL as "browser_launcher.py"
  participant SD as "selenium.webdriver"
  participant BR as "Browser Process"

  P->>P: "pytest_addoption() registers CLI options"
  P->>BL: "get_driver(browser, headless, ...)"
  BL->>BL: "detect_b_ver.get_browser_version()"
  BL->>BL: "build ChromeOptions / FirefoxOptions"
  BL->>SD: "webdriver.Chrome(service=ChromeService, options=...)"
  SD->>BR: "spawn chromedriver + browser"
  BR-->>SD: "session established"
  SD-->>BL: "driver object"
  BL->>BL: "extend_driver(driver)"
  BL-->>P: "extended driver"
  P-->>T: "self.driver"
  T->>BR: "self.open(url), self.click(...), ..."
  T->>BL: "tearDown → driver.quit()"
  BL->>BR: "terminate browser + driver process"
```

Sources: [seleniumbase/core/browser_launcher.py:1-115](), [seleniumbase/plugins/pytest_plugin.py:1-20]()

---

## Driver Extension

After the WebDriver instance is created, `extend_driver()` in `browser_launcher.py` adds a large set of convenience methods directly onto the driver object. This makes the raw driver usable with high-level SeleniumBase commands.

[seleniumbase/core/browser_launcher.py:157-175]()

The extended driver gets internal methods mapped to standard WebDriver actions:
- `driver.default_find_element` mapped to `driver.find_element` [seleniumbase/core/browser_launcher.py:161-161]()
- `driver.default_get_cookie` mapped to `driver.get_cookie` [seleniumbase/core/browser_launcher.py:164-164]()
- `driver.default_back` mapped to `driver.back` [seleniumbase/core/browser_launcher.py:166-166]()

**Diagram: extend_driver() — Namespace Structure**

```mermaid
flowchart TD
  subgraph "browser_launcher.py: extend_driver()"
    ED["extend_driver(driver)"]
    DM["DriverMethods(driver)  [sb_driver.py]"]
    ED --> DM
    DM --> TOP["driver.open / driver.click / driver.type / ...  [top-level attrs]"]
    DM --> OVR["driver.find_element / driver.back / driver.refresh  [overrides]"]
  end
  subgraph "driver top-level methods"
    TOP --> PA1["open()"]
    TOP --> PA2["click()"]
    TOP --> PA3["assert_element()"]
    TOP --> PA4["wait_for_element()"]
  end
```

Sources: [seleniumbase/core/browser_launcher.py:157-175]()

---

## Using Standard Mode via Different Interfaces

Standard mode is the default for all primary SeleniumBase interfaces.

### 1. `BaseCase` (pytest class inheritance)

```python
from seleniumbase import BaseCase

class MyTest(BaseCase):
    def test_example(self):
        self.open("https://example.com")
        self.assert_element("h1")
```

Run with: `pytest my_test.py --browser=firefox --headless`

### 2. `SB()` Context Manager

Defined in [seleniumbase/plugins/sb_manager.py:32-139](). Accepts all configuration parameters as keyword arguments.

```python
from seleniumbase import SB

with SB(browser="edge", headless=True) as sb:
    sb.open("https://example.com")
    sb.assert_element("h1")
```

### 3. `Driver()` / `DriverContext()`

Defined in [seleniumbase/plugins/driver_manager.py:44-144](). Returns (or yields) an extended `selenium.webdriver` object directly.

```python
from seleniumbase import Driver

driver = Driver(browser="firefox", headless=True)
driver.get("https://example.com")
driver.quit()
```

Sources: [seleniumbase/plugins/sb_manager.py:32-139](), [seleniumbase/plugins/driver_manager.py:44-144](), [examples/edge_test.py:6-20]()

---

## Proxy Configuration

Proxy settings are handled via `proxy_helper.py` and applied during driver initialization.

| Mode | Option | Format |
|---|---|---|
| Simple proxy | `--proxy=host:port` | `myproxy.com:8080` |
| Authenticated proxy | `--proxy=user:pass@host:port` | `admin:secret@proxy.com:8080` |
| PAC file | `--proxy-pac-url=URL` | `http://internal/proxy.pac` |

Sources: [seleniumbase/plugins/pytest_plugin.py:53-57](), [seleniumbase/core/browser_launcher.py:76-79]()

---

## Page Load Strategy

The `--pls` option maps to Selenium's `pageLoadStrategy` capability.

| Value | Waits for |
|---|---|
| `normal` (default) | Full `document.readyState == "complete"` |
| `eager` | DOM interactive (`DOMContentLoaded`) |
| `none` | Navigation started |

Sources: [seleniumbase/plugins/pytest_plugin.py:73-73](), [seleniumbase/behave/behave_sb.py:48-48]()

---

## Relationship to Other Modes

**Diagram: Three Operational Modes — Code Paths**

```mermaid
flowchart TD
  subgraph "Entry Points"
    A["pytest + BaseCase"]
    B["SB() context manager [sb_manager.py]"]
    C["Driver() function [driver_manager.py]"]
  end
  subgraph "browser_launcher.py"
    D["get_driver(browser, headless, uc, ...)"]
    E["Standard: webdriver.Chrome / Firefox / Edge / Safari"]
    F["UC Mode: undetected.Chrome"]
    G["CDP Mode: activate_cdp_mode()"]
  end
  subgraph "Result"
    H["Extended driver via extend_driver()"]
    I["driver.cdp namespace [sb_cdp.CDPMethods]"]
  end
  A --> D
  B --> D
  C --> D
  D -->|"--uc not set"| E --> H
  D -->|"--uc flag"| F --> H
  H -->|"activate_cdp_mode()"| G --> I
```

Sources: [seleniumbase/core/browser_launcher.py:157-175](), [seleniumbase/plugins/sb_manager.py:32-139](), [seleniumbase/plugins/driver_manager.py:44-144]()

---

# Page: Undetectable Chrome Mode (UC Mode)

# Undetectable Chrome Mode (UC Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [examples/raw_driver_context.py](examples/raw_driver_context.py)
- [examples/raw_form_turnstile.py](examples/raw_form_turnstile.py)
- [examples/raw_gui_click.py](examples/raw_gui_click.py)
- [examples/raw_pyautogui.py](examples/raw_pyautogui.py)
- [examples/raw_turnstile.py](examples/raw_turnstile.py)
- [examples/raw_uc_events.py](examples/raw_uc_events.py)
- [examples/raw_uc_mode.py](examples/raw_uc_mode.py)
- [examples/uc_cdp_events.py](examples/uc_cdp_events.py)
- [examples/verify_undetected.py](examples/verify_undetected.py)
- [help_docs/uc_mode.md](help_docs/uc_mode.md)
- [integrations/docker/ReadMe.md](integrations/docker/ReadMe.md)
- [integrations/docker/docker-entrypoint.sh](integrations/docker/docker-entrypoint.sh)
- [integrations/docker/run_docker_test_in_chrome.sh](integrations/docker/run_docker_test_in_chrome.sh)
- [seleniumbase/__init__.py](seleniumbase/__init__.py)
- [seleniumbase/translate/__init__.py](seleniumbase/translate/__init__.py)
- [seleniumbase/undetected/cdp.py](seleniumbase/undetected/cdp.py)
- [seleniumbase/undetected/dprocess.py](seleniumbase/undetected/dprocess.py)
- [seleniumbase/undetected/options.py](seleniumbase/undetected/options.py)
- [seleniumbase/undetected/patcher.py](seleniumbase/undetected/patcher.py)
- [seleniumbase/undetected/reactor.py](seleniumbase/undetected/reactor.py)
- [seleniumbase/undetected/webelement.py](seleniumbase/undetected/webelement.py)

</details>



UC Mode (Undetectable-Chromedriver Mode) is SeleniumBase's built-in capability designed to make web automation scripts appear human, allowing them to evade detection from anti-bot services (such as Cloudflare Turnstile, reCAPTCHA, BrowserScan, and Sannysoft) that typically block traditional automated browser sessions [help_docs/uc_mode.md:1-19](). 

This page documents how UC Mode patches binaries, manages browser sessions, handles CAPTCHAs, and exposes specialized methods and flags across the framework. For CDP Mode (which builds upon and expands these anti-detection capabilities), see Section 4.4 [help_docs/uc_mode.md:7]().

Sources: [help_docs/uc_mode.md:1-19]()

---

## How UC Mode Works Internally

Standard WebDriver-based automation introduces predictable signatures into the browser environment, such as the `cdc_*` JavaScript window properties injected by unmodified `chromedriver` binaries, automation-specific command-line switches, and detectable DevTools handshakes. UC Mode mitigates these detection vectors through several core mechanisms:

1. **Binary Patching via `Patcher`**: The `Patcher` class (`seleniumbase/undetected/patcher.py`) downloads and modifies the `chromedriver` executable on disk to strip out signature strings like `cdc_` before the driver process starts [seleniumbase/undetected/patcher.py:17-124]().
2. **Subprocess Isolation**: The browser binary is launched independently as a subprocess (`subprocess.Popen`) rather than as a direct child process of `chromedriver`, avoiding process-tree analysis by bot detectors.
3. **Session Reconnection**: By temporarily disconnecting and reconnecting the WebDriver service (`uc_open_with_reconnect`), the initial automation handshaking markers are cleared from the active session [seleniumbase/undetected/__init__.py:443-550]().
4. **CDC Property Removal**: On every page load, `remove_cdc_props_as_needed()` scans the global `window` object for residual `cdc_` properties and hooks `Page.addScriptToEvaluateOnNewDocument` to delete them on future document evaluations [seleniumbase/undetected/__init__.py:362-402]().

Sources: [seleniumbase/undetected/patcher.py:17-124](), [seleniumbase/undetected/__init__.py:362-402]()

---

## Component Architecture and Code Entities

The following diagram maps the natural language concepts of UC Mode execution to their corresponding Python classes and files in the codebase.

```mermaid
flowchart TD
    Launcher["browser_launcher.py"] -->|"invokes"| UCClass["undetected.Chrome"]
    UCClass -->|"uses"| PatchClass["Patcher (patcher.py)"]
    UCClass -->|"contains"| ElemClass["WebElement (webelement.py)"]
    PatchClass -->|"modifies"| DriverBin["chromedriver binary"]
    UCClass -->|"subprocess.Popen"| BrowserProc["Chrome Process"]
    UCClass -->|"Service"| DriverSvc["ChromeDriver Service"]
    DriverSvc -->|"debug port"| BrowserProc
```
*Figure 4.3.1: UC Mode Component Structure mapping natural concepts to `patcher.py` and `webelement.py`.*

Sources: [seleniumbase/undetected/patcher.py:17-124](), [seleniumbase/undetected/webelement.py:6-39]()

---

## Enabling UC Mode

UC Mode can be enabled across different entry points and execution interfaces using specific flags and parameters:

| Interface | Flag / Parameter | Example Usage |
|---|---|---|
| **Pytest CLI** | `--uc` or `--undetected` | `pytest test_file.py --uc` [examples/verify_undetected.py:2-5]() |
| **SB Context Manager** | `uc=True` or `undetectable=True` | `with SB(uc=True) as sb:` [examples/raw_uc_mode.py:2-4]() |
| **Driver Manager** | `uc=True` or `undetectable=True` | `driver = Driver(uc=True)` [help_docs/uc_mode.md:20-25]() |
| **BaseCase / get_new_driver** | `undetectable=True` | `self.get_new_driver(undetectable=True)` [examples/uc_cdp_events.py:22-24]() |
| **Behave BDD** | `-D uc` or `-D undetected` | `behave -D uc` |

Sources: [help_docs/uc_mode.md:20-56](), [examples/verify_undetected.py:2-5](), [examples/uc_cdp_events.py:22-24]()

---

## Binary Patcher Implementation (`patcher.py`)

The `Patcher` class located in `seleniumbase/undetected/patcher.py` manages acquiring, validating, and patching the `chromedriver` binary [seleniumbase/undetected/patcher.py:17-124]().

**Patcher Execution Flow:**

```mermaid
sequenceDiagram
    participant SB as "undetected.Chrome"
    participant P as "Patcher (patcher.py)"
    participant DL as "download_helper"
    participant FS as "Filesystem"

    SB->>P: "auto(executable_path, force, version_main)"
    P->>FS: "Check if binary is patched (is_binary_patched)"
    alt Not Patched or Missing
        P->>P: "fetch_release_number()"
        P->>DL: "Download chromedriver package"
        P->>FS: "Unzip package (unzip_package)"
        P->>P: "patch_exe()"
    end
    P-->>SB: "Return executable path"
```
*Figure 4.3.2: Sequence flow of `Patcher.auto()` in `patcher.py`.*

### Key `Patcher` Methods

- `__init__(executable_path, force, version_main)`: Initializes paths and configuration for binary storage under `download_helper.get_downloads_folder()` [seleniumbase/undetected/patcher.py:37-77]().
- `auto(...)`: Determines the active Chrome release, downloads the appropriate driver version if necessary, unzips it, and invokes `patch()` [seleniumbase/undetected/patcher.py:79-120]().
- `patch()` / `patch_exe()`: Rewrites specific byte patterns within the binary to eradicate bot-detection strings [seleniumbase/undetected/patcher.py:121-124]().
- `fetch_release_number()`: Queries Google storage endpoints or Chrome for Testing milestones to match the installed browser version [seleniumbase/undetected/patcher.py:125-141]().

Sources: [seleniumbase/undetected/patcher.py:17-186]()

---

## Session Control and Reconnection Methods

To evade detection during page navigation, UC Mode relies heavily on pausing and restarting the underlying driver session via methods defined on `Chrome` and exposed through `BaseCase`/`SB`:

- `uc_open_with_reconnect(url, reconnect_time=None)`: Opens the target URL, disconnects the driver service for the specified number of seconds (`reconnect_time`), and then automatically reconnects [help_docs/uc_mode.md:40]().
- `reconnect(timeout)`: Explicitly stops the `chromedriver` service, waits `timeout` seconds, and restarts the session using `start_session()` [seleniumbase/undetected/__init__.py:443-493]().
- `disconnect()`: Stops the `chromedriver` service while leaving the browser window running [seleniumbase/undetected/__init__.py:495-510]().
- `connect()`: Restarts the `chromedriver` service and re-attaches to the running browser [seleniumbase/undetected/__init__.py:512-550]().

Sources: [help_docs/uc_mode.md:40-56](), [seleniumbase/undetected/__init__.py:443-550]()

---

## CAPTCHA Handling and GUI Integration

When advanced bot walls or CAPTCHAs (such as Cloudflare Turnstile checkboxes) require human-like physical interaction, UC Mode provides GUI automation helpers [help_docs/uc_mode.md:66-70]().

### GUI Click Methods

- `uc_gui_click_captcha()`: Uses `PyAutoGUI` to locate and click CAPTCHA checkboxes at the OS mouse cursor level [help_docs/uc_mode.md:41]().
- `uc_gui_handle_captcha()`: Automatically detects and handles visible CAPTCHAs across different frameworks (Cloudflare Turnstile, reCAPTCHA) [help_docs/uc_mode.md:86-94]().

> **Note on Linux Headless Environments**: Running UC Mode on headless Linux requires an active virtual display (such as `Xvfb`) because `PyAutoGUI` requires an X11 server environment to perform OS-level clicks [help_docs/uc_mode.md:64](). The `SB` manager handles virtual display initialization automatically [help_docs/uc_mode.md:132]().

Sources: [help_docs/uc_mode.md:41-138](), [examples/raw_gui_click.py:1-24]()

---

## Specialized WebElement Actions (`webelement.py`)

UC Mode replaces standard remote `WebElement` instances with a subclass defined in `seleniumbase/undetected/webelement.py` [seleniumbase/undetected/webelement.py:6-39]().

### Key `WebElement` Methods

- `uc_click(driver=None, selector=None, by=None, reconnect_time=None, tag_name=None)`: Performs an advanced click on elements (such as `span`, `button`, `div`, `a`, `b`, `input`) by executing a delayed JavaScript click or fallback driver JS click, followed immediately by a session reconnect to prevent detection [seleniumbase/undetected/webelement.py:7-34]().
- `uc_reconnect(reconnect_time=None)`: Convenience helper that triggers a driver reconnection directly from the element reference [seleniumbase/undetected/webelement.py:35-39]().

Sources: [seleniumbase/undetected/webelement.py:6-39]()

---

Sources: [help_docs/uc_mode.md:1-139](), [seleniumbase/undetected/patcher.py:17-186](), [seleniumbase/undetected/webelement.py:6-39]()

---

# Page: Chrome DevTools Protocol Mode (CDP Mode)

# Chrome DevTools Protocol Mode (CDP Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/ReadMe.md](examples/cdp_mode/ReadMe.md)
- [examples/cdp_mode/raw_cdp_extended.py](examples/cdp_mode/raw_cdp_extended.py)
- [examples/cdp_mode/raw_cdp_login.py](examples/cdp_mode/raw_cdp_login.py)
- [examples/cdp_mode/raw_cdp_methods.py](examples/cdp_mode/raw_cdp_methods.py)
- [examples/cdp_mode/raw_demo_site.py](examples/cdp_mode/raw_demo_site.py)
- [examples/cdp_mode/raw_drag_and_drop.py](examples/cdp_mode/raw_drag_and_drop.py)
- [examples/cdp_mode/raw_lesfurets.py](examples/cdp_mode/raw_lesfurets.py)
- [help_docs/cdp_mode_methods.md](help_docs/cdp_mode_methods.md)
- [seleniumbase/core/detect_b_ver.py](seleniumbase/core/detect_b_ver.py)
- [seleniumbase/core/sb_cdp.py](seleniumbase/core/sb_cdp.py)
- [seleniumbase/undetected/__init__.py](seleniumbase/undetected/__init__.py)
- [seleniumbase/undetected/cdp_driver/browser.py](seleniumbase/undetected/cdp_driver/browser.py)
- [seleniumbase/undetected/cdp_driver/cdp_util.py](seleniumbase/undetected/cdp_driver/cdp_util.py)
- [seleniumbase/undetected/cdp_driver/config.py](seleniumbase/undetected/cdp_driver/config.py)
- [seleniumbase/undetected/cdp_driver/connection.py](seleniumbase/undetected/cdp_driver/connection.py)
- [seleniumbase/undetected/cdp_driver/element.py](seleniumbase/undetected/cdp_driver/element.py)
- [seleniumbase/undetected/cdp_driver/tab.py](seleniumbase/undetected/cdp_driver/tab.py)

</details>



## Purpose and Scope

CDP Mode is a stealth automation architecture in SeleniumBase that leverages the [Chrome DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/) to command browsers directly [examples/cdp_mode/ReadMe.md:5-5]. By bypassing standard WebDriver mechanisms, CDP Mode successfully evades advanced bot-detection systems [examples/cdp_mode/ReadMe.md:23-28]. This parent page provides a high-level overview of CDP Mode activation, the `sb.cdp` object, Pure CDP Mode via `sb_cdp.Chrome()`, and the underlying `cdp_driver` package architecture.

For detailed implementation examples, see [CDP Mode Example Scripts](#4.4.1) and [Playwright-Style CDP Examples](#4.4.2).

**Sources**: [examples/cdp_mode/ReadMe.md:1-28](), [seleniumbase/core/sb_cdp.py:22-112]()

---

## CDP Mode Variants and Entry Points

CDP Mode can be initialized and utilized through three primary integration patterns, depending on whether you are running a hybrid test or launching a dedicated CDP session.

### Hybrid CDP Mode via `activate_cdp_mode()`
In UC Mode, tests can start with standard Selenium/WebDriver navigation and switch to stealth CDP control dynamically by calling `sb.activate_cdp_mode()` or by opening a URL [examples/cdp_mode/ReadMe.md:113-122](). This disconnects WebDriver to prevent detection and instantiates the `CDPMethods` wrapper on `sb.cdp` [seleniumbase/core/sb_cdp.py:22-31]().

### Pure CDP Mode via `sb_cdp.Chrome()`
Pure CDP Mode circumvents WebDriver entirely from initialization [examples/cdp_mode/ReadMe.md:33-36](). By calling `sb = sb_cdp.Chrome()`, SeleniumBase launches a browser managed exclusively through CDP, returning a synchronous API object [examples/cdp_mode/ReadMe.md:37-45]().

### Async CDP Mode via `cdp_driver`
For advanced scripts requiring native asynchronous execution, developers can import `cdp_driver` directly and use `await cdp_driver.start_async()` to drive sessions via `asyncio` [seleniumbase/undetected/cdp_driver/browser.py:109-145]().

**Sources**: [examples/cdp_mode/ReadMe.md:33-122](), [seleniumbase/core/sb_cdp.py:22-31](), [seleniumbase/undetected/cdp_driver/browser.py:109-145]()

---

## Package Architecture (`cdp_driver` and `sb_cdp`)

The `cdp_driver` package architecture is structured around five primary code entities that manage the browser process, WebSocket communication, page targets, DOM elements, and runtime configuration [seleniumbase/undetected/cdp_driver/browser.py:70-138]().

Diagram: CDP Mode Architecture Mapping
```mermaid
graph TB
    subgraph "Browser Process Space"
        Browser_Class["Browser<br/>(browser.py)"]
        Config_Class["Config<br/>(config.py)"]
        SubProcess["Chrome Subprocess<br/>(asyncio.subprocess)"]
    end

    subgraph "Communication Layer"
        Connection_Class["Connection<br/>(connection.py)"]
    end

    subgraph "DOM and Page Model"
        Tab_Class["Tab<br/>(tab.py)"]
        Element_Class["Element<br/>(element.py)"]
    end

    subgraph "Sync Bridge"
        CDPMethods_Class["CDPMethods<br/>(sb_cdp.py)"]
    end

    Config_Class -->|"configures"| Browser_Class
    Browser_Class -->|"manages"| SubProcess
    Browser_Class -->|"spawns"| Tab_Class
    Tab_Class --|"inherits"| Connection_Class
    Tab_Class -->|"locates"| Element_Class
    CDPMethods_Class -->|"wraps"| Tab_Class
```
**Sources**: [seleniumbase/undetected/cdp_driver/browser.py:70-138](), [seleniumbase/undetected/cdp_driver/config.py:40-90](), [seleniumbase/undetected/cdp_driver/connection.py:149-175](), [seleniumbase/undetected/cdp_driver/tab.py:27-142](), [seleniumbase/undetected/cdp_driver/element.py:50-70](), [seleniumbase/core/sb_cdp.py:23-28]()

- `Browser`: Manages the root Chrome process, profile directories, and target listings [seleniumbase/undetected/cdp_driver/browser.py:77-100]().
- `Config`: Compiles command-line switches, extension directories, and sandbox parameters [seleniumbase/undetected/cdp_driver/config.py:40-90]().
- `Connection`: Maintains the WebSocket channel and asynchronous message routing [seleniumbase/undetected/cdp_driver/connection.py:149-175]().
- `Tab`: Represents browser views, windows, or frames and provides high-level finder methods [seleniumbase/undetected/cdp_driver/tab.py:27-142]().
- `Element`: Represents individual DOM nodes and handles property extraction and mutation [seleniumbase/undetected/cdp_driver/element.py:50-70]().
- `CDPMethods`: Wraps `Tab` inside `seleniumbase/core/sb_cdp.py` to expose a synchronous `sb.cdp` interface to tests [seleniumbase/core/sb_cdp.py:23-28]().

**Sources**: [seleniumbase/undetected/cdp_driver/browser.py:70-138](), [seleniumbase/undetected/cdp_driver/config.py:40-90](), [seleniumbase/undetected/cdp_driver/connection.py:149-175](), [seleniumbase/undetected/cdp_driver/tab.py:27-142](), [seleniumbase/undetected/cdp_driver/element.py:50-70](), [seleniumbase/core/sb_cdp.py:23-28]()

---

## Child Pages Reference

For further exploration of CDP Mode capabilities:
- **[CDP Mode Example Scripts](#4.4.1)**: Reviews concrete automation scripts under `examples/cdp_mode/` covering stealth scraping, CAPTCHA solving, and fingerprint management.
- **[Playwright-Style CDP Examples](#4.4.2)**: Explores integration patterns using Playwright extras and sync/async session orchestration.

**Sources**: [examples/cdp_mode/ReadMe.md:1-150]()

---

# Page: CDP Mode Example Scripts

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

# Page: Playwright-Style CDP Examples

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

# Page: Multi-Browser and Multi-Driver Support

# Multi-Browser and Multi-Driver Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/ReadMe.md](examples/cdp_mode/ReadMe.md)
- [examples/cdp_mode/raw_antibot.py](examples/cdp_mode/raw_antibot.py)
- [examples/cdp_mode/raw_cdp_drivers.py](examples/cdp_mode/raw_cdp_drivers.py)
- [examples/cdp_mode/raw_cdp_recaptcha.py](examples/cdp_mode/raw_cdp_recaptcha.py)
- [examples/cdp_mode/raw_cookies_async.py](examples/cdp_mode/raw_cookies_async.py)
- [examples/cdp_mode/raw_multi_async.py](examples/cdp_mode/raw_multi_async.py)
- [examples/cdp_mode/raw_multi_cdp.py](examples/cdp_mode/raw_multi_cdp.py)
- [examples/multiple_cdp_drivers.py](examples/multiple_cdp_drivers.py)
- [examples/raw_cdp_drivers.py](examples/raw_cdp_drivers.py)
- [examples/test_docs_site.py](examples/test_docs_site.py)
- [help_docs/cdp_mode_methods.md](help_docs/cdp_mode_methods.md)
- [seleniumbase/core/detect_b_ver.py](seleniumbase/core/detect_b_ver.py)
- [seleniumbase/core/sb_cdp.py](seleniumbase/core/sb_cdp.py)
- [seleniumbase/undetected/__init__.py](seleniumbase/undetected/__init__.py)
- [seleniumbase/undetected/cdp_driver/browser.py](seleniumbase/undetected/cdp_driver/browser.py)
- [seleniumbase/undetected/cdp_driver/cdp_util.py](seleniumbase/undetected/cdp_driver/cdp_util.py)
- [seleniumbase/undetected/cdp_driver/config.py](seleniumbase/undetected/cdp_driver/config.py)
- [seleniumbase/undetected/cdp_driver/connection.py](seleniumbase/undetected/cdp_driver/connection.py)
- [seleniumbase/undetected/cdp_driver/element.py](seleniumbase/undetected/cdp_driver/element.py)
- [seleniumbase/undetected/cdp_driver/tab.py](seleniumbase/undetected/cdp_driver/tab.py)

</details>



This page documents SeleniumBase's capabilities for managing multiple browser instances within a single test, switching between different WebDriver sessions, and executing tests in parallel across multiple processes. It also covers the `detect_b_ver` module used for binary version detection and how to configure various browsers including remote grids.

---

## Driver Management Architecture

SeleniumBase maintains driver instances through the `BaseCase` class [seleniumbase/plugins/sb_manager.py:32-130](), which tracks multiple drivers and provides methods for creating, switching, and managing browser sessions.

### Core Driver Storage

Title: Driver Storage Architecture

```mermaid
graph TB
    subgraph "BaseCase Instance"
        DRIVER["self.driver"]
        DEFAULT["self._default_driver"]
        DRIVERS_LIST["self._drivers_list"]
        BROWSER_MAP["self._drivers_browser_map"]
    end
    
    subgraph "Driver Creation"
        GET_NEW["BaseCase.get_new_driver()"]
        BROWSER_LAUNCHER["browser_launcher.get_driver()"]
    end
    
    subgraph "Driver Switching"
        SWITCH_TO["BaseCase.switch_to_driver()"]
        SWITCH_DEFAULT["BaseCase.switch_to_default_driver()"]
    end
    
    subgraph "Driver Cleanup"
        QUIT_EXTRA["BaseCase.quit_extra_driver()"]
        TEARDOWN["BaseCase.tearDown()"]
    end
    
    GET_NEW --> BROWSER_LAUNCHER
    BROWSER_LAUNCHER --> DRIVERS_LIST
    BROWSER_LAUNCHER --> BROWSER_MAP
    
    SWITCH_TO --> DRIVER
    SWITCH_DEFAULT --> DEFAULT
    SWITCH_DEFAULT --> DRIVER
    
    DRIVERS_LIST --> QUIT_EXTRA
    TEARDOWN --> DRIVERS_LIST
```

**Driver Storage Attributes**:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `self.driver` | WebDriver | Currently active driver instance |
| `self._default_driver` | WebDriver | Original driver created during `setUp` |
| `self._drivers_list` | list | All driver instances created in test |
| `self._drivers_browser_map` | dict | Maps driver objects to browser names |

Sources: [seleniumbase/core/browser_launcher.py:157-170](), [seleniumbase/plugins/sb_manager.py:32-130]()

---

## Supported Browsers and Drivers

SeleniumBase supports a wide array of browsers. The `browser_launcher.py` module is responsible for initializing the correct `webdriver` service and options based on the requested browser.

### Browser Selection Constants
Browsers are identified by strings or constants. Supported options include:
*   `chrome`, `edge`, `firefox`, `safari` [seleniumbase/core/detect_b_ver.py:40-46]()
*   `opera`, `brave`, `comet`, `atlas` [seleniumbase/core/detect_b_ver.py:40-46]()
*   Special Chromium variants: `cft` (Chrome for Testing), `chs` (Chrome-Headless-Shell), `chromium` [seleniumbase/undetected/cdp_driver/config.py:110-166]()

### Driver Binary Detection (`detect_b_ver`)
The `detect_b_ver` module is utilized to automatically determine the version of the installed browser binary to ensure the matching WebDriver is used. This prevents `SessionNotCreatedException` errors caused by version mismatches.

Title: Binary Version Detection Flow

```mermaid
graph LR
    subgraph "detect_b_ver.py"
        GET_VER["detect_b_ver.get_browser_version_from_os()"]
        CHROME_PATH["detect_b_ver.chrome_on_linux_path()"]
        EDGE_PATH["detect_b_ver.edge_on_linux_path()"]
    end

    subgraph "browser_launcher.py"
        LAUNCHER["browser_launcher.get_driver()"]
        VER_CHECK["detect_b_ver binary detection"]
    end

    LAUNCHER --> VER_CHECK
    VER_CHECK --> GET_VER
    GET_VER --> CHROME_PATH
    GET_VER --> EDGE_PATH
```

Sources: [seleniumbase/core/detect_b_ver.py:1-62](), [seleniumbase/core/browser_launcher.py:38-41]()

---

## Creating Additional Drivers

The `get_new_driver()` method creates additional browser instances while keeping the original driver active. This is useful for testing multi-user interactions (e.g., a chat app) or cross-browser compatibility within a single script.

### Method Signature and Parameters
The `Driver()` function in `driver_manager.py` provides the interface for creating drivers outside of standard `BaseCase` inheritance, while `BaseCase.get_new_driver()` wraps this logic for test classes.

| Parameter | Purpose |
|-----------|---------|
| `browser` | Choose from "chrome", "edge", "firefox", "safari", etc. |
| `undetectable` / `uc` | Enable Undetectable Chrome Mode. |
| `headless` | Run without a GUI. |
| `proxy` | Set a proxy server (Format: `USER:PASS@HOST:PORT`). |
| `switch_to` | (BaseCase only) If True, automatically makes the new driver the active `self.driver`. |

Sources: [seleniumbase/plugins/driver_manager.py:67-144](), [seleniumbase/plugins/sb_manager.py:32-130]()

---

## Remote Browser and Grid Support

SeleniumBase can connect to remote Selenium Grids, including local grids, BrowserStack, and Sauce Labs.

### Remote Configuration Options
To use a remote grid, set `--browser=remote` and provide server details:
*   `--server`: The IP or URL of the Grid Hub.
*   `--port`: The port of the Grid Hub (Default: 4444).
*   `--protocol`: `http` or `https`.
*   `--cap-file`: Path to a Python or YAML file containing Desired Capabilities.
*   `--cap-string`: A JSON string of Desired Capabilities.

### Desired Capabilities Parsing
SeleniumBase parses capabilities from files in configuration structures and grid utilities [examples/test_docs_site.py:1-22]().

Sources: [seleniumbase/core/browser_launcher.py:157-170]()

---

## Parallel Test Execution

SeleniumBase supports parallel test execution using `pytest-xdist`. This runs multiple test instances simultaneously, each with its own browser process managed by its own worker.

### Execution Workflow

Title: Parallel Execution Workflow

```mermaid
graph TB
    subgraph "Pytest Process"
        PYTEST["pytest -n4"]
        SCHEDULER["pytest_plugin.py hook scheduler"]
    end
    
    subgraph "Worker Process 1"
        TEST1["TestCaseA"]
        DRV1["browser_launcher.get_driver()"]
    end
    
    subgraph "Worker Process 2"
        TEST2["TestCaseB"]
        DRV2["browser_launcher.get_driver()"]
    end
    
    PYTEST --> SCHEDULER
    SCHEDULER --> TEST1
    SCHEDULER --> TEST2
```

### Key CLI Flags for Parallelism
*   `-n=NUM`: Number of CPU workers to use.
*   `--dist=loadscope`: Groups tests by class or module to ensure they run on the same worker (useful for session reuse).
*   `--rs` / `--reuse-session`: Reuses the browser between tests on the same worker to save time.

Sources: [seleniumbase/plugins/pytest_plugin.py:25-120]()

---

## Driver Lifecycle and Cleanup

Proper cleanup is handled automatically by the framework to prevent orphaned browser processes.

### Cleanup Methods
*   `self.quit_extra_driver(driver)`: Manually closes a specific extra driver created during the test.
*   `tearDown()`: The standard lifecycle method that iterates through `self._drivers_list` and calls `quit()` on every active instance [seleniumbase/plugins/sb_manager.py:32-130]().
*   `DriverContext`: A context manager (`with DriverContext() as driver:`) that automatically calls `driver.quit()` upon exiting the block [seleniumbase/plugins/driver_manager.py:44-64]().

Sources: [seleniumbase/plugins/driver_manager.py:44-64](), [seleniumbase/plugins/sb_manager.py:32-130]()

---

# Page: Test Execution and Framework Integration

# Test Execution and Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [examples/translations/ReadMe.md](examples/translations/ReadMe.md)
- [help_docs/install_python_pip_git.md](help_docs/install_python_pip_git.md)
- [help_docs/mobile_testing.md](help_docs/mobile_testing.md)
- [help_docs/syntax_formats.md](help_docs/syntax_formats.md)
- [help_docs/translations.md](help_docs/translations.md)
- [help_docs/useful_grep_commands.md](help_docs/useful_grep_commands.md)
- [help_docs/virtualenv_instructions.md](help_docs/virtualenv_instructions.md)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)

</details>



## Purpose and Scope

This document explains how SeleniumBase integrates with various test runners, frameworks, and standalone execution patterns to run browser automation tests. It covers the plugin architecture, command-line option parsing, lifecycle hooks, and the numerous test syntax formats available. 

As a PARENT page, this document provides a high-level overview. For deep technical implementation details, refer to the respective child pages:
- For pytest configuration and hooks, see [Pytest Integration and Plugin System](#5.1)
- For testing styles like BaseCase inheritance, fixtures, and POM, see [Test Syntax Patterns and Formats](#5.2)
- For standalone scripting with `SB()` and `Driver()`, see [Context Managers (SB and DriverContext)](#5.3)
- For Gherkin BDD integration with Behave, see [Behave BDD Integration](#5.4)
- For pynose/nosetests support, see [Nose Integration](#5.5)
- For multi-language test translations, see [Translated Tests (Multi-Language Support)](#5.6)
- For migration guides from raw Selenium or Protractor, see [Migration from Raw Selenium and Protractor](#5.7)

Sources: [seleniumbase/plugins/pytest_plugin.py:1-25](), [seleniumbase/plugins/selenium_plugin.py:1-14](), [seleniumbase/behave/behave_sb.py:1-20]()

## Test Runner Integration Architecture

SeleniumBase supports multiple entry points for test execution, mapping human-driven CLI commands and script execution paths directly to underlying plugin hooks and configuration stores.

Diagram: Test Runner Architecture Mapping (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI_PYTEST["Run Pytest Suite"]
        CLI_BEHAVE["Run BDD Features"]
        CLI_NOSE["Run Nose Tests"]
        PYTHON_SCRIPT["Execute Raw Python Script"]
    end

    subgraph "Code Entity Space"
        PY_PLUGIN["seleniumbase/plugins/pytest_plugin.py<br/>(pytest_addoption / sb fixture)"]
        BEHAVE_PLUGIN["seleniumbase/behave/behave_sb.py<br/>(configured_sb parser)"]
        NOSE_PLUGIN["seleniumbase/plugins/selenium_plugin.py<br/>(SeleniumBrowser plugin)"]
        SB_MGR["seleniumbase/plugins/sb_manager.py<br/>(SB context manager)"]
        DRIVER_MGR["seleniumbase/plugins/driver_manager.py<br/>(Driver / DriverContext)"]
        BASECASE["seleniumbase/fixtures/base_case.py<br/>(BaseCase class)"]
    end

    CLI_PYTEST --> PY_PLUGIN
    CLI_BEHAVE --> BEHAVE_PLUGIN
    CLI_NOSE --> NOSE_PLUGIN
    PYTHON_SCRIPT --> SB_MGR
    PYTHON_SCRIPT --> DRIVER_MGR
    PYTHON_SCRIPT --> BASECASE

    PY_PLUGIN --> BASECASE
    BEHAVE_PLUGIN --> BASECASE
    NOSE_PLUGIN --> BASECASE
    SB_MGR --> BASECASE
    DRIVER_MGR --> BASECASE
```
Sources: [seleniumbase/plugins/pytest_plugin.py:22-30](), [seleniumbase/plugins/selenium_plugin.py:14-25](), [seleniumbase/behave/behave_sb.py:1-15](), [seleniumbase/plugins/sb_manager.py:32-45](), [seleniumbase/plugins/driver_manager.py:44-70](), [seleniumbase/fixtures/base_case.py:110-120]()

## Pytest Integration and Plugin System

Pytest is the primary execution runner for SeleniumBase. The framework injects a comprehensive suite of options and fixtures into pytest via `seleniumbase/plugins/pytest_plugin.py`.

### Execution Flow and Hooks

When running `pytest`, the plugin parses over 100 command-line flags (such as `--browser`, `--headless`, `--uc`, and `--dashboard`) and populates the `sb_config` state. Tests can access the active browser session via the `sb` fixture or by inheriting from `BaseCase`.

For detailed documentation on entry points, `pytest_addoption`, all CLI flags, the `sb` fixture, and pytest hook implementations, see [Pytest Integration and Plugin System](#5.1).

Sources: [seleniumbase/plugins/pytest_plugin.py:25-115]()

## Test Syntax Patterns and Formats

SeleniumBase supports over 25 distinct syntax formats and design patterns for writing tests. These range from traditional `unittest`-style class inheritance to fixture-based functions, Page Object Models (POM), and localized tests.

Diagram: Syntax Formats Architecture (Natural Language to Code Entity Space)
```mermaid
graph LR
    subgraph "Authoring Styles"
        STYLE_CLASS["BaseCase Inheritance"]
        STYLE_FIXTURE["pytest sb Fixture"]
        STYLE_POM["Page Object Model"]
        STYLE_RAW["Raw Python / Script"]
    end

    subgraph "Code Implementation"
        BC_CLASS["BaseCase class<br/>(seleniumbase/fixtures/base_case.py)"]
        SB_FIX["sb fixture<br/>(seleniumbase/plugins/pytest_plugin.py)"]
        REQ_VAL["request.getfixturevalue()<br/>(Dynamic Fixture Injection)"]
        DRIVER_OBJ["Driver() / SB()<br/>(seleniumbase/plugins/driver_manager.py)"]
    end

    STYLE_CLASS --> BC_CLASS
    STYLE_FIXTURE --> SB_FIX
    STYLE_POM --> BC_CLASS
    STYLE_POM --> SB_FIX
    STYLE_RAW --> REQ_VAL
    STYLE_RAW --> DRIVER_OBJ
```
Sources: [help_docs/syntax_formats.md:5-38](), [seleniumbase/fixtures/base_case.py:110-120](), [seleniumbase/plugins/pytest_plugin.py:22-25](), [seleniumbase/plugins/driver_manager.py:67-142]()

For complete details on all supported patterns—including overriding `get_new_driver` and dynamic fixture resolution—see [Test Syntax Patterns and Formats](#5.2).

Sources: [help_docs/syntax_formats.md:40-118]()

## Context Managers (SB and DriverContext)

For running SeleniumBase code outside of traditional test runners (such as interactive interpreters, custom scripts, or automation tasks), SeleniumBase provides robust context managers and factory functions.

- **`SB()`**: Implemented in `seleniumbase/plugins/sb_manager.py`, this context manager handles full environment setup, logging, and automated cleanup.
- **`DriverContext()` & `Driver()`**: Implemented in `seleniumbase/plugins/driver_manager.py`, these provide direct access to an extended WebDriver instance without test runner constraints.

For usage examples and advanced parameterization, see [Context Managers (SB and DriverContext)](#5.3).

Sources: [seleniumbase/plugins/sb_manager.py:6-35](), [seleniumbase/plugins/driver_manager.py:44-70]()

## Behave BDD Integration

SeleniumBase supports Behavior-Driven Development (BDD) via the `behave` runner. Configuration parameters are passed using behave's `-D` option syntax, which are processed by `seleniumbase/behave/behave_sb.py`.

Pre-built step definitions and helper utilities allow Gherkin feature files to directly invoke SeleniumBase actions without writing boilerplate step implementations. For setup instructions (`environment.py`), step definitions, and running feature files, see [Behave BDD Integration](#5.4).

Sources: [seleniumbase/behave/behave_sb.py:1-115]()

## Nose Integration

For legacy workflows using `pynose` or `nosetests`, SeleniumBase provides the `SeleniumBrowser` plugin registered via `seleniumbase/plugins/selenium_plugin.py`. This plugin injects identical CLI arguments and lifecycle management as the pytest plugin.

For registration details and plugin options, see [Nose Integration](#5.5).

Sources: [seleniumbase/plugins/selenium_plugin.py:1-114]()

## Translated Tests (Multi-Language Support)

SeleniumBase includes a multi-language translation engine that maps framework methods and class names into ten different languages (including Chinese, Japanese, Spanish, French, German, Dutch, Italian, Portuguese, Russian, and Korean). 

The translation system uses `seleniumbase/translate/master_dict.py`, language-specific `BaseCase` subclasses, and the `sbase translate` CLI utility. For details, see [Translated Tests (Multi-Language Support)](#5.6).

Sources: [examples/translations/ReadMe.md:1-96]()

## Migration from Raw Selenium and Protractor

To assist teams adopting the framework, SeleniumBase provides migration utilities and conversion examples. These guides cover refactoring messy raw Selenium scripts, converting Protractor specs into SeleniumBase tests, and leveraging the Selenium IDE converter.

For step-by-step conversion instructions, see [Migration from Raw Selenium and Protractor](#5.7).

Sources: [examples/raw_parameter_script.py:1-19]()

---

# Page: Pytest Integration and Plugin System

# Pytest Integration and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/master_qa/pytest.ini](examples/master_qa/pytest.ini)
- [examples/migration/raw_selenium/pytest.ini](examples/migration/raw_selenium/pytest.ini)
- [examples/pytest.ini](examples/pytest.ini)
- [examples/rate_limiting_test.py](examples/rate_limiting_test.py)
- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [examples/sb_fixture_tests.py](examples/sb_fixture_tests.py)
- [examples/test_assert_elements.py](examples/test_assert_elements.py)
- [examples/test_canvas.py](examples/test_canvas.py)
- [examples/test_chromedriver.py](examples/test_chromedriver.py)
- [examples/test_override_driver.py](examples/test_override_driver.py)
- [examples/test_override_sb_fixture.py](examples/test_override_sb_fixture.py)
- [examples/test_request_sb_fixture.py](examples/test_request_sb_fixture.py)
- [examples/test_sb_fixture.py](examples/test_sb_fixture.py)
- [examples/test_usefixtures.py](examples/test_usefixtures.py)
- [examples/test_verify_chromedriver.py](examples/test_verify_chromedriver.py)
- [examples/translations/pytest.ini](examples/translations/pytest.ini)
- [pytest.ini](pytest.ini)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)

</details>



## Purpose and Scope

This document explains how SeleniumBase integrates with pytest through its plugin architecture. It covers the pytest plugin system, command-line option processing, test discovery, fixtures, configuration, and execution lifecycle management. For information about different test syntax formats (BaseCase inheritance, fixtures, context managers), see [Test Syntax Patterns and Formats](#5.2). For nose integration, see [Nose Integration](#5.5).

Sources: [seleniumbase/plugins/pytest_plugin.py:1-23](), [setup.py:350-364]()

---

## Plugin Architecture Overview

SeleniumBase registers its pytest plugin via the `pytest11` entry point in `setup.py` [setup.py:350-364](). The plugin module `seleniumbase.plugins.pytest_plugin` is loaded automatically when pytest starts. The module also sets `pytest_plugins = ["pytester"]` at the top level [seleniumbase/plugins/pytest_plugin.py:22](), which adds the `testdir` fixture for plugin testing.

### Plugin Registration Flow

**How `pytest_plugin.py` integrates with pytest**

```mermaid
graph TB
    SETUP["setup.py<br/>pytest11 entry_point<br/>setup.py:367"]
    PYTEST["pytest process"]
    PLUGIN_LOAD["seleniumbase.plugins.pytest_plugin<br/>loaded by pluggy"]
    PYTESTER["pytest_plugins=['pytester']<br/>seleniumbase/plugins/pytest_plugin.py:22<br/>adds testdir fixture"]
    ADDOPTION["pytest_addoption(parser)<br/>seleniumbase/plugins/pytest_plugin.py:25<br/>Register 100+ CLI options"]
    CONFIGURE["pytest_configure(config)<br/>Initialize sb_config<br/>Detect browser version"]
    COLLECT["Test Collection<br/>Discover BaseCase subclasses"]
    FIXTURE["@pytest.fixture sb(request)<br/>Provides BaseCase instance"]
    EXECUTE["BaseCase.setUp / tearDown<br/>Browser lifecycle"]

    SETUP --> PYTEST
    PYTEST --> PLUGIN_LOAD
    PLUGIN_LOAD --> PYTESTER
    PLUGIN_LOAD --> ADDOPTION
    ADDOPTION --> CONFIGURE
    CONFIGURE --> COLLECT
    COLLECT --> FIXTURE
    FIXTURE --> EXECUTE
```

Sources: [setup.py:350-364](), [seleniumbase/plugins/pytest_plugin.py:1-23]()

### Core Plugin Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `pytest_addoption` | [seleniumbase/plugins/pytest_plugin.py:25-135]() | Registers all command-line options |
| `pytest_configure` | [seleniumbase/plugins/pytest_plugin.py:1477-1550]() | Initializes global `sb_config`, detects browser version |
| `pytest_unconfigure` | [seleniumbase/plugins/pytest_plugin.py:1552-1603]() | Cleanup after test session |
| `sb` fixture | [seleniumbase/plugins/pytest_plugin.py:1606-1703]() | Provides `BaseCase` instance to tests |
| `pytest_runtest_setup` | [seleniumbase/plugins/pytest_plugin.py:1706-1760]() | Pre-test setup, session reuse logic |
| `pytest_runtest_teardown` | [seleniumbase/plugins/pytest_plugin.py:1762-1840]() | Post-test cleanup, artifact saving |
| `pytest_sessionfinish` | [seleniumbase/plugins/pytest_plugin.py:1842-1926]() | Final cleanup, dashboard finalization |

Sources: [seleniumbase/plugins/pytest_plugin.py:1-23]()

---

## Command-Line Options System

The plugin adds 100+ command-line options through the `pytest_addoption` function. These options control browser selection, execution modes, logging, reporting, and advanced features.

### Option Registration Architecture

**`pytest_addoption` call structure in `pytest_plugin.py`**

```mermaid
graph TB
    ADDOPTION["pytest_addoption(parser)<br/>seleniumbase/plugins/pytest_plugin.py:25"]
    GETGROUP["parser.getgroup('SeleniumBase')<br/>line 149"]

    subgraph "Browser Options"
        BROWSER["--browser<br/>dest=browser"]
        CHROME["--chrome<br/>dest=use_chrome"]
        EDGE["--edge<br/>dest=use_edge"]
        FIREFOX["--firefox<br/>dest=use_firefox"]
        CFT["--cft<br/>dest=use_cft"]
        CHS["--chs<br/>dest=use_chs"]
    end

    subgraph "Execution Modes"
        HEADLESS["--headless<br/>dest=headless"]
        DEMO["--demo<br/>dest=demo_mode"]
        SLOW["--slow<br/>dest=slow_mode"]
        UC["--uc / --undetected<br/>dest=undetected"]
        RECORDER["--recorder<br/>dest=recorder_mode"]
    end

    subgraph "Configuration"
        SETTINGS["--settings-file<br/>dest=settings_file"]
        ENV["--env<br/>dest=environment"]
        DATA["--data<br/>dest=data"]
        VARIABLES["--variables<br/>dest=variables"]
    end

    subgraph "Reporting"
        DASHBOARD["--dashboard<br/>dest=dashboard"]
        SCREENSHOT["--screenshot<br/>dest=save_screenshot"]
        ARCHIVELOGS["--archive-logs<br/>dest=archive_logs"]
    end

    subgraph "Script Discovery"
        ALLSCRIPTS["--all-scripts<br/>dest=all_scripts"]
    end

    ADDOPTION --> GETGROUP
    GETGROUP --> BROWSER
    GETGROUP --> CHROME
    GETGROUP --> EDGE
    GETGROUP --> FIREFOX
    GETGROUP --> CFT
    GETGROUP --> CHS
    GETGROUP --> HEADLESS
    GETGROUP --> DEMO
    GETGROUP --> SLOW
    GETGROUP --> UC
    GETGROUP --> RECORDER
    GETGROUP --> SETTINGS
    GETGROUP --> ENV
    GETGROUP --> DATA
    GETGROUP --> VARIABLES
    GETGROUP --> DASHBOARD
    GETGROUP --> SCREENSHOT
    GETGROUP --> ARCHIVELOGS
    GETGROUP --> ALLSCRIPTS
```

Sources: [seleniumbase/plugins/pytest_plugin.py:25-865]()

### Option Categories

The command-line options are organized into functional categories:

| Category | Option Examples | `dest` Attribute Examples |
|----------|----------------|--------------------------|
| Browser Selection | `--browser`, `--chrome`, `--edge`, `--firefox`, `--safari`, `--opera`, `--brave` | `browser`, `use_chrome`, `use_edge` [seleniumbase/plugins/pytest_plugin.py:27-35]() |
| Chrome Variants | `--cft`, `--chs`, `--use-chromium` | `use_cft`, `use_chs`, `use_chromium` [seleniumbase/plugins/pytest_plugin.py:36-38]() |
| Headless / Display | `--headless`, `--headless1`, `--headless2`, `--headed`, `--xvfb` | `headless`, `headless1`, `headed`, `xvfb` [seleniumbase/plugins/pytest_plugin.py:74-78]() |
| Execution Speed | `--demo`, `--slow`, `--demo-sleep=SECONDS`, `--highlights` | `demo_mode`, `slow_mode`, `demo_sleep` [seleniumbase/plugins/pytest_plugin.py:86-89]() |
| Proxy Configuration | `--proxy`, `--proxy-pac-url`, `--proxy-bypass-list`, `--multi-proxy` | `proxy_string`, `proxy_pac_url`, `multi_proxy` [seleniumbase/plugins/pytest_plugin.py:53-59]() |
| Mobile Emulation | `--mobile`, `--metrics`, `--agent` | `mobile_emulator`, `device_metrics`, `user_agent` [seleniumbase/plugins/pytest_plugin.py:60-62]() |
| Advanced Modes | `--uc`, `--wire`, `--recorder`, `--remote-debug`, `--log-cdp` | `undetected`, `use_wire`, `recorder_mode` [seleniumbase/plugins/pytest_plugin.py:98-111]() |
| Session Management | `--rs`, `--rcs`, `--crumbs`, `--reuse-session` | `reuse_session`, `reuse_class_session`, `crumbs` [seleniumbase/plugins/pytest_plugin.py:121-124]() |
| Reporting | `--dashboard`, `--screenshot`, `--no-screenshot` | `dashboard`, `save_screenshot` [seleniumbase/plugins/pytest_plugin.py:113-130]() |
| Logging | `--archive-logs`, `--archive-downloads` | `archive_logs`, `archive_downloads` [seleniumbase/plugins/pytest_plugin.py:83-84]() |
| Grid Integration | `--server`, `--port`, `--protocol`, `--cap-file`, `--cap-string` | `servername`, `port`, `protocol` [seleniumbase/plugins/pytest_plugin.py:48-52]() |
| Browser Configuration | `--chromium-arg`, `--firefox-arg`, `--extension-zip`, `--binary-location` | `chromium_arg`, `extension_zip`, `binary_location` [seleniumbase/plugins/pytest_plugin.py:63-69]() |
| Test Data | `--data`, `--var1`, `--var2`, `--var3`, `--variables`, `--env`, `--account` | `data`, `variables`, `environment`, `account` [seleniumbase/plugins/pytest_plugin.py:40-46]() |
| Script Discovery | `--all-scripts` | `all_scripts` [seleniumbase/plugins/pytest_plugin.py:856-864]() |

The `--all-scripts` flag allows `SB()`, `DriverContext()`, and `Driver()` scripts to be run when discovered during pytest collection, which otherwise would be skipped automatically [seleniumbase/plugins/pytest_plugin.py:856-864]().

Sources: [seleniumbase/plugins/pytest_plugin.py:25-865]()

---

## Test Discovery and Collection

SeleniumBase tests are discovered through pytest's standard test collection mechanism with additional logic to prevent non-test scripts from being collected as tests.

### Test Discovery Pattern

pytest discovers SeleniumBase tests based on configuration in `pytest.ini` [pytest.ini:20-22]():

1. **File naming:** `test_*.py`, `*_test.py`, `*_tests.py`, `*_suite.py`
2. **Class naming:** `Test*`, `*Test*`, `*Test`, `*Tests`, `*Suite`
3. **Method naming:** `test_*`

`SB()`, `Driver()`, and `DriverContext()` scripts are skipped during pytest collection unless `--all-scripts` is passed [seleniumbase/plugins/sb_manager.py:280-308](), [seleniumbase/plugins/driver_manager.py:250-275]().

**Test discovery flow**

```mermaid
graph TB
    START["pytest collection phase"]

    subgraph "File Collection"
        SCAN["Scan directories for test_*.py / *_test.py"]
        PYTEST_INI["Respect pytest.ini testpaths<br/>pytest.ini:20"]
    end

    subgraph "Class and Method Collection"
        IMPORT["Import test modules"]
        CHECK_CLASS["Find classes: BaseCase subclasses<br/>or unittest.TestCase subclasses<br/>pytest.ini:21"]
        METHODS["Find methods: test_* prefix<br/>pytest.ini:22"]
        PARAMETRIZE["Process @pytest.mark.parametrize"]
    end

    subgraph "Script Handling"
        SB_SCRIPTS["SB() / Driver() / DriverContext() scripts"]
        ALL_SCRIPTS_FLAG["--all-scripts flag set?"]
        SKIP["pytest.skip(allow_module_level=True)"]
        RUN["Include in collection"]
    end

    START --> SCAN
    SCAN --> PYTEST_INI
    PYTEST_INI --> IMPORT
    IMPORT --> CHECK_CLASS
    CHECK_CLASS --> METHODS
    METHODS --> PARAMETRIZE
    IMPORT --> SB_SCRIPTS
    SB_SCRIPTS --> ALL_SCRIPTS_FLAG
    ALL_SCRIPTS_FLAG -->|"No"| SKIP
    ALL_SCRIPTS_FLAG -->|"Yes"| RUN
```

Sources: [pytest.ini:20-22](), [seleniumbase/plugins/pytest_plugin.py:856-864](), [seleniumbase/plugins/sb_manager.py:280-308](), [seleniumbase/plugins/driver_manager.py:250-275]()

---

## Fixtures System

The SeleniumBase pytest plugin provides the `sb` fixture, which acts as the primary interface for tests that do not inherit from `BaseCase`.

### The `sb` Fixture

The `sb` fixture is a `function`-scoped pytest fixture defined in `pytest_plugin.py` [seleniumbase/plugins/pytest_plugin.py:1606-1703](). It instantiates a `BaseCase` object, copies all CLI option values from `request.config.option` onto it, and runs the standard lifecycle.

**`sb` fixture lifecycle**

```mermaid
graph TB
    FIXTURE_DEF["@pytest.fixture def sb(request)<br/>seleniumbase/plugins/pytest_plugin.py:1606"]

    subgraph "Fixture Setup"
        CREATE["sb = BaseCase('base')<br/>line 1616"]
        COPY_ATTRS["Copy request.config.option attrs<br/>browser, headless, demo_mode ...<br/>lines 1617-1701"]
        SETUP["sb.setUp()<br/>Launches browser via browser_launcher"]
    end

    subgraph "Test Execution"
        YIELD["yield sb<br/>test function receives BaseCase instance"]
        TEST["test function body<br/>sb.open(), sb.click(), sb.assert_text() ..."]
    end

    subgraph "Fixture Teardown"
        TEARDOWN["sb.tearDown()<br/>Saves artifacts on failure<br/>Quits driver"]
    end

    FIXTURE_DEF --> CREATE
    CREATE --> COPY_ATTRS
    COPY_ATTRS --> SETUP
    SETUP --> YIELD
    YIELD --> TEST
    TEST --> TEARDOWN
```

Sources: [seleniumbase/plugins/pytest_plugin.py:1606-1703]()

### Configuration Transfer

The `sb` fixture copies every CLI option value from `request.config.option` onto the `BaseCase` instance before calling `setUp()` [seleniumbase/plugins/pytest_plugin.py:1617-1701]().

**Config attribute transfer from `request.config.option` to `BaseCase` instance**

```mermaid
graph LR
    REQUEST["request.config.option<br/>argparse Namespace"]

    subgraph "Attributes Copied"
        BROWSER["option.browser -> sb.browser"]
        HEADLESS["option.headless -> sb.headless"]
        SLOW["option.slow_mode -> sb.slow_mode"]
        DEMO["option.demo_mode -> sb.demo_mode"]
        DATA["option.data -> sb.data"]
        VARS["option.variables -> sb.variables"]
        ENV["option.environment -> sb.environment"]
        DASHBOARD["option.dashboard -> sb.dashboard"]
        UC["option.undetected -> sb.undetectable"]
    end

    REQUEST --> BROWSER
    REQUEST --> HEADLESS
    REQUEST --> SLOW
    REQUEST --> DEMO
    REQUEST --> DATA
    REQUEST --> VARS
    REQUEST --> ENV
    REQUEST --> DASHBOARD
    REQUEST --> UC

    BROWSER --> SB_INSTANCE["Configured BaseCase instance<br/>ready for setUp()"]
    HEADLESS --> SB_INSTANCE
    SLOW --> SB_INSTANCE
    DEMO --> SB_INSTANCE
    DATA --> SB_INSTANCE
    VARS --> SB_INSTANCE
    ENV --> SB_INSTANCE
    DASHBOARD --> SB_INSTANCE
    UC --> SB_INSTANCE
```

Sources: [seleniumbase/plugins/pytest_plugin.py:1617-1701]()

---

## Pytest Hooks and Lifecycle

The plugin implements multiple pytest hooks to integrate with the test execution lifecycle.

### Hook Implementation Map

| Hook | Location | Purpose |
|------|----------|---------|
| `pytest_addoption` | [seleniumbase/plugins/pytest_plugin.py:25-135]() | Register all CLI options |
| `pytest_configure` | [seleniumbase/plugins/pytest_plugin.py:1477-1550]() | Initialize `sb_config`, detect browser version |
| `pytest_unconfigure` | [seleniumbase/plugins/pytest_plugin.py:1552-1603]() | Cleanup, finalize dashboard |
| `pytest_runtest_setup` | [seleniumbase/plugins/pytest_plugin.py:1706-1760]() | Pre-test session reuse logic (`--rs`, `--rcs`) |
| `pytest_runtest_teardown` | [seleniumbase/plugins/pytest_plugin.py:1762-1840]() | Save artifacts, handle logs |
| `pytest_sessionfinish` | [seleniumbase/plugins/pytest_plugin.py:1842-1926]() | Final cleanup, close dashboard |

Sources: [seleniumbase/plugins/pytest_plugin.py:25-1926]()

### Test Execution Lifecycle

```mermaid
graph TB
    START["Test Session Start"]
    
    CONFIGURE["pytest_configure<br/>Initialize sb_config<br/>Detect browser version<br/>Lines 1477-1550"]
    
    COLLECT["Test Collection<br/>Discover test methods"]
    
    RUNTEST_SETUP["pytest_runtest_setup<br/>Handle --rs session reuse<br/>Lines 1706-1760"]
    
    BASECASE_SETUP["BaseCase.setUp()<br/>Launch browser<br/>Initialize driver"]
    
    TEST_EXEC["Test Method Execution<br/>self.open(), self.click(), etc."]
    
    BASECASE_TEARDOWN["BaseCase.tearDown()<br/>Screenshots on failure<br/>Close browser"]
    
    RUNTEST_TEARDOWN["pytest_runtest_teardown<br/>Save logs and artifacts<br/>Lines 1762-1840"]
    
    SESSION_FINISH["pytest_sessionfinish<br/>Final cleanup<br/>Close dashboard<br/>Lines 1842-1926"]
    
    END["Test Session End"]
    
    START --> CONFIGURE
    CONFIGURE --> COLLECT
    COLLECT --> RUNTEST_SETUP
    RUNTEST_SETUP --> BASECASE_SETUP
    BASECASE_SETUP --> TEST_EXEC
    TEST_EXEC --> BASECASE_TEARDOWN
    BASECASE_TEARDOWN --> RUNTEST_TEARDOWN
    RUNTEST_TEARDOWN -.-> |"More tests"| RUNTEST_SETUP
    RUNTEST_TEARDOWN --> SESSION_FINISH
    SESSION_FINISH --> END
```

Sources: [seleniumbase/plugins/pytest_plugin.py:1477-1926]()

---

## Configuration via sb_config Module

The plugin uses the `seleniumbase.config` module (imported as `sb_config`) as a shared global state store [seleniumbase/plugins/pytest_plugin.py:8](). All major components read from it to get runtime configuration.

### Global Configuration Storage

**How `sb_config` connects `pytest_configure` to browser components**

```mermaid
graph TB
    PYTEST_CONFIGURE["pytest_configure(config)<br/>pytest_plugin.py:1477"]

    subgraph "seleniumbase.config sb_config"
        BROWSER_ATTR["sb_config.browser"]
        HEADLESS_ATTR["sb_config.headless"]
        DASHBOARD_ATTR["sb_config.dashboard"]
        MULTITHREADED_ATTR["sb_config._multithreaded"]
        PROXY_ATTR["sb_config.multi_proxy"]
        IS_PYTEST_ATTR["sb_config.is_pytest"]
        REUSE_SESSION_ATTR["sb_config.reuse_session"]
    end

    subgraph "Consumers"
        BASECASE["BaseCase.setUp()"]
        BROWSER_LAUNCHER["browser_launcher.py"]
        SB_MANAGER["sb_manager.py<br/>SB() context manager"]
        DRIVER_MANAGER["driver_manager.py<br/>Driver()"]
    end

    PYTEST_CONFIGURE --> BROWSER_ATTR
    PYTEST_CONFIGURE --> HEADLESS_ATTR
    PYTEST_CONFIGURE --> DASHBOARD_ATTR
    PYTEST_CONFIGURE --> MULTITHREADED_ATTR
    PYTEST_CONFIGURE --> PROXY_ATTR
    PYTEST_CONFIGURE --> IS_PYTEST_ATTR
    PYTEST_CONFIGURE --> REUSE_SESSION_ATTR

    BROWSER_ATTR --> BASECASE
    HEADLESS_ATTR --> BASECASE
    DASHBOARD_ATTR --> BASECASE
    MULTITHREADED_ATTR --> BROWSER_LAUNCHER
    PROXY_ATTR --> BROWSER_LAUNCHER
    IS_PYTEST_ATTR --> SB_MANAGER
    IS_PYTEST_ATTR --> DRIVER_MANAGER
```

Sources: [seleniumbase/plugins/pytest_plugin.py:1477-1550](), [seleniumbase/core/browser_launcher.py:26](), [seleniumbase/plugins/sb_manager.py:280-310](), [seleniumbase/plugins/driver_manager.py:250-275]()

---

## Summary

The SeleniumBase pytest plugin provides a comprehensive integration layer that:

1. **Extends pytest** with 100+ browser automation-specific command-line options [seleniumbase/plugins/pytest_plugin.py:25-865]().
2. **Manages test lifecycle** through pytest hooks (configure, setup, teardown, session finish) [seleniumbase/plugins/pytest_plugin.py:1477-1926]().
3. **Provides fixtures** like `sb` for test parameterization and BaseCase injection [seleniumbase/plugins/pytest_plugin.py:1606-1703]().
4. **Maintains configuration** through the `sb_config` global module [seleniumbase/plugins/pytest_plugin.py:8]().

Sources: [seleniumbase/plugins/pytest_plugin.py:1-1926](), [pytest.ini:1-47]()

---

# Page: Test Syntax Patterns and Formats

# Test Syntax Patterns and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/boilerplates/base_test_case.py](examples/boilerplates/base_test_case.py)
- [examples/boilerplates/boilerplate_test.py](examples/boilerplates/boilerplate_test.py)
- [examples/boilerplates/classic_obj_test.py](examples/boilerplates/classic_obj_test.py)
- [examples/boilerplates/page_objects.py](examples/boilerplates/page_objects.py)
- [examples/boilerplates/samples/file_parsing/parse_files.py](examples/boilerplates/samples/file_parsing/parse_files.py)
- [examples/boilerplates/samples/google_objects.py](examples/boilerplates/samples/google_objects.py)
- [examples/boilerplates/samples/google_test.py](examples/boilerplates/samples/google_test.py)
- [examples/boilerplates/samples/sb_swag_test.py](examples/boilerplates/samples/sb_swag_test.py)
- [examples/boilerplates/samples/swag_labs_test.py](examples/boilerplates/samples/swag_labs_test.py)
- [examples/boilerplates/samples/test_page_objects.py](examples/boilerplates/samples/test_page_objects.py)
- [examples/boilerplates/sb_fixture_test.py](examples/boilerplates/sb_fixture_test.py)
- [examples/offline_examples/test_request_fixture.py](examples/offline_examples/test_request_fixture.py)
- [examples/test_todomvc.py](examples/test_todomvc.py)
- [examples/translations/ReadMe.md](examples/translations/ReadMe.md)
- [help_docs/install_python_pip_git.md](help_docs/install_python_pip_git.md)
- [help_docs/mobile_testing.md](help_docs/mobile_testing.md)
- [help_docs/syntax_formats.md](help_docs/syntax_formats.md)
- [help_docs/translations.md](help_docs/translations.md)
- [help_docs/useful_grep_commands.md](help_docs/useful_grep_commands.md)
- [help_docs/virtualenv_instructions.md](help_docs/virtualenv_instructions.md)

</details>



This page documents all supported test writing styles, architectural patterns, and execution formats available in SeleniumBase [help_docs/syntax_formats.md:5-38](). The framework supports 25 distinct syntax formats ranging from classic unittest-style inheritance to modern pytest fixtures, context managers, Page Object Models, and multi-language translations [help_docs/syntax_formats.md:5-38]().

---

## Overview of Syntax Formats and Natural Language Mapping

SeleniumBase provides multiple abstractions to translate user intent into executable automation code across different testing runners and paradigms.

### Diagram: Natural Language to Code Entities (Inheritance & POM)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Test["\"Open Google and perform automated search\""]
    end

    subgraph "Code Entity Space"
        subgraph "BaseCase Pattern"
            BC_Class["BaseCase"]
            BC_Method["self.goto()"]
        end
        subgraph "Page Object Pattern"
            POM_Class["GooglePage"]
            POM_Method["do_search(sb, term)"]
        end
    end

    NL_Test --> BC_Class
    NL_Test --> POM_Class
    BC_Class --> BC_Method
    POM_Class --> POM_Method
```
Sources: [help_docs/syntax_formats.md:43-63](), [examples/boilerplates/samples/test_page_objects.py:6-27]()

### Diagram: Natural Language to Code Entities (Fixtures & Context Managers)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Run["\"Run test session using fixtures or context managers\""]
    end

    subgraph "Code Entity Space"
        subgraph "Pytest Fixture Pattern"
            Fix_Param["def test_example(sb)"]
            Fix_Call["sb.click()"]
        end
        subgraph "Context Manager Pattern"
            CM_Obj["SB()"]
            CM_Block["with SB() as sb:"]
        end
    end

    NL_Run --> Fix_Param
    NL_Run --> CM_Obj
    Fix_Param --> Fix_Call
    CM_Obj --> CM_Block
```
Sources: [help_docs/syntax_formats.md:117-130](), [help_docs/syntax_formats.md:31-36]()

---

## 1. BaseCase Inheritance

The primary format utilized throughout SeleniumBase examples involves inheriting from `seleniumbase.BaseCase` [help_docs/syntax_formats.md:43-47](). 

### Direct Inheritance
Test classes inherit directly from `BaseCase`, and test methods gain automatic browser provisioning and teardown via `setUp()` and `tearDown()` [help_docs/syntax_formats.md:45-47](). Execution can be triggered via `pytest` or directly using `BaseCase.main(__name__, __file__)` [help_docs/syntax_formats.md:47-51]().
- **Code Reference:** `examples/test_demo_site.py` [help_docs/syntax_formats.md:49-65]()

### Subclass Inheritance (Boilerplate)
Users can establish a custom base test class inheriting from `BaseCase` to customize lifecycle hooks, implement shared login routines, or handle custom failure logging [help_docs/syntax_formats.md:70-94]().
- **Lifecycle Hook Management:** Explicit calls to `super().setUp()` and `super().tearDown()` ensure proper driver allocation and cleanup [examples/boilerplates/base_test_case.py:9-23]().
- **Exception Checking:** Custom teardown logic can inspect `self.has_exception()` to execute conditional reporting [examples/boilerplates/base_test_case.py:15-20]().

Sources: [help_docs/syntax_formats.md:43-112](), [examples/boilerplates/base_test_case.py:1-49]()

---

## 2. The `sb` Pytest Fixture

For users preferring functional programming or non-class-based tests, SeleniumBase provides the `sb` pytest fixture [help_docs/syntax_formats.md:117-119]().

- **No Class Style:** `def test_example(sb):` allows direct execution of test steps using the fixture argument [help_docs/syntax_formats.md:117-119]().
- **In Class Style:** `class MyTests: def test_it(self, sb):` organizes tests inside standard Python classes without inheriting `BaseCase` [help_docs/syntax_formats.md:14-15]().
- **Request Fixture Pattern:** Utilizing `request.getfixturevalue("sb")` allows dynamic or conditional acquisition of the `sb` fixture inside lower-level helpers or parameterized wrappers [help_docs/syntax_formats.md:18-19]().

Sources: [help_docs/syntax_formats.md:117-125](), [examples/offline_examples/test_request_fixture.py:1-26]()

---

## 3. Page Object Model (POM) Patterns

SeleniumBase supports structured decoupling of selectors and actions from test scripts through multiple Page Object formats [help_docs/syntax_formats.md:17-18]().

- **Static Selectors:** Dedicated selector container classes storing string locators (e.g., `HomePage.search_box`) [examples/boilerplates/samples/google_objects.py:4-11]().
- **Action Classes:** Classes containing methods that accept `sb` (or `self`) to perform multi-step user actions against specific pages [examples/boilerplates/samples/test_page_objects.py:6-27]().
- **Hybrid Boilerplate Integration:** Combining custom base test case classes with page object instances [examples/boilerplates/samples/google_test.py:1-27]().

Sources: [examples/boilerplates/samples/google_test.py:1-27](), [examples/boilerplates/samples/google_objects.py:1-11](), [examples/boilerplates/samples/test_page_objects.py:1-53]()

---

## 4. Driver Overriding and Dynamic Configuration

Tests can override or re-instantiate WebDriver instances mid-test using `self.get_new_driver()` [examples/boilerplates/samples/google_test.py:17-17]().

- **Use Cases:** Switching operational modes dynamically, such as activating Undetectable Chrome (`undetectable=True`) or toggling mobile device emulation [examples/boilerplates/samples/google_test.py:16-17]().
- **Implementation:** Invoking `self.get_new_driver()` closes the existing browser session safely and instantiates a new driver object with updated parameters [examples/boilerplates/samples/google_test.py:17-17]().

Sources: [examples/boilerplates/samples/google_test.py:10-18](), [examples/boilerplates/samples/test_page_objects.py:40-44]()

---

## 5. Specialized Formats and Integrations

### Parameterized Testing
Integrating with the `parameterized` package allows executing single test definitions across multiple data sets or frameworks [examples/test_todomvc.py:1-17]().
- **Decorator Usage:** `@parameterized.expand([...])` passes dataset tuples into test method arguments [examples/test_todomvc.py:16-17]().

### Translated Tests
SeleniumBase supports multi-language test definitions across 10 languages (including Chinese, Japanese, French, Spanish, etc.) by importing localized `BaseCase` aliases (e.g., `硒测试用例` or `セレニウムテストケース`) [examples/translations/ReadMe.md:7-36]().
- **CLI Translation Tool:** The `seleniumbase translate` command-line utility translates test files between supported languages and formats [examples/translations/ReadMe.md:51-96]().

### Context Managers and Mobile Mode
- **Python Context Manager:** Using `with SB() as sb:` allows running SeleniumBase automation scripts outside of standard test runners [help_docs/syntax_formats.md:32-33]().
- **Mobile Mode:** Instantiating `Driver(mobile=True)` or passing `--mobile` executes tests within Chrome's mobile device emulator [help_docs/mobile_testing.md:5-67]().

Sources: [examples/test_todomvc.py:1-38](), [examples/translations/ReadMe.md:1-100](), [help_docs/mobile_testing.md:1-77]()

---

# Page: Context Managers (SB and DriverContext)

# Context Managers (SB and DriverContext)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/raw_cdp_clearcote.py](examples/cdp_mode/raw_cdp_clearcote.py)
- [examples/cdp_mode/raw_cdp_immoscout.py](examples/cdp_mode/raw_cdp_immoscout.py)
- [examples/cdp_mode/raw_hilton.py](examples/cdp_mode/raw_hilton.py)
- [examples/presenter/ua_presentation_4.py](examples/presenter/ua_presentation_4.py)
- [examples/raw_ahrefs.py](examples/raw_ahrefs.py)
- [examples/raw_driver_manager.py](examples/raw_driver_manager.py)
- [examples/raw_google.py](examples/raw_google.py)
- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [examples/raw_sb.py](examples/raw_sb.py)
- [examples/raw_test_scripts.py](examples/raw_test_scripts.py)
- [seleniumbase/behave/behave_sb.py](seleniumbase/behave/behave_sb.py)
- [seleniumbase/core/browser_launcher.py](seleniumbase/core/browser_launcher.py)
- [seleniumbase/fixtures/base_case.py](seleniumbase/fixtures/base_case.py)
- [seleniumbase/fixtures/constants.py](seleniumbase/fixtures/constants.py)
- [seleniumbase/plugins/driver_manager.py](seleniumbase/plugins/driver_manager.py)
- [seleniumbase/plugins/pytest_plugin.py](seleniumbase/plugins/pytest_plugin.py)
- [seleniumbase/plugins/sb_manager.py](seleniumbase/plugins/sb_manager.py)
- [seleniumbase/plugins/selenium_plugin.py](seleniumbase/plugins/selenium_plugin.py)

</details>



This page covers the `SB()` context manager and the `DriverContext` / `Driver()` interfaces, which are the primary ways to use SeleniumBase outside of a test runner such as pytest, behave, or nose. These interfaces allow scripting with a plain `python` command or from an interactive interpreter.

For the pytest-specific `sb` fixture and `BaseCase` class inheritance patterns, see [Test Syntax Patterns and Formats](#5.2). For behave integration, see [Behave BDD Integration](#5.4). For the underlying browser launch mechanics, see [Browser Launcher and Driver Management](#4.1).

---

## Overview

SeleniumBase provides two distinct abstractions for use outside of a test runner:

| Interface | Source File | Returns | Level |
|---|---|---|---|
| `SB()` | [seleniumbase/plugins/sb_manager.py:33-120]() | `BaseCase` instance | High — full SeleniumBase API |
| `DriverContext()` | [seleniumbase/plugins/driver_manager.py:44-64]() | `sb_driver.DriverMethods` | Mid — extended WebDriver |
| `Driver()` | [seleniumbase/plugins/driver_manager.py:67-142]() | `sb_driver.DriverMethods` | Mid — extended WebDriver |

All three are exported from the top-level `seleniumbase` package [seleniumbase/__init__.py]() and can be imported with `from seleniumbase import SB`, `from seleniumbase import DriverContext`, or `from seleniumbase import Driver`.

Sources: [seleniumbase/plugins/sb_manager.py:33-120](), [seleniumbase/plugins/driver_manager.py:44-142]()

---

## `SB()` Context Manager

### What It Is

`SB` is a `@contextmanager`-decorated generator function defined in [seleniumbase/plugins/sb_manager.py:33-120](). It yields a `BaseCase` instance, giving access to the full SeleniumBase high-level API (`sb.open()`, `sb.click()`, `sb.assert_text()`, etc.) within a `with` block. The browser is launched at entry and shut down at exit.

### Lifecycle

**SB() Execution Lifecycle**

```mermaid
flowchart TD
    A["with SB(...) as sb:"] --> B["SB generator starts"]
    B --> C["existing_runner check\n(pytest/behave/nosetest detection)"]
    C --> D{"existing runner?"}
    D -- "Yes, not _context_of_runner" --> E["pytest.skip or Exception raised"]
    D -- "No / allowed" --> F["BaseCase instance created\nwith setUp()"]
    F --> G["browser_launcher opens browser"]
    G --> H["yield sb to 'with' block"]
    H --> I["User automation code runs"]
    I --> J["'with' block exits normally or with exception"]
    J --> K["tearDown() called"]
    K --> L["Browser quits"]
    K --> M["Logs and screenshots saved\n(if test=True)"]
```

Sources: [seleniumbase/plugins/sb_manager.py:33-120]()

### Test Mode

`SB()` accepts a `test` parameter [seleniumbase/plugins/sb_manager.py:34]() that activates a dedicated output and logging mode. When `test=True`:

- Standard output is produced for pass/fail results.
- Failure artifacts (screenshots, page source, `basic_test_info.txt`) are saved to `latest_logs/`.
- By default, execution continues after an assertion failure (soft-fail mode).
- Setting `raise_test_failure=True` (or `rtf=True`) [seleniumbase/plugins/sb_manager.py:35-36]() causes an immediate exception on the first failure.

When `test=False` (the default), no logging or special output occurs — the `SB()` block behaves like a plain automation script.

Sources: [seleniumbase/plugins/sb_manager.py:33-120]()

### Runner Detection and `--all-scripts`

`SB()` detects whether it is running inside an existing test runner by inspecting `sb_config.is_pytest`, `sb_config.is_behave`, and `sb_config.is_nosetest` [seleniumbase/plugins/sb_manager.py:33-120]().

- **Under pytest (without `--all-scripts`):** The `SB()` block issues a `pytest.skip()` at module level, preventing the script from being collected as a test. A message is printed: `Skipping SB() script. (Use python, not pytest)`.
- **Under pytest with `--all-scripts`:** The skip is suppressed, and the script runs. This flag is defined in [seleniumbase/plugins/pytest_plugin.py:25-115]().
- **Under behave or nosetest:** An exception is raised to warn the user.
- **Under plain `python`:** Runs normally with no interference.

Sources: [seleniumbase/plugins/sb_manager.py:33-120](), [seleniumbase/plugins/pytest_plugin.py:25-115]()

### Parameters

`SB()` accepts a large set of keyword-only parameters [seleniumbase/plugins/sb_manager.py:33-120](). All default to `None` (meaning "use framework default"). Key parameters include:

**Browser and Detection Evasion**
- `browser`: Choose from "chrome", "edge", "firefox", or "safari" [seleniumbase/plugins/sb_manager.py:37]().
- `uc` / `undetectable`: Use UC Mode to evade bot detection [seleniumbase/plugins/sb_manager.py:59, 113]().
- `headless`, `headless1`, `headless2`: Headless mode variations [seleniumbase/plugins/sb_manager.py:38-40]().

**Scripting Data**
- `data`, `var1`, `var2`, `var3`, `variables`: Extra test data accessible via `sb` [seleniumbase/plugins/sb_manager.py:99-103]().
- `environment` / `env`: Set the test environment label [seleniumbase/plugins/sb_manager.py:105]().

Sources: [seleniumbase/plugins/sb_manager.py:33-120]()

---

## `DriverContext` and `Driver()`

### What They Are

`DriverContext` is a class defined in [seleniumbase/plugins/driver_manager.py:44-64](). It wraps `Driver()` in a context manager protocol, calling `driver.quit()` in its `__exit__` method [seleniumbase/plugins/driver_manager.py:51-64]().

`Driver` is a plain function defined in [seleniumbase/plugins/driver_manager.py:67-142]() that configures and returns an `sb_driver.DriverMethods` instance [seleniumbase/plugins/driver_manager.py:142](). `DriverMethods` is an extended WebDriver: it provides standard Selenium methods plus additional convenience methods from `seleniumbase/core/sb_driver.py`.

Sources: [seleniumbase/plugins/driver_manager.py:44-142]()

### Lifecycle

**DriverContext and Driver Execution Lifecycle**

```mermaid
flowchart TD
    A["with DriverContext(...) as driver:"] --> B["DriverContext.__init__ called"]
    B --> C["Driver() called with same kwargs"]
    C --> D["sb_driver module configures browser options"]
    D --> E["browser_launcher launches browser"]
    E --> F["DriverMethods instance created"]
    F --> G["__enter__ returns driver to 'with' block"]
    G --> H["User code runs\n(driver.get, driver.find_element, etc.)"]
    H --> I["'with' block exits"]
    I --> J["__exit__ calls driver.quit()"]

    K["driver = Driver(...)"] --> C
    K --> L["User calls driver.get, etc."]
    L --> M["User manually calls driver.quit()"]
```

Sources: [seleniumbase/plugins/driver_manager.py:44-142]()

---

## Comparison: `SB()` vs `DriverContext()` / `Driver()`

```mermaid
graph TB
    subgraph "High Level"
        SB["SB()\nsb_manager.py"]
        BC["BaseCase\nseleniumbase/fixtures/base_case.py"]
        SB -->|"yields"| BC
    end
    subgraph "Mid Level"
        DC["DriverContext()\ndriver_manager.py"]
        DR["Driver()\ndriver_manager.py"]
        DM["sb_driver.DriverMethods\nseleniumbase/core/sb_driver.py"]
        DC -->|"wraps"| DR
        DR -->|"returns"| DM
    end
    subgraph "Foundation"
        BL["browser_launcher.py"]
        WD["Selenium WebDriver"]
        BL --> WD
    end
    BC --> BL
    DM --> BL
```

| Aspect | `SB()` | `DriverContext()` / `Driver()` |
|---|---|---|
| Returns | `BaseCase` instance | `sb_driver.DriverMethods` instance |
| Full SB API | Yes (`sb.open()`, `sb.click()`, etc.) | No — extended WebDriver only |
| Auto-teardown | Yes, via `BaseCase.tearDown()` | `DriverContext` only, via `driver.quit()` |
| Logging | Yes, when `test=True` | No |
| Usage idiom | `with SB(...) as sb:` | `with DriverContext(...) as driver:` |

Sources: [seleniumbase/plugins/sb_manager.py:33-120](), [seleniumbase/plugins/driver_manager.py:44-142](), [seleniumbase/fixtures/base_case.py:110-118]()

---

## Module and Import Relationships

**Code Entity Map: SB, DriverContext, Driver**

```mermaid
graph LR
    PKG["seleniumbase"]
    PKG -->|"exports SB"| SBM["SB\nsb_manager.py"]
    PKG -->|"exports DriverContext"| DCM["DriverContext\ndriver_manager.py"]
    PKG -->|"exports Driver"| DRM["Driver\ndriver_manager.py"]
    SBM -->|"instantiates"| BCLS["BaseCase\nbase_case.py"]
    BCLS -->|"calls"| SU["BaseCase.setUp()"]
    BCLS -->|"calls"| TD["BaseCase.tearDown()"]
    DCM -->|"delegates to"| DRM
    DRM -->|"returns"| SBDR["sb_driver.DriverMethods\nsb_driver.py"]
    SU -->|"calls"| BL["browser_launcher.get_driver()\nbrowser_launcher.py"]
    SBDR -->|"calls"| BL
```

Sources: [seleniumbase/plugins/sb_manager.py:33-120](), [seleniumbase/plugins/driver_manager.py:44-142](), [seleniumbase/fixtures/base_case.py:110-118]()

---

## Behavior Under Test Runners

`SB()` has explicit logic to detect and respond to active test runners [seleniumbase/plugins/sb_manager.py:33-120]():

| Context | Behavior |
|---|---|
| `python script.py` | Runs normally |
| `pytest` (default) | `pytest.skip()` called; script is skipped [seleniumbase/plugins/sb_manager.py:33-120]() |
| `pytest --all-scripts` | Skip suppressed; script runs |
| Inside behave | Exception raised with usage guidance [seleniumbase/plugins/sb_manager.py:33-120]() |

`DriverContext` and `Driver()` do not contain runner-detection logic and can be called from any context.

Sources: [seleniumbase/plugins/sb_manager.py:33-120]()

---

## Usage Without a Context Manager

`Driver()` can be used without a `with` block, but cleanup must be handled manually by calling `driver.quit()` [seleniumbase/plugins/driver_manager.py:67-142]().

If you need fine-grained control over `BaseCase` lifecycle without the context manager, the older approach of manually constructing a `BaseCase` and calling `setUp()` / `tearDown()` directly is shown in [examples/raw_parameter_script.py:34-146](), though the file itself notes that `SB()` and `Driver()` make this approach obsolete [examples/raw_parameter_script.py:10]().

Sources: [seleniumbase/plugins/driver_manager.py:67-142](), [examples/raw_parameter_script.py:1-146]()

---

# Page: Behave BDD Integration

# Behave BDD Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/behave_bdd/ReadMe.md](examples/behave_bdd/ReadMe.md)
- [examples/capabilities/ReadMe.md](examples/capabilities/ReadMe.md)
- [examples/master_qa/ReadMe.md](examples/master_qa/ReadMe.md)
- [help_docs/desired_capabilities.md](help_docs/desired_capabilities.md)
- [help_docs/happy_customers.md](help_docs/happy_customers.md)
- [integrations/behave/ReadMe.md](integrations/behave/ReadMe.md)
- [sbase/steps.py](sbase/steps.py)
- [seleniumbase/behave/behave_helper.py](seleniumbase/behave/behave_helper.py)
- [seleniumbase/console_scripts/sb_behave_gui.py](seleniumbase/console_scripts/sb_behave_gui.py)
- [seleniumbase/console_scripts/sb_caseplans.py](seleniumbase/console_scripts/sb_caseplans.py)
- [seleniumbase/console_scripts/sb_commander.py](seleniumbase/console_scripts/sb_commander.py)
- [seleniumbase/core/recorder_helper.py](seleniumbase/core/recorder_helper.py)
- [seleniumbase/extensions/recorder.zip](seleniumbase/extensions/recorder.zip)
- [seleniumbase/js_code/active_css_js.py](seleniumbase/js_code/active_css_js.py)
- [seleniumbase/js_code/recorder_js.py](seleniumbase/js_code/recorder_js.py)
- [seleniumbase/masterqa/ReadMe.md](seleniumbase/masterqa/ReadMe.md)
- [seleniumbase/utilities/selenium_grid/ReadMe.md](seleniumbase/utilities/selenium_grid/ReadMe.md)

</details>



## Purpose and Scope

This document describes SeleniumBase's integration with the Behave BDD (Behavior-Driven Development) framework, which enables writing tests in Gherkin syntax and executing them with SeleniumBase's automation capabilities. The integration allows teams to write human-readable test scenarios in `.feature` files and implement the corresponding automation steps using SeleniumBase's `BaseCase` methods.

For information about other test execution patterns, see [Test Syntax Patterns and Formats](#5.2). For pytest-specific integration, see [Pytest Integration and Plugin System](#5.1).

---

## Integration Architecture

SeleniumBase's Behave integration connects the Behave test runner to SeleniumBase's core framework through the `behave_sb` module.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Behave Test Runner"
        BEHAVE["behave CLI"]
        FEATURE[".feature Files<br/>(Gherkin Scenarios)"]
        BEHAVE --> FEATURE
    end
    
    subgraph "SeleniumBase Behave Integration"
        ENV["features/environment.py<br/>Lifecycle Hook Imports"]
        BEHAVE_SB["seleniumbase.behave.behave_sb<br/>[seleniumbase/behave/behave_sb.py:1-1072]()"]
        STEPS_DIR["features/steps/*.py<br/>Step Definitions"]
        PRE_STEPS["sbase.steps<br/>[sbase/steps.py:1-1216]()"]
        
        ENV --> BEHAVE_SB
        STEPS_DIR --> PRE_STEPS
    end
    
    subgraph "SeleniumBase Core"
        BASECASE["BaseCase Class<br/>[seleniumbase/fixtures/base_case.py]()"]
        BROWSER_LAUNCHER["browser_launcher.py<br/>[seleniumbase/core/browser_launcher.py]()"]
        
        BASECASE --> BROWSER_LAUNCHER
    end
    
    subgraph "Test Execution Context"
        CONTEXT["context Object<br/>(Behave Context)"]
        CONTEXT_SB["context.sb<br/>(BaseCase Instance)"]
        CONTEXT_CONFIG["context.config<br/>(userdata: -D options)"]
        
        CONTEXT --> CONTEXT_SB
        CONTEXT --> CONTEXT_CONFIG
    end
    
    FEATURE --> ENV
    ENV --> CONTEXT
    BEHAVE_SB --> BASECASE
    STEPS_DIR --> CONTEXT
    CONTEXT_SB --> BASECASE
```

Sources: `[seleniumbase/behave/behave_sb.py:1-1072]()`, `[examples/behave_bdd/ReadMe.md]`, `[sbase/steps.py:1-1216]()`

### Code Entity Mapping

```mermaid
graph TB
    subgraph "behave_sb Module Functions"
        SET_BASE["behave_sb.set_base_class()<br/>[seleniumbase/behave/behave_sb.py:129-137]()"]
        GET_SB["behave_sb.get_configured_sb()<br/>[seleniumbase/behave/behave_sb.py:140-256]()"]
        PARSE["Option Parsing<br/>[seleniumbase/behave/behave_sb.py:268-1072]()"]
    end
    
    subgraph "Global State Storage"
        SB_CONFIG["sb_config Module<br/>[seleniumbase/config/__init__.py]()"]
        BASE_CLASS_VAR["sb_config.__base_class<br/>Stores BaseCase or subclass"]
    end
    
    subgraph "BaseCase Instance Attributes"
        BROWSER["sb.browser<br/>[seleniumbase/behave/behave_sb.py:149]()"]
        IS_BEHAVE["sb.is_behave = True<br/>[seleniumbase/behave/behave_sb.py:150]()"]
        HEADLESS["sb.headless<br/>[seleniumbase/behave/behave_sb.py:151]()"]
        MORE_ATTRS["~72 more attributes<br/>[seleniumbase/behave/behave_sb.py:152-256]()"]
    end
    
    subgraph "Command-Line Processing"
        USERDATA["context.config.userdata<br/>Dictionary of -D options"]
        OPTION_LOOP["for key in userdata.keys()<br/>[seleniumbase/behave/behave_sb.py:270]()"]
        CONDITIONAL["if low_key == 'browser'<br/>[seleniumbase/behave/behave_sb.py:278]()"]
    end
    
    SET_BASE --> BASE_CLASS_VAR
    GET_SB --> BASE_CLASS_VAR
    GET_SB --> BROWSER
    GET_SB --> IS_BEHAVE
    GET_SB --> HEADLESS
    GET_SB --> MORE_ATTRS
    
    PARSE --> USERDATA
    USERDATA --> OPTION_LOOP
    OPTION_LOOP --> CONDITIONAL
    CONDITIONAL --> BROWSER
```

Sources: `[seleniumbase/behave/behave_sb.py:129-1072]()`

---

## Core Components

### behave_sb Module

The `seleniumbase/behave/behave_sb.py` module provides the bridge between Behave's lifecycle hooks and SeleniumBase's `BaseCase` class. It manages configuration, test setup, teardown, and context initialization.

#### Core Module Functions

| Function | Location | Purpose | Parameters |
|----------|----------|---------|------------|
| `set_base_class(base_class)` | `[seleniumbase/behave/behave_sb.py:129-137]()` | Store custom `BaseCase` subclass to use | `base_class`: `BaseCase` or subclass |
| `get_configured_sb(context)` | `[seleniumbase/behave/behave_sb.py:140-256]()` | Create and configure `BaseCase` instance | `context`: Behave context object |

#### Default Attribute Configuration

When `get_configured_sb()` creates a `BaseCase` instance, it initializes these attributes `[seleniumbase/behave/behave_sb.py:148-256]()`:

| Attribute Category | Example Attributes | Default Values |
|-------------------|-------------------|----------------|
| Browser | `sb.browser`, `sb.headless`, `sb.headed` | `"chrome"`, `False`, `False` |
| Environment | `sb.environment`, `sb.env`, `sb.is_behave` | `"test"`, `"test"`, `True` |
| Advanced | `sb.undetectable`, `sb.uc_cdp_events`, `sb.use_wire` | `False`, `False`, `False` |
| Logging | `sb.dashboard`, `sb.archive_logs` | `False`, `False` |

Sources: `[seleniumbase/behave/behave_sb.py:148-256]()`

### Environment Setup

The `features/environment.py` file is the entry point for Behave integration. It configures SeleniumBase and defines lifecycle hooks.

#### Typical environment.py Structure

```python
from seleniumbase import BaseCase
from seleniumbase.behave import behave_sb

# Configure which BaseCase class to use (can be custom subclass)
behave_sb.set_base_class(BaseCase)

# Import lifecycle hooks
from seleniumbase.behave.behave_sb import before_all  # noqa
from seleniumbase.behave.behave_sb import before_feature  # noqa
from seleniumbase.behave.behave_sb import before_scenario  # noqa
from seleniumbase.behave.behave_sb import before_step  # noqa
from seleniumbase.behave.behave_sb import after_step  # noqa
from seleniumbase.behave.behave_sb import after_scenario  # noqa
from seleniumbase.behave.behave_sb import after_feature  # noqa
from seleniumbase.behave.behave_sb import after_all  # noqa
```

Sources: `[examples/behave_bdd/ReadMe.md]`, `[integrations/behave/ReadMe.md]`

---

## Pre-built Step Definitions

SeleniumBase includes a comprehensive library of pre-made Behave steps in `sbase/steps.py`. These steps allow users to write Gherkin scenarios without writing custom Python step definitions for standard automation tasks.

### Step Implementation Logic

Steps in `sbase/steps.py` typically follow this pattern `[sbase/steps.py:22-24]()`:
1. Access the SeleniumBase instance via `context.sb`.
2. Normalize input text (handling escapes for newlines/tabs) using `normalize_text()` `[sbase/steps.py:4-7]()`.
3. Call the corresponding `BaseCase` method.

### Available Step Categories

| Category | Example Step Definitions | Code Pointer |
|----------|--------------------------|--------------|
| Navigation | `Open '{url}'`, `User goes to '{url}'` | `[sbase/steps.py:10-22]()` |
| Interaction | `Click '{selector}'`, `Type '{text}' into '{selector}'` | `[sbase/steps.py:27-76]()` |
| Assertions | `Assert element '{selector}'`, `Assert text '{text}'` | `[sbase/steps.py:120-151]()` |
| Visuals | `Highlight '{selector}'`, `Save screenshot to logs` | `[sbase/steps.py:184-239]()` |
| Advanced | `Do MFA '{code}' into '{selector}'`, `Clear Local Storage` | `[sbase/steps.py:322-678]()` |

Sources: `[sbase/steps.py:1-1216]()`

---

## Recorder Integration (Gherkin Generation)

The SeleniumBase Recorder can automatically generate Gherkin-formatted code from browser interactions. This is handled by `seleniumbase/behave/behave_helper.py`.

### Gherkin Generation Logic

The `generate_gherkin(srt_actions)` function translates recorded actions into Gherkin steps `[seleniumbase/behave/behave_helper.py:4-155]()`:

```mermaid
graph LR
    subgraph "Recorder Action [recorder_js.py]"
        ACT["action[0] == 'click'"]
        SEL["action[1] == '#submit'"]
    end
    
    subgraph "Behave Helper [behave_helper.py]"
        GEN["generate_gherkin()"]
    end
    
    subgraph "Output Gherkin"
        GHERK["'Click \"#submit\"'"]
    end
    
    ACT --> GEN
    SEL --> GEN
    GEN --> GHERK
```

Sources: `[seleniumbase/behave/behave_helper.py:4-155]()`, `[seleniumbase/js_code/recorder_js.py:122-189]()`

---

## Running Feature Files

### Command-Line Execution

Behave tests are executed using the `behave` command, passing SeleniumBase options via the `-D` (userdata) flag.

```bash
# Run a feature with the dashboard enabled
behave features/realworld.feature -T -D dashboard -k
```

### Behave-GUI

SeleniumBase provides a visual tkinter-based interface (`seleniumbase/console_scripts/sb_behave_gui.py`) for running Behave tests:

```bash
# Launch the Behave GUI
sbase behave-gui
```

The GUI allows users to select features/scenarios, configure browser settings (`-D edge`, `-D firefox`, `-D safari`), choose session reuse modes (`-D rs`, `-D rcs`), and view execution logs.

Sources: `[seleniumbase/console_scripts/sb_behave_gui.py:1-214]()`, `[examples/behave_bdd/ReadMe.md]`

---

## MasterQA BDD Support

SeleniumBase also supports hybrid manual/automated testing within Behave via the `MasterQA` class. When used with Behave, manual verification steps can be included in Gherkin scenarios.

```python
# features/environment.py
from seleniumbase import MasterQA
from seleniumbase.behave import behave_sb
behave_sb.set_base_class(MasterQA)
```

This allows using `self.verify()` within custom step definitions to prompt for human input during a BDD run `[seleniumbase/masterqa/ReadMe.md:12-24]()`.

Sources: `[seleniumbase/masterqa/ReadMe.md:1-58]()`, `[examples/master_qa/ReadMe.md]`

---

# Page: Nose Integration

# Nose Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents SeleniumBase's integration with the `pynose` test runner (a maintained fork of the original `nose` package). SeleniumBase registers seven plugins via entry points declared in `setup.py` [setup.py:79-158](). These plugins extend `pynose` / `nosetests` with browser automation lifecycle management, failure artifact collection, HTML report generation, database reporting, and S3 log uploading.

Sources: [setup.py:79-158](), [seleniumbase/plugins/base_plugin.py:1-40]()

---

## Overview and Plugin Registration

SeleniumBase registers seven distinct plugins under the `nose.plugins` entry point group [setup.py:79-158](). Each plugin class inherits from `nose.plugins.Plugin` [seleniumbase/plugins/base_plugin.py:20]() and hooks into various phases of the `pynose` test execution lifecycle.

### Plugin Registration Architecture

```mermaid
flowchart LR
    sub2[""Natural Language Space: Entry Points""] --> CodeSpace[""Code Entity Space: Plugin Classes""]
    CodeSpace --> BP["base_plugin.py:Base"]
    CodeSpace --> SP["selenium_plugin.py:SeleniumBrowser"]
    CodeSpace --> PS["page_source.py:PageSource"]
    CodeSpace --> SS["screen_shots.py:ScreenShots"]
    CodeSpace --> TI["basic_test_info.py:BasicTestInfo"]
    CodeSpace --> DB["db_reporting_plugin.py:DBReporting"]
    CodeSpace --> S3["s3_logging_plugin.py:S3Logging"]
```
*Diagram 1: Bridging entry point names to underlying Python classes in `seleniumbase/plugins`.*

Sources: [setup.py:79-158](), [seleniumbase/plugins/base_plugin.py:20]()

---

## Plugin Reference

### `Base` — `testing_base`

**File:** [seleniumbase/plugins/base_plugin.py:20-40]()  
**Activation:** `--with-testing_base` (Enabled by default) [seleniumbase/plugins/base_plugin.py:39]()

The primary orchestration plugin. It injects command-line option values into the test object before each test, manages log directory preparation, and signals nose-mode to the rest of the framework.

#### Command-Line Options Added

| Flag | Destination Attribute | Default | Accessible In Tests As |
|---|---|---|---|
| `--env` | `environment` | `test` | `self.env`, `self.environment` [seleniumbase/plugins/base_plugin.py:44-77]() |
| `--account` | `account` | `None` | `self.account` [seleniumbase/plugins/base_plugin.py:78-84]() |
| `--data` | `data` | `None` | `self.data` [seleniumbase/plugins/base_plugin.py:85-90]() |
| `--variables` | `variables` | `None` | `self.variables` [seleniumbase/plugins/base_plugin.py:110-123]() |

Sources: [seleniumbase/plugins/base_plugin.py:41-168]()

---

### `SeleniumBrowser` — `selenium`

**File:** `seleniumbase/plugins/selenium_plugin.py`  
**Activation:** `--with-selenium`

Manages the WebDriver lifecycle for nose-based tests. It handles browser selection (`--browser`), headless mode, and driver startup/teardown.

Sources: [seleniumbase/plugins/base_plugin.py:1-40]()

---

### `PageSource` — `page_source`

**File:** `seleniumbase/plugins/page_source.py`  
**Activation:** `--with-page_source`

Captures the rendered HTML source of the page on test failure or error. It utilizes `log_helper` [seleniumbase/core/log_helper.py:1-20]() to resolve domain base URLs and writes the source to the test's log directory.

Sources: [seleniumbase/core/log_helper.py:1-20]()

---

### `ScreenShots` — `screen_shots`

**File:** `seleniumbase/plugins/screen_shots.py`  
**Activation:** `--with-screen_shots`

Captures a browser screenshot on test failure or error. It saves binary PNG data using `log_screenshot()` [seleniumbase/core/log_helper.py:22-53]().

Sources: [seleniumbase/core/log_helper.py:22-53]()

---

### `BasicTestInfo` — `basic_test_info`

**File:** `seleniumbase/plugins/basic_test_info.py`  
**Activation:** `--with-basic_test_info`

Writes a plain-text diagnostic file (`basic_test_info.txt`) on failure or error [seleniumbase/core/log_helper.py:124-184]().

Sources: [seleniumbase/core/log_helper.py:124-184]()

---

### `DBReporting` — `db_reporting`

**File:** [seleniumbase/plugins/db_reporting_plugin.py:8-167]()  
**Activation:** `--with-db_reporting` [seleniumbase/plugins/db_reporting_plugin.py:10]()

Records test execution and per-testcase result data to a MySQL database using `TestcaseManager` and `DatabaseManager` [seleniumbase/core/mysql.py:4-84]().

#### Execution Flow and Code Mapping

```mermaid
sequenceDiagram
    participant Runner as "pynose"
    participant Plugin as "DBReporting"
    participant Mgr as "TestcaseManager"
    participant DB as "DatabaseManager"

    Runner->>Plugin: "begin()"
    Plugin->>Mgr: "insert_execution_data()"
    Mgr->>DB: "execute_query()"
    Runner->>Plugin: "startTest(test)"
    Plugin->>Mgr: "insert_testcase_data()"
    Mgr->>DB: "execute_query()"
    Runner->>Plugin: "addSuccess / addFailure"
    Plugin->>Mgr: "update_testcase_data()"
    Mgr->>DB: "execute_query()"
```
*Diagram 2: Database reporting execution sequence linking `DBReporting` to `DatabaseManager`.*

Sources: [seleniumbase/plugins/db_reporting_plugin.py:66-142](), [seleniumbase/core/mysql.py:4-88]()

---

### `S3Logging` — `s3_logging`

**File:** `seleniumbase/plugins/s3_logging_plugin.py`  
**Activation:** `--with-s3_logging`

Uploads test logs to Amazon S3 after each test completes using `S3LoggingBucket` [seleniumbase/core/s3_manager.py:6-96]().

Sources: [seleniumbase/core/s3_manager.py:6-96]()

---

## Lifecycle Hook Summary

| Hook | `Base` | `PageSource` | `BasicTestInfo` | `DBReporting` | `S3Logging` |
|---|:---:|:---:|:---:|:---:|:---:|
| `options()` | ✓ | ✓ | ✓ | ✓ | |
| `configure()` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `begin()` | | | | ✓ | |
| `beforeTest()` | ✓ | | | | |
| `startTest()` | | | | ✓ | |
| `addSuccess()` | ✓ | | | ✓ | |
| `addFailure()` | ✓ | ✓ | ✓ | ✓ | |
| `addError()` | ✓ | ✓ | ✓ | ✓ | |
| `afterTest()` | | | | ✓ | ✓ |
| `finalize()` | ✓ | | | ✓ | |

Sources: [seleniumbase/plugins/base_plugin.py:41-168](), [seleniumbase/plugins/db_reporting_plugin.py:22-142]()

---

## Failure Artifact Flow

```mermaid
flowchart TD
    Fail["Test Failure / Error"] --> BasePlugin["Base.add_fails_or_errors()"]
    Fail --> PS["PageSource.addFailure()"]
    Fail --> SS["ScreenShots.addFailure()"]
    Fail --> TI["BasicTestInfo.addFailure()"]
    BasePlugin --> LogDir["latest_logs/test_id/"]
    PS --> LogDir
    SS --> LogDir
    TI --> LogDir
    LogDir --> S3Plugin["S3Logging.afterTest()"]
    S3Plugin --> S3Bucket["S3LoggingBucket.upload_file()"]
```
*Diagram 3: Failure artifact generation and S3 upload data flow.*

Sources: [seleniumbase/plugins/base_plugin.py:41-168](), [seleniumbase/core/log_helper.py:22-184](), [seleniumbase/core/s3_manager.py:46-96]()

---

# Page: Translated Tests (Multi-Language Support)

# Translated Tests (Multi-Language Support)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/translations/chinese_test_1.py](examples/translations/chinese_test_1.py)
- [examples/translations/dutch_test_1.py](examples/translations/dutch_test_1.py)
- [examples/translations/french_test_1.py](examples/translations/french_test_1.py)
- [examples/translations/italian_test_1.py](examples/translations/italian_test_1.py)
- [examples/translations/japanese_test_1.py](examples/translations/japanese_test_1.py)
- [examples/translations/korean_test_1.py](examples/translations/korean_test_1.py)
- [examples/translations/portuguese_test_1.py](examples/translations/portuguese_test_1.py)
- [examples/translations/russian_test_1.py](examples/translations/russian_test_1.py)
- [examples/translations/spanish_test_1.py](examples/translations/spanish_test_1.py)
- [seleniumbase/console_scripts/rich_helper.py](seleniumbase/console_scripts/rich_helper.py)
- [seleniumbase/console_scripts/sb_print.py](seleniumbase/console_scripts/sb_print.py)
- [seleniumbase/translate/chinese.py](seleniumbase/translate/chinese.py)
- [seleniumbase/translate/dutch.py](seleniumbase/translate/dutch.py)
- [seleniumbase/translate/french.py](seleniumbase/translate/french.py)
- [seleniumbase/translate/italian.py](seleniumbase/translate/italian.py)
- [seleniumbase/translate/japanese.py](seleniumbase/translate/japanese.py)
- [seleniumbase/translate/korean.py](seleniumbase/translate/korean.py)
- [seleniumbase/translate/master_dict.py](seleniumbase/translate/master_dict.py)
- [seleniumbase/translate/portuguese.py](seleniumbase/translate/portuguese.py)
- [seleniumbase/translate/russian.py](seleniumbase/translate/russian.py)
- [seleniumbase/translate/spanish.py](seleniumbase/translate/spanish.py)
- [seleniumbase/translate/translator.py](seleniumbase/translate/translator.py)

</details>



## Purpose and Scope

This document specifies SeleniumBase's multi-language translation and execution architecture, which enables developers to write automated tests using native-language method names and class structures. The framework provides localized subclasses of `BaseCase` and `MasterQA` across nine non-English languages [seleniumbase/translate/master_dict.py:21-61](). 

The system operates through three primary pillars:
1. **The Master Dictionary (`master_dict.py`)**: Central registry mapping languages, class aliases, and import paths [seleniumbase/translate/master_dict.py:1-179]().
2. **Language-Specific Subclasses (`seleniumbase/translate/*.py`)**: Concrete Python classes that inherit from `BaseCase` and delegate localized method calls back to standard English API implementations [seleniumbase/translate/chinese.py:6-13]().
3. **The Translation Engine and CLI (`translator.py`)**: Utility module and command-line interface for parsing, converting, and copying test files between language spaces [seleniumbase/translate/translator.py:1-29]().

---

## Master Dictionary Architecture

The central mapping logic resides in `seleniumbase/translate/master_dict.py` under the `MD_F` class [seleniumbase/translate/master_dict.py:18-33](). It maintains arrays of supported languages, localized parent class identifiers, and import path strings [seleniumbase/translate/master_dict.py:21-176]().

### Natural Language Space to Code Entity Space Bridge

The following diagram maps high-level language concepts (Natural Language Space) directly to their corresponding runtime Python modules, classes, and helper functions (Code Entity Space).

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        Lang[("Language Selection<br/>--zh, --ja, --pt, etc.")]
        NatClass[("Localized Class Alias<br/>硒测试用例 / CasoDeTeste")]
        NatMethod[("Localized Method<br/>开启() / abrir()")]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        MDF["MD_F Class<br/>seleniumbase/translate/master_dict.py:18-176"]
        TransMod["Language Module<br/>seleniumbase/translate/chinese.py:1-672"]
        BaseCaseObj["BaseCase Class<br/>seleniumbase/core/base_case.py"]
    end

    Lang -->|"MD_F.get_import_line()"| MDF
    MDF -->|"Resolves module path"| TransMod
    NatClass -->|"Inherits from"| BaseCaseObj
    TransMod -->|"Delegates via super()"| BaseCaseObj
    NatMethod -->|"Proxies execution"| TransMod
```

### Supported Languages and Metadata

SeleniumBase supports ten language configurations [seleniumbase/translate/master_dict.py:21-33](). Each language corresponds to a distinct subclass name and import identifier managed by `MD_F` [seleniumbase/translate/master_dict.py:35-176]().

| Index | Language | Class Name (`MD_F`) | Module Path | Import String (`MD_F.get_import_line`) |
|-------|----------|---------------------|-------------|----------------------------------------|
| 0 | English | `BaseCase` | `seleniumbase` | `from seleniumbase import BaseCase` [seleniumbase/translate/master_dict.py:142-142]() |
| 1 | Chinese | `硒测试用例` | `seleniumbase.translate.chinese` | `from seleniumbase.translate.chinese import 硒测试用例` [seleniumbase/translate/master_dict.py:144-146]() |
| 2 | Dutch | `Testgeval` | `seleniumbase.translate.dutch` | `from seleniumbase.translate.dutch import Testgeval` [seleniumbase/translate/master_dict.py:148-150]() |
| 3 | French | `CasDeBase` | `seleniumbase.translate.french` | `from seleniumbase.translate.french import CasDeBase` [seleniumbase/translate/master_dict.py:151-153]() |
| 4 | Italian | `CasoDiProva` | `seleniumbase.translate.italian` | `from seleniumbase.translate.italian import CasoDiProva` [seleniumbase/translate/master_dict.py:154-156]() |
| 5 | Japanese | `セレニウムテストケース` | `seleniumbase.translate.japanese` | `from seleniumbase.translate.japanese import セレニウムテストケース` [seleniumbase/translate/master_dict.py:157-159]() |
| 6 | Korean | `셀레늄_테스트_케이스` | `seleniumbase.translate.korean` | `from seleniumbase.translate.korean import 셀레늄_테스트_케이스` [seleniumbase/translate/master_dict.py:160-162]() |
| 7 | Portuguese | `CasoDeTeste` | `seleniumbase.translate.portuguese` | `from seleniumbase.translate.portuguese import CasoDeTeste` [seleniumbase/translate/master_dict.py:163-165]() |
| 8 | Russian | `ТестНаСелен` | `seleniumbase.translate.russian` | `from seleniumbase.translate.russian import ТестНаСелен` [seleniumbase/translate/master_dict.py:166-168]() |
| 9 | Spanish | `CasoDePrueba` | `seleniumbase.translate.spanish` | `from seleniumbase.translate.spanish import CasoDePrueba` [seleniumbase/translate/master_dict.py:169-171]() |

Sources: [seleniumbase/translate/master_dict.py:21-176]()

---

## Language-Specific Subclasses and Delegation Pattern

Language modules (`chinese.py`, `portuguese.py`, etc.) implement language-specific test case classes that inherit from `BaseCase` [seleniumbase/translate/chinese.py:6-6](). 

### Implementation Mechanics

1. **Initialization**: The constructor `__init__` captures instantiation arguments and assigns `self._language` to the respective language string [seleniumbase/translate/chinese.py:7-9]().
2. **Method Proxying**: Every framework method (e.g., `单击`, `abrir`, `クリックして`) accepts `*args` and `**kwargs` and proxies directly to the corresponding English `BaseCase` method [seleniumbase/translate/chinese.py:11-13]().

```mermaid
sequenceDiagram
    participant TestScript as "Translated Test Script"
    participant SubclassInstance as "硒测试O用例 (chinese.py)"
    participant BaseCaseEngine as "BaseCase (base_case.py)"

    TestScript->>SubclassInstance: self.开启(url="https://example.com")
    Note over SubclassInstance: Method invocation mapped to self.open()
    SubclassInstance->>BaseCaseEngine: self.open(url="https://example.com")
    BaseCaseEngine-->>SubclassInstance: Execution Result
    SubclassInstance-->>TestScript: Return Value
```

Sources: [seleniumbase/translate/chinese.py:6-13](), [seleniumbase/translate/portuguese.py:6-13]()

### Representative Method Mappings

The table below illustrates method name translations across supported language subclasses:

| English BaseCase | Chinese (`chinese.py`) | Portuguese (`portuguese.py`) | Japanese (`japanese.py`) | French (`french.py`) |
|------------------|------------------------|------------------------------|--------------------------|----------------------|
| `open(url)` | `开启(url)` [seleniumbase/translate/chinese.py:11-13]() | `abrir(url)` [seleniumbase/translate/portuguese.py:11-13]() | `を開く(url)` [seleniumbase/translate/japanese.py:11-13]() | `ouvrir(url)` [seleniumbase/translate/french.py:11-13]() |
| `click(selector)` | `单击(selector)` [seleniumbase/translate/chinese.py:19-21]() | `clique(selector)` [seleniumbase/translate/portuguese.py:19-21]() | `クリックして(selector)` [seleniumbase/translate/japanese.py:19-21]() | `cliquer(selector)` [seleniumbase/translate/french.py:19-21]() |
| `type(selector, text)` | `输入文本(selector, text)` [seleniumbase/translate/chinese.py:56-58]() | `digitar(selector, text)` [seleniumbase/translate/portuguese.py:56-58]() | `入力(selector, text)` [seleniumbase/translate/japanese.py:56-58]() | `taper(selector, text)` [seleniumbase/translate/french.py:56-58]() |
| `assert_element(sel)` | `断言元素(sel)` [seleniumbase/translate/chinese.py:88-90]() | `verificar_elemento(sel)` [seleniumbase/translate/portuguese.py:88-90]() | `要素を確認する(sel)` [seleniumbase/translate/japanese.py:88-90]() | `vérifier_élément(sel)` [seleniumbase/translate/french.py:88-90]() |

Sources: [seleniumbase/translate/chinese.py:1-100](), [seleniumbase/translate/portuguese.py:1-100](), [seleniumbase/translate/japanese.py:1-100](), [seleniumbase/translate/french.py:1-100]()

---

## Translation CLI and Processing Engine (`translator.py`)

The `seleniumbase/translate/translator.py` script provides file-level conversion between language spaces via the `sbase translate` command-line utility [seleniumbase/translate/translator.py:1-29]().

### CLI Command Signature

```bash
seleniumbase translate [SB_FILE.py] [LANGUAGE] [ACTION]
# OR
sbase translate [SB_FILE.py] [LANGUAGE] [ACTION]
```
Sources: [seleniumbase/translate/translator.py:4-6]()

### Supported CLI Arguments

- **Languages**: `--en` / `--English`, `--zh` / `--Chinese`, `--nl` / `--Dutch`, `--fr` / `--French`, `--it` / `--Italian`, `--ja` / `--Japanese`, `--ko` / `--Korean`, `--pt` / `--Portuguese`, `--ru` / `--Russian`, `--es` / `--Spanish` [seleniumbase/translate/translator.py:7-12]().
- **Actions**: 
  - `-p` / `--print`: Output translated source code to terminal output [seleniumbase/translate/translator.py:14-14]().
  - `-o` / `--overwrite`: Modify and overwrite the source file in place [seleniumbase/translate/translator.py:15-15]().
  - `-c` / `--copy`: Generate a duplicate file with a language suffix appended (e.g., `test_file.py` becomes `test_file_ja.py`) [seleniumbase/translate/translator.py:16-28]().

### Translation Engine Data Flow

```mermaid
graph TD
    subgraph Natural_Language_CLI["CLI Execution Space"]
        CLIInput["sbase translate test.py --zh -c"]
    end

    subgraph Code_Processing_Space["Code Processing Space"]
        ProcFunc["process_test_file(code_lines, new_lang)<br/>seleniumbase/translate/translator.py:103-163"]
        RegexMatch["Regular Expression Matcher<br/>re.match(import_pattern)"]
        MethodSwap["Token Replacement & Method Swapping"]
    end

    subgraph File_Artifact_Space["File Artifact Space"]
        NewFile["Generated File (test_zh.py)"]
    end

    CLIInput --> ProcFunc
    ProcFunc --> RegexMatch
    RegexMatch --> MethodSwap
    MethodSwap --> NewFile
```

Sources: [seleniumbase/translate/translator.py:1-163]()

---

## Translated Example Tests

Translated tests run directly using standard test runners such as `pytest` [examples/translations/ReadMe.md:7-7](). 

### Example Structure (Chinese)
```python
from seleniumbase.translate.chinese import 硒测试用例

class 我的测试类(硒测试用例):
    def test_百度搜索(self):
        self.开启("https://www.baidu.com")
        self.输入文本("#kw", "SeleniumBase")
        self.单击("#su")
        self.断言文本("SeleniumBase", "#content")
```
Sources: [examples/translations/chinese_test_1.py:1-20]()

### Example Structure (Portuguese)
```python
from seleniumbase.translate.portuguese import CasoDeTeste

class MeuTeste(CasoDeTeste):
    def test_exemplo(self):
        self.abrir("https://github.com/seleniumbase/SeleniumBase")
        self.verificar_elemento("h9")
```
Sources: [examples/translations/portuguese_test_1.py:1-20]()

Sources: [examples/translations/chinese_test_1.py:1-20](), [examples/translations/portuguese_test_1.py:1-20]()

---

# Page: Migration from Raw Selenium and Protractor

# Migration from Raw Selenium and Protractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/behave_bdd/features/steps/swag_labs.py](examples/behave_bdd/features/steps/swag_labs.py)
- [examples/migration/protractor/example_spec.js](examples/migration/protractor/example_spec.js)
- [examples/migration/protractor/example_test.py](examples/migration/protractor/example_test.py)
- [examples/migration/protractor/input_spec.js](examples/migration/protractor/input_spec.js)
- [examples/migration/protractor/input_test.py](examples/migration/protractor/input_test.py)
- [examples/migration/protractor/mat_paginator_spec.js](examples/migration/protractor/mat_paginator_spec.js)
- [examples/migration/protractor/mat_paginator_test.py](examples/migration/protractor/mat_paginator_test.py)
- [examples/migration/raw_selenium/flaky_messy_raw.py](examples/migration/raw_selenium/flaky_messy_raw.py)
- [examples/migration/raw_selenium/long_messy_raw.py](examples/migration/raw_selenium/long_messy_raw.py)
- [examples/migration/raw_selenium/messy_raw.py](examples/migration/raw_selenium/messy_raw.py)
- [examples/migration/raw_selenium/refined_raw.py](examples/migration/raw_selenium/refined_raw.py)
- [examples/migration/raw_selenium/simple_sbase.py](examples/migration/raw_selenium/simple_sbase.py)
- [examples/performance_test.py](examples/performance_test.py)
- [examples/time_limit_test.py](examples/time_limit_test.py)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



This page documents the migration guides and tooling provided in the SeleniumBase codebase for converting legacy test suites—specifically messy raw Selenium scripts, Protractor JavaScript specifications, and Selenium IDE/Katalon recordings—into clean, robust SeleniumBase `BaseCase` tests.

---

## 1. Overview of Migration Guides and Structure

SeleniumBase provides dedicated migration samples inside the `examples/migration/` directory to help developers transition away from boilerplate-heavy raw Selenium and deprecated frameworks like Protractor. 

The migration path typically involves three distinct source formats:
1. **Raw Selenium Scripts**: Removing manual `WebDriverWait`, explicit `ExpectedConditions`, and verbose `Service`/`ChromeOptions` setup in favor of built-in `BaseCase` methods [examples/migration/raw_selenium/refined_raw.py:10-28]().
2. **Protractor Specs**: Translating asynchronous JavaScript Protractor syntax (`element(by.css(...))`) into synchronous Python SeleniumBase calls that automatically wait for Angular and DOM stability.
3. **Selenium IDE / Katalon Recordings**: Automatically converting exported Python unittest files into native SeleniumBase scripts via the built-in translation utility [seleniumbase/utilities/selenium_ide/convert_ide.py:1-10]().

```mermaid
graph TD
    subgraph "Legacy Formats"
        A["Raw Selenium Script\n(examples/migration/raw_selenium/messy_raw.py)"]
        B["Protractor Spec\n(examples/migration/protractor/example_spec.js)"]
        C["Selenium IDE Export\n(unittest .py file)"]
    end

    subgraph "Code Entity Space"
        D["Refined Raw BaseCase\n(refined_raw.py)"]
        E["SeleniumBase Migration Guide\n(examples/migration/raw_selenium/simple_sbase.py)"]
        F["IDE Converter Engine\n(seleniumbase/utilities/selenium_ide/convert_ide.py)"]
        G["Target BaseCase Test\n(BaseCase)"]
    end

    A -->|Refactor| D
    A -->|Simplify| E
    B -->|Translate| G
    C -->|Run sbase convert| F
    F -->|Output SB Script| G

    classDef default stroke:#333,fill:#fff;
```
**Sources:** `examples/migration/raw_selenium/refined_raw.py:10-28`, `seleniumbase/utilities/selenium_ide/convert_ide.py:1-10`

---

## 2. Converting Raw Selenium to SeleniumBase

Raw Selenium scripts frequently suffer from boilerplate fatigue: manual management of ChromeDriver services, repetitive `WebDriverWait` wrapper methods, and explicit element state checks [examples/migration/raw_selenium/refined_raw.py:10-91]().

### Refactoring Pattern
When migrating from raw Selenium (`unittest.TestCase`) to SeleniumBase (`BaseCase`), several key components are streamlined:
* **Driver Management**: `BaseCase` automatically handles browser launching, capabilities, options, and teardown, eliminating custom `setUp` and `tearDown` blocks [examples/migration/raw_selenium/refined_raw.py:10-36]().
* **Explicit Waits**: Custom wrapper methods wrapping `expected_conditions` (such as `visibility_of_element_located`) are replaced by SeleniumBase's native auto-waiting actions (`self.click()`, `self.type()`, `self.assert_element()`) [examples/migration/raw_selenium/refined_raw.py:37-97]() and [help_docs/method_summary.md:13-39]().

| Raw Selenium / Refined Pattern | SeleniumBase Equivalent |
| :--- | :--- |
| `driver.get(url)` [examples/migration/raw_selenium/refined_raw.py:76-77]() | `self.goto(url)` or `self.open(url)` [help_docs/method_summary.md:13-16]() |
| `WebDriverWait(driver, timeout).until(EC.element_to_be_clickable(...)).click()` [examples/migration/raw_selenium/refined_raw.py:53-81]() | `self.click(selector)` [help_docs/method_summary.md:19]() |
| `element.clear(); element.send_keys(text)` [examples/migration/raw_selenium/refined_raw.py:84-87]() | `self.type(selector, text)` [help_docs/method_summary.md:26]() |
| `WebDriverWait(...).until(EC.visibility_of_element_located(...))` [examples/migration/raw_selenium/refined_raw.py:37-43]() | `self.assert_element(selector)` / `self.find_element(selector)` [help_docs/method_summary.md:92]() |

```mermaid
graph TD
    subgraph "Legacy Raw Selenium"
        H1["webdriver.Chrome(options=options, service=service)"]
        H2["WebDriverWait(driver, 10).until(EC.element_to_be_clickable(...))"]
        H3["element.clear(); element.send_keys('value')"]
    end

    subgraph "SeleniumBase Code Entities"
        S1["BaseCase Test Inheritance\n(BaseCase)"]
        S2["Auto-Wait Page Actions\n(page_actions.py)"]
        S3["Built-in Type Method\n(self.type)"]
    end

    H1 -.->|Replaced by| S1
    H2 -.->|Replaced by| S2
    H3 -.->|Replaced by| S3

    classDef default stroke:#333,fill:#fff;
```
**Sources:** `examples/migration/raw_selenium/refined_raw.py:10-91`, `help_docs/method_summary.md:13-39`, `seleniumbase/fixtures/page_actions.py:41-99`

---

## 3. Protractor to SeleniumBase Migration

Protractor tests rely heavily on Angular-specific locators and asynchronous control flows. Converting them to SeleniumBase involves mapping Protractor syntax to Python equivalents using SeleniumBase's built-in AngularJS synchronization (`wait_for_angularjs`) [seleniumbase/fixtures/js_utils.py:71-110]().

* **Locators**: Protractor's `by.css('.mat-paginator')` maps directly to SeleniumBase CSS selectors (`.mat-paginator`) used inside `self.click()` or `self.find_element()`.
* **Async Handling**: While Protractor manages asynchronous promises explicitly in JavaScript, SeleniumBase handles DOM ready states and Angular stability automatically via `js_utils.wait_for_ready_state_complete()` and `js_utils.wait_for_angularjs()` during page actions [seleniumbase/fixtures/js_utils.py:23-110]().

**Sources:** `seleniumbase/fixtures/js_utils.py:23-110`, `examples/migration/protractor/example_test.py:1-20`

---

## 4. Selenium IDE and Katalon Recorder Converter

The SeleniumBase repository includes an automated conversion utility located at `seleniumbase/utilities/selenium_ide/convert_ide.py`. This script converts exported Python WebDriver `unittest` files generated by Selenium IDE or Katalon Recorder into idiomatic SeleniumBase scripts [seleniumbase/utilities/selenium_ide/convert_ide.py:1-12]().

### Implementation and Transformation Rules
The converter (`convert_ide.py`) reads a Python unittest file line-by-line, applying regular expressions to translate legacy WebDriver commands into SeleniumBase `BaseCase` syntax [seleniumbase/utilities/selenium_ide/convert_ide.py:62-186]():

1. **Class Inheritance**: Replaces `class SomeTest(unittest.TestCase):` with `class SomeTest(BaseCase):` [seleniumbase/utilities/selenium_ide/convert_ide.py:86-91]().
2. **Boilerplate Injection**: Appends `from seleniumbase import BaseCase` and `BaseCase.main(__name__, __file__)` to the file header [seleniumbase/utilities/selenium_ide/convert_ide.py:51-55]().
3. **Navigation Calls**: Converts `driver.get(url)` into `self.goto(url)` [seleniumbase/utilities/selenium_ide/convert_ide.py:131-154]().
4. **Element Interactions**: 
   * Transforms `driver.find_element_by_id("id").click()` into `self.click("#id")` [seleniumbase/utilities/selenium_ide/convert_ide.py:156-172]().
   * Strips redundant `.clear()` calls preceding text entry since `self.type()` handles clearing automatically [seleniumbase/utilities/selenium_ide/convert_ide.py:122-124]().

```mermaid
graph TD
    subgraph "CLI Execution Space"
        CLI["sbase convert [file].py\n(convert_ide.py)"]
    end

    subgraph "Transformation Engine"
        M1["main() Entry Point\n(convert_ide.py:16)"]
        M2["Regex Matchers\n(unittest.TestCase -> BaseCase)"]
        M3["Driver Command Replacers\n(driver.get -> self.goto)"]
    end

    subgraph "Output Entity"
        OUT["[file]_SB.py\n(BaseCase Subclass)"]
    end

    CLI --> M1
    M1 --> M2
    M2 --> M3
    M3 --> OUT

    classDef default stroke:#333,fill:#fff;
```
**Sources:** `seleniumbase/utilities/selenium_ide/convert_ide.py:1-186`

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [help_docs/webdriver_installation.md](help_docs/webdriver_installation.md)
- [seleniumbase/console_scripts/ReadMe.md](seleniumbase/console_scripts/ReadMe.md)
- [seleniumbase/console_scripts/run.py](seleniumbase/console_scripts/run.py)
- [seleniumbase/console_scripts/sb_install.py](seleniumbase/console_scripts/sb_install.py)
- [seleniumbase/console_scripts/sb_mkchart.py](seleniumbase/console_scripts/sb_mkchart.py)
- [seleniumbase/console_scripts/sb_mkdir.py](seleniumbase/console_scripts/sb_mkdir.py)
- [seleniumbase/console_scripts/sb_mkfile.py](seleniumbase/console_scripts/sb_mkfile.py)
- [seleniumbase/console_scripts/sb_mkpres.py](seleniumbase/console_scripts/sb_mkpres.py)
- [seleniumbase/console_scripts/sb_mkrec.py](seleniumbase/console_scripts/sb_mkrec.py)
- [seleniumbase/console_scripts/sb_recorder.py](seleniumbase/console_scripts/sb_recorder.py)

</details>



The SeleniumBase Command-Line Interface (CLI) provides a comprehensive suite of utilities for managing webdrivers, scaffolding test projects, generating test code, and controlling test execution infrastructure. The CLI is accessible through two equivalent entry points: `seleniumbase` and `sbase` (abbreviated form), which dispatch to specialized command modules through a central routing mechanism.

For information about driver management, see [Driver Management Commands](#6.1). For project scaffolding and templates, see [Project and File Generation Commands](#6.2). For the integrated test recorder, see [Test Recording Commands](#6.3). For other utilities, see [Utility Commands](#6.4).

## CLI Architecture and Dispatcher Pattern

The CLI system uses a centralized dispatcher architecture where the `run.py` module routes commands to their respective implementation modules based on the command name.

### Entry Points and Command Flow

```mermaid
graph TB
    USER["User Terminal"]
    EP1["seleniumbase"]
    EP2["sbase"]
    DISP["run.py<br/>Main Dispatcher"]
    
    subgraph "Command Routing"
        PARSE["Argument Parser<br/>sys.argv analysis"]
        HELP["Help System<br/>show_*_usage()"]
        VALIDATE["Validation<br/>invalid_run_command()"]
    end
    
    subgraph "Command Modules"
        INSTALL["sb_install.py<br/>Driver downloads"]
        MKDIR["sb_mkdir.py<br/>Project scaffolding"]
        MKFILE["sb_mkfile.py<br/>Test generation"]
        MKREC["sb_mkrec.py<br/>Recorder generation"]
        RECORDER["sb_recorder.py<br/>Recorder App"]
        TRANS["translator.py<br/>Language conversion"]
        OTHER["Other modules..."]
    end
    
    USER --> EP1
    USER --> EP2
    EP1 --> DISP
    EP2 --> DISP
    
    DISP --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> HELP
    
    PARSE -->|"get/install"| INSTALL
    PARSE -->|"mkdir"| MKDIR
    PARSE -->|"mkfile"| MKFILE
    PARSE -->|"mkrec/codegen"| MKREC
    PARSE -->|"recorder"| RECORDER
    PARSE -->|"translate"| TRANS
    PARSE -->|"methods/options/etc"| OTHER
```

Sources: [seleniumbase/console_scripts/run.py:1-40](), [seleniumbase/console_scripts/ReadMe.md:1-49]()

### Dispatcher Implementation

The dispatcher in `run.py` operates through a main entry point that examines `sys.argv` to determine which command to execute. When no valid command is provided or `--help` is requested, it displays the full command listing via `show_basic_usage()`.

```mermaid
graph LR
    START["run.py main()"]
    CHECK{"Command<br/>recognized?"}
    LOGO["show_basic_usage()<br/>Display logo + commands"]
    ROUTE["Route to<br/>command module"]
    HELP["show_*_usage()<br/>Command-specific help"]
    
    START --> CHECK
    CHECK -->|"No / --help"| LOGO
    CHECK -->|"Valid command"| ROUTE
    CHECK -->|"help [CMD]"| HELP
    
    LOGO --> EXIT["System exit"]
    ROUTE --> EXEC["Execute command"]
    HELP --> EXIT
```

Sources: [seleniumbase/console_scripts/run.py:50-128]()

## Command Categories and Organization

The CLI commands are organized into functional categories based on their purpose within the test automation workflow.

### Command Category Structure

| Category | Commands | Primary Purpose |
|----------|----------|----------------|
| **Driver Management** | `get`, `install` | Download and manage webdrivers (`chromedriver`, `geckodriver`, `edgedriver`, `cft`, `chs`) |
| **Project Setup** | `mkdir` | Create new test project directories with configuration files and boilerplate |
| **Test Generation** | `mkfile`, `mkrec`, `codegen`, `recorder`, `record` | Generate test files from templates or browser recordings |
| **Code Transformation** | `translate`, `convert`, `extract-objects`, `inject-objects`, `objectify`, `revert-objects` | Convert test code between languages and patterns |
| **Utilities** | `methods`, `options`, `behave-options`, `print` | Display reference information and syntax-highlighted code |
| **Presentation** | `mkpres`, `mkchart` | Generate presentation and chart test files |
| **Security** | `encrypt`, `obfuscate`, `decrypt`, `unobfuscate` | Password encryption/decryption tools |
| **Test Execution** | `commander`, `gui`, `behave-gui`, `caseplans` | GUI interfaces for test selection and execution |
| **Infrastructure** | `proxy`, `download server`, `grid-hub`, `grid-node` | Network proxy and Selenium Grid management |

Sources: [seleniumbase/console_scripts/ReadMe.md:15-49](), [seleniumbase/console_scripts/run.py:64-102]()

## Common CLI Patterns

All CLI command modules follow consistent patterns for argument processing, validation, and user feedback.

### Standard Command Structure

```mermaid
graph TD
    ENTRY["Command module main()"]
    PARSE["Parse sys.argv<br/>Extract arguments"]
    VALID{"Arguments<br/>valid?"}
    HELP["invalid_run_command()<br/>Show usage"]
    EXEC["Execute command<br/>logic"]
    COLOR["Apply colorama<br/>formatting"]
    OUT["Output results"]
    
    ENTRY --> PARSE
    PARSE --> VALID
    VALID -->|"No"| HELP
    VALID -->|"Yes"| EXEC
    HELP --> EXIT["sys.exit()"]
    EXEC --> COLOR
    COLOR --> OUT
```

Sources: [seleniumbase/console_scripts/sb_install.py:79-116](), [seleniumbase/console_scripts/sb_mkfile.py:49-90](), [seleniumbase/console_scripts/sb_mkdir.py:28-50]()

### Help System Implementation

Every command provides context-sensitive help through an `invalid_run_command()` function that displays usage syntax, available options, and examples. The help is triggered by invalid arguments, explicit help requests (`-h`, `--help`), or missing required parameters.

Sources: [seleniumbase/console_scripts/sb_mkfile.py:48-89](), [seleniumbase/console_scripts/sb_mkdir.py:27-49](), [seleniumbase/console_scripts/sb_mkrec.py:38-62]()

## Command Summary

### Driver Management
Documented in [Driver Management Commands](#6.1), the `get` and `install` commands handle the retrieval of browser drivers to the `seleniumbase/drivers/` directory.
- **Key Files:** [seleniumbase/console_scripts/sb_install.py:1-38](), [help_docs/webdriver_installation.md:1-31]()

### Project and File Generation
Documented in [Project and File Generation Commands](#6.2), these commands scaffold projects (`mkdir`) and individual test files (`mkfile`).
- **mkdir:** Creates directories with `pytest.ini`, `requirements.txt`, and sample tests [seleniumbase/console_scripts/sb_mkdir.py:111-188]().
- **mkfile:** Generates boilerplate code for various syntax formats (BaseCase, pytest fixture, etc.) and languages [seleniumbase/console_scripts/sb_mkfile.py:1-42]().

### Test Recording
Documented in [Test Recording Commands](#6.3), these commands invoke the SeleniumBase Recorder to generate code from manual browser interactions.
- **mkrec/codegen:** Creates a new test file and launches the recorder [seleniumbase/console_scripts/sb_mkrec.py:1-31]().
- **recorder:** Launches the Desktop Recorder App [seleniumbase/console_scripts/sb_recorder.py:1-17]().

### Utility Commands
Documented in [Utility Commands](#6.4), these provide supporting features like proxy servers, translation, and grid management.
- **proxy:** Starts a basic proxy server [seleniumbase/console_scripts/run.py:35-36]().
- **translate:** Converts tests to other languages [seleniumbase/console_scripts/run.py:28]().
- **grid-hub/node:** Manages Selenium Grid infrastructure [seleniumbase/console_scripts/run.py:38-39]().

---

# Page: Driver Management Commands

# Driver Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [help_docs/webdriver_installation.md](help_docs/webdriver_installation.md)
- [seleniumbase/console_scripts/ReadMe.md](seleniumbase/console_scripts/ReadMe.md)
- [seleniumbase/console_scripts/run.py](seleniumbase/console_scripts/run.py)
- [seleniumbase/console_scripts/sb_install.py](seleniumbase/console_scripts/sb_install.py)
- [seleniumbase/console_scripts/sb_mkchart.py](seleniumbase/console_scripts/sb_mkchart.py)
- [seleniumbase/console_scripts/sb_mkdir.py](seleniumbase/console_scripts/sb_mkdir.py)
- [seleniumbase/console_scripts/sb_mkfile.py](seleniumbase/console_scripts/sb_mkfile.py)
- [seleniumbase/console_scripts/sb_mkpres.py](seleniumbase/console_scripts/sb_mkpres.py)
- [seleniumbase/console_scripts/sb_mkrec.py](seleniumbase/console_scripts/sb_mkrec.py)
- [seleniumbase/console_scripts/sb_recorder.py](seleniumbase/console_scripts/sb_recorder.py)
- [seleniumbase/drivers/ReadMe.md](seleniumbase/drivers/ReadMe.md)
- [seleniumbase/drivers/__init__.py](seleniumbase/drivers/__init__.py)
- [seleniumbase/resources/ReadMe.md](seleniumbase/resources/ReadMe.md)

</details>



This page documents the driver management commands (`sbase get` / `sbase install`) that handle downloading, versioning, and installing webdrivers for browser automation. These commands are the primary mechanism for obtaining the necessary driver binaries that SeleniumBase uses to control browsers during test execution.

For information about how these drivers are used during test execution, see [Browser Launcher and Driver Management](#4.1). For general CLI command usage, see [Command-Line Interface](#6).

---

## Purpose and Scope

The driver management system provides automated downloading and version matching for webdrivers across different browsers and platforms. The `sb_install.py` module implements the core functionality for:

- **Driver Downloads**: Fetching `chromedriver`, `geckodriver`, `edgedriver`, and specialized Chrome binaries.
- **Version Detection**: Automatically detecting installed browser versions and matching appropriate driver versions.
- **Platform Support**: Handling platform-specific driver binaries for macOS (Intel/ARM), Linux (x64/ARM), and Windows.
- **Chrome for Testing**: Managing Chrome for Testing (CFT) browser binaries and Chrome Headless Shell (CHS).
- **Storage Management**: Organizing downloaded drivers in the `seleniumbase/drivers/` directory structure.

Sources: [seleniumbase/console_scripts/sb_install.py:1-38](), [help_docs/webdriver_installation.md:1-10]()

---

## Command Syntax

### Basic Usage

```bash
sbase get [DRIVER_NAME] [OPTIONS]
sbase install [DRIVER_NAME] [OPTIONS]
```

Both `get` and `install` are aliases for the same functionality. The `sbase` command is a shortcut for `seleniumbase`.

### Supported Drivers

| Driver Name | Browser | Description |
|-------------|---------|-------------|
| `chromedriver` | Chrome | Standard ChromeDriver for Chrome/Chromium automation |
| `geckodriver` | Firefox | GeckoDriver for Firefox automation |
| `edgedriver` | Edge | EdgeDriver for Microsoft Edge automation |
| `uc_driver` | Chrome | Undetected ChromeDriver for stealth automation (UC Mode) |
| `cft` | Chrome | Chrome for Testing browser binary (not a driver) |
| `chs` | Chrome | Chrome Headless Shell binary (not a driver) |
| `chromium` | Chromium | Chromium browser snapshot binary (not a driver) |
| `iedriver` | IE | Internet Explorer Driver (legacy; limited support) |

`cft`, `chs`, and `chromium` are full browser binaries, not WebDriver executables. They are downloaded to separate subdirectories (`cft_drivers/`, `chs_drivers/`, `chromium_drivers/`) under `seleniumbase/drivers/`.

Sources: [seleniumbase/console_scripts/sb_install.py:5-11](), [seleniumbase/console_scripts/sb_install.py:55-58](), [seleniumbase/console_scripts/ReadMe.md:76-82]()

### Version Specification Options

```bash
# Auto-detect and download matching version (default)
sbase get chromedriver

# Specify major version integer
sbase get chromedriver 114

# Specify exact version string
sbase get chromedriver 114.0.5735.90

# Named channel versions
sbase get chromedriver stable      # Latest stable (alias: latest)
sbase get chromedriver beta        # Latest beta
sbase get chromedriver dev         # Latest dev
sbase get chromedriver canary      # Latest canary
sbase get chromedriver previous    # One major version before stable (alias: latest-1)
sbase get chromedriver mlatest     # Latest version for the detected browser milestone

# Also copy driver to system PATH (/usr/local/bin on macOS/Linux)
sbase get chromedriver -p
sbase get chromedriver --path

# Specify a Chromium revision for chromium binary
sbase get chromium --revision=1639046
```

The version string passed is resolved via `use_version` in the `main()` function. Keywords like `stable`, `beta`, `dev`, and `canary` map to calls retrieving version channels. The `mlatest` keyword queries the CFT milestone API to find the latest version for the installed browser's major version.

Sources: [seleniumbase/console_scripts/sb_install.py:12-17](), [seleniumbase/console_scripts/sb_install.py:19-30](), [help_docs/webdriver_installation.md:19-31]()

---

## Command Flow Architecture

**Command Execution Flow**

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CMD[""sbase get chromedriver""]
        RUN["run.py (Command Router)"]
        MAIN["sb_install.main()"]
    end

    subgraph "Version Resolution"
        PARSE["sys.argv parsing"]
        DETECT["detect_b_ver.get_browser_version_from_os()"]
        API_STABLE["last-known-good-versions.json (CFT API)"]
        API_MILESTONE["latest-versions-per-milestone.json (CFT API)"]
        VERSION_SELECT["use_version (resolved version string)"]
    end

    subgraph "Platform Detection"
        PLATFORM["IS_MAC / IS_LINUX / IS_WINDOWS"]
        ARCH_CHECK["IS_ARM_MAC / ARCH"]
        FILE_SELECT["file_name (platform-specific archive)"]
    end

    subgraph "Download and Install"
        URL_BUILD["download_url (constructed URL)"]
        HTTP_GET["requests_get() / requests_get_with_retry()"]
        EXTRACT["zipfile.ZipFile / tarfile.open"]
        SAVE["DRIVER_DIR (seleniumbase/drivers/)"]
        CHMOD["make_executable()"]
    end

    subgraph "Optional"
        PATH_COPY["Copy to /usr/local/bin (--path flag)"]
    end

    CMD --> RUN
    RUN --> MAIN
    MAIN --> PARSE
    PARSE --> DETECT
    DETECT --> API_STABLE
    DETECT --> API_MILESTONE
    API_STABLE --> VERSION_SELECT
    API_MILESTONE --> VERSION_SELECT
    VERSION_SELECT --> PLATFORM
    PLATFORM --> ARCH_CHECK
    ARCH_CHECK --> FILE_SELECT
    FILE_SELECT --> URL_BUILD
    URL_BUILD --> HTTP_GET
    HTTP_GET --> EXTRACT
    EXTRACT --> SAVE
    SAVE --> CHMOD
    CHMOD --> PATH_COPY
```

This diagram bridges the natural language command space to code entities in `sb_install.py` and `run.py`.

Sources: [seleniumbase/console_scripts/sb_install.py:40-77](), [seleniumbase/console_scripts/run.py:130-162]()

---

## Version Detection and Resolution

### Browser Version Detection

The system automatically detects installed browser versions using platform inspection or detection modules:

```python
# Auto-detection for browser version
major_chrome_version = detect_b_ver.get_browser_version_from_os("google-chrome").split(".")[0]
```

This detection occurs during command execution when no explicit version argument is supplied.

Sources: [seleniumbase/console_scripts/sb_install.py:13-14](), [seleniumbase/console_scripts/sb_install.py:40-47]()

### Chrome for Testing API Integration

For Chrome version 115 and above, the system uses Chrome for Testing (CFT) JSON APIs. Below version 115, it falls back to the legacy ChromeDriver storage API.

| API Endpoint | Purpose | Function in `sb_install.py` |
|---|---|---|
| `last-known-good-versions.json` | Latest stable/beta/dev/canary versions | Version channel resolution helpers |
| `latest-versions-per-milestone.json` | Latest full version for a major version | Milestone resolution |
| `known-good-versions.json` | Validate that a specific version string exists | Version validation logic |

**ChromeDriver Version Routing (Legacy vs. CFT)**

```mermaid
graph LR
    REQ["User specifies version or auto-detect"]
    CHECK_VER["Major version >= 115? (force_cft flag)"]
    LEGACY["Legacy API: chromedriver.storage.googleapis.com/LATEST_RELEASE_{ver}"]
    CFT_API["get_cft_latest_version_from_milestone(use_version)"]
    JSON_RESP["milestones[ver].version from latest-versions-per-milestone.json"]
    CONSTRUCT_LEGACY["download_url: chromedriver.storage.googleapis.com/{ver}/{file}"]
    CONSTRUCT_CFT["download_url: storage.googleapis.com/chrome-for-testing-public/{ver}/{platform}/{file}"]

    REQ --> CHECK_VER
    CHECK_VER -->|"< 115"| LEGACY
    CHECK_VER -->|">= 115"| CFT_API
    CFT_API --> JSON_RESP
    LEGACY --> CONSTRUCT_LEGACY
    JSON_RESP --> CONSTRUCT_CFT
```

Sources: [seleniumbase/console_scripts/sb_install.py:40-58]()

---

## Platform and Architecture Detection

### Platform Detection Logic

The system uses platform detection constants defined at module initialization in `sb_install.py`:

```python
IS_ARM_MAC = shared_utils.is_arm_mac()
IS_MAC = shared_utils.is_mac()
IS_ARM_LINUX = shared_utils.is_arm_linux()
IS_LINUX = shared_utils.is_linux()
IS_WINDOWS = shared_utils.is_windows()
ARCH = platform.architecture()[0]  # e.g., "64bit" or "32bit"
```

These flags are set at [seleniumbase/console_scripts/sb_install.py:61-66]() and drive all binary selection logic throughout execution.

Sources: [seleniumbase/console_scripts/sb_install.py:61-66]()

### Platform-Specific Binary Selection

**Platform and Architecture to Binary File Mapping**

```mermaid
graph TB
    DETECT["IS_MAC / IS_LINUX / IS_WINDOWS"]

    MAC_ARCH["IS_ARM_MAC?"]
    ARM_MAC["mac-arm64: chromedriver-mac-arm64.zip"]
    INTEL_MAC["mac-x64: chromedriver-mac-x64.zip"]

    LINUX_ARCH["aarch64 in processor?"]
    ARM_LINUX["geckodriver-{ver}-linux-aarch64.tar.gz"]
    X64_LINUX["linux64: chromedriver-linux64.zip / geckodriver-linux64.tar.gz"]

    WIN_ARCH["\"64\" in ARCH?"]
    WIN64["win64: chromedriver-win64.zip / edgedriver_win64.zip"]
    WIN32["win32: chromedriver-win32.zip / edgedriver_win32.zip"]

    DETECT -->|"IS_MAC"| MAC_ARCH
    DETECT -->|"IS_LINUX"| LINUX_ARCH
    DETECT -->|"IS_WINDOWS"| WIN_ARCH

    MAC_ARCH -->|"True"| ARM_MAC
    MAC_ARCH -->|"False"| INTEL_MAC

    LINUX_ARCH -->|"True"| ARM_LINUX
    LINUX_ARCH -->|"False"| X64_LINUX

    WIN_ARCH -->|"True"| WIN64
    WIN_ARCH -->|"False"| WIN32
```

Sources: [seleniumbase/console_scripts/sb_install.py:61-73]()

---

## Download and Installation Process

### HTTP Request Handling

The module implements request helpers such as `requests_get(url)` at [seleniumbase/console_scripts/sb_install.py:163-169]() which integrates proxy support via `get_proxy_info()` at [seleniumbase/console_scripts/sb_install.py:126-160](). Proxy strings can be parsed with credentials in `username:password@hostname:port` format or standard `hostname:port`.

Sources: [seleniumbase/console_scripts/sb_install.py:126-169]()

### File Extraction and Installation

Downloaded archives are extracted using standard library modules (`zipfile` and `tarfile`), and binary executables are marked as executable using `make_executable(file_path)` at [seleniumbase/console_scripts/sb_install.py:119-124]().

Sources: [seleniumbase/console_scripts/sb_install.py:44-50](), [seleniumbase/console_scripts/sb_install.py:119-124]()

### Storage Directory Structure

```
seleniumbase/drivers/
├── chromedriver           # DRIVER_DIR — standard WebDriver binaries
├── geckodriver
├── msedgedriver
├── uc_driver
├── cft_drivers/           # DRIVER_DIR_CFT — Chrome for Testing browser binary
│   └── chrome-{platform}/
├── chs_drivers/           # DRIVER_DIR_CHS — Chrome-Headless-Shell binary
│   └── chrome-headless-shell-{platform}/
└── chromium_drivers/      # DRIVER_DIR_CHROMIUM — Chromium snapshot binary
    └── chrome-{platform}/
```

The directory path constants (`DRIVER_DIR`, `DRIVER_DIR_CFT`, `DRIVER_DIR_CHS`, `DRIVER_DIR_CHROMIUM`) are resolved at [seleniumbase/console_scripts/sb_install.py:67-72]().

Sources: [seleniumbase/console_scripts/sb_install.py:67-72]()

---

## Driver-Specific Features

### Chrome for Testing Binaries (`cft` and `chs`)

The `cft` and `chs` commands download full browser binaries rather than WebDriver executables:

```bash
sbase get cft 149   # Download Chrome for Testing version 149
sbase get chs       # Download Chrome-Headless-Shell binary
```

Binaries are stored in `cft_drivers/` and `chs_drivers/` respectively.

Sources: [seleniumbase/console_scripts/sb_install.py:29-37]()

### System PATH Installation (`--path`)

The `-p` or `--path` flag copies the downloaded driver to `LOCAL_PATH` (`/usr/local/bin/` on Unix systems):

```bash
sbase get chromedriver -p
```

This makes the driver available globally across the system path.

Sources: [seleniumbase/console_scripts/sb_install.py:17](), [seleniumbase/console_scripts/sb_install.py:73]()

---
Sources: [seleniumbase/console_scripts/sb_install.py:1-1499](), [seleniumbase/console_scripts/run.py:1-162](), [help_docs/webdriver_installation.md:1-105]()

---

# Page: Project and File Generation Commands

# Project and File Generation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/chart_maker/chart_presentation.py](examples/chart_maker/chart_presentation.py)
- [examples/chart_maker/my_chart.py](examples/chart_maker/my_chart.py)
- [examples/chart_maker/test_display_chart.py](examples/chart_maker/test_display_chart.py)
- [examples/chart_maker/test_save_chart.py](examples/chart_maker/test_save_chart.py)
- [examples/migration/__init__.py](examples/migration/__init__.py)
- [examples/migration/protractor/__init__.py](examples/migration/protractor/__init__.py)
- [help_docs/webdriver_installation.md](help_docs/webdriver_installation.md)
- [seleniumbase/console_scripts/ReadMe.md](seleniumbase/console_scripts/ReadMe.md)
- [seleniumbase/console_scripts/run.py](seleniumbase/console_scripts/run.py)
- [seleniumbase/console_scripts/sb_install.py](seleniumbase/console_scripts/sb_install.py)
- [seleniumbase/console_scripts/sb_mkchart.py](seleniumbase/console_scripts/sb_mkchart.py)
- [seleniumbase/console_scripts/sb_mkdir.py](seleniumbase/console_scripts/sb_mkdir.py)
- [seleniumbase/console_scripts/sb_mkfile.py](seleniumbase/console_scripts/sb_mkfile.py)
- [seleniumbase/console_scripts/sb_mkpres.py](seleniumbase/console_scripts/sb_mkpres.py)
- [seleniumbase/console_scripts/sb_mkrec.py](seleniumbase/console_scripts/sb_mkrec.py)
- [seleniumbase/console_scripts/sb_recorder.py](seleniumbase/console_scripts/sb_recorder.py)

</details>



## Purpose and Scope

This document covers the SeleniumBase console commands for generating project directories and test files. These commands provide scaffolding and boilerplate code to accelerate test development. The commands covered are:

- `sbase mkdir` - Project directory generation with configuration files.
- `sbase mkfile` - Test file generation with multiple syntax formats and languages.
- `sbase mkpres` - Presentation file generation using Reveal.js.
- `sbase mkchart` - Chart presentation file generation using Chart.js.

For test recording commands that also generate files (e.g., `mkrec`), see [Test Recording Commands](#6.3). For driver installation commands, see [Driver Management Commands](#6.1).

---

## Command Overview

| Command | Primary Module | Purpose | Key Options |
|---------|-------------|---------|-------------|
| `mkdir` | [seleniumbase/console_scripts/sb_mkdir.py:52-107]() | Creates project directory with config files | `--basic`, `--gha` |
| `mkfile` | [seleniumbase/console_scripts/sb_mkfile.py:92-174]() | Creates test file with boilerplate | `--bc`, `--pf`, `--cm`, language options |
| `mkpres` | [seleniumbase/console_scripts/sb_mkpres.py:59-130]() | Creates presentation file | Language options |
| `mkchart` | [seleniumbase/console_scripts/sb_mkchart.py:59-130]() | Creates chart presentation file | Language options |

All commands are invoked through the main console script entry point defined in [seleniumbase/console_scripts/run.py:50-128]().

**Sources:** [seleniumbase/console_scripts/ReadMe.md:1-49](), [seleniumbase/console_scripts/run.py:1-40]()

---

## Command Invocation Flow

The following diagram bridges the CLI command space to the internal module execution space, mapping user commands to Python entry points.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["sbase_mkdir_mkfile_mkpres"]
    end

    subgraph "CodeEntitySpace"
        ENTRY["run.py: show_basic_usage()"]
        ROUTER["run.py: main()"]
        
        MKDIR_MOD["sb_mkdir.py: main()"]
        MKFILE_MOD["sb_mkfile.py: main()"]
        MKPRES_MOD["sb_mkpres.py: main()"]
        MKCHART_MOD["sb_mkchart.py: main()"]
        
        OUTPUT["FileSystemOutput"]
    end
    
    CLI --> ENTRY
    ENTRY --> ROUTER
    ROUTER -- "mkdir" --> MKDIR_MOD
    ROUTER -- "mkfile" --> MKFILE_MOD
    ROUTER -- "mkpres" --> MKPRES_MOD
    ROUTER -- "mkchart" --> MKCHART_MOD
    
    MKDIR_MOD --> OUTPUT
    MKFILE_MOD --> OUTPUT
    MKPRES_MOD --> OUTPUT
    MKCHART_MOD --> OUTPUT
```

**Sources:** [seleniumbase/console_scripts/run.py:50-101](), [seleniumbase/console_scripts/sb_mkdir.py:52-108](), [seleniumbase/console_scripts/sb_mkfile.py:92-130]()

---

## Project Directory Generation (`mkdir`)

### Implementation Details
The `mkdir` command is implemented in [seleniumbase/console_scripts/sb_mkdir.py:52-182](). It validates the directory name (length >= 2, no slashes) [seleniumbase/console_scripts/sb_mkdir.py:76-81]() and creates a folder structure containing essential configuration files.

### Generated File Structure

```mermaid
graph TB
    subgraph "sb_mkdir.py: main()"
        ROOT["NewDirectory"]
        
        REQ["requirements.txt"]
        PYT["pytest.ini"]
        CFG["setup.cfg"]
        INIT["__init__.py"]
        
        ROOT --> REQ
        ROOT --> PYT
        ROOT --> CFG
        ROOT --> INIT
    end
```

### Configuration Details
- **`pytest.ini`**: Configures discovery patterns (`test_*.py`, `*_test.py`) and registers custom markers (e.g., `smoke`, `ready`, `qa`) [seleniumbase/console_scripts/sb_mkdir.py:129-159]().
- **`setup.cfg`**: Configures `flake8` (excludes `recordings`, `temp`), `nosetests` (logging-level=INFO), and `behave` (hides skipped/timings) [seleniumbase/console_scripts/sb_mkdir.py:167-181]().

### Options
- **`--basic` / `-b`**: Generates only the core configuration files without example tests [seleniumbase/console_scripts/sb_mkdir.py:96-97]().
- **`--gha`**: Includes a GitHub Actions workflow file (`.github/workflows/python-package.yml`) which sets up Python, installs dependencies, downloads `chromedriver` via `sbase get`, and runs tests [seleniumbase/console_scripts/sb_mkdir.py:98-99]().

**Sources:** [seleniumbase/console_scripts/sb_mkdir.py:52-182]()

---

## Test File Generation (`mkfile`)

The `mkfile` command creates a new Python test file with boilerplate code. It supports various syntax formats and multiple languages.

### Syntax Format Selection
The command supports 6 distinct syntax patterns:
1. **`--bc` / `--basecase`**: Standard `BaseCase` class inheritance (Default) [seleniumbase/console_scripts/sb_mkfile.py:67-68]().
2. **`--pf` / `--pytest-fixture`**: Uses the `sb` pytest fixture [seleniumbase/console_scripts/sb_mkfile.py:69]().
3. **`--cf` / `--class-fixture`**: Class-based tests using the `sb` fixture [seleniumbase/console_scripts/sb_mkfile.py:70]().
4. **`--cm` / `--context-manager`**: Uses the `SB()` context manager [seleniumbase/console_scripts/sb_mkfile.py:71]().
5. **`--dc` / `--driver-context`**: Uses `DriverContext()` [seleniumbase/console_scripts/sb_mkfile.py:72]().
6. **`--dm` / `--driver-manager`**: Uses the `Driver()` manager [seleniumbase/console_scripts/sb_mkfile.py:73]().

### Language and Format Logic

```mermaid
graph LR
    subgraph "sb_mkfile.py: main()"
        START["CommandInput"]
        LANG{"LanguageSelection"}
        FORMAT{"SyntaxFormat"}
        
        EN["EnglishDefault"]
        ZH["ChineseOptions"]
        FR["FrenchOptions"]
        
        BC["BaseCase"]
        SB_F["sbFixture"]
        CM["ContextManager"]
        
        START --> LANG
        LANG --> EN
        LANG --> ZH
        LANG --> FR
        
        EN --> FORMAT
        FORMAT --> BC
        FORMAT --> SB_F
        FORMAT --> CM
    end
```

### Boilerplate Content
- **Standard**: Includes `open()`, `type()`, `click()`, `assert_element()`, and `assert_text()`.
- **Basic (`-b`)**: Includes only the `open()` method [seleniumbase/console_scripts/sb_mkfile.py:38-40]().
- **UC Mode (`--uc`)**: Automatically uses the `SB(uc=True)` context manager format [seleniumbase/console_scripts/sb_mkfile.py:41]().

**Sources:** [seleniumbase/console_scripts/sb_mkfile.py:92-174]()

---

## Presentation and Chart Generation

### `mkpres` (Presentations)
Generates a file using the `Presenter` system. It defaults to the "serif" theme and includes three example slides [seleniumbase/console_scripts/sb_mkpres.py:59-130]().
- **Slide 1**: Heading and image.
- **Slide 2**: Content with a code block.
- **Slide 3**: Link and final text.

### `mkchart` (Charts)
Generates a file using the `ChartMaker` system. It creates a chart presentation with sample data structures [seleniumbase/console_scripts/sb_mkchart.py:59-130](). Example usage is demonstrated in scripts such as [examples/chart_maker/chart_presentation.py:5-37]().

Both commands support 10 languages, mapping to translated subclasses or text labels [seleniumbase/console_scripts/sb_mkpres.py:140-190](), [seleniumbase/console_scripts/sb_mkchart.py:140-190]().

**Sources:** [seleniumbase/console_scripts/sb_mkpres.py:59-130](), [seleniumbase/console_scripts/sb_mkchart.py:59-130](), [examples/chart_maker/chart_presentation.py:1-37]()

---

## File Writing and Encoding
All generation commands follow a consistent implementation pattern:
1. Content is accumulated in a list (`data = []`).
2. Lines are joined using `\r\n` (CRLF) for cross-platform compatibility [seleniumbase/console_scripts/sb_mkdir.py:125]().
3. Files are opened with `mode="w+"` and `encoding="utf-8"` [seleniumbase/console_scripts/sb_mkdir.py:124]().

**Sources:** [seleniumbase/console_scripts/sb_mkdir.py:121-126]()

---

# Page: Test Recording Commands

# Test Recording Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [help_docs/webdriver_installation.md](help_docs/webdriver_installation.md)
- [sbase/steps.py](sbase/steps.py)
- [seleniumbase/behave/behave_helper.py](seleniumbase/behave/behave_helper.py)
- [seleniumbase/console_scripts/ReadMe.md](seleniumbase/console_scripts/ReadMe.md)
- [seleniumbase/console_scripts/run.py](seleniumbase/console_scripts/run.py)
- [seleniumbase/console_scripts/sb_install.py](seleniumbase/console_scripts/sb_install.py)
- [seleniumbase/console_scripts/sb_mkchart.py](seleniumbase/console_scripts/sb_mkchart.py)
- [seleniumbase/console_scripts/sb_mkdir.py](seleniumbase/console_scripts/sb_mkdir.py)
- [seleniumbase/console_scripts/sb_mkfile.py](seleniumbase/console_scripts/sb_mkfile.py)
- [seleniumbase/console_scripts/sb_mkpres.py](seleniumbase/console_scripts/sb_mkpres.py)
- [seleniumbase/console_scripts/sb_mkrec.py](seleniumbase/console_scripts/sb_mkrec.py)
- [seleniumbase/console_scripts/sb_recorder.py](seleniumbase/console_scripts/sb_recorder.py)
- [seleniumbase/core/recorder_helper.py](seleniumbase/core/recorder_helper.py)
- [seleniumbase/extensions/recorder.zip](seleniumbase/extensions/recorder.zip)
- [seleniumbase/js_code/active_css_js.py](seleniumbase/js_code/active_css_js.py)
- [seleniumbase/js_code/recorder_js.py](seleniumbase/js_code/recorder_js.py)

</details>



This page documents the four `sbase` console commands that invoke the SeleniumBase test recording system: `mkrec`, `codegen`, `recorder`, and `record`. These commands launch a live browser session with the SeleniumBase Chrome extension loaded, capturing user actions and translating them into runnable Python test files or Gherkin feature files.

For detailed information on the underlying browser extension, the `getBestSelector` element-ranking logic, and code generation translation functions, see [7.3]().

---

## Command Overview

| Command | Alias | Input | Output |
|---|---|---|---|
| `sbase mkrec [FILE.py]` | `sbase codegen [FILE.py]` | Target `.py` filename + options | Generates a SeleniumBase test file from a recorded browser session |
| `sbase recorder` | — | Optional flags | Launches the Tkinter desktop GUI for managing recording sessions |
| `sbase record [FILE.py]` | — | Optional `.py` filename | Dispatches to `mkrec` if a filename is provided, otherwise opens the `recorder` GUI |

All recording commands are dispatched through `run.py` within the `seleniumbase/console_scripts/` package [seleniumbase/console_scripts/run.py:79-83]().

Sources: [seleniumbase/console_scripts/run.py:79-83](), [seleniumbase/console_scripts/ReadMe.md:26-28]()

---

## `sbase mkrec` and `sbase codegen`

The `mkrec` and `codegen` commands are functionally identical and share the same execution entry point implemented in `seleniumbase/console_scripts/sb_mkrec.py` via its `main()` function [seleniumbase/console_scripts/sb_mkrec.py:83-110]().

### Usage

```bash
sbase mkrec [FILE.py] [OPTIONS]
sbase codegen [FILE.py] [OPTIONS]
```

The filename argument is mandatory, must terminate with `.py`, and cannot use path separators or start with a hyphen [seleniumbase/console_scripts/sb_mkrec.py:111-122](). By default, the file must not already exist unless `--overwrite` is specified [seleniumbase/console_scripts/sb_mkrec.py:131-139]().

### Options

| Option | Description |
|---|---|
| `--url=URL` / `--url URL` | Sets the initial starting URL for the browser session [seleniumbase/console_scripts/sb_mkrec.py:171-177](). |
| `--edge` | Instructs the runner to use Microsoft Edge instead of Google Chrome [seleniumbase/console_scripts/sb_mkrec.py:146-147](). |
| `--gui` / `--headed` | Forces headed mode operation, particularly on Linux environments [seleniumbase/console_scripts/sb_mkrec.py:158-160](). |
| `--uc` / `--undetected` | Enables Undetectable Chrome (UC) Mode during recording [seleniumbase/console_scripts/sb_mkrec.py:161-164](). |
| `--ee` | Changes the exit key combination to SHIFT + ESC instead of ESC alone [seleniumbase/console_scripts/sb_mkrec.py:156-157](). |
| `--overwrite` | Overwrites the target file if it already exists on disk [seleniumbase/console_scripts/sb_mkrec.py:131-135](). |
| `--behave` / `--gherkin` | Outputs both a SeleniumBase `.py` file and corresponding Gherkin `.feature` / step files [seleniumbase/console_scripts/sb_mkrec.py:165-166](). |

Sources: [seleniumbase/console_scripts/sb_mkrec.py:1-190]()

---

## `sbase recorder`

Implemented in `seleniumbase/console_scripts/sb_recorder.py`, this command launches a Tkinter-based graphical user interface application designed to configure and control recording sessions [seleniumbase/console_scripts/sb_recorder.py:18-23]().

### Usage

```bash
sbase recorder [OPTIONS]
```

| Option | Description |
|---|---|
| `--uc` / `--undetected` | Enables UC Mode for the spawned recorder subprocess [seleniumbase/console_scripts/sb_recorder.py:171-172](). |
| `--behave` | Configures the recorder output to include Gherkin formatting [seleniumbase/console_scripts/sb_recorder.py:141-142](). |

### GUI Implementation Details

The Tkinter application defined in `sb_recorder.py` provides form fields for filename entry, starting URL, browser selection, and overwrite preferences. When the user clicks the record action, `do_recording()` validates parameters and invokes `subprocess.Popen()` to execute the underlying `mkrec` command [seleniumbase/console_scripts/sb_recorder.py:82-185](). It tracks active subprocess state via `sb_config.rec_subprocess_p` to prevent concurrent overlapping recording processes [seleniumbase/console_scripts/sb_recorder.py:91-101]().

Sources: [seleniumbase/console_scripts/sb_recorder.py:1-187]()

---

## `sbase record`

The `record` command acts as a polymorphic dispatcher handled in `run.py` [seleniumbase/console_scripts/run.py:81-81](). If additional arguments (such as a filename) are passed, it routes execution to `sb_mkrec.main()`. If invoked with zero arguments, it delegates directly to `sb_recorder.main()` to open the desktop GUI.

Sources: [seleniumbase/console_scripts/run.py:79-83]()

---

## Recording Architecture

This diagram bridges natural language command names to the concrete Python code entities and modules responsible for processing test recording requests.

**Diagram: CLI Dispatch to Implementation Code Entities**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_MKREC["sbase mkrec / codegen"]
        NL_RECORDER["sbase recorder"]
        NL_RECORD["sbase record"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RUN["seleniumbase/console_scripts/run.py"]
        MKREC["seleniumbase/console_scripts/sb_mkrec.py:main()"]
        RECORDER["seleniumbase/console_scripts/sb_recorder.py:main()"]
        DO_REC["seleniumbase/console_scripts/sb_recorder.py:do_recording()"]
        JS["seleniumbase/js_code/recorder_js.py"]
        EXT["seleniumbase/extensions/recorder.zip"]
    end

    NL_MKREC --> RUN
    NL_RECORDER --> RUN
    NL_RECORD --> RUN
    
    RUN -->|"args present"| MKREC
    RUN -->|"no args"| RECORDER
    RECORDER --> DO_REC
    DO_REC -->|"subprocesses"| MKREC
    MKREC -->|"injects"| JS
    JS -->|"loads via browser"| EXT
```

Sources: [seleniumbase/console_scripts/run.py:79-83](), [seleniumbase/console_scripts/sb_mkrec.py:83-110](), [seleniumbase/console_scripts/sb_recorder.py:18-185](), [seleniumbase/js_code/recorder_js.py:1-10](), [seleniumbase/extensions/recorder.zip:1-5]()

---

## Recording Session Workflow

This sequence diagram maps user interactions to specific function calls and browser execution steps during an active recording session.

**Diagram: End-to-End Recording Session Execution Flow**

```mermaid
sequenceDiagram
    participant User as "User CLI"
    participant RunModule as "run.py"
    participant MkRecModule as "sb_mkrec.py:main()"
    participant PytestSubproc as "subprocess.Popen(pytest)"
    participant Browser as "Browser Driver"
    participant RecJS as "recorder_js.py"

    User->>RunModule: "sbase mkrec test.py --url=example.com"
    RunModule->>MkRecModule: "Invoke main()"
    MkRecModule->>PytestSubproc: "Spawn pytest with --recorder flag"
    PytestSubproc->>Browser: "Launch browser with recorder.zip extension"
    Browser->>RecJS: "Inject recorder_js into document context"
    User->>Browser: "Perform clicks and typing"
    Browser->>RecJS: "Capture events & store in sessionStorage.recorded_actions"
    User->>Browser: "Press ESC key"
    Browser->>PytestSubproc: "Signal recording termination"
    PytestSubproc->>MkRecModule: "Generate code via generate_sbase_code()"
    MkRecModule->>User: "Write finalized test script to test.py"
```

Sources: [seleniumbase/console_scripts/sb_mkrec.py:83-190](), [seleniumbase/console_scripts/run.py:79-83](), [seleniumbase/js_code/recorder_js.py:5-30]()

---

## Selector Generation (`getBestSelector`)

The core selector generation logic resides within `seleniumbase/js_code/recorder_js.py` in the JavaScript function `getBestSelector(el)` [seleniumbase/js_code/recorder_js.py:122-125](). It evaluates candidate CSS selectors for target elements in a structured fallback hierarchy:

1. **ID-based Selectors**: Evaluated via `cssPathById(el)` if the ID is stable and does not contain illegal characters or leading digits [seleniumbase/js_code/recorder_js.py:6-32]().
2. **Data Attributes**: Iterates through an array of preferred test attributes (`data-qa`, `data-tid`, `data-test`, `data-testid`, `data-cy`, etc.) [seleniumbase/js_code/recorder_js.py:130-146]().
3. **Class-based Selectors**: Evaluated via `cssPathByClass(el)` if unique and containing hyphens [seleniumbase/js_code/recorder_js.py:62-88]().
4. **Attribute-based Selectors**: Evaluated via `cssPathByAttribute(el, attr)` for standard attributes like `name`, `title`, or `href` [seleniumbase/js_code/recorder_js.py:33-61]().
5. **Tag Name Fallback**: Falls back to unique tag-based hierarchies if no unique attributes exist.

Sources: [seleniumbase/js_code/recorder_js.py:6-200]()

---

## Browser Extension Artifacts

The underlying browser extension is bundled as an archive at `seleniumbase/extensions/recorder.zip` [seleniumbase/extensions/recorder.zip:1-5](). It contains the following structure:

| Internal File | Component Role |
|---|---|
| `manifest.json` | Extension manifest defining permissions and background scripts |
| `contentScript.js` | Content script injected into DOM contexts to communicate user actions |
| `background.js` | Service worker managing extension lifecycle and event coordination |
| `images/` | Extension toolbar icons and graphical assets |

Sources: [seleniumbase/extensions/recorder.zip:1-5]()

---

## Error Conditions and Validations

| Validation Rule | Trigger Condition | Handling Behavior |
|---|---|---|
| Invalid File Extension | Filename does not end with `.py` | Raises an exception via `invalid_run_command()` [seleniumbase/console_scripts/sb_mkrec.py:114-115]() |
| Invalid Path Separators | Filename contains `/` or `\` | Raises path restriction error [seleniumbase/console_scripts/sb_mkrec.py:120-121]() |
| Existing File Collision | Target file already exists | Raises error unless `--overwrite` is provided [seleniumbase/console_scripts/sb_mkrec.py:134-139]() |
| Invalid URL Format | Malformed URL string in GUI | Displays `messagebox.showwarning` [seleniumbase/console_scripts/sb_recorder.py:121-124]() |
| Concurrent Recording | Recorder launched while active | Displays "Already Running!" warning dialog [seleniumbase/console_scripts/sb_recorder.py:61-66]() |

Sources: [seleniumbase/console_scripts/sb_mkrec.py:112-139](), [seleniumbase/console_scripts/sb_recorder.py:58-124]()

---

# Page: Utility Commands

# Utility Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/case_plans/basic_test.MyTestClass.test_basics.md](examples/case_plans/basic_test.MyTestClass.test_basics.md)
- [examples/case_plans/my_first_test.MyTestClass.test_swag_labs.md](examples/case_plans/my_first_test.MyTestClass.test_swag_labs.md)
- [examples/case_plans/shadow_root_test.ShadowRootTest.test_shadow_root.md](examples/case_plans/shadow_root_test.ShadowRootTest.test_shadow_root.md)
- [examples/case_plans/test_assert_elements.ListAssertTests.test_assert_list_of_elements.md](examples/case_plans/test_assert_elements.ListAssertTests.test_assert_list_of_elements.md)
- [examples/case_plans/test_calculator.CalculatorTests.test_6_times_7_plus_12_equals_54.md](examples/case_plans/test_calculator.CalculatorTests.test_6_times_7_plus_12_equals_54.md)
- [examples/case_plans/test_demo_site.DemoSiteTests.test_demo_site.md](examples/case_plans/test_demo_site.DemoSiteTests.test_demo_site.md)
- [examples/case_plans/test_login.SwagLabsLoginTests.test_swag_labs_login.md](examples/case_plans/test_login.SwagLabsLoginTests.test_swag_labs_login.md)
- [examples/case_plans/test_mfa_login.TestMFALogin.test_mfa_login.md](examples/case_plans/test_mfa_login.TestMFALogin.test_mfa_login.md)
- [examples/case_summary.md](examples/case_summary.md)
- [seleniumbase/console_scripts/logo_helper.py](seleniumbase/console_scripts/logo_helper.py)
- [seleniumbase/console_scripts/rich_helper.py](seleniumbase/console_scripts/rich_helper.py)
- [seleniumbase/console_scripts/sb_behave_gui.py](seleniumbase/console_scripts/sb_behave_gui.py)
- [seleniumbase/console_scripts/sb_caseplans.py](seleniumbase/console_scripts/sb_caseplans.py)
- [seleniumbase/console_scripts/sb_commander.py](seleniumbase/console_scripts/sb_commander.py)
- [seleniumbase/console_scripts/sb_print.py](seleniumbase/console_scripts/sb_print.py)
- [seleniumbase/translate/translator.py](seleniumbase/translate/translator.py)

</details>



This page documents the utility commands provided by SeleniumBase, which facilitate test development, code maintenance, security, translation, infrastructure management, and graphical test execution. These commands complement the core driver management and test execution systems and are invoked via the `sbase` or `seleniumbase` command-line interface.

## Overview of Utility Commands

SeleniumBase utility commands are dispatched via `seleniumbase/console_scripts/run.py`. They range from code formatting and translation to GUI-based test management, security tools, and grid infrastructure support.

```mermaid
flowchart TD
    subgraph "sbase Utility Command Dispatcher"
        run["run.py: main()"]
        run --> print["sb_print.py"]
        run --> trans["translator.py"]
        run --> cmdr["sb_commander.py"]
        run --> bgui["sb_behave_gui.py"]
        run --> cplans["sb_caseplans.py"]
        run --> mkpres["sb_mkpres.py"]
        run --> mkchart["sb_mkchart.py"]
    end

    subgraph "Functional Groups"
        formatting["Code Formatting & View"]
        localization["Localization & Translation"]
        interfaces["Graphical User Interfaces"]
        management["Test Case Management"]
    end

    print --> formatting
    trans --> localization
    cmdr --> interfaces
    bgui --> interfaces
    cplans --> management
    mkpres --> management
    mkchart --> management
```

Sources: [seleniumbase/console_scripts/run.py:10-140](), [seleniumbase/console_scripts/sb_print.py:1-12]()

### Natural Language to Code Mapping: CLI Utilities

The following diagram bridges user-facing utility commands in natural language to their concrete code entities in the SeleniumBase codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_Print["Print File with Syntax Highlighting"]
        NL_Trans["Translate Python Script Language"]
        NL_Gui["Launch Pytest GUI Commander"]
        NL_Case["Generate Case Plans Markdown"]
    end

    subgraph "Code Entity Space"
        Code_Print["seleniumbase/console_scripts/sb_print.py:main()"]
        Code_Trans["seleniumbase/translate/translator.py:process_test_file()"]
        Code_Gui["seleniumbase/console_scripts/sb_commander.py:create_tkinter_gui()"]
        Code_Case["seleniumbase/console_scripts/sb_caseplans.py:generate_case_plan_boilerplates()"]
    end

    NL_Print --> Code_Print
    NL_Trans --> Code_Trans
    NL_Gui --> Code_Gui
    NL_Case --> Code_Case
```

Sources: [seleniumbase/console_scripts/sb_print.py:63-120](), [seleniumbase/translate/translator.py:103-162](), [seleniumbase/console_scripts/sb_commander.py:172-219](), [seleniumbase/console_scripts/sb_caseplans.py:67-142]()

---

## Code Visualization and Formatting

### Print Command
The `print` command uses the `rich` library to output file contents with syntax highlighting and optional line numbering. It includes logic to handle double-width characters (Chinese, Japanese, Korean) for accurate console width calculations [seleniumbase/console_scripts/sb_print.py:45-60]().

**Key Functions:**
- `main()`: Detects file extensions to determine the appropriate lexer (Python, JavaScript, Markdown, HTML, CSS, etc.) [seleniumbase/console_scripts/sb_print.py:75-102]().
- `rich_helper.process_syntax()`: Invokes `rich.syntax.Syntax` to generate highlighted console output [seleniumbase/console_scripts/rich_helper.py:6-15]().

**Usage:**
```bash
sbase print [FILE] -n
```

Sources: [seleniumbase/console_scripts/sb_print.py:63-120](), [seleniumbase/console_scripts/rich_helper.py:1-15]()

---

## Localization and Translation

### Translation System
The `translate` command converts SeleniumBase scripts between supported natural languages by swapping method names and import statements using a master dictionary [seleniumbase/translate/translator.py:1-29]().

**Data Flow:**
1. `translator.py` reads the target Python file [seleniumbase/translate/translator.py:103-115]().
2. It identifies the current language via imports (e.g., matching language-specific `BaseCase` imports) [seleniumbase/translate/translator.py:117-140]().
3. It maps method names to the target language using `master_dict.MD` [seleniumbase/translate/translator.py:108-112]().
4. It outputs the result via printing, overwriting, or copying to a new file (e.g., `test_1_ja.py`) [seleniumbase/translate/translator.py:13-28]().

```mermaid
flowchart LR
    subgraph "Translation Logic"
        MD["master_dict.py"]
        Trans["translator.py"]
        Source["Source .py"]
        Output["Translated .py"]
    end
    Source -->|"process_test_file()"| Trans
    MD -->|"Method Mappings"| Trans
    Trans -->|"overwrite / copy"| Output
```

Sources: [seleniumbase/translate/translator.py:103-162](), [seleniumbase/translate/master_dict.py:1-40]()

---

## Graphical User Interfaces

### SeleniumBase Commander (GUI)
The `commander` (or `gui`) command launches a Tkinter-based desktop application for running `pytest` tests without manually typing CLI arguments [seleniumbase/console_scripts/sb_commander.py:1-19]().

**Implementation Details:**
- **File:** `seleniumbase/console_scripts/sb_commander.py`
- **Function:** `do_pytest_run()` constructs a full `pytest` command string based on GUI selections (browser choice, thread count, headless mode, dashboard, etc.) and executes it via `subprocess.Popen` [seleniumbase/console_scripts/sb_commander.py:54-168]().
- **Features:** Supports thread count selection, session reuse flags (`--rs`, `--rcs`), and live dashboard activation [seleniumbase/console_scripts/sb_commander.py:108-140]().

Sources: [seleniumbase/console_scripts/sb_commander.py:1-19](), [seleniumbase/console_scripts/sb_commander.py:54-170]()

### Behave GUI
Similar to Commander, the `behave-gui` command provides a graphical interface specifically for Gherkin/Behave feature files and step definitions [seleniumbase/console_scripts/sb_behave_gui.py:1-15]().

**Implementation Details:**
- **File:** `seleniumbase/console_scripts/sb_behave_gui.py`
- **Function:** `do_behave_run()` maps GUI toggles to Behave define variables (e.g., `-D dashboard`, `-D headless`, `-D rs`) [seleniumbase/console_scripts/sb_behave_gui.py:51-124]().

Sources: [seleniumbase/console_scripts/sb_behave_gui.py:1-15](), [seleniumbase/console_scripts/sb_behave_gui.py:51-166]()

---

## Test Case Management (Case Plans)

The `caseplans` command manages Markdown-based test documentation and traceability matrices [seleniumbase/console_scripts/sb_caseplans.py:1-17](). It identifies test files in the codebase and generates boilerplate `.md` files in a `case_plans/` directory [seleniumbase/console_scripts/sb_caseplans.py:105-141]().

**Key Functions:**
- `generate_case_plan_boilerplates()`: Creates structured Markdown tables for selected tests [seleniumbase/console_scripts/sb_caseplans.py:67-142]().
- `view_summary_of_existing_case_plans()`: Scans existing `.md` files and generates a summary report (`case_summary.md`) with status indicators (🔵 for customized tables, ⭕ for boilerplate code, 🚧 for incomplete files) [seleniumbase/console_scripts/sb_caseplans.py:162-217]().

Sources: [seleniumbase/console_scripts/sb_caseplans.py:1-16](), [examples/case_summary.md:1-24]()

---

## Security and Encryption

SeleniumBase provides built-in utilities to encrypt and decrypt sensitive data (such as passwords and API keys) used in automation scripts.

- **`encrypt`**: An interactive CLI utility that prompts for a string and outputs an encrypted token wrapped with specific delimiters (`$^*ENCRYPT=` and `?&#$`) based on the encryption key in `settings.py`.
- **`decrypt`**: A programmatic or CLI method (`encryption.decrypt()`) used to retrieve original plaintext strings inside test execution.

Sources: [seleniumbase/console_scripts/run.py:600-615](), [seleniumbase/config/settings.py:1-50]()

---

## Infrastructure, Network, and Presentation

### Natural Language to Code Mapping: Infrastructure & Security

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_Proxy["Start Proxy Server"]
        NL_Grid["Manage Grid Hub & Node"]
        NL_Enc["Encrypt / Decrypt Credentials"]
        NL_Pres["Generate Presentation Script"]
    end

    subgraph "Code Entity Space"
        Code_Proxy["seleniumbase/console_scripts/run.py:sub_proxy()"]
        Code_Grid["seleniumbase/console_scripts/run.py:sub_grid_hub() / sub_grid_node()"]
        Code_Enc["seleniumbase/common/encryption.py:encrypt() / decrypt()"]
        Code_Pres["seleniumbase/console_scripts/sb_mkpres.py:main()"]
    end

    NL_Proxy --> Code_Proxy
    NL_Grid --> Code_Grid
    NL_Enc --> Code_Enc
    NL_Pres --> Code_Pres
```

Sources: [seleniumbase/console_scripts/run.py:615-650](), [seleniumbase/console_scripts/sb_mkpres.py:1-30]()

### Grid and Proxy Commands
- **`proxy`**: Starts a local proxy server for traffic inspection and mocking [seleniumbase/console_scripts/run.py:615]().
- **`download server`**: Downloads the Selenium Standalone Server JAR required for running local Selenium Grid hubs and nodes [seleniumbase/console_scripts/run.py:615-628]().
- **`grid-hub` / `grid-node`**: Commands to spin up Selenium Grid Hub and Node instances directly from the CLI [seleniumbase/console_scripts/run.py:631-650]().

### Presentation and Chart Generation
- **`mkpres`**: Generates a SeleniumBase Presentation boilerplate script utilizing the `Presenter` system and `BaseCase` [seleniumbase/console_scripts/sb_mkpres.py:1-24]().
- **`mkchart`**: Generates boilerplate scripts for creating HighCharts-based data visualizations [seleniumbase/console_scripts/sb_mkchart.py:1-24]().

Sources: [seleniumbase/console_scripts/run.py:610-650](), [seleniumbase/console_scripts/sb_mkpres.py:133-192](), [seleniumbase/console_scripts/sb_mkchart.py:132-182]()

---

## Miscellaneous Utilities Reference

| Command | File Pointer | Description |
| :--- | :--- | :--- |
| `objectify` | `run.py:435` | Converts page objects or test flows into structured objects. |
| `convert` | `run.py:429` | Converts Selenium IDE exported scripts into SeleniumBase Python format. |
| `behave-options` | `run.py:420` | Lists all available CLI options and flags for Behave BDD integration. |
| `methods` | `run.py:410` | Lists common SeleniumBase BaseCase methods for quick reference. |

Sources: [seleniumbase/console_scripts/run.py:410-440]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_config.yml](_config.yml)
- [examples/ReadMe.md](examples/ReadMe.md)
- [examples/behave_bdd/ReadMe.md](examples/behave_bdd/ReadMe.md)
- [examples/capabilities/ReadMe.md](examples/capabilities/ReadMe.md)
- [examples/example_logs/ReadMe.md](examples/example_logs/ReadMe.md)
- [examples/master_qa/ReadMe.md](examples/master_qa/ReadMe.md)
- [help_docs/ReadMe.md](help_docs/ReadMe.md)
- [help_docs/customizing_test_runs.md](help_docs/customizing_test_runs.md)
- [help_docs/desired_capabilities.md](help_docs/desired_capabilities.md)
- [help_docs/features_list.md](help_docs/features_list.md)
- [help_docs/happy_customers.md](help_docs/happy_customers.md)
- [help_docs/recorder_mode.md](help_docs/recorder_mode.md)
- [integrations/behave/ReadMe.md](integrations/behave/ReadMe.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs_build/prepare.py](mkdocs_build/prepare.py)
- [seleniumbase/masterqa/ReadMe.md](seleniumbase/masterqa/ReadMe.md)
- [seleniumbase/utilities/selenium_grid/ReadMe.md](seleniumbase/utilities/selenium_grid/ReadMe.md)

</details>



## Purpose and Scope

This document covers specialized SeleniumBase features that extend beyond standard browser automation and test execution. These advanced capabilities include hybrid manual-automated testing via MasterQA, distributed test execution using Selenium Grid, automated test recording and code generation, interactive website tours and slide presentations, visual regression testing with baseline comparisons, mobile device emulation, an MCP server for AI agent integration, and environment integrations such as Docker, Linux Xvfb, and cloud CI/CD.

This is a parent page providing high-level overviews. For detailed instructions, refer to the child pages:
- [MasterQA Hybrid Testing](#7.1)
- [Selenium Grid Integration](#7.2)
- [Recorder Mode and Test Generation](#7.3)
- [Website Tours and Presentations](#7.4)
- [Visual Testing and Baseline Comparison](#7.5)
- [Mobile Testing and Device Emulation](#7.6)
- [MCP Server for AI Agents](#7.7)
- [Other Integrations (Node.js, Brython, Linux, Cloud)](#7.8)

For basic test authoring, see [Test Syntax Patterns and Formats](#5.2). For standard browser automation modes, see [Browser Control and Automation](#4).

---

## 7.1. MasterQA Hybrid Testing

MasterQA combines automated browser actions with manual human verification checkpoints. The `MasterQA` class extends `BaseCase` and pauses automation at designated verification points to display interactive dialogs asking the tester to visually confirm correctness [seleniumbase/masterqa/master_qa.py:19-517]().

### Architecture Overview

Diagram: MasterQA Architecture and Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TestScript["UserTestScript"]
        HumanVerifier["HumanTester"]
    end

    subgraph "CodeEntitySpace"
        MasterQAClass["MasterQA (seleniumbase/masterqa/master_qa.py)"]
        VerifyMethod["self.verify() (seleniumbase/masterqa/master_qa.py)"]
        BaseCaseClass["BaseCase (seleniumbase/core/base_case.py)"]
        JqueryConfirm["JqueryConfirm Dialog"]
    end

    TestScript -->|inherits| MasterQAClass
    MasterQAClass -->|extends| BaseCaseClass
    TestScript -->|invokes| VerifyMethod
    VerifyMethod -->|triggers| JqueryConfirm
    JqueryConfirm -->|prompts| HumanVerifier
    HumanVerifier -->|returns response| MasterQAClass
```
Sources: [seleniumbase/masterqa/master_qa.py:19-517](), [seleniumbase/masterqa/ReadMe.md:1-61]()

The `MasterQA` class handles verification pop-ups and collects test results into CSV summaries [seleniumbase/masterqa/master_qa.py:170-294](). For details, see [MasterQA Hybrid Testing](#7.1).

Sources: [seleniumbase/masterqa/master_qa.py:1-517](), [seleniumbase/masterqa/ReadMe.md:1-61]()

---

## 7.2. Selenium Grid Integration

SeleniumBase supports distributed test execution through Selenium Grid for running tests across multiple machines and browser configurations simultaneously [examples/capabilities/ReadMe.md:1-118]().

### Grid Connection Configuration

Grid connection is configured via command-line options such as `--server=SERVER`, `--port=PORT`, `--protocol=PROTOCOL`, and `--cap_file=CAP_FILE.py` or `--cap-string` [examples/capabilities/ReadMe.md:10-17](). Users can also initialize a local Grid using `sbase grid-hub start` and `sbase grid-node start` [examples/capabilities/ReadMe.md:113-116]().

For details, see [Selenium Grid Integration](#7.2).

Sources: [examples/capabilities/ReadMe.md:1-118](), [seleniumbase/utilities/selenium_grid/ReadMe.md:1-50]()

---

## 7.3. Recorder Mode and Test Generation

The SeleniumBase Recorder captures browser interactions and generates test code in multiple formats through a browser extension and CLI commands like `sbase mkrec` [help_docs/recorder_mode.md:8-20]().

### Recorder Workflow

The Recorder injects `recorder_js.py` into the page, evaluates robust selectors via `getBestSelector()`, saves actions to the browser's `sessionStorage`, and processes them via `recorder_helper.py` to output generated test files [help_docs/recorder_mode.md:111-115]().

For details, see [Recorder Mode and Test Generation](#7.3).

Sources: [help_docs/recorder_mode.md:1-115](), [seleniumbase/fixtures/js_utils.py:1-100]()

---

## 7.4. Website Tours and Presentations

SeleniumBase provides systems for creating interactive web content: **Tours** for walkthroughs on existing websites, and **Presenter** for generating standalone HTML presentations [help_docs/ReadMe.md:79-80]().

### Tour Libraries and Presenter System
- **Tours**: Utilize five distinct JavaScript libraries: **IntroJS**, **Bootstrap Tour**, **DriverJS**, **Shepherd**, and **Hopscotch** [help_docs/ReadMe.md:79](). Managed via `self.create_tour()`, `self.add_tour_step()`, and `self.play_tour()` [examples/tour_examples/ReadMe.md:46-95]().
- **Presenter**: Allows creating Reveal.js based slide decks using Python commands like `create_presentation()`, `add_slide()`, and `begin_presentation()` [help_docs/ReadMe.md:80]().

For details, see [Website Tours and Presentations](#7.4).

Sources: [examples/tour_examples/ReadMe.md:1-100](), [examples/presenter/ReadMe.md:1-100]()

---

## 7.5. Visual Testing and Baseline Comparison

Visual testing compares the current page layout against a saved baseline using `self.check_window()` [examples/visual_testing/ReadMe.md:1-70](). 

### Comparison Levels
- **Level 0**: Dry Run (prints differences without failing) [examples/visual_testing/ReadMe.md:34-35]()
- **Level 1**: Tags Only (compares HTML tag names) [examples/visual_testing/ReadMe.md:36-37]()
- **Level 2**: Tags + Attribute Names [examples/visual_testing/ReadMe.md:38-39]()
- **Level 3**: Full Strict (compares tags, attributes, and values) [examples/visual_testing/ReadMe.md:40-41]()

Baselines are managed using `visual_helper.py` and the `--visual_baseline` flag [examples/visual_testing/ReadMe.md:1-70](). For details, see [Visual Testing and Baseline Comparison](#7.5).

Sources: [examples/visual_testing/ReadMe.md:1-70](), [seleniumbase/core/visual_helper.py:1-110]()

---

## 7.6. Mobile Testing and Device Emulation

SeleniumBase supports mobile device emulation through Chrome's mobile metrics and user agent strings [help_docs/mobile_testing.md:1-50](). This is activated via the `--mobile` flag, `--metrics`, `--agent`, or through `Driver(mobile=True)` [help_docs/customizing_test_runs.md:93-98]()

Default device emulation configurations are defined in `constants.py` [seleniumbase/fixtures/constants.py:360-371](). For details, see [Mobile Testing and Device Emulation](#7.6).

Sources: [help_docs/mobile_testing.md:1-50](), [seleniumbase/fixtures/constants.py:360-371]()

---

## 7.7. MCP Server for AI Agents

The `seleniumbase-mcp` server located in `mcp_servers/` exposes Pure CDP Mode capabilities as Model Context Protocol (MCP) tools [README.md:46](). 

### MCP Architecture and Tools

Diagram: MCP Server and CDP Integration
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AIAgent["AIModelAgent"]
        UserPrompt["NaturalLanguagePrompt"]
    end

    subgraph "CodeEntitySpace"
        MCPServer["seleniumbase-mcp (mcp_servers/)"]
        CDPClient["sb_cdp.Chrome (seleniumbase/fixtures/cdp_driver/)"]
        CDPProtocol["ChromeDevToolsProtocol"]
    end

    UserPrompt -->|sent to| AIAgent
    AIAgent -->|invokes tool via MCP| MCPServer
    MCPServer -->|drives session via| CDPClient
    CDPClient -->|executes commands via| CDPProtocol
```
Sources: [README.md:46](), [mcp_servers/README.md:1-50]()

The server handles tool catalogs, session lifecycles, and error reporting for AI harnesses [README.md:46](). For details, see [MCP Server for AI Agents](#7.7).

Sources: [README.md:46](), [mcp_servers/README.md:1-50]()

---

## 7.8. Other Integrations (Node.js, Brython, Linux, Cloud)

SeleniumBase includes a variety of auxiliary integrations located in the `integrations/` directory [mkdocs.yml:120-132]().

### Integration Modules
- **Node.js**: Demo servers and test runners (`integrations/node_js`) [mkdocs.yml:132]()
- **Brython**: In-browser Python execution support.
- **Linux & Cloud**: Xvfb virtual frame buffer scripts, Jenkins configuration scripts for Google Cloud and Azure, and GitHub Actions workflow templates (`integrations/github/workflows`) [mkdocs.yml:122-130]()
- **Docker**: Containerization definitions (`integrations/docker/ReadMe.md`) [mkdocs.yml:120]()

For details, see [Other Integrations (Node.js, Brython, Linux, Cloud)](#7.8).

Sources: [mkdocs.yml:120-132](), [integrations/docker/ReadMe.md:1-50]()

---

# Page: MasterQA Hybrid Testing

# MasterQA Hybrid Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/behave_bdd/ReadMe.md](examples/behave_bdd/ReadMe.md)
- [examples/capabilities/ReadMe.md](examples/capabilities/ReadMe.md)
- [examples/master_qa/ReadMe.md](examples/master_qa/ReadMe.md)
- [help_docs/desired_capabilities.md](help_docs/desired_capabilities.md)
- [help_docs/happy_customers.md](help_docs/happy_customers.md)
- [integrations/behave/ReadMe.md](integrations/behave/ReadMe.md)
- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/ReadMe.md](seleniumbase/masterqa/ReadMe.md)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)
- [seleniumbase/utilities/selenium_grid/ReadMe.md](seleniumbase/utilities/selenium_grid/ReadMe.md)

</details>



## Purpose and Scope

MasterQA provides a hybrid testing approach that combines automated browser actions with manual verification steps. This system allows testers to automate the repetitive parts of web navigation and setup while pausing at critical points for human verification and approval. Tests inherit from the `MasterQA` class instead of `BaseCase`, enabling selective manual checkpoints within otherwise automated test flows.

For fully automated testing without manual verification, see [BaseCase Class](#3.1). For advanced automation modes, see [Undetectable Chrome Mode (UC Mode)](#4.3) and [Chrome DevTools Protocol Mode (CDP Mode)](#4.4).

---

## Architecture Overview

MasterQA is implemented as a subclass of `BaseCase` that adds manual verification capabilities. The system intercepts the standard test lifecycle to inject verification dialogs and result tracking.

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        BaseCase["BaseCase<br/>(seleniumbase/fixtures/base_case.py)"]
        MasterQA["MasterQA<br/>(seleniumbase/masterqa/master_qa.py)"]
        Verify["verify()<br/>(seleniumbase/masterqa/master_qa.py:47-56)"]
        Dialog["__jq_confirm_dialog()<br/>(seleniumbase/masterqa/master_qa.py:121-169)"]
        Setup["setUp()<br/>(seleniumbase/masterqa/master_qa.py:20-46)"]
        Teardown["tearDown()<br/>(seleniumbase/masterqa/master_qa.py:64-73)"]
    end
    
    subgraph "Natural_Language_Space"
        Human["Human-in-the-Loop Verification"]
        Popup["Verification Pop-up Window"]
        Reporting["Result Reporting & CSV Logs"]
    end
    
    BaseCase --> MasterQA
    MasterQA --> Verify
    Verify --> Dialog
    MasterQA --> Setup
    MasterQA --> Teardown
    
    Verify -.-> Human
    Dialog -.-> Popup
    Teardown -.-> Reporting
```

**Diagram Title**: Bridging Natural Language Space to Code Entity Space in MasterQA

The `MasterQA` class extends `BaseCase` at `[seleniumbase/masterqa/master_qa.py:19-23]()`, inheriting all standard SeleniumBase methods while adding manual verification capabilities. The class is initialized with `masterqa_mode=True` to signal special handling in the base class lifecycle.

The jQuery Confirm library is used for dialog rendering through methods in `js_utils.py`, specifically `activate_jquery_confirm()` which injects the required CSS and JavaScript files at runtime.

Sources: `[seleniumbase/masterqa/master_qa.py:1-73]()`, `[seleniumbase/config/settings.py:131-146]()`

---

## Key Class Members and Initialization

The `MasterQA` class maintains state through several instance variables initialized during `setUp()`:

| Variable | Type | Purpose |
|----------|------|---------|
| `check_count` | int | Total number of `verify()` calls made `[seleniumbase/masterqa/master_qa.py:21]()` |
| `manual_check_count` | int | Total manual verification attempts `[seleniumbase/masterqa/master_qa.py:81]()` |
| `manual_check_successes` | int | Count of approved verifications `[seleniumbase/masterqa/master_qa.py:82]()` |
| `incomplete_runs` | int | Count of incomplete/timed-out checks `[seleniumbase/masterqa/master_qa.py:83]()` |
| `page_results_list` | list | Detailed results for report generation `[seleniumbase/masterqa/master_qa.py:84]()` |
| `auto_close_results_page` | bool | Whether to auto-close results after test `[seleniumbase/masterqa/master_qa.py:22]()` |

Configuration constants are loaded from `settings.py` at `[seleniumbase/masterqa/master_qa.py:24-40]()`:

```python
self.LATEST_REPORT_DIR = settings.LATEST_REPORT_DIR
self.ARCHIVE_DIR = settings.REPORT_ARCHIVE_DIR  
self.RESULTS_PAGE = settings.HTML_REPORT
self.BAD_PAGE_LOG = settings.RESULTS_TABLE
self.DEFAULT_VALIDATION_TITLE = "Manual Check"
self.DEFAULT_VALIDATION_MESSAGE = settings.MASTERQA_DEFAULT_VALIDATION_MESSAGE
self.WAIT_TIME_BEFORE_VERIFY = settings.MASTERQA_WAIT_TIME_BEFORE_VERIFY
self.START_IN_FULL_SCREEN_MODE = settings.MASTERQA_START_IN_FULL_SCREEN_MODE
self.MAX_IDLE_TIME_BEFORE_QUIT = settings.MASTERQA_MAX_IDLE_TIME_BEFORE_QUIT
```

Sources: `[seleniumbase/masterqa/master_qa.py:20-45]()`, `[seleniumbase/masterqa/master_qa.py:81-84]()`, `[seleniumbase/config/settings.py:131-146]()`

---

## The verify() Method Workflow

The `verify()` method is the primary interface for manual checkpoints. It pauses test execution and presents a dialog for user approval or rejection.

```mermaid
sequenceDiagram
    participant Test as "test_masterqa()"
    participant Verify as "verify()"
    participant Check as "__manual_page_check()"
    participant Dialog as "__jq_confirm_dialog()"
    participant JS as "execute_script()"
    participant User as "Human_Tester"
    
    Test->>Verify: self.verify("Check visible?")
    Verify->>Verify: self.check_count += 1
    
    alt self.headless == True
        Verify->>Test: return (skip check)
    else Interactive Mode
        Verify->>Check: __manual_page_check(*args)
        Check->>Check: time.sleep(WAIT_TIME_BEFORE_VERIFY)
        Check->>Dialog: __jq_confirm_dialog(question)
        Dialog->>JS: jconfirm({...buttons...})
        JS->>User: Display modal dialog
        
        loop Polling Loop (0.1s interval)
            Check->>JS: return jconfirm.lastButtonText
            alt lastButtonText == "Success!"
                Check->>Test: return (Success)
            else lastButtonText == "Failure!"
                Check->>Test: raise Exception (Failure)
            end
        end
    end
```

**Diagram Title**: Execution Flow of verify() and Modal Polling

The method implementation at `[seleniumbase/masterqa/master_qa.py:47-55]()` immediately checks for headless mode to skip manual verification:

```python
def verify(self, *args):
    warn_msg = "\nWARNING: MasterQA skips manual checks in headless mode!"
    self.check_count += 1
    if self.headless:
        if self.check_count == 1:
            print(warn_msg)
        return
    # This is where the magic happens
    self.__manual_page_check(*args)
```

Sources: `[seleniumbase/masterqa/master_qa.py:47-55]()`, `[seleniumbase/masterqa/master_qa.py:170-276]()`

---

## jQuery Confirm Dialog System

MasterQA uses jQuery Confirm to create interactive modal dialogs for user verification. The dialog system is activated through the `__jq_confirm_dialog()` method `[seleniumbase/masterqa/master_qa.py:121-169]()`.

```mermaid
graph TB
    subgraph "Dialog_Construction"
        DialogFunc["__jq_confirm_dialog()<br/>(seleniumbase/masterqa/master_qa.py:121-169)"]
        Escape["escape_quotes_if_needed()<br/>(seleniumbase/fixtures/js_utils.py)"]
        JConfirmCall["jconfirm({...})"]
    end
    
    subgraph "Button_Actions"
        PassBtn["pass_button<br/>YES / PASS (y, p, 1)<br/>$jqc_status = Success!"]
        FailBtn["fail_button<br/>NO / FAIL (n, f, 2)<br/>$jqc_status = Failure!"]
    end
    
    subgraph "Driver_Execution"
        ExecScript["self.execute_script(jqcd)<br/>(seleniumbase/fixtures/base_case.py)"]
    end
    
    DialogFunc --> Escape
    Escape --> JConfirmCall
    JConfirmCall --> PassBtn
    JConfirmCall --> FailBtn
    JConfirmCall --> ExecScript
```

**Diagram Title**: jQuery Confirm Dialog Architecture and Execution

The dialog is constructed with JavaScript injection at `[seleniumbase/masterqa/master_qa.py:121-168]()` using the `jconfirm()` function. The JavaScript string is built with `js_utils.escape_quotes_if_needed()` at `[seleniumbase/masterqa/master_qa.py:129]()` to prevent injection issues. Key configuration:

- **Box Width**: 32.5% of viewport (`boxWidth: '32.5%%'`) `[seleniumbase/masterqa/master_qa.py:132]()`
- **Theme**: Bootstrap styling with scale animation (`theme: 'bootstrap', animation: 'scale'`) `[seleniumbase/masterqa/master_qa.py:137-139]()`
- **Draggable**: True with 1px window gap (`draggable: true, dragWindowGap: 1`) `[seleniumbase/masterqa/master_qa.py:140-141]()`
- **Button Configuration**: Two buttons with keyboard shortcuts defined at lines 146-163:
  - `pass_button`: Keys `['y', 'p', '1']` - Green button (`btnClass: 'btn-green'`) `[seleniumbase/masterqa/master_qa.py:146-154]()`
  - `fail_button`: Keys `['n', 'f', '2']` - Red button (`btnClass: 'btn-red'`) `[seleniumbase/masterqa/master_qa.py:155-163]()`

Sources: `[seleniumbase/masterqa/master_qa.py:121-276]`, `[seleniumbase/config/settings.py:131-146]()`

---

## Results Tracking and Data Structures

MasterQA maintains detailed records of each verification attempt in the `self.page_results_list` attribute initialized at `[seleniumbase/masterqa/master_qa.py:84]()`. Each result is formatted as a CSV-compatible string with 10 comma-separated fields.

```mermaid
graph LR
    subgraph "Result_Methods"
        AddSuccess["__add_success()<br/>(seleniumbase/masterqa/master_qa.py:278-293)"]
        AddFailure["__add_failure()<br/>(seleniumbase/masterqa/master_qa.py:295-342)"]
    end
    
    subgraph "Data_Storage"
        PageResults["self.page_results_list<br/>List[str]"]
        BadLog["__add_bad_page_log_file()<br/>(seleniumbase/masterqa/master_qa.py:359-372)"]
        CSVFile["results_table.csv"]
    end
    
    AddSuccess --> PageResults
    AddFailure --> PageResults
    PageResults --> BadLog
    BadLog --> CSVFile
```

**Diagram Title**: Results Tracking Data Flow and CSV Generation

Success results are added by `__add_success()` at `[seleniumbase/masterqa/master_qa.py:278-293]()`:

```python
def __add_success(self, exception_info):
    self.page_results_list.append(
        '"%s","%s","%s","%s","%s","%s","%s","%s","%s","%s"'
        % (
            self.manual_check_count,
            "PASSED!",
            "*",
            "*",
            exception_info,
            self.browser,
            self.__get_timestamp()[:-3],
            "N/A",
            self.id(),
            "*",
        )
    )
```

Failure results include additional artifacts created by `__add_failure()` at `[seleniumbase/masterqa/master_qa.py:295-342]()`.

Sources: `[seleniumbase/masterqa/master_qa.py:278-342]`, `[seleniumbase/config/settings.py:53-59]()`

---

## Report Generation and Display

After test completion, MasterQA generates an HTML report with visual summaries and links to failure artifacts via `__process_manual_check_results()` at `[seleniumbase/masterqa/master_qa.py:344-469]()`.

1. **CSV Generation** at `[seleniumbase/masterqa/master_qa.py:359-372]()`: Writes `results_table.csv`.
2. **HTML Report** at `[seleniumbase/masterqa/master_qa.py:374-469]()`: Creates summary statistics and links.
3. **Browser Display**: Automatically opens the HTML results report unless suppressed or running in headless mode.

Sources: `[seleniumbase/masterqa/master_qa.py:344-469]()`, `[seleniumbase/core/report_helper.py:169-181]()`

---

## Configuration Options

MasterQA behavior can be customized through several settings constants and instance variables.

| Setting | Default | Purpose | Source |
|---------|---------|---------|--------|
| `DEFAULT_VALIDATION_TITLE` | "Manual Check" | Title shown in verification dialogs | `[master_qa.py:28]()` |
| `DEFAULT_VALIDATION_MESSAGE` | (from settings) | Default message when verify() called without args | `[master_qa.py:29-31]()` |
| `WAIT_TIME_BEFORE_VERIFY` | (from settings) | Seconds to wait before showing dialog | `[master_qa.py:32-34]()` |
| `START_IN_FULL_SCREEN_MODE` | (from settings) | Whether to maximize browser on startup | `[master_qa.py:35-37]()` |
| `MAX_IDLE_TIME_BEFORE_QUIT` | (from settings) | Seconds to wait for user input before timeout | `[master_qa.py:38-40]()` |
| `auto_close_results_page` | False | Whether to skip manual results review | `[master_qa.py:22]()` |

Sources: `[seleniumbase/masterqa/master_qa.py:20-62]()`, `[seleniumbase/config/settings.py:131-146]()`

---

## Headless Mode Handling

MasterQA includes special logic to gracefully handle headless execution where manual verification is impossible. Manual checks are skipped with a warning message, and results are finalized automatically without blocking on human input.

Sources: `[seleniumbase/masterqa/master_qa.py:42-69]()`

---

# Page: Selenium Grid Integration

# Selenium Grid Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/capabilities/mac_cap_file.py](examples/capabilities/mac_cap_file.py)
- [examples/capabilities/sample_cap_file_BS.py](examples/capabilities/sample_cap_file_BS.py)
- [examples/capabilities/sample_cap_file_BS.yml](examples/capabilities/sample_cap_file_BS.yml)
- [examples/capabilities/sample_cap_file_SL.py](examples/capabilities/sample_cap_file_SL.py)
- [examples/capabilities/selenoid_cap_file.py](examples/capabilities/selenoid_cap_file.py)
- [examples/capabilities/win10_cap_file.py](examples/capabilities/win10_cap_file.py)
- [seleniumbase/core/capabilities_parser.py](seleniumbase/core/capabilities_parser.py)
- [seleniumbase/utilities/selenium_grid/download_selenium_server.py](seleniumbase/utilities/selenium_grid/download_selenium_server.py)
- [seleniumbase/utilities/selenium_grid/grid-hub](seleniumbase/utilities/selenium_grid/grid-hub)
- [seleniumbase/utilities/selenium_grid/grid-node](seleniumbase/utilities/selenium_grid/grid-node)
- [seleniumbase/utilities/selenium_grid/grid_hub.py](seleniumbase/utilities/selenium_grid/grid_hub.py)
- [seleniumbase/utilities/selenium_grid/grid_node.py](seleniumbase/utilities/selenium_grid/grid_node.py)
- [seleniumbase/utilities/selenium_grid/register-grid-node.bat](seleniumbase/utilities/selenium_grid/register-grid-node.bat)
- [seleniumbase/utilities/selenium_grid/register-grid-node.sh](seleniumbase/utilities/selenium_grid/register-grid-node.sh)
- [seleniumbase/utilities/selenium_grid/start-grid-hub.bat](seleniumbase/utilities/selenium_grid/start-grid-hub.bat)
- [seleniumbase/utilities/selenium_grid/start-grid-hub.sh](seleniumbase/utilities/selenium_grid/start-grid-hub.sh)

</details>



This page documents how SeleniumBase connects to Selenium Grid — both a locally managed grid and remote cloud grids such as BrowserStack and Sauce Labs. It covers the `grid-hub` and `grid-node` CLI commands, the `--browser=remote` pytest option, and how to pass desired capabilities via `--cap_file` and `--cap-string`.

For general browser configuration options (headless, multi-browser local runs), see [4.2 Standard Selenium Mode](). For CI/CD deployment on GCP or Azure with Jenkins, see [10.4 Cloud and Jenkins Integration]().

---

## How Selenium Grid Fits Into SeleniumBase

SeleniumBase can route WebDriver sessions to any W3C-compliant Selenium Grid endpoint instead of launching a local browser process. The test code is identical in either case; only the invocation flags differ.

**Selenium Grid Integration — Architecture Overview**

```mermaid
flowchart TD
    PytestRunner["pytest"]
    Plugin["pytest_plugin.py\n(--browser=remote, --server, --port, --cap_file)"]
    BrowserLauncher["browser_launcher.py\n(get_driver / connect_to_grid)"]
    LocalHub["grid_hub.py\n(127.0.0.1:4444)"]
    Node1["grid_node.py\n(Chrome/Firefox)"]
    Node2["grid_node.py\n(Chrome/Firefox)"]
    BrowserStack["BrowserStack Hub\nhub.browserstack.com:80"]
    SauceLabs["Sauce Labs Hub\nondemand.us-east-1.saucelabs.com:443"]

    PytestRunner --> Plugin
    Plugin --> BrowserLauncher
    BrowserLauncher -->|"--server=127.0.0.1\n--port=4444"| LocalHub
    LocalHub --> Node1
    LocalHub --> Node2
    BrowserLauncher -->|"--server=USERNAME:KEY@hub.browserstack.com"| BrowserStack
    BrowserLauncher -->|"--server=USERNAME:KEY@ondemand..."| SauceLabs
```

Sources: [seleniumbase/utilities/selenium_grid/grid_hub.py:44-121](), [seleniumbase/utilities/selenium_grid/grid_node.py:47-135]()

---

## Local Selenium Grid

### Prerequisites

- Java must be installed on the host running the hub and nodes.
- The Selenium Server JAR file must be downloaded before the first run.

```bash
seleniumbase download server
```

This downloads the Selenium Server JAR (specifically version `3.141.59`) and renames it to `selenium-server-standalone.jar` within the `seleniumbase/utilities/selenium_grid/` directory via `download_selenium_server.py` [seleniumbase/utilities/selenium_grid/download_selenium_server.py:7-16]().

Sources: [seleniumbase/utilities/selenium_grid/download_selenium_server.py:7-49]()

---

### Grid Hub Commands

The hub is the central coordinator that receives test requests and delegates them to registered nodes. The `grid_hub.py` script handles the logic for starting the server process [seleniumbase/utilities/selenium_grid/grid_hub.py:44-121]().

```bash
sbase grid-hub {start|stop|restart} [OPTIONS]
```

| Option | Description |
|---|---|
| `-v` / `--verbose` | Increase verbosity of logging output |
| `--timeout=TIMEOUT` | Close idle browser session after `TIMEOUT` seconds (Default: 230) |

On Windows, the hub is launched via `java -jar ... -role hub -timeout {timeout} -browserTimeout 170 -port 4444` [seleniumbase/utilities/selenium_grid/grid_hub.py:104-108](). On Linux/Mac, it uses a shell script wrapper [seleniumbase/utilities/selenium_grid/grid-hub:45-94]().

The Grid Hub console is accessible at `http://127.0.0.1:4444/grid/console` once started [seleniumbase/utilities/selenium_grid/grid_hub.py:112-112]().

Sources: [seleniumbase/utilities/selenium_grid/grid_hub.py:21-121](), [seleniumbase/utilities/selenium_grid/grid-hub:1-94]()

---

### Grid Node Commands

A node registers itself with the hub and executes the test sessions assigned to it. The `grid_node.py` script ensures that `chromedriver` is on the system `PATH` before starting the node [seleniumbase/utilities/selenium_grid/grid_node.py:21-26]().

```bash
sbase grid-node {start|stop|restart} --hub=[HUB_IP] [OPTIONS]
```

| Option | Description |
|---|---|
| `-v` / `--verbose` | Increase verbosity of logging output |
| `--hub=HUB_IP` | IP address of the Grid Hub to connect to (default: `127.0.0.1`) |

By default, nodes are configured to support 5 instances each of Chrome and Firefox [seleniumbase/utilities/selenium_grid/grid_node.py:117-124]().

Sources: [seleniumbase/utilities/selenium_grid/grid_node.py:7-135]()

---

### Running Tests Against a Local Grid

After the hub and at least one node are running:

```bash
pytest test_demo_site.py --server=IP_ADDRESS --port=4444
```

When `--server` is provided without `--browser=remote`, SeleniumBase still routes the session to the grid. Specifying `--browser=firefox` selects the browser on the node.

Sources: [seleniumbase/utilities/selenium_grid/grid_node.py:47-135]()

---

## Remote Cloud Grids

SeleniumBase supports any Selenium-compatible remote grid. The two most commonly referenced integrations are BrowserStack and Sauce Labs.

### Connection String Format

```
--server=USERNAME:KEY@GRID_HOST --port=PORT [--protocol=PROTOCOL]
```

`--protocol` defaults to `http`. For port `443`, `https` is automatically assumed.

### BrowserStack

```bash
pytest test_demo_site.py \
  --browser=remote \
  --server=USERNAME:KEY@hub.browserstack.com \
  --port=80
```

### Sauce Labs

```bash
pytest test_demo_site.py \
  --browser=remote \
  --server=USERNAME:KEY@ondemand.us-east-1.saucelabs.com \
  --port=443 \
  --protocol=https
```

Sources: [examples/capabilities/sample_cap_file_BS.py:1-12](), [examples/capabilities/sample_cap_file_SL.py:1-8]()

---

## Desired Capabilities

When running against a remote grid, the target browser, OS, and session options are communicated to the grid through **Desired Capabilities**. SeleniumBase provides two mechanisms for supplying these: a capabilities file (`--cap_file`) and an inline JSON string (`--cap-string`).

### Capabilities File (`--cap_file`)

```bash
pytest test_demo_site.py \
  --browser=remote \
  --server=USERNAME:KEY@hub.browserstack.com \
  --port=80 \
  --cap_file=capabilities/sample_cap_file_BS.py
```

The file can be a `.py` file or a `.yml`/`.yaml` file.

**Python format — BrowserStack:**

```python
# examples/capabilities/sample_cap_file_BS.py
desired_cap = {
    "browser": "Chrome",
    "os": "Windows",
    "os_version": "11",
    "browser_version": "latest",
    "browserstack.console": "info",
    "browserstack.debug": "true",
    "browserstack.networkLogs": "true",
    "browserstack.local": "true",
}
```

**Python format — Sauce Labs:**

```python
# examples/capabilities/sample_cap_file_SL.py
capabilities = {
    "browserName": "chrome",
    "browserVersion": "latest",
    "platformName": "macOS 10.14",
    "sauce:options": {},
}
```

Sources: [examples/capabilities/sample_cap_file_BS.py:1-12](), [examples/capabilities/sample_cap_file_SL.py:1-8]()

---

### Capabilities Parser Implementation

Capabilities files are parsed using `capabilities_parser.py`, which supports Python AST analysis, manual regex parsing for dictionaries, JSON, and YAML files [seleniumbase/core/capabilities_parser.py:7-216]().

```mermaid
flowchart TD
    GetCaps["get_desired_capabilities(cap_file)\ncapabilities_parser.py"] --> CheckExt{Extension?}
    CheckExt -->|".py"| ParsePy["_parse_py_file()\n_analyze_ast() / _analyze_manual()"]
    CheckExt -->|".json"| ParseJson["_parse_json_file()\njson.loads()"]
    CheckExt -->|".yml/.yaml"| ParseYaml["_parse_yaml_file()\nyaml.safe_load()"]
    ParsePy --> ReturnCaps["Return Capabilities Dict"]
    ParseJson --> ReturnCaps
    ParseYaml --> ReturnCaps
```

Sources: [seleniumbase/core/capabilities_parser.py:1-216]()

---

### Inline Capabilities String (`--cap-string`)

```bash
pytest test_swag_labs.py \
  --cap-string='{"browserName":"chrome","name":"test1"}' \
  --server="127.0.0.1" \
  --browser=remote
```

Rules for `--cap-string`:
- Enclose the entire string in single quotes.
- Enclose all keys in double quotes (valid JSON format).
- Setting `"name": "*"` causes the name to be set automatically to the full test identifier.

Sources: [seleniumbase/core/capabilities_parser.py:1-216]()

---

## CLI Option Reference & Execution Flow

**Diagram: Sequence for Starting and Using a Local Grid**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "sbase CLI"
    participant Hub as "grid_hub.py\n(Selenium Server JAR)"
    participant Node as "grid_node.py\n(Selenium Server JAR)"
    participant Pytest as "pytest runner"
    participant BL as "browser_launcher.py"

    Dev->>CLI: seleniumbase download server
    CLI->>CLI: download_selenium_server.main()
    CLI-->>Dev: JAR downloaded

    Dev->>CLI: sbase grid-hub start
    CLI->>Hub: java -jar selenium-server.jar -role hub
    Hub-->>Dev: listening on :4444

    Dev->>CLI: sbase grid-node start
    CLI->>Node: java -jar selenium-server.jar -role node --hub=127.0.0.1
    Node->>Hub: register node

    Dev->>Pytest: pytest test_demo_site.py --server=127.0.0.1 --port=4444
    Pytest->>BL: get_driver(remote=True, server=..., port=...)
    BL->>Hub: POST /wd/hub/session (RemoteWebDriver)
    Hub->>Node: delegate session
    Node-->>BL: session id
    BL-->>Pytest: driver object
```

Sources: [seleniumbase/utilities/selenium_grid/download_selenium_server.py:40-53](), [seleniumbase/utilities/selenium_grid/grid_hub.py:44-121](), [seleniumbase/utilities/selenium_grid/grid_node.py:47-135]()

---

## Full Command Summary

| Command | Description |
|---|---|
| `seleniumbase download server` | Download the Selenium Server JAR file [seleniumbase/utilities/selenium_grid/download_selenium_server.py:19-33]() |
| `sbase grid-hub start` | Start the Grid Hub on `127.0.0.1:4444` [seleniumbase/utilities/selenium_grid/grid_hub.py:44-121]() |
| `sbase grid-hub stop` | Stop the Grid Hub [seleniumbase/utilities/selenium_grid/grid_hub.py:44-121]() |
| `sbase grid-hub restart` | Restart the Grid Hub [seleniumbase/utilities/selenium_grid/grid_hub.py:44-121]() |
| `sbase grid-node start --hub=IP` | Start a Grid Node connected to the given hub [seleniumbase/utilities/selenium_grid/grid_node.py:47-135]() |
| `sbase grid-node stop` | Stop the Grid Node [seleniumbase/utilities/selenium_grid/grid_node.py:47-135]() |
| `sbase grid-node restart --hub=IP` | Restart the Grid Node [seleniumbase/utilities/selenium_grid/grid_node.py:47-135]() |

Sources: [seleniumbase/utilities/selenium_grid/grid_hub.py:44-121](), [seleniumbase/utilities/selenium_grid/grid_node.py:47-135](), [seleniumbase/utilities/selenium_grid/download_selenium_server.py:19-33]()

---

# Page: Recorder Mode and Test Generation

# Recorder Mode and Test Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [help_docs/webdriver_installation.md](help_docs/webdriver_installation.md)
- [sbase/steps.py](sbase/steps.py)
- [seleniumbase/behave/behave_helper.py](seleniumbase/behave/behave_helper.py)
- [seleniumbase/console_scripts/ReadMe.md](seleniumbase/console_scripts/ReadMe.md)
- [seleniumbase/console_scripts/run.py](seleniumbase/console_scripts/run.py)
- [seleniumbase/console_scripts/sb_install.py](seleniumbase/console_scripts/sb_install.py)
- [seleniumbase/console_scripts/sb_mkchart.py](seleniumbase/console_scripts/sb_mkchart.py)
- [seleniumbase/console_scripts/sb_mkdir.py](seleniumbase/console_scripts/sb_mkdir.py)
- [seleniumbase/console_scripts/sb_mkfile.py](seleniumbase/console_scripts/sb_mkfile.py)
- [seleniumbase/console_scripts/sb_mkpres.py](seleniumbase/console_scripts/sb_mkpres.py)
- [seleniumbase/console_scripts/sb_mkrec.py](seleniumbase/console_scripts/sb_mkrec.py)
- [seleniumbase/console_scripts/sb_recorder.py](seleniumbase/console_scripts/sb_recorder.py)
- [seleniumbase/core/recorder_helper.py](seleniumbase/core/recorder_helper.py)
- [seleniumbase/extensions/recorder.zip](seleniumbase/extensions/recorder.zip)
- [seleniumbase/js_code/active_css_js.py](seleniumbase/js_code/active_css_js.py)
- [seleniumbase/js_code/recorder_js.py](seleniumbase/js_code/recorder_js.py)

</details>



## Purpose and Scope

The SeleniumBase Recorder system captures browser interactions and generates executable test code in multiple formats. This page details the recorder architecture, browser extension integration, JavaScript injection via [seleniumbase/js_code/recorder_js.py](), selector generation logic in `getBestSelector()`, test code generation via [seleniumbase/core/recorder_helper.py](), BDD Gherkin generation via [seleniumbase/behave/behave_helper.py](), step definitions in [sbase/steps.py](), and workflow commands in [seleniumbase/console_scripts/sb_mkrec.py]() and [seleniumbase/console_scripts/sb_recorder.py]().

Sources: [seleniumbase/js_code/recorder_js.py:1-800](), [seleniumbase/core/recorder_helper.py:1-586](), [seleniumbase/behave/behave_helper.py:1-551](), [sbase/steps.py:1-1216](), [seleniumbase/console_scripts/sb_mkrec.py:1-346](), [seleniumbase/console_scripts/sb_recorder.py:1-542]()

## Recording Architecture

The recorder injects JavaScript from [seleniumbase/js_code/recorder_js.py:5-800]() into the browser page. This code attaches event listeners to capture user interactions and stores them in `sessionStorage` as JSON arrays.

### JavaScript Injection and Event Capture

```mermaid
flowchart TD
    A["browser_launcher.py<br/>get_driver()"] -->|"Add extension via<br/>--extension-dir"| B["recorder.zip<br/>contentScript.js"]
    B -->|"Injects"| C["recorder_js.py<br/>JavaScript code"]
    C -->|"Calls"| D["reset_recorder_state()"]
    D -->|"Initializes"| E["document.recorded_actions[]"]
    E -->|"Stores to"| F["sessionStorage['recorded_actions']"]
    
    C -->|"Attaches listeners"| G["mouseover event"]
    C -->|"Attaches listeners"| H["mouseout event"]
    C -->|"Attaches listeners"| I["click event"]
    C -->|"Attaches listeners"| J["dblclick event"]
    C -->|"Attaches listeners"| K["submit event"]
    C -->|"Attaches listeners"| L["dragstart event"]
    
    G --> M["getBestSelector()<br/>Updates document.title"]
    I --> N["getBestSelector()<br/>Captures action"]
    N --> E
```

The `reset_recorder_state()` function at [seleniumbase/js_code/recorder_js.py:319-339]() initializes recording state:
*   Creates empty `document.recorded_actions` array.
*   Sets `sessionStorage['recorder_activated'] = 'yes'`.
*   Sets `sessionStorage['recorder_mode'] = '1'` (standard recording).
*   Sets `sessionStorage['pause_recorder'] = 'no'`.

Sources: [seleniumbase/js_code/recorder_js.py:319-339](), [seleniumbase/js_code/recorder_js.py:350-433]()

## Selector Generation

The `getBestSelector(el)` function at [seleniumbase/js_code/recorder_js.py:122-266]() generates robust CSS selectors using a priority hierarchy.

### Selector Generation Algorithm

```mermaid
flowchart TD
    A["getBestSelector(el)"] -->|"First checks"| B["cssPathById(el)"]
    B -->|"If not generic"| C["Return ID selector"]
    B -->|"If generic/has children"| D["Continue evaluation"]
    
    D --> E["Check non_id_attributes[]<br/>priority order"]
    E --> F["data-qa, data-test,<br/>data-testid, etc."]
    F -->|"For each attr"| G["cssPathByAttribute(el, attr)"]
    G -->|"If unique"| H["Return attr selector"]
    
    D --> I["Check class"]
    I -->|"If unique class"| J["cssPathByClass(el)"]
    J --> H
    
    D --> K["Check basic tags"]
    K -->|"h1, h2, h3, input,<br/>textarea, canvas"| L["Return tag name<br/>if document.querySelectorAll<br/>returns 1 element"]
    
    D --> M["Check text content"]
    M -->|"For a, button, label,<br/>span, etc."| N["Return tag:contains('text')"]
    
    D -->|"Last resort"| O["Build hierarchical selector<br/>with :nth-of-type()"]
```

### Attribute Priority List

The recorder checks attributes in this order [seleniumbase/js_code/recorder_js.py:130-169]():

| Priority | Attribute | Typical Use Case |
| :--- | :--- | :--- |
| 1 | `name` | Form inputs |
| 2 | `data-qa` | Test automation |
| 3 | `data-tid`, `data-test`, `data-testid` | Test identifiers |
| 4 | `data-se`, `data-cy` | Selenium/Cypress selectors |
| 5 | `aria-label` | Accessibility labels |
| 6 | `alt`, `title` | Image/link descriptions |
| 7 | `href`, `ng-href` | Link targets |
| 8 | `placeholder`, `value` | Input field hints |

The `isGen(str)` function at [seleniumbase/js_code/recorder_js.py:105-107]() checks if an ID contains patterns like `_1`, `-2`, `3a` that suggest auto-generated identifiers, making them unreliable.

Sources: [seleniumbase/js_code/recorder_js.py:122-266](), [seleniumbase/js_code/recorder_js.py:6-61](), [seleniumbase/js_code/recorder_js.py:62-88]()

## Recording Modes

The recorder operates in three modes controlled by `sessionStorage['recorder_mode']`.

| Mode Value | Trigger Key | Border Color | set_border() Call | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `'1'` | Default | Red | `set_border('5px solid red')` | Standard action recording |
| `'2'` | Shift+6 (`^`) | Purple/Pink | `set_border('5px solid magenta')` | Element assertion mode |
| `'3'` | Shift+7 (`&`) | Teal | `set_border('5px solid teal')` | Text assertion mode |

Implemented at [seleniumbase/js_code/recorder_js.py:715-747]():

```javascript
document.body.addEventListener('keydown', function (event) {
    if (event.key === '^') {
        sessionStorage.setItem('recorder_mode', '2');
        set_border('magenta');
    }
    else if (event.key === '&') {
        sessionStorage.setItem('recorder_mode', '3');
        set_border('teal');
    }
    // Other keys reset to mode '1'
});
```

### Pause/Resume Controls

*   **Pause**: Press `Escape` → sets `sessionStorage['pause_recorder'] = 'yes'` [seleniumbase/js_code/recorder_js.py:756-760]().
*   **Resume**: Press `` ` `` (backtick) → sets `sessionStorage['pause_recorder'] = 'no'` [seleniumbase/js_code/recorder_js.py:748-755]().

In modes 2 and 3, click events are prevented with `event.preventDefault()` at [seleniumbase/js_code/recorder_js.py:302-308]() to allow assertion collection without triggering navigation.

Sources: [seleniumbase/js_code/recorder_js.py:715-785](), [seleniumbase/js_code/recorder_js.py:302-308]()

## Recording Events

The recorder captures browser events and stores them as action arrays: `[action_type, selector, data, timestamp]`.

### Event Capture Mapping

| DOM Event | Listener Location | Action Type | Array Format | Generated Code Example |
| :--- | :--- | :--- | :--- | :--- |
| `mouseover` | [seleniumbase/js_code/recorder_js.py:350-358]() | Display only | N/A | Updates `document.title` with selector |
| `click` | [seleniumbase/js_code/recorder_js.py:394-396]() | `'click'` | `['click', selector, '', timestamp]` | `self.click(selector)` |
| `dblclick` | [seleniumbase/js_code/recorder_js.py:397-402]() | `'dbclk'` | `['dbclk', '', '', timestamp]` | `self.double_click(selector)` |
| `submit` | [seleniumbase/js_code/recorder_js.py:403-418]() | Modifies input | Appends `\n` to last input | `self.type(selector, text + '\n')` |
| `change` on `<select>` | [seleniumbase/js_code/recorder_js.py:542-559]() | `'s_opt'` | `['s_opt', selector, value, timestamp]` | `self.select_option_by_value(selector, value)` |
| `change` on `checkbox` | [seleniumbase/js_code/recorder_js.py:560-589]() | `'c_box'` | `['c_box', selector, checked_state, timestamp]` | `self.check_if_unchecked(selector)` |
| `dragstart` | [seleniumbase/js_code/recorder_js.py:435-460]() | `'ddrop'` | `['ddrop', [drag_sel, drop_sel], '', timestamp]` | `self.drag_and_drop(drag_sel, drop_sel)` |
| `input` | [seleniumbase/js_code/recorder_js.py:461-541]() | `'input'` | `['input', selector, text, timestamp]` | `self.type(selector, text)` |
| `blur` on iframe | [seleniumbase/js_code/recorder_js.py:364-393]() | `'sw_fr'` | `['sw_fr', selector, origin, timestamp]` | `self.switch_to_frame(selector)` |

### Special Actions

**Assertion Recording** (Modes 2 & 3):
*   `'a_elm'` at [seleniumbase/js_code/recorder_js.py:636-651]() - Assert element exists.
*   `'a_txt'` at [seleniumbase/js_code/recorder_js.py:652-669]() - Assert text content.
*   Generated as `self.assert_element(selector)` or `self.assert_text(text, selector)`.

**Canvas Clicks** at [seleniumbase/js_code/recorder_js.py:617-635]():
*   Records click coordinates relative to canvas element.
*   Format: `['canva', [selector, x, y], '', timestamp]`.
*   Generates: `self.click_with_offset(selector, x, y)`.

**Form Submissions**:
When a form is submitted [seleniumbase/js_code/recorder_js.py:403-418](), the recorder modifies the last `'input'` action to append `\n`, triggering form submission in the generated code.

### Data Persistence

The `saveRecordedActions()` function at [seleniumbase/js_code/recorder_js.py:272-275]() converts `document.recorded_actions` to JSON and stores it in `sessionStorage['recorded_actions']`. This allows actions to persist across navigation within the same origin.

Sources: [seleniumbase/js_code/recorder_js.py:350-682](), [seleniumbase/js_code/recorder_js.py:272-275]()

## Code Generation Architecture

Recorded actions are extracted from `sessionStorage` and converted to executable code by two main generators.

### Code Generation Pipeline

```mermaid
flowchart TD
    A["Browser Tab<br/>sessionStorage['recorded_actions']"] -->|"Read by BaseCase"| B["self.save_recorded_actions()"]
    B --> C["JSON action arrays"]
    
    C -->|"Process with"| D["generate_sbase_code()"]
    C -->|"Process with"| E["generate_gherkin()"]
    
    D -->|"Outputs"| F["Python code<br/>using BaseCase API"]
    E -->|"Outputs"| G["Gherkin steps<br/>for Behave"]
    
    F --> H["Write to<br/>recordings/TEST_rec.py"]
    G --> I["Write to<br/>recordings/TEST_rec.feature"]
    
    H -->|"Execute with"| J["pytest TEST_rec.py"]
    I -->|"Execute with"| K["behave TEST_rec.feature"]
    
    subgraph "Code Generators"
        D["generate_sbase_code()"]
        E["generate_gherkin()"]
    end
    
    subgraph "recorder_helper.py"
        D
    end
    
    subgraph "behave_helper.py"
        E
    end
```

The BaseCase method `save_recorded_actions()` retrieves actions from all open browser tabs by executing JavaScript to read `sessionStorage['recorded_actions']` in each tab context.

Sources: [seleniumbase/core/recorder_helper.py:1-586](), [seleniumbase/behave/behave_helper.py:1-551]()

## Python Code Generation

The `generate_sbase_code(srt_actions)` function in [seleniumbase/core/recorder_helper.py]() maps action types to BaseCase method calls.

### Action Type to Method Mapping

| Action Type | Code Location | Generated Method | Example Output |
| :--- | :--- | :--- | :--- |
| `'begin'`, `'_url_'` | [seleniumbase/core/recorder_helper.py:7-22]() | `self.open(url)` | `self.open("https://example.com")` |
| `'f_url'` | [seleniumbase/core/recorder_helper.py:23-39]() | `self.open_if_not_url(url)` | `self.open_if_not_url("https://example.com")` |
| `'click'` | [seleniumbase/core/recorder_helper.py:40-45]() | `self.click(selector)` | `self.click("button#submit")` |
| `'dbclk'` | [seleniumbase/core/recorder_helper.py:46-51]() | `self.double_click(selector)` | `self.double_click("div.item")` |
| `'js_cl'` | [seleniumbase/core/recorder_helper.py:52-57]() | `self.js_click(selector)` | `self.js_click("a.link")` |
| `'jq_cl'` | [seleniumbase/core/recorder_helper.py:64-69]() | `self.jquery_click(selector)` | `self.jquery_click("span.icon")` |
| `'r_clk'` | [seleniumbase/core/recorder_helper.py:76-81]() | `self.context_click(selector)` | `self.context_click("td.cell")` |
| `'canva'` | [seleniumbase/core/recorder_helper.py:82-94]() | `self.click_with_offset(sel, x, y)` | `self.click_with_offset("canvas", 150, 200)` |
| `'input'` | [seleniumbase/core/recorder_helper.py:95-124]() | `self.type(selector, text)` | `self.type("input#name", "John")` |
| `'hover'` | [seleniumbase/core/recorder_helper.py:125-130]() | `self.hover(selector)` | `self.hover("div.menu")` |
| `'s_opt'` | [seleniumbase/core/recorder_helper.py:147-159]() | `self.select_option_by_value(sel, val)` | `self.select_option_by_value("select", "option1")` |
| `'c_box'` | [seleniumbase/core/recorder_helper.py:160-165]() | `self.check_if_unchecked(selector)` | `self.check_if_unchecked("input[type='checkbox']")` |
| `'ddrop'` | [seleniumbase/core/recorder_helper.py:187-196]() | `self.drag_and_drop(drag, drop)` | `self.drag_and_drop("#item1", "#bin")` |
| `'a_elm'` | [seleniumbase/core/recorder_helper.py:197-202]() | `self.assert_element(selector)` | `self.assert_element("div.result")` |
| `'a_txt'` | [seleniumbase/core/recorder_helper.py:203-215]() | `self.assert_text(text, selector)` | `self.assert_text("Success", "h1")` |

### Quote Escaping

The generator handles quote characters by checking which quote type to use [seleniumbase/core/recorder_helper.py:109-123]():
*   If selector contains `"` but not `'`: Use single quotes for selector.
*   If text contains `"` but not `'`: Use single quotes for text.
*   If both contain `"`: Use single quotes for both.
*   Otherwise: Use double quotes.

Text containing newlines is escaped: `text.replace("\n", "\\n")` at [seleniumbase/core/recorder_helper.py:108]().

Sources: [seleniumbase/core/recorder_helper.py:1-586]()

## Gherkin Code Generation

The `generate_gherkin(srt_actions)` function in [seleniumbase/behave/behave_helper.py]() converts actions to natural-language Gherkin steps.

### Action to Gherkin Step Mapping

| Action Type | Code Location | Generated Gherkin Step | Step Definition |
| :--- | :--- | :--- | :--- |
| `'begin'`, `'_url_'` | [seleniumbase/behave/behave_helper.py:7-20]() | `Open "https://example.com"` | `@step('Open "{url}"')` at [sbase/steps.py:10-24]() |
| `'click'` | [seleniumbase/behave/behave_helper.py:37-41]() | `Click "button#submit"` | `@step('Click "{selector}"')` at [sbase/steps.py:27-37]() |
| `'input'` | [seleniumbase/behave/behave_helper.py:84-93]() | `Type "text" into "input#field"` | `@step('Type "{text}" into "{selector}"')` at [sbase/steps.py:40-79]() |
| `'a_elm'` | [seleniumbase/behave/behave_helper.py:208-212]() | `Assert element "div.result"` | `@step('Assert element "{selector}"')` at [sbase/steps.py:120-128]() |
| `'a_txt'` | [seleniumbase/behave/behave_helper.py:213-224]() | `Assert text "Success" in "h1"` | `@step('Assert text "{text}" in "{selector}"')` at [sbase/steps.py:131-142]() |

### Step Definition Implementation

Step definitions in [sbase/steps.py:1-1216]() use the `@step` decorator to map Gherkin phrases to SeleniumBase methods. Multiple phrase variations are supported:

```python
@step("Click '{selector}'")
@step('Click "{selector}"')
@step("User clicks '{selector}'")
@step('User clicks "{selector}"')
def click_element(context, selector):
    sb = context.sb
    sb.click(selector)
```

The `normalize_text()` function at [sbase/steps.py:4-7]() unescapes special characters like `\n`, `\t`, and quotes before passing text to SeleniumBase methods.

Sources: [seleniumbase/behave/behave_helper.py:1-551](), [sbase/steps.py:1-1216](), [sbase/steps.py:4-7]()

## Browser Extension and CLI Workflow

The SeleniumBase Recorder browser extension packaged at [seleniumbase/extensions/recorder.zip]() is a Chrome/Edge extension that injects recorder JavaScript into web pages.

### CLI Integration

The extension is loaded via command-line argument:
```bash
pytest test.py --recorder
```
Or via CLI commands:
```bash
sbase mkrec new_test.py --url=wikipedia.org
```
The `--rec-behave` flag additionally sets a flag to generate Gherkin output instead of Python [seleniumbase/console_scripts/sb_mkrec.py:165-166]().

### Recorder CLI Commands

| Command | Arguments | Function | Output |
| :--- | :--- | :--- | :--- |
| `sbase mkrec` | `FILE.py [--url=URL]` | Creates test file, runs with recorder, generates code [seleniumbase/console_scripts/sb_mkrec.py:1-31]() | `FILE.py` |
| `sbase recorder` | `[OPTIONS]` | Launches the Recorder Desktop App GUI [seleniumbase/console_scripts/sb_recorder.py:1-17]() | Python test file |
| `sbase codegen` | `FILE.py` | Alias for `sbase mkrec` [seleniumbase/console_scripts/sb_mkrec.py:1-12]() | Same as mkrec |
| `sbase record` | `[FILE.py]` | If args: `mkrec`. Else: Desktop App [seleniumbase/console_scripts/run.py:81]() | Varies |

Sources: [seleniumbase/console_scripts/sb_mkrec.py:1-166](), [seleniumbase/console_scripts/sb_recorder.py:1-17](), [seleniumbase/console_scripts/run.py:79-81](), [seleniumbase/extensions/recorder.zip]()

## Behave BDD Integration

Generated Gherkin steps execute through the Behave framework using step definitions from [sbase/steps.py:1-1216]().

### Behave Execution Flow

```mermaid
flowchart TD
    A["recordings/test_rec.feature<br/>Gherkin feature file"] -->|"behave command"| B["Behave Runner"]
    B -->|"Matches steps"| E["@step decorators<br/>in steps.py"]
    E -->|"Calls"| F["context.sb methods"]
    
    subgraph "Step Definition Examples"
        G["@step('Open \"{url}\"')<br/>→ sb.open(url)"]
        H["@step('Click \"{selector}\"')<br/>→ sb.click(selector)"]
        I["@step('Type \"{text}\" into \"{selector}\"')<br/>→ sb.type(selector, text)"]
        J["@step('Assert element \"{selector}\"')<br/>→ sb.assert_element(selector)"]
    end
    
    E --> G
    E --> H
    E --> I
    E --> J
```

Sources: [sbase/steps.py:1-1216](), [seleniumbase/behave/behave_helper.py:1-551]()

---

# Page: Website Tours and Presentations

# Website Tours and Presentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chart_maker/ReadMe.md](examples/chart_maker/ReadMe.md)
- [examples/presenter/ReadMe.md](examples/presenter/ReadMe.md)
- [examples/presenter/edge_presentation.py](examples/presenter/edge_presentation.py)
- [examples/presenter/fundamentals.py](examples/presenter/fundamentals.py)
- [examples/presenter/my_presentation.py](examples/presenter/my_presentation.py)
- [examples/raw_mobile.py](examples/raw_mobile.py)
- [examples/tour_examples/ReadMe.md](examples/tour_examples/ReadMe.md)
- [examples/tour_examples/bootstrap_google_tour.py](examples/tour_examples/bootstrap_google_tour.py)
- [examples/tour_examples/bootstrap_xkcd_tour.py](examples/tour_examples/bootstrap_xkcd_tour.py)
- [examples/tour_examples/driverjs_maps_tour.py](examples/tour_examples/driverjs_maps_tour.py)
- [examples/tour_examples/google_tour.py](examples/tour_examples/google_tour.py)
- [examples/tour_examples/hopscotch_google_tour.py](examples/tour_examples/hopscotch_google_tour.py)
- [examples/tour_examples/introjs_google_tour.py](examples/tour_examples/introjs_google_tour.py)
- [examples/tour_examples/maps_introjs_tour.py](examples/tour_examples/maps_introjs_tour.py)
- [examples/tour_examples/shepherd_google_tour.py](examples/tour_examples/shepherd_google_tour.py)
- [examples/tour_examples/xkcd_tour.py](examples/tour_examples/xkcd_tour.py)
- [examples/visual_testing/ReadMe.md](examples/visual_testing/ReadMe.md)
- [seleniumbase/config/proxy_list.py](seleniumbase/config/proxy_list.py)

</details>



## Purpose and Scope

This document covers two related SeleniumBase advanced features:

- **Website Tours**: Interactive, guided walkthroughs on web pages. Tours are step-by-step visual guides that highlight page elements and display instructional messages. SeleniumBase supports **five different tour libraries**—**Shepherd**, **Bootstrap Tour**, **IntroJS**, **Hopscotch**, and **DriverJS**—and provides a unified Python API for creating, customizing, and exporting tours [examples/tour_examples/ReadMe.md:1-8].
- **Presenter**: A slide-based HTML presentation generator backed by **Reveal.js**. Slides can contain HTML, images, code blocks with syntax highlighting, and embedded iFrames. Presentations are saved as standalone HTML files inside `saved_presentations/` [examples/presenter/ReadMe.md:5-15, 102].

Both features use the JavaScript injection layer (`js_utils.py`) to dynamically load external JS and CSS resources into the browser runtime via `execute_script()`.

Sources: [examples/tour_examples/ReadMe.md:1-8](), [examples/presenter/ReadMe.md:5-15]()

---

## Tour System Architecture

The tour system bridges natural language test execution with underlying JavaScript libraries (`tour_helper.py`, `style_sheet.py`, and `js_utils.py`). The system dynamically loads external assets and manages element tethering and overlays.

```mermaid
graph TB
    subgraph "Python Test Layer"
        BaseCase["BaseCase"]
        CreateTour["create_tour()"]
        AddStep["add_tour_step()"]
        PlayTour["play_tour()"]
    end
    
    subgraph "Tour Helper Layer"
        TourHelper["seleniumbase/core/tour_helper.py"]
        StyleSheet["seleniumbase/core/style_sheet.py"]
    end
    
    subgraph "JavaScript Injection Layer"
        JSUtils["seleniumbase/fixtures/js_utils.py"]
    end
    
    subgraph "Supported Tour Libraries"
        Bootstrap["Bootstrap Tour"]
        DriverJS["DriverJS"]
        Hopscotch["Hopscotch"]
        IntroJS["IntroJS"]
        Shepherd["Shepherd"]
    end
    
    subgraph "Browser Runtime"
        DOM["Web Page DOM"]
        Overlay["Tour Overlay & Backdrops"]
    end
    
    BaseCase --> CreateTour
    BaseCase --> AddStep
    BaseCase --> PlayTour
    CreateTour --> TourHelper
    AddStep --> TourHelper
    PlayTour --> TourHelper
    TourHelper --> StyleSheet
    TourHelper --> JSUtils
    JSUtils --> Bootstrap
    JSUtils --> DriverJS
    JSUtils --> Hopscotch
    JSUtils --> IntroJS
    JSUtils --> Shepherd
    Bootstrap --> DOM
    DriverJS --> DOM
    Hopscotch --> DOM
    IntroJS --> DOM
    Shepherd --> DOM
    DOM --> Overlay
```

Sources: [seleniumbase/core/tour_helper.py:1-252](), [seleniumbase/core/style_sheet.py:118-267]()

---

## Supported Tour Libraries and Activation

SeleniumBase provides unified access to five popular JavaScript tour libraries. The system automatically handles library loading, styling, and compatibility.

| Library | Activation Method | Theme Options / Constants |
|---------|------------------|---------------------------|
| **Shepherd** | `self.create_shepherd_tour()` or `self.create_tour(theme="shepherd")` | `dark`, `light`, `arrows`, `default`, `square`, `square-dark` [examples/tour_examples/ReadMe.md:36-44] |
| **Bootstrap Tour** | `self.create_bootstrap_tour()` or `self.create_tour(theme="bootstrap")` | `bootstrap` [examples/tour_examples/ReadMe.md:46-52] |
| **IntroJS** | `self.create_introjs_tour()` or `self.create_tour(theme="introjs")` | `introjs` [examples/tour_examples/ReadMe.md:54-60] |
| **DriverJS** | `self.create_driverjs_tour()` or `self.create_tour(theme="driverjs")` | `driverjs` [examples/tour_examples/ReadMe.md:62-68] |
| **Hopscotch** | `self.create_hopscotch_tour()` or `self.create_tour(theme="hopscotch")` | `hopscotch` [examples/tour_examples/ReadMe.md:70-76] |

### Library Activation Sequence

```mermaid
sequenceDiagram
    participant Test as BaseCase Test
    participant Helper as tour_helper.py
    participant JSUtils as js_utils.py
    participant Browser as Browser Runtime

    Test->>Helper: create_tour(theme="introjs")
    Helper->>Helper: activate_introjs(driver)
    Helper->>JSUtils: add_css_style(backdrop_style)
    Helper->>JSUtils: activate_jquery()
    
    loop Retry up to 4 times
        Helper->>JSUtils: add_css_link(intro_css)
        Helper->>JSUtils: add_js_link(intro_js)
        JSUtils->>Browser: execute_script(Inject CSS & JS)
        
        loop Verification
            Helper->>Browser: execute_script(Verification Script)
            alt Library loaded successfully
                Browser-->>Helper: Ready
            else Not ready
                Browser-->>Helper: Exception
                Helper->>Helper: sleep(0.15)
            end
        end
    end
    
    Helper-->>Test: Tour Initialized
```

Sources: [seleniumbase/core/tour_helper.py:17-252](), [seleniumbase/fixtures/js_utils.py:1-100]()

---

## Tour Creation API

The tour API exposes several core methods directly on the `BaseCase` class:

- **`create_tour(name=None, theme=None)`**: Initializes a new tour with the given theme and registers it within the tour manager dictionary [examples/tour_examples/ReadMe.md:38-81]().
- **`add_tour_step(message, css_selector=None, title=None, alignment=None, theme=None)`**: Adds a step to the active tour. If no selector is provided, the step tethers to the top of the screen [examples/tour_examples/ReadMe.md:82-85]().
- **`play_tour(interval=0)`**: Executes the tour steps. An optional `interval` (in seconds) enables automatic stepping [examples/tour_examples/ReadMe.md:89-94]().
- **`export_tour(name=None, filename="my_tour.js")`**: Exports the configured tour as a standalone JavaScript file [examples/tour_examples/google_tour.py:102]().

Sources: [examples/tour_examples/ReadMe.md:34-98](), [examples/tour_examples/google_tour.py:1-103]()

---

## Presenter System

SeleniumBase Presenter allows Python test authors and scriptwriters to generate Reveal.js HTML presentations programmatically [examples/presenter/ReadMe.md:5].

### Core Presenter Methods

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `create_presentation()` | Initializes a Reveal.js presentation instance | `name`, `theme`, `transition`, `show_notes` [examples/presenter/ReadMe.md:42-59] |
| `add_slide()` | Appends a slide containing various media types | `content`, `image`, `code`, `iframe`, `content2`, `notes`, `transition`, `name` [examples/presenter/ReadMe.md:63-81] |
| `begin_presentation()` | Compiles and opens the presentation in the browser | `filename`, `show_notes`, `interval`, `name` [examples/presenter/ReadMe.md:87-99] |

### Presenter Data Flow and Generation

```mermaid
graph LR
    subgraph "Python Script"
        CP[create_presentation] --> AS[add_slide]
        AS --> BP[begin_presentation]
    end
    
    subgraph "Filesystem"
        BP --> SF["saved_presentations/ folder"]
    end
    
    subgraph "Browser Runtime"
        SF --> Browser["Reveal.js Engine"]
    end
```

Sources: [examples/presenter/ReadMe.md:39-105]()

---

## ChartMaker Integration

The `ChartMaker` module enables the generation of HighCharts visual graphs that can be embedded directly into Presenter slides [examples/chart_maker/ReadMe.md:143-149].

- **Supported Charts**: Pie, Bar, Column, Line, and Area charts [examples/chart_maker/ReadMe.md:42-55].
- **Workflow**: Initialize a presentation via `create_presentation()`, build a chart using methods like `create_pie_chart()`, add data points with `add_data_point()`, extract the HTML string via `extract_chart()`, and pass it into `add_slide()` [examples/chart_maker/ReadMe.md:24-32].

Sources: [examples/chart_maker/ReadMe.md:1-162]()

---

## Styling and Backdrops

Styling functions defined in `style_sheet.py` configure backdrop opacity, pointer events, and font rendering for each tour library and presentation theme [seleniumbase/core/style_sheet.py:118-267].

| Feature / Library | Style Function | Key CSS Responsibilities |
|-------------------|----------------|--------------------------|
| **Bootstrap Tour** | `get_bt_backdrop_style()` | Box-shadow overlays and pointer event pass-through [seleniumbase/core/style_sheet.py:118-132] |
| **DriverJS** | `get_dt_backdrop_style()` | Z-index stack correction and popover positioning [seleniumbase/core/style_sheet.py:135-151] |
| **Hopscotch** | `get_hops_backdrop_style()` | Bubble container font sizing and padding [seleniumbase/core/style_sheet.py:187-197] |
| **IntroJS** | `get_introjs_style()` | Tooltip background, button colorization, and highlight box styling [seleniumbase/core/style_sheet.py:200-232] |

Sources: [seleniumbase/core/style_sheet.py:118-267]()

---

# Page: Visual Testing and Baseline Comparison

# Visual Testing and Baseline Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/handle_alert_test.py](examples/handle_alert_test.py)
- [examples/visual_testing/layout_test.py](examples/visual_testing/layout_test.py)
- [examples/visual_testing/python_home_test.py](examples/visual_testing/python_home_test.py)
- [examples/visual_testing/test_layout_fail.py](examples/visual_testing/test_layout_fail.py)
- [examples/visual_testing/xkcd_visual_test.py](examples/visual_testing/xkcd_visual_test.py)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



## Purpose and Scope

This document covers SeleniumBase's visual testing and baseline comparison system, which enables automated visual regression testing by capturing screenshot baselines and comparing subsequent test runs against those baselines. When visual differences exceed acceptable thresholds, tests fail with detailed reports showing side-by-side comparisons of expected versus actual screenshots.

Visual testing in SeleniumBase is primarily accessed via the `check_window()` method, which supports multiple comparison levels (0 through 3) and baseline management.

Sources: [examples/visual_testing/layout_test.py:1-24](), [seleniumbase/common/exceptions.py:61-62]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Test Execution Layer"
        BC["BaseCase"]
        CW["check_window()"]
        BC --> CW
    end
    
    subgraph "Visual Helper Module"
        VH["visual_helper.py"]
        GET_FOLDER["get_visual_baseline_folder()"]
        SETUP["visual_baseline_folder_setup()"]
        HTML_GEN["get_sbs_html()"]
        VH --- GET_FOLDER
        VH --- SETUP
        VH --- HTML_GEN
    end
    
    subgraph "Storage Layer"
        BASELINE_DIR["visual_baseline/<br/>Baseline Screenshots"]
        DIFF_DIR["Diff Screenshots<br/>*_diff.png"]
        REPORT_HTML["side_by_side.html<br/>Comparison Report"]
    end
    
    subgraph "Constants and Configuration"
        VB_CONST["VisualBaseline.STORAGE_FOLDER<br/>'visual_baseline'"]
        SBS_CONST["SideBySide.HTML_FILE<br/>'side_by_side.html'"]
    end
    
    subgraph "Exception Handling"
        VIS_EXC["VisualException<br/>Visual Diff Failure"]
    end
    
    CW --> VH
    VH --> BASELINE_DIR
    VH --> DIFF_DIR
    VH --> REPORT_HTML
    
    VB_CONST --> BASELINE_DIR
    SBS_CONST --> REPORT_HTML
    
    CW --> VIS_EXC
    VIS_EXC --> REPORT_HTML
```

**System Architecture Diagram**: Visual testing components, modules, and their code relationships.

Sources: [seleniumbase/core/visual_helper.py:1-110](), [seleniumbase/fixtures/constants.py:178-179](), [seleniumbase/common/exceptions.py:61-62]()

---

## Comparison Levels and check_window()

The `check_window()` method allows users to perform visual assertions. It is available on the `BaseCase` class and through test scripts utilizing SeleniumBase fixtures [examples/visual_testing/layout_test.py:5-11]().

### Comparison Levels

| Level | Behavior | Description |
| :--- | :--- | :--- |
| **0** | **Print Only** | Prints comparison results but does NOT raise an exception on failure [examples/visual_testing/layout_test.py:22-24](). |
| **1** | **Tag Match** | Verifies that HTML tags match the baseline [examples/visual_testing/layout_test.py:14-15](). |
| **2** | **Attribute Name Match** | Verifies that HTML tags and attribute names match the baseline [examples/visual_testing/layout_test.py:16-17](). |
| **3** | **Strict Match** | Verifies tags, attribute names, and attribute values match. Raises `VisualException` on mismatch [examples/visual_testing/layout_test.py:18-20](). |

### Baseline Management

Baselines are created by passing `baseline=True` to the `check_window()` method. This saves the current state as the reference image in the `visual_baseline/` folder [examples/visual_testing/layout_test.py:9-11]().

Sources: [examples/visual_testing/layout_test.py:1-24]()

---

## Visual Helper Implementation

The `visual_helper.py` module provides the core functionality for visual baseline management and comparison report generation.

### Path Management

The system uses absolute path resolution to locate the baseline directory and set up storage infrastructure.

| Function | Purpose | Return Type |
| :--- | :--- | :--- |
| `get_visual_baseline_folder()` | Returns the absolute path to baseline storage [seleniumbase/core/visual_helper.py:10-11](). | `str` |
| `visual_baseline_folder_setup()` | Creates the baseline directory if it is missing, with thread-safe error handling [seleniumbase/core/visual_helper.py:14-21](). | `None` |

### HTML Report Generation

When visual differences are detected, `visual_helper` generates a side-by-side comparison report utilizing structured templates.

```mermaid
graph LR
    subgraph "Report Components"
        HEAD["get_sbs_head()"]
        HEADER["get_sbs_header()"]
        TABLE["get_sbs_table_html()"]
        FOOTER["get_sbs_footer()"]
    end
    
    subgraph "Data Flow"
        LOGS["log_helper.get_master_time()"]
        FAV["constants.SideBySide.get_favicon()"]
    end
    
    LOGS --> FOOTER
    FAV --> HEAD
    HEAD --> FINAL["get_sbs_html()"]
    HEADER --> FINAL
    TABLE --> FINAL
    FOOTER --> FINAL
```

**Report Generation Diagram**: Association of helper functions and data sources for side-by-side comparisons.

Sources: [seleniumbase/core/visual_helper.py:23-110](), [seleniumbase/fixtures/constants.py:150-158]()

---

## CLI Flags and Integration

### The --visual_baseline Flag

The `--visual_baseline` flag can be passed during test execution via pytest to signal that visual baselines should be generated or updated automatically during the test run.

### Exception Handling

If a comparison fails at levels 1, 2, or 3, a `VisualException` is raised to signal a regression test failure [seleniumbase/common/exceptions.py:61-62]().

**Exception Definition**:
```python
class VisualException(Exception):
    pass
```
[seleniumbase/common/exceptions.py:61-62]()

### Integration with Logging

Visual diffs are stored as artifacts within the logging subsystem. The system uses timestamping mechanisms to organize diagnostic files [seleniumbase/core/visual_helper.py:86-93]().

Sources: [seleniumbase/common/exceptions.py:61-62](), [seleniumbase/core/visual_helper.py:86-93]()

---

## Directory Structure

The visual testing system organizes files as follows:

```text
project_root/
├── visual_baseline/           # Baseline storage (VisualBaseline.STORAGE_FOLDER)
│   ├── name_of_check.png      # Reference image
│   └── ...
├── latest_logs/               # Failure artifacts
│   ├── baseline_diff.png      # Highlighted differences
│   └── side_by_side.html      # Comparison report (SideBySide.HTML_FILE)
└── tests/
```

Sources: [seleniumbase/core/visual_helper.py:5-8](), [seleniumbase/fixtures/constants.py:178-180]()

---

# Page: Mobile Testing and Device Emulation

# Mobile Testing and Device Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/raw_basic_mobile.py](examples/cdp_mode/raw_basic_mobile.py)
- [examples/cdp_mode/raw_cdp_mobile.py](examples/cdp_mode/raw_cdp_mobile.py)
- [examples/cdp_mode/raw_mobile_async.py](examples/cdp_mode/raw_mobile_async.py)
- [examples/cdp_mode/raw_mobile_gitlab.py](examples/cdp_mode/raw_mobile_gitlab.py)
- [examples/cdp_mode/raw_mobile_roblox.py](examples/cdp_mode/raw_mobile_roblox.py)
- [examples/cdp_mode/raw_stopandshop.py](examples/cdp_mode/raw_stopandshop.py)
- [examples/test_chinese_pdf.py](examples/test_chinese_pdf.py)
- [examples/test_get_pdf_text.py](examples/test_get_pdf_text.py)
- [examples/test_pdf_asserts.py](examples/test_pdf_asserts.py)
- [examples/test_scrape_bing.py](examples/test_scrape_bing.py)
- [examples/translations/ReadMe.md](examples/translations/ReadMe.md)
- [examples/user_agent_test.py](examples/user_agent_test.py)
- [help_docs/install_python_pip_git.md](help_docs/install_python_pip_git.md)
- [help_docs/mobile_testing.md](help_docs/mobile_testing.md)
- [help_docs/syntax_formats.md](help_docs/syntax_formats.md)
- [help_docs/translations.md](help_docs/translations.md)
- [help_docs/useful_grep_commands.md](help_docs/useful_grep_commands.md)
- [help_docs/virtualenv_instructions.md](help_docs/virtualenv_instructions.md)

</details>



## Purpose and Scope

This document explains how to test responsive web designs and mobile-optimized websites using Chrome's mobile device emulator in SeleniumBase. The mobile emulation feature allows tests to run with configurable device metrics (screen width, height, pixel ratio) and user agents without requiring physical mobile devices.

For information about running tests on Selenium Grid with cloud-based mobile device farms (BrowserStack, Sauce Labs), see section [7.2](). For general browser automation capabilities, see section [4]().

Sources: [help_docs/mobile_testing.md:1-10]()

---

## Overview of Mobile Emulation

SeleniumBase leverages Chrome DevTools Protocol and options in `browser_launcher.py` to emulate mobile devices within desktop Chrome. This emulation simulates:

- **Device Metrics**: CSS viewport dimensions, device pixel ratio, and touch event handling.
- **User Agent**: Browser identification string sent to web servers.
- **Viewport Configuration**: Mobile-specific rendering and layout behavior.

### System Flow: Mobile Configuration to Driver Launch

The following diagram maps the natural language command-line flags to the internal code entities and data structures used during browser initialization.

```mermaid
graph TB
    subgraph "Natural Language Space (CLI)"
        CMD["pytest --mobile --metrics='360,640,2' --agent='UA_STRING'"]
    end

    subgraph "Code Entity Space (Logic)"
        pytest_plugin["pytest_plugin.py"]
        sb_config["sb_config"]
        browser_launcher["browser_launcher.py"]
        sb_driver["sb_driver.py"]
    end

    subgraph "Data Structures & CDP"
        METRICS_DICT["deviceMetrics: {width, height, pixelRatio}"]
        EMU_DICT["mobileEmulation dict"]
        CHROME_OPTS["ChromeOptions.add_experimental_option()"]
    end

    CMD --> pytest_plugin
    pytest_plugin -->|"pytest_addoption()"| sb_config
    sb_config --> browser_launcher
    browser_launcher -->|"get_driver()"| EMU_DICT
    EMU_DICT --> METRICS_DICT
    EMU_DICT --> CHROME_OPTS
    CHROME_OPTS --> sb_driver
```

Sources: [seleniumbase/plugins/pytest_plugin.py:61-62](), [seleniumbase/core/browser_launcher.py:157-170](), [help_docs/mobile_testing.md:1-25]()

---

## Command-Line Options for Mobile Testing

### Basic Mobile Mode
The `--mobile` flag activates mobile emulation with default device metrics and user agent.
[seleniumbase/plugins/pytest_plugin.py:61-61]()

```bash
pytest test_swag_labs.py --mobile
```

**Default Device Metrics**:
- **CSS Width**: 360 pixels
- **CSS Height**: 640 pixels
- **Pixel Ratio**: 2 (simulates Retina display)

### Custom Device Metrics
The `--metrics` option accepts a comma-separated string: `"CSS_Width,CSS_Height,Pixel_Ratio"`.
[seleniumbase/plugins/pytest_plugin.py:62-62]()

```bash
# iPhone 12 Pro dimensions
pytest test_swag_labs.py --mobile --metrics="390,844,3"
```

### Custom User Agent
The `--agent` option sets the browser's user agent string, overriding the default mobile UA.
[seleniumbase/plugins/pytest_plugin.py:60-60]()

```bash
pytest test_swag_labs.py --mobile --agent="Mozilla/5.0 (Linux; Android 10; Pixel 4 XL)"
```

Sources: [seleniumbase/plugins/pytest_plugin.py:60-62](), [help_docs/mobile_testing.md:15-25]()

---

## Mobile Testing Across Syntax Formats

SeleniumBase supports mobile emulation across all its primary entry points, including pytest, the `SB` context manager, and the raw `Driver` interface.

### Entry Point Mapping

The following diagram shows how different Python interfaces interact with the underlying driver creation logic to enable mobile mode.

```mermaid
graph LR
    subgraph "Python Interfaces"
        BaseCase["BaseCase (pytest)"]
        sb_manager["SB() Context Manager"]
        driver_manager["Driver() Function"]
    end

    subgraph "Core Initialization"
        sb_driver["sb_driver.py"]
        browser_launcher["browser_launcher.py"]
    end

    BaseCase -->|"self.mobile = True"| browser_launcher
    sb_manager -->|"mobile=True"| sb_driver
    driver_manager -->|"is_mobile=True"| sb_driver
    sb_driver --> browser_launcher
```

### Format 1: BaseCase (pytest)
Used with the CLI flags described above.
[seleniumbase/plugins/pytest_plugin.py:61-62]()

### Format 2: SB Context Manager
The `SB()` context manager accepts `mobile=True` and `device_metrics`.
[seleniumbase/plugins/sb_manager.py:89-91]()

```python
from seleniumbase import SB

with SB(mobile=True, device_metrics="390,844,3") as sb:
    sb.open("https://www.saucedemo.com")
```

### Format 3: Driver Function
The `Driver()` function supports `mobile=True` along with individual dimension overrides.
[seleniumbase/plugins/driver_manager.py:123-127]()

```python
from seleniumbase import Driver

driver = Driver(mobile=True, d_width=360, d_height=640, d_p_r=2)
```

Sources: [seleniumbase/plugins/sb_manager.py:89-91](), [seleniumbase/plugins/driver_manager.py:123-127](), [help_docs/mobile_testing.md:62-76]()

---

## Internal Implementation Architecture

The core logic for mobile emulation resides in `browser_launcher.py`. When `mobile` is detected in the configuration, SeleniumBase constructs a `mobileEmulation` dictionary that is passed to Chrome via `add_experimental_option`.

### Execution Flow

```mermaid
sequenceDiagram
    participant Test as Test Code
    participant browser_launcher as browser_launcher.py
    participant ChromeOptions as ChromeOptions
    participant ChromeDriver as ChromeDriver

    Test->>browser_launcher: get_driver(browser="chrome", mobile=True)
    Note over browser_launcher: Parse metrics or use defaults (360, 640, 2)
    browser_launcher->>ChromeOptions: mobile_emulation = {"deviceMetrics": {...}, "userAgent": "..."}
    browser_launcher->>ChromeOptions: add_experimental_option("mobileEmulation", mobile_emulation)
    browser_launcher->>ChromeDriver: webdriver.Chrome(options=options)
    ChromeDriver-->>Test: Returns mobile-emulated instance
```

### Configuration Logic in `browser_launcher.py`
The launcher determines if the browser is Chrome or Edge (Chromium-based) before applying `mobileEmulation`. If custom metrics are provided via the `--metrics` flag or `device_metrics` parameter, they are split and parsed into numeric types before being added to the `deviceMetrics` sub-dictionary.

Sources: [seleniumbase/core/browser_launcher.py:157-170](), [seleniumbase/plugins/sb_manager.py:89-91](), [seleniumbase/plugins/driver_manager.py:123-127]()

---

## Mobile Emulation Configuration Reference

| Parameter | CLI Flag | Python Arg | Default |
| :--- | :--- | :--- | :--- |
| **Enable Mobile** | `--mobile` | `mobile=True` | `False` |
| **Device Metrics** | `--metrics="W,H,R"` | `device_metrics="W,H,R"` | `360,640,2` |
| **User Agent** | `--agent="UA"` | `agent="UA"` | Chrome Mobile UA |
| **Width Override** | N/A | `d_width=INT` | `360` |
| **Height Override** | N/A | `d_height=INT` | `640` |
| **DPR Override** | N/A | `d_p_r=FLOAT` | `2.0` |

Sources: [seleniumbase/plugins/pytest_plugin.py:60-62](), [seleniumbase/plugins/sb_manager.py:89-91](), [seleniumbase/plugins/driver_manager.py:123-127](), [help_docs/mobile_testing.md:15-25]()

---

## Best Practices and Limitations

### Supported Capabilities
* **Touch Simulation**: Chrome automatically enables touch event emulation when `mobileEmulation` is active.
* **Responsive Breakpoints**: Useful for testing CSS media queries and mobile-only UI elements (e.g., hamburger menus).
* **Bot Detection**: Can be combined with `--uc` (Undetectable Chrome) mode for mobile bot-detection testing [seleniumbase/plugins/pytest_plugin.py:108-108]().

### Limitations
* **Chrome Only**: Mobile emulation is primarily a feature of Chromium-based browsers (Chrome, Edge). It is not supported for Firefox or Safari via this mechanism.
* **Hardware Simulation**: This does not simulate real mobile hardware (CPU/RAM constraints) or mobile OS behaviors (iOS vs Android).
* **Network Throttling**: While emulation handles the viewport, network throttling (3G/4G) must be configured separately via CDP commands if needed.

Sources: [help_docs/mobile_testing.md:5-13](), [seleniumbase/core/browser_launcher.py:157-170]()

---

# Page: MCP Server for AI Agents

# MCP Server For AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/ReadMe.md](examples/cdp_mode/ReadMe.md)
- [help_docs/cdp_mode_methods.md](help_docs/cdp_mode_methods.md)
- [mcp_servers/.mcp.json](mcp_servers/.mcp.json)
- [mcp_servers/README.md](mcp_servers/README.md)
- [mcp_servers/__init__.py](mcp_servers/__init__.py)
- [mcp_servers/pyproject.toml](mcp_servers/pyproject.toml)
- [mcp_servers/requirements.txt](mcp_servers/requirements.txt)
- [mcp_servers/server.py](mcp_servers/server.py)
- [mcp_servers/setup.cfg](mcp_servers/setup.cfg)
- [seleniumbase/core/detect_b_ver.py](seleniumbase/core/detect_b_ver.py)
- [seleniumbase/core/sb_cdp.py](seleniumbase/core/sb_cdp.py)
- [seleniumbase/undetected/__init__.py](seleniumbase/undetected/__init__.py)
- [seleniumbase/undetected/cdp_driver/browser.py](seleniumbase/undetected/cdp_driver/browser.py)
- [seleniumbase/undetected/cdp_driver/cdp_util.py](seleniumbase/undetected/cdp_driver/cdp_util.py)
- [seleniumbase/undetected/cdp_driver/config.py](seleniumbase/undetected/cdp_driver/config.py)
- [seleniumbase/undetected/cdp_driver/connection.py](seleniumbase/undetected/cdp_driver/connection.py)
- [seleniumbase/undetected/cdp_driver/element.py](seleniumbase/undetected/cdp_driver/element.py)
- [seleniumbase/undetected/cdp_driver/tab.py](seleniumbase/undetected/cdp_driver/tab.py)
- [server.json](server.json)

</details>



## Purpose and Scope

This section covers the `seleniumbase-mcp` server implementation located in `mcp_servers/` [mcp_servers/README.md:1](). The MCP server exposes SeleniumBase's **Pure CDP Mode** (`seleniumbase.sb_cdp.Chrome`) as a catalog of Model Context Protocol (MCP) tools [mcp_servers/pyproject.toml:2](). This allows AI agents and LLM clients (such as Claude Desktop and Claude Code) to perform stealthy browser automation, web scraping, and end-to-end testing directly via natural language instructions or structured tool calls without using traditional WebDriver binaries [mcp_servers/server.py:3]().

---

## Architecture and Data Flow

The `seleniumbase-mcp` server operates over standard input/output (`stdio`) using the `mcp` Python package [mcp_servers/README.md:134](). When an MCP client invokes a tool, the request hits the dispatcher registered in `mcp_servers/server.py` [mcp_servers/pyproject.toml:74](). The server maintains a single persistent browser session state (`_sb`) backed by `seleniumbase.sb_cdp.Chrome` and controlled via `CDPMethods` [mcp_servers/server.py:80]().

The following architecture diagram illustrates how AI agent requests map to internal SeleniumBase code entities:

```mermaid
graph TD
    Client[""AI Agent / MCP Client""] -->|"stdio / JSON-RPC"| MCPServer[""MCPServer ('seleniumbase-mcp')""]
    subgraph mcp_servers/server.py
        MCPServer -->|"dispatches tool call"| ToolFunc[""Tool Functions (e.g., click_element, type_text)""]
        ToolFunc -->|"wraps exceptions"| ErrorHandler[""handle_sb_errors()""]
        ToolFunc -->|"checks session"| SessionCheck[""_get_sb()""]
    end
    subgraph seleniumbase/core/sb_cdp.py
        SessionCheck -->|"controls instance"| CDPMethods[""CDPMethods""]
    end
    subgraph seleniumbase/undetected/cdp_driver/
        CDPMethods -->|"drives protocol"| Browser[""Browser / Tab (sb_cdp.Chrome)""]
    end
    Browser -->|"Chrome DevTools Protocol"| Webpage[""Target Webpage""]
```

Sources: [mcp_servers/server.py:73](), [mcp_servers/server.py:80](), [seleniumbase/core/sb_cdp.py:23](), [seleniumbase/undetected/cdp_driver/browser.py:77]()

---

## Session Lifecycle and Error Handling

The MCP server manages a single persistent browser session per server process [mcp_servers/server.py:15](). 

### Session Management Functions
* **`start_browser()`**: Initializes `seleniumbase.sb_cdp.Chrome` with options like `headless`, `proxy`, `incognito`, and `ad_block` [mcp_servers/server.py:127](). If a session is already running, it returns a confirmation message without restarting [mcp_servers/server.py:123]().
* **`_get_sb()`**: Validates that `_sb` is active before executing any browser tool [mcp_servers/server.py:83](). If called when no browser is running, it raises a `ToolError` with the message `"No browser session. Call start_browser first."` [mcp_servers/server.py:86]().
* **`close_browser()`**: Quits the active `sb_cdp.Chrome` instance and resets the global session reference to `None`.

### Error Handling Architecture
Tool execution is wrapped by the `@handle_sb_errors` decorator, which intercepts underlying exceptions (such as `TimeoutError` or `ProtocolException`) and converts them into structured string responses containing the exception class name and error message [mcp_servers/server.py:90](). This allows the LLM client to inspect failures and decide on corrective strategies (e.g., waiting longer, retrying, or adjusting selectors) rather than failing catastrophically [mcp_servers/server.py:91]().

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Server as "mcp_servers/server.py"
    participant Decorator as "handle_sb_errors()"
    participant CDP as "sb_cdp.CDPMethods"

    Agent->>Server: Call MCP Tool (e.g., click_element)
    Server->>Decorator: Execute wrapper()
    Decorator->>CDP: Invoke underlying CDP method
    alt Success
        CDP-->>Decorator: Return result
        Decorator-->>Server: Return success payload
        Server-->>Agent: Tool output
    else Exception Raised
        CDP-->>Decorator: Raise Exception (e.g., TimeoutError)
        Decorator-->>Server: Format error string: "Error in ...: Exception - msg"
        Server-->>Agent: Readable error string for recovery
    end
```

Sources: [mcp_servers/server.py:83](), [mcp_servers/server.py:90](), [seleniumbase/core/sb_cdp.py:143]()

---

## Tool Catalog

The `seleniumbase-mcp` toolset exposes comprehensive capabilities of Pure CDP Mode across several distinct functional categories [mcp_servers/server.py:35](). Most tools accept standard CSS selectors, visible text matching (`:contains(...)`), or XPath expressions where convertible [mcp_servers/server.py:18]().

| Category | Tool Names | Core Functionality |
| :--- | :--- | :--- |
| **Lifecycle** | `start_browser`, `close_browser` | Initialize or terminate the persistent `sb_cdp.Chrome` browser session. |
| **Navigation** | `open_url`, `manage_history` | Navigate to URLs, go back/forward, and inspect navigation history. |
| **Page Info** | `get_page_info`, `get_content`, `get_attributes` | Retrieve page title, current URL, text content, inner HTML, or element attributes. |
| **Element Search** | `find_elements` | Discover and inspect multiple matching elements as structured data. |
| **Interaction** | `click_element`, `type_text`, `select_option`, `hover_action`, `focus_element`, `scroll_page` | Perform user-like interactions such as clicks, keyboard typing, dropdown selection, and scrolling. |
| **Synchronization** | `check_if_condition`, `wait_for_condition`, `assert_condition` | Perform immediate state checks, wait asynchronously for elements/conditions, or assert expectations. |
| **Advanced** | `solve_captcha`, `manage_cookies`, `manage_storage`, `manage_window`, `manage_tabs`, `save_page`, `run_javascript` | Handle Cloudflare/Turnstile CAPTCHAs, manage cookies/storage, control window/tab layouts, save screenshots/PDFs/HTML, and execute arbitrary JavaScript. |

Sources: [mcp_servers/server.py:35](), [mcp_servers/README.md:100]()

---

## Client Configuration

To connect `seleniumbase-mcp` to MCP clients, configuration files specify how the server binary is launched.

### Package Distribution (`server.json`)
The `server.json` manifest metadata describes the package registry details (`pypi`), transport mechanisms (`stdio`), and runtime execution hints (`uvx`) for compliant MCP registries [server.json:1]() :

```json
{
  "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
  "name": "io.github.seleniumbase/seleniumbase",
  "title": "SeleniumBase MCP",
  "packages": [
    {
      "registryType": "pypi",
      "identifier": "seleniumbase",
      "transport": { "type": "stdio" },
      "runtimeHint": "uvx"
    }
  ]
}
```

### Project Configuration (`.mcp.json`)
For workspace-level clients like Claude Code, the `.mcp.json` configuration file in `mcp_servers/` automatically registers the server command [mcp_servers/README.md:127]() :

```json
{
  "mcpServers": {
    "seleniumbase-mcp": {
      "type": "stdio",
      "command": "seleniumbase-mcp",
      "args": []
    }
  }
}
```

### Claude Desktop Configuration
For Claude Desktop clients, the configuration file (`claude_desktop_config.json`) maps the `seleniumbase-mcp` command directly or via `uv` [mcp_servers/README.md:68]() :

```json
{
  "mcpServers": {
    "seleniumbase-mcp": {
      "command": "seleniumbase-mcp"
    }
  }
}
```

Sources: [server.json:1](), [mcp_servers/.mcp.json:1](), [mcp_servers/README.md:68]()

---

# Page: Other Integrations (Node.js, Brython, Linux, Cloud)

# Other Integrations (Node.js, Brython, Linux, Cloud)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/brython/ReadMe.md](integrations/brython/ReadMe.md)
- [integrations/brython/index.html](integrations/brython/index.html)
- [integrations/brython/index.py](integrations/brython/index.py)
- [integrations/brython/library.html](integrations/brython/library.html)
- [integrations/github/ReadMe.md](integrations/github/ReadMe.md)
- [integrations/github/workflows/ReadMe.md](integrations/github/workflows/ReadMe.md)
- [integrations/github/workflows/extras.md](integrations/github/workflows/extras.md)
- [integrations/linux/Linuxfile.sh](integrations/linux/Linuxfile.sh)
- [integrations/linux/Xvfb_launcher.sh](integrations/linux/Xvfb_launcher.sh)
- [integrations/linux/jenkins_permissions.sh](integrations/linux/jenkins_permissions.sh)
- [integrations/linux/tomcat_permissions.sh](integrations/linux/tomcat_permissions.sh)
- [integrations/node_js/ReadMe.md](integrations/node_js/ReadMe.md)
- [integrations/node_js/__init__.py](integrations/node_js/__init__.py)
- [integrations/node_js/index.html](integrations/node_js/index.html)
- [integrations/node_js/npm-shrinkwrap.json](integrations/node_js/npm-shrinkwrap.json)
- [integrations/node_js/package.json](integrations/node_js/package.json)
- [integrations/node_js/server.js](integrations/node_js/server.js)

</details>



This page surveys the extended environment integrations located in the `integrations/` directory of the SeleniumBase repository. It covers the Node.js Express test runner server, Brython in-browser Python execution, Linux headless display setup (`Linuxfile.sh`), and GitHub Actions workflow templates with artifact and notification integrations.

---

## 1. Node.js Test Runner Integration

SeleniumBase provides an example Node.js and Express application located in `integrations/node_js/` that allows developers to trigger Python-based SeleniumBase tests through a web dashboard interface.

### Architecture and Data Flow

The Node.js server utilizes `express` to serve an HTML dashboard [integrations/node_js/index.html:1-35]() and `child_process.exec` to spawn `pytest` execution threads [integrations/node_js/server.js:1-43]().

```mermaid
graph TD
    Client["Client Browser"] -->|"HTTP GET /"| ExpressApp["Express Server (server.js)"]
    ExpressApp -->|"Serves HTML UI"| IndexHTML["index.html"]
    Client -->|"HTTP GET /run_my_first_test"| RouteHandler["Route Handler (/run_my_first_test)"]
    RouteHandler -->|"exec('pytest my_first_test.py')"| ChildProcess["Node Child Process"]
    ChildProcess -->|"Spawns"| PytestRunner["Python pytest Process"]
    PytestRunner -->|"Drives"| WebDriver["Selenium WebDriver"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Node.js Express server request lifecycle bridging HTTP endpoints to Python process execution.*

**Sources:** `integrations/node_js/server.js:1-44`, `integrations/node_js/index.html:1-35`, `integrations/node_js/ReadMe.md:1-49`

### Key Endpoints and Server Implementation

The server maps HTTP GET routes to specific test commands executed in the shell [integrations/node_js/server.js:13-40]():
- `/`: Serves `index.html` [integrations/node_js/server.js:13-15]()
- `/run_my_first_test`: Executes `pytest my_first_test.py` [integrations/node_js/server.js:17-21]()
- `/run_test_demo_site`: Executes `pytest test_demo_site.py` [integrations/node_js/server.js:23-27]()
- `/run_my_first_test_with_demo_mode`: Executes `pytest my_first_test.py --demo_mode` [integrations/node_js/server.js:29-33]()
- `/run_test_demo_site_with_demo_mode`: Executes `pytest test_demo_site.py --demo_mode` [integrations/node_js/server.js:35-39]()

**Sources:** `integrations/node_js/server.js:13-40`, `integrations/node_js/ReadMe.md:1-49`

---

## 2. Brython In-Browser Python Integration

The `integrations/brython/` directory demonstrates running Python directly inside web browsers using Brython (`brython.js`), enabling client-side Python applications and IndexedDB database management without writing JavaScript [integrations/brython/ReadMe.md:1-34]().

### Browser-Side Python Execution Flow

When the browser loads `library.html`, the `onload="brython(1)"` event handler initializes the Brython execution engine, which parses `<script type="text/python">` blocks containing native Python code interacting with the browser DOM and IndexedDB API [integrations/brython/library.html:26-161]().

```mermaid
graph TD
    Browser["Web Browser"] -->|"Loads HTML & brython.js"| LibraryHTML["library.html"]
    LibraryHTML -->|"Triggers onload='brython(1)'"| BrythonEngine["Brython Engine"]
    BrythonEngine -->|"Parses <script type='text/python'>"| PythonScript["Python Code Block"]
    PythonScript -->|"window.indexedDB"| IndexedDB["Browser IndexedDB"]
    PythonScript -->|"document.getElementById"| DOM["DOM Manipulation"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Brython execution environment routing client-side Python scripts to browser APIs.*

**Sources:** `integrations/brython/library.html:26-161`, `integrations/brython/ReadMe.md:1-35`, `integrations/brython/index.html:1-44`

### Implementation Details

Key components of the Brython integration include:
- **Engine Bootstrapping**: Loaded via CDN script tag `https://cdnjs.cloudflare.com/ajax/libs/brython/3.10.4/brython.js` [integrations/brython/library.html:24]().
- **IndexedDB Wrapper**: Demonstrates object store creation (`books`), indexing (`by_title`, `by_author`), and CRUD operations (`store.put`, `store.delete`) written entirely in Python [integrations/brython/library.html:32-154]().
- **Event Binding**: Uses Python functions (`btn_click`, `show`, `add_row`) bound to HTML DOM elements and button clicks [integrations/brython/library.html:46-151]().

**Sources:** `integrations/brython/library.html:24-161`, `integrations/brython/ReadMe.md:1-35`

---

## 3. Linux Headless and Permission Scripts

The `integrations/linux/` directory contains shell scripts designed for configuring Debian/Ubuntu Linux environments for automated browser testing, including virtual display servers (`Xvfb`) and package dependencies [integrations/linux/Linuxfile.sh:1-86]().

### Linux Environment Provisioning Pipeline

`Linuxfile.sh` performs system checks, configures `apt` sources, installs X11 core components, Xvfb, Firefox ESR, Google Chrome, Chromedriver, and Python package managers [integrations/linux/Linuxfile.sh:1-86]().

```mermaid
graph TD
    Start["Linuxfile.sh Execution"] --> CheckOS{"uname == Linux?"}
    CheckOS -->|No| Exit["Exit Script"]
    CheckOS -->|Yes| UpdateApt["Configure apt & aptitude"]
    UpdateApt --> InstallXvfb["Install xserver-xorg & xvfb"]
    InstallXvfb --> InstallBrowsers["Install Firefox ESR & Google Chrome"]
    InstallBrowsers --> InstallDriver["Download & Install Chromedriver"]
    InstallDriver --> InstallPip["Install Python pip"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 3: Linux dependency installation sequence in `Linuxfile.sh`.*

**Sources:** `integrations/linux/Linuxfile.sh:1-87`

### Script Breakdown

- **OS Verification**: Validates that `uname` returns `Linux` before proceeding [integrations/linux/Linuxfile.sh:4-12]().
- **Virtual Display**: Installs `xvfb` and X11 utilities (`xserver-xorg-core`, `x11-xkb-utils`) to enable headless browser execution [integrations/linux/Linuxfile.sh:25-29]().
- **Browser Installation**: Adds official repositories and installs Firefox ESR and Google Chrome stable packages [integrations/linux/Linuxfile.sh:38-68]().
- **WebDriver Configuration**: Queries `chromedriver.storage.googleapis.com/LATEST_RELEASE`, downloads the corresponding binary, and places it in `/usr/local/bin/chromedriver` [integrations/linux/Linuxfile.sh:70-80]().

**Sources:** `integrations/linux/Linuxfile.sh:1-87`

---

## 4. GitHub Actions Workflows and CI Integrations

The `integrations/github/` directory provides guides and templates for running SeleniumBase test suites inside GitHub Actions CI/CD pipelines, handling artifact uploads and Slack notifications [integrations/github/workflows/ReadMe.md:1-53](), [integrations/github/workflows/extras.md:1-30]().

### CI/CD Artifact and Notification Flow

GitHub Actions workflows execute pytest suites, generate test reports and artifacts, and push notifications to external services like Slack [integrations/github/workflows/extras.md:1-30]().

```mermaid
graph TD
    Workflow["GitHub Actions Workflow"] --> RunTests["Run Pytest Suite"]
    RunTests --> GenerateArtifacts["Generate Screenshots & Reports"]
    GenerateArtifacts --> UploadArtifact["actions/upload-artifact@v6"]
    Workflow --> SlackNotify["rtCamp/action-slack-notify@master"]
    SlackNotify --> SlackChannel["Slack Channel Webhook"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 4: GitHub Actions CI/CD workflow integration for artifact publishing and notifications.*

**Sources:** `integrations/github/workflows/ReadMe.md:1-54`, `integrations/github/workflows/extras.md:1-31`

### Workflow Configuration Options

- **Artifact Upload**: Uses `actions/upload-artifact@v6` to archive generated files such as presentations or HTML reports [integrations/github/workflows/extras.md:7-11]().
- **Slack Alerts**: Configures `rtCamp/action-slack-notify` using repository secrets (`SLACK_WEBHOOK`) to report workflow completion status [integrations/github/workflows/extras.md:22-30]().

**Sources:** `integrations/github/workflows/extras.md:1-31`, `integrations/github/workflows/ReadMe.md:1-54`

---

# Page: Logging and Reporting

# Logging and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)

</details>



This page provides a high-level overview of SeleniumBase's built-in logging and reporting systems, artifact collection, HTML reporting, and external storage integrations. SeleniumBase automatically captures failure artifacts (screenshots, page source, and test info), generates customizable HTML reports and live dashboards, and supports syncing test results to external systems such as MySQL databases and Amazon S3 buckets.

For deep technical details on individual subsystems, see the child pages:
- For failure artifact capture, log structure, and `log_helper.py`, see [Test Logging and Failure Artifacts](#8.1).
- For HTML reports, `--dashboard`, `--junit-xml`, and `report_helper.py`, see [HTML Reports and Dashboard](#8.2).
- For MySQL-based test result reporting and `db_reporting_plugin.py`, see [Database Integration](#8.3).
- For Amazon S3 log uploads and `s3_manager.py`, see [S3 Cloud Logging](#8.4).
- For the full `nose.plugins` and `pytest11` plugin architecture, see [Plugin System and Extension Points](#8.5).

---

## System Architecture

SeleniumBase's logging and reporting system operates across two test runner integrations — **pytest** and **nosetests (pynose)** — sharing a common core in `seleniumbase/core/log_helper.py` and `seleniumbase/core/report_helper.py`. The outer plugins intercept test lifecycle events and delegate to these core modules.

**Logging and Reporting Component Map**

```mermaid
graph TD
    subgraph "Test Runners"
        PT["pytest"]
        NT["nosetests / pynose"]
    end

    subgraph "Plugin Layer"
        PP["pytest_plugin.py\n(pytest11 entry point)"]
        BP["base_plugin.py\n(Base nose plugin)"]
        BTI["basic_test_info.py\n(nose plugin)"]
        PS["page_source.py\n(nose plugin)"]
        DBP["db_reporting_plugin.py\n(nose plugin)"]
        S3P["s3_logging_plugin.py\n(nose plugin)"]
    end

    subgraph "Core Layer"
        LH["log_helper.py"]
        RH["report_helper.py"]
        MySQL["mysql.py\nDatabaseManager"]
        S3["s3_manager.py\nS3LoggingBucket"]
    end

    subgraph "Output"
        LL["latest_logs/"]
        AL["archived_logs/"]
        LREP["latest_report/\n(HTML report)"]
        DB[("MySQL DB")]
        S3B[("Amazon S3 Bucket")]
        DASH["dashboard.html"]
    end

    PT --> PP
    NT --> BP
    NT --> BTI
    NT --> PS
    NT --> DBP
    NT --> S3P

    PP --> LH
    BP --> LH
    BP --> RH
    BTI --> LH
    PS --> LH
    DBP --> MySQL
    S3P --> S3

    LH --> LL
    LH --> AL
    RH --> LREP
    MySQL --> DB
    S3 --> S3B
    PP --> DASH
```

Sources: [seleniumbase/core/log_helper.py:1-10](), [seleniumbase/core/report_helper.py:1-13](), [seleniumbase/plugins/base_plugin.py:1-15](), [seleniumbase/plugins/db_reporting_plugin.py:1-10](), [seleniumbase/plugins/s3_logging_plugin.py:1-10]()

---

## Directory Layout

Log files from the most recent run are written to `latest_logs/` (defined by `constants.Logs.LATEST`). When archiving is enabled, the previous run's logs are moved into a timestamped subdirectory under `archived_logs/` (defined by `constants.Logs.SAVED`). For details, see [Test Logging and Failure Artifacts](#8.1).

**Log Directory Structure**

```mermaid
graph TD
    CWD["Current Working Directory"]
    CWD --> LL["latest_logs/\n(constants.Logs.LATEST)"]
    CWD --> AL["archived_logs/\n(constants.Logs.SAVED)"]
    CWD --> DF["downloaded_files/\n(constants.Files.DOWNLOADS_FOLDER)"]
    CWD --> LR["latest_report/\n(settings.LATEST_REPORT_DIR)"]

    LL --> T1["test_module.py::TestClass::test_name/"]
    T1 --> SS["screenshot.png\n(settings.SCREENSHOT_NAME)"]
    T1 --> PG["page_source.html\n(settings.PAGE_SOURCE_NAME)"]
    T1 --> BI["basic_test_info.txt\n(settings.BASIC_INFO_NAME)"]
    T1 --> SR["skip_reason.txt\n(skipped tests only)"]

    AL --> ARC["logs_<unix_timestamp>/"]
    ARC --> T2["(same structure as latest_logs)"]

    DF --> DASH["dashboard.json\n(constants.Dashboard.DASH_JSON)"]
    DF --> PIE["dash_pie.json\n(constants.Dashboard.DASH_PIE)"]
    DF --> LOCK["dashboard.lock\n(constants.Dashboard.LOCKFILE)"]
```

Sources: [seleniumbase/fixtures/constants.py:85-92](), [seleniumbase/core/log_helper.py:543-598]()

---

## Core Logging Functions

`seleniumbase/core/log_helper.py` provides the low-level functions called at test failure time.

| Function | Purpose |
|---|---|
| `log_screenshot(test_logpath, driver, screenshot, get)` | Saves a PNG screenshot to the log folder. Accepts a pre-captured base64 blob or captures from the driver. [seleniumbase/core/log_helper.py:22-52]() |
| `log_page_source(test_logpath, driver, source)` | Saves the current page HTML to the log folder. Injects a `<base href>` tag so the file renders correctly when opened locally. [seleniumbase/core/log_helper.py:465-492]() |
| `log_test_failure_data(test, test_logpath, driver, browser, url)` | Writes `basic_test_info.txt` with test ID, last URL, duration, browser/driver versions, timestamp, traceback, and exception message. [seleniumbase/core/log_helper.py:124-219]() |
| `log_skipped_test_data(test, test_logpath, driver, browser, reason)` | Writes `skip_reason.txt` for skipped tests. [seleniumbase/core/log_helper.py:222-261]() |
| `log_folder_setup(log_path, archive_logs)` | Clears or archives the `latest_logs/` folder before a new test run begins. [seleniumbase/core/log_helper.py:543-575]() |
| `archive_logs_if_set(log_path, archive_logs)` | Copies `latest_logs/` contents into `archived_logs/logs_<timestamp>/` if archiving is enabled. [seleniumbase/core/log_helper.py:578-589]() |
| `clear_empty_logs()` | Removes the `latest_logs/` and `archived_logs/` directories if they are empty. [seleniumbase/core/log_helper.py:592-598]() |
| `get_test_id(test)` | Resolves the canonical test identifier string (handles pytest, nosetests, Behave, and context-manager formats). [seleniumbase/core/log_helper.py:495-540]() |
| `get_last_page(driver)` | Returns the current URL from the driver, or a warning string if the browser is closed. [seleniumbase/core/log_helper.py:449-462]() |

Sources: [seleniumbase/core/log_helper.py:22-598]()

---

## Artifact Capture on Failure

**Failure artifact capture data flow**

```mermaid
sequenceDiagram
    participant "Test Runner" as TR
    participant "base_plugin / pytest_plugin" as PL
    participant "log_helper.py" as LH
    participant "latest_logs/<test_id>/" as FS

    TR->>PL: "test failure detected"
    PL->>LH: "log_test_failure_data(test, logpath, driver, browser)"
    LH->>FS: "write basic_test_info.txt"
    PL->>LH: "log_page_source(logpath, driver)"
    LH->>FS: "write page_source.html"
    PL->>LH: "log_screenshot(logpath, driver)"
    LH->>FS: "write screenshot.png"
```

Sources: [seleniumbase/core/log_helper.py:124-219](), [seleniumbase/plugins/base_plugin.py:297-334]()

The `basic_test_info.txt` file contains detailed metadata including the browser and driver versions retrieved via `get_browser_version` and `get_driver_name_and_version`. For further details, see [Test Logging and Failure Artifacts](#8.1).

Sources: [seleniumbase/core/log_helper.py:90-121](), [seleniumbase/core/log_helper.py:174-188]()

---

## Database Integration (MySQL)

The `DBReporting` nose plugin (`db_reporting_plugin.py`) records test results in a MySQL database. It utilizes `TestcaseManager` to perform insertions and updates into the `test_run_data` and `test_execution` tables. For configuration details, credentials, and schema files, see [Database Integration](#8.3).

**DB reporting entity map**

```mermaid
graph LR
    subgraph "Code Entity Space"
        DBP["db_reporting_plugin.py\nDBReporting"]
        TCM["testcase_manager.py\nTestcaseManager"]
        DM["mysql.py\nDatabaseManager"]
        Payload["TestcaseDataPayload"]
    end

    subgraph "Data Space"
        Table1["test_execution\n(MySQL Table)"]
        Table2["test_run_data\n(MySQL Table)"]
    end

    DBP --> TCM
    TCM --> DM
    TCM -- "insert_execution_data" --> Table1
    TCM -- "insert_testcase_data" --> Table2
    Payload -- "get_params" --> DM
```

Sources: [seleniumbase/plugins/db_reporting_plugin.py:8-110](), [seleniumbase/core/testcase_manager.py:4-77](), [seleniumbase/core/create_db_tables.sql:1-30]()

---

## S3 Cloud Logging

The `S3Logging` plugin uploads test logs to Amazon S3 via `S3LoggingBucket` in `s3_manager.py`. For complete configuration instructions, see [S3 Cloud Logging](#8.4).

**S3 logging entity map**

```mermaid
graph LR
    subgraph "Code Entity Space"
        S3P["s3_logging_plugin.py\nS3Logging"]
        S3M["s3_manager.py\nS3LoggingBucket"]
        Boto["boto3.Session"]
    end

    subgraph "Cloud Space"
        Bucket["Amazon S3 Bucket\n(S3_LOG_BUCKET)"]
        Index["index.html\n(Cloud Log Index)"]
    end

    S3P -- "afterTest" --> S3M
    S3M --> Boto
    Boto -- "upload_file" --> Bucket
    S3M -- "upload_index_file" --> Index
```

Sources: [seleniumbase/plugins/s3_logging_plugin.py:1-46](), [seleniumbase/core/s3_manager.py:6-89]()

---

## Configuration Reference

| Symbol | Location | Default / Value | Effect |
|---|---|---|---|
| `Logs.LATEST` | `constants.py` | `"latest_logs"` | Name of the current-run log directory. [seleniumbase/fixtures/constants.py:90]() |
| `Logs.SAVED` | `constants.py` | `"archived_logs"` | Name of the archive directory. [seleniumbase/fixtures/constants.py:91]() |
| `Files.DOWNLOADS_FOLDER` | `constants.py` | `"downloaded_files"` | Directory for downloaded files and lockfiles. [seleniumbase/fixtures/constants.py:81]() |
| `State.PASSED` | `constants.py` | `"Passed"` | DB state for passed tests. [seleniumbase/fixtures/constants.py:495]() |
| `State.FAILED` | `constants.py` | `"Failed"` | DB state for failed tests. [seleniumbase/fixtures/constants.py:495]() |

Sources: [seleniumbase/fixtures/constants.py:76-495]()

---

# Page: Test Logging and Failure Artifacts

# Test Logging and Failure Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_logs/basic_test_info.txt](examples/example_logs/basic_test_info.txt)
- [examples/example_logs/page_source.html](examples/example_logs/page_source.html)
- [examples/example_logs/screenshot.png](examples/example_logs/screenshot.png)
- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/download_helper.py](seleniumbase/core/download_helper.py)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)

</details>



## Purpose and Scope

This document details SeleniumBase's automated logging, failure artifact capture, downloads management, and reporting infrastructure. When tests fail or encounter exceptions, SeleniumBase automatically collects diagnostic artifacts including screenshots, modified page source HTML, and structured environment metadata. This page covers the core implementation in `log_helper.py` [seleniumbase/core/log_helper.py:1-598](), downloads handling via `download_helper.py` [seleniumbase/core/download_helper.py:1-76](), log directory organization (`latest_logs/` and `archived_logs/`), and cloud integrations such as S3 and database reporting.

---

## Log Directory Structure and Downloads Management

SeleniumBase organizes test logs and downloads into dedicated directories managed by helper modules. The directory layout separates active execution artifacts from historical archives.

### Code-to-System Mapping: Log and Download Management

```mermaid
graph TB
    subgraph "Code Entity Space"
        CONST_LATEST["constants.Logs.LATEST"]
        CONST_SAVED["constants.Logs.SAVED"]
        CONST_DL["constants.Files.DOWNLOADS_FOLDER"]
        CONST_ADL["constants.Files.ARCHIVED_DOWNLOADS_FOLDER"]
        LH_SETUP["log_helper.py:log_folder_setup()"]
        DL_RESET["download_helper.py:reset_downloads_folder()"]
    end

    subgraph "System Directory Space"
        DIR_LATEST["latest_logs/"]
        DIR_ARCHIVE["archived_logs/"]
        DIR_DL["downloaded_files/"]
        DIR_ADL["archived_files/"]
    end

    CONST_LATEST --> DIR_LATEST
    CONST_SAVED --> DIR_ARCHIVE
    CONST_DL --> DIR_DL
    CONST_ADL --> DIR_ADL

    LH_SETUP -- "clears/archives" --> DIR_LATEST
    DL_RESET -- "clears/archives" --> DIR_DL
```

**Directory Lifecycle & Configuration:**

| Constant / Setting | Default Path | Lifecycle & Behavior |
|--------------------|--------------|----------------------|
| `constants.Logs.LATEST` | `"latest_logs"` | Cleared or archived at the start of a test run. Stores failure artifacts per test [seleniumbase/fixtures/constants.py:87-90](). |
| `constants.Logs.SAVED` | `"archived_logs"` | Holds timestamped historical snapshots of past test log directories [seleniumbase/fixtures/constants.py:91-92](). |
| `constants.Files.DOWNLOADS_FOLDER` | `"downloaded_files"` | Target directory for browser downloads. Reset and purged/archived at startup via `reset_downloads_folder()` [seleniumbase/core/download_helper.py:13-24](). |
| `constants.Files.ARCHIVED_DOWNLOADS_FOLDER` | `"archived_files"` | Stores historical downloads when `settings.ARCHIVE_EXISTING_DOWNLOADS` is enabled [seleniumbase/core/download_helper.py:25-37](). |

Sources: [seleniumbase/fixtures/constants.py:85-92](), [seleniumbase/core/download_helper.py:1-76]()

---

## Failure Artifact Implementation in `log_helper.py`

When a test failure occurs, SeleniumBase invokes specialized functions in `log_helper.py` to record diagnostic data [seleniumbase/core/log_helper.py:124-188]().

### Code-to-Artifact Mapping: Failure Capture

```mermaid
graph LR
    subgraph "Code Entity Space (log_helper.py)"
        FUNC_SS["log_screenshot()"]
        FUNC_PS["log_page_source()"]
        FUNC_INFO["log_test_failure_data()"]
    end

    subgraph "Artifact File Space"
        FILE_SS["screenshot.png"]
        FILE_PS["page_source.html"]
        FILE_INFO["basic_test_info.txt"]
    end

    subgraph "Configuration Space (settings.py)"
        CFG_SS["settings.SCREENSHOT_NAME"]
        CFG_PS["settings.PAGE_SOURCE_NAME"]
        CFG_INFO["settings.BASIC_INFO_NAME"]
    end

    FUNC_SS --> FILE_SS
    FUNC_PS --> FILE_PS
    FUNC_INFO --> FILE_INFO

    CFG_SS -.-> FILE_SS
    CFG_PS -.-> FILE_PS
    CFG_INFO -.-> FILE_INFO
```

### 1. Screenshot Artifact (`screenshot.png`)
The `log_screenshot()` function captures the current browser viewport [seleniumbase/core/log_helper.py:22-52](). It first queries the `body` element for a base64 screenshot (`element.screenshot_as_base64`), writing the decoded bytes to `screenshot_path` [seleniumbase/core/log_helper.py:35-40](). If an exception occurs, it falls back to `driver.get_screenshot_as_file(screenshot_path)` [seleniumbase/core/log_helper.py:48-49]().

### 2. Page Source Artifact (`page_source.html`)
The `log_page_source()` function saves the active DOM snapshot [seleniumbase/core/log_helper.py:485-497](). To ensure offline asset resolution (such as stylesheets and images), SeleniumBase injects an HTML `<base href="...">` tag containing the current live URL using `get_html_source_with_base_href()` [seleniumbase/core/log_helper.py:485-497]().

### 3. Basic Test Info Artifact (`basic_test_info.txt`)
Generated by `log_test_failure_data()`, this file contains structured metadata regarding the failure event [seleniumbase/core/log_helper.py:124-188](). An example structure is shown below:

```text
test_fail.py::FailingTests::test_find_army_of_robots_on_xkcd_desert_island
--------------------------------------------------------------------
Last Page: https://xkcd.com/731/
 Duration: 1.63s
  Browser: Chrome 108.0.5359.124
   Driver: chromedriver 108.0.5359.71
Timestamp: 1672785363  (Unix Timestamp)
     Date: Tuesday, January 3, 2023
     Time: 5:36:03 PM  (EDT, UTC-05:00)
--------------------------------------------------------------------
Traceback: ...
Exception: Message: Element {div#ARMY_OF_ROBOTS} was not present after 1 second!
```
*(Reference: [examples/example_logs/basic_test_info.txt:1-31]())*

Sources: [seleniumbase/core/log_helper.py:22-52](), [seleniumbase/core/log_helper.py:124-188](), [examples/example_logs/basic_test_info.txt:1-31]()

---

## Logging Lifecycle and Data Flow

The logging sequence is triggered automatically by framework plugins (such as `Base` in `base_plugin.py` or the pytest equivalent plugin) when a test fails or errors out.

```mermaid
sequenceDiagram
    participant Plugin as base_plugin.py
    participant LogHelper as log_helper.py
    participant Driver as WebDriver
    participant FS as File System

    Plugin->>LogHelper: log_folder_setup()
    LogHelper->>FS: Clear or archive latest_logs/
    
    Note over Plugin,Driver: Test execution fails
    
    Plugin->>LogHelper: log_screenshot(test_logpath, driver)
    LogHelper->>Driver: get_screenshot_as_base64()
    Driver-->>LogHelper: base64 payload
    LogHelper->>FS: Write screenshot.png

    Plugin->>LogHelper: log_page_source(test_logpath, driver)
    LogHelper->>Driver: page_source
    LogHelper->>LogHelper: inject <base href>
    LogHelper->>FS: Write page_source.html

    Plugin->>LogHelper: log_test_failure_data(test, path, driver, browser)
    LogHelper->>LogHelper: get_master_time() & driver versions
    LogHelper->>FS: Write basic_test_info.txt
```

### Driver Disconnection Handling and CDP Swap
If the WebDriver session disconnects unexpectedly during failure, `log_helper.py` invokes `__is_cdp_swap_needed(driver)` [seleniumbase/core/log_helper.py:17-19]() to attempt artifact retrieval via Chrome DevTools Protocol (CDP) commands before failing over.

Sources: [seleniumbase/core/log_helper.py:1-598](), [seleniumbase/plugins/base_plugin.py:1-376]()

---

## External Storage and Cloud Logging

SeleniumBase provides built-in plugins for uploading test logs to external storage backends.

### 1. S3 Cloud Logging Plugin (`s3_logging_plugin.py`)
When executing tests with `--with-s3-logging`, the `S3Logging` plugin utilizes `s3_manager.py` to upload the contents of each test's log directory to an Amazon S3 bucket [seleniumbase/plugins/s3_logging_plugin.py:25-46](). It also generates an `index.html` report linking all uploaded assets [seleniumbase/core/s3_manager.py:63-89]().

### 2. MySQL Database Reporting Plugin (`db_reporting_plugin.py`)
When running with `--with-db_reporting`, the `DBReporting` plugin records test execution metrics, statuses, and stack traces into a MySQL database via `TestcaseManager` and `DatabaseManager` [seleniumbase/plugins/db_reporting_plugin.py:79-167](), [seleniumbase/core/testcase_manager.py:4-76](), [seleniumbase/core/mysql.py:4-88](). The database schema is defined in `create_db_tables.sql` [seleniumbase/core/create_db_tables.sql:1-30](). If S3 logging is enabled concurrently, the testcase record is updated with the S3 `log_url` [seleniumbase/plugins/s3_logging_plugin.py:50-60]().

Sources: [seleniumbase/plugins/s3_logging_plugin.py:1-60](), [seleniumbase/core/s3_manager.py:1-96](), [seleniumbase/plugins/db_reporting_plugin.py:1-181](), [seleniumbase/core/testcase_manager.py:1-124](), [seleniumbase/core/mysql.py:1-88](), [seleniumbase/core/create_db_tables.sql:1-30]()

---

# Page: HTML Reports and Dashboard

# HTML Reports and Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_config.yml](_config.yml)
- [examples/ReadMe.md](examples/ReadMe.md)
- [examples/example_logs/ReadMe.md](examples/example_logs/ReadMe.md)
- [help_docs/ReadMe.md](help_docs/ReadMe.md)
- [help_docs/customizing_test_runs.md](help_docs/customizing_test_runs.md)
- [help_docs/features_list.md](help_docs/features_list.md)
- [help_docs/recorder_mode.md](help_docs/recorder_mode.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs_build/prepare.py](mkdocs_build/prepare.py)
- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)

</details>



This page documents SeleniumBase's built-in reporting and dashboard systems: the live `--dashboard`, pytest HTML reports (`--html`), JUnit XML output (`--junit-xml`), `seleniumbase/core/report_helper.py`, and the pynose `--report` flag. For per-test failure artifacts such as screenshots and `basic_test_info.txt`, see `[seleniumbase/core/log_helper.py]()`. For database-backed result storage, see `[seleniumbase/core/mysql.py]()`.

Sources: `[seleniumbase/core/report_helper.py:1-341]`, `[seleniumbase/core/log_helper.py:1-184]`

---

## Reporting Options at a Glance

| Option | Test Runner | Output File | Description |
|--------|------------|-------------|-------------|
| `--dashboard` | pytest | `dashboard.html` | Live-updating dashboard during run |
| `--dash-title=STRING` | pytest | *(modifies dashboard)* | Set title shown on dashboard |
| `--html=FILE` | pytest | specified filename | `pytest-html` styled HTML report |
| `--junit-xml=FILE` | pytest | specified filename | JUnit-compatible XML report |
| `--report` | pynose | `latest_report/automation_report.html` | Nosetest-style HTML report |
| `--show-report` | pynose | *(opens browser)* | Auto-display report after run |
| `-D dashboard` | behave | `dashboard.html` | Behave live dashboard |

Sources: `[help_docs/customizing_test_runs.md:51-56]`, `[examples/example_logs/ReadMe.md:27-122]`

---

## The SeleniumBase Dashboard

### Activation

Add `--dashboard` to any pytest command:

```zsh
pytest test_suite.py --dashboard
pytest test_suite.py --dashboard --rs --headless
pytest --headless -n8 --dashboard --html=report.html -v --rs --crumbs
```
`[help_docs/customizing_test_runs.md:51-52]()`, `[examples/ReadMe.md:141-145]()`

The dashboard is written to `dashboard.html` in the current working directory and updates automatically as tests produce results `[examples/example_logs/ReadMe.md:27-29]()`.

To set a custom title:

```zsh
pytest test_suite.py --dashboard --dash-title="Nightly Regression"
```
`[help_docs/customizing_test_runs.md:395-395]()`

For behave, the equivalent is:

```zsh
behave behave_bdd/features/ -D dashboard -D headless
```
`[examples/example_logs/ReadMe.md:111-113]()`

Sources: `[help_docs/customizing_test_runs.md:51-52]`, `[examples/ReadMe.md:141-145]`, `[examples/example_logs/ReadMe.md:27-113]`

### Live Update Mechanism

The dashboard uses two mechanisms to stay current during a test run:

1. **Meta-refresh tag**: Reloads the page every 12 seconds `[seleniumbase/fixtures/constants.py:110-110]()`.
2. **live.js**: A bundled JavaScript library written to `assets/live.js` before tests start. It polls for file changes on the server side and reloads the page when the dashboard HTML changes `[seleniumbase/fixtures/constants.py:113-113]()`.

These are configured via the `Dashboard` class in `[seleniumbase/fixtures/constants.py:106-116]()`:

| Constant | Value |
|----------|-------|
| `Dashboard.TITLE` | `"SeleniumBase Dashboard ⚪"` |
| `Dashboard.META_REFRESH_HTML` | `<meta http-equiv="refresh" content="12">` |
| `Dashboard.STYLE_CSS` | `"assets/pytest_style.css"` |
| `Dashboard.LIVE_JS` | `"assets/live.js#html"` |

Both `assets/pytest_style.css` and `assets/live.js` are generated into the working directory before the first test runs `[seleniumbase/fixtures/constants.py:109-113]()`.

Sources: `[seleniumbase/fixtures/constants.py:106-116]`

### Intermediate Data Files

The pytest plugin coordinates dashboard state through files in the `downloaded_files/` folder (defined by `constants.Files.DOWNLOADS_FOLDER`). These are defined in `[seleniumbase/fixtures/constants.py:114-116]()`:

| Constant | File Path | Purpose |
|----------|-----------|---------|
| `Dashboard.LOCKFILE` | `downloaded_files/dashboard.lock` | Mutual exclusion for concurrent writes |
| `Dashboard.DASH_JSON` | `downloaded_files/dashboard.json` | Live test result records |
| `Dashboard.DASH_PIE` | `downloaded_files/dash_pie.json` | Pie chart rendering data |

The `Dashboard` class also exposes three helper methods — `get_dash_pie_1()`, `get_dash_pie_2()`, `get_dash_pie_3()` — which load base64-encoded pie chart images from `seleniumbase/core/encoded_images.py` depending on the ratio of passed/failed tests `[seleniumbase/fixtures/constants.py:118-131]()`.

Sources: `[seleniumbase/fixtures/constants.py:114-131]`

### Hosting the Dashboard as a Web App

While tests are running, the dashboard can be served on a local port for browser viewing:

```zsh
# Terminal 1: run tests
pytest test_suite.py --dashboard

# Terminal 2: serve the dashboard
python -m http.server 1948
```
`[examples/example_logs/ReadMe.md:37-43]()`

Navigate to `http://localhost:1948/dashboard.html` to watch results update live.

Sources: `[examples/example_logs/ReadMe.md:37-43]`

---

**Dashboard data flow and execution sequence**

```mermaid
sequenceDiagram
    participant pytest_plugin as "seleniumbase/plugins/pytest_plugin.py"
    participant constants_Dashboard as "seleniumbase/fixtures/constants.py"
    participant FileSystem as "FileSystem"
    participant dashboard_html as "dashboard.html"

    pytest_plugin->>constants_Dashboard: "read Dashboard settings"
    pytest_plugin->>FileSystem: "write assets/pytest_style.css"
    pytest_plugin->>FileSystem: "write assets/live.js"
    pytest_plugin->>FileSystem: "create dashboard.html"

    loop "test execution"
        pytest_plugin->>FileSystem: "acquire DASH_LOCKFILE and update DASH_JSON"
        pytest_plugin->>FileSystem: "update DASH_PIE and rewrite dashboard.html"
        dashboard_html-->>dashboard_html: "auto-reload via meta-refresh or live.js"
    end
```

Sources: `[seleniumbase/fixtures/constants.py:106-131]`, `[seleniumbase/plugins/pytest_plugin.py:1-500]`

---

## pytest HTML Reports

### Activation

`--html` is provided by the `pytest-html` package, which is a SeleniumBase dependency:

```zsh
pytest test_suite.py --html=report.html
```
`[help_docs/customizing_test_runs.md:54-55]`, `[examples/ReadMe.md:149-153]`

The output file path is arbitrary. The report is written after the entire test suite completes.

### Combining with the Dashboard

When `--dashboard` and `--html` are both specified, SeleniumBase enriches the HTML report with the dashboard's pie chart `[examples/example_logs/ReadMe.md:65-66]()`:

```zsh
pytest test_suite.py --dashboard --html=report.html
```

If the `--html` path is set to the same file as the dashboard itself, the dashboard transitions into a full enhanced HTML report at the end of the run `[examples/example_logs/ReadMe.md:65-66]()`:

```zsh
pytest test_suite.py --dashboard --html=dashboard.html
```

### Jenkins Compatibility

Jenkins CSP settings may block inline scripts in `pytest-html` output. To fix rendering in Jenkins, run from the Jenkins Script Console:

```js
System.setProperty("hudson.model.DirectoryBrowserSupport.CSP", "")
```
`[examples/example_logs/ReadMe.md:77-81]()`

Sources: `[help_docs/customizing_test_runs.md:54-55]`, `[examples/example_logs/ReadMe.md:55-81]`

---

## JUnit XML Reports

```zsh
pytest test_suite.py --junit-xml=report.xml
```
`[help_docs/customizing_test_runs.md:121-121]`, `[examples/example_logs/ReadMe.md:85-89]`

This produces a standard JUnit XML file. Jenkins reads it natively to display structured pass/fail counts per test.

Sources: `[help_docs/customizing_test_runs.md:121-121]`, `[examples/example_logs/ReadMe.md:85-89]`

---

## pynose HTML Reports

The pynose report system is independent from the pytest system and is implemented across two modules: `seleniumbase/plugins/base_plugin.py` and `seleniumbase/core/report_helper.py`.

### Activation

```zsh
pynose test_suite.py --report
pynose test_suite.py --report --show-report
```
`[examples/example_logs/ReadMe.md:93-103]()`

`--show-report` opens the report in a browser immediately after the run completes `[seleniumbase/plugins/base_plugin.py:34-37]()`. This pauses the process until the report window is closed, so it should only be used in local development.

Sources: `[seleniumbase/plugins/base_plugin.py:20-37]`, `[examples/example_logs/ReadMe.md:93-103]`

### Plugin Lifecycle in `base_plugin.py`

The `Base` plugin class in `[seleniumbase/plugins/base_plugin.py:20-376]()` drives the pynose report flow:

| Hook | Action |
|------|--------|
| `options()` | Adds `--report` and `--show-report` to pynose `[seleniumbase/plugins/base_plugin.py:41-140]()` |
| `configure()` | Initializes reporting if `self.report` is enabled `[seleniumbase/plugins/base_plugin.py:210-213]()` |
| `finalize()` | Calls `report_helper.build_report()` to generate final HTML `[seleniumbase/plugins/base_plugin.py:270-283]()` |

Sources: `[seleniumbase/plugins/base_plugin.py:20-283]`

### `report_helper.py` Functions

`seleniumbase/core/report_helper.py` is the core module for pynose reports. It uses settings from `seleniumbase/config/settings.py` `[seleniumbase/core/report_helper.py:5-13]()`:

| Module-level variable | Source setting |
|-----------------------|---------------|
| `LATEST_REPORT_DIR` | `settings.LATEST_REPORT_DIR` |
| `ARCHIVE_DIR` | `settings.REPORT_ARCHIVE_DIR` |
| `HTML_REPORT` | `settings.HTML_REPORT` |
| `RESULTS_TABLE` | `settings.RESULTS_TABLE` |

| Function | Description |
|----------|-------------|
| `clear_out_old_report_logs()` | Clears or archives the `latest_report/` directory `[seleniumbase/core/report_helper.py:134-167]()` |
| `add_bad_page_log_file()` | Writes the results table CSV from collected test results `[seleniumbase/core/report_helper.py:169-183]()` |
| `save_test_failure_data()` | Saves failure exception and page data to text files `[seleniumbase/core/report_helper.py:34-96]()` |
| `process_failures()` | Formats failure records for reports `[seleniumbase/core/report_helper.py:99-131]()` |

Sources: `[seleniumbase/core/report_helper.py:1-183]`

---

**Pynose reporting architecture and artifact flow**

```mermaid
flowchart TD
    pynose_runner["pynose_test_execution"]
    Base["seleniumbase/plugins/base_plugin.py:Base"]
    report_helper["seleniumbase/core/report_helper.py"]
    results_table["latest_report/results_table.csv"]
    automation_report["latest_report/automation_report.html"]

    pynose_runner -->|"--report"| Base
    Base -->|"finalize()"| report_helper
    report_helper -->|"add_bad_page_log_file()"| results_table
    report_helper -->|"build_report()"| automation_report
```

Sources: `[seleniumbase/plugins/base_plugin.py:20-283]`, `[seleniumbase/core/report_helper.py:1-341]`

---

## Code Entity Map

The diagram below maps report-related modules and functions to system features:

```mermaid
flowchart LR
    subgraph PytestPipeline["pytest reporting"]
        pytest_plugin["seleniumbase/plugins/pytest_plugin.py"]
        constants["seleniumbase/fixtures/constants.py:Dashboard"]
        dashboard_html["dashboard.html"]
        pytest_html["report.html"]
    end

    subgraph PynosePipeline["pynose reporting"]
        base_plugin["seleniumbase/plugins/base_plugin.py:Base"]
        report_helper["seleniumbase/core/report_helper.py"]
        automation_report["automation_report.html"]
    end

    pytest_plugin -->|"--dashboard"| dashboard_html
    pytest_plugin -->|"--html"| pytest_html
    pytest_plugin --> constants

    base_plugin -->|"--report"| report_helper
    report_helper --> automation_report
```

Sources: `[seleniumbase/plugins/pytest_plugin.py:1-500]`, `[seleniumbase/fixtures/constants.py:106-131]`, `[seleniumbase/plugins/base_plugin.py:20-283]`, `[seleniumbase/core/report_helper.py:1-341]`

---

## Combining Options

Several combinations are common in practice:

```zsh
# Dashboard + HTML report: pie chart is embedded in report.html
pytest test_suite.py --dashboard --html=report.html

# Dashboard IS the HTML report: enhanced report on completion
pytest test_suite.py --dashboard --html=dashboard.html

# Parallel run with all reporting
pytest --headless -n8 --dashboard --html=report.html -v --rs --crumbs

# XML for CI/CD pipelines
pytest test_suite.py --junit-xml=report.xml

# pynose with auto-open report
pynose test_suite.py --report --show-report
```

Sources: `[help_docs/customizing_test_runs.md:351-436]`, `[examples/example_logs/ReadMe.md:55-90]`

---

# Page: Database Integration

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/hidden_files_info.md](help_docs/hidden_files_info.md)
- [help_docs/mysql_installation.md](help_docs/mysql_installation.md)
- [help_docs/shadow_dom.md](help_docs/shadow_dom.md)
- [help_docs/using_safari_driver.md](help_docs/using_safari_driver.md)
- [help_docs/verify_webdriver.md](help_docs/verify_webdriver.md)
- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)

</details>



This document describes the MySQL-based test result reporting system. SeleniumBase provides integration for persisting test execution metadata and outcomes to a MySQL database, enabling historical tracking and automated result analysis.

---

## Purpose and Scope

The database integration feature allows teams to:
- Persist test execution history (start time, runtime, outcomes) to a centralized MySQL database.
- Track test results across different environments (`QA`, `Staging`, `Production`, etc.).
- Capture error messages and stack traces for failed tests in a structured format.
- Associate multiple test runs with a unique execution GUID for session-level tracking.

This functionality is primarily driven by the `DBReporting` plugin `[seleniumbase/plugins/db_reporting_plugin.py:8-10]()` and the `DatabaseManager` core utility `[seleniumbase/core/mysql.py:4-5]()`.

Sources: [seleniumbase/core/mysql.py:4-5](), [seleniumbase/plugins/db_reporting_plugin.py:8-10]()

---

## Configuration and Credentials

Database connection settings are managed via configuration files and can be overridden through command-line arguments or custom settings files.

### Database Settings in settings.py

Default credentials and server information are defined in the configuration layer:

| Setting | Default Value | Description |
| :--- | :--- | :--- |
| `DB_HOST` | `"127.0.0.1"` | The hostname or IP of the MySQL server. |
| `DB_PORT` | `3306` | The port for the MySQL connection. |
| `DB_USERNAME` | `"root"` | The database user. |
| `DB_PASSWORD` | `"test"` | The password for the database user. |
| `DB_SCHEMA` | `"test_db"` | The specific database schema to use. |

Sources: [seleniumbase/core/mysql.py:27-31]()

### Settings Override Flow

The `DatabaseManager` dynamically resolves credentials during initialization, allowing for runtime overrides via settings files `[seleniumbase/core/mysql.py:32-43]()`.

```mermaid
graph TD
    A["settings.py"] -->|Default Config| C["DatabaseManager.__init__"]
    B["--settings-file"] -->|Override Path| D["settings_parser.set_settings"]
    D -->|Override Dict| C
    C -->|Connection Params| F["pymysql.connect"]
    
    subgraph "Code Entities"
    C["DatabaseManager.__init__"]
    D["settings_parser.set_settings"]
    F["pymysql.connect"]
    end
```

Sources: [seleniumbase/core/mysql.py:27-55]()

---

## Database Schema and Setup

SeleniumBase provides a SQL schema file to initialize the required tables. The schema separates execution-level metadata from individual test case results `[help_docs/mysql_installation.md:80-86]()`.

### SQL Schema: create_db_tables.sql

The file `seleniumbase/core/create_db_tables.sql` initializes:
- **`execution_data`**: Stores data about the overall test run (GUID, start time, user, total runtime).
- **`test_run_data`**: Stores data for individual tests (GUID, execution GUID reference, test address, browser, state, runtime, and error messages).

Sources: [help_docs/mysql_installation.md:80-86]()

### Initialization Example (Ubuntu/Linux)

```bash
# Start MySQL and create the database
mysql -e 'CREATE DATABASE IF NOT EXISTS test_db;' -uroot -proot
# Import the SeleniumBase schema
mysql -h 127.0.0.1 -uroot -proot test_db < seleniumbase/core/create_db_tables.sql
```

Sources: [help_docs/mysql_installation.md:12-21]()

---

## The Database Manager

The `DatabaseManager` class in `seleniumbase/core/mysql.py` serves as a wrapper for `PyMySQL` operations `[seleniumbase/core/mysql.py:4-5]()`. It handles connection initialization with automatic dependency checks, retries, query execution, and cursor management `[seleniumbase/core/mysql.py:17-88]()`.

### Key Implementation Details
- **Automatic Dependency Management**: Attempts to install `PyMySQL[rsa]` using an inter-process lock if not present `[seleniumbase/core/mysql.py:17-26]()`.
- **Connection Retries**: Implements a retry loop (3 attempts) with a `1.2s` backoff interval `[seleniumbase/core/mysql.py:44-64]`.
- **Query Execution**: Provides helper methods like `query_fetch_all`, `query_fetch_one`, and `execute_query` which handle cursor execution and connection cleanup `[seleniumbase/core/mysql.py:66-84]()`.

Sources: [seleniumbase/core/mysql.py:4-88]()

---

## DB Reporting Plugin

The `DBReporting` plugin class (`seleniumbase/plugins/db_reporting_plugin.py`) automates data flow between the test runner and the MySQL database when using test runners like `pynose` `[seleniumbase/plugins/db_reporting_plugin.py:8-10]()`.

### Data Flow and Lifecycle Hooks

The plugin intercepts test lifecycle events to record and update database entries:

1.  **`begin()`**: Generates an `execution_guid` (UUID4) and records execution start time into `execution_data` `[seleniumbase/plugins/db_reporting_plugin.py:66-77]()`.
2.  **`startTest()`**: Generates a `testcase_guid`, extracts browser and test address information, and inserts a row into `test_run_data` with state set to `UNTESTED` `[seleniumbase/plugins/db_reporting_plugin.py:79-102]()`.
3.  **Outcome Hooks (`addSuccess`, `addFailure`, `addError`, `handleError`)**: Updates test case rows with final status states (`PASSED`, `FAILED`, `BLOCKED`, `DEPRECATED`, `SKIPPED`) and execution runtimes `[seleniumbase/plugins/db_reporting_plugin.py:127-161]()`.
4.  **`finalize()`**: Computes total test execution runtime and updates the master execution record `[seleniumbase/plugins/db_reporting_plugin.py:104-110]()`.

### System Entity Map

```mermaid
sequenceDiagram
    participant P as "db_reporting_plugin.py"
    participant M as "testcase_manager.py"
    participant DB as "DatabaseManager"

    P->>P: "begin()" -> Generate execution_guid
    P->>M: "insert_execution_data()"
    M->>DB: INSERT INTO execution_data
    
    Note over P, DB: Test Execution Lifecycle
    P->>P: "startTest()" -> Generate testcase_guid
    P->>M: "insert_testcase_data()"
    M->>DB: INSERT INTO test_run_data (state = UNTESTED)
    
    P->>M: "addSuccess()" / "addFailure()"
    M->>DB: UPDATE test_run_data (state = PASSED / FAILED)
    
    P->>M: "finalize()"
    M->>DB: UPDATE execution_data (runtime)
```

Sources: [seleniumbase/plugins/db_reporting_plugin.py:66-161]()

---

## Command-Line Usage

To enable database reporting during test execution, pass the appropriate CLI flags:

| Flag | Description |
| :--- | :--- |
| `--with-db_reporting` | Activates the `DBReporting` plugin. |
| `--database_env=ENV` | Sets the target test environment (`qa`, `production`, etc.). |

**Example Command:**
```bash
pytest --with-db_reporting --database_env=qa
```

Sources: [help_docs/mysql_installation.md:23-27](), [seleniumbase/plugins/db_reporting_plugin.py:22-57]()

---

## Error Handling and Limitations

- **Transient Connection Failures**: `DatabaseManager.__init__()` retries connection attempts up to 3 times with exponential backoff `[seleniumbase/core/mysql.py:44-64]()`.
- **Skip Reason Processing**: The plugin extracts skip reasons from test instances and records them appropriately when tests are skipped or blocked `[seleniumbase/plugins/db_reporting_plugin.py:112-161]()`.

Sources: [seleniumbase/core/mysql.py:44-64](), [seleniumbase/plugins/db_reporting_plugin.py:112-161]()

---

# Page: S3 Cloud Logging

# S3 Cloud Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)

</details>



## Purpose and Scope

This document describes SeleniumBase's S3 cloud logging system, which automatically uploads test artifacts (screenshots, page source, logs) to Amazon S3 storage after test execution. This enables easy sharing of test results through publicly accessible URLs without manual file transfers.

The system is primarily designed for use with the `pynose` / `nosetests` execution engine via the `S3Logging` plugin. It integrates seamlessly with the database reporting system to link cloud-stored artifacts directly to test result records.

---

## System Architecture

The S3 logging system consists of two primary components: the `S3LoggingBucket` class that handles AWS operations and the `S3Logging` nose plugin that orchestrates uploads during test execution.

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Test Execution Layer"
        TEST["Test Execution"]
        LOG_HELPER["log_helper.py<br/>Artifact Generation"]
        TEST --> LOG_HELPER
    end
    
    subgraph "S3 Logging System"
        S3_PLUGIN["s3_logging_plugin.py<br/>S3Logging Plugin<br/>--with-s3-logging"]
        S3_MANAGER["s3_manager.py<br/>S3LoggingBucket Class"]
        S3_PLUGIN --> S3_MANAGER
    end
    
    subgraph "Configuration"
        SETTINGS["settings.py<br/>S3_LOG_BUCKET<br/>S3_BUCKET_URL<br/>S3_SELENIUM_ACCESS_KEY<br/>S3_SELENIUM_SECRET_KEY"]
        SETTINGS --> S3_MANAGER
    end
    
    subgraph "External Services"
        BOTO3["boto3 Library<br/>AWS SDK"]
        S3_BUCKET["Amazon S3 Bucket<br/>Public Read Access"]
        S3_MANAGER --> BOTO3
        BOTO3 --> S3_BUCKET
    end
    
    subgraph "Optional Integration"
        DB_PLUGIN["db_reporting_plugin.py<br/>Database Integration"]
        TESTCASE_MANAGER["testcase_manager.py<br/>TestcaseManager"]
        S3_PLUGIN --> DB_PLUGIN
        DB_PLUGIN --> TESTCASE_MANAGER
    end
    
    LOG_HELPER --> S3_PLUGIN
    
    subgraph "Log Files"
        SCREENSHOT["screenshot.png"]
        PAGE_SOURCE["page_source.html"]
        BASIC_INFO["basic_test_info.txt"]
        INDEX["index.html<br/>Generated"]
    end
    
    LOG_HELPER --> SCREENSHOT
    LOG_HELPER --> PAGE_SOURCE
    LOG_HELPER --> BASIC_INFO
    S3_PLUGIN --> INDEX
    
    SCREENSHOT --> S3_MANAGER
    PAGE_SOURCE --> S3_MANAGER
    BASIC_INFO --> S3_MANAGER
    INDEX --> S3_MANAGER
```

**Sources:** [seleniumbase/plugins/s3_logging_plugin.py:1-60](), [seleniumbase/core/s3_manager.py:1-96]()

---

## S3LoggingBucket Class

The `S3LoggingBucket` class in `s3_manager.py` provides the core AWS S3 integration functionality. It manages authentication, file uploads, and index generation.

### Initialization and Dependency Management

The class initializes a `boto3` session using credentials from `settings.py`. It uses an inter-process lock to ensure `boto3` is installed safely in multi-process environments.

```mermaid
graph LR
    INIT["S3LoggingBucket.__init__()"]
    LOCK["fasteners.InterProcessLock<br/>constants.PipInstall.FINDLOCK"]
    PIP_CHECK["Check boto3 installed"]
    PIP_INSTALL["shared_utils.pip_install('boto3')"]
    SESSION["boto3.Session<br/>aws_access_key_id<br/>aws_secret_access_key"]
    
    INIT --> LOCK
    LOCK --> PIP_CHECK
    PIP_CHECK -->|Not Installed| PIP_INSTALL
    PIP_CHECK -->|Installed| SESSION
    PIP_INSTALL --> SESSION
    SESSION --> STORE["Store self.conn<br/>self.bucket<br/>self.bucket_url"]
```

**Sources:** [seleniumbase/core/s3_manager.py:11-36](), [seleniumbase/core/s3_manager.py:18-25]()

### Key Methods

| Method | Role |
| :--- | :--- |
| `get_key(file_name)` | Creates a new S3 connection instance (`boto3.resource("s3").Object`) for the given name within the bucket. [seleniumbase/core/s3_manager.py:38-40]() |
| `upload_file(file_name, file_path)` | Uploads a file to S3 with `public-read` ACL and automatic `ContentType` detection (HTML, JPG, PNG, or Plain Text). [seleniumbase/core/s3_manager.py:46-61]() |
| `upload_index_file(...)` | Generates an `index.html` linking to all uploaded artifacts and uploads it to S3. [seleniumbase/core/s3_manager.py:63-89]() |
| `save_uploaded_file_names(files)` | Appends file names to the global `already_uploaded_files` list for tracking. [seleniumbase/core/s3_manager.py:91-96]() |

**Sources:** [seleniumbase/core/s3_manager.py:38-61](), [seleniumbase/core/s3_manager.py:63-96]()

---

## S3Logging Plugin

The `S3Logging` plugin (`s3_logging_plugin.py`) integrates S3 uploads into the `nosetests` lifecycle, specifically triggering after a test completes.

### Execution Flow

```mermaid
sequenceDiagram
    participant TEST as "Test Case"
    participant PLUGIN as "S3Logging Plugin"
    participant S3MGR as "S3LoggingBucket"
    participant UUID_GEN as "uuid.uuid4()"
    participant FS as "Local Filesystem<br/>(latest_logs/)"
    participant S3 as "Amazon S3"
    
    TEST->>PLUGIN: afterTest(test)
    PLUGIN->>PLUGIN: Extract test.test.id()
    PLUGIN->>S3MGR: Instantiate S3LoggingBucket()
    PLUGIN->>UUID_GEN: Generate unique GUID (hex)
    
    PLUGIN->>FS: os.listdir(path)
    loop For each log file
        PLUGIN->>S3MGR: upload_file(logfile_name, local_path)
        S3MGR->>S3: Put Object (ACL: public-read)
        PLUGIN->>PLUGIN: Add to uploaded_files list
    end
    
    PLUGIN->>S3MGR: save_uploaded_file_names(uploaded_files)
    PLUGIN->>S3MGR: upload_index_file(test_id, guid, path, save_data_to_logs)
    S3MGR-->>PLUGIN: Return index_file_url
    
    PLUGIN->>PLUGIN: Print log URL to console
```

**Sources:** [seleniumbase/plugins/s3_logging_plugin.py:25-46]()

---

## Database Integration

The S3 Logging system is designed to work in tandem with the `DBReporting` plugin. If a test has a `testcase_guid` (assigned by the database plugin), the S3 plugin will update the corresponding database record with the URL of the cloud logs.

### Code Entity Bridge: Logging to Database

```mermaid
graph TD
    subgraph "s3_logging_plugin.py"
        AFTER["afterTest(test)"]
        CHECK_DB{"hasattr(test.test, 'testcase_guid')"}
    end

    subgraph "testcase_manager.py"
        TM_CLASS["TestcaseManager"]
        PAYLOAD["TestcaseDataPayload"]
        UPDATE_SQL["update_testcase_log_url()"]
    end

    subgraph "mysql.py"
        DB_MGR["DatabaseManager"]
        QUERY["execute_query()"]
    end

    AFTER --> CHECK_DB
    CHECK_DB -->|True| TM_CLASS
    TM_CLASS --> PAYLOAD
    PAYLOAD --> SET_URL["payload.log_url = index_file"]
    SET_URL --> UPDATE_SQL
    UPDATE_SQL --> DB_MGR
    DB_MGR --> QUERY
```

**Sources:** [seleniumbase/plugins/s3_logging_plugin.py:48-60](), [seleniumbase/core/testcase_manager.py:70-76](), [seleniumbase/core/mysql.py:80-84]()

---

## Configuration and Settings

To use S3 Cloud Logging, the following settings must be configured in the SeleniumBase `settings.py` or an override file.

### Required Settings

| Setting Name | Purpose |
| :--- | :--- |
| `S3_LOG_BUCKET` | The name of the S3 bucket where logs are stored. [seleniumbase/core/s3_manager.py:13]() |
| `S3_BUCKET_URL` | The base URL used to construct public links to artifacts. [seleniumbase/core/s3_manager.py:14]() |
| `S3_SELENIUM_ACCESS_KEY` | AWS Access Key ID with permissions to write to the bucket. [seleniumbase/core/s3_manager.py:15]() |
| `S3_SELENIUM_SECRET_KEY` | AWS Secret Access Key. [seleniumbase/core/s3_manager.py:16]() |

**Sources:** [seleniumbase/core/s3_manager.py:13-16]()

### S3 Object Organization
Artifacts are organized in the bucket using a unique GUID per test run to prevent collisions:
`{GUID} / {TEST_ID} / {FILENAME}`

**Sources:** [seleniumbase/plugins/s3_logging_plugin.py:35-39]()

---

## Artifact Collection

The system typically uploads the following artifacts generated by `log_helper.py` and other logging plugins:

1.  **Screenshots**: Captured on failure via `log_screenshot`. [seleniumbase/core/log_helper.py:22-52]()
2.  **Page Source**: Captured on failure via `page_source` plugin.
3.  **Basic Test Info**: Metadata including browser version, driver version, and timestamp. [seleniumbase/core/log_helper.py:124-188]()
4.  **Index File**: A generated `index.html` providing a central entry point for all test artifacts. [seleniumbase/core/s3_manager.py:63-89]()

**Sources:** [seleniumbase/core/log_helper.py:22-52](), [seleniumbase/core/log_helper.py:124-188](), [seleniumbase/core/s3_manager.py:63-89](), [seleniumbase/plugins/s3_logging_plugin.py:34-42]()

---

# Page: Plugin System and Extension Points

# Plugin System and Reference Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [seleniumbase/core/create_db_tables.sql](seleniumbase/core/create_db_tables.sql)
- [seleniumbase/core/log_helper.py](seleniumbase/core/log_helper.py)
- [seleniumbase/core/mysql.py](seleniumbase/core/mysql.py)
- [seleniumbase/core/report_helper.py](seleniumbase/core/report_helper.py)
- [seleniumbase/core/s3_manager.py](seleniumbase/core/s3_manager.py)
- [seleniumbase/core/testcase_manager.py](seleniumbase/core/testcase_manager.py)
- [seleniumbase/fixtures/css_to_xpath.py](seleniumbase/fixtures/css_to_xpath.py)
- [seleniumbase/fixtures/errors.py](seleniumbase/fixtures/errors.py)
- [seleniumbase/masterqa/__init__.py](seleniumbase/masterqa/__init__.py)
- [seleniumbase/masterqa/master_qa.py](seleniumbase/masterqa/master_qa.py)
- [seleniumbase/plugins/base_plugin.py](seleniumbase/plugins/base_plugin.py)
- [seleniumbase/plugins/basic_test_info.py](seleniumbase/plugins/basic_test_info.py)
- [seleniumbase/plugins/db_reporting_plugin.py](seleniumbase/plugins/db_reporting_plugin.py)
- [seleniumbase/plugins/page_source.py](seleniumbase/plugins/page_source.py)
- [seleniumbase/plugins/s3_logging_plugin.py](seleniumbase/plugins/s3_logging_plugin.py)
- [seleniumbase/plugins/screen_shots.py](seleniumbase/plugins/screen_shots.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document details the plugin architecture and extension mechanisms of SeleniumBase. It covers integration with testing frameworks (`pytest`, `pynose`/`nose`, and `behave`), the plugin interfaces managing the test lifecycle, artifact collection, reporting extensions, and programmatic extension points via custom subclasses and context managers.

For test syntax patterns, see [Test Syntax Patterns and Formats](#5.2). For command-line execution, see [Command-Line Interface](#6). For configuration options, see [Configuration System](#3.4).

---

## Plugin Architecture Overview

SeleniumBase integrates with multiple test execution runners through dedicated plugin modules. These plugins handle command-line option registration, environment setup, teardown hooks, and post-execution reporting.

### Framework Integration Architecture
Title: Framework Integration Architecture
```mermaid
graph TB
    subgraph "Test Framework Integration"
        PYTEST["pytest"]
        NOSE["pynose / nosetests"]
        BEHAVE["behave"]
    end
    
    subgraph "Core Plugin Classes"
        PYTEST_PLUGIN["pytest_plugin.py<br/>Class: (pytest hooks)"]
        SELENIUM_PLUGIN["selenium_plugin.py<br/>Class: SeleniumBrowser"]
        BASE_PLUGIN["base_plugin.py<br/>Class: Base"]
        DB_PLUGIN["db_reporting_plugin.py<br/>Class: DBReporting"]
        S3_PLUGIN["s3_logging_plugin.py<br/>Class: S3Logging"]
    end
    
    subgraph "Context Managers"
        SB_MANAGER["sb_manager.py<br/>@contextmanager SB()"]
        DRIVER_MANAGER["driver_manager.py<br/>Class: DriverContext"]
    end
    
    subgraph "BaseCase Extension Points"
        BASECASE["BaseCase Class"]
        SETUP_OVERRIDE["setUp() override"]
        DRIVER_OVERRIDE["get_new_driver() override"]
        TEARDOWN_OVERRIDE["tearDown() override"]
    end
    
    PYTEST --> PYTEST_PLUGIN
    NOSE --> SELENIUM_PLUGIN
    NOSE --> BASE_PLUGIN
    NOSE --> DB_PLUGIN
    NOSE --> S3_PLUGIN
    
    PYTEST_PLUGIN --> BASECASE
    SELENIUM_PLUGIN --> BASECASE
    BASE_PLUGIN --> BASECASE
    DB_PLUGIN --> BASECASE
    
    SB_MANAGER --> BASECASE
    DRIVER_MANAGER -.->|"Driver only"| BASECASE
    
    BASECASE --> SETUP_OVERRIDE
    BASECASE --> DRIVER_OVERRIDE
    BASECASE --> TEARDOWN_OVERRIDE
```

**Sources:**
- [seleniumbase/plugins/base_plugin.py:20-39]()
- [seleniumbase/plugins/db_reporting_plugin.py:8-10]()
- [seleniumbase/plugins/s3_logging_plugin.py:1-20]()
- [setup.py:364]()

---

## Pytest Plugin System

The `pytest` plugin serves as the primary entry point for modern test execution in SeleniumBase. It is registered through the `pytest11` entry point in `setup.py`.

### Command-Line Option Registration

The pytest plugin registers custom options through the `pytest_addoption()` hook. These options span browser choices, execution flags (`--headless`, `--uc`), proxy settings, visual testing parameters, and reporting options.

Title: Pytest Configuration Flow
```mermaid
graph LR
    subgraph "pytest_addoption Hook"
        HOOK["pytest_plugin.py:pytest_addoption()"]
    end
    
    subgraph "Option Categories"
        BROWSER["Browser Options<br/>--browser<br/>--chrome/edge/firefox"]
        EXECUTION["Execution Modes<br/>--headless<br/>--uc (undetectable)<br/>--demo"]
        PROXY["Proxy Settings<br/>--proxy<br/>--proxy-bypass-list"]
        VISUAL["Visual Options<br/>--highlights<br/>--screenshot"]
        REPORTING["Reporting<br/>--dashboard<br/>--with-db-reporting"]
    end
    
    subgraph "Configuration Flow"
        PARSER["pytest.Parser"]
        OPTIONS["parser.addoption()"]
        SB_CONFIG["seleniumbase.config.sb_config"]
        BASECASE["BaseCase instance"]
    end
    
    HOOK --> BROWSER
    HOOK --> EXECUTION
    HOOK --> PROXY
    HOOK --> VISUAL
    HOOK --> REPORTING
    
    BROWSER --> PARSER
    EXECUTION --> PARSER
    PROXY --> PARSER
    VISUAL --> PARSER
    REPORTING --> PARSER
    
    PARSER --> OPTIONS
    OPTIONS --> SB_CONFIG
    SB_CONFIG --> BASECASE
```

**Sources:**
- [setup.py:364]()
- [seleniumbase/plugins/base_plugin.py:41-198]()

---

## Nose Plugin System

SeleniumBase provides support for `pynose` (nosetests) via a series of plugins registered under the `nose.plugins.0.10` entry point.

### The Seven Nose Plugins

| Plugin Class | Name (CLI Flag) | Purpose | File |
| :--- | :--- | :--- | :--- |
| `Base` | `testing_base` | Core options (`--env`, `--data`, `--report`) and logging setup. | [seleniumbase/plugins/base_plugin.py:20-39]() |
| `SeleniumBrowser` | `selenium` | Browser management and driver configuration. | [seleniumbase/plugins/selenium_plugin.py:1-50]() |
| `DBReporting` | `db_reporting` | Records execution results in a MySQL database. | [seleniumbase/plugins/db_reporting_plugin.py:8-10]() |
| `S3Logging` | `s3_logging` | Uploads failure logs and screenshots to Amazon S3. | [seleniumbase/plugins/s3_logging_plugin.py:1-20]() |
| `PageSource` | `page_source` | Saves page source code on test failure. | [seleniumbase/plugins/page_source.py:1-15]() |
| `Screenshot` | `screen_shots` | Captures and saves screenshots on test failure. | [seleniumbase/plugins/screen_shots.py:1-15]() |
| `BasicTestInfo` | `basic_test_info` | Records test metadata to a text file on failure. | [seleniumbase/plugins/basic_test_info.py:1-15]() |

### Nose Plugin Lifecycle Hooks

Each nose plugin inherits from `nose.plugins.Plugin` and overrides lifecycle methods. The following diagram illustrates the data flow for the `DBReporting` plugin during test execution.

Title: Nose Plugin Lifecycle (DBReporting Example)
```mermaid
graph TB
    subgraph "Nose Execution"
        START_RUN["DBReporting.begin()"]
        START_TEST["DBReporting.startTest(test)"]
        TEST_RESULT["DBReporting.addSuccess() / addFailure()"]
        FINISH_TEST["DBReporting.afterTest(test)"]
        FINISH_RUN["DBReporting.finalize(result)"]
    end
    
    subgraph "DBReporting Actions"
        DB_INIT["Insert execution record<br/>(ExecutionQueryPayload)"]
        DB_START["Insert testcase record<br/>(TestcaseDataPayload)"]
        DB_RESULT["Set State (PASSED/FAILED)<br/>(TestcaseDataPayload)"]
        DB_FINAL["Update total runtime"]
    end
    
    subgraph "Data Entities"
        TM["TestcaseManager"]
        CONN["pymysql.connect()"]
    end
    
    START_RUN --> DB_INIT
    START_TEST --> DB_START
    TEST_RESULT --> DB_RESULT
    FINISH_RUN --> DB_FINAL
    
    DB_INIT --> TM
    DB_START --> TM
    DB_RESULT --> TM
    TM --> CONN
```

**Sources:**
- [seleniumbase/plugins/db_reporting_plugin.py:66-161]()
- [seleniumbase/core/mysql.py:4-58]()
- [seleniumbase/core/testcase_manager.py:1-100]()

---

## Extension Points

### 1. BaseCase Method Overrides
Subclassing `BaseCase` and overriding framework lifecycle hooks provides a programmatic entry point for custom extensions:
*   `setUp()`: Custom initialization logic. Must call `super().setUp()` to initialize the browser driver [seleniumbase/masterqa/master_qa.py:20-23]().
*   `tearDown()`: Custom cleanup logic. Must call `super().tearDown()` to ensure proper driver termination [seleniumbase/masterqa/master_qa.py:64-73]().
*   `get_new_driver()`: Overridden to instantiate custom `WebDriver` objects while leveraging the surrounding SeleniumBase helper ecosystem.

### 2. Custom Logging and Artifacts
SeleniumBase utilizes `log_helper.py` and `report_helper.py` to capture diagnostic data when tests fail:
*   `log_test_failure_data()`: Collects browser version, driver version, duration, and exception information [seleniumbase/core/log_helper.py:124-188]().
*   `save_test_failure_data()`: Writes failure reports and stack traces to disk [seleniumbase/core/report_helper.py:34-96]().

### 3. Database and Cloud Reporting Integrations
*   MySQL Reporting (`db_reporting_plugin.py`): Uses `DatabaseManager` in `mysql.py` to log execution state and results [seleniumbase/core/mysql.py:4-84]().
*   Amazon S3 Logging (`s3_logging_plugin.py`): Uses `S3LoggingBucket` to upload artifacts from `latest_logs/` to S3 buckets [seleniumbase/core/s3_manager.py:6-96]().

**Sources:**
- [seleniumbase/masterqa/master_qa.py:20-73]()
- [seleniumbase/core/log_helper.py:124-188]()
- [seleniumbase/core/report_helper.py:34-96]()
- [seleniumbase/core/mysql.py:4-84]()
- [seleniumbase/core/s3_manager.py:6-96]()

---

## Plugin Implementation Details

### Option Parsing (`Base` Plugin)
The `Base` plugin maps command-line arguments to `sb_config` variables accessed during test execution.

| CLI Option | Destination Attribute | Default |
| :--- | :--- | :--- |
| `--env` | `sb_config.environment` | `constants.Environment.TEST` |
| `--settings-file` | `sb_config.settings_file` | `None` |
| `--archive-logs` | `sb_config.archive_logs` | `False` |

**Sources:**
- [seleniumbase/plugins/base_plugin.py:44-177]()
- [seleniumbase/fixtures/constants.py:5-31]()

### Failure Artifact Flow
When a test fails, plugins and helper modules coordinate to capture screenshots, logs, and stack traces.

Title: Failure Artifact Collection Flow
```mermaid
sequenceDiagram
    participant P as Plugin (Base/Pytest)
    participant LH as log_helper.py
    participant RH as report_helper.py
    participant D as WebDriver
    
    P->>LH: log_test_failure_data(test, path, driver, browser)
    LH->>D: get_browser_version()
    LH->>D: get_driver_name_and_version()
    LH->>LH: get_master_time()
    LH->>RH: save_test_failure_data(test, name, folder)
    RH->>RH: Write basic_test_info.txt
    P->>LH: log_screenshot(path, driver)
    LH->>D: find_element("tag name", "body").screenshot_as_base64
```

**Sources:**
- [seleniumbase/core/log_helper.py:22-51]()
- [seleniumbase/core/log_helper.py:124-210]()
- [seleniumbase/core/report_helper.py:34-78]()

### Extension via Context Managers
For standalone scripts outside of test runners, context managers provide initialization and cleanup similar to test framework lifecycle hooks:
*   `SB()`: Manages full `BaseCase` context.
*   `DriverContext()`: Manages standalone `WebDriver` instances with SeleniumBase configuration applied.

**Sources:**
- [setup.py:1-158]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



This document provides a high-level reference for all SeleniumBase methods available in the `BaseCase` class and related utility modules. Methods are organized by functional category. For deep technical details on specific methods, follow the links to child pages.

## BaseCase Method Architecture

The `BaseCase` class serves as the primary interface for all SeleniumBase test automation functionality. Methods defined in `BaseCase` delegate to specialized implementation modules such as `page_actions.py` and `js_utils.py` to interact with the underlying WebDriver instance.

```mermaid
graph TB
    subgraph "Test Layer"
        TEST["test_method()"]
    end
    
    subgraph "BaseCase API Layer"
        BC["BaseCase<br/>seleniumbase/fixtures/base_case.py"]
    end
    
    subgraph "Implementation Layer"
        PA["page_actions.py<br/>is_element_visible()"]
        JS["js_utils.py<br/>execute_script()"]
        PU["page_utils.py<br/>recalculate_selector()"]
    end
    
    subgraph "WebDriver Layer"
        DRIVER["self.driver<br/>Selenium WebDriver"]
    end
    
    TEST --> BC
    BC --> PA
    BC --> JS
    BC --> PU
    PA --> DRIVER
    JS --> DRIVER
    PU --> BC
```

Sources: `[seleniumbase/fixtures/base_case.py:105-190]`, `[seleniumbase/fixtures/page_actions.py:1-19]`, `[seleniumbase/fixtures/js_utils.py:1-14]`

## Method Signature Patterns

SeleniumBase methods follow consistent parameter conventions, typically accepting a `selector` string, an optional `by` strategy, and a `timeout` value. Selector auto-detection routines automatically normalize XPath, CSS, and link text locators via helper functions.

```mermaid
graph LR
    subgraph "Method Signature"
        METHOD["self.click(selector, by, timeout)"]
    end
    
    subgraph "Resolution & Auto-Detection"
        PU["page_utils.recalculate_selector()"]
        CSS["By.CSS_SELECTOR"]
        XP["By.XPATH"]
        LT["By.LINK_TEXT"]
    end
    
    METHOD --> PU
    PU --> CSS
    PU --> XP
    PU --> LT
```

Sources: `[seleniumbase/fixtures/base_case.py:407-680]`, `[seleniumbase/fixtures/page_utils.py:63-102]`, `[seleniumbase/fixtures/js_utils.py:108-136]`

## Navigation and Page Control

Navigation methods handle URL loading, browser history traversal, page refreshes, and window/tab management. These methods wrap standard Selenium navigation commands while integrating automatic waits and state validation.

For detailed method signatures and behavior, see [Navigation and Page Control](#9.1).

Sources: `[seleniumbase/fixtures/base_case.py:224-405]`, `[help_docs/method_summary.md:13-52]`

## Element Location and Interaction

Element interaction methods handle user actions such as clicking, double-clicking, context-clicking, dragging, and hovering. These methods incorporate built-in auto-waiting for element visibility and interactability before executing actions.

For detailed method signatures and behavior, see [Element Location and Interaction](#9.2).

Sources: `[seleniumbase/fixtures/base_case.py:407-680]`, `[seleniumbase/fixtures/page_actions.py:396-451]`

## Forms and Text Input

Form interaction methods facilitate typing text into input fields, clearing content, submitting forms, and selecting dropdown options by text, value, or index. These methods handle focus management and value updates reliably.

For detailed method signatures and behavior, see [Forms and Text Input](#9.3).

Sources: `[seleniumbase/fixtures/base_case.py:891-1117]`, `[help_docs/method_summary.md:26-37]`

## Assertions and Validations

Assertions verify expected test conditions, throwing exceptions on failure, while validation methods return boolean indicators (`True`/`False`) without stopping test execution. This section covers element presence, text visibility, attributes, and deferred assertions.

For detailed method signatures and behavior, see [Assertions and Validations](#9.4).

Sources: `[seleniumbase/fixtures/base_case.py:3062-3160]`, `[seleniumbase/fixtures/base_case.py:4178-4772]`

## Waiting and Synchronization

Waiting and synchronization utilities pause test execution until specified elements become visible, present, or clickable, or until the DOM `document.readyState` reaches `complete`. These mechanisms minimize flaky tests caused by asynchronous page loading.

For detailed method signatures and behavior, see [Waiting and Synchronization](#9.5).

Sources: `[seleniumbase/fixtures/base_case.py:3342-3409]`, `[seleniumbase/fixtures/js_utils.py:23-55]`

## CDP Mode API Reference

Chrome DevTools Protocol (CDP) Mode methods allow direct communication with the browser via low-level CDP commands, bypassing WebDriver restrictions for advanced stealth scraping, DOM inspection, and automated captcha handling.

For detailed method signatures and behavior, see [CDP Mode API Reference](#9.6).

Sources: `[seleniumbase/fixtures/base_case.py:6974-7079]`

## JavaScript Execution and Utilities

JavaScript utilities enable the execution of synchronous and asynchronous scripts, injection of external CSS and JavaScript files, element highlighting, and library activation (such as jQuery or Angular testability).

For detailed method signatures and behavior, see [JavaScript Execution and Utilities](#9.7).

Sources: `[seleniumbase/fixtures/js_utils.py:17-106]`, `[seleniumbase/fixtures/base_case.py:2065-2097]`

## Screenshots and Visual Methods

Visual capture methods capture full-page screenshots, element snapshots, and perform automated baseline image comparisons with configurable tolerance levels to detect visual regressions.

For detailed method signatures and behavior, see [Screenshots and Visual Methods](#9.8).

Sources: `[seleniumbase/fixtures/base_case.py:2724-2828]`, `[seleniumbase/core/visual_helper.py:1-111]`

## Advanced Utility Methods

Advanced utility methods cover frame and iframe switching, shadow DOM piercing, window handle management, file downloads, PDF parsing, multi-factor authentication (TOTP) generators, geolocation overrides, and proxy configuration.

For detailed method signatures and behavior, see [Advanced Utility Methods](#9.9).

Sources: `[seleniumbase/fixtures/base_case.py:2193-2722]`, `[seleniumbase/fixtures/shared_utils.py:52-77]`

---

# Page: Navigation and Page Control

# Navigation and Page Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



**Purpose**: This page documents SeleniumBase's navigation and page control methods, which enable browser navigation to URLs, page refresh operations, browser history manipulation, and metadata retrieval. These methods form the core of web automation by controlling where the browser navigates and how it synchronizes page loads across Standard Selenium, Undetectable Chrome (UC Mode), and Chrome DevTools Protocol (CDP Mode) operation modes.

For information about waiting strategies and element synchronization during navigation, see [Waiting and Synchronization](9.5). For information about window and tab management, see [Advanced Utility Methods](9.9).

---

## Overview

Navigation and page control in SeleniumBase is implemented primarily through the `BaseCase` class and supporting helper utilities. The framework provides intelligent URL handling, automatic error recovery, and seamless execution across different browser automation drivers.

**Key Navigation Methods**:
- `open(url)`: Primary navigation method with robust error handling and protocol correction. `[seleniumbase/fixtures/base_case.py:225-388]()`
- `get(url)`: Dual-purpose method for navigating to URLs or retrieving elements when given a selector. `[seleniumbase/fixtures/base_case.py:389-399]()`
- `refresh()`: Reloads the current document. `[seleniumbase/fixtures/base_case.py:1016-1025]()`
- `go_back()`: Navigates backward in browser history. `[seleniumbase/fixtures/base_case.py:1037-1043]()`
- `go_forward()`: Navigates forward in browser history. `[seleniumbase/fixtures/base_case.py:1045-1051]()`
- `open_if_not_url(url)`: Conditionally navigates if the current URL does not match the target. `[seleniumbase/fixtures/base_case.py:1062-1065]()`

Sources: `[seleniumbase/fixtures/base_case.py:225-1065]()`, `[help_docs/method_summary.md:13-52]()`

---

## Navigation Architecture

The following diagram bridges Natural Language navigation requests to the underlying Code Entity Space in SeleniumBase.

**Navigation Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ_NAV[""Navigate to URL""]
        REQ_REF[""Reload Page""]
        REQ_GET[""Get Resource / Element""]
    end

    subgraph "Code Entity Space: BaseCase API"
        OPEN[""BaseCase.open(url)<br/>[base_case.py:225]""]
        GET[""BaseCase.get(url)<br/>[base_case.py:389]""]
        REFRESH[""BaseCase.refresh()<br/>[base_case.py:1016]""]
    end
    
    subgraph "Code Entity Space: Internal Logic"
        CHECK_SCOPE[""BaseCase.__check_scope()""]
        CDP_SWAP[""shared_utils.is_cdp_swap_needed()<br/>[shared_utils.py:158]""]
        VALIDATE[""page_utils.looks_like_a_page_url()<br/>[page_utils.py:105]""]
        FIX_URL[""shared_utils.fix_url_as_needed()<br/>[shared_utils.py:138]""]
    end
    
    subgraph "Code Entity Space: Driver Layer"
        STD_DRIVER[""driver.get(url)""]
        CDP_DRIVER[""driver.cdp.open(url)""]
        UC_HANDLER[""UC Mode Logic<br/>[base_case.py:231]""]
    end
    
    REQ_NAV --> OPEN
    REQ_REF --> REFRESH
    REQ_GET --> GET
    
    GET --> |"Looks like URL"| OPEN
    GET --> |"Looks like selector"| GET_ELEM[""BaseCase.get_element()""]
    
    OPEN --> CHECK_SCOPE
    CHECK_SCOPE --> CDP_SWAP
    
    CDP_SWAP --> |"Swap Needed"| CDP_DRIVER
    CDP_SWAP --> |"UC Mode"| UC_HANDLER
    CDP_SWAP --> |"Standard"| FIX_URL
    
    FIX_URL --> VALIDATE
    VALIDATE --> STD_DRIVER
    
    REFRESH --> CDP_SWAP
    CDP_SWAP --> |"Standard"| STD_REFRESH[""driver.refresh()""]
```

Sources: `[seleniumbase/fixtures/base_case.py:225-399]()`, `[seleniumbase/fixtures/shared_utils.py:138-171]()`, `[seleniumbase/fixtures/page_utils.py:105-116]()`

---

## Primary Navigation Method: open()

The `open(url)` method serves as the primary navigation mechanism in `BaseCase`, handling protocol normalization, timeout retries, and mode switching.

### URL Validation and Processing
Before sending navigation commands to the WebDriver, SeleniumBase normalizes input via `shared_utils.fix_url_as_needed()`:

| Input Pattern | Normalization Logic | Resulting URL |
| :--- | :--- | :--- |
| `google.com` | If no colon `:` present, prepend `https://` | `https://google.com` |
| `//example.com` | If starts with `//`, prepend `https:` | `https://example.com` |
| `None` | Defaults to empty data URI | `data:,` |

Sources: `[seleniumbase/fixtures/shared_utils.py:138-145]()`, `[seleniumbase/fixtures/base_case.py:254-262]()`

### Navigation Flow Logic
1. **Scope Check**: Validates that test execution is within an active test case via `__check_scope()`. `[seleniumbase/fixtures/base_case.py:226]()`
2. **Mode Detection**: 
   - If executing in **UC Mode**, invokes stealth reconnection routines. `[seleniumbase/fixtures/base_case.py:231-247]()`
   - If **CDP Mode** is active and the underlying webdriver is disconnected, switches execution to `driver.cdp.open()`. `[seleniumbase/fixtures/base_case.py:228-230]()`
3. **Recorder Integration**: When recording mode is active, logs the navigation step. `[seleniumbase/fixtures/base_case.py:268-279]()`
4. **Error Recovery**: Wraps navigation in retry blocks to handle transient network issues and session dropouts (`ERR_CONNECTION_TIMED_OUT`, `invalid session id`). `[seleniumbase/fixtures/base_case.py:282-372]()`

Sources: `[seleniumbase/fixtures/base_case.py:225-388]()`

---

## Dual-Purpose get() Method

The `get()` method evaluates its input argument to determine whether to perform page navigation or locate a DOM element:

```python
def get(self, url):
    if self.__looks_like_a_page_url(url):
        self.open(url)
    else:
        return self.get_element(url)
```

**Detection Logic**:
A string is recognized as a page URL if it matches recognized URI schemes using `page_utils.looks_like_a_page_url()`, including `http:`, `https:`, `://`, `data:`, `file:`, `about:`, `chrome:`, and `edge:`. `[seleniumbase/fixtures/page_utils.py:105-116]()`

Sources: `[seleniumbase/fixtures/base_case.py:389-399](), [seleniumbase/fixtures/page_utils.py:105-116]()`

---

## Browser History and State Control

### Refresh Operations
The `refresh()` method (along with aliases `reload_page()`, `refresh_page()`, and `reload()`) reloads the current document `[seleniumbase/fixtures/base_case.py:1016-1025]()`. It executes `js_utils.wait_for_ready_state_complete()` to ensure DOM stability upon reload. `[seleniumbase/fixtures/js_utils.py:23-55]()`

### History Navigation
- **`go_back()`**: Moves backward in the browser's history stack. Automatically delegates to `driver.cdp.go_back()` if operating in CDP mode `[seleniumbase/fixtures/base_case.py:1037-1043]()`.
- **`go_forward()`**: Moves forward in the browser's history stack. Automatically delegates to `driver.cdp.go_forward()` if operating in CDP mode `[seleniumbase/fixtures/base_case.py:1045-1051]()`.
- **`open_if_not_url(url)`**: Navigates to `url` only if `get_current_url()` does not already match the target URL `[seleniumbase/fixtures/base_case.py:1062-1065]()`.

Sources: `[seleniumbase/fixtures/base_case.py:1016-1065]()`, `[help_docs/method_summary.md:39-55]()`

---

## Page Metadata and Source Retrieval

SeleniumBase provides methods to inspect page state and metadata:
- **`get_current_url()`**: Returns the active page URL from the driver `[seleniumbase/fixtures/base_case.py:1053-1056]()`.
- **`get_title()`**: Returns the document title (`document.title`) `[seleniumbase/fixtures/base_case.py:1058-1060]()`.
- **`get_html()`** (and alias `get_page_source()`): Returns the full HTML markup source of the current page via `driver.page_source` `[seleniumbase/fixtures/base_case.py:1071-1073]()`.

Sources: `[seleniumbase/fixtures/base_case.py:1053-1073](), [help_docs/method_summary.md:42-46]()`

---

## Ready State Synchronization

SeleniumBase ensures that navigation operations wait for the document object model to reach a stable loading state.

**Ready State Synchronization Flow**
```mermaid
graph LR
    subgraph "Browser DOM States"
        LOADING[""loading""]
        INTERACTIVE[""interactive""]
        COMPLETE[""complete""]
    end

    subgraph "Code Entity Space: js_utils.py"
        WAIT_RSC[""wait_for_ready_state_complete()<br/>[js_utils.py:23]""]
        EXEC_SCRIPT[""execute_script(driver, 'return document.readyState;')<br/>[js_utils.py:42]""]
    end

    WAIT_RSC --> EXEC_SCRIPT
    EXEC_SCRIPT --> LOADING
    LOADING --> |"Poll State"| EXEC_SCRIPT
    EXEC_SCRIPT --> INTERACTIVE
    INTERACTIVE --> |"Acceptable on Timeout"| SUCCESS[""Proceed with Test""]
    EXEC_SCRIPT --> COMPLETE
    COMPLETE --> SUCCESS
```

The `wait_for_ready_state_complete()` function polls `document.readyState`. While it waits for `"complete"`, it allows test execution to proceed if the state remains `"interactive"` after timeout expiration, preventing unnecessary failures caused by lingering background requests. `[seleniumbase/fixtures/js_utils.py:23-55]()`

Sources: `[seleniumbase/fixtures/js_utils.py:23-55]()`, `[seleniumbase/fixtures/base_case.py:373-377]()`

---

## Summary Table: Navigation API

| Method | Aliases | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| `open(url)` | `goto()`, `visit()`, `open_url()` | Navigates to URL with retry and error handling. | `[seleniumbase/fixtures/base_case.py:225]()` |
| `get(url)` | N/A | Navigates if URL, retrieves element if selector. | `[seleniumbase/fixtures/base_case.py:389]()` |
| `refresh()` | `refresh_page()`, `reload()`, `reload_page()` | Reloads current page and waits for DOM ready. | `[seleniumbase/fixtures/base_case.py:1016]()` |
| `go_back()` | N/A | Navigates backward in browser history. | `[seleniumbase/fixtures/base_case.py:1037]()` |
| `go_forward()` | N/A | Navigates forward in browser history. | `[seleniumbase/fixtures/base_case.py:1045]()` |
| `open_if_not_url(url)` | `goto_if_not_url()` | Navigates only if current URL differs. | `[seleniumbase/fixtures/base_case.py:1062]()` |
| `get_current_url()` | N/A | Returns current page URL string. | `[seleniumbase/fixtures/base_case.py:1053]()` |
| `get_title()` | `get_page_title()` | Returns page title. | `[seleniumbase/fixtures/base_case.py:1058]()` |
| `get_html()` | `get_page_source()` | Returns full HTML source markup. | `[seleniumbase/fixtures/base_case.py:1071]()` |

Sources: `[help_docs/method_summary.md:13-52]()`, `[seleniumbase/fixtures/base_case.py:225-1073]()`

---

# Page: Element Location and Interaction

# Element Location and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/nth_child_test.py](examples/nth_child_test.py)
- [examples/test_checkboxes.py](examples/test_checkboxes.py)
- [examples/test_double_click.py](examples/test_double_click.py)
- [examples/test_drag_and_drop.py](examples/test_drag_and_drop.py)
- [examples/upload_file_test.py](examples/upload_file_test.py)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



## Overview

This page documents the element location and interaction API available on the `BaseCase` class. It covers the selector system, element inspection methods, all click variants, hover, drag-and-drop, scrolling, attribute access, and visibility control.

For form text input methods (`type()`, `send_keys()`, `clear()`, etc.), see [Forms and Text Input](9.3).
For assertion methods (`assert_element()`, `assert_text()`, etc.), see [Assertions and Validations](9.4).
For explicit wait methods (`wait_for_element()`, `wait_for_text()`, etc.), see [Waiting and Synchronization](9.5).
For JavaScript execution utilities, see [JavaScript Execution and Utilities](9.7).

All methods documented here are defined in [seleniumbase/fixtures/base_case.py:106-131]() and delegate to lower-level implementations in [seleniumbase/fixtures/page_actions.py:1-19]().

Sources: [seleniumbase/fixtures/base_case.py:106-131](), [seleniumbase/fixtures/page_actions.py:1-19]()

---

## Selector Types and the `by` Parameter

Every element-targeting method accepts a `selector` string and an optional `by` parameter that specifies how to interpret the selector. The default is always `"css selector"`.

| `by` value | `By` constant | Example selector |
|---|---|---|
| `"css selector"` | `By.CSS_SELECTOR` | `"div.my-class > input#name"` |
| `"xpath"` | `By.XPATH` | `"//button[text()='Submit']"` |
| `"id"` | `By.ID` | `"submit-button"` |
| `"name"` | `By.NAME` | `"username"` |
| `"class name"` | `By.CLASS_NAME` | `"btn-primary"` |
| `"tag name"` | `By.TAG_NAME` | `"button"` |
| `"link text"` | `By.LINK_TEXT` | `"Click here"` |
| `"partial link text"` | `By.PARTIAL_LINK_TEXT` | `"Click"` |

SeleniumBase also supports its own `:contains(TEXT)` pseudo-selector, which is internally converted to an XPath expression. XPath selectors starting with `/`, `./`, or `(` are auto-detected without needing `by="xpath"` [seleniumbase/fixtures/js_utils.py:122-136]().

Sources: [seleniumbase/fixtures/page_actions.py:7-19](), [seleniumbase/fixtures/js_utils.py:108-136]()

---

## How Element Location Works

The following diagram bridges natural language specifications to code entities, showing how a `selector + by` pair travels from a `BaseCase` method down to the WebDriver API.

**Diagram: Selector resolution chain**

```mermaid
flowchart TD
    A["BaseCaseMethodCall"] --> B["BaseCase.__recalculate_selector\n(base_case.py)"]
    B --> C{"SelectorType"}
    C -->|"link_text"| D["BaseCase.click_link_text\n(base_case.py)"]
    C -->|":contains"| E["css_to_xpath.convert_css_to_xpath\n(css_to_xpath.py)"]
    C -->|"shadow_DOM"| F["BaseCase.__shadow_click\n(base_case.py)"]
    C -->|"standard"| G["page_actions.is_element_visible\n(page_actions.py)"]
    G --> H["WebDriver.find_element\n(selenium)"]
    E --> G
```

Sources: [seleniumbase/fixtures/base_case.py:401-445](), [seleniumbase/fixtures/page_actions.py:41-58](), [seleniumbase/fixtures/js_utils.py:108-136]()

---

## Element Presence and Visibility Checks

These methods are non-blocking boolean checks — they return immediately without waiting.

| Method | Returns | Description |
|---|---|---|
| `is_element_present(selector, by)` | `bool` | Element exists anywhere in the DOM (visible or hidden) [seleniumbase/fixtures/page_actions.py:41-58]() |
| `is_element_visible(selector, by)` | `bool` | Element is present **and** `is_displayed()` is `True` [seleniumbase/fixtures/page_actions.py:61-78]() |
| `is_element_clickable(selector, by)` | `bool` | Element is displayed **and** enabled [seleniumbase/fixtures/page_actions.py:81-98]() |
| `is_element_enabled(selector, by)` | `bool` | Element's `is_enabled()` is `True` [seleniumbase/fixtures/page_actions.py:101-117]() |
| `is_text_visible(text, selector, by)` | `bool` | Text substring is visible inside the element [seleniumbase/fixtures/page_actions.py:119-146]() |
| `is_exact_text_visible(text, selector, by)` | `bool` | Element text (stripped) exactly matches `text` [seleniumbase/fixtures/page_actions.py:148-179]() |
| `is_attribute_present(selector, attribute, value, by)` | `bool` | Attribute exists (optionally matching `value`) [seleniumbase/fixtures/page_actions.py:181-213]() |
| `is_checked(selector, by, timeout)` | `bool` | Checkbox or radio is checked/selected [help_docs/method_summary.md:103-105]() |

When CDP Mode is active and the WebDriver is disconnected, several of these methods route to `driver.cdp.*` equivalents via `__is_cdp_swap_needed()` [seleniumbase/fixtures/page_actions.py:51-52]().

Sources: [seleniumbase/fixtures/page_actions.py:41-213](), [help_docs/method_summary.md:53-64]()

---

## Element Finding Methods

These methods **wait** for an element to appear and return a `WebElement`. They raise an exception if the timeout is exceeded.

| Method | Alias(es) | Condition |
|---|---|---|
| `get_element(selector, by, timeout)` | `wait_for_element_present` | Present in DOM (may be hidden) [help_docs/method_summary.md:16-18]() |
| `find_element(selector, by, timeout)` | `wait_for_element_visible` | Visible on page [help_docs/method_summary.md:10]() |
| `find_elements(selector, by, limit)` | `select_all` | Returns list of all matching elements [help_docs/method_summary.md:89-91]() |
| `find_visible_elements(selector, by, limit)` | — | Returns list of all **visible** matching elements [help_docs/method_summary.md:92]() |
| `wait_for_element_clickable(selector, by, timeout)` | — | Displayed and enabled [help_docs/method_summary.md:55]() |

Sources: [seleniumbase/fixtures/page_actions.py:41-117](), [help_docs/method_summary.md:10-92]()

---

## Click Methods

### `click()`

```python
self.click(selector, by="css selector", timeout=None, delay=0, scroll=True)
```

The primary click method. It waits for the element to be visible, scrolls it into view, then performs a standard WebDriver click. Several fallback strategies (like JS click) are tried automatically on failure [seleniumbase/fixtures/base_case.py:401-673]().

**Diagram: click() internal flow in base_case.py**

```mermaid
flowchart TD
    A["BaseCase.click\n(base_case.py)"] --> B{"shared_utils.is_cdp_swap_needed\n(shared_utils.py)"}
    B -->|"Yes"| C["DriverMethods.cdp.click\n(sb_driver.py)"]
    B -->|"No"| D{"page_utils.is_link_text_selector\n(page_utils.py)"}
    D -->|"Yes"| E["BaseCase.click_link_text\n(base_case.py)"]
    D -->|"No"| F{"page_utils.is_shadow_selector"}
    F -->|"Yes"| G["BaseCase.__shadow_click\n(base_case.py)"]
    F -->|"No"| H["page_actions.wait_for_element_visible\n(page_actions.py)"]
    H --> I["BaseCase.__scroll_to_element\n(base_case.py)"]
    I --> J["BaseCase.__element_click\n(base_case.py)"]
    J -->|"Failure"| K["BaseCase.js_click\n(base_case.py)"]
    J -->|"Success"| L["js_utils.wait_for_ready_state_complete\n(js_utils.py)"]
```

Key behaviors:
- `delay` (seconds) causes a `time.sleep()` before the click [help_docs/method_summary.md:19]().
- Safari uses `innerText` or `get_attribute("innerText")` for certain visibility checks [seleniumbase/fixtures/page_actions.py:136-140]().

Sources: [seleniumbase/fixtures/base_case.py:401-673](), [seleniumbase/fixtures/page_actions.py:136-140](), [help_docs/method_summary.md:19]()

---

### `slow_click()`

```python
self.slow_click(selector, by="css selector", timeout=None)
```

Calls `click()` with a built-in delay. Intended to mimic human pacing and bypass some bot-detection heuristics [help_docs/method_summary.md:20]().

Sources: [help_docs/method_summary.md:20]()

---

### `double_click()`

```python
self.double_click(selector, by="css selector", timeout=None)
```

Waits for the element to be visible, scrolls to it, then uses `ActionChains.double_click(element).perform()` [help_docs/method_summary.md:21](). See [examples/test_double_click.py:12]() for usage.

Sources: [examples/test_double_click.py:1-15](), [help_docs/method_summary.md:21]()

---

### `context_click()`

```python
self.context_click(selector, by="css selector", timeout=None)
# Duplicate: self.right_click(selector, by="css selector", timeout=None)
```

Performs a right-click using `ActionChains.context_click(element).perform()` [help_docs/method_summary.md:22-24]().

Sources: [help_docs/method_summary.md:22-24]()

---

### `click_chain()`

```python
self.click_chain(selectors_list, by="css selector", timeout=None, spacing=0)
```

Iterates over `selectors_list` and calls `click()` on each. The `spacing` parameter adds a delay between clicks [help_docs/method_summary.md:25]().

Sources: [help_docs/method_summary.md:25]()

---

### Indexed and Conditional Click Methods

| Method | Description |
|---|---|
| `click_if_visible(selector, by, timeout)` | Clicks only if visible; no error if not [help_docs/method_summary.md:97]() |
| `click_visible_elements(selector, by, limit)` | Clicks all visible matching elements [help_docs/method_summary.md:93]() |
| `click_nth_visible_element(selector, number)` | Clicks the nth visible match (1-based) [help_docs/method_summary.md:95]() |
| `click_active_element()` | Clicks the currently focused element [help_docs/method_summary.md:98]() |
| `click_with_offset(selector, x, y)` | Clicks at pixel offset from element [help_docs/method_summary.md:99]() |

Sources: [help_docs/method_summary.md:93-102]()

---

## Hover Methods

### `hover()`

```python
self.hover(selector, by="css selector", timeout=None)
```

Moves the mouse over the element using `ActionChains.move_to_element()`. The implementation is handled in `page_actions.py` [seleniumbase/fixtures/page_actions.py:243-255]().

### `hover_and_click()`

```python
self.hover_and_click(hover_selector, click_selector, ...)
```

Hovers over the first selector, then waits for the second selector to appear and clicks it. Useful for dropdown menus [help_docs/method_summary.md:119-122]().

Sources: [seleniumbase/fixtures/page_actions.py:243-321](), [help_docs/method_summary.md:114-122]()

---

## Drag and Drop

### `drag_and_drop()`

```python
self.drag_and_drop(drag_selector, drop_selector, ...)
```

Uses `ActionChains.drag_and_drop()`. If `jquery=True`, it uses a JavaScript simulation [help_docs/method_summary.md:131-134](). See [examples/test_drag_and_drop.py:10]() for implementation.

### `drag_and_drop_with_offset()`

```python
self.drag_and_drop_with_offset(selector, x, y, ...)
```

Drags an element and drops it at a relative pixel offset `(x, y)` [help_docs/method_summary.md:135-136]().

Sources: [help_docs/method_summary.md:131-136](), [examples/test_drag_and_drop.py:1-22]()

---

## File Input

### `choose_file()`

```python
self.choose_file(selector, file_path, by="css selector", timeout=None)
```

Sends a file path string to a file `<input>` element using `element.send_keys(file_path)`. This bypasses the native OS file dialog [help_docs/method_summary.md:337]().

Sources: [examples/upload_file_test.py:1-21](), [help_docs/method_summary.md:337]()

---

## Highlight Methods

Highlight methods draw a colored box-shadow animation around an element for visual confirmation.

| Method | Description |
|---|---|
| `highlight(selector, by, loops)` | Animates a box-shadow around the element [help_docs/method_summary.md:278]() |
| `highlight_click(selector, by)` | Highlights, then clicks [help_docs/method_summary.md:280]() |
| `highlight_type(selector, text)` | Highlights, then types [help_docs/method_summary.md:281]() |

The underlying JS animation is managed by `js_utils.py` [seleniumbase/fixtures/js_utils.py:403-594]().

Sources: [seleniumbase/fixtures/js_utils.py:403-594](), [help_docs/method_summary.md:278-285]()

---

## Attribute and Property Methods

| Method | Description |
|---|---|
| `get_attribute(selector, attribute)` | Returns element attribute value [help_docs/method_summary.md:76]() |
| `set_attribute(selector, attribute, value)` | Sets attribute via JS [help_docs/method_summary.md:77]() |
| `get_property(selector, property)` | Returns element property value [help_docs/method_summary.md:85]() |
| `get_text(selector)` | Returns visible text of element [help_docs/method_summary.md:75]() |
| `get_value(selector)` | Returns the `value` attribute [help_docs/method_summary.md:154]() |

Sources: [help_docs/method_summary.md:75-88](), [seleniumbase/fixtures/page_actions.py:134-142]()

---

## CDP Mode Interaction

When CDP Mode is active and the driver is disconnected, SeleniumBase automatically routes calls to the CDP implementation to maintain "Stealth Mode" [seleniumbase/fixtures/shared_utils.py:158-171]().

**Diagram: CDP swap decision at call time**

```mermaid
flowchart TD
    A["UserActionInvocation"] --> B["shared_utils.is_cdp_swap_needed\n(shared_utils.py)"]
    B -->|"True"| C["DriverMethods.cdp.click\n(sb_driver.py)"]
    B -->|"False"| D["page_actions.wait_for_element_visible\n(page_actions.py)"]
    D --> E["WebDriver.click\n(selenium)"]
```

Sources: [seleniumbase/fixtures/shared_utils.py:158-171](), [seleniumbase/fixtures/page_actions.py:51-53](), [seleniumbase/fixtures/js_utils.py:17-20]()

---

# Page: Forms and Text Input

# Forms and Text Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/swag_labs_user_tests.py](examples/swag_labs_user_tests.py)
- [examples/test_login.py](examples/test_login.py)
- [examples/test_swag_labs.py](examples/test_swag_labs.py)
- [examples/xpath_test.py](examples/xpath_test.py)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



## Purpose and Scope

This page documents SeleniumBase methods for interacting with form elements, including text fields, textareas, dropdown menus, file inputs, and form submission. These methods provide robust, auto-waiting behaviors that handle common web automation challenges like element visibility, staleness, and timing issues.

For navigation and page control methods, see **9.1 Navigation and Page Control**. For element location and clicking, see **9.2 Element Location and Interaction**. For JavaScript-based text manipulation, see **9.7 JavaScript Execution and Utilities**.

Sources: [seleniumbase/fixtures/base_case.py:851-1232](), [help_docs/method_summary.md:26-38]()

---

## Text Input Methods Overview

SeleniumBase provides multiple methods for entering text into form fields, each with specific use cases:

| Method | Primary Use Case | Clears Field First | Submits on `\n` |
|--------|------------------|-------------------|-----------------|
| `type()` | Standard text entry | ✅ Yes | ✅ Yes |
| `send_keys()` | Append text without clearing | ❌ No | ✅ Yes |
| `press_keys()` | Send raw key sequences | ❌ No | Depends on keys |
| `clear()` | Clear field contents | N/A | ❌ No |

Sources: [seleniumbase/fixtures/base_case.py:851-1232](), [help_docs/method_summary.md:26-38]()

---

## Code Architecture for Text Input

The `type()` method and its variants exist in multiple layers. While `BaseCase` provides the primary user API, the underlying logic is often shared with `page_actions.py` and `sb_driver.py`.

**Architecture of text input across code layers:**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BC["BaseCase.type(selector, text)\nbase_case.py:851"]
        BCS["BaseCase.send_keys(selector, text)\nbase_case.py:1009"]
    end
    subgraph "CodeEntitySpace"
        PA_UT["page_actions.update_text()\npage_actions.py"]
        PA_WFE["page_actions.wait_for_element_visible()\npage_actions.py:454"]
    end
    subgraph "WebDriverLayer"
        WEC["WebElement.clear()"]
        WESK["WebElement.send_keys()"]
        WESB["WebElement.submit()"]
    end

    BC -->|"wait + clear + send_keys"| PA_WFE
    BC --> WEC
    BC --> WESK
    BC -->|"if text ends with \\n"| WESB
    BCS --> PA_WFE
    BCS --> WESK
```

Sources: [seleniumbase/fixtures/base_case.py:851-1088](), [seleniumbase/fixtures/page_actions.py:454-534]()

---

## Standard Text Input with `type()`

### Method Signature

```python
self.type(selector, text, by="css selector", timeout=None)
```

**Aliases:** `update_text()`, `input()`, `fill()`, `write()` [help_docs/method_summary.md:27-31]().

### Behavior

The `type()` method performs a complete text entry sequence:

1. **Wait for visibility** — calls `page_actions.wait_for_element_visible()` [seleniumbase/fixtures/base_case.py:953]().
2. **Scroll to element** — calls `self.__scroll_to_element(element)` [seleniumbase/fixtures/base_case.py:958]().
3. **Clear existing text** — calls `element.clear()` on the `WebElement` [seleniumbase/fixtures/base_case.py:960]().
4. **Type new text** — calls `element.send_keys(text)` [seleniumbase/fixtures/base_case.py:963]().
5. **Submit if ends with `\n`** — calls `element.submit()` if the last character is a newline [seleniumbase/fixtures/base_case.py:966-967]().

**`BaseCase.type()` execution flow:**

```mermaid
graph TB
    T["BaseCase.type(selector, text)"]
    CDP["__is_cdp_swap_needed()?"]
    CDPT["cdp.type(selector, text)"]
    WFV["page_actions.wait_for_element_visible()"]
    CLR["WebElement.clear()"]
    SNK["WebElement.send_keys(text)"]
    NL["text ends with '\\n'?"]
    SUB["WebElement.submit()"]
    RSC["wait_for_ready_state_complete()"]

    T --> CDP
    CDP -->|"yes"| CDPT
    CDP -->|"no"| WFV
    WFV --> CLR
    CLR --> SNK
    SNK --> NL
    NL -->|"yes"| SUB
    NL -->|"no"| RSC
    SUB --> RSC
```

Sources: [seleniumbase/fixtures/base_case.py:851-1007](), [seleniumbase/fixtures/page_actions.py:454-534]()

---

## Appending Text with `send_keys()`

### Method Signature

```python
self.send_keys(selector, text, by="css selector", timeout=None)
```

**Aliases:** `add_text()` [help_docs/method_summary.md:34]().

### Behavior

Unlike `type()`, `send_keys()` does **not** clear the field first [seleniumbase/fixtures/base_case.py:1009](). It appends text to existing content. This is useful for simulating incremental user typing or adding to pre-filled fields.

Sources: [seleniumbase/fixtures/base_case.py:1009-1088](), [help_docs/method_summary.md:32-34]()

---

## Raw Key Input with `press_keys()`

### Method Signature

```python
self.press_keys(selector, text, by="css selector", timeout=None)
```

### Behavior

Sends raw key sequences to an element without clearing first. It accepts special keys from `selenium.webdriver.common.keys.Keys` [seleniumbase/fixtures/base_case.py:1090]().

```python
from selenium.webdriver.common.keys import Keys
self.press_keys("#field", Keys.CONTROL + "a")
self.press_keys("#field", Keys.BACKSPACE)
```

Sources: [seleniumbase/fixtures/base_case.py:1090-1182](), [help_docs/method_summary.md:35]()

---

## Dropdown Selection Methods

### Overview

SeleniumBase wraps the Selenium `Select` class to provide simplified dropdown interaction. Each method automatically waits for the element to be visible before acting.

**Dropdown selection method dispatch:**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SBT["select_option_by_text()"]
        SBI["select_option_by_index()"]
        SBV["select_option_by_value()"]
    end
    subgraph "CodeEntitySpace"
        BC_SBT["DriverMethods.select_option_by_text()\nsb_driver.py:88"]
        BC_SBI["DriverMethods.select_option_by_index()\nsb_driver.py:107"]
        BC_SBV["DriverMethods.select_option_by_value()\nsb_driver.py:126"]
        SEL_UI["selenium.webdriver.support.ui.Select"]
    end

    SBT --> BC_SBT
    SBI --> BC_SBI
    SBV --> BC_SBV
    BC_SBT --> SEL_UI
    BC_SBI --> SEL_UI
    BC_SBV --> SEL_UI
```

Sources: [seleniumbase/core/sb_driver.py:44-144](), [help_docs/method_summary.md:137-142]()

### Selection Variants

1. **`select_option_by_text(selector, text)`**: Selects by the visible text of the `<option>` [seleniumbase/core/sb_driver.py:88]().
2. **`select_option_by_index(selector, index)`**: Selects by the 0-based index [seleniumbase/core/sb_driver.py:107]().
3. **`select_option_by_value(selector, value)`**: Selects by the HTML `value` attribute [seleniumbase/core/sb_driver.py:126]().

Sources: [seleniumbase/core/sb_driver.py:44-144](), [help_docs/method_summary.md:137-142]()

---

## Direct Value Manipulation

### `set_value()` and JavaScript Updates

For scenarios where standard WebDriver `send_keys` fails (e.g., hidden fields or complex React components), SeleniumBase provides JavaScript-based alternatives.

*   **`set_value(selector, value)`**: Sets the `value` property of an element directly via JavaScript [seleniumbase/fixtures/base_case.py:7951]().
*   **`js_update_text(selector, text)`**: Similar to `set_value`, but specifically intended for text inputs [seleniumbase/fixtures/base_case.py:8021]().
*   **`jquery_update_text(selector, text)`**: Uses jQuery to set the value, which can trigger specific event listeners that standard JS property sets might miss [seleniumbase/fixtures/base_case.py:8104]().

Sources: [seleniumbase/fixtures/base_case.py:7951-8161](), [help_docs/method_summary.md:392-400]()

---

## Checkbox and Radio Button Interaction

### Checking and Unchecking

SeleniumBase provides state-aware methods for checkboxes and radio buttons:

*   **`is_checked(selector)`**: Returns `True` if the element is selected/checked [seleniumbase/fixtures/base_case.py:2128]().
*   **`check_if_unchecked(selector)`**: Clicks the element only if it is not currently checked [seleniumbase/fixtures/base_case.py:2163]().
*   **`uncheck_if_checked(selector)`**: Clicks the element only if it is currently checked [seleniumbase/fixtures/base_case.py:2182]().

Sources: [seleniumbase/fixtures/base_case.py:2128-2198](), [help_docs/method_summary.md:103-111]()

---

## Retrieving Form Values

### `get_value()`

To retrieve the current text or value from an input field, use `get_value()`:

```python
val = self.get_value("#myInput")
```

This method first waits for the element to be visible and then retrieves the `value` property [seleniumbase/fixtures/base_case.py:8163-8216]().

Sources: [seleniumbase/fixtures/base_case.py:8163-8216](), [help_docs/method_summary.md:401]()

---

## File Upload

### `choose_file()`

The `choose_file()` method is used to interact with `<input type="file">` elements. It takes a local file path and sends it to the element [seleniumbase/fixtures/base_case.py:7127]().

```python
self.choose_file("#upload", "/path/to/file.txt")
```

Sources: [seleniumbase/fixtures/base_case.py:7127-7188](), [help_docs/method_summary.md:337]()

---

# Page: Assertions and Validations

# Assertions and Validations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/test_console_logging.py](examples/test_console_logging.py)
- [examples/test_contains_selector.py](examples/test_contains_selector.py)
- [examples/test_cycle_elements.py](examples/test_cycle_elements.py)
- [examples/test_deferred_asserts.py](examples/test_deferred_asserts.py)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



This page is a reference for all assertion and validation methods available in `BaseCase`. It covers boolean state checks, hard (immediate) assertions, and the deferred (soft) assertion system.

For information about waiting for elements to appear before asserting, see [Waiting and Synchronization](#9.5). For the full deferred assertion architecture, see [Deferred Assertions](#3.5). For CDP Mode equivalents, see [CDP Mode API Reference](#9.6).

---

## Overview

SeleniumBase provides three categories of assertion primitives:

| Category | Prefix | Behavior on Failure |
|---|---|---|
| Boolean checks | `is_` | Returns `False`; never raises |
| Hard assertions | `assert_` | Raises immediately; test fails |
| Deferred assertions | `deferred_assert_` | Collects failure; test continues |

All three categories delegate to lower-level implementations in `seleniumbase/fixtures/page_actions.py` and call auto-wait loops before performing any check.

Sources: [seleniumbase/fixtures/base_case.py:10-33](), [seleniumbase/fixtures/page_actions.py:1-50]()

---

## Architecture

**Diagram: Assertion Method Layers**

```mermaid
flowchart TD
    test["Test Code\n(BaseCase subclass)"]

    subgraph base_case["seleniumbase/fixtures/base_case.py"]
        is_methods["is_element_present()\nis_element_visible()\nis_text_visible()\nis_exact_text_visible()\nis_attribute_present()\nis_non_empty_text_visible()"]
        assert_methods["assert_element()\nassert_element_present()\nassert_text()\nassert_exact_text()\nassert_title()\nassert_url()\nassert_attribute()"]
        deferred_methods["deferred_assert_element()\ndeferred_assert_text()\ndeferred_assert_exact_text()\nprocess_deferred_asserts()"]
    end

    subgraph page_actions["seleniumbase/fixtures/page_actions.py"]
        pa_is["is_element_present()\nis_element_visible()\nis_text_visible()"]
        pa_wait["wait_for_element_present()\nwait_for_element_visible()\nwait_for_text_visible()\nwait_for_exact_text_visible()"]
        pa_assert["assert_element_visible()\nassert_element_present()\nassert_text()\nassert_exact_text()"]
    end

    deferred_store["__deferred_assert_failures\n(list, in BaseCase instance)"]

    test --> is_methods
    test --> assert_methods
    test --> deferred_methods

    is_methods --> pa_is
    assert_methods --> pa_wait
    assert_methods --> pa_assert
    deferred_methods --> pa_wait
    deferred_methods --> deferred_store
```

Sources: [seleniumbase/fixtures/base_case.py:106-157](), [seleniumbase/fixtures/page_actions.py:41-240]()

---

## Boolean State Checks

These methods return `True` or `False` and never raise an exception. They are safe to use in conditionals.

**Diagram: `is_*` Methods to `page_actions.py` Functions**

```mermaid
flowchart LR
    subgraph base_case["BaseCase (base_case.py)"]
        b1["is_element_present(selector, by)"]
        b2["is_element_visible(selector, by)"]
        b3["is_element_clickable(selector, by)"]
        b4["is_element_enabled(selector, by)"]
        b5["is_text_visible(text, selector, by)"]
        b6["is_exact_text_visible(text, selector, by)"]
        b7["is_attribute_present(selector, attribute, value, by)"]
        b8["is_non_empty_text_visible(selector, by)"]
    end

    subgraph page_actions["page_actions.py"]
        p1["is_element_present()"]
        p2["is_element_visible()"]
        p3["is_element_clickable()"]
        p4["is_element_enabled()"]
        p5["is_text_visible()"]
        p6["is_exact_text_visible()"]
        p7["is_attribute_present()"]
        p8["is_non_empty_text_visible()"]
    end

    b1 --> p1
    b2 --> p2
    b3 --> p3
    b4 --> p4
    b5 --> p5
    b6 --> p6
    b7 --> p7
    b8 --> p8
```

### Method Signatures

| Method | Default selector | Returns |
|---|---|---|
| `is_element_present(selector, by="css selector")` | — | `bool` |
| `is_element_visible(selector, by="css selector")` | — | `bool` |
| `is_element_clickable(selector, by="css selector")` | — | `bool` |
| `is_element_enabled(selector, by="css selector")` | — | `bool` |
| `is_text_visible(text, selector="html", by="css selector")` | `"html"` | `bool` |
| `is_exact_text_visible(text, selector="html", by="css selector")` | `"html"` | `bool` |
| `is_attribute_present(selector, attribute, value=None, by="css selector")` | — | `bool` |
| `is_non_empty_text_visible(selector="html", by="css selector")` | `"html"` | `bool` |

### Semantics

- **`is_element_present`** — The element exists anywhere in the DOM (visible or not). Uses `driver.find_element()`. [seleniumbase/fixtures/page_actions.py:41-58]()
- **`is_element_visible`** — The element exists and `element.is_displayed()` is `True`. [seleniumbase/fixtures/page_actions.py:61-78]()
- **`is_element_clickable`** — The element is displayed **and** enabled. [seleniumbase/fixtures/page_actions.py:81-98]()
- **`is_element_enabled`** — `element.is_enabled()` is `True`; does not check visibility. [seleniumbase/fixtures/page_actions.py:101-116]()
- **`is_text_visible`** — The given `text` string is a **substring** of the element's visible text. For `input` or `textarea`, it checks the `value` property. [seleniumbase/fixtures/page_actions.py:119-145]()
- **`is_exact_text_visible`** — After stripping leading/trailing whitespace, the element text **equals** `text`. [seleniumbase/fixtures/page_actions.py:148-178]()
- **`is_attribute_present`** — The element has the named attribute; if `value` is provided, the attribute value must also match. [seleniumbase/fixtures/page_actions.py:181-213]()
- **`is_non_empty_text_visible`** — The element has visible text that is non-empty after stripping. [seleniumbase/fixtures/page_actions.py:216-240]()

**Additional boolean checks available on `BaseCase`:**

| Method | Returns |
|---|---|
| `is_link_text_visible(link_text)` | `bool` |
| `is_partial_link_text_visible(partial_link_text)` | `bool` |
| `is_link_text_present(link_text)` | `bool` |
| `is_checked(selector, by, timeout)` | `bool` |
| `is_alert_present()` | `bool` |

Sources: [seleniumbase/fixtures/page_actions.py:41-240](), [help_docs/method_summary.md:53-112]()

---

## Hard Assertions

Hard assertions raise an exception immediately when the condition is not met. The test stops at the point of failure.

### Element Assertions

| Method | Checks |
|---|---|
| `assert_element(selector, by, timeout)` | Element is **visible** within `timeout` seconds |
| `assert_element_present(selector, by, timeout)` | Element is in the **DOM** (may be hidden) |
| `assert_element_not_visible(selector, by, timeout)` | Element is **not visible** |
| `assert_element_absent(selector, by, timeout)` | Element is **not in the DOM** |

`assert_element` is an alias for `assert_element_visible`. Both delegate to polling logic that waits until the element appears or the timeout elapses. [help_docs/method_summary.md:528-540]()

### Text Assertions

| Method | Checks |
|---|---|
| `assert_text(text, selector, by, timeout)` | `text` is a **substring** of the element's visible text |
| `assert_exact_text(text, selector, by, timeout)` | The element's visible text **equals** `text` (after stripping) |
| `assert_text_not_visible(text, selector, by, timeout)` | `text` substring is **not visible** |
| `assert_non_empty_text(selector, by, timeout)` | Element has any non-empty visible text |
| `assert_link_text(link_text, timeout)` | Link with exact text is visible |

`assert_text` checks `text in element.text`. For `input` and `textarea` elements, it uses the element's `value` property instead. [help_docs/method_summary.md:550-565]()

### URL and Title Assertions

| Method | Checks |
|---|---|
| `assert_url(url)` | Current URL **equals** `url` exactly |
| `assert_url_contains(substring)` | Current URL **contains** `substring` |
| `assert_title(title)` | Page title **equals** `title` |
| `assert_title_contains(substring)` | Page title **contains** `substring` |

[help_docs/method_summary.md:595-602]()

### Attribute Assertions

| Method | Checks |
|---|---|
| `assert_attribute(selector, attribute, value, by, timeout)` | Element has attribute; if `value` given, value must match |

[help_docs/method_summary.md:575-578]()

### General-Purpose Assertions

These wrap Python's `unittest.TestCase` assertion methods:

| Method | Equivalent |
|---|---|
| `assert_true(expr, msg)` | `unittest.assertTrue()` |
| `assert_false(expr, msg)` | `unittest.assertFalse()` |
| `assert_equal(first, second, msg)` | `unittest.assertEqual()` |
| `assert_not_equal(first, second, msg)` | `unittest.assertNotEqual()` |
| `assert_in(first, second, msg)` | `unittest.assertIn()` |
| `assert_not_in(first, second, msg)` | `unittest.assertNotIn()` |

[help_docs/method_summary.md:610-620]()

Sources: [help_docs/method_summary.md:528-620](), [seleniumbase/fixtures/base_case.py:10-33]()

---

## Deferred (Soft) Assertions

Deferred assertions collect failures without stopping the test. All failures are reported together when `process_deferred_asserts()` is called.

**Diagram: Deferred Assertion Lifecycle**

```mermaid
sequenceDiagram
    participant T as "Test Method"
    participant BC as "BaseCase\n(base_case.py)"
    participant PA as "page_actions.py"
    participant Store as "__deferred_assert_failures\n(list)"

    T->>BC: "deferred_assert_element(selector)"
    BC->>PA: "is_element_visible()"
    alt "Element found"
        PA-->>BC: "True"
        BC->>BC: "increment __deferred_assert_count"
    else "Timeout/Not found"
        PA-->>BC: "False"
        BC->>Store: "append failure message + screenshot"
    end

    T->>BC: "process_deferred_asserts()"
    BC->>Store: "read all failures"
    alt "Failures exist"
        BC-->>T: "raise AssertionError with all messages"
    else "No failures"
        BC-->>T: "return"
    end
```

### Deferred Assertion Methods

| Method | Mirrors |
|---|---|
| `deferred_assert_element(selector, by, timeout)` | `assert_element()` |
| `deferred_assert_text(text, selector, by, timeout)` | `assert_text()` |
| `deferred_assert_exact_text(text, selector, by, timeout)` | `assert_exact_text()` |
| `process_deferred_asserts()` | Flushes all collected failures |

The failure collection is stored in `self.__deferred_assert_failures` (a list) and the count in `self.__deferred_assert_count`, both initialized in `__initialize_variables()`. [seleniumbase/fixtures/base_case.py:156-157]()

`process_deferred_asserts()` reads the list and raises a single `AssertionError` with all messages concatenated. [examples/test_deferred_asserts.py:11-23]()

Sources: [seleniumbase/fixtures/base_case.py:156-157](), [help_docs/method_summary.md:640-670](), [examples/test_deferred_asserts.py:1-23]()

---

## Selector and `by` Parameter

All assertion and boolean-check methods accept the same `selector` and `by` pattern. The default selector type is `"css selector"`.

| `by` value | Selenium constant | Example selector |
|---|---|---|
| `"css selector"` | `By.CSS_SELECTOR` | `"div.myclass"` |
| `"id"` | `By.ID` | `"submit-btn"` |
| `"name"` | `By.NAME` | `"username"` |
| `"xpath"` | `By.XPATH` | `"//button[@type='submit']"` |
| `"link text"` | `By.LINK_TEXT` | `"Click here"` |

SeleniumBase also auto-detects XPath if the selector starts with `/`, `./`, or `(`. [seleniumbase/fixtures/js_utils.py:120-127]()

Special CSS pseudo-selectors like `:contains("text")` are supported. These are converted to XPath or handled via jQuery if activated. [examples/test_contains_selector.py:1-13]()

Sources: [seleniumbase/fixtures/page_actions.py:7-19](), [seleniumbase/fixtures/js_utils.py:108-136]()

---

## Error Handling and Console Logs

When an assertion fails, SeleniumBase captures the state of the browser to assist in debugging. This includes screenshots and page source. [seleniumbase/fixtures/base_case.py:133-147]()

Tests can also assert against browser console logs to ensure no JavaScript errors occurred during the session. [examples/test_console_logging.py:7-15]()

Sources: [seleniumbase/fixtures/base_case.py:133-147](), [examples/test_console_logging.py:1-15]()

---

# Page: Waiting and Synchronization

# Waiting and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



## Purpose and Scope

This page documents SeleniumBase's wait and timing mechanisms (`wait_for_element()`, `wait_for_text()`, `wait_for_ready_state_complete()`, `sleep()`, and implicit/explicit wait structures). These synchronization utilities poll application conditions dynamically before executing actions, preventing race conditions, eliminating hard-coded delays, and ensuring tests remain robust across varying network conditions and hardware profiles.

**Related Pages:**
- For element interaction methods incorporating implicit waits, see page 9.2 (`[help_docs/method_summary.md:19-140]()`)
- For validation and assertion methods that incorporate waits, see page 9.4 (`[help_docs/method_summary.md:1-809]()`)
- For navigation triggers and page loads, see page 9.1 (`[help_docs/method_summary.md:13-55]()`)

Sources: `[seleniumbase/fixtures/base_case.py:1-200]()`, `[seleniumbase/fixtures/page_actions.py:1-40]()`

---

## System Overview

SeleniumBase relies on a custom polling architecture rather than standard static waits. When a test requests an element or text state, the framework repeatedly evaluates the condition at short intervals until success or until the designated timeout expires (`[seleniumbase/fixtures/page_actions.py:396-534]()`).

The execution stack is partitioned into three functional tiers:
1. **API Layer (`BaseCase`)**: Exposes consumer-facing wrapper methods (`self.wait_for_element()`, `self.wait_for_text()`) `[seleniumbase/fixtures/base_case.py:165-195]()`.
2. **Polling Layer (`page_actions.py`)**: Implements exception-shielded validation loops checking element presence, visibility, clickability, and attribute values `[seleniumbase/fixtures/page_actions.py:41-145]()`.
3. **Scripting/DOM Layer (`js_utils.py`)**: Executes low-level JavaScript evaluations for document readiness states, AngularJS asynchronous stability, and jQuery active status `[seleniumbase/fixtures/js_utils.py:17-173]()`.

Sources: `[seleniumbase/fixtures/base_case.py:165-195]()`, `[seleniumbase/fixtures/page_actions.py:41-145]()`, `[seleniumbase/fixtures/js_utils.py:17-173]()`

---

## Wait Method Architecture

The following diagram illustrates the execution flow when a test invokes a high-level wait method, traversing through `BaseCase`, `page_actions`, and lower-level execution primitives:

```mermaid
graph TB
    subgraph TestCodeLayer["Test Code Layer"]
        TestCode["self.wait_for_element(selector)"]
    end
    
    subgraph BaseCaseLayer["BaseCase Methods"]
        BaseWFE["BaseCase.wait_for_element() in base_case.py"]
    end
    
    subgraph PageActionsLayer["Page Actions Module"]
        PA_WEV["page_actions.wait_for_element_visible() in page_actions.py"]
    end
    
    subgraph PollingImplementation["Polling Loop"]
        PollingCode["while loop with time.sleep(0.1)"]
    end
    
    subgraph WebDriverAPI["Selenium WebDriver API"]
        FindElement["driver.find_element(by, value)"]
    end
    
    TestCode --> BaseWFE
    BaseWFE --> PA_WEV
    PA_WEV --> PollingCode
    PollingCode --> FindElement
```

Sources: `[seleniumbase/fixtures/base_case.py:165-195]`, `[seleniumbase/fixtures/page_actions.py:396-534]()`

---

## Wait Method Categories

### Element Presence and Visibility Waits

SeleniumBase provides specialized methods to evaluate element states in the DOM:

| Method Name | Functional Purpose | Default Timeout | Source File |
| :--- | :--- | :--- | :--- |
| `wait_for_element_present()` | Verifies presence in the DOM tree | `LARGE_TIMEOUT` | `[seleniumbase/fixtures/page_actions.py:396-452]()` |
| `wait_for_element_visible()` | Verifies element is rendered and visible | `LARGE_TIMEOUT` | `[seleniumbase/fixtures/page_actions.py:454-534]()` |
| `wait_for_element()` | Primary alias for visibility checking | `LARGE_TIMEOUT` | `[seleniumbase/fixtures/base_case.py:165-166]()` |
| `wait_for_element_clickable()` | Verifies element is visible and enabled | `LARGE_TIMEOUT` | `[seleniumbase/fixtures/page_actions.py:81-99]()` |

Sources: `[seleniumbase/fixtures/page_actions.py:81-99]`, `[seleniumbase/fixtures/page_actions.py:396-534]`, `[seleniumbase/fixtures/base_case.py:165-166]()`

### Text Content Waits

Text-based synchronization methods confirm when dynamic data renders on web pages:

| Method Name | Description | Match Criterion |
| :--- | :--- | :--- |
| `wait_for_text()` | Waits for substring text match within a selector | Substring contained in element text `[seleniumbase/fixtures/page_actions.py:536-645]()` |
| `wait_for_exact_text()` | Waits for exact text match (stripping whitespace) | `text.strip() == element_text.strip()` `[seleniumbase/fixtures/page_actions.py:536-645]()` |
| `wait_for_non_empty_text()` | Waits until target element contains any text content | Non-zero length string property |

Sources: `[seleniumbase/fixtures/page_actions.py:536-645]()`

### Page Readiness and Framework Waits

JavaScript execution utilities guarantee complete DOM initialization and framework stability:

| Method Name | Implementation Target | File Reference |
| :--- | :--- | :--- |
| `wait_for_ready_state_complete()` | Polls `document.readyState == "complete"` | `[seleniumbase/fixtures/js_utils.py:23-55]()` |
| `wait_for_angularjs()` | Polls AngularJS testability and active requests | `[seleniumbase/fixtures/js_utils.py:71-110]()` |
| `wait_for_jquery_active()` | Confirms jQuery is bound and active | `[seleniumbase/fixtures/js_utils.py:159-173]()` |

Sources: `[seleniumbase/fixtures/js_utils.py:23-173]()`

---

## Timeout Configuration System

SeleniumBase resolves timeout boundaries using configuration settings defined centrally and modified via runtime multipliers.

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        NL_LT["Large Timeout (10s)"]
        NL_ST["Small Timeout (7s)"]
        NL_MT["Mini Timeout (3s)"]
    end
    
    subgraph CodeEntity["Code Entity Space"]
        S_LT["settings.LARGE_TIMEOUT in settings.py"]
        S_ST["settings.SMALL_TIMEOUT in settings.py"]
        S_MT["settings.MINI_TIMEOUT in settings.py"]
        BC_TM["BaseCase.timeout_multiplier"]
    end
    
    NL_LT --> S_LT
    NL_ST --> S_ST
    NL_MT --> S_MT
    S_LT --> BC_TM
    S_ST --> BC_TM
```

### Timeout Constants and Multipliers
- **`LARGE_TIMEOUT`**: Default 10 seconds, used for element and visibility waits (`[seleniumbase/config/settings.py:10-15]()`).
- **`SMALL_TIMEOUT`**: Default 7 seconds, applied to standard interactions like clicks (`[seleniumbase/config/settings.py:10-15]()`).
- **`MINI_TIMEOUT`**: Default 3 seconds, utilized for quick presence checks (`[seleniumbase/config/settings.py:10-15]()`).
- **`timeout_multiplier`**: Dynamically scales all timeouts globally or per test when executing on slower CI infrastructure (`[seleniumbase/fixtures/base_case.py:406-410]()`).

Sources: `[seleniumbase/config/settings.py:10-15]()`, `[seleniumbase/fixtures/base_case.py:406-410]()`

---

## Polling Mechanism and Implementation

Wait functions operate via high-frequency polling loops running at 10 checks per second (`0.1s` sleep intervals).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Check["Poll until condition becomes true or timeout expires"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Loop["page_actions.py polling loop"]
        CE_Sleep["time.sleep(0.1)"]
        CE_Eval["driver.find_element() / execute_script()"]
        CE_Ex["TimeoutException / StaleElementReferenceException"]
    end
    
    NL_Check --> CE_Loop
    CE_Loop --> CE_Eval
    CE_Eval -->|Condition Met| ReturnSuccess["Return WebElement / True"]
    CE_Eval -->|Exception Raised| CE_Sleep
    CE_Sleep --> CE_Loop
    CE_Loop -->|Time >= stop_ms| CE_Ex
```

### Core Polling Loop Implementation
```python
# Conceptual representation from page_actions.py
start_ms = time.time() * 1000.0
stop_ms = start_ms + (timeout * 1000.0)
for x in range(int(timeout * 10)):
    try:
        element = driver.find_element(by=by, value=selector)
        if element.is_displayed():
            return element
    except Exception:
        pass
    now_ms = time.time() * 1000.0
    if now_ms >= stop_ms:
        break
    time.sleep(0.1)
```

Sources: `[seleniumbase/fixtures/page_actions.py:420-433]`, `[seleniumbase/fixtures/js_utils.py:36-54]()`

---

## Wait Integration with Actions

High-level user actions in `BaseCase` (such as `click()`, `type()`, and `hover()`) automatically invoke synchronization helpers before executing commands against the DOM.

### Synchronization Steps in `click()`
1. **Selector Resolution**: Translates custom selectors and shorthand formats via `page_utils.recalculate_selector()` (`[seleniumbase/fixtures/page_utils.py:63-102]()`).
2. **Visibility Check**: Invokes `page_actions.wait_for_element_visible()` to guarantee render completion (`[seleniumbase/fixtures/page_actions.py:454-534]()`).
3. **Viewport Adjustment**: Automatically scrolls the target element into view (`[seleniumbase/fixtures/base_case.py:600-610]()`).
4. **Stale Element Retry**: Catches `StaleElementReferenceException`, re-synchronizes the DOM state, and retries the action (`[seleniumbase/fixtures/base_case.py:488-498]()`).

Sources: `[seleniumbase/fixtures/base_case.py:400-680]`, `[seleniumbase/fixtures/page_actions.py:454-534]`, `[seleniumbase/fixtures/page_utils.py:63-102]()`

---

## Special Wait Behaviors

### Undetectable (UC) and CDP Mode Synchronization
When running in UC Mode or Chrome DevTools Protocol (CDP) Mode, standard WebDriver socket commands can occasionally drop or require reconnection. 
- **CDP Swap Detection**: `shared_utils.is_cdp_swap_needed()` intercepts disconnected driver states and routes calls through native CDP evaluation methods (`[seleniumbase/fixtures/shared_utils.py:158-171]()`).
- **Automatic Reconnection**: `page_actions._reconnect_if_disconnected()` restores communication before evaluation checks (`[seleniumbase/fixtures/page_actions.py:91-98]()`).

### Stale Element Recovery
Dynamic web frameworks frequently destroy and recreate DOM elements during asynchronous AJAX callbacks. SeleniumBase encapsulates interactions inside robust try/except blocks that automatically re-query stale references (`[seleniumbase/fixtures/base_case.py:488-498]()`).

Sources: `[seleniumbase/fixtures/shared_utils.py:158-171]`, `[seleniumbase/fixtures/page_actions.py:91-98]`, `[seleniumbase/fixtures/base_case.py:488-498]()`

---

## Method Reference Summary

| Method Signature | Core Behavioral Summary | Source Location |
| :--- | :--- | :--- |
| `wait_for_element(selector, by="css selector", timeout=None)` | Polls until an element is visible on the page. | `[seleniumbase/fixtures/base_case.py:165-195]()` |
| `wait_for_text(text, selector="body", by="css selector", timeout=None)` | Polls until specific text substring appears in selector. | `[seleniumbase/fixtures/base_case.py:165-195]()` |
| `wait_for_ready_state_complete(timeout=settings.LARGE_TIMEOUT)` | Waits until `document.readyState == "complete"`. | `[seleniumbase/fixtures/js_utils.py:23-55]()` |
| `sleep(seconds)` | Executes a standard unmanaged thread sleep delay. | `[seleniumbase/fixtures/base_case.py:165-195]()` |

Sources: `[help_docs/method_summary.md:19-140]`, `[seleniumbase/fixtures/base_case.py:165-195]`, `[seleniumbase/fixtures/js_utils.py:23-55]()`

---

# Page: CDP Mode API Reference

# CDP Mode API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/ReadMe.md](examples/cdp_mode/ReadMe.md)
- [examples/cdp_mode/raw_cdp_extended.py](examples/cdp_mode/raw_cdp_extended.py)
- [examples/cdp_mode/raw_cdp_login.py](examples/cdp_mode/raw_cdp_login.py)
- [examples/cdp_mode/raw_cdp_methods.py](examples/cdp_mode/raw_cdp_methods.py)
- [examples/cdp_mode/raw_demo_site.py](examples/cdp_mode/raw_demo_site.py)
- [examples/cdp_mode/raw_drag_and_drop.py](examples/cdp_mode/raw_drag_and_drop.py)
- [examples/cdp_mode/raw_lesfurets.py](examples/cdp_mode/raw_lesfurets.py)
- [help_docs/cdp_mode_methods.md](help_docs/cdp_mode_methods.md)
- [seleniumbase/core/detect_b_ver.py](seleniumbase/core/detect_b_ver.py)
- [seleniumbase/core/sb_cdp.py](seleniumbase/core/sb_cdp.py)
- [seleniumbase/undetected/__init__.py](seleniumbase/undetected/__init__.py)
- [seleniumbase/undetected/cdp_driver/browser.py](seleniumbase/undetected/cdp_driver/browser.py)
- [seleniumbase/undetected/cdp_driver/cdp_util.py](seleniumbase/undetected/cdp_driver/cdp_util.py)
- [seleniumbase/undetected/cdp_driver/config.py](seleniumbase/undetected/cdp_driver/config.py)
- [seleniumbase/undetected/cdp_driver/connection.py](seleniumbase/undetected/cdp_driver/connection.py)
- [seleniumbase/undetected/cdp_driver/element.py](seleniumbase/undetected/cdp_driver/element.py)
- [seleniumbase/undetected/cdp_driver/tab.py](seleniumbase/undetected/cdp_driver/tab.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for the CDP Mode API in SeleniumBase, implemented primarily in `seleniumbase/core/sb_cdp.py` and supported by the `seleniumbase/undetected/cdp_driver` package (`browser.py`, `tab.py`, `element.py`, `connection.py`, `config.py`) [seleniumbase/core/sb_cdp.py:1-24](), [seleniumbase/undetected/cdp_driver/browser.py:1-31](). CDP Mode leverages the Chrome DevTools Protocol (CDP) via `mycdp` to control the browser directly, providing powerful stealth automation capabilities that bypass traditional Selenium WebDriver detection [examples/cdp_mode/ReadMe.md:1-28]().

**Scope**: This document details the `CDPMethods` class structure, initialization patterns, element location and selection APIs, interaction and input methods, CAPTCHA handling mechanisms, element-level synchronous wrappers, and underlying connection architectures.

---

## CDP Methods Class and Architecture

The `CDPMethods` class (`seleniumbase/core/sb_cdp.py`) acts as the synchronous wrapper interface translating SeleniumBase-style automation calls into asynchronous operations executed by `cdp_driver` (`Browser`, `Tab`, `Element`, and `Connection`) [seleniumbase/core/sb_cdp.py:22-29]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_INIT["Initialize CDP Mode / Pure CDP"]
        NL_NAV["Navigate and Interact"]
        NL_ELEM["Find and Modify Elements"]
    end

    subgraph "Code Entity Space"
        SB_CDP["seleniumbase/core/sb_cdp.py<br/>class CDPMethods"]
        BROWSER["seleniumbase/undetected/cdp_driver/browser.py<br/>class Browser"]
        TAB["seleniumbase/undetected/cdp_driver/tab.py<br/>class Tab"]
        ELEM["seleniumbase/undetected/cdp_driver/element.py<br/>class Element"]
        CONN["seleniumbase/undetected/cdp_driver/connection.py<br/>class Connection"]
    end

    NL_INIT -->|sb_cdp.Chrome() / activate_cdp_mode()| SB_CDP
    SB_CDP -->|Wraps event loop & page| TAB
    SB_CDP -->|Creates instance| BROWSER
    NL_NAV -->|tab.send()| TAB
    NL_ELEM -->|query_selector / find| ELEM
    TAB --> CONN
    ELEM --> TAB

    classDef codeStyle fill:none,stroke:#000,stroke-width:2px;
    class SB_CDP,BROWSER,TAB,ELEM,CONN codeStyle;
```

**Sources**: [seleniumbase/core/sb_cdp.py:22-46](), [seleniumbase/undetected/cdp_driver/browser.py:77-110](), [seleniumbase/undetected/cdp_driver/tab.py:27-142]()

---

## Initialization and Lifecycle Management

CDP Mode can be initialized either as a subset of UC Mode via `sb.activate_cdp_mode()` or directly via Pure CDP Mode using `sb_cdp.Chrome()` [examples/cdp_mode/ReadMe.md:33-122]().

### Initialization Sequence

```mermaid
sequenceDiagram
    participant User as User Script
    participant ChromeMod as sb_cdp.py (Chrome)
    participant BrowserMod as browser.py (Browser)
    participant TabMod as tab.py (Tab)
    participant CDP as Chrome DevTools Protocol

    User->>ChromeMod: sb_cdp.Chrome(incognito=True, fast=True)
    ChromeMod->>BrowserMod: await Browser.create(config)
    BrowserMod->>CDP: Launch browser process & open WebSocket
    CDP-->>BrowserMod: WebSocket Debugger Connected
    BrowserMod-->>ChromeMod: Return Browser & main_tab
    ChromeMod-->>User: Return CDPMethods instance (sb)
    
    User->>ChromeMod: sb.goto(url)
    ChromeMod->>TabMod: await self.page.get(url)
    TabMod->>CDP: cdp.page.navigate(url=url)
    CDP-->>TabMod: Navigation Complete
```

**Sources**: [examples/cdp_mode/ReadMe.md:33-47](), [seleniumbase/undetected/cdp_driver/browser.py:108-146]()

---

## Navigation and Page Control API

The `CDPMethods` class provides robust methods for navigating pages, reloading, managing history, and handling window/tab states [help_docs/cdp_mode_methods.md:10-22, 43-46, 88-102]().

| Method Signature | Description | Implementation Source |
|------------------|-------------|-----------------------|
| `get(url, **kwargs)` | Navigate to URL (aliases: `open()`, `goto()`) | [seleniumbase/core/sb_cdp.py:143-177]() |
| `reload(ignore_cache=False, ...)` | Reload the current page | [help_docs/cdp_mode_methods.md:13-14]() |
| `go_back()` / `go_forward()` | Navigate browser history | [help_docs/cdp_mode_methods.md:43-44]() |
| `get_current_url()` / `get_title()` | Retrieve page metadata | [help_docs/cdp_mode_methods.md:104-105]() |
| `get_page_source(include_shadow_dom=True)` | Get full DOM HTML string | [help_docs/cdp_mode_methods.md:108]() |

**Sources**: [seleniumbase/core/sb_cdp.py:143-177](), [help_docs/cdp_mode_methods.md:10-22, 43-46, 88-102]()

---

## Element Location and Selection API

Elements in CDP mode are located using CSS selectors, XPath expressions (which get automatically converted to CSS via `__convert_to_css_if_xpath`), or text content matching [seleniumbase/core/sb_cdp.py:70-76](), [seleniumbase/undetected/cdp_driver/tab.py:65-100]().

### Element Discovery Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        FIND_TXT["Find Element by Text"]
        FIND_CSS["Select by CSS Selector"]
        FIND_XP["Find Element by XPath"]
    end

    subgraph "Code Entity Space"
        F_ELM["sb_cdp.py<br/>find_element(selector)"]
        CONV["sb_cdp.py<br/>__convert_to_css_if_xpath()"]
        TAB_SEL["tab.py<br/>Tab.select(selector)<br/>Tab.find(text)"]
        ELEM_CLS["element.py<br/>class Element"]
    end

    FIND_TXT -->|Calls| F_ELM
    FIND_CSS -->|Calls| F_ELM
    FIND_XP -->|Calls| CONV
    CONV -->|Passes CSS| F_ELM
    F_ELM -->|Delegates to| TAB_SEL
    TAB_SEL -->|Returns Node| ELEM_CLS

    classDef codeStyle fill:none,stroke:#000,stroke-width:2px;
    class F_ELM,CONV,TAB_SEL,ELEM_CLS codeStyle;
```

| Method Signature | Description |
|------------------|-------------|
| `find_element(selector, best_match=False, timeout=None)` | Locates a single element matching CSS/XPath/Text |
| `find_all(selector, timeout=None)` | Returns all matching `Element` objects |
| `find_element_by_text(text, tag_name=None, timeout=None)` | Locates an element by its text content |
| `select(selector, timeout=None)` | CSS selector-based element retrieval |

**Sources**: [seleniumbase/core/sb_cdp.py:70-76](), [help_docs/cdp_mode_methods.md:24-33](), [seleniumbase/undetected/cdp_driver/tab.py:65-100]()

---

## Interaction, Input, and Click API

CDP Mode provides fine-grained control over user interactions, supporting protocol-level clicks, simulated mouse events, and physical OS-level GUI clicks via PyAutoGUI [examples/cdp_mode/ReadMe.md:95-112](), [help_docs/cdp_mode_methods.md:34-42, 76-84]().

| Category | Method Signature | Behavior / Mechanism |
|----------|------------------|----------------------|
| **Click** | `click(selector, timeout=None, scroll=True)` | CDP-based standard click |
| **Mouse** | `mouse_click(selector, timeout=None, scroll=True)` | Dispatches mouse down/up protocol events |
| **GUI** | `gui_click_element(selector, timeframe=0.27)` | Physical OS click using PyAutoGUI coordinates |
| **Input** | `type(selector, text, timeout=None)` | Clears input and inserts text rapidly |
| **Input** | `press_keys(selector, text, timeout=None)` | Types text character-by-character with human-like delays |
| **Form** | `set_value(selector, text, timeout=None)` | Sets DOM element `.value` directly via JS/CDP runtime |

**Sources**: [help_docs/cdp_mode_methods.md:34-42, 76-84](), [examples/cdp_mode/ReadMe.md:95-112]()

---

## CAPTCHA and Advanced Stealth Helpers

To combat advanced anti-bot protections (Cloudflare Turnstile, reCAPTCHA, hCaptcha), CDP mode supplies automated puzzle solvers and fallback GUI routines [examples/cdp_mode/ReadMe.md:64-83]().

- `solve_captcha()`: Automatically detects active CAPTCHA challenges on the page, interacts with frames/checkboxes, and waits for successful verification [examples/cdp_mode/ReadMe.md:64-80]().
- `click_captcha()`: Directly targets CAPTCHA widget checkboxes using CDP element resolution [help_docs/cdp_mode_methods.md:147]().
- `gui_click_captcha()`: Uses visual bounding box extraction combined with PyAutoGUI to physically click elusive challenge boxes [help_docs/cdp_mode_methods.md:154]().

**Sources**: [help_docs/cdp_mode_methods.md:146-154](), [examples/cdp_mode/ReadMe.md:64-83]()

---

## Element-Level Wrapped Sync Methods

When an element is returned by search methods, `__add_sync_methods()` decorates the `Element` instance (`seleniumbase/core/sb_cdp.py`) with synchronous helper methods mirroring the main `sb` API [seleniumbase/core/sb_cdp.py:78-141]().

| Element Method | Wrapped Operation |
|----------------|-------------------|
| `element.click()` | `self.__click(element)` [seleniumbase/core/sb_cdp.py:82]() |
| `element.gui_click(*args, **kwargs)` | `self.__gui_click(element, *args, **kwargs)` [seleniumbase/core/sb_cdp.py:87]() |
| `element.flash()` | `self.__flash(element)` [seleniumbase/core/sb_cdp.py:83]() |
| `element.type(text)` | `self.__type(element, text)` [seleniumbase/core/sb_cdp.py:132]() |
| `element.get_attribute(attr)` | `self.__get_attribute(element, attr)` [seleniumbase/core/sb_cdp.py:136]() |
| `element.scroll_into_view()` | `self.__scroll_into_view(element)` [seleniumbase/core/sb_cdp.py:122]() |

**Sources**: [seleniumbase/core/sb_cdp.py:78-141](), [seleniumbase/undetected/cdp_driver/element.py:50-120]()

---

## Session, Cookie, and Connection Utilities

CDP Mode exposes direct control over browser cookies, local storage, remote debugging ports, and WebSocket endpoints [help_docs/cdp_mode_methods.md:16-22, 51-55, 111-114]().

- Cookie Management: `get_all_cookies()`, `set_all_cookies()`, `save_cookies()`, `load_cookies()`, and `clear_cookies()` [help_docs/cdp_mode_methods.md:51-55].
- Remote Debugging: `get_rd_host()`, `get_rd_port()`, `get_rd_url()`, and `get_websocket_url()` retrieve connection details for external debugging or inspection [help_docs/cdp_mode_methods.md:17-22].
- Local/Session Storage: `get_local_storage_item(key)`, `set_local_storage_item(key, value)` [help_docs/cdp_mode_methods.md:113-114, 141-142].

**Sources**: [help_docs/cdp_mode_methods.md:16-22, 51-55, 111-114, 141-142](), [seleniumbase/core/sb_cdp.py:1-40]()

---

# Page: JavaScript Execution and Utilities

# JavaScript Execution and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [help_docs/how_it_works.md](help_docs/how_it_works.md)
- [help_docs/install.md](help_docs/install.md)
- [help_docs/js_package_manager.md](help_docs/js_package_manager.md)
- [help_docs/locale_codes.md](help_docs/locale_codes.md)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



This page documents SeleniumBase's JavaScript execution methods and utilities for interacting with browser JavaScript contexts. These methods enable direct JavaScript execution, jQuery integration, page state management, element highlighting, and dynamic CSS/JS injection.

For browser automation actions using Selenium WebDriver, see [9.2 Element Location and Interaction](). For CDP Mode JavaScript execution, see [9.6 CDP Mode API Reference](). For screenshot and visual methods, see [9.8 Screenshots and Visual Methods]().

---

## Overview and Architecture

SeleniumBase provides a comprehensive JavaScript execution layer through `js_utils.py` and wrapper methods in `BaseCase`.

### JavaScript Execution Flow
The following diagram illustrates how a call from a test class flows through the framework to the browser, including the logic for switching between Standard Selenium and CDP Mode.

Title: JavaScript Execution Data Flow
```mermaid
graph TB
    subgraph "BaseCase_Methods" [BaseCase Class]
        EC["execute_script()"]
        EAS["execute_async_script()"]
        SEC["safe_execute_script()"]
        AQ["activate_jquery()"]
        JSC["js_click()"]
        JQC["jquery_click()"]
    end
    
    subgraph "js_utils_Core" [js_utils.py]
        EXEC["execute_script(driver, script)"]
        EXEC_ASYNC["execute_async_script(driver, script)"]
        SAFE_EXEC["safe_execute_script(driver, script)"]
        ACT_JQ["activate_jquery(driver)"]
    end
    
    subgraph "Execution_Engine" [Driver / Protocol]
        WD_EXEC["driver.execute_script()"]
        CDP_EVAL["driver.cdp.evaluate()"]
        SWAP_CHECK["shared_utils.is_cdp_swap_needed()"]
    end
    
    subgraph "Page_State" [State Management]
        RSC["wait_for_ready_state_complete()"]
        ANG["wait_for_angularjs()"]
        JQ_WAIT["wait_for_jquery_active()"]
    end
    
    EC --> EXEC
    EAS --> EXEC_ASYNC
    SEC --> SAFE_EXEC
    AQ --> ACT_JQ
    
    EXEC --> SWAP_CHECK
    SWAP_CHECK -->|CDP Mode| CDP_EVAL
    SWAP_CHECK -->|Standard| WD_EXEC
    
    SAFE_EXEC --> ACT_JQ
    SAFE_EXEC --> EXEC
    
    ACT_JQ --> JQ_WAIT
    
    JSC --> EXEC
    JQC --> SAFE_EXEC
```
Sources: [seleniumbase/fixtures/js_utils.py:17-21](), [seleniumbase/fixtures/base_case.py:84-84](), [seleniumbase/fixtures/shared_utils.py:158-172]()

---

## Core JavaScript Execution Methods

### execute_script()
The primary method for executing JavaScript in the browser context. It automatically handles routing between standard WebDriver and CDP Mode based on the driver's current state [seleniumbase/fixtures/js_utils.py:17-21]().

**Method Signature:**
`self.execute_script(script, *args, **kwargs)` [seleniumbase/fixtures/base_case.py:9950-9950]()

| Component | File Location | Description |
|-----------|---------------|-------------|
| BaseCase wrapper | [seleniumbase/fixtures/base_case.py:9950-9989]() | Public API with scope and timeout checking |
| Core executor | [seleniumbase/fixtures/js_utils.py:17-21]() | Routes to `driver.execute_script` or `driver.cdp.evaluate` |
| CDP swap check | [seleniumbase/fixtures/shared_utils.py:158-172]() | Determines if CDP execution is required |

Sources: [seleniumbase/fixtures/js_utils.py:17-21](), [seleniumbase/fixtures/base_case.py:9950-9989](), [help_docs/method_summary.md:148-148]()

### execute_async_script()
Executes asynchronous JavaScript. It sets the script timeout before execution [seleniumbase/fixtures/js_utils.py:58-64]().

**Implementation:**
- Sets script timeout via `driver.set_script_timeout(timeout)` [seleniumbase/fixtures/js_utils.py:60-60]().
- Executes via `driver.execute_async_script(script)` [seleniumbase/fixtures/js_utils.py:62-62]().

Sources: [seleniumbase/fixtures/js_utils.py:58-65](), [seleniumbase/fixtures/base_case.py:9991-10017]()

### safe_execute_script()
A robust wrapper that attempts to execute a script and, upon failure, tries to activate jQuery before retrying [seleniumbase/fixtures/js_utils.py:292-314]().

Title: Safe Execution Retry Logic
```mermaid
graph LR
    START["safe_execute_script()"]
    TRY["Try execute_script()"]
    SUCCESS["Return Result"]
    CATCH["Catch Exception"]
    CHECK_CDP["Is CDP Mode?"]
    ACTIVATE["activate_jquery()"]
    RETRY["Retry execute_script()"]
    
    START --> TRY
    TRY -->|Success| SUCCESS
    TRY -->|Exception| CATCH
    CATCH --> CHECK_CDP
    CHECK_CDP -->|Yes| SUCCESS
    CHECK_CDP -->|No| ACTIVATE
    ACTIVATE --> RETRY
    RETRY --> SUCCESS
```
Sources: [seleniumbase/fixtures/js_utils.py:292-314](), [seleniumbase/fixtures/base_case.py:10019-10035]()

---

## jQuery Integration

SeleniumBase features deep jQuery integration, including automatic loading from CDNs if jQuery is missing from the target site [seleniumbase/fixtures/js_utils.py:198-233]().

### jQuery Activation Logic
Title: jQuery Activation Workflow
```mermaid
graph TB
    subgraph "Detection_Logic" [Detection]
        IS_JQ["is_jquery_activated()"]
        CHECK["execute_script('jQuery(html);')"]
    end
    
    subgraph "Activation_Logic" [Activation]
        ACT["activate_jquery()"]
        ADD_LINK["add_js_link(constants.JQuery.MIN_JS)"]
        WAIT["wait_for_jquery_active()"]
    end
    
    subgraph "Error_Handling" [Error Handling]
        CSP_CHECK["Check Logs for CSP Violations"]
        RAISE["raise_unable_to_load_jquery_exception()"]
    end
    
    IS_JQ --> CHECK
    CHECK -->|Missing| ACT
    ACT --> ADD_LINK
    ADD_LINK --> WAIT
    WAIT -->|Timeout| CSP_CHECK
    CSP_CHECK --> RAISE
```
Sources: [seleniumbase/fixtures/js_utils.py:147-233](), [seleniumbase/fixtures/constants.py:1-200]()

### jQuery-Based Actions
- **jquery_click()**: Uses jQuery selectors to perform clicks [seleniumbase/fixtures/base_case.py:3972-4030]().
- **jquery_update_text()**: Updates element text or values via jQuery, specifically handling `input` and `textarea` tags differently [seleniumbase/fixtures/base_case.py:17083-17149]().

---

## Page Ready State and Waiting Utilities

### Document Ready State
`wait_for_ready_state_complete()` polls `document.readyState` until it returns `"complete"` [seleniumbase/fixtures/js_utils.py:23-56]().

| Setting | Default | Purpose |
|---------|---------|---------|
| `WAIT_FOR_RSC_ON_PAGE_LOADS` | `True` | Automatically wait after `open()` [seleniumbase/config/settings.py:73-73]() |
| `SKIP_JS_WAITS` | `False` | Globally disable JS-based synchronization [seleniumbase/config/settings.py:79-79]() |

### AngularJS Synchronization
`wait_for_angularjs()` detects Angular and waits for the application to become stable using the `angular.getTestability` API or the injector fallback [seleniumbase/fixtures/js_utils.py:67-106]().

Sources: [seleniumbase/fixtures/js_utils.py:23-106](), [seleniumbase/config/settings.py:73-80]()

---

## Element Highlighting

SeleniumBase provides multiple ways to highlight elements during test execution, primarily by manipulating the CSS `box-shadow` property [seleniumbase/fixtures/js_utils.py:403-673]().

### Highlighting Implementation
Title: Highlighting Logic Flow
```mermaid
graph TB
    subgraph "API_Layer" [BaseCase API]
        HL["highlight()"]
        HL_IF["highlight_if_visible()"]
    end
    
    subgraph "JS_Logic" [js_utils.py]
        HL_JS["highlight_with_js()"]
        HL_EL_JS["highlight_element_with_js()"]
    end
    
    subgraph "Visual_Cycle" [Animation Cycle]
        GET_BS["Store Original box-shadow"]
        SET_BS["Cycle: Red/Purple/Blue/Green/Yellow"]
        RESTORE["Restore Original box-shadow"]
    end
    
    HL --> HL_JS
    HL_JS --> GET_BS
    GET_BS --> SET_BS
    SET_BS --> RESTORE
```
Sources: [seleniumbase/fixtures/js_utils.py:425-673](), [seleniumbase/fixtures/base_case.py:8337-8430]()

---

## CSS and JavaScript Injection

Methods are provided to dynamically modify the DOM by injecting styles or scripts [seleniumbase/fixtures/js_utils.py:675-802]().

| Method | Role | Implementation |
|--------|------|----------------|
| `add_css_link()` | Inject external CSS | Creates `<link rel="stylesheet">` [seleniumbase/fixtures/js_utils.py:675-697]() |
| `add_css_style()` | Inject raw CSS | Creates `<style>` tag [seleniumbase/fixtures/js_utils.py:699-718]() |
| `add_js_link()` | Inject external JS | Creates `<script src="...">` [seleniumbase/fixtures/js_utils.py:720-750]() |
| `add_js_code()` | Inject raw JS | Creates `<script>` tag [seleniumbase/fixtures/js_utils.py:768-779]() |
| `set_text_content()` | Set element text | Sets `textContent` property [seleniumbase/fixtures/base_case.py:17180-17215]() |

Sources: [seleniumbase/fixtures/js_utils.py:675-802](), [seleniumbase/fixtures/base_case.py:17703]()

---

## Selector Utilities

The framework includes utilities to bridge Python-based selectors with JavaScript-based execution [seleniumbase/fixtures/js_utils.py:108-355]().

- **convert_to_css_selector()**: Maps `By.ID`, `By.NAME`, `By.XPATH`, etc., to a valid CSS selector string [seleniumbase/fixtures/js_utils.py:108-137]().
- **optimize_selector()**: Cleans and optimizes selectors for JavaScript use, such as standardizing quote types [seleniumbase/fixtures/js_utils.py:338-355]().
- **escape_quotes_if_needed()**: Escapes quotes to prevent script injection or syntax errors when building JS strings [seleniumbase/fixtures/js_utils.py:243-264]().

Sources: [seleniumbase/fixtures/js_utils.py:108-355](), [seleniumbase/fixtures/xpath_to_css.py:1-100]()

---

# Page: Screenshots and Visual Methods

# Screenshots and Visual Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/handle_alert_test.py](examples/handle_alert_test.py)
- [examples/visual_testing/layout_test.py](examples/visual_testing/layout_test.py)
- [examples/visual_testing/python_home_test.py](examples/visual_testing/python_home_test.py)
- [examples/visual_testing/test_layout_fail.py](examples/visual_testing/test_layout_fail.py)
- [examples/visual_testing/xkcd_visual_test.py](examples/visual_testing/xkcd_visual_test.py)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



## Purpose and Scope

This document covers SeleniumBase's visual capture, highlighting, debugging, and visual regression testing capabilities. These methods enable automation scripts to capture viewport or element screenshots, record page states to logs, highlight elements visually during test execution or Demo Mode, and perform visual baseline comparisons using `check_window()`.

Sources: `[help_docs/method_summary.md:1-8]()`, `[seleniumbase/fixtures/base_case.py:106-180]()`

## System Architecture

The following diagram bridges natural language functional concepts to code entities across the SeleniumBase codebase for visual and screenshot operations.

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        Screenshot["Full & Element Screenshots"]
        Highlighting["Element Highlighting"]
        DemoMode["Demo Mode Execution"]
        VisualTesting["Visual Baseline Testing"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        BaseCaseSS["BaseCase.save_screenshot()<br/>base_case.py"]
        BaseCaseElem["BaseCase.save_element_as_image_file()<br/>base_case.py"]
        JSHighlight["js_utils.execute_script()<br/>js_utils.py"]
        DemoHooks["BaseCase.__demo_mode_highlight_if_active()<br/>base_case.py"]
        CheckWin["BaseCase.check_window()<br/>base_case.py"]
        VisHelper["visual_helper.py"]
    end

    Screenshot --> BaseCaseSS
    Screenshot --> BaseCaseElem
    Highlighting --> JSHighlight
    DemoMode --> DemoHooks
    VisualTesting --> CheckWin
    CheckWin --> VisHelper
```

Sources: `[seleniumbase/fixtures/base_case.py:106-180]()`, `[seleniumbase/fixtures/js_utils.py:17-21]()`, `[seleniumbase/core/visual_helper.py:1-50]()`

## Screenshot Capture Methods

SeleniumBase provides multiple methods on `BaseCase` for capturing visual artifacts during test execution.

### save_screenshot()

Captures the current browser viewport and saves it as an image file.

```python
self.save_screenshot(name, folder=None, selector=None, by="css selector")
```

- **Parameters**: `name` (string filename without extension), `folder` (optional output directory), `selector` (optional element selector to isolate capture), `by` (selector strategy).
- **Implementation**: Delegates to the underlying WebDriver or CDP session to snapshot the viewport or specific element bounds.

Sources: `[help_docs/method_summary.md:245]`, `[seleniumbase/fixtures/base_case.py:134-136]()`

### save_screenshot_to_logs()

Saves a screenshot directly into the `./latest_logs/` artifact directory, typically invoked automatically upon test failure or explicitly by test authors.

```python
self.save_screenshot_to_logs(name=None, selector=None, by="css selector")
```

Sources: `[help_docs/method_summary.md:246]`, `[seleniumbase/fixtures/base_case.py:134-138]()`

### save_element_as_image_file()

Captures a specific element as an image file with optional text overlays.

```python
self.save_element_as_image_file(selector, file_name, folder=None, overlay_text="")
```

Sources: `[help_docs/method_summary.md:338]`

### save_as_pdf_to_logs()

Exports the current page view as a PDF document into the test logs directory.

```python
self.save_as_pdf_to_logs(name=None)
```

Sources: `[help_docs/method_summary.md:247]`, `[seleniumbase/fixtures/base_case.py:135-137]()`

Sources: `[help_docs/method_summary.md:245-247]()`, `[seleniumbase/fixtures/base_case.py:134-138]()`

## Element Highlighting and Demo Mode

Highlighting methods inject JavaScript via `js_utils.py` to draw attention to targeted elements during execution.

### Highlighting Flow and Code Mapping

```mermaid
graph TB
    subgraph Natural_Language ["Natural Language Space"]
        HighlightCall["Highlight Element Request"]
        DemoStep["Demo Mode Action Wrapper"]
    end

    subgraph Code_Entities ["Code Entity Space"]
        MethodHighlight["BaseCase.highlight()<br/>base_case.py"]
        JSExec["js_utils.execute_script()<br/>js_utils.py"]
        StyleInject["Add CSS/JS Border Rules"]
    end

    HighlightCall --> MethodHighlight
    DemoStep --> MethodHighlight
    MethodHighlight --> JSExec
    JSExec --> StyleInject
```

Sources: `[seleniumbase/fixtures/base_case.py:113-160]()`, `[seleniumbase/fixtures/js_utils.py:17-21]()`

### highlight() and Action Variants

- `self.highlight(selector, by="css selector", loops=4, scroll=True, timeout=None)`: Applies an animated, multi-colored border around the element `[help_docs/method_summary.md:284]`, `[seleniumbase/fixtures/js_utils.py:17-20]()`.
- `self.highlight_click(...)`: Highlights the element briefly before performing a click action `[help_docs/method_summary.md:278-282]()`.
- `self.highlight_type(...)`: Highlights the element before typing text into it `[help_docs/method_summary.md:278-282]()`.

Sources: `[help_docs/method_summary.md:278-284]()`, `[seleniumbase/fixtures/js_utils.py:17-21]()`

## Visual Testing and Baseline Comparison

Visual regression testing in SeleniumBase is centered around `check_window()`, which compares the current application state against stored baselines in the `visual_baseline` folder `[examples/visual_testing/layout_test.py:9-11]()`.

### check_window() Levels

The comparison depth is controlled by the `level` parameter:
- **Level 0**: Prints comparison results and layout differences without raising an exception (`[examples/visual_testing/layout_test.py:24]()`).
- **Level 1**: Verifies that HTML tag structures match the baseline (`[examples/visual_testing/layout_test.py:15]()`).
- **Level 2**: Verifies that HTML tags and attribute names match (`[examples/visual_testing/layout_test.py:17]()`).
- **Level 3**: Verifies that HTML tags, attribute names, and attribute values strictly match (`[examples/visual_testing/layout_test.py:19-20]()`).

### Visual Testing Example

```python
class VisualLayoutTests(BaseCase):
    def test_xkcd_layout_change(self):
        self.demo_mode = False
        self.goto("https://xkcd.com/1424/")
        self.check_window(name="xkcd", baseline=True)
        self.goto("https://xkcd.com/1425/")
        self.check_window(name="xkcd", level=1)
        self.check_window(name="xkcd", level=2)
```

Sources: `[examples/visual_testing/layout_test.py:1-24]()`, `[seleniumbase/core/visual_helper.py:1-50]()`

## JavaScript and CDP Integration

Visual methods coordinate with DOM synchronization helpers to prevent race conditions during captures:
- `wait_for_ready_state_complete()`: Blocks until `document.readyState == "complete"` `[seleniumbase/fixtures/js_utils.py:23-55]()`.
- **CDP Mode Routing**: If the driver is operating in Chrome DevTools Protocol mode, script execution and visual utilities redirect through `driver.cdp.evaluate()` `[seleniumbase/fixtures/js_utils.py:17-20]()`.

Sources: `[seleniumbase/fixtures/js_utils.py:17-55]()`

## Method Reference Summary

| Method | Description | Source |
| :--- | :--- | :--- |
| `save_screenshot(name, ...)` | Captures and saves viewport or element image. | `[help_docs/method_summary.md:245]()` |
| `save_screenshot_to_logs()` | Saves failure or audit screenshot to `./latest_logs/`. | `[help_docs/method_summary.md:246]()` |
| `save_element_as_image_file(...)` | Captures specific element bounds as an image file. | `[help_docs/method_summary.md:338]()` |
| `check_window(name, level, ...)` | Performs visual regression checks against baselines. | `[examples/visual_testing/layout_test.py:11-24]()` |
| `highlight(selector, ...)` | Applies an animated visual border to an element. | `[help_docs/method_summary.md:284]()` |

Sources: `[help_docs/method_summary.md:245-284]()`, `[examples/visual_testing/layout_test.py:11-24]()`

---

# Page: Advanced Utility Methods

# Advanced Utility Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cdp_mode/raw_ad_blocking.py](examples/cdp_mode/raw_ad_blocking.py)
- [examples/cdp_mode/raw_geolocation.py](examples/cdp_mode/raw_geolocation.py)
- [examples/cdp_mode/raw_geolocation_sb.py](examples/cdp_mode/raw_geolocation_sb.py)
- [examples/cdp_mode/raw_tiktok.py](examples/cdp_mode/raw_tiktok.py)
- [examples/cdp_mode/raw_trails.py](examples/cdp_mode/raw_trails.py)
- [examples/cdp_mode/raw_xpath.py](examples/cdp_mode/raw_xpath.py)
- [examples/raw_cookies.py](examples/raw_cookies.py)
- [examples/shadow_root_test.py](examples/shadow_root_test.py)
- [examples/test_cdp_ad_blocking.py](examples/test_cdp_ad_blocking.py)
- [examples/test_chinese_pdf.py](examples/test_chinese_pdf.py)
- [examples/test_geolocation.py](examples/test_geolocation.py)
- [examples/test_get_pdf_text.py](examples/test_get_pdf_text.py)
- [examples/test_multiple_drivers.py](examples/test_multiple_drivers.py)
- [examples/test_pdf_asserts.py](examples/test_pdf_asserts.py)
- [examples/test_scrape_bing.py](examples/test_scrape_bing.py)
- [examples/user_agent_test.py](examples/user_agent_test.py)
- [help_docs/method_summary.md](help_docs/method_summary.md)
- [seleniumbase/common/decorators.py](seleniumbase/common/decorators.py)
- [seleniumbase/common/exceptions.py](seleniumbase/common/exceptions.py)
- [seleniumbase/console_scripts/sb_objectify.py](seleniumbase/console_scripts/sb_objectify.py)
- [seleniumbase/core/sb_driver.py](seleniumbase/core/sb_driver.py)
- [seleniumbase/core/style_sheet.py](seleniumbase/core/style_sheet.py)
- [seleniumbase/core/tour_helper.py](seleniumbase/core/tour_helper.py)
- [seleniumbase/core/visual_helper.py](seleniumbase/core/visual_helper.py)
- [seleniumbase/fixtures/js_utils.py](seleniumbase/fixtures/js_utils.py)
- [seleniumbase/fixtures/page_actions.py](seleniumbase/fixtures/page_actions.py)
- [seleniumbase/fixtures/page_utils.py](seleniumbase/fixtures/page_utils.py)
- [seleniumbase/fixtures/shared_utils.py](seleniumbase/fixtures/shared_utils.py)
- [seleniumbase/utilities/selenium_ide/convert_ide.py](seleniumbase/utilities/selenium_ide/convert_ide.py)

</details>



This document covers advanced utility methods in SeleniumBase that provide essential browser control capabilities beyond basic navigation and element interaction. These methods enable cookie management, frame switching, shadow DOM querying, multi-window/tab handling, file downloads, PDF text parsing, multi-factor authentication (MFA/TOTP) helpers, geolocation overrides, and proxy configuration.

For basic navigation and page control, see [Navigation and Page Control](#9.1). For element interaction methods, see [Element Location and Interaction](#9.2). For JavaScript execution, see [JavaScript Execution and Utilities](#9.7).

--------

## Method Categories Overview

The advanced utility methods in SeleniumBase span several functional categories for deep browser and network manipulation:

| Category | Primary Methods / API | Use Cases |
|----------|-----------------------|-----------|
| **Cookie Management** | `save_cookies()`, `load_cookies()`, `add_cookie()`, `get_cookie()`, `delete_all_cookies()` | Session persistence, state restoration |
| **Frame Navigation** | `switch_to_frame()`, `switch_to_default_content()`, `frame_switch()` | Iframe traversal, nested contexts |
| **Shadow DOM** | `get_shadow_root()`, shadow-piercing selectors (`>>>`) | Accessing encapsulated web components |
| **Window/Tab Control** | `open_new_window()`, `switch_to_window()`, `switch_to_newest_window()` | Multi-tab workflows, pop-ups |
| **Downloads & PDFs** | `assert_downloaded_file()`, `get_pdf_text()` | File verification, PDF parsing |
| **MFA/TOTP Helpers** | `get_mfa_code()`, `enter_mfa_code()` | Two-factor authentication automation |
| **Geolocation** | `execute_cdp_cmd("Emulation.setGeolocationOverride", ...)` | Simulating GPS locations |
| **Proxy Configuration** | `create_proxy_ext()`, proxy command-line flags | Routing traffic through authenticated proxies |

**Method Category Distribution to Code Entities**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        COOKIES["Cookie Management"]
        FRAMES["Frame Switching"]
        SHADOW["Shadow DOM"]
        WINDOWS["Window Handling"]
        DOWNLOADS["Downloads & PDFs"]
        MFA["MFA/TOTP Helpers"]
        GEO["Geolocation Control"]
        PROXY["Proxy Configuration"]
    end

    subgraph "CodeEntitySpace"
        BC["BaseCase<br/>seleniumbase/fixtures/base_case.py"]
        PA["Page Actions<br/>seleniumbase/fixtures/page_actions.py"]
        SU["Shared Utils<br/>seleniumbase/fixtures/shared_utils.py"]
        PH["Proxy Helper<br/>seleniumbase/core/proxy_helper.py"]
    end

    COOKIES --> BC
    FRAMES --> BC
    SHADOW --> BC
    WINDOWS --> BC
    DOWNLOADS --> BC
    MFA --> SU
    GEO --> BC
    PROXY --> PH
```

Sources: [seleniumbase/fixtures/base_case.py:106-190](), [seleniumbase/fixtures/shared_utils.py:52-77](), [seleniumbase/core/proxy_helper.py:19-125]()

--------

## Cookie Management

Cookie management methods enable session persistence, allowing tests to save authentication states and reload them across test runs.

### Core Cookie Methods

```python
# Save all cookies to the default or specified file
self.save_cookies(name="session_cookies.txt")

# Load cookies from file into the active browser session
self.load_cookies(name="session_cookies.txt")

# Add a specific cookie dictionary
self.add_cookie({"name": "session_id", "value": "xyz123", "domain": "example.com"})

# Retrieve a specific cookie
cookie = self.get_cookie("session_id")

# Clear all session cookies
self.delete_all_cookies()
```

### Cookie Persistence Flow

**Cookie Save and Load Data Flow**

```mermaid
graph TB
    subgraph "CodeSpace"
        TEST["Test Method<br/>BaseCase.save_cookies()"]
        DRIVER["WebDriver API<br/>driver.get_cookies()"]
        STORAGE["File System<br/>saved_cookies/ directory"]
    end

    TEST -->|"Calls"| DRIVER
    DRIVER -->|"Returns dicts"| TEST
    TEST -->|"Serializes to disk"| STORAGE
```

Sources: [help_docs/method_summary.md:380-400](), [seleniumbase/fixtures/base_case.py:114-116]()

--------

## Frame and Context Switching

When interacting with pages containing `<iframe>` or `<frame>` elements, SeleniumBase provides direct switching methods as well as a clean context manager.

### Frame Navigation API

```python
# Switch into a frame by selector or name
self.switch_to_frame("iframe#payment-frame")

# Switch back to the main top-level document
self.switch_to_default_content()

# Context manager for temporary frame scope
with self.frame_switch("iframe#payment-frame"):
    self.type("#credit-card", "4111222233334444")
```

### Frame Context Manager Implementation Flow

**Frame Context Manager Execution**

```mermaid
graph LR
    ENTER["__enter__()"] --> SAVE["Store Current Frame"]
    SAVE --> SWITCH["switch_to_frame()"]
    SWITCH --> EXEC["Execute Block"]
    EXEC --> EXIT["__exit__()"]
    EXIT --> RESTORE["switch_to_default_content()"]
```

Sources: [seleniumbase/fixtures/base_case.py:115-126](), [help_docs/method_summary.md:112-113]()

--------

## Shadow DOM and Web Components

Web components utilize Shadow DOM to encapsulate markup and styles. SeleniumBase supports querying elements inside shadow roots using standard selectors or specialized helpers.

### Shadow DOM Testing

Shadow DOM elements can often be located using CSS shadow piercing or specialized JS traversal [examples/shadow_root_test.py:1-23]():

```python
# Access elements inside a shadow root using standard or piercing syntax
self.click("my-custom-element >>> button#submit")

# Alternatively, execute script to query shadow root properties
shadow_text = self.execute_script(
    "return document.querySelector('my-custom-element').shadowRoot.querySelector('span').textContent;"
)
```

**Shadow DOM Traversal Flow**

```mermaid
graph TB
    subgraph "CodeSpace"
        TEST["Test Script<br/>BaseCase.click()"]
        JS["js_utils.execute_script()<br/>Traverses shadowRoot"]
        DOM["Browser Shadow Tree<br/>Encapsulated DOM"]
    end

    TEST --> JS
    JS --> DOM
```

Sources: [examples/shadow_root_test.py:1-23](), [seleniumbase/fixtures/js_utils.py:17-20]()

--------

## Window and Tab Control

Managing multiple browser windows or tabs is handled natively through window handles and dedicated helper methods.

### Window Management API

```python
# Open a new browser tab/window
self.open_new_window()

# Switch to the newest opened window or tab
self.switch_to_newest_window()

# Switch to a specific window by handle or index
handles = self.get_window_handles()
self.switch_to_window(handles[1])

# Close the current window
self.close()
```

Sources: [help_docs/method_summary.md:1-150](), [seleniumbase/fixtures/base_case.py:106-190]()

--------

## Downloads and PDF Parsing

SeleniumBase tracks downloads automatically in test logs and provides assertion helpers for verified files, alongside text extraction for PDFs [examples/test_get_pdf_text.py:1-17](), [examples/test_pdf_asserts.py:1-20]().

### Download and PDF Methods

```python
# Assert that a file was successfully downloaded to the downloads directory
self.assert_downloaded_file("report.pdf")

# Extract text content from a downloaded or remote PDF file
pdf_text = self.get_pdf_text("downloaded_reports/statement.pdf")
self.assert_text("Total Balance", pdf_text)
```

**PDF Text Extraction Architecture**

```mermaid
graph TB
    subgraph "CodeSpace"
        TEST["Test Script<br/>BaseCase.get_pdf_text()"]
        HELPER["PDF Parser Utility<br/>Read binary stream"]
        OUTPUT["Extracted String<br/>Plain text content"]
    end

    TEST --> HELPER
    HELPER --> OUTPUT
```

Sources: [examples/test_get_pdf_text.py:1-17](), [examples/test_pdf_asserts.py:1-20]()

--------

## MFA and TOTP Authentication Helpers

SeleniumBase includes built-in support for time-based one-time password (TOTP) generation for automated Multi-Factor Authentication (MFA), driven by the `pyotp` library [seleniumbase/fixtures/shared_utils.py:52-77]().

### MFA API Usage

```python
# Generate a current 6-digit TOTP code using a secret key
code = self.get_mfa_code(totp_key="JBSWY3DPEHPK3PXP")

# Enter the MFA code into an input field
self.enter_mfa_code("#totp_input", "JBSWY3DPEHPK3PXP")
```

### TOTP Expiry Lifespan Protection

To prevent race conditions where a TOTP code expires mid-generation, `get_mfa_code()` inspects the current 30-second epoch cycle lifespan and delays if a code is within 1.2 seconds of expiration [seleniumbase/fixtures/shared_utils.py:65-73]().

**TOTP Timing Protection Flow**

```mermaid
graph TB
    subgraph "SharedUtilsSpace"
        START["shared_utils.get_mfa_code(totp_key)"]
        CALC["Calculate cycle_lifespan = (time / 30) % 1"]
        CHECK["cycle_lifespan > 0.96?"]
        WAIT["Sleep 0.04s until new cycle"]
        GEN["pyotp.TOTP(totp_key).now()"]
    end

    START --> CALC
    CALC --> CHECK
    CHECK -->|"Yes (expires in <1.2s)"| WAIT
    WAIT --> GEN
    CHECK -->|"No"| GEN
```

Sources: [seleniumbase/fixtures/shared_utils.py:52-77]()

--------

## Geolocation Override

Chromium-based browsers allow overriding geographical coordinates during test execution using Chrome DevTools Protocol (CDP) commands [examples/test_geolocation.py:1-20](), [examples/cdp_mode/raw_geolocation.py:1-18]().

### Geolocation API

```python
# Set custom latitude, longitude, and accuracy (e.g., Paris, France)
self.execute_cdp_cmd(
    "Emulation.setGeolocationOverride",
    {
        "latitude": 48.8566,
        "longitude": 2.3522,
        "accuracy": 100
    }
)
```

Sources: [examples/test_geolocation.py:1-20](), [examples/cdp_mode/raw_geolocation.py:1-18]()

--------

## Proxy Configuration

SeleniumBase supports routing browser traffic through HTTP, HTTPS, SOCKS4, or SOCKS5 proxies, including authenticated proxies via automatically generated extension manifests [seleniumbase/core/proxy_helper.py:19-125]().

### Proxy Configuration Methods

```python
# Run tests with a proxy via CLI or settings
# pytest test_file.py --proxy=IP:PORT
# pytest test_file.py --proxy=username:password@IP:PORT

# Programmatic proxy validation
from seleniumbase.core import proxy_helper
proxy_helper.validate_proxy_string("127.0.0.1:8080")
```

**Proxy Extension Generation Flow**

```mermaid
graph TB
    subgraph "ProxyHelperSpace"
        VALIDATE["proxy_helper.validate_proxy_string()"]
        EXT["proxy_helper.create_proxy_ext()<br/>Generates background.js & manifest.json"]
        ZIP["Builds proxy.zip"]
        DRIVER["Injected into Chrome/Edge Options"]
    end

    VALIDATE --> EXT
    EXT --> ZIP
    ZIP --> DRIVER
```

Sources: [seleniumbase/core/proxy_helper.py:19-125](), [seleniumbase/core/proxy_helper.py:170-195]()

---

# Page: CI/CD and Package Distribution

# CI/CD and Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-nightly-mac.yml](.github/workflows/python-nightly-mac.yml)
- [.github/workflows/python-nightly-ubuntu.yml](.github/workflows/python-nightly-ubuntu.yml)
- [.github/workflows/python-nightly-windows.yml](.github/workflows/python-nightly-windows.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [azure-pipelines.yml](azure-pipelines.yml)
- [examples/iframe_tests.py](examples/iframe_tests.py)
- [examples/unit_tests/ReadMe.md](examples/unit_tests/ReadMe.md)
- [examples/unit_tests/verify_framework.py](examples/unit_tests/verify_framework.py)
- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [setup.py](setup.py)

</details>



This page documents the continuous integration, continuous delivery, and package distribution infrastructure for SeleniumBase. It covers the release pipeline, automated testing workflows across platforms, containerization, and cloud deployment integrations.

For information about Docker-based deployment from a user perspective, see [Docker Deployment](#2.5). For information about package installation, see [Package Installation](#2.1).

---

## Package Building and Publishing

SeleniumBase is distributed as a Python package via PyPI. The package metadata, dependencies, and build configuration are defined in `setup.py`.

### Version Management
The framework uses a central versioning pattern where the version string is defined in `seleniumbase/__version__.py` and imported by `setup.py` [setup.py:27-30]().

### Publishing Workflow
The release process is initiated via `python setup.py publish`, which triggers a multi-step quality gate:
1.  **Manual Confirmation**: The user must explicitly confirm the release [setup.py:35-37]().
2.  **Environment Check**: Publishing requires Python 3.10 or higher [setup.py:38-42]().
3.  **Linting**: A `flake8` check is performed; any errors halt the release [setup.py:43-50]().
4.  **Build**: Uses the `build` module to generate source distributions (`sdist`) and wheels (`bdist_wheel`) [setup.py:71]().
5.  **Upload**: Uses `twine` to upload artifacts to PyPI, requiring valid credentials in `~/.pypirc` [setup.py:73]().

For details, see [Package Building and Publishing](#10.1).

**Sources:** [setup.py:27-73]()

---

## GitHub Actions Testing Pipeline

SeleniumBase utilizes GitHub Actions for robust CI across Windows, Ubuntu, and macOS.

### CI Build Workflow
The primary workflow `python-package.yml` runs on every pull request and push to the master branch [.github/workflows/python-package.yml:3-11](). It tests a matrix of Python versions from 3.10 to 3.15 [.github/workflows/python-package.yml:22]().

### Nightly Testing Matrix
To ensure long-term stability, SeleniumBase runs daily scheduled tests:
*   **Ubuntu**: Daily at 01:30 UTC [.github/workflows/python-nightly-ubuntu.yml:5]().
*   **macOS**: Daily at 01:40 UTC [.github/workflows/python-nightly-mac.yml:5]().
*   **Windows**: Daily at 01:50 UTC [.github/workflows/python-nightly-windows.yml:5]().

### Workflow Execution Steps
The pipeline standardizes environment setup and execution:
1.  **Environment Setup**: Installs dependencies from `requirements.txt` and the local package [.github/workflows/python-package.yml:31-37]().
2.  **Driver Management**: Uses `seleniumbase install chromedriver` to provision the environment [.github/workflows/python-package.yml:50-52]().
3.  **Execution**: Runs various suites including `verify_framework.py`, boilerplate tests, and BDD features using `behave` [.github/workflows/python-package.yml:62-94]().

For details, see [GitHub Actions Testing Pipeline](#10.2).

**Sources:** [.github/workflows/python-package.yml:3-94](), [.github/workflows/python-nightly-windows.yml:5](), [.github/workflows/python-nightly-ubuntu.yml:5](), [.github/workflows/python-nightly-mac.yml:5]()

---

## Docker Images and Containerization

SeleniumBase provides official Docker support to ensure consistent execution environments across different host systems.

### Container Structure
The framework includes a `Dockerfile` and a `docker-entrypoint.sh` script to manage the lifecycle of tests within a container. The setup ensures that all Linux dependencies, including `google-chrome-stable` and necessary Xvfb components, are present for headless execution.

### CI Integration
Docker builds are verified to ensure that the containerized environment correctly maps the `sbase` CLI and supports all core browser interactions.

For details, see [Docker Images and Containerization](#10.3).

**Sources:** [pyproject.toml:35-63]()

---

## Cloud and Jenkins Integration

SeleniumBase provides specialized integration guides and scripts for deploying automated testing servers on major cloud providers.

### Cloud Provider Support
*   **Google Cloud Platform (GCP)**: Instructions for launching Jenkins instances, cloning SeleniumBase, and running tests using Xvfb.
*   **Microsoft Azure**: Guides for using Azure Marketplace Jenkins images and setting up SSH port forwarding for secure access, alongside `azure-pipelines.yml`.

### Infrastructure Automation
Shell scripts are used by these cloud integrations to handle environment setup:
*   `Linuxfile.sh`: Installs system-level dependencies.
*   `Xvfb_launcher.sh`: Configures the virtual framebuffer for headless browser testing.
*   `jenkins_permissions.sh` / `tomcat_permissions.sh`: Manages user access rights for CI service accounts.

### Database Reporting
Integrations often leverage MySQL to store test results. SeleniumBase provides a schema in `create_db_tables.sql` to track test runs, durations, and outcomes.

For details, see [Cloud and Jenkins Integration](#10.4).

**Sources:** [azure-pipelines.yml:1-102]()

---

## CI/CD System Map

The following diagram maps the high-level CI/CD concepts to specific code entities and workflow files.

### Workflow and Distribution Logic
```mermaid
graph TD
    subgraph "Release Pipeline"
        PUBLISH["setup.py publish"] --> VERSION["seleniumbase/__version__.py"]
        PUBLISH --> LINT["flake8"]
        PUBLISH --> TWINE["twine upload"]
    end

    subgraph "GitHub Actions Workflows"
        PKG_YML[".github/workflows/python-package.yml"]
        NIGHT_W[".github/workflows/python-nightly-windows.yml"]
        NIGHT_U[".github/workflows/python-nightly-ubuntu.yml"]
    end

    subgraph "Test Verification"
        VERIFY["examples/unit_tests/verify_framework.py"]
    end

    PKG_YML --> VERIFY
    NIGHT_W --> VERIFY
```

**Sources:** [setup.py:27-73](), [.github/workflows/python-package.yml:3-94](), [.github/workflows/python-nightly-windows.yml:1-68]()

### Cloud Integration Flow
```mermaid
graph LR
    subgraph "Cloud Instance"
        INSTALL["pip install ."]
        SBASE_DEV["setup.py"]
    end

    subgraph "CI Server (Jenkins)"
        JOB["Freestyle Project"]
        SHELL["Execute Shell: pytest"]
    end

    subgraph "Pipelines"
        AZURE["azure-pipelines.yml"]
    end

    INSTALL --> SBASE_DEV
    SBASE_DEV --> JOB
    JOB --> SHELL
    AZURE --> JOB
```

**Sources:** [azure-pipelines.yml:1-102](), [setup.py:1-158]()

---

# Page: Package Building and Publishing

# Package Building and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [_config.yml](_config.yml)
- [examples/ReadMe.md](examples/ReadMe.md)
- [examples/example_logs/ReadMe.md](examples/example_logs/ReadMe.md)
- [help_docs/ReadMe.md](help_docs/ReadMe.md)
- [help_docs/customizing_test_runs.md](help_docs/customizing_test_runs.md)
- [help_docs/features_list.md](help_docs/features_list.md)
- [help_docs/recorder_mode.md](help_docs/recorder_mode.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs_build/prepare.py](mkdocs_build/prepare.py)
- [mkdocs_build/requirements.txt](mkdocs_build/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [seleniumbase/__version__.py](seleniumbase/__version__.py)
- [setup.py](setup.py)

</details>



This document describes the build and distribution system for SeleniumBase, including package metadata configuration, dependency management, entry point registration, and the PyPI publishing workflow. It covers the technical details of `setup.py` configuration, version management, and the automated publish process.

For information about installation from a user perspective, see [Package Installation](#2.1). For information about CI/CD testing pipelines, see [GitHub Actions Testing Pipeline](#10.2).

---

## Package Structure and Metadata

The SeleniumBase package is configured through [setup.py:1-158](), which defines all aspects of the package distribution including metadata, dependencies, package discovery, and plugin registrations.

### Package Metadata Configuration

The package metadata is defined in the `setup()` call at [setup.py:79-158]():

| Metadata Field | Value | Purpose |
|----------------|-------|---------|
| `name` | `"seleniumbase"` | PyPI package name |
| `version` | Read from `__version__.py` | Semantic version string |
| `description` | Short one-liner | Package summary |
| `long_description` | Parsed from README.md | Detailed description for PyPI page |
| `long_description_content_type` | `"text/markdown"` | Enables markdown rendering on PyPI |
| `url` | GitHub repository URL | Primary project link |
| `platforms` | `["Windows", "Linux", "Mac OS-X"]` | Supported operating systems |
| `license` | `"MIT"` | Open source license |

The `project_urls` dictionary at [setup.py:89-99]() defines additional links displayed on the PyPI page:

```python
project_urls={
    "Homepage": "https://github.com/seleniumbase/SeleniumBase",
    "Changelog": "https://github.com/seleniumbase/SeleniumBase/releases",
    "Download": "https://pypi.org/project/seleniumbase/#files",
    "Blog": "https://seleniumbase.com/",
    "Discord": "https://discord.gg/EdhQTn3EyE",
    "PyPI": "https://pypi.org/project/seleniumbase/",
    "Source": "https://github.com/seleniumbase/SeleniumBase",
    "Repository": "https://github.com/seleniumbase/SeleniumBase",
    "Documentation": "https://seleniumbase.io/",
}
```

**Sources:** [setup.py:79-99]()

### Package Discovery and Module Organization

The distribution packages are discovered and configured via `setuptools`. The `include_package_data=True` directive ensures that non-Python files specified in `MANIFEST.in` are bundled into the distribution.

```mermaid
graph TB
    ROOT["seleniumbase"]
    BEHAVE["seleniumbase.behave"]
    COMMON["seleniumbase.common"]
    CONFIG["seleniumbase.config"]
    CONSOLE["seleniumbase.console_scripts"]
    CORE["seleniumbase.core"]
    FIXTURES["seleniumbase.fixtures"]
    PLUGINS["seleniumbase.plugins"]
    TRANSLATE["seleniumbase.translate"]
    UNDETECTED["seleniumbase.undetected"]
    CDP["seleniumbase.undetected.cdp_driver"]
    UTILS["seleniumbase.utilities"]
    DRIVERS["seleniumbase.drivers"]
    EXTENSIONS["seleniumbase.extensions"]
    JSCODE["seleniumbase.js_code"]
    MASTERQA["seleniumbase.masterqa"]
    RESOURCES["seleniumbase.resources"]
    
    ROOT --> BEHAVE
    ROOT --> COMMON
    ROOT --> CONFIG
    ROOT --> CONSOLE
    ROOT --> CORE
    ROOT --> FIXTURES
    ROOT --> PLUGINS
    ROOT --> TRANSLATE
    ROOT --> UNDETECTED
    ROOT --> UTILS
    ROOT --> DRIVERS
    ROOT --> EXTENSIONS
    ROOT --> JSCODE
    ROOT --> MASTERQA
    ROOT --> RESOURCES
    
    UNDETECTED --> CDP
```

**Sources:** [setup.py:3-3](), [MANIFEST.in:1-18]()

---

## Version Management System

SeleniumBase uses a centralized version string stored in [seleniumbase/__version__.py:1-2]():

```python
# seleniumbase package
__version__ = "4.56.1"
```

The version is dynamically loaded into `setup.py` at [setup.py:27-30]():

```python
about = {}
# Get the package version from the seleniumbase/__version__.py file
with open(
    os.path.join(this_dir, "seleniumbase", "__version__.py"), mode="rb"
) as f:
    exec(f.read().decode("utf-8"), about)
```

This approach ensures a single source of truth for the version number, which is then referenced in the `setup()` call via `about["__version__"]` at [setup.py:81]().

### Version String Format

SeleniumBase follows semantic versioning (`MAJOR.MINOR.PATCH`). The version string is used for:
- PyPI package identification
- Dependency resolution
- Release tracking on GitHub
- User-facing version reporting via `seleniumbase --version`

**Sources:** [seleniumbase/__version__.py:1-2](), [setup.py:27-30](), [setup.py:81]()

---

## Dependency Management

### Core Dependencies

The `requirements.txt` file and `setup.py` define required dependencies for execution and development. Key dependency categories include:

#### Build and Packaging Tools

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `pip` | `>=26.2.1` | Package installer |
| `packaging` | `>=26.3` | Version parsing utilities |
| `setuptools` | `>=84.0.0` | Build system backend |
| `wheel` | `>=0.48.0` | Binary distribution format |

#### Browser Automation Core

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `selenium` | `4.51.0` | WebDriver API |
| `trio` | `>=0.34.0,<1` | Async runtime for CDP |
| `trio-websocket` | `~=0.12.2` | WebSocket support for CDP |
| `websocket-client` | `~=1.9.2` | WebSocket client library |
| `websockets` | `>=16.1.1` (Py≥3.11) | WebSocket protocol implementation |

#### Testing Framework Integration

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `pytest` | `9.1.1` (Py≥3.11) | Test framework |
| `pytest-html` | `4.0.2` | HTML report generation |
| `pytest-ordering` | `0.6` | Test execution ordering |
| `pytest-rerunfailures` | `16.7` (Py≥3.11) | Automatic test retry |
| `pytest-xdist` | `3.8.0` | Parallel test execution |
| `behave` | `1.2.6` | BDD/Gherkin support |
| `pynose` | `>=1.5.5` | Nose framework fork |

**Sources:** [requirements.txt:1-66]()

### Python Version-Specific Constraints

Dependencies use conditional version constraints based on Python version to maintain compatibility across different interpreter runtimes [requirements.txt:8-11]():

```python
websockets~=16.1.1;python_version=="3.10"
websockets>=16.1.1;python_version>="3.11"
filelock==4.1.0;python_version=="3.10"
filelock>=4.1.1;python_version>="3.11"
```

**Sources:** [requirements.txt:8-11]()

---

## Entry Points and Plugin Registration

Entry points define command-line scripts and plugin integrations that are automatically registered during installation.

### Console Scripts Entry Points

```mermaid
graph LR
  sub5["setup.py"]
  cmd1["seleniumbase"]
  cmd2["sbase"]
  func["seleniumbase.console_scripts.run:main"]
  sub5 --> cmd1
  sub5 --> cmd2
  cmd1 --> func
  cmd2 --> func
```

The console scripts are defined in `setup.py` and route execution through `seleniumbase.console_scripts.run:main`.

**Sources:** [setup.py:1-158]()

---

## Publishing Workflow

The publishing process is triggered by running `python setup.py publish` and is implemented at [setup.py:32-77]().

### Publishing Process Flow

```mermaid
graph TB
  start["pythonsetup.py_publish"]
  confirm["User_Confirmation"]
  abort["Abort"]
  pycheck["Python_Version_Check"]
  flake8["Run_flake8_7.4.1"]
  clean["Clean_dist_build"]
  install["Install_Build_Tools"]
  build["python_-m_build"]
  upload["python_-m_twine_upload"]
  
  start --> confirm
  confirm -->|"yes"| pycheck
  confirm -->|"no"| abort
  pycheck -->|">=3.10"| flake8
  flake8 --> clean
  clean --> install
  install --> build
  build --> upload
```

**Sources:** [setup.py:32-77]()

### Quality Gates

The publishing workflow enforces two mandatory quality gates:
1. **Python Version Gate**: Publishing requires Python >= 3.10 [setup.py:38-42]().
2. **Code Quality Gate**: Executes `flake8==7.4.1` with ignored directories to check for style and logic issues [setup.py:43-50]().

### Build and Upload

1. **Cleanup**: Removes existing `dist/` tarballs and wheels [setup.py:53-55]().
2. **Tooling**: Upgrades `build`, `pkginfo`, `readme-renderer`, `jaraco.classes`, `more-itertools`, `keyring`, `requests-toolbelt`, and `twine` [setup.py:56-69]().
3. **Build**: Runs `python -m build` to create new distribution packages [setup.py:70-71]().
4. **Upload**: Uses `twine` to upload artifacts to PyPI (`python -m twine upload dist/*`), requiring valid `~/.pypirc` credentials [setup.py:72-73]().

**Sources:** [setup.py:32-77]()

---

## Documentation Site Build

The SeleniumBase documentation site (seleniumbase.io) is built using MkDocs with the Material theme. Build dependencies are managed in [mkdocs_build/requirements.txt:1-23]().

### Documentation Dependencies

Key packages required for building the documentation site include:
- `mkdocs`: Core documentation generator [mkdocs_build/requirements.txt:18]()
- `mkdocs-material`: Material design theme [mkdocs_build/requirements.txt:19]()
- `pymdown-extensions`: Markdown extension suite [mkdocs_build/requirements.txt:8]()
- `ghp-import`: GitHub Pages deployment helper [mkdocs_build/requirements.txt:12]()

Configuration is anchored by [mkdocs.yml:1-167]() and integration hooks in [mkdocs_build/prepare.py]().

**Sources:** [mkdocs_build/requirements.txt:1-23](), [mkdocs.yml:1-167]()

---

# Page: GitHub Actions Testing Pipeline

# GitHub Actions Testing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-nightly-mac.yml](.github/workflows/python-nightly-mac.yml)
- [.github/workflows/python-nightly-ubuntu.yml](.github/workflows/python-nightly-ubuntu.yml)
- [.github/workflows/python-nightly-windows.yml](.github/workflows/python-nightly-windows.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [azure-pipelines.yml](azure-pipelines.yml)
- [examples/iframe_tests.py](examples/iframe_tests.py)
- [examples/unit_tests/ReadMe.md](examples/unit_tests/ReadMe.md)
- [examples/unit_tests/verify_framework.py](examples/unit_tests/verify_framework.py)
- [integrations/github/ReadMe.md](integrations/github/ReadMe.md)
- [integrations/github/workflows/ReadMe.md](integrations/github/workflows/ReadMe.md)
- [integrations/github/workflows/extras.md](integrations/github/workflows/extras.md)

</details>



## Purpose and Scope

This page documents the GitHub Actions CI/CD workflows that validate the SeleniumBase package across operating systems and Python versions. It covers the primary **CI build** workflow triggered by pull requests, and three **nightly test** workflows for Windows, Ubuntu, and macOS. These workflows ensure the stability of the framework's core components, CLI interfaces, and integration with test runners like `pytest`, `nosetests`, and `behave`.

---

## Workflow Files

Four primary workflow files reside in `.github/workflows/`:

| File | Workflow Name | Runner | Trigger |
|------|--------------|--------|---------|
| `python-package.yml` | CI build | `ubuntu-latest` | PR, push to `master`, manual |
| `python-nightly-ubuntu.yml` | Nightly Tests (Ubuntu) | `ubuntu-latest` | Daily cron, manual |
| `python-nightly-mac.yml` | Nightly Tests (macOS) | `macos-latest` | Daily cron, manual |
| `python-nightly-windows.yml` | Nightly Tests (Windows) | `windows-latest` | Daily cron, manual |

All four workflows use `fail-fast: false` and `max-parallel: 6` in their strategy block, and share the same Python version matrix.

**Workflow Trigger Relationships**

```mermaid
flowchart LR
    PR["Pull Request"] --> CIPKG[".github/workflows/python-package.yml"]
    PUSH["Push to master"] --> CIPKG
    WD["workflow_dispatch"] --> CIPKG
    WD --> NU[".github/workflows/python-nightly-ubuntu.yml"]
    WD --> NM[".github/workflows/python-nightly-mac.yml"]
    WD --> NW[".github/workflows/python-nightly-windows.yml"]
    CRON1["cron: 30 1 * * *"] --> NU
    CRON2["cron: 40 1 * * *"] --> NM
    CRON3["cron: 50 1 * * *"] --> NW
```

Sources: [.github/workflows/python-package.yml:3-11](), [.github/workflows/python-nightly-ubuntu.yml:3-8](), [.github/workflows/python-nightly-mac.yml:3-8](), [.github/workflows/python-nightly-windows.yml:3-8]()

---

## Python Version Matrix

All four workflows define a matrix targeting the following Python versions:

[.github/workflows/python-package.yml:21-22]()

```yml
python-version: ["3.10", "3.11", "3.12", "3.13", "3.14", "3.15"]
```

Each version runs as an independent parallel job. With `max-parallel: 6`, all versions execute simultaneously. The environment variable `PY_COLORS: "1"` is set in all workflows to enable colored terminal output for `pytest`.

---

## CI Build Workflow

The CI build ([.github/workflows/python-package.yml]()) is the primary gating check. It runs on every pull request and every push to `master`.

### Setup Steps

| Step | Action / Command |
|------|-----------------|
| Checkout | `actions/checkout@v7` |
| Python setup | `actions/setup-python@v7` with matrix version and `allow-prereleases: true` |
| Install dependencies | `python -m pip install --upgrade pip wheel setuptools && pip install -r requirements.txt` |
| Install SeleniumBase | `pip install .` |
| Lint | `flake8 . --count --show-source --statistics --exclude=temp` |
| Verify CLI | `seleniumbase` and `sbase` |
| Install chromedriver | `seleniumbase install chromedriver` |
| Smoke-test pytest | `echo "def test_1(): pass" > nothing.py && pytest nothing.py` |
| Smoke-test nosetests | `echo "def test_2(): pass" > nothing2.py && nosetests nothing2.py` |

The `flake8` step stops the build immediately if any linting issues are found in the repository.

Sources: [.github/workflows/python-package.yml:24-61]()

### Test Execution Steps

All pytest steps emit JUnit XML to `junit/test-results.xml` via `--junit-xml`.

| Example File | Flags | Display Mode |
|-------------|-------|-------------|
| `examples/unit_tests/verify_framework.py` | `--browser=chrome --headless` | headless |
| `examples/boilerplates/boilerplate_test.py` | `--browser=chrome --headless` | headless |
| `examples/test_demo_site.py` | `--browser=chrome --xvfb` | xvfb |
| `examples/iframe_tests.py` | `--browser=chrome --xvfb --rs --crumbs` | xvfb |
| `examples/test_mfa_login.py` | `--browser=chrome --xvfb` | xvfb |
| `examples/iframe_tests.py` (second run) | `--browser=chrome --xvfb --rs` | xvfb |
| `examples/test_window_switching.py` | `--browser=chrome --headless` | headless |
| `examples/my_first_test.py` | `--browser=chrome --headless` | headless |
| `examples/test_inspect_html.py` | `--browser=chrome --headless` | headless |

The two Behave BDD runs use `behave` directly:

| Feature File | Flags |
|-------------|-------|
| `examples/behave_bdd/features/calculator.feature` | `-D rs -D crumbs -D xvfb -T -k` |
| `examples/behave_bdd/features/realworld.feature` | `-D rs -D crumbs -D xvfb -T -k` |

`-D xvfb` activates the virtual framebuffer via Behave's `-D` option mechanism. `-T` suppresses timings, and `-k` suppresses skipped step summaries.

Sources: [.github/workflows/python-package.yml:62-94]()

### `--xvfb` vs `--headless`

Tests using `--xvfb` run Chrome in a virtual framebuffer (Xvfb) rather than Chrome's native headless mode. This is required for tests that depend on rendering behaviors or interactions that differ in headless mode.

### CI Build Step Sequence

```mermaid
flowchart TD
    A["actions/checkout@v7"] --> B["actions/setup-python@v7"]
    B --> C["pip install -r requirements.txt"]
    C --> D["pip install . (SeleniumBase from source)"]
    D --> E["flake8 lint (fail on issues)"]
    E --> F["CLI check: seleniumbase / sbase"]
    F --> G["seleniumbase install chromedriver"]
    G --> H["pytest smoke test (nothing.py)"]
    H --> I["nosetests smoke test (nothing2.py)"]
    I --> J["pytest verify_framework.py --headless"]
    J --> K["pytest boilerplate_test.py --headless"]
    K --> L["pytest test_demo_site.py --xvfb"]
    L --> M["pytest iframe_tests.py --xvfb --rs --crumbs"]
    M --> N["pytest test_mfa_login.py --xvfb"]
    N --> O["pytest iframe_tests.py --xvfb --rs"]
    O --> P["pytest test_window_switching.py --headless"]
    P --> Q["pytest my_first_test.py --headless"]
    Q --> R["pytest test_inspect_html.py --headless"]
    R --> S["behave calculator.feature -D xvfb"]
    S --> T["behave realworld.feature -D xvfb"]
```

Sources: [.github/workflows/python-package.yml:24-94]()

---

## `verify_framework.py` Unit Tests

`examples/unit_tests/verify_framework.py` is a pytest-based framework verification suite. It uses the `pytester` fixture (a pytest built-in for testing plugins) to spin up isolated in-process pytest sessions and verify specific `BaseCase` behaviors.

| Test Function | Validates |
|--------------|-----------|
| `test_simple_cases` | Passing tests pass; `xfail`-marked tests are skipped |
| `test_basecase` | `BaseCase` open/assert/type/click on a data URL |
| `test_run_with_dashboard` | `--dashboard` records pass/fail/skip outcomes |
| `test_sb_fixture` | `sb` pytest fixture performs DOM interaction |
| `test_request_sb_fixture` | `request.getfixturevalue('sb')` pattern works |
| `test_rerun_failures` | `--reruns=1` reruns a failing test exactly once |
| `test_browser_launcher` | `get_driver()` loads a data URL in headless Chrome |
| `test_framework_components` | `js_utils.highlight_with_js` and `page_actions.is_element_visible` work |

On Windows, `--chs` (chrome-headless-shell) is substituted for `--headless` at [examples/unit_tests/verify_framework.py:4-6]().

Sources: [examples/unit_tests/verify_framework.py:1-194]()

---

## Nightly Test Workflows

### Schedule

The three nightly workflows use staggered cron times to avoid simultaneous resource contention:

| Workflow File | Cron Expression | UTC Time |
|--------------|-----------------|----------|
| `python-nightly-ubuntu.yml` | `30 1 * * *` | 01:30 daily |
| `python-nightly-mac.yml` | `40 1 * * *` | 01:40 daily |
| `python-nightly-windows.yml` | `50 1 * * *` | 01:50 daily |

Sources: [.github/workflows/python-nightly-ubuntu.yml:5](), [.github/workflows/python-nightly-mac.yml:5](), [.github/workflows/python-nightly-windows.yml:5]()

### Common Nightly Steps

All three nightly workflows share this step sequence:

1.  **Environment Setup**: Install dependencies from `requirements.txt` and install the local package.
2.  **CLI Verification**: Check `seleniumbase` and `sbase` command availability.
3.  **Driver Setup**: Run `seleniumbase install chromedriver`.
4.  **Runner Verification**: Smoke test `pytest` and `nosetests`.
5.  **Core Testing**: Run `verify_framework.py`, `offline_examples`, `boilerplate_test.py`, and `test_window_switching.py` using `--headless`.
6.  **PyPI Verification**: Force-reinstall `seleniumbase` from PyPI to ensure the latest public release is functional.

Sources: [.github/workflows/python-nightly-ubuntu.yml:21-65](), [.github/workflows/python-nightly-mac.yml:21-65](), [.github/workflows/python-nightly-windows.yml:21-68]()

### Windows-Specific Step

The Windows nightly workflow includes a specific step to download the headless shell:

[.github/workflows/python-nightly-windows.yml:43-45]()

```yml
- name: Get chrome-headless-shell
  run: |
    sbase get chs
```

This ensures that the `chrome-headless-shell` binary is available for headless testing on Windows environments.

### PyPI Reinstall Verification

All three nightly workflows end by reinstalling from the live PyPI index:

```bash
pip install seleniumbase -U --no-deps --force-reinstall --no-cache-dir
```

This confirms that the currently published package version can be installed from PyPI on all three operating systems, serving as a smoke test for the distribution pipeline.

Sources: [.github/workflows/python-nightly-ubuntu.yml:63-65](), [.github/workflows/python-nightly-mac.yml:63-65](), [.github/workflows/python-nightly-windows.yml:66-68]()

---

## Workflow-to-Test-File Mapping

```mermaid
graph TD
    CI[".github/workflows/python-package.yml"] --> VF["examples/unit_tests/verify_framework.py"]
    CI --> BT["examples/boilerplates/boilerplate_test.py"]
    CI --> TDS["examples/test_demo_site.py"]
    CI --> IF["examples/iframe_tests.py"]
    CI --> MFA["examples/test_mfa_login.py"]
    CI --> WS["examples/test_window_switching.py"]
    CI --> MFT["examples/my_first_test.py"]
    CI --> IH["examples/test_inspect_html.py"]
    CI --> CALC["examples/behave_bdd/features/calculator.feature"]
    CI --> RW["examples/behave_bdd/features/realworld.feature"]

    NU[".github/workflows/python-nightly-ubuntu.yml"] --> VF
    NU --> OE["examples/offline_examples/"]
    NU --> BT
    NU --> WS
    NU --> PYPI["PyPI: pip install seleniumbase"]

    NM[".github/workflows/python-nightly-mac.yml"] --> VF
    NM --> OE
    NM --> BT
    NM --> WS
    NM --> PYPI

    NW[".github/workflows/python-nightly-windows.yml"] --> VF
    NW --> OE
    NW --> BT
    NW --> WS
    NW --> PYPI
    NW --> CHS["chrome-headless-shell via sbase get chs"]
```

Sources: [.github/workflows/python-package.yml:62-94](), [.github/workflows/python-nightly-ubuntu.yml:51-65](), [.github/workflows/python-nightly-mac.yml:51-65](), [.github/workflows/python-nightly-windows.yml:54-68]()

---

## Artifact Publishing and Integration

### JUnit XML and Test Results
Every `pytest` invocation in the CI and nightly workflows passes `--junit-xml=junit/test-results.xml` [.github/workflows/python-package.yml:64](). While the GitHub Actions workflows do not explicitly upload these as artifacts, the `azure-pipelines.yml` configuration includes a `PublishTestResults@2` task to surface these results in the Azure DevOps UI [azure-pipelines.yml:84-88]().

### Third-Party Integrations
Documentation in `integrations/github/workflows/extras.md` suggests using standard GitHub Actions for extended CI capabilities:
*   **Artifacts**: Using `actions/upload-artifact@v6` to push SeleniumBase-generated files (e.g., presentations) [integrations/github/workflows/extras.md:7-11]().
*   **Notifications**: Using `rtCamp/action-slack-notify` to send build status and links to Slack [integrations/github/workflows/extras.md:22-30]().

Sources: [integrations/github/workflows/extras.md:1-30](), [azure-pipelines.yml:84-88]()

---

# Page: Docker Images and Containerization

# Docker Images and Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [help_docs/uc_mode.md](help_docs/uc_mode.md)
- [integrations/docker/ReadMe.md](integrations/docker/ReadMe.md)
- [integrations/docker/docker-entrypoint.sh](integrations/docker/docker-entrypoint.sh)
- [integrations/docker/run_docker_test_in_chrome.sh](integrations/docker/run_docker_test_in_chrome.sh)

</details>



This page documents the SeleniumBase Docker image: the `Dockerfile` structure, the entrypoint and helper scripts, platform-specific build instructions, and how to run tests inside a container. For general setup and installation outside of Docker (including driver management), see [Package Installation](#2.1) and [WebDriver Installation](#2.3). For cloud deployment using Jenkins on GCP/Azure, see [Cloud and Jenkins Integration](#10.4).

---

## Overview

SeleniumBase ships a ready-to-use `Dockerfile` at the repository root that builds a self-contained Ubuntu 24.04 image with:

- Google Chrome (stable)
- Python 3.13
- SeleniumBase installed from source
- `chromedriver` installed to `PATH`
- Xvfb (virtual framebuffer for headless-like display)
- `x11vnc` for optional display inspection
- `pyautogui` and `playwright` extras

The container is primarily intended for running Chrome-based tests in CI pipelines or isolated environments without a display server.

---

## File Layout

The Docker-related files live in two locations:

| File | Purpose |
|------|---------|
| `Dockerfile` | Image definition — build layers, dependency installation, SeleniumBase setup |
| `integrations/docker/docker-entrypoint.sh` | Container `ENTRYPOINT` script |
| `integrations/docker/run_docker_test_in_chrome.sh` | Convenience script that runs `my_first_test.py` inside the container |
| `integrations/docker/ReadMe.md` | Step-by-step Docker usage guide |

Sources: [Dockerfile:1-155](), [integrations/docker/docker-entrypoint.sh:1-4](), [integrations/docker/run_docker_test_in_chrome.sh:1-6](), [integrations/docker/ReadMe.md:1-70]()

---

## Dockerfile Layer Structure

The `Dockerfile` is organized into discrete, labeled sections. The diagram below maps each section label to the commands and packages it installs.

**Diagram: Dockerfile Build Layers**

```mermaid
flowchart TD
    A["FROM ubuntu:24.04"] --> B["Locale Configuration\napt: tzdata locales\nENV: TZ, LANG, LC_ALL"]
    B --> C["Fingerprint Configuration\napt: fonts-liberation, libvulkan1,\nlibnss3, libatk-bridge2.0-0, libgbm1"]
    C --> D["Install Common Fonts\napt: fonts-liberation2, fonts-font-awesome,\nfonts-open-sans, fonts-lato, fonts-mononoki"]
    D --> E["Install Linux Dependencies\napt: dbus-x11, libgtk-3-0,\nlibx11-6, libxdamage1, libwayland-client0"]
    E --> F["Install Useful Utilities\napt: xdg-utils, ca-certificates, x11vnc"]
    F --> G["Install Bash Tools\napt: curl, sudo, unzip, vim, wget, xvfb"]
    G --> H["Install Chrome\nwget google-chrome-stable_current_amd64.deb"]
    H --> I["Install Python\napt: python3.13, python3.13-venv\npip install --upgrade pip"]
    I --> J["Set up SeleniumBase\nCOPY sbase/ seleniumbase/ examples/\npip install . + requirements.txt"]
    J --> K["Install Extras\npip install pyautogui playwright\nseleniumbase get cft\nseleniumbase get chromium"]
    K --> L["Download chromedriver\nseleniumbase get chromedriver --path"]
    L --> M["Extra Config\nENV DISPLAY=:99\nXvfb :99 -screen 1 1920x1080x16"]
    M --> N["Entrypoint\nCOPY docker-entrypoint.sh\nCOPY run_docker_test_in_chrome.sh\nENTRYPOINT docker-entrypoint.sh"]
```

Sources: [Dockerfile:1-155]()

---

## Dockerfile Sections in Detail

### Base Image and Environment Variables

[Dockerfile:1-6]()

- Base: `ubuntu:24.04`
- `PYTHONUNBUFFERED=1` — ensures Python output is not buffered
- `PYTHONIOENCODING=UTF-8` — avoids encoding errors in logs
- `DEBIAN_FRONTEND=noninteractive` — prevents apt from blocking on interactive prompts

### Locale Configuration

[Dockerfile:8-22]()

Sets timezone to `America/New_York` and locale to `en_US.UTF-8`. This is important to prevent encoding-related failures in test output and log files.

### System Dependencies

[Dockerfile:24-81]()

Three groups of system packages:

1. **Fingerprint/font packages** — fonts and low-level graphics libs that make the Chrome fingerprint appear closer to a real desktop browser.
2. **Linux dependencies** — shared libraries required by Chrome (`libgtk-3-0`, `libgbm1`, `libnspr4`, etc.).
3. **CLI utilities** — `curl`, `wget`, `xvfb`, `x11vnc`, `vim`, `unzip`.

### Chrome Installation

[Dockerfile:86-89]()

Chrome is installed directly from Google's download endpoint using `wget` and `dpkg`. The `.deb` file is removed after installation to reduce layer size.

### Python 3.13 Installation

[Dockerfile:93-107]()

Python 3.13 is installed from the `deadsnakes` PPA. Key steps:

- `python3.13-venv` and `python3.13-dev` are included for virtual environment support and C extension builds.
- `update-alternatives` registers `python3.13` as `python3`.
- `ensurepip` and `pip` are upgraded after install.
- The existing `/usr/bin/python3` symlink is replaced with a symlink to `python3.13`.

### SeleniumBase Installation

[Dockerfile:117-135]()

The repository source tree is copied into `/SeleniumBase/` inside the image:

```
COPY sbase /SeleniumBase/sbase/
COPY seleniumbase /SeleniumBase/seleniumbase/
COPY examples /SeleniumBase/examples/
COPY integrations /SeleniumBase/integrations/
COPY requirements.txt, setup.py, MANIFEST.in, pytest.ini, setup.cfg, virtualenv_install.sh
```

SeleniumBase is then installed via `pip install .` (editable-free local install). Additional extras installed:

| Command | Purpose |
|---------|---------|
| `pip install pyautogui` | Required for `uc_gui_click_captcha()` and GUI automation in Xvfb |
| `pip install playwright` | Optional Playwright support |
| `seleniumbase get cft` | Chrome for Testing binary |
| `seleniumbase get chromium` | Chromium browser binary |
| `seleniumbase get chromedriver --path` | Downloads matching chromedriver to system `PATH` |

### Virtual Display Configuration

[Dockerfile:144-146]()

```
ENV DISPLAY=":99"
RUN Xvfb :99 -screen 1 1920x1080x16 -nolisten tcp &
```

Sets `DISPLAY=:99` so that Chrome can render to the virtual framebuffer instead of a physical monitor. This is required for non-headless Chrome in a container. The resolution is configured to `1920x1080` with 16-bit color depth.

### Entrypoint

[Dockerfile:151-155]()

```
COPY integrations/docker/docker-entrypoint.sh /
COPY integrations/docker/run_docker_test_in_chrome.sh /
RUN chmod +x *.sh
ENTRYPOINT ["/docker-entrypoint.sh"]
CMD ["/bin/bash"]
```

The default `CMD` is `/bin/bash`, meaning `docker run -it seleniumbase` opens a shell. Passing a script as the `CMD` overrides this.

Sources: [Dockerfile:1-155]()

---

## Entrypoint and Helper Scripts

### `docker-entrypoint.sh`

[integrations/docker/docker-entrypoint.sh:1-4]()

```bash
#!/bin/bash
set -e
echo "***** SeleniumBase Docker Machine *****"
exec "$@"
```

A minimal pass-through entrypoint. It prints a banner and uses `exec "$@"` to forward any arguments passed to `docker run` as shell commands. This allows both interactive use (`docker run -it seleniumbase`) and non-interactive test runs (`docker run seleniumbase ./run_docker_test_in_chrome.sh`).

### `run_docker_test_in_chrome.sh`

[integrations/docker/run_docker_test_in_chrome.sh:1-6]()

```bash
#!/bin/bash
set -e
echo "Running example SeleniumBase test from Docker with headless Chrome..."
cd /SeleniumBase/examples/ && pytest my_first_test.py --browser=chrome --headless
exec "$@"
```

Changes directory to `/SeleniumBase/examples/` and runs `my_first_test.py` with Chrome in headless mode. This script serves as both a smoke test and a usage template.

Sources: [integrations/docker/docker-entrypoint.sh:1-4](), [integrations/docker/run_docker_test_in_chrome.sh:1-6]()

---

## Build and Run Instructions

### Building the Image

**Diagram: Build and Run Paths**

```mermaid
flowchart LR
    subgraph "Host Machine"
        SRC["SeleniumBase\nRepo Root"]
        BUILD["docker build"]
        RUN1["docker run seleniumbase\n./run_docker_test_in_chrome.sh"]
        RUN2["docker run -i -t seleniumbase"]
    end
    subgraph "Container"
        EP["/docker-entrypoint.sh\n(ENTRYPOINT)"]
        BASH["/bin/bash\n(CMD default)"]
        TESTSH["./run_docker_test_in_chrome.sh"]
        PYTEST["pytest my_first_test.py\n--browser=chrome --headless"]
    end
    SRC --> BUILD
    BUILD --> RUN1
    BUILD --> RUN2
    RUN1 --> EP --> TESTSH --> PYTEST
    RUN2 --> EP --> BASH
```

**Standard platforms (Windows / Linux / Intel macOS):**

```
docker build -t seleniumbase .
```

**Apple Silicon (M1/M2/M3/M4):**

Rosetta emulation must be enabled in Docker Desktop before building. Without it, Chrome crashes at launch with `InvalidSessionIdException` and renderer errors.

```
export DOCKER_DEFAULT_PLATFORM=linux/amd64
docker build --platform linux/amd64 -t seleniumbase .
```

Sources: [integrations/docker/ReadMe.md:13-29]()

---

### Running Tests

| Command | Behavior |
|---------|----------|
| `docker run seleniumbase ./run_docker_test_in_chrome.sh` | Runs `my_first_test.py` with headless Chrome; exits after test completes |
| `docker run -i -t seleniumbase` | Opens an interactive shell inside the container |
| `./run_docker_test_in_chrome.sh` *(inside shell)* | Manually runs the example test after entering the container |

To run arbitrary tests, mount a volume or copy files into the container, then invoke `pytest` directly:

```
docker run -it seleniumbase
# inside container:
cd /SeleniumBase/examples/
pytest test_demo_site.py --browser=chrome --headless
```

Sources: [integrations/docker/ReadMe.md:31-46](), [integrations/docker/run_docker_test_in_chrome.sh:1-6]()

---

## Component Relationships

The following diagram maps the runtime components inside the container to their source files.

**Diagram: Container Runtime Components**

```mermaid
flowchart TD
    subgraph "Container File System"
        EPS["/docker-entrypoint.sh\n← integrations/docker/docker-entrypoint.sh"]
        RDS["/run_docker_test_in_chrome.sh\n← integrations/docker/run_docker_test_in_chrome.sh"]
        SBR["/SeleniumBase/\n← COPY sbase/ seleniumbase/ examples/ integrations/"]
        PY["python3.13\n/usr/bin/python3"]
        CHR["google-chrome-stable\n/usr/bin/google-chrome"]
        CD["chromedriver\n(on PATH)\n← seleniumbase get chromedriver --path"]
        XVFB["Xvfb :99\nDISPLAY=:99"]
    end

    EPS -->|"exec args"| RDS
    RDS -->|"pytest my_first_test.py"| SBR
    SBR -->|"browser_launcher.py"| CHR
    SBR -->|"driver management"| CD
    CHR -->|"renders to"| XVFB
    PY --> SBR
```

Sources: [Dockerfile:86-155](), [integrations/docker/docker-entrypoint.sh:1-4](), [integrations/docker/run_docker_test_in_chrome.sh:1-6]()

---

## Container Cleanup

Docker images and containers consume significant disk space. Common cleanup commands:

| Command | Effect |
|---------|--------|
| `docker container prune` | Remove all stopped containers |
| `docker system prune` | Remove stopped containers, dangling images, unused networks |
| `docker rm -f $(docker ps -a -q)` | Force-remove all containers |
| `docker rmi -f $(docker images -q)` | Force-remove all images |

Sources: [integrations/docker/ReadMe.md:47-63]()

---

## Notes and Constraints

- **Headless mode vs. Xvfb**: The container uses `DISPLAY=:99` (Xvfb), not Chrome's `--headless` flag by default. `run_docker_test_in_chrome.sh` explicitly passes `--headless` for the example test, but tests relying on `pyautogui` (e.g., `uc_gui_click_captcha()`) must use the Xvfb display instead of `--headless` to ensure the virtual display is active for mouse actions. [help_docs/uc_mode.md:58-60]().
- **`seleniumbase get cft` and `seleniumbase get chromium`**: Both Chrome for Testing and the Chromium binary are fetched at image build time. The matching `chromedriver` is also placed on `PATH` via `seleniumbase get chromedriver --path`. [Dockerfile:134-140]().
- **Source-based install**: The image installs SeleniumBase from the copied source tree (`pip install .`), not from PyPI. This means the image reflects the exact state of the repo at build time. [Dockerfile:118-131]().
- **x11vnc**: The `x11vnc` utility is installed, allowing a developer to inspect the Xvfb display remotely while tests are running, which is useful for debugging. [Dockerfile:69-69]().

Sources: [Dockerfile:117-154](), [integrations/docker/ReadMe.md:1-70](), [help_docs/uc_mode.md:58-60]()

---

# Page: Cloud and Jenkins Integration

# Cloud and Jenkins Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-nightly-mac.yml](.github/workflows/python-nightly-mac.yml)
- [.github/workflows/python-nightly-ubuntu.yml](.github/workflows/python-nightly-ubuntu.yml)
- [.github/workflows/python-nightly-windows.yml](.github/workflows/python-nightly-windows.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [azure-pipelines.yml](azure-pipelines.yml)
- [examples/iframe_tests.py](examples/iframe_tests.py)
- [examples/unit_tests/ReadMe.md](examples/unit_tests/ReadMe.md)
- [examples/unit_tests/verify_framework.py](examples/unit_tests/verify_framework.py)
- [integrations/__init__.py](integrations/__init__.py)
- [integrations/azure/azure_pipelines/ReadMe.md](integrations/azure/azure_pipelines/ReadMe.md)
- [integrations/azure/jenkins/ReadMe.md](integrations/azure/jenkins/ReadMe.md)
- [integrations/behave/features/__init__.py](integrations/behave/features/__init__.py)
- [integrations/behave/features/steps/__init__.py](integrations/behave/features/steps/__init__.py)
- [integrations/google_cloud/ReadMe.md](integrations/google_cloud/ReadMe.md)
- [integrations/linux/Linuxfile.sh](integrations/linux/Linuxfile.sh)
- [integrations/linux/ReadMe.md](integrations/linux/ReadMe.md)
- [integrations/linux/Xvfb_launcher.sh](integrations/linux/Xvfb_launcher.sh)
- [integrations/linux/jenkins_permissions.sh](integrations/linux/jenkins_permissions.sh)
- [integrations/linux/tomcat_permissions.sh](integrations/linux/tomcat_permissions.sh)
- [integrations/selenium_grid/ReadMe.md](integrations/selenium_grid/ReadMe.md)

</details>



This page documents deploying SeleniumBase on cloud-hosted Linux VMs and running tests through Jenkins CI. It details instance provisioning on **Google Cloud Platform (GCP)** and **Microsoft Azure**, the shell scripts that configure each environment, Xvfb setup for headless display, Jenkins job creation, managed CI pipelines via `azure-pipelines.yml`, and optional MySQL test-result reporting.

For managed CI services rather than self-hosted Jenkins VMs, see the [Azure Pipelines](#azure-pipelines-integration-azure-pipelinesyml) section below. For containerized deployments, see [10.3](). For GitHub Actions, see [10.2](). For database reporting internals, see [8.3]().

---

## Overview

Both GCP and Azure cloud integrations follow a standardized initialization flow: provision a Linux VM with Jenkins pre-installed, clone the SeleniumBase repository to the root directory, execute environment configuration scripts, launch Xvfb, install dependencies, and run pytest commands within a Jenkins freestyle job.

**Deployment flow diagram:**

```mermaid
flowchart TD
    A["Cloud VM (GCP or Azure)"] --> B["Clone SeleniumBase repo to /"]
    B --> C["cd integrations/linux/"]
    C --> D["Grant jenkins/tomcat sudo\n(jenkins_permissions.sh\nor tomcat_permissions.sh)"]
    D --> E["su to jenkins/tomcat user"]
    E --> F["Run Linuxfile.sh\n(install OS deps, Python, Chrome)"]
    F --> G["Run Xvfb_launcher.sh\n(start virtual display)"]
    G --> H["pip install -r requirements.txt"]
    H --> I["python setup.py develop"]
    I --> J["seleniumbase install chromedriver"]
    J --> K["pytest examples/my_first_test.py --headless"]
    K --> L["Configure Jenkins Job\n(Execute shell)"]
```

Sources: [integrations/google_cloud/ReadMe.md:1-141](), [integrations/azure/jenkins/ReadMe.md:1-248]()

---

## Linux Integration Scripts

All cloud and Jenkins environments rely on shared setup scripts located in `integrations/linux/`. These scripts handle package installation, user permissions, and virtual display setup.

| Script Path | Purpose |
|---|---|
| `integrations/linux/Linuxfile.sh` | Installs OS-level dependencies, system packages, Python, Firefox, Chrome, and Chromedriver [integrations/linux/Linuxfile.sh:1-86]() |
| `integrations/linux/Xvfb_launcher.sh` | Initializes the Xvfb virtual framebuffer on display `:99` for headless GUI execution |
| `integrations/linux/tomcat_permissions.sh` | Grants the `tomcat` user (GCP Bitnami Jenkins) passwordless `sudo` privileges |
| `integrations/linux/jenkins_permissions.sh` | Grants the `jenkins` user (Azure Jenkins) passwordless `sudo` privileges |

The Xvfb virtual display is mandatory when running non-headless browsers or GUI-dependent automation tasks (such as `pyautogui` captchas) on a remote Linux server without a physical display device.

> **Note on UC Mode:** Undetectable Chrome Mode (UC Mode) is detectable under native headless flags. On Linux servers, utilizing Xvfb with `--xvfb` ensures that GUI-based captcha-solving functions work correctly. See [4.3]() for more details.

Sources: [integrations/google_cloud/ReadMe.md:38-65](), [integrations/azure/jenkins/ReadMe.md:73-103](), [integrations/linux/ReadMe.md:1-3](), [integrations/linux/Linuxfile.sh:1-86](), [integrations/linux/Xvfb_launcher.sh:1-5]()

---

## Google Cloud Platform (GCP) Setup

### Instance Provisioning

The GCP deployment uses the **Jenkins Certified by Bitnami** image available on the Google Cloud Platform Cloud Launcher [integrations/google_cloud/ReadMe.md:17-18](). The Jenkins process executes under the `tomcat` system user [integrations/google_cloud/ReadMe.md:51-51]().

### Step-by-Step Summary

| Step | Action | Detail / Code Reference |
|---|---|---|
| 1 | Cloud Launcher | Navigate to `console.cloud.google.com/launcher`, select "Jenkins Certified by Bitnami" [integrations/google_cloud/ReadMe.md:10-17]() |
| 2 | Launch instance | Choose a target zone, name the instance, and click Create [integrations/google_cloud/ReadMe.md:19-21]() |
| 3 | SSH Connection | Open the browser-based SSH window from the GCP VM instance control panel [integrations/google_cloud/ReadMe.md:27-27]() |
| 4 | Clone repository | `cd / && sudo git clone https://github.com/seleniumbase/SeleniumBase.git` [integrations/google_cloud/ReadMe.md:32-33]() |
| 5 | Navigate directory | `cd SeleniumBase/integrations/linux/` [integrations/google_cloud/ReadMe.md:39-39]() |
| 6 | Grant sudo | `./tomcat_permissions.sh` [integrations/google_cloud/ReadMe.md:45-45]() |
| 7 | Switch user | `sudo su tomcat && bash` [integrations/google_cloud/ReadMe.md:51-52]() |
| 8 | Install OS dependencies | `./Linuxfile.sh` [integrations/google_cloud/ReadMe.md:58-59]() |
| 9 | Start Xvfb | `./Xvfb_launcher.sh` [integrations/google_cloud/ReadMe.md:64-65]() |
| 10 | Install SeleniumBase | `sudo pip install -r requirements.txt --upgrade && sudo python setup.py develop` [integrations/google_cloud/ReadMe.md:76-82]() |
| 11 | Verify installation | `pytest examples/my_first_test.py --headless` [integrations/google_cloud/ReadMe.md:90-90]() |
| 12 | Configure Jenkins job | Add an "Execute shell" build step invoking pytest [integrations/google_cloud/ReadMe.md:122-126]() |

Sources: [integrations/google_cloud/ReadMe.md:8-140](), [integrations/linux/tomcat_permissions.sh:1-10]()

### GCP Jenkins Job Configuration

Within the Jenkins job configuration interface, under **Source Code Management**, choose Git and specify the target repository URL [integrations/google_cloud/ReadMe.md:120-121](). Under **Build > Execute shell**, define the build command:

```zsh
pytest examples/my_first_test.py --headless
```

Successful execution results in a blue indicator in the Jenkins dashboard; failures result in a red indicator [integrations/google_cloud/ReadMe.md:133-134]().

Sources: [integrations/google_cloud/ReadMe.md:109-135]()

---

## Microsoft Azure Setup

### Jenkins on Azure VM

The Azure deployment utilizes the **Jenkins (Publisher: Microsoft)** image from the Azure Marketplace [integrations/azure/jenkins/ReadMe.md:13-13](). Jenkins runs under the `jenkins` system user [integrations/azure/jenkins/ReadMe.md:88-88](), using a recommended minimum VM size of **B2s** [integrations/azure/jenkins/ReadMe.md:33-35]().

Connect to the provisioned instance via SSH using its Public IP address [integrations/azure/jenkins/ReadMe.md:53-58]():

```zsh
ssh USERNAME@IP_ADDRESS
```

For secure local access to the Jenkins web UI, set up SSH port forwarding from a local terminal session [integrations/azure/jenkins/ReadMe.md:152-154]():

```zsh
ssh -L 127.0.0.1:8080:localhost:8080 USERNAME@DNS_NAME
```

Access the UI at `http://127.0.0.1:8080/` [integrations/azure/jenkins/ReadMe.md:158-160]() and retrieve the administrator password from the remote machine [integrations/azure/jenkins/ReadMe.md:167-167]():

```zsh
sudo cat /var/lib/jenkins/secrets/initialAdminPassword
```

Sources: [integrations/azure/jenkins/ReadMe.md:1-168]()

### Step-by-Step Summary

| Step | Action | Detail / Code Reference |
|---|---|---|
| 4 | Clone repository | `cd / && sudo git clone https://github.com/seleniumbase/SeleniumBase.git` [integrations/azure/jenkins/ReadMe.md:69-70]() |
| 5 | Navigate directory | `cd SeleniumBase/integrations/linux/` [integrations/azure/jenkins/ReadMe.md:76-77]() |
| 6 | Grant sudo | `./jenkins_permissions.sh` [integrations/azure/jenkins/ReadMe.md:82-82]() |
| 7 | Switch user | `sudo su jenkins && bash` [integrations/azure/jenkins/ReadMe.md:88-89]() |
| 8 | Install OS dependencies | `./Linuxfile.sh` [integrations/azure/jenkins/ReadMe.md:95-96]() |
| 9 | Start Xvfb | `./Xvfb_launcher.sh` [integrations/azure/jenkins/ReadMe.md:101-102]() |
| 10 | Target SB directory | `cd /SeleniumBase` [integrations/azure/jenkins/ReadMe.md:107-108]() |
| 11 | Install requirements | `sudo pip install -r requirements.txt --upgrade` [integrations/azure/jenkins/ReadMe.md:113-114]() |
| 12 | Install package | `sudo python setup.py develop` [integrations/azure/jenkins/ReadM.md:119-120]() |
| 13 | Install chromedriver | `sudo seleniumbase install chromedriver` [integrations/azure/jenkins/ReadMe.md:125-126]() |
| 14 | Verify test execution | `pytest examples/my_first_test.py --headless --browser=chrome` [integrations/azure/jenkins/ReadMe.md:135-136]() |

Sources: [integrations/azure/jenkins/ReadMe.md:64-248](), [integrations/linux/jenkins_permissions.sh:1-9]()

---

## Azure Pipelines Integration (`azure-pipelines.yml`)

For managed CI pipelines on Azure DevOps rather than self-hosted Jenkins VMs, SeleniumBase provides a pipeline definition file (`azure-pipelines.yml`) [azure-pipelines.yml:1-102](). 

The pipeline runs across a matrix of Python versions on `Ubuntu-22.04` hosts, executing installation steps, dependency setup, and verification suites [azure-pipelines.yml:7-47](). Test results are published via JUnit XML output tasks [azure-pipelines.yml:84-88]().

```yaml
jobs:
- job: 'Test'
  pool:
    vmImage: 'Ubuntu-22.04'
  strategy:
    matrix:
      Python3_10:
        python.version: '3.10'
      Python3_11:
        python.version: '3.11'
  steps:
  - task: UsePythonVersion@0
    inputs:
      versionSpec: '$(python.version)'
  - script: python -m pip install --upgrade pip && pip install .
    displayName: 'Install SeleniumBase'
  - script: python -m pytest examples/boilerplates/boilerplate_test.py --browser=chrome --headless -v -s --junit-xml=junit/test-results.xml
    displayName: 'Run boilerplates'
```

Sources: [azure-pipelines.yml:1-102](), [integrations/azure/azure_pipelines/ReadMe.md:1-78]()

---

## MySQL Reporting Integration

GCP and Azure Jenkins instances can be configured to stream test outcomes directly into a centralized MySQL database. This requires provisioning a separate MySQL database instance [integrations/google_cloud/ReadMe.md:144-152]().

### Setup Flow

```mermaid
flowchart TD
    A["GCP Cloud Launcher"] --> B["Launch MySQL Instance\n(separate VM)"]
    B --> C["Note External IP,\nadmin username/password"]
    C --> D["MySQL Workbench:\ncreate schema test_db"]
    D --> E["Run create_db_tables.sql\n(seleniumbase/core/create_db_tables.sql)"]
    E --> F["Update seleniumbase/config/settings.py\nwith MySQL credentials"]
    F --> G["Jenkins job Execute shell:\npytest examples/test_suite.py\n--headless --with-db_reporting"]
    G --> H["Rows appear in MySQL tables\non each test run"]
```

Sources: [integrations/google_cloud/ReadMe.md:142-197]()

### Configuration Summary

| Configuration Task | Target File / Tool | Action |
|---|---|---|
| Database Credentials | `seleniumbase/config/settings.py` | Populate database connection host, username, and password [integrations/google_cloud/ReadMe.md:154-160]() |
| Schema Creation | MySQL Workbench | Create target database schema named `test_db` [integrations/google_cloud/ReadMe.md:170-172]() |
| Table Initialization | `seleniumbase/core/create_db_tables.sql` | Execute schema definitions against `test_db` [integrations/google_cloud/ReadMe.md:174-176]() |
| Execution Flag | Jenkins Job Shell | Append `--with-db_reporting` to pytest commands [integrations/google_cloud/ReadMe.md:138-138]() |

Sources: [integrations/google_cloud/ReadMe.md:142-197]()

---

## Environment Comparison

| Configuration Parameter | GCP (Bitnami Jenkins) | Azure (Microsoft Jenkins) |
|---|---|---|
| Default Jenkins User | `tomcat` [integrations/google_cloud/ReadMe.md:51]() | `jenkins` [integrations/azure/jenkins/ReadMe.md:88]() |
| Permission Script | `tomcat_permissions.sh` [integrations/linux/tomcat_permissions.sh:1]() | `jenkins_permissions.sh` [integrations/linux/jenkins_permissions.sh:1]() |
| Remote Access | GCP Console Browser SSH [integrations/google_cloud/ReadMe.md:27]() | Standard `ssh` client [integrations/azure/jenkins/ReadMe.md:57]() |
| Dashboard Access | Direct HTTP binding [integrations/google_cloud/ReadMe.md:107]() | Requires SSH Port Forwarding [integrations/azure/jenkins/ReadMe.md:154]() |
| MySQL Integration | Documented workflow [integrations/google_cloud/ReadMe.md:144]() | External configuration required |

Sources: [integrations/google_cloud/ReadMe.md:1-197](), [integrations/azure/jenkins/ReadMe.md:1-248](), [integrations/linux/ReadMe.md:1-3]()

---

## Code Entity Map

This diagram associates cloud deployment documentation and shell scripts with their corresponding repository entities.

```mermaid
flowchart LR
    subgraph "Cloud Integration Docs"
        gcp_readme["integrations/google_cloud/ReadMe.md"]
        azure_jenkins["integrations/azure/jenkins/ReadMe.md"]
        azure_pipelines["azure-pipelines.yml"]
    end

    subgraph "Linux Configuration Scripts"
        linuxfile["integrations/linux/Linuxfile.sh"]
        xvfb["integrations/linux/Xvfb_launcher.sh"]
        tomcat_perm["integrations/linux/tomcat_permissions.sh"]
        jenkins_perm["integrations/linux/jenkins_permissions.sh"]
    end

    subgraph "Core Framework Modules"
        settings["seleniumbase/config/settings.py"]
        create_db["seleniumbase/core/create_db_tables.sql"]
        setup_py["setup.py"]
    end

    gcp_readme --> tomcat_perm
    gcp_readme --> linuxfile
    gcp_readme --> xvfb
    gcp_readme --> settings
    gcp_readme --> create_db

    azure_jenkins --> jenkins_perm
    azure_jenkins --> linuxfile
    azure_jenkins --> xvfb

    azure_pipelines --> setup_py
    linuxfile --> setup_py
```

Sources: [integrations/google_cloud/ReadMe.md:1-197](), [integrations/azure/jenkins/ReadMe.md:1-248](), [azure-pipelines.yml:1-102](), [integrations/linux/Linuxfile.sh:1-86]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [_config.yml](_config.yml)
- [examples/ReadMe.md](examples/ReadMe.md)
- [examples/cdp_mode/ReadMe.md](examples/cdp_mode/ReadMe.md)
- [examples/example_logs/ReadMe.md](examples/example_logs/ReadMe.md)
- [examples/raw_parameter_script.py](examples/raw_parameter_script.py)
- [help_docs/ReadMe.md](help_docs/ReadMe.md)
- [help_docs/cdp_mode_methods.md](help_docs/cdp_mode_methods.md)
- [help_docs/customizing_test_runs.md](help_docs/customizing_test_runs.md)
- [help_docs/features_list.md](help_docs/features_list.md)
- [help_docs/recorder_mode.md](help_docs/recorder_mode.md)
- [mcp_servers/.mcp.json](mcp_servers/.mcp.json)
- [mcp_servers/README.md](mcp_servers/README.md)
- [mcp_servers/__init__.py](mcp_servers/__init__.py)
- [mcp_servers/pyproject.toml](mcp_servers/pyproject.toml)
- [mcp_servers/requirements.txt](mcp_servers/requirements.txt)
- [mcp_servers/server.py](mcp_servers/server.py)
- [mcp_servers/setup.cfg](mcp_servers/setup.cfg)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs_build/prepare.py](mkdocs_build/prepare.py)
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
- [server.json](server.json)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the SeleniumBase framework. It is intended to help onboarding engineers navigate the architectural layers from high-level CLI commands to low-level driver manipulations.

## Purpose and Scope
The scope of this glossary covers core architectural classes, browser operational modes, specialized binary distributions, tooling extensions, and configuration flags within the SeleniumBase codebase.

Sources: [seleniumbase/fixtures/base_case.py:1-36](), [README.md:1-53]()

---

## Core Framework Concepts

### BaseCase
The primary class that users inherit from to create tests. It extends `unittest.TestCase` and provides the functional API for browser automation.
*   **Implementation**: Defined in [seleniumbase/fixtures/base_case.py:110-112]().
*   **Role**: Manages the test lifecycle (`setUp`, `tearDown`) and provides a wrapper around WebDriver methods to include auto-waiting and simplified syntax.
*   **Data Flow**: When a test starts, `BaseCase` initializes variables and links with the underlying driver launcher [seleniumbase/fixtures/base_case.py:117-173]().

### Auto-Wait
A mechanism built into `BaseCase` methods (like `click()`, `type()`, `assert_element()`) that automatically waits for elements to be visible and interactive before performing an action.
*   **Implementation**: Utilizes `page_actions.wait_for_element_visible()` [seleniumbase/fixtures/page_actions.py:330-335]().
*   **Logic**: It loops until the element is found or a timeout (defined in `settings.py`) is reached [seleniumbase/config/settings.py:18-20]().

### Deferred Assertions
A "soft assertion" system that allows a test to continue even after an assertion fails, collecting all failures to be reported at the end of the test.
*   **Code Pointer**: Handled via deferred assert counters and failure collection lists in [seleniumbase/fixtures/base_case.py:160-161]().

### pytester
A built-in pytest plugin required by SeleniumBase for testing pytest plugins and running isolated test environments.
*   **Code Pointer**: Declared in [seleniumbase/plugins/pytest_plugin.py:22]().

Sources: [seleniumbase/fixtures/base_case.py:110-173](), [seleniumbase/plugins/pytest_plugin.py:22]()

---

## Browser Operational Modes and Binaries

SeleniumBase supports distinct modes of operation and specialized browser binary distributions.

| Mode / Binary | Flag / Constant | Description | Key Code Entity |
| :--- | :--- | :--- | :--- |
| **Standard** | (Default) | Standard Selenium WebDriver interaction. | `webdriver.Chrome` |
| **UC Mode** | `--uc` / `--undetected` | Undetected Chrome Mode; patches `chromedriver` to bypass bot detection. | `seleniumbase.core.browser_launcher` |
| **CDP Mode** | `--cdp` | Controls the browser via Chrome DevTools Protocol for maximum stealth. | `seleniumbase.core.sb_cdp.CDPMethods` |
| **CfT** | `--cft` | Chrome for Testing distribution used for consistent browser automation. | `seleniumbase.drivers.cft_drivers` |
| **CHS** | `--chs` | Chrome-Headless-Shell distribution for lightweight headless execution. | `seleniumbase.drivers.chs_drivers` |

### UC Mode (Undetected Chrome)
A specialized mode that uses a modified driver (`uc_driver`) to avoid being detected as an automated bot.
*   **Mechanism**: Disconnects and reconnects the WebDriver from the browser at strategic intervals [examples/cdp_mode/ReadMe.md:25-26]().
*   **Key Flag**: `--uc` or `--undetected` [seleniumbase/plugins/pytest_plugin.py:110]().

### CDP Mode (Chrome DevTools Protocol)
A mode that bypasses WebDriver entirely for certain actions, communicating directly with the browser's internal protocol via MyCDP.
*   **Implementation**: Managed by the `CDPMethods` class [seleniumbase/core/sb_cdp.py:23-27]().
*   **Entry Point**: Activated via `sb.activate_cdp_mode(url)` [examples/cdp_mode/ReadMe.md:117]().

### Xvfb (X Virtual Framebuffer)
A display server implementing the X11 display server protocol, allowing SeleniumBase to run GUI tests on headless Linux servers without a physical display.
*   **Code Pointer**: Controlled via the `--xvfb` flag in the pytest plugin [seleniumbase/plugins/pytest_plugin.py:77]().

### System Architecture: Stealth Modes
The following diagram illustrates how the different stealth modes interact with the browser and the underlying drivers.

**Stealth Architecture Flowchart**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Test Script"]
    end

    subgraph "Code Entity Space"
        B["BaseCase (base_case.py)"]
        C["browser_launcher.py"]
        D["UC Driver (uc_driver)"]
        E["CDP Driver (sb_cdp.py)"]
        F["Chrome Browser"]
    end

    A -->|"calls self.open()"| B
    B -->|"requests driver"| C
    C -->|"--uc flag"| D
    C -->|"activate_cdp_mode()"| E
    D -->|"Patches & Connects"| F
    E -->|"Direct CDP Pipe"| F
```
**Sources**: [seleniumbase/fixtures/base_case.py:110-112](), [seleniumbase/core/browser_launcher.py:20-42](), [examples/cdp_mode/ReadMe.md:23-28](), [seleniumbase/core/sb_cdp.py:23-27]().

---

## Infrastructure, Tooling, and Advanced Features

### sbase (CLI)
The unified command-line interface for SeleniumBase, providing utilities for driver installation, project scaffolding, and recording.
*   **Implementation**: Dispatched via `seleniumbase/console_scripts/run.py`.

### Dashboard
A real-time HTML reporting system that updates as tests run, providing visual status indicators and metrics.
*   **Code Pointer**: Configured in `pytest_plugin.py` via the `--dashboard` flag [seleniumbase/plugins/pytest_plugin.py:115]().
*   **Constants**: UI elements and refresh rates are defined in `constants.Dashboard` [seleniumbase/fixtures/constants.py:106-117]().

### Demo Mode
An execution mode that slows down test actions and highlights elements on the page with animations to allow human observation.
*   **Code Pointer**: Enabled via `--demo` [seleniumbase/plugins/pytest_plugin.py:87]().

### MasterQA
A hybrid automation/manual testing tool that allows human verification during an automated test run via interactive popup dialogs.
*   **Code Pointer**: Located in `seleniumbase/masterqa/master_qa.py`.

### MCP Server (Model Context Protocol)
An integration server that exposes SeleniumBase automation and Pure CDP Mode tools to AI agent harnesses.
*   **Code Pointer**: Located in `mcp_servers/server.py`.

### CasePlans
Test case management system integrated within SeleniumBase utilizing Markdown technology for describing test plans.
*   **Code Pointer**: Documented in `help_docs/case_plans.md`.

Sources: [seleniumbase/plugins/pytest_plugin.py:87](), [seleniumbase/plugins/pytest_plugin.py:115](), [seleniumbase/fixtures/constants.py:106-117]()

---

## Code Entity Mapping

This diagram bridges the conceptual actions performed by an engineer to the specific classes and modules in the codebase.

**Action to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Action1["Wait for Element"]
        Action2["Launch Browser"]
        Action3["Execute CDP Script"]
        Action4["Log Failures"]
    end

    subgraph "Code Entity Space"
        Module1["page_actions.py"]
        Module2["browser_launcher.py"]
        Module3["sb_cdp.py"]
        Module4["log_helper.py"]
    end

    Action1 --- Module1
    Action2 --- Module2
    Action3 --- Module3
    Action4 --- Module4

    Module1 -.->|"uses"| Module2
    Module3 -.->|"wraps"| Module2
```
**Sources**: [seleniumbase/fixtures/page_actions.py:1-10](), [seleniumbase/core/browser_launcher.py:1-15](), [seleniumbase/core/sb_cdp.py:1-25]().

---

## Abbreviations & Jargon

*   **CDP**: Chrome DevTools Protocol [examples/cdp_mode/ReadMe.md:5]().
*   **UC**: Undetected Chrome [seleniumbase/plugins/pytest_plugin.py:110]().
*   **CfT**: Chrome for Testing [seleniumbase/core/browser_launcher.py:26]().
*   **CHS**: Chrome-Headless-Shell [seleniumbase/core/browser_launcher.py:27]().
*   **MCP**: Model Context Protocol [mcp_servers/README.md:1]().
*   **SJW**: Skip JS Waits (CLI flag `--sjw`) [seleniumbase/plugins/pytest_plugin.py:70]().
*   **PLS**: Page Load Strategy (e.g., "normal", "eager", "none") [seleniumbase/fixtures/constants.py:69-73]().
*   **POM**: Page Object Model, a design pattern for organizing selectors.

**Sources**:
- [seleniumbase/fixtures/base_case.py]()
- [seleniumbase/core/browser_launcher.py]()
- [seleniumbase/fixtures/constants.py]()
- [seleniumbase/plugins/pytest_plugin.py]()
- [seleniumbase/core/sb_cdp.py]()
- [examples/cdp_mode/ReadMe.md]()
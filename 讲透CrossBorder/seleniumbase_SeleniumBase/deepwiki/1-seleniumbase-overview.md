<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 1 SeleniumBase Overview · fetched 2026-11-17 -->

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


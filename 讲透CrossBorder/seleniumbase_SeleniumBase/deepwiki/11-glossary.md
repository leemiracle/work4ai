<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 11 Glossary · fetched 2026-11-17 -->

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
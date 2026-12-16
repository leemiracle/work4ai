<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 3 Core Framework · fetched 2026-11-17 -->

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


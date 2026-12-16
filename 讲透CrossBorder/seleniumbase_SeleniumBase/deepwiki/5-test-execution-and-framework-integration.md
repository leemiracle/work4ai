<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 5 Test Execution and Framework Integration · fetched 2026-11-17 -->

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


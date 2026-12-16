<!-- source: DeepWiki mcp.deepwiki.com · repo seleniumbase/SeleniumBase · page 9 API Reference · fetched 2026-11-17 -->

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


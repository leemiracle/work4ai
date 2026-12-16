<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · page 7 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/html_builder/models/ir_ui_view.py](addons/html_builder/models/ir_ui_view.py)
- [addons/spreadsheet/tests/test_currency_rate.py](addons/spreadsheet/tests/test_currency_rate.py)
- [addons/test_website/tests/test_views_during_module_operation.py](addons/test_website/tests/test_views_during_module_operation.py)
- [addons/web/controllers/dataset.py](addons/web/controllers/dataset.py)
- [addons/website/models/ir_binary.py](addons/website/models/ir_binary.py)
- [addons/website/models/ir_model_data.py](addons/website/models/ir_model_data.py)
- [addons/website/models/ir_module_module.py](addons/website/models/ir_module_module.py)
- [addons/website/models/theme_models.py](addons/website/models/theme_models.py)
- [addons/website/tests/test_custom_snippets.py](addons/website/tests/test_custom_snippets.py)
- [addons/website/tests/test_page_manager.py](addons/website/tests/test_page_manager.py)
- [addons/website/tests/test_redirect.py](addons/website/tests/test_redirect.py)
- [addons/website/tests/test_theme.py](addons/website/tests/test_theme.py)
- [addons/website/tests/test_views_inherit_module_update.py](addons/website/tests/test_views_inherit_module_update.py)
- [addons/website/tests/test_website_favicon.py](addons/website/tests/test_website_favicon.py)
- [odoo/addons/base/models/ir_model.py](odoo/addons/base/models/ir_model.py)
- [odoo/addons/base/tests/test_ir_model.py](odoo/addons/base/tests/test_ir_model.py)
- [odoo/addons/base/views/ir_model_views.xml](odoo/addons/base/views/ir_model_views.xml)
- [odoo/addons/base/views/res_groups_views.xml](odoo/addons/base/views/res_groups_views.xml)
- [odoo/addons/test_base/tests/test_orm/test_fields.py](odoo/addons/test_base/tests/test_orm/test_fields.py)
- [odoo/addons/test_http/tests/test_echo_reply.py](odoo/addons/test_http/tests/test_echo_reply.py)
- [odoo/addons/test_translation/tests/test_related_translation.py](odoo/addons/test_translation/tests/test_related_translation.py)
- [odoo/addons/test_web/tests/test_read_group_formatted.py](odoo/addons/test_web/tests/test_read_group_formatted.py)
- [odoo/addons/test_web/tests/test_web_fill_temporal.py](odoo/addons/test_web/tests/test_web_fill_temporal.py)
- [odoo/http/server.py](odoo/http/server.py)
- [odoo/orm/environments.py](odoo/orm/environments.py)
- [odoo/orm/fields.py](odoo/orm/fields.py)
- [odoo/orm/fields_binary.py](odoo/orm/fields_binary.py)
- [odoo/orm/fields_relational.py](odoo/orm/fields_relational.py)
- [odoo/orm/fields_textual.py](odoo/orm/fields_textual.py)
- [odoo/orm/model_classes.py](odoo/orm/model_classes.py)
- [odoo/orm/models.py](odoo/orm/models.py)
- [odoo/orm/registry.py](odoo/orm/registry.py)
- [odoo/service/model.py](odoo/service/model.py)
- [odoo/service/server.py](odoo/service/server.py)
- [odoo/tests/common.py](odoo/tests/common.py)

</details>



The Odoo testing infrastructure encompasses a comprehensive strategy for verifying both backend and frontend functionality. It supports Python unit tests for server-side logic, a JavaScript test runner tailored for client components, and a tour-based system for simulating user interactions in the browser. The framework ensures isolation, integration, and automation across layers, facilitating robust and maintainable code.

## Python Testing Framework

Odoo’s Python testing framework is built on top of Python's `unittest` module, extended with utilities tailored for transactional database handling, HTTP testing, and modular test tagging. Tests generally run inside isolated database transactions that are rolled back at the end of each test to guarantee repeatability and avoid side effects.

### Core Test Classes

- **`BaseCase`**  
  The root test class providing basic functionality and assertions for Odoo tests [odoo/tests/common.py:465-466]().  

- **`TransactionCase`**  
  The most widely used test case. It wraps each test method execution inside a database transaction which is rolled back afterward, ensuring a clean database state for each test. It also manages environment creation and ORM setup [odoo/tests/common.py:656-660]().  

- **`HttpCase`**  
  Designed for tests that require a live HTTP server, including tours and controller integration. It includes methods such as `browser_js` that launch headless Chrome instances to execute JavaScript-based scenarios [odoo/tests/common.py:1515-1518]().  

- **`standalone` Decorator**  
  Marks tests that execute operations disallowed in standard transactional cases, such as installing or uninstalling modules during the test lifecycle [odoo/tests/common.py:165-182]().  

### Testing Utilities and Helpers

- **User Creation Helper** (`new_test_user`)  
  Quickly creates a user with specified groups and permissions for testing purposes, simplifying test setup [odoo/tests/common.py:195-200]().  

- **Form**  
  Simulates user interactions with form views respecting on-change events and validations, used to create and manipulate records in tests [odoo/tests/common.py:93-105]().  

- **Logger Muting**  
  The `mute_logger` utility suppresses logs from specific sources during tests to reduce noise [odoo/tools/misc.py:67]().  

- **XML Schema Validation**  
  Decorator `test_xsd` validates XML outputs against XSD schemas to ensure structural correctness [odoo/tests/common.py:185-192]().  

### Registry and Locking

The test framework maintains a global `RegistryRLock` to control access to the database registry during tests. This lock is acquired at the start of the test suite and carefully managed to avoid concurrency issues while opening test cursors [odoo/tests/common.py:141-150](). The `release_test_lock` context manager is used to temporarily release and reacquire this lock in critical sections [odoo/tests/common.py:153-163]().

### Transaction Isolation and Cursor Flushing

To simulate commit behavior without actual commits inside tests, the test framework provides a `flushing_cursor` context manager that simulates flushing database cursor state. This enables test cursors to observe database changes even though the transaction is not committed [odoo/tests/common.py:170-203]().

**Sources:**  
[odoo/tests/common.py:93-105](), [odoo/tests/common.py:141-150](), [odoo/tests/common.py:153-163](), [odoo/tests/common.py:165-182](), [odoo/tests/common.py:185-192](), [odoo/tests/common.py:195-200](), [odoo/tests/common.py:465-466](), [odoo/tests/common.py:656-660](), [odoo/tests/common.py:1515-1518](), [odoo/tools/misc.py:67]()

---

## JavaScript Testing with Hoot and Tours

Odoo’s frontend testing employs the Hoot test runner alongside tour-based UI testing to verify client-side logic, user workflows, and integration with backend services.

### Hoot JavaScript Test Runner

Hoot is a modern testing framework optimized for the Owl components system and general web client code. It features:

- **Suite and Test Registration**  
  Test suites and test jobs are defined via constructs similar to `describe` and `test` (also aliased as `it`) which register jobs within Hoot’s runner [addons/web/static/lib/hoot/core/runner.js:4-10](), [addons/web/static/lib/hoot/core/runner.js:47-49]().  

- **Filtering and Configuration**  
  Supports test filtering via URL parameters, enabling targetted execution. Test environment mockups for global objects such as `window` and `Date` ensure repeatable tests [addons/web/static/lib/hoot/core/runner.js:43-50]().  

- **Mocking**  
  Network requests are mocked through `mockFetch` and related utilities to isolate frontend logic from actual backend dependencies [addons/web/static/lib/hoot/mock/network.js:48]().  

- **Time and Environment Control**  
  Timeouts, animation frames, and timers are mocked synchronously via `setupTime`, ensuring deterministic test timing [addons/web/static/lib/hoot/core/runner.js:5-7]().  

- **DOM Helpers from hoot-dom**  
  Utilities to query elements, simulate user events, and manipulate the DOM are provided by hoot-dom helpers such as `queryAll`, `getActiveElement`, and `triggerEvent` [addons/web/static/lib/hoot-dom/helpers/dom.js:3-18]().  

### Hoot Runner Component Mapping Diagram

```mermaid
graph TD
    subgraph "Hoot Runner (runner.js)"
        Runner["Runner"]:::code
        Suites["Suite / Test Registry"]:::code
        Config["JobConfig"]:::code
    end

    subgraph "Mocking Layer (mock/)"
        NetworkMock["mockFetch / MockXMLHttpRequest"]:::code
        WindowMock["setupWindow / applyPropertyDescriptors"]:::code
        TimeMock["setupTime / mockedSetTimeout"]:::code
    end

    subgraph "DOM Helpers (hoot-dom/)"
        DOMQueries["queryAll / queryAny"]:::code
        EventSim["triggerEvent / fill"]:::code
    end

    Runner --> Suites
    Runner --> Config
    Suites --> WindowMock
    WindowMock --> NetworkMock
    WindowMock --> TimeMock
    Suites --> DOMQueries
    Suites --> EventSim

    classDef code fill:#fff,stroke:#333,stroke-width:2px,color:#000;
```

### Tour-based UI Testing

Tours are sequences of scripted browser interactions designed to simulate end-user workflows. They are primarily implemented in JavaScript but executed in the context of the test HTTP server:

- **Tour Definition and Ajax Execution**  
  Each tour step defines a trigger (usually a CSS selector) and an action (click, fill, etc.). The `HttpCase.browser_js` method runs tours by loading pages in headless Chrome and executing the JS steps [odoo/tests/common.py:1515-1518]().  

- **User Interaction Simulation**  
  The `hoot-dom` library provides the primitives to fill inputs, click buttons, and dispatch events in the virtual DOM context [addons/web/static/lib/hoot-dom/helpers/dom.js:10](), [addons/web/static/lib/hoot-dom/helpers/events.js:6]().

- **Step Timeouts**  
  Tour steps use the `BROWSER_WAIT` constant to set the maximum wait duration for a step before failing, ensuring that tests are fast and deterministic [odoo/tests/common.py:110-113]().

**Sources:**  
[addons/web/static/lib/hoot/core/runner.js:4-10](), [addons/web/static/lib/hoot/core/runner.js:31-35](), [addons/web/static/lib/hoot/core/runner.js:43-50](), [addons/web/static/lib/hoot/core/runner.js:47-49](), [addons/web/static/lib/hoot/core/expect.js:1-20](), [addons/web/static/lib/hoot/core/expect.js:49-50](), [addons/web/static/lib/hoot/hoot_utils.js:39-40](), [addons/web/static/lib/hoot/mock/network.js:48](), [addons/web/static/lib/hoot-dom/helpers/dom.js:3-18](), [odoo/tests/common.py:115](), [odoo/tests/common.py:1515-1518]()

---

## Performance Profiling and Cache Testing

Odoo includes profiling tools and instrumentation to analyze performance and ORM cache efficiency during test runs, facilitating optimization and regression detection.

### Profiling Tools

- **Collector Classes**  
  Profilers such as `SQLCollector` capture executed SQL queries along with their associated stack traces, enabling detection of slow or excessive queries [odoo/tools/profiler.py:83-110](), [odoo/tools/profiler.py:168-173]().  

- **`force_hook` Utility**  
  For long-running calls that do not release the Python GIL, `force_hook` periodically forces collectors to snapshot stack traces, allowing better profiling visibility [odoo/tools/profiler.py:71-81]().  

### ORM Cache Monitoring

Decorators like `ormcache` and `ormcache_context` track cache hits and misses for stored computed fields and their context variants, enabling assessment of cache utilization effectiveness.

---

## Bridging Natural Language Concepts to Code Entities

### Python Test Utilities Mapping Diagram

```mermaid
graph LR
    subgraph Base_Test_Classes
        TransactionCase["TransactionCase (odoo/tests/common.py:656-660)"]:::code
        HttpCase["HttpCase (odoo/tests/common.py:1515-1518)"]:::code
    end

    subgraph Environment_Mocking
        Freezegun["freezegun Integration (odoo/tests/common.py)"]:::code
        MuteLogger["mute_logger (odoo/tools/misc.py:67)"]:::code
    end

    subgraph Data_Simulation
        FormHelper["Form Helper (odoo/tests/common.py:93-105)"]:::code
        UserHelper["new_test_user (odoo/tests/common.py:195-200)"]:::code
    end

    subgraph Profiling
        SQLCollector["SQLCollector (odoo/tools/profiler.py:83-110)"]:::code
        ForceHook["force_hook (odoo/tools/profiler.py:71-81)"]:::code
    end

    TransactionCase --> UserHelper
    TransactionCase --> FormHelper
    HttpCase --> TransactionCase
    TransactionCase --> Freezegun
    TransactionCase --> MuteLogger
    TransactionCase --> SQLCollector
    TransactionCase --> ForceHook

    classDef code fill:#fff,stroke:#333,stroke-width:2px,color:#000;
```

### Hoot JavaScript Test Runner Mapping Diagram

*(See above under "Hoot Runner Component Mapping Diagram")*

---

In summary, Odoo’s testing infrastructure integrates a Python transactional test framework with advanced JavaScript testing tools to comprehensively validate server and client code. The modular nature allows extension via test tagging and profiling, while the tour system bridges automated functional tests with real user workflows.

For detailed technical guidance on each sub-system, refer to the following child pages:

- [Python Test Framework](#7.1)  
- [JavaScript Testing & Tours](#7.2)

**Sources:**  
[odoo/tests/common.py:93-105](), [odoo/tests/common.py:141-150](), [odoo/tests/common.py:153-163](), [odoo/tests/common.py:165-182](), [odoo/tests/common.py:185-192](), [odoo/tests/common.py:195-200](), [odoo/tests/common.py:465-466](), [odoo/tests/common.py:656-660](), [odoo/tests/common.py:1515-1518](), [odoo/tools/misc.py:67](), [addons/web/static/lib/hoot/core/runner.js:4-10](), [addons/web/static/lib/hoot/core/runner.js:31-35](), [addons/web/static/lib/hoot/core/runner.js:43-50](), [addons/web/static/lib/hoot/core/runner.js:47-49](), [addons/web/static/lib/hoot/core/expect.js:1-20](), [addons/web/static/lib/hoot/core/expect.js:49-50](), [addons/web/static/lib/hoot/hoot_utils.js:39-40](), [addons/web/static/lib/hoot/mock/network.js:48](), [addons/web/static/lib/hoot-dom/helpers/dom.js:3-18](), [odoo/tools/profiler.py:71-81](), [odoo/tools/profiler.py:83-110](), [odoo/tools/profiler.py:168-173]()

---


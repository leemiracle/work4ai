<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 18 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_dataframe_column_types_test/st_dataframe-interval_types[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_column_types_test/st_dataframe-interval_types[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-area_chart_column[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-area_chart_column[dark_theme-chromium].png)
- [e2e_playwright/basic_app.py](e2e_playwright/basic_app.py)
- [e2e_playwright/basic_app_test.py](e2e_playwright/basic_app_test.py)
- [e2e_playwright/config_static_serving.py](e2e_playwright/config_static_serving.py)
- [e2e_playwright/config_static_serving_test.py](e2e_playwright/config_static_serving_test.py)
- [e2e_playwright/conftest.py](e2e_playwright/conftest.py)
- [e2e_playwright/forward_msg_cache.py](e2e_playwright/forward_msg_cache.py)
- [e2e_playwright/forward_msg_cache_test.py](e2e_playwright/forward_msg_cache_test.py)
- [e2e_playwright/load_testing/test_load.py](e2e_playwright/load_testing/test_load.py)
- [e2e_playwright/multipage_apps/mpa_v2_custom_theme_test.py](e2e_playwright/multipage_apps/mpa_v2_custom_theme_test.py)
- [e2e_playwright/pytest.ini](e2e_playwright/pytest.ini)
- [e2e_playwright/shared/git_utils.py](e2e_playwright/shared/git_utils.py)
- [e2e_playwright/shared/performance.py](e2e_playwright/shared/performance.py)
- [e2e_playwright/st_query_params.py](e2e_playwright/st_query_params.py)
- [e2e_playwright/st_query_params_test.py](e2e_playwright/st_query_params_test.py)
- [e2e_playwright/web_server.py](e2e_playwright/web_server.py)
- [e2e_playwright/web_server_test.py](e2e_playwright/web_server_test.py)
- [e2e_playwright/websocket_reconnects.py](e2e_playwright/websocket_reconnects.py)
- [e2e_playwright/websocket_reconnects_test.py](e2e_playwright/websocket_reconnects_test.py)
- [lib/streamlit/runtime/__init__.py](lib/streamlit/runtime/__init__.py)
- [lib/streamlit/runtime/caching/storage/__init__.py](lib/streamlit/runtime/caching/storage/__init__.py)
- [lib/streamlit/runtime/state/query_params.py](lib/streamlit/runtime/state/query_params.py)
- [lib/streamlit/runtime/state/query_params_proxy.py](lib/streamlit/runtime/state/query_params_proxy.py)
- [lib/streamlit/testing/v1/__init__.py](lib/streamlit/testing/v1/__init__.py)
- [lib/streamlit/testing/v1/app_test.py](lib/streamlit/testing/v1/app_test.py)
- [lib/streamlit/testing/v1/element_tree.py](lib/streamlit/testing/v1/element_tree.py)
- [lib/streamlit/testing/v1/errors.py](lib/streamlit/testing/v1/errors.py)
- [lib/streamlit/testing/v1/local_script_runner.py](lib/streamlit/testing/v1/local_script_runner.py)
- [lib/tests/conftest.py](lib/tests/conftest.py)
- [lib/tests/streamlit/runtime/scriptrunner/test_data/asyncio_event_loop.py](lib/tests/streamlit/runtime/scriptrunner/test_data/asyncio_event_loop.py)
- [lib/tests/streamlit/runtime/state/query_params_proxy_test.py](lib/tests/streamlit/runtime/state/query_params_proxy_test.py)
- [lib/tests/streamlit/runtime/state/query_params_test.py](lib/tests/streamlit/runtime/state/query_params_test.py)
- [lib/tests/streamlit/testing/app_test_test.py](lib/tests/streamlit/testing/app_test_test.py)
- [lib/tests/streamlit/testing/element_tree_test.py](lib/tests/streamlit/testing/element_tree_test.py)

</details>



Streamlit utilizes a multi-layered testing strategy to ensure the stability of the library across different environments and use cases. This strategy spans from low-level unit tests for internal logic to high-level end-to-end (E2E) tests that verify the entire stack, including the frontend UI and WebSocket communication.

## Testing Layers Overview

The testing infrastructure is divided into three primary categories:

1.  **Python Unit Tests**: Located in `lib/tests/`, these test individual Python modules, classes, and functions in isolation.
2.  **AppTest Framework**: A specialized Python testing layer that simulates a running Streamlit app without a browser. It allows for programmatic interaction with widgets and inspection of the rendered element tree.
3.  **Playwright E2E Tests**: Located in `e2e_playwright/`, these tests drive a real browser to verify the full integration of the Python backend, Tornado/Starlette server, and React frontend.

### Testing Strategy Comparison

| Layer | Tool | Scope | Speed | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Unit** | `pytest` | Internal logic, utility functions | Fast | Validating algorithms, state transitions. |
| **AppTest** | `testing/v1` | App logic, widget interactions | Medium | Verifying script execution flow and element output. |
| **E2E** | `Playwright` | Full stack, Visual regressions | Slow | Verifying UI appearance and browser behavior. |

Sources: `e2e_playwright/AGENTS.md:1-12`()

## Python Unit Testing & AppTest

The `AppTest` framework provides a way to write "integration-lite" tests for Streamlit apps. It uses `LocalScriptRunner` to execute scripts and captures the resulting `ForwardMsg` stream to build an `ElementTree`.

For details, see [Python Unit Testing & AppTest](#18.1).

### Key Components
- **`AppTest`**: The entry point for simulating an app. It can be initialized from a file, string, or function [lib/streamlit/testing/v1/app_test.py:205-211]().
- **`LocalScriptRunner`**: A specialized `ScriptRunner` that bypasses the network layer to execute scripts in the same process [lib/streamlit/testing/v1/local_script_runner.py:40-50](). It also manages its own `asyncio` event loop, ensuring isolation between test runs [lib/streamlit/testing/v1/local_script_runner.py:62-63]().
- **`ElementTree`**: A queryable representation of the app's UI elements, allowing assertions like `at.button[0].label == "Submit"` [lib/streamlit/testing/v1/element_tree.py:157-161]().

### AppTest Execution Flow
The following diagram shows how `AppTest` bridges the gap between a Python script and a queryable UI tree.

**AppTest Simulation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserScript["'User App Script'"]
        TestLogic["'Test Assertions'"]
    end

    subgraph "Code Entity Space"
        AppTest["AppTest (lib/streamlit/testing/v1/app_test.py)"]
        LSR["LocalScriptRunner (lib/streamlit/testing/v1/local_script_runner.py)"]
        ET["ElementTree (lib/streamlit/testing/v1/element_tree.py)"]
        FMsg["ForwardMsg (lib/streamlit/proto/ForwardMsg_pb2.py)"]
    end

    UserScript --> AppTest
    AppTest -->|run()| LSR
    LSR -->|emits ForwardMsg| FMsg
    FMsg -->|parse_tree_from_messages()| ET
    ET --> TestLogic
```
Sources: `lib/streamlit/testing/v1/app_test.py:195-214`(), `lib/streamlit/testing/v1/local_script_runner.py:40-171`(), `lib/streamlit/testing/v1/element_tree.py:29-42`()

## End-to-End Testing with Playwright

E2E tests verify the complete Streamlit system from a user's perspective. These tests are essential for verifying visual appearance, complex frontend interactions (like drag-and-drop), and network-related features.

For details, see [End-to-End Testing with Playwright](#18.2).

### Infrastructure Components
- **Fixtures**: `e2e_playwright/conftest.py` provides global fixtures like `app` (a Playwright `Page`) and `themed_app` for testing across light and dark modes [e2e_playwright/conftest.py:16-1862]().
- **Snapshots**: Uses `expect(locator).to_have_screenshot()` to perform pixel-perfect visual regression testing [e2e_playwright/conftest.py:53]().
- **External Mode**: Infrastructure to run tests against externally hosted apps (e.g., in Snowflake) using `AppTarget` to abstract away iframe complexities [e2e_playwright/conftest.py:83-114]().

### E2E Test Execution Model
The diagram below illustrates how Playwright interacts with the running Streamlit server and the browser.

**E2E Playwright Integration**
```mermaid
graph LR
    subgraph "Test Process"
        Pytest["pytest"]
        Conftest["e2e_playwright/conftest.py (fixtures)"]
        AppTarget["e2e_playwright/shared/app_target.py (AppTarget)"]
    end

    subgraph "Application"
        StreamlitServer["Streamlit Server (Tornado/Starlette)"]
        Browser["Browser (Chromium/Firefox/Webkit)"]
    end

    Pytest --> Conftest
    Conftest -->|starts| StreamlitServer
    Conftest -->|launches| Browser
    Browser -->|WebSocket| StreamlitServer
    AppTarget -->|interacts with| Browser
```
Sources: `e2e_playwright/conftest.py:39-114`(), `e2e_playwright/shared/app_target.py:1-59`()

## Performance and Trace Capture

Streamlit's testing infrastructure includes specialized utilities for performance profiling. This is primarily handled via the Chrome DevTools Protocol (CDP) to capture traces, long tasks, and network metrics during E2E runs.

- **`measure_performance`**: A context manager that enables performance and network tracking via CDP [e2e_playwright/shared/performance.py:105-127]().
- **`CAPTURE_TRACES_SCRIPT`**: Injected JavaScript that uses `PerformanceObserver` to monitor 'longtask', 'paint', and 'navigation' entries [e2e_playwright/shared/performance.py:35-51]().

Sources: `e2e_playwright/shared/performance.py:35-72`(), `e2e_playwright/conftest.py:61-65`()

---


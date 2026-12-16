<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 9 Error Handling & Exceptions · fetched 2026-11-19 -->

# Error Handling & Exceptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/e2e_playwright.mdc](.cursor/rules/e2e_playwright.mdc)
- [.cursor/rules/python_lib.mdc](.cursor/rules/python_lib.mdc)
- [.cursor/rules/python_tests.mdc](.cursor/rules/python_tests.mdc)
- [.github/instructions/e2e_playwright.instructions.md](.github/instructions/e2e_playwright.instructions.md)
- [.github/instructions/python_lib.instructions.md](.github/instructions/python_lib.instructions.md)
- [.github/instructions/python_tests.instructions.md](.github/instructions/python_tests.instructions.md)
- [e2e_playwright/AGENTS.md](e2e_playwright/AGENTS.md)
- [e2e_playwright/__snapshots__/linux/st_dialog_test/st_dialog-with_inline_error[chromium].png](e2e_playwright/__snapshots__/linux/st_dialog_test/st_dialog-with_inline_error[chromium].png)
- [e2e_playwright/load_testing/README.md](e2e_playwright/load_testing/README.md)
- [frontend/README.md](frontend/README.md)
- [lib/streamlit/AGENTS.md](lib/streamlit/AGENTS.md)
- [lib/streamlit/deprecation_util.py](lib/streamlit/deprecation_util.py)
- [lib/streamlit/elements/exception.py](lib/streamlit/elements/exception.py)
- [lib/streamlit/elements/form.py](lib/streamlit/elements/form.py)
- [lib/streamlit/elements/lib/column_config_utils.py](lib/streamlit/elements/lib/column_config_utils.py)
- [lib/streamlit/elements/lib/policies.py](lib/streamlit/elements/lib/policies.py)
- [lib/streamlit/error_util.py](lib/streamlit/error_util.py)
- [lib/streamlit/errors.py](lib/streamlit/errors.py)
- [lib/streamlit/hello/plotting_demo.py](lib/streamlit/hello/plotting_demo.py)
- [lib/streamlit/runtime/metrics_util.py](lib/streamlit/runtime/metrics_util.py)
- [lib/streamlit/runtime/state/session_state_proxy.py](lib/streamlit/runtime/state/session_state_proxy.py)
- [lib/tests/AGENTS.md](lib/tests/AGENTS.md)
- [lib/tests/streamlit/components/lib/local_component_registry_test.py](lib/tests/streamlit/components/lib/local_component_registry_test.py)
- [lib/tests/streamlit/components/v2/test_get_bidi_component_manager.py](lib/tests/streamlit/components/v2/test_get_bidi_component_manager.py)
- [lib/tests/streamlit/dataframe/lazy_df_adapters_test.py](lib/tests/streamlit/dataframe/lazy_df_adapters_test.py)
- [lib/tests/streamlit/dataframe/lazy_df_source_test.py](lib/tests/streamlit/dataframe/lazy_df_source_test.py)
- [lib/tests/streamlit/deprecation_util_test.py](lib/tests/streamlit/deprecation_util_test.py)
- [lib/tests/streamlit/elements/element_policies_test.py](lib/tests/streamlit/elements/element_policies_test.py)
- [lib/tests/streamlit/elements/exception_test.py](lib/tests/streamlit/elements/exception_test.py)
- [lib/tests/streamlit/elements/json_test.py](lib/tests/streamlit/elements/json_test.py)
- [lib/tests/streamlit/elements/lib/column_config_utils_test.py](lib/tests/streamlit/elements/lib/column_config_utils_test.py)
- [lib/tests/streamlit/elements/lib/skeleton_placeholder_test.py](lib/tests/streamlit/elements/lib/skeleton_placeholder_test.py)
- [lib/tests/streamlit/elements/lib/subtitle_utils_test.py](lib/tests/streamlit/elements/lib/subtitle_utils_test.py)
- [lib/tests/streamlit/error_util_test.py](lib/tests/streamlit/error_util_test.py)
- [lib/tests/streamlit/errors_test.py](lib/tests/streamlit/errors_test.py)
- [lib/tests/streamlit/form_test.py](lib/tests/streamlit/form_test.py)
- [lib/tests/streamlit/platform_test.py](lib/tests/streamlit/platform_test.py)
- [lib/tests/streamlit/runtime/caching/cache_type_test.py](lib/tests/streamlit/runtime/caching/cache_type_test.py)
- [lib/tests/streamlit/runtime/dataframe_source_manager_test.py](lib/tests/streamlit/runtime/dataframe_source_manager_test.py)
- [lib/tests/streamlit/runtime/metrics_util_test.py](lib/tests/streamlit/runtime/metrics_util_test.py)
- [lib/tests/streamlit/runtime/parallel_fragment_coordinator_test.py](lib/tests/streamlit/runtime/parallel_fragment_coordinator_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/magic_funcs_test.py](lib/tests/streamlit/runtime/scriptrunner/magic_funcs_test.py)
- [lib/tests/streamlit/runtime/uploaded_file_manager_test.py](lib/tests/streamlit/runtime/uploaded_file_manager_test.py)
- [lib/tests/streamlit/typing/README.md](lib/tests/streamlit/typing/README.md)
- [lib/tests/streamlit/typing/feedback_types.py](lib/tests/streamlit/typing/feedback_types.py)

</details>



## Purpose and Scope

This page documents Streamlit's error handling and exception system, including the exception class hierarchy, how exceptions are displayed to users, stack trace filtering, `error_util`, and configuration-based error disclosure. For information about validation errors in specific UI components, see [Widget System](#7) and [Layout System](#6.3). For script execution errors and control flow, see [Script Execution & Runtime](#3.3).

## Exception Hierarchy

Streamlit defines a structured exception hierarchy rooted in the `Error` base class (`lib/streamlit/errors.py`). All Streamlit-specific exceptions inherit from this base, allowing callers to catch Streamlit errors specifically.

### Base Exception Classes

```mermaid
graph TD
    BaseException["BaseException<br/>(Python built-in)"]
    Error["Error<br/>lib/streamlit/errors.py"]
    Warning["Warning<br/>(Python built-in)"]
    
    BaseException --> Error
    BaseException --> Warning
    
    Error --> MarkdownFormattedException["MarkdownFormattedException<br/>messages support markdown"]
    Error --> StreamlitComponentRegistryError["StreamlitComponentRegistryError"]
    Error --> FragmentStorageKeyError["FragmentStorageKeyError"]
    Error --> FragmentHandledException["FragmentHandledException"]
    Error --> NoSessionContext["NoSessionContext"]
    Error --> StreamlitMaxRetriesError["StreamlitMaxRetriesError"]
    
    MarkdownFormattedException --> StreamlitAPIException["StreamlitAPIException<br/>user-facing API errors<br/>filtered stack traces"]
    
    StreamlitAPIException --> DuplicateWidgetID["DuplicateWidgetID"]
    StreamlitAPIException --> StreamlitAuthError["StreamlitAuthError"]
    StreamlitAPIException --> UnserializableSessionStateError["UnserializableSessionStateError"]
    StreamlitAPIException --> LocalizableStreamlitException["LocalizableStreamlitException"]
    
    StreamlitAPIException -.-> Warning
    StreamlitAPIException --> StreamlitAPIWarning["StreamlitAPIWarning<br/>displayed not raised"]
    
    DuplicateWidgetID --> StreamlitDuplicateElementId["StreamlitDuplicateElementId"]
    DuplicateWidgetID --> StreamlitDuplicateElementKey["StreamlitDuplicateElementKey"]
```

**Sources:** [lib/streamlit/errors.py:30-168]()

### Error Base Class

The `Error` class at [lib/streamlit/errors.py:30-36]() serves as the base for all Streamlit exceptions. It is used for both user-facing errors (via `StreamlitAPIException`) and internal Streamlit errors.

### StreamlitAPIException

`StreamlitAPIException` at [lib/streamlit/errors.py:76-103]() is the base for all exceptions raised due to incorrect usage of the Streamlit API. Key characteristics:

| Property | Description |
|----------|-------------|
| Base Class | `MarkdownFormattedException` |
| Purpose | User-facing API errors from malformed `st.*` calls |
| Stack Trace | Streamlit-internal frames are filtered out |
| Display | Rendered with markdown formatting support |

**Sources:** [lib/streamlit/errors.py:76-103]()

### MarkdownFormattedException

Defined at [lib/streamlit/errors.py:64-69](), this class enables exceptions to include markdown formatting in their messages, which is rendered nicely in the frontend. The exception marshalling code checks for this type to set the message options correctly.

**Sources:** [lib/streamlit/errors.py:64-69](), [lib/streamlit/elements/exception.py:156-166]()

## Specific Exception Categories

### Widget and Element Errors

Multiple widgets with the same generated key or user-specified key report errors to prevent state collisions.

| Exception | Purpose | Defined At |
|-----------|---------|------------|
| `DuplicateWidgetID` | Base for widget ID conflicts | [lib/streamlit/errors.py:108-110]() |
| `StreamlitDuplicateElementId` | Auto-generated element ID collision | [lib/streamlit/errors.py:128-142]() |
| `StreamlitDuplicateElementKey` | User-provided key collision | [lib/streamlit/errors.py:144-155]() |
| `UnserializableSessionStateError` | Illegal session_state assignment | [lib/streamlit/errors.py:157-161]() |

**Sources:** [lib/streamlit/errors.py:108-161]()

## Exception Display System

When an exception occurs, Streamlit marshals it into a protobuf message (`ExceptionProto`) and sends it to the frontend for display.

### Exception Display Flow

```mermaid
graph TB
    UserScript["User Script<br/>raises exception"]
    ScriptRunner["ScriptRunner<br/>catches exception"]
    handle_uncaught["handle_user_script_exception()<br/>lib/streamlit/error_util.py:187"]
    
    UserScript --> ScriptRunner
    ScriptRunner --> handle_uncaught
    
    subgraph "Error Logging"
        enableRich{"config:<br/>logger.enableRich?"}
        print_rich["_print_rich_exception()<br/>lib/streamlit/error_util.py:31"]
        log_error["_LOGGER.error()<br/>standard logging"]
        
        handle_uncaught --> enableRich
        enableRich -->|true| print_rich
        enableRich -->|false| log_error
    end
    
    subgraph "Frontend Display"
        show_exception["show_uncaught_app_exception()<br/>lib/streamlit/error_util.py:82"]
        exception_func["_exception()<br/>lib/streamlit/elements/exception.py:112"]
        marshall["marshall()<br/>lib/streamlit/elements/exception.py:128"]
        proto["ExceptionProto<br/>streamlit.proto.Exception_pb2"]
        
        handle_uncaught --> show_exception
        show_exception --> exception_func
        exception_func --> marshall
        marshall --> proto
    end
    
    proto --> Frontend["Frontend<br/>AppRoot displays exception"]
```

**Sources:** [lib/streamlit/error_util.py:82-132](), [lib/streamlit/elements/exception.py:112-179]()

### Exception Marshalling and Stack Trace Filtering

The `marshall()` function at [lib/streamlit/elements/exception.py:128-179]() converts a Python exception into an `ExceptionProto` message, while `_get_stack_trace_str_list()` extracts and cleans trace summaries.

```mermaid
graph TD
    exception["BaseException object"]
    marshall["marshall()<br/>lib/streamlit/elements/exception.py:128"]
    
    marshall --> extract_type["Extract exception type"]
    marshall --> extract_trace["_get_stack_trace_str_list()"]
    marshall --> extract_message["Extract message"]
    
    subgraph "Stack Trace Processing"
        extract_trace --> split["_split_internal_streamlit_frames()"]
        split --> internal["Internal Streamlit frames filtered"]
        split --> external["User script frames retained"]
    end
```

**Sources:** [lib/streamlit/elements/exception.py:128-179]()

## Configuration-Based Error Disclosure

For production deployments, Streamlit can redact error details to prevent data leaks. This is controlled by the `client.showErrorDetails` configuration option.

| Config Value | Message | Stack Trace | Type | Description |
|--------------|---------|-------------|------|-------------|
| `true` / `"full"` | ✓ | ✓ | ✓ | Show all error details |
| `false` / `"stacktrace"` | ✗ | ✓ | ✓ | Show type and trace, hide message |
| `"type"` | ✗ | ✗ | ✓ | Show only exception type |
| Other | ✗ | ✗ | ✗ | Show generic error message |

**Sources:** [lib/streamlit/elements/exception.py:50-63]()

## Rich Exception Printing

When `logger.enableRich` is enabled, Streamlit uses the Rich library for enhanced exception formatting in the console via `_print_rich_exception()` [lib/streamlit/error_util.py:31-79](). It configures a custom panel style and suppresses Streamlit internal traces to keep output focused on user code.

**Sources:** [lib/streamlit/error_util.py:31-79]()

Sources:
- [lib/streamlit/errors.py]()
- [lib/streamlit/elements/exception.py]()
- [lib/streamlit/error_util.py]()

---


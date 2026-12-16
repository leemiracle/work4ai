<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 5 Session & State Management · fetched 2026-11-19 -->

# Session & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/st_dialog.py](e2e_playwright/st_dialog.py)
- [e2e_playwright/st_dialog_test.py](e2e_playwright/st_dialog_test.py)
- [e2e_playwright/st_fragment_key_rerun.py](e2e_playwright/st_fragment_key_rerun.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py)
- [e2e_playwright/st_fragment_key_rerun_test.py](e2e_playwright/st_fragment_key_rerun_test.py)
- [e2e_playwright/st_status.py](e2e_playwright/st_status.py)
- [e2e_playwright/st_status_test.py](e2e_playwright/st_status_test.py)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/components/elements/Dialog/Dialog.test.tsx](frontend/lib/src/components/elements/Dialog/Dialog.test.tsx)
- [frontend/lib/src/components/elements/Dialog/Dialog.tsx](frontend/lib/src/components/elements/Dialog/Dialog.tsx)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/elements/dialog_decorator.py](lib/streamlit/elements/dialog_decorator.py)
- [lib/streamlit/elements/lib/dialog.py](lib/streamlit/elements/lib/dialog.py)
- [lib/streamlit/elements/lib/mutable_status_container.py](lib/streamlit/elements/lib/mutable_status_container.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/runtime/fragment.py](lib/streamlit/runtime/fragment.py)
- [lib/streamlit/runtime/pages_manager.py](lib/streamlit/runtime/pages_manager.py)
- [lib/streamlit/runtime/parallel_coordinator.py](lib/streamlit/runtime/parallel_coordinator.py)
- [lib/streamlit/runtime/scriptrunner/__init__.py](lib/streamlit/runtime/scriptrunner/__init__.py)
- [lib/streamlit/runtime/scriptrunner/script_runner.py](lib/streamlit/runtime/scriptrunner/script_runner.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_requests.py](lib/streamlit/runtime/scriptrunner_utils/script_requests.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py)
- [lib/streamlit/runtime/state/__init__.py](lib/streamlit/runtime/state/__init__.py)
- [lib/streamlit/runtime/state/common.py](lib/streamlit/runtime/state/common.py)
- [lib/streamlit/runtime/state/safe_session_state.py](lib/streamlit/runtime/state/safe_session_state.py)
- [lib/streamlit/runtime/state/session_state.py](lib/streamlit/runtime/state/session_state.py)
- [lib/streamlit/runtime/state/widgets.py](lib/streamlit/runtime/state/widgets.py)
- [lib/streamlit/source_util.py](lib/streamlit/source_util.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/runtime/fragment_test.py](lib/tests/streamlit/runtime/fragment_test.py)
- [lib/tests/streamlit/runtime/pages_manager_test.py](lib/tests/streamlit/runtime/pages_manager_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py](lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py)
- [lib/tests/streamlit/runtime/state/session_state_test.py](lib/tests/streamlit/runtime/state/session_state_test.py)
- [lib/tests/streamlit/runtime/state/widgets_test.py](lib/tests/streamlit/runtime/state/widgets_test.py)
- [lib/tests/streamlit/source_util_test.py](lib/tests/streamlit/source_util_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)

</details>



This page provides a high-level overview of session lifecycle management and state systems in Streamlit. A **session** represents a single browser tab's active connection to the Streamlit app, while **state** encompasses user-defined variables (`st.session_state`), internal widget values, URL query parameter bindings, and application context.

This is a PARENT page. Detailed technical explanations of APIs, persistence, and low-level synchronization are documented in the child pages:
- [Session State API & Query Params](#5.1) — covers `st.session_state`, `SafeSessionState`, state persistence, the query parameters proxy, and `st.context`.
- [Widget State Synchronization](#5.2) — covers frontend `WidgetStateManager`, backend `WStates`/`WidgetMetadata`, message coalescing, forms context, and hooks.

---

## Session Architecture Overview

The backend runtime orchestrates sessions via the `Runtime` singleton, which manages an `AppSession` instance for each active browser connection [lib/streamlit/runtime/app_session.py:158-168](). Each `AppSession` owns a `SessionState` container, a `ScriptRunner` thread context, and underlying state mappings.

Title: Session & State Architecture Overview
```mermaid
graph TB
    subgraph "Backend Runtime Space"
        Runtime["Runtime"]
        SessionManager["WebsocketSessionManager"]
        AppSession["AppSession"]
        SessionState["SessionState"]
        WStates["WStates"]
        ScriptRunner["ScriptRunner"]
    end
    
    subgraph "Context System"
        ScriptRunContext["ScriptRunContext"]
        QueryParams["QueryParams"]
    end
    
    subgraph "Frontend Client Space"
        WSConnection["WebSocket Connection"]
        WidgetStateManager["WidgetStateManager"]
    end
    
    Runtime -->|"manages"| SessionManager
    SessionManager -->|"creates/destroys"| AppSession
    AppSession -->|"owns"| SessionState
    SessionState -->|"manages"| WStates
    AppSession -->|"owns"| ScriptRunner
    ScriptRunner -->|"sets up"| ScriptRunContext
    ScriptRunContext -->|"provides access to"| SessionState
    ScriptRunContext -->|"provides access to"| QueryParams
    
    WSConnection -->|"BackMsg (WidgetStates)"| AppSession
    AppSession -->|"ForwardMsg"| WSConnection
    WidgetStateManager -->|"sends updates"| WSConnection
```

Sources:
- [lib/streamlit/runtime/app_session.py:158-168]()
- [lib/streamlit/runtime/state/session_state.py:130-165]()
- [lib/streamlit/runtime/state/query_params.py:24-26]()

---

## 5.1 Session State API & Query Params

User-facing state is exposed via `st.session_state`, which is backed by `SafeSessionState` to ensure thread safety across script execution threads and fragments. Session state coordinates arbitrary key-value storage alongside widget values and handles lifecycle events such as widget staleness checks and pickling-based serializability verification.

Additionally, URL query parameters are exposed through a synchronized proxy (`QueryParams`), allowing bidirectional binding between browser URL parameters and widget states or script variables.

For complete implementation details, see [Session State API & Query Params](#5.1).

Sources:
- [lib/streamlit/runtime/state/session_state.py:534-637]()
- [lib/streamlit/runtime/state/safe_session_state.py:1-50]()

---

## 5.2 Widget State Synchronization

Widget state synchronization bridges user interactions on the frontend with script execution on the backend. The frontend `WidgetStateManager` captures user inputs and bundles them into `WidgetStates` protocol buffer messages sent over the WebSocket connection. On the backend, `WStates` stores these values using "lazy deserialization," keeping values in serialized protobuf format until requested by the script via `WidgetMetadata` definitions.

Title: Widget State Data Flow
```mermaid
sequenceDiagram
    participant FE as WidgetStateManager
    participant AS as AppSession
    participant SS as SessionState
    participant WS as WStates
    participant SR as ScriptRunner

    FE->>AS: BackMsg (WidgetStates Proto)
    AS->>SS: set_widgets_from_proto(proto)
    SS->>WS: set_widget_from_proto(widget_state)
    Note over WS: Value stored as Serialized(proto)
    
    AS->>SR: Trigger Rerun
    SR->>SS: __getitem__(key)
    SS->>WS: __getitem__(widget_id)
    WS->>WS: Deserializes using WidgetMetadata
    WS-->>SR: Returns Python Object
```

For complete implementation details, see [Widget State Synchronization](#5.2).

Sources:
- [lib/streamlit/runtime/state/session_state.py:142-194]()
- [lib/streamlit/runtime/state/widgets.py:39-130]()
- [frontend/lib/src/WidgetStateManager.ts:146-207]()

---


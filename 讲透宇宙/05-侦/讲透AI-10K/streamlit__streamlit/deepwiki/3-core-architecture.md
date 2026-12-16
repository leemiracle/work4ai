<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [e2e_playwright/asgi_app.py](e2e_playwright/asgi_app.py)
- [e2e_playwright/asgi_app_test.py](e2e_playwright/asgi_app_test.py)
- [e2e_playwright/hello_app_test.py](e2e_playwright/hello_app_test.py)
- [e2e_playwright/mega_tester_app.py](e2e_playwright/mega_tester_app.py)
- [e2e_playwright/mega_tester_app_test.py](e2e_playwright/mega_tester_app_test.py)
- [e2e_playwright/st_app_advanced.py](e2e_playwright/st_app_advanced.py)
- [e2e_playwright/st_app_advanced_script.py](e2e_playwright/st_app_advanced_script.py)
- [e2e_playwright/st_app_advanced_test.py](e2e_playwright/st_app_advanced_test.py)
- [frontend/app/src/App.test.tsx](frontend/app/src/App.test.tsx)
- [frontend/app/src/App.tsx](frontend/app/src/App.tsx)
- [frontend/app/src/components/AppView/AppView.test.tsx](frontend/app/src/components/AppView/AppView.test.tsx)
- [frontend/app/src/components/AppView/AppView.tsx](frontend/app/src/components/AppView/AppView.tsx)
- [frontend/app/src/components/AppView/styled-components.ts](frontend/app/src/components/AppView/styled-components.ts)
- [frontend/app/src/components/Sidebar/Sidebar.test.tsx](frontend/app/src/components/Sidebar/Sidebar.test.tsx)
- [frontend/app/src/components/Sidebar/Sidebar.tsx](frontend/app/src/components/Sidebar/Sidebar.tsx)
- [frontend/app/src/components/Sidebar/styled-components.ts](frontend/app/src/components/Sidebar/styled-components.ts)
- [frontend/app/src/components/Sidebar/utils.test.ts](frontend/app/src/components/Sidebar/utils.test.ts)
- [frontend/app/src/components/Sidebar/utils.ts](frontend/app/src/components/Sidebar/utils.ts)
- [frontend/app/src/components/StreamlitContextProvider.tsx](frontend/app/src/components/StreamlitContextProvider.tsx)
- [frontend/lib/src/components/core/SidebarConfigContext.tsx](frontend/lib/src/components/core/SidebarConfigContext.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [frontend/lib/src/hostComm/HostCommunicationManager.test.tsx](frontend/lib/src/hostComm/HostCommunicationManager.test.tsx)
- [frontend/lib/src/hostComm/HostCommunicationManager.tsx](frontend/lib/src/hostComm/HostCommunicationManager.tsx)
- [frontend/lib/src/hostComm/types.ts](frontend/lib/src/hostComm/types.ts)
- [frontend/lib/src/index.ts](frontend/lib/src/index.ts)
- [frontend/lib/src/test_util.tsx](frontend/lib/src/test_util.tsx)
- [frontend/lib/src/theme/primitives/sizes.ts](frontend/lib/src/theme/primitives/sizes.ts)
- [frontend/lib/src/util/utils.test.ts](frontend/lib/src/util/utils.test.ts)
- [frontend/lib/src/util/utils.ts](frontend/lib/src/util/utils.ts)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/runtime/runtime.py](lib/streamlit/runtime/runtime.py)
- [lib/streamlit/runtime/session_manager.py](lib/streamlit/runtime/session_manager.py)
- [lib/streamlit/runtime/stats.py](lib/streamlit/runtime/stats.py)
- [lib/streamlit/runtime/websocket_session_manager.py](lib/streamlit/runtime/websocket_session_manager.py)
- [lib/streamlit/starlette.py](lib/streamlit/starlette.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/streamlit/web/server/app_discovery.py](lib/streamlit/web/server/app_discovery.py)
- [lib/streamlit/web/server/component_file_utils.py](lib/streamlit/web/server/component_file_utils.py)
- [lib/streamlit/web/server/server.py](lib/streamlit/web/server/server.py)
- [lib/streamlit/web/server/server_util.py](lib/streamlit/web/server/server_util.py)
- [lib/streamlit/web/server/starlette/starlette_app.py](lib/streamlit/web/server/starlette/starlette_app.py)
- [lib/streamlit/web/server/starlette/starlette_routes.py](lib/streamlit/web/server/starlette/starlette_routes.py)
- [lib/streamlit/web/server/starlette/starlette_server.py](lib/streamlit/web/server/starlette/starlette_server.py)
- [lib/streamlit/web/server/starlette/starlette_static_routes.py](lib/streamlit/web/server/starlette/starlette_static_routes.py)
- [lib/streamlit/web/server/starlette/starlette_websocket.py](lib/streamlit/web/server/starlette/starlette_websocket.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/runtime/runtime_test.py](lib/tests/streamlit/runtime/runtime_test.py)
- [lib/tests/streamlit/runtime/runtime_test_case.py](lib/tests/streamlit/runtime/runtime_test_case.py)
- [lib/tests/streamlit/runtime/runtime_threading_test.py](lib/tests/streamlit/runtime/runtime_threading_test.py)
- [lib/tests/streamlit/runtime/stats_test.py](lib/tests/streamlit/runtime/stats_test.py)
- [lib/tests/streamlit/runtime/websocket_session_manager_test.py](lib/tests/streamlit/runtime/websocket_session_manager_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/typing/app_types.py](lib/tests/streamlit/typing/app_types.py)
- [lib/tests/streamlit/web/server/component_file_utils_test.py](lib/tests/streamlit/web/server/component_file_utils_test.py)
- [lib/tests/streamlit/web/server/server_util_test.py](lib/tests/streamlit/web/server/server_util_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_app_test.py](lib/tests/streamlit/web/server/starlette/starlette_app_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_server_test.py](lib/tests/streamlit/web/server/starlette/starlette_server_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_static_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_static_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_websocket_test.py](lib/tests/streamlit/web/server/starlette/starlette_websocket_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)

</details>



This page provides a high-level overview of Streamlit's core architecture, outlining how frontend React components and the Python backend interact to execute user scripts and render UI elements. 

For deep dives into each subsystem, refer to the child pages:
- Frontend implementation: [Frontend Architecture](#3.1)
- Backend API & element creation: [Backend API & DeltaGenerator](#3.2)
- Script execution mechanics: [Script Execution & Runtime](#3.3)
- Web server & transport layer: [Web Server & Communication](#3.4)

## System Overview & Major Subsystems

Streamlit uses a client-server model where user scripts run in a dedicated Python backend runtime, and UI updates are streamed via WebSockets to a React-based frontend application. 

The architecture is divided into four main layers, mapped below to their respective code entities:

```mermaid
graph TB
    subgraph "Frontend Code Space"
        App["App<br/>(frontend/app/src/App.tsx)"]
        ConnMgr["ConnectionManager<br/>(ConnectionManager.ts)"]
    end

    subgraph "Communication Space"
        WSHandler["BrowserWebSocketHandler<br/>(browser_websocket_handler.py)"]
    end

    subgraph "Backend Code Space"
        Server["Server<br/>(lib/streamlit/web/server/server.py)"]
        Runtime["Runtime<br/>(lib/streamlit/runtime/runtime.py)"]
        AppSession["AppSession<br/>(app_session.py)"]
        ScriptRunner["ScriptRunner<br/>(script_runner.py)"]
    end

    App -->|"connects via"| ConnMgr
    ConnMgr -->|"establishes WebSocket"| WSHandler
    WSHandler -->|"managed by"| Server
    Server -->|"initializes"| Runtime
    Runtime -->|"creates sessions"| AppSession
    AppSession -->|"runs script via"| ScriptRunner
```
Sources:
- [frontend/app/src/App.tsx:1-25]()
- [lib/streamlit/web/server/server.py:51-76]()
- [lib/streamlit/runtime/runtime.py:162-240]()

## 1. Frontend Architecture
The frontend is a single-page React application located in `frontend/app/src/App.tsx` and `frontend/lib/src/`. It manages connection state, parses incoming Protocol Buffer messages (`ForwardMsg`), builds the virtual render tree (`AppRoot`), and dispatches user interactions back to the server via `BackMsg`.

For full details, see [Frontend Architecture](#3.1).
Sources:
- [frontend/app/src/App.tsx:1-127]()
- [frontend/lib/src/index.ts:1-35]()

## 2. Backend API & DeltaGenerator
User scripts interact with Streamlit via the `streamlit` package (`lib/streamlit/__init__.py`), utilizing `DeltaGenerator` (`lib/streamlit/delta_generator.py`) to construct UI elements like `st.markdown`, `st.button`, and layout containers. These commands serialize updates into Protocol Buffer deltas.

For full details, see [Backend API & DeltaGenerator](#3.2).
Sources:
- [lib/streamlit/__init__.py:75-116]()
- [lib/streamlit/delta_generator.py:34-114]()

## 3. Script Execution & Runtime
The execution lifecycle is managed by `AppSession` and executed in isolated threads via `ScriptRunner`. This subsystem handles script reruns, fragment execution (`@st.fragment`), dialog contexts, and execution control (`st.stop`, `st.rerun`).

For full details, see [Script Execution & Runtime](#3.3).
Sources:
- [lib/streamlit/runtime/runtime.py:162-240]()

## 4. Web Server & Communication
Streamlit uses a Starlette/Uvicorn server setup (`lib/streamlit/web/server/server.py`) to serve static assets, handle HTTP endpoints, and manage bi-directional WebSocket streams for real-time delta transmission and event routing.

For full details, see [Web Server & Communication](#3.4).
Sources:
- [lib/streamlit/web/server/server.py:51-126]()

## Communication Protocol (`ForwardMsg` & `BackMsg`)
Communication between client and server relies entirely on Protocol Buffers. `ForwardMsg` carries initialization payloads, delta updates, and execution status from backend to frontend. Conversely, `BackMsg` transmits user interactions, widget state changes, and file upload triggers from frontend to backend.

```mermaid
graph LR
    subgraph "Backend Entity Space"
        DeltaGen["DeltaGenerator<br/>(delta_generator.py)"]
        Queue["ForwardMsgQueue<br/>(forward_msg_queue.py)"]
    end

    subgraph "Transport"
        WS["BrowserWebSocketHandler<br/>(browser_websocket_handler.py)"]
    end

    subgraph "Frontend Entity Space"
        AppComp["App<br/>(App.tsx)"]
        WidgetMgr["WidgetStateManager<br/>(WidgetStateManager.ts)"]
    end

    DeltaGen -->|"enqueues ForwardMsg"| Queue
    Queue -->|"flushes via WebSocket"| WS
    WS -->|"renders in"| AppComp
    AppComp -->|"sends BackMsg"| WidgetMgr
    WidgetMgr -->|"triggers rerun"| WS
```
Sources:
- [lib/streamlit/delta_generator.py:115-125]()
- [frontend/app/src/App.tsx:128-160]()

---


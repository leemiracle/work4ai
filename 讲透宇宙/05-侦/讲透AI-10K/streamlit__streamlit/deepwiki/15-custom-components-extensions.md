<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 15 Custom Components & Extensions · fetched 2026-11-19 -->

# Custom Components & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/bidi_components/basics.py](e2e_playwright/bidi_components/basics.py)
- [e2e_playwright/bidi_components/session_state_interactions.py](e2e_playwright/bidi_components/session_state_interactions.py)
- [frontend/component-v2-lib/.gitignore](frontend/component-v2-lib/.gitignore)
- [frontend/component-v2-lib/LICENSE](frontend/component-v2-lib/LICENSE)
- [frontend/component-v2-lib/README.md](frontend/component-v2-lib/README.md)
- [frontend/component-v2-lib/src/index.test.ts](frontend/component-v2-lib/src/index.test.ts)
- [frontend/component-v2-lib/src/index.ts](frontend/component-v2-lib/src/index.ts)
- [frontend/component-v2-lib/src/types.ts](frontend/component-v2-lib/src/types.ts)
- [frontend/lib/src/components/widgets/BidiComponent/BidiComponentContext.tsx](frontend/lib/src/components/widgets/BidiComponent/BidiComponentContext.tsx)
- [lib/streamlit/components/lib/__init__.py](lib/streamlit/components/lib/__init__.py)
- [lib/streamlit/components/lib/local_component_registry.py](lib/streamlit/components/lib/local_component_registry.py)
- [lib/streamlit/components/types/__init__.py](lib/streamlit/components/types/__init__.py)
- [lib/streamlit/components/types/base_component_registry.py](lib/streamlit/components/types/base_component_registry.py)
- [lib/streamlit/components/types/base_custom_component.py](lib/streamlit/components/types/base_custom_component.py)
- [lib/streamlit/components/v1/__init__.py](lib/streamlit/components/v1/__init__.py)
- [lib/streamlit/components/v1/component_registry.py](lib/streamlit/components/v1/component_registry.py)
- [lib/streamlit/components/v1/components.py](lib/streamlit/components/v1/components.py)
- [lib/streamlit/components/v1/custom_component.py](lib/streamlit/components/v1/custom_component.py)
- [lib/streamlit/components/v2/__init__.py](lib/streamlit/components/v2/__init__.py)
- [lib/streamlit/components/v2/bidi_component/__init__.py](lib/streamlit/components/v2/bidi_component/__init__.py)
- [lib/streamlit/components/v2/bidi_component/constants.py](lib/streamlit/components/v2/bidi_component/constants.py)
- [lib/streamlit/components/v2/bidi_component/main.py](lib/streamlit/components/v2/bidi_component/main.py)
- [lib/streamlit/components/v2/bidi_component/serialization.py](lib/streamlit/components/v2/bidi_component/serialization.py)
- [lib/streamlit/components/v2/bidi_component/state.py](lib/streamlit/components/v2/bidi_component/state.py)
- [lib/streamlit/components/v2/presentation.py](lib/streamlit/components/v2/presentation.py)
- [lib/streamlit/components/v2/types.py](lib/streamlit/components/v2/types.py)
- [lib/streamlit/runtime/state/presentation.py](lib/streamlit/runtime/state/presentation.py)
- [lib/tests/streamlit/components/v2/bidi_component/__init__.py](lib/tests/streamlit/components/v2/bidi_component/__init__.py)
- [lib/tests/streamlit/components/v2/bidi_component/test_serialization.py](lib/tests/streamlit/components/v2/bidi_component/test_serialization.py)
- [lib/tests/streamlit/components/v2/bidi_component/test_state.py](lib/tests/streamlit/components/v2/bidi_component/test_state.py)
- [lib/tests/streamlit/components/v2/test_bidi_component.py](lib/tests/streamlit/components/v2/test_bidi_component.py)
- [lib/tests/streamlit/components_test.py](lib/tests/streamlit/components_test.py)
- [lib/tests/streamlit/runtime/state/test_presentation.py](lib/tests/streamlit/runtime/state/test_presentation.py)

</details>



Custom Components allow developers to extend Streamlit's capabilities by integrating third-party JavaScript libraries and custom HTML/CSS into the Streamlit runtime. The system supports two primary paradigms: the original iframe-based **v1 API** and the next-generation bidirectional **v2 API**.

## Overview of Component Architecture

The component system bridges the Python backend and the React-based frontend. Components are registered via a registry and rendered within the frontend as isolated units.

*   **Registry**: Manages the mapping between component names and their physical locations (local paths or remote URLs) [lib/streamlit/components/v1/component_registry.py:36-37]().
*   **Communication**: v1 components communicate via `window.postMessage` across an iframe boundary [frontend/lib/src/components/widgets/CustomComponent/componentUtils.tsx:60-61](), while v2 components utilize a more integrated bidirectional state synchronization [lib/streamlit/components/v2/bidi_component/main.py:28-29]().
*   **Static Serving**: Streamlit includes specialized Tornado and Starlette handlers to serve component assets securely, ensuring they cannot access files outside their designated root [lib/streamlit/web/server/component_request_handler.py:34-53]().

### Component System Entities

The following diagram illustrates the relationship between the Python API calls and the internal registry/serving mechanisms.

**Component Registration and Discovery**
```mermaid
graph TD
    UserScript["User Script"] -- "declare_component()" --> v1_API["streamlit.components.v1"]
    v1_API -- "registers" --> ComponentRegistry["ComponentRegistry (Singleton)"]
    
    ComponentRegistry -- "get_component_path()" --> ComponentRequestHandler["ComponentRequestHandler (Tornado/Starlette)"]
    
    subgraph "Frontend Rendering"
        ComponentInstance["ComponentInstance.tsx"] -- "getComponentURL()" --> FrontendRegistry["ComponentRegistry.ts"]
        FrontendRegistry -- "HTTP GET /component/name/index.html" --> ComponentRequestHandler
    end

    ComponentRequestHandler -- "build_safe_abspath()" --> FileSystem["Local File System"]
```
Sources: [lib/streamlit/components/v1/component_registry.py:36-37](), [lib/streamlit/web/server/component_request_handler.py:34-53](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:92-98](), [lib/streamlit/web/server/component_file_utils.py:23-26]()

---

## Components v1 API

The v1 API is the standard way to create custom widgets. It uses `declare_component` to create a bridge to a frontend application (typically React, Vue, or plain HTML) hosted either on a dev server or as a static directory.

*   **Iframe Isolation**: Every v1 component is wrapped in a sandboxed `<iframe>` to prevent CSS/JS collisions with the main Streamlit app [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:47-49]().
*   **Serialization**: Arguments passed in Python are serialized to JSON. Large data structures like DataFrames are converted to Apache Arrow format for efficient transfer [lib/streamlit/components/v1/custom_component.py:148-152]().
*   **Widget Integration**: Components act as widgets, meaning they can return values to the Python script and trigger reruns via `register_widget` [lib/streamlit/components/v1/components.py:31-31]().

For details, see [Components v1 API](#15.1).

**Sources:** [lib/streamlit/components/v1/components.py:24-38](), [lib/streamlit/components/v1/custom_component.py:44-106](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:72-113]()

---

## Components v2 & BidiComponent

Components v2 introduces the `BidiComponent` (Bidirectional Component), designed for tighter integration and more complex state interactions.

*   **Bidirectional State**: Unlike v1, which primarily pushes data down and receives values back, v2 supports more granular event triggers and shared state synchronization [lib/streamlit/components/v2/bidi_component/state.py:32-33](). The `ComponentResult` object [lib/streamlit/components/v2/bidi_component/state.py:34-52]() encapsulates both state and trigger values.
*   **Trigger System**: Uses internal keys (prefixed with `$$STREAMLIT_INTERNAL_KEY_`) to handle events like clicks or changes without cluttering the user's `st.session_state` [lib/streamlit/components/v2/bidi_component/main.py:109-116](). The `_make_trigger_id` function [lib/streamlit/components/v2/bidi_component/main.py:78-116]() generates these internal IDs.
*   **Content Handling**: The `_register_component` function [lib/streamlit/components/v2/__init__.py:40-105]() allows for inline HTML, CSS, and JS content, or paths to asset files. The `BidiComponentManager` [lib/streamlit/components/v2/component_manager.py:33-34]() handles registration and re-resolution of these assets.

For details, see [Components v2 & BidiComponent](#15.2).

**Sources:** [lib/streamlit/components/v2/bidi_component/main.py:28-31](), [lib/tests/streamlit/components/v2/test_bidi_component.py:51-69](), [lib/streamlit/components/v2/component_manager.py:33-34]()

---

## Component Serving & Security

Custom components pose a security risk if they can access the host's filesystem. Streamlit employs several layers of protection:

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Path Validation** | `build_safe_abspath` | Ensures requested files are strictly within the component's registered directory [lib/streamlit/web/server/component_file_utils.py:23-26](). |
| **CORS** | `set_default_headers` | Dynamically allows origins based on configuration or allow-lists [lib/streamlit/web/server/component_request_handler.py:84-91](). |
| **Iframe Sandbox** | `DEFAULT_IFRAME_SANDBOX_POLICY` | Restricts component capabilities (e.g., no top-level navigation) [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:48-48](). |
| **MIME Guessing** | `guess_content_type` | Ensures correct `Content-Type` headers for served assets [lib/streamlit/web/server/app_static_file_handler.py:24-24](). |

**Component Request Flow**
```mermaid
sequenceDiagram
    participant Browser
    participant AppStaticFileHandler
    participant ComponentRequestHandler
    participant Registry as ComponentRegistry

    Browser->>ComponentRequestHandler: GET /component/my_comp/index.html
    ComponentRequestHandler->>Registry: get_component_path("my_comp")
    Registry-->>ComponentRequestHandler: /path/to/my_comp
    ComponentRequestHandler->>ComponentRequestHandler: build_safe_abspath("/path/to/my_comp", "index.html")
    Note over ComponentRequestHandler: Check for directory traversal (..)
    ComponentRequestHandler->>Browser: 200 OK (File Contents)
```
Sources: [lib/streamlit/web/server/component_request_handler.py:38-67](), [lib/streamlit/web/server/app_static_file_handler.py:32-42](), [lib/streamlit/web/server/component_file_utils.py:23-26]()

**Sources:** [lib/streamlit/web/server/component_request_handler.py:34-102](), [lib/streamlit/web/server/app_static_file_handler.py:32-71](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:46-51]()

---


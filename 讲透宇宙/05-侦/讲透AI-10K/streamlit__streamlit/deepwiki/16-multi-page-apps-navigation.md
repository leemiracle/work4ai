<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 16 Multi-Page Apps & Navigation · fetched 2026-11-19 -->

# Multi-Page Apps & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-firefox].png)
- [e2e_playwright/multipage_apps/mpa_basics.py](e2e_playwright/multipage_apps/mpa_basics.py)
- [e2e_playwright/multipage_apps/mpa_basics_test.py](e2e_playwright/multipage_apps/mpa_basics_test.py)
- [e2e_playwright/multipage_apps/pages/02_page2.py](e2e_playwright/multipage_apps/pages/02_page2.py)
- [e2e_playwright/multipage_apps/pages/06_page_6.py](e2e_playwright/multipage_apps/pages/06_page_6.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_basics.py](e2e_playwright/multipage_apps_v2/mpa_v2_basics.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_basics_test.py](e2e_playwright/multipage_apps_v2/mpa_v2_basics_test.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_page_visibility.py](e2e_playwright/multipage_apps_v2/mpa_v2_page_visibility.py)
- [frontend/app/src/util/AppNavigation.test.ts](frontend/app/src/util/AppNavigation.test.ts)
- [frontend/app/src/util/AppNavigation.ts](frontend/app/src/util/AppNavigation.ts)
- [lib/streamlit/commands/navigation.py](lib/streamlit/commands/navigation.py)
- [lib/streamlit/navigation/page.py](lib/streamlit/navigation/page.py)
- [lib/tests/streamlit/commands/navigation_test.py](lib/tests/streamlit/commands/navigation_test.py)
- [lib/tests/streamlit/elements/link_button_test.py](lib/tests/streamlit/elements/link_button_test.py)
- [lib/tests/streamlit/elements/page_link_test.py](lib/tests/streamlit/elements/page_link_test.py)
- [lib/tests/streamlit/navigation/page_test.py](lib/tests/streamlit/navigation/page_test.py)
- [lib/tests/streamlit/toast_test.py](lib/tests/streamlit/toast_test.py)
- [lib/tests/streamlit/typing/navigation_types.py](lib/tests/streamlit/typing/navigation_types.py)

</details>



Multi-page application (MPA) support in Streamlit allows developers to structure complex applications into multiple functional areas. The system has evolved from a file-system-based convention (the `pages/` directory) to a programmatic API centered around `st.navigation` and `st.Page`. This architecture enables dynamic routing, custom navigation menus, and programmatic page switching while maintaining a unified session state.

## System Overview

The navigation system bridges the Python backend script execution with the React frontend's routing and sidebar components. When an app uses `st.navigation`, the entrypoint script acts as a persistent router that executes on every rerun, determining which sub-page to render based on the current URL or internal state.

### High-Level Navigation Architecture

The following diagram illustrates the flow from a Python `st.navigation` call to the frontend rendering of the navigation UI.

**Navigation Data Flow**
```mermaid
graph TD
    subgraph "Backend (Python)"
        A["st.navigation([Page1, Page2])"] -- "returns" --> B["StreamlitPage Object"]
        B -- ".run()" --> C["Execute Page Script/Callable"]
        A -- "sends" --> D["NavigationProto"]
    end

    subgraph "Protocol Buffers"
        D -- "ForwardMsg" --> E["Navigation Message"]
    end

    subgraph "Frontend (React)"
        E -- "handled by" --> F["AppNavigation.handleNavigation()"]
        F -- "updates state" --> G["AppView"]
        G -- "renders" --> H["SidebarNav / TopNav"]
        H -- "user click" --> I["onPageChange()"]
        I -- "sends" --> J["BackMsg (Rerun)"]
    end

    J -- "triggers" --> A
```
Sources: `lib/streamlit/commands/navigation.py:95-112`(), `frontend/app/src/util/AppNavigation.ts:119-178`(), `frontend/app/src/util/AppNavigation.ts:181-195`(), `frontend/app/src/util/AppNavigation.ts:95-117`(), `lib/streamlit/commands/navigation.py:29-30`()

## Core API Components

### st.Page
The `st.Page` function (aliased as `Page` in the codebase) initializes a `Page` object. It serves as the metadata container for an individual page, including its source (file path, callable, or external URL), title, icon, and URL path [lib/streamlit/navigation/page.py:74-75]().

- **Source Types**: Can be a string path to a `.py` file, a `pathlib.Path`, a Python `Callable`, or an external HTTP/HTTPS URL [lib/streamlit/navigation/page.py:89-103]().
- **Sanitization**: URL paths are automatically sanitized to be URL-safe (lowercase, underscores for spaces, removal of special characters) [lib/streamlit/navigation/page.py:39-53]().
- **URL Path Restrictions**: Nested URL pathnames (e.g., `foo/bar`) are currently not supported and will raise a `StreamlitAPIException` [lib/streamlit/navigation/page.py:56-67]().

Sources: `lib/streamlit/navigation/page.py:39-152`(), `lib/tests/streamlit/navigation/page_test.py:42-52`(), `lib/tests/streamlit/navigation/page_test.py:154-160`()

### st.navigation
The `st.navigation` command defines the structure of the app's navigation menu. It accepts a list of pages or a dictionary mapping section headers to lists of pages [lib/streamlit/commands/navigation.py:95-97]().

- **Positioning**: The menu can be placed in the `"sidebar"`, `"top"`, or `"hidden"` [lib/streamlit/commands/navigation.py:98-98]().
- **Dynamic Routing**: Because `st.navigation` is called within the main script, the available pages can change dynamically based on user input or session state [lib/streamlit/commands/navigation.py:107-109]().
- **Page Resolution**: `st.navigation` returns the `Page` object corresponding to the currently selected page, which must then be executed via its `.run()` method [lib/streamlit/commands/navigation.py:104-106]().
- **`pages/` directory override**: As soon as `st.navigation` is used, the legacy `pages/` directory convention is ignored across all sessions [lib/streamlit/commands/navigation.py:119-120]().

Sources: `lib/streamlit/commands/navigation.py:95-162`(), `lib/tests/streamlit/commands/navigation_test.py:43-70`(), `lib/tests/streamlit/commands/navigation_test.py:128-145`()

## Frontend Implementation

The frontend manages the visual representation of navigation and the browser's URL state.

### AppNavigation Class
The `AppNavigation` class in the frontend is responsible for handling navigation-related messages from the backend, updating the application state, and managing page URL changes [frontend/app/src/util/AppNavigation.ts:53-92]().

- **State Management**: It processes `NewSession` and `Navigation` protobuf messages to update the list of available pages (`appPages`), navigation sections (`navSections`), and the current page's script hash (`currentPageScriptHash`) [frontend/app/src/util/AppNavigation.ts:95-178]().
- **Page Not Found**: If a requested page is not found, `AppNavigation` triggers a `onPageNotFound` callback and sets the current page to the main script [frontend/app/src/util/AppNavigation.ts:181-195]().
- **URL Path Resolution**: It includes logic to find a page by its URL path, handling URL-encoded characters [frontend/app/src/util/AppNavigation.ts:197-212]().

### AppView & SidebarNav
`AppView` is the top-level container that decides whether to show the sidebar or top navigation based on the `navigationPosition` received from the backend.

- **SidebarNav**: A dedicated component rendered within the `ThemedSidebar` that displays the list of pages and sections.
- **NavigationContext**: Provides the `appPages` and `navSections` to all child components, ensuring the UI stays in sync with the backend's page definitions.

### Routing Logic
Streamlit uses a hash-based or path-based routing system. When a user clicks a link in the `SidebarNav`, it triggers an `onPageChange` callback that sends a rerun request to the backend with the new page's script hash.

**Entity Mapping: Python to React**
| Python Entity | Protobuf Field | Frontend Entity |
| :--- | :--- | :--- |
| `st.Page` | `AppPage` | `AppNavigation.appPages` |
| `st.navigation(position="sidebar")` | `Navigation.Position.SIDEBAR` | `SidebarNav` |
| `st.navigation(position="top")` | `Navigation.Position.TOP` | `TopNav` |
| `st.switch_page` | `ForwardMsg.page_not_found` | `AppNavigation.onPageNotFound` |

Sources: `frontend/app/src/util/AppNavigation.ts:53-212`(), `frontend/app/src/util/AppNavigation.test.ts:132-138`(), `frontend/app/src/util/AppNavigation.test.ts:197-205`()

## Detailed Topics

For more in-depth technical information, see the following child pages:

### [Page Configuration & Metadata](#16.1)
Covers the global page settings defined via `st.set_page_config`, including browser tab titles, favicons, and layout modes (centered vs. wide). It explains the `PageConfig` protobuf message and how it interacts with the `SidebarState`.

### [Navigation & Routing](#16.2)
Detailed exploration of the `st.navigation` API, the implementation of `st.switch_page`, and how URL-based routing works. This includes the logic for handling the legacy `pages/` directory vs. the new programmatic API, and how `SidebarNav` handles collapsible sections.

Sources: `lib/streamlit/navigation/page.py`(), `lib/streamlit/commands/navigation.py`(), `frontend/app/src/util/AppNavigation.ts`()

---


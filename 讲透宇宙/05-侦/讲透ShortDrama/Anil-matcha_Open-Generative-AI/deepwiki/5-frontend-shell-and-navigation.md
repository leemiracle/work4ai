<!-- source: DeepWiki mcp.deepwiki.com · repo Anil-matcha/Open-Generative-AI · page 5 Frontend Shell and Navigation · fetched 2026-11-12 -->

# Frontend Shell and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StandaloneShell.js
- packages/studio/src/muapi.js
- src/components/Header.js
- src/main.js

</details>



The Open Generative AI codebase features two distinct frontend shells that serve as the primary containers for the AI Studio modules. While both shells consume the same core logic and studio components, they utilize different routing mechanisms and UI patterns.

## Architecture Overview

The system is designed around a "Bring Your Own Key" (BYOK) model. Users provide a Muapi API key which is stored in `localStorage` as `muapi_key` [packages/studio/src/muapi.js:46](). This key is used to authenticate requests and fetch the user's credit balance.

### Shell Comparison

| Feature | Next.js Shell (`StandaloneShell`) | Vite Shell (`main.js`) |
| :--- | :--- | :--- |
| **Framework** | Next.js (React) | Vanilla JS / Vite |
| **Routing** | State-based Tab Switching | Dynamic Import Router (DOM-based) |
| **Persistence** | `localStorage` (`muapi_key`) | `localStorage` (`muapi_key`) |
| **Balance Display** | Real-time Polling (30s) | On-demand via `SettingsModal` |
| **Entry Point** | `app/studio/page.js` | `src/main.js` |

## System Navigation Flow

The following diagram illustrates how the navigation systems map to the underlying code entities and how they transition between studio modules.

### Navigation and Routing Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks 'Video Studio'"]
        RouteState["Current Active View"]
    end

    subgraph "Code Entity Space"
        subgraph "Next.js Shell"
            SS["StandaloneShell.js"]
            TABS["TABS array"]
            setActiveTab["setActiveTab(id)"]
            
            SS --> TABS
            UserAction -.-> setActiveTab
            setActiveTab --> RouteState
        end

        subgraph "Vite Shell"
            MJS["main.js"]
            NAV["navigate(page)"]
            HEADER["Header.js"]
            MP["mountedPages cache"]
            
            HEADER -- "calls" --> NAV
            NAV -- "import()" --> VS["VideoStudio.js"]
            NAV -- "updates" --> MP
            UserAction -.-> HEADER
        end
    end

    RouteState -- "Renders" --> VS_COMP["VideoStudio Component"]
```
Sources: [components/StandaloneShell.js:15-179](), [src/main.js:12-56](), [src/components/Header.js:52-56]()

## Next.js Web App Shell

The Next.js shell is the primary web interface. It uses the `StandaloneShell` component to manage the application state, including authentication status and the active studio tab.

*   **Authentication Flow**: On mount, the shell checks `localStorage` for a key. If absent, it renders the `ApiKeyModal` [components/StandaloneShell.js:13]().
*   **Balance Management**: It implements balance polling using the `getUserBalance` utility from the `studio` package [components/StandaloneShell.js:6]().
*   **Tab Switching**: Uses an `activeTab` state and a `TABS` configuration array to render modules like `ImageStudio`, `VideoStudio`, `WorkflowStudio`, and `AgentStudio` [components/StandaloneShell.js:15-179]().
*   **Dynamic Loading**: Heavy components like `DesignAgentStudio` are loaded via `next/dynamic` to reduce initial bundle size [components/StandaloneShell.js:8-11]().

For details, see [Next.js Web App Shell](#5.1).

Sources: [components/StandaloneShell.js:1-179]()

## Vite/Vanilla-JS App Shell

The Vite-based shell is used for the standalone SPA and the Electron desktop wrapper. It utilizes a custom vanilla JavaScript router located in `src/main.js`.

*   **State Persistence**: To ensure async generations survive tab switches, the shell maintains a `mountedPages` cache [src/main.js:9](). Instead of destroying DOM nodes on navigation, it toggles `style.display = 'none'` [src/main.js:16-20]().
*   **Dynamic Loading**: It uses native dynamic `import()` statements to code-split studio modules like `VideoStudio`, `CinemaStudio`, and `AgentStudio` [src/main.js:31-54]().
*   **Header Navigation**: The `Header` component creates the navigation menu [src/components/Header.js:31-39]() and triggers the `navigate` function on click [src/components/Header.js:52-56]().
*   **Internationalization**: Integrated with `src/lib/i18n.js` to support English and Chinese locales via `t()` translation keys [src/components/Header.js:2]().

For details, see [Vite/Vanilla-JS App Shell](#5.2).

Sources: [src/main.js:1-80](), [src/components/Header.js:1-98]()

## Authentication and Settings

Both shells share common logic for handling API keys and routing through the `muapi.js` client.

### Key Lifecycle and API Proxying
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User enters API Key"]
        Persist["Key saved to localStorage"]
        Proxy["Request routed via /api/v1"]
    end

    subgraph "Code Entity Space"
        Modal["ApiKeyModal / SettingsModal"]
        MUAPI["muapi.js"]
        BASE_URL["BASE_URL = '/api'"]
        FETCH["fetch(url, headers)"]
        
        Input --> Modal
        Modal -- "onSave" --> MUAPI
        MUAPI -- "defines" --> BASE_URL
        BASE_URL --> FETCH
        FETCH -- "x-api-key" --> Proxy
    end
```
Sources: [packages/studio/src/muapi.js:6-8](), [packages/studio/src/muapi.js:44-48](), [src/components/Header.js:77-79]()

### Shared Settings Functionality
*   **CORS Bypass**: The `BASE_URL` logic in `muapi.js` automatically detects if the app is running in a browser to route through the `/api` proxy (bypassing CORS) or calling `https://api.muapi.ai` directly for Electron/SSR [packages/studio/src/muapi.js:6-9]().
*   **Auth Interceptor**: Both shells respond to the `muapi:auth-required` custom event, which is dispatched by the API client when a `401` or `403` status is received [packages/studio/src/muapi.js:11-15]().

Sources: [packages/studio/src/muapi.js:1-61](), [src/components/Header.js:67-90]()

---


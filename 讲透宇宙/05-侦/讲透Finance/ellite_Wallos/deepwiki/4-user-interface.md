<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/icon/apple-touch-icon-152.png](images/icon/apple-touch-icon-152.png)
- [images/icon/apple-touch-icon-180.png](images/icon/apple-touch-icon-180.png)
- [images/icon/apple-touch-icon.png](images/icon/apple-touch-icon.png)
- [images/siteicons/pwa/calendar.png](images/siteicons/pwa/calendar.png)
- [includes/header.php](includes/header.php)
- [includes/version.php](includes/version.php)
- [login.php](login.php)
- [manifest.json](manifest.json)
- [service-worker.js](service-worker.js)
- [styles/styles.css](styles/styles.css)

</details>



This page provides a high-level overview of the Wallos frontend architecture. Wallos is designed as a responsive, themeable web application with Progressive Web App (PWA) capabilities, ensuring a consistent experience across desktop and mobile devices.

## UI Architecture Overview

The Wallos interface is rendered server-side using PHP, with dynamic interactions handled by vanilla JavaScript and styled via a comprehensive CSS system. The architecture prioritizes performance through PWA caching and accessibility through a responsive design.

```mermaid
graph TD
    subgraph "Client Layer"
        Browser["User Browser"]
        SW["service-worker.js"]
    end

    subgraph "Code Entity Space: Frontend"
        CSS["styles/styles.css"]
        ThemeJS["scripts/theme.js"]
        CommonJS["scripts/common.js"]
        MainCSS["styles/theme.css"]
    end

    subgraph "Code Entity Space: Backend"
        Header["includes/header.php"]
        Login["login.php"]
        Dashboard["index.php"]
    end

    Browser --> Header
    Header --> CSS
    Header --> MainCSS
    Header --> ThemeJS
    Header --> CommonJS
    SW -.-> |"Intercepts"| Browser
    Header --> Dashboard
    Login --> Header
```

Sources: [includes/header.php:1-118](), [service-worker.js:1-197]()

## Progressive Web App (PWA)

Wallos functions as a Progressive Web App, allowing it to be installed on mobile devices and providing limited offline capabilities. The core of this functionality resides in the service worker and the web app manifest.

*   **Manifest**: Defines the app's identity, including icons, start URL, and display mode [manifest.json:1-126]().
*   **Service Worker**: Manages three distinct caches: `STATIC_CACHE` for core assets, `PAGES_CACHE` for pre-fetched PHP pages, and `LOGOS_CACHE` for subscription icons [service-worker.js:1-3]().
*   **Offline Support**: Uses a fetch event handler to serve cached content when the network is unavailable [service-worker.js:199-234]().
*   **Prefetching**: The app initiates a prefetch of key pages (Dashboard, Subscriptions, Stats, etc.) via `postMessage` to the service worker once the user session is active [includes/header.php:155-162](), [service-worker.js:154-164]().

For technical details on the caching strategy and installation, see **[Progressive Web App](#4.1)**.

Sources: [service-worker.js:1-234](), [manifest.json:1-126](), [includes/header.php:155-162]()

## Styling & Theming

The styling system is built around CSS variables, enabling real-time theme switching and deep customization.

*   **Theme Modes**: Supports `light`, `dark`, and `automatic` (system preference) modes [includes/header.php:26-29]().
*   **Color Themes**: Provides several presets (blue, red, green, yellow, purple) and supports user-defined custom colors [includes/header.php:36-39](), [includes/header.php:119-151]().
*   **Responsive Design**: Utilizes a mobile-first approach with breakpoints at `768px` to toggle between desktop headers and mobile navigation bars [styles/styles.css:17-21](), [styles/styles.css:92-101]().
*   **Typography**: The application primarily uses the `Barlow` font family for a modern, clean look [styles/styles.css:6-11](), [styles/styles.css:23-29]().

```mermaid
graph LR
    subgraph "Natural Language: Theme Settings"
        T1["Dark Mode"]
        T2["Accent Color"]
        T3["Custom CSS"]
    end

    subgraph "Code Entity: CSS Implementation"
        V1["styles/dark-theme.css"]
        V2[":root { --main-color }"]
        V3["$settings['customCss']"]
    end

    T1 --> V1
    T2 --> V2
    T3 --> V3
```

For information on CSS variables, specific breakpoints, and custom theme implementation, see **[Styling & Theming](#4.2)**.

Sources: [includes/header.php:81-151](), [styles/styles.css:1-101](), [styles/styles.css:6-29]()

## Key UI Components

| Component | Description | Primary Files |
| :--- | :--- | :--- |
| **Header** | Handles global navigation, user dropdown, and logo rendering. | [includes/header.php:165-248]() |
| **Mobile Nav** | A bottom navigation bar optimized for touch targets on mobile devices. | [styles/styles.css:17-21](), [includes/header.php:78]() |
| **Dropdowns** | Interactive menus for user settings and navigation, with mobile-specific overrides. | [styles/styles.css:153-252]() |
| **Buttons** | Standardized `.button` and `.button-secondary` classes with hover transitions. | [styles/styles.css:287-332]() |
| **Password Fields** | Custom input wrapper with visibility toggling. | [styles/styles.css:333-362](), [scripts/password-toggle.js:1-40]() |
| **Error Boxes** | Standardized feedback for validation or system errors. | [styles/styles.css:69-88]() |

Sources: [includes/header.php:78-248](), [styles/styles.css:17-362](), [scripts/password-toggle.js:1-40]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 7 Web Frontend · fetched 2026-11-16 -->

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Web/.gitignore](Web/.gitignore)
- [Web/package.json](Web/package.json)
- [Web/pnpm-lock.yaml](Web/pnpm-lock.yaml)
- [Web/postcss.config.js](Web/postcss.config.js)
- [Web/src/lib/components/Drawer.svelte](Web/src/lib/components/Drawer.svelte)
- [Web/src/lib/components/Nav.svelte](Web/src/lib/components/Nav.svelte)
- [Web/src/routes/+layout.svelte](Web/src/routes/+layout.svelte)
- [Web/src/routes/+page.svelte](Web/src/routes/+page.svelte)
- [Web/src/routes/about/+page.svelte](Web/src/routes/about/+page.svelte)
- [Web/static/logo.svg](Web/static/logo.svg)
- [Web/svelte.config.js](Web/svelte.config.js)

</details>



The web frontend of PiCCANTE is a SvelteKit-based single-page application (SPA) bundled directly into the firmware’s embedded LittleFS filesystem. It provides a real-time configuration dashboard, system statistics, and build metadata visualization. The user interface communicates with the device's embedded HTTP server via REST APIs over Wi-Fi or Access Point mode.

The frontend codebase is located under the `Web/` directory and is structured around modern Svelte 5 runes, PostCSS styling, and a single-bundle build strategy optimized for low memory footprints and rapid static asset serving.

```mermaid
graph TD
    subgraph "Frontend Codebase Web/src"
        Config[("svelte.config.js")] --> Kit["SvelteKit SPA Engine"]
        Layout["+layout.svelte"] --> HeaderNav["Header & Nav Components"]
        Layout --> PageStatus["Status Route +page.svelte"]
        Layout --> PageAbout["About Route about/+page.svelte"]
    end
    subgraph "Build & Output"
        Kit --> ViteBuild["Vite Build Output (single bundle)"]
        ViteBuild --> CMakeFS["generate_littlefs.cmake"]
    end
    
    Sources: [Web/svelte.config.js:1-47](), [Web/src/routes/+layout.svelte:1-36](), [Web/src/routes/+page.svelte:1-35]()
```

---

## Architecture & Sub-Topics Overview

The web frontend architecture is divided into three primary functional domains managed by child pages:
1. **Routes & Settings Page**: Covers the SvelteKit layout, real-time dashboard status page, about page, and settings interface contract (`PiCCANTE_Settings`), partial updates, and runtime mocks. For details, see [Routes & Settings Page](#7.1).
2. **UI Components & Styling**: Covers reusable layout components (Masonry grids, Dropdown, Bar graphs, Navigation drawers, headers) and global PostCSS theming (`main.pcss`). For details, see [UI Components & Styling](#7.2).
3. **Frontend Tooling**: Covers the build pipeline (`pnpm`, Vite, SvelteKit config, TypeScript, ESLint, Prettier) and how final static outputs are bundled and consumed by CMake. For details, see [Frontend Tooling](#7.3).

---

## Frontend-Firmware Interaction

The single-page application interacts with the PiCCANTE firmware by fetching system statistics, telemetry, and configuration parameters through asynchronous REST endpoints exposed by the embedded HTTP server. For example, the status dashboard periodically polls `/api/stats` to render CPU load per core, task priorities, and memory utilization.

```mermaid
sequenceDiagram
    participant Browser as "Browser SPA (+page.svelte)"
    participant HTTPServer as "Firmware HTTP Server (httpserver.c)"
    
    Browser->>HTTPServer: GET /api/stats
    HTTPServer-->>Browser: JSON System & CPU Stats
    Note over Browser,HTTPServer: Periodic polling via fetch() with fallback timeout
    Browser->>HTTPServer: GET /api/settings
    HTTPServer-->>Browser: JSON Configuration Payload
    Browser->>HTTPServer: POST /api/settings (Save/Apply)
    HTTPServer-->>Browser: 200 OK / Reboot Trigger
    
    Sources: [Web/src/routes/+page.svelte:29-58]()
```

---

## Key Frontend Modules

- **Layout & Shell**: The root layout (`[Web/src/routes/+layout.svelte:1-36]()`) establishes a responsive CSS grid structure combining a persistent navigation sidebar (`[Web/src/lib/components/Nav.svelte:1-31]`) and header components.
- **Status Dashboard**: The root route (`[Web/src/routes/+page.svelte:1-58]()`) initializes reactive state bindings for system metrics, rendering dynamic CPU usage bars and sorted FreeRTOS task lists via masonry layouts (`[Web/src/routes/+page.svelte:100-163]()`).
- **About Build Info**: The about page (`[Web/src/routes/about/+page.svelte:1-42]()`) parses firmware version strings, extract commit hashes, and links directly to GitHub commit history.
- **Build Configuration**: SvelteKit is configured with `@sveltejs/adapter-static` using a single-file bundle strategy to optimize file storage within the embedded flash filesystem [Web/svelte.config.js:26-37]().

Sources: [Web/src/routes/+layout.svelte:1-36](), [Web/src/routes/+page.svelte:1-58](), [Web/src/routes/about/+page.svelte:1-42](), [Web/svelte.config.js:1-47]()

---


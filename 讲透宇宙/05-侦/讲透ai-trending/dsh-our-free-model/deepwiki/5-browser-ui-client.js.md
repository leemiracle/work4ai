<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 5 Browser UI (client.js) · fetched 2026-12-01 -->

# Browser UI (client.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)
- [index.js](index.js)
- [scripts/test-all.mjs](scripts/test-all.mjs)

</details>



The browser-side component of the `dsh-our-free-model` plugin, implemented in `client.js`, provides the user interface within the DeepSeek Harness (dsh) web shell. It integrates seamlessly by registering itself with the dsh `ModuleLoader` and utilizing dsh's slot system to inject UI elements [client.js:4-11](). This page offers a high-level overview of its structure and functionality, with detailed explanations deferred to its child pages.

The `client.js` bundle is designed as a hand-written `ModuleLoader` bundle requiring no external build steps or dependencies beyond the `react` library already provided by the dsh shell [client.js:17-18](). It communicates with the plugin's host-side backend via same-origin `/api/our-free-model/*` HTTP routes [client.js:13-15]().

## ModuleLoader Registration and Slots

The `client.js` file registers itself as a module with the dsh `ModuleLoader` under the ID `dsh-our-free-model` [client.js:21-22](). This registration exposes its `factory` function, which receives required services like `slots` and `locale` injected by the runtime [client.js:23-31]().

The plugin contributes UI elements to the dsh web shell through specific slots:
*   **Settings Section**: Injects a dedicated settings section with ID `our-free-model` holding the model roster, usage dashboard, OpenAI forward listener, and plugin switches [client.js:5-7]().
*   **First-Run Announcement**: Injects a versioned onboarding announcement into `settings.onboarding` [client.js:8-9]().

Diagram: ModuleLoader Registration and Slot Injection
```mermaid
graph TD
    A["dshWebShell"] --> B["window.__ModuleLoader__"]
    B --> C["load({ id: 'dsh-our-free-model', factory: ... })"]
    C --> D["client.js"]
    D -- "injects" --> E["slots"]
    D -- "injects" --> F["locale"]
    E -- "registers" --> G["settings.section: 'our-free-model'"]
    E -- "registers" --> H["settings.onboarding"]
```
Sources: [client.js:21-31]()

## API Calls and Data Flow

The browser UI interacts with the plugin's host-side backend by making HTTP requests to same-origin `/api/our-free-model/*` endpoints [client.js:13-15](). Because these routes are served by the host process across all supported kernel lines, the client uses direct fetch calls rather than typed `Remote` bindings [client.js:13-16]().

Diagram: Browser-to-Host Data Flow
```mermaid
graph TD
    A["client.js UI Components"] --> B["fetch('/api/our-free-model/*')"]
    B --> C["index.js Host Backend"]
    C --> D["JsonStore / Model Roster / Stats"]
    D --> C
    C --> B
    B --> A
```
Sources: [client.js:13-16](), [index.js:1-7]()

## Settings Page & UI Components

The UI renders a comprehensive settings surface containing rosters, model cards, pool panels, usage dashboards, heatmaps, and trend charts [client.js:5-7](). All UI styling adheres to dsh theme variables to support dynamic color scheme switches [client.js:18-19]().

For a detailed breakdown of `SettingsPage`, `Roster`, `ModelCard`, `PoolPanel`, `Dashboard`, `Heatmap`, `TrendChart`, and related panels, see [Settings Page & UI Components](#5.1).

Sources: [client.js:5-7](), [client.js:17-19]()

## Announcements, Onboarding & Localization

User onboarding is handled via a versioned announcement mechanism that triggers once per version bump [client.js:8-9](). Internal browser communication relies on custom events prefixed with `ofm:*`, and localization strings are managed via the dsh `locale` service [client.js:30-31]().

For detailed documentation on `AnnouncementGate`, custom event buses, and locale dictionaries (`zh`/`en`), see [Announcements, Onboarding & Localization](#5.2).

Sources: [client.js:8-9](), [client.js:30-31]()

---


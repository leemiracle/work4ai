<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 6 Web Workbench · fetched 2026-11-13 -->

# Web Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/web-units/test/regions.test.ts](packages/web-units/test/regions.test.ts)
- [packages/web/public/style.css](packages/web/public/style.css)
- [packages/web/src/app.ts](packages/web/src/app.ts)
- [packages/web/src/client-modules/boot.ts](packages/web/src/client-modules/boot.ts)
- [packages/web/src/locale-catalog.ts](packages/web/src/locale-catalog.ts)
- [packages/web/src/model-picker.ts](packages/web/src/model-picker.ts)
- [packages/web/src/presentation.ts](packages/web/src/presentation.ts)
- [packages/web/src/region-slots.ts](packages/web/src/region-slots.ts)
- [packages/web/src/theme-boot.ts](packages/web/src/theme-boot.ts)
- [packages/web/src/turns.ts](packages/web/src/turns.ts)
- [packages/web/test/app.test.ts](packages/web/test/app.test.ts)
- [packages/web/test/empty-state-layout.test.ts](packages/web/test/empty-state-layout.test.ts)
- [packages/web/test/skin-theme-boot.test.ts](packages/web/test/skin-theme-boot.test.ts)
- [packages/web/test/trace-panel-layout.test.ts](packages/web/test/trace-panel-layout.test.ts)
- [tools/guards/ratchet.json](tools/guards/ratchet.json)
- [tools/guards/src/ratchet.test.ts](tools/guards/src/ratchet.test.ts)

</details>



The Web Workbench package (`@agnes/web` and associated packages like `@agnes/web-ui`, `@agnes/web-units`, and `@agnes/web-client`) provides the browser-based graphical user interface for Agnes Harness (AGH). It runs as a single-page application communicating with the daemon via JSON-RPC over WebSockets (`agnes-v1`), managing sessions, conversation timelines, live agent execution traces, interactive tool call approvals, and administrative configuration panels.

Sources: [packages/web/src/app.ts:1-124](), [packages/web/src/client-modules/boot.ts:1-24]()

```mermaid
graph TD
  subgraph "Natural Language Space: Browser UI Architecture"
    A["Client App Bootstrap"] --> B["Cordis Context Tree"]
    B --> C["Slot Registry (DSH)"]
    C --> D["UI Units & React Components"]
  end

  subgraph "Code Entity Space"
  subgraph "packages/web/src"
    E["app.ts"] --> F["boot.ts:startClientModules()"]
  end
  subgraph "packages/web-client/src"
    F --> G["SlotRegistry"]
    F --> H["SessionService"]
  end
  subgraph "packages/web-units/src"
    G --> I["Conversation"]
    G --> J["Sidebar"]
    G --> K["SettingsBuiltin"]
  end
  end

  A -.-> E
  B -.-> F
  C -.-> G
  D -.-> I
```
*Diagram 1: Browser client architecture mapping natural language concepts to package modules and entry points.*
Sources: [packages/web/src/app.ts:1-124](), [packages/web/src/client-modules/boot.ts:108-167]()

---

## App Bootstrap and Shell

The web client starts in `packages/web/src/app.ts`, which initializes the network client via `createClient`, configures the persistent session transport (`agnes-v1`), and establishes DOM bindings [packages/web/src/app.ts:120-124](). It wires up live connection state supervision via `createReconnectController` and mounts the notification infrastructure using `@agnes/web-ui` [packages/web/src/app.ts:133-156]().

Client modules are loaded inside a dedicated `Cordis` context tree via `startClientModules()` [packages/web/src/client-modules/boot.ts:108-146](). This runtime provisions core client services including `AgnesClientService`, `ThemeService`, `SessionService`, `ClientResourceService`, `LocaleService`, and `CommandService` [packages/web/src/client-modules/boot.ts:151-165]().

For details, see [App Bootstrap and Shell](#6.1).

Sources: [packages/web/src/app.ts:120-156](), [packages/web/src/client-modules/boot.ts:108-167]()

---

## Region Slots and DSH

The workbench uses a Dynamic Slot Hierarchy (DSH) model provided by `@agnes/web-client` and rendered via `SlotOutlet` and `SlotRegistry` [packages/web/src/region-slots.ts:9-21](). Instead of monolithic rendering, page regions—such as the sidebar, transcript, conversation composer, approval cards, and settings panes—are dynamically mounted into named slots [packages/web/src/region-slots.ts:96-166]().

Built-in UI units from `@agnes/web-units` populate these slots, while extension packages can contribute custom UI elements by registering handlers with specific priorities.

For details, see [Region Slots and DSH](#6.2).

Sources: [packages/web/src/region-slots.ts:9-166]()

---

## Composer and Input Controls

The Composer component handles prompt authoring, user attachments, image downscaling, and permission mode selection [packages/web/src/region-slots.ts:29-37](). It integrates with `composer-memory.ts` to persist drafts and selections across reloads [packages/web/src/app.ts:41]() and coordinates submission guards, model selectors, and queue state [packages/web/src/app.ts:51-68]().

For details, see [Composer and Input Controls](#6.3).

Sources: [packages/web/src/app.ts:41-68](), [packages/web/src/region-slots.ts:29-37]()

---

## Timeline and Conversation Rendering

Conversation histories are rendered via the timeline subsystem [packages/web/src/region-slots.ts:59-61](). The timeline renderer (`createTimelineRenderer`) manages virtualized node streaming, fingerprinting, sticky-to-bottom scrolling during active generation, and Markdown rendering for assistant turns, tool invocation cards, and error states [packages/web/src/app.ts:71]().

For details, see [Timeline and Conversation Rendering](#6.4).

Sources: [packages/web/src/app.ts:71](), [packages/web/src/region-slots.ts:59-61]()

---

## Settings, Appearance and Skins

Global configurations, provider accounts, theme preferences, and localized appearance settings are managed through `createSettingsController` and rendered via dedicated settings panes [packages/web/src/app.ts:32](). The workbench supports dynamic skin packages (`skin.ts`) that fetch and cache custom CSS variables to re-theme the application interface [packages/web/src/app.ts:75-82]().

For details, see [Settings, Appearance and Skins](#6.5).

Sources: [packages/web/src/app.ts:32](), [packages/web/src/app.ts:75-82]()

---

## Trace Panel and Diagnostics

The trace panel surfaces low-level execution telemetry, inference step metrics, and tool invocation trees [packages/web/src/app.ts:56](). It provides virtualized windowing for large traces, diagnostics bundle exports with sensitive data redaction, and an interactive diagnostics dialog for troubleshooting runtime issues [packages/web/src/app.ts:43]().

For details, see [Trace Panel and Diagnostics](#6.6).

Sources: [packages/web/src/app.ts:43](), [packages/web/src/app.ts:56]()

---

## Web UI Component Library and Build

The `@agnes/web-ui` package supplies foundational React primitives such as tooltips, popovers, notification hosts, and modal dialog roots [packages/web/src/app.ts:27](). These components adhere to strict accessibility and design token rules defined in stylesheets [packages/web/public/style.css:1-160](). The build tooling packages these assets for serving via the daemon's embedded web server [packages/daemon/src/surfaces:33]().

```mermaid
sequenceDiagram
  participant B as "Browser Client app.ts"
  participant S as "SessionService"
  participant D as "Daemon RPC (agnes-v1)"
  participant T as "TimelineRenderer"

  B->>S: "loadWebSession()"
  S->>D: "projectUI()"
  D-->>S: "UITimeline"
  S->>T: "render(nodes, turns)"
  T-->>B: "DOM Update & Sticky Scroll"
```
*Diagram 2: Session loading and UI projection data flow.*
Sources: [packages/web/src/app.ts:71](), [packages/web/src/session-binding.ts:1-31]()

For details, see [Web UI Component Library and Build](#6.7).

Sources: [packages/web/src/app.ts:27](), [packages/web/public/style.css:1-160](), [packages/daemon/src/surfaces:33]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 12 Settings and Configuration · fetched 2026-11-13 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/apis/index.ts](src/lib/apis/index.ts)
- [src/lib/components/chat/SettingsModal.svelte](src/lib/components/chat/SettingsModal.svelte)
- [src/lib/stores/index.ts](src/lib/stores/index.ts)
- [src/routes/(app)/+layout.svelte](src/routes/(app)/+layout.svelte)
- [src/routes/(app)/+page.svelte](src/routes/(app)/+page.svelte)
- [src/routes/(app)/c/[id]/+page.svelte](src/routes/(app)/c/[id]/+page.svelte)
- [src/routes/+layout.svelte](src/routes/+layout.svelte)

</details>



## Purpose and scope

Open WebUI’s settings system brings together application-wide state, user preferences, and the interfaces used to view or change settings. This page summarizes how those pieces fit together and links to child pages for implementation details. [src/lib/stores/index.ts:11-20](), [src/lib/components/chat/SettingsModal.svelte:12-16]()

Sources: [src/lib/stores/index.ts:11-20](), [src/lib/components/chat/SettingsModal.svelte:12-16]()

## Configuration system overview

The frontend maintains shared state in Svelte stores, including `config`, `settings`, `user`, and `models`. The app layout loads user settings and backend configuration into this state; the settings modal provides an interface for browsing personal and admin settings. These are related but distinct concerns: application startup initializes state, while the modal organizes settings interactions. [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:77-83](), [src/lib/stores/index.ts:115-121](), [src/routes/(app)/+layout.svelte:71-94](), [src/routes/(app)/+layout.svelte:175-192]()

For the initialization sequence and layout responsibilities, see [Application Lifecycle and Layout](#12.1). For backend configuration persistence and its API, see [PersistentConfig System](#12.2). [src/routes/(app)/+layout.svelte:71-85](), [src/routes/(app)/+layout.svelte:175-192]()

Sources: [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:77-83](), [src/lib/stores/index.ts:115-121](), [src/routes/(app)/+layout.svelte:71-94](), [src/routes/(app)/+layout.svelte:175-192]()

### Settings flow: application state and code entities

Title: "Settings Initialization and Shared State"

```mermaid
flowchart LR
    AppLayout["src/routes/(app)/+layout.svelte"]
    GetUserSettings["getUserSettings"]
    GetBackendConfig["getBackendConfig"]
    SettingsStore["settings"]
    ConfigStore["config"]
    ModelsStore["models"]
    SetModels["setModels"]

    AppLayout --> GetUserSettings
    GetUserSettings --> SettingsStore
    AppLayout --> GetBackendConfig
    GetBackendConfig --> ConfigStore
    AppLayout --> SetModels
    SetModels --> ModelsStore
    SettingsStore --> SetModels
    ConfigStore --> SetModels
```

Sources: [src/routes/(app)/+layout.svelte:71-94](), [src/routes/(app)/+layout.svelte:175-185](), [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:77-83](), [src/lib/stores/index.ts:115-121]()

## Application lifecycle and integration

The app layout loads user preferences through `setUserSettings()`, places the UI settings in the `settings` store, loads keybindings, and applies text scale and font preferences. It also refreshes backend configuration and related data such as models, tools, and skills. This connects configuration loading to the broader application bootstrap rather than making the settings modal responsible for all initialization. [src/routes/(app)/+layout.svelte:71-85](), [src/routes/(app)/+layout.svelte:175-192]()

For the full initialization sequence, global stores, toasts, onboarding, and layout lifecycle, see [Application Lifecycle and Layout](#12.1). [src/routes/+layout.svelte:5-12](), [src/lib/stores/index.ts:11-20]()

Sources: [src/routes/(app)/+layout.svelte:71-85](), [src/routes/(app)/+layout.svelte:175-192](), [src/routes/+layout.svelte:5-12](), [src/lib/stores/index.ts:11-20]()

## Persistent configuration

The frontend has a `config` store for backend configuration and a separate `settings` store for user settings. During access refresh, the app calls `getBackendConfig()` and stores its result in `config`; user preferences are loaded separately through `getUserSettings()`. This page does not detail backend persistence mechanics; see the child page for the backend configuration system, configs router, and connection modals. [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:115-121](), [src/routes/(app)/+layout.svelte:71-76](), [src/routes/(app)/+layout.svelte:175-185]()

Sources: [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:115-121](), [src/routes/(app)/+layout.svelte:71-76](), [src/routes/(app)/+layout.svelte:175-185]()

## Settings UI

`SettingsModal.svelte` composes personal settings panels and admin panels, while grouping tabs into categories and maintaining the selected tab and search state. It loads personal UI settings when opened. The shared `showSettings` store supports opening the modal generally or requesting a specific tab; the app layout also handles a `settings` URL parameter to request a tab. [src/lib/components/chat/SettingsModal.svelte:17-31](), [src/lib/components/chat/SettingsModal.svelte:67-71](), [src/lib/components/chat/SettingsModal.svelte:90-127](), [src/lib/stores/index.ts:151-159](), [src/routes/(app)/+layout.svelte:207-226]()

For tab search, feature flags, panels, and shortcuts, see [Settings UI](#12.3). [src/lib/components/chat/SettingsModal.svelte:3-7](), [src/lib/components/chat/SettingsModal.svelte:17-31]()

Sources: [src/lib/components/chat/SettingsModal.svelte:17-31](), [src/lib/components/chat/SettingsModal.svelte:67-71](), [src/lib/components/chat/SettingsModal.svelte:90-127](), [src/lib/stores/index.ts:151-159](), [src/routes/(app)/+layout.svelte:207-226]()

### Settings UI: modal, request store, and panels

Title: "Settings Modal and Application Entry Points"

```mermaid
flowchart LR
    SettingsRequest["showSettings"]
    UrlRequest["settings URL parameter"]
    AppLayout["src/routes/(app)/+layout.svelte"]
    SettingsModal["SettingsModal.svelte"]
    PersonalPanels["General / Interface / Audio / Account"]
    AdminPanels["Admin settings panels"]
    UserSettingsApi["getUserSettings"]
    SettingsStore["settings"]

    SettingsRequest --> SettingsModal
    UrlRequest --> AppLayout
    AppLayout --> SettingsRequest
    SettingsModal --> PersonalPanels
    SettingsModal --> AdminPanels
    SettingsModal --> UserSettingsApi
    UserSettingsApi --> SettingsStore
```

Sources: [src/lib/stores/index.ts:151-159](), [src/routes/(app)/+layout.svelte:207-226](), [src/lib/components/chat/SettingsModal.svelte:17-31](), [src/lib/components/chat/SettingsModal.svelte:90-127]()

## Environment variables

Environment variables are part of the deployment configuration surface, distinct from the frontend user settings stores. This parent page does not enumerate variables or their effects; see [Environment Variables](#12.4) for the reference. [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:115-121]()

Sources: [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:115-121]()

## Summary

Settings span application initialization, shared frontend state, and the settings modal. The app layout loads user and backend configuration into distinct stores, while the modal provides entry points to personal and admin settings panels. The child pages cover lifecycle details, backend persistence, UI behavior, and environment variables. [src/routes/(app)/+layout.svelte:71-94](), [src/routes/(app)/+layout.svelte:175-185](), [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:115-121](), [src/lib/components/chat/SettingsModal.svelte:17-31]()

Sources: [src/routes/(app)/+layout.svelte:71-94](), [src/routes/(app)/+layout.svelte:175-185](), [src/lib/stores/index.ts:19-20](), [src/lib/stores/index.ts:115-121](), [src/lib/components/chat/SettingsModal.svelte:17-31]()

---


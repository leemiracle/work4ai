<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 5 Plugin Development Guide · fetched 2026-11-19 -->

# Plugin Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugin-development.en.md](docs/plugin-development.en.md)
- [docs/plugin-development.md](docs/plugin-development.md)
- [dsh-plugin-desktop/docs/plugin-services.i18n.yaml](dsh-plugin-desktop/docs/plugin-services.i18n.yaml)
- [dsh-plugin-desktop/docs/plugin-services.md](dsh-plugin-desktop/docs/plugin-services.md)
- [dsh-plugin-desktop/docs/plugin-services.zh.md](dsh-plugin-desktop/docs/plugin-services.zh.md)
- [dsh-plugin-desktop/src/client/desktop-settings-locales.ts](dsh-plugin-desktop/src/client/desktop-settings-locales.ts)
- [dsh-plugin-desktop/src/client/directory-picker.ts](dsh-plugin-desktop/src/client/directory-picker.ts)
- [dsh-plugin-desktop/src/client/workspace-folder-drop.ts](dsh-plugin-desktop/src/client/workspace-folder-drop.ts)
- [dsh-plugin-desktop/src/directory-picker-contract.ts](dsh-plugin-desktop/src/directory-picker-contract.ts)
- [dsh-plugin-desktop/src/directory-picker-route.ts](dsh-plugin-desktop/src/directory-picker-route.ts)
- [dsh-plugin-desktop/src/file-path-bridge-contract.ts](dsh-plugin-desktop/src/file-path-bridge-contract.ts)
- [dsh-plugin-desktop/src/preload.ts](dsh-plugin-desktop/src/preload.ts)
- [dsh-plugin-desktop/src/window-chrome.ts](dsh-plugin-desktop/src/window-chrome.ts)
- [dsh-plugin-desktop/src/workspace-admission.ts](dsh-plugin-desktop/src/workspace-admission.ts)
- [dsh-plugin-desktop/tests/client-directory-picker.spec.ts](dsh-plugin-desktop/tests/client-directory-picker.spec.ts)
- [dsh-plugin-desktop/tests/client-workspace-folder-drop.spec.ts](dsh-plugin-desktop/tests/client-workspace-folder-drop.spec.ts)
- [dsh-plugin-desktop/tests/directory-picker-route.spec.ts](dsh-plugin-desktop/tests/directory-picker-route.spec.ts)
- [dsh-plugin-desktop/tests/workspace-admission.spec.ts](dsh-plugin-desktop/tests/workspace-admission.spec.ts)

</details>



This guide describes the supported integration contracts for third-party plugin authors targeting DSH Desktop. DSH Desktop follows a "composition-first" philosophy where the desktop shell itself is an ordinary Cordis plugin, and third-party extensions should interact via stable service contracts rather than internal Electron APIs [docs/plugin-development.en.md:128-133]().

## Two-Layer Architecture

Plugins in DSH Desktop operate across two distinct layers: the **Host** (Electron main process) and the **Client** (Sandboxed Web renderer).

### Data Flow Overview

The following diagram illustrates how services are injected and how data flows between the native shell and the plugin environment.

**System Data Flow and Service Injection**
```mermaid
flowchart LR
  subgraph Electron["Electron Main Process (Native)"]
    Launcher["Launcher (Private)"]
    Native["Native Shell (Window/Tray/Terminal)"]
  end

  subgraph Host["Host Cordis Generation"]
    Profiles["desktopProfiles Service"]
    Pnpm["desktopPnpm Service"]
    ThirdPartyHost["Third-party Host Plugin"]
  end

  subgraph Renderer["Sandboxed Web Renderer"]
    Window["desktopWindow Service"]
    ThirdPartyClient["Third-party Client Module"]
  end

  Launcher -->|"Initializes"| Profiles
  Launcher -->|"Initializes"| Pnpm
  Native -.->|"Geometry Insets"| Window
  ThirdPartyHost -->|"Consumes"| Profiles
  ThirdPartyHost -->|"Consumes"| Pnpm
  ThirdPartyClient -->|"Consumes"| Window
  Host <-->|"Loopback HTTP/WS"| Renderer
```
Sources: [dsh-plugin-desktop/docs/plugin-services.md:9-41](), [docs/plugin-development.en.md:5-14]()

## Public Host Services

Host-side plugins can inject two primary services to interact with the Desktop environment. These services are available in the main process Cordis context.

### 1. `desktopProfiles`
Used to manage the DSH profile lifecycle. It provides the `current` profile name and directory, and allows requesting a restart into a different profile [dsh-plugin-desktop/docs/plugin-services.md:117-128]().
*   **Key Property**: `current` (contains `name` and `dir`) [dsh-plugin-desktop/docs/plugin-services.md:121-124]().
*   **Key Method**: `select(name: string)` triggers an Electron relaunch [dsh-plugin-desktop/docs/plugin-services.md:126-132]().

### 2. `desktopPnpm`
Provides a managed interface for `pnpm` operations within the active profile. It is the only supported way to perform plugin installations or updates programmatically [dsh-plugin-desktop/docs/plugin-services.md:136-170]().
*   **`runPlugin()`**: Executes `dsh plugin` commands [dsh-plugin-desktop/docs/plugin-services.md:141-145]().
*   **`installPlugin()`**: A recoverable installation path using a WAL-based receipt system [dsh-plugin-desktop/docs/plugin-services.md:157-166]().

For detailed method signatures and concurrency rules, see [Public Host Services (desktopProfiles & desktopPnpm)](#5.1).

## Public Client Service & UI Integration

Client-side plugins (Web modules) interact with the desktop environment via the `desktopWindow` service.

### `desktopWindow` Service
This service provides immutable facts about the native window's state, such as its platform, presentation mode, and safe area insets [dsh-plugin-desktop/docs/plugin-services.md:66-87]().

| Property | Description |
| :--- | :--- |
| `mode` | `compatibility`, `extended`, or `advanced` |
| `platform` | `darwin`, `win32`, or `linux` |
| `material` | The active backdrop (e.g., `mica`, `acrylic`, `transparent`) |
| `safeAreaInsets` | CSS pixel offsets for content positioning |

### UI Slots and Markers
*   **`desktop.titlebar.action`**: A list slot for adding buttons to the titlebar in compatibility/extended modes [dsh-plugin-desktop/docs/plugin-services.md:95]().
*   **Data Attributes**: Desktop marks the UI with `data-dsh-desktop-frame="titlebar"` and `data-dsh-desktop-content-viewport` to assist with CSS targeting [dsh-plugin-desktop/docs/plugin-services.md:96-97]().

For safe patterns and layout constants, see [Public Client Service (desktopWindow) & Slot API](#5.2).

## Injection Patterns

### Desktop-Only Plugins
Declare Desktop services as required in the `inject` array. The plugin will only load when these services are present [docs/plugin-development.en.md:20-29]().

### Cross-Environment Plugins
To support both DSH Desktop and the standard `dsh web` (CLI/Browser), use dynamic injection. Inject standard services (like `webServer`) first, then check for `desktopProfiles` at runtime [docs/plugin-development.en.md:67-89]().

**Dynamic Detection Pattern**
```ts
export const inject = ['loader']
export function apply(ctx: Context) {
  const profiles = ctx.get('desktopProfiles')
  if (profiles) {
    // Desktop-specific logic
    ctx.inject(['desktopPnpm'], (pnpm) => { /* ... */ })
  } else {
    // Standard DSH fallback
  }
}
```
Sources: [docs/plugin-development.en.md:71-89]()

## Stability Boundary

To ensure ecosystem stability, authors must adhere to the following boundaries:
*   **Do Not Use**: Raw Electron `BrowserWindow` APIs, `desktopRuntime` (internal adapter), or `desktopPnpmBootstrap` [docs/plugin-development.en.md:113-115]().
*   **Do Not Infer**: Never infer the profile directory from `process.argv` or `$DSH_HOME`; always use `desktopProfiles.current` [docs/plugin-development.en.md:91]().
*   **Interoperability**: Refer to the [DSH Community Fabric (Plugin Interoperability RFC)](#5.3) for the evolving standard on manifests and capabilities.

Sources: [docs/plugin-development.en.md:113-115](), [dsh-plugin-desktop/docs/plugin-services.md:5]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 6 Graphical Clients · fetched 2026-11-19 -->

# Graphical Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/e2e/regression/multi-server.spec.ts](packages/app/e2e/regression/multi-server.spec.ts)
- [packages/app/e2e/regression/settings.spec.ts](packages/app/e2e/regression/settings.spec.ts)
- [packages/app/e2e/regression/tabs.spec.ts](packages/app/e2e/regression/tabs.spec.ts)
- [packages/app/e2e/utils/mock-api.ts](packages/app/e2e/utils/mock-api.ts)
- [packages/app/e2e/utils/mock-server.ts](packages/app/e2e/utils/mock-server.ts)
- [packages/app/src/app.tsx](packages/app/src/app.tsx)
- [packages/app/src/runtime/i18n/en.ts](packages/app/src/runtime/i18n/en.ts)
- [packages/app/src/settings/experimental/experimental.tsx](packages/app/src/settings/experimental/experimental.tsx)
- [packages/app/src/settings/general/general.tsx](packages/app/src/settings/general/general.tsx)
- [packages/app/src/settings/model.test.ts](packages/app/src/settings/model.test.ts)
- [packages/app/src/settings/model.tsx](packages/app/src/settings/model.tsx)
- [packages/app/src/settings/search-catalog.ts](packages/app/src/settings/search-catalog.ts)
- [packages/app/src/settings/search-index.ts](packages/app/src/settings/search-index.ts)
- [packages/app/src/settings/search-results.test.ts](packages/app/src/settings/search-results.test.ts)
- [packages/app/src/settings/search-results.ts](packages/app/src/settings/search-results.ts)
- [packages/app/src/shell/shell.tsx](packages/app/src/shell/shell.tsx)
- [packages/app/src/shell/titlebar/inbox-model.ts](packages/app/src/shell/titlebar/inbox-model.ts)
- [packages/app/src/shell/titlebar/inbox.tsx](packages/app/src/shell/titlebar/inbox.tsx)
- [packages/app/src/shell/titlebar/project-session-row.tsx](packages/app/src/shell/titlebar/project-session-row.tsx)
- [packages/app/src/shell/titlebar/sidebar-customized.tsx](packages/app/src/shell/titlebar/sidebar-customized.tsx)
- [packages/app/src/shell/titlebar/sidebar-organized.tsx](packages/app/src/shell/titlebar/sidebar-organized.tsx)
- [packages/app/src/shell/titlebar/tab-nav.css](packages/app/src/shell/titlebar/tab-nav.css)
- [packages/app/src/shell/titlebar/tab-nav.tsx](packages/app/src/shell/titlebar/tab-nav.tsx)
- [packages/app/src/shell/titlebar/tab-strip.tsx](packages/app/src/shell/titlebar/tab-strip.tsx)
- [packages/app/src/shell/titlebar/titlebar.tsx](packages/app/src/shell/titlebar/titlebar.tsx)

</details>



This page provides an orientation to the graphical client architecture of OpenCode, centering around the SolidJS application shell (`packages/app`), shared component libraries (`packages/session-ui`, `packages/ui`), rich feature extensions (`packages/gui-plugins`), desktop packaging (`packages/desktop`), and internationalization frameworks. All graphical clients communicate with the OpenCode backend server via the generated client SDKs and share a unified reactive architecture.

For detailed technical implementations, see the corresponding child pages:
- App package & runtime shell → [App Package (Shared Frontend)](#6.1)
- Turn and message timeline rendering → [Session UI Library](#6.2)
- Reusable primitives & styling → [UI Component Library](#6.3)
- Feature extensions & panels → [GUI Plugins](#6.4)
- Electron desktop packaging & IPC → [Desktop Application](#6.5)
- Cross-package localization → [Internationalization](#6.6)

---

## Graphical Client Architecture

The graphical client architecture bridges user actions in the application shell to server-side code entities and model execution loops. It relies on a modular monorepo structure where `packages/app` serves as the central router and provider container, leveraging specialized libraries for UI primitives, session timelines, and native desktop bridges.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Browser["WebBrowserClient"]
    Desktop["packages/desktop ElectronApp"]
  end

  subgraph "SharedFrontendShell"
    AppBase["AppBaseProviders packages/app/src/app.tsx"]
    AppInterface["AppInterface packages/app/src/app.tsx"]
    Router["AppRoutes packages/app/src/shell/routes/routes.tsx"]
  end

  subgraph "SharedUIAndExtensionPackages"
    SessionUI["packages/session-ui"]
    UI["packages/ui"]
    GuiPlugins["packages/gui-plugins"]
  end

  subgraph "CodeEntitySpace"
    Client["packages/client"]
    Server["OpenCode Server"]
  end

  Browser --> AppBase
  Desktop --> AppBase
  AppBase --> AppInterface
  AppInterface --> Router
  Router --> SessionUI
  Router --> UI
  Router --> GuiPlugins
  Router --> Client
  Client --> Server
```

This architecture highlights how both browser and desktop clients bootstrap onto the same `AppBaseProviders` context layer managing themes, localization, errors, dialogs, file rendering, extensions, and queries [packages/app/src/app.tsx:51-85](). The `AppInterface` composes global UI context providers like tabs, commands, and settings, under the routing scope defined by `AppRoutes` [packages/app/src/app.tsx:91-123](). The layout engine (`Layout` in `packages/app/src/shell/shell.tsx`) coordinates sidebar peeking, panel resizing, and state persistence [packages/app/src/shell/shell.tsx:35-146](). The route components then orchestrate UI rendering by delegating to the UI primitives, session UI timelines, and GUI extensions. The client SDK handles communication to the backend server processes.

Sources: [packages/app/src/app.tsx:1-123](), [packages/app/src/shell/shell.tsx:35-146]()

---

## 6.1. App Package (Shared Frontend)

The `packages/app` package contains the primary SolidJS application shell, routing logic, and global providers. It is structured around two main exported components: `AppBaseProviders` and `AppInterface` [packages/app/src/app.tsx:51-123]().

- **`AppBaseProviders`** establishes top-level contexts including:
  - Meta tags and font injection (`MetaProvider`, `Font`) [packages/app/src/app.tsx:59-61]()
  - Theme and color scheme management (`ThemeProvider`) [packages/app/src/app.tsx:62]()
  - Localization and i18n (`LanguageProvider`, `UiI18nBridge`) [packages/app/src/app.tsx:63-64]()
  - Global error boundaries with Sentry integration [packages/app/src/app.tsx:65-71]()
  - Query client for server data caching (`QueryClientProvider`) [packages/app/src/app.tsx:72]()
  - Modal dialog contexts (`DialogProvider`) [packages/app/src/app.tsx:73]()
  - Extension runtime root (`PluginRoot`) [packages/app/src/app.tsx:74]()
  - File component rendering override (`FileComponentProvider`) [packages/app/src/app.tsx:75]()

- **`AppInterface`** defines nested UI contexts and layout providers:
  - Tabs management (`TabsProvider`) [packages/app/src/app.tsx:97]()
  - Global application state (`GlobalProvider`) [packages/app/src/app.tsx:98]()
  - Project icons and command handling (`ProjectIconsProvider`, `CommandProvider`, `DesktopCommands`) [packages/app/src/app.tsx:99-102]()
  - Voice integration (`VoiceProvider`, `VoiceOverlay`) [packages/app/src/app.tsx:103-107]()
  - Server connection and registry (`ServersProvider`) [packages/app/src/app.tsx:115]()
  - Settings state management (`SettingsProvider`) [packages/app/src/app.tsx:116]()
  - Core routes rendering (`AppRoutes`) [packages/app/src/app.tsx:118]() via Solid Router or custom router replacement

This layering ensures consistent context sharing and state isolation between core providers and route-specific UI.

For comprehensive details, see [App Package (Shared Frontend)](#6.1).

Sources: [packages/app/src/app.tsx:1-123]()

### 6.1.1. Composer & Input

The prompt composer subsystem supports complex user input handling including multi-line prompts, command submission pipelines, queued inputs, drag-and-drop file attachments, and mention/autocomplete adapters. It is shared between the new session creation flow and active session timeline inputs.

Sources: [packages/app/src/app.tsx:1-123]()

### 6.1.2. Settings & Preferences

Settings and preferences cover user configurations via dedicated UI surfaces managed through `SettingsProvider` [packages/app/src/app.tsx:116]() and defined in schema structures (`settingsSchema` in `packages/app/src/settings/model.tsx`) [packages/app/src/settings/model.tsx:13-146](). These surfaces include general app options, appearance and tab layout settings, notification flags, model selections, keybinding customization, shell integrations, workspace inventories, server connection management, experimental feature toggles, and robust fuzzy search capability.

Sources: [packages/app/src/app.tsx:1-123](), [packages/app/src/settings/model.tsx:13-182]()

---

## 6.2. Session UI Library

`packages/session-ui` provides advanced timeline rendering components. It manages projection of session events into rows, rendering of composite message parts, execution feedback UI for tools, and a performant markdown rendering pipeline supported by a dedicated worker process. This package is well-covered by Storybook fixtures and component tests to validate rendering correctness across complex session histories.

For detailed technical documentation, see [Session UI Library](#6.2).

Sources: []()

---

## 6.3. UI Component Library

The `packages/ui` package offers low-level UI primitives used throughout graphical clients. It exports widely-used components such as lists, buttons, dialogs, tab controls, and iconography, alongside SolidJS hooks and state utilities. Styling is implemented on a Tailwind CSS foundation layered with a design token system and custom themes [packages/ui/src/theme/context.tsx:1-108](). Additionally, it hosts i18n catalogs and theme resolution logic for consistent branding and localization.

For comprehensive details, see [UI Component Library](#6.3).

Sources: [packages/app/src/app.tsx:4-7]()

---

## 6.4. GUI Plugins

The `packages/gui-plugins` package contains rich feature panels and integrations that extend the base app shell capabilities. These include:

- Browser automation panels
- Terminal multiplexer tabs supporting persistent PTY sessions
- SSH and Windows Subsystem for Linux (WSL) sidecar sessions
- Pairing dialogs for collaborative workflows
- Code review and diff panels for artifact inspections
- File and artifact viewer enhancements
- Document rendering integrations for Microsoft Office and LaTeX/Merman documents
- Updater and debug panels to assist developers and users

For full technical details, see [GUI Plugins](#6.4).

Sources: []()

---

## 6.5. Desktop Application

The `packages/desktop` package packages the shared `@opencode/app` frontend into a native Electron application. It orchestrates three main Electron processes:

- **Renderer Process:** Runs the full SolidJS app UI (`packages/app`), enhanced with desktop platform context bridges.
- **Preload Process:** Exposes Electron IPC APIs safely bridging renderer and main processes.
- **Main Process:** Node.js environment managing IPC event routing, spawning and supervising a persistent PTY daemon for terminal sessions, and embedding an OpenCode server instance as a sidecar.

Electron build tooling integrates `electron-vite` for development and `electron-builder` for multi-platform packaging, including auto-update mechanisms and icon management.

```mermaid
graph TD
  subgraph "RendererProcess"
    RendererApp["packages/app Frontend"]
    PlatformBridge["Desktop Platform Context"]
  end

  subgraph "PreloadBridge"
    PreloadAPI["Electron IPC Bridge"]
  end

  subgraph "MainProcess"
    MainIndex["Main Process Entry"]
    IPCHandlers["IPC Event Handlers"]
    SidecarServer["Embedded OpenCode Server"]
    PTYDaemon["Persistent PTY Daemon"]
  end

  RendererApp --> PlatformBridge
  PlatformBridge --> PreloadAPI
  PreloadAPI --> IPCHandlers
  IPCHandlers --> MainIndex
  IPCHandlers --> SidecarServer
  IPCHandlers --> PTYDaemon
```

For complete details, see [Desktop Application](#6.5).

Sources: []()

---

## 6.6. Internationalization

Internationalization is implemented across the graphical clients spanning `packages/app`, `packages/ui`, and backend services. This system manages:

- Language catalog structures with hierarchical JSON resources and dictionaries (`packages/app/src/runtime/i18n/en.ts`) [packages/app/src/runtime/i18n/en.ts:1-50]()
- Runtime language selection and dynamic locale switching [packages/app/src/app.tsx:17]()
- RTL-aware UI layout adjustments and development tooling support
- Localized user documentation to aid global adoption

For deep technical details, see [Internationalization](#6.6).

Sources: [packages/app/src/app.tsx:17](), [packages/app/src/runtime/i18n/en.ts:1-50]()

---


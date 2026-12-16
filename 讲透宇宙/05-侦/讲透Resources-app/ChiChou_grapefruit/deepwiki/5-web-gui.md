<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · page 5 Web GUI · fetched 2026-11-16 -->

# Web GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/bun.lock](gui/bun.lock)
- [gui/package.json](gui/package.json)
- [gui/src/components/layout/Workspace.tsx](gui/src/components/layout/Workspace.tsx)
- [gui/src/context/SessionContext.ts](gui/src/context/SessionContext.ts)
- [gui/src/locales/cn/translation.json](gui/src/locales/cn/translation.json)
- [gui/src/locales/en/translation.json](gui/src/locales/en/translation.json)

</details>



## Purpose and Scope

The Web GUI (`gui/`) is the React SPA that provides Grapefruit's user-facing interface. It communicates with the backend server over HTTP REST and Socket.IO, renders a dockable multi-panel workspace, and dispatches typed RPC calls through to Frida agents running inside target processes.

This page covers the GUI's tech stack, build configuration, application routing, the workspace shell architecture, the `SessionContext` and `DockContext` React contexts, the full tab component registry, and the internationalization setup.

For feature-area detail, see:
- Workspace navigation, sidebar, status bar, and command palette: [5.1](#5.1)
- Device, app, and process selection flow: [5.2](#5.2)
- File explorer: [5.3](#5.3)
- Binary / module analysis: [5.4](#5.4)
- Class inspection: [5.5](#5.5)
- Network traffic monitoring: [5.6](#5.6)
- Runtime event monitoring: [5.7](#5.7)
- Data viewers and editors: [5.8](#5.8)
- Backend REST API: [4.1](#4.1)
- WebSocket and RPC layer: [4.2](#4.2)

---

## Tech Stack

The GUI is an independent Vite project. Its build script (`gui/package.json` `scripts.build`) runs `tsgo -b && vite build`, where `tsgo` is the `@typescript/native-preview` native compiler and `vite` is the rolldown-based bundler (`rolldown-vite`).

| Package | Version | Role |
|---------|---------|------|
| `react` | 19 | UI framework |
| `vite` (rolldown-vite) | 7.x | Build tool and dev server |
| `@typescript/native-preview` (`tsgo`) | 7.0-dev | TypeScript type checking and compilation |
| `tailwindcss` | 4 | Utility-first CSS |
| `dockview` | 4.11 | Dockable, draggable panel manager |
| `react-resizable-panels` | 4 | Resizable outer panel layout |
| `@tanstack/react-query` | 5 | Server-state fetching and caching |
| `socket.io-client` | 4.8 | Real-time events and RPC transport |
| `@monaco-editor/react` | 4.7 | Code editor widget (REPL, text editor) |
| `react-router` | 7 | Client-side routing |
| `i18next` + `react-i18next` | 25 + 16 | Internationalization |
| `@xterm/xterm` | 6 | Terminal emulator (agent log panel) |
| `@tanstack/react-virtual` + `react-window` | 3 + 2 | Virtualized list rendering |
| `@tanstack/react-table` | 8 | Headless table component |
| `cmdk` | 1.1 | Command palette |
| `sonner` | 2 | Toast notifications |
| `lucide-react` | 0.552 | Icon library |
| `leaflet` | 1.9 | Maps (geolocation simulation panel) |
| `magika` | 1.0 | ML-based file type detection |
| `@frida/react-use-r2` | 2.0 | radare2 integration hook |

Sources: [gui/package.json:1-66]()

---

## Application Routes

The top-level router in `gui/src/App.tsx` defines four routes:

| Path | Component | Purpose |
|------|-----------|---------|
| `/` | `WelcomePage` | Device list landing page |
| `/list/:udid/apps` | `AppsView` | App list for a selected device |
| `/list/:udid/processes` | `ProcessesView` | Running process list for a device |
| `/workspace/:platform/:device/:mode/:target` | `Workspace` | Full analysis workspace |

In the workspace route, `:platform` is `fruity` (iOS) or `droid` (Android); `:mode` is `app` or `daemon`; `:target` is a bundle ID (app mode) or a PID string (daemon mode).

---

## Workspace Shell

`Workspace` in `gui/src/components/layout/Workspace.tsx` is the root component of the analysis interface. It wraps two providers and then renders `WorkspaceContent`.

### Component Hierarchy

**Diagram: Workspace Shell — Component and Provider Hierarchy**

```mermaid
graph TD
    Workspace["Workspace\nlayout/Workspace.tsx"] --> SessionProvider["SessionProvider\nproviders/SessionProvider"]
    SessionProvider --> R2Provider["R2Provider\nproviders/R2Provider"]
    R2Provider --> WorkspaceContent["WorkspaceContent\n(internal component)"]
    WorkspaceContent --> DockCtx["DockContext.Provider\nvalue: openSingletonPanel, openFilePanel, resetLayout"]
    DockCtx --> HGroup["ResizablePanelGroup\norientation=horizontal\nautoSaveId=workspace-left-split"]
    HGroup --> LeftPanel["ResizablePanel 20%\nLeftPanelView"]
    HGroup --> VGroup["ResizablePanelGroup\norientation=vertical\nautoSaveId=workspace-bottom-split"]
    VGroup --> DockPanel["ResizablePanel id=dock\nDockviewReact\ntheme=dockview-theme-app"]
    VGroup --> BottomPanel["ResizablePanel id=bottom\nBottomPanelView\n(collapsible)"]
    WorkspaceContent --> StatusBar["StatusBar"]
    WorkspaceContent --> CommandPalette["CommandPalette\ntriggered by Ctrl+K / Cmd+K"]
```

Sources: [gui/src/components/layout/Workspace.tsx:77-317]()

### DockviewReact Configuration

A custom theme constant `themeApp` (`{ name: 'app', className: 'dockview-theme-app' }`) is passed to `DockviewReact`. The `components` map registers all panel types by string key; `tabComponents` registers `noClose: NoCloseTabHeader` for panels that should not display a close button (e.g., the `home` tab).

Sources: [gui/src/components/layout/Workspace.tsx:72-75](), [gui/src/components/layout/Workspace.tsx:156-203]()

### Layout Persistence

The dockview layout is saved and restored from `localStorage`. The persistence key is:

```
workspace-dockview-layout:{device}:{mode}:{target}
```

where `{target}` is the bundle ID or PID. The serialized object contains `{ device, mode, target, layout }` where `layout` is the output of `dockApi.toJSON()`. On `DockviewReadyEvent`, if a saved layout exists it is restored via `dockApi.fromJSON(layout)`, otherwise `createDefaultLayout` adds a single non-closeable `home` tab.

The bottom panel collapsed/expanded state is stored separately under `workspace-bottom-panel-visible`.

Sources: [gui/src/components/layout/Workspace.tsx:114-237]()

---

## React Contexts

### SessionContext

`SessionContext` (`gui/src/context/SessionContext.ts`) holds the active session state and is the primary shared data source for all tab components. It is populated by `SessionProvider` and consumed via `useSession()`.

**Diagram: SessionContext — Fields and Types**

```mermaid
graph LR
    useSession["useSession()\ncontext/SessionContext.ts"] --> platform["platform: PlatformType\n'fruity' | 'droid'"]
    useSession --> mode["mode: ModeType\n'app' | 'daemon'"]
    useSession --> device["device: string (UDID)"]
    useSession --> bundle["bundle: string\n(bundle ID / package name)"]
    useSession --> pid["pid: number"]
    useSession --> identifier["identifier: string\n(used for /api/* calls)"]
    useSession --> fruity["fruity: AsyncFruityRPC\n(iOS RPC proxy)"]
    useSession --> droid["droid: AsyncDroidRPC\n(Android RPC proxy)"]
    useSession --> status["status: StatusType\n'connecting' | 'ready' | 'disconnected'"]
    useSession --> socket["socket: Socket\n<SessionClientEvents, SessionServerEvents>"]
    useSession --> fridaMajor["fridaMajor: number\n(16 or 17, defaults to 17)"]
```

`Platform`, `Mode`, and `Status` are exported as `const` objects (typed union strings, not enums). Tab components that need platform-specific RPC calls branch on `platform` and use either `fruity` or `droid`. Calling `fruity` when connected to an Android target (or vice versa) will throw.

Sources: [gui/src/context/SessionContext.ts:1-69]()

### DockContext

`DockContext` (`gui/src/context/DockContext.ts`) exposes panel management actions to any component in the workspace tree. The context value is built by `useDockActions(dockApi)` in `WorkspaceContent` and includes:

| Action | Signature | Effect |
|--------|-----------|--------|
| `openSingletonPanel` | `(id, component, params?)` | Opens a panel or focuses it if already open |
| `openFilePanel` | `(path, component, params?)` | Opens a file-keyed panel (one per unique path) |
| `resetLayout` | `()` | Removes localStorage layout key, closes all panels, recreates default layout |
| `api` | `DockviewApi \| null` | Direct access to the dockview API |

Sources: [gui/src/components/layout/Workspace.tsx:113-154]()

---

## Tab Component Registry

All panel components are registered in the `components` object inside `WorkspaceContent` and passed to `DockviewReact`. The string key matches the `component` field used in `dockApi.addPanel(...)` calls.

**Diagram: Tab Registry by Feature Category**

```mermaid
graph TD
    registry["components map\nWorkspace.tsx:156-199"] --> generalGroup["General"]
    registry --> fileGroup["Files and Data"]
    registry --> binaryGroup["Binary Analysis"]
    registry --> classGroup["Class Inspection"]
    registry --> networkGroup["Network and IPC"]
    registry --> runtimeGroup["Runtime Monitoring"]
    registry --> previewGroup["File Preview and Editors"]
    registry --> memoryGroup["Memory"]

    generalGroup --> home["home → HomeTab"]

    fileGroup --> finder["finder → FinderTab"]
    fileGroup --> keychain["keychain → FruityKeychainTab"]
    fileGroup --> binaryCookie["binaryCookie → FruityBinaryCookieTab"]
    fileGroup --> userdefaults["userdefaults → FruityUserDefaultsTab"]
    fileGroup --> sqliteEditor["sqliteEditor → SQLiteEditorTab"]
    fileGroup --> keystore["keystore → DroidKeystoreTab"]
    fileGroup --> droidProviders["droidProviders → DroidProvidersTab"]

    binaryGroup --> moduleImports["moduleImports → ModuleImportsTab"]
    binaryGroup --> moduleSections["moduleSections → ModuleSectionsTab"]
    binaryGroup --> moduleClasses["moduleClasses → ModuleClassesTab"]
    binaryGroup --> moduleSymbols["moduleSymbols → ModuleSymbolsTab"]
    binaryGroup --> moduleExported["moduleExported → ModuleExportedTab"]
    binaryGroup --> disassembly["disassembly → FruityDisassemblyTab"]

    classGroup --> classDetail["classDetail → FruityClassDetailTab"]
    classGroup --> classDump["classDump → FruityClassDumpTab"]
    classGroup --> javaClassDetail["javaClassDetail → DroidClassDetailTab"]

    networkGroup --> nsurl["nsurl → FruityNSURLTab"]
    networkGroup --> droidHttp["droidHttp → DroidHttpTab"]
    networkGroup --> xpc["xpc → FruityXPCTab"]
    networkGroup --> jni["jni → JNITab"]
    networkGroup --> flutterChannels["flutterChannels → FlutterMethodChannelsTab"]

    runtimeGroup --> privacy["privacy → PrivacyTab"]
    runtimeGroup --> xcprivacy["xcprivacy → XCPrivacyTab"]
    runtimeGroup --> reactNative["reactNative → ReactNativeTab"]
    runtimeGroup --> uiDump["uiDump → FruityUIDumpTab"]
    runtimeGroup --> webview["webview → FruityWebViewTab"]
    runtimeGroup --> jsc["jsc → FruityJSCTab"]

    previewGroup --> hexPreview["hexPreview → HexPreviewTab"]
    previewGroup --> textEditor["textEditor → TextEditorTab"]
    previewGroup --> imagePreview["imagePreview → ImagePreviewTab"]
    previewGroup --> fontPreview["fontPreview → FontPreviewTab"]
    previewGroup --> plistPreview["plistPreview → FruityPlistPreviewTab"]

    memoryGroup --> memory["memory → MemoryPreviewTab"]
    memoryGroup --> memoryScan["memoryScan → MemoryScanTab"]
```

Sources: [gui/src/components/layout/Workspace.tsx:156-203]()

**Platform availability per tab:**

| Component Key | Component File | Platform |
|--------------|----------------|---------|
| `home` | `HomeTab` | Both |
| `finder` | `FinderTab` | Both |
| `handles` | `FruityHandlesTab` | iOS |
| `infoPlist` | `FruityInfoPlistTab` | iOS |
| `infoPlistInsights` | `FruityInfoPlistInsightsTab` | iOS |
| `entitlements` | `FruityEntitlementsTab` | iOS |
| `moduleImports` / `moduleDetail` | `ModuleImportsTab` | Both |
| `moduleSections` | `ModuleSectionsTab` | Both |
| `moduleClasses` | `ModuleClassesTab` | Both |
| `moduleSymbols` | `ModuleSymbolsTab` | Both |
| `moduleExported` | `ModuleExportedTab` | Both |
| `classDetail` | `FruityClassDetailTab` | iOS |
| `classDump` | `FruityClassDumpTab` | iOS |
| `javaClassDetail` | `DroidClassDetailTab` | Android |
| `imagePreview` | `ImagePreviewTab` | Both |
| `hexPreview` | `HexPreviewTab` | Both |
| `textEditor` | `TextEditorTab` | Both |
| `plistPreview` | `FruityPlistPreviewTab` | iOS |
| `sqliteEditor` | `SQLiteEditorTab` | Both |
| `fontPreview` | `FontPreviewTab` | Both |
| `binaryCookie` | `FruityBinaryCookieTab` | iOS |
| `keychain` | `FruityKeychainTab` | iOS |
| `uiDump` | `FruityUIDumpTab` | iOS |
| `memory` | `MemoryPreviewTab` | Both |
| `memoryScan` | `MemoryScanTab` | Both |
| `webview` | `FruityWebViewTab` | iOS |
| `jsc` | `FruityJSCTab` | iOS |
| `userdefaults` | `FruityUserDefaultsTab` | iOS |
| `disassembly` | `FruityDisassemblyTab` | Both |
| `nsurl` | `FruityNSURLTab` | iOS |
| `flutterChannels` | `FlutterMethodChannelsTab` | Both |
| `jni` | `JNITab` | Android |
| `droidHandles` | `DroidHandlesTab` | Android |
| `keystore` | `DroidKeystoreTab` | Android |
| `droidManifest` | `DroidManifestTab` | Android |
| `droidProviders` | `DroidProvidersTab` | Android |
| `xpc` | `FruityXPCTab` | iOS |
| `reactNative` | `ReactNativeTab` | Both |
| `privacy` | `PrivacyTab` | Android |
| `xcprivacy` | `XCPrivacyTab` | iOS |
| `droidHttp` | `DroidHttpTab` | Android |

Sources: [gui/src/components/layout/Workspace.tsx:156-203]()

---

## Internationalization

The GUI ships two locales:

| Locale | File | Language |
|--------|------|---------|
| `en` | `gui/src/locales/en/translation.json` | English |
| `cn` | `gui/src/locales/cn/translation.json` | Simplified Chinese |

Both files contain the same ~530 keys covering all UI strings: panel titles, error messages, field labels, confirmation dialogs, and feature descriptions. The `t()` function from `i18next` is used throughout components for all user-visible text. The `i` in the language selector in the translation files uses emoji flags: `🇬🇧 English` and `🇨🇳 简体中文`.

Example keys covering the core workspace elements include `"home"`, `"reset_layout"`, `"command_palette"`, `"session_menu"`, `"kill_process"`, `"detach"`, and `"reload"`. Hook-specific keys (e.g., `"hook_sqlite"`, `"hook_pasteboard"`, `"hook_biometric"`) and Android manifest analysis keys (e.g., `"manifest_debuggable_on_title"`, `"manifest_cleartext_title"`) are also present in both locales.

Sources: [gui/src/locales/en/translation.json:1-530](), [gui/src/locales/cn/translation.json:1-522]()

---


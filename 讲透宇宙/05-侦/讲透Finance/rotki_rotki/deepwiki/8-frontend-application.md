<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · page 8 Frontend Application · fetched 2026-11-12 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/conf.py](docs/conf.py)
- [frontend/app/auto-imports.d.ts](frontend/app/auto-imports.d.ts)
- [frontend/app/package.json](frontend/app/package.json)
- [frontend/app/src/App.vue](frontend/app/src/App.vue)
- [frontend/app/src/i18n.ts](frontend/app/src/i18n.ts)
- [frontend/app/src/main.css](frontend/app/src/main.css)
- [frontend/app/vite.config.ts](frontend/app/vite.config.ts)
- [frontend/common/package.json](frontend/common/package.json)
- [frontend/dev-proxy/package.json](frontend/dev-proxy/package.json)
- [frontend/package.json](frontend/package.json)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [frontend/pnpm-workspace.yaml](frontend/pnpm-workspace.yaml)
- [package.py](package.py)
- [pyproject.toml](pyproject.toml)
- [rotkehlchen.spec](rotkehlchen.spec)
- [rotkehlchen/chain/ethereum/modules/aave/common.py](rotkehlchen/chain/ethereum/modules/aave/common.py)
- [rotkehlchen/tests/conftest.py](rotkehlchen/tests/conftest.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides a high-level overview of the Rotki frontend application structure, its technology stack, and key development/operational aspects. The frontend is a Vue 3 single-page application designed to run in both an Electron desktop environment and in standard web browsers. It manages the user interface and communicates with the Python backend via REST API and WebSocket protocols.

Deep technical details about frontend components, localization, build configuration, and state management are covered in dedicated child pages:
- Component organization & UI library: [Component Architecture and UI Library](#8.1)
- Localization & translation implementation: [Localization System](#8.2)  
- Build tooling & dependencies: [Build System and Dependencies](#8.3)
- State & routing management: [State Management and Routing](#8.4)
- Wallet & transaction UI: [Wallet and Transaction UI](#8.5)

---

## Application Architecture

The frontend employs a modern Vue 3 framework enhanced with TypeScript, featuring a Composition API-centric architecture. It supports two deployment modes:
- **Electron Desktop Application:** An Electron-based desktop app bundling the Vue SPA and native integration such as window management, auto-updates, and local storage.
- **Web Application:** Runs the Vue SPA directly inside web browsers communicating with a backend server.

The Electron app splits into two main processes:

```mermaid
graph TB
  subgraph ElectronApp["Electron Application (electron v37.3.1)"]
    MainProcess["Main Process<br/>frontend/app/electron/main.ts<br/>Node.js runtime"]
    RendererProcess["Renderer Process<br/>Vue 3 SPA<br/>Chromium renderer"]
    MainProcess -->|IPC| RendererProcess
  end

  subgraph VueApp["Vue 3 SPA"]
    AppVue["App.vue<br/>Frontend root component"]
    Router["Vue Router<br/>File-based routing"]
    Store["Pinia Stores<br/>State management modules"]
    AppVue --> Router
    AppVue --> Store
  end

  subgraph BackendComm["Backend Communication"]
    RestClient["REST API client<br/>Using $fetch via ofetch"]
    WebSocketClient["WebSocket client<br/>via ws package"]
    RestClient -->|HTTP REST| BackendAPI["Flask REST API (localhost:4242)"]
    WebSocketClient -->|WebSocket| BackendAPI
  end

  RendererProcess --> VueApp
  Store --> RestClient
  Store --> WebSocketClient

  subgraph ElectronFeatures["Electron Native Features"]
    AutoUpdate["electron-updater<br/>Auto-update support"]
    WindowState["electron-window-state<br/>Window position persistence"]
    LocalPrefs["electron-store<br/>Local settings storage"]
    MainProcess --> AutoUpdate
    MainProcess --> WindowState
    MainProcess --> LocalPrefs
  end
```

The Electron **main process** manages the lifecycle, windows, IPC, and native integrations, while the **renderer process** runs the Vue SPA inside Chromium. In web mode, Electron is bypassed and the Vue SPA runs directly in the browser, communicating to the backend REST API over the network.

Sources: [frontend/app/package.json:1-133](), [frontend/app/vite.config.ts:1-207]()

---

## Technology Stack

The frontend uses a modern, modular stack centered on Vue 3 and TypeScript:

```mermaid
graph LR
  subgraph BuildSystem["Build System & Plugins"]
    Vite["Vite 8.2.0<br/>frontend/app/vite.config.ts"]
    VuePlugin["@vitejs/plugin-vue"]
    AutoImport["unplugin-auto-import<br/>Auto-import APIs"]
    Components["unplugin-vue-components<br/>Component auto-import"]
    VueRouterPlugin["unplugin-vue-router<br/>File-based routing"]
    VueI18nPlugin["@intlify/unplugin-vue-i18n<br/>i18n support compilation"]
    Checker["vite-plugin-checker<br/>Typechecking in dev server"]
    VueDevTools["vite-plugin-vue-devtools"]
    Vite --> VuePlugin
    Vite --> AutoImport
    Vite --> Components
    Vite --> VueRouterPlugin
    Vite --> VueI18nPlugin
  end

  subgraph Runtime["Runtime Libraries"]
    Vue3["Vue 3.5<br/>Composition API"]
    Pinia["Pinia 4.0<br/>State management"]
    VueRouter["vue-router 5.2<br/>Routing"]
    VueI18n["vue-i18n 11.4<br/>Localization"]
    VueUse["@vueuse/core 14.4<br/>Utility composition functions"]
    Vue3 --> Pinia
    Vue3 --> VueRouter
    Vue3 --> VueI18n
    Vue3 --> VueUse
  end

  subgraph UI["User Interface & Components"]
    RuiLibrary["@rotki/ui-library 2.24<br/>Custom component library"]
    Echarts["echarts 6.1<br/>Charts"]
    VueEcharts["vue-echarts 8.0<br/>Vue wrapper"]
    JsonEditor["vanilla-jsoneditor 3.13<br/>JSON editor"]
    RuiLibrary --> Vue3
    Echarts --> VueEcharts
    VueEcharts --> Vue3
  end

  subgraph Data["Data and Validation"]
    Ofetch["ofetch 1.5<br/>HTTP client"]
    Bignumber["bignumber.js 11.1<br/>Arbitrary precision math"]
    Zod["zod 4.4<br/>Schema validation"]
    Dayjs["dayjs 1.11<br/>Date manipulation"]
    Dexie["dexie 4.4<br/>IndexedDB wrapper"]
    Ofetch --> Vue3
    Bignumber --> Vue3
    Zod --> Vue3
  end

  subgraph Blockchain["Blockchain Support"]
    WalletConnect["@walletconnect/core 2.23<br/>WalletConnect V2"]
    ReownAppkit["@reown/appkit 1.8<br/>WalletConnect UX"]
    Ethers["ethers 6.15<br/>Ethereum integration"]
    ReownAppkit --> WalletConnect
    ReownAppkit --> Ethers
  end

  BuildSystem --> Runtime
  Runtime --> UI
  Runtime --> Data
  Runtime --> Blockchain
```

Sources: [frontend/app/package.json:50-85](), [frontend/pnpm-lock.yaml:1-280](), [frontend/app/vite.config.ts:1-130]()

Vite serves as the fast development and build tool, enhanced with plugins for Vue, i18n, auto-import, and routing. The stack ensures type safety, modularity, and efficient developer workflows.

---

## Project Structure

Rotki frontend uses a pnpm monorepo setup with separation into packages:

```mermaid
graph TB
  subgraph WorkspaceRoot["frontend/ (root workspace)"]
    RootPkg["package.json<br/>Workspace scripts"]
  end

  subgraph AppPkg["app/ (main application)"]
    AppPkgJson["package.json<br/>App metadata"]
    SrcDir["src/ (app source code)"]
    PublicDir["public/ (static assets)"]
    IndexFile["index.html (SPA entry)"]
    ViteCfg["vite.config.ts (build config)"]
    TsCfg["tsconfig.app.json (TypeScript config)"]
    AppPkgJson --> SrcDir
    AppPkgJson --> PublicDir
    IndexFile --> SrcDir
    ViteCfg --> SrcDir
  end

  subgraph CommonPkg["common/ (shared utilities)"]
    CommonPkgJson["package.json<br/>Shared code"]
    CommonSrc["src/ (source)"]
    CommonLib["lib/ (built output)"]
    TsupConfig["tsup.config.ts (library bundler)"]
    CommonPkgJson --> CommonSrc
    TsupConfig --> CommonLib
  end

  subgraph DevProxyPkg["dev-proxy/ (development)"]
    DevProxyPkgJson["package.json<br/>Proxy server"]
    DevProxySrc["src/index.ts (Express proxy)"]
    DevProxyPkgJson --> DevProxySrc
  end

  WorkspaceRoot --> AppPkg
  WorkspaceRoot --> CommonPkg
  WorkspaceRoot --> DevProxyPkg
  AppPkg -.->|dep on| CommonPkg
```

Sources: [frontend/package.json:1-79](), [frontend/app/package.json:1-133](), [frontend/common/package.json:1-36](), [frontend/dev-proxy/package.json:1-26]()

**Key directories inside `app/src/` include:**

| Directory         | Purpose                                | Examples                            |
|-------------------|--------------------------------------|-----------------------------------|
| `components/`     | Vue UI components grouped by feature | AccountBalances.vue, HistoryTable.vue |
| `composables/`    | Reusable Composition API functions   | useNotifications.ts, useAssets.ts |
| `store/`          | Pinia stores managing state          | balances/, history/, settings/    |
| `types/`          | TypeScript type definitions           | api.d.ts, models.ts                |
| `locales/`        | i18n translation JSON files           | en.json, es.json, fr.json          |
| `plugins/`        | Vue plugin configuration              | rui/index.ts (UI library setup)   |
| `router/`         | Router definitions                    | routes.ts                        |
| `assets/`         | Static assets & global CSS            | images/, fonts/, main.css          |

---

## Development Environment

The frontend development environment uses Vite's powerful dev server, supporting hot module replacement (HMR), Vue DevTools integration, and in-place type checking.

```mermaid
graph LR
  subgraph DevEnv["Development Environment"]
    Browser["Browser<br/>localhost:8080"]
    ViteServer["Vite Dev Server<br/>Fast refresh + HMR"]
    VueApp["Vue SPA<br/>Live UI"]
    Browser -->|HTTP| ViteServer
    ViteServer -->|Serves| VueApp
    ViteServer <-->|WebSocket(HMR)| Browser

    DevProxy["Dev Proxy<br/>Express server (port 3000)"]
    BackendAPI["Backend API<br/>localhost:4242"]
    VueApp -->|API requests| DevProxy
    DevProxy --> BackendAPI

    DevTools["Vue DevTools Plugin"]
    TypeChecker["vite-plugin-checker<br/>vue-tsc on background"]
    HMRSys["Hot Module Replacement"]
    ViteServer --> DevTools
    ViteServer --> TypeChecker
    ViteServer --> HMRSys
  end

  subgraph AutoImport["Import Automation"]
    VueAPIs["Vue Composition APIs"]
    VueUseAPIs["@vueuse/core functions"]
    PiniaAPIs["Pinia store APIs"]
    RouterAPIs["vue-router composables"]
    I18nAPIs["vue-i18n composables"]
    RuiAPIs["@rotki/ui-library hooks"]
    AutoImportGen["auto-imports.d.ts<br/>Generated TS types"]
    VueAPIs --> AutoImportGen
    VueUseAPIs --> AutoImportGen
    PiniaAPIs --> AutoImportGen
    RouterAPIs --> AutoImportGen
    I18nAPIs --> AutoImportGen
    RuiAPIs --> AutoImportGen

    ComponentsAuto["Component auto-import<br/>Rui* prefixed components"]
    CompTypes["components.d.ts"]
    ComponentsAuto --> CompTypes
  end
```

Sources: [frontend/app/vite.config.ts:16-156](), [frontend/app/package.json:11-50](), [frontend/app/auto-imports.d.ts:1-393](), [frontend/dev-proxy/package.json:1-26]()

The development server proxy (`dev-proxy/`) helps route API requests to a running backend instance, enabling seamless local development. Auto-import plugins remove much of the boilerplate imports for composables, stores, components, and localization functions.

Common development commands include `dev` (Electron mode), `dev:web` (web mode), and `serve` (pure dev server).

---

## Build and Packaging

The production build process uses Vite's Rollup bundler with custom code-splitting and optimization strategies:

```mermaid
graph TB
  subgraph BuildInputs["Inputs"]
    SrcFiles["src/**/*.{vue,ts}"]
    IndexHtml["index.html"]
    PublicAssets["public/**/*"]
    LocaleFiles["locales/**/*.json"]
  end

  subgraph ViteBuild["Build Process"]
    VueCompiler["Vue compiler: SFC → JS"]
    TSCompiler["TypeScript compilation"]
    I18nCompiler["i18n JSON → runtime messages"]
    Minifier["Minification & tree shaking"]
    SrcFiles --> VueCompiler
    SrcFiles --> TSCompiler
    LocaleFiles --> I18nCompiler
    VueCompiler --> Minifier
    TSCompiler --> Minifier
  end

  subgraph CodeSplitting["Chunking Strategy"]
    VueVendor["vue-vendor.js: Vue, Router, Pinia, i18n"]
    CommonBundle["common.js: @rotki/common, bignumber.js"]
    UiVendor["ui-vendor.js: @rotki/ui-library"]
    ChartBundle["charts.js: echarts, vue-echarts"]
    EditorBundle["editor.js: vanilla-jsoneditor"]
    UtilsBundle["utils.js: vueuse, dayjs, zod"]
    WalletConnectBundle["walletconnect.js: @reown/appkit, ethers.js"]
    AppChunks["app-*.js: Lazy-loaded routes"]
    Minifier --> VueVendor
    Minifier --> CommonBundle
    Minifier --> UiVendor
    Minifier --> ChartBundle
    Minifier --> EditorBundle
    Minifier --> UtilsBundle
    Minifier --> WalletConnectBundle
    Minifier --> AppChunks
  end

  subgraph BuildOutput["Output (dist/)"]
    DistIndex["index.html"]
    DistAssets["assets/*.js (hashed filenames)"]
    DistPublic["public static files"]
    VueVendor --> DistAssets
    CommonBundle --> DistAssets
    UiVendor --> DistAssets
    ChartBundle --> DistAssets
    EditorBundle --> DistAssets
    UtilsBundle --> DistAssets
    WalletConnectBundle --> DistAssets
    AppChunks --> DistAssets
    IndexHtml --> DistIndex
    PublicAssets --> DistPublic
  end

  subgraph ElectronPackaging["Electron Build Packages"]
    ElectronBuilder["electron-builder 26.15.3"]
    MacOS["macOS: DMG and .app.zip bundles, signed"]
    Windows["Windows: NSIS installer, code signed"]
    Linux["Linux: AppImage portable"]
    DistAssets --> ElectronBuilder
    ElectronBuilder --> MacOS
    ElectronBuilder --> Windows
    ElectronBuilder --> Linux
  end
```

Sources: [frontend/app/vite.config.ts:157-206](), [frontend/app/package.json:17-19]()

The build separates major dependencies into dedicated bundles to optimize caching and minimize reload times. `electron-builder` produces platform-specific installers for macOS, Windows, and Linux with code signing and notarization handled automatically.

---

## Core Features

### UI Library Integration

The frontend uses the custom `@rotki/ui-library` package providing a rich set of Vue components designed for the app's theme and UX needs:

```mermaid
graph TB
  subgraph UILibraryPlugin["@rotki/ui-library plugin"]
    CreateRui["createRui() initializer<br/>frontend/app/src/plugins/rui/index.ts"]
    ThemeMode["Theme Mode<br/>Light/Dark themes"]
    IconRegistry["200+ Lucide icons registry"]
    ThemeConfig["Theme configuration<br/>CSS variables & breakpoints"]
  end

  subgraph ComponentLibrary["@rotki/ui-library components"]
    FormComponents["Form controls<br/>RuiTextField, RuiButton, RuiCheckbox"]
    LayoutComponents["Layout components<br/>RuiCard, RuiDialog, RuiMenu"]
    DataComponents["Data components<br/>RuiDataTable, RuiPagination"]
    FeedbackComponents["Feedback components<br/>RuiAlert, RuiProgress, RuiTooltip"]
  end

  subgraph ThemeSystem["Theme & Responsive System"]
    ContextColors["Semantic colors API"]
    UseRotkiTheme["Composition API: useRotkiTheme()"]
    UseBreakpoint["Composition API: useBreakpoint()"]
  end

  CreateRui --> ThemeMode
  CreateRui --> IconRegistry
  CreateRui --> ThemeConfig
  ThemeConfig --> UseBreakpoint
  FormComponents --> ThemeConfig
  LayoutComponents --> ThemeConfig
  UseRotkiTheme --> ThemeConfig
```

The plugin automatically registers 200+ icons, integrates a light/dark theme with CSS variable tokens, and exposes responsive feature composables. Components follow a consistent design for usability and accessibility.

Sources: [frontend/app/src/plugins/rui/index.ts:1-23](), [frontend/app/vite.config.ts:131-143]()

### Internationalization Support

The application supports multiple languages using `vue-i18n`. Translation JSON files live in the `src/locales/` directory and are compiled at build time by the `@intlify/unplugin-vue-i18n` plugin.

| Language | File        | Description                         |
|----------|-------------|-----------------------------------|
| English  | `en.json`   | Primary, full translation (~15000+ keys) |
| Spanish  | `es.json`   | Partial translation                |
| French   | `fr.json`   | Partial translation                |
| Chinese  | `cn.json`   | Partial translation                |
| Greek    | `gr.json`   | Partial translation                |

Keys use hierarchical dot notation with support for variable interpolation and pluralization.

Sources: [frontend/app/src/locales/en.json:1-3000](), [frontend/app/src/locales/es.json](), [frontend/app/src/locales/fr.json](), [frontend/app/src/locales/cn.json](), [frontend/app/src/locales/gr.json]()

### WebSocket Communication

For real-time updates on backend task progress and background events, the frontend connects to the backend over WebSocket using the `ws` package.

It listens for:
- Asset balance update notifications
- Long-running task progress (accounting, syncing)
- Transaction event status changes

Messages are processed in the Pinia stores to update reactive UI state promptly.

Sources: [frontend/app/package.json:79]()

### WalletConnect Integration

WalletConnect v2 support is integrated using the `@reown/appkit` suite for wallet connection UI, backed by `@walletconnect/core` protocol, and bridged to Ethereum transaction handling via `ethers.js`.

```mermaid
graph LR
  subgraph WalletConnect["WalletConnect Integration"]
    ReownAppkit["@reown/appkit 1.8<br/>WalletConnect UI components"]
    ReownAdapter["@reown/appkit-adapter-ethers<br/>Ethers.js adapter"]
    WalletConnectCore["@walletconnect/core 2.23<br/>Protocol implementation"]
    EthereumLayer["Ethereum SDK<br/>ethers 6.15"]
    ReownAppkit --> ReownAdapter
    ReownAdapter --> WalletConnectCore
    ReownAdapter --> EthereumLayer
  end

  subgraph Application["Rotki Integration"]
    VueComponents["WalletConnect Vue components"]
    Composables["useWallet() composables"]
    Stores["Pinia wallet state stores"]
    VueComponents --> Composables
    Composables --> Stores
    Stores --> ReownAppkit
  end
```

This allows users to connect to hardware, injected (browser extension), or mobile wallets to sign transactions, send funds, and bridge assets.

Sources: [frontend/app/package.json:59-60, 78-80]()

---

## Testing Infrastructure

The frontend uses Vitest for unit tests, Cypress for end-to-end tests, and integrates type-checking and linting in the CI flow:

- **Unit Tests:** Vitest (with Vue Test Utils), coverage via `@vitest/coverage-v8`, using mock API servers like MSW
- **E2E Tests:** Cypress with code coverage instrumentation, run by CI and locally
- **Type Checking:** `vue-tsc` driven by `tsconfig.app.json`, verified in CI with `vite-plugin-checker`
- **Linting:** ESLint and stylelint configurations are enforced and fixable via scripts

Common test commands: `pnpm test:unit`, `pnpm test:e2e`, `pnpm typecheck`

Sources: [frontend/app/package.json:31-46](), [frontend/app/vite.config.ts:11-12]()

---

# See Also

- [Component Architecture and UI Library](#8.1)
- [Localization System](#8.2)
- [Build System and Dependencies](#8.3)
- [State Management and Routing](#8.4)
- [Wallet and Transaction UI](#8.5)

---

# Summary Diagrams

## Frontend System Overview Bridging Natural Language to Code Entities

```mermaid
graph LR
  User["User Interface"] -->|Interacts via| VueApp["Vue 3 App<br/>frontend/app/src/App.vue"]
  VueApp --> Router["Vue Router<br/>unplugin-vue-router"]
  VueApp --> Store["Pinia Stores<br/>frontend/app/src/store/"]
  Store --> RestClient["REST API Client ($fetch)"]
  Store --> WebSocket["WebSocket Client (ws)"]
  VueApp --> RuiComponents["@rotki/ui-library Components"]
  VueApp --> WalletConnectUI["WalletConnect UI (@reown/appkit)"]

  ElectronMain["Electron main process<br/>frontend/app/electron/main.ts"]
  ElectronMain -. Controls .-> Renderer["Vue Renderer process"]
  ElectronMain --> AutoUpdater["electron-updater"]
  ElectronMain --> WindowState["electron-window-state"]
  ElectronMain --> ElectronStore["electron-store"]

  Renderer -->|Runs| VueApp
```

Sources: [frontend/app/src/App.vue:1-14](), [frontend/app/package.json:1-133](), [frontend/app/vite.config.ts:1-207]()

## Frontend Package and Source Structure from Natural Language to Code Entities

```mermaid
graph TB
  WorkspaceRoot["frontend/ workspace root"]
  AppPkg["app/ Rotki Frontend Application"]
  CommonPkg["@rotki/common Shared utilities"]
  DevProxyPkg["dev-proxy/ Development proxy server"]

  WorkspaceRoot --> AppPkg
  WorkspaceRoot --> CommonPkg
  WorkspaceRoot --> DevProxyPkg

  AppPkg --> SrcDir["src/ source code"]
  SrcDir --> ComponentsDir["components/ Vue components"]
  SrcDir --> ComposablesDir["composables/ Composition functions"]
  SrcDir --> StoreDir["store/ Pinia stores"]
  SrcDir --> TypesDir["types/ TypeScript types"]
  SrcDir --> LocalesDir["locales/ i18n JSON files"]
  SrcDir --> PluginsDir["plugins/ Vue plugins"]
  SrcDir --> RouterDir["router/ Routes definition"]
  SrcDir --> AssetsDir["assets/ Static assets"]

  AppPkg -->["Config files"] ViteConfig["vite.config.ts"]
  AppPkg --> PackageJson["package.json Configuration & scripts"]
  CommonPkg --> CommonSrc["src/ common source"]
  CommonPkg --> TsupConfig["tsup.config.ts Library builder"]
  DevProxyPkg --> ProxySrc["src/index.ts Express proxy"]
  DevProxyPkg --> ProxyPkgJson["package.json proxy description"]
```

Sources: [frontend/package.json:1-79](), [frontend/app/package.json:1-133](), [frontend/common/package.json:1-36](), [frontend/dev-proxy/package.json:1-26]()

---

This page offers the high-level landscape of the Rotki frontend application, its architecture, tech stack, and project organization—setting the stage to explore detailed child pages on specific subsystems.

---


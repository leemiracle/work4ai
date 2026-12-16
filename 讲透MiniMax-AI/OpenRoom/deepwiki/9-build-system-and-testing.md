<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 9 Build System and Testing · fetched 2026-12-14 -->

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)
- [e2e/app.spec.ts](e2e/app.spec.ts)

</details>



## Purpose and Scope

This document describes the build system, testing frameworks, and development toolchain for OpenRoom. The build system is based on Vite with custom server-side plugins that provide API endpoints for persistence and proxying. Testing uses Vitest for unit tests and Playwright for end-to-end tests.

For information about the development automation workflows (Claude code review and `/vibe` command), see [Development Automation](#8). For details about the backend API layer architecture, see [Backend API Layer](#2.2).

---

## Build System Overview

OpenRoom uses **Vite** as its build tool and development server. The Vite configuration includes five custom plugins that implement server-side API endpoints, enabling the frontend to persist data to the filesystem and proxy LLM requests without CORS restrictions.

**Key Technologies:**
- **Vite 5.x** - Build tool and dev server
- **React 18** with **SWC** - Fast React compilation
- **TypeScript** - Type-safe development
- **Rollup** - Production bundling
- **PostCSS** with Autoprefixer - CSS processing

### Build Pipeline

```mermaid
graph TB
    subgraph "Source Code"
        TSX["TypeScript/React Files<br/>src/**/*.tsx"]
        CSS["CSS Files<br/>src/**/*.css"]
        Assets["Static Assets<br/>public/**/*"]
        EnvVars["Environment Variables<br/>.env files"]
    end
    
    subgraph "Vite Dev Server (Port 3000)"
        ViteCore["Vite Core"]
        ReactPlugin["@vitejs/plugin-react-swc<br/>Fast React transforms"]
        CustomPlugins["Custom Server Plugins"]
        HMR["Hot Module Replacement"]
    end
    
    subgraph "Custom Plugins - API Endpoints"
        LLMConfig["llmConfigPlugin<br/>/api/llm-config"]
        SessionData["sessionDataPlugin<br/>/api/session-data<br/>/api/session-reset"]
        LogServer["logServerPlugin<br/>/api/log"]
        LLMProxy["llmProxyPlugin<br/>/api/llm-proxy"]
        Characters["jsonFilePlugin('characters')<br/>/api/characters"]
        Mods["jsonFilePlugin('mods')<br/>/api/mods"]
    end
    
    subgraph "Production Build"
        Rollup["Rollup Bundler"]
        Minify["Minification<br/>Terser"]
        SourceMaps["Source Maps<br/>Sentry Upload"]
        AssetOrg["Asset Organization<br/>styles/ images/ fonts/"]
        DistDir["dist/ Directory"]
    end
    
    TSX --> ViteCore
    CSS --> ViteCore
    Assets --> ViteCore
    EnvVars --> ViteCore
    
    ViteCore --> ReactPlugin
    ViteCore --> CustomPlugins
    ViteCore --> HMR
    
    CustomPlugins --> LLMConfig
    CustomPlugins --> SessionData
    CustomPlugins --> LogServer
    CustomPlugins --> LLMProxy
    CustomPlugins --> Characters
    CustomPlugins --> Mods
    
    ViteCore --> Rollup
    Rollup --> Minify
    Rollup --> SourceMaps
    Rollup --> AssetOrg
    AssetOrg --> DistDir
```

**Sources:** [apps/webuiapps/vite.config.ts:1-490]()

---

## Vite Configuration Structure

The Vite configuration is defined in [apps/webuiapps/vite.config.ts]() and exports a function that receives a `ConfigEnv` parameter with the current build mode.

### Core Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| `base` | `/` (dev), `/{bizProjectName}/` (test/prod) | Base public path for assets |
| `server.port` | `3000` | Development server port |
| `server.host` | `true` | Listen on all network interfaces |
| `build.outDir` | `dist` | Output directory for production build |
| `build.sourcemap` | `true` (production only) | Generate source maps for Sentry |

### Path Aliases

```typescript
resolve: {
  alias: {
    '@': resolve(__dirname, './src'),
    '@gui/vibe-container': resolve(__dirname, './src/lib/vibeContainerMock.ts'),
  }
}
```

The `@` alias maps to the `src/` directory for clean imports. The `@gui/vibe-container` alias provides a mock implementation for development.

**Sources:** [apps/webuiapps/vite.config.ts:438-461]()

---

## Custom Vite Plugins

OpenRoom implements five custom Vite plugins that act as lightweight API servers. Each plugin uses Vite's `configureServer` hook to register middleware handlers that intercept HTTP requests to specific routes.

### Plugin Architecture

```mermaid
graph TB
    subgraph "Frontend Requests"
        FetchCall["fetch('/api/llm-config')"]
        SessionFetch["fetch('/api/session-data?path=...')"]
        LogPost["fetch('/api/log', POST)"]
        ProxyPost["fetch('/api/llm-proxy', headers)"]
    end
    
    subgraph "Vite Server Middleware"
        ConfigMiddleware["server.middlewares.use<br/>('/api/llm-config', handler)"]
        SessionMiddleware["server.middlewares.use<br/>('/api/session-data', handler)"]
        LogMiddleware["server.middlewares.use<br/>('/api/log', handler)"]
        ProxyMiddleware["server.middlewares.use<br/>('/api/llm-proxy', handler)"]
    end
    
    subgraph "File System Operations"
        ConfigFile["~/.openroom/config.json<br/>fs.readFileSync/writeFileSync"]
        SessionsDir["~/.openroom/sessions/{charId}/{modId}/<br/>fs.readFileSync/writeFileSync/unlinkSync"]
        LogFile["logs/debug-*.log<br/>fs.appendFileSync"]
    end
    
    subgraph "External Proxy"
        UpstreamAPI["External LLM APIs<br/>fetch(targetUrl, headers)"]
    end
    
    FetchCall --> ConfigMiddleware
    SessionFetch --> SessionMiddleware
    LogPost --> LogMiddleware
    ProxyPost --> ProxyMiddleware
    
    ConfigMiddleware --> ConfigFile
    SessionMiddleware --> SessionsDir
    LogMiddleware --> LogFile
    ProxyMiddleware --> UpstreamAPI
```

**Sources:** [apps/webuiapps/vite.config.ts:19-369]()

### llmConfigPlugin

Handles GET and POST requests to `/api/llm-config` for reading and writing LLM configuration to `~/.openroom/config.json`.

**Operations:**
- **GET**: Returns config JSON or `{}` if file doesn't exist
- **POST**: Validates JSON and writes to file

**Implementation:** [apps/webuiapps/vite.config.ts:20-69]()

### sessionDataPlugin

Manages session-scoped file operations under `~/.openroom/sessions/`. Supports GET, POST, and DELETE methods with path-based file access.

**Operations:**
- **GET**: Read file contents (text or binary based on extension)
- **GET with `?action=list`**: List directory contents
- **POST**: Write file (binary or text based on Content-Type)
- **DELETE**: Remove file

The plugin also provides `/api/session-reset` endpoint for recursive deletion of entire session directories.

**Path Sanitization:** [apps/webuiapps/vite.config.ts:94]()
```typescript
const safePath = relPath.replace(/[^a-zA-Z0-9_\-./]/g, '_').replace(/\.\./g, '');
```

**Implementation:** [apps/webuiapps/vite.config.ts:76-234]()

### logServerPlugin

Writes browser-side logs to a dated log file in `logs/debug-*.log`. The log file name is generated using `generateLogFileName()` from [src/lib/logPlugin]().

**Implementation:** [apps/webuiapps/vite.config.ts:237-252]()

### llmProxyPlugin

Proxies LLM API requests from the frontend to external LLM providers, solving CORS restrictions and keeping API keys secure on the server side.

**Header Processing:**
- Reads target URL from `X-LLM-Target-URL` header
- Forwards all headers except `host`, `connection`, `content-length`, `x-llm-target-url`
- Transforms headers prefixed with `x-custom-` by removing the prefix

**Streaming Support:** The plugin supports streaming responses by piping the upstream `ReadableStream` directly to the response.

**Implementation:** [apps/webuiapps/vite.config.ts:255-319]()

### jsonFilePlugin Factory

A generic plugin factory for JSON file persistence. Used to create the `characters` and `mods` plugins.

**Usage:**
```typescript
jsonFilePlugin('characters', '/api/characters', CHARACTERS_FILE),
jsonFilePlugin('mods', '/api/mods', MODS_FILE),
```

**Implementation:** [apps/webuiapps/vite.config.ts:322-369]()

---

## Build Configuration

### Asset Organization

The production build organizes assets into separate directories:

| Asset Type | Output Path | Pattern |
|------------|-------------|---------|
| CSS | `assets/styles/` | `[name]-[hash].css` |
| Images | `assets/images/` | `[name]-[hash].(png\|jpg\|gif\|svg)` |
| Fonts | `assets/fonts/` | `[name]-[hash].ttf` |
| Other | Root | `[name]-[hash][extname]` |

**Implementation:** [apps/webuiapps/vite.config.ts:464-478]()

### Browser Support

The build includes **@vitejs/plugin-legacy** for older browser support (can be skipped with `VITE_SKIP_LEGACY=true`):

**Target Browsers:**
- `defaults` (browserslist defaults)
- `not ie <= 11`
- `chrome 80+`

**Polyfills:** `regenerator-runtime/runtime` for async/await support

**Implementation:** [apps/webuiapps/vite.config.ts:401-410]()

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `NODE_ENV` | Build mode (development/test/production) | - |
| `BIZ_PROJECT_NAME` | Sub-path for deployment | `''` |
| `CDN_PREFIX` | CDN base URL for production | - |
| `VITE_SKIP_LEGACY` | Skip legacy browser polyfills | `false` |
| `ANALYZE` | Enable bundle size visualization | - |
| `SENTRY_AUTH_TOKEN` | Sentry authentication for source map upload | - |

**Implementation:** [apps/webuiapps/vite.config.ts:371-436]()

### Production Build Features

**Conditional Plugins:**
- **Bundle Analyzer** (`ANALYZE=analyze`): Generates interactive HTML visualization of bundle size
- **Sentry Plugin** (production with `SENTRY_AUTH_TOKEN`): Uploads source maps to Sentry for error tracking

**Build Options:**
```typescript
{
  minify: true,
  chunkSizeWarningLimit: 1500,
  cssTarget: 'chrome61',
  sourcemap: isProd,
  manifest: true,
}
```

**Sources:** [apps/webuiapps/vite.config.ts:414-436](), [apps/webuiapps/vite.config.ts:461-486]()

---

## Testing Strategy

OpenRoom uses a two-tier testing approach:
1. **Unit Tests** with Vitest (not shown in provided files but referenced in development rules)
2. **End-to-End Tests** with Playwright

### Testing Requirements

According to the development automation rules ([Development Automation](#8)), all code changes must meet:

| Requirement | Standard |
|-------------|----------|
| Unit Test Coverage | >90% on changed code |
| E2E Test Coverage | Complete coverage for affected user flows |
| Validation Report | Required for all changes |

### End-to-End Testing with Playwright

E2E tests are defined in [e2e/app.spec.ts]() and cover the main user workflows.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Suites"
        ShellTests["Shell – main UI<br/>test.describe"]
        ChatTests["Chat panel – visibility toggle<br/>test.describe"]
        SettingsTests["Chat panel – settings modal<br/>test.describe"]
        InputTests["Chat panel – input interaction<br/>test.describe"]
        WindowTests["App window – open and close<br/>test.describe"]
        LangTests["Language toggle<br/>test.describe"]
    end
    
    subgraph "Test Targets"
        ShellComponent["Shell Component<br/>[data-testid=shell]"]
        DesktopArea["Desktop Area<br/>[data-testid=desktop]"]
        AppIcons["App Icons<br/>[data-testid^=app-icon-]"]
        ChatPanel["Chat Panel<br/>[data-testid=chat-panel]"]
        ChatInput["Chat Input<br/>[data-testid=chat-input]"]
        SettingsModal["Settings Modal<br/>[data-testid=settings-modal]"]
        AppWindow["App Window<br/>[data-testid=app-window-2]"]
        ControlBtns["Control Buttons<br/>chat-toggle, lang-toggle, etc."]
    end
    
    subgraph "Test Actions"
        Navigation["page.goto('/')"]
        Click["element.click()"]
        DblClick["element.dblclick()"]
        Fill["input.fill('text')"]
        Assertions["expect(element).toBeVisible()<br/>expect(element).toContainText()"]
    end
    
    ShellTests --> ShellComponent
    ShellTests --> DesktopArea
    ShellTests --> AppIcons
    ShellTests --> ControlBtns
    
    ChatTests --> ChatPanel
    ChatTests --> ControlBtns
    
    SettingsTests --> SettingsModal
    
    InputTests --> ChatInput
    InputTests --> ChatPanel
    
    WindowTests --> AppWindow
    WindowTests --> AppIcons
    
    LangTests --> ControlBtns
    
    ShellComponent --> Navigation
    ChatPanel --> Click
    ChatInput --> Fill
    AppIcons --> DblClick
    DesktopArea --> Assertions
```

**Sources:** [e2e/app.spec.ts:1-152]()

### Test Coverage

#### Shell UI Tests

Tests basic rendering and visibility of core UI elements.

**Test Cases:**
- Desktop renders with app icons (minimum 5 icons expected)
- Control buttons are visible: chat toggle, language toggle, wallpaper toggle, report toggle

**Implementation:** [e2e/app.spec.ts:3-29]()

#### Chat Panel Tests

Tests chat panel visibility, settings, and input interactions.

**Visibility Toggle:** [e2e/app.spec.ts:31-48]()
- Panel visible by default
- Can be hidden with toggle button
- Can be re-shown with toggle button

**Settings Modal:** [e2e/app.spec.ts:59-75]()
- Opens when settings button clicked
- Displays "LLM Settings" text
- Closes when Cancel clicked

**Input Interaction:** [e2e/app.spec.ts:77-111]()
- Send button disabled when input empty
- Send button enabled when text entered
- Message appears in chat area after sending
- Input cleared after send

#### App Window Tests

Tests the window management system.

**Window Lifecycle:** [e2e/app.spec.ts:113-133]()
- Double-clicking app icon opens window
- Window becomes visible with 10-second timeout
- Close button removes window from display

#### Language Toggle Tests

Tests UI internationalization controls.

**Language Switching:** [e2e/app.spec.ts:135-151]()
- Default language is EN
- Toggle switches to ZH
- Toggle switches back to EN

**Sources:** [e2e/app.spec.ts:1-152]()

---

## Test Data Selectors

All interactive elements use `data-testid` attributes for stable test selectors:

| Element | Test ID | Usage |
|---------|---------|-------|
| Shell | `shell` | Root shell component |
| Desktop | `desktop` | Desktop area with app icons |
| App Icon | `app-icon-{appId}` | Individual app icons |
| App Window | `app-window-{appId}` | App window containers |
| Window Close | `window-close-{appId}` | Window close buttons |
| Chat Panel | `chat-panel` | Chat interface panel |
| Chat Input | `chat-input` | Message input field |
| Chat Messages | `chat-messages` | Message display area |
| Send Button | `send-btn` | Message send button |
| Settings Button | `settings-btn` | Open settings modal |
| Settings Modal | `settings-modal` | Settings dialog |
| Chat Toggle | `chat-toggle` | Show/hide chat panel |
| Lang Toggle | `lang-toggle` | Switch language |
| Wallpaper Toggle | `wallpaper-toggle` | Change wallpaper |
| Report Toggle | `report-toggle` | Open report dialog |

---

## Development Server

The Vite development server runs on **port 3000** with hot module replacement (HMR) enabled for rapid development.

**Server Configuration:**
```typescript
server: {
  host: true,      // Listen on all network interfaces
  port: 3000,      // Development port
}
```

**Custom Middleware:** All five custom plugins register their middleware during server startup via the `configureServer` hook.

**Logging:** On server start, the log plugin prints the current log file path to the console.

**Sources:** [apps/webuiapps/vite.config.ts:452-455]()

---

## Dependencies and Package Management

OpenRoom uses **pnpm** as its package manager (referenced in development automation workflows, though not visible in provided files).

### Core Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| `vite` | Build tool and dev server | 5.x |
| `react` | UI framework | 18.x |
| `@vitejs/plugin-react-swc` | Fast React transforms | Latest |
| `@vitejs/plugin-legacy` | Browser compatibility | Latest |
| `@playwright/test` | E2E testing | Latest |
| `vitest` | Unit testing | Latest |
| `autoprefixer` | CSS vendor prefixes | Latest |
| `rollup-plugin-visualizer` | Bundle analysis | Latest |
| `@sentry/vite-plugin` | Error tracking integration | Latest |

### Plugin Imports

```typescript
import { UserConfigExport, ConfigEnv, loadEnv } from 'vite';
import type { PluginOption, Plugin } from 'vite';
import legacy from '@vitejs/plugin-legacy';
import react from '@vitejs/plugin-react-swc';
import { visualizer } from 'rollup-plugin-visualizer';
import autoprefixer from 'autoprefixer';
import { sentryVitePlugin } from '@sentry/vite-plugin';
```

**Sources:** [apps/webuiapps/vite.config.ts:1-12]()

---

## Summary

The OpenRoom build system is built on Vite with custom server plugins that provide critical backend functionality:

1. **Custom API Plugins**: Five plugins implement REST endpoints for configuration, session data, logging, LLM proxying, and JSON file persistence
2. **Modern Build Pipeline**: React with SWC for fast compilation, PostCSS for CSS processing, Rollup for optimized bundling
3. **Production Features**: Source maps for Sentry, bundle analysis, legacy browser support, organized asset output
4. **Testing Strategy**: E2E tests with Playwright covering shell UI, chat panel, window management, and internationalization
5. **Development Server**: HMR-enabled dev server on port 3000 with middleware-based API endpoints

The architecture enables rapid development while maintaining production-grade features like error tracking, bundle optimization, and comprehensive test coverage.

---


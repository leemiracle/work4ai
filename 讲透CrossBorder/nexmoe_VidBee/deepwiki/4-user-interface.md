<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 4 User Interface · fetched 2026-11-17 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [conductor.json](conductor.json)
- [packages/ui/package.json](packages/ui/package.json)

</details>



## Purpose and Scope

This document provides technical documentation for VidBee's user interface architecture across all platforms. It covers the UI layer implementation for both the Electron desktop application and the TanStack Start web client, including the shared component library that ensures consistent design across platforms.

For detailed information about specific components and pages, see:
- Desktop-specific components and renderer process details: [Desktop UI Components](#4.1)
- Shared Radix UI component library and design system: [Shared UI Library](#4.2)
- Web client pages and oRPC integration: [Web Application UI](#4.3)

For backend architecture and API endpoints, see [Web Platform Architecture](#2.3). For the core download engine that the UI controls, see [Download Engine (DownloaderCore)](#3.1).

---

## UI Platform Overview

VidBee implements two distinct frontend applications that share a common design system:

| Platform | Framework | Rendering | State Management | Backend Communication |
|----------|-----------|-----------|------------------|----------------------|
| **Desktop** | Electron + React | Chromium Renderer Process | Jotai atoms | IPC to Main Process |
| **Web** | TanStack Start | Server-Side Rendering + Client Hydration | TanStack Query | oRPC + SSE |

Both platforms consume the `@vidbee/ui` package for consistent component styling and behavior, the `@vidbee/i18n` package for translations, and the `@vidbee/downloader-core` package for shared type definitions and contracts.

**Sources:** [README.md:1-157](), [apps/web/package.json:1-60](), [packages/ui/package.json:1-49]()

---

## Multi-Platform UI Architecture

```mermaid
graph TB
    subgraph "Desktop Application"
        ELECTRON_RENDERER["Electron Renderer Process<br/>(Chromium + React)"]
        DESKTOP_ROUTER["React Router<br/>Page Navigation"]
        JOTAI["Jotai State Management<br/>Atoms for Global State"]
        DESKTOP_I18N["i18next<br/>Desktop Translations"]
        IPC_CLIENT["IPC Bridge<br/>Context API from Preload"]
    end
    
    subgraph "Web Application"
        WEB_CLIENT["TanStack Start App<br/>(React SSR + Vite)"]
        TANSTACK_ROUTER["TanStack Router<br/>File-Based Routing"]
        ORPC_CLIENT["oRPC Client<br/>Type-Safe RPC Calls"]
        SSE_CLIENT["SSE Connection<br/>/events endpoint"]
        WEB_I18N["i18next<br/>Web Translations"]
    end
    
    subgraph "Shared UI Layer"
        UI_PKG["@vidbee/ui Package"]
        
        subgraph "Component Library"
            RADIX["Radix UI Primitives<br/>18+ Components"]
            TAILWIND["Tailwind CSS v4<br/>Utility Classes"]
            CN_UTIL["cn() Utility<br/>clsx + tailwind-merge"]
            THEME_CSS["theme.css"]
            BASE_CSS["base.css"]
        end
    end
    
    subgraph "Shared Business Logic"
        CORE_CONTRACT["downloaderContract<br/>Type Definitions"]
        I18N_PKG["@vidbee/i18n<br/>Translation Resources"]
    end
    
    subgraph "Backend Services"
        MAIN_PROCESS["Electron Main Process<br/>Node.js + DownloaderCore"]
        API_SERVER["Fastify API Server<br/>Port 3100"]
    end
    
    ELECTRON_RENDERER --> DESKTOP_ROUTER
    ELECTRON_RENDERER --> JOTAI
    ELECTRON_RENDERER --> UI_PKG
    ELECTRON_RENDERER --> DESKTOP_I18N
    ELECTRON_RENDERER --> IPC_CLIENT
    
    WEB_CLIENT --> TANSTACK_ROUTER
    WEB_CLIENT --> ORPC_CLIENT
    WEB_CLIENT --> SSE_CLIENT
    WEB_CLIENT --> UI_PKG
    WEB_CLIENT --> WEB_I18N
    
    UI_PKG --> RADIX
    UI_PKG --> TAILWIND
    UI_PKG --> CN_UTIL
    UI_PKG --> THEME_CSS
    UI_PKG --> BASE_CSS
    
    DESKTOP_I18N --> I18N_PKG
    WEB_I18N --> I18N_PKG
    
    ORPC_CLIENT --> CORE_CONTRACT
    IPC_CLIENT --> CORE_CONTRACT
    
    IPC_CLIENT -.->|"IPC Channels"| MAIN_PROCESS
    ORPC_CLIENT -.->|"HTTP POST /rpc/*"| API_SERVER
    SSE_CLIENT -.->|"HTTP GET /events"| API_SERVER
```

**Diagram: VidBee UI Architecture Overview**

The architecture implements platform-specific rendering strategies while maintaining a unified component library:

**Desktop Renderer Process:**
- Runs React in Chromium's renderer process with full Node.js integration disabled for security
- Uses `React Router` for client-side navigation between pages
- Manages global state with `Jotai` atoms (download queue, settings, UI state)
- Communicates with the main process via IPC channels exposed through the preload script's context bridge
- Accesses `i18next` for runtime language switching

**Web Client:**
- Built on `TanStack Start`, a React-based SSR framework with Vite bundling
- Uses `TanStack Router` with file-based routing conventions
- Communicates with the API server via:
  - `oRPC Client`: Type-safe RPC calls to `/rpc/*` endpoints using the shared `downloaderContract`
  - `SSE Connection`: Persistent connection to `/events` for real-time download progress updates
- Manages server state with TanStack Query (included in TanStack Router SSR Query)
- Uses `i18next` for translations, same as desktop

**Shared Components:**
All UI components are provided by `@vidbee/ui`, which wraps Radix UI primitives with Tailwind CSS styling. Both platforms import identical components, ensuring visual consistency.

**Sources:** [apps/web/package.json:1-60](), [packages/ui/package.json:1-49](), [README.md:148-157]()

---

## Design System: packages/ui

The `@vidbee/ui` package provides a comprehensive design system built on Radix UI and Tailwind CSS v4. It exports styled, accessible components that both desktop and web applications consume.

### Package Structure

```mermaid
graph LR
    subgraph "Export Points"
        THEME_EXPORT["./theme.css"]
        BASE_EXPORT["./base.css"]
        COMPONENTS_EXPORT["./components/ui/*"]
        CN_EXPORT["./lib/cn"]
    end
    
    subgraph "Component Categories"
        LAYOUT["Layout Components<br/>Separator, ScrollArea, Tabs"]
        FORMS["Form Components<br/>Checkbox, Switch, RadioGroup<br/>Select, Label"]
        OVERLAY["Overlay Components<br/>Dialog, Popover, Tooltip<br/>HoverCard, ContextMenu<br/>DropdownMenu"]
        FEEDBACK["Feedback Components<br/>Progress"]
        DATA["Data Components<br/>Accordion"]
    end
    
    subgraph "Styling Infrastructure"
        CVA["class-variance-authority<br/>Component Variants"]
        CLSX["clsx<br/>Conditional Classes"]
        TAILWIND_MERGE["tailwind-merge<br/>Class Deduplication"]
    end
    
    COMPONENTS_EXPORT --> LAYOUT
    COMPONENTS_EXPORT --> FORMS
    COMPONENTS_EXPORT --> OVERLAY
    COMPONENTS_EXPORT --> FEEDBACK
    COMPONENTS_EXPORT --> DATA
    
    CN_EXPORT --> CLSX
    CN_EXPORT --> TAILWIND_MERGE
    
    LAYOUT --> CVA
    FORMS --> CVA
    OVERLAY --> CVA
    FEEDBACK --> CVA
    DATA --> CVA
```

**Diagram: packages/ui Component Organization**

### Component Exports

The package exports components through granular entry points defined in [packages/ui/package.json:6-11]():

```typescript
{
  "exports": {
    "./theme.css": "./src/theme.css",
    "./base.css": "./src/base.css",
    "./components/ui/*": "./src/components/ui/*.tsx",
    "./lib/cn": "./src/lib/cn.ts"
  }
}
```

### Radix UI Primitives

The package wraps 18+ Radix UI primitives (unstyled, accessible component foundations):

| Category | Components | Radix Package |
|----------|------------|---------------|
| **Overlays** | Dialog, Popover, Tooltip, HoverCard, ContextMenu, DropdownMenu | `@radix-ui/react-dialog`, `@radix-ui/react-popover`, etc. |
| **Forms** | Checkbox, Switch, RadioGroup, Select, Label | `@radix-ui/react-checkbox`, `@radix-ui/react-switch`, etc. |
| **Layout** | Separator, ScrollArea, Tabs, Slot | `@radix-ui/react-separator`, `@radix-ui/react-scroll-area`, etc. |
| **Data Display** | Accordion, Progress | `@radix-ui/react-accordion`, `@radix-ui/react-progress` |

Each component combines Radix's behavioral primitives with Tailwind CSS utility classes for styling.

### cn() Utility

The `cn()` utility function exported from `./lib/cn` merges class names intelligently:

- Uses `clsx` to handle conditional classes
- Uses `tailwind-merge` to deduplicate conflicting Tailwind utilities
- Enables component composition patterns where base styles can be overridden

Typical usage pattern in components:
```typescript
<button className={cn("base-classes", "default-variant", className)} />
```

### Tailwind CSS v4 Integration

The package uses Tailwind CSS v4 with utility-first styling. Components apply responsive design, dark mode support, and accessibility features through Tailwind classes.

**Sources:** [packages/ui/package.json:1-49]()

---

## Desktop UI Architecture

The desktop application's UI runs in Electron's renderer process, implementing a traditional React SPA with client-side routing and state management.

```mermaid
graph TB
    subgraph "Renderer Process UI Layer"
        REACT_ROOT["React Root Component"]
        ROUTER_PROVIDER["React Router<br/>BrowserRouter Provider"]
        I18N_PROVIDER["i18next Provider<br/>Language Context"]
        JOTAI_PROVIDER["Jotai Provider<br/>Atom Store"]
        
        subgraph "Page Components"
            HOME_PAGE["Home Page<br/>URL Input + Video Info"]
            QUEUE_PAGE["Queue Page<br/>Active/Pending Downloads"]
            HISTORY_PAGE["History Page<br/>Completed Downloads"]
            SETTINGS_PAGE["Settings Page<br/>App Configuration"]
        end
        
        subgraph "Feature Components"
            FORMAT_SELECTOR["FormatSelector<br/>Video/Audio Quality Selection"]
            VIDEO_INFO_CARD["VideoInfoCard<br/>Thumbnail + Metadata Display"]
            AUDIO_EXTRACTOR["AudioExtractor<br/>Audio-Only Download"]
            DOWNLOAD_ITEM["DownloadItem<br/>Progress + Controls"]
        end
        
        subgraph "State Management"
            DOWNLOAD_ATOMS["Download Queue Atoms<br/>tasks, active, pending"]
            SETTINGS_ATOMS["Settings Atoms<br/>downloadDir, maxConcurrent"]
            UI_ATOMS["UI State Atoms<br/>theme, language"]
        end
    end
    
    subgraph "IPC Bridge"
        CONTEXT_API["window.api<br/>Preload Context Bridge"]
        IPC_HANDLERS["IPC Method Handlers<br/>download:add, download:pause<br/>download:resume, download:cancel"]
    end
    
    REACT_ROOT --> ROUTER_PROVIDER
    REACT_ROOT --> I18N_PROVIDER
    REACT_ROOT --> JOTAI_PROVIDER
    
    ROUTER_PROVIDER --> HOME_PAGE
    ROUTER_PROVIDER --> QUEUE_PAGE
    ROUTER_PROVIDER --> HISTORY_PAGE
    ROUTER_PROVIDER --> SETTINGS_PAGE
    
    HOME_PAGE --> FORMAT_SELECTOR
    HOME_PAGE --> VIDEO_INFO_CARD
    HOME_PAGE --> AUDIO_EXTRACTOR
    
    QUEUE_PAGE --> DOWNLOAD_ITEM
    HISTORY_PAGE --> DOWNLOAD_ITEM
    
    FORMAT_SELECTOR --> DOWNLOAD_ATOMS
    VIDEO_INFO_CARD --> DOWNLOAD_ATOMS
    DOWNLOAD_ITEM --> DOWNLOAD_ATOMS
    SETTINGS_PAGE --> SETTINGS_ATOMS
    
    JOTAI_PROVIDER --> DOWNLOAD_ATOMS
    JOTAI_PROVIDER --> SETTINGS_ATOMS
    JOTAI_PROVIDER --> UI_ATOMS
    
    DOWNLOAD_ATOMS -.->|"Invoke IPC"| CONTEXT_API
    SETTINGS_ATOMS -.->|"Invoke IPC"| CONTEXT_API
    CONTEXT_API --> IPC_HANDLERS
```

**Diagram: Desktop Renderer Process UI Architecture**

### React Router Navigation

The desktop app uses `React Router` (traditional client-side routing) for page navigation. Routes are defined programmatically, not file-based.

### Jotai State Management

Jotai provides atomic state management with minimal boilerplate:

- **Download State:** Atoms track the current download queue, active downloads, and pending tasks. These atoms sync with the main process via IPC events.
- **Settings State:** Atoms persist user preferences like download directory, concurrent downloads limit, and theme selection.
- **UI State:** Atoms manage transient UI state like modal visibility, selected tab, and notification messages.

State updates trigger React re-renders automatically. IPC events from the main process update atoms to reflect backend state changes (download progress, queue updates).

### IPC Communication Pattern

The renderer accesses IPC methods through `window.api`, a context bridge API exposed by the preload script. Typical pattern:

1. Component calls `window.api.download.add(url, options)`
2. Preload script forwards to main process via `ipcRenderer.invoke()`
3. Main process executes operation with `DownloaderCore`
4. Main process emits event back to renderer via `ipcRenderer.send()`
5. Renderer updates Jotai atoms, triggering UI re-render

This architecture prevents the renderer from directly accessing Node.js APIs, maintaining Electron security best practices.

**Sources:** [README.md:52-56](), [apps/web/package.json:22-27]()

---

## Web UI Architecture

The web application uses TanStack Start for server-side rendering with client-side hydration, communicating with the Fastify API server via RPC and SSE.

```mermaid
graph TB
    subgraph "TanStack Start Application"
        START_ROOT["TanStack Start Root<br/>app.tsx"]
        ROUTER_ROOT["TanStack Router<br/>File-Based Routes"]
        ORPC_CONTEXT["oRPC Client Context<br/>Type-Safe API Client"]
        SSE_CONTEXT["SSE Connection Context<br/>EventSource Instance"]
        
        subgraph "Route Pages"
            INDEX_ROUTE["routes/index.tsx<br/>Home + Download Form"]
            QUEUE_ROUTE["routes/queue.tsx<br/>Download Queue"]
            HISTORY_ROUTE["routes/history.tsx<br/>Download History"]
            SETTINGS_ROUTE["routes/settings.tsx<br/>Configuration + File Upload"]
        end
        
        subgraph "UI Components"
            WEB_VIDEO_INFO["VideoInfo Component<br/>Fetched via oRPC"]
            WEB_DOWNLOAD_LIST["DownloadList Component<br/>Queue Display"]
            WEB_SETTINGS_FORM["SettingsForm Component<br/>Directory Browser"]
            WEB_FILE_UPLOAD["FileUpload Component<br/>Cookies/Config Upload"]
        end
    end
    
    subgraph "API Communication Layer"
        ORPC_FETCH["oRPC Fetch Transport<br/>HTTP POST /rpc/*"]
        SSE_STREAM["EventSource<br/>GET /events"]
        
        subgraph "RPC Methods"
            GET_VIDEO_INFO["rpc.getVideoInfo()"]
            ADD_DOWNLOAD["rpc.addDownload()"]
            GET_SETTINGS["rpc.getSettings()"]
            SET_SETTINGS["rpc.setSettings()"]
        end
        
        subgraph "SSE Events"
            TASK_UPDATED["task-updated Event<br/>Download Progress"]
            QUEUE_UPDATED["queue-updated Event<br/>Queue State Changes"]
        end
    end
    
    subgraph "Fastify API Server"
        RPC_HANDLER["RPCHandler<br/>/rpc/* endpoints"]
        SSE_HUB["SseHub<br/>/events endpoint"]
        IMAGE_PROXY["Image Proxy<br/>/images/proxy?url=*"]
    end
    
    START_ROOT --> ROUTER_ROOT
    START_ROOT --> ORPC_CONTEXT
    START_ROOT --> SSE_CONTEXT
    
    ROUTER_ROOT --> INDEX_ROUTE
    ROUTER_ROOT --> QUEUE_ROUTE
    ROUTER_ROOT --> HISTORY_ROUTE
    ROUTER_ROOT --> SETTINGS_ROUTE
    
    INDEX_ROUTE --> WEB_VIDEO_INFO
    QUEUE_ROUTE --> WEB_DOWNLOAD_LIST
    HISTORY_ROUTE --> WEB_DOWNLOAD_LIST
    SETTINGS_ROUTE --> WEB_SETTINGS_FORM
    SETTINGS_ROUTE --> WEB_FILE_UPLOAD
    
    WEB_VIDEO_INFO -.->|"Calls"| GET_VIDEO_INFO
    WEB_DOWNLOAD_LIST -.->|"Calls"| ADD_DOWNLOAD
    WEB_SETTINGS_FORM -.->|"Calls"| GET_SETTINGS
    WEB_SETTINGS_FORM -.->|"Calls"| SET_SETTINGS
    
    ORPC_CONTEXT --> ORPC_FETCH
    ORPC_FETCH --> GET_VIDEO_INFO
    ORPC_FETCH --> ADD_DOWNLOAD
    ORPC_FETCH --> GET_SETTINGS
    ORPC_FETCH --> SET_SETTINGS
    
    SSE_CONTEXT --> SSE_STREAM
    SSE_STREAM --> TASK_UPDATED
    SSE_STREAM --> QUEUE_UPDATED
    
    GET_VIDEO_INFO -.-> RPC_HANDLER
    ADD_DOWNLOAD -.-> RPC_HANDLER
    GET_SETTINGS -.-> RPC_HANDLER
    SET_SETTINGS -.-> RPC_HANDLER
    
    TASK_UPDATED -.-> SSE_HUB
    QUEUE_UPDATED -.-> SSE_HUB
    
    WEB_VIDEO_INFO -.->|"Proxies images via"| IMAGE_PROXY
```

**Diagram: Web Client Architecture with API Integration**

### TanStack Start SSR

`TanStack Start` provides server-side rendering for initial page loads, with client-side hydration for subsequent interactions. Benefits:

- Fast initial page load with pre-rendered HTML
- SEO-friendly (though not critical for VidBee's use case)
- Progressive enhancement: works with JavaScript disabled for basic functionality

### TanStack Router File-Based Routing

Routes are defined in the filesystem under `apps/web/src/routes/`:
- `index.tsx`: Home page with video URL input
- `queue.tsx`: Download queue management
- `history.tsx`: Download history browser
- `settings.tsx`: Application settings and file upload

Each route file exports route configuration including loaders, actions, and components.

### oRPC Type-Safe Communication

The web client uses an `oRPC Client` to communicate with the API server. oRPC provides:

- **Type Safety:** Shared `downloaderContract` from `@vidbee/downloader-core` ensures client and server types stay in sync
- **Automatic Validation:** Zod schemas validate requests and responses at runtime
- **RPC Semantics:** Methods like `rpc.getVideoInfo(url)` feel like local function calls but execute on the server

All RPC calls go to `POST /rpc/*` endpoints, routed by the `RPCHandler` on the server (see [apps/api/src/server.ts:288-292]()).

### Server-Sent Events for Real-Time Updates

A persistent SSE connection to `GET /events` enables real-time UI updates:

1. Web client establishes connection on page load
2. `SseHub` on server broadcasts events when download state changes (see [apps/api/src/server.ts:140-147]())
3. Client receives `task-updated` and `queue-updated` events
4. React components re-render with updated download progress

SSE is preferred over WebSockets because:
- Simpler protocol (HTTP-based)
- Automatic reconnection built into `EventSource` API
- Sufficient for server-to-client updates (no client-to-server messaging needed)

### Image Proxy with SSRF Protection

Video thumbnails and images are proxied through `/images/proxy?url=` to:
- Avoid mixed content warnings (HTTPS web client loading HTTP images)
- Protect against SSRF attacks by validating URLs and blocking private IPs (see [apps/api/src/server.ts:18-91]())
- Cache images with appropriate headers

The proxy validates:
- URL is HTTP/HTTPS
- Hostname doesn't resolve to private IP ranges (10.0.0.0/8, 192.168.0.0/16, 127.0.0.0/8, etc.)
- Content-Type is `image/*`
- Image size doesn't exceed 10MB

**Sources:** [apps/api/src/server.ts:1-312](), [apps/web/package.json:1-60]()

---

## Common UI Patterns

Both desktop and web applications implement consistent UI patterns for core functionality.

### Download Queue Management

```mermaid
graph LR
    subgraph "UI States"
        INPUT["URL Input Field"]
        INFO_DISPLAY["Video Info Display<br/>Title, Thumbnail, Duration"]
        FORMAT_SELECT["Format Selection<br/>Quality + File Type"]
        QUEUE_LIST["Download Queue List<br/>Active + Pending"]
        PROGRESS["Progress Indicators<br/>Percentage + Speed"]
        CONTROLS["Download Controls<br/>Pause, Resume, Cancel, Retry"]
    end
    
    subgraph "User Actions"
        PASTE_URL["User Pastes URL"]
        FETCH_INFO["Fetch Video Info"]
        SELECT_FORMAT["Select Download Format"]
        START_DOWNLOAD["Start Download"]
        MANAGE_QUEUE["Pause/Resume/Cancel"]
    end
    
    PASTE_URL --> INPUT
    INPUT --> FETCH_INFO
    FETCH_INFO --> INFO_DISPLAY
    INFO_DISPLAY --> FORMAT_SELECT
    FORMAT_SELECT --> SELECT_FORMAT
    SELECT_FORMAT --> START_DOWNLOAD
    START_DOWNLOAD --> QUEUE_LIST
    QUEUE_LIST --> PROGRESS
    QUEUE_LIST --> CONTROLS
    CONTROLS --> MANAGE_QUEUE
```

**Diagram: Download Queue UI Flow**

**Queue Display:**
- Shows active downloads (currently downloading) and pending downloads (waiting for slots)
- Each download item displays:
  - Video title and thumbnail
  - Download progress (percentage, speed, ETA)
  - Current status (`downloading`, `pending`, `paused`, `completed`, `error`, `cancelled`)
  - Control buttons (pause/resume, cancel, retry)

**Progress Tracking:**
- Real-time updates from `DownloaderCore` via IPC (desktop) or SSE (web)
- Progress bar component from `@vidbee/ui` (Radix `Progress` primitive)
- Download speed and ETA calculated from progress events

### Video Info Display

Both platforms fetch video metadata before downloading:

**Desktop Flow:**
1. User pastes URL into input field
2. Component calls `window.api.video.getInfo(url)` via IPC
3. Main process invokes `DownloaderCore.getVideoInfo()`
4. `yt-dlp` fetches metadata (title, thumbnail, duration, available formats)
5. Result returned to renderer and displayed in `VideoInfoCard` component

**Web Flow:**
1. User pastes URL into input field
2. Component calls `rpc.getVideoInfo(url)` via oRPC client
3. API server's `RPCHandler` routes to backend method
4. Backend invokes `DownloaderCore.getVideoInfo()`
5. Result returned via HTTP response and rendered in `VideoInfo` component

Both display:
- Video title and uploader
- Thumbnail image (proxied on web for SSRF protection)
- Duration and view count
- Available formats with quality labels

### Settings Management

**Desktop Settings:**
- Stored in `electron-store` (persistent JSON file)
- Managed through Jotai atoms
- UI provides file picker for download directory selection
- Settings include: download directory, max concurrent downloads, theme, language

**Web Settings:**
- Stored in SQLite database via `WebSettingsStore`
- Accessed via oRPC methods: `rpc.getSettings()` and `rpc.setSettings()`
- Settings route provides directory browser for server-side path selection
- File upload UI for cookies.txt and yt-dlp config files
- Settings include: download directory, API port, cookies file, config file

### Internationalization

Both platforms use `i18next` with shared translations from `@vidbee/i18n`:

- Language switcher in settings page
- Dynamic language switching without page reload
- Translations for all UI strings, error messages, and labels
- Currently supports English and Simplified Chinese

Translation keys are structured hierarchically:
```json
{
  "common": { "download": "Download", "cancel": "Cancel" },
  "queue": { "active": "Active Downloads", "pending": "Pending" },
  "settings": { "directory": "Download Directory" }
}
```

**Sources:** [README.md:52-56](), [apps/web/package.json:28-30](), [packages/ui/package.json:36-40]()

---

## Toast Notifications

Both platforms use `sonner` for toast notifications (non-blocking, temporary messages):

```typescript
// Success notification
toast.success('Download completed!')

// Error notification
toast.error('Failed to fetch video info')

// Loading notification
toast.loading('Fetching video metadata...')
```

Toast notifications appear for:
- Download started/completed/failed
- Settings saved
- Errors (invalid URL, network failure, etc.)
- Background operations (RSS feed updates)

The `sonner` library provides:
- Automatic stacking of multiple toasts
- Dismiss on click or timeout
- Promise-based toasts that update automatically
- Consistent styling via `@vidbee/ui`

**Sources:** [apps/web/package.json:37](), [packages/ui/package.json:40]()

---

## Responsive Design and Accessibility

### Responsive Breakpoints

Tailwind CSS provides responsive design through utility classes:

```typescript
<div className="w-full md:w-1/2 lg:w-1/3">
  {/* Full width on mobile, half on tablet, third on desktop */}
</div>
```

The desktop app has a fixed window size but components are responsive to window resizing. The web app adapts to various screen sizes (mobile, tablet, desktop).

### Accessibility Features

Radix UI primitives provide built-in accessibility:

- **Keyboard Navigation:** All interactive components support keyboard shortcuts (Tab, Enter, Escape, Arrow keys)
- **Screen Reader Support:** ARIA labels and roles on all components
- **Focus Management:** Proper focus trapping in modals and dialogs
- **Color Contrast:** Tailwind CSS ensures WCAG AA compliance for text contrast

Components like `Dialog`, `Tooltip`, and `DropdownMenu` handle:
- Focus restoration when closing
- Escape key to dismiss
- Click outside to close
- Proper ARIA attributes

**Sources:** [packages/ui/package.json:17-33]()

---

## Docker Deployment for Web UI

The web application and API server can be deployed using Docker containers. The web Dockerfile demonstrates the build process:

**Multi-Stage Build:** [apps/web/Dockerfile:1-29]()
1. Base image: `node:22-alpine` with pnpm enabled via corepack
2. Copy workspace configuration and package.json files
3. Install dependencies with `pnpm install --filter "{./apps/web}..." --frozen-lockfile`
4. Copy source code for web app and all dependencies (`downloader-core`, `i18n`, `ui`)
5. Run development server with Vite on `0.0.0.0:3000`

**Environment Variables:**
- `VITE_API_URL`: API server URL (default: `http://localhost:3100`)
- Configured at build time as ARG, exposed at runtime as ENV

**Docker Compose Setup:**
The web container depends on the API container and connects via internal Docker networking. Volumes persist downloads and database across container restarts.

**Sources:** [apps/web/Dockerfile:1-29](), [README.md:84-123]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/home.module.scss](app/components/home.module.scss)
- [app/components/home.tsx](app/components/home.tsx)
- [app/components/markdown.tsx](app/components/markdown.tsx)
- [app/layout.tsx](app/layout.tsx)
- [app/page.tsx](app/page.tsx)
- [app/styles/globals.scss](app/styles/globals.scss)
- [app/styles/markdown.scss](app/styles/markdown.scss)
- [next.config.mjs](next.config.mjs)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document explains the fundamental architecture of NextChat's frontend application, covering the Next.js project structure, React component hierarchy, routing system, and how the application initializes and renders. It provides a technical overview of the core frontend components that form the foundation of the user interface.

For information about:
- Build configuration and deployment targets, see [Application Structure & Build System](#3.1)
- Detailed initialization flow and routing logic, see [Application Initialization & Routing](#3.2)  
- Chat message rendering and interaction, see [Chat Interface](#3.3)
- State management with Zustand stores, see [State Management](#3.4)
- Reusable UI primitives, see [UI Component Library](#3.5)

---

## Application Layer Architecture

NextChat follows the Next.js App Router architecture with a clear separation between server-side entry points and client-side React components.

```mermaid
graph TB
    subgraph "Next.js Server Layer"
        RootLayout["app/layout.tsx<br/>RootLayout"]
        PageRoute["app/page.tsx<br/>App()"]
        ServerConfig["getServerSideConfig()"]
    end
    
    subgraph "Client Boundary"
        HomeComponent["app/components/home.tsx<br/>Home Component<br/>'use client'"]
    end
    
    subgraph "Analytics Integration"
        VercelAnalytics["Vercel Analytics"]
        SpeedInsights["Speed Insights"]
        GTM["Google Tag Manager"]
        GA["Google Analytics"]
    end
    
    subgraph "Client Configuration"
        ClientConfig["getClientConfig()<br/>from meta tag"]
        ServerConfigAPI["/api/config<br/>endpoint"]
    end
    
    RootLayout --> PageRoute
    RootLayout --> ServerConfig
    PageRoute --> HomeComponent
    PageRoute --> VercelAnalytics
    
    RootLayout --> SpeedInsights
    RootLayout --> GTM
    RootLayout --> GA
    
    ServerConfig --> RootLayout
    ServerConfig --> ClientConfig
    ServerConfig --> ServerConfigAPI
    
    ClientConfig --> HomeComponent
```

**Next.js Server Entry Points**

The application entry is managed by Next.js through two key server components:

- **`app/layout.tsx`** ([app/layout.tsx:30-72]()): The `RootLayout` component wraps the entire application, injecting client configuration into a meta tag ([app/layout.tsx:40]()), registering the service worker ([app/layout.tsx:50]()), and conditionally including analytics providers based on server configuration ([app/layout.tsx:54-68]()).

- **`app/page.tsx`** ([app/page.tsx:7-18]()): The `App` component is the root page that renders the `Home` client component ([app/page.tsx:10]()) and conditionally includes Vercel Analytics ([app/page.tsx:11-14]()).

**Configuration Flow**

Server-side configuration is obtained via `getServerSideConfig()` ([app/layout.tsx:35]()) and exposed to the client in two ways:
1. Serialized into a `<meta name="config">` tag ([app/layout.tsx:40]())
2. Available through the `/api/config` endpoint for runtime fetching.

**Sources**: [app/layout.tsx:1-73](), [app/page.tsx:1-19](), [app/components/home.tsx:1-273]()

---

## Component Hierarchy and Routing

The client-side application follows a hierarchical component structure with hash-based routing.

```mermaid
graph TB
    Home["Home<br/>Theme, i18n, data loading"]
    Router["HashRouter"]
    Screen["Screen<br/>Layout coordinator"]
    
    subgraph "Conditional Layouts"
        Artifacts["Artifacts<br/>/artifacts/:id"]
        AuthPage["AuthPage<br/>/auth"]
        SdPage["Sd<br/>/sd, /sd-new"]
    end
    
    subgraph "Main Layout"
        SideBar["SideBar<br/>Navigation & chat list"]
        WindowContent["WindowContent"]
    end
    
    subgraph "Route Components"
        Chat["Chat<br/>/home, /chat"]
        NewChat["NewChat<br/>/new-chat"]
        MaskPage["MaskPage<br/>/masks"]
        PluginPage["PluginPage<br/>/plugins"]
        SearchChat["SearchChatPage<br/>/search-chat"]
        Settings["Settings<br/>/settings"]
        McpMarket["McpMarketPage<br/>/mcp-market"]
    end
    
    Home --> Router
    Router --> Screen
    
    Screen --> Artifacts
    Screen --> AuthPage
    Screen --> SdPage
    Screen --> SideBar
    Screen --> WindowContent
    
    WindowContent --> Chat
    WindowContent --> NewChat
    WindowContent --> MaskPage
    WindowContent --> PluginPage
    WindowContent --> SearchChat
    WindowContent --> Settings
    WindowContent --> McpMarket
```

**Home Component**

The `Home` component ([app/components/home.tsx:237-272]()) orchestrates application initialization:

1. **Theme management**: `useSwitchTheme()` hook ([app/components/home.tsx:85-114]()) applies theme classes to `document.body` and updates meta theme-color tags based on the `useAppConfig` store.
2. **Data loading**: `useLoadData()` hook ([app/components/home.tsx:223-235]()) fetches available models from the LLM provider using `getClientApi()` and merges them into the config store.
3. **HTML language**: `useHtmlLang()` hook ([app/components/home.tsx:116-125]()) synchronizes `document.documentElement.lang` with the user's locale.
4. **Server configuration**: Fetches server config via `useAccessStore.getState().fetch()` ([app/components/home.tsx:244]()).
5. **MCP initialization**: Conditionally initializes the Model Context Protocol system if enabled ([app/components/home.tsx:246-258]()).
6. **Hydration check**: Uses `useHasHydrated()` ([app/components/home.tsx:127-135]()) to prevent hydration mismatches by showing a loading screen until React hydration completes.

**Screen Component**

The `Screen` component ([app/components/home.tsx:160-221]()) acts as a layout coordinator:

- Determines active route using `useLocation()` from `react-router-dom` ([app/components/home.tsx:162]()).
- Renders specialized full-screen layouts for artifacts ([app/components/home.tsx:177-183]()), authentication ([app/components/home.tsx:185]()), or image generation ([app/components/home.tsx:186-187]()).
- Renders the standard two-panel layout (`SideBar` + `WindowContent`) for all other routes ([app/components/home.tsx:189-208]()).
- Applies responsive styling with `shouldTightBorder` mode for desktop apps or narrow screens ([app/components/home.tsx:170-171]()).

**Sources**: [app/components/home.tsx:85-272](), [app/constant.ts:14-24]()

---

## Dynamic Component Loading

All major route components are loaded using Next.js dynamic imports with loading states to enable code splitting.

| Component | Route | Dynamic Import | Purpose |
|-----------|-------|----------------|---------|
| `Artifacts` | `/artifacts/:id` | [app/components/home.tsx:43-45]() | Renders shared HTML/code artifacts |
| `Settings` | `/settings` | [app/components/home.tsx:47-49]() | Configuration and settings UI |
| `Chat` | `/home`, `/chat` | [app/components/home.tsx:51-53]() | Main chat interface |
| `NewChat` | `/new-chat` | [app/components/home.tsx:55-57]() | Chat session creation |
| `MaskPage` | `/masks` | [app/components/home.tsx:59-61]() | Role template management |
| `PluginPage` | `/plugins` | [app/components/home.tsx:63-65]() | Plugin configuration |
| `SearchChat` | `/search-chat` | [app/components/home.tsx:67-72]() | Chat history search |
| `Sd` | `/sd`, `/sd-new` | [app/components/home.tsx:74-76]() | Image generation UI |
| `McpMarketPage` | `/mcp-market` | [app/components/home.tsx:78-83]() | MCP client marketplace |

Each dynamic import displays a `Loading` component ([app/components/home.tsx:34-41]()) containing a bot icon and spinner while the component JavaScript is being fetched.

**Sources**: [app/components/home.tsx:43-83]()

---

## Routing System

NextChat uses `react-router-dom`'s `HashRouter` for client-side routing ([app/components/home.tsx:20-24]()).

```mermaid
graph LR
    HashRouter["HashRouter"]
    Routes["Routes"]
    
    R1["Route<br/>path: /home<br/>element: Chat"]
    R2["Route<br/>path: /chat<br/>element: Chat"]
    R3["Route<br/>path: /new-chat<br/>element: NewChat"]
    R4["Route<br/>path: /masks<br/>element: MaskPage"]
    R5["Route<br/>path: /plugins<br/>element: PluginPage"]
    R6["Route<br/>path: /search-chat<br/>element: SearchChat"]
    R7["Route<br/>path: /settings<br/>element: Settings"]
    R8["Route<br/>path: /mcp-market<br/>element: McpMarketPage"]
    R9["Route<br/>path: /artifacts/:id<br/>element: Artifacts"]
    
    HashRouter --> Routes
    Routes --> R1
    Routes --> R2
    Routes --> R3
    Routes --> R4
    Routes --> R5
    Routes --> R6
    Routes --> R7
    Routes --> R8
    Routes --> R9
```

**Route Definitions**

Routes are defined in the `Screen` component ([app/components/home.tsx:196-205]()):

```typescript
<Routes>
  <Route path={Path.Home} element={<Chat />} />
  <Route path={Path.NewChat} element={<NewChat />} />
  <Route path={Path.Masks} element={<MaskPage />} />
  <Route path={Path.Plugins} element={<PluginPage />} />
  <Route path={Path.SearchChat} element={<SearchChat />} />
  <Route path={Path.Chat} element={<Chat />} />
  <Route path={Path.Settings} element={<Settings />} />
  <Route path={Path.McpMarket} element={<McpMarketPage />} />
</Routes>
```

Path constants are defined in `app/constant.ts` ([app/constant.ts:14-24]()):
- `Path.Home = "/"`
- `Path.Chat = "/chat"`
- `Path.NewChat = "/new-chat"`
- `Path.Masks = "/masks"`
- `Path.Plugins = "/plugins"`
- `Path.SearchChat = "/search-chat"`
- `Path.Settings = "/settings"`
- `Path.Sd = "/sd"`
- `Path.SdNew = "/sd-new"`
- `Path.Artifacts = "/artifacts"`
- `Path.McpMarket = "/mcp-market"`
- `Path.Auth = "/auth"`

**Hash Routing Benefits**

Hash-based routing (`#/chat`) is used instead of browser history routing for compatibility with static export builds ([package.json:12]()) where server-side routing is not available. This allows the application to work as a standalone static site or Tauri desktop application.

**Sources**: [app/components/home.tsx:196-205](), [app/constant.ts:14-24]()

---

## Layout Structure

The main application layout uses a two-panel design implemented through CSS Flexbox.

```mermaid
graph TB
    Container[".container<br/>Flex container"]
    SideBar[".sidebar<br/>width: var(--sidebar-width)<br/>300px default"]
    WindowContent[".window-content<br/>width: var(--window-content-width)"]
    
    Container --> SideBar
    Container --> WindowContent
    
    subgraph "Mobile Behavior"
        MobileSidebar[".sidebar<br/>position: absolute<br/>left: -100%"]
        MobileSidebarShow[".sidebar-show<br/>left: 0"]
    end
    
    subgraph "Responsive Variables"
        Desktop["Desktop: 90vw x 90vh"]
        Mobile["Mobile: 100vw x 100vh"]
        Tight["Tight: 100vw x 100vh<br/>(Desktop app mode)"]
    end
```

**Container Styling**

The `.container` class ([app/components/home.module.scss:20-22]()) provides:
- Background color, border, and shadow via the `container` mixin ([app/components/home.module.scss:1-18]()).
- Flexbox layout for side-by-side panels.
- Responsive dimensions via CSS variables ([app/styles/globals.scss:62-68]()).

**Responsive Breakpoints**

| Screen Size | Container | Sidebar | Content |
|-------------|-----------|---------|---------|
| Desktop (>600px) | 90vw × 90vh | 300px | calc(100% - 300px) |
| Mobile (≤600px) | 100vw × 100vh | 100vw (off-screen) | 100vw |
| Tight mode | 100vw × 100vh | 300px | calc(100% - 300px) |

Tight mode is activated when `config.tightBorder` is enabled on desktop or when running as a Tauri desktop app ([app/components/home.tsx:170-171]()). On mobile, the sidebar slides in from the left by toggling the `.sidebar-show` class ([app/components/home.module.scss:127-129]()).

**Sources**: [app/components/home.module.scss:1-350](), [app/styles/globals.scss:59-82](), [app/components/home.tsx:170-171]()

---

## Markdown Rendering Pipeline

The chat interface renders messages using a sophisticated markdown pipeline that supports code highlighting, math equations, and Mermaid diagrams.

```mermaid
graph LR
    Input["Message content<br/>string"]
    
    Escape["escapeBrackets()<br/>Convert \\[ \\] to $$ $$"]
    Wrap["tryWrapHtmlCode()<br/>Detect HTML blocks"]
    
    ReactMarkdown["ReactMarkdown"]
    
    subgraph "Remark Plugins"
        RemarkMath["RemarkMath<br/>Parse math"]
        RemarkGfm["RemarkGfm<br/>GitHub tables, etc"]
        RemarkBreaks["RemarkBreaks<br/>Line breaks"]
    end
    
    subgraph "Rehype Plugins"
        RehypeKatex["RehypeKatex<br/>Render math"]
        RehypeHighlight["RehypeHighlight<br/>Code syntax"]
    end
    
    subgraph "Custom Components"
        PreCode["PreCode<br/>Code block wrapper"]
        CustomCode["CustomCode<br/>Collapsible code"]
        Mermaid["Mermaid<br/>Diagram renderer"]
        HTMLPreview["HTMLPreview<br/>Live HTML preview"]
    end
    
    Input --> Escape
    Escape --> Wrap
    Wrap --> ReactMarkdown
    
    ReactMarkdown --> RemarkMath
    ReactMarkdown --> RemarkGfm
    ReactMarkdown --> RemarkBreaks
    ReactMarkdown --> RehypeKatex
    ReactMarkdown --> RehypeHighlight
    
    ReactMarkdown --> PreCode
    ReactMarkdown --> CustomCode
    PreCode --> Mermaid
    PreCode --> HTMLPreview
```

**Markdown Processing**

The `Markdown` rendering logic in `app/components/markdown.tsx` processes content through several stages:

1. **Bracket escaping** ([app/components/markdown.tsx:231-247]()): Converts LaTeX-style `\[...\]` and `\(...\)` delimiters to standard `$$...$$` and `$...$` for KaTeX processing.
2. **HTML detection** ([app/components/markdown.tsx:249-268]()): Automatically wraps HTML content in code blocks if it detects `<!DOCTYPE html>` or `<svg` patterns.
3. **ReactMarkdown rendering**: Parses and renders markdown with specialized plugins:
   - `RemarkMath`, `RemarkGfm`, `RemarkBreaks` ([app/components/markdown.tsx:3-6]()).
   - `RehypeKatex`, `RehypeHighlight` ([app/components/markdown.tsx:5-7]()).

**Custom Components**

- **`PreCode`** ([app/components/markdown.tsx:74-174]()): Wraps code blocks, adds copy button, and detects Mermaid diagrams ([app/components/markdown.tsx:85-88]()) or HTML previews ([app/components/markdown.tsx:89-99]()).
- **`CustomCode`** ([app/components/markdown.tsx:176-229]()): Makes code blocks collapsible when height exceeds 400px ([app/components/markdown.tsx:190]()).
- **`Mermaid`** ([app/components/markdown.tsx:28-72]()): Renders Mermaid diagrams using the `mermaid` library ([app/components/markdown.tsx:34-43]()).

**Sources**: [app/components/markdown.tsx:1-353](), [package.json:50-53]()

---

## Theme System

NextChat implements a CSS variable-based theme system with light, dark, and auto modes.

**Theme Application**

The `useSwitchTheme` hook ([app/components/home.tsx:85-114]()) manages theme application:
1. Removes existing theme classes ([app/components/home.tsx:89-90]()).
2. Applies `light` or `dark` class to `document.body` based on `config.theme` ([app/components/home.tsx:92-96]()).
3. Updates `<meta name="theme-color">` tags for both light and dark media queries ([app/components/home.tsx:98-112]()).

**CSS Variables**

Themes are defined using CSS custom properties in `app/styles/globals.scss` ([app/styles/globals.scss:4-45]()):

| Variable | Light Mode | Dark Mode |
|----------|------------|-----------|
| `--white` | `white` | `rgb(30, 30, 30)` |
| `--black` | `rgb(48, 48, 48)` | `rgb(187, 187, 187)` |
| `--gray` | `rgb(250, 250, 250)` | `rgb(21, 21, 21)` |
| `--primary` | `rgb(29, 147, 171)` | `rgb(29, 147, 171)` |
| `--second` | `rgb(231, 248, 255)` | `rgb(27, 38, 42)` |

The `:root` selector defaults to light mode ([app/styles/globals.scss:59-60]()), while `@media (prefers-color-scheme: dark)` applies dark mode by default ([app/styles/globals.scss:84-88]()).

**Sources**: [app/components/home.tsx:85-114](), [app/styles/globals.scss:4-88]()

---

## Build System Integration

The application supports three build modes configured via environment variables in `package.json` ([package.json:5-22]()).

**Build Scripts**

| Script | Purpose | Environment Variables |
|--------|---------|----------------------|
| `dev` | Local development | `next dev` |
| `build` | Standard Next.js build | `BUILD_MODE=standalone` |
| `export` | Static export | `BUILD_MODE=export BUILD_APP=1` |
| `app:build` | Desktop app production | `yarn tauri build` |

**Build Mode Effects**

The `BUILD_MODE` variable affects font loading ([app/components/home.tsx:141-142]()) and output type. Standalone mode is used for server-side deployments (e.g., Docker, Vercel), while export mode generates a static site for Tauri or static hosting.

**Mask Build Step**

A pre-build script `yarn mask` ([package.json:6]()) compiles mask templates. The `dev` script uses a watcher to rebuild masks on changes ([package.json:7-8]()).

**Sources**: [package.json:5-22](), [app/components/home.tsx:137-150](), [next.config.mjs:3-36]()

---


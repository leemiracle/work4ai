<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 7 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.ts](next.config.ts)
- [src/app/core/layout.tsx](src/app/core/layout.tsx)
- [src/app/core/main/editor/markdown/search-navigation.ts](src/app/core/main/editor/markdown/search-navigation.ts)
- [src/app/core/main/page.tsx](src/app/core/main/page.tsx)
- [src/app/globals.css](src/app/globals.css)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/app-sidebar.tsx](src/components/app-sidebar.tsx)
- [src/components/search-dialog.tsx](src/components/search-dialog.tsx)
- [src/components/title-bar.tsx](src/components/title-bar.tsx)
- [src/components/ui/dialog.tsx](src/components/ui/dialog.tsx)
- [src/stores/sidebar.ts](src/stores/sidebar.ts)

</details>



## Purpose and Scope

This document provides an overview of NoteGen's user interface architecture, including the layout system, navigation patterns, and cross-platform UI considerations. It covers the structural organization of UI components and how they interact with the application state.

For detailed information about specific UI subsystems, see:
- [Navigation and Layout](#7.1) for sidebar navigation, resizable panels, and layout persistence.
- [Theming and Styling](#7.2) for the design system and styling architecture.
- [Keyboard Shortcuts](#7.3) for global and local keyboard shortcuts.

For state management details that drive the UI, see [State Management](#2.3).

---

## UI Architecture Overview

NoteGen's user interface is built using a **Tauri + Next.js** architecture, combining React components on the frontend with native OS integrations through the Tauri backend. The UI follows a desktop-first design with cross-platform support for macOS, Windows, Linux, and mobile platforms (Android/iOS).

### Component Hierarchy Diagram

```mermaid
graph TB
    TauriApp["Tauri Application Shell"]
    RootLayout["RootLayout<br/>(app/core/layout.tsx)"]
    TitleBar["TitleBar Component<br/>(title-bar.tsx)"]
    AppSidebar["AppSidebar Component<br/>(app-sidebar.tsx)"]
    MainPage["Main Page Layout<br/>(core/main/page.tsx)"]
    
    subgraph "Resizable Panel System (ResizablePanelGroup)"
        LeftPanel["LeftSidebar<br/>(File Tree + Tags)"]
        CenterPanel["EditorLayout<br/>(Markdown Editor)"]
        RightPanel["Chat<br/>(AI Chat Interface)"]
    end
    
    subgraph "State Management"
        SidebarStore["useSidebarStore<br/>(sidebar.ts)"]
        ArticleStore["useArticleStore"]
        SettingStore["useSettingStore"]
    end
    
    subgraph "UI Component Library"
        ShadcnUI["Shadcn/Radix UI<br/>(Sidebar, ResizablePanel, Dialog, etc.)"]
    end
    
    TauriApp --> RootLayout
    RootLayout --> TitleBar
    RootLayout --> AppSidebar
    RootLayout --> MainPage
    
    MainPage --> LeftPanel
    MainPage --> CenterPanel
    MainPage --> RightPanel
    
    TitleBar --> SidebarStore
    AppSidebar --> SidebarStore
    MainPage --> SidebarStore
    MainPage --> ArticleStore
    TitleBar --> SettingStore
    
    LeftPanel --> ShadcnUI
    CenterPanel --> ShadcnUI
    RightPanel --> ShadcnUI
```

**Sources:** [src/components/title-bar.tsx:1-371](), [src/components/app-sidebar.tsx:1-140](), [src/app/core/main/page.tsx:1-255](), [src/stores/sidebar.ts:1-170](), [src/app/core/layout.tsx:30-185]()

### Platform Detection

The application detects the platform at runtime to adjust UI behavior and layout. Desktop platforms receive a custom title bar, while mobile platforms use native controls.

**Platform Detection Flow:**

```mermaid
graph LR
    AppStart["Application Start"]
    PlatformCheck{"Platform Detection<br/>platform()"}
    
    MacOS["macOS<br/>currentPlatform = 'macos'"]
    Windows["Windows<br/>currentPlatform = 'windows'"]
    Linux["Linux<br/>currentPlatform = 'linux'"]
    Mobile["Mobile<br/>isMobile = true"]
    
    MacOSUI["Red-Green-Yellow Buttons<br/>70px Left-side padding"]
    WindowsUI["Min/Max/Close Buttons<br/>Right-side controls"]
    MobileUI["TitleBar returns null<br/>Native Controls"]
    
    AppStart --> PlatformCheck
    PlatformCheck -->|"platform() === 'macos'"| MacOS
    PlatformCheck -->|"platform() === 'windows'"| Windows
    PlatformCheck -->|"platform() === 'linux'"| Linux
    PlatformCheck -->|"isMobileDevice()"| Mobile
    
    MacOS --> MacOSUI
    Windows --> WindowsUI
    Linux --> LinuxUI
    Mobile --> MobileUI
```

The platform detection occurs in `TitleBar` [src/components/title-bar.tsx:118-134]() and determines:
- Window control button positioning (left for macOS, right for Windows/Linux).
- Drag region layout and padding (macOS requires space for traffic light buttons) [src/components/title-bar.tsx:181-188]().
- Whether to display the title bar at all (it returns `null` on mobile) [src/components/title-bar.tsx:166-168]().

**Sources:** [src/components/title-bar.tsx:118-134](), [src/components/title-bar.tsx:166-188]()

---

## Layout System

The main application layout uses a **three-panel resizable system** built with the `ResizablePanel` components from Shadcn/Radix UI. Users can dynamically show/hide and resize each panel, with layout preferences persisted.

### Three-Panel Layout Architecture

```mermaid
graph TB
    ResizablePanelGroup["ResizablePanelGroup<br/>(direction: horizontal)"]
    
    subgraph LeftPanelSection["Left Panel"]
        LeftPanel["ResizablePanel<br/>ref: leftPanelRef"]
        LeftContent["LeftSidebar<br/>(Files/Notes)"]
    end
    
    subgraph CenterPanelSection["Center Panel"]
        CenterPanel["ResizablePanel<br/>ref: centerPanelRef"]
        CenterContent["EditorLayout<br/>(Markdown Editor)"]
    end
    
    subgraph RightPanelSection["Right Panel"]
        RightPanel["ResizablePanel<br/>ref: rightPanelRef"]
        RightContent["Chat<br/>(AI Interface)"]
    end
    
    HandleLC["ResizableHandle<br/>(left-center)"]
    HandleCR["ResizableHandle<br/>(center-right)"]
    
    ResizablePanelGroup --> LeftPanel
    LeftPanel --> LeftContent
    ResizablePanelGroup --> HandleLC
    ResizablePanelGroup --> CenterPanel
    CenterPanel --> CenterContent
    ResizablePanelGroup --> HandleCR
    ResizablePanelGroup --> RightPanel
    RightPanel --> RightContent
```

**Sources:** [src/app/core/main/page.tsx:158-234]()

### Panel Visibility and Persistence

Panel visibility is managed by `useSidebarStore`. The system enforces logic to prevent "empty" states, such as preventing the closure of the last visible panel [src/stores/sidebar.ts:71-78]().

Layout configurations (panel sizes) are persisted to **localStorage** with a key pattern based on the current combination of visible panels (the `layoutKey`) [src/app/core/main/page.tsx:151-155]().

| Panel | Store Property | Minimum Size Logic |
|-------|---------------|-------------------|
| Left Sidebar | `leftSidebarVisible` | `Math.min(minSidebarPercent, 40)` |
| Center Panel | `centerPanelVisible` | `Math.min(minEditorPercent, 50)` |
| Right Sidebar | `rightSidebarVisible` | `Math.min(minSidebarPercent, 40)` |

**Sources:** [src/app/core/main/page.tsx:83-89](), [src/app/core/main/page.tsx:151-155](), [src/stores/sidebar.ts:68-137]()

---

## Navigation Components

### Application Sidebar

The `AppSidebar` component provides the primary navigation interface on the left edge. It uses Shadcn's `Sidebar` and dynamically displays items like "Write", "Search", and "GitHub Image Hosting" (if configured) [src/components/app-sidebar.tsx:31-56]().

The **Search** item is unique; clicking it triggers an `onSearchClick` callback to open the `SearchDialog` instead of navigating to a new page [src/components/app-sidebar.tsx:58-63]().

**Sources:** [src/components/app-sidebar.tsx:31-63]()

### Title Bar and Recording Toolbar

The `TitleBar` integrates window controls with a **Recording Toolbar**. This toolbar is a reorderable list of mark creation tools (Text, Audio, Image, etc.) using `@dnd-kit/sortable` [src/components/title-bar.tsx:192-216]().

**Toolbar Items:**
- `ControlText`: Text mark creation [src/components/title-bar.tsx:209]().
- `ControlRecording`: Audio recording [src/components/title-bar.tsx:211]().
- `ControlScan`: OCR/Scan functionality [src/components/title-bar.tsx:213]().
- ...and others for Images, Links, Files, and Todos.

**Sources:** [src/components/title-bar.tsx:192-216](), [src/components/title-bar.tsx:206-226]()

### Global Search Dialog

The `SearchDialog` provides a unified search interface for both articles and records. It uses fuzzy search logic via `search` utility [src/components/search-dialog.tsx:177-179]() and provides filters for "all", "record", and "article" [src/components/search-dialog.tsx:36]().

**Sources:** [src/components/search-dialog.tsx:31-221]()

---

## Styling and Global UI State

### Theming and Scaling

The UI supports a `ThemeProvider` for light/dark modes [src/app/core/layout.tsx:164-169]() and custom theme colors applied via `applyThemeColors` [src/app/core/layout.tsx:103-105]().

Global UI scaling is achieved by modifying the root font size based on the `uiScale` setting [src/app/core/layout.tsx:96-100]():
```typescript
document.documentElement.style.fontSize = `${uiScale}%`
```

### Global CSS and Variables

NoteGen uses Tailwind CSS with a custom `@theme` block in `globals.css` to map Shadcn/Radix UI variables (e.g., `--background`, `--primary`) to Tailwind utility classes [src/app/globals.css:12-35]().

**Sources:** [src/app/core/layout.tsx:96-105](), [src/app/globals.css:12-35]()

---


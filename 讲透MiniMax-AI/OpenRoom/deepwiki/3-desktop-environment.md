<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 3 Desktop Environment · fetched 2026-12-14 -->

# Desktop Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/components/Shell/index.module.scss](apps/webuiapps/src/components/Shell/index.module.scss)
- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)

</details>



The Desktop Environment provides the primary user interface for OpenRoom, simulating a desktop operating system with app icons, window management, and system controls. Implemented as the `Shell` component, it serves as the container for all visual elements including the desktop area, application windows, chat interface, and system controls.

This document covers the visual desktop simulation layer. For window lifecycle management, see [Window Management](#3.2). For communication between the desktop and AI agent, see [Event System](#3.3). For the chat interface that overlays the desktop, see [Chat Interface and AI Interaction](#4).

---

## Component Architecture

The Shell component serves as the root container for the entire desktop environment, orchestrating multiple subsystems into a cohesive interface.

### Shell Component Structure

```mermaid
graph TB
    Shell["Shell Component<br/>(index.tsx)"]
    Desktop["Desktop Area<br/>(.desktop)"]
    IconGrid["Icon Grid<br/>(.iconGrid)"]
    AppIcons["App Icons<br/>DESKTOP_APPS"]
    Windows["App Windows<br/>AppWindow[]"]
    ChatPanel["ChatPanel<br/>(always mounted)"]
    BottomBar["Bottom Bar<br/>(.bottomBar)"]
    VideoPIP["Video PIP<br/>(.videoPip)"]
    
    Shell --> Desktop
    Shell --> Windows
    Shell --> ChatPanel
    Shell --> BottomBar
    Shell --> VideoPIP
    
    Desktop --> IconGrid
    IconGrid --> AppIcons
    
    BottomBar --> WallpaperBtn["Wallpaper Toggle<br/>(Video/VideoOff)"]
    BottomBar --> LangBtn["Language Toggle<br/>(EN/ZH)"]
    BottomBar --> ReportBtn["Report Toggle<br/>(Radio)"]
    BottomBar --> ChatBtn["Chat Toggle<br/>(MessageCircle)"]
```

**Shell Component Responsibilities:**

| Responsibility | Implementation |
|---------------|----------------|
| Background rendering | Static or video wallpaper via CSS `backgroundImage` |
| Desktop icon display | Grid of clickable app icons from `getDesktopApps()` |
| Window orchestration | Renders `AppWindow` components for each open window |
| Chat panel mounting | Always-mounted `ChatPanel` with visibility toggle |
| System controls | Bottom bar with wallpaper, language, reporting, chat toggles |
| Video PIP management | Draggable picture-in-picture video overlay |

Sources: [apps/webuiapps/src/components/Shell/index.tsx:70-255]()

---

## State Management

The Shell component maintains several pieces of local state to control the desktop environment's appearance and behavior.

### State Variables and Hooks

```mermaid
graph LR
    subgraph "State Variables"
        chatOpen["chatOpen<br/>(boolean)<br/>default: true"]
        reportEnabled["reportEnabled<br/>(boolean)<br/>default: true"]
        lang["lang<br/>('en' | 'zh')<br/>default: 'en'"]
        liveWallpaper["liveWallpaper<br/>(boolean)<br/>default: false"]
        wallpaper["wallpaper<br/>(string)<br/>default: VIDEO_WALLPAPER"]
        pipPos["pipPos<br/>({x, y} | null)<br/>calculated on mount"]
    end
    
    subgraph "External State"
        useWindows["useWindows()<br/>useSyncExternalStore"]
        windowManager["windowManager<br/>(subscribe, getWindows)"]
    end
    
    useWindows --> windowManager
    windowManager --> WindowsArray["windows: WindowState[]"]
```

**State Synchronization:**

The Shell uses `useSyncExternalStore` to subscribe to window state changes from the window manager:

```typescript
function useWindows() {
  return useSyncExternalStore(subscribe, getWindows);
}
```

This pattern ensures the Shell re-renders whenever windows are opened, closed, or modified, keeping the UI synchronized with the window manager's state. See [Window Management](#3.2) for details on the `windowManager` module.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:30-32](), [apps/webuiapps/src/components/Shell/index.tsx:70-83]()

---

## Desktop Area and App Icons

The desktop area displays a grid of application icons that users can double-click to launch applications.

### App Icon System

```mermaid
graph TB
    getDesktopApps["getDesktopApps()<br/>from appRegistry"]
    DESKTOP_APPS["DESKTOP_APPS<br/>Array<AppConfig & IconComp>"]
    ICON_MAP["ICON_MAP<br/>Record<string, LucideIcon>"]
    
    getDesktopApps --> AppConfigs["AppConfig[]<br/>{appId, icon, displayName, color}"]
    AppConfigs --> MapIcons["Map icon names<br/>to components"]
    ICON_MAP --> MapIcons
    MapIcons --> DESKTOP_APPS
    
    DESKTOP_APPS --> Render["Render icon grid"]
    
    Render --> IconButton["<button className='appIcon'><br/>onDoubleClick handler"]
    IconButton --> IconCircle["<div className='iconCircle'><br/>colored border & background"]
    IconButton --> IconLabel["<span className='iconLabel'><br/>displayName"]
    
    IconCircle --> LucideIcon["<IconComp size={24}/>"]
```

**Icon Mapping Process:**

The Shell maps string icon names from the app registry to Lucide React components:

| Icon Name | Component | Common Apps |
|-----------|-----------|-------------|
| `Twitter` | `Twitter` | Social media apps |
| `Music` | `Music` | Music player |
| `BookOpen` | `BookOpen` | Diary, reading apps |
| `Image` | `Image` | Gallery apps |
| `Mail` | `Mail` | Email apps |
| `Circle` | `Circle` | Default/fallback |

**Double-Click Interaction:**

When a user double-clicks an app icon:

1. `openWindow(app.appId)` is called to create a window
2. `reportUserOsAction('OPEN_APP', { app_id: String(app.appId) })` reports the action to the AI agent

Sources: [apps/webuiapps/src/components/Shell/index.tsx:34-53](), [apps/webuiapps/src/components/Shell/index.tsx:183-202]()

### Desktop Layout

The desktop uses CSS Grid for icon layout with vertical wrapping:

```
┌─────────────────────────────────────┐
│ ┌──┐  ┌──┐  ┌──┐                   │
│ │ 1│  │ 5│  │ 9│ ...               │
│ └──┘  └──┘  └──┘                   │
│ ┌──┐  ┌──┐  ┌──┐                   │
│ │ 2│  │ 6│  │10│ ...               │
│ └──┘  └──┘  └──┘                   │
│ ┌──┐  ┌──┐  ┌──┐                   │
│ │ 3│  │ 7│  │11│ ...               │
│ └──┘  └──┘  └──┘                   │
│ ┌──┐  ┌──┐                         │
│ │ 4│  │ 8│  ...                    │
│ └──┘  └──┘                         │
└─────────────────────────────────────┘
```

The `.iconGrid` class uses `flex-direction: column` with `flex-wrap: wrap` to create vertical columns that wrap horizontally.

Sources: [apps/webuiapps/src/components/Shell/index.module.scss:94-101](), [apps/webuiapps/src/components/Shell/index.module.scss:103-125]()

---

## Bottom Bar Controls

The bottom bar provides system-level controls positioned at the bottom center of the screen.

### Bottom Bar Component Diagram

```mermaid
graph LR
    BottomBar["bottomBar<br/>(fixed position)"]
    
    BottomBar --> WallpaperToggle["barBtn liveOn/liveOff<br/>Video/VideoOff icon<br/>toggles liveWallpaper state"]
    BottomBar --> LangToggle["barBtn langBtn<br/>EN/ZH text<br/>toggles i18next language"]
    BottomBar --> ReportToggle["barBtn reportOn/reportOff<br/>Radio icon with pulse<br/>toggles setReportUserActions()"]
    BottomBar --> ChatToggle["barBtn chatBtn<br/>MessageCircle icon<br/>toggles chatOpen state"]
```

### Control Button Details

| Button | State | Visual Indicator | Action |
|--------|-------|------------------|--------|
| **Wallpaper** | ON | Purple background, `Video` icon | Shows video PIP |
| **Wallpaper** | OFF | Gray, `VideoOff` icon | Hides video PIP |
| **Language** | EN | Yellow background, "EN" text | Switches to Chinese |
| **Language** | ZH | Yellow background, "ZH" text | Switches to English |
| **Reporting** | ON | Blue background, pulsing `Radio` icon | User actions sent to agent |
| **Reporting** | OFF | Gray, static `Radio` icon | User actions not reported |
| **Chat** | — | Yellow background, `MessageCircle` icon | Toggles chat panel visibility |

**Dynamic Positioning:**

The bottom bar shifts left when the chat panel is open to remain centered relative to the visible desktop area:

```scss
.bottomBar {
  transform: translateX(-50%);  /* Default: centered */
  
  &.chatOpen {
    transform: translateX(calc(-50% - 160px));  /* Shift left by half of chat width */
  }
}
```

Sources: [apps/webuiapps/src/components/Shell/index.tsx:214-250](), [apps/webuiapps/src/components/Shell/index.module.scss:155-246]()

### Language Toggle Implementation

The language toggle uses i18next for internationalization:

```typescript
const handleToggleLang = useCallback(() => {
  setLang((prev) => {
    const next = prev === 'en' ? 'zh' : 'en';
    i18next.changeLanguage(next);
    return next;
  });
}, []);
```

This updates both local state and the i18next language, triggering re-renders of all translated components.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:135-141]()

### User Action Reporting Toggle

The reporting toggle controls whether user interactions are sent to the AI agent:

```typescript
const handleToggleReport = useCallback(() => {
  setReportEnabled((prev) => {
    const next = !prev;
    setReportUserActions(next);  // Global flag from @/lib
    return next;
  });
}, []);
```

When enabled, the `Radio` icon pulses via CSS animation to indicate active monitoring.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:127-133](), [apps/webuiapps/src/components/Shell/index.module.scss:206-215](), [apps/webuiapps/src/components/Shell/index.module.scss:248-256]()

---

## Video PIP System

The Video PIP (Picture-in-Picture) provides a draggable overlay for displaying live video wallpapers.

### PIP Architecture

```mermaid
graph TB
    WallpaperState["wallpaper state<br/>(string URL)"]
    LiveState["liveWallpaper state<br/>(boolean)"]
    
    WallpaperState --> CheckVideo["isVideoUrl()<br/>Check file extension"]
    CheckVideo --> IsVideo{".mp4, .webm,<br/>.mov, .ogg?"}
    
    IsVideo -->|Yes| VideoBranch["Video wallpaper"]
    IsVideo -->|No| StaticBranch["Static image"]
    
    VideoBranch --> BgImage["backgroundImage:<br/>STATIC_WALLPAPER"]
    StaticBranch --> BgImage2["backgroundImage:<br/>wallpaper URL"]
    
    LiveState --> ShowPIP{"liveWallpaper<br/>&& isVideo?"}
    ShowPIP -->|Yes| RenderPIP["Render .videoPip<br/><video> element"]
    ShowPIP -->|No| NoPIP["No PIP shown"]
    
    RenderPIP --> VideoElement["<video src={wallpaper}<br/>autoPlay loop muted>"]
    RenderPIP --> CloseBtn["Close button<br/>sets liveWallpaper=false"]
    RenderPIP --> DragHandler["Mouse drag handler<br/>updates pipPos"]
```

**Wallpaper URL Constants:**

- `VIDEO_WALLPAPER`: Default video URL from CDN (`.mp4` file)
- `STATIC_WALLPAPER`: Fallback static image for background when video is playing in PIP

When a video wallpaper is selected:
1. Background shows `STATIC_WALLPAPER` (static image)
2. If `liveWallpaper` is true, video plays in draggable PIP overlay
3. If `liveWallpaper` is false, video is hidden (only static background visible)

Sources: [apps/webuiapps/src/components/Shell/index.tsx:55-68](), [apps/webuiapps/src/components/Shell/index.tsx:85-86]()

### PIP Drag Behavior

The PIP window is draggable with position clamping to keep it within viewport bounds:

```mermaid
sequenceDiagram
    participant User
    participant PIP as "PIP Element"
    participant Handler as "handlePipMouseDown"
    participant State as "pipPos state"
    
    User->>PIP: mousedown (not on button)
    PIP->>Handler: e.clientX, e.clientY
    Handler->>Handler: Store dragRef<br/>{startX, startY, origX, origY}
    Handler->>Window: addEventListener('mousemove')
    
    loop While dragging
        User->>Window: mousemove
        Window->>Handler: Calculate dx, dy
        Handler->>Handler: Clamp to viewport<br/>x: [0, width-PIP_W]<br/>y: [0, height-PIP_H]
        Handler->>State: setPipPos({x, y})
        State->>PIP: Update style.left, style.top
    end
    
    User->>Window: mouseup
    Window->>Handler: Clear dragRef
    Handler->>Window: removeEventListener
```

**Position Initialization:**

On mount, the PIP is positioned above the bottom bar:

```typescript
useEffect(() => {
  if (!pipPos && barRef.current) {
    const bar = barRef.current.getBoundingClientRect();
    const barCenterX = bar.left + bar.width / 2;
    setPipPos({
      x: barCenterX - PIP_W / 2,  // Center horizontally above bar
      y: bar.top - PIP_H - 16,    // Position above bar with 16px gap
    });
  }
}, [pipPos]);
```

Sources: [apps/webuiapps/src/components/Shell/index.tsx:88-125](), [apps/webuiapps/src/components/Shell/index.tsx:166-178]()

---

## Wallpaper Management

The Shell supports both static image and video wallpapers, with dynamic updates via OS events.

### Wallpaper System Flow

```mermaid
graph TB
    OSEvent["OS Event System<br/>onOSEvent()"]
    EventListener["useEffect listener<br/>(line 148-154)"]
    
    OSEvent --> EventListener
    EventListener --> CheckType{event.type === 'SET_WALLPAPER'?}
    CheckType -->|Yes| UpdateState["setWallpaper(event.wallpaper_url)"]
    CheckType -->|No| Ignore["Ignore event"]
    
    UpdateState --> WallpaperState["wallpaper state"]
    WallpaperState --> IsVideoCheck["isVideoUrl(wallpaper)"]
    
    IsVideoCheck -->|Video| VideoPath["showVideo = true<br/>bgWallpaper = STATIC_WALLPAPER"]
    IsVideoCheck -->|Image| ImagePath["showVideo = false<br/>bgWallpaper = wallpaper"]
    
    VideoPath --> RenderBg["Render background<br/>+ optional PIP"]
    ImagePath --> RenderBg
```

**OS Event Integration:**

The Shell subscribes to OS events to receive wallpaper change commands from the AI agent:

```typescript
useEffect(() => {
  return onOSEvent((event) => {
    if (event.type === 'SET_WALLPAPER' && typeof event.wallpaper_url === 'string') {
      setWallpaper(event.wallpaper_url);
    }
  });
}, []);
```

This allows the AI agent to change the desktop wallpaper by emitting `SET_WALLPAPER` events, enabling dynamic theming based on conversation context or story progression.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:147-154](), [apps/webuiapps/src/components/Shell/index.tsx:61-68]()

---

## Window and Chat Integration

The Shell orchestrates the rendering of application windows and the chat panel.

### Component Rendering Order

```mermaid
graph TB
    Shell["Shell render"]
    
    Shell --> Layer1["Layer 1 (z-index: 1)<br/>Desktop background + icons"]
    Shell --> Layer2["Layer 2 (z-index: varies)<br/>AppWindow components"]
    Shell --> Layer3["Layer 3 (z-index: 10000)<br/>ChatPanel"]
    Shell --> Layer4["Layer 4 (z-index: 10001)<br/>Video PIP"]
    Shell --> Layer5["Layer 5 (z-index: 9999)<br/>Bottom Bar"]
    
    subgraph "AppWindow Rendering"
        WindowsLoop["windows.map(win => <AppWindow>)"]
        WindowsArray["windows from useWindows()"]
        WindowsArray --> WindowsLoop
    end
    
    subgraph "ChatPanel Mounting"
        ChatMount["ChatPanel always mounted"]
        ChatVisible["visible={chatOpen} prop"]
        ChatMount --> ChatVisible
    end
    
    Layer2 --> WindowsLoop
    Layer3 --> ChatMount
```

**Window Rendering:**

The Shell renders all open windows from the window manager:

```typescript
{windows.map((win) => (
  <AppWindow key={win.appId} win={win} />
))}
```

Each `AppWindow` receives a `WindowState` object containing the app configuration and window metadata.

**ChatPanel Persistence:**

The ChatPanel is always mounted but visibility is controlled via props:

```typescript
<ChatPanel onClose={() => setChatOpen(false)} visible={chatOpen} />
```

This preserves chat history and state even when the panel is hidden, preventing data loss when toggling the chat interface.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:206-212]()

---

## Initialization and Lifecycle

The Shell performs initialization tasks on mount to prepare the desktop environment.

### Mount Sequence

```mermaid
sequenceDiagram
    participant React
    participant Shell
    participant seedMetaFiles
    participant onOSEvent
    participant useWindows
    
    React->>Shell: Mount component
    Shell->>useWindows: Subscribe to window state
    useWindows->>Shell: Return initial windows[]
    
    Shell->>seedMetaFiles: useEffect (line 143-145)
    Note over seedMetaFiles: Initialize meta files<br/>for desktop simulation
    
    Shell->>onOSEvent: useEffect (line 148-154)
    Note over onOSEvent: Subscribe to OS events<br/>(wallpaper changes, etc.)
    
    Shell->>Shell: Initialize pipPos<br/>useEffect (line 91-100)
    Note over Shell: Position PIP above bottom bar
    
    Shell->>React: Render complete
```

**Meta Files Seeding:**

The `seedMetaFiles()` call initializes system files required for the desktop simulation:

```typescript
useEffect(() => {
  seedMetaFiles();
}, []);
```

This runs once on mount to ensure necessary configuration and metadata files exist.

Sources: [apps/webuiapps/src/components/Shell/index.tsx:143-145](), [apps/webuiapps/src/components/Shell/index.tsx:91-100](), [apps/webuiapps/src/components/Shell/index.tsx:147-154]()

---

## Visual Design and Styling

The Shell uses a layered visual design with glassmorphism effects and gradient overlays.

### Background Rendering

The desktop background uses a multi-layer approach:

1. **Base layer**: CSS `backgroundImage` set to wallpaper URL
2. **Gradient overlay**: `.desktop` element with gradient from dark edges to transparent center
3. **Icons layer**: App icons rendered on top of gradient

**Gradient Configuration:**

```scss
background: linear-gradient(
  to right,
  rgba(0, 0, 0, 0.7) 0%,      // Dark left edge
  rgba(0, 0, 0, 0.3) 14%,
  rgba(0, 0, 0, 0.05) 35%,    // Nearly transparent center
  rgba(0, 0, 0, 0.05) 70%,
  rgba(0, 0, 0, 0.3) 90%,
  rgba(0, 0, 0, 0.65) 100%    // Dark right edge
);
```

This creates a subtle vignette effect that makes icons more readable against varying wallpaper colors.

Sources: [apps/webuiapps/src/components/Shell/index.module.scss:73-92]()

### Glassmorphism Effects

UI elements use backdrop blur and semi-transparent backgrounds:

| Element | Background | Backdrop Blur | Border |
|---------|-----------|---------------|--------|
| Bottom bar | `rgba(0, 0, 0, 0.45)` | `blur(16px)` | `rgba(255, 255, 255, 0.1)` |
| App icon circles | `rgba(0, 0, 0, 0.45)` | `blur(16px)` | Color-coded per app |
| Video PIP | `#000` (video background) | None | `rgba(255, 255, 255, 0.12)` |
| PIP close button | `rgba(0, 0, 0, 0.5)` | `blur(8px)` | None |

Sources: [apps/webuiapps/src/components/Shell/index.module.scss:155-176](), [apps/webuiapps/src/components/Shell/index.module.scss:127-138](), [apps/webuiapps/src/components/Shell/index.module.scss:11-43](), [apps/webuiapps/src/components/Shell/index.module.scss:45-71]()

---

## Summary

The Desktop Environment (Shell component) provides the foundational interface layer for OpenRoom, implementing:

- **Desktop simulation** with icon grid and dynamic wallpapers
- **Window orchestration** for application rendering
- **System controls** via bottom bar (wallpaper, language, reporting, chat)
- **Video PIP** for live wallpaper display with drag support
- **Event integration** for AI agent-driven desktop changes
- **Persistent chat mounting** to preserve conversation state

The Shell coordinates multiple subsystems—window management, chat interface, app registry, and OS events—into a cohesive desktop experience that the AI agent can observe and manipulate.

---


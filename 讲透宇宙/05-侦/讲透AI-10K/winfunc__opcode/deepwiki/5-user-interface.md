<!-- source: DeepWiki mcp.deepwiki.com · repo winfunc/opcode · page 5 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src/assets/fonts/inter/Inter.ttf](src/assets/fonts/inter/Inter.ttf)
- [src/assets/shimmer.css](src/assets/shimmer.css)
- [src/components/CustomTitlebar.tsx](src/components/CustomTitlebar.tsx)
- [src/components/StartupIntro.tsx](src/components/StartupIntro.tsx)
- [src/components/TabManager.tsx](src/components/TabManager.tsx)
- [src/components/ui/tooltip-modern.tsx](src/components/ui/tooltip-modern.tsx)
- [src/styles.css](src/styles.css)

</details>



This document covers the user interface layer of the opcode application, including the component architecture, styling system, and interactive elements that make up the desktop GUI. This includes the React-based frontend components, theme management, and visual design patterns.

For information about the underlying application structure and navigation flow, see [Application Structure](#5.1). For details about tool widgets and message rendering systems, see [Tool Widgets and Message Rendering](#5.2). For styling implementation details, see [Styling and Theming](#5.3).

## UI Architecture Overview

The opcode application uses a Tauri-based architecture with React and TypeScript powering the frontend interface. The UI is designed as a native desktop application with custom window decorations, tab management, and a sophisticated theming system.

### UI Component Hierarchy

```mermaid
graph TD
    App["App.tsx"] --> CustomTitlebar["CustomTitlebar"]
    App --> TabManager["TabManager"] 
    App --> StartupIntro["StartupIntro"]
    
    CustomTitlebar --> TooltipProvider["TooltipProvider"]
    CustomTitlebar --> WindowControls["macOS Window Controls"]
    CustomTitlebar --> NavigationButtons["Navigation Buttons"]
    
    TabManager --> TabItem["TabItem[]"]
    TabManager --> Reorder["Reorder.Group"]
    TabManager --> ScrollButtons["Scroll Controls"]
    
    TabItem --> TabIcon["Tab Icons"]
    TabItem --> StatusIndicators["Status Indicators"] 
    TabItem --> CloseButton["Close Button"]
    
    StartupIntro --> BrandText["BrandText"]
    StartupIntro --> MotionDiv["Framer Motion"]
    
    subgraph "Theme System"
        ThemeContext["Theme Context"]
        CSSVariables["CSS Custom Properties"]
        ThemeClasses["Theme Classes"]
    end
    
    App --> ThemeContext
    ThemeContext --> CSSVariables
    CSSVariables --> ThemeClasses
```

**Sources:** [src/components/CustomTitlebar.tsx:1-251](), [src/components/TabManager.tsx:1-410](), [src/components/StartupIntro.tsx:1-105]()

### Window Management System

The application uses a custom titlebar implementation that provides native macOS-style window controls while maintaining cross-platform compatibility through Tauri.

```mermaid
graph LR
    TitlebarDiv["titlebar div.tauri-drag"] --> TrafficLights["macOS Traffic Lights"]
    TitlebarDiv --> NavigationArea["Navigation Icons"]
    TitlebarDiv --> DropdownMenu["More Options Menu"]
    
    TrafficLights --> CloseBtn["Close Button"]
    TrafficLights --> MinimizeBtn["Minimize Button"] 
    TrafficLights --> MaximizeBtn["Maximize Button"]
    
    NavigationArea --> AgentsBtn["onAgentsClick"]
    NavigationArea --> UsageBtn["onUsageClick"]
    NavigationArea --> SettingsBtn["onSettingsClick"]
    
    DropdownMenu --> ClaudeMdBtn["onClaudeClick"]
    DropdownMenu --> McpBtn["onMCPClick"]
    DropdownMenu --> InfoBtn["onInfoClick"]
    
    CloseBtn --> getCurrentWindow["getCurrentWindow().close()"]
    MinimizeBtn --> WindowMinimize["getCurrentWindow().minimize()"]
    MaximizeBtn --> WindowMaximize["getCurrentWindow().maximize()"]
```

**Sources:** [src/components/CustomTitlebar.tsx:75-250](), [src/components/CustomTitlebar.tsx:39-73]()

## Core UI Components

### Tab Management System

The `TabManager` component provides the primary navigation interface, supporting multiple tab types, drag-and-drop reordering, and horizontal scrolling for overflow management.

| Tab Type | Icon Component | Purpose |
|----------|---------------|---------|
| `chat` | `MessageSquare` | Claude Code sessions |
| `agent` / `agents` | `Bot` | Agent management and execution |
| `projects` | `Folder` | Project workspace |
| `usage` | `BarChart` | Usage analytics dashboard |
| `settings` | `Settings` | Application configuration |
| `claude-md` | `FileText` | CLAUDE.md editor |
| `mcp` | `Server` | MCP server management |

**Sources:** [src/components/TabManager.tsx:21-46]()

### Tab State Management

```mermaid
stateDiagram-v2
    [*] --> useTabState
    useTabState --> TabContext
    TabContext --> tabs["tabs[]"]
    TabContext --> activeTabId
    
    state "Tab Operations" as TabOps {
        createChatTab --> tabs
        createProjectsTab --> tabs
        closeTab --> tabs
        switchToTab --> activeTabId
        reorderTabs --> tabs
    }
    
    TabOps --> TabManager
    TabManager --> ReorderGroup["Reorder.Group"]
    ReorderGroup --> handleReorder["handleReorder()"]
    handleReorder --> trackEvent["trackEvent.featureUsed()"]
    
    tabs --> TabItem["TabItem[]"]
    TabItem --> getIcon["getIcon()"]
    TabItem --> getStatusIcon["getStatusIcon()"]
    TabItem --> CloseHandler["handleCloseTab()"]
```

**Sources:** [src/components/TabManager.tsx:132-147](), [src/components/TabManager.tsx:250-271]()

### Visual Status System

The UI provides comprehensive visual feedback through status indicators and animations:

```mermaid
graph TD
    TabStatus["tab.status"] --> StatusIcon["getStatusIcon()"]
    StatusIcon --> Running["running: Loader2.animate-spin"]
    StatusIcon --> Error["error: AlertCircle.text-red-500"]
    StatusIcon --> Default["default: null"]
    
    TabState["tab.hasUnsavedChanges"] --> UnsavedDot["1.5px bg-primary dot"]
    
    HoverState["isHovered || isActive"] --> CloseButton["Close Button opacity"]
    CloseButton --> OpacityVisible["opacity-100"]
    CloseButton --> OpacityHidden["opacity-0"]
    
    DragState["isDragging"] --> DragStyling["bg-card border-primary/50 shadow-sm z-50"]
```

**Sources:** [src/components/TabManager.tsx:48-57](), [src/components/TabManager.tsx:94-127]()

## Styling and Theme Architecture

### CSS Custom Properties System

The application uses a comprehensive CSS custom properties system for theming, defined in the main stylesheet:

```mermaid
graph TD
    ThemeRoot["@theme root"] --> ColorSystem["Color Variables"]
    ThemeRoot --> Typography["Typography System"]
    ThemeRoot --> BorderRadius["Border Radius"]
    ThemeRoot --> Transitions["Transition Presets"]
    
    ColorSystem --> Background["--color-background"]
    ColorSystem --> Foreground["--color-foreground"] 
    ColorSystem --> Primary["--color-primary"]
    ColorSystem --> Secondary["--color-secondary"]
    ColorSystem --> Destructive["--color-destructive"]
    
    Typography --> FontSans["--font-sans: Inter"]
    Typography --> FontMono["--font-mono"]
    Typography --> FontWeights["--font-weight-*"]
    Typography --> FontSizes["--text-*"]
    
    ThemeVariants["Theme Classes"] --> ThemeLight[".theme-light"]
    ThemeVariants --> ThemeGray[".theme-gray"]
    ThemeVariants --> ThemeWhite[".theme-white"]
    ThemeVariants --> ThemeCustom[".theme-custom"]
```

**Sources:** [src/styles.css:89-167](), [src/styles.css:172-256]()

### Typography Utility Classes

The design system includes a complete typography scale with semantic utility classes:

| Class Name | Font Size | Font Weight | Use Case |
|------------|-----------|-------------|----------|
| `.text-display-1` | `--text-5xl` | `--font-weight-bold` | Large headings |
| `.text-heading-1` | `--text-3xl` | `--font-weight-semibold` | Section headers |
| `.text-body` | `--text-base` | `--font-weight-normal` | Body text |
| `.text-caption` | `--text-xs` | `--font-weight-normal` | Small text |
| `.text-button` | `--text-sm` | `--font-weight-medium` | Interactive elements |

**Sources:** [src/styles.css:348-433]()

## Animation and Effects System

### Shimmer Effects

The application includes sophisticated shimmer and animation effects for enhanced user experience:

```mermaid
graph LR
    ShimmerCSS["shimmer.css"] --> ShimmerOnce[".shimmer-once"]
    ShimmerCSS --> ShimmerHover[".shimmer-hover"]
    ShimmerCSS --> BrandText[".brand-text-shimmer"]
    ShimmerCSS --> RotatingSymbol[".rotating-symbol"]
    
    ShimmerOnce --> ShimmerText["@keyframes shimmer-text"]
    ShimmerHover --> ShimmerKeyframes["@keyframes shimmer"]
    BrandText --> ShimmerOverlay["@keyframes shimmer-overlay"]
    RotatingSymbol --> SymbolRotate["@keyframes symbol-rotate"]
    
    StartupIntro["StartupIntro"] --> BrandText
    CustomElements --> ShimmerHover
```

**Sources:** [src/assets/shimmer.css:1-206](), [src/components/StartupIntro.tsx:97-104]()

### Framer Motion Integration

The UI leverages Framer Motion for smooth animations and transitions:

```mermaid
graph TD
    FramerMotion["framer-motion"] --> MotionButton["motion.button"]
    FramerMotion --> MotionDiv["motion.div"]
    FramerMotion --> AnimatePresence["AnimatePresence"]
    FramerMotion --> ReorderGroup["Reorder.Group"]
    
    MotionButton --> WhileTap["whileTap: scale(0.97)"]
    MotionDiv --> InitialOpacity["initial: opacity: 0"]
    MotionDiv --> AnimateOpacity["animate: opacity: 1"]
    AnimatePresence --> ExitTransition["exit: opacity: 0"]
    ReorderGroup --> HandleReorder["onReorder: handleReorder"]
    
    TitlebarButtons --> MotionButton
    StartupElements --> MotionDiv
    ScrollButtons --> AnimatePresence
    TabReordering --> ReorderGroup
```

**Sources:** [src/components/CustomTitlebar.tsx:144-152](), [src/components/StartupIntro.tsx:46-88](), [src/components/TabManager.tsx:339-357]()

## Scrollbar and Interaction Design

### Custom Scrollbar Implementation

The application features elegant, minimal scrollbars that adapt to the theme:

```mermaid
graph TD
    ScrollbarSystem["Scrollbar System"] --> Firefox["Firefox: scrollbar-width: thin"]
    ScrollbarSystem --> Webkit["Webkit: ::-webkit-scrollbar"]
    
    Webkit --> GlobalScrollbar["Global: 3px width"]
    Webkit --> CodeScrollbar["Code blocks: 8px width"] 
    
    GlobalScrollbar --> ThumbColor["rgba(156, 163, 175, 0.5)"]
    GlobalScrollbar --> HoverColor["rgba(156, 163, 175, 0.6)"]
    
    CodeScrollbar --> CodeThumb["rgba(156, 163, 175, 0.4)"]
    CodeScrollbar --> CodeHover["rgba(156, 163, 175, 0.6)"]
    
    TabManager --> ScrollbarHide[".scrollbar-hide"]
    TextAreas --> ScrollbarThin[".scrollbar-thin"]
```

**Sources:** [src/styles.css:882-933](), [src/styles.css:54-86]()

### Tooltip System

Modern tooltips provide contextual information throughout the interface:

```mermaid
graph LR
    TooltipProvider["TooltipProvider"] --> TooltipSimple["TooltipSimple"]
    TooltipSimple --> TooltipTrigger["TooltipTrigger"]
    TooltipSimple --> TooltipContent["TooltipContent"]
    
    TooltipContent --> SideOffset["sideOffset: 6"]
    TooltipContent --> Animation["animate-in fade-in-0 zoom-in-95"]
    TooltipContent --> Portal["TooltipPrimitive.Portal"]
    
    CustomTitlebar --> TooltipSimple
    TabManager --> TooltipSimple
    NavigationButtons --> TooltipContent
```

**Sources:** [src/components/ui/tooltip-modern.tsx:1-70](), [src/components/CustomTitlebar.tsx:142-153]()

---


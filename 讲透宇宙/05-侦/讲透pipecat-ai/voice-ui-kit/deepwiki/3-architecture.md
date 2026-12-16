<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 3 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [package.json](package.json)
- [package/package.json](package/package.json)

</details>



This document describes the high-level architecture of the `@pipecat-ai/voice-ui-kit` library, covering the system design patterns, component organization, and integration mechanisms that enable real-time voice AI applications. The architecture encompasses the component hierarchy, data flow patterns, external service integrations, and build system configuration.

For implementation details of specific components, see [Core Components](#4). For build configuration specifics, see [Build System](#7).

## System Overview

The Voice UI Kit follows a layered architecture pattern with clear separation of concerns between presentation, business logic, and external integrations. The system is designed as a React component library that abstracts the complexity of real-time voice AI interactions.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        ConsoleTemplate["ConsoleTemplate Component"]
    end
    
    subgraph "Voice UI Kit Library"
        Templates["Template Components"]
        Panels["Panel Components"] 
        Elements["Element Components"]
        Primitives["UI Primitives"]
        ThemeProvider["ThemeProvider"]
    end
    
    subgraph "RTVI Client Layer"
        RTVIClient["RTVIClient"]
        RTVIClientProvider["RTVIClientProvider"]
        RTVIClientAudio["RTVIClientAudio"]
        Hooks["RTVI React Hooks"]
    end
    
    subgraph "Transport Layer"
        DailyTransport["DailyTransport"]
        SmallWebRTCTransport["SmallWebRTCTransport"]
    end
    
    subgraph "External Services"
        Daily["Daily.co Platform"]
        PipecatAI["Pipecat AI Service"]
        WebRTC["Small WebRTC"]
    end
    
    App --> ConsoleTemplate
    ConsoleTemplate --> Templates
    Templates --> Panels
    Panels --> Elements
    Elements --> Primitives
    
    ConsoleTemplate --> ThemeProvider
    ConsoleTemplate --> RTVIClientProvider
    RTVIClientProvider --> RTVIClient
    RTVIClient --> RTVIClientAudio
    Elements --> Hooks
    
    RTVIClient --> DailyTransport
    RTVIClient --> SmallWebRTCTransport
    DailyTransport --> Daily
    SmallWebRTCTransport --> WebRTC
    Daily --> PipecatAI
    WebRTC --> PipecatAI
```

**Sources:** [package.json:1-95](), [src/templates/Console/index.tsx:1-479]()

## Component Architecture

The component system follows a hierarchical structure organized into four distinct layers, each with specific responsibilities and clear interfaces.

### Component Hierarchy

```mermaid
graph TD
    subgraph "Template Layer"
        ConsoleTemplate["ConsoleTemplate"]
    end
    
    subgraph "Panel Layer"
        ConversationPanel["ConversationPanel"]
        InfoPanel["InfoPanel"]
        EventsPanel["EventsPanel"]
        BotAudioPanel["BotAudioPanel"]
        BotVideoPanel["BotVideoPanel"]
    end
    
    subgraph "Element Layer"
        UserAudio["UserAudio"]
        UserVideo["UserVideo"]
        AudioOutput["AudioOutput"]
        ClientStatus["ClientStatus"]
        SessionInfo["SessionInfo"]
        Conversation["Conversation"]
        Metrics["Metrics"]
        ConnectButton["ConnectButton"]
        PipecatLogo["PipecatLogo"]
    end
    
    subgraph "UI Primitives"
        Panel["Panel"]
        Button["Button"]
        Tabs["Tabs"]
        Popover["Popover"]
        ResizablePanel["ResizablePanel"]
        Select["Select"]
        DropdownMenu["DropdownMenu"]
    end
    
    subgraph "Theme System"
        ThemeProvider["ThemeProvider"]
        ThemeModeToggle["ThemeModeToggle"]
        useTheme["useTheme"]
    end
    
    ConsoleTemplate --> ConversationPanel
    ConsoleTemplate --> InfoPanel
    ConsoleTemplate --> EventsPanel
    ConsoleTemplate --> BotAudioPanel
    ConsoleTemplate --> BotVideoPanel
    ConsoleTemplate --> ThemeProvider
    ConsoleTemplate --> ThemeModeToggle
    ConsoleTemplate --> ConnectButton
    ConsoleTemplate --> PipecatLogo
    
    ConversationPanel --> Conversation
    ConversationPanel --> Metrics
    ConversationPanel --> Tabs
    
    InfoPanel --> UserAudio
    InfoPanel --> UserVideo
    InfoPanel --> AudioOutput
    InfoPanel --> ClientStatus
    InfoPanel --> SessionInfo
    InfoPanel --> Panel
    
    UserAudio --> DropdownMenu
    UserVideo --> DropdownMenu
    AudioOutput --> Select
    
    ThemeProvider --> useTheme
    ThemeModeToggle --> useTheme
    
    ConsoleTemplate --> ResizablePanel
    ConsoleTemplate --> Popover
```

**Sources:** [src/templates/Console/index.tsx:10-28](), [src/components/panels/ConversationPanel.tsx:1-56](), [src/components/panels/InfoPanel.tsx:1-58]()

### Component Responsibility Matrix

| Layer | Component | Primary Responsibility | Key Props/Configuration |
|-------|-----------|----------------------|------------------------|
| Template | `ConsoleTemplate` | Layout orchestration, RTVI client management | `transportType`, `onConnect`, `clientOptions` |
| Panel | `ConversationPanel` | Conversation and metrics display | `noConversation`, `noMetrics` |
| Panel | `InfoPanel` | Device and session information | `noUserAudio`, `noUserVideo`, `noAudioOutput` |
| Element | `UserAudio` | Audio input device selection | Device enumeration and selection |
| Element | `ClientStatus` | Connection status display | RTVI client state monitoring |
| Theme | `ThemeProvider` | Theme state management | `defaultTheme`, `storageKey` |

**Sources:** [src/templates/Console/index.tsx:49-118](), [src/components/ThemeProvider.tsx:5-16]()

## Data Flow and Integration Patterns

The system implements a unidirectional data flow pattern with React Context for state management and custom hooks for external service integration.

### RTVI Client Integration Flow

```mermaid
graph LR
    subgraph "Application Layer"
        onConnect["onConnect callback"]
        ConsoleTemplate["ConsoleTemplate"]
    end
    
    subgraph "Client Management"
        RTVIClient["RTVIClient instance"]
        customConnectHandler["customConnectHandler"]
        clientRef["clientRef"]
        clientOptions["clientOptions"]
    end
    
    subgraph "Transport Selection"
        DailyTransport["DailyTransport"]
        SmallWebRTCTransport["SmallWebRTCTransport"]
        transportType["transportType prop"]
    end
    
    subgraph "External Services"
        DailyAPI["/api/connect endpoint"]
        DailyPlatform["Daily.co Platform"]
        PipecatService["Pipecat AI Service"]
    end
    
    subgraph "React Context"
        RTVIClientProvider["RTVIClientProvider"]
        RTVIClientAudio["RTVIClientAudio"]
        useRTVIClient["useRTVIClient hook"]
    end
    
    ConsoleTemplate --> onConnect
    ConsoleTemplate --> clientOptions
    ConsoleTemplate --> transportType
    
    transportType --> DailyTransport
    transportType --> SmallWebRTCTransport
    
    clientOptions --> RTVIClient
    onConnect --> customConnectHandler
    customConnectHandler --> RTVIClient
    RTVIClient --> clientRef
    
    RTVIClient --> RTVIClientProvider
    RTVIClientProvider --> RTVIClientAudio
    RTVIClientProvider --> useRTVIClient
    
    DailyTransport --> DailyAPI
    DailyAPI --> PipecatService
    DailyTransport --> DailyPlatform
    DailyPlatform --> PipecatService
    
    SmallWebRTCTransport --> PipecatService
```

**Sources:** [src/templates/Console/index.tsx:163-237](), [src/templates/Console/index.tsx:192-232]()

### Theme System Data Flow

```mermaid
graph TB
    subgraph "Theme Context"
        ThemeProviderContext["ThemeProviderContext"]
        ThemeProviderState["ThemeProviderState"]
    end
    
    subgraph "Theme Management"
        ThemeProvider["ThemeProvider"]
        useTheme["useTheme hook"]
        setTheme["setTheme function"]
    end
    
    subgraph "Storage & Browser"
        localStorage["localStorage"]
        mediaQuery["window.matchMedia"]
        documentElement["document.documentElement"]
    end
    
    subgraph "Components"
        ThemeModeToggle["ThemeModeToggle"]
        ConsoleTemplate["ConsoleTemplate"]
        resolvedTheme["resolvedTheme"]
    end
    
    ThemeProvider --> ThemeProviderContext
    ThemeProviderContext --> ThemeProviderState
    useTheme --> ThemeProviderContext
    
    ThemeProvider --> localStorage
    ThemeProvider --> mediaQuery
    ThemeProvider --> documentElement
    
    setTheme --> localStorage
    setTheme --> documentElement
    
    ThemeModeToggle --> useTheme
    ConsoleTemplate --> useTheme
    useTheme --> resolvedTheme
```

**Sources:** [src/components/ThemeProvider.tsx:1-93](), [src/templates/Console/index.tsx:154-155]()

## Build and Distribution Architecture

The build system uses Vite as the primary bundler with TypeScript compilation and multiple output formats for different consumption patterns.

### Build Pipeline Architecture

```mermaid
graph TD
    subgraph "Source Code"
        srcDir["src/ directory"]
        packageJson["package.json"]
        viteConfig["vite.config.ts"]
        tsconfigJson["tsconfig.json"]
    end
    
    subgraph "Build Tools"
        ViteBuild["vite build"]
        TypeScriptCompiler["tsc -b"]
        VitePluginDTS["vite-plugin-dts"]
        VitePluginReact["@vitejs/plugin-react"]
    end
    
    subgraph "Output Formats"
        ESMOutput["dist/index.mjs"]
        CJSOutput["dist/index.cjs"]
        TypeDefs["dist/index.d.ts"]
        WebGLESM["dist/webgl.mjs"]
        WebGLCJS["dist/webgl.cjs"]
        WebGLTypes["dist/webgl.d.ts"]
        StylesCSS["dist/voice-ui-kit.css"]
    end
    
    subgraph "Package Exports"
        mainExport["main export"]
        webglExport["webgl export"]
        stylesExport["styles export"]
    end
    
    srcDir --> ViteBuild
    packageJson --> ViteBuild
    viteConfig --> ViteBuild
    tsconfigJson --> TypeScriptCompiler
    
    ViteBuild --> VitePluginDTS
    ViteBuild --> VitePluginReact
    TypeScriptCompiler --> ViteBuild
    
    ViteBuild --> ESMOutput
    ViteBuild --> CJSOutput
    VitePluginDTS --> TypeDefs
    ViteBuild --> WebGLESM
    ViteBuild --> WebGLCJS
    VitePluginDTS --> WebGLTypes
    ViteBuild --> StylesCSS
    
    ESMOutput --> mainExport
    CJSOutput --> mainExport
    TypeDefs --> mainExport
    WebGLESM --> webglExport
    WebGLCJS --> webglExport
    WebGLTypes --> webglExport
    StylesCSS --> stylesExport
```

**Sources:** [package.json:8-21](), [package.json:37-38]()

### Dependency Architecture

The system maintains clear separation between runtime dependencies, peer dependencies, and development dependencies to optimize bundle size and compatibility.

| Dependency Type | Key Packages | Purpose |
|----------------|--------------|---------|
| Peer Dependencies | `react`, `react-dom`, `three` | Host application responsibilities |
| Runtime Dependencies | `@pipecat-ai/client-js`, `@pipecat-ai/client-react` | Core RTVI functionality |
| Runtime Dependencies | `@daily-co/daily-js`, `@pipecat-ai/daily-transport` | Daily.co integration |
| Runtime Dependencies | `@radix-ui/*` | UI component primitives |
| Dev Dependencies | `vite`, `typescript`, `@vitejs/plugin-react` | Build toolchain |

**Sources:** [package.json:27-62](), [package.json:63-94]()

## Integration Patterns

The architecture supports multiple integration patterns for different use cases and deployment scenarios.

### Transport Abstraction Pattern

The system abstracts transport-specific implementations behind a common interface, allowing runtime selection between Daily.co and Small WebRTC transports.

```typescript
// Transport selection logic in ConsoleTemplate
let transport: DailyTransport | SmallWebRTCTransport;
switch (transportType) {
  case "smallwebrtc":
    transport = new SmallWebRTCTransport();
    // Codec configuration
    break;
  case "daily":
  default:
    transport = new DailyTransport();
    // Event handling setup
    break;
}
```

**Sources:** [src/templates/Console/index.tsx:173-191]()

### Component Composition Pattern

The template layer implements a composition pattern where panel visibility and configuration are controlled through boolean props, enabling flexible UI configurations.

```typescript
// ConsoleTemplate props pattern
interface ConsoleTemplateProps {
  noBotAudio?: boolean;
  noBotVideo?: boolean;
  noConversation?: boolean;
  noMetrics?: boolean;
  // ... other feature flags
}
```

**Sources:** [src/templates/Console/index.tsx:49-118]()

This architecture provides a scalable foundation for voice AI applications while maintaining clear separation of concerns and enabling flexible customization through component composition and feature flags.

---


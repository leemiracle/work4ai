<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 7 Examples · fetched 2026-11-25 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This section provides detailed walkthroughs of the example applications included in the voice-ui-kit monorepo. Each example demonstrates different integration patterns, from using pre-built templates to composing custom UIs with individual components. These examples serve as reference implementations showing best practices for building voice AI applications with the Voice UI Kit.

For information about the core components used in these examples, see [Core Components](#4). For styling and theming approaches demonstrated, see [Styling & Theming](#6).

---

## Overview of Example Applications

The voice-ui-kit repository includes five example applications, each demonstrating a different integration strategy and level of customization. All examples are located in the `examples/` directory and use `workspace:*` dependencies to reference the core package.

| Example | Directory | Framework | Purpose | Complexity |
|---------|-----------|-----------|---------|------------|
| Console Template | `examples/01-console` | Next.js 15 | Full-featured console interface using `ConsoleTemplate` | Minimal |
| Individual Components | `examples/02-components` | Next.js 15 | Custom UI built with individual components and direct client usage | Advanced |
| Tailwind Styling | `examples/03-tailwind` | Next.js 15 | Custom UI using `PipecatAppBase` with enhanced Tailwind styling | Intermediate |
| Vite Integration | `examples/04-vite` | Vite 7 | Demonstrates integration with Vite instead of Next.js | Intermediate |
| Custom Themes | `examples/05-themes` | Vite 7 | Terminal-inspired custom theme implementation | Intermediate |

**Sources**: [README.md:157-166](), [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50](), [examples/04-vite/README.md:1-46](), [examples/05-themes/README.md:1-47]()

---

## Example Workspace Structure

```mermaid
graph TB
    subgraph "Monorepo Root"
        Package["package/<br/>@pipecat-ai/voice-ui-kit"]
        
        subgraph "examples/"
            Ex1["01-console/<br/>ConsoleTemplate Example"]
            Ex2["02-components/<br/>Direct Client Usage"]
            Ex3["03-tailwind/<br/>PipecatAppBase + Styling"]
            Ex4["04-vite/<br/>Vite Integration"]
            Ex5["05-themes/<br/>Custom Theme"]
        end
    end
    
    Ex1 -->|"workspace:*"| Package
    Ex2 -->|"workspace:*"| Package
    Ex3 -->|"workspace:*"| Package
    Ex4 -->|"workspace:*"| Package
    Ex5 -->|"workspace:*"| Package
    
    Ex1 -.->|"framework"| NextJS["Next.js 15"]
    Ex2 -.->|"framework"| NextJS
    Ex3 -.->|"framework"| NextJS
    Ex4 -.->|"framework"| Vite["Vite 7"]
    Ex5 -.->|"framework"| Vite
    
    Ex2 -.->|"requires"| ThreeJS["three.js<br/>PlasmaVisualizer"]
    Ex3 -.->|"requires"| ThreeJS
    Ex5 -.->|"uses"| VT323["@fontsource/vt323"]
```

**Sources**: [pnpm-lock.yaml:113-353](), [examples/01-console/package.json:1-26](), [examples/02-components/package.json:1-30](), [examples/03-tailwind/package.json:1-30](), [examples/04-vite/package.json:1-30](), [examples/05-themes/package.json:1-36]()

---

## Common Setup Pattern

All examples follow a similar setup workflow. From the monorepo root:

```bash
# Install and build workspace dependencies
pnpm i
pnpm build

# Navigate to specific example
cd examples/01-console

# Install example dependencies
pnpm install

# Start development server
pnpm dev
```

The build step is required because examples depend on the core package via `workspace:*` dependency specification. This ensures examples always use the local development version of `@pipecat-ai/voice-ui-kit`.

**Sources**: [examples/01-console/README.md:14-29](), [examples/02-components/README.md:15-30](), [examples/03-tailwind/README.md:15-30]()

---

## Console Template Example (`01-console`)

### Purpose

Demonstrates the simplest integration path using the `ConsoleTemplate` component. This is a minimal implementation showing how to launch a full-featured voice interface with minimal code.

**Sources**: [examples/01-console/README.md:1-44]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/01-console/src/app/page.tsx` | Main application component rendering `ConsoleTemplate` |
| `examples/01-console/src/app/layout.tsx` | Root layout with font imports and styling |
| `examples/01-console/.env` | Environment configuration (API endpoints) |

### Component Usage

```mermaid
graph LR
    App["page.tsx<br/>Application Root"]
    Theme["ThemeProvider"]
    Container["FullScreenContainer<br/>w-full h-dvh"]
    Console["ConsoleTemplate"]
    
    App --> Theme
    Theme --> Container
    Container --> Console
    
    Console -.->|"props"| TransportType["transportType: 'smallwebrtc'"]
    Console -.->|"props"| ConnectParams["connectParams:<br/>{webrtcUrl: '/api/offer'}"]
```

The implementation renders `ConsoleTemplate` within a `ThemeProvider` and full-screen container. The template receives two key props:

- `transportType`: Specifies the WebRTC transport implementation (`"smallwebrtc"` or `"daily"`)
- `connectParams`: Configuration object passed to the transport, typically containing the connection URL

**Sources**: [README.md:76-102](), [examples/01-console/README.md:33-38]()

### Dependencies

```json
{
  "@pipecat-ai/voice-ui-kit": "workspace:*",
  "next": "15.3.6",
  "react": "^19.2.1",
  "react-dom": "^19.2.1"
}
```

This example has minimal dependencies, requiring only the core Voice UI Kit package and Next.js framework dependencies.

**Sources**: [examples/01-console/package.json:11-16]()

### Features Provided by ConsoleTemplate

- Media device panels (audio, video input/output)
- Conversation panel with message history
- Information panel with connection status
- Built-in connection management
- Theme support (light/dark)
- Responsive layout for desktop and mobile

**Sources**: [examples/01-console/README.md:5-10]()

---

## Individual Components Example (`02-components`)

### Purpose

Demonstrates advanced usage by building a custom interface using individual components and direct `PipecatClient` initialization. This approach provides maximum control and is suitable for developers who need custom behavior or non-standard UI layouts.

**Sources**: [examples/02-components/README.md:1-50]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/02-components/src/app/page.tsx` | Main component with manual client setup |
| `examples/02-components/src/app/components/` | Custom wrapper components |
| `examples/02-components/tailwind.config.ts` | Tailwind CSS 4 configuration |

### Component Architecture

```mermaid
graph TB
    Page["page.tsx<br/>Manual Client Setup"]
    
    subgraph "Direct Client Usage"
        Client["PipecatClient<br/>@pipecat-ai/client-js"]
        Provider["PipecatClientProvider"]
        SmallWebRTC["SmallWebRTCTransport"]
    end
    
    subgraph "UI Components"
        Container["FullScreenContainer"]
        Transcript["TranscriptOverlay"]
        Visualizer["PlasmaVisualizer<br/>WebGL"]
        ControlBar["ControlBar"]
        AudioControl["UserAudioControl"]
        Connect["ConnectButton"]
    end
    
    Page --> Client
    Client --> SmallWebRTC
    Client --> Provider
    
    Provider --> Container
    Container --> Transcript
    Container --> Visualizer
    Container --> ControlBar
    ControlBar --> AudioControl
    ControlBar --> Connect
    
    Visualizer -.->|"requires"| Three["three.js"]
```

This example demonstrates:

1. **Manual Client Initialization**: Direct instantiation of `PipecatClient` instead of using helper components
2. **Component Composition**: Building a custom UI by combining individual components
3. **Context Provision**: Wrapping components with `PipecatClientProvider` to enable hook access
4. **WebGL Visualization**: Integration of `PlasmaVisualizer` which requires `three.js`

**Sources**: [examples/02-components/README.md:5-42]()

### Dependencies

```json
{
  "@pipecat-ai/voice-ui-kit": "workspace:*",
  "lucide-react": "^0.511.0",
  "next": "15.3.6",
  "react": "^19.2.1",
  "react-dom": "^19.2.1",
  "tw-animate-css": "^1.3.8"
}
```

Additional dependencies compared to the console example:
- `lucide-react`: Icon library for custom UI elements
- `tw-animate-css`: Animation utilities for Tailwind

Note: `three.js` must be installed separately to use `PlasmaVisualizer` component.

**Sources**: [examples/02-components/package.json:11-18](), [examples/02-components/README.md:25-26]()

### Client Initialization Pattern

This example shows manual client creation:

```typescript
// Direct client instantiation
const client = new PipecatClient({
  transportType: 'smallwebrtc',
  config: {
    // Transport-specific config
  }
});

// Initialize devices
await client.initDevices();

// Connect to backend
await client.connect(connectParams);
```

This contrasts with `PipecatAppBase` (used in other examples) which handles initialization internally.

**Sources**: [examples/02-components/README.md:36]()

---

## Tailwind Styling Example (`03-tailwind`)

### Purpose

Demonstrates intermediate integration using `PipecatAppBase` helper component while showing how to apply custom Tailwind CSS styling. This example balances ease of use with customization, making it suitable for most production applications.

**Sources**: [examples/03-tailwind/README.md:1-50]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/03-tailwind/src/app/page.tsx` | Component using `PipecatAppBase` render prop pattern |
| `examples/03-tailwind/tailwind.config.ts` | Extended Tailwind configuration |
| `examples/03-tailwind/src/app/globals.css` | Custom CSS with gradient utilities |

### Integration Pattern

```mermaid
graph TB
    Page["page.tsx"]
    
    subgraph "PipecatAppBase Pattern"
        Base["PipecatAppBase<br/>Lifecycle Management"]
        RenderProp["Render Prop Function<br/>{client, handleConnect, handleDisconnect}"]
    end
    
    subgraph "Custom UI Layer"
        Container["FullScreenContainer"]
        Overlay["TranscriptOverlay"]
        Plasma["PlasmaVisualizer"]
        ControlBar["ControlBar<br/>Custom Gradient Styling"]
        Audio["UserAudioControl"]
        Button["ConnectButton"]
    end
    
    subgraph "Styling System"
        Tailwind["Tailwind CSS 4"]
        Gradients["Custom Gradient Classes"]
        AnimCSS["tw-animate-css"]
    end
    
    Page --> Base
    Base --> RenderProp
    RenderProp --> Container
    Container --> Overlay
    Container --> Plasma
    Container --> ControlBar
    ControlBar --> Audio
    ControlBar --> Button
    
    ControlBar -.->|"applies"| Gradients
    Page -.->|"uses"| Tailwind
    Page -.->|"uses"| AnimCSS
```

The `PipecatAppBase` component provides:
- Automatic client initialization
- Device management
- Connection lifecycle handling
- Render prop pattern exposing `client`, `handleConnect`, `handleDisconnect`

**Sources**: [examples/03-tailwind/README.md:5-42](), [README.md:120-154]()

### Custom Styling Examples

This example shows how to extend the default styling:

**Enhanced Control Bar with Gradients**:
- Custom background gradients
- Animated transitions
- Tailwind utility class composition

**Theme Integration**:
- Uses `ThemeProvider` for light/dark mode
- Extends base theme variables
- Custom component variants

**Sources**: [examples/03-tailwind/README.md:11]()

### Dependencies

```json
{
  "@pipecat-ai/voice-ui-kit": "workspace:*",
  "lucide-react": "^0.511.0",
  "next": "15.3.6",
  "react": "^19.2.1",
  "react-dom": "^19.2.1",
  "tw-animate-css": "^1.3.8"
}
```

**DevDependencies**:
```json
{
  "@tailwindcss/postcss": "^4",
  "tailwindcss": "^4"
}
```

This example explicitly includes Tailwind CSS 4 as a dependency to demonstrate custom configuration.

**Sources**: [examples/03-tailwind/package.json:11-29]()

---

## Vite Integration Example (`04-vite`)

### Purpose

Demonstrates integration with Vite build tool instead of Next.js, showing that the Voice UI Kit is framework-agnostic and works with any React setup. This example is useful for developers who prefer Vite's development experience or are building standalone React applications.

**Sources**: [examples/04-vite/README.md:1-46]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/04-vite/src/App.tsx` | Main application component |
| `examples/04-vite/src/main.tsx` | Vite entry point |
| `examples/04-vite/vite.config.ts` | Vite configuration |
| `examples/04-vite/index.html` | HTML template |

### Build Configuration

```mermaid
graph LR
    subgraph "Vite Build System"
        Entry["main.tsx"]
        Config["vite.config.ts"]
        React["@vitejs/plugin-react"]
    end
    
    subgraph "Application"
        App["App.tsx"]
        Base["PipecatAppBase"]
        Components["Voice UI Components"]
    end
    
    subgraph "Development Server"
        DevServer["Vite Dev Server<br/>localhost:5173"]
        HMR["Hot Module Replacement"]
    end
    
    Entry --> App
    Config --> React
    React --> Entry
    
    App --> Base
    Base --> Components
    
    Config --> DevServer
    DevServer --> HMR
```

**Key differences from Next.js examples**:

1. **Entry Point**: Uses `main.tsx` with `ReactDOM.createRoot()` instead of Next.js App Router
2. **Build Tool**: Vite instead of Next.js/Webpack
3. **Development Server**: Runs on port 5173 by default
4. **No API Routes**: Backend connection must be handled separately

**Sources**: [examples/04-vite/README.md:1-46]()

### Component Structure

This example uses `PipecatAppBase` for simplified client management, similar to the Tailwind example. The component structure includes:

- `FullScreenContainer`: Layout wrapper
- `Card`: Container component for UI grouping
- `VoiceVisualizer`: Audio visualization
- `UserAudioControl`: Microphone controls
- `ConnectButton`: Connection management

**Sources**: [examples/04-vite/README.md:31-38]()

### Dependencies

```json
{
  "react": "^19.2.1",
  "react-dom": "^19.2.1",
  "@pipecat-ai/voice-ui-kit": "workspace:*"
}
```

**DevDependencies**:
```json
{
  "@vitejs/plugin-react": "^4.6.0",
  "vite": "^7.0.4",
  "typescript": "~5.8.3",
  "eslint": "^9.30.1"
}
```

Notably minimal runtime dependencies, showing the Voice UI Kit has no framework-specific requirements beyond React.

**Sources**: [examples/04-vite/package.json:12-29]()

### Development Commands

| Command | Purpose |
|---------|---------|
| `pnpm dev` | Start Vite development server |
| `pnpm build` | Build for production |
| `pnpm preview` | Preview production build |
| `pnpm lint` | Run ESLint |

**Sources**: [examples/04-vite/package.json:6-10]()

---

## Custom Themes Example (`05-themes`)

### Purpose

Demonstrates how to implement custom themes with the Voice UI Kit. Features a terminal-inspired design with custom fonts, colors, and component styling. This example is essential for developers who need to match the Voice UI Kit to their brand or design system.

**Sources**: [examples/05-themes/README.md:1-47]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/05-themes/src/App.tsx` | Application with custom theme |
| `examples/05-themes/src/theme.css` | Custom theme CSS variables |
| `examples/05-themes/src/components/EventStreamPanel.tsx` | Custom component showing event stream |
| `examples/05-themes/tailwind.config.js` | Extended Tailwind configuration |

### Theme Architecture

```mermaid
graph TB
    subgraph "Theme System"
        Provider["ThemeProvider"]
        ThemeCSS["theme.css<br/>CSS Variables"]
        Font["VT323 Font<br/>@fontsource/vt323"]
    end
    
    subgraph "Custom Components"
        EventPanel["EventStreamPanel<br/>Real-time Events"]
        CustomButtons["Custom Button Styling"]
        TerminalUI["Terminal-Inspired Design"]
    end
    
    subgraph "Voice UI Kit Components"
        Base["PipecatAppBase"]
        Controls["UserAudioControl"]
        Visualizer["VoiceVisualizer"]
    end
    
    subgraph "Styling Override"
        CSSVars["--color-* variables"]
        TailwindExt["Extended Tailwind Theme"]
    end
    
    Provider --> ThemeCSS
    ThemeCSS --> CSSVars
    Provider --> Font
    
    Base --> Controls
    Base --> Visualizer
    
    CSSVars --> Controls
    CSSVars --> Visualizer
    CSSVars --> CustomButtons
    
    TailwindExt --> TerminalUI
```

**Sources**: [examples/05-themes/README.md:5-38]()

### Custom Theme Implementation

The example demonstrates:

1. **CSS Variable Overrides**: Custom values for design tokens
   - Color scheme (primary, secondary, background, etc.)
   - Typography (font family, sizes, weights)
   - Spacing and border radius values

2. **Custom Font Integration**: VT323 monospace font for terminal aesthetic
   ```typescript
   import '@fontsource/vt323';
   ```

3. **Component Style Customization**: Theme-aware button variants and controls

4. **Event Stream Panel**: Custom component showing real-time RTVI events from the Pipecat backend

**Sources**: [examples/05-themes/README.md:6-38]()

### Dependencies

```json
{
  "@fontsource/vt323": "^5.2.6",
  "@pipecat-ai/voice-ui-kit": "workspace:*",
  "@tailwindcss/vite": "^4.1.12",
  "react": "^19.2.1",
  "react-dom": "^19.2.1"
}
```

**DevDependencies**:
```json
{
  "tailwindcss": "^4.1.12",
  "vite": "^7.0.4",
  "typescript": "~5.8.3"
}
```

This example uses Vite as the build tool and includes custom font dependencies.

**Sources**: [examples/05-themes/package.json:12-34]()

### Theme Customization Points

The Voice UI Kit exposes several customization layers:

| Layer | Method | Scope |
|-------|--------|-------|
| CSS Variables | Override design tokens | Global |
| Tailwind Theme | Extend `tailwind.config.js` | Build-time |
| Component Props | Pass custom className props | Per-component |
| Custom Components | Build from primitives | Full control |

This example demonstrates all four approaches.

**Sources**: [examples/05-themes/README.md:1-47]()

---

## Example Comparison Matrix

```mermaid
graph TB
    subgraph "Integration Complexity Spectrum"
        Simple["Simple<br/>01-console<br/>ConsoleTemplate"]
        Balanced["Balanced<br/>03-tailwind, 04-vite<br/>PipecatAppBase + Components"]
        Advanced["Advanced<br/>02-components<br/>Direct Client + Components"]
        Custom["Custom<br/>05-themes<br/>Custom Theme Implementation"]
    end
    
    Simple -.->|"more control"| Balanced
    Balanced -.->|"more control"| Advanced
    Balanced -.->|"styling focus"| Custom
    
    subgraph "Control vs Convenience Trade-off"
        Convenience["High Convenience<br/>Less Boilerplate<br/>Faster Development"]
        Control["High Control<br/>More Flexibility<br/>Custom Behavior"]
    end
    
    Simple -.-> Convenience
    Advanced -.-> Control
    Balanced -.-> MidPoint["Balanced Approach"]
    Custom -.-> Control
```

### Feature Comparison

| Feature | 01-console | 02-components | 03-tailwind | 04-vite | 05-themes |
|---------|------------|---------------|-------------|---------|-----------|
| Integration | `ConsoleTemplate` | Direct Client | `PipecatAppBase` | `PipecatAppBase` | `PipecatAppBase` |
| Framework | Next.js | Next.js | Next.js | Vite | Vite |
| Custom Styling | Minimal | Advanced | Moderate | Minimal | Advanced |
| WebGL Visualizer | No | Yes | Yes | No | No |
| Custom Theme | No | No | No | No | Yes |
| Complexity | Minimal | Advanced | Intermediate | Intermediate | Intermediate |
| Lines of Code | ~20 | ~150 | ~100 | ~80 | ~120 |

**Sources**: [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50](), [examples/04-vite/README.md:1-46](), [examples/05-themes/README.md:1-47]()

---

## Common Patterns Across Examples

### Environment Configuration

All Next.js examples (01, 02, 03) require environment configuration for API routes:

```bash
# .env file structure
NEXT_PUBLIC_PIPECAT_BASE_URL=https://your-backend.com
NEXT_PUBLIC_WEBRTC_ENDPOINT=/api/offer
```

Vite examples (04, 05) may require different environment variable prefixes (`VITE_` instead of `NEXT_PUBLIC_`).

### Workspace Dependency Resolution

All examples use `"workspace:*"` to reference the core package:

```json
{
  "dependencies": {
    "@pipecat-ai/voice-ui-kit": "workspace:*"
  }
}
```

This ensures examples always use the local development version during monorepo development.

**Sources**: [pnpm-lock.yaml:115-117](), [pnpm-lock.yaml:152-154](), [pnpm-lock.yaml:201-203](), [pnpm-lock.yaml:250-252](), [pnpm-lock.yaml:299-301]()

### Transport Configuration

All examples use `transportType` and `connectParams` for WebRTC setup:

```typescript
{
  transportType: "smallwebrtc",
  connectParams: {
    webrtcUrl: "/api/offer"
  }
}
```

The `webrtcUrl` points to an API endpoint that handles WebRTC signaling with the Pipecat backend.

**Sources**: [README.md:93-97](), [examples/01-console/README.md:8]()

### Development Workflow

Standard workflow across all examples:

1. Build core package from root: `pnpm build`
2. Navigate to example: `cd examples/XX-name`
3. Install dependencies: `pnpm install`
4. Start dev server: `pnpm dev`
5. Open browser to indicated port

**Sources**: [examples/01-console/README.md:14-29](), [examples/02-components/README.md:15-30](), [examples/03-tailwind/README.md:15-30](), [examples/04-vite/README.md:14-27](), [examples/05-themes/README.md:14-27]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page PlasmaVisualizer · fetched 2026-11-25 -->

# PlasmaVisualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/01-console/src/app/api/start/route.ts](examples/01-console/src/app/api/start/route.ts)
- [examples/02-components/src/app/components/App.tsx](examples/02-components/src/app/components/App.tsx)
- [examples/02-components/src/app/page.tsx](examples/02-components/src/app/page.tsx)
- [package/package.json](package/package.json)

</details>



## Purpose and Scope

The `PlasmaVisualizer` component provides a WebGL-based audio visualization with advanced visual effects for voice AI applications. It renders an animated plasma-like visual effect that can respond to audio input. This component is part of the Voice UI Kit's visualizer system and offers a more sophisticated alternative to the canvas-based `VoiceVisualizer` (see [4.6.1](#4.6.1)).

This page covers the component's architecture, package structure, dependencies, and integration patterns. For basic audio visualization needs, refer to [VoiceVisualizer](#4.6.1). For overall visualizer concepts, see [Visualizers](#4.6).

---

## Architecture Overview

The `PlasmaVisualizer` is architecturally distinct from other Voice UI Kit components in several key ways:

**Sources:** [package/package.json:29-33](), [examples/02-components/src/app/components/App.tsx:10-11]()

### Separation from Main Package

```mermaid
graph TB
    subgraph "Package Structure"
        MainExport["Main Export<br/>@pipecat-ai/voice-ui-kit"]
        WebGLExport["WebGL Export<br/>@pipecat-ai/voice-ui-kit/webgl"]
        
        subgraph "Main Components"
            VoiceVis["VoiceVisualizer<br/>(Canvas-based)"]
            UI["UI Primitives"]
            Media["Media Controls"]
        end
        
        subgraph "WebGL Components"
            PlasmaVis["PlasmaVisualizer<br/>(WebGL-based)"]
        end
        
        MainExport --> VoiceVis
        MainExport --> UI
        MainExport --> Media
        
        WebGLExport --> PlasmaVis
    end
    
    subgraph "Dependencies"
        React["react"]
        Three["three.js"]
    end
    
    VoiceVis --> React
    PlasmaVis --> React
    PlasmaVis --> Three
    
    subgraph "Distribution"
        WebGLJS["dist/webgl.js"]
        WebGLCJS["dist/webgl.cjs"]
        WebGLTypes["dist/webgl.d.ts"]
    end
    
    WebGLExport --> WebGLJS
    WebGLExport --> WebGLCJS
    WebGLExport --> WebGLTypes
```

The `PlasmaVisualizer` is exported through a separate entry point (`/webgl`) to isolate the Three.js dependency, which is significantly larger than other package dependencies. This allows applications to tree-shake WebGL components if they are not needed.

**Sources:** [package/package.json:29-33]()

---

## Package Configuration

### Export Structure

The WebGL export is defined in the package manifest with separate module formats:

| Export Path | Module Type | File Location | TypeScript Types |
|-------------|-------------|---------------|------------------|
| `@pipecat-ai/voice-ui-kit/webgl` | ESM | `dist/webgl.js` | `dist/webgl.d.ts` |
| `@pipecat-ai/voice-ui-kit/webgl` | CommonJS | `dist/webgl.cjs` | `dist/webgl.d.ts` |

**Sources:** [package/package.json:29-33]()

### Dependency Requirements

The `PlasmaVisualizer` requires Three.js as a peer dependency:

```json
{
  "peerDependencies": {
    "three": ">=0.140.0"
  },
  "peerDependenciesMeta": {
    "three": {
      "optional": true
    }
  }
}
```

Three.js is marked as **optional** because:
- Not all applications need WebGL visualization
- The Three.js bundle size is substantial (~600KB)
- Applications using only `VoiceVisualizer` can avoid this dependency

**Sources:** [package/package.json:47-81]()

---

## Import and Usage Patterns

### Basic Import

```typescript
import { PlasmaVisualizer } from "@pipecat-ai/voice-ui-kit/webgl";
```

**Note:** This import path differs from standard Voice UI Kit components, which are imported from `@pipecat-ai/voice-ui-kit`.

**Sources:** [examples/02-components/src/app/components/App.tsx:10]()

### Integration Example

```mermaid
sequenceDiagram
    participant App as "Application Component"
    participant PAB as "PipecatAppBase"
    participant PCP as "PipecatClientProvider"
    participant Plasma as "PlasmaVisualizer"
    participant WebGL as "Three.js Renderer"
    participant Audio as "Audio Track"
    
    App->>PAB: "Mount with config"
    PAB->>PCP: "Provide PipecatClient"
    App->>Plasma: "Render component"
    Plasma->>WebGL: "Initialize scene"
    
    loop Audio Streaming
        Audio->>Plasma: "Audio data"
        Plasma->>WebGL: "Update shader uniforms"
        WebGL->>WebGL: "Render frame"
    end
```

**Sources:** [examples/02-components/src/app/components/App.tsx:1-72]()

### Example Implementation

The 02-components example demonstrates a typical integration pattern:

```typescript
<div className="relative bg-background overflow-hidden flex-1">
  <main className="flex flex-col gap-0 h-full relative justify-end items-center">
    <PlasmaVisualizer />
    <div className="absolute w-full h-full flex items-center justify-center">
      <ConnectButton size="xl" onConnect={handleConnect} onDisconnect={handleDisconnect} />
    </div>
    <div className="absolute w-full h-full flex items-center justify-center">
      <TranscriptOverlay participant="remote" className="max-w-md" />
    </div>
    <ControlBar>
      <UserAudioControl />
      <Button size="xl" isIcon={true} variant="outline" onClick={handleDisconnect}>
        <LogOutIcon />
      </Button>
    </ControlBar>
  </main>
</div>
```

The component is typically used as a full-screen background element with other UI components layered on top using absolute positioning.

**Sources:** [examples/02-components/src/app/components/App.tsx:29-52]()

---

## Component Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Mounting
    
    Mounting --> Initializing: "Component mounts"
    Initializing --> WebGLSetup: "Create Three.js scene"
    WebGLSetup --> ShaderCompilation: "Load shader programs"
    ShaderCompilation --> Ready: "Setup complete"
    
    Ready --> Animating: "Connection established"
    Animating --> AudioProcessing: "Audio track available"
    AudioProcessing --> Rendering: "Update uniforms"
    Rendering --> AudioProcessing: "Request animation frame"
    
    Animating --> Paused: "No audio track"
    Paused --> Animating: "Audio track restored"
    
    Ready --> Cleanup: "Component unmounts"
    Animating --> Cleanup: "Component unmounts"
    AudioProcessing --> Cleanup: "Component unmounts"
    Paused --> Cleanup: "Component unmounts"
    
    Cleanup --> [*]: "Dispose resources"
```

**Sources:** [examples/02-components/src/app/components/App.tsx:31]()

---

## Integration with PipecatAppBase

The `PlasmaVisualizer` operates within the context provided by `PipecatAppBase`:

```mermaid
graph TB
    subgraph "Component Hierarchy"
        PAB["PipecatAppBase"]
        PCP["PipecatClientProvider<br/>(Context)"]
        App["Application Component"]
        Plasma["PlasmaVisualizer"]
        
        PAB --> PCP
        PCP --> App
        App --> Plasma
    end
    
    subgraph "Data Flow"
        Client["PipecatClient"]
        Tracks["Audio Tracks"]
        AudioData["Audio Analysis Data"]
        
        PCP -.->|"provides"| Client
        Client --> Tracks
        Tracks --> AudioData
        AudioData -.->|"reactive"| Plasma
    end
    
    subgraph "WebGL Rendering"
        Scene["Three.js Scene"]
        Shader["GLSL Shaders"]
        Uniforms["Shader Uniforms"]
        
        Plasma --> Scene
        Scene --> Shader
        AudioData --> Uniforms
        Uniforms --> Shader
    end
```

**Sources:** [examples/02-components/src/app/page.tsx:16-32](), [examples/02-components/src/app/components/App.tsx:31]()

---

## Comparison with VoiceVisualizer

| Feature | PlasmaVisualizer | VoiceVisualizer |
|---------|------------------|-----------------|
| **Rendering Technology** | WebGL (Three.js) | Canvas 2D |
| **Bundle Size Impact** | Large (~600KB Three.js) | Minimal |
| **Visual Complexity** | High (shader-based effects) | Moderate (bar visualization) |
| **Performance** | GPU-accelerated | CPU-based |
| **Customization** | Shader modifications | Props-based configuration |
| **Import Path** | `/webgl` export | Main package export |
| **Dependency** | Requires Three.js | No external dependencies |
| **Use Case** | Immersive full-screen backgrounds | Compact inline visualizations |

**Sources:** [package/package.json:29-33](), [CHANGELOG.md:50]()

---

## Build and Distribution

### Build Process

```mermaid
graph LR
    subgraph "Source Files"
        TSSource["TypeScript Source<br/>(package/src/webgl/)"]
    end
    
    subgraph "Build Pipeline"
        TSC["TypeScript Compiler<br/>(tsc)"]
        Vite["Vite Build<br/>(Library Mode)"]
    end
    
    subgraph "Output Artifacts"
        ESM["dist/webgl.js<br/>(ES Module)"]
        CJS["dist/webgl.cjs<br/>(CommonJS)"]
        Types["dist/webgl.d.ts<br/>(TypeScript Types)"]
    end
    
    TSSource --> TSC
    TSSource --> Vite
    
    TSC --> Types
    Vite --> ESM
    Vite --> CJS
```

The WebGL components are built separately but as part of the same build process as the main package, using tsup for bundling and TypeScript for type generation.

**Sources:** [package/package.json:82-89]()

---

## Development Considerations

### Performance

- **GPU Acceleration:** WebGL rendering offloads computation to the GPU, making it suitable for complex animations
- **Frame Rate:** Targets 60fps for smooth animation
- **Resource Cleanup:** Must properly dispose Three.js resources on unmount to prevent memory leaks

### Browser Support

The component requires:
- WebGL 1.0 or higher support
- Modern browser with ES2015+ support
- Hardware-accelerated graphics (integrated or dedicated GPU)

### Bundle Optimization

Applications using `PlasmaVisualizer` should consider:

1. **Code Splitting:** Load the WebGL module asynchronously
2. **Conditional Import:** Only import when WebGL visualization is needed
3. **Tree Shaking:** Ensure proper module bundler configuration to exclude when unused

**Sources:** [package/package.json:78-80]()

---

## Example: Complete Setup

The following shows a complete setup using `PipecatAppBase` with `PlasmaVisualizer`:

```mermaid
graph TB
    subgraph "Entry Point (page.tsx)"
        Theme["ThemeProvider"]
        FSC["FullScreenContainer"]
        PAB["PipecatAppBase<br/>transportType: smallwebrtc"]
        
        Theme --> FSC
        FSC --> PAB
    end
    
    subgraph "App Component"
        ErrorCheck["Error Check"]
        MainUI["Main UI<br/>relative container"]
        Plasma["PlasmaVisualizer<br/>full-screen background"]
        Overlays["Absolute Positioned Overlays<br/>ConnectButton, TranscriptOverlay"]
        Controls["ControlBar<br/>UserAudioControl, Disconnect"]
        
        ErrorCheck -->|"no error"| MainUI
        MainUI --> Plasma
        MainUI --> Overlays
        MainUI --> Controls
    end
    
    subgraph "Render Flow"
        PAB -->|"render props"| ErrorCheck
    end
```

**Sources:** [examples/02-components/src/app/page.tsx:12-37](), [examples/02-components/src/app/components/App.tsx:19-72]()

---

## Related Components

- **[VoiceVisualizer](#4.6.1)** - Canvas-based audio visualization for lightweight implementations
- **[Visualizers](#4.6)** - Overview of visualization components
- **[PipecatAppBase](#4.2)** - Client lifecycle management for providing audio tracks
- **[TranscriptOverlay](#4.4.3)** - Often layered over PlasmaVisualizer for displaying transcriptions

**Sources:** [examples/02-components/src/app/components/App.tsx:1-72]()

---


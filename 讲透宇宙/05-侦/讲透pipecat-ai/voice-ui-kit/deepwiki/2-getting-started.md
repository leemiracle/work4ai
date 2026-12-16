<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)

</details>



This guide covers the initial setup and first steps for using the `@pipecat-ai/voice-ui-kit` library to build React applications with voice AI capabilities. You'll learn how to install the library, configure basic dependencies, and create your first voice AI interface using the built-in components.

For detailed information about the library's architecture and design patterns, see [Architecture](#3). For comprehensive documentation of individual components, see [Core Components](#4).

## Prerequisites

Before getting started with the voice UI kit, ensure your development environment meets these requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | 16+ | Runtime environment |
| React | 16.8+ or 17+ or 18+ | UI framework |
| React DOM | 16.8+ or 17+ or 18+ | DOM rendering |
| Three.js | 0.140.0+ (optional) | WebGL visualizers |

The library is designed to work with modern React applications and requires React Hooks support (React 16.8+).

Sources: [package.json:27-35]()

## Installation

### Core Library Installation

Install the voice UI kit package using your preferred package manager:

```bash
npm install @pipecat-ai/voice-ui-kit
```

```bash
# Alternative: using yarn
yarn add @pipecat-ai/voice-ui-kit

# Alternative: using pnpm  
pnpm add @pipecat-ai/voice-ui-kit
```

### Optional Dependencies

Install recommended fonts for the default theme styling:

```bash
npm install @fontsource-variable/geist @fontsource-variable/geist-mono
```

For WebGL-based visualizers, install Three.js if not already present:

```bash
npm install three
```

Sources: [README.md:24-34](), [package.json:27-35]()

## Package Structure and Exports

The voice UI kit provides multiple export paths for different use cases:

```mermaid
graph TB
    Package["@pipecat-ai/voice-ui-kit"]
    MainExport["Main Export (.)"]
    WebGLExport["WebGL Export (./webgl)"]
    StylesExport["Styles Export (./styles)"]
    
    MainExport --> CoreComponents["Core Components"]
    MainExport --> Templates["Templates"]
    MainExport --> Themes["Theme System"]
    
    WebGLExport --> Visualizers["WebGL Visualizers"]
    WebGLExport --> ThreeJS["Three.js Integration"]
    
    StylesExport --> CSS["voice-ui-kit.css"]
    StylesExport --> TailwindVars["Tailwind Variables"]
    
    Package --> MainExport
    Package --> WebGLExport  
    Package --> StylesExport
```

### Import Patterns

The library supports both named imports and modular imports:

```typescript
// Core components and templates
import { ConsoleTemplate, ThemeProvider } from "@pipecat-ai/voice-ui-kit";

// WebGL visualizers (requires Three.js)
import { VisualizerComponent } from "@pipecat-ai/voice-ui-kit/webgl";

// Styles import
import "@pipecat-ai/voice-ui-kit/styles.css";
```

Sources: [package.json:8-21]()

## Basic Setup

### Step 1: Style Configuration

Import the required stylesheets in your application entry point:

```typescript
// Optional: Import recommended fonts
import "@fontsource-variable/geist";
import "@fontsource-variable/geist-mono";

// Required: Import voice UI kit styles
import "@pipecat-ai/voice-ui-kit/styles.css";
```

### Step 2: Theme Provider Setup

Wrap your application or component tree with the `ThemeProvider`:

```typescript
import { ThemeProvider } from "@pipecat-ai/voice-ui-kit";

function App() {
  return (
    <ThemeProvider>
      {/* Your application content */}
    </ThemeProvider>
  );
}
```

### Step 3: Basic Component Usage

The simplest way to get started is using the `ConsoleTemplate` component:

```mermaid
graph LR
    App["App Component"]
    Provider["ThemeProvider"]
    Container["Full-screen Container"]
    Template["ConsoleTemplate"]
    Connect["onConnect Handler"]
    
    App --> Provider
    Provider --> Container
    Container --> Template
    Template --> Connect
    Connect --> BotService["Bot Service API"]
```

Sources: [examples/01-console/src/app/page.tsx:1-39](), [README.md:38-62]()

## First Voice AI Application

Here's a complete minimal example that demonstrates connecting to a Pipecat bot service:

```typescript
"use client";

import { ConsoleTemplate, ThemeProvider } from "@pipecat-ai/voice-ui-kit";
import "@pipecat-ai/voice-ui-kit/styles.css";

export default function VoiceApp() {
  return (
    <ThemeProvider>
      <div className="w-full h-dvh bg-background">
        <ConsoleTemplate
          transportType="daily"
          onConnect={async () => {
            // Connect to your Pipecat bot service
            const response = await fetch("/api/connect", {
              method: "POST",
              body: JSON.stringify({
                createDailyRoom: true,
              }),
            });
            
            if (!response.ok) {
              throw new Error("Failed to connect to Pipecat");
            }
            
            const data = await response.json();
            if (data.error) {
              throw new Error(data.error);
            }

            return new Response(
              JSON.stringify({
                room_url: data.dailyRoom,
                token: data.dailyToken,
              }),
              { status: 200 }
            );
          }}
        />
      </div>
    </ThemeProvider>
  );
}
```

### Component Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant ConsoleTemplate
    participant onConnect
    participant BotAPI as "/api/connect"
    participant PipecatService as "Pipecat Bot Service"
    
    User->>ConsoleTemplate: "Click Connect"
    ConsoleTemplate->>onConnect: "Execute connection handler"
    onConnect->>BotAPI: "POST /api/connect"
    BotAPI->>PipecatService: "Create bot session"
    PipecatService-->>BotAPI: "Return room URL + token"
    BotAPI-->>onConnect: "Return connection data"
    onConnect-->>ConsoleTemplate: "Return Response object"
    ConsoleTemplate-->>User: "Establish voice connection"
```

Sources: [examples/01-console/src/app/page.tsx:7-39]()

## Core Dependencies and Integration

The voice UI kit integrates with several key libraries to provide voice AI functionality:

| Dependency | Purpose | Integration Point |
|------------|---------|-------------------|
| `@pipecat-ai/client-js` | Core RTVI client | Real-time voice interaction |
| `@pipecat-ai/client-react` | React hooks for RTVI | State management |
| `@pipecat-ai/daily-transport` | Daily.co integration | WebRTC transport |
| `@daily-co/daily-js` | Daily.co SDK | Video conferencing |
| `@radix-ui/*` | UI primitives | Accessible components |
| `tailwindcss` | Styling framework | CSS-in-JS styling |

### Transport Configuration

The library supports multiple transport types for different use cases:

```mermaid
graph TB
    ConsoleTemplate["ConsoleTemplate"]
    TransportConfig["transportType prop"]
    
    TransportConfig --> DailyTransport["daily"]
    TransportConfig --> WebRTCTransport["small-webrtc"]
    
    DailyTransport --> DailySDK["@daily-co/daily-js"]
    DailyTransport --> DailyPipecat["@pipecat-ai/daily-transport"]
    
    WebRTCTransport --> SmallWebRTC["@pipecat-ai/small-webrtc-transport"]
    
    ConsoleTemplate --> TransportConfig
```

Sources: [package.json:42-47](), [examples/01-console/src/app/page.tsx:10]()

## Next Steps

After completing this basic setup, you can explore more advanced features:

1. **Component Customization**: Learn about individual components in [Core Components](#4)
2. **Theme Customization**: Customize colors and styling in [Theme System](#4.2)  
3. **Advanced Templates**: Explore template configuration in [ConsoleTemplate](#4.1)
4. **Real-world Examples**: Study the complete console application in [Console Example Application](#5.1)
5. **Build Integration**: Set up development tooling covered in [Build System](#7)

The voice UI kit provides a complete foundation for building sophisticated voice AI applications with minimal configuration.

Sources: [README.md:5-20]()

---


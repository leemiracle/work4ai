<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 15 Example Applications · fetched 2026-11-19 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chat/README.md](examples/chat/README.md)
- [examples/chat/package.json](examples/chat/package.json)
- [examples/dashboard/README.md](examples/dashboard/README.md)
- [examples/dashboard/package.json](examples/dashboard/package.json)
- [examples/game-engine/README.md](examples/game-engine/README.md)
- [examples/no-ai/README.md](examples/no-ai/README.md)
- [examples/no-ai/package.json](examples/no-ai/package.json)
- [examples/react-native/package.json](examples/react-native/package.json)
- [examples/react-pdf/package.json](examples/react-pdf/package.json)
- [examples/remotion/package.json](examples/remotion/package.json)
- [examples/stripe-app/drawer-app/package.json](examples/stripe-app/drawer-app/package.json)
- [examples/stripe-app/fullpage-app/package.json](examples/stripe-app/fullpage-app/package.json)

</details>





This page documents the reference implementation examples provided in the `json-render` monorepo. These examples demonstrate practical applications of the framework across different platforms and use cases, from full-stack dashboards to mobile apps, 3D game engines, and terminal interfaces. Each example is a complete, runnable application that showcases specific features and integration patterns.

For information about the main web application (documentation site and playground), see [Web Application](#14). For details on individual platform packages, see [@json-render/react-native](#7), [Document and Media Renderers](#8), and [Remotion Video Rendering](#8.5).

---

## Overview of Example Applications

The repository includes numerous distinct example applications, categorized by platform and rendering engine. This page provides a high-level overview, with detailed documentation available on child pages.

---

## Dashboard Example

The dashboard example demonstrates a full-stack application combining AI-generated UI with traditional backend technologies. It showcases database integration via `drizzle-orm` [examples/dashboard/package.json:30](), real-time data visualization with `recharts` [examples/dashboard/package.json:38](), and AI-powered analytics generation using `useUIStream` [examples/dashboard/README.md:7-8](). It also features drag-and-drop functionality with `@dnd-kit` [examples/dashboard/package.json:21-23]() and persistence of widgets to a PostgreSQL database [examples/dashboard/README.md:9]().

For details, see [Dashboard Example](#15.1).

### Architecture Overview

```mermaid
graph TB
    subgraph "Data_and_Persistence"
        Postgres["PostgreSQL"]
        Drizzle["drizzle-orm"]
        Seed["scripts/seed.ts"]
    end
    
    subgraph "Core_Logic"
        NextJS["Next.js 16.1.1"]
        APIGen["app/api/generate/route.ts"]
        Catalog["dashboardCatalog<br/>lib/render/catalog.ts"]
    end
    
    subgraph "UI_Rendering"
        Renderer["DashboardRenderer<br/>lib/render/renderer.tsx"]
        Charts["recharts"]
        Dnd["@dnd-kit/core"]
    end
    
    Postgres --> Drizzle
    Drizzle --> APIGen
    APIGen --> Catalog
    Catalog --> Renderer
    Renderer --> Charts
    Renderer --> Dnd
    Seed --> Postgres
```

**Sources:** [examples/dashboard/package.json:30-38](), [examples/dashboard/package.json:8-17](), [examples/dashboard/README.md:54-56]()

---

## Chat Examples

This category includes several examples showcasing conversational interfaces. The `example-chat` integrates 3D graphics via `@react-three/fiber` [examples/chat/package.json:21]() and markdown streaming using `streamdown` [examples/chat/package.json:34](). The `example-no-ai` demonstrates using the framework as a standalone declarative UI engine for forms, layouts, and custom actions like `confetti` using `react-confetti-explosion` [examples/no-ai/package.json:25](). The `svelte-chat` and `devtools` examples further explore conversational UIs and debugging.

For details, see [Chat Examples](#15.2).

**Sources:** [examples/chat/package.json:20-23](), [examples/no-ai/package.json:25](), [examples/no-ai/README.md:1-12]()

---

## Harness Chat Example

The `harness-chat` example focuses on multi-agent orchestration, demonstrating how `json-render` can be used to build complex, agent-driven generative UIs. It involves `lib/agent.ts` and `lib/agents.ts` for agent definitions, the `/api/agent` route for agent interaction, and the wiring of catalogs, registries, and renderers to support agent-driven UI generation.

For details, see [Harness Chat Example](#15.3).

---

## Mobile, Video, PDF, Email and Image Examples

These examples demonstrate `json-render`'s versatility across various output targets beyond traditional web applications.

### React Native Example
The `react-native` example demonstrates mobile application development using `expo` [examples/react-native/package.json:18](). It showcases how the same catalog-based approach can generate native mobile UIs for iOS and Android using `@json-render/react-native` [examples/react-native/package.json:16]().

### Remotion Example
Uses `@json-render/remotion` [examples/remotion/package.json:16]() to create AI-generated video compositions. It integrates the `@remotion/player` and `@remotion/renderer` [examples/remotion/package.json:18-19]() for browser-based preview and server-side rendering.

### React PDF Example
Generates high-fidelity PDF documents from JSON specs using `@json-render/react-pdf` [examples/react-pdf/package.json:16]().

### React Email and Image Examples
These examples showcase rendering for email clients and generating dynamic images (e.g., for social media cards) from `json-render` specs.

For details, see [Mobile, Video, PDF, Email and Image Examples](#15.4).

### Mobile Architecture

```mermaid
graph LR
    subgraph "Native_App"
        Expo["expo 54.0.33"]
        Router["expo-router"]
        RN["react-native 0.81.4"]
    end
    
    subgraph "json_render_Mobile"
        RNRendering["@json-render/react-native"]
        NativeRegistry["defineRegistry"]
    end
    
    AI["ai SDK"] --> RNRendering
    RNRendering --> NativeRegistry
    NativeRegistry --> RN
    Router --> Expo
```

**Sources:** [examples/react-native/package.json:15-28]()

---

## Vue, Svelte, Solid and Multi-Renderer Examples

This category highlights the cross-framework compatibility of `json-render`. It includes examples for Vue, Svelte, and SolidJS, demonstrating how the same `json-render` spec can be rendered across different frontend frameworks. The `vite-renderers` example specifically shows how a single spec can be hot-swapped between multiple frameworks.

For details, see [Vue, Svelte, Solid and Multi-Renderer Examples](#15.5).

---

## Stripe App Example

The `stripe-app` example documents Stripe UI extension examples, including both drawer and full-page applications. It demonstrates how to embed Generative UI within the Stripe Dashboard using `@stripe/ui-extension-sdk` [examples/stripe-app/drawer-app/package.json:11]() and integrate with an API backend within this constrained rendering environment.

For details, see [Stripe App Example](#15.6).

**Sources:** [examples/stripe-app/drawer-app/package.json:11](), [examples/stripe-app/fullpage-app/package.json:11]()

---

## 3D, Game Engine and GSplat Examples

This section covers advanced interactive and 3D rendering capabilities.

### Game Engine Example
A sophisticated 3D environment using `@json-render/react-three-fiber` with Rapier physics and AI-driven character interactions [examples/game-engine/README.md:3](). It features an editor that streams YAML patches to update the scene graph in real-time, in-game AI, and GLB model uploads.

### React Three Fiber and GSplat Examples
These examples further explore 3D rendering, including direct integration with `react-three-fiber` and specialized rendering for Gaussian splat scenes.

For details, see [3D, Game Engine and GSplat Examples](#15.7).

**Sources:** [examples/game-engine/README.md:3]()

---

## CLI, MCP and Website Builder Examples

This category showcases `json-render`'s application in non-browser environments and for generating entire applications.

### Ink Chat Terminal Example
Demonstrates the `ink-chat` terminal UI example using `@json-render/ink` for interactive, AI-driven command-line interfaces.

### MCP Server Example
Covers the Model Context Protocol (MCP) server integration, allowing AI platforms like Claude, ChatGPT, or Cursor to render UIs directly.

### Next.js Website Builder Example
Demonstrates `next-website-builder` for AI-driven multi-page website generation with routing, layouts, and metadata.

For details, see [CLI, MCP and Website Builder Examples](#15.8).

---

## Running Examples Locally

All examples follow a consistent development workflow using `pnpm` and `portless` [examples/dashboard/package.json:7-8]():

```bash
# Install dependencies (from monorepo root)
pnpm install

# Run a specific example (e.g., dashboard)
cd examples/dashboard
pnpm dev
```

**Sources:** [examples/dashboard/package.json:7-8](), [examples/chat/package.json:7-8](), [examples/react-native/package.json:7]()

---


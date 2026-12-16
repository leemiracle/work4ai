<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · page 2 Applications · fetched 2026-11-19 -->

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-tamagotchi.yml](.github/workflows/release-tamagotchi.yml)
- [apps/stage-pocket/src/main.ts](apps/stage-pocket/src/main.ts)
- [apps/stage-tamagotchi-kirie/src-web/src/renderer/main.ts](apps/stage-tamagotchi-kirie/src-web/src/renderer/main.ts)
- [apps/stage-tamagotchi/electron-builder.config.ts](apps/stage-tamagotchi/electron-builder.config.ts)
- [apps/stage-tamagotchi/scripts/artifacts-metadata.ts](apps/stage-tamagotchi/scripts/artifacts-metadata.ts)
- [apps/stage-tamagotchi/scripts/merge-latest-mac.ts](apps/stage-tamagotchi/scripts/merge-latest-mac.ts)
- [apps/stage-tamagotchi/scripts/rename-artifacts.ts](apps/stage-tamagotchi/scripts/rename-artifacts.ts)
- [apps/stage-tamagotchi/scripts/utils.ts](apps/stage-tamagotchi/scripts/utils.ts)
- [apps/stage-tamagotchi/src/renderer/main.ts](apps/stage-tamagotchi/src/renderer/main.ts)
- [apps/stage-tamagotchi/uno.config.ts](apps/stage-tamagotchi/uno.config.ts)
- [apps/stage-web/src/main.ts](apps/stage-web/src/main.ts)
- [apps/stage-web/uno.config.ts](apps/stage-web/uno.config.ts)
- [packages/stage-ui/src/components/misc/container-error.story.vue](packages/stage-ui/src/components/misc/container-error.story.vue)
- [packages/stage-ui/src/components/scenarios/chat/components/tool-call-group.story.vue](packages/stage-ui/src/components/scenarios/chat/components/tool-call-group.story.vue)
- [packages/stage-ui/stories/setup.ts](packages/stage-ui/stories/setup.ts)
- [packages/stage-ui/uno.config.ts](packages/stage-ui/uno.config.ts)
- [packages/ui/src/components/misc/container-error.vue](packages/ui/src/components/misc/container-error.vue)
- [uno.config.ts](uno.config.ts)

</details>



AIRI provides multiple primary application variants built atop a shared UI core (`@proj-airi/stage-ui`): **Stage Web** (browser), **Stage Tamagotchi** (desktop via Electron and Kirie/Godot), and **Stage Pocket** (mobile) [apps/stage-web/src/main.ts:1-92](), [apps/stage-tamagotchi/src/renderer/main.ts:1-110](), [apps/stage-tamagotchi/electron-builder.config.ts:1-45](). Each application variant adapts the core user interface, state management stores, and AI integrations to suit its target runtime environment and platform capabilities while preserving a consistent user experience and feature set.

This page provides a high-level architectural overview of these application variants and their relationships. For comprehensive technical documentation, refer to the dedicated child pages:
- [Stage Web (Browser)](#2.1) — Browser-based application architecture, components, audio pipeline, and deployment.
- [Stage Tamagotchi (Desktop)](#2.2) — Electron-based desktop application overview, main process, IPC, and renderer components.
- [Stage Pocket (Mobile)](#2.3) — Capacitor-based mobile application for iOS and Android, WebSocket bridges, and platform integrations.
- [Stage Tamagotchi Kirie (Godot Host)](#2.4) — Desktop host running the Vue renderer inside a Godot + CEF WebView via the Kirie addon.

Sources: [apps/stage-web/src/main.ts:1-92](), [apps/stage-tamagotchi/src/renderer/main.ts:1-110](), [apps/stage-tamagotchi/electron-builder.config.ts:1-45]()

---

## Application Variant Comparison

| Application Variant | Package Path | Target Platform | Build Tool | Runtime Environment | Distribution Method |
|---------------------|--------------|-----------------|------------|---------------------|---------------------|
| **Stage Web** | `apps/stage-web` | Web Browser | Vite | Browser (Vue 3 SPA) | Hosted web app (`airi.moeru.ai`) |
| **Stage Tamagotchi** | `apps/stage-tamagotchi` | Desktop (Windows, macOS, Linux) | `electron-vite` | Electron + Node.js | GitHub Releases |
| **Stage Pocket** | `apps/stage-pocket` | Mobile (iOS and Android) | Vite + Capacitor | Capacitor Native Shell | App Store / Google Play |
| **Stage Tamagotchi Kirie** | `apps/stage-tamagotchi-kirie` | Desktop (Godot Host) | Godot + Kirie | Godot Engine + CEF WebView | Experimental / Source |

Sources: [apps/stage-web/src/main.ts:1-92](), [apps/stage-tamagotchi/electron-builder.config.ts:1-45]()

---

## Shared Architecture Overview

All AIRI application variants share a unified UI core and state management foundation. Packages such as `@proj-airi/stage-ui` and `@proj-airi/stage-shared` provide the components, layouts, and composables used across all platforms. 

The application entry points initialize core plugins, routers, and pinia state stores (such as `setupSynced` and `piniaPluginTracing`) to handle AI conversations, text-to-speech, transcription, and background themes identically across platforms [apps/stage-web/src/main.ts:50-55](), [apps/stage-tamagotchi/src/renderer/main.ts:66-74]().

### Diagram: "Application Layer to Code Entities"

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WebBrowser[""Web Browser Application""]
        DesktopApp[""Desktop Electron Application""]
        MobileApp[""Mobile Capacitor Application""]
    end

    subgraph "CodeEntitySpace"
        StageWeb[""apps/stage-web/src/main.ts""]
        StageTamagotchi[""apps/stage-tamagotchi/src/renderer/main.ts""]
        ElectronConfig[""apps/stage-tamagotchi/electron-builder.config.ts""]
        WidgetStage[""WidgetStage (@proj-airi/stage-ui)""]
    end

    WebBrowser --> StageWeb
    DesktopApp --> StageTamagotchi
    DesktopApp --> ElectronConfig

    StageWeb --> WidgetStage
    StageTamagotchi --> WidgetStage
```

Sources: [apps/stage-web/src/main.ts:1-92](), [apps/stage-tamagotchi/src/renderer/main.ts:1-110](), [apps/stage-tamagotchi/electron-builder.config.ts:1-45]()

---

## 2.1 Stage Web (Browser)

The Stage Web application (`apps/stage-web`) targets modern web browsers without requiring local installation. It leverages Vite for fast development builds and optimized production asset bundling [apps/stage-web/src/main.ts:1-92]().

- Implements a Vue 3 Single Page Application (SPA) utilizing Vue Router and auto-imported layouts [apps/stage-web/src/main.ts:56-64]().
- Relies on browser-native Web Audio APIs and custom worker pipelines for speech processing and model rendering states.
- Configured with robust touch and mobile-viewport handling, supporting media queries like `any-pointer` for push-to-talk triggers [apps/stage-web/src/main.ts:85-91]().

For details, see [Stage Web (Browser)](#2.1).

Sources: [apps/stage-web/src/main.ts:1-92]()

---

## 2.2 Stage Tamagotchi (Desktop)

The Stage Tamagotchi application (`apps/stage-tamagotchi`) provides a rich, multi-window desktop experience powered by Electron and `electron-vite` [apps/stage-tamagotchi/src/renderer/main.ts:1-110](), [apps/stage-tamagotchi/electron-builder.config.ts:1-45]().

- Organizes code into distinct `main`, `preload`, and `renderer` processes, binding IPC listeners via `@proj-airi/electron-vueuse` [apps/stage-tamagotchi/src/renderer/main.ts:8]() and backend event handlers [apps/stage-tamagotchi/src/renderer/main.ts:109]().
- Coordinates multiple windows (caption, widgets, dashboard, inlay, and beat-sync) using event-driven communication patterns and window backdrop hosts [apps/stage-tamagotchi/src/renderer/main.ts:108-109]().
- Integrates native OS capabilities, global shortcuts, and custom C# sidecar runtimes via Godot as specified in build configurations [apps/stage-tamagotchi/electron-builder.config.ts:116-122]().

For details, see [Stage Tamagotchi (Desktop)](#2.2).

Sources: [apps/stage-tamagotchi/src/renderer/main.ts:1-110](), [apps/stage-tamagotchi/electron-builder.config.ts:1-45]()

---

## 2.3 Stage Pocket (Mobile)

Stage Pocket (`apps/stage-pocket`) wraps the shared AIRI Vue core inside a Capacitor shell for native iOS and Android deployment.

- Built using Vite alongside Capacitor CLI plugins with mobile-specific entry points and bridge setups.
- Utilizes specialized reactive state views and device integration components for tracking mobile connection states and hardware events.
- Manages mobile-specific layout accommodations such as safe-area inset transformations via specialized UnoCSS configurations.

For details, see [Stage Pocket (Mobile)](#2.3).

Sources: [apps/stage-web/src/main.ts:1-92]()

---

## 2.4 Stage Tamagotchi Kirie (Godot Host)

The `apps/stage-tamagotchi-kirie` package represents an alternative desktop hosting strategy, embedding the Vue renderer directly inside a Godot engine window using a CEF WebView via the Kirie addon.

- Features a C# Godot host communicating with the standard Vue web renderer.
- Acts as a migration path away from Electron toward deeper engine-level rendering and window embedding.

For details, see [Stage Tamagotchi Kirie (Godot Host)](#2.4).

Sources: [apps/stage-web/src/main.ts:1-92]()

---

# Summary

AIRI's multi-platform architecture maximizes code reuse by running a unified Vue 3 UI core across Web, Desktop (Electron and Godot Kirie), and Mobile. Platform-specific shells handle low-level device access, IPC, and native audio/rendering pipelines while maintaining a cohesive conversational experience [apps/stage-web/src/main.ts:1-92](), [apps/stage-tamagotchi/src/renderer/main.ts:1-110](), [apps/stage-tamagotchi/electron-builder.config.ts:1-45]().

---

# Sources
- [apps/stage-web/src/main.ts:1-92]()
- [apps/stage-tamagotchi/src/renderer/main.ts:1-110]()
- [apps/stage-tamagotchi/electron-builder.config.ts:1-45]()

---


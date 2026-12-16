<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Renderer Process and UI Components · fetched 2026-11-19 -->

# Renderer Process and UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/plan-tamagotchi-updates.test.ts](.github/scripts/plan-tamagotchi-updates.test.ts)
- [.github/scripts/plan-tamagotchi-updates.ts](.github/scripts/plan-tamagotchi-updates.ts)
- [apps/stage-pocket/src/App.vue](apps/stage-pocket/src/App.vue)
- [apps/stage-tamagotchi-kirie/src-web/src/renderer/components/chat-window/chat-header-button.ts](apps/stage-tamagotchi-kirie/src-web/src/renderer/components/chat-window/chat-header-button.ts)
- [apps/stage-tamagotchi-kirie/src-web/src/renderer/pages/chat-floating.vue](apps/stage-tamagotchi-kirie/src-web/src/renderer/pages/chat-floating.vue)
- [apps/stage-tamagotchi-kirie/src-web/src/renderer/pages/onboarding.vue](apps/stage-tamagotchi-kirie/src-web/src/renderer/pages/onboarding.vue)
- [apps/stage-tamagotchi/ergo.config.ts](apps/stage-tamagotchi/ergo.config.ts)
- [apps/stage-tamagotchi/scripts/collect-installer-files.test.ts](apps/stage-tamagotchi/scripts/collect-installer-files.test.ts)
- [apps/stage-tamagotchi/scripts/collect-installer-files.ts](apps/stage-tamagotchi/scripts/collect-installer-files.ts)
- [apps/stage-tamagotchi/src/main/configs/global.test.ts](apps/stage-tamagotchi/src/main/configs/global.test.ts)
- [apps/stage-tamagotchi/src/main/configs/global.ts](apps/stage-tamagotchi/src/main/configs/global.ts)
- [apps/stage-tamagotchi/src/main/services/electron/auto-updater.test.ts](apps/stage-tamagotchi/src/main/services/electron/auto-updater.test.ts)
- [apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts](apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts)
- [apps/stage-tamagotchi/src/main/windows/onboarding/index.ts](apps/stage-tamagotchi/src/main/windows/onboarding/index.ts)
- [apps/stage-tamagotchi/src/renderer/App.vue](apps/stage-tamagotchi/src/renderer/App.vue)
- [apps/stage-tamagotchi/src/renderer/components/chat-window/chat-danmaku-feed-menu.vue](apps/stage-tamagotchi/src/renderer/components/chat-window/chat-danmaku-feed-menu.vue)
- [apps/stage-tamagotchi/src/renderer/components/chat-window/chat-header-button.ts](apps/stage-tamagotchi/src/renderer/components/chat-window/chat-header-button.ts)
- [apps/stage-tamagotchi/src/renderer/components/chat-window/chat-speech-mute-button.vue](apps/stage-tamagotchi/src/renderer/components/chat-window/chat-speech-mute-button.vue)
- [apps/stage-tamagotchi/src/renderer/components/chat-window/chat-window-style-menu.vue](apps/stage-tamagotchi/src/renderer/components/chat-window/chat-window-style-menu.vue)
- [apps/stage-tamagotchi/src/renderer/components/fullscreen/fullscreen-island.vue](apps/stage-tamagotchi/src/renderer/components/fullscreen/fullscreen-island.vue)
- [apps/stage-tamagotchi/src/renderer/components/fullscreen/surfaces.ts](apps/stage-tamagotchi/src/renderer/components/fullscreen/surfaces.ts)
- [apps/stage-tamagotchi/src/renderer/composables/use-restore-scroll.ts](apps/stage-tamagotchi/src/renderer/composables/use-restore-scroll.ts)
- [apps/stage-tamagotchi/src/renderer/index.html](apps/stage-tamagotchi/src/renderer/index.html)
- [apps/stage-tamagotchi/src/renderer/layouts/settings.vue](apps/stage-tamagotchi/src/renderer/layouts/settings.vue)
- [apps/stage-tamagotchi/src/renderer/pages/about.vue](apps/stage-tamagotchi/src/renderer/pages/about.vue)
- [apps/stage-tamagotchi/src/renderer/pages/chat-floating.vue](apps/stage-tamagotchi/src/renderer/pages/chat-floating.vue)
- [apps/stage-tamagotchi/src/renderer/pages/onboarding.vue](apps/stage-tamagotchi/src/renderer/pages/onboarding.vue)
- [apps/stage-tamagotchi/src/renderer/pages/settings/index.vue](apps/stage-tamagotchi/src/renderer/pages/settings/index.vue)
- [apps/stage-tamagotchi/src/shared/eventa/index.ts](apps/stage-tamagotchi/src/shared/eventa/index.ts)
- [apps/stage-tamagotchi/src/shared/update-channels.test.ts](apps/stage-tamagotchi/src/shared/update-channels.test.ts)
- [apps/stage-tamagotchi/src/shared/update-channels.ts](apps/stage-tamagotchi/src/shared/update-channels.ts)
- [apps/stage-web/src/App.vue](apps/stage-web/src/App.vue)
- [apps/stage-web/src/pages/devtools/gesture-circle.vue](apps/stage-web/src/pages/devtools/gesture-circle.vue)
- [packages/i18n/src/locales/en/tamagotchi/stage.yaml](packages/i18n/src/locales/en/tamagotchi/stage.yaml)
- [packages/i18n/src/locales/zh-Hans/tamagotchi/stage.yaml](packages/i18n/src/locales/zh-Hans/tamagotchi/stage.yaml)
- [packages/stage-pages/src/pages/settings/flux.browser.test.ts](packages/stage-pages/src/pages/settings/flux.browser.test.ts)
- [packages/stage-pages/src/pages/settings/index.vue](packages/stage-pages/src/pages/settings/index.vue)
- [packages/stage-ui/src/components/animations/Replayable.vue](packages/stage-ui/src/components/animations/Replayable.vue)
- [packages/stage-ui/src/components/auth/SignInPanel.vue](packages/stage-ui/src/components/auth/SignInPanel.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/onboarding-dialog.vue](packages/stage-ui/src/components/scenarios/dialogs/onboarding/onboarding-dialog.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/onboarding.browser.test.ts](packages/stage-ui/src/components/scenarios/dialogs/onboarding/onboarding.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/onboarding.vue](packages/stage-ui/src/components/scenarios/dialogs/onboarding/onboarding.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-welcome.browser.test.ts](packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-welcome.browser.test.ts)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-welcome.vue](packages/stage-ui/src/components/scenarios/dialogs/onboarding/step-welcome.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/onboarding/types.ts](packages/stage-ui/src/components/scenarios/dialogs/onboarding/types.ts)
- [packages/stage-ui/src/composables/use-settings-search.ts](packages/stage-ui/src/composables/use-settings-search.ts)
- [packages/stage-ui/src/constants/public-links.ts](packages/stage-ui/src/constants/public-links.ts)
- [packages/stage-ui/src/stores/onboarding.test.ts](packages/stage-ui/src/stores/onboarding.test.ts)
- [packages/stage-ui/src/stores/onboarding.ts](packages/stage-ui/src/stores/onboarding.ts)

</details>



The renderer process handles Vue 3 component rendering, user interactions, stage canvas interaction, window auto-hide transparency sampling, auto-updater UI flows, and client-side application logic using the Composition API. It relies on shared UI packages (`stage-ui`) and communicates with native services via typed IPC.

Sources: [apps/stage-tamagotchi/src/renderer/App.vue:1-128]()

---

## Renderer Process Architecture and Entry Point

The renderer process executes inside a Chromium web view context. In **Stage Tamagotchi**, the root component `App.vue` orchestrates global state stores, IPC event handlers, plugin capabilities, model asset hosts, and diagnostic bridge initializations.

### System Architecture and Code Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["System Subsystems"]
        ControlsIsland["Controls Island UI"]
        SettingsLayout["Settings Layouts"]
        AutoUpdater["Auto-Updater UI"]
        RendererRoot["Renderer App Root"]
    end

    subgraph CodeEntitySpace ["Code Entities & Files"]
        ControlsIndex["apps/stage-tamagotchi/src/renderer/components/stage-islands/controls-island/index.vue"]
        TamagotchiSettings["apps/stage-tamagotchi/src/renderer/layouts/settings.vue"]
        SharedSettings["packages/stage-layouts/src/layouts/settings.vue"]
        AboutPage["apps/stage-tamagotchi/src/renderer/pages/about.vue"]
        AppRoot["apps/stage-tamagotchi/src/renderer/App.vue"]
    end

    ControlsIsland --> ControlsIndex
    SettingsLayout --> TamagotchiSettings
    SettingsLayout --> SharedSettings
    AutoUpdater --> AboutPage
    RendererRoot --> AppRoot
```
Title: "System Architecture to Code Entity Mapping"
Sources: [apps/stage-tamagotchi/src/renderer/App.vue:1-128](), [apps/stage-tamagotchi/src/renderer/layouts/settings.vue:1-98](), [packages/stage-layouts/src/layouts/settings.vue:1-115](), [apps/stage-tamagotchi/src/renderer/pages/about.vue:1-162]()

- **Asset Host Binding**: Configures Sherpaw model asset fetching and list management through `setSherpawModelAssetHost` [apps/stage-tamagotchi/src/renderer/App.vue:97-107]().
- **Sync & Tracing**: Initializes multi-window pinia state synchronization via `usePiniaSynced` [apps/stage-tamagotchi/src/renderer/App.vue:117]() and wires telemetry/trace hubs via `initializeIOTraceHubBridge` [apps/stage-tamagotchi/src/renderer/App.vue:127]().

Sources: [apps/stage-tamagotchi/src/renderer/App.vue:1-128]()

---

## Stage Canvas and Auto-Hide Transparency Sampling

The desktop renderer hosts the main stage canvas, rendering 2D/3D characters via `stage-ui` components.

To implement click-through pass-through and "Fade on Hover" / Auto-Hide mechanics, the renderer samples transparency of pixels under the cursor or executes Three.js hit testing:
- **Pixel Transparency Sampling**: The composable `useCanvasPixelIsTransparentAtPoint` reads pixel alpha buffers from the 2D canvas context.
- **Three.js Hit Testing**: For 3D scenes (VRM), `useThreeSceneIsTransparentAtPoint` executes offscreen raycasting/sampling since WebGL contexts disable `preserveDrawingBuffer` by default.
- **Mouse State**: Tracks relative mouse coordinates via `useElectronRelativeMouse` and window/element boundaries (`useElectronMouseInWindow`, `useElectronMouseInElement`).

Sources: [apps/stage-tamagotchi/src/renderer/App.vue:1-128]()

---

## UI Components and Layout

### Controls Island (`controls-island`)

The "Controls Island" provides quick access to settings, chat, window pinning, and profile switching, anchoring to screen corners.

- **Composition API State**: Utilizes `ref`, `computed`, and `reactive` data structures to manage panel expansion and cursor proximity.
- **Window Control IPC**: Invokes native handlers such as window positioning and dragging utilities.
- **Blocking Overlays**: Uses a reactive `Set` (`blockingOverlays`) to prevent auto-collapse when active dialogs (hearing config, profile picker) are open.

Sources: [apps/stage-tamagotchi/src/renderer/App.vue:1-128]()

---

## Settings Layouts and Navigation

Settings pages utilize shared layout components for structural consistency, scroll restoration, and header navigation.

- **Stage Tamagotchi Settings Layout**: Located at `apps/stage-tamagotchi/src/renderer/layouts/settings.vue`, integrating `WindowTitleBar` and scroll restoration via `useRestoreScroll` [apps/stage-tamagotchi/src/renderer/layouts/settings.vue:1-98]().
- **Shared Web Layouts**: Located under `packages/stage-layouts/src/layouts/settings.vue`, supporting theme synchronization and route header navigation [packages/stage-layouts/src/layouts/settings.vue:1-115]().

Sources: [apps/stage-tamagotchi/src/renderer/layouts/settings.vue:1-98](), [packages/stage-layouts/src/layouts/settings.vue:1-115]()

---

## Auto-Updater UI and About Page

The About page (`apps/stage-tamagotchi/src/renderer/pages/about.vue`) hosts management UI for desktop app auto-updates via `useElectronAutoUpdater` [apps/stage-tamagotchi/src/renderer/pages/about.vue:28-34]().

### Auto-Updater System Architecture

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Updater Subsystems"]
        AboutUI["About Page UI<br/>about.vue"]
        UpdaterComposable["VueUse AutoUpdater<br/>useElectronAutoUpdater"]
        MainUpdater["Main Service<br/>auto-updater.ts"]
    end

    subgraph CodeEntitySpace ["Code Entities & IPC"]
        ElectronInvoke["electronGetUpdaterPreferences"]
        EventaBridge["@moeru/eventa"]
        UpdaterState["AutoUpdaterState"]
    end

    AboutUI --> UpdaterComposable
    UpdaterComposable --> EventaBridge
    EventaBridge --> ElectronInvoke
    ElectronInvoke --> MainUpdater
    MainUpdater --> UpdaterState
```
Title: "Auto-Updater Natural Language to Code Entity Mapping"
Sources: [apps/stage-tamagotchi/src/renderer/pages/about.vue:28-34](), [apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:112-150]()

- **Update Channels**: Supports channels (`auto`, `stable`, `alpha`, `beta`, `canary`, `nightly`, `dev`) mapped to GitHub release lanes [apps/stage-tamagotchi/src/renderer/pages/about.vue:68-73]().
- **IPC Prefs**: Preferences are fetched/saved via `electronGetUpdaterPreferences` and `electronSetUpdaterPreferences` [apps/stage-tamagotchi/src/renderer/pages/about.vue:18]() backed by `stateFromStatus` logic in the main process [apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:112-150]().

Sources: [apps/stage-tamagotchi/src/renderer/pages/about.vue:1-162](), [apps/stage-tamagotchi/src/main/services/electron/auto-updater.ts:1-150]()

---

## Audio and Transcription Pipeline Composables

The renderer manages audio input sessions and speech-to-text pipelines using Composition API stores and composables:

| Pipeline Step | Module / Composable | Responsibility |
|---|---|---|
| Voice Input Session | `useVoiceStore` | Manages VAD, controller state, and speech session lifecycles |
| Hearing Transcription | `useHearingStore` | Normalizes transcription output and confidence thresholds |
| IO Tracing | `useIoTracer` | Captures OpenTelemetry-style spans for VAD, ASR, LLM, and TTS |

Sources: [apps/stage-tamagotchi/src/renderer/App.vue:1-128]()

---

## Native Integration and IPC Data Flow

The renderer communicates with the Electron main process through typed event definitions using `@moeru/eventa` and `@proj-airi/electron-vueuse`, mapping renderer actions directly to main service handlers.

Sources: [apps/stage-tamagotchi/src/renderer/App.vue:40-80]()

---


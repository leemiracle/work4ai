<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · page 3 User Interface Layer · fetched 2026-11-19 -->

# User Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/src/App.vue](packages/extension/src/App.vue)
- [packages/ui/src/components/OptimizationModeSelector.vue](packages/ui/src/components/OptimizationModeSelector.vue)
- [packages/ui/src/components/PromptPanel.vue](packages/ui/src/components/PromptPanel.vue)
- [packages/ui/src/composables/index.ts](packages/ui/src/composables/index.ts)
- [packages/ui/src/composables/mode/useProSubMode.ts](packages/ui/src/composables/mode/useProSubMode.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/web/src/App.vue](packages/web/src/App.vue)

</details>



## Purpose and Scope

The User Interface Layer (`@prompt-optimizer/ui`) implements the complete presentation tier for Prompt Optimizer. This layer provides Vue 3 components, composables, and styling that render the application across all deployment targets, including web (`packages/web/src/App.vue`), browser extensions (`packages/extension/src/App.vue`), and desktop shells. It consumes services from the Core Services Layer and implements mode-specific workflows, internationalization, session management, and responsive layouts.

For platform-specific adaptations, see [Platform Implementations](#4). For core business logic, see [Core Services Layer](#2).

Sources: [packages/ui/src/index.ts:1-157](), [packages/web/src/App.vue:1-36](), [packages/extension/src/App.vue:1-25]()

---

## UI Package Architecture

The `@prompt-optimizer/ui` package acts as the central hub for all user interface components, composables, and styling. It is designed to be platform-agnostic, allowing identical UI code to run across web, Electron desktop, and browser extensions by embedding `PromptOptimizerApp` as its root orchestrator [packages/web/src/App.vue:14](), [packages/extension/src/App.vue:13](). Public entry points and component exports are defined in `packages/ui/src/index.ts` [packages/ui/src/index.ts:25-118](), exposing utility composables, router configurations, and Naive UI bindings [packages/ui/src/index.ts:120-156]().

### Code-to-System Mapping: UI Component Hierarchy

The following diagram bridges user-facing UI component concepts to their exact code entities within `@prompt-optimizer/ui`.

Title: "UI Component Hierarchy Code Bridge"
```mermaid
graph TD
    Root["PromptOptimizerApp<br/>packages/ui/src/components/app-layout/index.ts"] --> Layout["MainLayoutUI<br/>packages/ui/src/components/MainLayout.vue"]
    Layout --> Router["router<br/>packages/ui/src/router/index.ts"]
    
    subgraph "Workspaces"
        Router --> ProMulti["ContextSystemWorkspace<br/>packages/ui/src/components/context-mode/ContextSystemWorkspace.vue"]
        Router --> ProVar["ContextUserWorkspace<br/>packages/ui/src/components/context-mode/ContextUserWorkspace.vue"]
    end
    
    subgraph "Core UI Entities"
        ProVar --> Input["InputPanelUI<br/>packages/ui/src/components/InputPanel.vue"]
        ProVar --> Output["PromptPanelUI<br/>packages/ui/src/components/PromptPanel.vue"]
        ProVar --> Test["TestAreaPanel<br/>packages/ui/src/components/TestAreaPanel.vue"]
        ProMulti --> Conv["ConversationManager<br/>packages/ui/src/components/context-mode/ConversationManager.vue"]
    end
```

Sources: [packages/ui/src/index.ts:54-119](), [packages/ui/src/components/MainLayout.vue:1-71]()

### Code-to-System Mapping: Core Services and UI Integration

The following diagram maps UI composables and selectors directly to their underlying persistence and mode services in the architecture.

Title: "Service and UI Integration Bridge"
```mermaid
graph TD
    Selector["OptimizationModeSelectorUI<br/>packages/ui/src/components/OptimizationModeSelector.vue"] --> ProSubMode["useProSubMode<br/>packages/ui/src/composables/mode/useProSubMode.ts"]
    ProSubMode --> PrefService["PreferenceService<br/>packages/core/src/services/preference.ts"]
    
    subgraph "Composables Tier"
        ProSubMode --> SessionStore["Pinia Session Stores<br/>packages/ui/src/stores/"]
    end
    
    subgraph "Service Tier"
        PrefService --> Storage["IStorageProvider<br/>packages/core/src/storage/"]
    end
```

Sources: [packages/ui/src/components/OptimizationModeSelector.vue:1-122](), [packages/ui/src/composables/mode/useProSubMode.ts:1-98]()

---

## Sub-Topics and Child Pages

### 3.1. Application Shell and Internationalization
The `PromptOptimizerApp` component acts as the root orchestrator, driven by router state and service injection. `MainLayoutUI` structures the viewport, branding, and navigation headers, while the i18n system handles locale switching and Electron synchronization.
For details, see [Application Shell and Internationalization](#3.1).

Sources: [packages/web/src/App.vue:1-36](), [packages/ui/src/components/MainLayout.vue:1-71]()

### 3.2. Workspace Components
Workspace architecture provides split-pane layouts, version management, test variants, and utility menus via provide/inject patterns. Modes are partitioned into Basic, Pro/Context, and Image workspaces.
For details, see [Workspace Components](#3.2).

Sources: [packages/ui/src/index.ts:102-114](), [packages/ui/src/components/OptimizationModeSelector.vue:1-50]()

### 3.3. Model Management UI
Provides CRUD workflows, connection testing, dynamic model parameter config, provider pill selectors, and CORS warnings for text, image, and function models via `ModelManagerUI` and related modals.
For details, see [Model Management UI](#3.3).

Sources: [packages/ui/src/index.ts:56](), [packages/ui/src/index.ts:106-107]()

### 3.4. Template Management UI
Covers category switching, CRUD operations, simple-to-advanced message migration, fullscreen template editing, and session store integration via `TemplateManagerUI`.
For details, see [Template Management UI](#3.4).

Sources: [packages/ui/src/index.ts:60]()

### 3.5. Input Panels and Optimization UI
Explains `InputPanelUI` for variable extraction and editing, and `PromptPanelUI` for prompt iteration, version tracking, and evaluation badge integration using emit-based events.
For details, see [Input Panels and Optimization UI](#3.5).

Sources: [packages/ui/src/index.ts:57](), [packages/ui/src/index.ts:64](), [packages/ui/src/components/PromptPanel.vue:1-133]()

### 3.6. Variable Extraction and Smart Generation
Covers variable bridging (`useVariableAwareInputBridge`), temporary variable panels, variable manager modals, and smart value generation hooks.
For details, see [Variable Extraction and Smart Generation](#3.6).

Sources: [packages/ui/src/index.ts:72-75]()

### 3.7. Content Display and Rendering
Documents `OutputDisplay` (diff views, editing, fullscreen), the document model output pipeline, Markdown and XML renderers, HTML preview sandboxes, and tool call displays.
For details, see [Content Display and Rendering](#3.7).

Sources: [packages/ui/src/index.ts:58](), [packages/ui/src/index.ts:88-97]()

### 3.8. Test Panels and Multi-Column Testing
Covers `TestAreaPanel`, `TestControlBar`, multi-variant testing columns (A/B/C/D), fingerprint staleness checks, and evaluation badges.
For details, see [Test Panels and Multi-Column Testing](#3.8).

Sources: [packages/ui/src/index.ts:79-82]()

### 3.9. Composables and Reusable Logic
Explains key composables like `useModelManager`, `usePromptHistory`, `useEvaluationHandler`, and dependency injection patterns across workspaces, including `useProSubMode` [packages/ui/src/composables/mode/useProSubMode.ts:37-98]().
For details, see [Composables and Reusable Logic](#3.9).

Sources: [packages/ui/src/composables/mode/useProSubMode.ts:37-98]()

### 3.10. Session Management with Pinia
Documents Pinia session stores per mode, CAS conflict detection, asset binding, projection utilities, and image persistence.
For details, see [Session Management with Pinia](#3.10).

Sources: [packages/ui/src/index.ts:33]()

### 3.11. Data Manager and Import/Export UI
Covers `DataManagerUI` for bulk imports/exports, resource-complete backup packages, remote S3/WebDAV/R2 backups, and lossless JSON round-trips.
For details, see [Data Manager and Import/Export UI](#3.11).

Sources: [packages/ui/src/index.ts:85]()

### 3.12. Favorites Library UI
Documents the Favorites Library workspace components, CRUD lifecycle, category/tag management, sharing dialogs, and preview extension hosts for prompt garden snapshots.
For details, see [Favorites Library UI](#3.12).

Sources: [packages/ui/src/index.ts:97-100]()

### 3.13. Mobile and Compact Layout Architecture
Explains responsive compact workspace detection (`isCompact`), adaptive modals, mobile rows/lists, compact navigation, and PWA mobile design considerations.
For details, see [Mobile and Compact Layout Architecture](#3.13).

Sources: [packages/ui/src/components/MainLayout.vue:4-11](), [packages/ui/src/components/OptimizationModeSelector.vue:124-135]()

---

## Child Pages

- [Application Shell and Internationalization](#3.1)
- [Workspace Components](#3.2)
- [Model Management UI](#3.3)
- [Template Management UI](#3.4)
- [Input Panels and Optimization UI](#3.5)
- [Variable Extraction and Smart Generation](#3.6)
- [Content Display and Rendering](#3.7)
- [Test Panels and Multi-Column Testing](#3.8)
- [Composables and Reusable Logic](#3.9)
- [Session Management with Pinia](#3.10)
- [Data Manager and Import/Export UI](#3.11)
- [Favorites Library UI](#3.12)
- [Mobile and Compact Layout Architecture](#3.13)

---


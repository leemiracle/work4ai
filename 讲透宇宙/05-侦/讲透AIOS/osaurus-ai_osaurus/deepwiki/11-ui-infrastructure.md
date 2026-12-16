<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 11 UI Infrastructure · fetched 2026-11-16 -->

# UI Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Managers/ManagementStateManager.swift](Packages/OsaurusCore/Managers/ManagementStateManager.swift)
- [Packages/OsaurusCore/Models/Configuration/ManagementTab.swift](Packages/OsaurusCore/Models/Configuration/ManagementTab.swift)
- [Packages/OsaurusCore/Views/Common/EmptyStateView.swift](Packages/OsaurusCore/Views/Common/EmptyStateView.swift)
- [Packages/OsaurusCore/Views/ImageGeneration/ImageGenerationView.swift](Packages/OsaurusCore/Views/ImageGeneration/ImageGenerationView.swift)
- [Packages/OsaurusCore/Views/Management/ManagementView.swift](Packages/OsaurusCore/Views/Management/ManagementView.swift)

</details>





This page provides a high-level overview of the shared user interface systems powering the Osaurus macOS application. These cross-cutting UI services manage the visual identity, window lifecycles, management settings navigation, notification routing, onboarding sequences, and diagnostic tools utilized across chat interfaces, agents, work mode, and automation features.

For detailed technical specifications, implementation classes, and data models, refer to the child pages:
- [Theming](#11.1)
- [Window and Management Shell](#11.2)
- [Toasts and Notifications](#11.3)
- [Onboarding and What's New](#11.4)
- [Insights, Telemetry, and Slash Commands](#11.5)

---

## 11.1 Theming

The theming subsystem establishes a protocol-driven, customizable visual identity that applies globally or scopes directly to individual chat windows. Properties such as color palettes, typography scales, glass materials, blur radii, and animation constants are encapsulated in an extensible structure injected into the SwiftUI environment via `EnvironmentValues`.

`ThemeProtocol` defines the required properties and default implementations for themes [Packages/OsaurusCore/Models/Theme/Theme.swift:14-184](). The `CustomTheme` model stores custom user themes containing specialized configuration sub-structs for colors (`ThemeColors`), backgrounds (`ThemeBackground`), glass blur effects (`ThemeGlass`), typography (`ThemeTypography`), and spring animations (`ThemeAnimation`).

State synchronization and persistence are managed by `ThemeManager` and `ThemeConfigurationStore` [Packages/OsaurusCore/Models/Theme/ThemeConfigurationStore.swift:12-66](). The live editing experience is provided via `ThemeEditorView`, which handles performance-sensitive operations like asynchronous base64 wallpaper decoding [Packages/OsaurusCore/Views/Theme/ThemeEditorView.swift:16-63]().

For details, see [Theming](#11.1).

**Sources:** [Packages/OsaurusCore/Models/Theme/Theme.swift](), [Packages/OsaurusCore/Models/Theme/CustomTheme.swift](), [Packages/OsaurusCore/Models/Theme/ThemeConfigurationStore.swift](), [Packages/OsaurusCore/Views/Theme/ThemeEditorView.swift]()

---

## 11.2 Window and Management Shell

The window infrastructure separates primary user workflows into multi-window chat interfaces and a centralized management/settings shell. 

`WindowManager` handles overarching window registration, z-ordering, pin-to-top floating states, and stale frame recovery [Packages/OsaurusCore/Managers/WindowManager.swift:74-170](). Multi-window chat orchestration, tab management, and window lifecycle events are handled by `ChatWindowManager` [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:54-76]() in conjunction with per-window `ChatWindowState` containers [Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift:131-145]().

The management shell is governed by `ManagementStateManager` and rendered via `ManagementView`, offering structured sidebar navigation across multiple configuration sections defined in `ManagementTab` and `ManagementSection` [Packages/OsaurusCore/Managers/ManagementStateManager.swift:41-48](), [Packages/OsaurusCore/Views/Management/ManagementView.swift:15-30](), [Packages/OsaurusCore/Models/Configuration/ManagementTab.swift:16-48](). The `ManagementStateManager` also handles one-shot requests to focus specific sub-tabs or sections within the management interface, such as `imageGenerationSubTabRequest` [Packages/OsaurusCore/Managers/ManagementStateManager.swift:98-101](). `ManagementBadgeStore` provides a single fan-in for sidebar badge data sources, consolidating updates from various managers to prevent excessive UI re-renders [Packages/OsaurusCore/Views/Management/ManagementView.swift:28-30]().

### Code Entity Space: Window & Shell Coordination

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserOpen["User opens Settings window"]
        UserChat["User opens multi-window chat"]
    end

    subgraph "Code Entity Space"
        WM["WindowManager.shared"]
        CWM["ChatWindowManager.shared"]
        MSM["ManagementStateManager.shared"]
        MV["ManagementView"]
        CWS["ChatWindowState"]
        MBS["ManagementBadgeStore.shared"]
        
        WM -- "manages window registration" --> MSM
        WM -- "manages window registration" --> CWM
        MSM -- "drives state" --> MV
        CWM -- "instantiates" --> CWS
        MBS -- "provides badge counts" --> MV
    end

    UserOpen --> WM
    UserChat --> WM
```

For details, see [Window and Management Shell](#11.2).

**Sources:** [Packages/OsaurusCore/Managers/WindowManager.swift](), [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift](), [Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift](), [Packages/OsaurusCore/Managers/ManagementStateManager.swift](), [Packages/OsaurusCore/Views/Management/ManagementView.swift](), [Packages/OsaurusCore/Models/Configuration/ManagementTab.swift]()

---

## 11.3 Toasts and Notifications

Non-intrusive alerts, background task progress, and modal dialogs are coordinated through a centralized notification architecture. 

`ThemedAlertCenter` manages per-scope alert stacks (`ThemedAlertScope`) ensuring modal dialogs, confirmations, and history overlays render cleanly without overlapping conflicts [Packages/OsaurusCore/Views/Common/ThemedAlertDialog.swift:23-148](). Background task execution states are reflected via activity feeds (`BackgroundTaskState`) and surfaced using floating notch controllers and toasts [Packages/OsaurusCore/Models/BackgroundTaskModels.swift:153-181]().

### Code Entity Space: Notification & Alert Pipeline

```mermaid
graph LR
    subgraph "Natural Language Space"
        TriggerAlert["User triggers destructive action"]
        TaskProgress["Background task updates state"]
    end

    subgraph "Code Entity Space"
        TAC["ThemedAlertCenter.shared"]
        TAD["ThemedAlertRequest"]
        BTM["BackgroundTaskManager.shared"]
        NWC["NotchWindowController"]
        
        TAC -- "presents request" --> TAD
        BTM -- "drives progress" --> NWC
    end

    TriggerAlert --> TAC
    TaskProgress --> BTM
```

For details, see [Toasts and Notifications](#11.3).

**Sources:** [Packages/OsaurusCore/Views/Common/ThemedAlertDialog.swift](), [Packages/OsaurusCore/Models/BackgroundTaskModels.swift]()

---

## 11.4 Onboarding and What's New

First-run experiences, initial setup workflows, and feature announcement gates are managed through dedicated onboarding views and gating mechanisms.

`OnboardingView` guides users through license consent, system permissions, design token preferences, and AI provider selection. Integration with local model downloads (`OnboardingConfigureAIView`) ensures users can provision inference capabilities immediately upon launch. Additionally, version-based gating (`WhatsNew`) presents feature release notes to returning users across updates.

For details, see [Onboarding and What's New](#11.4).

**Sources:** [App/osaurus/osaurusApp.swift](), [Packages/OsaurusCore/AppDelegate.swift]()

---

## 11.5 Insights, Telemetry, and Slash Commands

Diagnostic visibility and quick-action commands are provided via insights dashboards, feature telemetry loggers, and command registries.

`InsightsService` captures request telemetry and logs (`RequestLog`) to help users inspect token usage, latency, and tool invocations. Opt-in feature telemetry collects anonymized usage taxonomy to guide application refinement. Concurrently, `SlashCommandRegistry` parses and dispatches quick commands within chat input components. The `InsightsView` is accessible through the `ManagementView` sidebar under the "Developer Tools" section [Packages/OsaurusCore/Models/Configuration/ManagementTab.swift:46]().

For details, see [Insights, Telemetry, and Slash Commands](#11.5).

**Sources:** [Packages/OsaurusCore/Views/Management/ManagementView.swift](), [Packages/OsaurusCore/Models/Configuration/ManagementTab.swift]()

---


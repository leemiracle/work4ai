<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-macOS · page 4 User Interface · fetched 2026-11-18 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/MenuController.swift](Llama/Menu/MenuController.swift)
- [Llama/Settings/SettingsWindow.swift](Llama/Settings/SettingsWindow.swift)
- [Llama/Settings/UserSettings.swift](Llama/Settings/UserSettings.swift)
- [readme.md](readme.md)

</details>



The Llama for macOS user interface is designed to feel like a native utility, adhering to macOS human interface guidelines while providing deep control over local LLM execution. The architecture is split across multiple primary surfaces: a status bar menu for model management, a dedicated settings window for configuration, a floating global input panel for quick interactions, and an interactive API request builder playground.

### UI Architecture Overview

The UI layer follows a hybrid approach, utilizing **AppKit** for window management, status item rendering, and menu bar integration to ensure proper system behavior (such as non-activating panels and persistent menu items), while leveraging **SwiftUI** for complex view logic, forms, and layout structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UIMenu["Status Bar Menu"]
        UISettings["Settings Window"]
        UIPanel["Global Input Panel"]
        UIPlayground["API Request Builder Playground"]
    end

    subgraph "Code Entity Space"
        MC["MenuController\n[Llama/Menu/MenuController.swift:7-11]"]
        SWC["SettingsWindowController\n[Llama/Settings/SettingsWindow.swift:8-100]"]
        GIC["GlobalInputController\n[Llama/GlobalInput/GlobalInputController.swift]"]
        RB["RequestBuilder\n[Llama/Playground/RequestBuilder.swift]"]
    end

    UIMenu --> MC
    UISettings --> SWC
    UIPanel --> GIC
    UIPlayground --> RB

    subgraph "View Layout Layers"
        MC -->|Manages| Menu["NSMenu (AppKit)"]
        SWC -->|Hosts| SV["SettingsView / SettingsSidebar (SwiftUI)"]
        GIC -->|Hosts| CV["CaptureView / CapturePanel (SwiftUI/AppKit)"]
    end
```
**Sources:** [Llama/Menu/MenuController.swift:7-11](), [Llama/Settings/SettingsWindow.swift:8-100]()

---

### Status Bar Menu (#4.1)

The `MenuController` [Llama/Menu/MenuController.swift:7-11]() serves as the primary entry point for the application. It manages an `NSStatusItem` [Llama/Menu/MenuController.swift:8-8]() and dynamically constructs an `NSMenu` based on the state of the `ModelManager` and `LlamaServer`. 

The status bar icon reflects server states (idle, loading, loaded) via alpha transparency [Llama/Menu/MenuController.swift:150-154]() and features dynamic badging for active downloads or unseen completions [Llama/Menu/MenuController.swift:156-160](). It supports progressive disclosure, collapsing long lists of installed models and offering a drill-down into detailed model pages via `selectedModelId` [Llama/Menu/MenuController.swift:16-19]().

For details on menu construction, notification-driven rebuilds, header/footer views, and navigation state, see **[Status Bar Menu](#4.1)**.

**Sources:** [Llama/Menu/MenuController.swift:7-160]()

---

### Model Row Views (#4.2)

Individual items within the status bar menu and model lists are rendered using specialized AppKit and SwiftUI views that handle complex interactions, metadata display, progress feedback, and action states.

| Component | Responsibility |
| :--- | :--- |
| `ModelItemView` | Renders installed models with state-driven layouts, trailing glyph grammar, and cancel transitions. |
| `CatalogItemView` | Renders suggested models from the remote catalog for one-click discovery. |
| `ExpandedModelDetailsView` | Provides context-tier selection and advanced model parameters. |
| `IconView` | Manages chip states, icon assets, and fill layer animations. |

For details on gesture conflicts, layout states, and error view handling, see **[Model Row Views](#4.2)**.

**Sources:** [Llama/Menu/MenuController.swift:7-11]()

---

### Layout, Theme & Shared UI Primitives (#4.3)

Visual consistency across the application is maintained by a centralized theme system and layout primitives. The theme engine provides dynamic colors tuned to match native macOS system menus, typography helpers for primary and secondary labels, and SF Symbol utilities.

Shared UI primitives include standardized item view base classes, section headers, separator views, disclosure rows, and layout constants designed to fit neatly inside compact AppKit popups and menus.

For details on theme variables, constants, and debugging extensions, see **[Layout, Theme & Shared UI Primitives](#4.3)**.

**Sources:** [Llama/Menu/MenuController.swift:7-11]()

---

### Settings Window (#4.4)

The settings interface is managed by `SettingsWindowController` [Llama/Settings/SettingsWindow.swift:8-10]() using a split-view layout with a sidebar and dedicated tab panels (General, Network, Chat, Aliases, and Advanced). 

The controller manages window activation policies (`NSApp.setActivationPolicy` transitions between `.regular` when open and `.accessory` when closed) [Llama/Settings/SettingsWindow.swift:79-99](). Preferences are persisted via `UserSettings` [Llama/Settings/UserSettings.swift:3-4](), supporting options like network binding modes, auto-launch behavior, and custom server arguments.

For details on form bindings, syntax-highlighted server command sheets, and token configuration, see **[Settings Window](#4.4)**.

**Sources:** [Llama/Settings/SettingsWindow.swift:3-100](), [Llama/Settings/UserSettings.swift:3-10]()

---

### Global Input Panel (#4.5)

The Global Input Panel provides a Spotlight-style interface (`CapturePanel` and `CaptureView`) for quick text generation and model interaction across full-screen macOS apps without stealing application focus.

```mermaid
graph LR
    subgraph "Orchestration"
        GIC["GlobalInputController"]
        CP["CapturePanel (NSPanel)"]
        CV["CaptureView (SwiftUI)"]
    end

    GIC -->|Initializes| CP
    CP -->|Hosts| CV
    CV -->|Triggers| Action["ModelActionHandler"]
    Action -->|Submits to| WebUI["WebUI / Local API Server"]
```

The panel uses global hotkey registration (`GlobalHotkey`) and dynamic height reporting to adapt as users switch model targets or enter prompt cards.

For details on hotkey listeners, shortcut recorders, and the WebUI submission flow, see **[Global Input Panel](#4.5)**.

**Sources:** [Llama/Settings/UserSettings.swift:140-159]()

---

### API Request Builder Playground (#4.6)

The Request Builder playground allows developers and power users to test model endpoints interactively. It stages a local HTML interface (`RequestBuilder.html`), injects `LLAMA_CONFIG` parameters, and dynamically constructs payloads for OpenAI-compatible Chat, Responses, and Anthropic API formats.

It also generates code snippets in multiple languages (`curl`, Python, JavaScript) and handles agent-mode CORS caveats alongside `SafariWebApp` launching.

For details on payload generation and playground staging, see **[API Request Builder Playground](#4.6)**.

**Sources:** [readme.md:38-57]()

---


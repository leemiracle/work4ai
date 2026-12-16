<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 10 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extension.ts](core/src/browser/extension.ts)
- [core/src/browser/models/index.ts](core/src/browser/models/index.ts)
- [core/src/browser/models/manager.test.ts](core/src/browser/models/manager.test.ts)
- [core/src/browser/models/utils.test.ts](core/src/browser/models/utils.test.ts)
- [core/src/browser/models/utils.ts](core/src/browser/models/utils.ts)
- [core/src/types/model/modelEntity.ts](core/src/types/model/modelEntity.ts)
- [core/src/types/setting/settingComponent.ts](core/src/types/setting/settingComponent.ts)
- [web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx](web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx)
- [web-app/src/containers/dynamicControllerSetting/index.tsx](web-app/src/containers/dynamicControllerSetting/index.tsx)

</details>



## Purpose and Scope

The Configuration System manages application settings, model parameters, and extension configurations throughout the Jan application. It provides a unified framework for defining, validating, persisting, and rendering configuration options across extensions and model providers. This system handles both runtime parameters (e.g., temperature, max_tokens) and model load settings (e.g., context length), as well as application-level preferences like themes and dynamic UI generation via controller components.

For information about extension settings registration, persistence, and dynamic controllers, see [Settings Management](#10.1). For application startup and data provider initialization, see [Application Initialization](#10.2). For model lifecycle, see [Model Management](#4.2).

---

## Configuration Architecture Overview

The configuration system follows a layered architecture where settings are defined by extensions or core hooks, validated by utility functions, persisted to `localStorage` or extension storage, and rendered through dynamic UI components.

The following diagram bridges high-level configuration concepts to the specific code entities that implement them.

**Jan Configuration: Natural Language to Code Entity Space**

```mermaid
graph TB
    subgraph "Natural Language Space"
        ExtSettings["Extension Settings Definition"]
        ModelParams["Model Parameters & Validation"]
        DynamicUI["Dynamic UI Controls"]
    end

    subgraph "Code Entity Space"
        subgraph "Types & Base Classes"
            SettingProps["SettingComponentProps (core/src/types/setting/settingComponent.ts)"]
            BaseExt["BaseExtension (core/src/browser/extension.ts)"]
            ModelParamTypes["ModelSettingParams (core/src/types/model/modelEntity.ts)"]
        end

        subgraph "Validation & Renderers"
            Validation["validationRules (core/src/browser/models/utils.ts)"]
            DynamicCtrl["DynamicControllerSetting (web-app/src/containers/dynamicControllerSetting/index.tsx)"]
            DropdownCtrl["DropdownControl (web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx)"]
        end
    end

    ExtSettings -.-> SettingProps
    ExtSettings -.-> BaseExt
    ModelParams -.-> ModelParamTypes
    ModelParams -.-> Validation
    DynamicUI -.-> DynamicCtrl

    BaseExt -- "registers via" --> SettingProps
    DynamicCtrl -- "renders" --> DropdownCtrl
    Validation -- "validates" --> ModelParamTypes
```

**Sources:** [core/src/types/setting/settingComponent.ts:1-17](), [core/src/browser/extension.ts:115-156](), [core/src/types/model/modelEntity.ts:103-132](), [core/src/browser/models/utils.ts:8-34](), [web-app/src/containers/dynamicControllerSetting/index.tsx:40-58]()

---

## Core Settings Management and Dynamic Controls

Extensions and core modules define configuration schemas using `SettingComponentProps`, which specify keys, titles, descriptions, and controller types (`slider`, `checkbox`, `input`, `dropdown`, `textarea`) [core/src/types/setting/settingComponent.ts:1-27](). 

The `BaseExtension` class provides built-in methods like `registerSettings`, `getSettings`, and `updateSettings` that handle merging stored configurations with new extension defaults and persisting them to `localStorage` under the extension's name [core/src/browser/extension.ts:115-226]().

UI generation is driven by the `DynamicControllerSetting` container, which inspects the `controllerType` and `controllerProps` to render the appropriate interactive control (such as `DropdownControl`, `InputControl`, or `SliderControl`) while honoring `disabledReason` flags [web-app/src/containers/dynamicControllerSetting/index.tsx:40-143]().

```mermaid
graph LR
    subgraph "Settings Flow"
        Extension["BaseExtension"] -->|registerSettings| LocalStore["localStorage"]
        LocalStore -->|getSettings| Manager["SettingComponentProps"]
        Manager -->|props| Renderer["DynamicControllerSetting"]
        Renderer -->|renders| Control["DropdownControl / SliderControl / InputControl"]
    end
```

**Sources:** [core/src/types/setting/settingComponent.ts:1-71](), [core/src/browser/extension.ts:115-226](), [web-app/src/containers/dynamicControllerSetting/index.tsx:40-143](), [web-app/src/containers/dynamicControllerSetting/DropdownControl.tsx:27-78]()

---

## Parameter Validation and Normalization

Model configurations and runtime settings are strictly validated and normalized before being passed to inference backends. The `core/src/browser/models/utils.ts` module implements `validationRules` for parameters like `temperature`, `top_p`, `ctx_len`, `ngl`, and `repeat_last_n` [core/src/browser/models/utils.ts:8-34]().

The helper `normalizeValue` ensures numeric parameters (e.g., converting floats to integers for context length or parallel slots) conform to expected types, while `extractModelLoadParams` and `extractInferenceParams` separate static initialization settings from dynamic runtime parameters [core/src/browser/models/utils.ts:43-182]().

```mermaid
graph TB
    subgraph "Parameter Processing"
        RawInput["Raw User Input"] --> Normalize["normalizeValue (core/src/browser/models/utils.ts)"]
        Normalize --> Validate["validationRules (core/src/browser/models/utils.ts)"]
        Validate -->|Valid| Split["extractModelLoadParams / extractInferenceParams"]
        Validate -->|Invalid| Fallback["Fallback to Origin Values"]
    end
```

**Sources:** [core/src/browser/models/utils.ts:8-182](), [core/src/types/model/modelEntity.ts:103-149]()

---

## Keyboard Shortcut System

Jan implements a centralized keyboard shortcut system that adapts to different operating systems (macOS vs Windows/Linux). Shortcuts are defined semantically and mapped to physical keys, allowing the UI to render platform-appropriate symbols.

**Sources:** [web-app/src/lib/shortcuts/types.ts:6-16](), [web-app/src/lib/shortcuts/const.ts:12-49](), [web-app/src/providers/KeyboardShortcuts.tsx:13-91]()

---

## Update Configuration

The system manages both application-level updates and backend binary updates (e.g., LlamaCPP) via updater hooks and settings routes.

**Sources:** [web-app/src/hooks/useAppUpdater.ts:53-139](), [web-app/src/routes/settings/general.tsx:194-206]()

---

## Child Pages

For deeper technical details on specific parts of the configuration system, please refer to the following child pages:

- [Settings Management](#10.1) — Detailed look at the `SettingComponentProps` system, how extensions register settings, settings routes, `localStorage` persistence, and the `DynamicControllerSetting` components.
- [Application Initialization](#10.2) — Covers the `DataProvider` and `ExtensionProvider` components, setup screen flow, and how the application initializes its state on startup.

---

## Summary

The Jan Configuration System provides a robust framework for personalization and control:
- **Schema-Driven Settings:** Extensions and core features define settings using typed structures like `SettingComponentProps` [core/src/types/setting/settingComponent.ts:1-17]().
- **Dynamic UI Generation:** The `DynamicControllerSetting` router dynamically renders input widgets based on configuration metadata [web-app/src/containers/dynamicControllerSetting/index.tsx:40-58]().
- **Strict Validation:** Utility modules validate and normalize model parameters to prevent backend failures [core/src/browser/models/utils.ts:8-72]().
- **Persistence Layer:** Settings are persisted via `BaseExtension` methods and Zustand stores backed by `localStorage` [core/src/browser/extension.ts:115-156]().

**Sources:** [core/src/types/setting/settingComponent.ts:1-71](), [core/src/browser/extension.ts:115-226](), [web-app/src/containers/dynamicControllerSetting/index.tsx:40-143](), [core/src/browser/models/utils.ts:8-182]()

---


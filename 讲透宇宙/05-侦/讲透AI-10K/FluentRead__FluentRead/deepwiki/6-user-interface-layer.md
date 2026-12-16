<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 6 User Interface Layer · fetched 2026-11-19 -->

# User Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/index.md](docs/config/index.md)
- [entrypoints/options/index.html](entrypoints/options/index.html)
- [entrypoints/options/main.ts](entrypoints/options/main.ts)
- [entrypoints/popup/main.ts](entrypoints/popup/main.ts)
- [src/app/popup/PopupApp.vue](src/app/popup/PopupApp.vue)
- [src/app/popup/popup.css](src/app/popup/popup.css)
- [src/core/config/interfaceAppearance.ts](src/core/config/interfaceAppearance.ts)
- [src/features/settings/ui/InterfaceSettings.vue](src/features/settings/ui/InterfaceSettings.vue)
- [src/features/settings/ui/components/PopupLayoutPreview.vue](src/features/settings/ui/components/PopupLayoutPreview.vue)
- [src/ui/styles/interface-skins.css](src/ui/styles/interface-skins.css)
- [src/ui/styles/interface-skins/compact.css](src/ui/styles/interface-skins/compact.css)
- [src/ui/styles/interface-skins/minimal.css](src/ui/styles/interface-skins/minimal.css)
- [styles/theme.css](styles/theme.css)
- [tests/interfaceAppearance.test.ts](tests/interfaceAppearance.test.ts)

</details>



FluentRead's user interface layer is built using **Vue 3** and **Element Plus**, distributed across three primary execution contexts: the browser action popup, the full-screen options settings center, and injected content script components. The UI layer is designed to be highly responsive to configuration changes, utilizing a shared `Config` state and plugin-based internationalization to ensure consistency across all views.

## Overview of UI Architecture

The interface layer bridges user intent with the underlying translation engines. It handles service selection, credential management, layout ordering, and real-time feature toggling. A dedicated view-model layer transforms raw configuration data into searchable and grouped structures for the UI.

### UI Component Relationship
```mermaid
graph TD
    subgraph "Extension Contexts"
        POP["PopupApp.vue (src/app/popup/PopupApp.vue)"]
        OPT["Options Page (entrypoints/options/main.ts)"]
        CS["Content Scripts (Injected UI)"]
    end

    subgraph "View Model & Logic"
        SCV["serviceCatalog.ts (Search/Group Logic)"]
        CONF["Config Persistence (services/config/store.ts)"]
        I18N["i18n (core/i18n, ui/i18n.ts)"]
    end

    POP -->|mountPopupApp| SCV
    OPT -->|mountOptionsApp| SCV
    POP -.->|Message Bus| CS
    SCV -->|reads| CONF
    POP -->|hydration| CONF
    OPT -->|hydration| CONF
    POP -->|uses| I18N
    OPT -->|uses| I18N
    CS -->|uses| I18N
```
Sources: [entrypoints/popup/main.ts:1-9](), [entrypoints/options/main.ts:1-9](), [src/app/popup/PopupApp.vue:1-6](), [src/ui/i18n.ts:1-11]()

---

## 6.1 Popup Interface

The Popup serves as the primary control center for quick interactions, hosted via `PopupApp.vue` [src/app/popup/PopupApp.vue:1-1442]() and styled by `popup.css` [src/app/popup/popup.css:1-539](). It is designed with configurable widths per skin and blocks early interaction via the `:inert` attribute until configuration hydration completes [src/app/popup/PopupApp.vue:9-22](). An initial language onboarding screen (`UiLanguageOnboarding`) handles first-run setup [src/app/popup/PopupApp.vue:24-28]().

For details, see [Popup Interface](#6.1).
Sources: [src/app/popup/PopupApp.vue:1-1442](), [src/app/popup/popup.css:1-539]()

---

## 6.2 Options / Settings Center

The Options settings center provides a comprehensive environment for detailed configuration [docs/config/index.md:1-37](). Managed via `OptionsApp.vue` and organized through `SettingsSections.vue` and `InterfaceSettings.vue`, it exposes panes for general behavior, translation services, prompts, OCR, and the popup layout workbench [src/features/settings/ui/InterfaceSettings.vue:1-596]().

For details, see [Options / Settings Center](#6.2).
Sources: [docs/config/index.md:1-37](), [src/features/settings/ui/InterfaceSettings.vue:1-596]()

### 6.2.1 Popup Layout Workbench

The popup layout editor subsystem (`PopupLayoutEditor.vue`, `PopupLayoutPreview.vue`, and the `usePopupLayoutReorder` composable) empowers users to customize module ordering, quick-feature visibility, and arrangement [src/features/settings/ui/components/PopupLayoutPreview.vue:1-674](). Changes are validated through robust unit suites [tests/interfaceAppearance.test.ts:100-158]().

For details, see [Options / Settings Center](#6.2).
Sources: [src/features/settings/ui/components/PopupLayoutPreview.vue:1-674](), [tests/interfaceAppearance.test.ts:100-158]()

### 6.2.2 Interface Skins and Theming

Defined in `src/core/config/interfaceAppearance.ts`, the interface skin registry supports multiple utility and palette-based visual motifs (`default`, `minimal`, `compact`, `contrast`, `cheese`, `ocean`, `matcha`, `sakura`, `emoji`, `midnight`, `paper`, `aurora`, `arcade`, `sunset`) [src/core/config/interfaceAppearance.ts:8-176](). These are assembled via modular stylesheets (`interface-skins.css`, `minimal.css`, `compact.css`) to govern density, spacing, and CSS token bindings [src/ui/styles/interface-skins.css:1-35](), [src/ui/styles/interface-skins/minimal.css:1-12](), [src/ui/styles/interface-skins/compact.css:1-12]().

For details, see [Options / Settings Center (#6.2)](._).
Sources: [src/core/config/interfaceAppearance.ts:8-176](), [src/ui/styles/interface-skins.css:1-35](), [src/ui/styles/interface-skins/minimal.css:1-12](), [src/ui/styles/interface-skins/compact.css:1-12]()

---

## 6.3 Injected Content UI Components

Injected UI components operate directly within host web pages, isolated via **Shadow DOM** to prevent CSS leakage or conflict. This layer includes `FloatingBall`, `SelectionTranslator`, area translation overlays, progress panels, and reading panels.

For details, see [Injected Content UI Components](#6.3).
Sources: [src/app/content/index.ts:1-50]()

---

## Shared UI Components and Styling Tokens

Shared UI components leverage global CSS variables defined in `src/ui/styles/tokens.css` and `styles/theme.css` to manage styling tokens across both light and dark modes.

- **Styling Tokens**: Handle color-schemes, component backgrounds, and typography [styles/theme.css:1-39]().
- **Element Plus Integration**: Extended with custom style overrides for dropdowns, inputs, and collapse components [styles/theme.css:41-119]().

### Dark Mode Variable Overrides
```mermaid
graph TD
    A[":root (Light Mode Defaults)"] --> B["--fr-bg-color: #ffffff;"]
    A --> C["--fr-text-color: #000000;"]
    A --> D["--fr-border-color: #dcdfe6;"]

    E[":root.dark (Dark Mode Overrides)"] --> F["--fr-bg-color: #1a1a1a;"]
    E --> G["--fr-text-color: #ffffff;"]
    E --> H["--fr-border-color: #4c4c4c;"]

    F --> I["Element Plus Components (e.g., .el-input__wrapper)"]
    G --> J["Element Plus Components (e.g., .el-select-dropdown__item)"]
    H --> K["Element Plus Components (e.g., .el-select-dropdown)"]
```
Sources: [styles/theme.css:1-39]()

---

## 6.4 Internationalization (UI i18n)

The UI supports multi-language capabilities through `src/core/i18n` message catalogs covering 7 locales, structured around the `MessageCatalog` type [src/core/i18n/types.ts:1-9](). Language resolution maps browser environments to supported UI locales via `resolveUiLanguageFromLocale` [src/core/i18n/language.ts:1-8](), while `src/ui/i18n.ts` supplies the Vue i18n plugin and the `v-ui-i18n` directive for runtime element localization.

For details, see [Internationalization (UI i18n)](#6.4).
Sources: [src/core/i18n/types.ts:1-9](), [src/core/i18n/language.ts:1-8](), [src/ui/i18n.ts:1-11]()

---


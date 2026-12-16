<!-- source: DeepWiki mcp.deepwiki.com · repo cjpais/Handy · page 6 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/components/settings/general/GeneralSettings.tsx](src/components/settings/general/GeneralSettings.tsx)
- [src/components/ui/Input.tsx](src/components/ui/Input.tsx)
- [src/components/ui/Textarea.tsx](src/components/ui/Textarea.tsx)

</details>



This page documents Handy's React-based frontend UI components, navigation structures, and user interaction patterns. Handy's UI layer is built with React and TypeScript, leveraging Vite for bundling and Tailwind CSS for styling [package.json:21-62](). For specific details on sub-topics, see the child pages:
- Settings UI: [Settings Interface](#6.1)
- First-run experience: [Onboarding Flow](#6.2)
- State synchronization: [State Management](#6.3)
- Tray menu operations: [System Tray Integration](#6.4)
- History and release notes: [History, Updates and What's New](#6.5)

---

## Overview

The user interface consists of three primary desktop surfaces: the main settings window driven by a sidebar layout [src/components/Sidebar.tsx:84-126](), the floating recording overlay window, and the system tray menu. The frontend leverages Zustand for state management and `react-i18next` for multi-language support [src/components/Sidebar.tsx:2-6]().

```mermaid
graph TB
    subgraph "Frontend Code Entities"
        Sidebar["Sidebar.tsx"]
        General["GeneralSettings.tsx"]
        ModelCard["ModelSettingsCard.tsx"]
        Input["Input.tsx"]
        Textarea["Textarea.tsx"]
    end
    
    subgraph "Runtime Systems"
        Config["SECTIONS_CONFIG"]
        Store["useSettings Hook"]
    end
    
    Sidebar -->|"Renders via"| Config
    Config -->|"Points to"| General
    General -->|"Includes"| ModelCard
    General -->|"Uses"| Input
    General -->|"Uses"| Textarea
    General -->|"Reads state via"| Store
```
**Sources:** [src/components/Sidebar.tsx:1-126](), [src/components/settings/general/GeneralSettings.tsx:1-56](), [src/components/ui/Input.tsx:1-32](), [src/components/ui/Textarea.tsx:1-27]()

---

## Component Hierarchy and Navigation

Navigation across configuration views is centralized in the `Sidebar` component [src/components/Sidebar.tsx:84-126](). The sidebar dynamically filters available settings sections based on feature flags and settings defined in `SECTIONS_CONFIG` [src/components/Sidebar.tsx:34-77]().

```mermaid
graph LR
    subgraph "Navigation State"
        Active["activeSection State"]
        OnChange["onSectionChange Callback"]
    end
    
    subgraph "Code Components"
        Side["Sidebar.tsx"]
        Gen["GeneralSettings.tsx"]
        Mod["ModelsSettings.tsx"]
        Adv["AdvancedSettings.tsx"]
    end
    
    Side -->|"Reads"| Active
    Side -->|"Triggers"| OnChange
    OnChange -->|"Switches to"| Gen
    OnChange -->|"Switches to"| Mod
    OnChange -->|"Switches to"| Adv
```
**Sources:** [src/components/Sidebar.tsx:34-126]()

For comprehensive details on individual settings pages such as sidebar navigation primitives and debug sections, refer to [Settings Interface](#6.1). For setup and migration flows, see [Onboarding Flow](#6.2).

---

## Reusable UI Primitives

Handy implements a design system of atomic UI components to maintain visual consistency across settings panels and dialogs:
- **`Input`**: Styled form text inputs supporting `default` and `compact` variants with hover and focus ring transitions [src/components/ui/Input.tsx:7-32]().
- **`Textarea`**: Multi-line text inputs supporting customizable height and resizing options [src/components/ui/Textarea.tsx:8-27]().
- **`SettingsGroup`**: Grouping container used across `GeneralSettings` to organize configuration blocks [src/components/settings/general/GeneralSettings.tsx:29-53]().

**Sources:** [src/components/ui/Input.tsx:7-32](), [src/components/ui/Textarea.tsx:8-27](), [src/components/settings/general/GeneralSettings.tsx:29-53]()

---

## State Management and Platform Integration

The frontend synchronizes state asynchronously with the Rust backend via Tauri IPC commands. For details on Zustand stores, bindings, and optimistic updates, see [State Management](#6.3). For system tray icon states, quick actions, and secure input warnings, see [System Tray Integration](#6.4).

---


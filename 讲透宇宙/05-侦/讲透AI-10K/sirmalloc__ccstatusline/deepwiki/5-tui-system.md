<!-- source: DeepWiki mcp.deepwiki.com · repo sirmalloc/ccstatusline · page 5 TUI System · fetched 2026-11-19 -->

# TUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/App.tsx](src/tui/App.tsx)
- [src/tui/__tests__/App.test.ts](src/tui/__tests__/App.test.ts)
- [src/tui/components/ItemsEditor.tsx](src/tui/components/ItemsEditor.tsx)
- [src/tui/components/MainMenu.tsx](src/tui/components/MainMenu.tsx)
- [src/tui/components/index.ts](src/tui/components/index.ts)
- [src/tui/components/items-editor/__tests__/input-handlers.test.ts](src/tui/components/items-editor/__tests__/input-handlers.test.ts)
- [src/tui/components/items-editor/input-handlers.ts](src/tui/components/items-editor/input-handlers.ts)
- [src/types/Widget.ts](src/types/Widget.ts)
- [src/utils/__tests__/renderer-exclude-auto-align.test.ts](src/utils/__tests__/renderer-exclude-auto-align.test.ts)
- [src/widgets/CustomCommand.tsx](src/widgets/CustomCommand.tsx)

</details>



The TUI (Terminal User Interface) System provides an interactive configuration interface for `ccstatusline`, built on React and [Ink](https://github.com/vadimdemedes/ink). It allows users to configure status line widgets, colors, powerline settings, and installation options through a terminal-based interface with keyboard navigation and real-time preview.

For details about the underlying widget architecture that the TUI configures, see [Widget System](#4). For information about the CLI entry point that launches the TUI, see [CLI Entry Point](#3.1).

## Overview

The TUI system transforms the complex task of configuring status line widgets into an intuitive, interactive experience. Rather than manually editing JSON configuration files, users can navigate through structured menus, add and remove widgets with keyboard shortcuts, and see live previews of their changes.

The system is implemented as a collection of React components in `src/tui/components/` that render to the terminal via Ink. The `App` component in `src/tui/App.tsx` serves as the central state manager, coordinating transitions between different screens like the `MainMenu`, `ItemsEditor`, and `ColorMenu` [src/tui/App.tsx:114-132]().

## TUI Architecture

The TUI system follows a component-based architecture with clear separation between navigation, editing, and state management concerns. The `App` component manages the top-level `AppScreen` state and handles persistence via `saveSettings` and `saveInstallationMetadata` [src/tui/App.tsx:43-44]().

### TUI Entity Map
This diagram maps high-level TUI concepts to their specific code implementations.

```mermaid
graph TB
    subgraph "TUI Entry Points"
        CLI["CLI Entry Point<br/>src/ccstatusline.ts"]
        TUILauncher["App Component<br/>src/tui/App.tsx"]
    end
    
    subgraph "React/Ink Framework"
        InkRuntime["Ink Runtime<br/>ink:2-8"]
        ReactComponents["React Components<br/>src/tui/components/"]
        UseInputHook["useInput Hook<br/>ink:7"]
    end
    
    subgraph "Core TUI Components"
        MainMenu["MainMenu<br/>src/tui/components/MainMenu.tsx"]
        ItemsEditor["ItemsEditor<br/>src/tui/components/ItemsEditor.tsx"]
        LineSelector["LineSelector<br/>src/tui/components/LineSelector.tsx"]
        InstallMenu["InstallMenu<br/>src/tui/components/InstallMenu.tsx"]
    end
    
    subgraph "State Management"
        SettingsState["Settings State<br/>src/types/Settings.ts"]
        AppScreenState["AppScreen Type<br/>src/tui/App.tsx:114"]
        ConfirmState["ConfirmDialogState<br/>src/tui/App.tsx:136"]
    end
    
    subgraph "External Integration"
        WidgetRegistry["Widget Registry<br/>src/utils/widgets.ts"]
        ConfigUtil["Config Utilities<br/>src/utils/config.ts"]
        ClaudeSettings["Claude Settings<br/>src/utils/claude-settings.ts"]
    end
    
    CLI --> TUILauncher
    TUILauncher --> InkRuntime
    InkRuntime --> ReactComponents
    ReactComponents --> UseInputHook
    
    ReactComponents --> MainMenu
    ReactComponents --> ItemsEditor
    ReactComponents --> LineSelector
    ReactComponents --> InstallMenu
    
    MainMenu --> AppScreenState
    SettingsState --> TUILauncher
    TUILauncher --> ConfigUtil
    TUILauncher --> ClaudeSettings
```

Sources: [src/tui/App.tsx:1-132](), [src/tui/components/MainMenu.tsx:15-28](), [src/tui/components/ItemsEditor.tsx:63-68](), [src/tui/components/index.ts:1-19]()

## Component Interaction Flow

The TUI components interact through a well-defined navigation and state management pattern. Navigation is primarily driven by callbacks like `onSelect`, `onUpdate`, and `onBack` passed from the parent `App` component to its children [src/tui/components/MainMenu.tsx:31](), [src/tui/components/ItemsEditor.tsx:49-50]().

### Navigation Data Flow
This diagram illustrates how user input flows from the keyboard through the component hierarchy to update the system state.

```mermaid
graph LR
    subgraph "User Input Flow"
        KeyboardInput["Keyboard Input<br/>Arrow Keys, Enter, ESC"]
        UseInputHook["useInput Hook<br/>ink:7"]
        InputHandlers["Input Handlers<br/>src/tui/components/items-editor/input-handlers.ts"]
    end
    
    subgraph "Navigation Pattern"
        MainMenuComponent["MainMenu Component<br/>onSelect Callback"]
        ItemsEditorComponent["ItemsEditor Component<br/>onUpdate Callback"]
        ScreenTransition["Screen Transition<br/>setScreen State Change"]
    end
    
    subgraph "Persistence"
        SaveSettings["saveSettings<br/>src/utils/config.ts:44"]
        InstallMetadata["saveInstallationMetadata<br/>src/utils/config.ts:43"]
    end
    
    KeyboardInput --> UseInputHook
    UseInputHook --> InputHandlers
    InputHandlers --> MainMenuComponent
    MainMenuComponent --> ScreenTransition
    ScreenTransition --> ItemsEditorComponent
    
    ItemsEditorComponent --> SaveSettings
    ScreenTransition --> InstallMetadata
```

Sources: [src/tui/components/items-editor/input-handlers.ts:135-153](), [src/tui/components/ItemsEditor.tsx:105-110](), [src/tui/App.tsx:43-44]()

## Key User Interaction Patterns

The TUI system implements several standardized interaction patterns to provide an efficient configuration experience:

### Navigation and Selection
Navigation is standardized using the `List` component, which provides arrow-key navigation and descriptions for menu items [src/tui/components/List.tsx:103-105]().

| Input | Action | Component |
|-------|--------|-----------|
| `↑↓` | Navigate menu items | `List`, `ItemsEditor` |
| `Enter` | Select item or confirm | `List`, `ItemsEditor`, `handlePickerInputMode` |
| `ESC` | Go back or cancel | `ItemsEditor`, `FlowNotice`, `handlePickerInputMode` |
| `a` | Add a new widget | `ItemsEditor` (via `openWidgetPicker`) |
| `d` | Delete selected widget | `ItemsEditor` |
| `m` | Enter Move Mode to reorder | `ItemsEditor` (via `setMoveMode`) |

### Widget Picking and Editing
The `ItemsEditor` provides a sophisticated interface for managing status line content:
*   **Widget Picker**: Allows searching the widget catalog by category or query [src/tui/components/ItemsEditor.tsx:138-154]().
*   **Input Handlers**: Dedicated logic for handling different input modes like `normal`, `move`, and `picker` [src/tui/components/items-editor/input-handlers.ts:19-25]().
*   **Custom Editors**: Widgets can provide their own React components for specialized configuration, such as the `CustomCommandEditor` [src/widgets/CustomCommand.tsx:140-154]().

### Version Safety
The TUI includes a safety check for "pinned" installations. If the running TUI version differs from the version pinned in Claude Code, it prompts the user to update the global package to ensure configuration compatibility [src/tui/App.tsx:241-249]().

Sources: [src/tui/components/ItemsEditor.tsx:63-68](), [src/tui/components/items-editor/input-handlers.ts:153-165](), [src/tui/App.tsx:201-226](), [src/widgets/CustomCommand.tsx:114-125]()

## TUI Child Pages

For more detailed technical information, see the following child pages:

- [TUI Architecture](#5.1) — Detailed look at the React/Ink framework usage, component hierarchy, and the input handling system.
- [Configuration Screens](#5.2) — In-depth guide to specific screens including the `MainMenu`, `ItemsEditor`, `ColorMenu`, and installation management.

Sources: [src/tui/App.tsx:77-101](), [src/tui/components/MainMenu.tsx:82-178]()

---


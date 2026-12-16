<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRA/OpenRA · page 5 User Interface and Settings · fetched 2026-11-12 -->

# User Interface and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OpenRA.Game/Settings.cs
- OpenRA.Game/Widgets/Widget.cs
- OpenRA.Mods.Common/Widgets/BackgroundWidget.cs
- OpenRA.Mods.Common/Widgets/ButtonWidget.cs
- OpenRA.Mods.Common/Widgets/CheckboxWidget.cs
- OpenRA.Mods.Common/Widgets/DropDownButtonWidget.cs
- OpenRA.Mods.Common/Widgets/EditorViewportControllerWidget.cs
- OpenRA.Mods.Common/Widgets/HotkeyEntryWidget.cs
- OpenRA.Mods.Common/Widgets/LabelWidget.cs
- OpenRA.Mods.Common/Widgets/Logic/CommandHistory.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/ActorEditLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/CommonSelectorLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Editor/MapEditorLogic.cs
- OpenRA.Mods.Common/Widgets/Logic/Ingame/AddFactionSuffixLogic.cs
- OpenRA.Mods.Common/Widgets/ProductionTabsWidget.cs
- OpenRA.Mods.Common/Widgets/ScrollPanelWidget.cs
- OpenRA.Mods.Common/Widgets/TextFieldWidget.cs
- OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs
- OpenRA.Mods.Common/Widgets/WidgetUtils.cs
- mods/cnc/chrome.yaml
- mods/cnc/chrome/editor.yaml
- mods/cnc/chrome/settings.yaml
- mods/cnc/fluent/chrome.ftl
- mods/cnc/metrics.yaml
- mods/cnc/uibits/chrome.png
- mods/common/chrome/editor.yaml
- mods/common/chrome/settings.yaml
- mods/common/fluent/chrome.ftl
- mods/common/fluent/common.ftl
- mods/common/hotkeys/editor.yaml
- mods/common/metrics.yaml
- mods/d2k/chrome.yaml
- mods/d2k/metrics.yaml
- mods/d2k/uibits/dialog.png
- mods/d2k/uibits/loadscreen.png
- mods/ra/chrome.yaml
- mods/ra/metrics.yaml
- mods/ra/uibits/dialog.png
- mods/ts/chrome.yaml
- mods/ts/metrics.yaml
- mods/ts/uibits/dialog.png
- mods/ts/uibits/loadscreen.png

</details>



This document provides an overview of OpenRA's user interface framework and configuration system. It covers the architecture that manages player settings, renders menus and in-game UI, and handles player interaction with the game.

For detailed information about specific subsystems:
- Settings persistence and module architecture, see [Settings System](#5.1)
- Widget framework, Chrome UI definitions, and viewport control, see [UI Framework and Widgets](#5.2)
- Lobby interfaces, multiplayer setup, and menu systems, see [Lobby and Menus](#5.3)

For game orchestration and lifecycle management, see [Game Orchestration and Lifecycle](#3.1).

## Architecture Overview

OpenRA separates UI concerns into three primary layers: **Settings Management** (persistent configuration), **Widget Framework** (declarative UI rendering), and **Chrome Logic** (UI behavior and interaction). This separation allows configuration to be data-driven via YAML, UI layouts to be mod-specific, and game logic to remain independent of presentation.

### UI and Settings Component Relationships

```mermaid
graph TB
    subgraph "Settings Layer"
        SettingsFile["settings.yaml<br/>(Platform.SupportDir)"]
        Settings["Settings<br/>OpenRA.Game/Settings.cs"]
        SettingsModules["Settings Modules"]
        GameSettings["GameSettings"]
        GraphicSettings["GraphicSettings"]
        SoundSettings["SoundSettings"]
        PlayerSettings["PlayerSettings"]
        ServerSettings["ServerSettings"]
        DebugSettings["DebugSettings"]
    end
    
    subgraph "Widget Framework Layer"
        ChromeYAML["chrome/*.yaml<br/>mod-specific"]
        WidgetLoader["WidgetLoader"]
        ChromeProvider["ChromeProvider"]
        ChromeMetrics["ChromeMetrics"]
        WidgetTree["Widget Tree"]
        Ui["Ui (Static)"]
    end
    
    subgraph "Logic Layer"
        ChromeLogic["ChromeLogic<br/>Base class"]
        LobbyLogic["LobbyLogic"]
        SettingsLogic["SettingsLogic"]
        IngameChatLogic["IngameChatLogic"]
        ViewportController["ViewportControllerWidget"]
    end
    
    subgraph "Game Integration"
        Game["Game<br/>Game.cs"]
        ModData["ModData"]
        World["World"]
        OrderManager["OrderManager"]
    end
    
    SettingsFile -->|"Loads"| Settings
    Settings -->|"Contains"| SettingsModules
    SettingsModules -->|"Typed modules"| GameSettings
    SettingsModules -->|"Typed modules"| GraphicSettings
    SettingsModules -->|"Typed modules"| SoundSettings
    SettingsModules -->|"Typed modules"| PlayerSettings
    SettingsModules -->|"Typed modules"| ServerSettings
    SettingsModules -->|"Typed modules"| DebugSettings
    
    Game -->|"Game.Settings"| Settings
    Game -->|"OpenWindow/LoadWidget"| Ui
    
    ChromeYAML -->|"Parsed by"| WidgetLoader
    WidgetLoader -->|"Creates"| WidgetTree
    ChromeProvider -->|"Provides styling"| WidgetTree
    ChromeMetrics -->|"Provides metrics"| WidgetTree
    Ui -->|"Manages"| WidgetTree
    
    WidgetTree -->|"Instantiates"| ChromeLogic
    ChromeLogic -->|"Derived classes"| LobbyLogic
    ChromeLogic -->|"Derived classes"| SettingsLogic
    ChromeLogic -->|"Derived classes"| IngameChatLogic
    WidgetTree -->|"Contains"| ViewportController
    
    LobbyLogic -->|"Uses"| OrderManager
    LobbyLogic -->|"Accesses"| Settings
    SettingsLogic -->|"Modifies"| Settings
    ViewportController -->|"Controls viewport"| World
    
    ModData -->|"WidgetLoader"| WidgetLoader
```

**Sources:**
- [OpenRA.Game/Settings.cs:381-415]()
- [OpenRA.Game/Widgets/Widget.cs:24-38]()
- [OpenRA.Game/Settings.cs:51-88]()

## Settings System Architecture

The `Settings` class manages all persistent configuration via a modular architecture. Each category of settings is defined as a `SettingsModule` ([OpenRA.Game/Settings.cs:51-88]()) subclass with a `YamlNode` attribute specifying its serialization key.

### Settings Module Categories

| Module Class | YAML Key | Purpose | File Reference |
|--------------|----------|---------|----------------|
| `PlayerSettings` | `Player` | Player identity (name, color, server) | [OpenRA.Game/Settings.cs:307-315]() |
| `GameSettings` | `Game` | Gameplay preferences (scrolling, UI behavior) | [OpenRA.Game/Settings.cs:317-379]() |
| `GraphicSettings` | `Graphics` | Display settings (resolution, vsync, framerate) | [OpenRA.Game/Settings.cs:235-283]() |
| `SoundSettings` | `Sound` | Audio configuration (volumes, device selection) | [OpenRA.Game/Settings.cs:285-305]() |
| `ServerSettings` | `Server` | Multiplayer server configuration | [OpenRA.Game/Settings.cs:90-184]() |
| `DebugSettings` | `Debug` | Developer and diagnostic options | [OpenRA.Game/Settings.cs:186-233]() |

Settings are accessed globally via `Game.Settings`.

### Settings Load/Save Flow

```mermaid
sequenceDiagram
    participant Main as Game Startup
    participant Settings as Settings
    participant Module as SettingsModule
    participant YAML as settings.yaml
    participant Field as FieldLoader
    
    Main->>Settings: InitializeSettings(args)
    Settings->>YAML: Load settings.yaml
    YAML-->>Settings: MiniYaml nodes
    
    loop For each module
        Settings->>Module: GetOrCreate<T>()
        Module->>Module: Create instance
        Settings->>Field: FieldLoader.Load(module, yaml)
        Field->>Module: Set field values
        Settings->>Main: Override with args
        Settings->>Module: Store in TypeDictionary
    end
    
    Settings-->>Main: Settings instance
    
    Note over Main,Settings: Runtime modifications...
    
    Main->>Module: module.Save()
    Module->>Module: Commit()
    Module->>Settings: Save(false)
    Settings->>YAML: Write to settings.yaml
```

**Sources:**
- [OpenRA.Game/Settings.cs:396-479]()
- [OpenRA.Game/Settings.cs:66-87]()

### Key Settings Properties

**GameSettings** ([OpenRA.Game/Settings.cs:317-379]()):
- `ViewportEdgeScroll`, `ViewportEdgeScrollMargin`: Edge scrolling configuration.
- `MouseControlStyle`: Classic/Modern/OtherRTS mouse behavior.
- `MouseScrollType`: Disabled/Standard/Inverted/Joystick scrolling.
- `StatusBars`, `TargetLines`: Visual preference enums.

**GraphicSettings** ([OpenRA.Game/Settings.cs:235-283]()):
- `Mode`: Windowed/Fullscreen/PseudoFullscreen.
- `CapFramerate`, `MaxFramerate`: Framerate limiting.
- `UIScale`, `ViewportDistance`: UI and viewport scaling.

**SoundSettings** ([OpenRA.Game/Settings.cs:285-305]()):
- `SoundVolume`, `MusicVolume`, `VideoVolume`: Audio levels (0.0-1.0).
- `Mute`, `MuteBackgroundMusic`: Muting controls.

**Sources:**
- [OpenRA.Game/Settings.cs:317-379]()
- [OpenRA.Game/Settings.cs:235-283]()
- [OpenRA.Game/Settings.cs:285-305]()

## Widget Framework Overview

OpenRA's UI is built on a hierarchical widget system defined in YAML files located in `mods/*/chrome/*.yaml`. The static `Ui` class ([OpenRA.Game/Widgets/Widget.cs:24-187]()) manages the root widget and focus.

### Widget System Architecture

```mermaid
graph TB
    subgraph "Widget Definition (YAML)"
        ChromeFile["mods/mod/chrome/settings.yaml"]
        WidgetDef["Container@SETTINGS_PANEL"]
        ChildDef["Button@BACK_BUTTON"]
        LogicAttr["Logic: SettingsLogic"]
    end
    
    subgraph "Widget Loading"
        WidgetLoader["WidgetLoader"]
        ObjectCreator["ObjectCreator"]
        FieldLoader["FieldLoader"]
    end
    
    subgraph "Widget Tree (Runtime)"
        RootWidget["Widget Instance"]
        Children["Children List"]
        LogicObject["ChromeLogic Instance"]
    end
    
    subgraph "Rendering Pipeline"
        UiRoot["Ui.Root"]
        TickOuter["TickOuter()"]
        DrawOuter["DrawOuter()"]
    end
    
    ChromeFile -->|"Parsed by"| WidgetLoader
    WidgetDef -->|"Defines"| WidgetLoader
    LogicAttr -->|"Instantiates"| ObjectCreator
    
    WidgetLoader -->|"Creates"| RootWidget
    ObjectCreator -->|"Creates"| LogicObject
    FieldLoader -->|"Loads properties"| RootWidget
    
    LogicObject -->|"Attached to"| RootWidget
    RootWidget -->|"Contains"| Children
    
    UiRoot -->|"Root widget"| RootWidget
    TickOuter -->|"Per widget"| RootWidget
    DrawOuter -->|"Per widget"| RootWidget
```

**Sources:**
- [OpenRA.Game/Widgets/Widget.cs:212-258]()
- [OpenRA.Game/Widgets/Widget.cs:24-105]()
- [mods/common/chrome/settings.yaml:1-15]()

### Widget Interaction

Widgets follow a consistent lifecycle and receive input events via the `Ui` static class:
- `HandleInput(MouseInput mi)`: Dispatches mouse events to focused or under-cursor widgets ([OpenRA.Game/Widgets/Widget.cs:112-140]()).
- `HandleKeyPress(KeyInput e)`: Dispatches keyboard events to `KeyboardFocusWidget` ([OpenRA.Game/Widgets/Widget.cs:145-151]()).
- `OpenWindow(string id)`: Loads and pushes a new widget window onto the `WindowList` stack ([OpenRA.Game/Widgets/Widget.cs:68-83]()).

**Sources:**
- [OpenRA.Game/Widgets/Widget.cs:112-160]()
- [OpenRA.Game/Widgets/Widget.cs:46-83]()

## ChromeLogic System

`ChromeLogic` ([OpenRA.Game/Widgets/Widget.cs:189-196]()) classes bind behavior to widget trees. Logic classes are defined in YAML and instantiated during widget loading.

### Example: Settings Panel Implementation

The settings panel demonstrates the full UI stack integration. The YAML definition ([mods/common/chrome/settings.yaml:1-10]()) binds `SettingsLogic` to the `SETTINGS_PANEL` container.

```mermaid
graph LR
    subgraph "settings.yaml Definition"
        Panel["Container@SETTINGS_PANEL"]
        Logic["Logic: SettingsLogic"]
        Tabs["Tab Buttons"]
    end
    
    subgraph "SettingsLogic"
        Constructor["SettingsLogic(widget, args)"]
        TabHandlers["Tab Click Handlers"]
    end
    
    subgraph "Settings Modules"
        GameSettings2["GameSettings"]
        GraphicSettings2["GraphicSettings"]
        SoundSettings2["SoundSettings"]
    end
    
    Panel -->|"Instantiates"| Constructor
    TabHandlers -->|"Reset values"| GameSettings2
    TabHandlers -->|"Reset values"| GraphicSettings2
    TabHandlers -->|"Reset values"| SoundSettings2
```

**Sources:**
- [mods/common/chrome/settings.yaml:1-10]()
- [mods/cnc/chrome/settings.yaml:1-10]()
- [OpenRA.Game/Widgets/Widget.cs:189-196]()

## Viewport Control

`ViewportControllerWidget` ([OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:26-27]()) manages camera movement and zooming. It supports:
- **Edge Scrolling**: Triggered when the mouse is near window boundaries ([OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:195-197]()).
- **Joystick Scrolling**: Enabled via settings, allowing proportional movement ([OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:185-192]()).
- **Hotkeys**: Zooming and jumping to map edges ([OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:31-42]()).

**Sources:**
- [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:26-104]()
- [OpenRA.Mods.Common/Widgets/ViewportControllerWidget.cs:183-197]()

## Summary

OpenRA's UI and Settings system provides:
1. **Modular Settings**: Type-safe modules with automatic YAML serialization ([OpenRA.Game/Settings.cs:51-88]()).
2. **Declarative UI**: Hierarchical widget trees defined in data ([OpenRA.Game/Widgets/Widget.cs:212-258]()).
3. **Logic Separation**: Behavior is encapsulated in `ChromeLogic` objects ([OpenRA.Game/Widgets/Widget.cs:189-196]()).
4. **Mod-Specific Chrome**: Visual assets (images, regions) defined in `chrome.yaml` for each mod ([mods/cnc/chrome.yaml:1-13]()).

**Sources:**
- [OpenRA.Game/Settings.cs:51-88]()
- [OpenRA.Game/Widgets/Widget.cs:24-187]()
- [mods/ra/chrome.yaml:1-27]()

---


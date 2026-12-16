<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 11 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets-raw/sprites/ui/discord-banner.png
- core/src/mindustry/ai/RtsAI.java
- core/src/mindustry/core/NetClient.java
- core/src/mindustry/core/NetServer.java
- core/src/mindustry/core/UI.java
- core/src/mindustry/entities/comp/PlayerComp.java
- core/src/mindustry/entities/comp/SyncComp.java
- core/src/mindustry/entities/comp/WorldLabelComp.java
- core/src/mindustry/game/EventType.java
- core/src/mindustry/io/TypeIO.java
- core/src/mindustry/net/Administration.java
- core/src/mindustry/net/ArcNetProvider.java
- core/src/mindustry/net/Net.java
- core/src/mindustry/net/NetConnection.java
- core/src/mindustry/net/Packets.java
- core/src/mindustry/net/SteamAdmin.java
- core/src/mindustry/net/Streamable.java
- core/src/mindustry/ui/Menus.java
- core/src/mindustry/ui/Styles.java
- core/src/mindustry/ui/dialogs/HostDialog.java
- core/src/mindustry/ui/dialogs/PausedDialog.java
- core/src/mindustry/ui/fragments/LoadingFragment.java
- core/src/mindustry/ui/fragments/MenuFragment.java
- desktop/src/mindustry/desktop/steam/SNet.java
- server/src/mindustry/server/ServerControl.java

</details>



The User Interface system provides the graphical interface layer for Mindustry, managing all menus, dialogs, HUD elements, and player interactions. This system is built on the Arc framework's Scene2d UI library and handles everything from the main menu to in-game overlays and settings screens.

For information about input handling and control schemes, see [Input and Control](#5). For rendering of world elements, see [Rendering System](#2.4).

## Overview and Architecture

The UI system is initialized in the `UI` class [core/src/mindustry/core/UI.java:36-244]() which serves as the central manager for all interface components. The system is divided into two main contexts: **menu UI** (main menu, server browser) and **game UI** (HUD, minimap, chat).

```mermaid
graph TB
    subgraph "UI Manager (UI.java)"
        UIClass["UI Class<br/>Core Initialization"]
        MenuGroup["menuGroup<br/>WidgetGroup"]
        HudGroup["hudGroup<br/>WidgetGroup"]
    end
    
    subgraph "Dialog System"
        BaseDialog["BaseDialog<br/>Base Class"]
        ModsDialog["ModsDialog"]
        SettingsDialog["SettingsMenuDialog"]
        JoinDialog["JoinDialog"]
        PlanetDialog["PlanetDialog"]
        CustomGame["CustomGameDialog"]
        OtherDialogs["20+ Other Dialogs"]
    end
    
    subgraph "Fragment System"
        HudFrag["HudFragment<br/>In-game Overlay"]
        MenuFrag["MenuFragment<br/>Main Menu"]
        ChatFrag["ChatFragment"]
        MinimapFrag["MinimapFragment"]
        ConsoleFrag["ConsoleFragment"]
        ListFrag["PlayerListFragment"]
    end
    
    subgraph "Scene2d Integration"
        CoreScene["Core.scene<br/>Scene Root"]
        Input["Core.input<br/>Input Processor"]
    end
    
    subgraph "Style System"
        Tex["Tex<br/>Textures & Drawables"]
        Icon["Icon<br/>Icon Atlas"]
        Styles["Styles<br/>UI Styles"]
        Fonts["Fonts<br/>Font Loading"]
    end
    
    UIClass --> MenuGroup
    UIClass --> HudGroup
    UIClass --> BaseDialog
    UIClass --> HudFrag
    UIClass --> MenuFrag
    
    BaseDialog --> ModsDialog
    BaseDialog --> SettingsDialog
    BaseDialog --> JoinDialog
    BaseDialog --> PlanetDialog
    
    MenuGroup --> MenuFrag
    HudGroup --> HudFrag
    HudGroup --> ChatFrag
    HudGroup --> MinimapFrag
    
    CoreScene --> MenuGroup
    CoreScene --> HudGroup
    Input --> CoreScene
    
    UIClass --> Tex
    UIClass --> Icon
    UIClass --> Styles
    UIClass --> Fonts
```

**Sources:** [core/src/mindustry/core/UI.java:36-244](), [core/src/mindustry/core/UI.java:186-244]()

## UI Framework and Dialogs

The UI system uses a fragment-based architecture for persistent overlays and a dialog system for modal interactions. The `UI` class manages global state, including the `Core.scene` root and specialized cursors like `drillCursor` and `targetCursor` [core/src/mindustry/core/UI.java:86-87]().

### Dialog System
All modal windows extend `BaseDialog` (or the standard Arc `Dialog`). The system includes over 30 specialized dialog types:
- **Multiplayer:** `JoinDialog` [core/src/mindustry/core/UI.java:61](), `BansDialog` [core/src/mindustry/core/UI.java:68](), and `AdminsDialog` [core/src/mindustry/core/UI.java:69]().
- **Campaign:** `PlanetDialog` [core/src/mindustry/core/UI.java:73]() and `ResearchDialog` [core/src/mindustry/core/UI.java:74]().
- **Tools:** `LogicDialog` [core/src/mindustry/core/UI.java:79]() and `SchematicsDialog` [core/src/mindustry/core/UI.java:75]().

For details on the framework and dialog implementations, see [UI Framework and Dialogs](#11.1).

**Sources:** [core/src/mindustry/core/UI.java:36-244](), [core/src/mindustry/ui/Menus.java:13-117]()

## Settings and Configuration

Configuration is managed via `SettingsMenuDialog` [core/src/mindustry/core/UI.java:64](). This system provides a structured way to handle game preferences, graphics options, and keybinds.

- **SettingsTable:** A specialized layout for organized setting entries [core/src/mindustry/core/UI.java:215]().
- **Persistence:** Settings are backed by `Core.settings` and handle errors via a dedicated error handler that alerts the user if local storage is inaccessible [core/src/mindustry/core/UI.java:144-147]().
- **Types:** Supports various interactive elements including sliders for volume/sensitivity and checkboxes for toggles.

For details on configuration management, see [Settings and Configuration](#11.2).

**Sources:** [core/src/mindustry/core/UI.java:144-147](), [core/src/mindustry/core/UI.java:215]()

## Minimap and HUD

The in-game interface is driven by `HudFragment` [core/src/mindustry/core/UI.java:44]() and `MinimapFragment` [core/src/mindustry/core/UI.java:47]().

- **HudFragment:** Manages the main game overlay, including item displays, wave counters, and build menus.
- **Minimap:** The `MinimapRenderer` handles the actual drawing of the map, including unit icons and fog-of-war [core/src/mindustry/core/UI.java:198]().
- **Bars:** The UI utilizes a `Bar` widget system to display health, power levels, and progress throughout the HUD.
- **World Labels:** Real-time world labels are managed via an `IntMap<WorldLabel>` to track and update text floating in world space [core/src/mindustry/core/UI.java:93]().

For details on the HUD and minimap systems, see [Minimap and HUD](#11.3).

```mermaid
graph LR
    subgraph "In-Game HUD System"
        HudFrag["HudFragment<br/>Main Container"]
        BarSystem["Bar Widget<br/>Health/Power"]
        Minimap["MinimapFragment<br/>Map Display"]
        Labels["WorldLabel<br/>Floating Text"]
    end

    subgraph "Core Logic"
        NetC["NetClient<br/>Update Status"]
        Logic["Logic<br/>Game State"]
    end

    HudFrag --> BarSystem
    HudFrag --> Minimap
    Logic --> HudFrag
    NetC --> HudFrag
    Labels --> Logic
```

**Sources:** [core/src/mindustry/core/UI.java:44-52](), [core/src/mindustry/core/UI.java:93-99](), [core/src/mindustry/core/NetClient.java:92-98]()

## Localization and Styling

The UI system integrates deeply with the localization system to provide a multi-language experience.

- **Bundles:** Large numbers are formatted using localized units for billions, millions, and thousands [core/src/mindustry/core/UI.java:39]().
- **Styling:** `Styles.load()` and `Tex.load()` initialize the visual theme, including fonts with markup support enabled for rich text [core/src/mindustry/core/UI.java:119-132]().
- **Colors:** A global color registry (e.g., "accent", "highlight") is used to maintain visual consistency across all components [core/src/mindustry/core/UI.java:104-110]().

**Sources:** [core/src/mindustry/core/UI.java:104-132](), [core/src/mindustry/core/UI.java:187-189]()

---


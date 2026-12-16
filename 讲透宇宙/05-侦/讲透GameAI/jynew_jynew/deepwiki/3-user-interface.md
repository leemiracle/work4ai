<!-- source: DeepWiki mcp.deepwiki.com · repo jynew/jynew · page 3 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/0_MODLoaderScene.unity
- jyx2/Assets/3DScene/Model/Common/Buildings/House/House_11.prefab
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png
- jyx2/Assets/BuildSource/UI/Common/bag-kuang-on.png.meta
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset](jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset)
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset](jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset)
- jyx2/Assets/Prefabs/Jyx2ItemUI.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/CommonTipsUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ControllerButtonNotice.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/FullSuggestUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ReleaseNotePanel.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/ShopUIPanel.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab
- jyx2/Assets/Prefabs/Jyx2UI/SkillUIItem.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab
- jyx2/Assets/Prefabs/StorySelectionItem.prefab
- jyx2/Assets/Resources/RewiredInputManager.prefab
- jyx2/Assets/Scripts/GameBattle/Battlebox/BattleboxManager.cs
- jyx2/Assets/Scripts/UI/LoadingPanel.cs
- jyx2/Assets/Scripts/UI/SelectRolePanel.cs
- jyx2/ProjectSettings/DynamicsManager.asset

</details>



The User Interface (UI) system in Jyx2 provides all the visual interfaces players interact with during gameplay. This document explains the architecture, components, and navigation flow of the UI system, focusing on core UI panels, input handling, and how UI elements connect to game systems. For information about the Battle UI specifically, see [Battle UI](#3.3), and for input handling details, see [Input System](#3.4).

## Overview of UI Architecture

The Jyx2 UI system is built on Unity's Canvas-based UI system, utilizing prefabs for modular UI components. The game employs a hierarchical UI structure with multiple specialized panels that handle different game features.

```mermaid
graph TD
    subgraph "UI System Architecture"
        UISystem["UI System"] --> UICanvas["Main Canvas"]
        UICanvas --> UIManager["UI Manager"]
        UIManager --> PanelManager["Panel Management"]
        UICanvas --> MainUI["Main UI Panel"]
        UICanvas --> BattleUI["Battle UI Panel"]
        UICanvas --> MenuUI["Game Main Menu"]
        UICanvas --> DialogUI["Chat UI Panel"]
        UICanvas --> InventoryUI["Bag UI Panel"]
        UICanvas --> CharacterUI["Xiake UI Panel"]
        UICanvas --> ShopUI["Shop UI Panel"]
        UICanvas --> SelectRoleUI["Select Role Panel"]

        PanelManager --> PanelStack["Panel Stack Management"]
        PanelManager --> PanelFactory["Panel Factory"]
    end

    InputSystem["Input System"] --> UIManager
    GameState["Game State"] --> UIManager
```

Sources: 
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()

## UI Panel Hierarchy

The UI system is organized as a collection of specialized panels, each handling specific functionality. Panels are layered to control which UI elements are visible and active at any given time.

```mermaid
graph TD
    subgraph "UI Panel Hierarchy"
        RootCanvas["Root Canvas"] --> GameMainMenuPanel["GameMainMenu Panel"]
        RootCanvas --> GameplaySystems["Gameplay UI Systems"]
        
        GameMainMenuPanel --> StartNewGame["Start New Game"]
        GameMainMenuPanel --> LoadGame["Load Game"]
        GameMainMenuPanel --> Settings["Game Settings"]
        GameMainMenuPanel --> QuitGame["Quit Game"]
        
        GameplaySystems --> MainUIPanel["Main UI Panel\n(HUD)"]
        GameplaySystems --> BagUIPanel["Bag UI Panel\n(Inventory)"]
        GameplaySystems --> XiakeUIPanel["Xiake UI Panel\n(Character Details)"]
        GameplaySystems --> ChatUIPanel["Chat UI Panel\n(Dialogue)"]
        GameplaySystems --> SelectRolePanel["Select Role Panel"]
        GameplaySystems --> BattleUIPanel["Battle UI Panels"]
        
        BattleUIPanel --> BattleMainUIPanel["Battle Main UI"]
        BattleUIPanel --> BattleActionUIPanel["Battle Action UI"]
    end
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab]()

## Key UI Components

### Main Menu System

The `GameMainMenu` prefab implements the main menu interface that players see when starting the game. It provides options for starting a new game, loading a saved game, adjusting settings, and quitting the game.

The menu's navigation is configured to support both keyboard and controller input through Unity's UI navigation system. Each button has defined navigation paths for up, down, left, and right actions.

```mermaid
classDiagram
    class GameMainMenu {
        -StartNewRolePanel m_startNewRolePanel
        -InputNamePanel m_inputNamePanel
        +OpenSettingsPanel()
        +OnNewGameClicked()
        +OnLoadGameClicked()
        +OnQuitGameClicked()
    }
    
    class UIButton {
        -Navigation m_Navigation
        -Colors m_Colors
        -OnClickEvent m_OnClick
    }
    
    GameMainMenu "1" -- "many" UIButton: Contains
```

The main menu includes custom navigation logic that ensures users can navigate between buttons using keyboard arrow keys or controller directional inputs.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()

### Main UI Panel

The `MainUIPanel` provides the main HUD (Heads-Up Display) during normal gameplay. It displays critical information like the player's name, health, and other status indicators. It also contains system buttons for accessing menus like inventory, character details, and game settings.

```mermaid
graph TD
    subgraph "MainUIPanel Structure"
        MainUI["MainUIPanel"] --> PlayerInfo["Player Info Display"]
        MainUI --> SystemButtons["System Buttons"]
        MainUI --> StatusEffects["Status Effect Display"]
        
        PlayerInfo --> PlayerName["Player Name"]
        PlayerInfo --> PlayerStats["Player Stats"]
        
        SystemButtons --> BagButton["Bag/Inventory Button"]
        SystemButtons --> CharacterButton["Character Button"]
        SystemButtons --> MenuButton["Menu Button"]
    end
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab]()

### Character Selection Panel

The `SelectRolePanel` handles the character selection interface, allowing players to browse and select characters. It uses a grid-based layout to display character options with their portraits and basic information.

The panel uses the `RoleItem` prefab as a template for each character entry in the selection grid. Each `RoleItem` contains a portrait, name, and selection indicators.

```mermaid
classDiagram
    class SelectRolePanel {
        -string m_RoleItemPrefabPath
        +LoadRoles()
        +OnRoleSelected()
    }
    
    class RoleItem {
        -Image m_portrait
        -Text m_nameText
        -GameObject m_selectedIndicator
        +SetRoleData()
        +Select()
        +Deselect()
    }
    
    SelectRolePanel "1" --> "many" RoleItem: Creates and manages
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/RoleItem.prefab]()
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs]()

### Inventory UI

The `BagUIPanel` manages the player's inventory, displaying items with filtering options. It uses a scrollable grid layout to show item entries, with tabs for filtering by item type.

The panel allows players to view, use, equip, and manage their collected items. Item entries display item icons, names, and quantities.

```mermaid
graph TD
    subgraph "BagUIPanel Structure"
        BagUI["BagUIPanel"] --> FilterTabs["Filter Tabs"]
        BagUI --> ItemGrid["Item Grid"]
        BagUI --> ItemDetail["Item Detail View"]
        
        FilterTabs --> AllItems["All Items"]
        FilterTabs --> Weapons["Weapons"]
        FilterTabs --> Armor["Armor"]
        FilterTabs --> Consumables["Consumables"]
        FilterTabs --> KeyItems["Key Items"]
        
        ItemGrid --> ScrollView["Scrollable Item View"]
        ItemGrid --> ItemEntries["Item Entry Prefabs"]
    end
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab]()

### Chat/Dialogue UI

The `ChatUIPanel` handles in-game dialogues between characters. It displays character portraits, names, and dialogue text, with support for dialogue options when the player needs to make choices.

The panel includes features for showing character expressions, handling branching dialogue, and advancing conversations.

```mermaid
classDiagram
    class ChatUIPanel {
        -Transform m_nameTransform
        -Transform m_portraitTransform
        -Transform m_dialogueTextTransform
        -Transform m_selectionPanel
        +ShowDialogue()
        +ShowOptions()
        +OnOptionSelected()
    }
    
    class StorySelectionItem {
        -Text m_optionText
        +SetOptionData()
        +OnSelected()
    }
    
    ChatUIPanel "1" --> "many" StorySelectionItem: Creates for dialogue choices
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()
- [jyx2/Assets/Prefabs/StorySelectionItem.prefab]()

## Input Handling System

The UI system integrates with Rewired for input handling, supporting both keyboard/mouse and controller inputs. Input mapping is defined through the `RewiredInputManager` prefab, which maps physical inputs to logical actions like `UIHorizontal`, `UIVertical`, `UIConfirm`, and `UICancel`.

The input system supports multiple input devices and allows seamless switching between them. UI elements use Unity's built-in navigation system with custom extensions for controller support.

```mermaid
graph TD
    subgraph "Input System Flow"
        Physical["Physical Input Devices"] --> RewiredInput["Rewired Input Manager"]
        RewiredInput --> InputActions["Logical Input Actions"]
        InputActions --> UINavigation["UI Navigation System"]
        
        InputActions --> UIHorizontal["UIHorizontal Action"]
        InputActions --> UIVertical["UIVertical Action"]
        InputActions --> UIConfirm["UIConfirm Action"]
        InputActions --> UICancel["UICancel Action"]
        
        UINavigation --> SelectionHandling["Selection Handling"]
        UINavigation --> FocusManagement["Focus Management"]
        UINavigation --> ButtonActivation["Button Activation"]
    end
```

Input categories are organized into:
- **Default**: Controls for general gameplay
- **UI**: Controls for UI navigation and interaction

The UI navigation system is configured to handle gamepad input smoothly, with explicit mapping of which UI element should be selected when pressing directional buttons.

Sources:
- [jyx2/Assets/Resources/RewiredInputManager.prefab]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset]()

## Panel Management and State Handling

UI panels in Jyx2 follow a stack-based approach to management, where panels can be pushed onto and popped from a stack to handle UI state transitions.

### Panel States and Transitions

Each UI panel can exist in one of several states:
1. **Inactive**: Not visible or interactive
2. **Active**: Visible and interactive, accepting input
3. **Background**: Visible but not interactive, with another panel on top

Panel transitions are managed through a centralized mechanism that ensures proper focus management and input handling during transitions.

```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> Active: Show/Open Panel
    Active --> Inactive: Hide/Close Panel
    Active --> Background: New Panel Opened
    Background --> Active: Top Panel Closed
```

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/GameMainMenu.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/MainUIPanel.prefab]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab]()

### Multi-Device Input Support

The UI system provides visual indicators for control schemes based on the active input device. When using a controller, UI elements display appropriate button prompts for the connected device type (Xbox, PlayStation, etc.).

```mermaid
graph TD
    subgraph "Input Device Detection"
        InputDetection["Input Device Detection"] --> DeviceType{"Device Type"}
        DeviceType -->|Keyboard/Mouse| KeyboardPrompts["Keyboard Prompts"]
        DeviceType -->|Xbox Controller| XboxPrompts["Xbox Button Prompts"]
        DeviceType -->|PlayStation Controller| PSPrompts["PlayStation Button Prompts"]
        
        KeyboardPrompts --> UIDisplay["UI Visual Display"]
        XboxPrompts --> UIDisplay
        PSPrompts --> UIDisplay
    end
```

Sources:
- [jyx2/Assets/Resources/RewiredInputManager.prefab]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/Xbox_Control.asset]()
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Sprite Assets/PS4_Control.asset]()

## UI Theming and Visual Style

The UI system in Jyx2 uses a consistent visual style across different panels, with themed elements like frames, buttons, and text. The styling leverages Unity's UI components with custom sprites and fonts.

### Font System

Text rendering utilizes custom font assets, with the primary font being "LXGW WenKai" for displaying Chinese characters with appropriate styling. The font is configured for optimal rendering with TextMesh Pro for high-quality text display.

Sources:
- [jyx2/Assets/Plugins/TextMesh Pro/Resources/Fonts & Materials/font SDF.asset]()

### Visual Components

Common UI visual elements include:
- **Framed panels**: Used for windows and dialogue boxes
- **Stylized buttons**: With normal, highlighted, and pressed states
- **Character portraits**: For dialogue and character screens
- **Inventory icons**: For representing items
- **Navigation indicators**: Showing selection and focus

## UI Extensibility for Modding

The UI system is designed to support modding, allowing custom UI elements to be added through the mod system. This is achieved through a structured approach to UI asset loading and reference handling.

```mermaid
graph TD
    subgraph "UI Modding Architecture"
        ModSystem["Mod System"] --> UIAssetLoader["UI Asset Loader"]
        UIAssetLoader --> PrefabRegistry["UI Prefab Registry"]
        PrefabRegistry --> UIPanelFactory["UI Panel Factory"]
        UIPanelFactory --> RuntimeUICreation["Runtime UI Creation"]
    end
```

Sources:
- [jyx2/Assets/0_MODLoaderScene.unity]()
- [jyx2/Assets/Plugins/Easy Save 3/Resources/ES3/ES3Defaults.asset]()

## UI Prefab Paths and Reference Structure

The UI system relies on a well-defined prefab path structure to load and instantiate UI elements at runtime. Key prefab paths include:

| UI Component | Prefab Path |
|--------------|-------------|
| Game Main Menu | Assets/Prefabs/Jyx2UI/GameMainMenu.prefab |
| Character Selection | Assets/Prefabs/Jyx2UI/SelectRolePanel.prefab |
| Inventory | Assets/Prefabs/Jyx2UI/BagUIPanel.prefab |
| Character Panel | Assets/Prefabs/Jyx2UI/XiakeUIPanel.prefab |
| Dialogue UI | Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab |
| Battle UI | Assets/Prefabs/Jyx2UI/BattleMainUIPanel.prefab |
| Battle Actions | Assets/Prefabs/Jyx2UI/BattleActionUIPanel.prefab |
| Role Item | Assets/Prefabs/Jyx2UI/RoleItem.prefab |
| Story Selection Item | Assets/Prefabs/StorySelectionItem.prefab |

These prefab paths are referenced in code to instantiate UI components dynamically as needed. The system also supports loading UI assets from mods, allowing for UI customization.

Sources:
- [jyx2/Assets/Prefabs/Jyx2UI/BagUIPanel.prefab:347-347]()
- [jyx2/Assets/Prefabs/Jyx2UI/ChatUIPanel.prefab:707-707]()
- [jyx2/Assets/Scripts/UI/SelectRolePanel.cs:58-58]()

---


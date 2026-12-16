<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 5 GUI System · fetched 2026-11-12 -->

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/config/default.cfg
- binaries/data/config/keys.txt
- binaries/data/mods/public/art/textures/ui/loading/progressbar/progressbar_left.png
- binaries/data/mods/public/art/textures/ui/loading/progressbar/progressbar_middle.png
- binaries/data/mods/public/art/textures/ui/loading/progressbar/progressbar_right.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/experimental.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/formation.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/lag.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/map.png
- binaries/data/mods/public/art/textures/ui/pregame/icons/port.png
- binaries/data/mods/public/globalscripts/Formation.js
- binaries/data/mods/public/globalscripts/Templates.js
- binaries/data/mods/public/gui/common/functions_utility.js
- binaries/data/mods/public/gui/common/gamedescription.js
- binaries/data/mods/public/gui/common/settings.js
- binaries/data/mods/public/gui/common/setup.xml
- binaries/data/mods/public/gui/common/styles.xml
- binaries/data/mods/public/gui/common/tooltips.js
- binaries/data/mods/public/gui/gamesetup/Pages/GameSetupPage/GameSettings/PerPlayer/PlayersPanel.xml
- binaries/data/mods/public/gui/gamesetup/Pages/GameSetupPage/Panels/Chat/ChatMessagesPanel.js
- binaries/data/mods/public/gui/gamesetup/Pages/GameSetupPage/Panels/Chat/ChatPanel.xml
- binaries/data/mods/public/gui/gamesetup/gamesetup.js
- binaries/data/mods/public/gui/gamesetup/gamesetup.xml
- binaries/data/mods/public/gui/gamesetup/styles.xml
- binaries/data/mods/public/gui/loading/loading.js
- binaries/data/mods/public/gui/loading/loading.xml
- binaries/data/mods/public/gui/loading/sprites.xml
- binaries/data/mods/public/gui/loading/styles.xml
- binaries/data/mods/public/gui/lobby/LobbyPage/Chat/ChatMessagesPanel.js
- binaries/data/mods/public/gui/lobby/LobbyPage/Chat/ChatPanel.xml
- binaries/data/mods/public/gui/manual/intro.txt
- binaries/data/mods/public/gui/manual/manual.js
- binaries/data/mods/public/gui/manual/manual.xml
- binaries/data/mods/public/gui/options/options.js
- binaries/data/mods/public/gui/options/options.json
- binaries/data/mods/public/gui/options/options.xml
- binaries/data/mods/public/gui/page_civinfo.xml
- binaries/data/mods/public/gui/page_credits.xml
- binaries/data/mods/public/gui/page_gamesetup.xml
- binaries/data/mods/public/gui/page_gamesetup_mp.xml
- binaries/data/mods/public/gui/page_loadgame.xml
- binaries/data/mods/public/gui/page_loading.xml
- binaries/data/mods/public/gui/page_lobby.xml
- binaries/data/mods/public/gui/page_manual.xml
- binaries/data/mods/public/gui/page_options.xml
- binaries/data/mods/public/gui/page_pregame.xml
- binaries/data/mods/public/gui/page_replaymenu.xml
- binaries/data/mods/public/gui/page_session.xml
- binaries/data/mods/public/gui/page_splashscreen.xml
- binaries/data/mods/public/gui/page_structree.xml
- binaries/data/mods/public/gui/page_summary.xml
- binaries/data/mods/public/gui/pregame/mainmenu.js
- binaries/data/mods/public/gui/pregame/mainmenu.xml
- binaries/data/mods/public/gui/session/AutoFormation.js
- binaries/data/mods/public/gui/session/hotkeys/misc.xml
- binaries/data/mods/public/gui/session/input.js
- binaries/data/mods/public/gui/session/messages.js
- binaries/data/mods/public/gui/session/selection_details.js
- binaries/data/mods/public/gui/session/selection_panels.js
- binaries/data/mods/public/gui/session/selection_panels_helpers.js
- binaries/data/mods/public/gui/session/selection_panels_middle/single_details_area.xml
- binaries/data/mods/public/gui/session/session.js
- binaries/data/mods/public/gui/session/session.xml
- binaries/data/mods/public/gui/session/unit_actions.js
- binaries/data/mods/public/gui/session/unit_commands.js
- binaries/data/mods/public/gui/splashscreen/setup.xml
- binaries/data/mods/public/gui/splashscreen/splashscreen.js
- binaries/data/mods/public/gui/splashscreen/splashscreen.txt
- binaries/data/mods/public/gui/splashscreen/splashscreen.xml
- binaries/data/mods/public/gui/summary/counters.js
- binaries/data/mods/public/gui/summary/layout.js
- binaries/data/mods/public/gui/summary/summary.js
- binaries/data/mods/public/gui/summary/summary.xml
- binaries/data/mods/public/simulation/components/GuiInterface.js
- binaries/data/mods/public/simulation/components/Player.js
- binaries/data/mods/public/simulation/components/PlayerManager.js
- binaries/data/mods/public/simulation/components/ProductionQueue.js
- binaries/data/mods/public/simulation/components/StatisticsTracker.js
- binaries/data/mods/public/simulation/components/TechnologyManager.js
- binaries/data/mods/public/simulation/components/tests/test_GuiInterface.js
- binaries/data/mods/public/simulation/components/tests/test_ProductionQueue.js
- binaries/data/mods/public/simulation/helpers/Cheat.js
- binaries/data/mods/public/simulation/helpers/Commands.js
- binaries/data/mods/public/simulation/helpers/InitGame.js
- binaries/data/mods/public/simulation/helpers/Player.js
- source/graphics/Canvas2D.cpp
- source/graphics/Canvas2D.h
- source/graphics/TextRenderer.cpp
- source/graphics/TextRenderer.h
- source/gui/CGUI.cpp
- source/gui/CGUI.h
- source/gui/CGUIScrollBarVertical.cpp
- source/gui/CGUIScrollBarVertical.h
- source/gui/CGUISprite.cpp
- source/gui/CGUISprite.h
- source/gui/CGUIText.cpp
- source/gui/CGUIText.h
- source/gui/GUIManager.cpp
- source/gui/GUIManager.h
- source/gui/GUIObjectTypes.cpp
- source/gui/GUIRenderer.cpp
- source/gui/GUIRenderer.h
- source/gui/GUIStringConversions.cpp
- source/gui/IGUIScrollBar.cpp
- source/gui/IGUIScrollBar.h
- source/gui/ObjectBases/IGUITextOwner.cpp
- source/gui/ObjectBases/IGUITextOwner.h
- source/gui/ObjectTypes/CDropDown.h
- source/gui/ObjectTypes/CHotkeyPicker.cpp
- source/gui/ObjectTypes/CHotkeyPicker.h
- source/gui/ObjectTypes/CInput.cpp
- source/gui/ObjectTypes/CInput.h
- source/gui/ObjectTypes/CTooltip.cpp
- source/gui/ObjectTypes/CTooltip.h
- source/gui/Scripting/GuiScriptConversions.cpp
- source/gui/tests/test_CGUIText.h
- source/gui/tests/test_GUISetting.h
- source/gui/tests/test_GuiManager.h
- source/gui/tests/test_ParseString.h
- source/ps/CConsole.cpp
- source/ps/CConsole.h
- source/ps/CLogger.cpp
- source/ps/CLogger.h
- source/ps/Globals.cpp
- source/ps/Globals.h
- source/ps/Hotkey.cpp
- source/ps/Hotkey.h
- source/ps/KeyName.cpp
- source/ps/KeyName.h
- source/ps/ProfileViewer.cpp
- source/ps/ProfileViewer.h
- source/ps/scripting/JSInterface_Hotkey.cpp
- source/ps/tests/test_CLogger.h
- source/ps/tests/test_ConfigDB.h
- source/ps/tests/test_Hotkeys.h
- source/simulation2/components/ICmpAIManager.cpp
- source/simulation2/components/ICmpAIManager.h
- source/simulation2/system/InterfaceScripted.h

</details>



The GUI (Graphical User Interface) system in 0 A.D. provides the framework for creating, rendering, and managing all user interface elements that players interact with. This includes menus, buttons, panels, tooltips, and other visual elements, as well as processing user input through mouse and keyboard. This document covers the architecture, components, and interaction patterns of the GUI system.

For information about specific GUI pages like the game session interface or main menu, see the related documentation for those components.

## Architecture Overview

The 0 A.D. GUI system combines C++ code, JavaScript logic, and XML layout definitions. It follows a hierarchical structure where GUI pages (like the main menu or game session) contain GUI objects (like buttons, panels, and text elements).

```mermaid
graph TD
    subgraph "Core Components"
        CGUI["CGUI Class"]
        GUIManager["GUIManager Class"]
        GUIRenderer["GUIRenderer"]
        InputHandler["Input Handler"]
        HotkeySystem["Hotkey System"]
    end
    
    subgraph "JavaScript Logic"
        ScriptInterface["Script Interface"]
        PageLogic["Page-specific Logic"]
        EventHandlers["Event Handlers"]
        UnitActions["Unit Actions"]
    end
    
    subgraph "XML Definitions"
        PageLayouts["Page Layouts"]
        ObjectDefinitions["Object Definitions"]
        StyleDefinitions["Style Definitions"]
    end
    
    GUIManager --> CGUI
    CGUI --> GUIRenderer
    CGUI --> ScriptInterface
    CGUI --> InputHandler
    InputHandler --> HotkeySystem
    
    ScriptInterface --> PageLogic
    ScriptInterface --> EventHandlers
    ScriptInterface --> UnitActions
    
    CGUI --> PageLayouts
    PageLayouts --> ObjectDefinitions
    ObjectDefinitions --> StyleDefinitions
```

Sources: [source/gui/CGUI.cpp](), [source/gui/GUIManager.cpp](), [source/gui/GUIRenderer.cpp]()

## Core Components

### CGUI Class

The CGUI class is the central component that manages a tree of GUI objects, handles events, and routes them to the appropriate GUI elements.

```mermaid
classDiagram
    class CGUI {
        +m_BaseObject: IGUIObject*
        +m_FocusedObject: IGUIObject*
        +m_MousePos: CVector2D
        +m_MouseButtons: unsigned int
        +m_ScriptInterface: ScriptInterface*
        +HandleEvent(SDL_Event_* ev)
        +FindObjectUnderMouse()
        +SetFocusedObject(IGUIObject* pObject)
        +SendFocusEvent(EGUIMessageType eType)
        +Tick()
        +LoadXmlFile(path)
    }
    
    class IGUIObject {
        +GetName()
        +SetName(name)
        +IsHidden()
        +IsEnabled()
        +HandleMessage(Message)
        +SendEvent(eType, eventName)
        +UpdateMouseOver(pMouseOver)
        +GetParent()
        +GetChildren()
    }
    
    CGUI --> IGUIObject: "m_BaseObject (root)"
    CGUI --> IGUIObject: "m_FocusedObject"
    IGUIObject --> IGUIObject: "parent-child relationship"
```

Key attributes and methods include:
- `m_BaseObject`: The root of the GUI object tree
- `m_FocusedObject`: Currently focused GUI element
- `HandleEvent`: Process events (mouse, keyboard, etc.)
- `FindObjectUnderMouse`: Determine which GUI object is under the mouse cursor
- `SetFocusedObject`: Change the focused object

Sources: [source/gui/CGUI.cpp:98-115](), [source/gui/CGUI.cpp:117-366]()

### GUIManager

The GUIManager creates and manages CGUI instances, loads GUI pages, and handles page transitions. It provides methods for pushing and popping GUI pages, allowing for nested screens (e.g., opening a dialog over the main game interface).

Sources: [source/gui/GUIManager.cpp]()

### Script Interface

The ScriptInterface bridges between C++ code and JavaScript logic, allowing GUI behaviors to be defined in JavaScript. This makes it easier to modify and extend the GUI system without recompiling the game.

Key functions:
- Register C++ functions that can be called from JavaScript
- Call JavaScript functions from C++
- Pass events from C++ to JavaScript
- Handle JavaScript object lifecycle

Sources: [source/gui/CGUI.cpp:104-109](), [binaries/data/mods/public/gui/session/session.js:248-365]()

## Page Structure and Navigation

GUI pages represent distinct screens like the main menu, game setup, or in-game session. Each page is defined by an XML file and controlled by JavaScript files.

```mermaid
graph TD
    MainMenu["Main Menu"]
    GameSetup["Game Setup"]
    Session["Game Session"]
    Summary["Game Summary"]
    Lobby["Multiplayer Lobby"]
    Options["Options"]
    
    MainMenu --> GameSetup
    MainMenu --> Lobby
    MainMenu --> Options
    
    GameSetup --> Session
    Lobby --> Session
    
    Session --> Summary
    Session --> MainMenu
    
    Summary --> MainMenu
    Summary --> GameSetup
    
    Options --> MainMenu
```

The diagram shows the main GUI pages and navigation paths between them. Players typically start at the Main Menu, navigate to the Game Setup or Multiplayer Lobby, then enter the Game Session. After the game ends, they see the Summary page.

Sources: [binaries/data/mods/public/gui/session/session.xml](), [binaries/data/mods/public/gui/pregame/mainmenu.xml](), [binaries/data/mods/public/gui/gamesetup/gamesetup.xml](), [binaries/data/mods/public/gui/summary/summary.xml]()

## XML Layout System

GUI layouts are defined using XML files that describe the structure, appearance, and behavior of GUI elements.

### XML Structure Example

```xml
<objects>
    <script directory="gui/common/"/>
    <script directory="gui/session/"/>
    
    <object name="sessionMainPanel" type="image" size="0 0 100% 100%">
        <!-- Child objects -->
        <object name="resourceCounts" type="text" size="10 10 200 30">
            <!-- Properties and child objects -->
        </object>
    </object>
</objects>
```

The root element is `<objects>`, which contains:
- `<script>` elements to include JavaScript files
- `<object>` elements to define GUI objects

```mermaid
graph TD
    Objects["objects"]
    Script1["script: gui/common/"]
    Script2["script: gui/session/"]
    MainObject["object: sessionMainPanel"]
    ChildObject1["object: resourceCounts"]
    ChildObject2["object: minimap"]
    
    Objects --> Script1
    Objects --> Script2
    Objects --> MainObject
    MainObject --> ChildObject1
    MainObject --> ChildObject2
```

Sources: [binaries/data/mods/public/gui/session/session.xml:3-24]()

### Object Types

The GUI system supports various object types:
- **image**: Displays an image or colored rectangle
- **text**: Displays text
- **button**: A clickable button
- **input**: A text input field
- **list**: A scrollable list of items
- **dropdown**: A dropdown selection list
- **tooltip**: A tooltip that appears on hover

### Layout Mechanisms

The GUI system uses a flexible layout system with these key features:
- Size and position can be percentages of parent size (e.g., "50% 50% 100% 100%")
- Size and position can be absolute pixel values (e.g., "10 10 200 30")
- Mixed percentages and absolute values are supported (e.g., "10 10 50% 30")
- Layout recalculates when window size changes for proper scaling

Sources: [binaries/data/mods/public/gui/session/session.xml:76-114]()

## Event Handling

The GUI system processes user input and routes events to the appropriate GUI elements.

```mermaid
sequenceDiagram
    participant SDL
    participant CGUI
    participant FocusedObject
    participant MouseOverObject
    participant Parent
    
    SDL->>CGUI: SDL_Event
    CGUI->>CGUI: Update mouse position and state
    CGUI->>CGUI: Find object under mouse
    
    alt Focused object can handle event
        CGUI->>FocusedObject: PreemptEvent
        FocusedObject-->>CGUI: Event handled
    else Mouse event
        CGUI->>MouseOverObject: HandleMessage
        alt Event handled
            MouseOverObject-->>CGUI: Event handled
        else Event not handled
            CGUI->>Parent: HandleMessage
            Parent-->>CGUI: Event handled
        end
    else Hotkey event
        CGUI->>CGUI: Check global hotkeys
        CGUI->>CGUI: Check object hotkeys
    end
```

The diagram shows how events flow through the system:
1. Events come from SDL and are processed by CGUI
2. The focused object gets first chance to handle events
3. If not handled, mouse events go to the object under the cursor
4. If still not handled, events propagate up the parent chain
5. Hotkey events are checked against global and object-specific bindings

Sources: [source/gui/CGUI.cpp:117-366](), [source/ps/Hotkey.cpp]()

### Mouse Input

Mouse input handling includes:
- Tracking mouse position
- Determining which GUI object is under the cursor
- Routing mouse events (click, move, wheel, etc.)
- Managing hover state and tooltips

### Keyboard Input

Keyboard input handling includes:
- Routing key events to the focused object
- Special key handling (tab, arrow keys, etc.)
- Text input for input fields

### Hotkey System

The hotkey system binds keyboard shortcuts to actions:
- Hotkeys defined in default.cfg
- User-customizable through options
- Support for modifier keys (Shift, Ctrl, Alt)

Sources: [binaries/data/config/default.cfg:193-407](), [binaries/data/mods/public/gui/session/input.js:1-29]()

## JavaScript Components

The GUI system makes extensive use of JavaScript for behavior and logic, particularly in the game session interface.

```mermaid
graph TD
    subgraph "Session UI JavaScript Components"
        Session["session.js"] 
        Input["input.js"]
        SelectionPanels["selection_panels.js"]
        UnitActions["unit_actions.js"]
        UnitCommands["unit_commands.js"]
        Messages["messages.js"]
    end
    
    Session --> Input
    Session --> SelectionPanels
    Session --> UnitActions
    Session --> UnitCommands
    Session --> Messages
    
    Input --> HandleInputBeforeGui["HandleInputBeforeGui()"]
    SelectionPanels --> SetupUnitPanel["SetupUnitPanel()"]
    UnitActions --> DetermineAction["DetermineAction()"]
    UnitCommands --> UpdateUnitCommands["UpdateUnitCommands()"]
    Messages --> HandleNetMessages["HandleNetMessages()"]
```

Key JavaScript files:
- **session.js**: Main control file for the game session UI
- **input.js**: Processes mouse and keyboard input
- **selection_panels.js**: Manages unit selection panels
- **unit_actions.js**: Handles unit action commands
- **unit_commands.js**: Sets up command buttons in the UI
- **messages.js**: Handles chat and game notifications

Sources: [binaries/data/mods/public/gui/session/session.js:1-98](), [binaries/data/mods/public/gui/session/input.js](), [binaries/data/mods/public/gui/session/selection_panels.js](), [binaries/data/mods/public/gui/session/unit_actions.js](), [binaries/data/mods/public/gui/session/unit_commands.js](), [binaries/data/mods/public/gui/session/messages.js]()

### Game Session Interface

The game session UI is one of the most complex interfaces, integrating multiple panels and systems:

```mermaid
graph TD
    subgraph "Game Session UI Structure"
        TopPanel["Top Panel"]
        Minimap["Minimap Panel"]
        SelectionDetails["Selection Details Panel"]
        UnitCommands["Unit Commands Panel"]
        Chat["Chat Panel"]
        SupplementalDetails["Supplemental Details Panel"]
    end
    
    TopPanel --> Resources["Resource Display"]
    TopPanel --> Population["Population Display"]
    TopPanel --> MenuButton["Menu Button"]
    
    SelectionDetails --> UnitInfo["Unit Information"]
    SelectionDetails --> UnitStats["Unit Stats"]
    
    UnitCommands --> BuildCommands["Build Commands"]
    UnitCommands --> TrainCommands["Train Commands"]
    UnitCommands --> FormationCommands["Formation Commands"]
    
    Minimap --> TerrainView["Terrain View"]
    Minimap --> UnitMarkers["Unit Markers"]
```

Sources: [binaries/data/mods/public/gui/session/session.xml:76-114](), [binaries/data/mods/public/gui/session/selection_details.js]()

## Input Processing States

The GUI system tracks different input states to handle various interaction modes:

```
INPUT_NORMAL = 0               // Standard input handling
INPUT_SELECTING = 1            // Currently selecting entities
INPUT_BANDBOXING = 2           // Dragging a selection box
INPUT_BUILDING_PLACEMENT = 3   // Placing a building
INPUT_BUILDING_CLICK = 4       // Clicked to place a building
INPUT_BUILDING_DRAG = 5        // Dragging to orient a building
INPUT_BATCHTRAINING = 6        // Training multiple units
INPUT_PRESELECTEDACTION = 7    // An action button was clicked
INPUT_BUILDING_WALL_CLICK = 8  // Clicked to place a wall
INPUT_BUILDING_WALL_PATHING = 9 // Placing a wall path
INPUT_UNIT_POSITION_START = 10 // Starting to position units
INPUT_UNIT_POSITION = 11       // Positioning units
INPUT_FLARE = 12               // Placing a map flare
```

These states determine how mouse and keyboard events are interpreted and processed.

Sources: [binaries/data/mods/public/gui/session/input.js:24-37](), [binaries/data/mods/public/gui/session/input.js:484-533]()

## GUI-Simulation Interface

The GUI system communicates with the game simulation through the GuiInterface component. This component provides methods for querying the simulation state and sending commands to it.

Key methods:
- `GetSimulationState`: Get basic game state information
- `GetEntityState`: Get information about a specific entity
- `GetTemplateData`: Get data about an entity template
- `SetStatusBars`: Configure health bars and other overlays

The interface is invoked from JavaScript using `Engine.GuiInterfaceCall()`.

Sources: [binaries/data/mods/public/simulation/components/GuiInterface.js:57-175](), [binaries/data/mods/public/simulation/components/GuiInterface.js:255-616]()

## Tooltips System

The GUI system provides a comprehensive tooltip system for displaying additional information when hovering over UI elements:

```javascript
// Example of tooltip construction from selection_details.js
tooltip = [
    getEntityNamesFormatted(template),
    getVisibleEntityClassesFormatted(template),
    getAurasTooltip(template),
    getEntityTooltip(template),
    getEntityCostTooltip(template, player),
    getResourceDropsiteTooltip(template),
    getGarrisonTooltip(template)
].filter(tip => tip).join("\n");
```

The tooltip system supports:
- Multi-line text
- Colorized text
- Icons and graphics
- Conditional display
- Resource requirement information
- Statistics and details

Sources: [binaries/data/mods/public/gui/common/tooltips.js](), [binaries/data/mods/public/gui/session/selection_details.js:134-148]()

## Unit Action System

The unit action system determines what action to perform when clicking on the game world. It evaluates the context (selected units, target entity, cursor position) to decide the most appropriate action.

```mermaid
graph TD
    DetermineAction["determineAction()"]
    CheckUnits["Check selected units"]
    CheckTarget["Check target entity/position"]
    CheckHotkeys["Check pressed hotkeys"]
    PerformAction["Execute selected action"]
    
    DetermineAction --> CheckUnits
    DetermineAction --> CheckTarget
    DetermineAction --> CheckHotkeys
    DetermineAction --> PerformAction
    
    subgraph "Available Actions"
        Move["move"]
        AttackMove["attack-move"]
        Attack["attack"]
        Garrison["garrison"]
        Gather["gather"]
        Repair["repair"]
        SetRallyPoint["set-rallypoint"]
        Guard["guard"]
        Patrol["patrol"]
    end
```

Actions are prioritized based on their "specificness" value - the lower the number, the more specific the action is. This ensures that, for example, "gather" takes precedence over "move" when clicking on a resource.

Sources: [binaries/data/mods/public/gui/session/unit_actions.js:218-281](), [binaries/data/mods/public/gui/session/unit_actions.js:50-92]()

## Command Execution Flow

When a player issues a command, it flows through several systems:

```mermaid
sequenceDiagram
    participant GUI as GUI (JavaScript)
    participant GUIInterface as GuiInterface (JS Component)
    participant NetworkLayer as Network Layer
    participant CommandProcessor as Command Processor
    participant EntityComponent as Entity Components
    
    GUI->>GUIInterface: Engine.PostNetworkCommand()
    GUIInterface->>NetworkLayer: Forward command
    
    alt Multiplayer Game
        NetworkLayer->>NetworkLayer: Synchronize with other players
    end
    
    NetworkLayer->>CommandProcessor: ProcessCommand()
    CommandProcessor->>EntityComponent: Execute specific command
    EntityComponent->>GUI: Notify GUI of changes
```

This flow ensures that commands are processed consistently in both single-player and multiplayer games.

Sources: [binaries/data/mods/public/simulation/helpers/Commands.js:5-57](), [binaries/data/mods/public/gui/session/unit_actions.js:52-74]()

## Summary

The 0 A.D. GUI system provides a flexible and powerful framework for creating interactive interfaces. Its key strengths include:

1. Separation of structure (XML), behavior (JavaScript), and rendering (C++)
2. Event-driven architecture for handling user input
3. Hierarchical object system for organizing UI elements
4. Extensive scripting capabilities for customization
5. Integration with the game simulation through well-defined interfaces

This modular approach allows for easy customization and extension, making it suitable for both the base game and community modifications.

Sources: [source/gui/CGUI.cpp](), [binaries/data/mods/public/gui/session/session.js](), [binaries/data/mods/public/gui/session/session.xml](), [binaries/data/mods/public/simulation/components/GuiInterface.js]()

---


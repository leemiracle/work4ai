<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/guiengine/event_handler.cpp
- src/guiengine/event_handler.hpp
- src/guiengine/message_queue.cpp
- src/guiengine/message_queue.hpp
- src/guiengine/screen_loader.cpp
- src/guiengine/skin.cpp
- src/guiengine/skin.hpp
- src/guiengine/widget.cpp
- src/guiengine/widget.hpp
- src/guiengine/widgets/dynamic_ribbon_widget.cpp
- src/guiengine/widgets/dynamic_ribbon_widget.hpp
- src/guiengine/widgets/icon_button_widget.cpp
- src/guiengine/widgets/icon_button_widget.hpp
- src/guiengine/widgets/player_kart_widget.cpp
- src/guiengine/widgets/player_kart_widget.hpp
- src/guiengine/widgets/ribbon_widget.cpp
- src/guiengine/widgets/ribbon_widget.hpp
- src/guiengine/widgets/spinner_widget.cpp
- src/guiengine/widgets/spinner_widget.hpp
- src/modes/overworld.cpp
- src/modes/overworld.hpp
- src/modes/world_status.cpp
- src/modes/world_status.hpp
- src/states_screens/kart_selection.cpp
- src/states_screens/kart_selection.hpp
- src/states_screens/race_gui.cpp
- src/states_screens/race_gui.hpp
- src/states_screens/race_gui_base.cpp
- src/states_screens/race_gui_base.hpp
- src/states_screens/race_gui_overworld.cpp
- src/states_screens/race_gui_overworld.hpp

</details>



The User Interface (UI) system in SuperTuxKart manages all visual interfaces that players interact with, from menus to in-game heads-up displays (HUDs). This document covers the architecture and components of the UI system, including widgets, screens, event handling, and specialized UI elements. For information about rendering technology, see the Graphics System page.

## Architecture Overview

SuperTuxKart's UI system follows a component-based architecture with screens containing widgets, governed by event handling and styling systems. The following diagram illustrates the main components and their relationships:

```mermaid
classDiagram
    class Widget {
        +m_element: IGUIElement*
        +m_type: WidgetType
        +add()
        +resize()
        +setFocus()
        +onEvent()
    }
    
    class Screen {
        +m_widgets: PtrVector~Widget~
        +init()
        +loadFromFile()
        +unload()
        +onUpdate()
    }
    
    class EventHandler {
        +OnEvent()
        +processGUIAction()
        +sendNavigationEvent()
    }
    
    class Skin {
        +drawBoxFromStretchableTexture()
        +getBoxRenderParams()
    }
    
    Widget <|-- ButtonWidget
    Widget <|-- RibbonWidget
    Widget <|-- SpinnerWidget
    Widget <|-- IconButtonWidget
    Widget <|-- DynamicRibbonWidget
    
    Screen <|-- KartSelectionScreen
    Screen <|-- RaceGUIBase
    
    RaceGUIBase <|-- RaceGUI
    RaceGUIBase <|-- RaceGUIOverworld
    
    EventHandler --> Widget : handles events
    Screen --> Widget : contains
    Skin --> Widget : styles
```

Sources: src/guiengine/widget.hpp, src/guiengine/event_handler.hpp, src/guiengine/skin.hpp

## Widget System

Widgets are the building blocks of the UI. All UI elements derive from the base `Widget` class which provides common functionality for rendering, event handling, and layout management.

### Widget Base Class

The `Widget` class defines the core properties and behaviors of all UI elements:

```mermaid
classDiagram
    class Widget {
        +m_element: IGUIElement*
        +m_type: WidgetType
        +m_properties: Map~Property,string~
        +m_x, m_y, m_w, m_h: int
        +m_text: stringw
        +m_event_handler: Widget*
        +m_focus: bool[MAX_PLAYER_COUNT]
        +add()
        +remove()
        +setFocusForPlayer()
        +rightPressed()
        +leftPressed()
        +upPressed()
        +downPressed()
    }
    
    class WidgetType {
        <<enumeration>>
        WTYPE_NONE
        WTYPE_RIBBON
        WTYPE_SPINNER
        WTYPE_BUTTON
        WTYPE_ICON_BUTTON
        WTYPE_CHECKBOX
        WTYPE_LABEL
        WTYPE_BUBBLE
        WTYPE_SPACER
        WTYPE_DIV
        WTYPE_DYNAMIC_RIBBON
        WTYPE_MODEL_VIEW
        WTYPE_LIST
        WTYPE_TEXTBOX
        WTYPE_PROGRESS
        WTYPE_RATINGBAR
    }
    
    Widget --> WidgetType
```

Sources: src/guiengine/widget.hpp:42-60, src/guiengine/widget.cpp

### Key Widget Types

SuperTuxKart implements various specialized widget types for different UI needs:

1. **RibbonWidget**: A horizontal or vertical container of buttons with special navigation logic.
   - Used for menus, tabs, and toolbars
   - Supports different types: RIBBON_TOOLBAR, RIBBON_TABS, RIBBON_VERTICAL_TABS, RIBBON_COMBO

2. **DynamicRibbonWidget**: A grid of items that can be scrolled, commonly used for kart and track selection.
   - Supports multi-row layouts and dynamic content
   - Handles scroll buttons and item highlighting

3. **SpinnerWidget**: For numeric value selection with up/down or left/right controls.
   - Used for options like volume, difficulty settings, etc.

4. **IconButtonWidget**: Button with an icon and optional text.
   - Supports different scaling modes and hover effects

5. **Other types**: CheckBox, Label, TextBox, ProgressBar, RatingBar, etc.

Sources: src/guiengine/widgets/ribbon_widget.cpp, src/guiengine/widgets/dynamic_ribbon_widget.cpp, src/guiengine/widgets/spinner_widget.cpp, src/guiengine/widgets/icon_button_widget.cpp

## Screen Management

Screens represent distinct UI states in the game, such as menus, dialog boxes, and in-game interfaces.

### Screen Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Loading: loadFromFile()
    Loading --> Initialized: init()
    Initialized --> Active: activate()
    Active --> Update: onUpdate()
    Update --> Active
    Active --> Teardown: tearDown()
    Teardown --> Unloaded: unload()
    Unloaded --> [*]
```

The Screen class provides methods for loading, initializing, updating, and unloading screens. Key methods include:

- `loadFromFile()`: Loads screen layout from XML
- `init()`: Initializes widgets and state
- `onUpdate()`: Called every frame for animation and state updates
- `tearDown()`: Cleans up when leaving the screen
- `filterActions()`: Handles input actions before they reach widgets

Sources: src/guiengine/screen_loader.cpp

### Specialized Screens

SuperTuxKart includes several specialized screen types:

1. **KartSelectionScreen**: Handles kart selection for players.
   - Manages multiple player widgets
   - Handles joining/leaving players in multiplayer
   - Validates kart selections

2. **RaceGUI**: Displays in-race information.
   - Shows minimap, timer, position, items, etc.
   - Different variants for different game modes

3. **RaceGUIOverworld**: Special UI for the overworld (story mode).
   - Shows challenge locations
   - Displays trophy information

Sources: src/states_screens/kart_selection.cpp, src/states_screens/race_gui.cpp, src/states_screens/race_gui_overworld.cpp

## Event Handling

The event handling system processes input events from various sources and routes them to the appropriate UI elements.

### Event Flow

```mermaid
flowchart TD
    A["InputDevice (Keyboard, Gamepad, etc.)"] --> B["InputManager"]
    B --> C["EventHandler::OnEvent()"]
    C --> D{"Event Type?"}
    D -->|GUI Event| E["onGUIEvent()"]
    D -->|Input Event| F["input_manager->input()"]
    F --> G["processGUIAction()"]
    G --> H["sendNavigationEvent()"]
    H --> I["Widget::rightPressed(), leftPressed(), etc."]
    I --> J["EventPropagation (BLOCK or LET)"]
    E --> K["Element's Event Handler"]
```

Sources: src/guiengine/event_handler.cpp:70-258

### Navigation System

The UI system implements a focus-based navigation system that allows users to move between widgets using directional inputs:

- `Widget::rightPressed()`, `leftPressed()`, `upPressed()`, `downPressed()`: Handle directional navigation
- `EventHandler::moveToNextItem()`: Finds and focuses the next widget in a given direction
- `EventHandler::findIDClosestWidget()`: Uses heuristics to determine the closest widget

The system also supports multiple players navigating the UI simultaneously in split-screen modes.

Sources: src/guiengine/event_handler.cpp:367-574

## Skin System

The Skin system provides visual styling for all UI elements, handling texture loading, box rendering, and color schemes.

### BoxRenderParams

The `BoxRenderParams` structure defines how widgets are visually rendered:

```mermaid
classDiagram
    class BoxRenderParams {
        +m_image: ITexture*
        +m_left_border: int
        +m_right_border: int
        +m_top_border: int
        +m_bottom_border: int
        +m_horizontal_inner_padding: float
        +m_vertical_inner_padding: float
        +m_horizontal_margin: float
        +m_vertical_margin: float
        +setTexture(ITexture* image)
        +calculateYFlipIfNeeded()
    }
    
    class Skin {
        +drawBoxFromStretchableTexture()
        +getBoxRenderParams()
        +drawMessage()
        +getColor()
    }
    
    Skin --> BoxRenderParams : uses
```

The skin system divides textures into nine regions to create stretchable borders, allowing UI elements to scale while maintaining border appearance.

Sources: src/guiengine/skin.cpp:453-549

### Skin Configuration

Skins are loaded from XML files that define:
- Texture paths for various UI elements
- Border sizes and padding values
- Color schemes for different states (normal, hover, selected, etc.)
- Font settings

Sources: src/guiengine/skin.cpp:64-435

## Special UI Components

### Race GUI

The Race GUI displays in-game information during races:

```mermaid
classDiagram
    class RaceGUIBase {
        +init()
        +reset()
        +renderGlobal()
        +renderPlayerView()
        +clearAllMessages()
        +addMessage()
    }
    
    class RaceGUI {
        -m_map_width: int
        -m_map_height: int
        +drawGlobalMiniMap()
        +drawPowerupIcons()
        +drawGlobalTimer()
        +drawRankings()
    }
    
    class RaceGUIOverworld {
        +drawTrophyPoints()
        +drawChallengeMarkers()
    }
    
    RaceGUIBase <|-- RaceGUI
    RaceGUIBase <|-- RaceGUIOverworld
```

Components of the Race GUI include:
- Minimap showing kart positions and track layout
- Timer display
- Position/lap indicators
- Item/powerup displays
- Messages and notifications

Sources: src/states_screens/race_gui_base.cpp, src/states_screens/race_gui.cpp

### Kart Selection Screen

The Kart Selection screen manages player setup and kart selection:

```mermaid
classDiagram
    class KartSelectionScreen {
        -m_kart_widgets: PtrVector~PlayerKartWidget~
        -m_multiplayer: bool
        +init()
        +playerConfirm()
        +joinPlayer()
        +playerQuit()
        +validateKartChoices()
        +updateKartStats()
    }
    
    class PlayerKartWidget {
        -m_kart_name: LabelWidget*
        -m_model_view: ModelViewWidget*
        -m_player_ident_spinner: SpinnerWidget*
        +markAsReady()
        +getKartInternalName()
        +getAssociatedPlayer()
    }
    
    class FocusDispatcher {
        +focused()
    }
    
    KartSelectionScreen --> PlayerKartWidget : contains
    KartSelectionScreen --> FocusDispatcher : uses
```

The Kart Selection screen features:
- Support for multiple local players
- Dynamic joining/leaving of players
- Kart previews with statistics
- Player identification through name selection
- Validation to prevent duplicate selections

Sources: src/states_screens/kart_selection.cpp:19-807

### Message Queue

The Message Queue system displays transient notifications to the player:

- Supports different message types (generic, achievement, etc.)
- Manages message timing and animations
- Ensures messages don't overlap
- Supports prioritization (important messages displayed more prominently)

Sources: src/guiengine/message_queue.cpp

## World Status UI

The `WorldStatus` class manages race UI states like countdown and finish:

```mermaid
stateDiagram-v2
    [*] --> SETUP_PHASE
    SETUP_PHASE --> TRACK_INTRO_PHASE
    TRACK_INTRO_PHASE --> READY_PHASE
    READY_PHASE --> SET_PHASE
    SET_PHASE --> GO_PHASE
    GO_PHASE --> RACE_PHASE
    RACE_PHASE --> FINISH_PHASE
    RACE_PHASE --> GOAL_PHASE: In Soccer Mode
    FINISH_PHASE --> RESULT_DISPLAY_PHASE
    
    note right of READY_PHASE: Shows "Ready!" text
    note right of SET_PHASE: Shows "Set!" text
    note right of GO_PHASE: Shows "Go!" text and starts race timer
```

This class coordinates:
- Race start sequence with "Ready, Set, Go" text
- Race timer management
- Race completion handling
- Music state transitions

Sources: src/modes/world_status.cpp:42-168, src/modes/world_status.cpp:210-400

## Multiplayer UI Support

SuperTuxKart's UI system provides comprehensive support for multiplayer:

- Widgets can be focused by multiple players simultaneously
- Each player has independent focus and selection state
- Player-specific UI elements are color-coded
- Split-screen views with individual HUDs
- Input events are tagged with player IDs

One of the key design patterns is the use of player IDs to track focus state:

```cpp
m_player_focus[player_id] = true;
m_selected[player_id] = true;
```

Sources: src/guiengine/widget.hpp:183-184, src/guiengine/event_handler.cpp:367-405

## Integration with Game States

The UI system integrates with the game state management to handle transitions between menus, races, and other game modes:

```mermaid
flowchart TD
    A["StateManager"] --> B["Screen Management"]
    B --> C{"Current Screen"}
    C --> D["Main Menu"]
    C --> E["Kart Selection"]
    C --> F["Track Selection"]
    C --> G["Race"]
    
    G --> H["RaceGUI"]
    H --> I["WorldStatus"]
    I --> J["Race Phase Management"]
```

Sources: src/states_screens/state_manager.hpp, src/modes/world_status.hpp

## Conclusion

SuperTuxKart's UI system provides a flexible and extensible framework for creating menus, in-game displays, and interactive elements. The component-based architecture allows for reuse of widgets across different screens, while the event handling system ensures responsive user interaction across multiple input devices and players.

Developers looking to modify or extend the UI should familiarize themselves with the Widget and Screen classes, and understand how the event propagation system works to handle user input.

---


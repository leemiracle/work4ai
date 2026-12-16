<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 6 User Interface & Menus · fetched 2026-11-12 -->

# User Interface & Menus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/textscroller.png
- src/collision/collision_movement_manager.cpp
- src/editor/object_menu.cpp
- src/editor/object_menu.hpp
- src/editor/object_option.cpp
- src/editor/object_option.hpp
- src/editor/object_settings.cpp
- src/editor/object_settings.hpp
- src/editor/tip.cpp
- src/editor/tip.hpp
- src/gui/dialog.cpp
- src/gui/dialog.hpp
- src/gui/item_hl.cpp
- src/gui/item_intfield.hpp
- src/gui/item_script_line.cpp
- src/gui/item_script_line.hpp
- src/gui/item_textfield.hpp
- src/gui/menu.cpp
- src/gui/menu.hpp
- src/gui/menu_item.hpp
- src/gui/menu_manager.cpp
- src/gui/menu_manager.hpp
- src/gui/menu_script.cpp
- src/gui/menu_script.hpp
- src/object/textscroller.cpp
- src/object/textscroller.hpp
- src/supertux/colorscheme.cpp
- src/supertux/colorscheme.hpp
- src/supertux/menu/contrib_levelset_menu.cpp
- src/supertux/menu/custom_menu_menu.cpp
- src/supertux/menu/download_dialog.cpp
- src/supertux/menu/download_dialog.hpp
- src/supertux/textscroller_screen.cpp
- src/supertux/textscroller_screen.hpp

</details>



The User Interface (UI) and menu system in SuperTux form a foundational part of the game's player experience, providing structured interaction means from configuration to gameplay menus. This section gives a high-level overview of the graphical user interface framework and the organization of the menu system in SuperTux. Detailed technical aspects are delegated to child pages that explain different subsystems and components in depth.

---

## Overview of the GUI Framework

The SuperTux GUI framework is built around a **Menu** abstraction representing a collection of interactive items displayed to the player. Each menu contains multiple **MenuItems** representing buttons, toggles, labels, sliders, and other control elements. These MenuItems are organized and managed to facilitate user interaction through keyboard, mouse, joystick/gamepad, or touch inputs.

The base class for menus (`Menu`) contains methods to add various types of items (e.g., `add_entry`, `add_toggle`, `add_label`, `add_textfield`) and manages the currently active or selected item. This allows extensive flexibility for constructing menus with dynamic content and behavior [src/gui/menu.hpp:55-153](), [src/gui/menu.cpp:65-235]().

Menus compute their layout automatically based on the items, handling positioning and sizing. Interaction with menu items results in **MenuActions**, such as selecting an item or navigating between items, which menus process to update the interface or perform callbacks.

---

## Menu System Architecture

Menu display and interaction are centrally coordinated by the **MenuManager** singleton, which maintains a stack of active menus, handles input dispatching across dialogs, notifications, and menus, and controls transitions and animations between menus. The MenuManager reacts to input events and translates them into menu actions (e.g., UP, DOWN, HIT, BACK) processed by the active menu.

Additionally, the manager supports transient UI elements like dialogs and notifications that overlay menus without disrupting context, enabling modal confirmations and alerts seamlessly. The menu stack concept allows pushing and popping menus to nest UI flows without losing state [src/gui/menu_manager.hpp:36-126](), [src/gui/menu_manager.cpp:34-235]().

---

## Integration with Input and Controls

Input from various devices—keyboard, joystick/gamepad, mouse, and mobile touch controllers—is handled within input-specific subsystems and mapped to menu actions processed by the MenuManager. This allows consistent navigation and interaction regardless of the input method, with repeated input events managed via configurable repeat delays to facilitate smooth scrolling through menu items [src/gui/menu_manager.cpp:62-114]().

Details of input mappings, key bindings interfaces, and device handling are explained separately in the Input & Controls subpage.

---

## Dialogs and Text Scrollers

Beyond standard menus, there are GUI elements such as **Dialogs** that present modal or passive messages to users with customizable buttons and callbacks. These dialogs handle both mouse and controller input and integrate with the MenuManager to appear or transition in appropriately [src/gui/dialog.cpp:33-209]().

For narrative elements and scrolling text presentations, the **TextScroller** class supports displaying multi-line text with controls for speed, alignment, and optional user interaction. This component parses text files into displayable lines and integrates within the game world as interactive objects or part of UI overlays [src/object/textscroller.cpp:17-221]().

---

## Object Settings and Editors

In the level editor and game object customization interfaces, the UI system interacts with **ObjectSettings** and **BaseObjectOption** abstractions. These classes represent editable properties (booleans, integers, colors, enumerations, scripts, etc.) and allow automatic integration of object configuration options into menus.

Each `BaseObjectOption` subclass provides methods to serialize state, detect changes, and present itself on menus via specific `MenuItem` types (e.g., toggle items for bools, int fields for integers). This modular design facilitates both normal gameplay menus and editor property panels to reuse the same underlying option data and UI elements [src/editor/object_settings.hpp:44-153](), [src/editor/object_option.hpp:58-258]().

The **ObjectMenu** class is a menu specialized for displaying and interacting with a particular game object's options in the editor context, implementing update, patching, and removal commands integrated in the menu item lifecycle [src/editor/object_menu.cpp:30-155]().

---

## Recommended Reading

This page serves as a guide to the overall structure and concepts of the SuperTux GUI and menu system. For an in-depth understanding of each aspect, please consult the following child pages:

- **[Menu Framework](#6.1)** — Detailed hierarchy of Menu and MenuItem classes, menu construction and layout techniques, MenuManager internals, plus dialogs and text scrollers.

- **[Input & Controls](#6.2)** — Comprehensive coverage of input devices support, InputManager, keyboard/joystick/gamepad/motion controls, and the key binding menus.

- **[Game Menus & Cheats](#6.3)** — Documentation of all gameplay menus including main menu, game menus, world map, options, profiles, multiplayer, cheat codes, debug menus, resources and the console UI.

---

## System Entity Mapping

```mermaid
flowchart TB
  subgraph "Menu Framework"
    MENU[Menu class]
    MENUITEM[MenuItem class & subclasses]
    MENUMAN[MenuManager singleton]
    DIALOG[Dialog class]
    TEXTSCROLLER[TextScroller object]
  end
  
  subgraph "Editor UI"
    OBJSETTINGS[ObjectSettings]
    OBJOPTION[BaseObjectOption & subclasses]
    OBJECTMENU[ObjectMenu class]
  end
  
  subgraph "Input Processing"
    INPUTMGR[InputManager]
    CONTROLLER[Controller]
  end

  MENU -->|contains| MENUITEM
  MENUMAN -->|manages stack of| MENU
  MENUMAN -->|handles input via| INPUTMGR
  DIALOG -->|modal dialogs displayed by| MENUMAN
  TEXTSCROLLER -->|scrolling text UI element| MENUMAN
  
  OBJECTMENU -->|uses| OBJSETTINGS
  OBJSETTINGS -->|contains| OBJOPTION
  OBJOPTION -->|adds items to| MENU
  
  INPUTMGR -.-> CONTROLLER -.-> MENUMAN
```

---

## Summary Table of Key GUI & Menu Classes

| Concept             | Code Entity             | Description                                                  |
|---------------------|------------------------|--------------------------------------------------------------|
| Menu Container      | `Menu`                 | Abstract container for interactive menu items                |
| Menu item types     | `MenuItem` & subclasses | Individual interactive elements (buttons, toggles, etc.)     |
| Menu stack manager  | `MenuManager`          | Central controller for menu hierarchy, input, transitions    |
| Modal dialog        | `Dialog`               | Dialog windows with buttons and callbacks                     |
| Text scroller       | `TextScroller`         | UI object for scrolling multi-line text content               |
| Object configurable options | `BaseObjectOption` and derived classes | Editable properties for objects integrated into menus        |
| Object-specific menu| `ObjectMenu`           | Menu for editing game object properties in the level editor  |

---

This overview provides the essentials to grasp how SuperTux's UI and menu system is architected and organized. The modular class design promotes reusability and extensibility for both gameplay and editor interactive interfaces.

For deep technical details and usage, refer to the linked child pages.

---

**Sources:**  
- `src/gui/menu.cpp:1-235`  
- `src/gui/menu.hpp:1-167`  
- `src/gui/menu_manager.cpp:1-235`  
- `src/gui/menu_manager.hpp:1-126`  
- `src/gui/dialog.cpp:1-209`  
- `src/object/textscroller.cpp:1-221`  
- `src/editor/object_settings.hpp:1-153`  
- `src/editor/object_option.hpp:1-258`  
- `src/editor/object_menu.cpp:1-156`

---


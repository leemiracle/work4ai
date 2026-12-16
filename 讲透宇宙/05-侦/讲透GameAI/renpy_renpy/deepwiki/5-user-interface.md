<!-- source: DeepWiki mcp.deepwiki.com · repo renpy/renpy · page 5 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/game/gui.rpy](gui/game/gui.rpy)
- [gui/game/guisupport.rpy](gui/game/guisupport.rpy)
- [gui/game/libs/libs.txt](gui/game/libs/libs.txt)
- [gui/game/options.rpy](gui/game/options.rpy)
- [gui/game/script.rpy](gui/game/script.rpy)
- [launcher/game/gui7.rpy](launcher/game/gui7.rpy)
- [launcher/game/gui7/__init__.py](launcher/game/gui7/__init__.py)
- [launcher/game/gui7/code.py](launcher/game/gui7/code.py)
- [launcher/game/gui7/images.py](launcher/game/gui7/images.py)
- [launcher/game/gui7/parameters.py](launcher/game/gui7/parameters.py)
- [renpy/common/00gui.rpy](renpy/common/00gui.rpy)
- [renpy/display/imagelike.py](renpy/display/imagelike.py)

</details>



This page is the parent section covering Ren'Py's user interface layer, which mediates between script execution and the rendering system. It oversees visual presentation, configuration variables, player input processing, dialogue rendering modes, and screen definitions.

As a parent page, this section provides a high-level architectural overview of the five primary UI subsystems. For deep technical details, implementations, and API references, consult the respective child pages:
- [GUI Configuration and Styles](#5.1)
- [Input Handling](#5.2)
- [Preferences and Accessibility](#5.3)
- [Character and Dialogue System](#5.4)
- [Screen Definitions and Actions](#5.5)

---

## Architecture and Subsystem Overview

The UI layer coordinates input events, preference states, character dialogue flow, and layout screens before passing final renderable trees to the display core.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Script["Game Script\n(say, menu, input statements)"]
        PlayerInput["Hardware Input\n(Keyboard, Mouse, Gamepad)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Chars["Character System\n(ADVCharacter, NVLCharacter, BubbleCharacter)"]
        Special["Special Screens\n(say, choice, input, nvl)\n(`screens.rpy`)"]
        Styles["Style System\n(Style class, style statements)"]
        GUIConfig["GUI Configuration\n(`gui.init`, `gui.rebuild`, `00gui.rpy`)"]
        InputHandler["Input Handling\n(`config.keymap`, `config.pad_bindings`)"]
        Prefs["Preferences & Accessibility\n(`Preferences` class, `_preferences`, `Preference`)"]
        Actions["Screen Actions\n(Action class hierarchy, BarValue, InputValue)"]
    end

    Script --> Chars
    Chars --> Special
    Special --> Styles
    Styles <--> GUIConfig

    PlayerInput --> InputHandler
    InputHandler --> Actions
    Actions --> Prefs
    Actions --> State["Game State & Screens"]
```
Sources: [gui/game/gui.rpy:7-12](), [renpy/common/00gui.rpy:32-61](), [gui/game/options.rpy:102-112]()

---

## 5.1 GUI Configuration and Styles

The graphical user interface layout and theme parameters are established via `gui.init()` during the initialization phase (`init offset = -2`) [gui/game/gui.rpy:7-12](). The function `gui.init(width, height)` resets styles, configures screen dimensions, and sets up perspective matrices for 3D stage rendering [renpy/common/00gui.rpy:32-61]().

Visual styling is managed through the style system (`Style` instances and style statements), which maps properties like colors, fonts, and borders onto displayables such as `Frame` [renpy/display/imagelike.py:145-206](), `Solid` [renpy/display/imagelike.py:34-96](), and text blocks. The `gui` namespace variables defined in `gui.rpy` feed directly into helper functions (`gui.text_properties`, `gui.button_properties`) to establish cascading defaults across all screens.

For details on `gui.init`, style inheritance, indexed styles, skin themes, and `00gui.rpy` defaults, see [GUI Configuration and Styles](#5.1).

```mermaid
graph TD
    GUIInit["gui.init(width, height)\n`renpy/common/00gui.rpy`"] --> SetConfig["Configure `config.screen_width`\nand `config.perspective`"]
    SetConfig --> ResetStyles["`renpy.call_in_new_context('_style_reset')`"]
    ResetStyles --> StyleSys["Style System & `style` statements"]
    StyleSys --> GUIVars["GUI Variables (`gui.rpy`)"]
    GUIVars --> Widgets["UI Widgets (Buttons, Frames, Text)"]
```
Sources: [gui/game/gui.rpy:7-12](), [renpy/common/00gui.rpy:32-61](), [renpy/display/imagelike.py:145-206]()

---

## 5.2 Input Handling

Input handling bridges raw hardware signals (keyboard keys, mouse movements, gamepad axes, and touch events) to named actions and screen elements. The mapping is controlled centrally via `config.keymap` and `config.pad_bindings`.

Keysym strings specify keyboard and mouse events, while controller support leverages SDL2 gamepad bindings and legacy joystick structures. On mobile platforms, the engine integrates Input Method Editors (IME) and an on-screen touch keyboard.

For details on keysym formats, gamepad controller support, and touch keyboards, see [Input Handling](#5.2).

```mermaid
graph TD
    Raw["Hardware Events\n(Keyboard, Mouse, Gamepad, Touch)"] --> Keymap["`config.keymap` / `config.pad_bindings`"]
    Keymap --> EventLookup["Named Event Dispatch"]
    EventLookup --> ScreenFocus["Active Screen Focus & Key Displayables"]
    ScreenFocus --> ActionCall["Action Execution (`__call__`)"]
```
Sources: [launcher/game/gui7/code.py:102-219]()

---

## 5.3 Preferences and Accessibility

Player settings and accessibility options are centralized in the `_preferences` object, managed by the `Preferences` class. The `Preference` action allows interface controls (such as sliders, toggle buttons, and check boxes) to read and write preferences like text speed (`text_cps`), auto-forward delay (`afm_time`), and audio mixer volumes [gui/game/options.rpy:121-134]().

Accessibility features built into this subsystem include self-voicing (text-to-speech screen reading), font transformations, high-contrast modes, mono audio mixing, and display renderer selection screens.

For details on the `Preferences` class, `_preferences`, accessibility features, and audio/voice integration, see [Preferences and Accessibility](#5.3).

```mermaid
graph TD
    PlayerAction["Player Interaction\n(`Preference` Action)"] --> PrefsObj["`_preferences` Object\n(`Preferences` Class)"]
    PrefsObj --> AudioSettings["Audio Mixers & Voice System"]
    PrefsObj --> VisualSettings["Text Speed & Font Transforms"]
    PrefsObj --> Accessibility["Accessibility\n(Self-Voicing, High Contrast, Mono Audio)"]
```
Sources: [gui/game/options.rpy:121-134](), [renpy/common/00gui.rpy:177-218]()

---

## 5.4 Character and Dialogue System

Dialogue presentation is driven by character objects instantiated from the `Character` base class. Specialized subclasses handle distinct layout paradigms: `ADVFactory`/`ADVCharacter` for standard visual novel text progression, `NVLCharacter` for full-screen multi-line text logs, and `BubbleCharacter` for comic-style speech bubbles.

Window management statements (`window show`, `window hide`, `window auto`) and `config.window` settings control the visibility and transition animations of the dialogue window during script execution [gui/game/options.rpy:102-120]().

For details on character classes, bubble positioning, window management, and `config.empty_window`, see [Character and Dialogue System](#5.4).

```mermaid
graph TD
    ScriptSay["Script `say` Statement\n`e \"Hello\"`"] --> CharClass["`Character` Base Class\n(`ADVCharacter`, `NVLCharacter`, `BubbleCharacter`)"]
    CharClass --> WindowMgmt["Window Management\n(`config.window`, `window auto`)"]
    WindowMgmt --> SayScreen["`screen say(who, what)`"]
    SayScreen --> RenderEngine["Display Core Render Pipeline"]
```
Sources: [gui/game/script.rpy:6](), [gui/game/options.rpy:102-120]()

---

## 5.5 Screen Definitions and Actions

Ren'Py's screen language compiles user interfaces into active displayable hierarchies. Built-in screens (`say`, `input`, `choice`, `nvl`, `main_menu`, `confirm`, `notify`) provide core engine interactivity.

Interactive widgets communicate state changes via action objects implementing the `Action` interface (such as `SetPreference` [renpy/common/00gui.rpy:177-218](), `TogglePreference`, `ShowMenu`, and `FileAction`). Specialized wrappers like `BarValue` and `InputValue` bridge sliders and text entry boxes to game variables, while the `Gallery` class manages unlockable image review screens.

For details on built-in screens, action classes, `BarValue`, `InputValue`, and `Gallery`, see [Screen Definitions and Actions](#5.5).

```mermaid
graph TD
    ScreenDecl["Screen Definitions\n(SL2 AST Nodes)"] --> BuiltIns["Built-in Screens\n(`say`, `choice`, `input`, `confirm`)"]
    BuiltIns --> Widgets["Widgets (Button, Bar, Input)"]
    Widgets --> Values["Value Wrappers\n(`BarValue`, `InputValue`)"]
    Widgets --> Actions["Action Objects\n(`Action` subclass hierarchy)"]
    Actions --> Store["Store Variables & Preferences"]
```
Sources: [renpy/common/00gui.rpy:177-218](), [gui/game/screens.rpy:98-122]()

---


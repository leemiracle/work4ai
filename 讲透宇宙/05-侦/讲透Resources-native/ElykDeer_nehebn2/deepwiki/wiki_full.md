# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.gif](demo.gif)
- [nehebn2.py](nehebn2.py)
- [readme.md](readme.md)

</details>



Nehebn2 (NEarlyHEadlessBinaryNinja2) is a lightweight, curses-based Text User Interface (TUI) front-end designed to interface with Binary Ninja's headless Python API [readme.md:1-10](). It bridges the gap between fully headless scripting environments and heavy graphical user interfaces, offering a terminal-native workspace featuring linear disassembly [readme.md:14](), cross-references [readme.md:15](), a scrollable function list [readme.md:16](), a hex view [readme.md:17](), and customizable keybindings [readme.md:20](). 

This parent page provides a high-level summary of the system architecture and repository layout. For more granular instructions and technical mechanics, consult the child pages linked below.

- [Getting Started](#1.1) — Installation requirements, headless license prerequisites, execution syntax, and settings configuration.
- [Application Entrypoint and Main Loop](#1.2) — Deep dive into `nehebn2.py`, argument parsing, initialization, analysis progress loops, input debuffering, and curses rendering ticks.

---

## High-Level Architecture

The Nehebn2 architecture centers around a main execution loop managed by `nehebn2.py`, which initializes the curses wrapper, loads the target binary via Binary Ninja's API [nehebn2.py:23](), displays an analysis progress bar [nehebn2.py:25-42](), and instantiates the core application state machine (`ProgramState`) [nehebn2.py:43](). 

```mermaid
graph TD
    subgraph "CLI Layer"
        A["nehebn2.py:main"] -->|Parses Arguments| B["argparse.ArgumentParser"]
    end
    subgraph "Binary Ninja Headless API"
        A -->|Loads Binary| C["binja.BinaryViewType.get_view_of_file"]
        C -->|Updates Analysis| D["binja.BinaryView.update_analysis"]
    end
    subgraph "Curses TUI Engine"
        A -->|Wraps Terminal| E["curses.wrapper"]
        E -->|Event & Input Loop| F["stdscr.getkey"]
        F -->|Delegates Input| G["components.ProgramState.parseInput"]
        E -->|Render Tick| H["components.ProgramState.render"]
    end

    style A fill:none,stroke:none
    style C fill:none,stroke:none
    style E fill:none,stroke:none
```

**Sources:** `nehebn2.py:13-74`, `readme.md:1-10`

---

## Repository Layout and Core Modules

The repository is structured around a central entrypoint script and a `components` package that handles state management, UI views, configuration, and rendering utilities. 

- `nehebn2.py`: Application entry point, command-line argument handling, loading progress display, and the primary input/render event loop [nehebn2.py:1-74].
- `components/`: Contains the modular subsystems, including context managers (`ProgramState`), view renderers (Linear, Hex, CFG, LeftSideBar), settings management, and curses utility helpers.

For details on the specific view implementations and configuration schemas, see the overarching wiki structure.

**Sources:** `nehebn2.py:1-74`, `readme.md:1-59`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [readme.md](readme.md)
- [requirements.txt](requirements.txt)
- [settings.json](settings.json)

</details>



## Purpose and Scope
This page covers the prerequisites, installation instructions, licensing requirements for Binary Ninja headless usage, and runtime invocation options (including execution via `python nehebn2.py <file>` [readme.md:10] or from within the Binary Ninja interactive script console [readme.md:53]). It also documents the location and purpose of the global configuration file (`settings.json`) [settings.json:1-27].

---

## 1. Prerequisites and Dependencies
Nehebn2 depends on Python 3, the `binaryninja` Python API, `pyfiglet` for generating ASCII banners [readme.md:10, requirements.txt:1], and the standard Python `curses` module for terminal rendering.

### Dependencies Table
| Dependency | Type | Purpose |
| :--- | :--- | :--- |
| `python3` | Runtime | Core interpreter [readme.md:10] |
| `binaryninja-api` | Python Package | Binary analysis backend [readme.md:53] |
| `pyfiglet` | Python Package (`requirements.txt:1`) | Main menu ASCII art banner generation |
| `curses` | Python Standard Library | TUI window management, pad rendering, and input polling |

Sources: [readme.md:10], [readme.md:53], [requirements.txt:1]

---

## 2. Binary Ninja Headless License Requirements
Nehebn2 operates on top of Binary Ninja's headless API [readme.md:10]. To use Nehebn2 externally via the command line, a **Headless License** from Vector35 is required [readme.md:53]. 

Alternatively, if you already have a full GUI installation of Binary Ninja or a valid enterprise license, Nehebn2 can be imported and invoked directly from within the Binary Ninja internal script console without a standalone headless key [readme.md:53].

```mermaid
graph TD
    A["User Invocation"] --> B{"Execution Context"}
    B -->|Standalone CLI| C["Requires Vector35 Headless License"]
    B -->|Binary Ninja GUI Console| D["Uses Existing BN Session / License"]
    C --> E["Nehebn2 Initialized"]
    D --> E
```

Sources: [readme.md:53]

---

## 3. Installation Steps
1. Clone the repository:
   ```bash
   git clone https://github.com/ElykDeer/nehebn2.git
   cd nehebn2
   ```
2. Install Python requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure that your environment can locate the Binary Ninja Python API (often by setting `PYTHONPATH` or installing the binaryninja python module into your active virtual environment).

Sources: [readme.md:10], [requirements.txt:1-2]

---

## 4. Running Nehebn2

### Command-Line Execution
To open a target binary file directly from the shell, invoke `nehebn2.py` with the file path as an argument:
```bash
python nehebn2.py <file>
```

### Binary Ninja Script Console Execution
If running inside the interactive Binary Ninja Python script console, Nehebn2 can be initialized directly inside the session [readme.md:53] by bootstrapping the `ProgramState` context with the currently active `BinaryView`.

```mermaid
sequenceDiagram
    participant User
    participant CLI as nehebn2.py
    participant BN as BinaryNinja API
    participant TUI as Curses Wrapper

    User->>CLI: python nehebn2.py target_binary
    CLI->>BN: Load BinaryView & Start Analysis
    BN--Y->CLI: Analysis Progress / BinaryView Ready
    CLI->>TUI: curses.wrapper(ProgramState)
    TUI-->>User: Interactive TUI Render Loop
```

Sources: [readme.md:10], [readme.md:53]

---

## 5. Configuration File Location (`settings.json`)
The global settings and keybindings are stored in `settings.json` [settings.json:1-27] located at the root of the repository. The file dictates UI dimensions, screen splits, and key mappings:

- **Keybindings**: e.g., `"Key_Shutdown": "KEY_F(1)"` [settings.json:3], `"popupWindowGoto": "g"` [settings.json:25].
- **Dimensions**: e.g., `"functionListScreenWidth": 40` [settings.json:4], `"hexLineLength": 24` [settings.json:23].
- **Focus Options**: e.g., `"BinaryNinjaContextDualFocus": false` [settings.json:6].

Sources: [settings.json:1-27]

---
Sources: [readme.md:10], [readme.md:53], [requirements.txt:1-2], [settings.json:1-27]

---

# Page: Application Entrypoint and Main Loop

# Application Entrypoint and Main Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ProgramState.py](components/ProgramState.py)
- [nehebn2.py](nehebn2.py)

</details>



## Purpose and Scope
This page details the initialization, configuration, file loading, analysis progress tracking, input debuffering, and render/update cycle implemented in `nehebn2.py` and supported by `components/ProgramState.py`. It covers how Nehebn2 bridges the Binary Ninja headless API with the `curses` terminal user interface.

---

## 1. Initialization and Argument Parsing

The application execution begins at the `main(stdscr)` function invoked by `curses.wrapper(main)` [nehebn2.py:13-73](). Upon startup, an argument parser is instantiated using `argparse.ArgumentParser` to check for an optional positional filename argument [nehebn2.py:15-17]().

```mermaid
graph TD
    A["curses.wrapper"] --> B["main(stdscr)"]
    B --> C["argparse.ArgumentParser"]
    C --> D["args.filename"]
    D --> E{"File Exists?"}
    E -->|Yes| F["binja.BinaryViewType.get_view_of_file"]
    E -->|No / Empty| G["ProgramState(stdscr)"]
```

Sources: `[nehebn2.py:1-18]()`

---

## 2. BinaryView Loading and Analysis Progress Bar

If a valid filename is provided, Nehebn2 loads the binary using Binary Ninja's headless API via `binja.BinaryViewType.get_view_of_file()` and triggers analysis initialization with `bv.update_analysis()` [nehebn2.py:23-24](). 

While analysis is running (`bv.analysis_progress` is not `"Idle"`), a custom text-based progress bar is rendered directly onto `stdscr` [nehebn2.py:25-42](). The progress calculation inspects `prog.count` and `prog.total`, adjusting states between `binja.AnalysisState.DisassembleState` ("Disassembling") and general analysis ("Analyzing") [nehebn2.py:32-38](). Once analysis completes, `ProgramState` is initialized with the active `BinaryView` (`bv`) [nehebn2.py:43]().

```mermaid
graph TD
    A["binja.BinaryViewType.get_view_of_file"] --> B["bv.update_analysis"]
    B --> C{"bv.analysis_progress == Idle?"}
    C -->|No| D["stdscr.erase / border"]
    D --> E["Calculate prog.count / prog.total"]
    E --> F["stdscr.addstr loadingText & progress bar"]
    F --> G["stdscr.refresh"]
    G --> C
    C -->|Yes| H["ProgramState(stdscr, bv)"]
```

Sources: `[nehebn2.py:19-48]()`

---

## 3. Input Debuffering and Event Loop

Once initialization concludes, the application enters the main control loop governed by `program.is_running` [nehebn2.py:50](). 

To prevent input lag and excessive CPU usage, an inner debuffering loop captures up to 5 key events per tick using non-blocking terminal reads (`stdscr.getkey()`) [nehebn2.py:52-57](). If curses raises a `"no input"` error under non-blocking mode (`screen.nodelay(True)` in `ProgramState`), the exception is caught, the key buffer is cleared, and the inner loop breaks [nehebn2.py:58-63]().

Input events are delegated to `ProgramState.parseInput(key)`, which checks for global keybindings (such as `Key_Shutdown`) before dispatching to the active context [components/ProgramState.py:27-34]().

```mermaid
graph TD
    A["nehebn2.py Main Loop"] --> B["while program.is_running"]
    B --> C["Inner Input Loop count < 5"]
    C --> D["stdscr.getkey()"]
    D --> E["ProgramState.parseInput(key)"]
    E --> F{"key == Key_Shutdown?"}
    F -->|Yes| G["ProgramState.shutdown()"]
    F -->|No| H["Context.parseInput(key)"]
    D -->|curses.error: no input| I["Clear Key Buffer & Break"]
    I --> J["ProgramState.render()"]
```

Sources: `[nehebn2.py:49-64]()`, `[components/ProgramState.py:1-39]()`

---

## 4. Render and Update Cycle

Following input processing, the render cycle updates the screen buffers and commits physical terminal updates [nehebn2.py:65-67](). 

`ProgramState.render()` invokes `self.context.render()`, which updates underlying curses pads and view components [components/ProgramState.py:35-36](). Finally, `curses.doupdate()` refreshes the physical screen efficiently by minimizing cursor movement and redrawing only changed cells [nehebn2.py:67]().

```mermaid
graph TD
    A["nehebn2.py Render Phase"] --> B["ProgramState.render()"]
    B --> C["Context.render()"]
    C --> D["curses.doupdate()"]
    D --> E["Physical Terminal Screen Refresh"]
```

Sources: `[nehebn2.py:65-68](), [components/ProgramState.py:35-36]()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/BinaryNinjaContext.py](components/BinaryNinjaContext.py)
- [components/ProgramState.py](components/ProgramState.py)
- [components/__init__.py](components/__init__.py)

</details>



Nehebn2 employs a hierarchical state-machine and context-driven architecture to manage the curses user interface, input routing, and Binary Ninja views. At the apex of this design is `ProgramState`, which manages global application lifecycle settings and delegates execution to an active context (`MainMenuContext` or `BinaryNinjaContext`). Contexts, in turn, manage specialized views and render using curses pad primitives.

For detailed information on specific components, see the child pages:
- ProgramState and Context Switching ([ProgramState and Context Switching](#2.1))
- Main Menu Context ([Main Menu Context](#2.2))
- Binary Ninja Context ([Binary Ninja Context](#2.3))

## Context and Ownership Hierarchy

The core architecture separates concerns by delegating state and rendering down a strict hierarchy: `ProgramState` owns a single active context (`MainMenuContext` or `BinaryNinjaContext`), which owns views (`LinearView`, `HexView`, `CFGView`), which manipulate underlying curses pads (`curses.newpad`). 

```mermaid
graph TD
    PS["ProgramState (components/ProgramState.py:7)"] --> MMC["MainMenuContext"]
    PS --> BNC["BinaryNinjaContext (components/BinaryNinjaContext.py:20)"]
    BNC --> LV["LinearView (components/BinaryNinjaContext.py:53)"]
    BNC --> HV["HexView"]
    BNC --> CFGV["CFGView"]
    BNC --> Pads["Curses Pads (alertsScreen, logScreen, etc.)"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Ownership hierarchy bridging application state to specific codebase classes.*

Sources: `components/ProgramState.py:7-23`, `components/BinaryNinjaContext.py:20-54`

## ProgramState and Context Switching

`ProgramState` initializes the curses environment, configures non-blocking input mode via `screen.nodelay(True)`, and holds references to the global settings instance (`SettingsModule`) [components/ProgramState.py:10-17]. Depending on whether a `BinaryView` (`bv`) is provided at startup, `ProgramState` instantiates either a `MainMenuContext` or a `BinaryNinjaContext` [components/ProgramState.py:19-22].

Input events and render calls are intercepted by `ProgramState` and forwarded to the active context after processing global keybindings like `Key_Shutdown` [components/ProgramState.py:27-36]. 

For a complete breakdown of initialization sequences, global keybindings, and shutdown logic, see [ProgramState and Context Switching](#2.1).

Sources: `components/ProgramState.py:7-40`

## Main Menu Context

When launched without a pre-loaded binary, Nehebn2 instantiates `MainMenuContext`. This context manages startup workflows, including file path input buffers, options navigation, logo rendering via ASCII/pyfiglet assets, and asynchronous polling of binary loading and analysis tasks before handing execution over to the analysis phase.

For details on menu states, file loading, and analysis polling, see [Main Menu Context](#2.2).

Sources: `components/ProgramState.py:19-20`, `components/__init__.py:3`

## Binary Ninja Context and View Dispatching

Once a binary is active, `BinaryNinjaContext` serves as the primary UI controller and view dispatcher. It maintains the global cursor position `pos` within the `BinaryView` (`bv`), handles global popups such as the `GOTO` dialog, and delegates view-specific rendering and input handling to active views.

```mermaid
graph LR
    Input["screen input"] --> PS["ProgramState.parseInput() (components/ProgramState.py:27)"]
    PS --> CheckGlobal{"Key_Shutdown?"}
    CheckGlobal -- Yes --> Shutdown["ProgramState.shutdown()"]
    CheckGlobal -- No --> BNCInput["BinaryNinjaContext.parseInput() (components/BinaryNinjaContext.py:103)"]
    BNCInput --> CheckPopup{"Popup Active?"}
    CheckPopup -- GOTO --> GotoHandler["parseInput_popup_goto() (components/BinaryNinjaContext.py:55)"]
    CheckPopup -- NONE --> ViewHandler["currentView.parseInput()"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Input routing flow from `ProgramState` through `BinaryNinjaContext` to specific handlers.*

`BinaryNinjaContext` defines enums for distinct UI modes (`View.LINEAR`, `View.HEX`, `View.CFG`) and modal overlays (`Popup.NONE`, `Popup.GOTO`) [components/BinaryNinjaContext.py:23-31]. It also allocates dedicated curses pads for status alerts, python console output, and logs [components/BinaryNinjaContext.py:38-41].

For detailed documentation on view switching, popups, and disassembly settings, see [Binary Ninja Context](#2.3).

Sources: `components/BinaryNinjaContext.py:20-173`, `components/ProgramState.py:27-36`

---

# Page: ProgramState and Context Switching

# ProgramState and Context Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ProgramState.py](components/ProgramState.py)
- [components/__init__.py](components/__init__.py)

</details>



## Purpose and Scope
This page details the implementation of `ProgramState`, the central orchestrator of the `nehebn2` application. `ProgramState` handles the initialization of the curses terminal environment, manages global keybindings (such as the shutdown trigger), holds reference to global settings, and delegates input parsing and rendering loops to the currently active context (`MainMenuContext` or `BinaryNinjaContext`).

Sources: `[components/ProgramState.py:7-39]()`

---

## Curses Initialization and Lifecycle

When an instance of `ProgramState` is constructed, it configures the underlying curses screen environment and initializes application-wide configurations [components/ProgramState.py:10-18](). 

The initialization procedure performs the following steps:
1. Disables hardware cursor visibility via `curses.curs_set(False)` [components/ProgramState.py:12]().
2. Sets the input stream to non-blocking mode via `screen.nodelay(True)` to ensure the main loop never blocks indefinitely on user input [components/ProgramState.py:13]().
3. Instantiates a global `SettingsModule` object to load configuration values [components/ProgramState.py:17]().
4. Evaluates whether a Binary Ninja view (`bv`) was supplied upon startup. If `bv` is `None`, it initializes `MainMenuContext`; otherwise, it initializes `BinaryNinjaContext` [components/ProgramState.py:19-22]().

Upon destruction, the destructor `__del__` safely restores the terminal's hardware cursor state using `curses.curs_set(True)` [components/ProgramState.py:24-26]().

```mermaid
graph TD
    A["ProgramState.__init__(screen, bv)"] --> B["curses.curs_set(False)"]
    B --> C["screen.nodelay(True)"]
    C --> D["SettingsModule()"]
    D --> E{"bv is None?"}
    E -- Yes --> F["MainMenuContext(self, screen)"]
    E -- No --> G["BinaryNinjaContext(self, screen, bv)"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: ProgramState Initialization Lifecycle mapping to code entities.*

Sources: `[components/ProgramState.py:10-26]()`

---

## Global Keybindings and Shutdown Handling

Input events are funneled through `ProgramState.parseInput(key)` [components/ProgramState.py:27-34](). Before any context-specific handlers are invoked, `ProgramState` inspects the input for global key commands [components/ProgramState.py:28-30]().

Currently, the primary global keybinding is `Key_Shutdown`, which maps to the application termination routine [components/ProgramState.py:29-30]():
- If `key == self.settings["Key_Shutdown"]`, `ProgramState` calls `self.shutdown()` [components/ProgramState.py:29-30]().
- The `shutdown()` method sets the `is_running` flag to `False`, terminating the main execution loop [components/ProgramState.py:38-39]().

```mermaid
sequenceDiagram
    participant MainLoop as main loop
    participant PS as ProgramState
    participant SM as SettingsModule
    participant Ctx as Context (MainMenu/BinaryNinja)

    MainLoop->>PS: parseInput(key)
    PS->>SM: get Key_Shutdown
    alt key == Key_Shutdown
        PS->>PS: shutdown()
        Note over PS: sets is_running = False
    else key != Key_Shutdown
        PS->>Ctx: parseInput(key)
    end
```
*Figure 2: Global Keybinding Evaluation and Delegation Flow.*

Sources: `[components/ProgramState.py:27-39](), [components/SettingsModule.py:1-1]()`

---

## Context Delegation and State Machine Architecture

`ProgramState` acts as a state machine controller. Rather than implementing screen-specific logic directly, it delegates interface responsibilities to its active context member (`self.context`) [components/ProgramState.py:20-22]() [components/ProgramState.py:32-36]().

The active context can be one of two major subsystems:
- **`MainMenuContext`**: Manages file selection, project opening, configuration options, and analysis status polling.
- **`BinaryNinjaContext`**: Manages active Binary Ninja views (Linear, Hex, CFG), sidebars, popups, and the Python console.

### Delegation Methods
- `parseInput(key)`: First checks global bindings, then delegates execution down to `self.context.parseInput(key)` [components/ProgramState.py:27-33]().
- `render()`: Directly invokes `self.context.render()` to refresh the active pad layout on the curses screen [components/ProgramState.py:35-36]().

```mermaid
graph TD
    subgraph "Natural Language Space: State Controller"
    PS["ProgramState Container"]
    end

    subgraph "Code Entity Space: Classes & Methods"
    PS_Class["components/ProgramState.py:ProgramState"] -->|owns| ActiveCtx["self.context"]
    ActiveCtx --> MMC["components/MainMenuContext.py:MainMenuContext"]
    ActiveCtx --> BNC["components/BinaryNinjaContext.py:BinaryNinjaContext"]
    PS_Class -->|delegates parseInput| ActiveCtx
    PS_Class -->|delegates render| ActiveCtx
    end
```
*Figure 3: Bridging State Controller concepts to `ProgramState` code implementations.*

Sources: `[components/ProgramState.py:7-39](), [components/__init__.py:1-5]()`

---

# Page: Main Menu Context

# Main Menu Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Logos/large.logo](Logos/large.logo)
- [Logos/medium.logo](Logos/medium.logo)
- [Logos/small.logo](Logos/small.logo)
- [components/MainMenuContext.py](components/MainMenuContext.py)

</details>



## Purpose and Scope

The `MainMenuContext` acts as the initial control hub and interface state manager when Nehebn2 is launched [components/MainMenuContext.py:12-23](). It provides the primary interactive screen, handles user navigation between main menu options, manages file path text input buffers, drives file loading and analysis polling via Binary Ninja's headless API, and coordinates the handoff to the `BinaryNinjaContext` view layer [components/MainMenuContext.py:24-69](). Additionally, it integrates static ASCII art assets (`Logos/small.logo`) and dynamic `pyfiglet` banners to construct the visual layout [components/MainMenuContext.py:16-17].

Sources: `components/MainMenuContext.py`

---

## Main Menu States and Architecture

`MainMenuContext` operates as a simple state machine inside its `menuContext` attribute, switching between three primary states [components/MainMenuContext.py:20-22]:
* **`0`**: Main Screen (Displays logo, welcome message, and options for opening files or editing settings) [components/MainMenuContext.py:25-32, 99-106].
* **`1`**: Open File Menu (Provides a text-entry buffer for typing target file paths, supporting backspace and submission via newline) [components/MainMenuContext.py:33-81, 108-119].
* **`2`**: Options View (Placeholder state for editing application settings, returning to the main menu on `F2`) [components/MainMenuContext.py:82-86, 121-128].

```
+-------------------------------------------------------+
|                    MainMenuContext                    |
|  - program: ProgramState                              |
|  - screen: curses.window                              |
|  - menupad: curses.window                             |
|  - menuContext: int (0: Main, 1: Open, 2: Options)     |
+-------------------------------------------------------+
                           |
            +--------------+--------------+
            | parseInput() | render()     |
            v              v              v
      [State 0: Main] -> [State 1: Open] -> [State 2: Options]
```

Sources: `components/MainMenuContext.py`

---

## Filename Text Buffer and Input Handling

When `menuContext` is set to `1` (Open File Menu), the application instantiates a 36-character text buffer (`self.filename`) initialized to underscores (`_`) with a tracked `self.cursorIndex` [components/MainMenuContext.py:110-112]. 

* **Backspace (`KEY_BACKSPACE`)**: Decrements `self.cursorIndex` (if greater than `0`) and replaces the character at the index with an underscore (`_`) [components/MainMenuContext.py:39-43].
* **Typing (`not key == ''`)**: Inserts printable characters into `self.filename` at `self.cursorIndex`, advances the index, and clears subsequent tail positions with underscores [components/MainMenuContext.py:74-80].
* **Submission (`\n`)**: Validates whether the string formed by `self.filename` points to a valid file path using `os.path.isfile()` [components/MainMenuContext.py:44-45]. If invalid, it displays a `File Does Not Exist` warning string in the buffer [components/MainMenuContext.py:70-72].

```
+-------------------------------------------------------------+
|                     Open File Input Flow                    |
+-------------------------------------------------------------+
  User Keystroke -> parseInput() checks key
                   |-- KEY_BACKSPACE -> Rewind cursor & clear char
                   |-- \n (Enter)    -> Check os.path.isfile()
                   |                     |-- Valid: Load BinaryView
                   |                     +-- Invalid: Show Error
                   +-- Printable Char-> Append to filename buffer
```

Sources: `components/MainMenuContext.py`

---

## File Loading and Analysis Polling Loop

Upon confirming a valid file path, `MainMenuContext` interfaces directly with Binary Ninja's headless API to parse the binary and poll its background analysis phase before transferring control [components/MainMenuContext.py:44-68].

1. **View Retrieval**: Calls `binja.BinaryViewType.get_view_of_file(filepath, False)` to load the `BinaryView` (`bv`) [components/MainMenuContext.py:47].
2. **Analysis Trigger**: Invokes `bv.update_analysis()` to queue background code analysis [components/MainMenuContext.py:48].
3. **Polling Loop**: Continuously queries `bv.analysis_progress` until its state reaches `"Idle"` [components/MainMenuContext.py:49-51].
4. **Progress Rendering**: During each iteration of the polling loop, it computes the completion percentage based on `prog.count` and `prog.total`, renders an ASCII progress bar, and refreshes `self.menupad` to provide real-time feedback (distinguishing between `AnalysisState.DisassembleState` and general analysis) [components/MainMenuContext.py:52-66].
5. **Context Handoff**: Once analysis completes, `self.program.context` is reassigned to a new `BinaryNinjaContext` instance initialized with `bv`, and input control is handed off [components/MainMenuContext.py:67-68].

```
+-----------------------------------------------------------------+
|               File Loading and Analysis Pipeline                |
+-----------------------------------------------------------------+
  [UserInput: Enter] 
         |
         v
  binja.BinaryViewType.get_view_of_file()
         |
         v
  bv.update_analysis()
         |
         v
  [While Loop: bv.analysis_progress != "Idle"]
         |---> Read prog.state (DisassembleState / Analyzing)
         |---> Compute bar length: int((prog.count / (prog.total+1)) * 34.0)
         |---> Draw border, text, and progress bar onto self.menupad
         v
  [Analysis Idle] -> Instantiate BinaryNinjaContext(self.program, self.screen, bv)
```

Sources: `components/MainMenuContext.py`

---

## Logo and Pyfiglet Banner Integration

The visual layout of the main menu combines statically loaded ASCII art with dynamically formatted typography:
* **`self.welcome`**: Generated via `pyfiglet.figlet_format` using the `rowancap` font with width scaled to `curses.COLS` [components/MainMenuContext.py:16].
* **`self.bnlogo`**: Loaded synchronously from `Logos/small.logo` [components/MainMenuContext.py:17].
* **Rendering**: Both assets are blitted onto the root curses `self.screen` inside `render()` via helper utilities like `drawMultiLineText()`, complemented by sub-pads (`self.menupad`) that render menu prompts relative to the center of the terminal window (`curses.LINES/2`, `curses.COLS/2`) [components/MainMenuContext.py:87-128].

Sources: `components/MainMenuContext.py`, `Logos/small.logo`

---

# Page: Binary Ninja Context

# Binary Ninja Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/BinaryNinjaContext.py](components/BinaryNinjaContext.py)

</details>



## Purpose and Scope
`BinaryNinjaContext` (`components/BinaryNinjaContext.py:20-173`) serves as the primary view dispatcher and state container within `nehebn2` once a binary view (`bv`) is loaded. It manages transitions between different visualization layouts, coordinates modal popup states, initializes curses pads for alerts and consoles, and tracks the global binary offset (`pos`).

This is a parent page providing a high-level overview of the context architecture. For detailed coverage of modal address input and navigation parsing, see [Goto Popup and Modal Input](#2.3.1).

```mermaid
graph TD
    ProgramState["ProgramState"] -->|instantiates| BNC["BinaryNinjaContext<br/>components/BinaryNinjaContext.py:20"]
    BNC -->|manages| Views["View Dispatcher<br/>components/BinaryNinjaContext.py:23"]
    BNC -->|manages| Popups["Popup Dispatcher<br/>components/BinaryNinjaContext.py:28"]
    BNC -->|allocates| Pads["Curses Pads<br/>components/BinaryNinjaContext.py:38"]
    BNC -->|holds| Settings["DisassemblySettings<br/>components/BinaryNinjaContext.py:44"]
```
Sources: `components/BinaryNinjaContext.py:20-54`

## View and Popup State Machine
The context maintains state through internal enumerations and allocated screen regions:
- **`View` Enum**: Manages three visualization modes: `LINEAR`, `HEX`, and `CFG` (`components/BinaryNinjaContext.py:23-26`).
- **`Popup` Enum**: Manages modal overlay states, supporting `NONE` and `GOTO` (`components/BinaryNinjaContext.py:28-31`).
- **Curses Pads**: Allocates dedicated pads for `alertsScreen`, `pythonConsoleScreen`, `logScreen`, and `popupGotoScreen` (`components/BinaryNinjaContext.py:38-41`).
- **Binary Settings**: Instantiates a headless `DisassemblySettings` object (`components/BinaryNinjaContext.py:44`) and tracks the global cursor position `self.pos` (`components/BinaryNinjaContext.py:46`).

Sources: `components/BinaryNinjaContext.py:20-54`

## Input Dispatching and Event Routing
Input events are received via `parseInput(key)` (`components/BinaryNinjaContext.py:103`) and routed based on current states:
1. **View Switching**: Intercepts `BinaryNinjaContextSwitchView` bindings to destroy the current view instance and instantiate the next view in sequence (`components/BinaryNinjaContext.py:104-123`).
2. **Popup Triggers**: Detects goto popup key bindings and initializes the input buffer (`components/BinaryNinjaContext.py:125-129`).
3. **Popup Capture**: Routes keystrokes to `parseInput_popup_goto` when a popup is active (`components/BinaryNinjaContext.py:131-132`).
4. **View Delegation**: Forwards all other inputs to `self.currentView.parseInput(key)` (`components/BinaryNinjaContext.py:135-136`).

```mermaid
graph TD
    Input["parseInput(key)<br/>components/BinaryNinjaContext.py:103"] -->|Switch Key| Switch["Switch View State<br/>components/BinaryNinjaContext.py:104"]
    Input -->|Goto Key| OpenPopup["Initialize GOTO Popup<br/>components/BinaryNinjaContext.py:125"]
    Input -->|Popup Active| GotoInput["parseInput_popup_goto<br/>components/BinaryNinjaContext.py:55"]
    Input -->|Default| Delegate["currentView.parseInput<br/>components/BinaryNinjaContext.py:136"]
```
Sources: `components/BinaryNinjaContext.py:55-137`

For detailed information on the 12-character input buffer, cursor handling, and eval-based address resolution, see [Goto Popup and Modal Input](#2.3.1).

## Rendering Engine
Rendering is handled hierarchically via `render()` (`components/BinaryNinjaContext.py:169`):
- **View Rendering**: Delegates layout rendering to `self.currentView.render()` (`components/BinaryNinjaContext.py:170`).
- **Alerts Rendering**: `render_alerts()` (`components/BinaryNinjaContext.py:138`) writes binary metadata, cursor coordinates, and offset diagnostics into `alertsScreen` and refreshes via `noutrefresh` (`components/BinaryNinjaContext.py:154-155`).
- **Popup Rendering**: `render_popups()` (`components/BinaryNinjaContext.py:157`) draws borders and prompt strings using `drawMultiLineText` when `Popup.GOTO` is active (`components/BinaryNinjaContext.py:161-167`).

Sources: `components/BinaryNinjaContext.py:138-173`

---

# Page: Goto Popup and Modal Input

# Goto Popup and Modal Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/BinaryNinjaContext.py](components/BinaryNinjaContext.py)
- [settings.json](settings.json)

</details>



### Purpose and Scope
This page details the implementation and data flow of the modal Goto popup mechanism within `BinaryNinjaContext` [components/BinaryNinjaContext.py:20-172](). It covers keyboard event interception, the 12-character input buffer management, safe expression evaluation via `eval()`, view-specific offset resets, and curses pad rendering.

---

### Activation and State Transition
When the user presses the goto shortcut (defined as `g` in [settings.json:25]()) while no other popup is active (`self.popup == BinaryNinjaContext.Popup.NONE`), `BinaryNinjaContext.parseInput()` intercepts the key event [components/BinaryNinjaContext.py:125-129](). 

Upon triggering, the application transitions its internal popup state to `BinaryNinjaContext.Popup.GOTO`, allocates a 12-character array initialized with underscores (`['_'] * 12`), and sets the text cursor to index `0`.

```mermaid
graph TD
    A["User Key Event: 'g'"] --> B["BinaryNinjaContext.parseInput()"]
    B --> C{"self.popup == NONE?"}
    C -- Yes --> D["Set self.popup = Popup.GOTO"]
    D --> E["Initialize self.gotoInput = ['_'] * 12"]
    D --> F["Initialize self.gotoCursor = 0"]
    C -- No --> G["Route to active view"]

    sub-graph Code Entities
    B --- B_CODE["components/BinaryNinjaContext.py:103-137"]
    D --- D_CODE["components/BinaryNinjaContext.py:126"]
    E --- E_CODE["components/BinaryNinjaContext.py:127"]
    F --- F_CODE["components/BinaryNinjaContext.py:128"]
    end
```
*Figure 1: Goto Popup Activation Flow and Code Mappings*

Sources: `components/BinaryNinjaContext.py:103-137`, `settings.json:25`

---

### Input Processing and Cursor Management
Once `self.popup` is set to `Popup.GOTO`, all subsequent key events are routed directly to `BinaryNinjaContext.parseInput_popup_goto(key)` [components/BinaryNinjaContext.py:55-102](). 

The buffer handles several key command types:
1. **Backspace (`KEY_BACKSPACE`)**: Decrements `self.gotoCursor`, replaces the character at the new cursor position with `_`. If the cursor is already at `0`, it dismisses the popup entirely and deletes temporary input attributes [components/BinaryNinjaContext.py:56-63]().
2. **Horizontal Arrows (`KEY_LEFT` / `KEY_RIGHT`)**: Adjusts `self.gotoCursor` within the bounds of the input buffer [components/BinaryNinjaContext.py:88-94]().
3. **Character Typing**: Inserts the typed character into `self.gotoInput[self.gotoCursor]`, increments `self.gotoCursor`, and pads trailing positions with `_` [components/BinaryNinjaContext.py:95-102]().

Sources: `components/BinaryNinjaContext.py:55-102`

---

### Address Evaluation and View Reset
Confirming input (via `confirm`, mapped to `\n` in [settings.json:26]()) triggers expression evaluation in `parseInput_popup_goto()` [components/BinaryNinjaContext.py:65-87](). 

The active portion of `self.gotoInput` is joined and evaluated using Python's built-in `eval()` function [components/BinaryNinjaContext.py:67](). If the result evaluates to an integer, `BinaryNinjaContext` updates its global position pointer `self.pos` and resets view-specific offsets depending on the active `BinaryView` mode:

* **Linear View**: Updates `self.pos`, resets `self.currentView.cursorOffset = 0`, and reloads linear disassembly via `self.currentView.loadLinearDisassembly()` [components/BinaryNinjaContext.py:70-73]().
* **Hex View**: Updates `self.pos`, resets `self.currentView.hexOffset = 0`, updates `self.currentView.hexCursor = self.pos`, and reloads hex lines via `self.currentView.loadHexLines()` [components/BinaryNinjaContext.py:74-78]().
* **CFG View**: Updates `self.pos` [components/BinaryNinjaContext.py:79-81]().

```mermaid
graph TD
    A["User presses Enter: confirm"] --> B["parseInput_popup_goto()"]
    B --> C["eval(''.join(self.gotoInput))"]
    C --> D{"Isinstance int?"}
    D -- Yes --> E["Update self.pos = gotoInput"]
    E --> F{"Active View Type?"}
    F -- LINEAR --> G["cursorOffset=0 & loadLinearDisassembly()"]
    F -- HEX --> H["hexOffset=0, hexCursor=pos & loadHexLines()"]
    F -- CFG --> I["Update pos only"]
    G --> J["Close Popup & Delete Buffer"]
    H --> J
    I --> J
    D -- No --> K["Catch Exception & Pass"]

    sub-graph Code Entities
    B --- B_CODE["components/BinaryNinjaContext.py:65"]
    C --- C_CODE["components/BinaryNinjaContext.py:67"]
    E --- E_CODE["components/BinaryNinjaContext.py:71"]
    G --- G_CODE["components/BinaryNinjaContext.py:72-73"]
    H --- H_CODE["components/BinaryNinjaContext.py:76-78"]
    J --- J_CODE["components/BinaryNinjaContext.py:82-84"]
    end
```
*Figure 2: Address Evaluation and View Synchronization Flow*

Sources: `components/BinaryNinjaContext.py:55-87`, `settings.json:26`

---

### Rendering the Goto Popup
The goto dialog is rendered by `BinaryNinjaContext.render_popups()` [components/BinaryNinjaContext.py:157-168]() using a dedicated curses pad `self.popupGotoScreen`, which is initialized with dimensions `3x16` [components/BinaryNinjaContext.py:41]().

During the render cycle:
1. If `self.popup` is `BinaryNinjaContext.Popup.NONE`, rendering is bypassed [components/BinaryNinjaContext.py:157-159]().
2. If active, `self.popupGotoScreen` is erased and a border is drawn [components/BinaryNinjaContext.py:162-163]().
3. The title string `"Goto"` and the current contents of `self.gotoInput` are drawn via utility helpers (`drawMultiLineText`) [components/BinaryNinjaContext.py:165-166]().
4. The pad is flushed to the screen using `noutrefresh()` centered horizontally and vertically on the terminal window [components/BinaryNinjaContext.py:167]().

Sources: `components/BinaryNinjaContext.py:37-42`, `components/BinaryNinjaContext.py:157-168`

---

# Page: Views

# Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/views/CFGView.py](components/views/CFGView.py)
- [components/views/HexView.py](components/views/HexView.py)
- [components/views/LeftSideBar.py](components/views/LeftSideBar.py)
- [components/views/LinearView.py](components/views/LinearView.py)

</details>



The view layer under `components/views/` forms the visual core of Nehebn2, rendering binary data, disassembly, control flow graphs, and auxiliary navigation panes using Python's `curses` library and Binary Ninja's headless API. 

Each view manages its own `curses` pads, focus states, and input handlers, allowing seamless switching between different analytical perspectives of the loaded binary (`BinaryView`). The interface supports both isolated focus and dual-focus modes where sidebar metadata and main views operate concurrently.

For detailed documentation on specific views, refer to the child pages:
- [Linear Disassembly View](#3.1)
- [Hex View](#3.2)
- [CFG View](#3.3)
- [Left Side Bar: Function List and XREFs](#3.4)

---

## View Layer Architecture

The view layer is structured around modular screen components instantiated by the active context (`BinaryNinjaContext`). Every view integrates with a shared `LeftSideBar` for function navigation and cross-reference inspection while maintaining its own primary display buffer (`curses.newpad`).

```mermaid
graph TD
    BinaryNinjaContext["BinaryNinjaContext"] --> LinearView["LinearView\ncomponents/views/LinearView.py"]
    BinaryNinjaContext --> HexView["HexView\ncomponents/views/HexView.py"]
    BinaryNinjaContext --> CFGView["CFGView\ncomponents/views/CFGView.py"]
    LinearView --> LeftSideBar["LeftSideBar\ncomponents/views/LeftSideBar.py"]
    HexView --> LeftSideBar
    CFGView --> LeftSideBar
```
*Diagram 1: View Layer Component Hierarchy.*

Sources: `components/views/LinearView.py:7-23`(), `components/views/HexView.py:6-16`(), `components/views/CFGView.py:7-19`(), `components/views/LeftSideBar.py:6-15`()

---

## Focus and Input Routing Model

Views implement a multi-region focus model (`Focus` enums) that routes user input and renders visual borders (or highlighted borders like `#`) depending on whether the user is interacting with the main viewing area, the function list, or cross-references. When `BinaryNinjaContextDualFocus` is enabled in settings, inputs are broadcast to both the primary view and the function list simultaneously [components/views/LinearView.py:100-108](), [components/views/CFGView.py:33-41]().

```mermaid
graph TD
    UserKey[Key Input] --> ViewParse["parseInput(key)\ncomponents/views/LinearView.py"]
    ViewParse --> DualCheck{BinaryNinjaContextDualFocus}
    DualCheck -->|True| DualRoute[Dispatch to Main & LeftSideBar]
    DualCheck -->|False| FocusCheck{Focus State}
    FocusCheck -->|MAIN| MainRoute[parseInput_main]
    FocusCheck -->|FUNC| FuncRoute[parseInput_functionList]
    FocusCheck -->|XREF| XrefRoute[parseInput_xrefs]
```
*Diagram 2: Input Routing and Focus Control Flow.*

Sources: `components/views/LinearView.py:91-109`(), `components/views/CFGView.py:24-42`()

---

## Sub-Views Overview

### 3.1 Linear Disassembly View
Managed by the `LinearView` class [components/views/LinearView.py:7-138](), this view interfaces directly with Binary Ninja's linear disassembly APIs (`get_next_linear_disassembly_lines`, `get_previous_linear_disassembly_lines`) to render instructions, manage offsets (`posOffset`, `cursorOffset`, `realOffset`), and highlight the active cursor. For full details, see [Linear Disassembly View](#3.1).

Sources: `components/views/LinearView.py:7-139`()

### 3.2 Hex View
Implemented by the `HexView` class [components/views/HexView.py:6-146](), the hex editor uses `BinaryReader` to load memory lines, formats hex and ASCII representations, handles sparse sections, provides a nibble-precise cursor (0.5 steps), and allows direct byte patching via `bv.write`. For full details, see [Hex View](#3.2).

Sources: `components/views/HexView.py:6-147`()

### 3.3 CFG View
Represented by the `CFGView` class [components/views/CFGView.py:7-62](), this acts as a placeholder control-flow graph view supporting focus switching between main, function list, and XREF panes, complete with border rendering logic. For full details, see [CFG View](#3.3).

Sources: `components/views/CFGView.py:7-62`()

### 3.4 Left Side Bar
Shared across views via the `LeftSideBar` class [components/views/LeftSideBar.py:6-110](), it provides function list navigation, selection tracking, and code cross-reference lookups using `bv.get_code_refs`. For full details, see [Left Side Bar: Function List and XREFs](#3.4).

Sources: `components/views/LeftSideBar.py:6-110`()

---

# Page: Linear Disassembly View

# Linear Disassembly View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/views/LinearView.py](components/views/LinearView.py)

</details>



The **Linear Disassembly View** (`LinearView`) is the primary interface for inspecting and navigating assembly code in Nehebn2. It leverages Binary Ninja's headless linear disassembly APIs to fetch instruction streams, manage screen offsets (`posOffset`, `cursorOffset`, `realOffset`), handle scrolling/paging operations, and render instructions with cursor highlighting and side-bar integration.

This page describes the architecture, key data flows, data structures, and rendering lifecycle of `LinearView`.

---

## 1. Overview and Architecture

`LinearView` is defined in `components/views/LinearView.py`. It operates within the `BinaryNinjaContext` (`bnc`) framework and manages a dedicated curses pad (`linearDisassemblyScreen`) alongside a `LeftSideBar` component for functions and cross-references [components/views/LinearView.py:7-23]().

### Focus and Sub-Views

The view supports three focus states via its nested `Focus` enum:
- `MAIN`: Keyboard input is routed to the linear disassembly scrolling/cursor movement logic [components/views/LinearView.py:8-11, 103-104]().
- `FUNC`: Focus shifts to the function list pane within the `LeftSideBar` [components/views/LinearView.py:10, 106]().
- `XREF`: Focus shifts to the cross-references pane within the `LeftSideBar` [components/views/LinearView.py:11, 108]().

Additionally, if `BinaryNinjaContextDualFocus` is enabled in settings, both the sidebar and the main disassembly view receive input simultaneously [components/views/LinearView.py:100-102]().

```mermaid
graph TD
    A["BinaryNinjaContext"] --> B["LinearView"]
    B --> C["LeftSideBar"]
    B --> D["linearDisassemblyScreen (curses.newpad)"]
    C --> E["Function List Pane"]
    C --> F["XREF Pane"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [components/views/LinearView.py:7-23]()*

---

## 2. Core State Variables and Offsets

`LinearView` maintains three critical offset metrics to keep track of where the user is looking relative to the underlying Binary Ninja disassembly engine:

1. **`posOffset`**: The displacement in lines between the top of the screen and the rendered location of `self.bnc.pos` [components/views/LinearView.py:17]().
2. **`cursorOffset`**: The offset (in lines) from the top of the screen to the current visual cursor in the linear view [components/views/LinearView.py:18]().
3. **`realOffset`**: Calculated dynamically as `posOffset - disassBlockOffset`, representing the relative alignment between the requested position and block boundaries fetched from Binary Ninja [components/views/LinearView.py:35-36].

---

## 3. Disassembly Loading (`loadLinearDisassembly`)

When `loadLinearDisassembly()` is called, the view queries Binary Ninja's linear disassembly API using `get_linear_disassembly_position_at`, `get_next_linear_disassembly_lines`, and `get_previous_linear_disassembly_lines` [components/views/LinearView.py:25-61]().

```mermaid
sequenceDiagram
    participant LV as LinearView
    participant BNC as BinaryNinjaContext
    participant BV as BinaryView (BN API)

    LV->>BNC: Access bv and pos
    BNC->>BV: get_linear_disassembly_position_at(pos)
    BV-->>LV: current disassembly position object
    LV->>BV: get_next_linear_disassembly_lines(...)
    Note over LV,BV: Compute block offset and fetch top/bottom lines
    LV->>BV: get_previous_linear_disassembly_lines(...) (up to realOffset)
    LV->>BV: get_next_linear_disassembly_lines(...) (up to screen height)
    LV->>LV: Assemble self.disassemblyLines
```
*Sources: [components/views/LinearView.py:25-61]()*

### Implementation Details

1. **Find Block Offset**: Iterates through the next linear disassembly lines starting from `self.bnc.pos` to find the exact line matching `self.bnc.pos`, counting `disassBlockOffset` [components/views/LinearView.py:27-32]().
2. **Calculate `realOffset`**: Computes `self.realOffset = self.posOffset - disassBlockOffset` [components/views/LinearView.py:35-36]().
3. **Fetch Previous Lines (`topLines`)**: Pulls preceding lines upward until `realOffset` is satisfied [components/views/LinearView.py:38-45]().
4. **Fetch Subsequent Lines (`bottomLines`)**: Pulls succeeding lines downward to fill the remainder of the terminal height [components/views/LinearView.py:47-54]().
5. **Slice and Store**: Combines `topLines` and `bottomLines`, slicing appropriately to match the viewport [components/views/LinearView.py:56-60]().

---

## 4. Input Handling and Scrolling

Input handling is split between `parseInput()` (focus routing) and `parseInput_main()` (scrolling, paging, and position adjustment) [components/views/LinearView.py:62-109]().

```mermaid
graph TD
    A["LinearView.parseInput(key)"] --> B{"Dual Focus Enabled?"}
    B -- Yes --> C["Parse LeftSideBar input & parseInput_main(key)"]
    B -- No --> D{"Check Focus State"}
    D -- MAIN --> E["parseInput_main(key)"]
    D -- FUNC --> F["leftSideBar.parseInput_functionList(key)"]
    D -- XREF --> G["leftSideBar.parseInput_xrefs(key)"]

    E --> H["Handle Scroll / Page Up / Page Down"]
    H --> I["Clamp cursorOffset & adjust posOffset"]
    I --> J["Update bnc.pos if line address changes"]
```
*Sources: [components/views/LinearView.py:62-109]()*

### Scrolling and Viewport Adjustments

- **Scroll Down / Up**: Increments or decrements `cursorOffset` by 1 based on user settings (`linearDisassemblyScrollDown` / `linearDisassemblyScrollUp`) [components/views/LinearView.py:66-69]().
- **Page Down / Up**: Shifts `cursorOffset` by the screen height minus 3 (`linearDisassemblyPageDown` / `linearDisassemblyPageUp`) [components/views/LinearView.py:70-73]().
- **Boundary Clamping**: If `cursorOffset` goes below `0` or exceeds the screen height, `posOffset` is adjusted accordingly and `loadLinearDisassembly()` is re-invoked [components/views/LinearView.py:76-84]().
- **Address Synchronization**: If the selected line's address differs from `self.bnc.pos`, `self.bnc.pos` is updated to match the new instruction address [components/views/LinearView.py:85-89]().

---

## 5. Rendering Lifecycle

The `render()` method updates the sidebar, clears the disassembly pad, draws borders, and prints each disassembly line with appropriate cursor highlighting [components/views/LinearView.py:110-138]().

```mermaid
graph TD
    A["LinearView.render()"] --> B["Render LeftSideBar based on focus"]
    B --> C["Erase linearDisassemblyScreen"]
    C --> D{"Draw Border"}
    D --> E["Calculate rendRange for visible lines"]
    E --> F["Iterate over disassemblyLines"]
    F --> G{"Is yLine == cursorOffset?"}
    G -- Yes --> H["addstr with curses.A_STANDOUT"]
    G -- No --> I["addstr standard style"]
    H & I --> J["Draw 'Linear' title string"]
    J --> K["noutrefresh to curses screen"]
```
*Sources: [components/views/LinearView.py:110-138]()*

### Highlighting and Drawing

- **Cursor Highlighting**: When `yLine == self.cursorOffset`, the line is rendered using `curses.A_STANDOUT` to provide visual feedback for the active cursor [components/views/LinearView.py:131-132]().
- **Border Rendering**: Draws a custom border around the pad depending on focus and dual-focus configuration [components/views/LinearView.py:119-122]().
- **Pad Refresh**: Flushes the pad to the terminal screen using `noutrefresh` with defined screen coordinates offset by `functionListScreenWidth` [components/views/LinearView.py:138]().

---

Sources:
- `components/views/LinearView.py`

---

# Page: Hex View

# Hex View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/views/HexView.py](components/views/HexView.py)

</details>



## Purpose and Scope
The Hex View component (`[components/views/HexView.py:6-146]()`) provides a terminal-based hexadecimal and ASCII inspection interface within the `nehebn2` TUI. It interfaces directly with Binary Ninja's underlying `BinaryView` and `BinaryReader` APIs to present paged memory blocks, handle unmapped sparse file regions, support nibble-level (0.5 step) cursor navigation, and execute real-time byte patching via `bv.write()`.

Sources: `[components/views/HexView.py:6-146]()`

---

## 1. Initialization and State Model

When instantiated, the `HexView` class (`[components/views/HexView.py:6-16]()`) accepts the current Binary Ninja context (`bnc`) and establishes the primary state structures required for rendering and cursor tracking:
* **Binary Reader**: Wraps `bnc.bv` using Binary Ninja's `BinaryReader` (`[components/views/HexView.py:11]`).
* **Screen Pad**: Allocates a curses pad (`hexScreen`) sized to the current terminal dimensions minus one line (`[components/views/HexView.py:13]`).
* **Offsets and Cursors**: Initializes `hexOffset` to `0` (`[components/views/HexView.py:14]`) and synchronizes `hexCursor` with the global position `bnc.pos` (`[components/views/HexView.py:15]`).
* **Initial Load**: Triggers `loadHexLines()` to populate the initial buffer view (`[components/views/HexView.py:16]`).

```mermaid
graph TD
    A["BinaryNinjaContext (bnc)"] --> B["HexView.__init__"]
    B --> C["BinaryReader(bnc.bv)"]
    B --> D["curses.newpad(curses.LINES-1, curses.COLS)"]
    B --> E["hexOffset = 0"]
    B --> F["hexCursor = bnc.pos"]
    B --> G["loadHexLines()"]

    sub:CodeEntitySpace
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style G fill:none,stroke:none
```
Sources: `[components/views/HexView.py:6-17]()`

---

## 2. Line Loading and Sparse Section Handling

The `loadHexLines()` method (`[components/views/HexView.py:18-57]()`) handles fetching and formatting memory chunks for the curses pad display:
1. **Screen Boundary Calculation**: Computes `topOfScreen` based on `bnc.pos`, `hexLineLength` settings, and the current `hexOffset` (`[components/views/HexView.py:21-22]`).
2. **Chunk Reading**: Seeks the `BinaryReader` to `topOfScreen` and reads lines of length `hexLineLength` (`[components/views/HexView.py:23-27]`).
3. **Sparse Section Management**: If a memory read returns `None` (indicating unmapped or sparse regions), it falls back to a byte-by-byte accumulation loop (`[components/views/HexView.py:30-35]`) and pads missing regions with separator characters (`[components/views/HexView.py:46-47]`).
4. **Formatting**: Converts byte sequences into hexadecimal strings (`byteValues`) and filters ASCII representations, replacing non-printable characters with `.` (`[components/views/HexView.py:38-40]`).

```mermaid
graph TD
    HLL["HexView.loadHexLines"] --> BRSeek["br.seek(topOfScreen)"]
    BRSeek --> ReadChunk["br.read(hexLineLength)"]
    ReadChunk --> CheckNull{"line_bytes is None?"}
    CheckNull -- Yes --> SparseLoop["Byte-by-byte fallback read"]
    CheckNull -- No --> FormatHex["Format hex & ASCII strings"]
    SparseLoop --> FormatHex
    FormatHex --> AppendLines["self.hexLines.append(...)"]

    Sources: `[components/views/HexView.py:18-57]()`
```
Sources: `[components/views/HexView.py:18-57]()`

---

## 3. Input Parsing and Nibble Cursor Mechanics

User input is routed through `parseInput(key)` (`[components/views/HexView.py:58-129]()`), which manages two-dimensional navigation and nibble-level patching:
* **Horizontal Navigation (0.5 Steps)**: Left and right movement keys alter `hexCursor` in increments of `0.5` (`[components/views/HexView.py:61,69]`). This allows targeting either the high nibble or low nibble of a single byte. Full integer steps increment or decrement `bnc.pos` (`[components/views/HexView.py:63-74]`).
* **Vertical Navigation**: Line and page scrolling adjustments modify `hexOffset` and shift `bnc.pos` and `hexCursor` by multiples of `hexLineLength` (`[components/views/HexView.py:76-91]`).
* **Byte Patching**: When alphanumeric keys matching hex digits (`0-9`, `a-f`) are pressed (`[components/views/HexView.py:93]`), `parseInput` writes directly to the binary view via `bnc.bv.write()` (`[components/views/HexView.py:95,103]`). It preserves the unaffected nibble using bitmask operations (`0b11110000` or `0b00001111`) (`[components/views/HexView.py:96,104]`).
* **Boundary Clamping**: Ensures `hexOffset` and `bnc.pos` stay within bounds defined by `bv.start` and `bv.end` (`[components/views/HexView.py:109-119]`).

```mermaid
graph TD
    PI["HexView.parseInput(key)"] --> CheckKey{"Key Type?"}
    CheckKey -- "Left/Right" --> NibbleStep["hexCursor +/-= 0.5 \n bnc.pos +/-= 1 (on int boundary)"]
    CheckKey -- "Up/Down/Page" --> LineStep["hexOffset +/-= delta \n bnc.pos +/-= delta * hexLineLength"]
    CheckKey -- "Hex Digit (0-9, a-f)" --> PatchByte["bv.write(bnc.pos, modified_byte)"]
    NibbleStep --> ClampCheck["Boundary Clamping (bv.start / bv.end)"]
    LineStep --> ClampCheck
    PatchByte --> ClampCheck
    ClampCheck --> Reload["loadHexLines()"]

    Sources: `[components/views/HexView.py:58-129]()`
```
Sources: `[components/views/HexView.py:58-129]()`

---

## 4. Rendering and Curses Integration

The `render()` method (`[components/views/HexView.py:130-146]()`) refreshes the view container on screen:
* **Pad Erasure & Border**: Clears `hexScreen` and draws a bounding box border (`[components/views/HexView.py:131-132]`).
* **Cursor Highlighting**: Iterates through `hexLines`. For the line matching `hexOffset`, it evaluates character positions against `hexCursor` and applies `curses.A_STANDOUT` styling to highlight the active nibble (`[components/views/HexView.py:134-140]`).
* **Title and Refresh**: Draws the `"Hex"` title header in the top-right corner and invokes `noutrefresh` to queue the pad for the main loop's update cycle (`[components/views/HexView.py:144-146]`).

```mermaid
graph TD
    RN["HexView.render"] --> ErasePad["self.hexScreen.erase()"]
    ErasePad --> DrawBorder["self.hexScreen.border()"]
    DrawBorder --> LineLoop["Iterate hexLines"]
    LineLoop --> CheckActiveLine{"yLine == hexOffset?"}
    CheckActiveLine -- Yes --> HighlightNibble["Apply curses.A_STANDOUT at hexCursor column"]
    CheckActiveLine -- No --> DrawPlain["Draw standard line string"]
    HighlightNibble --> DrawTitle["drawMultiLineText('Hex')"]
    DrawPlain --> DrawTitle
    DrawTitle --> NoutRefresh["self.hexScreen.noutrefresh(...)"]

    Sources: `[components/views/HexView.py:130-146]()`
```
Sources: `[components/views/HexView.py:130-146]()`

---

# Page: CFG View

# CFG View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/views/CFGView.py](components/views/CFGView.py)
- [readme.md](readme.md)

</details>



## Purpose and Scope

The `CFGView` component (`[components/views/CFGView.py:7-62]()`) serves as the designated placeholder for the control-flow graph (CFG) visualization mode within `nehebn2`. Although full graph rendering is not yet implemented (`[readme.md:18]()`, `[components/views/CFGView.py:57]()`), the view establishes the structural patterns required by the application's view layer: managing a local focus model, routing input events between the main graph area and sidebar panes, handling dual-focus configurations, and rendering pad-based curses interfaces alongside the shared `LeftSideBar` (`[components/views/CFGView.py:13-62]()`).

Sources: `[readme.md:18]()`, `[components/views/CFGView.py:7-62]()`

---

## Class Architecture and Initialization

The `CFGView` class encapsulates its own sub-pane state, including a dedicated curses pad (`self.cfgScreen`) and a composition relationship with `LeftSideBar` (`[components/views/CFGView.py:7-20]()`). 

When initialized via `__init__(self, bnc)`, the view stores a reference to the active `BinaryNinjaContext` (`bnc`), initializes the focus state to `Focus.MAIN`, instantiates the `LeftSideBar`, and allocates a curses pad for the graph viewport (`[components/views/CFGView.py:13-20]()`).

```mermaid
graph TD
    A["CFGView.__init__"] --> B["self.bnc = bnc"]
    A --> C["self.focus = CFGView.Focus.MAIN"]
    A --> D["self.leftSideBar = LeftSideBar(bnc)"]
    A --> E["self.cfgScreen = curses.newpad(...)"]

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Initialization mapping from natural language initialization steps to `CFGView` attributes.*

Sources: `[components/views/CFGView.py:13-20]()`

---

## Focus Model and Input Handling

`CFGView` defines a local `Focus` enumeration (`[components/views/CFGView.py:8-11]`) containing three states:
* `MAIN`: Focus is on the primary CFG viewport area.
* `FUNC`: Focus is delegated to the function list pane within the `LeftSideBar`.
* `XREF`: Focus is delegated to the cross-references pane within the `LeftSideBar`.

Input event routing is managed through `parseInput(self, key)` (`[components/views/CFGView.py:24-42]()`). Pressing the configured switch-focus key (`BinaryNinjaContextSwitchFocus`) cycles the active focus state sequentially between `MAIN`, `FUNC`, and `XREF` (`[components/views/CFGView.py:25-32]()`).

```mermaid
graph TD
    I["parseInput(key)"] --> CheckFocusKey{{"key == BinaryNinjaContextSwitchFocus?"}}
    CheckFocusKey -- Yes --> Cycle["Cycle Focus: MAIN -> FUNC -> XREF -> MAIN"]
    CheckFocusKey -- No --> CheckDual{{"BinaryNinjaContextDualFocus enabled?"}}
    Cycle --> CheckDual
    
    CheckDual -- Yes --> RouteBoth["Call parseInput_main() AND leftSideBar.parseInput_functionList()"]
    CheckDual -- No --> RouteSingle{{"self.focus state"}}
    
    RouteSingle -- MAIN --> CallMain["parseInput_main(key)"]
    RouteSingle -- FUNC --> CallFunc["leftSideBar.parseInput_functionList(key)"]
    RouteSingle -- XREF --> CallXref["leftSideBar.parseInput_xrefs(key)"]

    sub6["Code Entities in CFGView.parseInput"]
    style sub6 fill:none,stroke:none
```
*Figure 2: Input routing flow within `CFGView.parseInput` (`[components/views/CFGView.py:24-42]()`).*

When `BinaryNinjaContextDualFocus` is enabled in settings, inputs are broadcast simultaneously to both the primary viewport handler (`parseInput_main`, which is currently a stub `[components/views/CFGView.py:21-22]()`) and the function list (`parseInput_functionList`) (`[components/views/CFGView.py:33-35]()`). Otherwise, input is dispatched exclusively to the active subsystem based on `self.focus` (`[components/views/CFGView.py:36-41]()`).

Sources: `[components/views/CFGView.py:8-42]()`

---

## Pad Rendering and Border Management

The `render(self)` method (`[components/views/CFGView.py:43-62]()`) coordinates screen updates across the sidebar and the main CFG pad.

```
+-----------------------------------+---------------------------------------+
| LeftSideBar                       | CFGView Pad (`self.cfgScreen`)        |
| (Function List / XREFs)           |                                       |
| Width: `functionListScreenWidth`  | Width: COLS - `functionListScreenWidth|
|                                   |                                       |
|                                   |  # Control Flow Graph!            CFG |
|                                   |  #                                    |
+-----------------------------------+---------------------------------------+
```

1. **Sidebar Rendering**: Delegates rendering to `self.leftSideBar.render(...)` with the appropriate focus context (`LeftSideBar.Focus.FUNC`, `LeftSideBar.Focus.XREF`, or `None`) (`[components/views/CFGView.py:43-49]()`).
2. **Pad Clearing and Borders**: Erases `self.cfgScreen` (`[components/views/CFGView.py:51]()`). If focus is on `MAIN` and dual-focus is disabled, it draws a custom border using hash characters (`'#'`); otherwise, it applies the standard curses border (`[components/views/CFGView.py:52-55]()`).
3. **Placeholder Content**: Renders placeholder strings via `drawMultiLineText` (`[components/views/CFGView.py:1]`) such as `"Control Flow Graph!"` at coordinates `(1, 1)` and a `"CFG"` title badge aligned to the top-right corner (`[components/views/CFGView.py:58-60]()`).
4. **Pad Refresh**: Flushes the pad to the terminal screen using `self.cfgScreen.noutrefresh(...)`, sizing it based on `functionListScreenWidth` and terminal dimensions (`[components/views/CFGView.py:61]()`).

Sources: `[components/views/CFGView.py:1-62]()`

---

# Page: Left Side Bar: Function List and XREFs

# Left Side Bar: Function List and XREFs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/views/LeftSideBar.py](components/views/LeftSideBar.py)

</details>



## Purpose and Scope
The `LeftSideBar` component manages the sidebar interface in the `nehebn2` TUI, split vertically into two distinct curses pads: the **Function List Pane** and the **Cross-References (XREFs) Pane**. It provides navigational access to all functions detected within the loaded binary view and displays incoming code references for the currently selected instruction or address. This page details the layout configuration, pad management, focus states, input handling, and the known performance bottlenecks associated with Binary Ninja name-lookup APIs.

Sources: [components/views/LeftSideBar.py:6-110]()

---

## Layout and Initialization
The sidebar is instantiated by `BinaryNinjaContext` and relies on settings defined in the global configuration schema for dimensions [components/views/LeftSideBar.py:11-16](). It initializes two independent curses pads: `functionListScreen` and `xrefsScreen`. 

The sidebar features a nested `Focus` enumeration to track which sub-pane currently captures keyboard input or active border highlighting [components/views/LeftSideBar.py:7-10]().

```mermaid
graph TD
    BNC["BinaryNinjaContext"] --> LSB["LeftSideBar.__init__"]
    LSB --> FLP["functionListScreen (curses.newpad)"]
    LSB --> XRP["xrefsScreen (curses.newpad)"]
    LSB --> FEN["LeftSideBar.Focus.FUNC / XREF"]
```
*Figure 1: LeftSideBar Initialization and Pad Allocation.*

Sources: [components/views/LeftSideBar.py:6-16]()

---

## Function List Pane and Navigation
The function list pane renders a scrollable list of all functions available in `bnc.bv.functions` [components/views/LeftSideBar.py:36](). 

### Rendering and Caching Flag
To mitigate curses rendering overhead, the flag `updateFunctionList` dictates whether the pad needs to be erased and fully redrawn [components/views/LeftSideBar.py:25-39](). When focused (and dual-focus mode is disabled), a custom border is drawn; otherwise, a default border is rendered [components/views/LeftSideBar.py:28-31]().

### Input Parsing and Selection
Input events mapped via settings allow users to scroll up, scroll down, page up, or page down through the function list [components/views/LeftSideBar.py:77-84](). Pressing the selection key triggers a jump to the selected function:
1. Retrieves the function object via `self.bnc.bv.functions[self.funcListPos + self.funcListCur]` [components/views/LeftSideBar.py:86]().
2. Updates the global position pointer `self.bnc.pos` to `selection.start` [components/views/LeftSideBar.py:87]().
3. Resets `self.cursorOffset` and triggers a reload of the linear disassembly view [components/views/LeftSideBar.py:88-89]().

```mermaid
graph TD
    KeyInput["parseInput_functionList(key)"] --> CheckKey{Key Type}
    CheckKey -->|Scroll/Page| UpdateCursor["Update funcListCur & funcListPos"]
    CheckKey -->|Select Function| GetFunc["selection = bnc.bv.functions[...]"]
    GetFunc --> SetPos["bnc.pos = selection.start"]
    SetPos --> LoadDisasm["self.loadLinearDisassembly()"]
    UpdateCursor --> SetFlag["self.updateFunctionList = True"]
```
*Figure 2: Function Selection and Navigation Flow.*

Sources: [components/views/LeftSideBar.py:22-44](), [components/views/LeftSideBar.py:75-107]()

---

## Cross-References (XREFs) Pane
The XREFs pane queries Binary Ninja's headless API to resolve code references pointing to the active cursor position (`self.bnc.pos`) [components/views/LeftSideBar.py:54]().

### Data Flow and Formatting
1. Calls `self.bnc.bv.get_code_refs(self.bnc.pos)` to retrieve all code reference objects [components/views/LeftSideBar.py:54]().
2. Iterates through the returned references, formatting the address and referencing function name [components/views/LeftSideBar.py:56-59]().
3. Appends the disassembled instruction text retrieved via `self.bnc.bv.get_disassembly(xref.address)` [components/views/LeftSideBar.py:60-61]().
4. Renders the resulting lines into `xrefsScreen` using utility function `drawList()` [components/views/LeftSideBar.py:62](). If no references exist, a `:(` fallback string is displayed [components/views/LeftSideBar.py:64-66]().

```mermaid
graph TD
    GetRefs["bnc.bv.get_code_refs(bnc.pos)"] --> LoopRefs["Iterate xrefs"]
    LoopRefs --> FormatLine["Format Address & xref.function.name"]
    FormatLine --> GetDisasm["bnc.bv.get_disassembly(xref.address)"]
    GetDisasm --> Draw["drawList(1, 2, xrefLines, xrefsScreen)"]
```
*Figure 3: XREF Resolution and Rendering Pipeline.*

Sources: [components/views/LeftSideBar.py:45-70]()

---

## Performance Bottleneck: Name-Lookup Latency
The codebase explicitly notes a performance issue within `render_functionList` [components/views/LeftSideBar.py:23-24](). Accessing `self.bnc.bv.functions[yLine].name` during iterative pad rendering introduces significant input lag because name resolution across all binary functions queries underlying Binary Ninja analysis structures on every draw cycle when `updateFunctionList` is triggered [components/views/LeftSideBar.py:36-38](). 

Sources: [components/views/LeftSideBar.py:22-40]()

---

# Page: Configuration and Utilities

# Configuration and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/utils.py](components/utils.py)
- [settings.json](settings.json)

</details>



# Purpose and Scope
This page covers section 4 of the Nehebn2 wiki, detailing the supporting infrastructure of the application, including the settings system, keybindings schema, curses rendering helpers, and static assets/repository housekeeping [settings.json:1-27, components/utils.py:1-28](). As a parent page, it provides a high-level overview of these subsystems and links to detailed child pages.

For full technical details, see the child pages:
- [Settings System and Keybindings](#4.1)
- [Curses Rendering Utilities](#4.2)
- [Assets and Repository Housekeeping](#4.3)

---

## 4.1. Settings System and Keybindings
The settings system manages user configuration via `settings.json`, controlling everything from global keybindings (`Key_Shutdown`, `popupWindowGoto`) and screen dimensions (`functionListScreenWidth`, `xrefsScreenHeight`) to rendering parameters like `hexLineLength` and `BinaryNinjaContextDualFocus` [settings.json:1-27](). 

For details, see [Settings System and Keybindings](#4.1).

Sources:
- `settings.json` [settings.json:1-27]()

---

## 4.2. Curses Rendering Utilities
The rendering utilities module (`components/utils.py`) provides foundational drawing helpers used across all views and contexts [components/utils.py:1-27](). Functions like `drawMultiLineText`, `drawMultiLineList`, and `drawList` handle string placement, line clipping, boundaries (`boarder` flag), and height/width constraints [components/utils.py:2-27]().

```mermaid
graph TD
    A["Main View / Context"] -->|Calls| B["components/utils.py"]
    B -->|drawMultiLineText| C["drawMultiLineText(y, x, string, screen)"]
    B -->|drawMultiLineList| D["drawMultiLineList(y, x, stringList, screen)"]
    B -->|drawList with clipping/borders| E["drawList(y, x, stringList, screen, maxWidth, maxHeight, boarder)"]
```
*Figure 4.1: Rendering utility function hierarchy and invocation flow.*

For details, see [Curses Rendering Utilities](#4.2).

Sources:
- `components/utils.py` [components/utils.py:1-27]()

---

## 4.3. Assets and Repository Housekeeping
Repository assets include ASCII art banners located under `Logos/`, documentation aids such as `demo.gif`, licensing details (`LICENSE`), version control exclusions (`.gitignore`), and project dependencies (`requirements.txt`). These assets support runtime branding, documentation, and environment setup.

For details, see [Assets and Repository Housekeeping](#4.3).

Sources:
- `settings.json` [settings.json:1-27]()
- `components/utils.py` [components/utils.py:1-27]()

---

# Page: Settings System and Keybindings

# Settings System and Keybindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/SettingsModule.py](components/SettingsModule.py)
- [settings.json](settings.json)

</details>



## Purpose and Scope
This section details the configuration infrastructure of `nehebn2`, managed through the `SettingsModule` class and the persistent `settings.json` file. It covers the load, save, and dirty-tracking semantics, the complete schema for keybindings, pane dimensions, line lengths, and dual-focus configurations.

Sources: [components/SettingsModule.py:4-33](), [settings.json:1-27]()

---

## `SettingsModule` Implementation and Lifecycle

The settings system revolves around the `SettingsModule` class defined in `components/SettingsModule.py`. This class acts as an in-memory buffer for user configurations, providing dictionary-like access semantics while managing disk persistence via a dirty flag.

### Core Lifecycle Methods

- **`__init__(self)`**: Initializes the module by setting the configuration filename to `"settings.json"`, setting `self.dirty = False`, and immediately invoking `load()` [components/SettingsModule.py:6-9]().
- **`__getitem__(self, key)`**: Retrieves a configuration value from the underlying `self.settingsObject` dictionary [components/SettingsModule.py:11-13]().
- **`__setitem__(self, key, value)`**: Updates or inserts a configuration entry, automatically toggling `self.dirty = True` to mark the configuration state as modified [components/SettingsModule.py:15-19]().
- **`__del__(self)`**: Destructor method that checks `self.dirty`. If true, it automatically triggers `save()` to persist modifications before object destruction [components/SettingsModule.py:20-23]().
- **`load(self)`**: Opens `self.filename` and parses the JSON content into `self.settingsObject` using `json.load()` [components/SettingsModule.py:25-29]().
- **`save(self)`**: Serializes `self.settingsObject` back to disk via `json.dump()` [components/SettingsModule.py:30-33]().

### Diagram: `SettingsModule` Lifecycle and Dirty Semantics

```mermaid
graph TD
    Init["SettingsModule.__init__"] --> LoadFile["SettingsModule.load()"]
    LoadFile --> ParseJSON["json.load() into settingsObject"]
    ParseJSON --> Runtime["Runtime Operation"]
    Runtime --> Modify["SettingsModule.__setitem__"]
    Modify --> SetDirty["self.dirty = True"]
    SetDirty --> Runtime
    Runtime --> Destruct["SettingsModule.__del__"]
    Destruct --> CheckDirty{"self.dirty?"}
    CheckDirty -- Yes --> SaveFile["SettingsModule.save()"]
    CheckDirty -- No --> End["Exit"]
    SaveFile --> DumpJSON["json.dump() to settings.json"]
    DumpJSON --> End
```
*Sources: [components/SettingsModule.py:4-33]()*

---

## Complete `settings.json` Schema

The default `settings.json` defines all application constants, keybindings, window dimensions, and view layout parameters. 

| Setting Key | Default Value | Category | Description |
| :--- | :--- | :--- | :--- |
| `Version` | `"1"` | Metadata | Schema version specifier |
| `Key_Shutdown` | `"KEY_F(1)"` | Keybinding | Global application termination key |
| `functionListScreenWidth` | `40` | Layout | Width allocated to the left-hand function list pane |
| `xrefsScreenHeight` | `15` | Layout | Height allocated to the cross-reference (XREF) sub-pane |
| `BinaryNinjaContextDualFocus` | `false` | View Flag | Enables or disables dual-focus rendering mode |
| `BinaryNinjaContextSwitchView` | `" "` | Keybinding | Key input to switch active view context |
| `BinaryNinjaContextSwitchFocus` | `"\t"` | Keybinding | Key input to switch focus between panes |
| `linearDisassemblyScrollDown` | `"KEY_DOWN"` | Keybinding | Linear view navigation down |
| `linearDisassemblyScrollUp` | `"KEY_UP"` | Keybinding | Linear view navigation up |
| `functionListScrollDown` | `"KEY_DOWN"` | Keybinding | Function list navigation down |
| `functionListScrollUp` | `"KEY_UP"` | Keybinding | Function list navigation up |
| `hexViewLineDown` | `"KEY_DOWN"` | Keybinding | Hex view line movement down |
| `hexViewLineUp` | `"KEY_UP"` | Keybinding | Hex view line movement up |
| `linearDisassemblyPageDown` | `"KEY_NPAGE"` | Keybinding | Linear view paging down |
| `linearDisassemblyPageUp` | `"KEY_PPAGE"` | Keybinding | Linear view paging up |
| `functionListPageDown` | `"KEY_NPAGE"` | Keybinding | Function list paging down |
| `functionListPageUp` | `"KEY_PPAGE"` | Keybinding | Function list paging up |
| `hexViewPageDown` | `"KEY_NPAGE"` | Keybinding | Hex view paging down |
| `hexViewPageUp` | `"KEY_PPAGE"` | Keybinding | Hex view paging up |
| `hexViewRight` | `"KEY_RIGHT"` | Keybinding | Hex view nibble/byte movement right |
| `hexViewLeft` | `"KEY_LEFT"` | Keybinding | Hex view nibble/byte movement left |
| `hexLineLength` | `24` | View Parameter| Number of bytes rendered per line in the Hex View |
| `functionListSelect` | `"\n"` | Keybinding | Selection key for the function list |
| `popupWindowGoto` | `"g"` | Keybinding | Shortcut to trigger the goto address popup |
| `confirm` | `"\n"` | Keybinding | General confirmation key (Enter) |

Sources: [settings.json:1-27]()

---

## Settings Integration and Data Flow

The settings module bridges configuration persistence with runtime component logic. When UI views or core control loops require configuration data (such as scrolling behavior, pane widths, or input bindings), they query the `SettingsModule` instance using dictionary lookup syntax (`settings[key]`).

### Diagram: Configuration Data Flow to Runtime Components

```mermaid
graph LR
    Disk["settings.json"] -->|json.load| SM["SettingsModule.load()"]
    SM --> SO["SettingsModule.settingsObject"]
    SO -->|__getitem__| UI["UI Views & Contexts"]
    UI -->|__setitem__| SM
    SM -->|dirty = True| Check["SettingsModule.__del__"]
    Check -->|save| Disk
```
*Sources: [components/SettingsModule.py:4-33](), [settings.json:1-27]()*

---

## Pane Dimensions and Hex View Parameters

Specific keys within `settings.json` directly govern spatial rendering limits and layout geometry across curses pads:

- **`functionListScreenWidth`**: Dictates the column boundary separating the `LeftSideBar` function list from the primary view area (`LinearView`, `HexView`, or `CFGView`).
- **`xrefsScreenHeight`**: Allocates vertical real estate within the `LeftSideBar` for displaying code cross-references (`get_code_refs`).
- **`hexLineLength`**: Controls byte density per row in `HexView` (defaulting to 24 bytes per line). This parameter directly affects horizontal offset calculations and nibble cursor bounds.
- **`BinaryNinjaContextDualFocus`**: Toggles whether dual panes accept simultaneous focus or require explicit switching via `BinaryNinjaContextSwitchFocus` (`\t`).

Sources: [settings.json:1-27]()

---

# Page: Curses Rendering Utilities

# Curses Rendering Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/utils.py](components/utils.py)

</details>



## Purpose and Scope

Section 4.2 covers the core curses rendering utilities implemented in `components/utils.py`. These helper functions provide foundational text and list drawing routines equipped with multi-line parsing, automatic clipping, boundary checking, and border-aware dimension calculations. These utilities are leveraged across various views, popups, and sidebars within the Nehebn2 TUI architecture to render text safely within terminal screen or pad boundaries.

Sources: `[components/utils.py:1-27]()`

---

## Core Rendering Functions

The `components/utils.py` module defines three primary rendering helpers: `drawMultiLineText`, `drawMultiLineList`, and `drawList`. Each function accepts a curses window or pad reference (`screen`) and writes text strings at specified coordinates `(y, x)`.

```mermaid
graph TD
    A["Natural Language: Multi-Line String Rendering"] --> B["components/utils.py:drawMultiLineText"]
    C["Natural Language: Simple List Rendering"] --> D["components/utils.py:drawMultiLineList"]
    E["Natural Language: Bounded & Clipped List Rendering"] --> F["components/utils.py:drawList"]

    B --> G["Screen/Pad addstr()"]
    D --> G
    F --> G
```
Sources: `[components/utils.py:1-27]()`

### 1. `drawMultiLineText`

`drawMultiLineText` takes a raw string containing newline characters (`\n`), splits it into individual lines, and draws each line sequentially downward starting from row `y` at column `x`.

* **Implementation details**: It uses `string.split('\n')` to break the input and `zip` with `range(y, y + len(...))` to compute the vertical coordinate (`yLine`) for each segment `[components/utils.py:1-4]()`.
* **Signature**: `drawMultiLineText(y, x, string, screen)` `[components/utils.py:2]()`

Sources: `[components/utils.py:1-4]()`

### 2. `drawMultiLineList`

`drawMultiLineList` renders an iterable list of strings (`stringList`), placing each element on a successive line starting at coordinate `(y, x)`.

* **Implementation details**: It iterates through `stringList` using `zip` and calls `screen.addstr(yLine, x, line)` for each element without internal truncation or clipping `[components/utils.py:7-10]()`.
* **Signature**: `drawMultiLineList(y, x, stringList, screen)` `[components/utils.py:8]()`

Sources: `[components/utils.py:7-10]()`

### 3. `drawList`

`drawList` is a robust list rendering utility that supports maximum width and height constraints, string slicing (clipping), and a border-aware offset calculation via the `boarder` parameter.

* **Implementation details**: 
  - Checks the `boarder` flag `[components/utils.py:15]()`. If `True`, it reduces the calculated `maxWidth` and `maxHeight` to prevent drawing over curses window borders `[components/utils.py:16-19]()`. If `False`, it defaults to the full screen/pad dimensions minus the starting offset `[components/utils.py:21-24]()`.
  - Iterates through the lines up to `maxHeight`, slicing each string with `line[:maxWidth]` to enforce horizontal clipping `[components/utils.py:26-27]()`.
* **Signature**: `drawList(y, x, stringList, screen, maxWidth=None, maxHeight=None, boarder=False)` `[components/utils.py:14]()`

Sources: `[components/utils.py:13-27]()`

---

## Clipping and Border Mechanics

The `drawList` function implements specific boundary handling logic to ensure text does not overflow curses pads or windows. 

```mermaid
graph TD
    Sub["components/utils.py:drawList"] --> CheckBorder{"boarder == True?"}
    CheckBorder -- "Yes" --> CalcBorder["maxWidth = screen.getmaxyx()[1] - 1 - x<br/>maxHeight = screen.getmaxyx()[0] - 1"]
    CheckBorder -- "No" --> CalcNormal["maxWidth = screen.getmaxyx()[1] - x<br/>maxHeight = screen.getmaxyx()[0]"]
    CalcBorder --> Loop["Iterate yLine in range(y, maxHeight)"]
    CalcNormal --> Loop
    Loop --> Clip["screen.addstr(yLine, x, line[:maxWidth])"]
```
Sources: `[components/utils.py:13-27]()`

* **Border Flag (`boarder`)**: Note the parameter spelling (`boarder`) used in `drawList` `[components/utils.py:14]()`. When enabled (`boarder=True`), it reserves 1 column and 1 row of padding by subtracting `1` from `screen.getmaxyx()` limits `[components/utils.py:15-19]`.
* **Automatic Dimension Resolution**: If `maxWidth` or `maxHeight` are set to `None`, they are dynamically evaluated against the terminal or pad dimensions retrieved via `screen.getmaxyx()` `[components/utils.py:16-24]()`.
* **Horizontal Clipping**: Long lines are safely sliced using Python's slice syntax `line[:maxWidth]` before being passed to `screen.addstr()` `[components/utils.py:27]()`, preventing curses runtime exceptions (such as `error: addstr() returned ERR`).

Sources: `[components/utils.py:13-27]()`

---

## Pad Refresh Conventions

While `components/utils.py` supplies the drawing primitives, views and UI components combine these functions with curses pad refresh lifecycles:
1. Views draw text contents onto dedicated curses pads using utilities like `drawList` or `drawMultiLineText`.
2. Pads are subsequently refreshed to the standard screen using `pnoutrefresh()` combined with `curses.doupdate()`, ensuring smooth, flicker-free rendering across split panes and sidebars.

Sources: `[components/utils.py:1-27]()`

---

# Page: Assets and Repository Housekeeping

# Assets and Repository Housekeeping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Logos/large.logo](Logos/large.logo)
- [Logos/medium.logo](Logos/medium.logo)
- [Logos/small.logo](Logos/small.logo)
- [demo.gif](demo.gif)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
This section details the static assets, licensing documentation, dependency definitions, and repository housekeeping files that constitute the `nehebn2` codebase environment. It covers the structure of ASCII art banner files, runtime dependency specifications, version control exclusion rules, open-source licensing terms, and how these components are organized to support the terminal user interface (TUI) execution.

Sources: `[.gitignore:1-2](), [requirements.txt:1](), [LICENSE:1-21]()`

---

## Static ASCII Art Logos (`Logos/*.logo`)
The repository includes pre-rendered ASCII art banner files tailored for varying terminal viewport dimensions:
- `Logos/large.logo`: Provides a high-resolution banner designed for wide viewports (`[Logos/large.logo:1-47]()`).
- `Logos/medium.logo`: Provides an intermediate-sized banner optimized for standard terminal widths (`[Logos/medium.logo:1-39]()`).
- `Logos/small.logo`: Offers a compact representation for constrained terminal displays (`[Logos/small.logo:1-18]()`).

These files act as fallback or supplementary static artwork alongside dynamic text generation provided by the `pyfiglet` dependency during application startup.

Sources: `[Logos/large.logo:1-47](), [Logos/medium.logo:1-39](), [Logos/small.logo:1-18](), [requirements.txt:1-1]()`

### Diagram: Asset-to-UI Resolution Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LargeLogoFile"]
        B["MediumLogoFile"]
        C["SmallLogoFile"]
        D["PythonFigletDependency"]
    end
    subgraph "CodeEntitySpace"
        E["Logos/large.logo"]
        F["Logos/medium.logo"]
        G["Logos/small.logo5"]
        H["requirements.txt"]
        I["MainMenuContext"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
    E --> I
    F --> I
    G --> I
```
Sources: `[Logos/large.logo:1-47](), [Logos/medium.logo:1-39](), [Logos/small.logo:1-18](), [requirements.txt:1]()`

---

## Licensing and Demonstration Assets (`LICENSE`, `demo.gif`)
- **`LICENSE`**: The project is distributed under the MIT License, granting free usage, modification, and distribution rights under the condition that the copyright and permission notice are preserved (`[LICENSE:1-22]`). The copyright is held by Kyle Martin (`[LICENSE:3-3]()`).
- **`demo.gif`**: An animated binary recording illustrating the TUI layout, views, and navigation workflows in operation (`[demo.gif:1-10]()`).

Sources: `[LICENSE:1-21](), [demo.gif:1-10]()`

---

## Repository Housekeeping and Dependencies (`.gitignore`, `requirements.txt`)
- **`.gitignore`**: Excludes temporary Python build artifacts and cache directories from version control, specifically targeting `__pycache__/` and `*.pyc` files (`[.gitignore:1-2]()`).
- **`requirements.txt`**: Declares external Python dependencies required at runtime, specifically specifying `pyfiglet` for dynamic font rendering in the user interface (`[requirements.txt:1-1]()`).

Sources: `[.gitignore:1-2](), [requirements.txt:1]()`

### Diagram: Housekeeping and Distribution Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J["PythonInterpreterCache"]
        K["OpenSourceLicense"]
        L["ExternalPackageSpec"]
    end
    subgraph "CodeEntitySpace"
        M[".gitignore"]
        N["LICENSE"]
        O["requirements.txt"]
    end
    J --> M
    K --> N
    L --> O
```
Sources: `[.gitignore:1-2](), [LICENSE:1-21](), [requirements.txt:1]()`

---

## Runtime Asset Loading and Integration
At runtime, assets are resolved relative to the execution root. While dynamic banners utilize `pyfiglet` as defined in `requirements.txt` (`[requirements.txt:1-1]()`), static logo assets located within the `Logos/` directory provide alternative visual branding (`[Logos/large.logo:1-47]()`, `[Logos/medium.logo:1-39]()`, `[Logos/small.logo:1-18]()`). Housekeeping files ensure that local execution environments remain free of compiled bytecode interference (`[.gitignore:1-2]()`).

Sources: `[.gitignore:1-2](), [requirements.txt:1-1](), [Logos/large.logo:1-47](), [Logos/medium.logo:1-39](), [Logos/small.logo:1-18]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/BinaryNinjaContext.py](components/BinaryNinjaContext.py)
- [components/ProgramState.py](components/ProgramState.py)
- [components/views/HexView.py](components/views/HexView.py)
- [components/views/LeftSideBar.py](components/views/LeftSideBar.py)
- [settings.json](settings.json)

</details>



## Purpose and Scope
This page defines core project terms, classes, data structures, and state variables used throughout the `nehebn2` codebase. It serves as a technical reference linking high-level conceptual terms to their exact implementations in Python modules.

---

## Term Definitions and Code Mapping

| Term / Concept | Description | Code Entity / File Pointer |
| :--- | :--- | :--- |
| **N2** | Abbreviation for Nehebn2 (NEarlyHEadlessBinaryNinja2), a curses-based TUI front-end for Binary Ninja's headless API. | `nehebn2.py` |
| **bv / BinaryView** | The underlying Binary Ninja `BinaryView` object representing the loaded binary file, used for reading, writing, and analysis. | `components/BinaryNinjaContext.py:35` |
| **bnc** | Shorthand variable name referring to an instance of `BinaryNinjaContext`, which manages views, popups, and the active binary session. | `components/BinaryNinjaContext.py:20` |
| **ProgramState** | Global state machine class that handles curses initialization, global settings, shutdown hooks, and active context delegation. | `components/ProgramState.py:7` |
| **Context** | Abstract UI state interface (e.g., `MainMenuContext`, `BinaryNinjaContext`) that processes input events and renders screens. | `components/ProgramState.py:20-22` |
| **Pad** | A curses window object created via `curses.newpad()` that can be larger than the physical screen, used for rendering scrollable views and popups. | `components/BinaryNinjaContext.py:38-41` |
| **Focus** | Enumerated target within a composite view (such as `LeftSideBar.Focus.FUNC` or `LeftSideBar.Focus.XREF`) determining where keyboard events are routed. | `components/views/LeftSideBar.py:7-10` |
| **Dual Focus** | Configuration option (`BinaryNinjaContextDualFocus`) allowing multiple sidebar panes to share active focus characteristics simultaneously. | `settings.json:6` |
| **posOffset / cursorOffset** | Offset variables tracking rendering position and line selections within disassembly and hex views. | `components/BinaryNinjaContext.py:146-149` |
| **hexCursor nibble** | Floating-point cursor representation in `HexView` where whole numbers represent bytes and `.5` fractional increments target individual nibbles (4 bits) for patching. | `components/views/HexView.py:61-75` |
| **DisassemblySettings** | Binary Ninja configuration object passed to linear disassembly generation to control display options. | `components/BinaryNinjaContext.py:44` |
| **XREFs** | Cross-references retrieved via Binary Ninja's `bv.get_code_refs()` API, displayed in the sidebar xrefs panel. | `components/views/LeftSideBar.py:54` |
| **AnalysisState** | State indicating background analysis progress of the loaded binary view within Binary Ninja. | Binary Ninja Headless API |

Sources: `components/BinaryNinjaContext.py`, `components/ProgramState.py`, `components/views/HexView.py`, `components/views/LeftSideBar.py`, `settings.json`

---

## Architecture to Code Mapping Diagram

The following diagram bridges the natural language concepts of Nehebn2's state management to their respective code definitions.

```mermaid
graph TD
    PS["ProgramState\ncomponents/ProgramState.py:7"] --> MMC["MainMenuContext\ncomponents/MainMenuContext.py"]
    PS --> BNC["BinaryNinjaContext\ncomponents/BinaryNinjaContext.py:20"]
    
    BNC --> LV["LinearView\ncomponents/views/LinearView.py"]
    BNC --> HV["HexView\ncomponents/views/HexView.py:6"]
    BNC --> CFG["CFGView\ncomponents/views/CFGView.py"]
    BNC --> LSB["LeftSideBar\ncomponents/views/LeftSideBar.py:6"]

    LSB --> F_FUNC["Focus.FUNC\ncomponents/views/LeftSideBar.py:8"]
    LSB --> F_XREF["Focus.XREF\ncomponents/views/LeftSideBar.py:9"]
    
    BNC --> P_GOTO["Popup.GOTO\ncomponents/BinaryNinjaContext.py:30"]
    BNC --> DS["DisassemblySettings\ncomponents/BinaryNinjaContext.py:44"]
```

Sources: `components/ProgramState.py`, `components/BinaryNinjaContext.py`, `components/views/LeftSideBar.py`, `components/views/HexView.py`

---

## Input Processing and State Flow

This sequence illustrates how global keybindings and context-specific inputs flow through `ProgramState` and down to active contexts and views.

```mermaid
sequenceDiagram
    participant User as User Input (curses)
    participant PS as ProgramState<br/>components/ProgramState.py
    participant CXT as Context<br/>(MainMenu / BinaryNinjaContext)
    participant View as ActiveView<br/>(HexView / LinearView)

    User->>PS: parseInput(key)
    alt key == Key_Shutdown
        PS->>PS: shutdown()
    else Context Input
        PS->>CXT: parseInput(key)
        alt Popup Active (e.g. GOTO)
            CXT->>CXT: parseInput_popup_goto(key)
        else View Active
            CXT->>View: parseInput(key)
            View->>View: Update pos / hexCursor / offsets
        end
    end
```

Sources: `components/ProgramState.py`, `components/BinaryNinjaContext.py`, `components/views/HexView.py`
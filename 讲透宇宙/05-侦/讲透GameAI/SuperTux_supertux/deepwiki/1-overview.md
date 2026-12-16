<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- INSTALL.md
- NEWS.md
- README.md
- flake.lock
- flake.nix
- guix.scm
- makedist.sh
- mk/cmake/SuperTux/WarningFlags.cmake
- org.supertuxproject.SuperTux.metainfo.xml
- src/supertux/command_line_arguments.cpp
- src/supertux/command_line_arguments.hpp
- src/supertux/gameconfig.cpp
- src/supertux/gameconfig.hpp
- src/supertux/main.cpp
- src/supertux/main.hpp
- src/supertux/menu/language_menu.cpp
- src/supertux/menu/options_menu.cpp
- src/supertux/menu/options_menu.hpp
- src/supertux/menu/profile_menu.cpp
- src/supertux/menu/profile_menu.hpp
- src/supertux/screen_manager.cpp
- src/supertux/screen_manager.hpp

</details>



This document provides a high-level overview of the SuperTux architecture, core components, and fundamental design principles. SuperTux is a free and open-source 2D platformer game inspired by the Super Mario Bros. series, starring Tux the Linux mascot. It is written in C++ and utilizes SDL3 for multimedia, PhysFS for virtual filesystem abstraction, and integrates the Squirrel scripting VM. The project supports extensive customization and extensibility via add-ons and scripting.

For detailed guides on building, running, and navigating the repository structure, please see the child pages: [Getting Started](#1.1) and [Repository Layout](#1.2).

---

## Game Structure & Core Components

SuperTux organizes its functionality into well-defined subsystems that collaborate to provide a seamless gameplay experience. These include rendering, audio, input, game logic, world management, scripting, user interface, and add-ons.

Below is a conceptual overview mapping SuperTux's natural language subsystems to key code entities and classes [src/supertux/main.cpp:17-148](), [src/supertux/screen_manager.cpp:1-209]():

```mermaid
graph TD
  EngineCore["Engine Core"]
  GameMgr["Game Management"]
  GameWorld["Game World"]
  UI["User Interface"]
  Extensions["Extensions"]

  EngineCore -->|Rendering| VideoSystem["VideoSystem (src/supertux/main.cpp:134-138)"]
  EngineCore -->|Audio| SoundManager["SoundManager (src/audio/sound_manager.hpp)"]
  EngineCore -->|Input| InputManager["InputManager (src/control/input_manager.hpp)"]
  EngineCore -->|Resources| Resources["Resources (src/supertux/resources.hpp)"]
  EngineCore -->|Scripting| SquirrelVM["SquirrelVirtualMachine (src/squirrel/squirrel_virtual_machine.hpp)"]
  EngineCore -->|Filesystem & Config| PhysfsSubsystem["PhysfsSubsystem (src/supertux/main.hpp:51-78)"]
  EngineCore -->|Config| ConfigSubsystem["ConfigSubsystem (src/supertux/main.hpp:41-49)"]

  GameMgr --> ScreenManager["ScreenManager (src/supertux/screen_manager.hpp)"]
  GameMgr --> MenuManager["MenuManager (src/gui/menu_manager.hpp)"]
  GameMgr --> GameSession["GameSession (src/supertux/game_session.hpp)"]
  GameMgr --> GameConfig["Config (src/supertux/gameconfig.hpp)"]

  GameWorld --> Level["Level (src/supertux/level.hpp)"]
  GameWorld --> Sector["Sector (src/supertux/sector.hpp)"]
  GameWorld --> GameObjects["GameObjects (src/object/...)"]
  GameWorld --> WorldMap["WorldMap (src/worldmap/worldmap.hpp)"]
  GameWorld --> TileMap["TileManager & TileMap (src/supertux/tile_manager.hpp)"]

  UI --> Menus["Menus (src/supertux/menu/)"]
  UI --> Editor["Editor (src/editor/editor.hpp)"]
  UI --> Console["Console (src/supertux/console.hpp)"]

  Extensions --> AddonManager["AddonManager (src/addon/addon_manager.hpp)"]
  Extensions --> Downloader["Downloader (src/addon/downloader.hpp)"]

  ScreenManager -->|Manages Screens| Screen["Screen (src/supertux/screen.hpp)"]
  Screen <|-- TitleScreen["TitleScreen (src/supertux/title_screen.hpp)"]
  Screen <|-- GameSession
  Screen <|-- Editor
  Screen <|-- WorldMap
```

### Notes on Key Components

- **Main Program Entry (`Main` class)**: Initializes subsystems including PhysFS (filesystem abstraction), configuration loading, SDL subsystems (video, input), audio, scripting VM, resources, and addon manager. It also handles command line arguments and launches the appropriate initial screen or game level [src/supertux/main.cpp:87-148]().
  
- **ScreenManager**: Governs all active screens (menus, gameplay, editor, etc.) in a stack fashion. It processes the main event loop, dispatches input, updates game logic, and invokes rendering for the top screen on the stack. Screens can be pushed/popped dynamically to allow transitions and nested menus [src/supertux/screen_manager.hpp:40-111](), [src/supertux/screen_manager.cpp:1-209]().

- **GameConfig**: Central repository for runtime settings like video resolution, fullscreen toggling, sound/music volumes, keyboard and joystick configuration, locale/language settings, and developer options. These settings are saved/loaded from a configuration file and exposed via options menus [src/supertux/gameconfig.hpp:28-199](), [src/supertux/gameconfig.cpp:39-203]().

- **GameSession & World Structure**: The game world is modeled hierarchically: a `GameSession` manages the current state of gameplay, controlling one `Level` at a time, which is subdivided into `Sector`s. Each sector contains game objects (e.g. Tux, enemies, items), tilemaps, and other gameplay entities. A `WorldMap` allows navigation between levels within a world [src/supertux/main.cpp:61-143](), [src/supertux/screen_manager.cpp:293-318]().

- **Add-on System**: Extends the game with downloadable content such as new levels, language packs, or gameplay modifications. The `AddonManager` handles installation, enabling/disabling, and integration with the downloader subsystem [src/addon/addon_manager.hpp], [src/addon/downloader.hpp].

- **Menu System and Localization**: Menus are represented by a hierarchy of `Menu` and `MenuItem` classes, managed by `MenuManager` and created via `MenuStorage`. Localization is supported through `tinygettext` with `.po` files, and language packs are handled as add-ons. The game auto-detects locale or uses explicit settings [src/supertux/menu/language_menu.cpp:15-122](), [src/supertux/main.cpp:153-176]().

---

## Game Initialization Sequence

Upon startup, SuperTux performs the following sequence:

```mermaid
flowchart TD
  start([Start - main.cpp:94-148]) --> parseCLI[Parse Command Line Arguments\n(src/supertux/command_line_arguments.cpp:29-201)]
  parseCLI --> physfsInit[Initialize PhysFS Filesystem\n(main.cpp:178-228)]
  physfsInit --> loadConfig[Load Game Configuration\n(ConfigSubsystem: main.cpp:97-114)]
  loadConfig --> sdlInit[Initialize SDL & Video System\n(main.cpp:128-149, init_video())]
  sdlInit --> audioInit[Initialize SoundManager\n(audio/sound_manager.cpp)]
  audioInit --> loadResources[Load Resources\n(resources.cpp)]
  loadResources --> squirrelInit[Initialize Squirrel Virtual Machine\n(main.cpp lines covering squirrel VM init)]
  
  squirrelInit --> screenMgrCreate[Create ScreenManager\n(screen_manager.cpp:134-150)]
  screenMgrCreate --> selectInitialScreen{Check Command Line Args\nselect initial screen}
  selectInitialScreen -->|No specific screen| titleScreen[Show Title Screen\n(title_screen.cpp)]
  selectInitialScreen -->|Level specified| startLevel[Start Level directly\n(game_session.cpp)]
  selectInitialScreen -->|Editor mode| startEditor[Start Level Editor\n(editor/editor.cpp)]
  selectInitialScreen -->|Worldmap mode| showWorldmap[Show World Map\n(worldmap/worldmap.cpp)]

  %% Main Loop
  titleScreen --> MainLoop[Main Loop]
  startLevel --> MainLoop
  startEditor --> MainLoop
  showWorldmap --> MainLoop

  subgraph MainLoop ["Main Loop (screen_manager.cpp:50-140)"]
    inputHandling[Process Input Events]
    updateGame[Update Game Logic]
    renderFrame[Render Frame]
    inputHandling --> updateGame --> renderFrame --> inputHandling
  end

  MainLoop --> quitCheck{Check for Quit}
  quitCheck -->|No| MainLoop
  quitCheck -->|Yes| cleanup[Cleanup Resources and Exit]
  cleanup --> end([End])
```

This structured startup ensures modular initialization and clean transitions between game states.

---

## Fundamental Design Principles

- **Modularity and Decoupling**: Subsystems like rendering (`VideoSystem`), input (`InputManager`), audio (`SoundManager`), scripting (Squirrel VM), and game state (`GameSession`) operate independently and communicate through well-defined interfaces.

- **Screen Stack Approach**: The `ScreenManager` maintains a stack of screens enabling flexible control flow. For example, pause menus or dialogs are pushed atop the current game screen and popped upon dismissal.

- **Configurability and Extensibility**: Extensive configuration allows user adjustment of game settings via files or menus, while scripting and add-ons enable game extending without modifying core code.

- **Cross-Platform Support & Virtual Filesystem**: Using SDL3 and PhysFS abstracts platform differences in multimedia and file system access. The latter enables virtual mounting of data directories and user profiles.

- **Internationalization**: Built-in locale detection combined with editable `.po` files and downloadable language packs enable multi-language support.

---

## Links to Child Pages

For in-depth technical information and step-by-step instructions:

- **[Getting Started](#1.1)**: How to obtain, build, install, run SuperTux; details on command line arguments and data/user directory locations.

- **[Repository Layout](#1.2)**: Overview of the directory tree including source (`src/`), assets (`data/`), build scripts (`mk/`), external dependencies, tools, and tests.

---

## Summary

SuperTux is architected around a core engine providing multimedia, input, scripting, and resource management, orchestrated by game and screen managers. The gameplay world is layered from worlds to levels, sectors, and in-world objects. A flexible screen stack handles UI and gameplay states. Configurations, scripting, and add-ons provide user customization and extendibility. This robust, modular design ensures SuperTux remains adaptable, maintainable, and enjoyable across platforms.

---

Sources:  
[src/supertux/main.cpp:17-148, 178-228, 657-766](),  
[src/supertux/screen_manager.hpp:40-111](), [src/supertux/screen_manager.cpp:1-209](),  
[src/supertux/gameconfig.hpp:28-199](), [src/supertux/gameconfig.cpp:39-203](),  
[src/supertux/command_line_arguments.cpp:29-201](),  
[src/supertux/menu/language_menu.cpp:18-122](),  
[README.md:11-18](), [INSTALL.md:1-159]()

---


# Page: Overview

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

# Page: Getting Started

# Getting Started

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



This page serves as a comprehensive technical guide for obtaining, building, installing, and running SuperTux. It details the relevant command line arguments, data and user directory handling, and the underlying subsystems responsible for the game initialization and execution. Emphasis is placed on internal implementation, involved key classes and functions, and the data flow through the system. This page is a leaf page with no children.

---

## 1. Obtaining SuperTux

You can obtain SuperTux from the official GitHub repository at https://github.com/SuperTux/supertux. The source code comprises multiple submodules, which you must initialize and update after cloning:

```bash
git clone --recurse-submodules https://github.com/SuperTux/supertux.git
```

or if you've already cloned:

```bash
git submodule update --init --recursive
```

Precompiled binaries/releases for major platforms are also available on the [SuperTux download page](https://www.supertux.org/download.html) or from the GitHub releases section. Automated nightly builds provide the latest development versions.

---

## 2. Building SuperTux From Source

SuperTux uses CMake as its build system, supporting platforms including Linux, Windows, macOS, Android, and WebAssembly. The general steps to build on UNIX-like systems are:

1. Navigate to the SuperTux source directory that contains `src/`, `data/`, et cetera.

2. Create and enter a build directory:

```bash
mkdir build
cd build
```

3. Generate build files with CMake (examples):

```bash
cmake .. -DCMAKE_BUILD_TYPE=Release
```

- Use `-DENABLE_OPENGL=ON` for OpenGL support.

- Use `-DBUILD_DOCUMENTATION=ON` to generate docs, needs Doxygen.

- On Windows, integrate vcpkg for dependency management.

4. Build the project:

```bash
cmake --build .
```

5. (Optional) Install the built binary system-wide:

```bash
sudo cmake --install .
```

Build dependencies and platform-specific instructions are documented in the `INSTALL.md` file. For example, on Ubuntu Linux, the following command installs most build dependencies:

```bash
sudo apt-get install cmake build-essential libsdl3-dev libsdl3-image-dev libsdl3-ttf-dev libopenal-dev libphysfs-dev libvorbis-dev libogg-dev libfreetype6-dev libcurl4-openssl-dev libglew-dev libharfbuzz-dev libfribidi-dev libglm-dev zlib1g-dev libfmt-dev
```

---

## 3. Running SuperTux: Entry Point and Initialization

The main entry point resides in `src/supertux/main.cpp` with the `Main` class encapsulating the application lifecycle. Here are key points about startup and initialization:

- **Main Class**: The `Main` class manages subsystems including PhysFS (filesystem), SDL, sound, video, scripting VM, resource managers, game manager, screen manager and more. It encapsulates main setup and run logic ([src/supertux/main.cpp:87-131]()).

- **PhysFS Subsystem**: Responsible for virtual file system initialization using PhysFS, mounting data directories and user directories. This subsystem supports platform-specific handling (e.g. Android assets) and respects command line overrides or environment variables for datadir and userdir ([src/supertux/main.cpp:51-228]()).

- **Config Subsystem**: Loads and saves persistent configuration (`Config` object) including video, audio, controls, gameplay, and UI settings. Defaults are loaded if no config file is present ([src/supertux/main.cpp:97-114](), [src/supertux/gameconfig.cpp:39-203]()).

- **SDL Subsystem**: Initializes SDL3 and related subsystems like image and font support.

- **Localization**: Uses `tinygettext` for translations, initializing the dictionary manager and loading locale files from the PhysFS virtual filesystem. Language detection and overriding by config is handled here ([src/supertux/main.cpp:153-176]()).

- **Main Game Loop**: The `ScreenManager` handles game screens (menus, title, gameplay) and the main run loop (`ScreenManager::run`) handles input, logic updates, rendering, and screen transitions ([src/supertux/screen_manager.cpp:134-209]()).

---

## 4. Command Line Arguments

SuperTux supports a variety of command line options allowing configuration overriding, special modes, and diagnostic commands. These are parsed by the `CommandLineArguments` class (`src/supertux/command_line_arguments.cpp`) and influence game startup behavior.

### Common Command Line Arguments

| Argument               | Description                                                         |
|------------------------|---------------------------------------------------------------------|
| `-h`, `--help`         | Show help message and quit                                          |
| `-v`, `--version`      | Show SuperTux version and quit                                     |
| `--verbose`            | Enable informational log messages                                  |
| `--debug`              | Enable debugging (verbose) log messages                            |
| `--datadir DIR`        | Set the directory for the game's data files                       |
| `--userdir DIR`        | Set the directory for user data (savegames, etc.)                 |
| `-f`, `--fullscreen`   | Run in fullscreen mode                                             |
| `-w`, `--window`       | Run in windowed mode                                               |
| `-g WIDTHxHEIGHT`      | Set window or fullscreen resolution                               |
| `-a WIDTH:HEIGHT`      | Set aspect ratio                                                  |
| `--disable-sound`      | Disable sound effects                                             |
| `--disable-music`      | Disable music                                                    |
| `--show-fps`           | Display framerate in levels                                     |
| `--no-show-fps`        | Disable framerate display                                      |
| `--developer`          | Enable developer features                                     |
| `--debug-scripts`      | Enable script debugger                                           |
| `--spawn-pos X,Y`      | Position to spawn Tux in the level (coords)                     |
| `--sector SECTOR`      | Spawn Tux in specified sector                                   |
| `--spawnpoint NAME`    | Spawn Tux at named spawn point                                  |
| `--print-datadir`      | Print the primary data directory and exit (used by editor)      |
| `--acknowledgements`   | Print licenses of libraries and exit                            |

For the full list and details, see [src/supertux/command_line_arguments.cpp:89-201]().

---

## 5. Data and User Directories

SuperTux relies on two primary directories for runtime data:

### Data Directory (datadir)

- Contains game assets: levels, sprites, sounds, fonts, and scripts.

- PhysFS virtual filesystem mounts this directory first, allowing game to load data files transparently.

- By default, the datadir corresponds to the directory adjacent to the executable or a platform-specific install location.

- Can be overridden by the `--datadir` command line option or the `SUPERTUX2_DATA_DIR` environment variable.

### User Directory (userdir)

- Stores per-user data such as savegames, user configurations, profiles, and screenshots.

- Typically located in the user's home directory or OS-specific app data folders.

- Can be overridden by the `--userdir` command line option or the `SUPERTUX2_USER_DIR` environment variable.

The `PhysfsSubsystem` discovers and mounts these directories early during initialization, allowing PhysFS to transparently handle file access for both data and user files ([src/supertux/main.cpp:178-228]()).

---

## 6. System Initialization and High-Level Flow

The following Mermaid diagram outlines the main flow from program start through initialization subsystems, configuration loading, resource mounting, to launching the main game screens:

```mermaid
flowchart TD
  A["main()"] --> B["Main::run(argc, argv)"]
  B --> C["CommandLineArguments::parse_args()"]
  C --> D["PhysfsSubsystem::PhysfsSubsystem(argv[0], forced_datadir, forced_userdir)"]
  D --> E["find_mount_datadir() & find_mount_userdir()"]
  E --> F["ConfigSubsystem::ConfigSubsystem()"]
  F --> G["Config::load()"]
  G --> H["init_tinygettext() for localization"]
  H --> I["SDLSubsystem::SDLSubsystem()"]
  I --> J["Init video system, audio, input, scripting"]
  J --> K["Load resources and addons"]
  K --> L["Create ScreenManager"]
  L --> M["ScreenManager::run()"]
  M --> N["Game loop: process input, update, draw screens"]
```

**Explanation:**

- `main()` is replaced by `Main::run()` due to SDL defining `main`.

- Command line args are parsed into a structured options object.

- PhysFS initializes virtual FS, mounting data and user directories.

- Game configuration is loaded or created.

- Localization subsystem is initialized.

- SDL and related multimedia subsystems start up.

- Resources and add-ons are loaded.

- `ScreenManager` takes over main loop to handle screens and gameplay.

Sources: [src/supertux/main.cpp:87-228](), [src/supertux/command_line_arguments.cpp:29-201](), [src/supertux/gameconfig.cpp:39-203](), [src/supertux/screen_manager.cpp:134-209]()


---

## 7. Key Classes and Their Roles

| Class Name            | Role / Responsibility                                                                           | Location                                       |
|-----------------------|-----------------------------------------------------------------------------------------------|------------------------------------------------|
| `Main`                | Orchestrates overall initialization, runs the main loop, manages subsystems                    | `src/supertux/main.cpp` [87-131]()             |
| `CommandLineArguments`| Parses and stores command line options                                                         | `src/supertux/command_line_arguments.cpp`      |
| `PhysfsSubsystem`     | Initializes PhysFS, mounts game data and user directories                                       | `src/supertux/main.cpp` [51-228]()              |
| `ConfigSubsystem`     | Manages game configuration load and save                                                      | `src/supertux/main.cpp` [97-114](), `gameconfig.cpp` |
| `ScreenManager`       | Manages game screens, input, GUI, updates and renders main loop                                | `src/supertux/screen_manager.cpp` [134-209]()  |
| `VideoSystem`         | Abstracts rendering backend                                                                   | Narrowed in `src/supertux/main.hpp` (member of `Main`) |
| `InputManager`        | Handles input devices and event processing                                                    | Narrowed in `src/supertux/main.hpp`             |
| `AddonManager`        | Manages add-ons' lifecycle and loading                                                        | `src/supertux/main.cpp` includes                 |
| `Config`              | Holds all runtime configurations loaded from disk or defaults                                 | `src/supertux/gameconfig.hpp/cpp`               |

---

## 8. Running SuperTux with Command Line Arguments

When starting SuperTux, you may specify command line options to customize the runtime:

```bash
./supertux2 --fullscreen -g 1920x1080 --disable-music --show-fps
```

This would run SuperTux in fullscreen with 1920x1080 resolution, music disabled, and framerate display enabled.

If you want to enumerate the data directory search paths used by PhysFS (helpful for debugging or editors):

```bash
./supertux2 --print-datadir
```

This will print each directory in the PhysFS search chain and then exit.

Help and version are displayed as usual:

```bash
./supertux2 --help
./supertux2 --version
```

---

## 9. Data Flow for Config and Directory Initialization

The following mermaid diagram connects user input, environment variables, filesystem mounting, and config loading into a detailed picture of the initialization data flow:

```mermaid
flowchart TD
  DirArgs["--datadir / --userdir args"]
  EnvVars["SUPERTUX2_DATA_DIR / SUPERTUX2_USER_DIR env vars"]
  Physfs["PhysfsSubsystem"]
  MountData["find_mount_datadir()"]
  MountUser["find_mount_userdir()"]
  ConfigLoad["Config::load()"]
  Locale["Locale determination & TinyGettext loading"]
  SDLInit["SDLSubsystem init"]
  MainInit["Main Initialization"]
  
  DirArgs --> Physfs
  EnvVars --> Physfs
  Physfs --> MountData
  Physfs --> MountUser
  MountData --> ConfigLoad
  MountUser --> ConfigLoad
  ConfigLoad --> Locale
  Locale --> SDLInit
  SDLInit --> MainInit
```

Explanation: Command line args or environment variables override default data/user directories passed into PhysfsSubsystem. It mounts required directories. Then config is loaded from mounted virtual FS. Next locale is determined and translations loaded before SDL and other subsystems initialize.

Sources: [src/supertux/main.cpp:178-228](), [src/supertux/gameconfig.cpp:39-203](), [src/supertux/command_line_arguments.cpp:29-201]()

---

## 10. Summary Table of Important Directories and Files

| Directory/File           | Purpose                                                  | Notes                                                                |
|-------------------------|----------------------------------------------------------|----------------------------------------------------------------------|
| `data/`                 | Game data assets: sprites, tiles, music, sounds, scripts| Should be present in datadir, read-only virtual filesystem           |
| `data/locale/`          | Translation files                                        | Used by tinygettext                                                   |
| `userdir/` (platform-dependent) | Savegames, configuration files, profiles                   | Writeable directory for user data                                    |
| `config`                | User configuration file (S-expression format)           | Loaded by `Config::load()`, saved on exit                            |
| `ACKNOWLEDGEMENTS.txt`  | License information for third party libraries           | Printed with `--acknowledgements`                                    |
| Executable (`supertux2`) | Game binary                                              | Launches main entry in `main.cpp`                                   |

---

## 11. Important Notes for Developers

- The `Main::run()` function is the entry point emulation replacing `main()` (due to SDL macros). It handles initializing all subsystems and then starting the screen manager's main loop.

- PhysFS usage abstracts away platform file I/O differences, enabling a single unified interface to asset files.

- Configuration (`Config`) is stored in an S-expression based file and loaded early for customization of video, audio, controls, etc.

- Screens in `ScreenManager` are stacked and managed via `push_screen` and `pop_screen` interfaces supporting smooth transitions.

- Command line options are parsed early and can override many config and runtime parameters such as resolution, fullscreen mode, sound, etc.

---

## 12. Key Implementation Snippets

### Main Application Class Initialization Evidence

```cpp
Main::Main() :
  m_physfs_subsystem(),
  m_config_subsystem(),
  m_sdl_subsystem(),
  m_console_buffer(),
  m_input_manager(),
  m_video_system(),
  m_ttf_surface_manager(),
  m_sound_manager(),
  m_squirrel_virtual_machine(),
  m_tile_manager(),
  m_sprite_manager(),
  m_profile_manager(),
  m_resources(),
  m_addon_manager(),
  m_console(),
  m_game_manager(),
  m_screen_manager(),
  m_savegame(),
  m_downloader(), // Used for getting the version of the latest SuperTux release.
  m_version_info()
{}
```

Initialization order ensures filesystem, config, SDL and multimedia libraries load before entering main game loop ([src/supertux/main.cpp:127-149]()).

### Command Line Parsing Snippet

```cpp
void CommandLineArguments::parse_args(int argc, char** argv)
{
  for (int i = 1; i < argc; ++i)
  {
    std::string arg = argv[i];
    // ... other flags ...
    if (arg == "--datadir") {
      datadir = argv[++i];
    }
    else if (arg == "--userdir") {
      userdir = argv[++i];
    }
    else if (arg == "-f" || arg == "--fullscreen") {
      use_fullscreen = true;
    }
    // ... additional options ...
  }
}
```

Parsing recognizes options and sets structural members for use during startup ([src/supertux/command_line_arguments.cpp:151-201]()).

---

# Summary

This guide introduced how to acquire and build SuperTux from source, covering prerequisites such as CMake and dependencies. It described the major runtime subsystems initialized at startup such as PhysFS virtual filesystem overlays, configuration loading, localization, and SDL multimedia systems. We explained how the `Main` class orchestrates these subsystems and hands off control to the `ScreenManager` which runs the game loop managing screens and user input. Command line arguments allow runtime customization of settings including video modes, data and user directories, and debug options. Finally, the data flow and directory structure were detailed for clarity on file system and resource access in the runtime.

---

# Sources

- `src/supertux/main.cpp:1-228`  
- `src/supertux/command_line_arguments.cpp:1-201`  
- `src/supertux/gameconfig.cpp:1-203`  
- `src/supertux/screen_manager.cpp:1-209`  
- `INSTALL.md`  
- `README.md`

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/flatpak.yml
- .gitignore
- .gitmodules
- CONTRIBUTING.md
- INSTALL.md
- NEWS.md
- README.md
- data/images/engine/fonts/shadow.png
- data/images/engine/fonts/white.png
- flake.lock
- flake.nix
- guix.scm
- makedist.sh
- mk/cmake/SuperTux/Emscripten.cmake
- mk/cmake/SuperTux/WarningFlags.cmake
- mk/emscripten/AL/al.h
- mk/emscripten/AL/alc.h
- mk/flatpak/gen_flatpaks.sh
- mk/flatpak/org.supertux.template.yml.in
- org.supertuxproject.SuperTux.metainfo.xml
- src/squirrel/supertux_api.cpp
- src/util/reader.cpp
- src/util/reader.hpp
- tools/build-addon-index.py
- tools/font-add-border.py
- tools/levelconverter-0.0.6_0.0.7.py
- tools/levelconverter-0.1.3_0.2.0.pl
- tools/levelconverter-0.1.3_0.2.0.scm
- tools/sexpr.py
- tools/upload_supertux_wiki.sh

</details>



This page describes the overall directory and file layout of the SuperTux source repository. Understanding the repository structure is essential for developers to navigate the codebase, identify key subsystems, locate assets, and understand the flow between core modules and auxiliary tools.

---

## Top-Level Directories and Their Roles

The SuperTux repository is organized into several key directories, each serving a distinct purpose:

- **`src/`**: Contains the core C++ source code of the game, subdivided into subsystems.
- **`data/`**: Stores game assets and level data such as graphics, music, and level definitions.
- **`mk/`**: Contains build system files and configurations, mainly CMake scripts and platform-specific build setups.
- **`external/`**: Includes git submodules providing external dependencies and libraries used by SuperTux.
- **`tools/`**: Auxiliary tools, such as level converters, asset processors, and scripts related to project maintenance.
- **`tests/`**: Contains unit tests and test infrastructure to verify the integrity of the codebase.

Let’s explore each in detail.

---

## `src/` — Core Source Code

The `src/` directory is the heart of the SuperTux codebase, containing the C++ implementation of the game. It is well-modularized into various subsystems that encapsulate functionality related to game mechanics, rendering, scripting, audio, utilities, and more.

### Subsystems Overview

Key subsystems inside `src/` include but are not limited to:

- `src/squirrel/`: Implementation of the Squirrel scripting integration, including the API and VM bindings.
- `src/util/`: Utility code such as configuration readers (`reader.cpp`, `reader.hpp`), logging, and helpers.
- `src/audio/`: Audio playback and sound management.
- `src/object/`: Definitions for game objects like players, enemies, and interactive items.
- `src/screen_manager.cpp`: Managing different UI screens (title, menus, gameplay).
- `src/worldmap/`: World map structure and logic.
- `src/math/`: Core math utilities, geometry, and anchors.

The source code flows from input event handling and game loop in main components, through subsystems managing game session state, levels, and rendering. Squirrel scripting API (`src/squirrel/supertux_api.cpp`) connects game logic with extended scripted behaviors, enabling flexible game scenarios.

Below is a high-level diagram associating major game areas with corresponding source folders and classes:

```mermaid
graph TD
  Src["src/ Core Code"]
  Squirrel["src/squirrel/ Squirrel Scripting API & VM"]
  Util["src/util/ Utilities (reader, logging, helpers)"]
  Audio["src/audio/ Sound & Music"]
  Object["src/object/ Game Objects (Player, Enemies)"]
  Screen["src/ screen_manager.cpp, UI"]
  Worldmap["src/worldmap/ World Map logic"]
  Math["src/math/ Math utilities"]

  Src --> Squirrel
  Src --> Util
  Src --> Audio
  Src --> Object
  Src --> Screen
  Src --> Worldmap
  Src --> Math

  classDef codeDir fill:none,stroke:none;
  class Src,Squirrel,Util,Audio,Object,Screen,Worldmap,Math codeDir;
```

**Key Files & Classes**  
- `src/squirrel/supertux_api.cpp`: Implements global scripting functions that scripts can call, such as managing cutscenes and interacting with game sessions ([src/squirrel/supertux_api.cpp:1-219]())  
- `src/util/reader.cpp` and `.hpp`: Handle configuration reading and translation registration, critical for flexible data-driven design ([src/util/reader.cpp:1-88](), [src/util/reader.hpp:1-24]())  

These subsystems work together: for example, scripting calls into game session managers to control gameplay; audio subsystem handles sound effects triggered by game objects; rendering is tightly coupled with object states.

---

## `data/` — Game Assets and Level Data

The `data/` directory contains all game assets crucial for gameplay and presentation, such as:

- **Graphics**: Sprites, tilesets, backgrounds, fonts.
- **Sounds & Music**: WAV, OGG, and custom .music files.
- **Levels**: Maps, entities placement, scripted events, and cutscenes.
- **Localization**: Translations and .po files for multiple languages.
- **Credits and metadata** for contributors.

This directory holds the content loaded at runtime by the game. The asset loading mechanisms in `src/util/` and elsewhere use PhysFS for virtual filesystem abstraction to access these game data seamlessly.

---

## `mk/` — Build System and Platform Support

This directory contains building and packaging scripts, organized mostly as CMake configuration files:

- **CMake files**: Configure build options, platform-specific flags, and external dependency integration.
- **Platform folders**, e.g., `mk/android/`, `mk/emscripten/`: Hold platform-specific toolchain files, build scripts, or header wrappers for external libs.
- Shell scripts like `makedist.sh` automate creating release tarballs by gathering necessary files and organizing distribution packages ([makedist.sh:1-37]()).

The `mk/` folder ensures that SuperTux can be built across many platforms including desktop Linux, Windows, macOS, Android, and WebAssembly using consistent tools.

---

## `external/` — External Dependencies as Git Submodules

External libraries and projects vital for building and extending SuperTux reside here as submodules:

- `external/tinygettext`: Localization helper library.
- `external/sexp-cpp`: S-expression parser used for config and serialization.
- `external/SDL_ttf`: SDL2 TTF font rendering library.
- `external/simplesquirrel`: Simplified wrapper around Squirrel VM integration.
- `external/discord-sdk`: Discord Rich Presence integration.
- `external/shared-modules`: Helper modules from Flathub for packaging.

These submodules are referenced in `.gitmodules` for source integrity and updated via git commands. They provide essential functionality without embedding foreign code inside main source.

---

## `tools/` — Development and Utility Tools

The `tools/` directory contains utilities for development, asset conversion, and maintenance such as:

- Level converters and format translators.
- Asset processing scripts (e.g., font border addition).
- Deployment helpers (e.g., script to upload wiki images).
- Documentation generators for scripting APIs.

These tools support the build and release workflows, assist contributions, and enable content creators to efficiently generate game-ready data.

---

## `tests/` — Unit Test Suite

Tests live under `tests/` arranged to correspond roughly with code subsystems. The unit tests verify correctness of critical components ranging from utilities to gameplay mechanics.

They are built when running `cmake` with test targets enabled and integrated into the continuous integration pipelines to ensure code quality.

---

## Relationship Diagram: Repository Layout to Code Entities

```mermaid
graph LR
  Repository["SuperTux Repository"]
  
  Repository --> Src["src/ (Core Code)"]
  Repository --> Data["data/ (Game Assets)"]
  Repository --> Mk["mk/ (Build System)"]
  Repository --> External["external/ (Submodules)"]
  Repository --> Tools["tools/ (Dev Tools)"]
  Repository --> Tests["tests/ (Unit Tests)"]
  
  Src --> Squirrel["squirrel/ (Squirrel API & VM)"]
  Src --> Audio["audio/ (SoundManager)"]
  Src --> Object["object/ (Player, Enemies)"]
  Src --> Util["util/ (reader.cpp, logging)"]
  Src --> Screen["screen_manager.cpp (UI Screens)"]
  
  External --> Tinygettext["tinygettext (Localization)"]
  External --> Sexpcpp["sexp-cpp (S-expression parsing)"]
  External --> SDLTTF["SDL_ttf (Fonts)"]
  External --> Simplesquirrel["simplesquirrel (Squirrel VM Wrapper)"]
  External --> DiscordSDK["discord-sdk (Discord Rich Presence)"]

  classDef repoDir fill:none,stroke:none;
  class Repository,Src,Data,Mk,External,Tools,Tests repoDir;
```

---

## Summary Table of Important Directories

| Directory       | Purpose                                         | Example Files / Subfolders                          |
|-----------------|------------------------------------------------|---------------------------------------------------|
| `src/`          | Core game code, subsystems, logic               | `squirrel/`, `audio/`, `object/`, `util/reader.cpp`   |
| `data/`         | Game assets (graphics, sound, levels, fonts)   | Level definitions, sprites, sounds, translations  |
| `mk/`           | Build system and platform-specific configs      | `cmake/`, `android/`, `emscripten/`, `makedist.sh`      |
| `external/`     | Git submodules for dependencies                  | `tinygettext/`, `sexp-cpp/`, `SDL_ttf/`            |
| `tools/`        | Development utilities and conversion tools       | `levelconverter`, `font-add-border.py`              |
| `tests/`        | Unit tests and testing infrastructure             | Unit test suites corresponding to subsystems       |

---

## Notes on Data Flow and Builds

- At build time, CMake files under `mk/cmake/` configure compilation of source files in `src/` with libraries from `external/`.
- Game assets in `data/` are loaded via PhysFS virtual filesystem abstraction, allowing transparent file access regardless of platform.
- Subsystems in `src/` communicate extensively; for example, the scripting subsystem in `src/squirrel/` calls into gameplay session and rendering layers through well-defined APIs.
- The `tools/` directory enhances the workflow by providing preprocessing or asset conversion, but tools do not depend on the core game executable.

---

This repository layout balances modularity, cross-platform compatibility, and ease of maintenance by cleanly separating game logic, assets, build infrastructure, external dependencies, and auxiliary tools.

---

Sources:  
`README.md`, `INSTALL.md`, `makedist.sh`, `.gitmodules`, `src/squirrel/supertux_api.cpp`, `src/util/reader.cpp`, `src/util/reader.hpp`

---

# Page: Game Architecture

# Game Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/supertux/command_line_arguments.cpp
- src/supertux/command_line_arguments.hpp
- src/supertux/game_object_iterator.cpp
- src/supertux/game_object_iterator.hpp
- src/supertux/game_object_manager.cpp
- src/supertux/game_object_manager.hpp
- src/supertux/gameconfig.cpp
- src/supertux/gameconfig.hpp
- src/supertux/level.cpp
- src/supertux/level.hpp
- src/supertux/level_parser.cpp
- src/supertux/level_parser.hpp
- src/supertux/main.cpp
- src/supertux/main.hpp
- src/supertux/menu/editor_level_menu.cpp
- src/supertux/menu/editor_sector_menu.cpp
- src/supertux/menu/editor_sector_menu.hpp
- src/supertux/menu/language_menu.cpp
- src/supertux/menu/options_menu.cpp
- src/supertux/menu/options_menu.hpp
- src/supertux/menu/profile_menu.cpp
- src/supertux/menu/profile_menu.hpp
- src/supertux/screen_manager.cpp
- src/supertux/screen_manager.hpp
- src/supertux/sector.cpp
- src/supertux/sector.hpp
- src/supertux/sector_parser.cpp

</details>



This document provides an overview of SuperTux's high-level architecture, including core components, their relationships, and how they interact during gameplay. For information about specific subsystems like the rendering system or scripting, see the corresponding detailed pages ([Rendering System](#4), [User Interface & Menus](#6)).

SuperTux is built on a modular architecture that separates game logic, rendering, input handling, and resource management. This architecture makes the game extensible and maintainable while providing flexibility for different platforms.

## Core Architecture Overview

SuperTux uses a component-based architecture with clear separation of concerns between different systems.

```mermaid
graph TD
    subgraph "Core Engine"
        VideoSystem["VideoSystem"]
        InputManager["InputManager"]
        SoundManager["SoundManager"]
        ScreenManager["ScreenManager"]
        SquirrelVM["SquirrelVM\n(Scripting)"]
        ResourceManager["ResourceManager\n(Sprites/Tiles)"]
    end

    subgraph "Game Logic"
        GameSession["GameSession"]
        Level["Level"]
        Sector["Sector"]
        PhysicsSystem["CollisionSystem"]
        GameObjectManager["GameObjectManager"]
        Player["Player (Tux)"]
        BadGuy["BadGuy"]
        GameObjects["GameObjects"]
    end

    subgraph "World Structure"
        WorldMap["WorldMap"]
        LevelSet["LevelSet"]
    end

    subgraph "User Interface"
        MenuManager["MenuManager"]
        Menu["Menu"]
        Editor["Level Editor"]
    end

    ScreenManager --> GameSession
    ScreenManager --> WorldMap
    ScreenManager --> Menu
    ScreenManager --> Editor
    
    GameSession --> Level
    Level --> Sector
    Sector --> GameObjectManager
    GameObjectManager --> Player
    GameObjectManager --> BadGuy
    GameObjectManager --> GameObjects
    
    Sector --> PhysicsSystem
    
    InputManager --> ScreenManager
    VideoSystem --> ScreenManager
    SoundManager --> GameSession
    
    SquirrelVM --> Sector
    SquirrelVM --> GameObjects
    
    WorldMap --> LevelSet
```

**Diagram: SuperTux Core Architecture**

Sources: [src/supertux/main.cpp:126-169](). [src/supertux/sector.cpp:63-78](). [src/supertux/game_session.cpp:60-97]()

## Game Initialization and Execution

SuperTux follows a structured initialization process that sets up all necessary subsystems before starting the game loop.

```mermaid
sequenceDiagram
    participant Main
    participant PhysFS
    participant Config
    participant VideoSystem
    participant SoundManager
    participant SquirrelVM
    participant Resources
    participant ScreenManager
    
    Main->>PhysFS: Initialize file system
    Main->>Config: Load configuration
    Main->>VideoSystem: Create and initialize
    Main->>SoundManager: Initialize audio
    Main->>SquirrelVM: Initialize scripting engine
    Main->>Resources: Load tiles, sprites and other resources
    Main->>ScreenManager: Create screen manager
    Main->>ScreenManager: Push initial screen (title/level/editor)
    loop Game Loop
        ScreenManager->>ScreenManager: Process events
        ScreenManager->>ScreenManager: Update game logic
        ScreenManager->>ScreenManager: Draw frame
    end
```

**Diagram: Game Initialization and Execution Flow**

Sources: [src/supertux/main.cpp:498-654](). [src/supertux/screen_manager.cpp:292-474]()

### Command Line Processing

The game starts by processing command line arguments that can specify:
- A level file to directly load
- Starting the editor
- Running in fullscreen or windowed mode
- Other configuration options

Sources: [src/supertux/command_line_arguments.cpp:150-300]()

### Systems Initialization

Several key systems are initialized in the following order:

1.  **PhysFS Subsystem**: Handles file access across platforms. For details, see [Serialization & Utilities](#2.3).
2.  **Config Subsystem**: Loads game settings from `Config` class. For details, see [Screen Management](#2.2).
3.  **SDL Subsystem**: Initializes graphics, input, and audio backend.
4.  **Video System**: Sets up the rendering pipeline. For details, see [Video System & Drawing](#4.1).
5.  **Sound Manager**: Prepares audio playback. For details, see [SoundManager & Sources](#7.1).
6.  **Scripting System**: Initializes the Squirrel VM for in-game scripting. For details, see [Squirrel VM Integration](#8.1).
7.  **Resource Management**: Loads sprites, tiles, and other assets. For details, see [Game Data & Asset Formats](#10.2).

Sources: [src/supertux/main.cpp:128-148](). [src/supertux/main.cpp:178-210]()

### Main Game Loop

The `ScreenManager` runs the main game loop, which:
1. Processes input events from SDL
2. Updates the current screen's game logic
3. Renders the current screen
4. Handles screen transitions

Sources: [src/supertux/main.cpp:643-654](). [src/supertux/screen_manager.cpp:410-474]()

## Screen Management

The game uses a screen stack architecture to manage different game states, such as the title screen, levels, menus, and the world map. For details, see [Screen Management](#2.2).

```mermaid
graph TD
    subgraph "ScreenManager"
        ScreenStack["Screen Stack"]
    end
    
    subgraph "Screen Types"
        TitleScreen["TitleScreen"]
        GameSession["GameSession"]
        WorldMap["WorldMap"]
        Editor["Editor"]
        LevelIntro["LevelIntro"]
    end
    
    subgraph "Transitions"
        Fade["ScreenFade"]
        FadeToBlack["FadeToBlack"]
        ShrinkFade["ShrinkFade"]
    end
    
    ScreenStack --> TitleScreen
    ScreenStack --> GameSession
    ScreenStack --> WorldMap
    ScreenStack --> Editor
    ScreenStack --> LevelIntro
    
    Fade --> FadeToBlack
    Fade --> ShrinkFade
```

**Diagram: Screen Management System**

Sources: [src/supertux/screen_manager.hpp:52-111](). [src/supertux/screen_manager.cpp:133-192]()

The `ScreenManager` maintains a stack of screens and ensures only the top-most screen is active and receives updates and input. It also provides methods for pushing, popping, and transitioning between screens with visual effects.

When a new screen is pushed onto the stack, the current screen is paused but remains in memory, allowing the game to return to it later. This is used for features like the pause menu during gameplay.

## Game Object Management

SuperTux uses a component-based approach for game objects, with a centralized `GameObjectManager` handling object creation, updates, and destruction. For details, see [Core Components](#2.1).

```mermaid
classDiagram
    class GameObject {
        +update(float dt_sec)
        +draw(DrawingContext& context)
        +is_valid() bool
        +get_name() string
        +get_uid() uid
    }
    
    class MovingObject {
        +Vector m_col_movement
        +Rectf m_bbox
        +set_pos(Vector)
        +get_pos() Vector
        +collision() HitResponse
    }
    
    class Player {
        +PlayerStatus m_player_status
        +Direction m_dir
        +PhysicObject m_physic
        +add_bonus(string)
        +set_bonus(BonusType)
    }
    
    class BadGuy {
        +State m_state
        +kill_fall()
        +ignite()
        +freeze()
    }
    
    class GameObjectManager {
        +add<T>(Args&&... args) T&
        +get_objects() list<GameObject*>
        +update(float dt_sec)
        +draw(DrawingContext&)
        +get_object_by_uid() GameObject*
    }
    
    class Sector {
        +activate()
        +deactivate()
        +is_free_of_tiles() bool
        +is_free_of_statics() bool
        +check_static_collisions() bool
    }
    
    GameObject <|-- MovingObject
    MovingObject <|-- Player
    MovingObject <|-- BadGuy
    GameObjectManager "1" *-- "many" GameObject
    Sector -- GameObjectManager
```

**Diagram: Game Object Hierarchy**

Sources: [src/supertux/game_object_manager.hpp:33-228](). [src/object/player.hpp:50-96](). [src/badguy/badguy.hpp:1-100]()

### Object Hierarchy

The object system features a clear hierarchy:

- `GameObject`: Base class for all game entities
- `MovingObject`: Objects that can move and interact physically
  - `Player`: The player character (Tux)
  - `BadGuy`: Base class for all enemies
  - Other specific game entities (coins, platforms, etc.)

Objects are managed by the `GameObjectManager`, which is usually part of a `Sector`. The manager handles:

- Object creation and destruction
- Updating all objects during the game loop
- Drawing objects through the rendering system
- Handling object queries by type, position, etc.

Sources: [src/supertux/game_object_manager.cpp:55-140](). [src/supertux/sector.cpp:376-423]()

## Level and Sector System

Levels in SuperTux are organized using a hierarchical structure of `Level` and `Sector` objects. For details, see [Core Components](#2.1).

```mermaid
graph TD
    Level["Level"] --> SectorA["Sector A"]
    Level --> SectorB["Sector B"]
    Level --> SectorC["Sector C"]
    
    SectorA --> TilemapA["Tilemap"]
    SectorA --> CameraA["Camera"]
    SectorA --> PlayerA["Player"]
    SectorA --> GameObjectsA["GameObjects"]
    SectorA --> BackgroundA["Background"]
    SectorA --> MusicA["MusicObject"]
    SectorA --> PhysicsA["CollisionSystem"]
    
    SectorB --> TilemapB["Tilemap"]
    SectorB --> CameraB["Camera"]
    SectorB --> PlayerB["Player"]
    SectorB --> GameObjectsB["GameObjects"]
    SectorB --> BackgroundB["Background"]
    SectorB --> MusicB["MusicObject"]
    SectorB --> PhysicsB["CollisionSystem"]
```

**Diagram: Level and Sector Structure**

Sources: [src/supertux/level.cpp:36-58](). [src/supertux/sector.cpp:65-112]()

### Level

A `Level` is the top-level container for gameplay areas. It contains:
- One or more `Sector` objects
- Global level properties (name, author, etc.)
- Statistics tracking
- The tileset used throughout the level

Sources: [src/supertux/level.hpp:39-60](). [src/supertux/level.cpp:38-65]()

### Sector

A `Sector` represents a distinct gameplay area within a level. Each sector has:
- Its own `GameObjectManager` for handling objects
- A dedicated collision system
- Independent camera and music settings
- A tilemap defining the level geometry
- Background and ambient light settings

Only one sector is active at a time, and the player can transition between sectors using portals or other mechanisms.

Sources: [src/supertux/sector.cpp:190-333](). [src/supertux/sector.hpp:51-60]()

## Game Session

The `GameSession` manages the gameplay experience within a level, handling level loading, player respawning, and game state. For details, see [Core Components](#2.1).

```mermaid
stateDiagram-v2
    [*] --> Setup
    Setup --> Active
    
    Active --> Paused: ESC key
    Paused --> Active: Resume
    
    Active --> Respawning: Player dies
    Respawning --> Active
    
    Active --> EndSequence: Level completed
    EndSequence --> Finished
    
    Finished --> [*]
    
    Paused --> ExitLevel: Abort
    ExitLevel --> [*]
```

**Diagram: Game Session States**

Sources: [src/supertux/game_session.cpp:284-327](). [src/supertux/game_session.cpp:419-446]()

The `GameSession` is responsible for:
- Loading and initializing the level
- Managing player lives and respawn points
- Handling the pause menu and game state
- Tracking level completion and statistics
- Managing level sequences (intro, outro)
- Transitioning to other screens when needed

When a player dies or completes a level, the `GameSession` handles the appropriate transitions and state changes.

Sources: [src/supertux/game_session.cpp:156-281](). [src/supertux/game_session.cpp:419-445]()

## World Map System

The world map provides a way to navigate between levels and track game progress. For details, see [World & Level Structure](#3.5).

```mermaid
graph TD
    WorldMap["WorldMap"] --> Sectors["WorldMapSectors"]
    WorldMap --> Savegame["Savegame"]
    WorldMap --> TileSet["TileSet"]
    
    Sectors --> LevelTiles["LevelTiles"]
    Sectors --> SpecialTiles["Special Tiles\n(Teleporters, etc.)"]
    Sectors --> Tux["Tux (Player)"]
    Sectors --> PathTiles["PathTiles"]
    
    Savegame --> WorldMapState["WorldMapState"]
    WorldMapState --> UnlockedLevels["Unlocked Levels"]
    WorldMapState --> VisitedAreas["Visited Areas"]
```

**Diagram: World Map System**

Sources: [src/worldmap/worldmap.cpp:49-92](). [src/worldmap/worldmap.cpp:229-273]()

The world map system:
- Represents overworld areas where players select levels
- Manages level unlocking based on player progress
- Handles player movement along defined paths
- Saves and loads world state
- Provides transitions between different worlds or worldmap areas

Each level on the world map is represented by a `LevelTile` object, which contains information about the level's filename, state (completed/perfect), and other properties.

Sources: [src/worldmap/worldmap.cpp:96-132](). [src/worldmap/worldmap.cpp:229-273]()

## Scripting and Extension System

SuperTux uses the Squirrel programming language for scripting, allowing for custom level behavior and game extensions. For details, see [Scripting System](#8).

```mermaid
graph TD
    SquirrelVM["SquirrelVM"] --> ScriptInterfaces["Script Interfaces"]
    SquirrelVM --> Scripts["Level Scripts"]
    
    ScriptInterfaces --> LevelInterface["Level Interface"]
    ScriptInterfaces --> SectorInterface["Sector Interface"]
    ScriptInterfaces --> GameObjectInterface["GameObject Interface"]
    ScriptInterfaces --> PlayerInterface["Player Interface"]
    
    Scripts --> InitScript["Level Init Script"]
    Scripts --> TriggerScripts["Trigger Scripts"]
    Scripts --> SequenceScripts["Sequence Scripts"]
```

**Diagram: Scripting System**

Sources: [src/supertux/sector.cpp:227-290](). [src/object/player.hpp:296-316]()

The scripting system enables:
- Custom level behavior through level scripts
- Trigger-based events and sequences
- Custom enemy behavior
- Interactive level elements
- Cutscenes and special effects

Game objects expose interfaces to the scripting system, allowing scripts to control their behavior, position, and other properties.

Sources: [src/supertux/sector.cpp:882-893](). [src/object/player.hpp:110-176]()

## Add-on System

SuperTux includes an add-on system that allows players to download and install custom content. For details, see [Add-on System](#9).

```mermaid
graph TD
    AddonManager["AddonManager"] --> InstalledAddons["Installed Add-ons"]
    AddonManager --> RepositoryAddons["Repository Add-ons"]
    AddonManager --> Downloader["Downloader"]
    
    InstalledAddons --> Levels["Custom Levels"]
    InstalledAddons --> Worldmaps["Custom Worldmaps"]
    InstalledAddons --> Graphics["Custom Graphics"]
    
    Downloader --> Repository["Online Repository"]
    Repository --> AddonInfo["Add-on Info Files"]
```

**Diagram: Add-on System**

Sources: [src/addon/addon_manager.cpp:145-216](). [src/addon/addon_manager.cpp:219-237]()

The add-on system:
- Manages installation and removal of add-ons
- Handles downloading from the online repository
- Verifies add-on integrity
- Provides a user interface for browsing and managing add-ons
- Supports enabling/disabling add-ons

Add-ons are integrated into the game's virtual filesystem using PhysFS, which allows the game to access add-on content seamlessly.

Sources: [src/addon/addon_manager.cpp:143-216](). [src/supertux/menu/addon_menu.cpp:43-103]()

## Conclusion

SuperTux's architecture provides a flexible and extensible foundation for the game. The separation of concerns between different systems allows for easier maintenance and extensibility.

Key architectural strengths include:
- Clear separation of game logic from rendering and input
- Component-based game object system
- Flexible screen management system
- Scripting support for custom behavior
- Add-on system for user-created content

This modular approach has enabled SuperTux to evolve over time while maintaining compatibility with older content and allowing for new features to be added with minimal disruption to existing systems.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/badguy/viciousivy.cpp
- src/badguy/viciousivy.hpp
- src/badguy/walkingleaf.cpp
- src/badguy/walkingleaf.hpp
- src/collision/collision.cpp
- src/collision/collision.hpp
- src/collision/collision_group.hpp
- src/collision/collision_hit.hpp
- src/collision/collision_object.cpp
- src/collision/collision_object.hpp
- src/collision/collision_system.cpp
- src/collision/collision_system.hpp
- src/object/player.cpp
- src/object/player.hpp
- src/supertux/game_object.cpp
- src/supertux/game_object.hpp
- src/supertux/game_object_iterator.cpp
- src/supertux/game_object_iterator.hpp
- src/supertux/game_object_manager.cpp
- src/supertux/game_object_manager.hpp
- src/supertux/game_session.cpp
- src/supertux/game_session.hpp
- src/supertux/level.cpp
- src/supertux/level.hpp
- src/supertux/level_parser.cpp
- src/supertux/level_parser.hpp
- src/supertux/levelintro.cpp
- src/supertux/levelintro.hpp
- src/supertux/levelset_screen.cpp
- src/supertux/levelset_screen.hpp
- src/supertux/menu/editor_level_menu.cpp
- src/supertux/menu/editor_sector_menu.cpp
- src/supertux/menu/editor_sector_menu.hpp
- src/supertux/moving_object.cpp
- src/supertux/moving_object.hpp
- src/supertux/savegame.cpp
- src/supertux/savegame.hpp
- src/supertux/sector.cpp
- src/supertux/sector.hpp
- src/supertux/sector_parser.cpp
- src/supertux/title_screen.cpp
- src/supertux/title_screen.hpp
- src/worldmap/tux.cpp
- src/worldmap/tux.hpp
- src/worldmap/worldmap.cpp
- src/worldmap/worldmap.hpp
- src/worldmap/worldmap_state.cpp
- src/worldmap/worldmap_state.hpp

</details>



The Core Components of SuperTux represent the fundamental building blocks that form the backbone of the game architecture. This page details the essential components such as `GameSession`, `Level`, `Sector`, and `GameObjectManager` (implicit in `Sector`) and their key interactions that drive gameplay and level management in SuperTux. For rendering and gameplay specifics, readers should see related pages; here, we focus on the core logical components orchestrating the game world.

---

## Overview

SuperTux organizes gameplay around a hierarchical structure of classes:

- At the top, the `GameSession` manages overall gameplay, level loading, player lifecycle, and transitions.
- A `Level` represents a whole stage, consisting of multiple `Sector`s that break a level into manageable parts.
- Each `Sector` manages collections of game objects, collision, physics, and rendering specifics.
- `Player` represents the user-controlled character, integrated tightly with `Sector` and controlled by input handled through `GameSession`.

Additionally, the `WorldMap` is a specialized `Screen` representing an interactive level selector with its own sectors and player (`worldmap::Tux`), inheriting many concepts from a level but adapted for world navigation.

```mermaid
graph TD
    subgraph "Core Architecture"
        GameSession["GameSession\n(Controls gameplay flow)"]
        Level["Level\n(Container for sectors)"]
        Sector["Sector\n(Game area with objects)"]
        WorldMap["WorldMap\n(Special level type)"]
        Player["Player\n(Tux)"]
        
        GameSession --> Level
        GameSession --> |"current_sector"| Sector
        Level --> |"contains"| Sector
        Sector --> |"contains"| Player
        WorldMap --> |"inherits from"| Level
        WorldMap --> |"contains"| WorldMapSector["WorldMapSector"]
    end
```

**Sources:** [src/supertux/game_session.hpp](), [src/supertux/level.hpp](), [src/supertux/sector.hpp](), [src/worldmap/worldmap.hpp](), [src/object/player.hpp]()

---

## GameSession

The `GameSession` class is the central controller for gameplay flow and state management during an active level run.

### Responsibilities

- Loading levels from files, streams, or existing objects
- Managing the current sector and facilitating sector transitions
- Handling player management (add/remove), respawning, and death prevention
- Processing player input and updating the game logic per frame
- Controlling game pause and end sequences, including victory conditions
- Managing savegame and statistics interaction during gameplay
- Handling screen transitions and fade effects

### Key Implementation Details

- `m_level`: Holds a pointer to the current `Level` instance.
- `m_currentsector`: Pointer to the active `Sector` where updates and rendering occur.
- `m_spawnpoints`: Vector storing respawn coordinates or spawnpoint names.
- `m_data_table`: Squirrel scripting interface table for level-global data.
- Lifecycle functions include `setup()`, `update()`, `draw()`, and `leave()` to support integration with the game's screen system.
- Functions such as `reset_level()`, `respawn()`, and `finish()` manage gameplay session state changes.
- Interaction with the player objects is coordinated through the current `Sector` (`m_currentsector`), e.g., adding players via `on_player_added()`.

### Data Flow

- On `setup()`, a level is loaded or initialized, leading to activation of starting sector.
- Per frame, `update()` processes input and updates the sector; `draw()` issues rendering commands.
- On player death or respawn requests, `GameSession` manages transitioning players and state resets.
- Movement between sectors triggers calls to `Sector::activate()` and `deactivate()` appropriately.

```mermaid
flowchart TD
    Start["GameSession created"] --> LoadLevel["Load Level"]
    LoadLevel --> InitSector["Activate initial Sector"]
    InitSector --> MainLoop["Game Main Loop"]

    subgraph "Main Loop"
        ProcessInput["Process Player Input"] --> 
        UpdateState["Update Game Session and Sector"] --> 
        CheckEndConditions["Check End Conditions"] -->
        DrawFrame["Draw Current Frame"] --> ProcessInput
    end

    MainLoop --> |"Level finished"| EndSeq["Play End Sequence"]
    MainLoop --> |"Player died"| Respawn["Respawn Player"]
    Respawn --> MainLoop
    EndSeq --> Finish["End GameSession"]
    
    MainLoop --> |"Sector change"| ChangeSector["Deactivate current Sector, Activate new Sector"]
    ChangeSector --> MainLoop
```

**Sources:** [src/supertux/game_session.cpp:59-132](), [src/supertux/game_session.cpp:499-696](), [src/supertux/game_session.hpp]()

---

## Level

A `Level` is the primary container for playable content, normally spanning regions of a game world.

### Responsibilities

- Contains multiple `Sector` instances representing parts of the level.
- Holds level metadata like name, author, license, and notes.
- Stores the tileset that defines the graphical style of the level.
- Manages statistics related to gameplay: coins, enemies killed, secrets found.
- Supports save/load through its `save()` and factory loading mechanisms.
- Responsible for level initialization and ensuring sectors and players are prepared.

### Key Implementation Details

- `m_sectors`: vector of unique pointers to `Sector` objects.
- Initializes by creating player instances inside the first sector.
- Supports saving by delegating to each sector.
- Implements flags like `m_is_worldmap` to distinguish regular levels from world maps.
- On initialization, conditionally adds HUD elements linked to players.

```mermaid
classDiagram
    class Level {
        +std::string m_name
        +std::string m_author
        +std::string m_filename
        +std::vector~Sector~ m_sectors
        +bool m_is_worldmap
        +std::string m_tileset
        +initialize()
        +save(filename)
        +add_sector(Sector)
        +get_sector(name)
    }
    
    class Sector {
        +update(dt_sec)
        +draw(context)
        +activate()
    }
    
    Level *-- "1..*" Sector : contains
```

**Sources:** [src/supertux/level.cpp:39-112](), [src/supertux/level.cpp:175-223](), [src/supertux/level.hpp:39-70]()

---

## Sector

The `Sector` class represents a discrete segment of a `Level`. Sectors contain and manage the game objects and environment active in that area.

### Responsibilities

- Storing and managing collections of game objects (`GameObjectManager` functionality is embedded).
- Controlling physics and collisions through an instantiated `CollisionSystem`.
- Handling sector-specific rendering like backgrounds and tilemaps.
- Managing gravity and environmental conditions.
- Providing APIs for querying tile solidity, tilemaps, and object presence in given areas.
- Maintaining initialization scripts and sector activation/deactivation.
- Acting as the current active gameplay context for players and objects.

### Key Implementation Details

- The sector inherits from a base sector class that provides core object management.
- Holds a unique pointer to the `CollisionSystem` that manages collision detection and responses.
- Enforces a singleton-like pointer `s_current` representing the active sector.
- `activate()` methods place players at spawn points or coordinates and prepare the sector for gameplay.
- `finish_construction()` finalizes the sector setup post loading, creating defaults if missing (e.g., camera, backgrounds).
- Supports saving of sector state for later restore.

### Object Management

- The sector owns all game objects such as `Player`, `BadGuy`, `TileMap`, `Camera`, and environmental objects.
- When a sector becomes active, it updates and draws its contained objects each frame.

```mermaid
graph TD
    Sector["Sector"] --> CollisionSystem["CollisionSystem\n(Manages collision detection)"]
    Sector --> Camera["Camera\n(Controls viewport)"]
    Sector --> GameObjects["GameObjectManager (embedded)"]
    
    GameObjects --> |"contains"| Player["Player\n(Main character)"]
    GameObjects --> |"contains"| TileMap["TileMap\n(Level geometry)"]
    GameObjects --> |"contains"| BadGuy["BadGuy\n(Enemies)"]
    GameObjects --> |"contains"| BackgroundObjects["Background, Music, Lighting etc."]
    
    CollisionSystem --> |"checks collisions"| Player
    CollisionSystem --> |"checks collisions"| BadGuy
    CollisionSystem --> |"checks collisions"| TileMap
```

**Sources:** [src/supertux/sector.cpp:65-176](), [src/supertux/sector.cpp:197-233](), [src/supertux/sector.hpp](), [src/supertux/sector.cpp:75-170]()

---

## Player

The `Player` class models the user-controllable character ("Tux") within a sector.

### Responsibilities

- Capturing player input and translating it into movement, actions, and state changes.
- Handling physics interactions and collision responses within the sector.
- Managing player states: walking, jumping, swimming, sliding, climbing, invincible, dying, winning, etc.
- Managing power-ups/bonuses (e.g., "grow", "fireflower", "iceflower").
- Integration with the sector for positioning, moving between sectors, and interacting with objects.
- Exposed to scripting via a detailed API.

### Key Implementation Details

- Derived from `MovingSprite`, implementing physics and sprite animation integration.
- Maintains flags for states (`m_duck`, `m_swimming`, `m_sliding`, etc.).
- Controls movement through acceleration and velocity parameters (constants define walk/run acceleration, max velocities, friction).
- Has dedicated controllers: default input controllers and scripting controllers.
- Timers and constants manage invincibility duration, slide duration, and interaction intervals.
- Collision callbacks handle responses against other objects and tiles.
- Supports multiplayer with player IDs, multiple players managed via sectors.

```mermaid
stateDiagram-v2
    [*] --> Standing: Spawn
    
    Standing --> Walking: Input (Left/Right)
    Walking --> Standing: No Input
    Standing --> Jumping: Press Jump
    Walking --> Jumping: Press Jump
    Jumping --> Falling: Apex reached
    Falling --> Standing: Landed
    
    Standing --> Ducking: Press Down
    Ducking --> Standing: Release Down
    
    Swimming <--> Standing: Enter/Exit Water
    
    note right of Swimming
      Player states include backflipping,
      sliding, climbing, shooting bullets,
      and interacting with objects.
    end note
```

**Sources:** [src/object/player.cpp:159-277](), [src/object/player.hpp](), [src/object/player.cpp:644-673]()

---

## WorldMap

The `WorldMap` is a special screen representing a level selector and navigation interface, integrating a level-like structure tuned for map navigation.

### Responsibilities

- Hosting multiple `WorldMapSector`s, each representing an area of the map.
- Managing `worldmap::Tux`, a player variant specialized for tile-based map walking and navigating.
- Tracking and displaying level completion status (solved, perfect).
- Providing input handling for worldmap navigation and initiating level loading.
- Managing background music, messages, and map-specific HUD elements.

### Key Implementation Details

- Implements from `Screen` and `Currenton` for management in screen stack.
- Loads world map from an S-expression level file, parsing sectors and tiles.
- Contains the current active map sector (`m_sector`).
- The `worldmap::Tux` class controls tile-by-tile player movement on the map.
- Allows forced spawnpoints and sectors on load.
- Delegates input to handle entering levels, opening menus, or moving Tux across the map.

```mermaid
classDiagram
    class WorldMap {
        +std::vector~WorldMapSector~ m_sectors
        +WorldMapSector* m_sector
        +Savegame& m_savegame
        +void setup()
        +void update(float dt_sec, const Controller& controller)
        +void draw(Compositor& compositor)
        +void change(std::string filename)
    }
    
    class WorldMapSector {
        +update(float dt_sec)
        +draw(DrawingContext& context)
        +bool path_ok(Direction dir, Vector tile_pos, Vector* next_tile)
    }
    
    class Tux {
        +Direction m_direction
        +Vector m_tile_pos
        +bool m_moving
        +try_start_walking()
        +try_continue_walking(float dt_sec)
    }
    
    WorldMap *-- "1..*" WorldMapSector : contains
    WorldMapSector *-- "1" Tux : contains
```

**Sources:** [src/worldmap/worldmap.cpp:49-66](), [src/worldmap/worldmap.cpp:136-154](), [src/worldmap/tux.cpp:42-53](), [src/worldmap/worldmap.hpp:34-150]()

---

## Relationships Between Components

The Core Components form a tightly-interwoven hierarchy supporting level design and gameplay execution:

| Component   | Primary Role                         | Parent                  | Children                  |
|-------------|------------------------------------|-------------------------|---------------------------|
| GameSession | Controls overall gameplay flow      | ScreenManager           | Level, current Sector     |
| Level       | Holds metadata and sectors          | GameSession             | Multiple Sectors           |
| Sector      | Active gameplay area managing objects | Level                  | Players, TileMaps, Objects |
| Player      | Represents user-controlled avatar    | Sector                 | N/A                       |
| WorldMap    | Special level for map navigation    | ScreenManager           | WorldMapSectors           |

```mermaid
graph TD
    subgraph "Game Flow"
        ScreenMgr["ScreenManager"] --> WorldMap_Screen["WorldMap Screen"]
        WorldMap_Screen --> |"Enter Level"| GameSession_Screen["GameSession Screen"]
        GameSession_Screen --> |"Finish Level"| WorldMap_Screen
        GameSession_Screen --> |"Game Over"| WorldMap_Screen
    end
    
    subgraph "Component Hierarchy"
        GameSession --> Level
        Level --> Sector1["Sector 1"]
        Level --> Sector2["Sector 2"]
        Level --> SectorN["Sector N"]
        
        Sector1 --> Player
        Sector1 --> TileMap
        Sector1 --> GameObjects
        
        SectorSwitch["Sector Switch"] --> |"Deactivate"| Sector1
        SectorSwitch --> |"Activate"| Sector2
    end
```

**Sources:** [src/supertux/game_session.cpp:499-520](), [src/supertux/level.cpp:263-271](), [src/supertux/sector.cpp:197-233]()

---

## Initialization and Game Flow Sequence

When starting a level and running a game session, the flow involves interactions between `ScreenManager`, `GameSession`, `Level`, `Sector`, and `Player`.

```mermaid
sequenceDiagram
    participant SM as ScreenManager
    participant GS as GameSession
    participant L as Level
    participant S as Sector
    participant P as Player
    
    SM->>GS: create(level_file)
    GS->>L: load(level_file)
    L->>GS: return Level instance
    GS->>L: get_sector(default_sector_name)
    L->>GS: return Sector instance
    GS->>S: activate(spawn_point)
    S->>P: place player at spawn
    
    loop "Main Game Loop"
        GS->>GS: process_input()
        GS->>S: update(dt_sec)
        S->>P: update(dt_sec)
        GS->>S: draw(context)
    end
    
    P->>S: trigger_end_sequence()
    S->>GS: notify_level_finished()
    GS->>SM: pop_screen() (return to WorldMap)
```

**Sources:** [src/supertux/game_session.cpp:60-93](), [src/supertux/game_session.cpp:194-271](), [src/supertux/game_session.cpp:499-546]()

---

## Conclusion

The core components of SuperTux are designed with clear separation of concerns and modularity in mind:

- `GameSession` orchestrates the gameplay lifecycle and user interaction.
- `Level` organizes the game's stages into sectors and holds metadata.
- `Sector` manages the environment, objects, and physics within a confined space.
- `Player` encapsulates character control and mechanics.
- `WorldMap` offers an interactive navigation layer between levels.

Understanding these components and their interplay is fundamental for contributors aiming to extend or debug the SuperTux game engine.

---

**All code references are cited from the following files:**

- `src/supertux/game_session.cpp`, `src/supertux/game_session.hpp`
- `src/supertux/level.cpp`, `src/supertux/level.hpp`
- `src/supertux/sector.cpp`, `src/supertux/sector.hpp`
- `src/object/player.cpp`, `src/object/player.hpp`
- `src/worldmap/worldmap.cpp`, `src/worldmap/worldmap.hpp`
- `src/worldmap/tux.cpp`

---

# Page: Screen Management

# Screen Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/supertux/command_line_arguments.cpp
- src/supertux/command_line_arguments.hpp
- src/supertux/fadetoblack.hpp
- src/supertux/game_manager.cpp
- src/supertux/game_manager.hpp
- src/supertux/gameconfig.cpp
- src/supertux/gameconfig.hpp
- src/supertux/main.cpp
- src/supertux/main.hpp
- src/supertux/menu/contrib_menu.cpp
- src/supertux/menu/language_menu.cpp
- src/supertux/menu/main_menu.cpp
- src/supertux/menu/main_menu.hpp
- src/supertux/menu/options_menu.cpp
- src/supertux/menu/options_menu.hpp
- src/supertux/menu/profile_menu.cpp
- src/supertux/menu/profile_menu.hpp
- src/supertux/screen_fade.hpp
- src/supertux/screen_manager.cpp
- src/supertux/screen_manager.hpp
- src/supertux/sector_base.cpp
- src/supertux/sector_base.hpp
- src/supertux/shrinkfade.cpp
- src/supertux/shrinkfade.hpp
- src/supertux/world.cpp
- src/supertux/world.hpp
- src/worldmap/worldmap_sector.cpp
- src/worldmap/worldmap_sector.hpp

</details>



The Screen Management system in SuperTux is responsible for handling the different game screens, controlling transitions between them, and managing the overall game flow. This system coordinates how the game moves between different screens such as the title screen, menus, levels, worldmaps, and the editor.

## Overview of Screen Management

The SuperTux screen management architecture is built around a stack-based system that allows convenient navigation between different game states. The system handles screen transitions, input processing, rendering, and lifecycle management of each screen.

Core components of the screen management system include:

- **`ScreenManager`**: Central controller that manages the screen stack and coordinates screen transitions.
- **`Screen`**: Abstract base class for all different screen types (TitleScreen, GameSession, Editor, etc.).
- **`ScreenFade`**: Provides smooth visual transitions when switching between screens.
- **`MenuManager`**: Handles menu navigation and dialog display on top of the screens.

The screen management system is separate from, but closely related to, the Menu System. For information about the menu hierarchy and menu item types, see [Core Components](#2.1).

### Core Concepts

- Screens are stored in a **stack** structure.
- The topmost screen is the active one receiving input, updating logic, and rendering.
- Screen transitions (push/pop) can optionally use fade effects.
- Menus and dialogs are layered above screens via `MenuManager`.

Sources:  
[src/supertux/screen_manager.hpp:40-111](),  
[src/supertux/screen_manager.cpp:47-132]()

---

## Screen Manager Architecture

The main class responsible for managing screens is `ScreenManager`.

```mermaid
classDiagram
    class ScreenManager {
        -vector~Screen~ m_screen_stack
        -ScreenFade m_screen_fade
        +run()
        +push_screen(screen, fade)
        +push_screen(callback, fade)
        +pop_screen(fade)
        +quit(fade)
        -update_gamelogic(float dt_sec)
        -process_events()
        -draw(compositor, fps_stats)
        -handle_screen_switch()
    }

    class Screen {
        <<abstract>>
        +setup()
        +leave()
        +draw(context)
        +update(dt_sec, controller)
        +event(event)
        +get_status() string
    }

    class GameSession {
        -Level m_level
        +restart_level()
        +set_start_point()
    }

    class TitleScreen {
        -Savegame m_savegame
        -bool m_christmas_mode
    }

    class WorldMap {
        -string m_name
        -Savegame m_savegame
    }

    class Editor {
        -Level m_level
        +setup()
    }

    ScreenManager --> "0..*" Screen : manages
    Screen <|-- GameSession : implements
    Screen <|-- TitleScreen : implements
    Screen <|-- WorldMap : implements
    Screen <|-- Editor : implements
```

- The `ScreenManager` owns a vector of pointers to active screens forming the stack.
- Screens implement a common interface (`Screen`) with lifecycle methods: `setup()`, `leave()`, `update()`, `draw()`, and event handling.
- Specialized screens include `GameSession` (gameplay), `TitleScreen` (start menu), `WorldMap` (level/world navigation), and `Editor` (level editing).

Sources:  
[src/supertux/screen_manager.cpp:134-170](),  
[src/supertux/main.cpp:570-647]()

---

## Screen Stack and Flow

The screen stack is a Last-In-First-Out (LIFO) structure controlling screen navigation.

```mermaid
flowchart TB
    subgraph "Screen Stack Operations"
        StackInitial["Initial State\n(TitleScreen)"]
        StackPush["Push New Screen\n(WorldMap)"]
        StackResult["Resulting Stack\n(WorldMap on TitleScreen)"]
        StackPop["Pop Screen\n(Remove WorldMap)"]
        StackBack["Back to Initial\n(TitleScreen)"]
        
        StackInitial --> StackPush
        StackPush --> StackResult
        StackResult --> StackPop
        StackPop --> StackBack
    end

    subgraph "Screen Lifecycle"
        Init["Game Start\nMainLoop"]
        PushScreen["push_screen() - add new screen"]
        Setup["screen->setup() - initialize screen"]
        Leave["screen->leave() - clean up screen"]
        PopScreen["pop_screen() - remove top screen"]
        Quit["quit() - clear screen stack"]
        
        Init --> PushScreen
        PushScreen --> Setup
        Setup --> Leave
        Leave --> PopScreen
        PopScreen --> Quit
    end
```

**Screen pushing:**
1. `ScreenManager::push_screen()` adds a new screen, optionally with a fade transition.
2. The screen's `setup()` method initializes it.
3. The new screen becomes active.

**Screen popping:**
1. `ScreenManager::pop_screen()` removes the current screen, optionally fading.
2. The screen's `leave()` method is called for cleanup.
3. The previous screen in the stack regains control.

Sources:  
[src/supertux/screen_manager.cpp:154-180](),  
[src/supertux/screen_manager.cpp:473-548]()

---

## Screen Transitions

Transitions between screens are optionally handled via `ScreenFade` objects for smooth visual effects.

```mermaid
sequenceDiagram
    participant Client as "Game Code"
    participant SM as "ScreenManager"
    participant Fade as "ScreenFade"
    participant OldScreen as "Current Screen"
    participant NewScreen as "New Screen"
    
    Client->>SM: push_screen(new_screen, fade)
    SM->>Fade: set_screen_fade(fade)
    SM->>SM: queue Action(PUSH_ACTION, new_screen)
    
    loop Each frame during fade
        SM->>Fade: update(dt_sec)
        SM->>Fade: draw(context)
    end
    
    SM->>OldScreen: leave()
    SM->>NewScreen: setup()
    SM->>SM: stack.push(new_screen)
```

- The fade effect is set when pushing or popping screens.
- The screen switch waits until the fade is complete before swapping screens.
- The old screen is "left" and the new screen "setup" after the fade finishes.

Sources:  
[src/supertux/screen_manager.cpp:173-180](),  
[src/supertux/screen_manager.cpp:473-548]()

---

## Main Game Loop

The main loop driving the game is managed by `ScreenManager::run()`. It repeatedly processes events, updates logic, renders frames, and handles screen stack changes.

```mermaid
flowchart TD
    Start["ScreenManager::run()"] --> GameLoop["Main loop - while screens active"]
    GameLoop --> ProcessEvents["process_events() - handle input"]
    ProcessEvents --> UpdateGameLogic["update_gamelogic(dt_sec) - update active screen"]
    UpdateGameLogic --> DrawFrame["draw(compositor) - render active screen"]
    DrawFrame --> HandleScreenSwitch["handle_screen_switch() - execute screen changes"]
    HandleScreenSwitch --> GameLoop
    GameLoop -- "No screens left" --> End["Exit game"]
```

Each iteration consists of:

- Polling and processing SDL events through `process_events()`.
- Updating the currently active screen with `update_gamelogic()`.
- Drawing the screen stack via `draw()`.
- Applying any queued screen push/pop/quit actions in `handle_screen_switch()`.

This structure allows smooth frame-timed updates and consistent game flow.

Sources:  
[src/supertux/screen_manager.cpp:551-661]()

---

## Screen Types

SuperTux defines multiple `Screen` implementations, each representing a unique game state or UI:

| Screen Type   | Description                                         | Purpose                        |
|---------------|-----------------------------------------------------|--------------------------------|
| `TitleScreen` | Main title and demo screen                           | Show game title, intro demos, main menu UI |
| `GameSession` | Active gameplay level                               | Handle player input, physics, and level logic |
| `WorldMap`    | World and level selection map                       | Let the player navigate between levels/world |
| `Editor`      | Level editor                                        | Allow user to create and modify levels |

All screens implement:

- `setup()`: Initialize screen resources and state.
- `leave()`: Clean up before removal.
- `update(dt_sec, controller)`: Update game logic based on elapsed time and input.
- `draw(context)`: Render the screen.
- `event(event)`: Handle SDL input or other events.

Sources:  
[src/supertux/screen_manager.cpp:260-290](),  
[src/supertux/main.cpp:570-647]()

---

## Integration with Menu System

Screen management integrates tightly with the menu system, which manages in-game menus and dialogs that overlay screens.

```mermaid
flowchart TD
    subgraph "Screen Management"
        SM["ScreenManager"]
        Screen["Screen"]
        TS["TitleScreen"]
        GS["GameSession"]
    end
    
    subgraph "Menu System"
        MM["MenuManager"]
        Menu["Menu"]
        MainMenu["MainMenu"]
        OptionsMenu["OptionsMenu"]
        GameMenu["GameMenu"]
    end
    
    SM --> MM : owns
    SM --> Screen : manages
    Screen <-- overlayed by -- MM
    
    MM --> Menu
    Menu <|-- MainMenu
    Menu <|-- OptionsMenu
    Menu <|-- GameMenu
    
    TS --> MainMenu : displays
    GS --> GameMenu : pauses to
```

- `ScreenManager` owns a `MenuManager` instance.
- Menus are drawn and updated above the active `Screen` without replacing it.
- Menus can trigger screen pushes/pops, e.g., starting a new game or quitting.
- Dialog windows are managed as part of the menu system.

Sources:  
[src/supertux/screen_manager.cpp:134-147](),  
[src/supertux/screen_manager.cpp:264-266](),  
[src/gui/menu_manager.cpp:38-66]()

---

## Key Operations and Examples

### Pushing a Screen

To push a new screen onto the stack with an optional fade:

```cpp
auto session = std::make_unique<GameSession>(filename, *m_savegame);
session->set_start_point(sectorname, spawnpointname);
screen_manager->push_screen(std::move(session), std::make_unique<FadeToBlack>(FadeToBlack::FADEOUT, 0.5f));
```

### Popping a Screen

To pop the current screen (returning to previous):

```cpp
screen_manager->pop_screen(std::make_unique<FadeToBlack>(FadeToBlack::FADEOUT, 0.5f));
```

### Quitting the Game

To quit and clear all screens:

```cpp
screen_manager->quit(std::make_unique<FadeToBlack>(FadeToBlack::FADEOUT, 0.25f));
```

Sources:  
[src/supertux/screen_manager.cpp:155-192]()

---

## Common Screen Management Patterns

### Gameplay Flow

```mermaid
sequenceDiagram
    participant TitleScreen
    participant WorldMap
    participant GameSession
    
    TitleScreen->>WorldMap: Player selects world
    WorldMap->>GameSession: Player enters level
    GameSession->>WorldMap: Level completed or exited
    WorldMap->>TitleScreen: Player returns to title screen
```

This flow shows typical user navigation through game states.

### Application Initialization

```mermaid
sequenceDiagram
    participant Main
    participant ScreenManager
    participant TitleScreen
    
    Main->>ScreenManager: instantiate and run()
    ScreenManager->>TitleScreen: push_screen(new TitleScreen())
    TitleScreen->>TitleScreen: setup()
    ScreenManager->>ScreenManager: enter main loop
```

At startup, the `TitleScreen` is pushed onto the stack and initialized.

Sources:  
[src/supertux/main.cpp:645-654](),  
[src/supertux/screen_manager.cpp:648-661]()

---

## Summary

SuperTux's screen management system uses a flexible stack-based architecture to handle game states cleanly. Centralized in `ScreenManager`, screens like gameplay levels, menus, and editors are managed with lifecycle hooks and optional fading transitions.

The main loop controlled by `ScreenManager::run()` processes input, updates, and rendering, ensuring smooth frame progression. Integration with the Menu System overlays menus and dialogs seamlessly on top of screens without disrupting the game flow.

This architecture allows easy extension, effective screen transitions, and a consistent user experience across SuperTux's diverse game modes.

---

**Sources:**

- [src/supertux/screen_manager.hpp:40-111]()
- [src/supertux/screen_manager.cpp:1-209]()
- [src/supertux/main.cpp:560-660]()
- [src/supertux/game_manager.cpp:30-156]()
- [src/supertux/menu/main_menu.cpp:50-160]()
- [src/supertux/menu/options_menu.cpp:1-207]()
- [src/supertux/gameconfig.hpp:28-199]()

---

# Page: Serialization & Utilities

# Serialization & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/math/rect.cpp
- src/math/rect.hpp
- src/math/rectf.cpp
- src/math/rectf.hpp
- src/math/size.cpp
- src/math/size.hpp
- src/math/sizef.cpp
- src/math/sizef.hpp
- src/physfs/ifile_stream.cpp
- src/physfs/ifile_stream.hpp
- src/physfs/ofile_stream.cpp
- src/physfs/ofile_stream.hpp
- src/supertux/globals.cpp
- src/supertux/globals.hpp
- src/util/log.cpp
- src/util/log.hpp
- src/util/reader_collection.cpp
- src/util/reader_collection.hpp
- src/util/reader_document.cpp
- src/util/reader_document.hpp
- src/util/reader_iterator.cpp
- src/util/reader_iterator.hpp
- src/util/reader_mapping.cpp
- src/util/reader_mapping.hpp
- src/util/reader_object.cpp
- src/util/reader_object.hpp
- src/util/writer.cpp
- src/util/writer.hpp

</details>



This page details the serialization mechanisms and various utility components used throughout the SuperTux codebase. It covers the S-expression reader/writer stack for data serialization, the PhysFS virtual filesystem for abstracting file access, the Unique Identifier (UID) system, the logging framework, and fundamental mathematical types and helper functions.

## S-expression Reader/Writer Stack

SuperTux uses S-expressions (Symbolic Expressions) as its primary data serialization format for configuration files, level data, and other game assets. This system provides a flexible and human-readable way to store structured data. The core components for handling S-expressions are `ReaderMapping`, `Writer`, and related classes.

### S-expression Reading

The S-expression reading mechanism is built around `sexp::Value` from the `sexp` library, which represents an S-expression. The `ReaderDocument` class [src/util/reader_document.hpp]() acts as the entry point for parsing S-expression files, providing error handling and context.

`ReaderMapping` [src/util/reader_mapping.hpp]() is a key class for reading structured S-expression data. It is designed to interpret S-expressions that represent key-value mappings, typically in the format `(section (name value) ...)`.

#### `ReaderMapping` Class

The `ReaderMapping` class [src/util/reader_mapping.hpp:32-33]() is constructed with a `ReaderDocument` and a `sexp::Value` representing the S-expression to be parsed. It provides methods to retrieve values of various types (e.g., `bool`, `int`, `float`, `std::string`, `UID`, `std::vector<T>`) by key.

```cpp
// Example of ReaderMapping usage
ReaderMapping mapping(doc, sx); // doc is ReaderDocument, sx is sexp::Value
bool my_bool_value;
if (mapping.get("my-boolean-key", my_bool_value, false)) {
    // Use my_bool_value
}

std::string my_string_value;
if (mapping.get("my-string-key", my_string_value)) {
    // Use my_string_value
}

std::vector<int> my_int_vector;
if (mapping.get("my-int-vector-key", my_int_vector)) {
    // Use my_int_vector
}
```

The `get` methods [src/util/reader_mapping.hpp:43-55]() handle retrieving values and provide optional default values. For string values, `ReaderMapping::get` [src/util/reader_mapping.cpp:115-143]() also supports translatable strings, identified by a `(_ "string")` S-expression, using the `gettext` system.

A specialized `get_compressed` method [src/util/reader_mapping.hpp:57-59]() exists for reading vectors of unsigned integers where negative values act as repeaters for the subsequent value, optimizing storage for repetitive data.

#### S-expression Reading Flow

The process of reading S-expressions typically involves:
1. Opening a file using the PhysFS virtual filesystem (see below).
2. Parsing the file content into a `sexp::Value` using `sexp::read_from_stream`.
3. Creating a `ReaderDocument` to manage the parsed S-expression and provide error context.
4. Using `ReaderMapping` or `ReaderCollection` (for lists of S-expressions) to extract specific data.

```mermaid
graph TD
    A[File Path] --> B{PhysFS::openRead};
    B --> C[std::istream];
    C --> D[sexp::read_from_stream];
    D --> E[sexp::Value];
    E --> F[ReaderDocument::ReaderDocument];
    F --> G[ReaderMapping::ReaderMapping];
    G --> H{ReaderMapping::get(key, value)};
    H --> I[Data Object];
```
**Diagram: S-expression Reading Flow**
Sources: [src/util/reader_mapping.cpp:19](), [src/util/reader_mapping.hpp:39-62]()

### S-expression Writing

The `Writer` class [src/util/writer.hpp]() is responsible for serializing data into S-expression format. It supports writing various data types and managing the S-expression structure (lists, indentation).

#### `Writer` Class

The `Writer` class [src/util/writer.cpp:25-43]() can be initialized with a filename, in which case it creates and manages an `OFileStream` (see PhysFS section), or with an existing `std::ostream`. It maintains an indentation level and a stack of open lists to ensure correct S-expression formatting.

Key methods include:
*   `start_list(const std::string& listname, bool string)` [src/util/writer.cpp:61-72()]: Begins a new S-expression list.
*   `end_list(const std::string& listname)` [src/util/writer.cpp:76-91()]: Closes the most recently opened list.
*   `write(const std::string& name, T value)` [src/util/writer.cpp:94-211()]: Writes a key-value pair. Overloaded for various types including `int`, `float`, `UID`, `bool`, `std::string`, and `std::vector<T>`.
*   `write_comment(const std::string& comment)` [src/util/writer.cpp:55-58()]: Writes a comment line.
*   `write_compressed(const std::string& name, const std::vector<unsigned int>& value)` [src/util/writer.cpp:252-287()]: Writes a vector of unsigned integers using the compressed format (negative repeaters).

```cpp
// Example of Writer usage
Writer writer("output.cfg");
writer.write_comment("This is a sample configuration file");
writer.start_list("config");
writer.write("version", 1);
writer.write("enable-feature", true);
writer.write("player-name", "Tux");
std::vector<int> scores = {100, 200, 150};
writer.write("high-scores", scores);
writer.end_list("config");
```

The `Writer` ensures proper indentation and handles string escaping for S-expression compatibility.

#### S-expression Writing Flow

```mermaid
graph TD
    A[Data Object] --> B{Writer::write(key, value)};
    B --> C{Writer::start_list(name)};
    C --> B;
    C --> D{Writer::end_list(name)};
    D --> E[std::ostream];
    E --> F{PhysFS::openWrite};
    F --> G[File Path];
```
**Diagram: S-expression Writing Flow**
Sources: [src/util/writer.cpp:25-43](), [src/util/writer.cpp:61-91]()

Sources: [src/util/reader_mapping.hpp](), [src/util/reader_mapping.cpp](), [src/util/writer.hpp](), [src/util/writer.cpp]()

## PhysFS Virtual Filesystem

SuperTux uses PhysicsFS (PhysFS) to provide a unified and abstract interface for accessing game assets and user data. PhysFS allows the game to treat multiple directories, archives (like ZIP files), and even memory buffers as a single, hierarchical filesystem. This simplifies asset management, modding, and cross-platform compatibility.

The `physfs` directory in `src/` contains wrapper classes that integrate PhysFS with C++ standard streams (`std::istream` and `std::ostream`).

*   `IFileStream` [src/physfs/ifile_stream.hpp]() and `OFileStream` [src/physfs/ofile_stream.hpp]() are custom `std::istream` and `std::ostream` implementations, respectively, that operate on PhysFS file handles.
*   `IFileStreambuf` and `OFileStreambuf` are the underlying `std::streambuf` implementations that perform the actual read/write operations using PhysFS APIs.

When the game needs to read or write a file, it typically uses `IFileStream` or `OFileStream` with a path relative to the PhysFS mounted directories. This allows the game to transparently access files whether they are in a data directory, a ZIP archive, or a user's save directory.

```cpp
// Example of using IFileStream
#include "physfs/ifile_stream.hpp"
#include <string>
#include <iostream>

void read_file(const std::string& filename) {
    IFileStream file_stream(filename); // Opens file via PhysFS
    if (file_stream.is_open()) {
        std::string line;
        while (std::getline(file_stream, line)) {
            std::cout << line << std::endl;
        }
    } else {
        std::cerr << "Failed to open file: " << filename << std::endl;
    }
}
```
The `OFileStream` constructor [src/physfs/ofile_stream.cpp:21-25]() takes a filename and initializes an `OFileStreambuf` to handle the output. Similarly, `IFileStream` [src/physfs/ifile_stream.cpp:21-25]() uses an `IFileStreambuf`.

Sources: [src/physfs/ifile_stream.hpp](), [src/physfs/ifile_stream.cpp](), [src/physfs/ofile_stream.hpp](), [src/physfs/ofile_stream.cpp]()

## Unique Identifier (UID) System

The `UID` class [src/util/uid.hpp]() provides a simple mechanism for generating and managing unique identifiers within the game. A `UID` is essentially a `uint32_t` wrapper.

The primary use case for `UID`s is to uniquely identify game objects or resources, especially during serialization and deserialization. When an object is serialized, its `UID` is stored. Upon deserialization, the `UID` can be used to reference the object.

The `ReaderMapping` class [src/util/reader_mapping.hpp:46]() includes a `get` overload for `UID`, allowing `UID`s to be read directly from S-expressions. The `Writer` class [src/util/writer.cpp:108-112]() also provides a `write` overload for `UID`s.

Sources: [src/util/uid.hpp](), [src/util/reader_mapping.hpp:46](), [src/util/writer.cpp:108-112]()

## Logging

SuperTux incorporates a flexible logging system to output debug, informational, warning, and fatal messages. This system allows developers to control the verbosity of output and direct logs to different destinations.

The logging system is defined in `src/util/log.hpp` and implemented in `src/util/log.cpp`.

### Log Levels

The `LogLevel` enum [src/util/log.hpp:21]() defines the severity of log messages:
*   `LOG_NONE`: No logging.
*   `LOG_FATAL`: Critical errors that prevent the application from continuing.
*   `LOG_WARNING`: Potential issues that don't stop execution but should be addressed.
*   `LOG_INFO`: General information about the application's state or progress.
*   `LOG_DEBUG`: Detailed information useful for debugging.

The global variable `g_log_level` [src/util/log.hpp:22]() controls the minimum severity level for messages to be output.

### Logging Macros

Convenience macros are provided for logging at different levels:
*   `log_debug` [src/util/log.hpp:26]()
*   `log_info` [src/util/log.hpp:29]()
*   `log_warning` [src/util/log.hpp:32]()
*   `log_fatal` [src/util/log.hpp:35]()

These macros automatically include the filename and line number where the log message originated. For example:
```cpp
log_debug << "Player position: " << player.get_position() << std::endl;
log_warning << "Failed to load texture: " << filename << std::endl;
```

### Output Destinations

Log messages are typically directed to `std::cerr` [src/util/log.cpp:111](). On Android, logs are routed to `__android_log_print` [src/util/log.cpp:90]() for integration with `logcat`.

The `get_logging_instance` function [src/util/log.cpp:103-113]() determines the output stream. If a `ConsoleBuffer` is active and `use_console_buffer` is true, output is directed to the in-game console. Otherwise, it goes to `std::cerr` or Android's `logcat`.

If `g_config->developer_mode` is enabled and a warning or fatal error occurs, the in-game console is automatically opened [src/util/log.cpp:133-136](), [src/util/log.cpp:142-145]().

### Tinygettext Callbacks

The logging system also provides callback functions (`log_info_callback`, `log_warning_callback`, `log_error_callback`) [src/util/log.cpp:149-166]() that can be registered with the `tinygettext` library to log messages related to internationalization. These are controlled by the `g_log_tinygettext` flag [src/util/log.hpp:23]().

Sources: [src/util/log.hpp](), [src/util/log.cpp](), [src/supertux/globals.hpp:29](), [src/supertux/globals.cpp:19]()

## Math Types and Other Utilities

The `src/math` directory contains fundamental mathematical structures used throughout the game, such as vectors, sizes, and rectangles. These types are crucial for representing positions, dimensions, and bounding boxes.

### `Rect` and `Rectf`

SuperTux uses two primary rectangle classes:
*   `Rect` [src/math/rect.hpp]() for integer-based rectangles.
*   `Rectf` [src/math/rectf.hpp]() for floating-point rectangles.

Both classes provide similar functionalities, including:
*   Constructors from coordinates, position and size, or SDL rectangle types [src/math/rect.hpp:57-76](), [src/math/rectf.hpp:50-69]().
*   Accessors for `left`, `top`, `right`, `bottom`, `width`, `height` [src/math/rect.hpp:100-107](), [src/math/rectf.hpp:79-91]().
*   Methods for checking if a point or another rectangle is contained within [src/math/rect.hpp:88-98](), [src/math/rectf.hpp:118-121]().
*   Methods for moving (`moved`) [src/math/rect.hpp:129-135](), growing (`grown`) [src/math/rect.hpp:137-143](), and checking for overlap (`overlaps`) [src/math/rectf.hpp:123-130]().
*   Conversion methods between `Rect` and `Rectf` [src/math/rect.hpp:145](), [src/math/rectf.hpp:188]().
*   Conversion to `SDL_Rect` and `SDL_FRect` [src/math/rect.hpp:146-149](), [src/math/rectf.hpp:190-193]().

The `Rectf` class also includes methods for calculating distances between points or other rectangles, optionally using an `AnchorPoint` [src/math/rectf.hpp:132-144]().

```mermaid
classDiagram
    class Rect {
        +int left
        +int top
        +int right
        +int bottom
        +Rect(int, int, int, int)
        +Rect(int, int, const Size&)
        +Rect(const SDL_Rect&)
        +bool contains(int, int) const
        +bool contains(const Rect&) const
        +int get_width() const
        +int get_height() const
        +Rect moved(int, int) const
        +Rect grown(int) const
        +Rectf to_rectf() const
        +SDL_Rect to_sdl() const
    }

    class Rectf {
        -Vector m_p1
        -Sizef m_size
        +Rectf(float, float, float, float)
        +Rectf(const Vector&, const Sizef&)
        +Rectf(const SDL_FRect&)
        +Rectf(const Rect&)
        +float get_left() const
        +float get_right() const
        +float get_top() const
        +float get_bottom() const
        +float get_width() const
        +float get_height() const
        +void move(const Vector&)
        +Rectf grown(float) const
        +Rectf grown(const Vector&) const
        +bool contains(const Vector&) const
        +bool overlaps(const Rectf&) const
        +Rect to_rect() const
        +SDL_FRect to_sdl() const
    }

    Rect -- Rectf : converts to
    Rectf -- Rect : converts to
```
**Diagram: Rect and Rectf Class Relationship**
Sources: [src/math/rect.hpp](), [src/math/rectf.hpp](), [src/math/rect.cpp](), [src/math/rectf.cpp]()

### `Size` and `Sizef`

Similar to rectangles, there are integer and floating-point versions for dimensions:
*   `Size` [src/math/size.hpp]() for integer width and height.
*   `Sizef` [src/math/sizef.hpp]() for floating-point width and height.

These classes are used to represent the dimensions of objects, textures, or screen areas.

### `Vector`

The `Vector` class [src/math/vector.hpp]() (not explicitly shown in provided files but implied by `Rectf`'s usage of `m_p1`) is a fundamental type for 2D coordinates and displacements, typically using floating-point numbers. It's often based on `glm::vec2`.

Sources: [src/math/rect.hpp](), [src/math/rect.cpp](), [src/math/rectf.hpp](), [src/math/rectf.cpp](), [src/math/size.hpp](), [src/math/sizef.hpp]()

---

# Page: Gameplay Systems

# Gameplay Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/badguy/badguy.cpp
- src/badguy/badguy.hpp
- src/badguy/bouncing_snowball.cpp
- src/badguy/bouncing_snowball.hpp
- src/badguy/dispenser.cpp
- src/badguy/dispenser.hpp
- src/badguy/goldbomb.hpp
- src/badguy/kamikazesnowball.cpp
- src/badguy/kamikazesnowball.hpp
- src/badguy/mole.cpp
- src/badguy/mole.hpp
- src/badguy/mrbomb.cpp
- src/badguy/mrbomb.hpp
- src/badguy/mriceblock.cpp
- src/badguy/mriceblock.hpp
- src/badguy/mrtree.cpp
- src/badguy/mrtree.hpp
- src/badguy/smartball.cpp
- src/badguy/smartball.hpp
- src/badguy/smartblock.hpp
- src/badguy/snail.cpp
- src/badguy/snail.hpp
- src/badguy/stumpy.cpp
- src/badguy/stumpy.hpp
- src/badguy/toad.cpp
- src/badguy/toad.hpp
- src/badguy/walking_badguy.cpp
- src/badguy/walking_badguy.hpp
- src/math/aatriangle.hpp
- src/object/player.cpp
- src/object/player.hpp
- src/supertux/direction.cpp
- src/supertux/direction.hpp
- src/supertux/game_session.cpp
- src/supertux/game_session.hpp
- src/supertux/levelintro.cpp
- src/supertux/levelintro.hpp
- src/supertux/levelset_screen.cpp
- src/supertux/levelset_screen.hpp
- src/supertux/savegame.cpp
- src/supertux/savegame.hpp
- src/supertux/title_screen.cpp
- src/supertux/title_screen.hpp
- src/worldmap/tux.cpp
- src/worldmap/tux.hpp
- src/worldmap/worldmap.cpp
- src/worldmap/worldmap.hpp
- src/worldmap/worldmap_state.cpp
- src/worldmap/worldmap_state.hpp

</details>



This document provides an overview of the core gameplay mechanics and systems in SuperTux. It covers how the player, enemies, objects, and the game world interact to create the gameplay experience. For information about the rendering system that displays these gameplay elements, see [Rendering System](#4).

## Core Gameplay Components

At the heart of SuperTux are several key components that work together to create the gameplay experience. The following diagram illustrates the relationship between these components:

```mermaid
graph TD
    subgraph "Game Session"
        GameSession["GameSession\n(Level Controller)"]
        Level["Level\n(Container)"]
        Statistics["Statistics\n(Score, Coins, etc.)"]
    end

    subgraph "Game World"
        Sector["Sector\n(Game Objects Container)"]
        Player["Player\n(Tux)"]
        BadGuy["BadGuys\n(Enemies)"]
        Blocks["Blocks\n(Interactive Objects)"]
        Portable["Portable Items"]
        TileMap["TileMap\n(Level Geometry)"]
    end

    subgraph "Worldmap"
        WorldMap["WorldMap\n(Level Selection)"]
        Tux["Tux\n(WorldMap Avatar)"]
        LevelTile["LevelTile\n(Level Entry Points)"]
    end

    GameSession --> Level
    Level --> Sector
    GameSession --> Statistics
    
    Sector --> Player
    Sector --> BadGuy
    Sector --> Blocks
    Sector --> TileMap
    Sector --> Portable
    
    Player --> Portable
    
    WorldMap --> Tux
    WorldMap --> LevelTile
    
    GameSession <--> WorldMap
```

Sources:
- [src/supertux/game_session.cpp:60-170]()
- [src/supertux/sector.cpp:63-170]()
- [src/worldmap/worldmap.cpp:49-170]()
- [src/object/player.cpp:159-271]()

## Player System

The player controls Tux, the main character of the game. Tux has various abilities and states that allow interaction with the game world. For details, see [Player System](#3.1).

### Player States and Movement

The `Player` class handles movement, collision with other objects, and various states like walking, jumping, ducking, swimming, and more. Tux's movement is governed by physics properties like velocity, acceleration, and gravity, defined by constants such as `WALK_ACCELERATION_X`, `MAX_RUN_XM`, and `JUMP_EARLY_APEX_FACTOR` [src/object/player.cpp:73-116]().

```mermaid
stateDiagram-v2
    [*] --> Standing
    
    Standing --> Walking: Press direction key
    Standing --> Jumping: Press jump
    Standing --> Ducking: Press down
    Standing --> Swimming: Enter water
    
    Walking --> Standing: Release direction key
    Walking --> Running: Hold run key
    Walking --> Jumping: Press jump
    Walking --> Sliding: Press down while moving
    
    Running --> Walking: Release run key
    Running --> Jumping: Press jump
    
    Jumping --> Falling: Apex of jump
    Jumping --> Backflipping: Press jump while moving backwards
    
    Falling --> Standing: Hit ground
    
    Ducking --> Standing: Release down
    
    Backflipping --> Falling: Animation complete
    
    Swimming --> Standing: Exit water
    Swimming --> WaterJumping: Press jump in water
    
    WaterJumping --> Swimming: Re-enter water
    WaterJumping --> Falling: Exit water
    
    Sliding --> Standing: Release down or stop moving
```

Sources:
- [src/object/player.cpp:380-956]()
- [src/object/player.hpp:56-116]()
- [src/object/player.cpp:1026-1135]()

### Bonus System

Tux can collect various power-ups or bonuses that grant special abilities:

| Bonus Type | Ability | Action |
|---|---|---|
| `BONUS_NONE` | Basic small Tux | Basic jump |
| `BONUS_GROWUP` | Big Tux | Higher jump |
| `BONUS_FIRE` | Fire Tux | Shoot fireballs |
| `BONUS_ICE` | Ice Tux | Shoot ice blocks |
| `BONUS_AIR` | Air Tux | Float/glide |
| `BONUS_EARTH` | Earth Tux | Stone form |

Tux's bonus state affects collision box size, available actions, and interaction with enemies. The `Player::set_bonus()` and `Player::add_bonus()` methods manage these states [src/object/player.hpp:177-181]().

Sources:
- [src/object/player.cpp:160-208]()
- [src/supertux/player_status.hpp]()

### Player Interaction with the Environment

```mermaid
flowchart LR
    Player["Player"] -- "hit()" --> BonusBlock["BonusBlock"]
    Player -- "collision()" --> BadGuy["BadGuy"]
    Player -- "collision_solid()" --> TileMap["TileMap"]
    Player -- "grab_object()" --> Portable["Portable"]
    
    BonusBlock -- "try_open()" --> Player
    BonusBlock -- "spawn item" --> PowerUp["PowerUp"]
    PowerUp -- "collision()" --> Player
    
    BadGuy -- "kill_fall()" --> BadGuy
    BadGuy -- "kill()" --> Player
```

Sources:
- [src/object/player.cpp:280-332]()
- [src/object/bonus_block.cpp:294-584]()
- [src/badguy/badguy.cpp:452-520]()

## Enemy System

SuperTux features various enemies (BadGuys) with different behaviors and abilities. For details, see [Enemies & BadGuys](#3.2).

### BadGuy Base Class

The `BadGuy` class is the base for all enemies in the game. It handles:
- Common behavior like movement
- Collision with players and other objects
- States (active, inactive, frozen, squished, etc.)
- Reactions to player attacks

```mermaid
classDiagram
    MovingSprite <|-- BadGuy
    BadGuy <|-- WalkingBadGuy
    BadGuy <|-- Dispenser
    WalkingBadGuy <|-- MrIceBlock
    WalkingBadGuy <|-- Snowball
    WalkingBadGuy <|-- MrBomb
    
    class BadGuy {
        -State m_state
        -Direction m_dir
        -bool m_frozen
        -bool m_ignited
        -bool m_on_ground_flag
        +collision(Player&) HitResponse
        +kill_fall() void
        +kill_squished() bool
        +freeze() void
        +unfreeze() void
        +ignite() void
    }
    
    class WalkingBadGuy {
        -float walk_speed
        -bool m_max_drop_height_timer
        +active_update() void
        +collision_solid() void
    }
    
    class Dispenser {
        -std::vector<std::unique_ptr<GameObject>> m_objects
        -float m_cycle
        -bool m_random
        +launch_object() void
        +notify_dead() void
    }
```

Sources:
- [src/badguy/badguy.cpp:50-181]()
- [src/badguy/badguy.cpp:189-387]()
- [src/badguy/dispenser.cpp:34-167]()

### Enemy States

`BadGuy` objects can exist in various states which determine their behavior, such as `STATE_INIT`, `STATE_ACTIVE`, `STATE_SQUISHED`, `STATE_FALLING`, `STATE_BURNING`, and `FROZEN` [src/badguy/badguy.cpp:89-90]().

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT
    
    STATE_INIT --> STATE_INACTIVE
    STATE_INACTIVE --> STATE_ACTIVE: Player proximity
    STATE_ACTIVE --> STATE_INACTIVE: Player far away
    
    STATE_ACTIVE --> STATE_SQUISHED: Player jump on top
    STATE_ACTIVE --> STATE_FALLING: Falls off ledge
    STATE_ACTIVE --> STATE_BURNING: Hit by fireball
    STATE_ACTIVE --> STATE_GEAR: Special death
    
    STATE_SQUISHED --> [*]: Timer expires
    STATE_FALLING --> [*]: Off-screen
    STATE_BURNING --> [*]: Animation done
    STATE_GEAR --> [*]: Timer expires
    
    STATE_ACTIVE --> FROZEN: Hit by iceball
    FROZEN --> STATE_MELTING: Hit by fireball
    STATE_MELTING --> [*]: Animation done
```

Sources:
- [src/badguy/badguy.cpp:745-784]()
- [src/badguy/badguy.cpp:280-363]()

### Enemy Spawning System

Enemies can be spawned by `Dispenser` objects, which act as generators for `BadGuy` instances [src/badguy/dispenser.cpp:17-18]().

- **Dispenser Types**: 
  - Canon: Shoots enemies horizontally
  - Dropper: Drops enemies from above
  - Point: Invisible spawn point
  - Granito: Aesthetic variant

Dispensers can limit the number of simultaneously active `BadGuy` objects they produce and spawn enemies at regular intervals using `m_dispense_timer` [src/badguy/dispenser.cpp:39-40]().

Sources:
- [src/badguy/dispenser.cpp:175-294]()
- [src/badguy/dispenser.hpp:80-118]()

## Object Interaction System

Objects in SuperTux interact through a collision system that handles detection and response. For details, see [Collision System](#3.3) and [Interactive Objects](#3.4).

### Collision System

The collision system is responsible for detecting overlaps between `MovingObject` instances and `Tile` objects, and resolving these interactions.

```mermaid
flowchart TD
    subgraph "Collision Detection"
        CS["CollisionSystem"]
        CO["CollisionObject"]
        CH["CollisionHit"]
    end
    
    subgraph "Collision Response"
        HR["HitResponse\n(ABORT_MOVE, FORCE_MOVE, CONTINUE_MOVE)"]
        MO["MovingObject"]
        P["Player"]
        BG["BadGuy"]
        B["Block"]
    end
    
    CS -- "manages" --> CO
    CO -- "belongs to" --> MO
    CS -- "generates" --> CH
    MO -- "receives" --> CH
    MO -- "returns" --> HR
    
    MO <|-- P
    MO <|-- BG
    MO <|-- B
```

Sources:
- [src/collision/collision_system.cpp]()
- [src/supertux/sector.cpp:522-564]()

### Block System

Blocks are interactive objects that react to player actions.

- **BonusBlock**: Contains items or power-ups that appear when hit
- **Brick**: Can be broken by big Tux or certain enemies
- **InfoBlock**: Displays information when hit

```mermaid
classDiagram
    MovingSprite <|-- Block
    Block <|-- BonusBlock
    Block <|-- Brick
    Block <|-- InfoBlock
    
    class Block {
        -bool m_bouncing
        -bool m_breaking
        -float m_bounce_offset
        +hit(Player&) HitResponse
        +start_bounce() void
        +break_me() void
    }
    
    class BonusBlock {
        -Content m_contents
        -int m_hit_counter
        -std::string m_script
        +try_open(Player*) void
        +raise_growup_bonus() void
    }
    
    class Brick {
        -bool m_breakable
        +try_break(Player*) void
    }
    
    class InfoBlock {
        -std::string m_message
        +show_message() void
    }
```

Sources:
- [src/object/block.cpp:39-210]()
- [src/object/bonus_block.cpp:64-293]()
- [src/object/brick.cpp]()
- [src/object/infoblock.cpp]()

## Level Structure

Levels in SuperTux are organized into sectors, which contain all game objects. For details, see [World & Level Structure](#3.5).

### Sector

A `Sector` is a container for all game objects in a level. It handles:
- Object updates and interactions
- Collision detection
- Camera control
- Music and sound

```mermaid
flowchart TB
    Level["Level"] --> Sector["Sector"]
    
    Sector --> CollisionSystem["CollisionSystem"]
    Sector --> Camera["Camera"]
    Sector --> GameObjects["GameObjects"]
    
    GameObjects --> Player["Player"]
    GameObjects --> BadGuys["BadGuys"]
    GameObjects --> TileMaps["TileMaps"]
    GameObjects --> Objects["Interactive Objects"]
    
    CollisionSystem -- "checks" --> Player
    CollisionSystem -- "checks" --> BadGuys
    CollisionSystem -- "checks" --> TileMaps
    CollisionSystem -- "checks" --> Objects
```

Sources:
- [src/supertux/sector.cpp:63-170]()
- [src/supertux/sector.cpp:197-237]()
- [src/supertux/sector.hpp:77-207]()

### GameSession

The `GameSession` manages the active level and handles:
- Level loading and initialization
- Player respawning via `respawn()` or `respawn_with_fade()` [src/supertux/game_session.hpp:95-100]()
- Transitions between sectors
- End-of-level sequences
- Pause functionality

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    Initialize --> Active: Level loaded
    Active --> Paused: Press ESC
    Paused --> Active: Press ESC again
    
    Active --> SectorTransition: Enter door/pipe
    SectorTransition --> Active: New sector loaded
    
    Active --> EndSequence: Reach goal
    EndSequence --> [*]: Sequence complete
    
    Active --> PlayerDead: Player dies
    PlayerDead --> Active: Player respawns
    PlayerDead --> [*]: Game over
```

Sources:
- [src/supertux/game_session.cpp:60-180]()
- [src/supertux/game_session.cpp:474-520]()
- [src/supertux/game_session.cpp:558-600]()

## World Navigation

### Worldmap System

The worldmap provides navigation between levels. For details, see [World & Level Structure](#3.5). The `WorldMap` class manages sectors, level tiles, and the player's avatar (`worldmap::Tux`) [src/worldmap/worldmap.hpp:34-36]().

```mermaid
flowchart TD
    WorldMap["WorldMap"] --> WorldMapSectors["WorldMapSectors"]
    WorldMap --> Tux["Tux\n(Player Avatar)"]
    WorldMap --> LevelTiles["LevelTiles\n(Level Entry Points)"]
    WorldMap --> SpecialTiles["SpecialTiles\n(Teleporters, etc.)"]
    WorldMap --> SpriteChanges["SpriteChanges\n(Visual Tile Effects)"]
    
    Tux -- "moves on" --> Path["Path Tiles"]
    Tux -- "enters" --> LevelTiles
    LevelTiles -- "launches" --> GameSession["GameSession"]
    
    GameSession -- "returns to" --> WorldMap
```

Sources:
- [src/worldmap/worldmap.cpp:49-170]()
- [src/worldmap/tux.cpp:42-171]()
- [src/worldmap/worldmap.hpp:33-133]()

## Game Progress and Statistics

SuperTux tracks player progress through various statistics.

- **Coins collected**: Used for extra lives and unlocking special areas
- **Secrets found**: Hidden areas and bonus rooms
- **Enemies defeated**: Track of how many enemies player has defeated
- **Time taken**: How long the player took to complete a level

These statistics are managed by the `Statistics` class and persisted in the `Savegame` [src/supertux/game_session.hpp:199-200]().

```mermaid
flowchart LR
    Player["Player"] -- "collects" --> Coins["Coins"]
    Player -- "finds" --> Secrets["Secrets"]
    Player -- "defeats" --> Badguys["Badguys"]
    
    Coins --> PlayerStatus["PlayerStatus"]
    Secrets --> Statistics["Statistics"]
    Badguys --> Statistics
    
    Statistics -- "tracked in" --> Level["Level"]
    PlayerStatus -- "persisted in" --> Savegame["Savegame"]
    
    Statistics -- "displayed on" --> LevelIntro["LevelIntro"]
    Statistics -- "evaluated for" --> EndSequence["EndSequence"]
```

Sources:
- [src/supertux/statistics.cpp:44-100]()
- [src/supertux/level.cpp:39-112]()
- [src/supertux/levelintro.cpp]()

## Title Screen and Menus

The title screen serves as the entry point to the game and provides access to various game modes.

```mermaid
flowchart TD
    TitleScreen["TitleScreen"] --> MainMenu["Main Menu"]
    TitleScreen --> TitleLevel["Title Level\n(Playable Demo)"]
    
    MainMenu -- "starts" --> WorldMap["World Selection"]
    MainMenu -- "loads" --> SavedGame["Saved Game"]
    MainMenu -- "opens" --> Options["Options Menu"]
    MainMenu -- "opens" --> Addons["Add-ons Menu"]
    
    WorldMap -- "starts" --> GameSession["GameSession"]
    SavedGame -- "loads" --> WorldMap
    
    GameSession -- "returns to" --> WorldMap
    WorldMap -- "returns to" --> MainMenu
```

The `TitleScreen` class manages the display of the title level and transitions to the main menu [src/supertux/title_screen.cpp:49-99](). It can load a custom title level based on the last played world [src/supertux/title_screen.cpp:106-157]().

Sources:
- [src/supertux/title_screen.cpp:48-146]()
- [src/supertux/game_session.cpp:283-326]()

## Conclusion

The gameplay systems in SuperTux work together to create a cohesive platform game experience. The player controls Tux through levels filled with enemies and obstacles, collecting power-ups and coins along the way. The worldmap provides navigation between levels, and the game tracks player progress through statistics.

Each system is designed to be modular and extensible, allowing for the addition of new features and content without major changes to the underlying architecture.

---

# Page: Player System

# Player System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/objects/lightmap_light/lightmap_light-large.png
- data/images/objects/lightmap_light/lightmap_light-large.sprite
- src/object/bullet.cpp
- src/object/bullet.hpp
- src/object/explosion.cpp
- src/object/explosion.hpp
- src/object/flower.cpp
- src/object/flower.hpp
- src/object/growup.cpp
- src/object/growup.hpp
- src/object/key.cpp
- src/object/key.hpp
- src/object/player.cpp
- src/object/player.hpp
- src/object/powerup.cpp
- src/object/powerup.hpp
- src/object/sprite_particle.cpp
- src/object/sprite_particle.hpp
- src/object/star.cpp
- src/object/star.hpp
- src/object/weak_block.cpp
- src/object/weak_block.hpp
- src/supertux/game_session.cpp
- src/supertux/game_session.hpp
- src/supertux/levelintro.cpp
- src/supertux/levelintro.hpp
- src/supertux/levelset_screen.cpp
- src/supertux/levelset_screen.hpp
- src/supertux/player_status.cpp
- src/supertux/player_status.hpp
- src/supertux/player_status_hud.cpp
- src/supertux/player_status_hud.hpp
- src/supertux/savegame.cpp
- src/supertux/savegame.hpp
- src/supertux/statistics.cpp
- src/supertux/statistics.hpp
- src/supertux/title_screen.cpp
- src/supertux/title_screen.hpp
- src/worldmap/tux.cpp
- src/worldmap/tux.hpp
- src/worldmap/worldmap.cpp
- src/worldmap/worldmap.hpp
- src/worldmap/worldmap_state.cpp
- src/worldmap/worldmap_state.hpp

</details>



The Player System in SuperTux handles all aspects of controlling and managing the main playable character (Tux) and additional players in multiplayer mode. This document describes the implementation, states, physics, and interactions of the player character within the game world.

For information about enemies that interact with the player, see [Enemies & BadGuys](#3.2). For details on collision handling, see [Collision System](#3.3).

## Player Architecture Overview

The player system is centered around the `Player` class which inherits from `MovingObject`. The Player class manages states, physics, animations, and interactions with the game world.

```mermaid
classDiagram
    direction LR
    
    class MovingObject {
        +Physic m_physic
        +Rectf m_col.m_bbox
        +Vector get_pos()
        +collision_solid()
        +collision()
    }
    
    class Player {
        -PlayerStatus& m_player_status
        -int m_id
        -Direction m_dir
        -bool m_duck
        -bool m_swimming
        -bool m_sliding
        -bool m_dead
        -bool m_dying
        -SpritePtr m_sprite
        -const Controller* m_controller
        +update(float dt_sec)
        +draw(DrawingContext&)
        +handle_input()
        +add_bonus(BonusType)
    }
    
    class PlayerStatus {
        +int coins
        +std::vector~BonusType~ bonus
        +std::vector~std::string~ m_item_pockets
        +add_coins(int count)
        +get_bonus()
    }
    
    class Physic {
        -Vector m_velocity
        -Vector m_acceleration
        +set_velocity_x(float vx)
        +set_velocity_y(float vy)
        +get_movement(float dt_sec)
    }
    
    MovingObject <|-- Player
    Player o-- PlayerStatus
    Player o-- Physic
```
Sources: [src/object/player.hpp:50-662](), [src/object/player.cpp:160-193]()

The Player class is instantiated in Sectors, which are containers for game objects within a Level. A GameSession manages the overall game flow including player deaths and respawns.

```mermaid
graph TD
    subgraph "Game Structure"
        GameSession["GameSession\n(Controls gameplay)"] --> Level["Level\n(Contains sectors)"]
        Level --> Sector["Sector\n(Contains game objects)"]
        Sector --> Player["Player\n(Tux)"]
        Sector --> OtherObjects["Other GameObjects\n(Tiles, Badguys, etc.)"]
    end
    
    subgraph "Player Components"
        Player --> Controller["Controller\n(Input handling)"]
        Player --> PlayerStatus["PlayerStatus\n(Coins, lives, etc.)"]
        Player --> PlayerSprite["Sprite\n(Visual representation)"]
        Player --> PlayerPhysic["Physic\n(Movement & physics)"]
    end
    
    Player -- "Collides with" --> OtherObjects
    GameSession -- "Manages respawn" --> Player
```
Sources: [src/supertux/game_session.cpp:65-178](), [src/supertux/game_session.hpp:51-53](), [src/object/player.cpp:160-165]()

## Player States

The player can exist in various states that affect behavior and visual appearance. These states are not implemented as an explicit state machine but rather as a collection of boolean flags and timers.

```mermaid
stateDiagram-v2
    [*] --> Standing
    
    Standing --> Walking: Input left/right
    Walking --> Standing: No input
    Standing --> Jumping: Press jump
    Walking --> Jumping: Press jump
    Jumping --> Falling: Apex reached
    Falling --> Standing: Hit ground
    
    Standing --> Ducking: Press down
    Ducking --> Standing: Release down
    
    Standing --> Swimming: Enter water
    Walking --> Swimming: Enter water
    Falling --> Swimming: Enter water
    Swimming --> WaterJump: Press jump
    WaterJump --> Falling: Exit water
    
    Standing --> Sliding: Press down + slope
    Sliding --> Slidejumping: Press jump
    Slidejumping --> Falling: Jump apex
    
    note right of Swimming
        Swimming has specialized
        movement controls and physics
    end note
```
Key state flags in Player class:
- `m_duck` - Ducking state
- `m_dead`, `m_dying` - Death states
- `m_swimming` - Swimming state
- `m_sliding` - Sliding state
- `m_slidejumping` - Slide jumping state
- `m_backflipping` - Backflipping state
- `m_stone` - Stone transformation state
Sources: [src/object/player.cpp:166-182](), [src/object/player.hpp:168-182]()

## Input Handling

Player input is handled through a Controller interface, allowing for different input sources (keyboard, gamepad, or scripted control).

```mermaid
graph TD
    subgraph "Input System"
        InputManager["InputManager"] --> Controller["Controller interface"]
        Controller --> CodeController["CodeController\n(Scripting)"]
        Controller --> KeyboardController["Keyboard/Gamepad\nController"]
        
        Player -- "references" --> Controller
    end
    
    subgraph "Input Processing"
        Player -- "calls" --> HandleInput["handle_input()"]
        HandleInput --> HandleHorizontalInput["handle_horizontal_input()"]
        HandleInput --> HandleVerticalInput["handle_vertical_input()"]
        HandleInput -- "state dependent" --> HandleInputSwimming["handle_input_swimming()"]
        HandleInput -- "state dependent" --> HandleInputClimbing["handle_input_climbing()"]
    end
```
The input handling flow:
1. `Player::update()` calls `handle_input()` [src/object/player.cpp:632-686]()
2. `handle_input()` selects appropriate sub-handler based on state [src/object/player.cpp:1159-1342]()
3. State-specific handlers modify physics and player state
Sources: [src/object/player.cpp:632-686](), [src/object/player.cpp:1159-1342]()

## Physics and Movement

The player's movement is controlled by a physics system that handles velocity, acceleration, gravity, and friction. Different states like swimming or sliding modify these physics values.

### Basic Movement Constants

| State | Max Speed | Acceleration | Friction Multiplier |
|-------|-----------|--------------|---------------------|
| Walking | 230 px/s | 300 px/s² | 1.5 |
| Running | 320 px/s | 400 px/s² | 1.5 |
| Ice | Same as above | 0.25× normal | 0.1 |
| Swimming | 300 px/s | 15 px/s² (to boost) | - |
| Swimming boost | 600 px/s | - | - |
| Sliding | 700 px/s | 1000-1100 px/s² | - |
Sources: [src/object/player.cpp:73-153]()

### Physics Processing Flow

```mermaid
flowchart TD
    Update["update(float dt_sec)"] --> HandleInput["handle_input()"]
    HandleInput --> ModifyPhysics["Modify physic velocity/acceleration"]
    ModifyPhysics --> ApplyFriction["apply_friction()"]
    Update --> CalculateMovement["Calculate movement\nm_physic.get_movement(dt_sec)"]
    CalculateMovement --> SetCollisionMovement["Set collision movement\nm_col.set_movement()"]
    SetCollisionMovement --> CollisionSystem["Collision System processes\nmovement and collisions"]
    CollisionSystem --> HandleCollisionCallbacks["Handle collision callbacks"]
    HandleCollisionCallbacks -- "If hit" --> CollisionSolid["collision_solid()"]
    HandleCollisionCallbacks -- "If hit" --> Collision["collision()"]
```
Sources: [src/object/player.cpp:380-957]()

## Power-ups and Abilities

The player can collect various power-ups that change their abilities and appearance. Power-ups are managed through the bonus system.

### Bonus Types

| Bonus | Effect | Ability |
|-------|--------|---------|
| `BONUS_NONE` | Small Tux | Basic movement only |
| `BONUS_GROWUP` | Big Tux | Can break certain blocks |
| `BONUS_FIRE` | Fire Tux | Can shoot fireballs |
| `BONUS_ICE` | Ice Tux | Can shoot ice balls |
| `BONUS_AIR` | Air Tux | Can glide and fly |
| `BONUS_EARTH` | Earth Tux | Stone transformation abilities |

```mermaid
graph TD
    subgraph "Bonus/Power-up System"
        AddBonus["add_bonus(BonusType)"] --> CheckIfBetter["Check if new bonus\nis better than current"]
        CheckIfBetter -- "Yes" --> SetBonus["set_bonus(BonusType)"]
        CheckIfBetter -- "No" --> KeepCurrent["Keep current bonus"]
        
        SetBonus --> AdjustHeight["adjust_height()\nChange collision box"]
        SetBonus --> SetGrowing["Set m_growing = true"]
        SetGrowing --> GrowAnimation["Play grow animation"]
    end
```
Sources: [src/object/player.hpp:171-178](), [src/object/powerup.cpp:210-225](), [src/supertux/player_status.hpp:25-39]()

## Player-Environment Interactions

The player interacts with the environment through a collision system. Different interactions are triggered based on what the player collides with.

### Key Interactions

```mermaid
graph TD
    subgraph "Player Interactions"
        Player -- "collides with" --> Tiles["Tiles\n(Solid, Ice, Water, etc.)"]
        Player -- "collides with" --> Badguys["BadGuys\n(Enemies)"]
        Player -- "collides with" --> Objects["Interactive Objects\n(Coins, Power-ups, etc.)"]
        Player -- "can carry" --> Portable["Portable Objects"]
        
        Tiles -- "affects" --> Movement["Movement Physics"]
        Tiles -- "triggers" --> SpecialEffects["Special Effects\n(Swimming, Sliding)"]
        
        Badguys -- "if stomped" --> KillBadguy["Kill BadGuy"]
        Badguys -- "if contact" --> HurtPlayer["Hurt Player"]
        
        Objects -- "if collected" --> ApplyEffect["Apply Effect\n(Add coins, power-up, etc.)"]
    end
```
Sources: [src/object/player.cpp:1885-2330]()

## Multiplayer Support

SuperTux supports multiple players with unique identification and individual tracking.

```mermaid
graph TD
    GameSession["GameSession"] -- "creates" --> Players["Multiple Player instances"]
    Players -- "have unique" --> PlayerIDs["Player IDs"]
    Players -- "share" --> Sector["Same Sector"]
    Players -- "have individual" --> PlayerStatus["PlayerStatus"]
    
    subgraph "Multiplayer Features"
        MultiplayerRespawn["multiplayer_prepare_spawn()"]
        PlayerTagging["Player tags/indicators"]
        TargetSelection["Target selection for respawn"]
    end
```
Sources: [src/object/player.cpp:160-165](), [src/supertux/game_session.cpp:177-180](), [src/supertux/player_status.cpp:37-40]()

## Scripting and Automation

The player can be controlled through scripts using the scripting controller and various exposed scripting functions.

```mermaid
graph TD
    Script["Squirrel Script"] --> ScriptingController["CodeController"]
    ScriptingController --> Player["Player"]
    
    subgraph "Scripted Actions"
        Player -- "exposes" --> ScriptFunctions["Scripting Functions"]
        ScriptFunctions --> do_jump["do_jump()"]
        ScriptFunctions --> do_duck["do_duck()"]
        ScriptFunctions --> set_ghost_mode["set_ghost_mode()"]
        ScriptFunctions --> set_visible["set_visible()"]
    end
```
Key scripting functions:
- `use_scripting_controller` - Enable script control [src/object/player.hpp:116-119]()
- `do_scripting_controller` - Send specific commands [src/object/player.hpp:120-128]()
- `do_jump`, `do_duck`, `do_cheer` - Perform actions
- `set_ghost_mode` - Enable/disable collision
- `trigger_sequence` - Start a cutscene
Sources: [src/object/player.hpp:116-128](), [src/object/player.cpp:296-316]()

## Special Movement Modes

### Swimming System

```mermaid
flowchart TD
    EnterWater["Enter water\nSwimming = true"] --> SwimmingPhysics["Apply swimming physics\nZero gravity"]
    SwimmingPhysics --> HandleInputSwimming["handle_input_swimming()"]
    HandleInputSwimming --> SwimFunction["swim(pointx, pointy, boost)"]
    SwimFunction --> CalculateAngle["Calculate swimming angle"]
    CalculateAngle --> SetVelocity["Set velocity based on angle"]
    SwimFunction --> BoostCheck["Check for boost input"]
    BoostCheck -- "Boost pressed" --> ApplyBoost["Apply speed boost"]
    LeaveWater["Leave water"] --> WaterJump["Set water_jump = true"]
    WaterJump --> RestoreNormalPhysics["Restore normal physics"]
```
Sources: [src/object/player.cpp:468-609](), [src/object/player.cpp:1025-1158]()

### Sliding System

```mermaid
flowchart TD
    OnSlope["On slope + Down pressed"] --> StartSliding["Start sliding\nm_sliding = true"]
    StartSliding --> SlideFunction["slide()"]
    SlideFunction --> CalculateAcceleration["Calculate acceleration\nbased on slope direction"]
    CalculateAcceleration --> ApplyVelocity["Apply velocity changes"]
    SlideFunction --> SpeedCheck["Check if exceeding MAX_SLIDE_SPEED"]
    SpeedCheck -- "Too fast" --> LimitSpeed["Limit speed"]
    OnJump["Jump while sliding"] --> Slidejumping["Set m_slidejumping = true"]
    ReleasedDown["Released down button"] --> StopSliding["Stop sliding"]
```
Sources: [src/object/player.cpp:822-1022](), [src/object/player.cpp:958-1022]()

## Implementation Details

### Key Methods

The Player class has several critical methods that handle core functionality:

1. `update(float dt_sec)` - Main update loop for the player [src/object/player.hpp:83]()
2. `handle_input()` - Processes input and changes player state [src/object/player.cpp:632-686]()
3. `collision_solid(const CollisionHit& hit)` - Handles collisions with solid objects [src/object/player.hpp:86]()
4. `collision(MovingObject& other, const CollisionHit& hit)` - Handles collisions with other moving objects [src/object/player.hpp:87]()
5. `add_bonus(const std::string& bonus)` - Handles power-up collection [src/object/player.hpp:171]()
Sources: [src/object/player.hpp:83-100]()

### Key Constants

Various constants define the player's movement parameters:

```
WALK_ACCELERATION_X = 300
RUN_ACCELERATION_X = 400
MAX_WALK_XM = 230
MAX_RUN_XM = 320
NORMAL_FRICTION_MULTIPLIER = 1.5f
ICE_FRICTION_MULTIPLIER = 0.1f
```
Sources: [src/object/player.cpp:73-105]()

## Integration with Game Flow

The player system integrates with the broader game flow through the GameSession, which manages player deaths, respawns, and level transitions.

```mermaid
flowchart TD
    GameSession["GameSession"] -- "manages" --> Player["Player"]
    GameSession -- "manages" --> Level["Level"]
    Level -- "contains" --> Sectors["Sectors"]
    Sectors -- "contain" --> Player
    
    subgraph "Game Flow"
        PlayerDies["Player Dies"] --> GameSession
        GameSession -- "calls" --> RestartLevel["restart_level()"]
        RestartLevel -- "respawns" --> Player
        
        LevelComplete["Level Complete"] --> GameSession
        GameSession -- "calls" --> Finish["finish()"]
        Finish -- "triggers" --> NextLevel["Next Level/WorldMap"]
    end
```
Sources: [src/supertux/game_session.cpp:128-154](), [src/supertux/game_session.cpp:201-203]()

## Worldmap Player Differences

In the worldmap, the player is represented by a different class (`worldmap::Tux`) with simpler movement mechanics following a tile-based grid.

```mermaid
graph TD
    subgraph "Worldmap Player"
        WorldmapTux["worldmap::Tux"] -- "has" --> TilePosition["Tile Position"]
        WorldmapTux -- "follows" --> Paths["Predefined Paths"]
        WorldmapTux -- "interacts with" --> LevelTiles["Level Tiles"]
        WorldmapTux -- "controlled by" --> DirectionalInput["Directional Input"]
    end
    
    subgraph "Movement Differences"
        GridMovement["Grid-Based Movement"]
        NoPhysics["No Physics Simulation"]
        TileToTile["Tile-to-Tile Movement"]
        PathConstraints["Path Constraints"]
    end
    
    WorldmapTux -- "uses" --> GridMovement
    WorldmapTux -- "has" --> NoPhysics
    WorldmapTux -- "moves" --> TileToTile
    WorldmapTux -- "follows" --> PathConstraints
```
Sources: [src/worldmap/tux.cpp:42-187](), [src/worldmap/worldmap.cpp:47-135]()

## Player Status HUD

The `PlayerStatusHUD` class is responsible for displaying player-related information on the screen, such as coins, Tux dolls, and current bonus. It is managed by the `PlayerStatus` object.

```mermaid
classDiagram
    class PlayerStatus {
        -PlayerStatusHUD* m_hud
        +int coins
        +int tuxdolls
        +std::vector~BonusType~ bonus
        +PlayerStatusHUD* get_hud()
    }

    class PlayerStatusHUD {
        -SpritePtr m_coin_sprite
        -SpritePtr m_tuxdoll_sprite
        -SpritePtr m_bonus_sprite
        +draw(DrawingContext& context)
    }

    PlayerStatus "1" -- "1" PlayerStatusHUD : "manages"
```
The `PlayerStatusHUD` draws icons for coins, Tux dolls, and the current bonus. The `draw` method is called by the `GameSession` to render the HUD.
Sources: [src/supertux/player_status.hpp:41-45](), [src/supertux/player_status.cpp:41-45]()

## Conclusion

The Player System in SuperTux is a complex system that handles all aspects of player characters in the game. It manages states, input, physics, collisions, and interactions with the game world. The system is designed to be flexible, supporting different player states and movement modes as well as multiplayer capabilities.

---

# Page: Enemies & BadGuys

# Enemies & BadGuys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/creatures/crusher/corrupted/krosh_corrupt.sprite
- data/images/creatures/crusher/corrupted/krosh_eye_glow.sprite
- data/images/creatures/crusher/corrupted/krush_corrupt.sprite
- data/images/creatures/crusher/corrupted/krush_eye_glow.sprite
- data/images/creatures/crusher/roots/crusher_root.sprite
- data/images/creatures/crusher/roots/crusher_root_side.sprite
- data/images/creatures/ghosttree/ghosttree.sprite
- data/images/creatures/livefire/livefire.sprite
- data/images/creatures/yeti/hudlife.png
- data/images/creatures/yeti/yeti.sprite
- data/sounds/grunts.ogg
- src/badguy/angrystone.cpp
- src/badguy/angrystone.hpp
- src/badguy/badguy.cpp
- src/badguy/badguy.hpp
- src/badguy/bouncing_snowball.cpp
- src/badguy/bouncing_snowball.hpp
- src/badguy/captainsnowball.cpp
- src/badguy/captainsnowball.hpp
- src/badguy/crusher.cpp
- src/badguy/crusher.hpp
- src/badguy/dispenser.cpp
- src/badguy/dispenser.hpp
- src/badguy/dive_mine.cpp
- src/badguy/dive_mine.hpp
- src/badguy/fish_chasing.cpp
- src/badguy/fish_chasing.hpp
- src/badguy/fish_harmless.cpp
- src/badguy/fish_harmless.hpp
- src/badguy/fish_jumping.cpp
- src/badguy/fish_swimming.cpp
- src/badguy/fish_swimming.hpp
- src/badguy/flyingsnowball.cpp
- src/badguy/flyingsnowball.hpp
- src/badguy/ghosttree.cpp
- src/badguy/ghosttree.hpp
- src/badguy/goldbomb.cpp
- src/badguy/goldbomb.hpp
- src/badguy/haywire.cpp
- src/badguy/haywire.hpp
- src/badguy/jumpy.cpp
- src/badguy/kamikazesnowball.cpp
- src/badguy/kamikazesnowball.hpp
- src/badguy/livefire.cpp
- src/badguy/livefire.hpp
- src/badguy/mole.cpp
- src/badguy/mole.hpp
- src/badguy/mole_rock.cpp
- src/badguy/mrbomb.cpp
- src/badguy/mrbomb.hpp
- src/badguy/mriceblock.cpp
- src/badguy/mriceblock.hpp
- src/badguy/mrtree.cpp
- src/badguy/mrtree.hpp
- src/badguy/owl.cpp
- src/badguy/owl.hpp
- src/badguy/plant.cpp
- src/badguy/root.cpp
- src/badguy/root.hpp
- src/badguy/short_fuse.cpp
- src/badguy/short_fuse.hpp
- src/badguy/skydive.cpp
- src/badguy/skydive.hpp
- src/badguy/smartball.cpp
- src/badguy/smartball.hpp
- src/badguy/smartblock.hpp
- src/badguy/snail.cpp
- src/badguy/snail.hpp
- src/badguy/sspiky.cpp
- src/badguy/stalactite.cpp
- src/badguy/stalactite.hpp
- src/badguy/stumpy.cpp
- src/badguy/stumpy.hpp
- src/badguy/toad.cpp
- src/badguy/toad.hpp
- src/badguy/totem.cpp
- src/badguy/treewillowisp.cpp
- src/badguy/treewillowisp.hpp
- src/badguy/walking_badguy.cpp
- src/badguy/walking_badguy.hpp
- src/badguy/yeti.cpp
- src/badguy/yeti.hpp
- src/badguy/yeti_stalactite.cpp
- src/badguy/yeti_stalactite.hpp
- src/badguy/zeekling.cpp
- src/math/aatriangle.hpp
- src/supertux/direction.cpp
- src/supertux/direction.hpp

</details>



This document explains the enemy system in SuperTux, focusing on the architecture, behaviors, states, and collision handling of enemies (called "BadGuys" in the codebase). Understanding this system is essential for modifying existing enemies or creating new ones. For information about how the player interacts with enemies, see [Player System](). For details on collision mechanics, see [Collision System]().

## 1. BadGuy Class Hierarchy

BadGuys in SuperTux are implemented through a class hierarchy that builds from basic game objects to specialized enemy types:

```mermaid
classDiagram
    GameObject <|-- MovingObject
    MovingObject <|-- MovingSprite
    MovingSprite <|-- BadGuy
    BadGuy <|-- WalkingBadguy
    BadGuy <|-- Dispenser
    note for BadGuy "Base enemy class"
    note for WalkingBadguy "Ground-based enemies"
    note for Dispenser "Spawns other BadGuys"
```

This hierarchy provides:
- `GameObject`: Base identity, update/draw methods
- `MovingObject`: Movement and collision handling
- `MovingSprite`: Visual representation and animation
- `BadGuy`: Common enemy behaviors (states, freezing, death, etc.) [src/badguy/badguy.hpp:44-46]()
- Specialized subclasses for specific enemy types

Sources: [src/badguy/badguy.hpp:44-334](), [src/supertux/game_object.hpp:76-322](), [src/supertux/moving_object.hpp:35-170]()

## 2. BadGuy State System

BadGuys use a state machine to control their behavior. The states are defined in `BadGuy::State` enum:

```mermaid
stateDiagram-v2
    [*] --> STATE_INIT
    STATE_INIT --> STATE_INACTIVE: initialized offscreen
    STATE_INACTIVE --> STATE_ACTIVE: try_activate()
    STATE_ACTIVE --> STATE_INACTIVE: deactivate()
    STATE_ACTIVE --> STATE_SQUISHED: collision_squished()
    STATE_ACTIVE --> STATE_FALLING: kill_fall()
    STATE_ACTIVE --> STATE_BURNING: ignite()
    STATE_ACTIVE --> STATE_MELTING: ignite() when frozen
    STATE_ACTIVE --> STATE_INSIDE_MELTING: special ignite()
    STATE_ACTIVE --> STATE_GROUND_MELTING: on_ground() & ignite()
    STATE_MELTING --> [*]: remove_me()
    STATE_GROUND_MELTING --> [*]: remove_me()
    STATE_INSIDE_MELTING --> STATE_GEAR: on_ground() & animation done
    STATE_BURNING --> [*]: remove_me()
    STATE_SQUISHED --> [*]: remove_me()
    STATE_FALLING --> [*]: remove_me()
    STATE_GEAR --> [*]: remove_me()
```

State transitions occur in the following methods:
- `update()`: Handles frame-by-frame state updates [src/badguy/badguy.cpp:367-388]()
- `set_state()`: Explicitly changes states and configures behavior [src/badguy/badguy.cpp:748-785]()
- `try_activate()`: Attempts to activate inactive BadGuys when near the player [src/badguy/badguy.cpp:815-838]()
- Various collision methods trigger state changes (e.g., `kill_fall()`, `kill_squished()`)

Sources: [src/badguy/badguy.hpp:169-180](), [src/badguy/badguy.cpp:190-365](), [src/badguy/badguy.cpp:748-785]()

## 3. Collision Handling

BadGuys implement several collision methods that determine reactions to various collision scenarios:

```mermaid
flowchart TD
    subgraph "BadGuy Collision Methods"
        collision["collision(MovingObject&)"] --> |"Dispatch based on type"| specific_collisions["Specific collision handlers"]
        specific_collisions --> solid["collision_solid(hit)"]
        specific_collisions --> player["collision_player(player, hit)"]
        specific_collisions --> badguy["collision_badguy(badguy, hit)"]
        specific_collisions --> bullet["collision_bullet(bullet, hit)"]
        specific_collisions --> squished["collision_squished(object)"]
        specific_collisions --> tiles["collision_tile(attributes)"]
    end
    
    collision --> |"Returns response type"| response["HitResponse (ABORT_MOVE/CONTINUE/FORCE_MOVE)"]
    
    player --> |"Player invincible or sliding"| kill["kill_fall()"]
    player --> |"BadGuy frozen"| physics["Physics response"]
    player --> |"Normal collision"| damage["player.kill()"]
    
    bullet --> |"Fire bullet + is_flammable()"| ignite["ignite()"]
    bullet --> |"Ice bullet + is_freezable()"| freeze["freeze()"]
    bullet --> |"Other bullet types"| ricochet["bullet.ricochet()"]
```

The main collision methods include:
- `collision`: Main entry point that dispatches to specific handlers [src/badguy/badguy.cpp:452-460]()
- `collision_solid`: Handles collisions with static objects and terrain [src/badguy/badguy.cpp:523-546]()
- `collision_player`: Handles player interactions [src/badguy/badguy.cpp:462-499]()
- `collision_badguy`: Handles interactions with other BadGuys [src/badguy/badguy.cpp:501-510]()
- `collision_bullet`: Handles projectile impacts [src/badguy/badguy.cpp:512-521]()
- `collision_squished`: Determines if the BadGuy can be squished [src/badguy/badguy.cpp:548-617]()
- `collision_tile`: Reacts to special tile types (water, hurts, etc.) [src/badguy/badguy.cpp:619-640]()

Sources: [src/badguy/badguy.cpp:452-617](), [src/collision/collision_system.cpp:412-447]()

## 4. Special Behaviors

### 4.1. Freezing and Thawing

BadGuys can be frozen (typically by ice projectiles) and later thawed:

```mermaid
flowchart LR
    subgraph "Freeze System"
        direction LR
        Normal["Normal BadGuy"] --> |"Ice bullet + is_freezable()"| Frozen["Frozen BadGuy"]
        Frozen --> |"Fire bullet"| Thawing["Unfreeze (melt)"]
        Frozen --> |"Timer expires"| Thawing
        Frozen --> |"is_portable() == true"| Grabbable["Can be grabbed"]
        Thawing --> Normal
    end
```

Implementation details:
- `freeze()`: Sets the frozen state, changes appearance, and makes portable [src/badguy/badguy.cpp:1044-1070]()
- `unfreeze()`: Reverts to normal state with particle effects [src/badguy/badguy.cpp:1072-1130]()
- `is_freezable()`: Virtual method determining if the BadGuy can be frozen (defaults to `false`) [src/badguy/badguy.hpp:143]()
- While frozen, physics behavior changes (slower movement, can float in water)

Sources: [src/badguy/badguy.cpp:1044-1130]()

### 4.2. Ignition

Flammable BadGuys can be set on fire:

```mermaid
flowchart TD
    subgraph "Ignition System"
        NormalBadguy["Normal BadGuy"] --> |"Fire bullet + is_flammable()"| CheckState["Check BadGuy State"]
        CheckState --> |"Not frozen"| Burning["STATE_BURNING"]
        CheckState --> |"Frozen"| Melting["STATE_MELTING"]
        CheckState --> |"On ground + has_action('ground-melting')"| GroundMelt["STATE_GROUND_MELTING"]
        CheckState --> |"has_action('inside-melting')"| InsideMelt["STATE_INSIDE_MELTING"]
        
        Burning --> |"Animation complete"| Remove["remove_me()"]
        Melting --> |"Animation complete"| Remove
        GroundMelt --> |"Animation complete"| Remove
        InsideMelt --> |"on_ground() & animation done"| Gear["STATE_GEAR"]
        Gear --> |"Timer expires"| Remove
    end
```

Implementation details:
- `ignite()`: Sets the badguy on fire based on its current state [src/badguy/badguy.cpp:1133-1196]()
- `is_flammable()`: Virtual method determining if a BadGuy can be ignited (defaults to `true`) [src/badguy/badguy.hpp:132]()
- Different animation paths depending on available sprite actions
- May leave behind water particles when melting

Sources: [src/badguy/badguy.cpp:1133-1196]()

### 4.3. Portability (Grabbing)

Some BadGuys can be picked up and carried by the player:

```mermaid
flowchart TD
    subgraph "Portable System"
        BadGuy --> |"is_portable()"| Grabbable["Can be grabbed"]
        Grabbable --> |"Player grabs"| Grabbed["grab() called"]
        Grabbed --> |"Player releases"| Released["ungrab() called"]
        Released --> |"dir = UP"| ThrownUp["Thrown upward"]
        Released --> |"dir = DOWN"| ThrownDown["Thrown downward"]
        Released --> |"dir = LEFT/RIGHT"| ThrownSide["Thrown horizontally"]
    end
```

Implementation details:
- `is_portable()`: Returns whether the BadGuy can be grabbed (defaults to `frozen` state only) [src/badguy/badguy.hpp:120]()
- `grab()`: Handles being picked up, stops movement, changes state [src/badguy/badguy.cpp:966-990]()
- `ungrab()`: Applies velocity based on throw direction [src/badguy/badguy.cpp:992-1041]()
- Frozen BadGuys that are portable can be used as projectiles

Sources: [src/badguy/badguy.cpp:966-1041](), [src/badguy/badguy.hpp:116]()

## 5. Common BadGuy Types

### 5.1. WalkingBadguy

`WalkingBadguy` is a specialized BadGuy that moves horizontally along surfaces:

```mermaid
classDiagram
    BadGuy <|-- WalkingBadguy
    class WalkingBadguy {
        +std::string walk_left_action
        +std::string walk_right_action
        +float walk_speed
        +int max_drop_height
        +initialize()
        +active_update(dt_sec)
        +collision_solid(hit)
        +turn_around()
        +set_walk_speed(speed)
        +set_ledge_behavior(behavior)
    }
```

Key features:
- Automated horizontal movement with configurable speed [src/badguy/walking_badguy.hpp:36]()
- Turns around at walls and ledges [src/badguy/walking_badguy.cpp:169-170]()
- Configurable ledge behavior (strict, smart, normal, fall) [src/badguy/walking_badguy.cpp:97-116]()
- Handles slopes properly [src/badguy/walking_badguy.cpp:129-131]()

Sources: [src/badguy/walking_badguy.hpp:25-100](), [src/badguy/walking_badguy.cpp:23-262]()

### 5.2. Dispenser

`Dispenser` is a special BadGuy that spawns other BadGuys at regular intervals:

```mermaid
classDiagram
    BadGuy <|-- Dispenser
    class Dispenser {
        +enum DispenserType
        +float cycle
        +std::vector~GameObject*~ objects
        +Timer dispense_timer
        +bool random
        +bool limit_dispensed_badguys
        +int max_concurrent_badguys
        +activate()
        +deactivate()
        +launch_object()
    }
```

Key features:
- Can spawn any game object that implements the `OBJ_PARAM_DISPENSABLE` param [src/badguy/dispenser.cpp:93-94]()
- Configurable spawn cycle time [src/badguy/dispenser.cpp:53]()
- Four dispenser types:
  - `DROPPER`: Drops objects from above [src/badguy/dispenser.hpp:36]()
  - `CANNON`: Shoots objects horizontally [src/badguy/dispenser.hpp:36]()
  - `POINT`: Invisible spawn point [src/badguy/dispenser.hpp:36]()
  - `GRANITO`: Special corrupted granito dispenser [src/badguy/dispenser.hpp:36]()
- Optional limit on concurrent BadGuys [src/badguy/dispenser.hpp:107-110]()

Sources: [src/badguy/dispenser.hpp:30-118](), [src/badguy/dispenser.cpp:34-476]()

### 5.3. Crusher

`Crusher` is a block-like BadGuy that drops or moves to crush the player.

```mermaid
classDiagram
    BadGuy <|-- Crusher
    class Crusher {
        +enum CrusherDirection
        +enum CrusherSize
        +enum CrusherType
        +CrusherState state
        +CrusherDirection dir
        +CrusherSize ic_size
        +CrusherType ic_type
        +should_crush()
        +run_crush_script()
    }
```

Key features:
- Can move in various directions (`DOWN`, `UP`, `LEFT`, `RIGHT`, `HORIZONTAL`, `VERTICAL`, `ALL`) [src/badguy/crusher.hpp:36-43]()
- Different sizes (`NORMAL`, `LARGE`) and types (`ICE`, `ROCK`, `CORRUPTED`) [src/badguy/crusher.hpp:45-47]()
- Detects players within a specific range to initiate crushing [src/badguy/crusher.cpp:160-180]()
- Can break bricks and other objects upon impact [src/badguy/crusher.cpp:50-51]()
- Executes a `crush-script` when crushing [src/badguy/crusher.cpp:153-156]()

Sources: [src/badguy/crusher.hpp:28-100](), [src/badguy/crusher.cpp:18-212]()

### 5.4. MrIceBlock

`MrIceBlock` is a walking BadGuy that can be squished flat, kicked, and frozen.

```mermaid
classDiagram
    WalkingBadguy <|-- MrIceBlock
    class MrIceBlock {
        +enum IceState
        +IceState ice_state
        +Timer nokick_timer
        +Timer flat_timer
        +int squishcount
        +set_state(state)
        +can_break()
    }
```

Key features:
- Transitions through states: `NORMAL`, `FLAT`, `WAKING`, `KICKED`, `GRABBED` [src/badguy/mriceblock.hpp:34]()
- Can be squished by the player, entering the `FLAT` state [src/badguy/mriceblock.cpp:256-258]()
- Can be kicked by the player when `FLAT` or `WAKING`, entering the `KICKED` state [src/badguy/mriceblock.cpp:218-229]()
- While `KICKED`, it bounces off walls and other BadGuys [src/badguy/mriceblock.cpp:164-176](), [src/badguy/mriceblock.cpp:245-247]()
- Can be frozen, and its behavior changes when frozen (e.g., slides when kicked) [src/badguy/mriceblock.cpp:88-93]()

Sources: [src/badguy/mriceblock.hpp:28-50](), [src/badguy/mriceblock.cpp:36-258]()

### 5.5. Snail

`Snail` is a walking BadGuy with a shell that can be squished, kicked, and can enter a "guard" state.

```mermaid
classDiagram
    WalkingBadguy <|-- Snail
    class Snail {
        +enum SnailState
        +SnailState state
        +Timer kicked_delay_timer
        +Timer flat_timer
        +Timer m_guard_timer
        +Timer m_guard_end_timer
        +int squishcount
        +be_normal()
        +be_guard()
        +be_flat()
        +be_kicked(upwards)
        +wake_up()
        +can_break()
    }
```

Key features:
- Transitions through states: `NORMAL`, `FLAT`, `WAKING`, `KICKED`, `KICKED_DELAY`, `GRABBED`, `GUARD_SHAKE`, `GUARD`, `GUARD_RETRACT` [src/badguy/snail.hpp:34]()
- Can be squished flat by the player [src/badguy/snail.cpp:300-302]()
- Can be kicked by the player when flat, becoming a projectile [src/badguy/snail.cpp:304-315]()
- Corrupted snails can enter a `GUARD` state, shaking and then guarding for a period [src/badguy/snail.cpp:100-107](), [src/badguy/snail.cpp:187-193]()
- `can_break()` returns true when in `KICKED` state, allowing it to break bricks [src/badguy/snail.cpp:151-154]()

Sources: [src/badguy/snail.hpp:28-50](), [src/badguy/snail.cpp:39-261]()

### 5.6. MrBomb

`MrBomb` is a walking BadGuy that explodes after being squished or ignited.

```mermaid
classDiagram
    WalkingBadguy <|-- MrBomb
    class MrBomb {
        +enum MrBombState
        +MrBombState m_state
        +SoundSource m_ticking_sound
        +Sprite m_exploding_sprite
        +trigger(player)
        +explode()
    }
```

Key features:
- Transitions from `MB_STATE_NORMAL` to `MB_STATE_TICKING` when squished by a player [src/badguy/mrbomb.cpp:156-158]()
- In `MB_STATE_TICKING`, it plays a ticking sound and glows [src/badguy/mrbomb.cpp:192-205]()
- Explodes after a short duration in `MB_STATE_TICKING` or when ignited [src/badguy/mrbomb.cpp:209-215](), [src/badguy/mrbomb.cpp:244-248]()
- Can be grabbed by the player, but will still explode [src/badguy/mrbomb.cpp:251-256]()

Sources: [src/badguy/mrbomb.hpp:28-49](), [src/badguy/mrbomb.cpp:33-256]()

### 5.7. Haywire

`Haywire` is a walking BadGuy that starts exploding when squished.

```mermaid
classDiagram
    WalkingBadguy <|-- Haywire
    class Haywire {
        +bool m_is_exploding
        +float time_until_explosion
        +bool is_stunned
        +float time_stunned
        +Sprite m_exploding_sprite
        +Timer m_skid_timer
        +Direction m_last_player_direction
        +SoundSource ticking
        +SoundSource grunting
        +Timer stomped_timer
        +start_exploding()
    }
```

Key features:
- When squished, it enters an exploding state (`m_is_exploding = true`) and starts a timer [src/badguy/haywire.cpp:89-91]()
- In the exploding state, it chases the player, jumps over obstacles and gaps, and plays ticking sounds [src/badguy/haywire.cpp:135-165](), [src/badguy/haywire.cpp:111-114]()
- Can be stunned temporarily, stopping its movement [src/badguy/haywire.cpp:95-98]()
- Explodes and is removed when `time_until_explosion` runs out [src/badguy/haywire.cpp:114-116]()

Sources: [src/badguy/haywire.hpp:28-50](), [src/badguy/haywire.cpp:40-223]()

### 5.8. Owl

`Owl` is a flying BadGuy that carries and drops other portable objects.

```mermaid
classDiagram
    BadGuy <|-- Owl
    class Owl {
        +std::string carried_obj_name
        +Portable* carried_object
        +is_above_player()
        +ungrab_carried_object()
    }
```

Key features:
- Carries a `Portable` object (e.g., `Skydive`, `BouncingSnowball`) [src/badguy/owl.hpp:34]()
- Drops the carried object when it detects the player below it (`is_above_player()`) [src/badguy/owl.cpp:130-132]()
- Flies horizontally, turning around when hitting walls [src/badguy/owl.cpp:209-217]()
- If frozen, it drops its carried object and falls due to gravity [src/badguy/owl.cpp:178-181]()

Sources: [src/badguy/owl.hpp:28-49](), [src/badguy/owl.cpp:39-247]()

### 5.9. Yeti

`Yeti` is a boss BadGuy with complex attack patterns and states.

```mermaid
classDiagram
    Boss <|-- Yeti
    class Yeti {
        +enum YetiState
        +YetiState m_state
        +YetiState m_next_state
        +Timer m_state_timer
        +Timer m_safe_timer
        +bool m_attacked
        +int m_attack_count
        +float m_left_stand_x
        +float m_right_stand_x
        +float m_left_jump_x
        +float m_right_jump_x
        +bool m_just_hit
        +bool m_pinch_announced
        +bool m_grabbed_tux
        +recalculate_pos()
        +announce(pinch)
        +run(pinch)
        +jump(vy)
        +idle(stomp, wait_time)
        +throw_snowball()
        +throw_tux()
    }
```

Key features:
- Multiple states including `ANNOUNCE`, `RUN`, `JUMP`, `IDLE`, `THROW`, `STOMP` [src/badguy/yeti.hpp:34]()
- Attacks by running, jumping, stomping, throwing snowballs, and grabbing Tux [src/badguy/yeti.cpp:158-243]()
- `m_safe_timer` makes it temporarily invulnerable after being hit [src/badguy/yeti.cpp:125-127]()
- `recalculate_pos()` adjusts its movement boundaries based on the sector width [src/badguy/yeti.cpp:106-120]()
- Can enter a "pinch mode" where its attacks become more aggressive [src/badguy/yeti.cpp:227-228]()

Sources: [src/badguy/yeti.hpp:28-50](), [src/badguy/yeti.cpp:39-243]()

## 6. Integration with Game Systems

### 6.1. Physics System

BadGuys use the `Physic` class to handle movement and forces:

```mermaid
flowchart TD
    subgraph "BadGuy Physics"
        Physic["m_physic member"] --> |"update(dt_sec)"| Movement["Calculate movement"]
        Movement --> Gravity["Apply gravity if enabled"]
        Movement --> Velocity["Update velocity/position"]
        Movement --> |"m_col.set_movement()"| Collision["Prepare for collision"]
    end
    
    subgraph "Collision System"
        Collision --> CheckCol["Check collisions"]
        CheckCol --> CollisionResponse["Apply collision responses"]
        CollisionResponse --> |"Update position"| FinalPos["Set final position"]
    end
```

Key implementations:
- `m_physic`: Member that handles velocity, acceleration, and gravity [src/badguy/badguy.hpp:272]()
- `active_update()`: Applies physics calculations during active state [src/badguy/badguy.cpp:390-416]()
- `collision_solid()`: Applies physics adjustments after collisions [src/badguy/badguy.cpp:523-546]()
- Special physics for frozen or in-water states

Sources: [src/badguy/badguy.hpp:272](), [src/badguy/badguy.cpp:390-416](), [src/badguy/badguy.cpp:523-546]()

### 6.2. Rendering System

BadGuys are rendered using sprites with different actions for various states:

- `draw()`: Renders the BadGuy, handling special cases (flipped, frozen, etc.) [src/badguy/badguy.cpp:178-196]()
- `m_sprite`: Main sprite used for visual representation [src/badguy/badguy.cpp:178]()
- `m_freezesprite`: Sprite overlay used when frozen [src/badguy/badguy.cpp:82]()
- `m_lightsprite`: Sprite used for glowing effects [src/badguy/badguy.cpp:81]()
- Special rendering for different states (upside down when falling, shaking when unfreezing)

Sources: [src/badguy/badguy.cpp:143-187]()

### 6.3. Sector Management

BadGuys interact with the Sector (game level) in several ways:

- `is_offscreen()`: Checks if the BadGuy is off-screen to deactivate [src/badguy/badguy.cpp:788-812]()
- `try_activate()`: Activates BadGuys when they come into view [src/badguy/badguy.cpp:815-838]()
- `initialize()`: Called during first activation
- Parent Dispensers are notified when spawned BadGuys die [src/badguy/dispenser.cpp:79-84]()

Sources: [src/badguy/badguy.cpp:788-812](), [src/badguy/badguy.cpp:815-838](), [src/badguy/dispenser.cpp:79-84]()

## 7. Creating New BadGuys

To create a new BadGuy type:

1. Decide whether to inherit from `BadGuy` directly or use a specialized class like `WalkingBadguy`
2. Implement required virtual methods:
   - `initialize()`: Set up initial state
   - `active_update()`: Handle frame updates when active
   - Appropriate collision handlers
3. Override special behavior methods as needed:
   - `is_freezable()`, `is_flammable()`, `is_portable()`
4. Create sprite with appropriate actions:
   - Direction-specific actions (left/right)
   - State-specific actions (squished, burning, etc.)

Common customization points:
- Physics properties (gravity, velocity, etc.)
- Collision responses
- Special death effects
- Unique behaviors

Sources: [src/badguy/badguy.hpp:168-336](), [src/badguy/walking_badguy.hpp:28-97]()

## 8. Debugging BadGuys

The game provides several tools for debugging BadGuys:

- Collision visualization in debug mode
- Console commands for manipulating BadGuys
- Ability to inspect BadGuy state through scripting
- Editor support for placing and configuring BadGuys

Sources: [src/collision/collision_system.cpp:70-107]()

## 9. BadGuy Properties and Configuration

BadGuys can be configured through the level editor or directly in level files with these common properties:

| Property | Description | Default |
|----------|-------------|---------|
| `name` | Identifier for scripting | Empty |
| `x`, `y` | Position coordinates | Required |
| `direction` | Initial movement direction | LEFT |
| `dead-script` | Script executed when killed | Empty |
| `sprite` | Sprite filename | Type-dependent |

Additional type-specific properties:
- `WalkingBadguy`: `walk-speed`
- `Dispenser`: `cycle`, `objects`, `limit-dispensed-badguys`, `max-concurrent-badguys`

Sources: [src/badguy/badguy.cpp:1206-1217](), [src/badguy/dispenser.cpp:409-430]()

---

# Page: Collision System

# Collision System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/badguy/viciousivy.cpp
- src/badguy/viciousivy.hpp
- src/badguy/walkingleaf.cpp
- src/badguy/walkingleaf.hpp
- src/collision/collision.cpp
- src/collision/collision.hpp
- src/collision/collision_group.hpp
- src/collision/collision_hit.hpp
- src/collision/collision_object.cpp
- src/collision/collision_object.hpp
- src/collision/collision_system.cpp
- src/collision/collision_system.hpp
- src/math/rect.cpp
- src/math/rect.hpp
- src/math/rectf.cpp
- src/math/rectf.hpp
- src/math/size.cpp
- src/math/size.hpp
- src/math/sizef.cpp
- src/math/sizef.hpp
- src/supertux/game_object.cpp
- src/supertux/game_object.hpp
- src/supertux/moving_object.cpp
- src/supertux/moving_object.hpp

</details>



The SuperTux collision system is a fundamental gameplay subsystem responsible for detecting overlaps and contacts between game objects, including players, enemies, static blocks, tilemaps, and other entities within a sector. It also manages collision response, movement constraints, and physics integration ensuring smooth object interactions and world constraints.

---

## Overview

SuperTux employs a discrete, axis-aligned bounding box (AABB) based collision system. It handles both:

- **Static collisions**: interactions between moving objects and static level components such as tilemaps or static collision objects.
- **Dynamic collisions**: interactions between moving objects such as players and enemies.

Collision detection primarily tests overlaps of bounding boxes (`Rectf`), augmented by additional logic for special cases (unisolid platforms, slopes). Once collisions are detected, collision hits (`CollisionHit`) are generated, which include detailed contact information used by objects to adjust their movement or trigger game-specific behaviors.

The collision system integrates tightly with the physics and movement subsystems, with moving objects having a dedicated `CollisionObject` managing their collision state and bounding box.

```mermaid
flowchart TD
    subgraph "Collision System"
        CollisionSystem["CollisionSystem"]
        CollisionObject["CollisionObject"]
        MovingObject["MovingObject"]
        CollisionHit["CollisionHit"]
        CollisionGroups["Collision Groups"]
    end
    
    subgraph "Game Objects"
        Player["Player"]
        BadGuy["BadGuy"]
        TileMap["TileMap"]
        Other["Other Objects"]
    end
    
    subgraph "Process Flow"
        Detection["Collision Detection"]
        Response["Collision Response"]
        Movement["Movement & Physics"]
    end
    
    MovingObject --> CollisionObject
    Player --> MovingObject
    BadGuy --> MovingObject
    
    CollisionSystem --> Detection
    Detection --> CollisionHit
    CollisionHit --> Response
    Response --> Movement
    
    CollisionGroups --> CollisionObject
    CollisionObject --> CollisionSystem
```

Sources:  
[src/collision/collision_system.cpp:18-106](), [src/supertux/game_object.hpp:82-193](), [src/supertux/moving_object.hpp:34-170](), [src/supertux/moving_object.cpp:17-126]()

---

## Core Components

### CollisionSystem

`CollisionSystem` manages all collision objects in a `Sector`, maintaining a list of `CollisionObject*` representing dynamic and static objects that participate in collision detection.

- **Object management:** Objects are registered (`add()`) and deregistered (`remove()`) from the system, linking their collision object to the collision movement manager.
- **Collision checks:** In its `update()` method, it processes collision detection and dispatches collision responses for both tilemap collisions and object-object collisions.
- **Constraint calculation:** It computes constraints on object movement to avoid penetration in static or moving-solid collisions.  
- **Utility:** Provides raycasting and line-of-sight checks, useful for AI and gameplay.

```mermaid
classDiagram
    class CollisionSystem {
      -std::vector<CollisionObject*> m_objects
      -std::shared_ptr<CollisionGroundMovementManager> m_ground_movement_manager
      +add(CollisionObject*)
      +remove(CollisionObject*)
      +update()
      +draw(DrawingContext&)
      +is_free_of(const Rectf&, uint8_t, const CollisionObject*, bool)
      +get_first_line_intersection(Vector, Vector, RaycastIgnore, const CollisionObject*)
      +get_nearby_objects(Vector, float)
    }

    class Sector {
      -CollisionSystem m_collisionSystem
      +is_free_of_tiles(...)
      +is_free_of_statics(...)
      +update()
    }

    class CollisionObject {
      -Rectf m_bbox
      -CollisionGroup m_group
      -Vector m_movement
      +collision(...)
      +collides(...)
      +collision_tile(...)
      +set_pos(Vector)
      +get_bbox()
      +get_group()
    }

    Sector --> CollisionSystem : owns
    CollisionSystem --> CollisionObject : manages
```

Sources:   
[src/collision/collision_system.hpp:35-121](), [src/collision/collision_system.cpp:38-106](), [src/supertux/sector.hpp:60-80](), [src/collision/collision_object.cpp:18-103]()

---

### CollisionObject

A wrapper around `MovingObject` that manages the collision bounding box (`Rectf`), collision group, movement vector, and interaction with the physics system. Each moving or collidable game object owns a `CollisionObject` instance.

Responsibilities include:

- Tracking the object's bounding box and movement
- Providing collision group membership for filtering
- Propagating movement to objects resting on this object (via ground movement manager)
- Delegating collision events to the parent `MovingObject`

```mermaid
classDiagram
    class CollisionObject {
      -MovingObject& m_parent
      -Rectf m_bbox
      -CollisionGroup m_group
      -Vector m_movement
      -bool m_unisolid
      +collision_solid(CollisionHit&)
      +collision(CollisionObject&, CollisionHit&)
      +collides(CollisionObject&, CollisionHit&)
      +set_pos(Vector)
      +get_bbox()
      +get_group()
      +propagate_movement(Vector)
    }

    class MovingObject {
      -CollisionObject m_col
      +collision_solid(CollisionHit&)
      +collision(MovingObject&, CollisionHit&)
      +collides(MovingObject&, CollisionHit&)
      +set_pos(Vector)
      +get_bbox()
      +get_movement()
      +get_collision_object()
    }

    MovingObject --> CollisionObject : owns
    CollisionObject --> MovingObject : delegates collisions
```

Sources:  
[src/collision/collision_object.cpp:18-103](), [src/supertux/moving_object.hpp:34-170](), [src/supertux/moving_object.cpp:17-126]()

---

### MovingObject

A base class for all dynamic game objects that move, e.g. players, enemies. 

- Contains `CollisionObject` representing its collision state.
- Defines abstract collision response interface:
  - `collision()` for handling collisions with other objects.
  - `collision_solid()` for handling collisions with solid static elements.
- Provides bounding box and position getters/setters.
- Exposes collision group and movement info.

This class forms the foundation for all moveable entities interacting with the collision system.

Sources:  
[src/supertux/moving_object.hpp:34-170](), [src/supertux/moving_object.cpp:28-126]()

---

### Collision Groups

SuperTux categorizes collision objects into several groups to filter collision checks:

| Group Name                | Description                                              |
|---------------------------|----------------------------------------------------------|
| `COLGROUP_DISABLED`        | Objects that are ignored by collision checks            |
| `COLGROUP_STATIC`          | Static solid objects like level geometry                 |
| `COLGROUP_MOVING`          | Moving dynamic objects that can collide                  |
| `COLGROUP_MOVING_STATIC`   | Moving objects acting like static solids (e.g., platforms) |
| `COLGROUP_MOVING_ONLY_STATIC` | Moving objects that only collide with static objects     |
| `COLGROUP_TOUCHABLE`       | Non-solid objects triggering touch interactions           |

These groups allow the collision system to optimize checks and reactions according to gameplay rules. For example, players typically collide with static and moving objects but not with touchable objects.

Sources:  
[src/badguy/badguy.cpp:71-80](), [src/collision/collision_system.cpp:78-97]()

---

### CollisionHit

`CollisionHit` is a structure created during collision detection, representing collision details:

- Flags indicating which sides have collisions (top, bottom, left, right).
- Surface normal information for slopes.
- Hit position.
- Additional flags allow objects to react correctly to collisions, e.g., player landing on the ground or hitting a wall.

This is passed to `collision` handler functions to guide appropriate responses.

Sources:  
[src/object/player.cpp:1959-2048](), [src/badguy/badguy.cpp:523-547]()

---

## Collision Detection and Movement Resolution

The collision resolution process happens each frame during the game's update loop:

1. **Movement intention calculation:** Moving objects use their physics state to calculate intended movement vectors.
2. **Static collisions:** The `CollisionSystem` first checks collisions of objects against static tilemaps and static collision objects.
3. **Dynamic collisions:** Then, it detects and resolves collisions between moving objects.
4. **Constraint application:** Movement constraints (`collision::Constraints`) are built and applied to ensure no object penetrates another.
5. **Collision response:** Objects receive `CollisionHit` information and invoke their `collision()` or `collision_solid()` methods to handle effects like damage, bouncing, or stopping.
6. **Movement propagation:** Some collisions cause movement propagation to objects resting on moving platforms.

The system uses dedicated functions like `collision_static()`, `collision_tilemap()`, and `collision_object()` in `CollisionSystem` to perform detection and response.

```mermaid
flowchart TD
    A["Sector.update()"] --> B["GameObjectManager.update()"]
    B --> C["Movable objects compute intended movement"]
    C --> D["CollisionSystem.update()"]
    D --> E["Detect collisions with tilemap & static objects"]
    E --> F{"Collision?"}
    F -- Yes --> G["Generate CollisionHit info"]
    G --> H["Call MovingObject.collision_solid()"]
    F -- No --> I["Detect collisions between moving objects"]
    H --> I
    I --> J{"Collision?"}
    J -- Yes --> K["Generate CollisionHit info"]
    K --> L["Call MovingObject.collision(other, hit)"]
    L --> M["Adjust movement & apply HitResponse"]
    J -- No --> N["Finalize movement"]
    M --> N
```

Sources:  
[src/collision/collision_system.cpp:38-106](), [src/supertux/sector.cpp:374-376](), [src/object/player.cpp:645-771]()

---

## Collision Response Design

Objects respond to collisions via an extensible visitor pattern where collisions are reported back to objects to decide their reaction.

Possible `HitResponse` results from collision methods include:

- `FORCE_MOVE`: Forcing movement despite collision (e.g., crushing enemies)
- `CONTINUE`: Continue movement normally, ignoring collision (e.g., ghosts)
- `ABORT_MOVE`: Cancel movement because collision blocks it

Different object types override collision callbacks to implement distinct behaviors, for example:

- **Players:** react to solid collisions for proper landing and wall hits; collide with enemies and pickups.
- **BadGuys:** collide with players, other enemies, bullets, and solids with special responses such as getting squished or causing player death.
- **Tiles:** cause solid collisions based on tile attributes.

```mermaid
flowchart LR
    subgraph "Collision Handlers"
        PlayerCollision["Player.collision()"] 
        BadGuyCollision["BadGuy.collision()"]
        DefaultCollision["CollisionObject.collision()"]
    end
    
    subgraph "Collision Response Methods"
        SolidHandler["collision_solid()"]
        ObjHandler["collision(MovingObject&, CollisionHit&)"]
        TileHandler["collision_tile(uint32_t)"]
    end
    
    subgraph "Hit Response Outcomes"
        AbortMove["ABORT_MOVE"]
        Continue["CONTINUE"]
        ForceMove["FORCE_MOVE"]
    end
    
    PlayerCollision --> SolidHandler
    PlayerCollision --> ObjHandler
    BadGuyCollision --> SolidHandler
    BadGuyCollision --> ObjHandler
    DefaultCollision --> ObjHandler
    DefaultCollision --> TileHandler
    
    SolidHandler --> AbortMove
    SolidHandler --> Continue
    SolidHandler --> ForceMove
    ObjHandler --> AbortMove
    ObjHandler --> Continue
    ObjHandler --> ForceMove
    TileHandler --> AbortMove
    TileHandler --> Continue
    TileHandler --> ForceMove
```

Sources:  
[src/object/player.cpp:1959-2048](), [src/badguy/badguy.cpp:452-520]()

---

## Integration with Physics and Level Architecture

### Physics

`MovingObject`s internally combine a physics component (`Physic`) for velocity and acceleration along with their collision bounding boxes (`CollisionObject`). The physics component determines the intended movement vector each frame.

The collision system validates and modifies these movement vectors according to collisions.

Movement propagation upwards handles cases like platforms moving players standing on top.

```mermaid
flowchart TD
    MovingObj["MovingObject (Player, Enemy, etc.)"]
    PhysicComp["Physic Component"]
    CollObj["CollisionObject"]
    CollSys["CollisionSystem"]

    MovingObj --> PhysicComp
    MovingObj --> CollObj
    PhysicComp -- "compute movement vector" --> MovingObj
    MovingObj -- "set movement for collision" --> CollObj
    CollObj -- "register with" --> CollSys
    CollSys -- "collision detection/respond" --> CollObj
    CollObj -- "collision report" --> MovingObj
    MovingObj -- "adjust physics" --> PhysicComp
```

Sources:  
[src/object/player.cpp:761-762](), [src/badguy/badguy.cpp:141-145]()

---

### Level and Sector

Each `Level` contains multiple `Sector`s, and each `Sector` has an associated `CollisionSystem` that manages collisions for all objects inside it.

When objects move between sectors, their collision objects are registered/unregistered appropriately to maintain spatial integrity.

```mermaid
flowchart TD
    Level["Level"]
    Sector1["Sector 1"]
    Sector2["Sector 2"]
    CollisionSys1["CollisionSystem 1"]
    CollisionSys2["CollisionSystem 2"]
    TileMap1["TileMap 1"]
    Player["Player"]
    BadGuys["BadGuys"]
    OtherObjs["Other Objects"]

    Level --> Sector1
    Level --> Sector2
    Sector1 --> CollisionSys1
    Sector2 --> CollisionSys2

    Sector1 --> TileMap1
    Sector1 --> Player
    Sector1 --> BadGuys
    Sector1 --> OtherObjs

    Player --> CollisionSys1 : register collision object
    BadGuys --> CollisionSys1 : register collision objects
    OtherObjs --> CollisionSys1 : register collision objects
```

Sources:  
[src/supertux/sector.hpp:250-279](), [src/supertux/level.cpp:79-112]()

---

## Utility Functions

The collision system exposes multiple helpers for collision queries:

| Function                          | Description                                                      |
|----------------------------------|------------------------------------------------------------------|
| `is_free_of_tiles(rect, ...)`    | Returns true if the rectangle is free of solid tiles             |
| `is_free_of_statics(rect, ...)`  | Returns true if the rectangle is free of static objects & tiles  |
| `is_free_of_movingstatics(rect, ...)` | Checks for freedom from moving static objects                 |
| `get_first_line_intersection(...)` | Performs raycast to find first tile/object intersection         |
| `free_line_of_sight(...)`        | Checks if line between two points has no collision               |
| `get_nearby_objects(center, radius)` | Returns all collision objects within a radius                 |

These utilities are used for AI decision-making, player/objects movement validation, and gameplay logic such as whether an enemy can see the player.

Sources:  
[src/collision/collision_system.cpp:600-650](), [src/supertux/sector.cpp:523-616]()

---

## Example: Validating Player Duck Height

When the player changes to a ducking state, the bounding box height is reduced. The collision system is used to verify that the new smaller bounding box fits without intersecting the environment.

```cpp
bool
Player::adjust_height(float new_height, float bottom_offset)
{
  Rectf bbox2 = m_col.m_bbox;
  bbox2.move(Vector(0, m_col.m_bbox.get_height() - new_height - bottom_offset));
  bbox2.set_height(new_height);

  if (new_height > m_col.m_bbox.get_height()) {
    if (!Sector::get().is_free_of_statics(bbox2, this, true))
      return false;
  }

  // adjust bbox accordingly
  m_col.set_pos(bbox2.p1());
  m_col.set_size(bbox2.get_width(), bbox2.get_height());
  return true;
}
```

Sources:  
[src/object/player.cpp:337-356]()

---

## Summary

The collision system in SuperTux combines efficient broad-phase AABB collision checks, detailed contact resolution using collision hits, and a flexible response system designed to accommodate various game object types and behaviors. It plays a crucial role in enforcing world geometry constraints, enabling interactive gameplay, and supporting physics-based movement.

Understanding the main classes (`CollisionSystem`, `CollisionObject`, `MovingObject`) and the flow of collision detection and resolution is essential for extending gameplay features or debugging collision issues.

---

# Key Files Summary

| File | Description |
|-------|-------------|
| `src/collision/collision_system.cpp` | Main implementation of collision detection, constraints, and update loop |
| `src/collision/collision_system.hpp` | Declaration of the `CollisionSystem` class, raycasting, and collision query interfaces |
| `src/collision/collision_object.cpp` | Implementation of `CollisionObject` linking collision with `MovingObject` |
| `src/supertux/moving_object.hpp/cpp` | Base class for dynamic entities with collision and movement methods |
| `src/supertux/game_object.hpp/cpp` | Base class for generic game objects, part of object hierarchy |
| `src/math/rectf.hpp/cpp` | Axis-aligned rectangle type for bounding boxes and collision tests |

---

This concludes the technical documentation for SuperTux's collision system (section 3.3).

Sources:  
[src/collision/collision_system.cpp](), [src/collision/collision_system.hpp](), [src/collision/collision_object.cpp](),  
[src/supertux/moving_object.cpp](), [src/supertux/moving_object.hpp](), [src/supertux/game_object.hpp](),  
[src/math/rectf.hpp](), [src/math/rectf.cpp]()

---

# Page: Interactive Objects

# Interactive Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/objects.stoi
- src/badguy/dart.cpp
- src/badguy/dart.hpp
- src/badguy/darttrap.cpp
- src/badguy/darttrap.hpp
- src/badguy/flame.cpp
- src/badguy/flame.hpp
- src/badguy/zeekling.hpp
- src/object/bicycle_platform.cpp
- src/object/bicycle_platform.hpp
- src/object/block.cpp
- src/object/block.hpp
- src/object/bonus_block.cpp
- src/object/bonus_block.hpp
- src/object/brick.cpp
- src/object/brick.hpp
- src/object/candle.cpp
- src/object/candle.hpp
- src/object/firefly.cpp
- src/object/firefly.hpp
- src/object/infoblock.cpp
- src/object/infoblock.hpp
- src/object/invisible_block.cpp
- src/object/invisible_block.hpp
- src/object/ispy.cpp
- src/object/ispy.hpp
- src/object/lantern.cpp
- src/object/lantern.hpp
- src/object/magicblock.cpp
- src/object/magicblock.hpp
- src/object/moving_sprite.cpp
- src/object/moving_sprite.hpp
- src/object/pneumatic_platform.cpp
- src/object/pneumatic_platform.hpp
- src/object/pushbutton.cpp
- src/object/pushbutton.hpp
- src/object/rock.cpp
- src/object/rock.hpp
- src/object/rusty_trampoline.cpp
- src/object/rusty_trampoline.hpp
- src/object/trampoline.cpp
- src/object/trampoline.hpp
- src/supertux/game_object_factory.cpp
- src/supertux/game_object_factory.hpp
- src/supertux/object_factory.cpp
- src/supertux/object_factory.hpp
- src/trigger/climbable.cpp
- src/trigger/climbable.hpp
- src/trigger/door.cpp
- src/trigger/door.hpp
- src/trigger/scripttrigger.cpp
- src/trigger/scripttrigger.hpp
- src/trigger/secretarea_trigger.cpp
- src/trigger/secretarea_trigger.hpp
- src/trigger/sequence_trigger.cpp
- src/trigger/sequence_trigger.hpp
- src/trigger/switch.cpp
- src/trigger/switch.hpp
- src/trigger/text_area.cpp
- src/trigger/text_area.hpp
- src/trigger/trigger_base.cpp
- src/trigger/trigger_base.hpp

</details>



Interactive Objects in SuperTux are game elements that respond to player actions or interactions. These include blocks that can be hit, coins that can be collected, platforms the player can ride, and various triggers or switches that influence game state. This page documents their detailed implementation, data flow, key functions/classes, and their role in gameplay.

For foundation on collision handling and physics interactions used by these objects, see [3.3 Collision System]. For enemy and AI details, see [3.2 Enemies & BadGuys].

---

## Overview of Interactive Objects

SuperTux interactive objects form an inheritance hierarchy rooted mainly in the `MovingSprite` and `Block` classes. Interactive objects span:

- **Blocks**: Static objects that react to player hits (e.g., bounce, break, dispense items)
- **Bonus Blocks**: Blocks that release special bonuses when hit, supporting various content types
- **Coins**: Collectible items increasing score; includes normal coins and variants like heavy coins
- **Rocks**: Physics-enabled movable objects that can be pushed or dropped
- **Trampolines**: Special blocks that bounce player and certain enemies upward
- **Switches and Triggers**: Objects that activate game state changes or scripted events
- **InfoBlocks**: Display contextual messages when bounced
- **Doors**: Special triggers controlling level transitions or access
- **Will-O-Wisps**: Special enemies/objects that teleport the player when touched

Most interactive objects inherit from `MovingSprite` and some implement the `PathObject` interface to enable movement along predefined paths.

```mermaid
classDiagram
    direction TB
    MovingObject <|-- MovingSprite
    MovingSprite <|-- Block
    MovingSprite <|-- Coin
    MovingSprite <|-- Rock
    MovingSprite <|-- Trampoline
    Block <|-- BonusBlock
    Block <|-- Brick
    Block <|-- InfoBlock
    MovingSprite <|-- Door : TriggerBase subclass
    BadGuy <|-- WillOWisp

    class PathObject {
      +init_path(ReaderMapping& reader)
      +get_path()
      +get_walker()
    }
    class PathWalker
    class Path

    Coin ..|> PathObject
    Platform ..|> PathObject
    WillOWisp ..|> PathObject
```

Sources: [src/object/block.hpp](), [src/object/bonus_block.cpp](), [src/object/bonus_block.hpp](), [src/object/block.cpp](), [src/object/coin.cpp](), [src/object/rock.cpp](), [src/object/trampoline.cpp](), [src/trigger/door.cpp]()

---

## Common Interactive Object Behaviors

### Collision Handling and Hit Response

Interactive objects implement `collision(MovingObject& other, const CollisionHit& hit)` to respond to impacts, returning a `HitResponse` enum indicating the outcome:

- `FORCE_MOVE`: Allow movement despite collision (e.g., when player hits a block)
- `ABORT_MOVE`: Prevent movement (e.g., heavy coins blocking movement)
- `CONTINUE`: Normal collision processing

For a typical block:

- When hit from below by the player jumping (but not swimming or water jumping), the block triggers the `hit` method which starts a bounce animation and may produce effects.
- BadGuys colliding while the block is bouncing may take damage.
- Portable objects or items may be affected when the block bounces.

```mermaid
sequenceDiagram
    Player->>Block: collision(Player, hit)
    alt hit from below
      Block->>Block: hit(Player)
      Block->>Block: start_bounce()
    end
    Block-->>Player: FORCE_MOVE
```

Sources: [src/object/block.cpp:67-129](), [src/object/bonus_block.cpp:300-335]()

### Path Movement

Objects such as Coins, Platforms, and Will-O-Wisps can follow paths for movement.

- `Path` encapsulates nodes with positions, bezier control points, timing, and easing.
- `PathWalker` tracks progress, current and next nodes, time on node, speed, and walking state.
- `PathObject` interface defines how game objects integrate path following.

Update cycle:
- On each frame, `PathWalker::update(float dt)` advances the position along its path.
- The owning object receives the new position and sets its movement accordingly.

```mermaid
sequenceDiagram
    Object->>PathWalker: update(dt_sec)
    PathWalker->>Path: compute position interpolation
    PathWalker->>PathWalker: advance node_time and node index
    PathWalker-->>Object: return new position
    Object->>Object: set_movement(new position)
```

Sources: [src/object/path.cpp](), [src/object/path_walker.cpp](), [src/object/path.hpp](), [src/object/path_walker.hpp]()

---

## Blocks and Derivatives

### `Block` (src/object/block.cpp)

`Block` is the foundational class for solid, static blocks players can hit. Key properties and methods:

- **Collision detection** triggers `collision()` method.
- **`start_bounce(MovingObject* hitter)`**: Initiates bounce animation upward and back, with sprite rotation depending on player's hit position.
- **`start_break(MovingObject* hitter)`**: Starts breaking animation and transition.
- **Bounce animation state** is updated in `update()` to simulate physical block movement.

```mermaid
classDiagram
    class Block {
      +collision(MovingObject&, CollisionHit&): HitResponse
      +update(float dt_sec)
      +start_bounce(MovingObject* hitter)
      +start_break(MovingObject* hitter)
      +break_me()
    }
```

Behavior details:

- On collision with player jumping from below, block triggers `hit()`, which by default calls `start_bounce()`.
- During bounce, the block moves up to a maximum offset, then returns.
- If breaking, the block is removed after breaking animation and emits block pieces particle effects.

Sources: [src/object/block.cpp:67-176](), [src/object/block.hpp]()

---

### `BonusBlock` (src/object/bonus_block.cpp)

`BonusBlock` extends `Block` to dispense bonuses/items when hit. It supports many content types:

```cpp
enum class Content {
  COIN, FIREGROW, ICEGROW, AIRGROW, EARTHGROW, RETROGROW,
  STAR, RETROSTAR, TUXDOLL, CUSTOM, SCRIPT, LIGHT, LIGHT_ON,
  TRAMPOLINE, PORTABLE_TRAMPOLINE, RAIN, EXPLODE, ROCK, POTION
};
```

Core logic:

- Initialized from tile data or mapping to determine `m_contents`.
- On `hit(Player& player)`, calls `try_open(player)`.
- `try_open` checks `m_hit_counter` (hit count allowed) and plays sounds.
- Depending on content, creates or triggers corresponding object/item with possibly scripting.
- Supports "custom" content, holding a single custom `MovingObject`.
- Visual types: blue, orange, purple, retro with default hit counters and coin sprites.
- Light content involves light sprite overlay and toggleable states.

```mermaid
classDiagram
    class BonusBlock {
      +hit(Player&)
      +try_open(Player*)
      -add_object(unique_ptr<GameObject>)
      -set_object(unique_ptr<GameObject>)
      -preload_contents(int data)
    }
```

Example flow when player hits a bonus block:

```mermaid
sequenceDiagram
    Player->>BonusBlock: hit()
    BonusBlock->>BonusBlock: try_open(Player)
    alt hit_counter > 0
      BonusBlock->>SoundManager: play(“upgrade.wav”)
      BonusBlock->>GameObjectFactory: create(content)
      BonusBlock->>Sector: add(created object)
      BonusBlock->>BonusBlock: m_hit_counter--
    else
      BonusBlock->>BonusBlock: start_bounce()
    end
```

Sources: [src/object/bonus_block.cpp:64-237, 294-489](), [src/object/bonus_block.hpp]()

---

### `Brick` and `HeavyBrick` (src/object/brick.cpp)

`Brick` blocks extend `Block` to add breakability and coin dispensing:

- May be breakable or just dispense coins.
- On hit by player (especially in big state or slide attack), try to break or release coins.
- Breaking triggers particle effects and removal.
- `HeavyBrick` variant is more durable with different collision logic.

Key methods:

- `try_break(Player* player, bool slider = false)` handles breaking or coin release.
- `ricochet(MovingObject*)` plays metallic bounce sound.
- Supports multi-coin blocks with counters.

Sources: [src/object/brick.cpp:31-162, 184-231](), [src/object/brick.hpp]()

---

### `InfoBlock` (src/object/infoblock.cpp)

`InfoBlock` derives from `Block` and shows popup messages when hit:

- Stores multi-line messages split into `InfoBoxLine`s.
- Manages message display transparency and fade.
- On hit by player butt jump, toggles message visibility.
- Auto-hides message when player moves away.
- Visual and color customization available via settings.

```mermaid
classDiagram
    class InfoBlock {
      +hit(Player&)
      +update(float dt_sec)
      +draw(DrawingContext&)
      -m_message
      -m_lines
      -m_shown_pct
      -m_dest_pct
    }
```

Sources: [src/object/infoblock.cpp:29-170]()

---

## Collectibles: Coins

Several coin-related classes represent collectible currency:

- `Coin`: Basic collectible coin, inherits from `MovingSprite` and implements `PathObject`. Collected on player touch.
- `HeavyCoin`: Physics-enabled coin variant; affected by gravity, can bounce.
- `BouncyCoin`: Visual effect spawned when coins are collected.
- `CoinRain` and `CoinExplode`: BonusBlock-generated coin bursts with complex animations.

Coins increase player's coin count, play collection sounds, and create visual effects.

Sources: [src/object/coin.cpp](), [src/object/coin.hpp]()

---

## Rocks and Trampolines

### `Rock` (src/object/rock.cpp)

`Rock` inherits from `MovingSprite` and represents a physics-enabled throwable object:

- Can be grabbed, pushed and dropped by the player.
- Handles physics, gravity, friction, and collisions.
- Implements collision reaction like stopping horizontal velocity and bouncing slightly on wall hits.
- Interacts with other objects like trampolines, crushers, and badguys.
- Plays rock/brick sound on ground or ceiling contact.

### `Trampoline` (src/object/trampoline.cpp)

`Trampoline` extends `Rock` to bounce player and badguy objects upward:

- When player falls on top (`hit.top` and downward velocity), increases vertical velocity.
- Plays trampoline sound and triggers "swinging" sprite action.
- Works similarly on `BadGuy` objects.
- Supports portable and stationary types with different sprites.

Sources: [src/object/rock.cpp:39-226](), [src/object/trampoline.cpp:34-171]()

---

## Switches, Triggers, and Doors

### `Door` (src/trigger/door.cpp)

Door is a specialized `SpritedTrigger` subclass controlling sector transitions:

- States: CLOSED, OPENING, OPEN, CLOSING, LOCKED, UNLOCKING.
- Uses timers to control opening and staying open.
- Plays different sounds for opening, locked, and unlocking.
- Supports scripting on activation.
- Reacts to player events such as activation and stepping close.

Sources: [src/trigger/door.cpp:37-215]()

### `SecretAreaTrigger` (src/trigger/secretarea_trigger.cpp)

Trigger control that indicates secret area discovery:

- Displays a custom or default message for a few seconds on player touch.
- Can fade tilemaps for effect.
- Can run configured scripts upon triggering.

Sources: [src/trigger/secretarea_trigger.cpp:34-120]()

---

## Will-O-Wisp

`WillOWisp` is a special object/enemy with multiple states and path-following:

- States include IDLE, TRACKING player, WARPING to teleport, VANISHING after warp, PATHMOVING along path.
- Moves along paths or tracks the nearest player within range.
- Teleports player to specific sector and spawnpoint on touch.
- Plays sounds and shows spirits effects on teleport.

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> TRACKING: player within range
    TRACKING --> WARPING: player touches wisp
    WARPING --> VANISHING: teleport animation complete
    VANISHING --> [*]: vanished
    IDLE --> PATHMOVING: has path & running
    PATHMOVING --> TRACKING: player detected
```

Sources: [src/badguy/willowisp.cpp](), [src/badguy/willowisp.hpp]()

---

## Summary of Key Classes and Their Roles

| Class          | Role                                                  | Key Features                         |
|----------------|-------------------------------------------------------|------------------------------------|
| `Block`        | Base for solid blocks with hit and bounce behavior    | Collision, bounce animation        |
| `BonusBlock`   | Blocks that dispense items/power-ups                   | Content enum, hit counter, custom content |
| `Brick`        | Breakable blocks, may contain coins                    | Break logic, coin dispensing       |
| `InfoBlock`    | Blocks that show messages on hit                        | Text display with fade and positioning |
| `Coin`         | Collectible item with path movement support            | Collect method, sound effects      |
| `Rock`         | Physics enabled movable object                          | Gravity, friction, push/grab/collision |
| `Trampoline`   | Blocks that bounce player and enemies                   | Bounce logic, sounds, animation    |
| `Door`         | Trigger for level transition                            | States, timers, scripting          |
| `SecretAreaTrigger` | Trigger that displays secret found messages        | Message timer, fade effects        |
| `WillOWisp`    | Enemy/trigger object that teleports player             | States, path following, teleportation |

---

## Data Flow and Interaction Sequence: Hitting a Bonus Block

```mermaid
sequenceDiagram
    Player->>BonusBlock: hits the block from below
    BonusBlock->>BonusBlock: try_open(player)
    Note right of BonusBlock: Check hit counter and content
    alt hit_counter > 0
      BonusBlock->>SoundManager: play upgrade sound
      BonusBlock->>Sector: create & add content object (coin, item, trampoline...)
      BonusBlock->>BonusBlock: decrement hit counter
      BonusBlock->>BonusBlock: start bounce animation
    else
      BonusBlock->>BonusBlock: trigger default bounce animation
    end
```

---

## Summary Diagram: Natural Language to Code Entity Mapping for Key Objects

```mermaid
flowchart TD
    LN_Blocks["Blocks (Bounce, Break)"]
    LN_BonusBlocks["Bonus Blocks (Dispensing items)"]
    LN_Coins["Coins (Collectible)"]
    LN_Rocks["Rocks (Movable)"]
    LN_Trampolines["Trampolines (Bounce)"]
    LN_Switches["Switches & Triggers"]
    LN_Doors["Doors (Level transitions)"]
    LN_Infoblocks["InfoBlocks (Messages)"]
    LN_WillOwisp["Will-O-Wisps (Teleport enemy)"]

    Code_Block["class Block\n(src/object/block.cpp)"]
    Code_BonusBlock["class BonusBlock\n(src/object/bonus_block.cpp)"]
    Code_Coin["class Coin\n(src/object/coin.cpp)"]
    Code_HeavyCoin["class HeavyCoin\n(src/object/coin.cpp)"]
    Code_Rock["class Rock\n(src/object/rock.cpp)"]
    Code_Trampoline["class Trampoline\n(src/object/trampoline.cpp)"]
    Code_Door["class Door\n(src/trigger/door.cpp)"]
    Code_SecretAreaTrigger["class SecretAreaTrigger\n(src/trigger/secretarea_trigger.cpp)"]
    Code_InfoBlock["class InfoBlock\n(src/object/infoblock.cpp)"]
    Code_WillOWisp["class WillOWisp\n(src/badguy/willowisp.cpp)"]

    LN_Blocks --> Code_Block
    LN_BonusBlocks --> Code_BonusBlock
    LN_Coins --> Code_Coin
    LN_Coins -.-> Code_HeavyCoin
    LN_Rocks --> Code_Rock
    LN_Trampolines --> Code_Trampoline
    LN_Switches --> Code_SecretAreaTrigger
    LN_Doors --> Code_Door
    LN_Infoblocks --> Code_InfoBlock
    LN_WillOwisp --> Code_WillOWisp
```

---

# References

- Block base class and behaviors: [src/object/block.cpp:67-176](), [src/object/block.hpp]()
- BonusBlock item dispensing: [src/object/bonus_block.cpp:64-237, 294-489](), [src/object/bonus_block.hpp]()
- Brick block break logic: [src/object/brick.cpp:31-162, 184-231]()
- InfoBlock message display: [src/object/infoblock.cpp:29-170]()
- Coin collection and physics: [src/object/coin.cpp](), [src/object/coin.hpp]()
- Rock physics and movement: [src/object/rock.cpp:39-226]()
- Trampoline bounce: [src/object/trampoline.cpp:34-171]()
- Door triggers and states: [src/trigger/door.cpp:37-215]()
- SecretAreaTrigger messages and fading: [src/trigger/secretarea_trigger.cpp:34-120]()
- Will-O-Wisp enemy behavior: [src/badguy/willowisp.cpp](), [src/badguy/willowisp.hpp]()
- Path management: [src/object/path.cpp](), [src/object/path_walker.cpp](), [src/object/path.hpp](), [src/object/path_walker.hpp]()

---

This concludes the detailed technical documentation of SuperTux's interactive objects, covering implementation, behaviors, and key class interrelations. Understanding these systems is integral to extending gameplay features or modifying existing elements.

---

# Page: World & Level Structure

# World & Level Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/worldmap.strf
- data/images/worldmap/halloween/tiles.png
- data/images/worlds/background/default.png
- data/images/worlds/background/icyisland.png
- data/images/worlds/icon/icyisland.png
- data/images/worlds/icon/mountainpeak.png
- data/images/worlds/icon/rootedforest.png
- data/images/worlds/icon/tropicalparadise.png
- data/levels/bonus1/worldmap.stwm
- data/levels/misc/menu.stl
- data/levels/world1/23rd_airborne.stl
- data/levels/world1/above_arctic_skies.stl
- data/levels/world1/castle_of_nolok.stl
- data/levels/world1/end_of_tunnel.stl
- data/levels/world1/fork_in_the_road.stl
- data/levels/world1/frosted_fields.stl
- data/levels/world1/journey_begins.stl
- data/levels/world1/living_inside_fridge.stl
- data/levels/world1/slippery_slide.stl
- data/levels/world1/welcome_antarctica.stl
- data/levels/world1/worldmap.nut
- data/levels/world1/worldmap.stwm
- data/levels/world2/drop_ball.stl
- data/levels/world2/worldmap.nut
- data/levels/world2/worldmap.stwm
- data/levels/world3/worldmap.stwm
- data/levels/world4/worldmap.stwm
- src/supertux/game_manager.cpp
- src/supertux/game_manager.hpp
- src/supertux/menu/contrib_menu.cpp
- src/supertux/menu/main_menu.cpp
- src/supertux/menu/main_menu.hpp
- src/supertux/world.cpp
- src/supertux/world.hpp
- src/worldmap/direction.cpp
- src/worldmap/direction.hpp
- src/worldmap/spawn_point.cpp
- src/worldmap/spawn_point.hpp
- src/worldmap/special_tile.cpp
- src/worldmap/special_tile.hpp
- src/worldmap/sprite_change.cpp
- src/worldmap/sprite_change.hpp
- src/worldmap/teleporter.cpp
- src/worldmap/teleporter.hpp
- src/worldmap/world_select.cpp
- src/worldmap/world_select.hpp

</details>



This document explains the hierarchical organization of worlds, levels, and worldmaps in SuperTux, including how these components are defined, parsed, loaded, and connected at runtime. It also covers how savegames interact with this structure to track player progress and state. This page provides a detailed technical overview of the implementation and data flow related to worlds, levels, and the connecting worldmaps.

## Overview

SuperTux organizes gameplay content in a hierarchy of **Worlds**, **Worldmaps**, **Levels**, and **Sectors**. 

- A **World** is a collection of levels, often represented by a set of directories with metadata.
- The **Worldmap** itself is a special type of level (with extension `.stwm`) that provides a navigable map interface players use to select and enter levels.
- Individual **Levels** (extension `.stl`) contain one or more **Sectors** with actual gameplay content and objects.
- The game transitions between worldmaps and levels using `GameSession`, tracking progress via savegames.

### High-Level Conceptual Hierarchy

```mermaid
graph TD
    World["World"]
    WorldMap["WorldMap (.stwm file)"]
    Level["Level (.stl file)"]
    Sector["Sector (Level Sector or WorldMap Sector)"]
    GameObject["GameObjects (Player, BadGuys, TileMap, etc.)"]
    Savegame["Savegame & PlayerStatus"]

    World -->|contains| WorldMap
    WorldMap -->|contains multiple| Sector
    WorldMap -->|references multiple| Level
    Level -->|contains multiple| Sector
    Sector -->|contains multiple| GameObject
    WorldMap --> Savegame
    Level --> Savegame
```

This diagram bridges the conceptual entities ("World", "WorldMap") to concrete code entities (`World`, `WorldMap`, `Level`, `Sector` classes) and how they relate to savegames.

Sources: [src/supertux/world.hpp:25-72](), [src/supertux/world.cpp:17-196](), [src/supertux/game_manager.cpp:36-156](), [data/levels/world2/worldmap.stwm]()

---

## World Structure

### The `World` Class

The `World` class represents a world directory containing metadata describing a collection of levels for gameplay. A world may correspond to a story world, contrib levels, bonus worlds, etc.

- **Creation/Loading**: Use `World::from_directory(directory)` to load from disk.
- This loads the `info` file inside the world directory and parses metadata such as:
  - Title and description
  - Whether it is a levelset or a worldmap
  - Contrib information
  - Required tuxdolls for unlocks
- The base directory is stored for locating levels and worldmaps.

#### Key Members

| Member               | Description                                   |
|----------------------|-----------------------------------------------|
| `m_title`            | World title (string)                          |
| `m_description`      | Short description                            |
| `m_is_levelset`      | Boolean indicating if this is a normal levelset (`true`) or a worldmap (`false`) |
| `m_basedir`          | Directory path on disk                        |
| `m_hide_from_contribs`| Boolean to hide world from contrib menus    |
| `m_contrib_type`     | Type for contrib worlds ("official", "user", "community") |
| `m_title_level`      | Level filename used for title screen after exiting |
| `m_tuxdolls_required`| Number of tuxdolls required to unlock        |

### Loading and Saving Worlds

- `from_directory` reads and parses the `info` file in the world directory, handling errors gracefully.
- `save()` writes back the current metadata to the `info` file.
  
```cpp
static std::unique_ptr<World> World::from_directory(const std::string& directory);
void World::save(bool retry = false);
```

### World Metadata File Example (`info`)

This S-expression style file contains world metadata fields such as title and description.

```lisp
(supertux-world
  (title "Rooted Forest")
  (description "A dense forest full of secrets.")
  (levelset true)
  (hide-from-contribs false)
  (contrib-type "official")
  (tuxdolls-required 15)
)
```

Sources: [src/supertux/world.hpp:25-72](), [src/supertux/world.cpp:17-196]()

---

## Levels and Sectors

### Levels

A **level** is a core gameplay area, typically stored in `.stl` files. Each level contains one or more **sectors**, which are gameplay partitions within the level.

The `Level` class holds:

- Metadata (name, author)
- Tileset information for rendering
- Flags such as `is_worldmap` indicating special behavior
- Sectors stored as a vector of unique pointers

Levels are parsed using `LevelParser` which interprets the S-expression file format into runtime objects (not covered in this document but referenced).

#### Level File Excerpt (simplified)

```lisp
(supertux-level
  (version 3)
  (name "Welcome Forest")
  (author "Carsten Wirtz")
  (tileset "images/forest.strf")
  (sector
    (name "main")
    (ambient-light (color 1 1 1))
    (camera (name "Camera"))
    (tilemap ...)
    (spawnpoint (name "main") (x 100) (y 100))
  )
)
```

### Sectors

A `Sector` represents a discrete gameplay area inside a level.

- Contains collections of game objects (enemies, players, tiles)
- Has camera, gravity, collision system, music and ambient lighting properties
- Only one sector is active at a time within a level

### Sector Lifecycle

When activating a sector:

- The camera is positioned at the spawn point or player start
- Ambient light and music are applied
- Init scripts are executed
- Game objects get initialized and enabled

When deactivating a sector:

- Sounds and music get stopped or faded out
- The sector is marked inactive and cleaned up appropriately

Sources: [src/supertux/level.hpp:30-58](), [src/supertux/level_parser.cpp:49-177](), [src/supertux/sector.cpp:63-98](), [src/supertux/sector.cpp:197-311]()

---

## Worldmap Structure

The **WorldMap** is a specialized level representing a navigable map for selecting gameplay levels.

### WorldMap File Format (`.stwm`)

- Similar to normal levels but extending with special objects like:
  - Level tiles representing playable levels
  - Special tiles triggering scripts or messages
  - Teleporters to change between worldmaps
  - SpriteChange objects to modify Tux's appearance
  - Spawn points that define player start locations on the worldmap

Example snippet from `worldmap.stwm`:

```lisp
(supertux-level
  (version 3)
  (name "Rooted Forest")
  (tileset "images/worldmap.strf")
  (sector
    (name "main")
    (ambient-light (color 1 1 1))
    (decal (z-pos 50) (sprite "/images/worldmap/common/campfire.sprite") (x 1120) (y 1056))
    (level (z-pos 50) (level "welcome_forest.stl") (x 26) (y 60))
    (level (z-pos 50) (level "rock_roll.stl") (x 30) (y 58))
    (music (file "/music/forest/new_forest_map.music"))
    (special-tile (z-pos 50) (blocking #f) (invisible-tile #t) (script "go_underground(false);") (apply-to-direction "north") (x 23) (y 45))
  )
)
```

### Key Classes

| Class             | Description                                           |
|-------------------|-------------------------------------------------------|
| `WorldMap`        | Manages the entire worldmap, loading from `.stwm`, holding sectors and special objects |
| `WorldMapSector`  | Sector of the worldmap, contains Tux, tiles, levels, and other objects |
| `Tux`             | Player avatar navigating the worldmap                |
| `LevelTile`       | Represents an individual level entry on the map      |
| `SpecialTile`     | Tile that triggers scripts or displays passive messages|
| `Teleporter`      | Allows travel to other worldmaps or sectors           |
| `SpriteChange`    | Changes Tux's appearance temporarily                   |

### Worldmap State and Scripts

Worldmaps include Squirrel script files (`.nut`) to manage dynamic behavior, such as:

- Managing ambient lighting transitions
- Underground or corrupted states
- Unlocking secret paths by modifying special tiles
- Handling conflicting game states on map load
- Example: `world1/worldmap.nut`, `world2/worldmap.nut` apply such behaviors

Sources: [data/levels/world2/worldmap.stwm](), [src/worldmap/worldmap.hpp:30-133](), [src/worldmap/worldmap.cpp:236-314](), [data/levels/world1/worldmap.nut](), [data/levels/world2/worldmap.nut]()

---

## Savegames and Progress Tracking

Savegames track player progress at both the worldmap and level levels.

- When a world or level is loaded, `Savegame::from_current_profile()` is called to load progress for that world.
- The player’s last world and level are stored in profile state.
- On loading worldmaps, the savegame provides states such as:
  - Which levels are solved or have perfect completion
  - Which secret paths or special tiles are activated
- The worldmap updates the savegame on level completion or changes in state.

### GameManager Integration

`GameManager` class acts as a facade to start and manage levels and worldmaps, handling interplay with savegames:

- `start_worldmap(const World&, std::string, std::string, std::string)` loads a worldmap and associates it with the current savegame.
- `start_level(const World&, std::string, ...)` loads an individual level and associated savegame.
- Tracks and updates last played world in profile.

```cpp
std::unique_ptr<World> world = World::from_directory("levels/world1");
GameManager::current()->start_worldmap(*world);

GameManager::current()->start_level(*world, "welcome_antarctica.stl");
```

Sources: [src/supertux/game_manager.cpp:39-156]()

---

## Level and Worldmap Navigation Flow

The following sequence diagram summarizes how SuperTux manages transitions and updates between the worldmap and levels using the `GameManager` and `GameSession`:

```mermaid
sequenceDiagram
    participant MainMenu
    participant GameManager
    participant World (World Instance)
    participant WorldMap (worldmap::WorldMap)
    participant LevelScreen (GameSession)
    participant ScreenManager

    MainMenu->>GameManager: start_worldmap(World)
    GameManager->>WorldMap: create_worldmap_instance(World)
    WorldMap->>WorldMap: load worldmap.stwm, parse objects
    GameManager->>ScreenManager: push_screen(WorldMap)

    loop Player navigates worldmap
        WorldMap->>WorldMap: update, draw
    end

    Note over WorldMap: Player selects a level

    WorldMap->>GameManager: start_level(World, level filename)
    GameManager->>LevelScreen: create GameSession(level)
    LevelScreen->>LevelScreen: load level .stl data, initialize
    GameManager->>ScreenManager: push_screen(LevelScreen)

    loop Player plays level
        LevelScreen->>LevelScreen: update, draw
    end

    alt Level completed
        LevelScreen->>WorldMap: notify completion
        WorldMap->>WorldMap: update level completion status
        WorldMap->>ScreenManager: pop LevelScreen, resume worldmap
    else Player quit or die
        LevelScreen->>ScreenManager: pop LevelScreen, resume worldmap
    end
```

This flow involves `WorldMap` managing level completion states stored in the savegame, while `GameSession` handles the actual gameplay in levels.

Sources: [src/supertux/game_manager.cpp:53-95](), [src/supertux/game_session.cpp:696-770](), [src/worldmap/worldmap.cpp:150-260]()

---

## Summary Table of Relevant File Types for Worlds and Levels

| File/Extension      | Purpose                                   | Typical Directory            |
|---------------------|-------------------------------------------|-----------------------------|
| `worldmap.stwm`     | Worldmap (map of levels/world)            | `levels/worldX`             |
| `level.stl`         | Individual gameplay level                  | `levels/worldX`             |
| `info`              | World metadata info file                   | `levels/worldX`             |
| `worldmap.nut`      | Squirrel script controlling worldmap logic| `levels/worldX`             |
| `*.sprite`          | Sprite data for worldmap decorations       | `images/worldmap`           |

---

# Conclusion

SuperTux’s world and level architecture is a structured system tightly integrated with the savegame state and scripting to provide dynamic navigable worlds:

- **World** corresponds to a directory with metadata defining the level collection.
- **Worldmaps** are special levels connecting levels visually and functionally.
- Levels consist of **Sectors** containing gameplay logic.
- The **GameManager** orchestrates loading, saving, and transitions between worldmaps and levels.
- Savegames store progress like unlocked levels, player states, and special tile states.
- Squirrel scripts enable dynamic worldmap effects and game state changes.

This modular system allows SuperTux to define large, interconnected worlds with flexible gameplay progression paths.

---

Sources:  
[src/supertux/world.hpp](), [src/supertux/world.cpp](), [src/supertux/game_manager.cpp](), [src/supertux/level_parser.cpp](), [src/supertux/level.hpp](), [src/supertux/sector.cpp](), [src/worldmap/worldmap.hpp](), [src/worldmap/worldmap.cpp](), [data/levels/world2/worldmap.stwm](), [data/levels/world1/worldmap.stwm](), [data/levels/world1/worldmap.nut](), [data/levels/world2/worldmap.nut](), [data/images/worldmap.strf](), [src/supertux/game_session.cpp]()

---

# Page: Paths & Moving Objects

# 3.6 Paths & Moving Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/node_circle.png
- data/images/engine/editor/resize_arrow.png
- src/badguy/willowisp.cpp
- src/badguy/willowisp.hpp
- src/editor/marker_object.cpp
- src/editor/marker_object.hpp
- src/editor/node_marker.cpp
- src/editor/node_marker.hpp
- src/editor/resize_marker.cpp
- src/editor/resize_marker.hpp
- src/object/camera.cpp
- src/object/camera.hpp
- src/object/coin.cpp
- src/object/coin.hpp
- src/object/path.cpp
- src/object/path.hpp
- src/object/path_gameobject.cpp
- src/object/path_gameobject.hpp
- src/object/path_object.cpp
- src/object/path_object.hpp
- src/object/path_walker.cpp
- src/object/path_walker.hpp
- src/object/platform.cpp
- src/object/platform.hpp
- src/object/tilemap.cpp
- src/object/tilemap.hpp

</details>



This page documents the implementation of paths and path-following moving objects in SuperTux. It covers the core classes and systems enabling complex movement behaviors such as platforms moving on predefined paths, coins traveling along paths, and the camera optionally following a path (e.g., in autoscroll mode). The main components explained here are `Path`, `PathWalker`, `PathObject`, and path-using game objects like `Platform`, `Coin`, `TileMap`, and `Camera`.

---

## Overview and Purpose

SuperTux uses a modular and reusable paths system that allows game objects to move along arbitrary paths defined in level data. This enables features like moving platforms, auto-scrolling cameras, enemies or collectibles with scripted movements, and tilemaps that follow a route.

**Key primary classes:**

- `Path`: Represents a geometric path consisting of nodes with optional Bezier curve handles, timing, easing functions, and walking modes.
- `PathWalker`: Controls the traversal of a `Path` for a game object, maintaining progression state through the nodes and providing current position.
- `PathObject`: Base class for objects that move along a path or have an associated `PathWalker`.
- `Platform`, `Coin`, `TileMap`, `Camera`: Various game objects that inherit from `PathObject` and implement position updates by following paths.

This design cleanly separates path geometry and node timing (`Path`), movement state and interpolation (`PathWalker`), and object integration (`PathObject` and descendants). It also leverages easing and Bezier interpolation for smooth and flexible motion.

---

## 3.6.1 Path: Defining Movement Routes

**Class:** `Path` ([src/object/path.hpp:47-124](), [src/object/path.cpp:19-224]())

The `Path` class models a sequence of nodes representing points in 2D space which a game object can follow. Each node contains:

- `position` (Vector): The node's coordinate.
- Bezier curve handles: `bezier_before` and `bezier_after` (Vector), defining tangents for smooth curves between nodes.
- `time` (float): The duration to travel from this node to the next.
- `speed` (float): Speed hints used in level editor (not controlling runtime movement).
- `easing` (EasingMode): The easing function applied while transitioning from this node to the next.

Paths globally have settings:

- `m_mode` (`WalkMode` enum): Indicates movement pattern along nodes. Options:
  - `ONE_SHOT`: Move from first to last node and then stop.
  - `PING_PONG`: Move forward through nodes then reverse direction repeatedly.
  - `CIRCULAR`: Loop continuously through nodes.
- `m_adapt_speed` (bool): Whether travel speed adapts for Bezier curvature, affecting interpolation (constant-time vs arc-length parametrization).

**Key functions:**

- `read(const ReaderMapping&)`: Parse path nodes and settings from data.
- `save(Writer&)`: Serialize path.
- `get_nearest_node_idx(Vector)`: Returns index of node nearest a given point.
- `get_farthest_node_idx(Vector)`: Returns index of farthest node from a point.
- `move_by(Vector)`: Shifts all nodes by an offset vector.
- `is_valid()`: Returns `false` if no nodes exist.

**Nodes are stored in:** `std::vector<Path::Node> m_nodes`.

This allows arbitrary paths with curved segments, supporting complex trajectories for moving objects.

---

## 3.6.2 PathWalker: Traversing Paths with State

**Class:** `PathWalker` ([src/object/path_walker.hpp:17-98](), [src/object/path_walker.cpp:17-247]())

`PathWalker` manages the current state of an object moving along a `Path`. It tracks which nodes the object is between, progress between them, and movement direction, enabling smooth position retrieval during updates.

**Key members:**

- `m_path_uid`: Unique ID to find the `PathGameObject` holding the path.
- `m_running` (bool): Whether the walking is actively advancing.
- `m_current_node_nr`, `m_next_node_nr` (indices): Current and next nodes on the path.
- `m_stop_at_node_nr`: Node index where walking should stop (-1 = no stop).
- `m_node_time`: Fractional progress between current and next node (0.0 to 1.0).
- `m_node_mult`: Inverse of node's `time` duration (used for increment scaling).
- `m_walking_speed` (float): Speed multiplier, can reverse direction with negative value.
- `m_running` control flow handles for start/stop and directional changes.

**Movement update (`update(float dt_sec)`):**

- Advances state by `dt_sec` scaled by speed and easing to increment `m_node_time`.
- When `m_node_time` reaches 1, advances to the next node based on walk mode (`ONE_SHOT`, `PING_PONG`, `CIRCULAR`).
- Supports going backwards for ping-pong mode.
- Stops if the target node is reached.

**Position calculation (`get_pos(Sizef object_size, Handle handle)`):**

- Retrieves interpolation along the Bezier curve between current and next node.
- Uses either constant-time or length-adapted Bezier interpolation depending on `Path`'s `m_adapt_speed`.
- Applies easing functions dynamically based on node properties.
- Applies the `Handle` positional offset/scalar adjustment to get final object position on path.

**Control methods:**

- `goto_node(int node_idx)`: Sets the target node to move to.
- `jump_to_node(int node_idx, bool instantaneous)`: Immediate teleport to a node.
- `start_moving()`, `stop_moving()`: Control playback state.

`PathWalker` thus encapsulates traversal logic and smooth movement behavior along complex `Path`s.

---

## 3.6.3 PathObject: Base Class for Path-Following Objects

**Class:** `PathObject` (defined in `src/object/path_object.hpp` but implementations visible in derived classes)

`PathObject` provides base functionality for objects that move along a path. It integrates with the `PathWalker` and maintains a `PathHandle` to control positional anchors.

Key responsibilities:

- Managing linkage to a path game object.
- Providing and initializing a `PathWalker` for traversal.
- Loading and saving path-related state (e.g., current node).
- Respond to editor mode changes to sync path with editor interactions.
- Applying path position to the object's position in updates.

Derived classes override or extend these aspects for specific object types.

---

## 3.6.4 Moving Objects Using Paths

The SuperTux codebase features multiple object types inheriting from `PathObject` to enable specific path-following gameplay elements.

### TileMap (`TileMap`)

- A grid of tiles that can be marked as solid or not and optionally moved along a path.
- Inherits `PathObject` and `LayerObject`.
- Supports parsing tile data, resizing, and setting solidity.
- On path update, `TileMap` sets its offset or position according to path position plus optional offset.
- Solid tilemaps moving on a path can push players or objects standing on them.
- Supports alpha fading and tinting while moving.
- Path integration initialized during construction and supports starting node selection.
- Position updated each frame with `update()`.
- Example: platforms or conveyor belts moving tile blocks.

### Platform (`Platform`)

- Represents a platform object players can stand on.
- Inherits `MovingSprite` and `PathObject`.
- Automatically or manually moves along a path.
- Can pick destination nodes automatically based on player contact and proximity.
- Updates its collision bounding box position based on path location.
- Player collisions are detected to update moving state.
- Path movement updates speed and movement vectors.
- Supports jumping immediately to a specific node.
- Used for flying/moving platforms in levels.

### Coin (`Coin`)

- Collectible object that can optionally move along a path.
- Inherits `MovingSprite` and `PathObject`.
- Supports starting node selection and offset for path position.
- Updates position from its `PathWalker` unless coming from a tilemap background.
- Plays collection sound and triggers scripts on collect.
- Can be retro style or normal type, affecting sprite.
- Path allows creating moving coins on platforms or following patrol routes.

### Camera (`Camera`)

- The game camera that controls visible viewport in a level.
- Inherits `LayerObject` and `PathObject`.
- Supports multiple modes including `NORMAL` (usually following player) and `AUTOSCROLL`.
- In `AUTOSCROLL` mode, camera moves along a provided path automatically.
- Maintains internal state with translation vector and scale.
- Shaking, earthquake effect, smooth easing scaling are supported.
- Path integration allows scripting and editor control.
- Smoothly interpolates between path nodes using easing.
- This allows scripted camera movements or constrained camera scroll.

---

## 3.6.5 Data Flow and Key Interactions

The following diagram shows how paths and walkers connect to game objects and their update cycle:

```mermaid
flowchart TD
  A[PathGameObject] -->|holds| B[Path]
  C[PathWalker] -->|fetches| B
  C -->|updates progression| C
  D[PathObject]
  E[Platform] --> D
  F[Coin] --> D
  G[TileMap] --> D
  H[Camera] --> D

  D -->|has| C
  D -->|follows| B

  subgraph UpdateLoop
    direction LR
    I[Game Loop Update] --> D
    D --> C
    C --> B
    D -->|set position| J[Object Position]
  end
```

- A `PathGameObject` contains a `Path` with nodes and settings.
- Each `PathObject` has a `PathWalker` referencing a path via UID.
- On each update cycle, the `PathWalker` advances along the path based on elapsed time and speed.
- The `PathObject` uses the `PathWalker` to get the current interpolated position and applies it to the game object's position or offset.
- Objects like Platforms, Coins, Tilemaps, and even the Camera inherit from `PathObject` to use the path following features.

---

## 3.6.6 Path Node and Movement Modes

Paths support three walking modes controlling how the nodes are traversed:

| Mode       | Behavior                                                     |
|------------|--------------------------------------------------------------|
| ONE_SHOT   | Move once from first to last node, then stop                 |
| PING_PONG  | Move forward through nodes, then reverse back repeatedly     |
| CIRCULAR   | Move through nodes in a loop continuously                    |

`PathWalker` implements logic to advance or go back nodes depending on mode and speed sign.

---

## 3.6.7 Easing and Bezier Interpolation

When moving between nodes, movement is interpolated with:

- Bézier curves defined by node positions and bezier_before/after handles.
- Easing functions per node, producing variable speed like acceleration or easing out.
- When `m_adapt_speed` is disabled, bezier points are sampled by length for constant velocity.
- Otherwise, time-based interpolation is used, adjusting speed for curve length.

This provides visually smooth and configurable path movement.

---

## 3.6.8 Details for Specific Classes

### `Path` Class Highlights

```cpp
class Path final {
public:
  class Node {
  public:
    Vector position;
    Vector bezier_before;
    Vector bezier_after;
    float time;
    float speed;
    EasingMode easing;
  };

  std::vector<Node> m_nodes;
  WalkMode m_mode;
  bool m_adapt_speed;

  void read(const ReaderMapping& reader);
  void save(Writer& writer);
  int get_nearest_node_idx(const Vector& reference_point) const;
  int get_farthest_node_idx(const Vector& reference_point) const;
  void move_by(const Vector& shift);
  bool is_valid() const { return !m_nodes.empty(); }
};
```
- Loading/saving path nodes.
- Node selection functions for e.g., platform autopilot decision.
- Movement modes control loop/stop behavior.

### `PathWalker` Core Methods

```cpp
class PathWalker {
public:
  void update(float dt_sec);
  Vector get_pos(const Sizef& object_size, const Handle& handle) const;
  void goto_node(int node_idx);
  void jump_to_node(int node_idx, bool instantaneous);
  void start_moving();
  void stop_moving();
private:
  int m_current_node_nr;
  int m_next_node_nr;
  float m_node_time;
  float m_node_mult;
  float m_walking_speed;
  bool m_running;
};
```
- Tracks progression and updates node indices.
- Provides current interpolated position on path.
- Controls movement start/stop and immediate node jumps.

### `PathObject` Interface

- Holds `PathWalker` instance.
- Initializes path references and movement.
- Applies path positions to derived class object position.
- Saves and restores path-related state.
- Integrates with editor for path editing support.

### Derived Path-Following Objects Usage

- They override `update()` to:
  - Call `get_walker()->update(dt_sec)` to advance along the path.
  - Get new position from `get_walker()->get_pos(...)`.
  - Apply position or movement deltas accordingly.
- They store `m_starting_node` to define initial path node on spawn.
- Can respond to editor mode and commands to jump to nodes.

---

## 3.6.9 Mermaid Diagram: Path Concepts Mapped to Code

```mermaid
classDiagram
  class Path {
    +std::vector<Node> m_nodes
    +WalkMode m_mode
    +bool m_adapt_speed
    +void read(ReaderMapping&)
    +void save(Writer&)
    +int get_nearest_node_idx(Vector)
    +int get_farthest_node_idx(Vector)
    +void move_by(Vector)
    +bool is_valid()
  }
  class Node {
    +Vector position
    +Vector bezier_before
    +Vector bezier_after
    +float time
    +float speed
    +EasingMode easing
  }
  Path "1" -- "many" Node : contains

  class PathWalker {
    +void update(float)
    +Vector get_pos(Sizef, Handle)
    +void goto_node(int)
    +void jump_to_node(int, bool)
    +void start_moving()
    +void stop_moving()
  }

  class PathObject {
    +PathWalker m_path_walker
    +void init_path(...)
    +virtual void update(float) = 0
  }

  class Platform {
    +void finish_construction()
    +void update(float)
    +void jump_to_node(int)
  }

  class Coin {
    +void update(float)
    +void collect()
  }

  class TileMap {
    +void update(float)
    +void parse_tiles(ReaderMapping&)
  }

  class Camera {
    +enum Mode { NORMAL, MANUAL, FREE, AUTOSCROLL, SCROLLTO }
    +Mode m_mode
    +void update(float)
    +void reset(Vector)
    +std::pair<Vector,float> get_predicted_transform(float)
  }

  PathObject o-- PathWalker : "has a"
  PathWalker ..> Path : "uses"
  Platform --|> PathObject : "inherits"
  Coin --|> PathObject : "inherits"
  TileMap --|> PathObject : "inherits"
  Camera --|> PathObject : "inherits"
```

---

## 3.6.10 Runtime Sequence: Object Following a Path

```mermaid
sequenceDiagram
  participant GO as Game Object (Platform/Coin/Camera/TileMap)
  participant PW as PathWalker
  participant P as Path

  Note over GO: Initialization
  GO->>PW: init_path() from path UID
  PW->>P: get_path() by UID
  P-->>PW: return path nodes and data
  PW-->>GO: initialization done

  Note over GO: Each Frame Update
  GO->>PW: update(dt)
  PW->>P: fetch nodes, easing, time information
  PW-->>PW: advance node, update local state (m_node_time etc)
  PW->>P: get Bezier points for interpolation
  P-->>PW: interpolated position
  PW-->>GO: get_pos(object_size, handle)
  GO->>GO: set position/movement accordingly
```

---

## Summary

The "Paths & Moving Objects" system in SuperTux is a flexible, data-driven movement system enabling:

- Definition of detailed paths with nodes, cubic Bezier curves, and easing.
- Playback control via `PathWalker`, including loop types and motion direction.
- Game objects (`Platform`, `Coin`, `TileMap`, `Camera`) adapting their positions smoothly along these paths.
- Integration with the editor and scripting for dynamic level design.

This architecture allows levels to contain complex moving elements, enriching gameplay with minimal coupling between movement definition and individual object logic.

---

### Sources

- `src/object/path.hpp` [19-124]()
- `src/object/path.cpp` [19-224]()
- `src/object/path_walker.hpp` [17-248]()
- `src/object/path_walker.cpp` [17-248]()
- `src/object/path_object.hpp` (implied)
- `src/object/platform.hpp` [17-92]()
- `src/object/platform.cpp` [17-205]()
- `src/object/coin.hpp` [17-116]()
- `src/object/coin.cpp` [17-248]()
- `src/object/tilemap.hpp` [17-190]()
- `src/object/tilemap.cpp` [17-245]()
- `src/object/camera.hpp` [35-193]()
- `src/object/camera.cpp` [17-239]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/audio/sound_file.cpp
- src/object/draggable_region.cpp
- src/object/draggable_region.hpp
- src/physfs/physfs_sdl.cpp
- src/video/canvas.cpp
- src/video/canvas.hpp
- src/video/compositor.cpp
- src/video/compositor.hpp
- src/video/drawing_context.cpp
- src/video/drawing_context.hpp
- src/video/drawing_request.hpp
- src/video/drawing_transform.hpp
- src/video/gl/gl_painter.cpp
- src/video/gl/gl_painter.hpp
- src/video/gl/gl_renderer.hpp
- src/video/gl/gl_video_system.cpp
- src/video/gl/gl_video_system.hpp
- src/video/null/null_painter.cpp
- src/video/null/null_painter.hpp
- src/video/painter.hpp
- src/video/renderer.hpp
- src/video/sdl/sdl_painter.cpp
- src/video/sdl/sdl_painter.hpp
- src/video/sdl/sdl_video_system.cpp
- src/video/sdl/sdl_video_system.hpp
- src/video/sdl_surface.cpp
- src/video/sdl_surface.hpp
- src/video/video_system.cpp
- src/video/video_system.hpp

</details>



The SuperTux rendering system is responsible for drawing all visual elements to the screen. It abstracts over different graphics backends (OpenGL and SDL), manages transformation stacks and draw layers, and supports advanced visual effects such as lighting, parallax scrolling, and weather phenomena.

This page gives a high-level overview of the rendering architecture and components. Detailed technical aspects are covered in the linked child pages:
- Video System & Drawing (#4.1)
- Camera System (#4.2)
- Tile System (#4.3)
- Environmental Effects (#4.4)
- Sprites, Textures & Fonts (#4.5)

## Core Architecture

Rendering in SuperTux uses a layered abstraction with clear separation of concerns:

```mermaid
flowchart TD
    GO["Game Objects\n(e.g. Tux, enemies)\ncall draw(DrawingContext&)"]
    DC["DrawingContext\n(manages transform stack, canvases)"]
    Canvas["Canvas\n(collects drawing requests)"]
    DR["DrawingRequest\n(several types)"]
    VS["VideoSystem\n(abstraction over GL/SDL/null backends)"]
    Renderer["Renderer\n(manages render targets)"]
    Painter["Painter\n(draws primitives)"]
    Compositor["Compositor\n(blends final images and lightmaps)"]

    GO --> DC
    DC --> Canvas
    Canvas --> DR
    Canvas --> VS
    VS --> Renderer
    Renderer --> Painter
    VS --> Compositor
```

Game objects issue draw commands using a `DrawingContext`, which maintains a stack of transforms for position, scale, flip, and alpha. These draw calls are converted into lightweight `DrawingRequest` objects stored in `Canvas`es.

During the frame’s rendering, requests are sorted by layer and dispatched to appropriate `Renderer` and `Painter` objects within the `VideoSystem`. The `Compositor` then blends images (color map and lightmap) to produce the final frame.

Sources: [src/video/drawing_context.hpp](), [src/video/canvas.hpp](), [src/video/drawing_request.hpp](), [src/video/video_system.hpp](), [src/video/renderer.hpp](), [src/video/compositor.cpp]()

## VideoSystem: Rendering Backend Abstraction

`VideoSystem` is the core interface for rendering backends. It manages the display window, rendering contexts, and texture management.

SuperTux implements two main `VideoSystem` subclasses:

```mermaid
classDiagram
    class VideoSystem {
        +get_renderer() Renderer&
        +get_lightmap() Renderer&
        +get_back_renderer() Renderer*
        +new_texture(SDL_Surface&, Sampler) TexturePtr
        +flip()
        +get_viewport() const Viewport&
    }
    
    class GLVideoSystem {
        -m_context : GLContext*
        -m_renderer : GLScreenRenderer*
        -m_lightmap : GLTextureRenderer*
        -m_back_renderer : GLTextureRenderer*
    }
    
    class SDLVideoSystem {
        -m_sdl_renderer : SDL_Renderer*
        -m_renderer : SDLScreenRenderer*
        -m_lightmap : SDLTextureRenderer*
    }
    
    VideoSystem <|-- GLVideoSystem
    VideoSystem <|-- SDLVideoSystem
```

- `GLVideoSystem` leverages OpenGL (core 3.3 or OpenGL 2) for hardware accelerated rendering.
- `SDLVideoSystem` uses SDL_Renderer as a fallback or on platforms where OpenGL may be unavailable.

The `VideoSystem` is responsible for creating the rendering window, managing the viewport, supporting vertical sync, creating textures from images, and presenting the final frame via screen flipping.

Sources: [src/video/video_system.hpp](), [src/video/gl/gl_video_system.cpp](), [src/video/sdl/sdl_video_system.cpp]()

## DrawingContext and Canvas: Managing Drawing Requests

`DrawingContext` acts as the primary container for drawing state. It holds a stack of `DrawingTransform`s that keep track of current translation, scale, flip flags, alpha transparency, and viewport rectangle.

`DrawingContext` owns two `Canvas`es:

- **Colormap Canvas**: For normal colored visuals.
- **Lightmap Canvas**: For lights and shadows.

```mermaid
classDiagram
    class DrawingContext {
        -m_video_system : VideoSystem&
        -m_transform_stack : vector~DrawingTransform~
        -m_colormap_canvas : Canvas
        -m_lightmap_canvas : Canvas
        +color() Canvas&
        +light() Canvas&
        +push_transform()
        +pop_transform()
        +get_cliprect() Rectf
        +set_translation(Vector)
        +set_scale(float)
    }

    class Canvas {
        -m_context : DrawingContext&
        -m_requests : vector~DrawingRequest*~
        +draw_surface(...)
        +draw_filled_rect(...)
        +draw_gradient(...)
        +render(Renderer&, Filter)
        +clear()
    }

    class DrawingTransform {
        +translation : Vector
        +scale : float
        +flip : Flip
        +alpha : float
        +viewport : Rect
    }

    DrawingContext "1" -- "2" Canvas : "contains"
    DrawingContext "1" -- "*" DrawingTransform : "manages"
```

Draw calls from game objects use `DrawingContext` to push/pop transforms and issue drawing operations that are stored in the canvases as `DrawingRequest`s. The transform stack enables nested coordinate space changes (e.g. camera scrolling, object scaling).

Sources: [src/video/drawing_context.cpp](), [src/video/drawing_context.hpp](), [src/video/canvas.cpp]()

## Drawing Requests: Representing Draw Calls

Drawing operations are stored as `DrawingRequest` instances of various types:

```mermaid
classDiagram
    class DrawingRequest {
        +layer : int
        +flip : Flip
        +alpha : float
        +blend : Blend
        +viewport : Rect
        +request : variant~TextureRequest, GradientRequest, FillRectRequest, ...
    }

    class TextureRequest {
        +texture : Texture*
        +displacement_texture : Texture*
        +srcrects : vector~Rectf~
        +dstrects : vector~Rectf~
        +angles : vector~float~
        +color : Color
    }

    class GradientRequest {
        +top : Color
        +bottom : Color
        +direction : GradientDirection
        +region : Rectf
    }

    class FillRectRequest {
        +rect : Rectf
        +color : Color
        +radius : float
        +blur : int
    }

    DrawingRequest <|-- TextureRequest
    DrawingRequest <|-- GradientRequest
    DrawingRequest <|-- FillRectRequest
    DrawingRequest <|-- LineRequest
    DrawingRequest <|-- TriangleRequest
    DrawingRequest <|-- InverseEllipseRequest
    DrawingRequest <|-- GetPixelRequest
```

These requests allow batching and sorting by drawing layer, improving performance and correct rendering order.

Sources: [src/video/drawing_request.hpp](), [src/video/canvas.cpp:58-100]()

## Renderers and Painters: Backend-Specific Drawing

Rendering targets are represented by `Renderer` classes. Each `Renderer` exposes a `Painter` object responsible for the low-level drawing calls.

```mermaid
classDiagram
    class Renderer {
        +start_draw()
        +end_draw()
        +get_painter() Painter&
        +get_rect() Rect
        +get_logical_size() Size
        +get_texture() TexturePtr
    }

    class GLRenderer {
        -m_painter : GLPainter
    }

    class SDLRenderer {
        -m_painter : SDLPainter
    }

    class Painter {
        +draw_texture(TextureRequest&)
        +draw_gradient(GradientRequest&)
        +draw_filled_rect(FillRectRequest&)
        +draw_line(LineRequest&)
        +draw_triangle(TriangleRequest&)
        +clear(Color&)
    }

    class GLPainter {
        -m_vertices : vector~float~
        -m_uvs : vector~float~
    }

    class SDLPainter {
        -m_cliprect : Rect
    }

    Renderer <|-- GLRenderer
    Renderer <|-- SDLRenderer
    Painter <|-- GLPainter
    Painter <|-- SDLPainter
    GLRenderer --> GLPainter
    SDLRenderer --> SDLPainter
```

The `GLPainter` uses OpenGL for rendering textured quads, gradients, shapes, and handles blending. The `SDLPainter` uses SDL’s 2D API to render to surfaces or textures.

Sources: [src/video/renderer.hpp](), [src/video/gl/gl_painter.cpp](), [src/video/sdl/sdl_painter.cpp]()

## Rendering Pipeline Overview

The draw pipeline proceeds as follows:

```mermaid
flowchart TD
    GO["Game Objects\ncall draw()"] --> DC["DrawingContext"]
    DC --> CC["Colormap Canvas"]
    DC --> LC["Lightmap Canvas"]
    CC --> DR["Sort DrawingRequests by layer"]
    LC --> DR
    subgraph Composition
      RenderLight["Render Lightmap"]
      RenderColorBelow["Render Colormap below lightmap"]
      ApplyLight["Multiply Blend Lightmap on Colormap"]
      RenderColorAbove["Render Colormap above lightmap"]
    end
    DR --> RenderColorBelow
    DR --> RenderLight
    RenderLight --> ApplyLight
    RenderColorBelow --> ApplyLight
    ApplyLight --> RenderColorAbove
    RenderColorAbove --> Flip["Present Frame (flip)"]
```

1. **Draw Calls**: Game objects issue draw commands on the `DrawingContext`.
2. **Request Collection**: Requests are collected into colormap and lightmap canvases.
3. **Sorting**: Requests are sorted by their `layer` field.
4. **Rendering and Composition**:
   - Render colormap elements below the lightmap
   - Render the lightmap (lighting and shadows)
   - Apply the lightmap on the colormap with multiplicative blending
   - Render colormap elements above the lightmap (e.g. HUD)
5. **Presentation**: The composed frame is presented on screen with a flip.

Sources: [src/video/compositor.cpp:62-146](), [src/video/canvas.cpp:56-111]()

## Layering System

Layers control draw order in SuperTux. Lower layers appear behind higher layers. Some key layers used:

| Layer Constant           | Numerical Value | Description           |
|-------------------------|-----------------|-----------------------|
| `LAYER_BACKGROUND0`      | -300            | Lowest background     |
| `LAYER_BACKGROUND1`      | -200            | Background            |
| `LAYER_BACKGROUND2`      | -100            | Background            |
| `LAYER_TILES`            | 0               | Tilemaps              |
| `LAYER_OBJECTS`          | 100             | Regular game objects  |
| `LAYER_FOREGROUND_OBJECTS`| 200            | Foreground objects    |
| `LAYER_FOREGROUND`       | 300             | Foreground effects    |
| `LAYER_HUD`              | 1000            | Heads-up display (HUD)|
| `LAYER_GUI`              | 1200            | GUI elements          |

Game objects specify which layer to draw on, allowing correct visual stacking.

Sources: [src/video/layer.hpp]()

## Lighting System

SuperTux uses a dynamic lighting system employing a separate **lightmap** channel. Lighting elements are drawn into the lightmap canvas and later combined multiplicatively with the colormap.

```mermaid
flowchart LR
    Background["Background Layers"] --> ColorCanvas["Colormap Canvas"]
    Tiles["Tiles & Objects"] --> ColorCanvas
    Lights["Light Sources"] --> LightCanvas["Lightmap Canvas"]
    Ambient["Ambient Light"] --> LightCanvas
    ColorCanvas --> Compositor["Compositor"]
    LightCanvas --> Compositor
    Compositor --> Final["Final Frame (combined)"]
```

Features include:
- Ambient lighting (adjusted via `DrawingContext::set_ambient_color`)
- Dynamic point lights or light sources rendered on lightmap
- Visual effects such as lightning flashes implemented with lightmap interactions

Sources: [src/video/compositor.cpp:62-146](), [src/object/thunderstorm.cpp:134-143]()

## Special Visual Effects

### Background and Parallax Scrolling

Parallax scrolling gives depth by moving backgrounds at variable speeds relative to the main camera. Controlled by `m_parallax_speed` property (0.0 fixed, 1.0 same speed as foreground).

Sources: [src/object/background.cpp:493-499]()

### Gradients

The `Gradient` class draws color gradients in backgrounds with configurable direction modes (vertical, horizontal, sector-wide).

Sources: [src/object/gradient.cpp:264-288]()

### Particle Systems

Particle effects like snow, rain, clouds, and ghosts are efficiently rendered via sprite batching.

Sources: [src/object/particlesystem.cpp:78-132](), [src/object/snow_particle_system.cpp](), [src/object/rain_particle_system.cpp](), [src/object/cloud_particle_system.cpp]()

### Weather Effects

Lightning flashes and related visual effects are implemented by drawing full-screen gradients with additive blending on the lightmap.

Sources: [src/object/thunderstorm.cpp:134-143]()

## Performance Considerations

SuperTux employs multiple optimization techniques in rendering:
- **Batching**: Grouping draw calls of the same texture and parameters to reduce API overhead.
- **Sorting**: Requests sorted by layer minimize state changes.
- **Clipping & Culling**: Off-screen elements are skipped.
- **Memory Management**: Draw requests use `obstack` for efficient pooled allocations.

These techniques improve frame rate, especially on complex levels with numerous objects.

Sources: [src/video/canvas.cpp:56-111](), [src/video/gl/gl_painter.cpp:83-86]()

---

For detailed descriptions of the components, refer to the child pages:
- [Video System & Drawing](#4.1)
- [Camera System](#4.2)
- [Tile System](#4.3)
- [Environmental Effects](#4.4)
- [Sprites, Textures & Fonts](#4.5)


Sources:  
[src/video/drawing_context.hpp](), [src/video/canvas.hpp](), [src/video/drawing_request.hpp](), [src/video/video_system.hpp](), [src/video/renderer.hpp](), [src/video/gl/gl_video_system.cpp](), [src/video/sdl/sdl_video_system.cpp](), [src/video/compositor.cpp](), [src/video/gl/gl_painter.cpp](), [src/video/sdl/sdl_painter.cpp](), [src/video/layer.hpp](), [src/object/background.cpp](), [src/object/gradient.cpp](), [src/object/particlesystem.cpp](), [src/object/thunderstorm.cpp]()

---

# Page: Video System & Drawing

# Video System & Drawing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.h.in
- data/shader/shader100.frag
- data/shader/shader100.vert
- data/shader/shader330.frag
- data/shader/shader330.vert
- src/audio/sound_file.cpp
- src/control/mobile_controller.cpp
- src/control/mobile_controller.hpp
- src/object/draggable_region.cpp
- src/object/draggable_region.hpp
- src/physfs/physfs_sdl.cpp
- src/video/canvas.cpp
- src/video/canvas.hpp
- src/video/compositor.cpp
- src/video/compositor.hpp
- src/video/drawing_context.cpp
- src/video/drawing_context.hpp
- src/video/drawing_request.hpp
- src/video/drawing_transform.hpp
- src/video/gl.hpp
- src/video/gl/gl20_context.cpp
- src/video/gl/gl20_context.hpp
- src/video/gl/gl33core_context.cpp
- src/video/gl/gl33core_context.hpp
- src/video/gl/gl_context.hpp
- src/video/gl/gl_painter.cpp
- src/video/gl/gl_painter.hpp
- src/video/gl/gl_pixel_request.cpp
- src/video/gl/gl_pixel_request.hpp
- src/video/gl/gl_program.cpp
- src/video/gl/gl_program.hpp
- src/video/gl/gl_renderer.hpp
- src/video/gl/gl_screen_renderer.cpp
- src/video/gl/gl_screen_renderer.hpp
- src/video/gl/gl_shader.cpp
- src/video/gl/gl_shader.hpp
- src/video/gl/gl_texture_renderer.cpp
- src/video/gl/gl_texture_renderer.hpp
- src/video/gl/gl_vertex_arrays.cpp
- src/video/gl/gl_vertex_arrays.hpp
- src/video/gl/gl_video_system.cpp
- src/video/gl/gl_video_system.hpp
- src/video/null/null_painter.cpp
- src/video/null/null_painter.hpp
- src/video/null/null_video_system.cpp
- src/video/null/null_video_system.hpp
- src/video/painter.hpp
- src/video/renderer.hpp
- src/video/sampler.cpp
- src/video/sampler.hpp
- src/video/sdl/sdl_painter.cpp
- src/video/sdl/sdl_painter.hpp
- src/video/sdl/sdl_video_system.cpp
- src/video/sdl/sdl_video_system.hpp
- src/video/sdl_surface.cpp
- src/video/sdl_surface.hpp
- src/video/sdlbase_video_system.cpp
- src/video/sdlbase_video_system.hpp
- src/video/video_system.cpp
- src/video/video_system.hpp
- src/video/viewport.cpp
- src/video/viewport.hpp

</details>



This page documents the rendering system in SuperTux, explaining the video system architecture, drawing pipeline, and how various components interact to render the game on screen. For information about the Camera System, see [Camera System](#4.2).

## 1. Overview

SuperTux's rendering architecture consists of a flexible, layered system that abstracts low-level rendering APIs (like OpenGL and SDL) into a unified framework. At a high level, the process flows as follows:

1. Game objects request drawing operations through a `DrawingContext`.
2. Drawing operations are collected and sorted by a `Canvas`.
3. A `Renderer` manages the rendering target (screen or texture).
4. A `Painter` performs the actual drawing operations.
5. The `VideoSystem` orchestrates the entire process and handles platform-specific details.

This architecture allows SuperTux to support multiple rendering backends while providing a consistent API for the game code.

```mermaid
flowchart TB
    subgraph "GameObjects"
        GameObject
    end

    subgraph "DrawingAPI"
        DrawingContext["DrawingContext"]
        Canvas["Canvas"]
        DrawingRequest["DrawingRequest"]
    end

    subgraph "RenderingSystem"
        VideoSystem["VideoSystem"]
        Renderer["Renderer"]
        Painter["Painter"]
    end

    GameObject --> DrawingContext
    DrawingContext --> Canvas
    Canvas --> DrawingRequest
    DrawingRequest --> Renderer
    Renderer --> Painter
    VideoSystem --> Renderer
```

Sources:  
[src/video/drawing_context.hpp]()  
[src/video/canvas.hpp]()  
[src/video/video_system.hpp]()  
[src/video/renderer.hpp]()  
[src/video/painter.hpp]()

## 2. Video System

The `VideoSystem` is the central component that abstracts the rendering backend and provides access to renderers. It is responsible for initializing video hardware, creating windows, managing screen resources, and providing rendering contexts.

### 2.1 Video System Types

SuperTux provides multiple implementations of the abstract `VideoSystem` interface:

| Type           | Class            | Description                                               |
|----------------|------------------|-----------------------------------------------------------|
| SDL            | `SDLVideoSystem` | Uses SDL's 2D rendering API for broad compatibility.      |
| OpenGL Auto    | `GLVideoSystem`  | Automatically selects OpenGL version at runtime.          |
| OpenGL 3.3 Core| `GLVideoSystem`  | Modern OpenGL with core profile using GLSL shaders.       |
| OpenGL 2.0     | `GLVideoSystem`  | Legacy OpenGL with fixed function pipeline.               |
| Null           | `NullVideoSystem`| Dummy backend for headless operation (testing/debugging). |

The user can configure the preferred video system via the options menu, which persists in configuration.

```mermaid
classDiagram
    class VideoSystem {
        <<abstract>>
        + get_renderer() Renderer&
        + get_lightmap() Renderer&
        + get_back_renderer() Renderer*
        + new_texture() TexturePtr
        + get_viewport() const Viewport&
        + apply_config()
        + flip()
        + set_vsync()
        + make_screenshot()
    }
    VideoSystem <|-- GLVideoSystem
    VideoSystem <|-- SDLVideoSystem
    VideoSystem <|-- NullVideoSystem

    class GLVideoSystem {
        - m_context: GLContext*
        - m_renderer: GLScreenRenderer*
        - m_lightmap: GLTextureRenderer*
    }

    class SDLVideoSystem {
        - m_sdl_renderer: SDL_Renderer*
        - m_renderer: SDLScreenRenderer*
        - m_lightmap: SDLTextureRenderer*
    }
```

Sources:  
[src/video/video_system.hpp]()  
[src/video/video_system.cpp:38-92]()  
[src/video/gl/gl_video_system.hpp]()  
[src/video/sdl/sdl_video_system.hpp]()  
[src/supertux/menu/video_system_menu.cpp]()

### 2.2 Renderer Types

Each `VideoSystem` exposes several renderers for different purposes:

- **Main Renderer**: For rendering the main game scene to the screen.
- **Lightmap Renderer**: For rendering the lighting overlay.
- **Back Renderer**: Optional renderer used mainly in OpenGL for special background effects.

Example backend specifics:

- OpenGL uses `GLScreenRenderer` (main), `GLTextureRenderer` (lightmap and back).
- SDL uses `SDLScreenRenderer` (main) and `SDLTextureRenderer` (lightmap).

```mermaid
flowchart TB
    VideoSystem["VideoSystem"]

    Renderer1["Main Renderer\n(get_renderer())"]
    Renderer2["Lightmap Renderer\n(get_lightmap())"]
    Renderer3["Back Renderer\n(get_back_renderer())"]

    VideoSystem --> Renderer1
    VideoSystem --> Renderer2
    VideoSystem --> Renderer3

    subgraph "OpenGL Backend"
        GLScreenRenderer["GLScreenRenderer (Main)"]
        GLTextureRenderer1["GLTextureRenderer (Lightmap)"]
        GLTextureRenderer2["GLTextureRenderer (Back)"]
    end

    subgraph "SDL Backend"
        SDLScreenRenderer["SDLScreenRenderer (Main)"]
        SDLTextureRenderer["SDLTextureRenderer (Lightmap)"]
    end

    Renderer1 --> GLScreenRenderer
    Renderer1 --> SDLScreenRenderer
    Renderer2 --> GLTextureRenderer1
    Renderer2 --> SDLTextureRenderer
    Renderer3 --> GLTextureRenderer2
```

Sources:  
[src/video/video_system.hpp:68-70]()  
[src/video/gl/gl_video_system.cpp:280-296]()  
[src/video/sdl/sdl_video_system.cpp:99-108]()

## 3. Drawing Pipeline

SuperTux handles drawing via a pipeline that collects drawing requests, sorts them by layer, then renders in an order respecting depth and blending.

```mermaid
flowchart TD
    GameObj["Game Object"] --> DrawCtx["DrawingContext"]
    DrawCtx --> Canvas["Canvas"]
    Canvas --> |"creates"| DrawReq["DrawingRequest"]

    Compositor["Compositor"] --> |"combines"| DrawCtx
    Compositor --> |"render()"| VideoSystem["VideoSystem"]

    VideoSystem --> |"render pipeline"| MainRenderer["Main Renderer"]
    VideoSystem --> |"render pipeline"| LightmapRenderer["Lightmap Renderer"]

    MainRenderer --> |"draw calls"| Painter["Painter"]
    LightmapRenderer --> |"draw calls"| Painter

    DrawReq --> |"sorted by layer"| Painter
```

Sources:  
[src/video/drawing_context.cpp]()  
[src/video/canvas.cpp]()  
[src/video/compositor.cpp]()

### 3.1 DrawingContext and Canvas

- The `DrawingContext` is the primary interface for issuing draw calls. It manages a stack of transformations (`DrawingTransform`) enabling translation, scaling, flip, alpha transparency, and viewport clipping.
- It contains two `Canvas` objects:
  - **Color Canvas** (`m_colormap_canvas`): holds drawing requests for color layers.
  - **Lightmap Canvas** (`m_lightmap_canvas`): holds drawing requests for lightmap layers.

```mermaid
classDiagram
    class DrawingContext {
        - m_colormap_canvas: Canvas
        - m_lightmap_canvas: Canvas
        - m_transform_stack: vector<DrawingTransform>
        - m_ambient_color: Color
        + color() Canvas&
        + light() Canvas&
        + get_cliprect() Rectf
        + push_transform()
        + pop_transform()
        + set_translation(Vector)
        + set_scale(float)
        + set_alpha(float)
    }
    DrawingContext o-- Canvas

    class Canvas {
        - m_context: DrawingContext&
        - m_requests: vector<DrawingRequest*>
        + draw_surface()
        + draw_texture()
        + draw_text()
        + draw_filled_rect()
        + draw_gradient()
        + draw_line()
        + draw_triangle()
        + clear()
        + render(Renderer&, Filter)
    }
    Canvas *-- "many" DrawingRequest
```

Sources:  
[src/video/drawing_context.hpp:41-137]()  
[src/video/canvas.hpp:42-119]()

### 3.2 DrawingRequest Types

A `DrawingRequest` encapsulates one drawable primitive or batch, including its layer, transformation state, and specific drawing parameters. The `request` uses a C++17 variant to hold one of:

- `TextureRequest`: textured surfaces, sprites
- `GradientRequest`: color gradients
- `FillRectRequest`: filled rectangles (with optional radius/blur)
- `InverseEllipseRequest`: inverse ellipse for spotlight effect
- `LineRequest`: simple line primitives
- `TriangleRequest`: triangle primitives
- `GetPixelRequest`: read pixel color requests

```mermaid
classDiagram
    class DrawingRequest {
        <<abstract>>
        + layer: int
        + flip: Flip
        + alpha: float
        + blend: Blend
        + viewport: Rect
        + request: variant<>
    }
    DrawingRequest <|-- TextureRequest
    DrawingRequest <|-- GradientRequest
    DrawingRequest <|-- FillRectRequest
    DrawingRequest <|-- LineRequest
    DrawingRequest <|-- TriangleRequest
    DrawingRequest <|-- InverseEllipseRequest
    DrawingRequest <|-- GetPixelRequest

    class TextureRequest {
        + texture: Texture*
        + displacement_texture: Texture*
        + srcrects: vector<Rectf>
        + dstrects: vector<Rectf>
        + angles: vector<float>
        + color: Color
    }

    class FillRectRequest {
        + rect: Rectf
        + color: Color
        + radius: float
    }
```

Sources:  
[src/video/drawing_request.hpp:34-116]()  
[src/video/canvas.cpp:113-378]()

## 4. Rendering Process

### 4.1 Render Pipeline Flow

- Game objects call drawing functions on a `DrawingContext`.
- This delegates to `Canvas` instances that add `DrawingRequest`s to their internal lists.
- The `Compositor` manages multiple `DrawingContext`s and triggers rendering.
- Before rendering, the `Canvas` sorts requests by layering.
- The requests are passed to a `Renderer`, which uses a `Painter` to perform low-level drawing commands.
- Finally, the `VideoSystem` swaps buffers and presents the frame.

```mermaid
sequenceDiagram
    participant GO as GameObject
    participant DC as DrawingContext
    participant C as Canvas
    participant Comp as Compositor
    participant Ren as Renderer
    participant P as Painter
    participant VS as VideoSystem

    GO->>DC: Draw operations
    DC->>C: Forward draw calls
    C->>C: Create DrawingRequest

    Comp->>DC: Request rendering
    DC->>C: render(renderer)
    C->>C: sort requests by layer
    C->>Ren: send DrawingRequests
    Ren->>P: execute drawing operations

    Comp->>VS: flip buffers
```

Sources:  
[src/video/canvas.cpp:48-111]()  
[src/video/compositor.cpp:52-146]()

### 4.2 Painter Implementations

The `Painter` executes the concrete draw calls on the rendering backend. SuperTux supports at least two implementations:

- **GLPainter**: Uses OpenGL, batching vertices and issuing GPU draw calls.
- **SDLPainter**: Uses SDL_RenderCopy and related SDL 2D APIs.

```mermaid
classDiagram
    class Painter {
        <<abstract>>
        + draw_texture(DrawingRequest&)
        + draw_gradient(DrawingRequest&)
        + draw_filled_rect(DrawingRequest&)
        + draw_line(DrawingRequest&)
        + draw_triangle(DrawingRequest&)
        + draw_inverse_ellipse(DrawingRequest&)
        + clear(Color&)
        + get_pixel(GetPixelRequest&)
        + set_clip_rect(Rect&)
        + clear_clip_rect()
    }
    Painter <|-- GLPainter
    Painter <|-- SDLPainter

    class GLPainter {
        - m_video_system: GLVideoSystem&
        - m_renderer: GLRenderer&
        - m_vertices: vector<float>
        - m_uvs: vector<float>
    }

    class SDLPainter {
        - m_video_system: SDLVideoSystem&
        - m_renderer: Renderer&
        - m_sdl_renderer: SDL_Renderer*
        - m_cliprect: optional<SDL_Rect>
    }
```

Sources:  
[src/video/painter.hpp:24-57]()  
[src/video/gl/gl_painter.cpp]()  
[src/video/sdl/sdl_painter.cpp]()

## 5. Lighting System

SuperTux implements a lighting system via separation into two drawing contexts:

- **Color canvas**: draws regular color tiles and sprites.
- **Lightmap canvas**: draws light and shadow overlays with multiplicative blending.

This enables effects like underwater darkness, cave lighting, and day/night cycles.

### 5.1 Lightmap Composition Flow

```mermaid
flowchart TB
    subgraph "DrawingContexts"
        DC1["DrawingContext 1"]
        DC2["DrawingContext 2"]
    end

    subgraph "Canvases"
        ColorCanvas1["Color Canvas 1"]
        LightCanvas1["Light Canvas 1"]
        ColorCanvas2["Color Canvas 2"]
        LightCanvas2["Light Canvas 2"]
    end

    subgraph "Renderers"
        LightMapRender["Lightmap Renderer"]
        MainRender["Main Renderer"]
    end

    DC1 --> ColorCanvas1
    DC1 --> LightCanvas1
    DC2 --> ColorCanvas2
    DC2 --> LightCanvas2

    LightCanvas1 --> LightMapRender
    LightCanvas2 --> LightMapRender

    ColorCanvas1 --> MainRender
    ColorCanvas2 --> MainRender

    LightMapRender --> |"Blended (Blend.MOD)"| MainRender
```

Sources:  
[src/video/compositor.cpp:63-79]()  
[src/video/compositor.cpp:105-126]()

### 5.2 Ambient Color in DrawingContext

Each `DrawingContext` can have a different ambient color, allowing varied lighting conditions per context (e.g., HUD vs. gameplay).

```cpp
DrawingContext context(video_system, obst, false);
context.set_ambient_color(Color(0.5f, 0.5f, 0.5f)); // Dim the scene to 50% brightness
```

Sources:  
[src/video/drawing_context.hpp:54-56]()  
[src/video/drawing_context.cpp:95-97]()

## 6. Common Drawing Operations

### 6.1 Drawing Surfaces and Textures

The most common rendering operations are performed via `Canvas::draw_surface` variants allowing control over position, rotation, color, and blend mode:

```cpp
// Draw a surface at a position, default layer
context.color().draw_surface(surface, position, LAYER_OBJECTS);

// Draw with additional parameters
context.color().draw_surface(surface, position, angle, color, blend, LAYER_OBJECTS);

// Draw a portion of a surface stretched to destination
context.color().draw_surface_part(surface, srcrect, dstrect, LAYER_OBJECTS);
```

Sources:  
[src/video/canvas.cpp:108-177]()

### 6.2 Drawing Shapes and Primitives

The `Canvas` supports shape primitives such as rectangles, gradients, lines, triangles, and inverse ellipses:

```cpp
// Filled rectangle with color and radius for rounded corners
context.color().draw_filled_rect(rect, Color(1.0f, 0.0f, 0.0f), radius, LAYER_GUI);

// Vertical color gradient rectangle
context.color().draw_gradient(Color::WHITE, Color::BLUE, LAYER_BACKGROUND, VERTICAL, rect);

// Draw a colored line
context.color().draw_line(pos1, pos2, Color::GREEN, LAYER_GUI);

// Draw a colored triangle
context.color().draw_triangle(pos1, pos2, pos3, Color::YELLOW, LAYER_GUI);

// Draw an inverse ellipse (e.g., spotlight mask)
context.color().draw_inverse_ellipse(center, size, Color::BLACK, LAYER_LIGHTMAP);
```

Sources:  
[src/video/canvas.cpp:266-333]()

### 6.3 Drawing Text

Text rendering uses the font system through `Canvas::draw_text`. Text alignment and positioning are supported, plus helper method to center text:

```cpp
// Draw aligned text
context.color().draw_text(font, "Hello World", position, ALIGN_CENTER, LAYER_GUI);

// Draw centered text shortcut
context.color().draw_center_text(font, "Hello World", screen_center, LAYER_GUI);
```

Sources:  
[src/video/canvas.cpp:231-245]()  
[src/video/font.cpp]()

## 7. Layers and Depth Management

SuperTux employs a layering system where each drawing request contains a `layer` integer specifying draw order. Layers with lower values are drawn first; higher values paint over them.

| Layer Constant    | Value   | Purpose                        |
|------------------|---------|--------------------------------|
| `LAYER_BACKGROUND`| 0       | Background elements             |
| `LAYER_TILES`     | 100     | Tiles and static geometry       |
| `LAYER_OBJECTS`   | 200     | Dynamic game objects            |
| `LAYER_FOREGROUND`| 300     | Foreground decorations          |
| `LAYER_GUI`       | 1000    | User interface elements         |
| `LAYER_LIGHTMAP`  | 10000   | Lightmap boundary               |

The `Canvas` internally sorts all drawing requests by their layer before rendering each frame. Requests with identical layers respect ordering of insertion.

Sources:  
[src/video/canvas.cpp:60-67]()

## 8. Coordinate System and Transformations

SuperTux uses a coordinate system with origin (0,0) at top-left. X grows rightward; Y grows downward.

### 8.1 Transformations Stack in DrawingContext

The `DrawingContext` has a stack of `DrawingTransform` states to:

- Translate coordinates
- Scale drawing
- Flip drawing
- Adjust alpha transparency
- Set clipping viewport

Typical usage:

```cpp
// Store current transform state
context.push_transform();

// Apply transformations
context.set_translation(Vector(100, 100));
context.scale(2.0f);
context.set_alpha(0.5f);

// Draw with the current transform applied
context.color().draw_surface(surface, position, LAYER_OBJECTS);

// Restore previous transform
context.pop_transform();
```

Sources:  
[src/video/drawing_context.hpp:57-93]()

### 8.2 Perspective Scaling for Parallax

The `perspective_scale` method modifies the current scale of the transform based on object speed (speed_x, speed_y) to simulate parallax perspective:

```cpp
context.push_transform();
if (context.perspective_scale(speed_x, speed_y)) {
  context.color().draw_surface(surface, position, LAYER_BACKGROUND);
}
context.pop_transform();
```

If the speed is zero or scaling factors are trivial, perspective scaling is skipped.

Sources:  
[src/video/drawing_context.cpp:99-120]()

## 9. Performance Considerations

To optimize rendering many similar objects, `Canvas` supports batching multiple source and destination rectangles with a single surface texture and color:

```cpp
// Batch draw many sub-rectangles of the same surface
context.color().draw_surface_batch(surface, srcrects, dstrects, Color(1.0f, 1.0f, 1.0f), LAYER_OBJECTS);
```

This reduces the number of rendering calls significantly compared to issuing individual draw calls for each.

Sources:  
[src/video/canvas.cpp:185-228]()

---

This completes the detailed technical overview of SuperTux's video system and drawing architecture, emphasizing the rendering backends, drawing primitives, data flow, layering system, and performance optimizations.

# Summary Diagram: Mapping System Components to Code Entities

```mermaid
graph TB
    subgraph "Rendering Backend"
      GLVideoSystem["GLVideoSystem (src/video/gl/gl_video_system.cpp)"]
      SDLVideoSystem["SDLVideoSystem (src/video/sdl/sdl_video_system.cpp)"]
      NullVideoSystem["NullVideoSystem"]
    end

    subgraph "Rendering Pipeline"
      VideoSystem["VideoSystem (src/video/video_system.hpp)"]
      Renderer["Renderer (src/video/renderer.hpp)"]
      Painter["Painter (src/video/painter.hpp)"]
      GLPainter["GLPainter (src/video/gl/gl_painter.cpp)"]
      SDLPainter["SDLPainter (src/video/sdl/sdl_painter.cpp)"]
    end

    subgraph "Drawing API"
      DrawingContext["DrawingContext (src/video/drawing_context.hpp)"]
      Canvas["Canvas (src/video/canvas.hpp)"]
      DrawingRequest["DrawingRequest (src/video/drawing_request.hpp)"]
      DrawingTransform["DrawingTransform"]
    end

    GameObjects["GameObjects"]

    GameObjects --> |"draw calls"| DrawingContext
    DrawingContext --> Canvas
    Canvas --> DrawingRequest
    DrawingRequest --> Renderer
    Renderer --> Painter
    Painter --> GLPainter
    Painter --> SDLPainter
    VideoSystem --> Renderer
    GLVideoSystem --> VideoSystem
    SDLVideoSystem --> VideoSystem
```

Sources:  
[src/video/gl/gl_video_system.cpp]()  
[src/video/sdl/sdl_video_system.cpp]()  
[src/video/video_system.hpp]()  
[src/video/drawing_context.hpp]()  
[src/video/canvas.hpp]()  
[src/video/drawing_request.hpp]()  
[src/video/painter.hpp]()  
[src/video/gl/gl_painter.cpp]()  
[src/video/sdl/sdl_painter.cpp]()

# Additional Notes on VideoSystem Backends

- The **`GLVideoSystem`** backend initializes an OpenGL context (either 3.3 core or 2.0) depending on availability and config. It manages shaders for texture and lightmap rendering and uses vertex arrays for efficient rendering. It handles the quirks of OpenGL context on various platforms, including special hacks on Windows due to driver bugs.

- The **`SDLVideoSystem`** backend uses SDL's renderer API as a fallback or for platforms lacking OpenGL. It creates an SDL window and renderer, supports screenshots via SDL functions, but has limited vsync control.

- The **`NullVideoSystem`** is a dummy backend used primarily for testing or headless operation; it effectively discards all draw calls.

# Internal Data Flow Summary

- The game issues draw requests in `DrawingContext`.
- `DrawingContext` passes these to its active `Canvas` based on whether the draw target is color or lightmap.
- `Canvas` stores these as `DrawingRequest` pointers, allocated in a memory **obstack** for efficient allocation and lifetime management.
- Each frame, before actual rendering, `Canvas` sorts all requests by their `layer`.
- `Canvas::render()` iterates through the ordered `DrawingRequest`s and sends them to the `Renderer`'s `Painter` for final drawing, applying viewport clipping.
- The `Compositor` merges multiple `DrawingContext`s drawn each frame, calls render on each `Canvas`, and finally calls `VideoSystem::flip()` to swap buffers.

This carefully layered approach modularizes rendering and supports features such as lights, overlays, batching, and scalability across multiple rendering backends.

---

# End of Page

---

# Page: Camera System

# Camera System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/badguy/willowisp.cpp
- src/badguy/willowisp.hpp
- src/object/camera.cpp
- src/object/camera.hpp
- src/object/coin.cpp
- src/object/coin.hpp
- src/object/path_gameobject.cpp
- src/object/path_gameobject.hpp
- src/object/path_object.cpp
- src/object/path_object.hpp
- src/object/platform.cpp
- src/object/platform.hpp
- src/object/tilemap.cpp
- src/object/tilemap.hpp
- src/video/viewport.cpp
- src/video/viewport.hpp

</details>



The Camera System in SuperTux controls what portion of the game world is visible to the player. It manages player following, screen scrolling modes, special visual effects such as shaking, earthquake-like vibrations, and camera scaling (zooming). Additionally, it supports scripted, path-driven movements for cinematic sequences or autoscrolling effects.

This page explains the camera system's design, implementation, key classes and functions, data flow, and interaction with other systems.

---

## Overview

The Camera class is the central controller for viewport management. It inherits from both `LayerObject` (for integration with the rendering layer system) and `PathObject` (to support movement along predefined paths).

The camera functionality can be categorized as follows:

- **Player following**: In normal mode, the camera smoothly follows the player(s), applying vertical constraints and horizontal lookahead for better gameplay visibility.
- **Multiple scrolling modes**: Modes include normal, manual, free (no constraints), autoscroll (path-driven), and smooth scroll-to transitions.
- **Special effects**: Supports camera shake with elastic easing for impact effects and continuous earthquake shaking in vertical direction.
- **Scaling (zoom)**: Smooth transitions in scale with configurable easing and anchor points.
- **Integration with Path system**: Enables scripted path-based camera movements.


```mermaid
classDiagram
    class Camera {
      - enum Mode { NORMAL, MANUAL, FREE, AUTOSCROLL, SCROLLTO }
      - Vector m_translation
      - Vector m_lookahead_pos
      - Vector m_peek_pos
      - Sizef m_screen_size
      - float m_scale, m_scale_target, m_scale_origin
      - PathWalker* m_walker
      - PathHandle m_path_handle
      + update(float dt_sec)
      + shake(float duration, float x, float y)
      + start_earthquake(float strength, float delay)
      + scroll_to(Vector goal, float scrolltime)
      + ease_scale(float scale, float time, easing ease, AnchorPoint anchor)
      + get_translation() : Vector
      + set_mode(Mode mode)
    }
    
    class LayerObject {
      + draw(DrawingContext& context)
      + get_layer() int
    }
    
    class PathObject {
      - PathWalker* m_walker
      - UID m_path_uid
      - PathHandle m_path_handle
      + init_path(ReaderMapping& reader, bool running)
      + get_path()
    }

    LayerObject <|-- Camera
    PathObject <|-- Camera
```

Sources: [src/object/camera.hpp:41-193](), [src/object/camera.cpp:18-239](), [src/object/path_object.cpp:17-194]()

---

## Camera Components and Data Flow

The camera system utilizes several components working together:

- **Camera Class**: Manages the visible viewport position, zoom, and effects.
- **Camera Modes**: Dictate movement behavior (following player, manual, autoscroll, etc.).
- **Path System**: Defines camera paths (via `PathGameObject` and `PathWalker`), supporting smooth motion along nodes.
- **Special Effects**: Shaking and earthquake logic during gameplay.
- **Scaling and Anchoring**: Zooming functionality with easing.

```mermaid
graph TD
    Camera["Camera"]
    Modes["Modes (enum)"]
    PathWalker["PathWalker"]
    PathGameObject["PathGameObject (Path)"]
    ShakeEffect["Shake & Earthquake Effects"]
    Scaling["Scaling & Zooming"]
    Player["Player(s)"]
    LevelBounds["Level Boundaries"]

    Camera --> Modes
    Camera --> PathWalker
    Camera --> ShakeEffect
    Camera --> Scaling

    PathWalker --> PathGameObject
    Camera --> Player
    Camera --> LevelBounds
```

Sources: [src/object/camera.cpp:40-127](), [src/object/path_object.cpp:130-170](), [src/object/path_gameobject.cpp:17-233]()

---

## Camera Modes

The `Camera::Mode` enum defines the different camera behaviors:

| Mode       | Description                                                 |
|------------|-------------------------------------------------------------|
| NORMAL     | Follows player(s) with smoothing and lookahead.             |
| MANUAL     | Fixed position, controlled explicitly (e.g., by script).    |
| FREE       | Free movement with no constraints (not detailed in code).   |
| AUTOSCROLL | Follows a predefined path automatically, ignoring players.  |
| SCROLLTO   | Temporarily scrolls smoothly to a position, then switches mode.|

```mermaid
stateDiagram-v2
    [*] --> NORMAL

    NORMAL: Follow player(s)
    MANUAL: Fixed, script-controlled
    AUTOSCROLL: Follow path
    SCROLLTO: Smooth scroll transition

    NORMAL --> MANUAL: set_mode("manual")
    NORMAL --> AUTOSCROLL: set_mode("autoscroll")
    NORMAL --> SCROLLTO: scroll_to()
    MANUAL --> NORMAL: set_mode("normal")
    MANUAL --> SCROLLTO: scroll_to()
    AUTOSCROLL --> NORMAL: set_mode("normal")
    AUTOSCROLL --> MANUAL: set_mode("manual")
    SCROLLTO --> MANUAL: on_complete
```

Sources: [src/object/camera.hpp:48-153](), [src/object/camera.cpp:112-333]()

---

## Normal Mode: Following Player(s)

In Normal mode, the camera follows the main player (or all players in multiplayer) with smooth movement and lookahead, keeping the player within vertical bounds roughly between 30% and 70% down the screen, and horizontally offset to show more view in the player's moving direction.

### Process Flow:

```mermaid
graph TD
    P[Player Position & Velocity] --> V["Calculate vertical clamping zone (30% - 70%)"]
    V --> HL["Calculate horizontal lookahead\nbased on player velocity & direction"]
    HL --> PCK["Apply peeking offset if player is looking around"]
    PCK --> CB["Clamp camera position to level boundaries"]
    CB --> C["Set Camera Translation with smoothing"]
```

- Vertical zone between 30% and 70% keeps player centered reasonably on screen vertically.
- Horizontal lookahead uses player's horizontal velocity to peek ahead.
- Peeking controlled by player input allows camera to glance further.
- Results are clamped to level bounds to prevent showing outside areas.
- Camera translation is updated smoothly for natural motion.

Sources: [src/object/camera.cpp:426-605]()

---

## Multiplayer Camera Mode

When multiple players exist, the camera behaves differently by trying to keep all players visible with a margin around them.

### Key points:

- Compute bounding box enclosing all players.
- Add configurable horizontal and vertical margins.
- Compute a scale factor so all players fit in the view.
- Enforce minimum and maximum scale limits.
- Center the camera on the midpoint of all players.
- Smoothly interpolate position and scale for visual comfort.

```mermaid
graph TD
    PlayersPos["All Players' Positions"] --> BB["Calculate bounding box enclosing players"]
    BB --> M["Add horizontal & vertical margins"]
    M --> S["Compute necessary camera scale"]
    S --> CL["Clamp scale within limits"]
    CL --> C["Center camera position on players"]
    C --> SM["Smooth interpolations of movement & scale"]
```

Sources: [src/object/camera.cpp:545-615]()

---

## Autoscroll Mode

In Autoscroll mode, the camera ignores the player and moves automatically along a predefined path.

### Process:

```mermaid
graph TD
    UpdateTick["Game Update Tick"] --> PWUpdate["Update PathWalker"]
    PWUpdate --> PathPos["Get position from PathWalker"]
    PathPos --> SetCam["Set camera position directly"]
    SetCam --> Bounds["Clamp position within level bounds"]
```

- The path is defined by a `PathGameObject` holding nodes.
- The `PathWalker` moves along nodes with interpolation and easing.
- Camera position is set from the path handles and clamped to level bounds.

Sources: [src/object/camera.cpp:616-629](), [src/object/path_walker.cpp:37-247]()

---

## ScrollTo Mode

ScrollTo mode provides temporary smooth scrolling between positions.

### Process:

```mermaid
graph TD
    ScrollStart["Start scroll timer"] --> ScrollUpdate["Update scroll timer & progress"]
    ScrollUpdate --> Completed{"Is scroll complete?"}
    Completed -->|Yes| SwitchManual["Switch camera to MANUAL mode"]
    Completed -->|No| Interpolate["Interpolate position & scale"]
    Interpolate --> UpdateCam["Update camera translation & scale"]
```

- Scroll smoothly transitions camera from start to goal over given time.
- On completion, mode switches to manual.
- Scale transitions handled if in effect.

Sources: [src/object/camera.cpp:630-657]()

---

## Special Effects

### Camera Shake

The camera supports one-shot shake effects, commonly used for impacts or explosions.

```cpp
void Camera::shake(float duration, float x, float y);
```

- Uses elastic easing to generate damped oscillations.
- Offsets camera translation during shake.
- Shake timer tracks remaining duration and speed.

### Earthquake

The earthquake effect produces continuous vertical shaking with randomized offsets until stopped.

```cpp
void Camera::start_earthquake(float strength, float delay);
void Camera::stop_earthquake();
```

- Strength defines max vertical amplitude.
- Delay sets minimal time between shake variations.
- Camera translation offset modulated accordingly.

Sources: [src/object/camera.cpp:240-280,399-445]()

---

## Camera Scaling (Zoom)

Camera supports smooth scaling between different zoom factors with easing.

```cpp
void Camera::ease_scale(float scale, float time, easing ease, AnchorPoint anchor);
float Camera::get_current_scale() const;
```

- Animates scale from current to target over given time.
- Supports easing functions for smooth zoom.
- Scale anchor determines the focal point on screen (e.g., center or top-left).
- Clamps minimum scale optionally.

Sources: [src/object/camera.cpp:658-695](), [src/object/camera.hpp:118-119]()

---

## Position and Boundary Constraints

The camera enforces level boundaries to prevent showing outside areas, taking into account the screen size and zoom.

- `Camera::keep_in_bounds()` clamps translation within given rectangle.
- Handles levels smaller than screen by centering camera.
- Works with floating-point camera position and scale.

```cpp
void Camera::keep_in_bounds(const Rectf& bounds);
```

Sources: [src/object/camera.cpp:344-397]()

---

## Path System Integration

The camera uses the Path system for scripted automatic movement and animation:

- `PathGameObject`: Holds a sequence of nodes defining positions and movement properties.
- `PathWalker`: Stepwise mover along paths with interpolation, speed control, and walk modes.
- `PathHandle`: Transforms path positions considering scaling and offsets.

```mermaid
graph TD
    PathGameObject["PathGameObject\n(Node Collection & Style)"]
    PathWalker["PathWalker\n(Movement Manager)"]
    Camera["Camera"]
    PathHandle["PathHandle\n(Position Transformer)"]

    Camera --> PathWalker
    PathWalker --> PathGameObject
    Camera --> PathHandle
```

Sources: [src/object/path_gameobject.cpp:17-233](), [src/object/path_object.cpp:31-194](), [src/object/camera.cpp:326-629]()

---

## Camera Update Flow (Summary)

1. **Update Mode-specific States:**
   - Normal modes adjust based on player(s) position.
   - Autoscroll updates position from path.
   - ScrollTo interpolates position.
2. **Apply Scale easing and update scale.**
3. **Update Shake and Earthquake effects, modifying translation.**
4. **Clamp translation within level bounds.**

```mermaid
graph LR
    UpdateCall["Camera::update(dt)"] --> ModeUpdate["Update based on m_mode"]
    ModeUpdate --> ScaleUpdate["Update scaling easing"]
    ScaleUpdate --> ShakeUpdate["Update shake effects"]
    ShakeUpdate --> EarthquakeUpdate["Update earthquake effects"]
    EarthquakeUpdate --> BoundClamp["Clamp translation to level bounds"]
    BoundClamp --> Finalize["Finalize camera position & scale"]
```

Sources: [src/object/camera.cpp:301-338]()

---

## Interaction with Rendering

- The rendering pipeline uses camera translation and scale to translate the drawing context.
- `Camera::get_translation()` provides the current top-left coordinate adjusted by scaling and effects.
- The viewport (`Sizef`) reflects scaled screen dimensions.
  
This ensures that all draw calls are offset and scaled consistently to reflect camera motion.

Sources: [src/object/camera.cpp:210-215](), [src/object/camera.hpp:93-97]()

---

## Summary Table of Important Camera Methods

| Method                            | Description                                               |
|----------------------------------|-----------------------------------------------------------|
| `update(float dt_sec)`            | Main per-frame update handling mode logic and effects.   |
| `shake(float duration, float x, float y)` | Triggers a one-time shake effect.                      |
| `start_earthquake(float strength, float delay)` | Starts continuous earthquake shaking.               |
| `stop_earthquake()`              | Stops earthquake shaking.                                |
| `scroll_to(Vector goal, float scrolltime)` | Scrolls to position smoothly over time.                 |
| `ease_scale(float scale, float time, easing ease, AnchorPoint anchor)` | Smoothly change zoom scale.         |
| `set_mode(Mode mode)`             | Change the camera behavior mode.                          |
| `get_translation() const`         | Get the current camera world position (top-left).        |
| `keep_in_bounds(const Rectf &bounds)` | Clamp camera translation to level boundaries.          |

Sources: [src/object/camera.cpp:1-839](), [src/object/camera.hpp:41-193]()

---

# Conclusion

The Camera System in SuperTux is a robust, flexible framework managing the player's view into the world. By combining smooth player following, multiplayer support, scripted autoscrolling paths, and visual effects like shaking and zooming, it provides both responsive gameplay camera control and cinematic movement capabilities.

Its design leverages inheritance from rendering (`LayerObject`) and path-following (`PathObject`) classes, utilizing the path system for scripting camera behavior. The system carefully applies constraints to maintain player visibility while respecting level boundaries, ensuring a polished and enjoyable visual experience.

---

**Sources:**

- src/object/camera.hpp:18-193
- src/object/camera.cpp:1-839
- src/object/path_object.cpp:17-195
- src/object/path_gameobject.cpp:17-233
- src/object/path_walker.hpp:31-104 (referenced conceptually)
- src/object/path_walker.cpp:37-247 (referenced conceptually)

---

# Page: Tile System

# Tile System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/autotiles.satc
- data/images/autotiles_ice_world.satc
- data/images/converters/data.stcd
- data/images/converters/nightly_all_tiles.sttc
- data/images/converters/pre-0.6.3_crystal_tiles.sttc
- data/images/ice_world.strf
- data/images/tiles.strf
- data/images/worldmap/shared/bridge.png
- data/images/worldmap/shared/invisible_paths-editor.png
- data/images/worldmap/shared/invisible_paths.png
- data/images/worldmap/shared/ladder.png
- data/images/worldmap/shared/pier.png
- data/images/worldmap/shared/roads.png
- data/images/worldmap/shared/roads_border.png
- data/images/worldmap/shared/rocky_paths-editor.png
- data/images/worldmap/shared/rocky_paths.png
- src/badguy/willowisp.cpp
- src/badguy/willowisp.hpp
- src/editor/editor_tile_converter.cpp
- src/editor/editor_tile_converter.hpp
- src/object/camera.cpp
- src/object/camera.hpp
- src/object/coin.cpp
- src/object/coin.hpp
- src/object/path_gameobject.cpp
- src/object/path_gameobject.hpp
- src/object/path_object.cpp
- src/object/path_object.hpp
- src/object/platform.cpp
- src/object/platform.hpp
- src/object/tilemap.cpp
- src/object/tilemap.hpp
- src/supertux/autotile.cpp
- src/supertux/autotile.hpp
- src/supertux/autotile_parser.cpp
- src/supertux/autotile_parser.hpp
- src/supertux/menu/editor_converters_menu.cpp
- src/supertux/menu/editor_converters_menu.hpp
- src/supertux/tile.cpp
- src/supertux/tile.hpp
- src/supertux/tile_set.cpp
- src/supertux/tile_set.hpp
- src/supertux/tile_set_parser.cpp
- src/supertux/tile_set_parser.hpp

</details>



The Tile System in SuperTux provides the foundation for level geometry. It handles tile rendering, collision detection, special properties (such as solidity, ice, water), and autotiling features to produce smooth tile transitions. Tiles are grouped and managed in tilesets and stored in tilemaps which represent the level layouts.

This page documents the tile system architecture, file formats (.strf / .satc), tile and tileset implementation, autotiling mechanics, tilemap rendering, and integration with other game systems.

For camera positioning and interaction with tiles, see [Camera System](#4.2).

---

## Core Components and Architecture

The tile system consists of several key components:

- **Tile**: Represents a single tile type with images, attributes, and behaviors.
- **TileSet**: Manages all available tiles; loads tiles and organizes them into tile groups and autotile sets.
- **TileMap**: Represents a 2D grid of tile IDs specifying level geometry, providing rendering and collision interaction.
- **AutotileSet**: Defines rules for automatic tile transitions based on neighboring tiles for smooth edges.
- **Editor Integration**: Allows tile placement, editing, and autotiling in the level editor.

### Tile System Architecture Diagram

```mermaid
graph TD
    TileMap["TileMap"] -->|"uses"| TileSet["TileSet"]
    TileSet -->|"contains"| Tile["Tile"]
    TileSet -->|"contains"| AutotileSet["AutotileSet"]
    
    TileMap -->|"stores"| TileGrid["2D Grid of Tile IDs"]
    
    DrawingContext["DrawingContext"] -->|"renders"| TileMap
    Camera["Camera"] -->|"determines visible region of"| TileMap
    
    CollisionObject["CollisionObject"] -->|"collides with"| TileMap
    Player["Player"] -->|"interacts with"| TileMap
    
    Editor["Editor"] -->|"modifies"| TileMap
```

Sources:  
[src/object/tilemap.hpp:51-53]()  
[src/supertux/tile.hpp:32-66]()  
[src/supertux/tile_set.hpp:29-99]()

---

## Tile

A `Tile` encapsulates all information about a tile type including visual frames (animation), editor images, attributes, and optional attached objects.

### Tile Attributes

Tiles have bitmask attributes defining their properties in gameplay and collision:

| Attribute   | Value    | Description                                     |
|-------------|----------|------------------------------------------------|
| SOLID       | 0x0001   | Fully solid tile, blocks movement              |
| UNISOLID    | 0x0002   | One-way solid (e.g., platform which can be jumped up through) |
| SLOPE       | 0x0010   | Sloped surface affecting physics               |
| ICE         | 0x0100   | Ice tile, causes sliding                        |
| WATER       | 0x0200   | Water tile, triggers swimming                    |
| HURTS       | 0x0400   | Causes damage on contact                         |
| FIRE        | 0x0800   | Fire tile, damages and melts ice                 |
| WALLJUMP    | 0x1000   | Walljump tiles that player can jump off         |

### Tile Class Diagram

```mermaid
classDiagram
    class Tile {
        +vector~SurfacePtr~ m_images
        +vector~SurfacePtr~ m_editor_images
        +uint32_t m_attributes
        +int m_data
        +float m_fps
        +string m_object_name
        +string m_object_data
        +bool m_deprecated
        +draw(Canvas&, Vector&, int, Color)
        +draw_debug(Canvas&, Vector&, int, Color)
        +is_solid() bool
        +is_slope() bool
    }
```

### Tile Animation

Tiles can have multiple frames for animation. Frame selection is based on frame rate and global game time:

```cpp
size_t frame_no = 0;
if (m_images.size() > 1) {
  frame_no = size_t(g_game_time * m_fps) % m_images.size();
}
canvas.draw_surface(m_images[frame_no], pos, 0, color, Blend(), z_pos);
```

Sources:  
[src/supertux/tile.hpp:31-178]()  
[src/supertux/tile.cpp:61-96]()

---

## TileSet

The `TileSet` class manages the collection of all tiles available in the game, including loading from `.strf` files, organizing tiles into groups, and handling autotile sets.

### Responsibilities

- Loading tile definitions and attributes from the `tiles.strf` file.
- Holding a vector of `Tile` objects indexed by tile ID.
- Maintaining autotile sets parsed from `.satc` files.
- Organizing tiles into named groups for editor convenience.

### TileSet Structure

```mermaid
graph TD
    TileSet -->|"loads from"| TilesFile["data/images/tiles.strf"]
    TileSet -->|"loads from"| AutotilesFile["data/images/autotiles.satc"]
    TileSet -->|"contains"| Tiles["std::vector<std::unique_ptr<Tile>>"]
    TileSet -->|"organizes"| TileGroups["Tile Groups"]
    TileSet -->|"contains"| AutotileSets["std::vector<std::unique_ptr<AutotileSet>>"]

    TilesFile -->|"parsed by"| TileSetParser["TileSetParser"]
    AutotilesFile -->|"parsed by"| AutotileParser["AutotileParser"]
    TileGroups -->|"used by"| Editor["Editor Interface"]
```

### Loading and Parsing

- `TileSetParser` reads `.strf` files defining tiles, attributes, images, and tilegroups.
- Autotile sets are parsed separately from `.satc` files using `AutotileParser`.
- Tiles are stored starting at ID 1 with a reserved empty tile at index 0.
- Deprecated tiles are marked and removed from active tilegroups.

Sources:  
[src/supertux/tile_set.hpp:29-99]()  
[src/supertux/tile_set_parser.cpp:30-190]()  
[data/images/tiles.strf:1-261]()

### Tile Definition Format in `.strf`

`tiles.strf` is a Scheme-based S-expression file that defines tiles and tilegroups, e.g.:

```scheme
(supertux-tiles
 (autotileset
  (source "autotiles.satc")
 )
 (tilegroup
  (name (_ "Snow"))
  (tiles
   7 8 9 202
   13 14 15 203
   10 11 12 206
   ...
  )
 )
 ;; tile definitions follow (not shown here)
)
```

Each tile may include its ID, images, attributes (solid, ice, etc.), and other metadata.

Sources:  
[data/images/tiles.strf:17-261]()  
[src/supertux/tile_set_parser.cpp:70-190]()

---

## TileMap

`TileMap` manages a 2D grid of tile IDs representing the level's tile layout. It integrates rendering, collision, and motion (e.g., moving platforms).

### Responsibilities

- Store tile IDs in a 2D vector representing the tile grid.
- Provide tile lookup by position and coordinate.
- Implement rendering of visible tiles.
- Support movement and parallax scrolling of tilemaps.
- Enable tile editing and autotile application.
- Provide collision boundaries and solidity checks.
- Integrate with paths for moving tilemaps.

### TileMap Class Diagram

```mermaid
classDiagram
    class TileMap {
        +bool m_editor_active
        +bool m_real_solid
        +bool m_effective_solid
        +float m_speed_x
        +float m_speed_y
        +int m_width
        +int m_height
        +int m_z_pos
        +std::vector~uint32_t~ m_tiles
        +Vector m_offset
        +set_solid(bool)
        +get_tile_id(int x, int y) uint32_t
        +change(int x, int y, uint32_t)
        +autotile(Vector pos, uint32_t tile, AutotileSet*)
        +draw(DrawingContext&)
        +is_solid() bool
    }
```

Sources:  
[src/object/tilemap.hpp:50-190]()  
[src/object/tilemap.cpp:45-245]()

### TileMap Properties

| Property      | Description                                         |
|---------------|-----------------------------------------------------|
| Solid         | Whether the tilemap is considered solid             |
| Alpha         | Transparency factor which affects effective solidity |
| Tint          | Color tint applied to all tiles during rendering    |
| Z-Position    | Layer/order for rendering                            |
| Speed X, Y    | Movement speeds for scrolling parallax tilemaps     |
| Tiles         | Vector of unsigned int tile IDs                      |
| Offset        | Floating point offset for drawing in the sector     |
| Draw Target   | Indicates whether tiles draw to colormap or lightmap|

Sources:  
[src/object/tilemap.hpp:97-103]()  
[src/object/tilemap.hpp:151-166]()

### TileMap Methods Overview

- `parse_tiles()`: Read tile dimensions and tile data from file.
- `get_tile_id(x, y)`: Get tile ID at coordinate.
- `change(x, y, tile_id)`: Replace tile at coordinate.
- `autotile(pos, tile, autotileset)`: Apply autotile rules at position.
- `draw(DrawingContext&)`: Render visible tiles efficiently.
- `set_solid(bool)`: Set tilemap solidity.
- `hits_object_bottom(CollisionObject&)`: Collision callback for bottom hits.
- `get_tiles_overlapping(Rectf)`: Query tiles overlapping a bounding box.

Sources:  
[src/object/tilemap.cpp:165-245]()  
[src/object/tilemap.cpp:499-545]()

### Getting and Changing Tiles

Tiles are stored in a flat vector indexed by `y*m_width + x`. Access methods ensure bounds safety:

```cpp
uint32_t TileMap::get_tile_id(int x, int y) const {
  if (x < 0 || x >= m_width || y < 0 || y >= m_height)
    return 0;
  return m_tiles[y * m_width + x];
}
```

### Autotiling

When placing a tile, `autotile()` is used to ensure visual consistency by adjusting tile IDs based on neighbors:

```cpp
m_tiles[y*m_width + x] = autotileset->get_autotile(
  m_tiles[y*m_width + x],
  autotileset->is_solid(get_tile_id(x-1, y-1)),
  autotileset->is_solid(get_tile_id(x  , y-1)),
  autotileset->is_solid(get_tile_id(x+1, y-1)),
  autotileset->is_solid(get_tile_id(x-1, y  )),
  autotileset->is_solid(get_tile_id(x  , y  )),
  autotileset->is_solid(get_tile_id(x+1, y  )),
  autotileset->is_solid(get_tile_id(x-1, y+1)),
  autotileset->is_solid(get_tile_id(x  , y+1)),
  autotileset->is_solid(get_tile_id(x+1, y+1)),
  x, y);
```

This adapts tile IDs so edges and corners transition smoothly.

Sources:  
[src/object/tilemap.cpp:810-824]()  
[src/supertux/autotile.cpp:30-160]()

---

## Tile Rendering

Rendering is optimized by only drawing tiles visible within the camera’s current viewport and batching draw calls by tile surface.

### Rendering Flow Diagram

```mermaid
graph TD
    Camera -->|"provides visible rect"| TileMap
    TileMap -->|"calculates visible tile rectangle"| VisibleTileRect
    VisibleTileRect -->|"for each tile coord"| GetTileID["get_tile_id(x,y)"]
    GetTileID --> TileSet["TileSet::get(tile_id)"]
    TileSet --> Tile["Tile.get_current_surface()"]
    Tile -->|"group by Surface"| SurfaceBatch
    SurfaceBatch -->|"draw_batch on Canvas"| Canvas
    Canvas -->|"applies tint, alpha, z_pos"| FinalRender
```

### Batching

Tiles are grouped by their `Surface` pointers to reduce draw calls and improve performance. Rectangles for the parts of the tiles to draw and their positions on screen are accumulated then drawn in batches.

Sample pseudocode:

```cpp
std::unordered_map<SurfacePtr, std::tuple<std::vector<Rectf>, std::vector<Rectf>>> batches;

for (int tx = left; tx < right; tx++) {
  for (int ty = top; ty < bottom; ty++) {
    const Tile& tile = m_tileset->get(m_tiles[ty*m_width + tx]);
    auto& surface = tile.get_current_surface();
    
    std::get<0>(batches[surface]).emplace_back(surface->get_region());
    std::get<1>(batches[surface]).emplace_back(position, size);
  }
}

for (auto& batch : batches) {
  canvas.draw_surface_batch(batch.first, std::move(std::get<0>(batch.second)), std::move(std::get<1>(batch.second)), m_current_tint, m_z_pos);
}
```

Sources:  
[src/object/tilemap.cpp:464-547]()  
[src/object/camera.cpp:600-640]()

---

## Collision and Tile Interaction

The Tile System provides collision information and behaviors for gameplay objects such as the player and enemies.

### Collision Handling

- Each tile's attributes determine collision type.
- Solid tiles fully block movement.
- Unisolid tiles act like one-way platforms.
- Slopes affect walking geometry and physics.
- Ice tiles reduce friction and cause sliding.
- Water enables swimming physics.
- Special tiles can hurt or trigger events.

### Tile Solidity

The `Tile` class has methods such as:

- `is_solid(const Rectf& tile_bbox, const Rectf& position, const Vector& movement)`: Determines if the tile is solid considering position and movement (needed for unisolid logic).
- `is_solid()`: Simple attribute-based solidity test.
- `is_unisolid()`: Checks if the tile is a unisolid (one-way platform).

Sources:  
[src/supertux/tile.cpp:100-180]()  
[src/object/tilemap.cpp:627-650]()

---

## Integration with Other Systems

- **Paths and Moving Tiles**: `TileMap` inherits from `PathObject`, allowing tilemaps to be moved along paths (e.g., moving platforms).
- **Camera System**: Camera calculates visible tile rectangle for rendering optimization.
- **Object System**: Tile collision affects `CollisionObject`s such as the player, coins, and enemies.
- **Editor**: Allows tile placement, autotile application, and group-based tile selection.
- **Scripts**: Tiles and tilemaps can be manipulated or queried via the scripting system.

Sources:  
[src/object/tilemap.hpp:52-53]()  
[src/object/tilemap.cpp:397-415]()  
[src/supertux/tile_set.hpp:99]()  

---

## Summary Diagram: Tile System to Code Entities

```mermaid
graph TD
    TilesFile["data/images/tiles.strf"] -->|parsed by| TileSetParser["src/supertux/tile_set_parser.cpp"]
    AutotilesFile["data/images/autotiles.satc"] -->|parsed by| AutotileParser["src/supertux/autotile_parser.cpp"]
    TileSetParser -->|loads tiles and groups| TileSet["src/supertux/tile_set.cpp"]
    AutotileParser -->|loads autotilesets| TileSet
    
    TileSet -->|holds| Tile["src/supertux/tile.cpp:Tile"]
    TileSet -->|holds| AutotileSet
    
    TileMap["src/object/tilemap.cpp:TileMap"] -->|uses| TileSet
    TileMap -->|stores tile grid (IDs)| TileGrid
    TileMap -->|provides| Rendering["draw()"]
    TileMap -->|provides| Collision
    
    Editor -->|modifies| TileMap
    Camera -->|determines visible tiles| TileMap
```

Sources:  
[src/supertux/tile_set_parser.cpp:34-199]()  
[src/supertux/tile_set.cpp:36-172]()  
[src/object/tilemap.cpp:45-245]()  
[data/images/tiles.strf:1-261]()


---

## Additional Reading and Related Pages

- **Camera System** (Section 4.2): Camera’s interaction with tile rendering and visible rectangle calculation.
- **Environmental Effects** (Section 4.4): Backgrounds, lighting, and particle systems rendering alongside tiles.
- **Editor Components** (Section 5.2): Tile placement and editing tools.

---

This completes the technical description of the Tile System in SuperTux including tiles, tilesets, data formats, autotiling, and tilemap rendering.

# End of Tile System (4.3) Documentation

---

# Page: Environmental Effects

# Environmental Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/decal.png
- data/images/objects/spotlight/light.png
- data/images/objects/spotlight/light.sprite
- data/images/objects/spotlight/lightcone.png
- data/images/objects/spotlight/lightcone.sprite
- data/images/objects/spotlight/spotlight_base.png
- data/images/objects/spotlight/spotlight_base.sprite
- data/images/objects/spotlight/spotlight_center.png
- data/images/objects/spotlight/spotlight_center.sprite
- data/images/objects/spotlight/spotlight_lights.png
- data/images/objects/spotlight/spotlight_lights.sprite
- src/object/ambient_sound.cpp
- src/object/ambient_sound.hpp
- src/object/background.cpp
- src/object/background.hpp
- src/object/cloud_particle_system.cpp
- src/object/cloud_particle_system.hpp
- src/object/decal.cpp
- src/object/decal.hpp
- src/object/fireworks.cpp
- src/object/ghost_particle_system.cpp
- src/object/ghost_particle_system.hpp
- src/object/gradient.cpp
- src/object/gradient.hpp
- src/object/invisible_wall.cpp
- src/object/invisible_wall.hpp
- src/object/level_time.cpp
- src/object/level_time.hpp
- src/object/particles.cpp
- src/object/particles.hpp
- src/object/particlesystem.cpp
- src/object/particlesystem.hpp
- src/object/particlesystem_interactive.cpp
- src/object/particlesystem_interactive.hpp
- src/object/rain_particle_system.cpp
- src/object/rain_particle_system.hpp
- src/object/snow_particle_system.cpp
- src/object/snow_particle_system.hpp
- src/object/spotlight.cpp
- src/object/spotlight.hpp
- src/object/thunderstorm.cpp
- src/object/thunderstorm.hpp
- src/object/torch.cpp
- src/object/torch.hpp
- src/object/wind.cpp
- src/object/wind.hpp
- src/supertux/flip_level_transformer.cpp
- src/supertux/flip_level_transformer.hpp

</details>



Environmental effects in SuperTux deliver immersive, atmospheric visual enhancements layered behind or around gameplay elements. This section covers the implementation and detailed workings of backgrounds, gradients, thunderstorms, wind, particle systems, lights, and related visual effects. These effects primarily enrich the game's aesthetics and ambiance while having limited gameplay impact.

---

## Background System

The background system is implemented mainly via the `Background` and `Gradient` classes, both inheriting from `LayerObject`. These provide image-based and color-gradient backgrounds, respectively, with support for parallax scrolling, color fading, alignment, and blending.

```mermaid
classDiagram
    class LayerObject {
        +get_layer() int
        +update(float dt_sec)
        +draw(DrawingContext& context)
    }
    class Background {
        -m_alignment Alignment
        -m_fill bool
        -m_layer int
        -m_imagefile_top string
        -m_imagefile string
        -m_imagefile_bottom string
        -m_parallax_speed Vector
        -m_scroll_speed Vector
        -m_color Color
        +set_image(string)
        +set_images(string, string, string)
        +set_speed(float)
        +fade_color(Color, float)
    }
    class Gradient {
        -m_layer int
        -m_gradient_top Color
        -m_gradient_bottom Color
        -m_gradient_direction GradientDirection
        -m_blend Blend
        +set_gradient(Color, Color)
        +fade_gradient(Color, Color, float)
        +set_direction(string)
    }
    LayerObject <|-- Background
    LayerObject <|-- Gradient
```
### Background Class

- **Images**: Each `Background` can have up to three separate images: top, middle (main), and bottom layers.
- **Parallax and Scroll**: The background supports independent parallax scrolling and additional scroll speeds for dynamic movement relative to the camera.
- **Color Tinting and Fading**: Background color can be modified or smoothly faded over a given time interval for effects like lightning.
- **Alignment**: Determines whether image repeats across the screen or is aligned (left, right, top, bottom) relative to level edges.
- **Layering**: Typically rendered at `LAYER_BACKGROUND0` (-300) to lie behind gameplay elements.

The class also includes script-accessible methods to set images, control speed, and adjust color dynamically at runtime.

Sources:
[src/object/background.hpp:35-201](), [src/object/background.cpp:17-169]()

### Gradient Class

- **Color Transition**: Defines a transition between two colors, typically from top to bottom.
- **Directions**: Vertical/horizontal gradients and options to cover the entire sector (level) or only the screen.
- **Blending**: Supports multiple blend modes such as blend, additive, modulate, or none.
- **Fade Effects**: Can interpolate smoothly between gradient colors for dynamic atmosphere changes.

The gradient works as a LayerObject at `LAYER_BACKGROUND0`, complementing image backgrounds or standing alone to create simple atmospheric color effects.

Sources:
[src/object/gradient.hpp:31-180](), [src/object/gradient.cpp:17-221]()

---

## Particle Systems

Particle systems simulate various environmental effects like snow, rain, and clouds. All particle systems inherit from `ParticleSystem` or its enhancement `ParticleSystem_Interactive`, which supports collision detection.

```mermaid
classDiagram
    class LayerObject {
        +update(float dt_sec)
        +draw(DrawingContext& context)
    }
    class ParticleSystem {
        -z_pos int
        -particles vector~Particle~
        -virtual_width float
        -virtual_height float
        -enabled bool
        +set_enabled(bool)
        +get_enabled() bool
    }
    class ParticleSystem_Interactive {
        +collision(Particle*, Vector) int
    }
    class SnowParticleSystem {
        -m_state State
        -m_gust_current_velocity float
        -m_wind_speed float
        -update(float dt_sec)
    }
    class RainParticleSystem {
        -m_current_speed float
        -m_current_angle float
        -m_current_amount float
        -fade_speed(float, float)
        -fade_amount(float, float)
        -fade_angle(float, float, string)
    }
    class CloudParticleSystem {
        -m_current_speed_x float
        -m_current_speed_y float
        -m_fog_opacity float
        -fade_speed(float, float, float)
        -fade_amount(int, float, float)
    }
    class GhostParticleSystem {
        -ghosts SurfacePtr[2]
        -init()
        -update(float dt_sec)
    }
    
    LayerObject <|-- ParticleSystem
    ParticleSystem <|-- ParticleSystem_Interactive
    ParticleSystem <|-- SnowParticleSystem
    ParticleSystem <|-- CloudParticleSystem
    ParticleSystem <|-- GhostParticleSystem
    ParticleSystem_Interactive <|-- RainParticleSystem
```

### ParticleSystem (Base Class)

Manages a collection of individual particles with attributes like position, texture, and angle. It renders particles efficiently using surface batching and handles wrapping to create looping effects across the screen edges. Layers particles at `LAYER_BACKGROUND1` (-200).

Sources: [src/object/particlesystem.cpp:17-145](), [src/object/particlesystem.hpp:36-126]()

### ParticleSystem_Interactive

Extends `ParticleSystem` adding collision detection between particles and the static level geometry (tiles). Used by rain effects where impact with surfaces can create splashes or other reactions.

Sources: [src/object/particlesystem_interactive.cpp:17-164](), [src/object/particlesystem_interactive.hpp:36-57]()

### Specialized Particle Systems

- **SnowParticleSystem**: Implements falling snow flakes with wind gust simulation including attack, decay, sustain, and release phases.

- **RainParticleSystem**: Supports rainfall with configurable speed, angle, and amount. Uses collision detection for splash effects and controls fog opacity linked to rain intensity.

- **CloudParticleSystem**: Generates drifting cloud particles with variable density, speed, and optional fog overlay.

- **GhostParticleSystem**: Creates ethereal ghostly orbs or particles, mostly used in thematic levels like ghost forests.

Sources:
[src/object/snow_particle_system.cpp](), [src/object/rain_particle_system.cpp](), [src/object/cloud_particle_system.cpp](), [src/object/ghost_particle_system.cpp]()

---

## Special Effects

### Thunderstorm

The `Thunderstorm` object simulates lightning and thunder effects with several visual and gameplay-related components:

- **Thunder Sounds**: Plays thunder sound effects at intervals.
- **Lightning Flashes**: Brightens the screen creating a flash effect with fade-out.
- **Electrify Water**: Temporarily electrifies water tiles causing effects on player and enemies.
- **Background Color Change**: Modulates background color intensity during a lightning strike.
- **Strike Script**: Allows invoking scripts on lightning strikes for custom effects or interactions.

Controlled via timers for intervals and delays, it can be started, stopped, or manually triggered.

```mermaid
flowchart TB
    subgraph "Thunderstorm System"
        Thunder["play thunder sound"]
        Lightning["apply lightning effects"]
        Flash["display screen flash"]
        Electrify["electrify water tiles"]
        BgColorChange["change background colors"]
        Script["run strike script (optional)"]
        
        Thunder --> BgColorChange
        Lightning --> Flash
        Lightning --> Electrify
        Lightning --> BgColorChange
        Lightning --> Script
    end
    
    subgraph "Control Methods"
        Start["start()"]
        Stop["stop()"]
        ManualThunder["thunder()"]
        ManualLightning["lightning()"]
        ManualFlash["flash()"]
        ManualElectrify["electrify()"]
    end
    
    Start --> Timer["thunder interval timer"]
    Timer --> Thunder
    Timer --> LightningDelay["lightning delay timer"]
    LightningDelay --> Lightning
    
    ManualThunder --> Thunder
    ManualLightning --> Lightning
    ManualFlash --> Flash
    ManualElectrify --> Electrify
```

Sources: [src/object/thunderstorm.cpp:17-239](), [src/object/thunderstorm.hpp:26-123]()

---

## Wind Effect

The `Wind` class simulates wind or currents within a defined area. It affects players, enemies, and objects with configurable properties:

- **Blowing State**: Whether the wind influences the environment actively.
- **Speed and Acceleration**: Vector speed applies as force, with acceleration controlling intensity changes.
- **Effect Targets**: Flags to specify if wind affects players, badguys, or certain objects.
- **Particles**: Optional visual particles representing wind currents or water flow.
- **Fancy Particles**: Spawns sprite-based particles with motion aligned to wind direction.

Wind objects collide with players and other objects, applying velocity impulses to simulate blow effects.

Sources: [src/object/wind.cpp:1-209](), [src/object/wind.hpp:25-64]()

---

## Ambient Sound

Ambient sound is treated as an environmental effect implemented by the `AmbientSound` class:

- Defines a volume radius around a position.
- Plays looping ambient sounds fading with distance.
- Interacts with nearest players for 3D-relative volume control.
- Includes editor integration to disable playback during editing.

Sources: [src/object/ambient_sound.cpp:1-192](), [src/object/ambient_sound.hpp:17-58]()

---

## Lights and Decals

### Spotlight

A special visual light source represented by the `Spotlight` class:

- Uses multiple sprites for base, center, lights, and a light cone for volumetric effects.
- Supports rotating lights with configurable direction (clockwise, counterclockwise, or stopped) and speed.
- Color and intensity can be modified and eased with animations.
- Draws additive blending light effects on the lightmap layering system.

Sources: [src/object/spotlight.cpp:17-246](), [src/object/spotlight.hpp:17-75]()

### Decal

The `Decal` class renders sprite overlays like billboards or environmental details:

- Supports fade-in and fade-out effects with alpha blending.
- Allows sprite swapping and action changes over time.
- Optionally solid, blocking collisions on certain tile layers.
- Integrates with flipping level transformations.

Sources: [src/object/decal.cpp:17-157](), [src/object/decal.hpp:15-58]()

---

## Integration Overview

Environmental effects are part of the larger game rendering and logic framework:

```mermaid
flowchart TB
    subgraph "Environmental Effects"
        Background["Background (Background)"]
        Gradient["Gradient (Gradient)"]
        ParticleSystems["Particle Systems (ParticleSystem and subclasses)"]
        Thunderstorm["Thunderstorm (Thunderstorm)"]
        Wind["Wind (Wind)"]
        AmbientSound["AmbientSound (AmbientSound)"]
        Spotlight["Spotlight (Spotlight)"]
        Decal["Decal (Decal)"]
    end
    
    subgraph "Rendering System"
        DrawingContext["DrawingContext"]
        Canvas["Canvas"]
        Layers["Layer Management"]
        Camera["Camera System"]
    end
    
    subgraph "Game World"
        Sector["Sector"]
        Level["Level"]
        Script["Squirrel Scripting Environment"]
        Editor["Level Editor"]
    end
    
    Background --> DrawingContext
    Gradient --> DrawingContext
    ParticleSystems --> DrawingContext
    Thunderstorm --> DrawingContext
    Wind --> DrawingContext
    AmbientSound --> DrawingContext
    Spotlight --> DrawingContext
    Decal --> DrawingContext
    
    Camera --> Background
    Camera --> ParticleSystems
    Camera --> Wind
    Camera --> Spotlight
    
    Sector --> Background
    Sector --> ParticleSystems
    Sector --> Thunderstorm
    Sector --> Wind
    Sector --> AmbientSound
    
    Level --> Sector
    Script --> Background
    Script --> Gradient
    Script --> ParticleSystems
    Script --> Thunderstorm
    Script --> Wind
    
    Editor --> Background
    Editor --> Gradient
    Editor --> ParticleSystems
    Editor --> Thunderstorm
    Editor --> Wind
```

Sources: [src/object/background.cpp:482-512](), [src/object/gradient.cpp:262-288](), [src/object/particlesystem.cpp:78-139](), [src/object/thunderstorm.cpp:133-143](), [src/object/wind.cpp:114-146]()

---

## Drawing Layers and Camera

Environmental effects are rendered on ordered layers relative to gameplay elements:

| Layer              | Constant            | Value | Used By                      |
|--------------------|---------------------|-------|------------------------------|
| Background Images/Gradients     | `LAYER_BACKGROUND0`    | -300 | `Background`, `Gradient`     |
| Particle Effects    | `LAYER_BACKGROUND1`    | -200 | `ParticleSystem` and subclasses |
| Background Tiles    | `LAYER_BACKGROUNDTILES`| -100 | Tilemap backgrounds          |
| Foreground Objects  | various positive values| >0    | Game objects, UI             |
| Fog Effects         | `LAYER_FOG`           | 199   | Rain and cloud fog overlays  |

Camera integration ensures parallax effects by offsetting backgrounds and particles relative to camera position and the current viewport.

Sources: [src/video/layer.hpp:22-53](), [src/object/background.cpp:482-512](), [src/object/particlesystem.cpp:84-95]()

---

## Scripting Interface

Environmental effects expose APIs to the Squirrel scripting system, enabling dynamic and scripted control.

### Background Script API

```squirrel
background.set_image(string image)
background.set_images(string top_image, string middle_image, string bottom_image)
background.set_speed(float speed)
background.set_color(float red, float green, float blue, float alpha)
background.fade_color(float red, float green, float blue, float alpha, float time)
```

Sources: [src/object/background.cpp:557-571](), [src/object/background.hpp:74-154]()

### Gradient Script API

```squirrel
gradient.set_direction(string direction) // "horizontal", "vertical", "horizontal_sector", "vertical_sector"
gradient.set_color1(float r, float g, float b)
gradient.set_color2(float r, float g, float b)
gradient.set_colors(float r1, float g1, float b1, float r2, float g2, float b2)
gradient.fade_color1(float r, float g, float b, float time)
gradient.fade_color2(float r, float g, float b, float time)
gradient.fade_colors(float r1, float g1, float b1, float r2, float g2, float b2, float time)
gradient.swap_colors()
```

Sources: [src/object/gradient.cpp:307-320](), [src/object/gradient.hpp:74-149]()

### Particle System Script API

Common system methods:

```squirrel
particlesystem.set_enabled(bool enabled)
particlesystem.get_enabled()
```

Specialized effects (example for rain system):

```squirrel
rainparticlesystem.fade_speed(float speed, float time)
rainparticlesystem.fade_amount(float amount, float time)
rainparticlesystem.fade_angle(float angle, float time, string easing)
```

Sources: [src/object/rain_particle_system.cpp:309-316](), [src/object/rain_particle_system.hpp:54-75]()

### Thunderstorm Script API

```squirrel
thunderstorm.start()
thunderstorm.stop()
thunderstorm.thunder()
thunderstorm.lightning()
thunderstorm.flash()
thunderstorm.electrify()
```

Sources: [src/object/thunderstorm.cpp:234-244](), [src/object/thunderstorm.hpp:64-95]()

---

## Practical Examples

### Dynamic Sky Creation

- Configure a vertical gradient as daytime sky.
- Use `fade_colors()` to transition gradually to dusk or nighttime colors.
- Deploy a `CloudParticleSystem` with slow movement for drifting clouds.
- Control transitions/speed through scripted events.

### Weather Effects

- Use `RainParticleSystem` for rain intensity and splashes.
- Add a dark "overcast" gradient for mood.
- Use `Thunderstorm` to simulate lightning and thunder, activating strikes periodically or conditionally.
- Script varying rain intensity and thunder intervals.

### Atmospheric Zones

- Ghost forests can be enhanced with `GhostParticleSystem` and dark gradient overlays.
- Snowy areas combine `SnowParticleSystem` with bright backgrounds.
- Caves use darker gradient colors and minimal particles.

---

Environmental effects in SuperTux leverage modular and scriptable components to build layered visual richness, contributing to the game's engaging and evolving world environments.

---

Sources Summary:  
[src/object/background.hpp:35-201](), [src/object/background.cpp:17-572](),  
[src/object/gradient.hpp:31-180](), [src/object/gradient.cpp:17-320](),  
[src/object/particlesystem.hpp:36-126](), [src/object/particlesystem.cpp:17-145](),  
[src/object/particlesystem_interactive.hpp:36-57](), [src/object/particlesystem_interactive.cpp:17-164](),  
[src/object/snow_particle_system.cpp](), [src/object/rain_particle_system.cpp](), [src/object/cloud_particle_system.cpp](), [src/object/ghost_particle_system.cpp](),  
[src/object/thunderstorm.hpp:26-123](), [src/object/thunderstorm.cpp:17-239](),  
[src/object/wind.cpp:1-209](), [src/object/wind.hpp:25-64](),  
[src/object/ambient_sound.cpp:1-192](), [src/object/ambient_sound.hpp:17-58](),  
[src/object/spotlight.cpp:17-246](), [src/object/spotlight.hpp:17-75](),  
[src/object/decal.cpp:17-157](), [src/object/decal.hpp:15-58](),  
[src/video/layer.hpp:22-53](),  
[src/object/background.cpp:482-512](), [src/object/gradient.cpp:262-288](),  
[src/object/particlesystem.cpp:78-139](), [src/object/thunderstorm.cpp:133-143](), [src/object/wind.cpp:114-146]()

---

# Page: Sprites, Textures & Fonts

# Sprites, Textures & Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/creatures/tux/big/buttjump-0.png
- data/images/creatures/tux/big/jump-0.png
- data/images/creatures/tux/big/stand-0.png
- data/images/creatures/tux/big/walk-0.png
- data/images/creatures/tux/big/walk-1.png
- data/images/creatures/tux/big/walk-2.png
- data/images/creatures/tux/big/walk-3.png
- data/images/creatures/tux/big/walk-4.png
- data/images/creatures/tux/big/walk-5.png
- data/images/creatures/tux/tux.sprite
- data/images/objects/rublight/rublight.sprite
- src/badguy/root_sapling.cpp
- src/badguy/root_sapling.hpp
- src/object/rublight.cpp
- src/object/rublight.hpp
- src/sprite/sprite.cpp
- src/sprite/sprite.hpp
- src/sprite/sprite_data.cpp
- src/sprite/sprite_data.hpp
- src/sprite/sprite_manager.cpp
- src/sprite/sprite_manager.hpp
- src/squirrel/serialize.cpp
- src/video/bitmap_font.cpp
- src/video/bitmap_font.hpp
- src/video/color.cpp
- src/video/color.hpp
- src/video/font.cpp
- src/video/font.hpp
- src/video/gl/gl_texture.cpp
- src/video/gl/gl_texture.hpp
- src/video/glutil.hpp
- src/video/sdl/sdl_screen_renderer.cpp
- src/video/sdl/sdl_texture.cpp
- src/video/sdl/sdl_texture.hpp
- src/video/sdl/sdl_texture_renderer.cpp
- src/video/sdl_surface_ptr.hpp
- src/video/surface.cpp
- src/video/surface.hpp
- src/video/texture.cpp
- src/video/texture.hpp
- src/video/texture_manager.cpp
- src/video/texture_manager.hpp
- src/video/ttf_font.cpp
- src/video/ttf_font.hpp
- src/video/ttf_surface.cpp
- src/video/ttf_surface_manager.cpp
- src/video/ttf_surface_manager.hpp

</details>



This section documents the technical implementation and data flow involved in how SuperTux manages sprites, textures, and fonts. It covers the `.sprite` file format and how `Sprite` and `SpriteData` classes handle animations, the role of `TextureManager` in caching and loading `Texture` and `Surface` objects, and the rendering of bitmap and TrueType fonts (TTF) with caching for performance. Understanding these subsystems is essential for comprehending rendering assets in SuperTux.

---

## 1. Sprite System

### 1.1. SpriteData and the `.sprite` Format

- **Purpose:** Holds the animation data for sprites including multiple "actions" which represent animation states with frame sequences, hitboxes, FPS, looping, and mirroring.
- **Source:** Implemented in `SpriteData` class (`src/sprite/sprite_data.cpp`).

#### `.sprite` File Structure

A `.sprite` file is an s-expression based file with the root tag `supertux-sprite`. It contains multiple `(action ...)` blocks defining individual animation actions. For example, the `tux.sprite` file under data includes actions like `small-stand-right`, each with:

- `name`: Identifier of the action.
- `fps`: Frames per second for the animation playback.
- `hitbox`: Specifies the hitbox offset and dimensions (e.g. x_offset, y_offset, width, height).
- `loops`: Number of times to loop the animation (-1 for infinite).
- `loop-frame`: Frame index (1-based) from which the animation loops.
- `mirror-action`: Indicates an action to mirror instead of defining frames explicitly.
- `images`: List of image filenames for the frames.

```mermaid
classDiagram
    SpriteData --> Action : "1..*"
    class Action {
      +string name
      +float x_offset
      +float y_offset
      +float hitbox_w
      +float hitbox_h
      +bool hitbox_unisolid
      +int fps
      +int loops
      +int loop_frame
      +bool has_custom_loops
      +string family_name
      +SurfacePtr[] surfaces
    }
```

- **Loading Steps:**
  - If the file has a `.sprite` suffix, it is parsed as an s-expression (`sexp`).
  - Each `(action ...)` is parsed, creating or resetting an `Action` object.
  - Actions may reference other actions for mirroring or cloning, which are applied after actions are loaded.
  - If the file is just an image, a default action is created with the whole image as one frame.
- If parsing fails or file type is unexpected, a dummy texture is used.
  
- **Key Methods:**
  - `SpriteData::load()` - Loads a `.sprite` file or single image.
  - `SpriteData::parse()` - Parses the root after loading document.
  - `SpriteData::parse_action()` - Parses individual actions.
  - `get_action(name)` - Retrieves a pointer to a specific action by name.

Sources:  
[src/sprite/sprite_data.cpp:70-245](), [data/images/creatures/tux/tux.sprite:1-207]()

---

### 1.2. Sprite Class — Representing and Animating Sprites

- A `Sprite` holds a reference to `SpriteData` and manages the current animation action, frame index, animation timing, and rendering parameters (angle, alpha, color, blending).

#### Animation and Rendering Flow:

- When a sprite is created from a `SpriteData` object, the default action or first action is selected.
- The sprite manages:
  - `m_frame` (fractional progress between frames)
  - `m_frameidx` (current integer frame index)
  - `m_animation_loops` (number of remaining animation cycles to play)
  - `m_last_ticks` (game time in seconds used for frame timing)
  
- On each `update()` call:
  - Frame progress is advanced by FPS * elapsed time.
  - Frames advance (`m_frameidx`).
  - When the frame index exceeds the action frames, it loops, decrementing `m_animation_loops`.
  - Animation stops if loops reach zero.

- `set_action(name, loops)` changes the animation action by name and resets or continues frames/loops as appropriate.

- Sprites can be drawn via:
  - `draw(Canvas&, Vector, int, Flip)`
  - `draw_scaled(Canvas&, Rectf, int, Flip)`
  
  These methods:
  - Update frame.
  - Set drawing context properties (alpha, flip).
  - Draw the corresponding `Surface` from the current action's frame surfaces to the canvas.

```mermaid
flowchart LR
  A["Sprite Data (SpriteData)"] --> B["Sprite Instance"]
  B --> C["set_action(name, loops)"]
  B --> D["update()"]
  D --> E["advance frame, manage loops"]
  B --> F["draw(canvas, position, layer, flip)"]
  F --> G["Canvas draws Surface of current frame"]
  G --> H["Use Surface->Texture for GPU rendering"]
```

- Other properties include angle, alpha transparency, color tint, and blend mode.

Sources:  
[src/sprite/sprite.hpp:25-151](), [src/sprite/sprite.cpp:27-252]()

---

## 2. Texture and Surface Management

### 2.1. TextureManager — Central Texture Caching

- **Role:** Manages loading and caching of `Texture` objects from disk images, avoiding duplicate loads.

- **Texture:** Represents an OpenGL texture abstraction with sampling parameters.

- **Surface:** Represents a rectangular sub-region (`Rect`) on a texture, with optional flipping. Essentially used as a drawable image piece.

- Textures are cached in:

  ```cpp
  std::map<Texture::Key, std::weak_ptr<Texture>> m_image_textures;
  // Key is a tuple of <filename, region>
  ```

- Surfaces are obtained from textures, and may represent a whole texture or a sub-rectangle.

- On load request:
  1. Normalize filename.
  2. Construct key from filename and optional region.
  3. Search cache `m_image_textures`.
  4. If found and still alive (weak_ptr not expired), return cached texture.
  5. Else, load new texture via `create_image_texture()`.
  6. Store in cache and return it.

- Supports texture parameterization including wrapping mode (`clamp-to-edge`, `repeat`, `mirrored-repeat`), filtering mode (`nearest`, `linear`), and animation offsets.

- Can create a dummy fallback texture on load failure.

### 2.2. Surface Creation

- Surfaces can be created directly from texture or from a sprite description at load time.

- Surface loading may handle `.surface` files (a structured representation pointing to one or two textures like diffuse and displacement).

- Flips (horizontal, vertical) can be set on surfaces.

- Surfaces provide width/height matching the region on the texture.

```mermaid
classDiagram
  TextureManager --> Texture : loads & caches
  Texture --> GLTexture : implements GL-specific GPU texture
  Surface --> Texture : references
  TextureManager o-- Texture : owns cached textures (weak_ptr)
  Surface --> Rect : bounding region on texture
```

---

### 2.3. Texture Objects

- `Texture` (and derived `GLTexture`) wraps OpenGL texture operations, including:

  - Loading SDL_Surface pixel data to GPU with considerations for OpenGL constraints like power-of-two sizes.
  - Filling border texels to reduce filtering artifacts.
  - Setting texture wrap and filter parameters according to sampler.

- This class abstracts GPU texture handle management and sampling parameters.

Sources:  
[src/video/texture_manager.cpp:1-265](), [src/video/surface.cpp:17-160](), [src/video/surface.hpp:33-68](), [src/video/gl/gl_texture.cpp:16-217](), [src/video/texture_manager.hpp:40-86]()

---

## 3. Fonts: Bitmap and TrueType (TTF)

### 3.1. Bitmap Fonts

- Bitmap fonts are pixel-based fonts typically loaded from images with glyphs stored in grid.

- The code includes bitmap font classes (`bitmap_font.cpp`, `bitmap_font.hpp`), but details are not shown here.

- Bitmap fonts are simpler but inflexible compared to TTF.

---

### 3.2. TrueType Font Rendering (`TTFFont`)

- Implements font rendering based on SDL_ttf to utilize vector font files (`.ttf`).

- Manages:
  - Loading a font by filename and size.
  - Metrics such as height, line spacing, shadow size, border.
  - Caching rendered glyph surfaces through `TTFSurfaceManager` for optimization.
  - Drawing multi-line, wrapped, aligned text on a `Canvas`.
  - Calculating text width and height, including multi-line handling.

- Supports wrapping text at a pixel width, breaking at whitespace or byte boundary respecting UTF-8 encoding.

- Uses `TTF_GetStringSize` for detailed glyph metrics and fallback to cached surfaces for speed.

- Draws each line as a separate surface with alignment options (left, center, right).

```mermaid
sequenceDiagram
  participant App as Application
  participant TTFFont
  participant TTFSurfaceManager
  participant Canvas

  App->>TTFFont: get_text_width(text)
  TTFFont->>TTFSurfaceManager: get_cached_surface_width(text)
  TTFFont-->>App: width

  App->>TTFFont: draw_text(canvas, text, pos, alignment, layer, color)
  TTFFont->>TTFSurfaceManager: create_surface(text)
  TTFSurfaceManager-->>TTFFont: surface
  TTFFont->>Canvas: draw_surface(surface, pos, ... )
```

Sources:  
[src/video/font.cpp:18-40](), [src/video/ttf_font.cpp:18-195]()

---

## 4. Summary Diagram of Sprite, Texture, Surface, and Font Interactions

```mermaid
graph TD
  subgraph SpriteSystem
    A[SpriteData (.sprite file)]
    B[Sprite Instance]
  end

  subgraph TextureSystem
    C[TextureManager]
    D[Texture]
    E[Surface (Texture + Rect + Flip)]
    F[GLTexture (OpenGL Texture)]
  end

  subgraph FontSystem
    G[TTFFont]
    H[TTFSurfaceManager]
    I[Canvas]
  end

  A --> B: loads, holds animation state
  B --> E: uses frames surfaces
  E --> D: references texture with region
  D --> F: GLTexture for GPU binding
  C --> D: loads & caches textures
  B --> I: draws via Canvas
  E --> I: drawn by Canvas.draw_surface
  G --> H: caches glyph surfaces
  G --> I: renders text on Canvas
```

---

# Technical Details Summary

| Subsystem          | Key Classes/Files                   | Responsibilities                                     |
|--------------------|-----------------------------------|-----------------------------------------------------|
| Sprite Data        | `SpriteData` (`sprite_data.cpp`)  | Loading `.sprite` files, parsing animation actions  |
| Sprite             | `Sprite` (`sprite.cpp`, `.hpp`)   | Animation control per instance, frame advancement, draw calls |
| Texture Management | `TextureManager` (`texture_manager.*`) | Load/cache 2D textures and related sampler params  |
| Surface            | `Surface` (`surface.*`)            | Rectangular subregion on a texture with optional flipping |
| GL Texture         | `GLTexture` (`gl_texture.cpp`)     | OpenGL texture creation and parameter setup         |
| TrueType Font      | `TTFFont` (`ttf_font.cpp`)         | Load TTF fonts, measure, render text with caching   |

---

By understanding these classes and their workflows, developers can extend sprite animations, asset loading, and text rendering efficiently in SuperTux.

---

**Sources:**  
[src/sprite/sprite_data.cpp:18-245](), [src/sprite/sprite.cpp:17-252](), [src/sprite/sprite.hpp:25-151](),  
[src/video/texture_manager.cpp:1-265](), [src/video/texture_manager.hpp:40-86](),  
[src/video/surface.cpp:17-160](), [src/video/surface.hpp:33-68](), [src/video/gl/gl_texture.cpp:17-217](),  
[src/video/font.cpp:18-40](), [src/video/ttf_font.cpp:18-195](),  
[data/images/creatures/tux/tux.sprite:1-207]()

---

# Page: Level Editor

# Level Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/editor/button_widget.cpp
- src/editor/button_widget.hpp
- src/editor/editor.cpp
- src/editor/editor.hpp
- src/editor/layers_widget.cpp
- src/editor/layers_widget.hpp
- src/editor/overlay_widget.cpp
- src/editor/overlay_widget.hpp
- src/editor/tool_icon.cpp
- src/editor/tool_icon.hpp
- src/editor/toolbox_widget.cpp
- src/editor/toolbox_widget.hpp
- src/supertux/menu/editor_level_select_menu.cpp
- src/supertux/menu/editor_level_select_menu.hpp
- src/supertux/menu/editor_levelset_menu.cpp
- src/supertux/menu/editor_levelset_menu.hpp
- src/supertux/menu/editor_levelset_select_menu.cpp
- src/supertux/menu/editor_levelset_select_menu.hpp
- src/supertux/menu/editor_menu.cpp
- src/supertux/menu/editor_menu.hpp
- src/supertux/menu/editor_objectgroup_menu.cpp
- src/supertux/menu/editor_sectors_menu.cpp
- src/supertux/menu/editor_sectors_menu.hpp
- src/supertux/menu/editor_tilegroup_menu.cpp

</details>



The Level Editor is an integrated development environment within SuperTux that enables game designers to create and modify levels and worldmaps. It provides a comprehensive visual interface for tile and object placement, manipulation of level sectors, live testing, and saving. This page gives a high-level overview of the Level Editor system and links to child pages for detailed documentation of its subcomponents.

## Architecture Overview

The Level Editor is implemented as a specialized `Editor` screen in SuperTux. It encapsulates state and logic for editing a current level (via the `Level` object) and references to the active world and tileset. The editor hosts several key widgets responsible for visual and input handling, coordinating to provide a fluid editing experience.

### Component Architecture Diagram

```mermaid
classDiagram
    Editor "1" *-- "1" Level : edits
    Editor "1" *-- "1" World : references
    Editor "1" *-- "1" TileSet : uses
    Editor "1" *-- "*" Widget : contains
    Editor o-- EditorOverlayWidget : manages
    Editor o-- EditorToolboxWidget : manages
    Editor o-- EditorLayersWidget : manages
    Level *-- "1..*" Sector : contains
    Sector *-- "1..*" TileMap : contains
    Sector *-- "1..*" GameObject : contains
    
    class Editor {
        +draw()
        +update(dt_sec, controller)
        +setup()
        +leave()
        +save_level(filename, switch_file)
        +test_level()
        +undo()
        +redo()
        +select_object(GameObject*)
        +load_sector(name)
        +delete_current_sector()
        +get_level() Level*
        +get_world() World*
        +get_tileset() TileSet*
    }
    
    class EditorOverlayWidget {
        +draw(DrawingContext&)
        +update(dt_sec)
        +input_tile(pos, tile)
        +put_tiles(target_tile, TileSelection*)
        +delete_markers()
    }
    
    class EditorToolboxWidget {
        +draw(DrawingContext&)
        +get_tilebox() EditorTilebox&
        +on_mouse_button_down(button)
        +on_mouse_button_up(button)
    }
    
    class EditorLayersWidget {
        +draw(DrawingContext&)
        +update(dt_sec)
        +get_selected_tilemap() TileMap*
        +add_layer(GameObject*)
    }
```

Sources:  
[src/editor/editor.hpp:19-200](), [src/editor/editor.cpp:90-189](), [src/editor/overlay_widget.hpp:40-180](), [src/editor/overlay_widget.cpp:1-185](), [src/editor/toolbox_widget.cpp:19-111](), [src/editor/layers_widget.cpp:17-179]()

---

## Main Components

The Level Editor system is composed of the following main parts:

### Editor (src/editor/editor.hpp / editor.cpp)

- The core controller class for the level editor.
- Maintains the current `Level`, its associated `World`, active `Sector`, and the tileset in use.
- Manages the editor's lifecycle (`setup()`, `update()`, `draw()`, `leave()`).
- Handles requests for saving, testing, undo/redo, and sector switching.
- Creates and owns main editor widgets: `EditorOverlayWidget`, `EditorToolboxWidget`, `EditorLayersWidget`.
- Tracks editor state flags such as whether the level is loaded, tested, or if a save/test is requested.

### EditorOverlayWidget (src/editor/overlay_widget.hpp / overlay_widget.cpp)

- A widget drawn on top of the sector layers.
- Responsible for mouse input handling over the tilemap and objects.
- Manages tile placement, object placement, dragging and object editing.
- Implements operations such as fill, replace, and autotiling.
- Shows visual aids like tile previews, selection rectangles, and object tooltips.

### EditorToolboxWidget (src/editor/toolbox_widget.hpp / toolbox_widget.cpp)

- Provides the tile and object selection interface.
- Contains the `EditorTilebox` which present tiles and objects available for placement.
- Includes tool icons for rubber (erase), select modes, move modes, and undo.
- Handles mouse interactions for tool selection and tile/object picking.

### EditorLayersWidget (src/editor/layers_widget.hpp / layers_widget.cpp)

- Presents the list of layers within the current sector.
- Allows selection of active tilemaps or object layers.
- Supports adding new layers to the sector.
- Shows tooltip information for layers and supports scrolling through layers.

Sources:  
[src/editor/editor.cpp:118-190](), [src/editor/overlay_widget.cpp:50-135](), [src/editor/toolbox_widget.cpp:38-110](), [src/editor/layers_widget.cpp:44-194]()

---

## Editor Workflow Overview

The user's interaction with the Level Editor proceeds through the following high-level workflow:

```mermaid
flowchart TD
    start("Start Editor")
    setup["Editor::setup() - prepare editor state"]
    loadLevel["Load or create level (Editor::set_level / level_from_nothing)"]
    editLoop["Main editing loop (Editor::update & draw)"]
    inputLeft["Left Click / Drag (EditorOverlayWidget::process_left_click)"]
    inputRight["Right Click / Drag (EditorOverlayWidget::process_right_click)"]
    inputMiddle["Middle Click / Drag (Pan/Scroll)"]
    keyboard["Keyboard shortcuts/process Input events"]
    saveRequest["Request save (Ctrl+S/menu)"]
    testRequest["Request test (Ctrl+T/menu)"]
    saveLevel["Editor::save_level()"]
    testLevel["Editor::test_level()"]
    runGame["GameManager::start_level()"]
    reactivate["Editor::reactivate()"]

    start --> setup --> loadLevel --> editLoop
    editLoop -->|User input| inputLeft
    editLoop -->|User input| inputRight
    editLoop -->|User input| inputMiddle
    editLoop -->|User input| keyboard
    keyboard -->|Save command| saveRequest --> saveLevel --> editLoop
    keyboard -->|Test command| testRequest --> testLevel --> runGame --> reactivate --> editLoop
```

- On startup, the editor sets up and loads a selected level or creates a new blank one.
- The main loop updates editor widgets and draws the scene.
- Mouse input on overlay widget handles tile/object editing actions.
- Keyboard shortcuts trigger save, test, undo/redo, zoom, and other editor features.
- Testing launches the current level in the game engine for live playtesting and returns to editing on exit from the test run.

Sources:  
[src/editor/editor.cpp:90-189](), [src/editor/editor.cpp:350-370](), [src/editor/editor.cpp:310-340](), [src/editor/overlay_widget.cpp:110-120]()

---

## Tile Editing System

The Level Editor's core function is editing the tile-based world layout.

### Tile Data and Grouping

- Tiles are loaded from a `TileSet` file typically `images/tiles.strf`.
- Tiles are organized into groups (e.g., snow tiles, forest tiles).
- Each tile has visual assets and properties like solid, ice, water, etc.
- The tileset is accessed via `Editor::get_tileset()` and manipulated in the editor.

### Tile Placement and Manipulation

- Tiles are placed through user clicks on the tilemap in the `EditorOverlayWidget`.
- The `input_tile()` method applies a tile change to the selected tilemap at a position.
- Batch placement uses `put_tiles()` with a `TileSelection` region.
- Advanced operations like fill and replace enable mass tile editing.
- The editor supports undo/redo of tile changes.

### Autotiling

- A sophisticated autotile system uses the `AutotileSet` rules (from `.satc` config files).
- When autotile mode is active, tile placement automatically chooses correct subtile variants for seamless terrains.
- The editor allows toggling autotiling mode and erasing autotiles.

Sources:  
[src/editor/overlay_widget.cpp:180-210](), [src/editor/overlay_widget.cpp:215-260](), [src/editor/overlay_widget.cpp:350-480](), [src/supertux/autotile.hpp:1-120](), [data/images/tiles.strf:1-30]()

---

## Object Manipulation

Aside from tiles, objects are critical elements placed and modified in the editor:

- Objects belong to layers within sectors and represent gameplay entities such as spawn points, triggers, platforms, enemies, and decorations.
- Object types are selected in the toolbox and placed by clicking on the sector overlay.
- The overlay widget manages object drag, move, clone, and delete operations.
- Object properties can be edited through context menus or dedicated property panels.
- Objects use unique identifiers (`TypedUID<>`) to track selection and validity.

Sources:  
[src/editor/overlay_widget.cpp:600-700](), [src/editor/overlay_widget.hpp:44-180](), [src/editor/toolbox_widget.cpp:20-50]()

---

## Sector Management

Levels are composed of multiple sectors, each representing distinct areas or screens:

- The editor tracks the current active sector with tools scoped to it.
- Users can add new sectors, delete sectors (with a check to prevent deleting the last one), and switch sectors during editing.
- A dedicated menu (EditorSectorsMenu) lists sectors and actions.
- Each sector contains tilemaps, objects, and settings.

Sources:  
[src/editor/editor.cpp:460-475](), [src/editor/editor.cpp:480-515](), [src/supertux/menu/editor_sectors_menu.cpp:1-100]()

---

## Saving and Testing

### Level Saving

- The editor supports manual saving with the `save_level()` method.
- It maintains an autosave backup file that is periodically updated.
- Save requests can be triggered from keyboard shortcuts or menu actions.
- Prerequisite checks ensure levels have necessary elements before saving (e.g., spawn points).

### Level Testing

- The current level can be tested by running a temporary saved copy via `test_level()`.
- This loads the level into the main game engine allowing playtesting instantly.
- On return, the editor reactivates and continues editing.

Sources:  
[src/editor/editor.cpp:310-340](), [src/editor/editor.cpp:350-390](), [src/editor/editor.cpp:827-855]()

---

## User Interface Components

The editor UI presents the following widgets, each with distinct roles:

### Toolbox Widget

- Displays tiles and objects available for placement.
- Contains tools for rubber (erase), selection modes, move modes, and undo/redo.
- Handles mouse interaction to pick tiles or objects.

### Overlay Widget

- Drawn over the current sector.
- Handles user input for tile and object placement.
- Provides visual feedback: tile previews, selection rectangles, object highlighting.

### Layers Widget

- Lists the layers in the current sector for selection.
- Allows visibility toggling and layer ordering.
- Supports adding new layers (tilemaps or object groups).

Sources:  
[src/editor/toolbox_widget.cpp:20-110](), [src/editor/overlay_widget.cpp:90-145](), [src/editor/layers_widget.cpp:44-180]()

---

## Keyboard Shortcuts

The editor supports various shortcuts for productivity:

| Shortcut                 | Function                                  |
|--------------------------|-------------------------------------------|
| `Ctrl+S`                 | Save the current level                     |
| `Ctrl+T`                 | Test the current level                      |
| `Ctrl+Shift+T`           | Test at cursor location                     |
| `Ctrl+Alt+Shift+T`       | Test at last test position                  |
| `Ctrl+Z`                 | Undo                                        |
| `Ctrl+Y`                 | Redo                                        |
| `F5`                     | Toggle autotiling mode                      |
| `F6`                     | Toggle lighting rendering                   |
| `F7`                     | Toggle grid snapping                        |
| `F8`                     | Toggle grid display                         |
| `Escape`                 | Open the editor menu                        |
| Arrow keys               | Scroll the edit view                        |

Sources:  
[src/supertux/menu/editor_menu.cpp:180-210](), [src/editor/editor.cpp:420-460]()

---

## Undo/Redo System

The Level Editor maintains a robust undo/redo stack:

- Before changes to tiles or objects, a snapshot of the state is saved.
- Undo reverts the last action, pushing it to the redo stack.
- Redo reapplies the reverted action.
- This covers tile placement, object operations (create, move, delete), and property changes.

```mermaid
flowchart TD
    UserAction["User performs action (tile/object change)"] --> SaveSnapshot["Save state before change"]
    SaveSnapshot --> DoChange["Execute change"]
    DoChange --> AddUndo["Push to undo stack"]

    UndoCmd["User requests Undo (Ctrl+Z)"] --> UndoPop["Pop undo stack"]
    UndoPop --> RevertState["Restore previous state"]
    RevertState --> AddRedo["Push to redo stack"]

    RedoCmd["User requests Redo (Ctrl+Y)"] --> RedoPop["Pop redo stack"]
    RedoPop --> ReapplyChange["Reapply change"]
    ReapplyChange --> AddUndoBack["Push back to undo stack"]
```

Sources:  
[src/editor/editor.hpp:160-200]()

---

## Level Creation and Management

- New levels or worldmaps can be created from scratch with default sectors and spawnpoints.
- Existing levels can be opened via the level selection menus.
- A hierarchy of menus support creation, deletion, renaming, and switching of levels/worlds.
- Level files use `.stl` (level) and `.stwm` (worldmap) extensions.

Sources:  
[src/supertux/menu/editor_level_select_menu.cpp:110-160]()  
[src/supertux/menu/editor_levelset_select_menu.cpp:50-140]()  

---

## Integration with Game Systems

The editor links closely with core game components:

```mermaid
flowchart TD
    Editor --> Level["Level System"]
    Editor --> TileSystem["Tile & Tileset System"]
    Editor --> ObjectSystem["GameObject & Sector Management"]
    Editor --> MenuSystem["Menu & UI system"]
    Editor -- runs tests --> GameManager["GameManager/Session"]

    Level --> Sector["Sector Objects & Tilemaps"]
    TileSystem --> TileSet["TileSet & Autotiling"]
    ObjectSystem --> GameObjectFactory["Game Object Factory"]
    MenuSystem --> EditorMenus["Editor-specific menus"]
```

This integration provides seamless transitions between editing, saving, testing, and world/level management.

Sources:  
[src/editor/editor.cpp:350-380](), [src/supertux/menu/editor_menu.cpp:40-277]()

---

## File Formats Used by the Editor

| File Extension | Description                     |
|----------------|--------------------------------|
| `.stl`         | SuperTux Level data file       |
| `.stwm`        | SuperTux Worldmap file         |
| `.strf`        | TileSet definition file        |
| `.satc`        | Autotile configuration file    |

Sources:  
[data/images/tiles.strf:1-30](), [data/images/autotiles.satc:1-47]()

---

## Links to Child Pages

For more detailed technical information on the Level Editor subcomponents, please refer to the following child pages:

- [Editor Components](#5.1) — Detailed documentation of the editor's UI widgets including overlay, toolbox, layers, and toolbar, their menus, and interaction models.

- [Tile & Object Placement](#5.2) — Explanation of how tiles and objects are selected, placed, and modified; includes object property editing and marker usage.

- [Particle Editor & Interface Controls](#5.3) — Documentation of the particle editor screen, its interface controls, and the widget toolkit it uses.

---

This page provides a concise top-down overview of the SuperTux Level Editor. For implementation details and usage examples, please consult the linked child topics.

Sources:  
[src/editor/editor.cpp](), [src/editor/editor.hpp](), [src/editor/overlay_widget.cpp](), [src/editor/toolbox_widget.cpp](), [src/editor/layers_widget.cpp](), [src/supertux/menu/editor_menu.cpp](), [src/supertux/menu/editor_level_select_menu.cpp](), [src/supertux/menu/editor_levelset_select_menu.cpp](), [src/supertux/menu/editor_sectors_menu.cpp]()

---

# Page: Editor Components

# Editor Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/editor/button_widget.cpp
- src/editor/button_widget.hpp
- src/editor/editor.cpp
- src/editor/editor.hpp
- src/editor/layer_icon.cpp
- src/editor/layer_icon.hpp
- src/editor/layers_widget.cpp
- src/editor/layers_widget.hpp
- src/editor/object_group.cpp
- src/editor/object_group.hpp
- src/editor/object_icon.cpp
- src/editor/object_icon.hpp
- src/editor/overlay_widget.cpp
- src/editor/overlay_widget.hpp
- src/editor/tool_icon.cpp
- src/editor/tool_icon.hpp
- src/editor/toolbox_widget.cpp
- src/editor/toolbox_widget.hpp
- src/supertux/menu/editor_delete_level_menu.cpp
- src/supertux/menu/editor_delete_level_menu.hpp
- src/supertux/menu/editor_delete_levelset_menu.cpp
- src/supertux/menu/editor_delete_levelset_menu.hpp
- src/supertux/menu/editor_level_select_menu.cpp
- src/supertux/menu/editor_level_select_menu.hpp
- src/supertux/menu/editor_levelset_menu.cpp
- src/supertux/menu/editor_levelset_menu.hpp
- src/supertux/menu/editor_levelset_select_menu.cpp
- src/supertux/menu/editor_levelset_select_menu.hpp
- src/supertux/menu/editor_menu.cpp
- src/supertux/menu/editor_menu.hpp
- src/supertux/menu/editor_objectgroup_menu.cpp
- src/supertux/menu/editor_sectors_menu.cpp
- src/supertux/menu/editor_sectors_menu.hpp
- src/supertux/menu/editor_tilegroup_menu.cpp

</details>





This page documents the core User Interface components that make up the SuperTux level editor. It covers the main editor widgets, how they interact, and their responsibilities within the editor system. For information about tile and object placement mechanics, see [Tile & Object Placement](#5.2).

## Overview

The SuperTux editor is built around a component-based architecture where several specialized UI widgets work together to provide level editing functionality. The central `Editor` class manages the editor state, user input, level data, and coordinates the interaction between the widgets. The main editor widgets include:

- **Overlay Widget**: Handles direct mouse interaction and drawing over the level viewport.
- **Toolbox Widget**: Offers tiles and objects selection tools.
- **Layers Widget**: Manages layer visibility, selection, and reordering.
- **Toolbar Widget**: Provides additional editor control buttons.

These widgets are organized and updated each frame by the `Editor` class.

```mermaid
graph TD
    Editor["Editor (Main Controller)"]
    
    subgraph "Primary Widget Components"
        ToolboxWidget["EditorToolboxWidget"]
        LayersWidget["EditorLayersWidget"]
        OverlayWidget["EditorOverlayWidget"]
        ToolbarWidget["EditorToolbarWidget"]
    end
    
    subgraph "UI Elements"
        TileBox["EditorTilebox"]
        LayerIcons["LayerIcon[]"]
        ObjectIcons["ObjectIcon[]"]
    end
    
    Editor --> ToolboxWidget
    Editor --> LayersWidget
    Editor --> OverlayWidget
    Editor --> ToolbarWidget
    
    ToolboxWidget --> TileBox
    LayersWidget --> LayerIcons
    TileBox --> ObjectIcons
```

Sources: [src/editor/editor.cpp:121-189](), [src/editor/editor.hpp:52-191]()

## Main Editor Class

The `Editor` class serves as the central controller and state holder of the editor session. It manages the current level and world data, handles input events, and orchestrates drawing and updating of its widgets.

Key features and data members include:

- **Level and World:** Pointers to the current `Level` and `World` objects representing loaded data.
- **Widgets:** Pointers to main widget instances (toolbox, layers, overlay, toolbar).
- **Flags and Requests:** Booleans indicating requests like saving, testing, reloading, and quitting.
- **Input State:** Trackers for keyboard modifier keys and mouse state.
- **Undo/Redo Components:** Managed internally (optional).
- **Tile Converter:** An instance of `EditorTileConverter` facilitating tile conversion actions.
- **Rendering:** Background surface and timing for autosave.

Important public functions include:

- `draw(Compositor&)` and `update(float, Controller&)`: Called each frame to render editor widgets and update logic.
- `event(SDL_Event&)`: Processes SDL input events, forwarding to widgets as necessary.
- `setup()` and `leave()`: Initialize and clean up editor state.
- Level loading and saving methods: `set_level()`, `save_level()`, `level_from_nothing()`, etc.
- Accessors for widgets and level/world data.

The constructor initializes the widgets and stores their pointers while adding them to the internal widgets vector for update/draw management.

```mermaid
classDiagram
    class Editor {
        -std::vector<std::unique_ptr<Widget>> m_widgets
        -EditorToolboxWidget* m_toolbox_widget
        -EditorLayersWidget* m_layers_widget
        -EditorOverlayWidget* m_overlay_widget
        -EditorToolbarWidget* m_toolbar_widget
        -std::unique_ptr<EditorTileConverter> m_tile_converter
        -std::unique_ptr<Level> m_level
        -std::unique_ptr<World> m_world
        -std::string m_levelfile
        -bool m_save_request
        -bool m_test_request
        +draw(Compositor&)
        +update(float dt_sec, Controller&)
        +event(SDL_Event&)
        +setup()
        +leave()
        +set_level(std::unique_ptr<Level>, bool)
        +save_level(string, bool, function)
        +level_from_nothing()
        +get_toolbox_widget()
        +get_layers_widget()
        +get_overlay_widget()
        +get_toolbar_widget()
    }

    Editor "1" --> "1" EditorToolboxWidget : m_toolbox_widget
    Editor "1" --> "1" EditorLayersWidget : m_layers_widget
    Editor "1" --> "1" EditorOverlayWidget : m_overlay_widget
    Editor "1" --> "1" EditorToolbarWidget : m_toolbar_widget
    Editor "1" o-- "1" EditorTileConverter : m_tile_converter
    Editor "1" o-- "1" Level : m_level
    Editor "1" o-- "1" World : m_world
    Editor "1" *-- "n" Widget : m_widgets
```

Sources: [src/editor/editor.hpp:52-203](), [src/editor/editor.cpp:90-189]()

## Widget Components

The level editor UI is composed of several independent widget classes, each handling a particular aspect of the editing interface.

### EditorOverlayWidget

The `EditorOverlayWidget` is a graphical overlay drawn on top of the current sector (level viewport). It handles direct mouse input on the tilemaps and objects, processes editing actions such as placing/removing tiles, selecting and manipulating objects, and drawing editing helpers like selection rectangles, grid overlays, and path nodes.

Key responsibilities:

- Interpreting mouse clicks and drag gestures for tile changes and object manipulation.
- Showing object tips and context menus.
- Managing autotile application modes.
- Drawing tile grid lines, tile tips, object selection previews, and path markers.
- Handling mouse movement for dragging, scrolling, and hovering detection.

Internally, it maintains state such as:

- Current hovered tile and object.
- Selection rectangles and drag start positions.
- The edited path object and markers.
- A tip UI instance for tooltips.
- Available autotile sets and the active one.

Core functions and event handlers:

- `draw(DrawingContext&)` — draws overlay elements.
- Mouse handlers `on_mouse_button_down()`, `on_mouse_button_up()`, `on_mouse_motion()` to process interaction.
- Keyboard handlers for toggling modes and shortcuts.
- Tile input functions like `input_tile()`, `input_autotile()`.
- Object manipulation functions like `grab_object()`, `move_object()`, `clone_object()`.

Example interaction flow:
- User clicks the tilemap → tile placement occurs with current tile selection.
- User hovers over an object → object tip is displayed.
- User drags an object → object is moved accordingly.

```mermaid
classDiagram
    class EditorOverlayWidget {
        -Editor& m_editor
        -Vector m_hovered_tile
        -TypedUID<MovingObject> m_dragged_object
        -TypedUID<GameObject> m_selected_object
        -std::unique_ptr<Tip> m_object_tip
        +draw(DrawingContext&)
        +update(float dt_sec)
        +on_mouse_button_down(SDL_MouseButtonEvent&)
        +on_mouse_button_up(SDL_MouseButtonEvent&)
        +on_mouse_motion(SDL_MouseMotionEvent&)
        +input_tile(Vector pos, uint32_t tile)
        +input_autotile(Vector pos, uint32_t tile)
        +set_warning(string text, float time)
        +delete_markers()
    }

    Editor "1" --> "1" EditorOverlayWidget : m_overlay_widget
```

Sources: [src/editor/overlay_widget.hpp:43-183](), [src/editor/overlay_widget.cpp:50-235](), [src/editor/editor.hpp:25-26]()

### EditorToolboxWidget

The `EditorToolboxWidget` provides the interface for selecting tiles and objects to place in the level. Located usually at the right side of the editor view, it encapsulates an `EditorTilebox` which manages the tile/icon grid showing available tiles and objects.

Key features:

- Displays selectable tile groups and object groups.
- Contains tool icons to switch modes: rubber (erase), selection modes, node marker, move mode, undo.
- Handles mouse input events to select tiles/objects or switch tools.
- Updates the mouse cursor icon depending on the selected tool.
- Opens relevant menus for tilegroup or objectgroup selection.
- Controls the tilebox selection and input type (tile, object, none).

The toolbox widget notifies the editor to update autotile sets and mouse icon when selection changes.

```mermaid
classDiagram
    class EditorToolboxWidget {
        -Editor& m_editor
        -EditorTilebox* m_tilebox
        -ToolIcon* m_rubber
        -ToolIcon* m_select_mode
        -ToolIcon* m_node_marker_mode
        -ToolIcon* m_move_mode
        -ToolIcon* m_undo_mode
        +draw(DrawingContext&)
        +on_mouse_button_down(SDL_MouseButtonEvent&)
        +on_mouse_button_up(SDL_MouseButtonEvent&)
        +update_mouse_icon()
        +select_tilegroup(int id)
        +select_objectgroup(int id)
    }

    Editor "1" --> "1" EditorToolboxWidget : m_toolbox_widget
    EditorToolboxWidget "1" --> "1" EditorTilebox : m_tilebox
```

Sources: [src/editor/toolbox_widget.hpp:35-58](), [src/editor/toolbox_widget.cpp:39-196](), [src/editor/editor.hpp:26-29]()

### EditorLayersWidget

The `EditorLayersWidget` manages the layers within a level's sector. It displays icons for layers, allowing the user to select which layer is active for editing, to add new layers, and to scroll through existing layers if there are many.

Responsibilities:

- Render a vertical list of layer icons.
- Allow selection and highlighting of layers.
- Show tooltips for hovered layers.
- Display an add layer tilebox for picking new layers.
- Manage scrolling when the layers list exceeds display area.
- Handle mouse events for selecting layers and interacting with the add layer box.

Internally, it stores a list of `LayerIcon` objects and an optional add-layer tilebox.

```mermaid
classDiagram
    class EditorLayersWidget {
        -Editor& m_editor
        -std::vector<std::unique_ptr<LayerIcon>> m_layer_icons
        -EditorTilebox* m_add_layer_box
        -bool m_add_layer_box_visible
        -Tip* m_object_tip
        +draw(DrawingContext&)
        +update(float dt_sec)
        +on_mouse_button_down(SDL_MouseButtonEvent&)
        +on_mouse_button_up(SDL_MouseButtonEvent&)
        +refresh_layers()
        +add_layer(GameObject*)
        +get_selected_tilemap()
    }

    Editor "1" --> "1" EditorLayersWidget : m_layers_widget
```

Sources: [src/editor/layers_widget.hpp:42-61](), [src/editor/layers_widget.cpp:44-210](), [src/editor/editor.hpp:29]()

### EditorToolbarWidget

The `EditorToolbarWidget` is another widget owned by the editor that typically shows a toolbar with buttons to toggle various editor functions such as showing draggables and snapping mode. This widget enhances usability by giving quick access to common editor toggles. Its internal implementation is initialized similarly to others.  

Sources: [src/editor/editor.cpp:175-188]()

## Menu Integration

The editor utilizes a set of menus for higher-level operations like loading/saving levels, editing properties, and managing objects and tile groups.

Relevant menu classes and their roles:

- **EditorMenu**: Main menu inside the editor, providing save, test, options, and exit functions.
- **EditorLevelSelectMenu**: UI for opening, creating, or deleting levels within a world.
- **EditorLevelsetMenu**: Editing the world or levelset properties.
- **EditorSectorsMenu**: Handles selection, creation, and deletion of sectors in a level.
- **EditorTilegroupMenu** and **EditorObjectgroupMenu**: Used to select different logical groups of tiles or objects.

The menus are typically invoked from the editor's event handlers and interact tightly with the `Editor` class by requesting actions such as saving, loading, or switching levels.

```mermaid
graph TD
    Editor["Editor"]
    
    subgraph EditorMenus
        EditorMain["EditorMenu"]
        LevelSelect["EditorLevelSelectMenu"]
        LevelsetMenu["EditorLevelsetMenu"]
        SectorsMenu["EditorSectorsMenu"]
        TilegroupMenu["EditorTilegroupMenu"]
        ObjectgroupMenu["EditorObjectgroupMenu"]
    end
    
    Editor --> EditorMain
    EditorMain --> LevelSelect
    EditorMain --> LevelsetMenu
    EditorMain --> SectorsMenu
    EditorMain --> TilegroupMenu
    EditorMain --> ObjectgroupMenu
```

Sources: [src/supertux/menu/editor_menu.cpp:17-210](), [src/supertux/menu/editor_level_select_menu.cpp:17-210](), [src/supertux/menu/editor_levelset_select_menu.cpp:17-149](), [src/supertux/menu/editor_sectors_menu.cpp:17-132]()

## Interaction Flow

The editor components collaborate closely during a typical editing session:

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant Toolbox as EditorToolboxWidget
    participant Overlay as EditorOverlayWidget
    participant Layers as EditorLayersWidget
    participant Menu as EditorMenu
    
    User->>Editor: Sends mouse/keyboard input
    Editor->>Toolbox: Forwards input (e.g., select tile/object)
    Toolbox->>Editor: Updates tool state, mouse cursor
    
    Editor->>Overlay: Forwards input (e.g., place tile, move object)
    Overlay->>Editor: Updates level state, selection
    
    Editor->>Layers: Forwards input (e.g., change active layer)
    Layers->>Editor: Updates active layer
    
    User->>Menu: Opens editor menus (Esc, menu buttons)
    Menu->>Editor: Invokes save/load/test actions
    
    Editor->>User: Draws UI and level viewport with widgets overlays
```

This flow ensures cohesive, responsive editing where tool selection, direct manipulation, and global commands unify seamlessly.

Sources: [src/editor/editor.cpp:421-460]() 

## Drawing and Updating

The editor's `draw` and `update` methods systematically iterate over widgets and the current level sector to render and update editor visuals and state.

**Draw sequence**:
- Create a `DrawingContext` from the compositor.
- Draw the editor background if loaded.
- Draw each widget in `m_widgets` in order.
- Draw the current sector contents.
- Draw the mouse cursor.

**Update sequence**:
- Handle input state and keyboard shortcuts.
- Update the camera and smooth scrolling.
- Update the current sector and its game objects.
- Update each widget's internal state.
- Clean up any removed markers or temporary elements.

These ensure the editor interface is visually consistent and interactive each frame.

Sources: [src/editor/editor.cpp:222-295]()

## Summary Table of Editor Components and Responsibilities

| Component              | Class Name             | Primary Responsibility                         |
|------------------------|------------------------|-----------------------------------------------|
| Main Editor Controller | `Editor`               | Coordinates entire editor session, manages level data and widgets |
| Tile/Object Toolbox    | `EditorToolboxWidget`  | Tile and object selection and tool switching  |
| Tile Selection Grid     | `EditorTilebox` (subclass) | Visual grid for tiles and object icons       |
| Layers Panel           | `EditorLayersWidget`   | Select, display, add, and scroll layers       |
| Object and Layer Icons | `ObjectIcon`, `LayerIcon` | Represent game objects and layers in UI      |
| Mouse Input Overlay    | `EditorOverlayWidget`  | Direct manipulation of tiles and objects      |
| Toolbar Panel          | `EditorToolbarWidget`  | Toggle buttons and additional editor options  |
| Menus                  | `EditorMenu` and related  | Level/world/sector management and general commands |

Sources: Combined from all references above.

---

This completes the detailed technical overview of the main editor components in SuperTux. These components integrate tightly to provide a robust level editing experience combining direct graphical interaction with hierarchical data management through menus and widgets.

Sources:  
[src/editor/editor.cpp:90-189,221-295,420-460,1044-1073](),  
[src/editor/editor.hpp:17-203](),  
[src/editor/overlay_widget.cpp:50-235](),  
[src/editor/overlay_widget.hpp:43-183](),  
[src/editor/toolbox_widget.cpp:39-196](),  
[src/editor/toolbox_widget.hpp:35-58](),  
[src/editor/layers_widget.cpp:44-210](),  
[src/supertux/menu/editor_menu.cpp:17-210](),  
[src/supertux/menu/editor_level_select_menu.cpp:17-210](),  
[src/supertux/menu/editor_levelset_select_menu.cpp:17-149](),  
[src/supertux/menu/editor_sectors_menu.cpp:17-132]()

---

# Page: Tile & Object Placement

# Tile & Object Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/node_circle.png
- data/images/engine/editor/objects.stoi
- data/images/engine/editor/resize_arrow.png
- src/badguy/dart.cpp
- src/badguy/dart.hpp
- src/badguy/darttrap.cpp
- src/badguy/darttrap.hpp
- src/badguy/flame.cpp
- src/badguy/flame.hpp
- src/badguy/zeekling.hpp
- src/editor/marker_object.cpp
- src/editor/marker_object.hpp
- src/editor/node_marker.cpp
- src/editor/node_marker.hpp
- src/editor/object_menu.cpp
- src/editor/object_menu.hpp
- src/editor/object_option.cpp
- src/editor/object_option.hpp
- src/editor/object_settings.cpp
- src/editor/object_settings.hpp
- src/editor/resize_marker.cpp
- src/editor/resize_marker.hpp
- src/editor/tip.cpp
- src/editor/tip.hpp
- src/gui/item_intfield.hpp
- src/gui/item_script_line.cpp
- src/gui/item_script_line.hpp
- src/gui/item_textfield.hpp
- src/gui/menu.cpp
- src/gui/menu.hpp
- src/gui/menu_item.hpp
- src/gui/menu_script.cpp
- src/gui/menu_script.hpp
- src/object/path.cpp
- src/object/path.hpp
- src/object/path_walker.cpp
- src/object/path_walker.hpp
- src/supertux/game_object_factory.cpp
- src/supertux/game_object_factory.hpp
- src/supertux/object_factory.cpp
- src/supertux/object_factory.hpp

</details>



This page documents the technical details of how tiles and objects are placed, selected, and edited within the SuperTux level editor. It covers the main UI components involved in placement, the data flow during editing interactions, and details about object settings, including how option menus are created and markers are used to assist editing.

The main focus is on the underlying implementation, key classes, and functions, and the interaction between user input and game world modifications.

---

## Overview

SuperTux’s level editor uses a combination of UI widgets and core data structures to enable efficient placement and manipulation of tiles and game objects within levels.

### Key Concepts:

- **Tiles** represent the static blocks forming the map surface.
- **Objects** are entities like enemies, bonuses, or triggers, which have properties and behaviors.
- **Markers** are editor visual helpers representing nodes, paths, or resize controls.

Tiles and objects are placed and edited primarily through:

- **EditorToolboxWidget** — Select tiles, objects, and editing tools.
- **EditorOverlayWidget** — Handles raw user input and executes placement/removal actions.
- **ObjectSettings** and **ObjectOption** classes — Manage configurable settings for placed objects.
- **Path** and **PathWalker** classes — Manage multi-node paths allowing animated object movement.

---

## UI Components for Placement

### EditorToolboxWidget (`src/editor/toolbox_widget.hpp/cpp`)

- Contains the **EditorTilebox** for tile or object selection.
- Provides different editing modes (Placement, Fill, Replace, Select).
- Maintains current selection state and updates mouse cursors accordingly.

Key members:
```cpp
class EditorToolboxWidget {
    EditorTilebox m_tilebox;                 // tile/object selection box
    void draw(DrawingContext& context);
    void update(float dt_sec);
    int get_tileselect_select_mode() const;
    int get_tileselect_move_mode() const;
    // ...
};
```

`EditorTilebox` holds the currently selected tiles or object class and input type for placement:
```cpp
class EditorTilebox {
    InputType m_input_type;                  // e.g. TILE, OBJECT, PATH_NODE
    std::string m_object;                    // selected object class name
    TileSelection* m_tiles;                  // currently selected tiles
    TileSelection* get_tiles();
    std::string get_object();
    InputType get_input_type();
    // ...
};
```

The toolbox widget works as the entry point for what will be placed and how.

### EditorOverlayWidget (`src/editor/overlay_widget.hpp/cpp`)

Responsible for interpreting input events and executing placement operations.

Capabilities:

- Map mouse events to tile or sector coordinates.
- Place tiles or objects based on toolbox selection and mode.
- Support fill, replace and rectangular selection operations on tiles.
- Grab, move, clone and delete objects.
- Support editing path nodes for moving platforms and other path-following objects.

Key methods include:

- `input_tile(Vector pos, uint32_t button_mask)` — place a tile at given position.
- `input_autotile(Vector pos, uint32_t button_mask)` — specialized autotiling logic.
- `put_tiles(Vector pos, TileSelection* tiles)` — place multiple tiles.
- `fill()` — fill an area with a tile.
- `replace()` — replace a certain tile all over a tilemap.
- `edit_path(PathGameObject* path_obj, GameObject*)` — enter path node editing mode.

Internal members track hover state, current drag object, editing modes, and autotile flags.

---

## Tile Placement Flow

Tile placement happens primarily in `EditorOverlayWidget`. When the user clicks or drags over the level:

1. Mouse position is converted into tilemap coordinates.
2. The selected tile(s) from the toolbox are placed on the tilemap.
3. For drag operations, line interpolation places tiles along the mouse path.
4. Autotile mode automatically applies autotiling algorithms to seamlessly select tile variants.
5. Fill and replace operations allow mass editing based on tile type.

Key method calls for tile placement:

- `input_tile(Vector pos, uint32_t button_mask)` — places a single tile or multiple tiles if dragging.
- `input_autotile(Vector pos, uint32_t button_mask)` — applies autotiling logic.
- `put_tiles(Vector pos, TileSelection* tiles)` — directly places the passed tile selection at the position.

The tilemap state is saved before operations to support undo/redo functionality.

---

## Object Placement and Editing

Objects are created, positioned, selected, and edited differently from tiles:

- Selecting an object class from the toolbox sets the object input mode.
- Clicking in the editor adds a new object of the chosen type at the mouse location.
- Objects can be grabbed (selected), moved by dragging, cloned (Ctrl+Drag), or deleted (rubber tool).
- Object selection updates actor hover states and shows object settings in property panels.
- Editing path objects consists of selecting the path and manipulating its nodes using special markers.

### Important Classes and Methods:

- **GameObject**: base for all game objects placed in the world.
- **ObjectSettings** (`src/editor/object_settings.hpp/cpp`): holds configurable options for each object class.
- **BaseObjectOption** and derived classes (`src/editor/object_option.hpp/cpp`): represent one editable property of an object with support for parsing, saving, menu UI creation, and serialization.
- **ObjectFactory** (`src/supertux/object_factory.cpp/hpp`): responsible for creating object instances by name.

Example: In `EditorOverlayWidget::event()` the code detects if the selected tool is object placement and triggers object creation by calling `Sector::get().add<GameObjectSubclass>()`, initializing the new object with its settings.

---

## Object Settings and Options

Each object class exposes a set of options to be edited in the GUI. These are represented by `ObjectSettings` and a variety of `ObjectOption` subclasses.

### ObjectSettings

- Constructed with a name and UID.
- Holds a vector of `unique_ptr<BaseObjectOption>`.
- Provides multiple helper methods like `add_bool()`, `add_int()`, `add_color()`, `add_walk_mode()`, `add_objects()`, `add_script()`, etc.
- Options can be reordered and given descriptions.
- Used by the editor to create menus for adjusting properties of objects.

Example method (simplified):
```cpp
std::unique_ptr<BaseObjectOption>& ObjectSettings::add_float(const std::string& text, float* value_ptr, const std::string& key, std::optional<float> default_value, unsigned int flags);
```

### ObjectOption Types

- `BoolObjectOption` — bool toggle option.
- `IntObjectOption` — integer input option.
- `FloatObjectOption` — floating-point input option.
- `ColorObjectOption` — RGB or RGBA color picker.
- `DirectionOption` — directional enumerations.
- `StringSelectObjectOption` — string selections for modes such as walk modes.
- `RemoveObjectOption` — option for removing the object.
- `ScriptObjectOption` — inline script editing.  
- Others for sprites, sound, text, arrays, labels.

Each option:

- Implements `parse()`, `save()`, `to_string()` for parsing and serialising.
- Implements `add_to_menu(Menu& menu)` and `create_interface_control()` for GUI creation.
- Tracks current value pointer and optional default value.
- Distinguishes visible and hidden options with flags.

---

## Path and Node Editing

Moving platforms and objects that traverse a path use `Path` and `PathWalker` classes.

### Path (`src/object/path.hpp/cpp`)

- Holds a vector of `Node` objects representing waypoints.
- Each node supports Bezier curve control points (`bezier_before`, `bezier_after`) to create smooth curves.
- Supports different walk modes: `ONE_SHOT`, `PING_PONG`, and `CIRCULAR`.
- Paths can be loaded/saved from .nut or level data using S-expression readers/writers.

### PathWalker (`src/object/path_walker.hpp/cpp`)

- Controls progression along the `Path` based on elapsed time and speed.
- Calculates current position interpolated by Bezier curves.
- Supports start/stop, jumping to nodes, advancing/goback nodes.
- Provides smooth interpolation and easing functions.
- Used by path-following objects to update their positions every frame.

### Editor Node Markers (`src/editor/node_marker.cpp/hpp`)

- Specialized visual widgets that assist with graphical editing of path nodes.
- Allow dragging nodes, adding new nodes, deleting nodes, and modifying Bezier handles.
- Shown during editing mode through `EditorOverlayWidget::edit_path()`.
- Provide intuitive manipulation of path geometry.

---

## Data Flow Diagram Between Key Systems

```mermaid
flowchart TD
  UserInput["User Input\n(Mouse, Keyboard)"] --> ToolboxWidget["EditorToolboxWidget\n(select tiles/objects, modes)"]
  UserInput --> OverlayWidget["EditorOverlayWidget\n(input handling, placement)"]

  ToolboxWidget --> PlacementMode["Placement Mode\n(tile, object, path, fill, autotile)"]
  ToolboxWidget --> TileSelection["Selected Tiles / Objects"]

  OverlayWidget --> InputProcessing["Process Input\n(map screen to level coordinates)"]
  InputProcessing --> PlacementMode

  PlacementMode --> TileMap["TileMap\n(modify tiles in sector)"]
  PlacementMode --> SectorObjects["Sector (GameObject Management)"]

  TileMap --> UndoSystem["Undo System\n(save tile state per action)"]
  SectorObjects --> UndoSystem

  OverlayWidget --> ObjectSettings["Object Settings\n(options menus for objects)"]
  OverlayWidget --> PathEditing["Path Editor\n(node markers, bezier handles)"]
```

Sources:  
- [src/editor/toolbox_widget.hpp:17-56]()  
- [src/editor/overlay_widget.cpp:60-120]()  
- [src/editor/object_settings.cpp:17-181]()  
- [src/editor/object_option.cpp:17-258]()  
- [src/object/path.cpp:19-224]()  
- [src/object/path_walker.cpp:17-247]()  

---

## Class Association Diagram: Placement & Object Settings

```mermaid
classDiagram
  class EditorToolboxWidget {
    +EditorTilebox m_tilebox
    +draw()
    +update()
  }
  class EditorTilebox {
    +InputType m_input_type
    +std::string m_object
    +TileSelection* m_tiles
  }
  class EditorOverlayWidget {
    +void input_tile(Vector, uint32_t)
    +void input_autotile(Vector, uint32_t)
    +void put_tiles(Vector, TileSelection*)
    +void edit_path(PathGameObject*, GameObject*)
  }
  class ObjectSettings {
    +add_bool()
    +add_int()
    +add_color()
    +add_walk_mode()
    +std::vector<std::unique_ptr<BaseObjectOption>> m_options
  }
  class BaseObjectOption {
    +parse()
    +save()
    +add_to_menu(Menu&)
    +create_interface_control()
  }
  class Path {
    +std::vector<Node> m_nodes
    +WalkMode m_mode
  }
  class PathWalker {
    +update(float)
    +get_pos()
    +goto_node()
  }

  EditorToolboxWidget --> EditorTilebox
  EditorOverlayWidget --> EditorToolboxWidget : uses selected tiles/objects
  EditorOverlayWidget --> ObjectSettings
  ObjectSettings <|-- BaseObjectOption
  EditorOverlayWidget --> Path
  PathWalker --> Path
```

Sources:  
- [src/editor/toolbox_widget.hpp:17-56]()  
- [src/editor/overlay_widget.hpp:44-56]()  
- [src/editor/object_settings.hpp:44-181]()  
- [src/editor/object_option.hpp:58-239]()  
- [src/object/path.hpp:19-124]()  
- [src/object/path_walker.hpp:17-98]()

---

## Object Settings to Menu Integration

Each `ObjectOption` subclass knows how to insert itself into an editor menu for the object property dialogs:

- Uses `Menu` interface (`src/gui/menu.hpp/cpp`) for menu construction.
- Options create corresponding `MenuItem` widgets, e.g., toggle, intfield, color picker.
- `add_to_menu(Menu&)` is called for each option while building the object property menu.
- Options can create corresponding interface controls for in-place editing.

Example:

```cpp
void BoolObjectOption::add_to_menu(Menu& menu) const {
  menu.add_toggle(-1, get_text(), m_value_pointer);
}
```

This design decouples option data parsing and saving from the UI rendering.

Sources:  
- [src/editor/object_option.cpp:141-163]()  
- [src/gui/menu.hpp:55-167]()  
- [src/editor/object_settings.cpp:30-179]()

---

## Summary

The tile and object placement system in SuperTux level editor integrates multiple components from UI widgets through core game data structures:

- **EditorToolboxWidget** lets users select tiles, objects, and placement modes.
- **EditorOverlayWidget** handles user input, performs tile/object placement, and manages path editing.
- **ObjectSettings** and **BaseObjectOption** classes modularly represent editable properties, allowing flexible menus per object.
- **Path** and **PathWalker** classes provide multi-node paths to animated objects.
- Undo/Redo integration ensures safe editing.
- Visual markers support intuitive path and transform editing.

This modular architecture efficiently bridges user interaction and level data modifications, enabling robust and flexible level design.

---

# Sources

- [src/editor/toolbox_widget.hpp:17-56]()
- [src/editor/toolbox_widget.cpp:38-57]()
- [src/editor/overlay_widget.hpp:44-56]()
- [src/editor/overlay_widget.cpp:60-120]()
- [src/editor/object_settings.hpp:31-181]()
- [src/editor/object_settings.cpp:17-181]()
- [src/editor/object_option.hpp:58-239]()
- [src/editor/object_option.cpp:141-163]()
- [src/object/path.hpp:19-124]()
- [src/object/path.cpp:19-224]()
- [src/object/path_walker.hpp:17-98]()
- [src/object/path_walker.cpp:17-247]()
- [src/supertux/object_factory.cpp:24-101]()
- [src/gui/menu.hpp:55-167]()

---

# Page: Particle Editor & Interface Controls

# Particle Editor & Interface Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/editor/particle_editor.cpp
- src/editor/particle_editor.hpp
- src/gui/menu_color.cpp
- src/gui/menu_color.hpp
- src/interface/control.cpp
- src/interface/control.hpp
- src/interface/control_button.cpp
- src/interface/control_checkbox.cpp
- src/interface/control_enum.hpp
- src/interface/control_textbox.cpp
- src/interface/control_textbox.hpp
- src/interface/control_textbox_float.cpp
- src/interface/control_textbox_float.hpp
- src/interface/control_textbox_int.cpp
- src/object/custom_particle_system.cpp
- src/object/custom_particle_system.hpp
- src/object/custom_particle_system_file.hpp
- src/supertux/menu/particle_editor_menu.cpp
- src/supertux/menu/particle_editor_open.cpp

</details>



This page documents the **Particle Editor** screen within SuperTux and the underlying **src/interface widget control toolkit** that it uses. The particle editor enables users to create and configure custom particle systems visually, with the interface built upon a robust set of modular controls such as textboxes, enums, checkboxes, and buttons. We delve into the implementation architecture, data flow, and key classes that make this functionality work.

---

## 1. Particle Editor Overview

The Particle Editor allows editing `CustomParticleSystem` objects, which represent particle systems with various configurable attributes such as particle lifetime, speed, acceleration, color, textures, and behavior modes. The editor provides immediate visual feedback, mouse and keyboard interactions, undo/redo functionality, and file management for particle configurations.

### Key Characteristics

- The editor is implemented as a `Screen` subclass (`ParticleEditor`) that maintains UI controls bound to a `CustomParticleSystem`.
- Supports loading and saving `.stcp` (SuperTux Custom Particle) files.
- Has two main control sets: main particle properties and texture selection.
- Implements validation and clamping via control callbacks.
- Supports undo and redo stacks for property changes.

### Main Classes and Files

| Class/File                | Description                                                     |
|--------------------------|-----------------------------------------------------------------|
| `ParticleEditor`         | Main editor screen class managing the UI and particle system   |
| `CustomParticleSystem`   | Represents the particle system being edited                     |
| `InterfaceControl` and derived controls | Toolkit of controls (textbox, enum, checkbox, button)        |
| `ParticleEditorMenu`     | Menu screen for particle editor options                         |
| `ParticleEditorOpen`     | File open menu for loading particle configuration `.stcp` files|
| `ControlTextboxFloat`    | Floating-point textbox control                                  |
| `ControlEnum`            | Enum dropdown selection widget                                  |

These classes are implemented mainly in `src/editor/particle_editor.cpp`, `src/object/custom_particle_system.cpp`, and under `src/interface/`.

---

## 2. ParticleEditor Class Implementation

The core editor class is `ParticleEditor` defined in [src/editor/particle_editor.hpp:37-128]() and implemented in [src/editor/particle_editor.cpp:42-183]() (with longer code not fully shown). It inherits from the general `Screen` interface, managing drawing and input, and from `Currenton`, a utility singleton pattern for access control.

### Lifecycle and Setup

- Construction loads default or specified particle configuration:
  - Calls `reload()` which:
    - Loads particle file into `CustomParticleSystem` (`reload_particles()`).
    - Resets UI controls (`reset_main_ui()` and `reset_texture_ui()`).
    - Clears undo/redo stacks and saves initial state.
- Provides `draw()` and `update()` called every frame to render UI and update particles.
- Handles user input events and keyboard shortcuts (`event()`, `update_keyboard()`).
- Supports quitting, reactivating, and opening file dialogs.

### UI Controls Management

- Controls held as `std::vector<std::unique_ptr<InterfaceControl>> m_controls` for main UI.
- Texture tab controls in `m_controls_textures`, with rebind callbacks in `m_texture_rebinds`.
- Helper methods to add common control types:
  - `addTextboxFloat()`, `addTextboxInt()`
  - `addCheckbox()`
  - `addControl()` (for generic controls)
  - `addEasingEnum()` (for easing mode selections)
- Validation callbacks are used for input clamping and value checking.

### Undo/Redo

- `m_undo_stack` and `m_redo_stack` store snapshots of particle properties (`CustomParticleSystem::ParticleProps`).
- `push_version()`, `undo()`, and `redo()` manage edit history.

---

## 3. CustomParticleSystem Data Model

The particle system being edited, `CustomParticleSystem` ([src/object/custom_particle_system.hpp:33-184](), [src/object/custom_particle_system.cpp:1-198]()), inherits from `ParticleSystem_Interactive`. It encapsulates all particle attributes:

- Particle lifetime, delay, and count limits.
- Speed, acceleration, friction.
- Rotation, birth/death modes and easing functions.
- Textures with associated colors and scale.
- Collision and offscreen behaviors.

The editor creates and edits an instance of this class and binds UI control values directly to its properties.

---

## 4. Interface Control Widget Toolkit

The Particle Editor UI controls are based on the generic InterfaceControl system designed in `src/interface/`:

- **InterfaceControl**: Base class (in `control.hpp`), derived from a more general `Widget` class.
  - Supports drawing, focus management, mouse and keyboard event handling.
  - Contains label rendering and callback lists (`m_on_activate_callbacks`, `m_on_change_callbacks`).

- **ControlTextbox (and specialized float/int variants)**:
  - Multi-line editable textbox supporting text selection, copy/paste, cursor movement, and validation.
  - Cursor blink timer for caret visibility.
  - Parse and revert mechanisms to validate/control bound values.
  - Example: `ControlTextboxFloat` manages float variables with clamping callbacks.

- **ControlEnum**:
  - Dropdown enumeration selector with clickable list items.
  - Supports opening/closing the dropdown and selecting options.
  - Values bound directly to enum variables.
  - Code founded in `src/interface/control_enum.hpp` including templating for arbitrary enums.

- **ControlCheckbox**, **ControlButton**: Boolean toggles and clickable buttons.

### Input and Event Flow

- Each control implements event handlers `on_mouse_button_down/up`, `on_mouse_motion`, `on_key_down/up`, etc.
- Controls notify via callbacks on activation or value changes.
- The editor sets these callbacks to update particle properties and manage editor state.

---

## 5. Data Flow and Interaction Diagram

Below is an overview diagram illustrating how the particle editor, interface controls, and particle system classes interact:

```mermaid
classDiagram
  class ParticleEditor {
    +m_particles: CustomParticleSystem
    +m_controls: vector<unique_ptr<InterfaceControl>>
    +void reload()
    +void draw()
    +void update()
    +void event(SDL_Event)
  }
  class CustomParticleSystem {
    +m_max_amount: int
    +m_delay: float
    +m_particle_lifetime: float
    +... properties ...
    +void update(float)
    +void draw(DrawingContext&)
  }
  class InterfaceControl {
    +draw(DrawingContext&)
    +on_mouse_button_down(SDL_MouseButtonEvent)
    +on_key_down(SDL_KeyboardEvent)
    +m_on_activate_callbacks: vector<function<void()>>
    +m_on_change_callbacks: vector<function<void()>>
  }
  class ControlTextboxFloat {
    +bind_value(float*)
    +validate_callback(ControlTextboxFloat*, float): bool
    +draw(DrawingContext&)
  }
  class ControlEnum {
    +bind_value(T*)
    +add_option(T, string)
    +draw(DrawingContext&)
  }

  ParticleEditor "1" o-- "1" CustomParticleSystem : owns >
  ParticleEditor "1" o-- "*" InterfaceControl : has >
  InterfaceControl <|-- ControlTextboxFloat
  InterfaceControl <|-- ControlEnum

  ParticleEditor ..> ControlTextboxFloat : creates and manages
  ParticleEditor ..> ControlEnum : creates and manages
  ControlTextboxFloat --> CustomParticleSystem : modifies bound properties
  ControlEnum --> CustomParticleSystem : modifies bound properties
```

**Notes:**
- `ParticleEditor` holds a particle system and multiple controls bound to its properties.
- Controls handle user input and update particle properties immediately.
- The editor orchestrates drawing and event passing.

Sources: [src/editor/particle_editor.hpp:37-128](), [src/editor/particle_editor.cpp:42-183](), [src/object/custom_particle_system.hpp:33-184](), [src/interface/control.hpp:17-84](), [src/interface/control_textbox.cpp:1-218](), [src/interface/control_enum.hpp:17-185]().

---

## 6. Control Addition and Binding in ParticleEditor

The editor initializes controls, binding them to particle properties and setting validation callbacks, for example:

- Integer textbox for maximum particle amount with clamping between 0 and 500.
- Float textboxes for delay, lifetime, birth/death durations with corresponding validators.
- Checkboxes such as "Spawn anywhere".
- Drop-down enums for birth and death modes (Shrink, Fade, None).
- Float textboxes with imprecision for speed X/Y parameters.

These are added via helper methods like `addTextboxInt`, `addTextboxFloatWithImprecision`, and `addControl` passing in unique control instances.

Example snippet from [src/editor/particle_editor.cpp:109-179]():

```cpp
addTextboxInt(_("Max amount"), &(m_particles->m_max_amount), [](ControlTextboxInt* ctrl, int i) {
  if (i < 0) { ctrl->set_value(0); return false; }
  if (i > 500) { ctrl->set_value(500); return false; }
  return true;
});

addCheckbox(_("Spawn anywhere"), &(m_particles->m_cover_screen));

auto birth_mode = std::make_unique<ControlEnum<CustomParticleSystem::FadeMode>>();
birth_mode->add_option(CustomParticleSystem::FadeMode::Shrink, _("Grow"));
birth_mode->add_option(CustomParticleSystem::FadeMode::Fade, _("Fade in"));
birth_mode->add_option(CustomParticleSystem::FadeMode::None, _("None"));
birth_mode->bind_value(&(m_particles->m_particle_birth_mode));
addControl(_("Birth mode"), std::move(birth_mode));
```

Sources: [src/editor/particle_editor.cpp:109-179]().

---

## 7. Particle Editor Menu and File Dialog Integration

The particle editor utilizes menus and dialogs implemented via the GUI menu system:

- `ParticleEditorMenu` provides actions like New, Save, Save As, Load, Open Directory, Help, and Quit Editor.
- `ParticleEditorOpen` is a menu specialized for selecting `.stcp` files from `/particles/` directory.
- Menu actions call ParticleEditor methods for opening, saving, or quitting.
- Use `MenuManager` for menu stack management, dialogs, and file selection.

The menus use menu items (`MenuItem`) to trigger actions which call into the particle editor instance.

Sources: [src/supertux/menu/particle_editor_menu.cpp:17-135](), [src/supertux/menu/particle_editor_open.cpp:17-73]().

---

## 8. Summary: Particle Editor and Controls Integration

The Particle Editor in SuperTux is a sophisticated yet modular system built on the combination of:

- A concrete particle system model (`CustomParticleSystem`) with richly parameterized attributes.
- A visual editor UI (`ParticleEditor` Screen) that:
  - Dynamically creates and binds interface controls to particle attributes.
  - Supports user input, validation, and focused editing.
  - Enables loading, saving, undo/redo, and texture selection.
- A reusable widget toolkit (`InterfaceControl` base, with specializations like `ControlTextboxFloat` and `ControlEnum`) that:
  - Handles text input, enum dropdowns, checkboxes, buttons.
  - Manages event handling, drawing, and callbacks for interaction.

Together, these components facilitate a user-friendly particle creation workflow inside the SuperTux editor environment.

---

## 9. Additional Mermaid Diagram: Natural Language to Code Entities in Particle Editor

```mermaid
graph TB
  PN["Particle Editor (Natural Language)"] -->|Implements| PE["ParticleEditor (src/editor/particle_editor.hpp/cpp)"]
  PN -->|Edits| CPS["CustomParticleSystem (src/object/custom_particle_system.hpp/cpp)"]
  PN -->|Uses| IC["InterfaceControl classes (src/interface/)"]

  PE -->|Holds controls list| IC
  PE -->|Holds particle instance| CPS
  PE -->|Responds to input| Input["SDL Events & Controller"]

  IC -->|Types| CTB["ControlTextboxFloat (src/interface/control_textbox_float.cpp)"]
  IC -->|Types| CE["ControlEnum (src/interface/control_enum.hpp)"]
  IC -->|Types| CB["ControlButton / ControlCheckbox (src/interface/control_button.cpp)"]

  CPS -->|Stores particle attributes| Attr["Particle properties (lifetime, speed, textures, etc.)"]

  Input -.-> PE
  PE -.-> CPS
  PE -.-> IC
```

Sources: [src/editor/particle_editor.hpp:37-128](), [src/editor/particle_editor.cpp:42-183](), [src/object/custom_particle_system.hpp:33-184](), [src/interface/control.hpp:17-84](), [src/interface/control_enum.hpp:17-185](), [src/interface/control_textbox.cpp:1-218]().

---

## In Conclusion

This page explained the implementation and design of the Particle Editor and its interface controls subsystem in SuperTux. By providing technical insight into class structure, UI architecture, control binding, and data flow, developers and contributors can better understand, maintain, and extend this system.

---

# Sources

- src/editor/particle_editor.hpp:37-128
- src/editor/particle_editor.cpp:42-183
- src/object/custom_particle_system.hpp:33-184
- src/object/custom_particle_system.cpp:1-198
- src/interface/control.hpp:17-85
- src/interface/control_textbox.cpp:1-218
- src/interface/control_enum.hpp:17-185
- src/supertux/menu/particle_editor_menu.cpp:17-136
- src/supertux/menu/particle_editor_open.cpp:17-74

---

# Page: User Interface & Menus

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

# Page: Menu Framework

# Menu Framework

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
- src/gui/item_action.cpp
- src/gui/item_action.hpp
- src/gui/item_back.cpp
- src/gui/item_back.hpp
- src/gui/item_color.cpp
- src/gui/item_controlfield.cpp
- src/gui/item_floatfield.cpp
- src/gui/item_goto.cpp
- src/gui/item_hl.cpp
- src/gui/item_intfield.cpp
- src/gui/item_intfield.hpp
- src/gui/item_label.cpp
- src/gui/item_script.cpp
- src/gui/item_script_line.cpp
- src/gui/item_script_line.hpp
- src/gui/item_string_array.cpp
- src/gui/item_string_array.hpp
- src/gui/item_stringselect.cpp
- src/gui/item_stringselect.hpp
- src/gui/item_textfield.cpp
- src/gui/item_textfield.hpp
- src/gui/item_toggle.cpp
- src/gui/menu.cpp
- src/gui/menu.hpp
- src/gui/menu_filesystem.cpp
- src/gui/menu_filesystem.hpp
- src/gui/menu_item.cpp
- src/gui/menu_item.hpp
- src/gui/menu_manager.cpp
- src/gui/menu_manager.hpp
- src/gui/menu_script.cpp
- src/gui/menu_script.hpp
- src/gui/menu_string_array.cpp
- src/gui/menu_string_array.hpp
- src/object/textscroller.cpp
- src/object/textscroller.hpp
- src/physfs/physfs_file_system.cpp
- src/physfs/physfs_file_system.hpp
- src/physfs/util.cpp
- src/physfs/util.hpp
- src/supertux/colorscheme.cpp
- src/supertux/colorscheme.hpp
- src/supertux/levelset.cpp
- src/supertux/levelset.hpp
- src/supertux/menu/contrib_levelset_menu.cpp
- src/supertux/menu/contrib_levelset_menu.hpp
- src/supertux/menu/custom_menu_menu.cpp
- src/supertux/menu/download_dialog.cpp
- src/supertux/menu/download_dialog.hpp
- src/supertux/textscroller_screen.cpp
- src/supertux/textscroller_screen.hpp

</details>



The **Menu Framework** in SuperTux is a core subsystem responsible for constructing, displaying, and interacting with in-game menus, dialogs, and text scrollers. It provides an extensible object-oriented infrastructure based on menu hierarchies (`Menu`, `MenuItem`), centralized menu management (`MenuManager`), and persistent storage (`MenuStorage`), as well as the implementation of dialogs and scrolling text objects. This framework underpins virtually all user interface navigation and settings screens in the game.

---

## 1. Overview and Purpose

The menu framework's primary responsibilities include:

- Enabling construction of complex menus composed of diverse interactive menu item types.
- Handling item actions, navigation, input processing, and rendering.
- Managing the lifecycle and transitions of menus, dialogs, and notifications.
- Supporting specialized UI components such as dialogs (modal/popups) and scrolling text objects (e.g., credits or story text).
- Providing integration points with the editor and other subsystems via flexible menu items and dynamic object option menus.

This page provides a detailed exploration of the implementation of this framework, focusing on the following key components:

- `Menu` and `MenuItem` hierarchy
- `MenuManager` singleton for menu stack and input management
- `MenuStorage` for menu instantiation by ID (briefly referenced)
- Dialog system and text scroller object
- Integration with editor object settings and options

Sources: [src/gui/menu.cpp:1-235](), [src/gui/menu.hpp:1-167](), [src/gui/menu_manager.cpp:1-235](), [src/gui/menu_manager.hpp:1-126](), [src/gui/dialog.cpp:1-209](), [src/object/textscroller.cpp:1-221](), [src/editor/object_menu.cpp:1-155](), [src/editor/object_option.cpp:1-258](), [src/editor/object_option.hpp:1-203](), [src/editor/object_settings.cpp:1-181](), [src/editor/object_settings.hpp:1-133]()

---

## 2. Menu and MenuItem Hierarchy

### 2.1 Class `Menu`

The `Menu` class represents a single menu screen containing multiple interactive `MenuItem`s arranged vertically by default. It manages selection, mouse interaction, layout, and rendering.

**Key attributes:**

- `m_items`: Vector of `std::unique_ptr<MenuItem>` storing all items in this menu.
- `m_active_item`: Index of the currently selected item.
- `m_pos`: Central position of the menu on screen.
- `m_menu_width`, `m_menu_height`: Cached dimensions of the menu.
- `m_menu_help_height`: Height of any help text area.
- `m_mouse_deadzone`: Controls mouse input delay after scrolling.

**Key methods:**

- `add_item(std::unique_ptr<MenuItem>)`: Adds an item to the menu and recalculates layout.
- Multiple convenience `add_XXX()` methods to add specific typed items, e.g., `add_label(text)`, `add_entry(id, text)`, `add_toggle(id, text, bool*)`.
- `process_action(const MenuAction&)`: Handles navigation and action triggers.
- `draw(DrawingContext&)`: Renders the menu and its items.
- Navigation methods: `next_item()`, `previous_item()`.
- Selection getters/setters: `get_active_item()`, `set_active_item(int)`.
- `clear()`: Removes all items.

**Item selection and skippable logic:**  
If a new item is skippable, it won't be selected automatically. The first non-skippable item becomes active after adding an item if no selection existed.

**Layout calculations:**  
The menu calculates the dimensions and positions of its items to center the menu and ensure consistent spacing.

```mermaid
classDiagram
    class Menu {
      - std::vector<std::unique_ptr<MenuItem>> m_items
      - int m_active_item
      - Vector m_pos
      - float m_menu_width
      - float m_menu_height
      + add_item(std::unique_ptr<MenuItem>) : MenuItem&
      + add_label(std::string) : ItemLabel&
      + add_entry(int, std::string) : ItemAction&
      + process_action(MenuAction)
      + draw(DrawingContext&)
      + next_item()
      + previous_item()
      + get_active_item() : int
      + set_active_item(int)
    }

    class MenuItem {
      <<abstract>>
      + get_height() : float
      + skippable() : bool
      + activate()
      + draw(DrawingContext&, float y_pos)
    }

    Menu --> "1..*" MenuItem
```

Sources: [src/gui/menu.hpp:55-167](), [src/gui/menu.cpp:1-235]()

---

### 2.2 Class `MenuItem` Hierarchy

`MenuItem` is the abstract base class for all individual menu elements. Various subclasses implement interactive or display widgets such as:

- `ItemLabel`: Non-interactive label text.
- `ItemAction`: Selectable actions with optional callbacks.
- `ItemToggle`: Toggleable boolean controls.
- `ItemTextField`: Editable text input.
- Numerous others: color picker, integer/float fields, lists, submenus, etc.

Each `MenuItem` defines:

- Visual appearance and dimensions.
- Input handling on selection or activation.
- Whether the item can be skipped during navigation.

The flexibility of `MenuItem` subclasses enables complex dynamic menus and configuration screens.

Sources: [src/gui/menu.hpp:23-54](), [src/gui/menu.cpp:17-56]()

---

## 3. MenuManager: Menu Lifecycle and Input Management

### 3.1 Singleton Management and Stack

`MenuManager` is a singleton class responsible for maintaining the active menu stack, handling transitions between menus, and routing inputs.

It supports methods to:

- Set or change the current menu using `set_menu()`.
- Push or pop menus to support layered navigation (`push_menu()`, `pop_menu()`).
- Clear entire menu stack (`clear_menu_stack()`).
- Manage dialogs and notifications separately from menus.
- Process input events and propagate them correctly.
- Support menu repeat input behavior (holding down navigation keys).

Internal data includes:

- `m_menu_stack`: Stack of active `Menu` instances.
- `m_transition`: Manages animated transitions between menus.
- `m_dialog`, `m_notification`: Modal dialog and notification support with controlled display and transitions.
- Timing variables for input repeat behavior.

### 3.2 Input Processing Flow

The `process_input()` method applies controller inputs with repeat logic for holding keys. It prioritizes dialog input if active and otherwise directs navigation and activation to the current menu.

Navigation actions recognized include UP, DOWN, LEFT, RIGHT, HIT (select/enter), BACK (cancel/back).

```mermaid
flowchart TD
    A[Controller Input] --> B{Dialog Active?}
    B -- Yes --> C[Dialog::process_input()]
    B -- No --> D[Current Menu exists?]
    D -- Yes --> E[Check Inputs & set MenuActions]
    E --> F[CurrentMenu::process_action(MenuAction)]
    D -- No --> G[Ignore input]

classDef sys fill:#f9f,stroke:#333,stroke-width:1px;
class B,D sys
```

### 3.3 Drawing and Event Propagation

`MenuManager::draw()` draws dialogs and notifications atop menus, factoring in transitions and passive states.

Dialogs can be passive (non-blocking) or active, affecting input routing. Notifications show transient information.

Event processing is similarly split between dialogs, menus, and notifications based on current state.

```mermaid
sequenceDiagram
    loop Each frame
      MenuManager->>MenuManager: draw()
      alt Dialog is active
        MenuManager->>Dialog: draw()
      else Notification is active
        MenuManager->>Notification: draw()
      else Menu active
        MenuManager->>Menu: draw()
      end
    end
```

Sources: [src/gui/menu_manager.hpp:36-126](), [src/gui/menu_manager.cpp:1-235]()

---

## 4. MenuStorage: Menu Factory

Although not detailed here, `MenuStorage` acts as a centralized factory for menu instances keyed by menu IDs. This allows the `MenuManager` to instantiate menus by ID on demand, supporting code decoupling between menu usage and menu construction.

Menu creation uses polymorphism and smart pointers to return `std::unique_ptr<Menu>` instances to the manager.

Source reference: [src/gui/menu_manager.cpp:217-230]()

---

## 5. Dialogs: Modal Interaction Overlays

The `Dialog` class generalizes modal popup dialogs that appear over menus to request user confirmation, display messages, or present options.

### 5.1 Features

- Text content with variable size and positioning.
- Configurable buttons with callbacks.
- Supports cancel/default button logic.
- Handles mouse and controller input events.
- Renders a semi-transparent background with configurable colors and rounded corners.

### 5.2 Interaction Handling

Mouse hover changes cursor states. Clicking buttons triggers callbacks. Keyboard/controller inputs allow navigation between buttons and activation.

### 5.3 Rendering

The background rectangle sizes dynamically to fit text and buttons.

```mermaid
classDiagram
    class Dialog {
      - std::string m_text
      - std::vector<Button> m_buttons
      - int m_selected_button
      - bool m_passive
      + set_text(std::string)
      + add_button(std::string, std::function)
      + process_input(Controller)
      + event(SDL_Event)
      + draw(DrawingContext)
    }
```

Sources: [src/gui/dialog.cpp:1-209]()

---

## 6. Text Scrollers: Scrolling Text Objects

`TextScroller` is a specialized object for displaying scrolling text, typically used for credits, storyline exposition, or other long text content.

### 6.1 Initialization

- Loads content from `.nut` or `.sexp` style formatted files.
- Supports versions 1 and 2 of the text file format for backward compatibility.
- Parses text lines, images, persons, and blank lines into an internal `m_lines` vector.

### 6.2 Scrolling Behavior

- Scroll speed configurable via `speed` attribute.
- Supports control by player input (if `controllable`).
- Alignment options for text and horizontal anchor.
- Supports fade-in/out at start/end.

### 6.3 Rendering and Input

- Drawn using the `DrawingContext`.
- Input controls mapped via `InputManager` for skipping or pausing scrolling.

```mermaid
classDiagram
    class TextScroller {
      - std::vector<InfoBoxLine*> m_lines
      - float m_scroll
      - float m_default_speed
      - bool m_controllable
      - XAnchor m_x_anchor
      - TextAlign m_text_align
      + parse_file(std::string)
      + process_input()
      + draw(DrawingContext)
      + update(float delta_time)
    }

    enum XAnchor {
      SCROLLER_ANCHOR_LEFT
      SCROLLER_ANCHOR_CENTER
      SCROLLER_ANCHOR_RIGHT
    }

    enum TextAlign {
      SCROLLER_ALIGN_LEFT
      SCROLLER_ALIGN_CENTER
      SCROLLER_ALIGN_RIGHT
    }
```

Sources: [src/object/textscroller.cpp:1-221](), [src/object/textscroller.hpp (implied)]

---

## 7. Integration with Editor Object Menus and Settings

The menu framework integrates deeply with the editor via classes `ObjectSettings`, `BaseObjectOption`, and `ObjectMenu`. This allows game objects to expose customizable properties via menus dynamically generated from object metadata.

### 7.1 ObjectSettings and ObjectOption

`ObjectSettings` aggregates a list of `BaseObjectOption` instances representing configurable properties such as booleans, integers, colors, scripts, and more.

These options can:

- Parse and serialize their data.
- Present themselves as menu items in an `ObjectMenu`.
- Create associated UI controls.

### 7.2 ObjectMenu

The `ObjectMenu` class inherits from `Menu` to present property lists of an object, using its `ObjectSettings` options.

Features:

- Dynamically generates menu items from object options.
- Supports special entries such as patch notes, update, and remove.
- Handles action events to update or remove objects.
- Integrates tightly with editor lifecycle.

```mermaid
classDiagram
    class ObjectSettings {
      - std::vector<std::unique_ptr<BaseObjectOption>> m_options
      + add_bool(text, bool* ptr, key, default, flags)
      + add_color(text, Color*, key, default, flags)
      + add_script(uid, text, std::string*, key, flags)
      + get_options() : vector<BaseObjectOption*>
    }

    class BaseObjectOption {
      <<abstract>>
      + parse(ReaderMapping&)
      + save(Writer&)
      + to_string() : string
      + add_to_menu(Menu&)
      + create_interface_control()
    }

    class ObjectMenu {
      - ObjectSettings m_object_settings
      + refresh()
      + menu_action(MenuItem&)
      + on_back_action()
    }

    ObjectMenu --> Menu
    ObjectSettings --> BaseObjectOption
    ObjectMenu --> ObjectSettings
    BaseObjectOption "1" <|-- "many" ObjectOption<T>
```

Sources: [src/editor/object_settings.hpp:44-133](), [src/editor/object_option.hpp:58-203](), [src/editor/object_settings.cpp:31-181](), [src/editor/object_menu.cpp:30-155]()

---

## 8. System Overview Diagram: Menu Framework Components and Flow

```mermaid
graph TD
    Input[Controller/Input Events]
    Input -->|Processed by| MenuManager[MenuManager]
    MenuManager -->|Dispatch input/events| CurrentMenu[Menu]
    CurrentMenu -->|Contains multiple| MenuItem[MenuItem subclasses]
    MenuManager -->|Manages| Dialog[Dialog]
    MenuManager -->|Manages| Notification[Notification]
    MenuManager -->|Controls| Transitions[MenuTransition]
    MenuManager -->|Uses| MenuStorage[MenuStorage]
    ObjectMenu -->|Subclass of| Menu
    ObjectMenu -->|Uses| ObjectSettings
    ObjectSettings -->|Has| ObjectOption[BaseObjectOption and subclasses]
    TextScroller[TextScroller] -.->|Special Screen Object| MenuManager
```

This diagram shows the runtime flow of user input routed through `MenuManager` to the active `Menu`, which consists of multiple `MenuItem`s. Additional UI layers like `Dialog` and `Notification` overlay the menu stack under management by `MenuManager`. The editor integration uses `ObjectMenu` and `ObjectSettings` to create object property menus dynamically.

Sources: Comprehensive coverage from previous sections.

---

## 9. Example Data Flow: User Selecting a Toggle Menu Item

```mermaid
sequenceDiagram
    autonumber
    participant User
    participant MenuManager
    participant Menu
    participant MenuItemToggle as MenuToggle

    User->>MenuManager: Press DOWN, then HIT (select)
    MenuManager->>Menu: process_action(DOWN)
    Menu->>Menu: next_item()
    MenuManager->>Menu: process_action(HIT)
    Menu->>MenuItemToggle: activate()
    MenuItemToggle->>boolPointer: toggle value
    MenuItemToggle-->>Menu: notify state change
```

When the user presses navigation keys, `MenuManager` routes `MenuAction`s into the currently active `Menu`. The menu updates the active item and, upon selection (`HIT`), invokes the active item to perform its function. For a toggle item, this changes its bound boolean state pointer.

Sources: [src/gui/menu.cpp:65-125](), [src/gui/menu_manager.cpp:60-113]()

---

## 10. Summary

The SuperTux menu framework is an extensible, object-oriented UI system featuring:

- **Menus:** Collections of versatile menu items with navigation, input handling, and drawing.
- **MenuItems:** Abstract base with many derived selectable or interactive widgets.
- **MenuManager:** Central singleton managing active menus, dialogs, notifications, input processing, and transitions.
- **Dialogs:** Modal popups supporting buttons and input primitive overlays.
- **TextScrollers:** Specialized scrolling text screens supporting complex layout and input.
- **Editor Integration:** Dynamic menu generation for editing game object properties via object options and property menus.

This framework forms a flexible foundation for nearly all UI elements in the SuperTux game.

---

# Appendix: Key Menu Classes Summary Table

| Class        | Role                                         | Key Methods/Attributes                              |
|--------------|----------------------------------------------|----------------------------------------------------|
| `Menu`       | Base class for menu screens, holds items    | `add_item()`, `process_action()`, `draw()`, `m_items`|
| `MenuItem`   | Abstract base for all menu entries           | `activate()`, `draw()`, `skippable()`, `get_height()`|
| `MenuManager`| Singleton managing menu stack and input     | `set_menu()`, `push_menu()`, `pop_menu()`, `process_input()`|
| `Dialog`     | Modal popup with buttons                      | `add_button()`, `process_input()`, `draw()`          |
| `TextScroller`| LayerObject scrolling long texts            | `parse_file()`, `update()`, `draw()`, scroll logic  |
| `ObjectSettings`| Aggregate object options for edit menus   | `add_bool()`, `add_color()`, `get_options()`         |
| `ObjectMenu` | Menu displaying game object properties       | `refresh()`, `menu_action()`, inherits `Menu`       |

---

# References

- `Menu` implementation: src/gui/menu.cpp:1-235, src/gui/menu.hpp:55-167  
- `MenuManager`: src/gui/menu_manager.cpp:1-235, src/gui/menu_manager.hpp:36-127  
- `Dialog`: src/gui/dialog.cpp:1-209  
- `TextScroller`: src/object/textscroller.cpp:1-221  
- Editor object menu and options: src/editor/object_menu.cpp:30-156, src/editor/object_option.cpp:1-258, src/editor/object_option.hpp:58-203, src/editor/object_settings.cpp:31-181, src/editor/object_settings.hpp:44-133  

This completes section 6.1 on the SuperTux Menu Framework wiki.

---

# Page: Input & Controls

# Input & Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/control/controller.cpp
- src/control/controller.hpp
- src/control/game_controller_manager.cpp
- src/control/game_controller_manager.hpp
- src/control/input_manager.cpp
- src/control/input_manager.hpp
- src/control/joystick_config.cpp
- src/control/joystick_config.hpp
- src/control/joystick_manager.cpp
- src/control/joystick_manager.hpp
- src/control/keyboard_config.cpp
- src/control/keyboard_config.hpp
- src/control/keyboard_manager.cpp
- src/control/keyboard_manager.hpp
- src/control/mobile_controller.cpp
- src/control/mobile_controller.hpp
- src/supertux/menu/joystick_menu.cpp
- src/supertux/menu/joystick_menu.hpp
- src/supertux/menu/keyboard_menu.cpp
- src/supertux/menu/keyboard_menu.hpp
- src/supertux/menu/language_menu.hpp
- src/supertux/menu/multiplayer_menu.cpp
- src/video/null/null_video_system.cpp
- src/video/null/null_video_system.hpp
- src/video/sdlbase_video_system.cpp
- src/video/sdlbase_video_system.hpp

</details>



This section details the implementation of SuperTux's input and control subsystem. It covers the management of input devices including keyboard, joysticks/gamepads, and mobile (touch) controllers. It also explains the handling of key binding menus used for configuring controls. The central coordinator of input processing is the `InputManager`, which delegates to specialized managers for different input hardware types. The page provides a comprehensive view of key classes, functions, data flow and code structure involved in the system.

---

## 1. Overview and Purpose

SuperTux supports multiple input modalities, allowing players to use keyboards, joysticks/gamepads, and mobile touch controls interchangeably. The design abstracts physical device events into game controls (e.g., jump, move left, pause), which are then consumed by gameplay logic. This abstraction enables flexible re-binding of keys/buttons and supports multiplayer input.

The core input processing occurs in the `InputManager` which:

- Maintains `Controller` objects representing the input state per player.
- Coordinates input devices through device-specific managers (`KeyboardManager`, `JoystickManager`, `GameControllerManager`).
- Receives SDL events and routes them appropriately.
- Supports adding/removing players based on input devices.
- Offers configuration and rebinding of control mappings via menus.

---

## 2. Key Classes and Their Roles

### 2.1 Controller

- **Defined in:** `src/control/controller.hpp` and implemented in `controller.cpp`
- Represents the input state for a single player.
- Maintains current and previous frame states of all game controls (e.g., UP, JUMP).
- Provides methods to update, reset, set individual controls, and query pressed/held/released status.
- Supports special handling such as combining UP key as a jump trigger (`set_jump_key_with_up()`).
- Tracks if input is from touchscreen (mobile).
- Controls enumerated by enum `Control` (e.g., LEFT, JUMP, START, CONSOLE).

---

### 2.2 InputManager

- **Defined in:** `src/control/input_manager.hpp` and implemented in `input_manager.cpp`
- Centralized interface coordinating all input devices and delivering control states.
- Manages vector of `Controller` objects, typically one per player.
- Delegates event processing to appropriate device managers based on configuration (keyboard, joystick or game controller).
- Supports adding/removing users dynamically.
- Exposes APIs to query and control players and input devices.
- Responsible for resetting and updating controllers states during game loop.
- Owns instances of `KeyboardManager`, `JoystickManager`, `GameControllerManager`.

---

### 2.3 KeyboardManager

- **Defined in:** `src/control/keyboard_manager.hpp` and implemented in `keyboard_manager.cpp`
- Handles all keyboard specific processing.
- Maps SDL keyboard scancodes to game `Control` enums via `KeyboardConfig`.
- Handles processing of key events, text input events (for console), and menu navigation keys.
- Supports special console key toggle and text input locking for console input.
- Supports rebinding keys during menu interaction by waiting for next key press.
- Supports multi-user keyboard bindings differentiated by player id.
- Ensures proper routing of keys when console or menus are active.

---

### 2.4 JoystickManager

- **Defined in:** `src/control/joystick_manager.hpp` and implemented in `joystick_manager.cpp`
- Manages legacy joystick devices and maps joystick axes, buttons, hats to game controls.
- Supports dynamic addition/removal of joysticks.
- Works with `JoystickConfig` specifying button/axis/hat bindings and deadzones.
- Supports rebinding joystick controls interactively in menus.
- Has special handling for multiplayer auto management of joystick users.
- Converts joystick events into `Controller` states similar to keyboard.

---

### 2.5 GameControllerManager

- **Defined in:** `src/control/game_controller_manager.hpp` and implemented in `game_controller_manager.cpp`
- Handles SDL GameController API devices (modern gamepads).
- Manages opening/closing of controllers, processes button and axis events.
- Uses internal deadzone thresholds before converting analog axes to digital controls.
- Supports automatic player assignment and multiplayer.
- Rebinds controllers as necessary based on configuration.
- Has a similar event-to-control update logic as joystick but via SDL GameController API.

---

### 2.6 MobileController (Mobile Touch Controls)

- **Defined in and implemented in:** `src/control/mobile_controller.cpp`
- Implements touchscreen control input for mobile platforms.
- Defines UI areas for directional pad, jump, action and other buttons.
- Handles rendering of on-screen controls and touch events.
- Maintains current touch input states and converts them to corresponding game controls.
- Supports haptic feedback (currently stub due to SDL3 migration).
- Scales positional UI elements dynamically based on screen resolution.

---

### 2.7 Control Binding Config Classes

- **KeyboardConfig:** (`keyboard_config.cpp`/`.hpp`) holds keyboard-to-control mappings per player, supports saving/loading and rebinding.
- **JoystickConfig:** (`joystick_config.cpp`/`.hpp`) holds joystick button/axis/hat mappings, supports rebinding and configuration options (dead zone, jump with up).
- Both provide reverse-lookup for displaying current bindings in menus.

---

## 3. Data Flow and Event Processing

1. **SDL Event Reception:**  
   SDL events representing keyboard, joystick, and game controller inputs arrive in the main event loop.

2. **InputManager Event Dispatch:**  
   The `InputManager::process_event()` method switches on event type and forwards events to either `KeyboardManager`, `JoystickManager`, or `GameControllerManager` depending on internal flags and configuration for device usage.

3. **Device-specific Processing:**  
   - KeyboardManager translates SDL keyboard scancodes to `Control` enums via `KeyboardConfig`. If console or menu is active, keys are routed there. Otherwise, keys update respective player `Controller` states.
   - JoystickManager processes joystick hats, axis and button events similarly, mapping physical inputs to controls using `JoystickConfig`.
   - GameControllerManager processes gamepad buttons and axis events, applying deadzones and mapping to controls.
   
4. **Controllers Update:**  
   Each player has one `Controller` instance whose controls are set/cleared via these managers. The `Controller` tracks button state changes to support pressed/released queries.

5. **Menus and Control Rebinding:**  
   When in key binding menus (`KeyboardMenu`, `JoystickMenu`), `KeyboardManager` and `JoystickManager` can enter "wait for next key/button" mode where the next input rebinds the selected control. Menus refresh UI accordingly.

6. **Game Logic Consumption:**  
   The rest of the game queries the `Controller` objects via `hold()`, `pressed()`, `released()` functions to drive gameplay.

---

## 4. Control Enumeration and Mappings

The `Control` enum defines game controls:

```
LEFT, RIGHT, UP, DOWN, JUMP, ACTION, ITEM, START, ESCAPE, MENU_SELECT, 
MENU_SELECT_SPACE, MENU_BACK, REMOVE, CHEAT_MENU, DEBUG_MENU, CONSOLE,
PEEK_LEFT, PEEK_RIGHT, PEEK_UP, PEEK_DOWN
```

Mappings from input events to controls are configurable per device type via `KeyboardConfig` and `JoystickConfig`. Defaults are provided and loaded from configuration files.

---

## 5. Interaction with Menus for Key Binding

SuperTux provides menus for users to configure input bindings per player.

- **KeyboardMenu**: Allows rebinding keyboard keys to individual `Control` values for a selected player. It displays current bindings using readable SDL key names and supports jump-with-up toggle. When rebinding, it shows "Press Key" and waits for next key input.

- **JoystickMenu**: Allows rebinding joystick/gamepad buttons, axes, and hats to controls. Supports switching between manual joystick configuration and SDL3 automatic game controller support. Displays joystick button/axis/hat names for current bindings. Supports jump-with-up toggle and scanning for new devices.

These menus interact with the input managers by setting a wait flag (`m_wait_for_key` or `wait_for_joystick`) in the managers, causing the next input event to perform the binding instead of normal control updates. After binding, the menus refresh to reflect new bindings.

---

## 6. Class and Module Relationships

```mermaid
flowchart TB
  subgraph InputManagerModule
    A[InputManager] -- owns --> B[KeyboardManager]
    A -- owns --> C[JoystickManager]
    A -- owns --> D[GameControllerManager]
    A -- owns --> E[Controllers (per player)]
  end

  B -- uses --> F[KeyboardConfig]
  C -- uses --> G[JoystickConfig]
  D -- uses --> G

  B -- processes --> K[SDL_KeyboardEvent]
  C -- processes --> L[SDL_JoystickEvent]
  D -- processes --> M[SDL_GamepadEvent]

  subgraph Menu
    N[KeyboardMenu] -- binds keys through --> B
    O[JoystickMenu] -- binds controls through --> C
  end

  A -- receives SDL_Event --> S[SDL Event Loop]
```

---

## 7. Detailed Walkthrough of Key Functions

### InputManager::process_event

- Routes incoming SDL events to appropriate manager:
  - Keyboard events to `KeyboardManager`
  - Joystick events to `JoystickManager` (only if game controller mode disabled)
  - Gamepad events to `GameControllerManager` (only if game controller mode enabled)
- Handles joystick/controller add/remove events for dynamic device handling

[See src/control/input_manager.cpp:93-155]()

---

### KeyboardManager::process_key_event

- Finds mapped control for the pressed key via `KeyboardConfig`.
- If the console key is pressed, toggles console visibility and routes keys to console.
- If menu is active, routes key to the menu.
- In "wait for key" mode (rebinding), binds the next key to the waiting control.
- Otherwise, updates the corresponding `Controller` state for the player/control.

[See src/control/keyboard_manager.cpp:34-73, 167-235]()

---

### JoystickManager::process_axis_event / process_hat_event / process_button_event

- Translates joystick input events into game controls based on mappings in `JoystickConfig`.
- Supports axis deadzones.
- Has a rebinding mode (`wait_for_joystick`) to assign controls in configuration menus.
- Processes dynamic connection and disconnection of joystick devices.

[See src/control/joystick_manager.cpp:142-210]()

---

### GameControllerManager::process_button_event and process_axis_event

- Similar to JoystickManager but uses SDL GameController API.
- Maps gamepad buttons and analog sticks to controls with special handling for deadzones.
- Supports adding/removing controllers and auto-assigning to player input.

[See src/control/game_controller_manager.cpp:46-203]()

---

### KeyboardMenu and JoystickMenu

- Create menu items for each control bindable to keys/buttons.
- Provide UI feedback for current bindings with proper human-readable names (e.g., "Up cursor", "Button 5").
- Handle user interaction to start rebinding of controls.
- Invoke input managers to change configuration upon new binding input.
- Refresh the menu display to show updated bindings.

[See src/supertux/menu/keyboard_menu.cpp](), [src/supertux/menu/joystick_menu.cpp]().

---

## 8. Mobile Controller Implementation (Touch Controls)

- Defines fixed screen regions for directions, jump, action, and system buttons.
- Uses custom textures for UI buttons and highlights current presses.
- Converts finger touches to control presses.
- Supports device resolution scaling dynamically.
- Planned haptic feedback (currently stubbed).

[See src/control/mobile_controller.cpp:35-167]()

---

## 9. Summary Diagram: From Natural Language to Code Entities for Input Management

```mermaid
graph LR
  "Player Presses Key/Button/Touches" --> "SDL Event (keyboard/joystick/gamepad/touch)"

  "SDL Event" --> InputManager["InputManager::process_event()"]

  InputManager --> KeyboardMgr["KeyboardManager"]
  InputManager --> JoystickMgr["JoystickManager"]
  InputManager --> GameControllerMgr["GameControllerManager"]

  KeyboardMgr --> KeyboardConfig["KeyboardConfig Mapping"]
  JoystickMgr --> JoystickConfig["JoystickConfig Mapping"]
  GameControllerMgr --> JoystickConfig

  KeyboardMgr --> Controller["Controller State (per player)"]
  JoystickMgr --> Controller
  GameControllerMgr --> Controller

  Controller --> GameLogic["Game Logic Reads Controller"]
```

---

## 10. Summary Diagram: Input Binding Menu Flow

```mermaid
graph TD
  MenuUser["User Navigates to Input Binding Menu"] --> KeyboardMenu["KeyboardMenu"]
  MenuUser --> JoystickMenu["JoystickMenu"]

  KeyboardMenu --> CallKeyboardMgr["KeyboardManager::bind_next_event_to(player, Control)"]
  JoystickMenu --> CallJoystickMgr["JoystickManager::bind_next_event_to(Control)"]

  subgraph BindingMode
    CallKeyboardMgr -- waits for --> "Next Key Press" --> KeyboardMgr["KeyboardManager::process_key_event()"]
    CallJoystickMgr -- waits for --> "Next Joystick Input" --> JoystickMgr["JoystickManager::process_*_event()"]
  end

  KeyboardMgr --> UpdateConfig["Update KeyboardConfig Mapping"]
  JoystickMgr --> UpdateConfig["Update JoystickConfig Mapping"]

  UpdateConfig --> MenuRefresh["Input Menu Items Reflect Current Bindings"]
```

---

## 11. Further Details

- Key input mappings are stored and persisted in configuration files via `KeyboardConfig::write/read` and `JoystickConfig::write/read`.
- Menus allow multiple players' keyboard bindings to be configured separately.
- Jump-with-up option is supported for keyboard and joystick, where pressing the UP key also triggers JUMP.
- Console key toggling and input lock help to avoid typing conflicts when console is open.
- Joystick and game controller support coexists but only one mode is active at a time.
- Multiplayer support with up to 4 players by default.
- Keyboard and joystick event processing honors menu and console states to route input correctly.

---

## Sources

- `src/control/input_manager.cpp:30-175`  
- `src/control/keyboard_manager.cpp:25-235`  
- `src/control/joystick_manager.cpp:31-210`  
- `src/control/game_controller_manager.cpp:17-240`  
- `src/control/controller.hpp:23-113`  
- `src/control/controller.cpp:17-134`  
- `src/control/keyboard_config.cpp:29-182`  
- `src/control/joystick_config.cpp:26-239`  
- `src/supertux/menu/keyboard_menu.cpp:18-156`  
- `src/supertux/menu/joystick_menu.cpp:18-233`  
- `src/control/mobile_controller.cpp:17-167`

---

# Page: Game Menus & Cheats

# Game Menus & Cheats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/editor/tilebox.cpp
- src/editor/tilebox.hpp
- src/editor/toolbar_widget.cpp
- src/gui/mousecursor.cpp
- src/gui/mousecursor.hpp
- src/supertux/console.cpp
- src/supertux/console.hpp
- src/supertux/debug.cpp
- src/supertux/debug.hpp
- src/supertux/info_box.cpp
- src/supertux/info_box.hpp
- src/supertux/info_box_line.cpp
- src/supertux/info_box_line.hpp
- src/supertux/menu/cheat_apply_menu.cpp
- src/supertux/menu/cheat_apply_menu.hpp
- src/supertux/menu/cheat_menu.cpp
- src/supertux/menu/cheat_menu.hpp
- src/supertux/menu/contrib_menu.hpp
- src/supertux/menu/debug_menu.cpp
- src/supertux/menu/debug_menu.hpp
- src/supertux/menu/game_menu.cpp
- src/supertux/menu/game_menu.hpp
- src/supertux/menu/multiplayer_player_menu.cpp
- src/supertux/menu/multiplayer_players_menu.cpp
- src/supertux/menu/multiplayer_players_menu.hpp
- src/supertux/menu/worldmap_cheat_apply_menu.cpp
- src/supertux/menu/worldmap_cheat_apply_menu.hpp
- src/supertux/menu/worldmap_cheat_menu.cpp
- src/supertux/menu/worldmap_cheat_menu.hpp
- src/supertux/menu/worldmap_menu.cpp
- src/supertux/menu/worldmap_menu.hpp
- src/supertux/resources.cpp
- src/supertux/resources.hpp
- src/supertux/tile_manager.cpp
- src/supertux/tile_manager.hpp
- src/video/font_ptr.hpp
- src/worldmap/level_tile.cpp
- src/worldmap/level_tile.hpp

</details>



This page documents the implementation details of the main interactive menus within SuperTux, including the in-game pause menu, worldmap and multiplayer menus, various cheat/debug menus, and the console UI. It covers their data flow, integration with core subsystems, and the resource management essential for rendering these UI elements. This page is a LEAF page focusing entirely on menu and cheat-related systems.

---

## 6.3.1 Overview of Menu System in SuperTux

SuperTux uses a hierarchical menu system built on `Menu` and `MenuItem` classes managed by `MenuManager`. Each in-game or world UI screen can push or set menus that the player interacts with, featuring entries for actions, toggles, and navigation.

Menus covered here include:

- **Game Menu**: The in-level pause menu.
- **Cheat Menus**: Menus enabling application of cheat effects on players or world state.
- **Worldmap Cheat Menu**: Cheats contextual to the worldmap UI.
- **Multiplayer Player Menu**: Controls related to individual multiplayer players.
- **Debug Menu**: Various toggles and developer options.
- **Console UI**: Interactive command console for scripting and debug output.

Menu classes often inherit from base menu types and register their menu items in their constructors, exposing callbacks or actions tied to game state or player actions.

Menus are rendered using GUI widgets and resources such as fonts and images loaded centrally by the `Resources` subsystem.

---

## 6.3.2 Resource Management for Menus & UI

The `Resources` class within `src/supertux/resources.cpp` and `.hpp` provides static handles for fonts, images, and the mouse cursor used across menus and UI screens.

### Key Features of `Resources`:

- Loads a variety of fonts for different UI elements and locales, including default, console, fixed, normal, small, big, and control fonts.
- Manages graphical resources like checkboxes, back arrows, and no-tile images that are used by menus.
- Reloads all resources on demand, e.g., in debug menus (`Resources::reload_all()`).
- Supports switching fonts according to language for locale-specific glyph support.

This singleton-style design centralizes UI rendering assets for consistent look and easy reloading.

### Sample of Static Resources:

| Resource Name      | Purpose                  |
|--------------------|--------------------------|
| `default_font`     | For English glyph display |
| `console_font`     | Used in the interactive console UI |
| `fixed_font`       | For numeric HUD elements with fixed-width glyphs |
| `checkbox`         | Checkbox surface for toggle menu items |
| `arrow_left/right` | Arrows for navigation in menus |
| `mouse_cursor`     | Custom mouse cursor rendering |

---

## 6.3.3 Game Menu (`GameMenu`)

The `GameMenu` class (`src/supertux/menu/game_menu.cpp`) represents the pause menu shown during gameplay (in-level). Key features include:

- Displays the current level name at the top.
- Menu entries for Continue, Restart level, Restart from Checkpoint (if applicable), Options submenu, and Abort Level.
- Developer options to Edit the level choice appear if developer mode and worldmap are available.
- Each menu entry is linked to an action such as toggling pause, resetting the level or checkpoint, aborting the level, or launching the editor.
- Uses confirmation dialogs for potentially destructive actions if enabled in configuration.

### Actions & Flow:

- `Continue` clears the menu stack and resumes the game.
- `Restart Level` triggers a reset callback after optional confirmation.
- `Restart Checkpoint` similarly triggers checkpoint reset.
- `Abort Level` aborts and returns to previous menu/screen.
- `Edit Level` launches the level editor and manages screen push/pop for editor entry and exit.
  
```mermaid
flowchart TD
  A[GameMenu Instance] --> B[Add Level Name Label]
  A --> C[Add Menu Entries: Continue, Restart, Checkpoint, Edit, Options, Abort]
  C -->|Menu Selection| D{Menu Action}
  D -->|Continue| E[Clear Stack, Toggle Pause (Resume)]
  D -->|Restart Level| F[Show Confirmation?]
  F -->|Yes| G[Show Confirmation Dialog]
  F -->|No| H[Reset Level Callback]
  D -->|Restart Checkpoint| I[Similar Confirmation Flow]
  D -->|Abort| J[Abort Level Callback]
  D -->|Edit Level| K[Pop GameMenu and Worldmap Screens]
  K --> L[Push Editor Screen]
```

---

## 6.3.4 Cheat Menus

SuperTux provides cheat menus to enable power-ups or toggle special player states during gameplay and on the worldmap.

### 6.3.4.1 In-Game Cheat Menu (`CheatMenu`)

Located in `src/supertux/menu/cheat_menu.cpp`, this menu presents cheat options to the player during levels:

- Cheat bonuses: Grow, Fire, Ice, Air, Earth, Star.
- Shrink or kill Tux.
- Finish level immediately.
- Toggle ghost mode per player.
- Toggle 'Prevent Death' mode via a game session boolean flag.
- Supports multiplayer by offering per-player cheat application or bulk cheats via a sub-menu (`CheatApplyMenu`).

#### Operation Details

- Uses a helper `apply_callback` that determines if a single player is active or multiple, and applies actions accordingly.
- Menu actions call `Player::set_bonus()` or other player state methods.
- Finishing the level calls `GameSession::finish(true)` and closes the menu.

---

### 6.3.4.2 Worldmap Cheat Menu (`WorldmapCheatMenu`)

Implemented in `src/supertux/menu/worldmap_cheat_menu.cpp`, this menu extends cheats to the worldmap context:

- Offers power-up cheats as in-game menu but applies to player status in the savegame.
- Toggles ghost mode for the world's Tux singleton.
- Provides commands to finish or reset the current level or entire worldmap.
- Navigation commands to move the player avatar to specific levels or the worldmap spawnpoint.
- For multiple players, pushing a per-player apply menu (`WorldmapCheatApplyMenu`) allows selecting the target.

#### Data Flow for Cheats

- Modifies `PlayerStatus` in the worldmap savegame directly.
- Calls to methods like `set_solved()` on `LevelTile` affect level completion state.
- All operations clear the menu stack after execution.

---

### Cheat Menu Data Flow Mermaid Diagram

```mermaid
classDiagram
  GameMenu <|-- CheatMenu
  CheatMenu "uses" --* Player : player actions
  WorldmapCheatMenu "uses" --* PlayerStatus : modifies status
  WorldmapCheatMenu "uses" --* LevelTile : set level solved/reset

  class Player {
    +set_bonus(BonusType)
    +set_ghost_mode(bool)
    +kill(bool)
    +make_invincible()
  }
  class PlayerStatus {
    +bonus[player]
  }
  class LevelTile {
    +set_solved(bool)
    +set_perfect(bool)
  }
  class CheatMenu {
    +menu_action(MenuItem)
  }
  class WorldmapCheatMenu {
    +menu_action(MenuItem)
    +do_cheat(PlayerStatus, function<void(int)>)
  }
```

---

## 6.3.5 Multiplayer Player Menu (`MultiplayerPlayerMenu`)

In `src/supertux/menu/multiplayer_player_menu.cpp`, this menu manages per-player multiplayer controls:

- Toggle keyboard control usage per player.
- For players in the current sector, offers Remove Player and Respawn Player options.
- If player is not present, allows spawning that player.
- Shows controller selection for binding controllers or joysticks to the player.
- Handles feedback with controller rumble and warning messages.

The menu dynamically enumerates controllers and joysticks via `InputManager` and its sub-managers.

---

## 6.3.6 Debug Menu (`DebugMenu`)

Located in `src/supertux/menu/debug_menu.cpp`:

- Provides toggles for debug visuals: collision rects, worldmap path, controller visuals, framerate, and HUD visibility.
- Allows adjusting game speed multiplier through a selectable list of percentages.
- Toggles bitmap font usage.
- Has options to reload all resources or dump texture cache information for debugging rendering performance.
- Saves config on menu action to persist changes.

---

## 6.3.7 Console UI (`Console` & `ConsoleBuffer`)

The console is a command interface wrapped in `Console` and `ConsoleBuffer` located in `src/supertux/console.cpp` and `console.hpp`:

- `ConsoleBuffer` stores a scrollback buffer of console output lines with a maximum size of 1000 lines.
- `Console` handles input buffers, command history, virtual machine interaction, and rendering.
- Console commands are compiled and run using the embedded Squirrel scripting language VM (`SquirrelVirtualMachine`).
- Visual rendering uses fonts from `Resources` and scrolling background images for console aesthetic.
- Supports input editing (cursor movement, backspace, erase).
- A virtual machine thread executes commands, loading scripts like `scripts/console.nut`.
- Output from the console is logged and pushed into the GUI buffer for display.
- The console fades out after inactivity with adjustable opacity effects.

### Console Data Flow Mermaid Diagram

```mermaid
flowchart TD
  UserInput --> Console.input
  Console.input --> InputBuffer[Input Buffer]
  Console.enter --> ScriptCompileRun
  ScriptCompileRun["Squirrel VM: compile and run script"]
  ScriptCompileRun --> ConsoleBuffer.addLines
  ConsoleBuffer --> Console.draw
  Console.draw --> Renderer
  Renderer --> Screen
```

---

## 6.3.8 Mouse Cursor (`MouseCursor`)

The mouse cursor UI class is crucial for interactive menus and UI feedback, implemented in `gui/mousecursor.cpp` and `.hpp`:

- Supports multiple cursor states: NORMAL, CLICK, LINK, and HIDE.
- Uses either custom sprite-based cursor or system native cursor via SDL.
- Can cache SDL_Cursor objects for different cursor actions for system cursor mode.
- Applies cursor state changes dynamically in response to mouse events.
- Supports visibility toggling independently of the current cursor state.
- Draws the cursor sprite at the appropriate screen coordinates using the UI's drawing context.
- Handles mobile mode to fix cursor position if needed.

---

## Integration Summary Diagram: Menus and Cheats to Core Systems

```mermaid
graph LR
  subgraph Menus
    GM[GameMenu]
    CM[CheatMenu]
    WCM[WorldmapCheatMenu]
    MPM[MultiplayerPlayerMenu]
    DM[DebugMenu]
    CON[Console]
  end

  subgraph CoreSystems
    GS[GameSession]
    P[Player]
    PS[PlayerStatus]
    LM[LevelManager]
    WM[WorldMap]
    VM[SquirrelVirtualMachine]
    RM[Resources]
    MM[MenuManager]
  end

  GM -->|Interacts| GS
  GM -->|Calls| MM
  CM -->|Modifies| P
  CM -->|Uses| MM
  WCM -->|Modifies| PS
  WCM -->|Interacts| WM
  WCM -->|Uses| MM
  MPM -->|Modifies| P
  MPM -->|Uses| MM
  DM -->|Toggles Options| GS
  DM -->|Reloads| RM
  DM -->|Uses| MM
  CON -->|Executes Scripts| VM
  CON -->|Displays| RM
  CON -->|Reads Input & Outputs to| MM
  RM -->|Provides Fonts/Images| Menus & Console
  MM -->|Manages Menu Stack & Dispatches| All Menus
```

---

# Summary

This page has covered the main menus and cheat/debug interfaces of SuperTux, detailing their design, data sources, and execution pathways:

- **Menus** are dynamically constructed with labels, entries, toggles, and submenus.
- **Cheats** modify player states or world progression, applying effects either globally or selectively with submenus.
- **Debug options** allow developers to visualize internal data and control game speed or reload resources.
- **The console** allows command execution and script evaluation backed by Squirrel scripting, serving as a powerful in-game dev/debug tool.
- **Resources** provide the fonts, surfaces, and sprites for interface rendering consistently.
- **MouseCursor** manages cursor state and appearance, integrating with SDL and custom sprite cursors.

This menu and cheat subsystem tightly integrates with core game state objects like `GameSession`, `Player`, `WorldMap`, and scripting environment, coordinated through the centralized `MenuManager` and leveraging shared resources for UI rendering.

---

## Sources

- `src/supertux/menu/game_menu.cpp:17-181`
- `src/supertux/menu/cheat_menu.cpp:17-149`
- `src/supertux/menu/worldmap_cheat_menu.cpp:17-204`
- `src/supertux/menu/multiplayer_player_menu.cpp:17-185`
- `src/supertux/menu/debug_menu.cpp:17-97`
- `src/supertux/console.cpp:1-266` (partial, Console core methods)
- `src/supertux/console.hpp:1-144`
- `src/supertux/resources.cpp:10-176`
- `src/supertux/resources.hpp:18-80`
- `src/gui/mousecursor.cpp:1-202`
- `src/gui/mousecursor.hpp:17-87`

---

# Page: Audio System

# 7 Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/sound.png
- src/audio/dummy_sound_source.cpp
- src/audio/dummy_sound_source.hpp
- src/audio/openal_sound_source.cpp
- src/audio/openal_sound_source.hpp
- src/audio/sound_manager.cpp
- src/audio/sound_manager.hpp
- src/audio/sound_source.hpp
- src/audio/stream_sound_source.cpp
- src/audio/stream_sound_source.hpp
- src/object/sound_object.cpp
- src/object/sound_object.hpp

</details>



The **Audio System** in SuperTux provides the foundational framework for playing both sound effects and music during gameplay. It integrates closely with OpenAL to handle audio device management, sound buffering, streaming, and playback with spatial positioning and volume control. 

This page offers a high-level overview of the audio system’s structure, responsibilities, and how it ties into the rest of the game engine. For in-depth implementation and specific details, refer to the associated child pages:

- **7.1 SoundManager & Sources** — Covers OpenAL integration, sound source objects, streaming audio, music objects, and ambient sounds.
- **7.2 Audio Assets & File Formats** — Describes WAV and OGG loading, the `.music` metadata files, and the organization of audio assets in `data/sounds` and `data/music`.

---

## 7.1 Overview of Audio System Components

The audio system primarily revolves around the `SoundManager` singleton class, which manages the audio device, context, sound buffers, audio sources, and music playback. It abstracts interaction with OpenAL to support easy creation, playback, and management of sounds in the game world.

### SoundManager

- Initializes the OpenAL device and context during construction, enabling sound and music playback if successful.
- Maintains a pool of **audio buffers** identified by filename, caching smaller sounds fully in OpenAL buffers.
- Creates and manages **sound source** objects, which represent individual instances of playing sounds.
- Distinguishes between small sounds (fully buffered) and large sounds (streamed to avoid large memory usage).
- Handles listener parameters like position, velocity, and orientation for 3D spatial audio effects.
- Supports enabling/disabling sound and music, adjusting global volumes, and playing music with fade transitions.
- Updates streaming sounds regularly to maintain continuous playback.

### Sound Sources

Instances of sound playback are represented by subclasses of the abstract `SoundSource` interface:

- **OpenALSoundSource**: Represents a basic OpenAL source playing static sounds buffered into memory.
- **StreamSoundSource**: Extends `OpenALSoundSource` to support streaming large sound files in chunks to OpenAL buffers, enabling efficient playback of music and large audio files.
- **DummySoundSource**: A no-operation implementation used when audio is disabled or sound creation fails, preventing crashes and simplifying error handling.

### Music Playback

Music is treated as a special streaming source managed within `SoundManager` via a dedicated `m_music_source`. The system offers methods to play, pause, resume, stop, and fade music smoothly.

### Integration Highlights

- Sounds can be played at specific 2D positions for spatialization or set as relative to the listener for UI or global sounds.
- Volume and gain settings are managed both globally by `SoundManager` and locally per sound source.
- Sound assets are loaded on demand; small files are preloaded into buffers for performance, while large files use streaming streams.
- The system ensures safe cleanup of OpenAL resources on shutdown.

---

## 7.2 Audio System Architecture Diagram

```mermaid
classDiagram
    direction LR

    class SoundManager {
      +ALCdevice* m_device
      +ALCcontext* m_context
      +map~string, ALuint~ m_buffers
      +vector~unique_ptr~OpenALSoundSource~~ m_sources
      +unique_ptr~StreamSoundSource~ m_music_source
      +bool m_sound_enabled
      +bool m_music_enabled
      +int m_sound_volume
      +int m_music_volume
      +create_sound_source(filename: string) unique_ptr~SoundSource~
      +play(filename: string, pos: Vector, gain: float)
      +update()
      +set_listener_position(pos: Vector)
      +set_listener_orientation(at: Vector, up: Vector)
      +enable_sound(bool)
      +enable_music(bool)
      +play_music(filename: string, fade: bool)
      +pause_music(fadetime: float)
      +stop_music(fadetime: float)
    }

    class SoundSource {
      <<interface>>
      +play()
      +stop(unload_buffer: bool)
      +pause()
      +resume()
      +playing() bool
      +set_gain(gain: float)
      +set_looping(looping: bool)
      +set_position(pos: Vector)
      +set_relative(relative: bool)
      +update()
    }

    class OpenALSoundSource {
      -ALuint m_source
      -float m_gain
      -float m_volume
      +play()
      +stop()
      +pause()
      +resume()
      +playing() bool
      +set_gain(float)
      +set_looping(bool)
      +set_position(Vector)
      +set_relative(bool)
      +update()
    }

    class StreamSoundSource {
      -unique_ptr~SoundFile~ m_file
      -ALuint m_buffers[5]
      -FadeState m_fade_state
      -float m_fade_time
      -bool m_looping
      +set_sound_file(unique_ptr~SoundFile~)
      +update()
      +set_looping(bool)
      +set_fading(FadeState, float)
    }

    class DummySoundSource {
      +play()
      +stop()
      +pause()
      +playing() bool
      +set_gain(float)
      +set_looping(bool)
      +set_position(Vector)
      +set_relative(bool)
    }

    SoundManager "1" --> "many" SoundSource : manages >
    SoundSource <|-- OpenALSoundSource : implements
    OpenALSoundSource <|-- StreamSoundSource : extends (streaming)
    SoundSource <|-- DummySoundSource : fallback implementation
```

This diagram shows the core audio system classes and their relationships, emphasizing that `SoundManager` centrally manages `SoundSource` instances of different concrete types for static and streaming audio playback.

Sources: `src/audio/sound_manager.hpp [35-131]`, `src/audio/sound_manager.cpp [1-220]`,  
`src/audio/openal_sound_source.hpp [23-58]`, `src/audio/openal_sound_source.cpp [17-175]`,  
`src/audio/stream_sound_source.hpp [23-62]`, `src/audio/stream_sound_source.cpp [23-179]`,  
`src/audio/dummy_sound_source.cpp [23-91]`  

---

## 7.3 Audio in Game Objects

Some in-game objects utilize the audio system for ambient or positional sound effects. As an example, `SoundObject` represents a playable sound tied to a sector or area in the game. It uses a managed `SoundSource` internally and exposes volume and playback controls, including start/stop scripting interfaces.

```mermaid
classDiagram
    SoundObject --|> LayerObject : inherits
    SoundObject o-- SoundSource : owns (unique_ptr)
    SoundObject : string m_sample
    SoundObject : float m_volume
    SoundObject : play_looping_sounds()
    SoundObject : stop_looping_sounds()
    SoundObject : set_volume(float)
```

The `SoundObject` loads a sound source during initialization via the `SoundManager` and manages playback lifecycle alongside game-specific logic such as editor integration and scripting access.

Sources: `src/object/sound_object.hpp [24-96]`, `src/object/sound_object.cpp [17-145]`,  
`src/audio/sound_manager.hpp [35-131]`

---

## 7.4 Summary of Audio System Functionality

| Aspect                 | Description                                                                                                   | Code Reference                          |
|------------------------|---------------------------------------------------------------------------------------------------------------|---------------------------------------|
| Audio Device Setup     | Initializes OpenAL audio device and context for playback                                                      | `SoundManager::SoundManager()` [`src/audio/sound_manager.cpp:31-69`]              |
| Sound Sources          | Abstract base `SoundSource` with derived `OpenALSoundSource`, `StreamSoundSource`, and `DummySoundSource`      | Various header and source files       |
| Playback Control       | APIs for playing sounds at positions or relative, volume control, looping and spatial properties              | `SoundManager::play`, `SoundSource` classes |
| Buffering vs Streaming | Small audio files loaded fully into buffers, large ones streamed in pieces for memory efficiency               | `SoundManager::intern_create_sound_source()` [`src/audio/sound_manager.cpp:114-149`] |
| Music Playback         | Managed streaming music source with play/pause/stop/fade controls                                             | `SoundManager::play_music()`, `pause_music()`, etc. |
| Sound Management       | Managed lifetime of sources, preloading buffers, update calls for streaming                                    | `SoundManager::update()`, `manage_source()`|
| Integration with Game  | `SoundObject` uses sound system to represent ambient/sector sounds with scripting and editor support           | `SoundObject` class [`src/object/sound_object.hpp`] and usage [`src/object/sound_object.cpp`] |

---

## 7.5 Recommended Child Pages

For those who want to dig deeper into the internals of the audio system and asset handling, please refer to:

- [SoundManager & Sources](#7.1)  
  Explores the OpenAL integration, the design and implementation of sound sources, streaming mechanisms, and how music and ambient sounds are managed by the `SoundManager`.

- [Audio Assets & File Formats](#7.2)  
  Details the sound asset formats supported (WAV, OGG), the loading process for sound files, handling of `.music` files and the organization of audio assets within the game’s data directories.

---

With this overview, you should have a clear understanding of how the audio system fits into SuperTux’s architecture and where to look for more detailed technical information.

---

# End of Audio System (Section 7)

Sources:

- `src/audio/sound_manager.cpp [1-220]`
- `src/audio/sound_manager.hpp [35-131]`
- `src/audio/openal_sound_source.hpp [23-58]`
- `src/audio/openal_sound_source.cpp [17-175]`
- `src/audio/stream_sound_source.hpp [23-62]`
- `src/audio/stream_sound_source.cpp [23-179]`
- `src/audio/dummy_sound_source.cpp [23-91]`
- `src/object/sound_object.hpp [24-96]`
- `src/object/sound_object.cpp [17-145]`

---

# Page: SoundManager & Sources

# SoundManager & Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/background.png
- data/images/engine/editor/clouds.png
- data/images/engine/editor/ghostparticles.png
- data/images/engine/editor/music.png
- data/images/engine/editor/powerup.png
- data/images/engine/editor/rain.png
- data/images/engine/editor/redo.png
- data/images/engine/editor/snow.png
- data/images/engine/editor/sound.png
- data/images/engine/editor/thunderstorm.png
- data/images/engine/editor/tilemap.png
- data/images/engine/editor/undo.png
- data/music/misc/invincible.music
- src/audio/dummy_sound_source.cpp
- src/audio/dummy_sound_source.hpp
- src/audio/openal_sound_source.cpp
- src/audio/openal_sound_source.hpp
- src/audio/sound_manager.cpp
- src/audio/sound_manager.hpp
- src/audio/sound_source.hpp
- src/audio/stream_sound_source.cpp
- src/audio/stream_sound_source.hpp
- src/object/ambient_sound.cpp
- src/object/ambient_sound.hpp
- src/object/background.cpp
- src/object/background.hpp
- src/object/gradient.cpp
- src/object/gradient.hpp
- src/object/invisible_wall.cpp
- src/object/invisible_wall.hpp
- src/object/level_time.cpp
- src/object/level_time.hpp
- src/object/music_object.cpp
- src/object/music_object.hpp
- src/object/sound_object.cpp
- src/object/sound_object.hpp
- src/object/thunderstorm.cpp
- src/object/thunderstorm.hpp
- src/object/wind.cpp
- src/object/wind.hpp

</details>



This page documents the audio subsystem of SuperTux focusing on OpenAL integration via the `SoundManager` class and its related sound source abstractions. It covers the management of sound buffers and sources, streaming of large audio files, music playback, and how ambient sound objects utilize these facilities in the game.

---

## 1. Overview and Purpose

SuperTux uses OpenAL as its audio backend for hardware-accelerated 3D sound playback. The `SoundManager` is the core class responsible for initializing and managing OpenAL devices, contexts, sound buffers, and sources. It handles loading audio data from files, caching small sounds as OpenAL buffers, streaming large sounds in runtime, and tracking currently playing sound sources for automatic cleanup.

Sound sources represent individual sound emitters. There are concrete implementations for:

- **OpenALSoundSource**: Typical short sound effects loaded fully into memory.
- **StreamSoundSource**: For large audio files (music or long effects) streamed during playback.
- **DummySoundSource**: A fallback no-op sound source to handle errors gracefully.

Additionally, the audio system integrates with game objects like `AmbientSound` which loop sounds with spatial influence (radius, volume) and `MusicObject` for background music control.

---

## 2. SoundManager Class

### 2.1. Role and Responsibility

The `SoundManager` class controls the entirety of audio playback in SuperTux. Responsibilities include:

- Opening and configuring OpenAL device and context.
- Loading audio data into OpenAL buffers (for small sounds).
- Creating sound source instances for playback.
- Managing active sound sources and cleaning them up when finished.
- Handling the music stream source separately for background music playback.
- Controlling listener properties (position, velocity, orientation).
- Controlling global volume and enabling/disabling sound and music.

### 2.2. Initialization and Cleanup

On construction, the `SoundManager` opens the default OpenAL device and creates a context which it makes current. If either step fails, it disables audio. On destruction, the context and device are destroyed and all buffers and sources cleared.

```cpp
SoundManager::SoundManager() :
  m_device(alcOpenDevice(nullptr)),
  m_context(alcCreateContext(m_device, nullptr)),
  ...
{
  if (m_device == nullptr)
    throw std::runtime_error("Couldn't open audio device.");
  ...
  alcMakeContextCurrent(m_context);
  m_sound_enabled = true;
  m_music_enabled = true;
  set_listener_orientation(Vector(0.0f, 0.0f), Vector(0.0f, -1.0f));
}
```

Cleanup deletes OpenAL buffers, clears managed sources, destroys context and device.

### 2.3. Buffer Management

Small sound effect files (under 100 KB) are fully loaded into memory and uploaded to OpenAL buffers which are cached in `m_buffers` by filename to avoid duplication. Larger files are played via streaming sources.

The method `load_file_into_buffer(SoundFile& file)`:

- Determines the OpenAL format (mono/stereo, 8/16bit).
- Generates a new OpenAL buffer.
- Copies raw PCM data into the buffer with `alBufferData()`.
- Returns the OpenAL buffer ID.

### 2.4. Creating Sound Sources

The `create_sound_source(const std::string& filename)` method attempts to create a new `OpenALSoundSource` or `StreamSoundSource` for the given audio file.

- It checks if sound is enabled.
- It tries to load the sound file metadata.
- If small enough (< 100 KB), it loads into a static buffer and returns a new `OpenALSoundSource` attached to that buffer.
- If large, it creates a `StreamSoundSource` which streams audio on demand.
- On failure, it returns a dummy sound source.

```cpp
std::unique_ptr<SoundSource>
SoundManager::create_sound_source(const std::string& filename)
{
  if (!m_sound_enabled)
    return create_dummy_sound_source();

  try {
    return intern_create_sound_source(filename);
  } catch(std::exception &e) {
    return create_dummy_sound_source();
  }
}
```

### 2.5. Playing Sounds

Sounds can be played immediately at a given position using `play(const std::string& filename, const Vector& pos, float gain)`:

- The method creates a new sound source for the file.
- Sets gain (volume) and position (or marks it as relative if position < 0).
- Starts playback.
- Adds the source to the list of managed sources for update and cleanup.

### 2.6. Music Playback

Music playback is handled via a dedicated `StreamSoundSource` stored in `m_music_source`. It supports starting, stopping, pausing, and fading music with volume control.

### 2.7. Listener Properties

The listener's position, velocity, and orientation can be set via separate methods controlling OpenAL listener parameters.

### 2.8. Source Updates

Streaming sources require periodic calls to `update()` for buffering more audio data. `SoundManager` maintains `m_update_list` of active streaming sources to call update each frame.

---

## 3. Sound Source Types

### 3.1. OpenALSoundSource

Represents a typical source playing preloaded OpenAL buffers. It wraps an OpenAL source ID and provides control over gain, position, looping, and playback.

### 3.2. StreamSoundSource

Handles streaming large audio files in chunks to OpenAL buffers, ideal for music or extended audio clips.

### 3.3. DummySoundSource

A null implementation used on error or when audio is disabled to prevent crashes.

---

## 4. AmbientSound Game Object

`AmbientSound` is a game object representing looping environmental sounds with spatial context:

- It owns a single `SoundSource`.
- It plays a looping sound sample within a radius.
- It adjusts volume dynamically based on the nearest player’s distance, providing spatial attenuation.
- It can be positioned and resized within the level editor.
- It automatically handles starting and stopping sounds based on game state.

```cpp
void AmbientSound::update(float dt_sec)
{
  const Player* nearest_player = Sector::get().get_nearest_player(get_bbox().get_middle());
  if (!nearest_player) return;

  // Calculate distance to player and adjust gain accordingly
  ...
  
  if (!m_has_played_sound) {
    m_sound_source->play();
    m_has_played_sound = true;
  }
}
```

It prepares its sound source on construction via `SoundManager::create_sound_source()` and handles cleanup on destruction.

---

## 5. Music Objects (Brief Mention)

The codebase also features `MusicObject` (not detailed here) which interfaces with `SoundManager` to control music playback inside game sectors, with scripting accessible methods.

---

## 6. Data Flow Diagram: Audio Management

```mermaid
graph LR
  FileSystem["File System (audio files)"]
  SoundManager["SoundManager"]
  OpenAL["OpenAL Device & Context"]
  BufferCache["Buffer Cache (m_buffers)"]
  SoundSource[/"SoundSources"/]
  StreamSources["StreamSoundSource (Streaming)"]
  OpenALSource["OpenALSoundSource (Static Buffer)"]
  DummySource["DummySoundSource"]
  GameObjects["Game Objects (AmbientSound, MusicObject,...)"]
  Player["Player (Listener position)"]

  FileSystem -->|load audio| SoundManager
  SoundManager -->|create unique buffers| BufferCache
  BufferCache --> OpenAL
  SoundManager -->|create| SoundSource
  SoundSource -->|play| OpenAL
  SoundSource -->|may stream| StreamSources
  SoundSource --> OpenALSource
  SoundSource --> DummySource
  GameObjects -->|request sounds| SoundManager
  Player -->|update listener| SoundManager
  SoundManager --> OpenAL
```

**Description:**

- `SoundManager` loads sound files from the file system.
- Small files are cached into OpenAL buffers (`BufferCache`).
- Sound sources use either static buffers (`OpenALSoundSource`) or streaming (`StreamSoundSource`).
- Game objects request sound sources or play sounds directly.
- The player position updates OpenAL listener parameters to enable spatial audio.

Sources: `src/audio/sound_manager.cpp:17-220`, `src/audio/sound_manager.hpp:35-131` 

---

## 7. Code Entities vs Audio Concepts

```mermaid
flowchart TD
  subgraph AudioSubsystem
    SM[SoundManager]
    SS["SoundSource"]
    OSS[OpenALSoundSource]
    SSS[StreamSoundSource]
    DSS[DummySoundSource]
    MS[Music Source]
  end
  
  subgraph GameObjects
    AS[AmbientSound]
    MO[MusicObject]
  end
  
  SM -- creates --> OSS
  SM -- creates --> SSS
  SM -- creates --> DSS
  SM -- manages --> MS
  AS -- owns --> SS
  MO -- controls --> MS
  
  classDef codeEntity fill:#f9f,stroke:#333,stroke-width:1px
  class SM,SS,OSS,SSS,DSS,MS,AS,MO codeEntity
```

**Explanation:**

- `SoundManager` acts as the factory and manager for all sound sources.
- `AmbientSound` game objects own a `SoundSource` to handle spatial looping sounds.
- Music playback is centrally done via a dedicated music stream source.
- Sound sources have concrete variations depending on static buffer or streaming usage.

Sources: `src/audio/sound_manager.cpp`, `src/object/ambient_sound.cpp`, `src/audio/sound_manager.hpp`

---

## 8. Key Class and Method Summary

| Class                | Purpose                                        | Key Methods                                          | Location                          |
|----------------------|------------------------------------------------|-----------------------------------------------------|----------------------------------|
| `SoundManager`       | Manages OpenAL device, buffers, and sources    | `create_sound_source()`, `play()`, `preload()`, `update()` | `src/audio/sound_manager.cpp:31-220` |
| `OpenALSoundSource`  | Sound source playing from static OpenAL buffer | `set_volume()`, `set_position()`, `play()`, `stop()`| `src/audio/openal_sound_source.cpp` (not shown)     |
| `StreamSoundSource`  | Streaming sound source for large files          | `set_sound_file()`, `update()`                       | `src/audio/stream_sound_source.cpp` (not shown)    |
| `AmbientSound`       | Game object for looping ambient sound with radius-based attenuation | `update()`, `play_looping_sounds()`, `prepare_sound_source()` | `src/object/ambient_sound.cpp:33-193` |
| `MusicObject`        | Controls background music playback (not shown) |                                                     | `src/object/music_object.cpp` (not shown)           |

Sources: Above files as referenced.

---

## 9. Detailed Function: `SoundManager::create_sound_source`

This function either returns an existing buffer-backed sound source or creates a streaming source if the file is big.

**Workflow:**

- Check whether `m_sound_enabled`.
- Look for filename in `m_buffers`.
- If found, reuse buffer and assign to a new `OpenALSoundSource`.
- Otherwise, load the sound file metadata:
  - If small (< 100 KB), load into buffer and cache.
  - Else create `StreamSoundSource` streaming from file.
- Return the created source or dummy source on exceptions.

```cpp
std::unique_ptr<SoundSource>
SoundManager::create_sound_source(const std::string& filename)
{
  if (!m_sound_enabled)
    return create_dummy_sound_source();

  try {
    return intern_create_sound_source(filename);
  } catch(std::exception &e) {
    return create_dummy_sound_source();
  }
}
```

Sources: `src/audio/sound_manager.cpp:114-163` 

---

## 10. AmbientSound Volume Attenuation Logic

In `AmbientSound::update()`:

- Find the nearest player entity.
- Calculate player's distance to the ambient sound region.
- If player inside bounding box, volume = max.
- If outside, compute distance to edges or corners.
- Set gain scaled according to proximity within radius.
- Play sound once after first update.

This creates a natural fade effect for environmental sounds as players move closer or farther.

Sources: `src/object/ambient_sound.cpp:119-152`

---

## 11. Summary

The audio system in SuperTux relies on OpenAL, managed by the `SoundManager` singleton, to provide spatialized and efficient sound playback. Sounds are categorized by size to either use fully buffered static playback or streaming for large files.

Game objects such as `AmbientSound` utilize the system to deliver immersive audio experiences with spatial attenuation and looping ambient effects.

This design abstracts the OpenAL details into user-friendly interfaces and integrates tightly with game state and scripting, meeting performance and gameplay requirements.

---

# References

- [src/audio/sound_manager.cpp:1-220]()
- [src/audio/sound_manager.hpp:1-131]()
- [src/object/ambient_sound.cpp:1-192]()
- [src/object/ambient_sound.hpp:1-94]()
- [src/audio/openal_sound_source.cpp (not shown)]()
- [src/audio/stream_sound_source.cpp (not shown)]()

---

# Page: Audio Assets & File Formats

# 7.2 Audio Assets & File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/AUTHORS
- data/credits.stxt
- data/music/antarctic/cavetheme.music
- data/music/antarctic/cavetheme.ogg
- data/music/antarctic/cavetheme_alt.music
- data/music/antarctic/cavetheme_alt.ogg
- data/music/antarctic/crystalmine_intro.music
- data/music/antarctic/crystalmine_intro.ogg
- data/music/antarctic/crystalmine_main.music
- data/music/antarctic/crystalmine_main.ogg
- data/music/antarctic/midday.music
- data/music/antarctic/midday.ogg
- data/music/antarctic/midday_alt.music
- data/music/antarctic/skylevel.music
- data/music/antarctic/skylevel.ogg
- data/music/antarctic/sunset.ogg
- data/music/antarctic/underwater.music
- data/music/antarctic/worldmap_ice.ogg
- data/sounds/brick.wav
- data/sounds/fall.wav
- data/sounds/fizz.wav
- data/sounds/grow.ogg
- data/sounds/grow.wav
- data/sounds/hurt.wav
- data/sounds/iceblock_bump.wav
- data/sounds/kick.wav
- data/sounds/lifeup.wav
- data/sounds/mr_tree.ogg
- data/sounds/mr_treehit.ogg
- data/sounds/phone.wav
- data/sounds/rain.wav
- data/sounds/shoot.wav
- data/sounds/skid.wav
- data/sounds/squish.wav
- data/sounds/stomp.wav
- data/sounds/upgrade.wav
- src/audio/ogg_sound_file.cpp
- src/audio/ogg_sound_file.hpp
- src/audio/sound_error.cpp
- src/audio/sound_file.hpp
- src/audio/wav_sound_file.cpp
- src/physfs/ifile_streambuf.cpp
- src/physfs/ifile_streambuf.hpp
- src/physfs/ofile_streambuf.cpp
- src/physfs/ofile_streambuf.hpp

</details>



This section documents the audio asset management and file format handling of SuperTux, explaining the loading process of WAV and OGG sound files, the usage and structure of `.music` files, and the organization of audio resources within the `data/sounds/` and `data/music/` directories. The explanation covers relevant code components, data flow, and key classes and functions involved.

---

## 7.2.1 Purpose and Scope

SuperTux uses a variety of audio assets to provide sound effects and music playback. These assets consist primarily of:

- **Sound Effects**: Short audio clips such as jumps, hits, or other game sounds, usually stored as `.wav` or `.ogg` files in `data/sounds/`.
- **Music Tracks**: Longer, loopable background music files, stored mainly as `.ogg` audio files complemented with `.music` metadata files in `data/music/`.

This page explains how these audio assets are loaded, parsed, and accessed by the audio subsystem, focusing on the formats supported, the parsing of `.music` files for music configuration, and the organization of assets on disk.

---

## 7.2.2 Audio File Formats: WAV and OGG

SuperTux supports **WAV** and **OGG Vorbis** formats for audio playback of sound effects and music. The loading and parsing of these formats are implemented with distinct classes providing a unified interface.

### WAV Sound File Handling (`WavSoundFile`)

- **Location**: `src/audio/wav_sound_file.cpp` (lines 17-166)
- The `WavSoundFile` class is responsible for loading WAV files directly from PhysFS file handles.
- The constructor verifies that the file matches the RIFF and WAVE format specifications by checking magic bytes.
- It parses chunks to locate:
  - The `fmt ` chunk specifying audio format details like channels, sample rate, bits per sample.
  - The `data` chunk containing the raw PCM samples.
- Only PCM encoded WAV files (encoding == 1) are supported.
- Provides methods to:
  - `reset()`: seek back to the start of the audio data.
  - `read()`: read raw audio samples into a buffer, supporting reading in chunks and handling endianess conversion on big-endian systems.
- Throws `SoundError` on file format errors or read failures.

### OGG Sound File Handling (`OggSoundFile`)

- **Location**: `src/audio/ogg_sound_file.cpp` (lines 17-155)
- The `OggSoundFile` class wraps libvorbisfile callbacks to load OGG Vorbis audio files via PhysFS.
- Uses callbacks (`cb_read`, `cb_seek`, `cb_close`, `cb_tell`) to handle file I/O via PhysFS.
- Extracts stream info such as channels, sample rate, bits per sample (fixed at 16 as per OGG Vorbis specifics).
- Supports loop points:
  - Configured via constructor parameters `loop_begin` and `loop_at` specifying sample indices for looping.
- Provides:
  - `read()`: decodes OGG packets into PCM data with proper bounds for looping.
  - `reset()`: seeks to loop start position via `ov_pcm_seek`.
- Handles endian concerns as well conditional on platform.

---

### Data Flow of Loading WAV and OGG Files

```mermaid
flowchart TD
    PHYSFS_File[["PhysFS_File"]]
    subgraph WAV_Loader["WavSoundFile"]
        parse_magic["Read RIFF & WAVE magic"]
        find_fmt["Parse 'fmt ' chunk (audio format)"]
        find_data["Parse 'data' chunk (audio samples)"]
        load_data["Read audio sample data"]
    end
    subgraph OGG_Loader["OggSoundFile"]
        init_vorbis["Initialize libvorbis callbacks"]
        ov_open["ov_open_callbacks"]
        ov_read["ov_read (decode PCM)"]
        ov_seek["ov_pcm_seek (loop start)"]
    end

    PHYSFS_File -->|open| WAV_Loader
    PHYSFS_File -->|open| OGG_Loader
    WAV_Loader --> load_data
    OGG_Loader --> ov_read
    OGG_Loader --> ov_seek
```

This diagram shows how both loaders operate on a PhysFS abstracted file handle but use format-specific parsing and libvorbis for audio decoding.

Sources:  
`src/audio/wav_sound_file.cpp:17-166`  
`src/audio/ogg_sound_file.cpp:17-155`  

---

## 7.2.3 `.music` Files for Music Configuration

SuperTux uses `.music` files to describe music tracks beyond raw audio data, placed alongside the `.ogg` music files in the `data/music/` directory. These files provide additional metadata and playback instructions.

### Characteristics of `.music` Files

- Located in `data/music/<world>/<track_name>.music` next to corresponding `<track_name>.ogg` files.
- Define looping points for sections of the music.
- May include other configuration parameters for music playback.
- The music system parses these files to control looping and transition behavior.

Due to the `.music` files being part of the asset organization convention, the audio system uses the metadata to correctly manage playback loops rather than hardcoding loop points in code or relying solely on OGG embedded loop markers.

---

## 7.2.4 Asset Directory Organization

The audio assets are organized into two main folders:

### `data/sounds/`

- Contains short sound effect files used for events and interactions.
- Supported file formats are predominantly `.wav` and `.ogg`.
- Files such as `upgrade.wav`, `phone.wav`, `stomp.wav`, `hurt.wav`, and `grow.ogg` provide examples.
- These files are referenced by in-game systems for instantaneous audio cues.

### `data/music/`

- Stores background music tracks organized by world or thematic area (e.g., `antarctic/`).
- Each music track generally has:
  - An `.ogg` audio file containing the audio data.
  - A `.music` file providing playback metadata such as loop points.
- Examples include the Antarctic music set:
  - `midday.ogg` and `midday.music`
  - `cavetheme.ogg` and `cavetheme.music`
  - `crystalmine_intro.ogg` / `.music`

The audio subsystem relies on this structure for locating assets efficiently.

---

## 7.2.5 Interaction with PhysFS Virtual Filesystem

All audio files are loaded through the **PhysFS** abstraction layer, allowing access regardless of the underlying filesystem and enabling virtual archive support.

- The `IFileStreambuf` class wraps PhysFS file handles to provide standard input stream buffering.
- The audio file classes (`WavSoundFile`, `OggSoundFile`) use PhysFS files for reading data.
- This ensures consistent, cross-platform file access including mod/addon overlays.

---

## 7.2.6 Key Classes and Methods Summary

| Class            | Purpose                                              | Key Methods                   | File                              |
|------------------|------------------------------------------------------|-------------------------------|----------------------------------|
| `WavSoundFile`   | Parse WAV data from PhysFS, provide PCM data          | `WavSoundFile(...)`, `read()`, `reset()` | `src/audio/wav_sound_file.cpp`   |
| `OggSoundFile`   | Use libvorbisfile with PhysFS callbacks to decode OGG | `OggSoundFile(...)`, `read()`, `reset()` | `src/audio/ogg_sound_file.cpp`   |
| `IFileStreambuf` | Stream buffer wrapper over PhysFS file handle         | Constructor, `underflow()`, `seekpos()`    | `src/physfs/ifile_streambuf.cpp` |

---

## 7.2.7 Audio Asset Loading Sequence (Example)

```mermaid
sequenceDiagram
    participant Game as Game AudioSystem
    participant FS as PhysFS
    participant WAV as WavSoundFile
    participant OGG as OggSoundFile

    Game->>FS: Open sound file (WAV or OGG)
    FS-->>Game: PHYSFS_File handle
    alt Format == WAV
        Game->>WAV: Create WavSoundFile(PHYSFS_File)
        WAV->>FS: Read and parse WAV headers and chunks
        WAV-->>Game: WAV PCM ready for playback
    else Format == OGG
        Game->>OGG: Create OggSoundFile(PHYSFS_File)
        OGG->>FS: Read OGG data via callbacks
        OGG-->>Game: PCM data (decoded) ready
    end
    Game->>Game: Use `.music` metadata to configure looping
    Note right of Game: Sound or music playback initiated with loop points
```

---

## 7.2.8 Notes on Audio Content and Licensing

Audio files in `data/sounds/` and `data/music/` originate from multiple contributors and are licensed under GPLv2+ and Creative Commons BY-SA licenses. Some files are explicitly dual-licensed to allow free use and modification.

---

## 7.2.9 Summary

- SuperTux supports WAV and OGG formats for sound and music using dedicated classes.
- WAV files are parsed by `WavSoundFile` to extract PCM data and audio properties.
- OGG files are handled by `OggSoundFile` through libvorbisfile with PhysFS callbacks.
- `.music` files accompany OGG music files to define gameplay-oriented metadata, primarily looping.
- Audio files are organized in `data/sounds/` for effects, and `data/music/` for background music by theme.
- PhysFS abstracts file I/O, enabling robust resource handling and mod support.

---

This technical overview provides insight into the internal audio asset handling of SuperTux, facilitating further modification, extension, or integration by developers.

---

### Sources

- `src/audio/wav_sound_file.cpp:17-166`  
- `src/audio/ogg_sound_file.cpp:17-155`  
- `src/physfs/ifile_streambuf.cpp:17-102`  
- `data/sounds/upgrade.wav` (illustrative data)  
- `data/music/antarctic/midday.music` (implied)

---

# Page: Scripting System

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/objects/keys/key_air.sprite
- data/images/objects/keys/key_earth.sprite
- data/images/objects/keys/key_fire.sprite
- data/images/objects/keys/key_water.sprite
- data/images/objects/keys/key_wood.sprite
- data/levels/world1/default.nut
- data/levels/world2/ancient_ruin.stl
- data/levels/world2/default.nut
- data/levels/world2/granito_village.stl
- data/levels/world2/lost_sanctuary.stl
- data/scripts/console.nut
- data/scripts/default.nut
- src/object/display_effect.cpp
- src/object/display_effect.hpp
- src/object/scripted_object.cpp
- src/object/scripted_object.hpp
- src/object/text_object.cpp
- src/object/text_object.hpp
- src/object/unstable_tile.cpp
- src/object/unstable_tile.hpp
- src/squirrel/squirrel_environment.cpp
- src/squirrel/squirrel_environment.hpp
- src/squirrel/squirrel_scheduler.cpp
- src/squirrel/squirrel_scheduler.hpp
- src/squirrel/squirrel_thread_queue.cpp
- src/squirrel/squirrel_thread_queue.hpp
- src/squirrel/squirrel_util.cpp
- src/squirrel/squirrel_util.hpp
- src/squirrel/squirrel_virtual_machine.cpp
- src/squirrel/squirrel_virtual_machine.hpp

</details>



The SuperTux scripting system is designed to enable extensive customization and control over game behavior through scripts using the Squirrel programming language. It empowers level designers, modders, and developers to implement complex game logic, cutscenes, triggers, and interactive behaviors without changes to the C++ codebase.

This page provides a high-level overview of the scripting system—including its architecture, key exposed objects, and how scripting integrates with the game's runtime—and links to more detailed child pages covering the Squirrel VM integration and level scripting specifics.

---

## Scripting System Architecture

SuperTux embeds a Squirrel Virtual Machine (VM) that executes scripts written in `.nut` files or as inline script snippets. The VM environment is enriched by exposing game objects and subsystems as Squirrel classes and instances, allowing scripted logic to manipulate game state and respond to events.

Scripts are loaded and run at multiple points:
- At sector initialization (sector-level init scripts)
- During gameplay for event triggers and cutscenes
- Via the console interface for interactive commands or cheats
- As part of level data (embedded or referenced scripts)

The core C++ game objects that influence gameplay and visuals are exposed as scriptable objects, providing a seamless bridge between "natural language" scripting and the engine's code entity space.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph ScriptingInput["Script Sources"]
        DefaultScript["default.nut"]
        LevelScripts["Level .nut Scripts & Init Scripts"]
        ConsoleCommands["Console Script Commands"]
        EventTriggers["Event-based Script Triggers"]
    end

    subgraph ScriptingEngine["Squirrel Scripting Engine"]
        SquirrelVM["SquirrelVirtualMachine (Squirrel VM)"]
        Environment["SquirrelEnvironment (Exposed Objects)"]
        Scheduler["SquirrelScheduler & ThreadQueue"]
        API["SuperTux API Bindings"]
    end

    subgraph GameRuntime["SuperTux Game Runtime"]
        Sector["Sector (Current Level)"]
        Player["Player (Tux)"]
        GameObjects["GameObjects (ScriptedObject, TextObject, etc.)"]
        Level["Level Control"]
        Camera["Camera"]
        Effects["DisplayEffect & Visual Effects"]
    end

    DefaultScript --> SquirrelVM
    LevelScripts --> SquirrelVM
    ConsoleCommands --> SquirrelVM
    EventTriggers --> SquirrelVM

    SquirrelVM --> Environment
    Environment --> Sector
    Environment --> Player
    Environment --> GameObjects
    Environment --> Level
    Environment --> Camera
    Environment --> Effects

    Scheduler --> SquirrelVM
    API --> Environment
```

This architecture enables scripts to interact with and manipulate most game subsystems via a consistent scripting interface.

Sources: [src/squirrel/squirrel_virtual_machine.cpp:17-156](), [src/squirrel/squirrel_environment.cpp:29-149](), [src/supertux/sector.cpp:274-290](), [data/scripts/default.nut:1-38]()

---

## Exposed Scripted Objects Overview

Several key game objects are exposed to scripts as Squirrel classes. These include both native gameplay objects and utility objects that help manage effects and text.

### ScriptedObject

- Represents a generic in-game moving sprite that can be controlled and extended through scripting.
- Supports physics (velocity, gravity) and visibility toggles.
- Can run scripts when hit or triggered.
- Used extensively to create interactive level objects with scripted behavior.

```mermaid
classDiagram
class ScriptedObject {
    +set_velocity(float x, float y)
    +get_velocity_x() float
    +get_velocity_y() float
    +enable_gravity(bool enabled)
    +gravity_enabled() bool
    +set_visible(bool visible)
    +is_visible() bool
    +set_solid(bool solid)
    +is_solid() bool
    +hit_script : string
}
```

Sources: [src/object/scripted_object.hpp:28-143](), [src/object/scripted_object.cpp:31-178]()

### TextObject

- Displays on-screen text controlled by scripts, e.g., for story messages or UI notifications.
- Supports font selection, fading and growing animations, positioning, and color customization.
- Scripts can dynamically update the text content and visibility.

```mermaid
classDiagram
class TextObject {
    +set_text(string text)
    +get_text() string
    +set_font(string fontname)
    +fade_in(float time)
    +fade_out(float time)
    +grow_in(float time)
    +grow_out(float time)
    +set_visible(bool visible)
    +get_visible() bool
    +set_pos(float x, float y)
    +set_front_fill_color(float r, float g, float b, float a)
    +set_back_fill_color(float r, float g, float b, float a)
}
```

Sources: [src/object/text_object.hpp:37-285](), [src/object/text_object.cpp:31-255]()

### DisplayEffect

- Controls visual screen effects such as fade-ins, fade-outs, and letterbox borders.
- Used in scripting to create polished scene transitions and cinematic effects.

```mermaid
classDiagram
class DisplayEffect {
    +fade_out(float fadetime)
    +fade_in(float fadetime)
    +set_black()
    +is_black() bool
    +sixteen_to_nine(float fadetime)
    +four_to_three(float fadetime)
}
```

Sources: [src/object/display_effect.hpp:28-115](), [src/object/display_effect.cpp:17-197]()

---

## How Scripts Extend the Game

Scripts typically live in `.nut` files. Many are loaded automatically, for example:

- The root-level `default.nut` loaded at sector start
- Level-specific `.nut` scripts embedded in or referenced by level files
- Console script (`console.nut`) providing in-game command functions
- Cutscene and trigger scripts embedded inside level data

Scripts gain access to the game's scripting environment, e.g., the `sector` table, plus globally exposed objects like `Tux` (the player), `Effect` (display effects), `Text` (on-screen text), `Level`, and others.

Typical uses include:

- Manipulating player behavior, movement, and bonuses
- Running scripted cutscenes with animation, text, and camera control
- Triggering level events such as unlocking areas or spawning enemies
- Custom interactive object behavior via ScriptedObject instances

---

## Example: Script Interaction with ScriptedObject and TextObject

```squirrel
// Move a scripted object by setting velocity
scripted_object.set_velocity(100.0, 0.0);

// Show text with fade in/out effects
Text.set_text("Welcome to the level!");
Text.fade_in(2);
wait(5);
Text.fade_out(2);
```

This flexibility enables complex, dynamic, and immersive gameplay scenarios controlled entirely by script.

---

## Scripting System in Levels and Runtime

Scripts are integrated deeply into the level system and game runtime:

- **Loading and Execution:** When a sector is activated, `default.nut` (if present) and sector-specific init scripts run in the VM.
- **Exposure:** Named game objects (e.g., ScriptedObject with assigned names, player Tux) are exposed to the script environment so scripts can manipulate them.
- **Scheduling and Threads:** The scripting engine supports scheduled execution, cooperative threading, and yield/resume via the `SquirrelScheduler` and `SquirrelThreadQueue`.
- **Serialization:** Scripts and environments support serialization, enabling save/load of game states that include running scripts.

For intricate details on the integration and VM architecture, see the child page [Squirrel VM Integration](#8.1). For how scripts are embedded and triggered inside levels, see [Scripting in Levels](#8.2).

---

## Summary and Related Topics

The SuperTux Scripting System provides a modular, powerful way to extend and control game behavior through the Squirrel scripting language. It exposes key game objects and subsystems, supports script scheduling and state persistence, facilitates scripting at the level design phase, and provides runtime control via the console.

| Aspect                         | Description                                                                         | See Also                  |
|-------------------------------|-------------------------------------------------------------------------------------|---------------------------|
| **VM Integration**             | Squirrel VM, environments, thread queue, scheduler, serialization, API bindings     | [Squirrel VM Integration](#8.1)   |
| **Level Scripting**            | Embedding .nut scripts, init scripts, triggers, sequences, cutscenes in levels      | [Scripting in Levels](#8.2)        |
| **Exposed Scripted Objects**  | ScriptedObject, TextObject, DisplayEffect, Player, Sector, Level, Camera            | [src/object/] files, Squirrel API |
| **Runtime Usage & Console**   | Interactive console commands and debugging support                                 | data/scripts/console.nut   |

---

# Child Pages in This Section

- ## 8.1 Squirrel VM Integration  
  Details about how `SquirrelVirtualMachine`, environments, script threading, scheduler, serialization, and the `supertux_api` bindings are implemented.

- ## 8.2 Scripting in Levels  
  Explanation of how `.nut` scripts, init scripts, sequence triggers, and cutscenes are embedded and used within level files, including script execution flow tied to gameplay.

---

_Use these child pages for deeper technical information beyond the high-level overview provided here._

---

# References To Source Code

- ScriptedObject class and scripting binding: [src/object/scripted_object.hpp:28-143](), [src/object/scripted_object.cpp:31-178]()
- TextObject class and scripting binding: [src/object/text_object.hpp:37-285](), [src/object/text_object.cpp:31-255]()
- DisplayEffect class and bindings: [src/object/display_effect.hpp:28-115](), [src/object/display_effect.cpp:17-197]()
- Squirrel VM implementation and scheduler: [src/squirrel/squirrel_virtual_machine.cpp:17-156]()
- Squirrel environment exposure and script execution: [src/squirrel/squirrel_environment.cpp:29-149]()
- Example scripts (`default.nut`, `console.nut`): [data/scripts/default.nut:1-38](), [data/scripts/console.nut:1-102]()

---

This concludes the high-level overview for SuperTux's scripting system. For implementation details, consult the child pages as well as the source code listed above.

---

# Page: Squirrel VM Integration

# 8.1 Squirrel VM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/flatpak.yml
- .gitignore
- .gitmodules
- mk/cmake/SuperTux/Emscripten.cmake
- mk/emscripten/AL/al.h
- mk/emscripten/AL/alc.h
- mk/flatpak/gen_flatpaks.sh
- mk/flatpak/org.supertux.template.yml.in
- src/squirrel/squirrel_environment.cpp
- src/squirrel/squirrel_environment.hpp
- src/squirrel/squirrel_scheduler.cpp
- src/squirrel/squirrel_scheduler.hpp
- src/squirrel/squirrel_thread_queue.cpp
- src/squirrel/squirrel_thread_queue.hpp
- src/squirrel/squirrel_util.cpp
- src/squirrel/squirrel_util.hpp
- src/squirrel/squirrel_virtual_machine.cpp
- src/squirrel/squirrel_virtual_machine.hpp
- src/squirrel/supertux_api.cpp
- src/util/reader.cpp
- src/util/reader.hpp

</details>



This page documents the full technical details of SuperTux's integration with the Squirrel scripting language virtual machine (VM). It covers the main components in the codebase related to the Squirrel VM: the `SquirrelVirtualMachine` class managing the global VM instance, the `SquirrelEnvironment` abstraction encapsulating script execution context and threads, the thread queue and scheduler for cooperative multitasking, serialization considerations, and the SuperTux API bindings exposed to scripts.

---

## Overview

SuperTux embeds a Squirrel VM to enable advanced in-game scripting, level customization, cutscenes, and gameplay logic extensions. The integration allows:

- Safe execution of multiple concurrent script threads.
- Scheduling and blocking of threads on timers or game events.
- Binding of game engine objects and functions into the scripting environment.
- Running scripts in isolated environments with controlled exposure.
- Handling complex control flows, cutscenes, and waiting mechanisms.

The core source files implementing this integration reside under `src/squirrel/`. Key classes include:

- `SquirrelVirtualMachine` — The global VM singleton.
- `SquirrelEnvironment` — Per-context script environment with its own root table and thread management.
- `SquirrelThreadQueue` — Queue for scheduling suspended VM threads to resume later.
- `SquirrelScheduler` — Schedules thread wake-ups based on game time.
- `supertux_api.cpp` — Implements bindings exposing game engine features and utilities accessible from scripts.

This integration builds on the `simplesquirrel` wrapper over the vanilla Squirrel VM, providing C++ idiomatic API and exception handling.

---

## 1. SquirrelVirtualMachine: The Core VM Instance

### Responsibilities

`SquirrelVirtualMachine` manages the single root Squirrel VM instance used by the game. Its duties include:

- Initialization of the VM with standard Squirrel libraries (`blob`, `math`, `string`).
- Setting up print functions redirecting script `print()` output to the game's console.
- Removing default `rand` and `srand` from Squirrel `math` lib to use the game's RNG instead.
- Registering the SuperTux scripting API (game object bindings).
- Loading and running the default root script (`scripts/default.nut`).
- Hosting the `SquirrelScheduler` and a `SquirrelThreadQueue` for thread wake-up management.
- Update method to advance the scheduler and optionally the debugger.

### Important Methods & Data Members

- Constructor: Creates VM with 64k stack, configures API and debugging, runs default script on startup.
- `update(float dt_sec)`: Updates scheduler by passing global time `g_game_time`; calls `update_debugger` if enabled.
- Thread scheduling functions:
  - `wait_for_seconds(HSQUIRRELVM vm, float seconds)`
  - `skippable_wait_for_seconds(HSQUIRRELVM vm, float seconds)`
  - `wait_for_screenswitch(HSQUIRRELVM vm)`
- `wakeup_screenswitch()`: Resumes all threads waiting for a screen change.

### Note on Debugging

If compiled with debugger support (`ENABLE_SQDBG`), the VM waits for a debug client connection on initialization and processes debugger events during updates.

```mermaid
classDiagram
    class SquirrelVirtualMachine {
        - ssq::VM m_vm
        - std::unique_ptr<SquirrelThreadQueue> m_screenswitch_queue
        - std::unique_ptr<SquirrelScheduler> m_scheduler
        + SquirrelVirtualMachine(bool enable_debugger)
        + ~SquirrelVirtualMachine()
        + void update(float dt_sec)
        + void update_debugger()
        + SQInteger wait_for_seconds(HSQUIRRELVM vm, float seconds)
        + SQInteger skippable_wait_for_seconds(HSQUIRRELVM vm, float seconds)
        + SQInteger wait_for_screenswitch(HSQUIRRELVM vm)
        + void wakeup_screenswitch()
    }
```

Sources: `src/squirrel/squirrel_virtual_machine.cpp:17-157`()

---

## 2. SquirrelEnvironment: Isolated Script Execution Contexts

### Purpose

`SquirrelEnvironment` encapsulates a separate Squirrel execution context with its own root table acting as the global environment for scripts run in that context. This allows:

- Scripts to run in isolated namespaces without polluting the global VM directly.
- Exposure and removal of C++ objects ("exposable classes") into the script environment.
- Management of multiple running script threads inside the environment.
- Scheduling script execution and suspension through its own scheduler instance.

### Core Components and Behavior

- **Members:**
  - `ssq::VM& m_vm` — reference to the global Squirrel VM.
  - `ssq::Table m_table` — root table for the environment; set as delegate to VM's root.
  - `std::vector<ssq::VM> m_scripts` — active script threads spawned here.
  - `std::unique_ptr<SquirrelScheduler> m_scheduler` — schedules thread wake-ups locally.
- Scripts run inside this environment are compiled and executed with the environment's root table as the root.
- All script threads spawned by this environment are tracked and garbage collected when no longer suspended.
- Methods to expose/unexpose C++ objects into the scripting table by creating Squirrel class instances linked to C++ pointers.
- Update method advances the scheduler based on current game time.
- Provides convenience APIs for waiting: `wait_for_seconds` and `skippable_wait_for_seconds`, scheduling threads for resumption after a delay.

### Key Methods

- `run_script<std::string|std::istream>(script, sourcename)` — Compile and execute a script in this environment, track the thread.
- `expose(ExposableClass& object, const std::string& name)` — Bind C++ object so script accesses it via `name`.
- `unexpose(const std::string& name)` — Remove exposed object from environment.
- `update(float dt_sec)` — Step the environment's scheduler.
- Waiting functions that internally use the scheduler to suspend scripts.

```mermaid
classDiagram
    class SquirrelEnvironment {
        - ssq::VM& m_vm
        - ssq::Table m_table
        - std::vector<ssq::VM> m_scripts
        - std::unique_ptr<SquirrelScheduler> m_scheduler
        + SquirrelEnvironment(ssq::VM& vm, std::string name)
        + ~SquirrelEnvironment()
        + void expose_self()
        + void unexpose_self()
        + void expose(ExposableClass&, std::string name)
        + void unexpose(std::string name)
        + void run_script(std::string script, std::string sourcename)
        + void run_script(std::istream& in, std::string sourcename)
        + void update(float dt_sec)
        + SQInteger wait_for_seconds(HSQUIRRELVM vm, float seconds)
        + SQInteger skippable_wait_for_seconds(HSQUIRRELVM vm, float seconds)
    }
    SquirrelEnvironment --> SquirrelScheduler : owns
    SquirrelEnvironment ..> ssq::VM : reference
```

Sources: `src/squirrel/squirrel_environment.hpp:30-77`(), `src/squirrel/squirrel_environment.cpp:17-150`()

---

## 3. Thread Queue & Scheduler: Managing Script Execution

### SquirrelThreadQueue

The `SquirrelThreadQueue` implements a FIFO queue holding suspended Squirrel threads (coroutines). These threads can be resumed later, for example after a screen switch event.

- Internally stores weak references to VM thread objects to avoid preventing GC.
- `add(HSQUIRRELVM vm)`: Suspends the calling thread and queues its weak reference.
- `wakeup()`: Iterates through queued threads and attempts to resume each one safely.

```mermaid
classDiagram
    class SquirrelThreadQueue {
        - ssq::VM& m_vm
        - std::vector<HSQOBJECT> m_threads
        + SquirrelThreadQueue(ssq::VM& vm)
        + SQInteger add(HSQUIRRELVM vm)
        + void wakeup()
    }
```

### SquirrelScheduler

The scheduler is responsible for delaying and resuming script threads cooperatively based on game time events.

- Threads can be scheduled for resumption after a fixed time delay.
- It uses the global game time (`g_game_time`) to determine when to wake threads.
- In `SquirrelVirtualMachine` and `SquirrelEnvironment`, the scheduler is run on each frame update.
- Provides methods to schedule threads with skippable waits suitable for cutscenes.

These classes work together as follows:

```mermaid
sequenceDiagram
    participant ScriptThread as Squirrel Script Thread
    participant SquirrelEnvironment
    participant SquirrelScheduler
    participant SquirrelThreadQueue
    participant SquirrelVirtualMachine

    ScriptThread->>SquirrelEnvironment: calls wait(seconds)
    SquirrelEnvironment->>SquirrelScheduler: schedule_thread(vm, game_time + seconds, forced)
    SquirrelScheduler-->>ScriptThread: suspends thread (returns suspension code)

    Note over SquirrelEnvironment,SquirrelVirtualMachine: Upon update(dt_sec)
    SquirrelVirtualMachine->>SquirrelScheduler: update(game_time)
    SquirrelScheduler->>ScriptThread: wakeup thread if time expired

    ScriptThread->>SquirrelThreadQueue: wait_for_screenswitch(vm)
    SquirrelThreadQueue->>ScriptThread: suspends thread

    Note over SquirrelVirtualMachine: Upon screen switch event:
    SquirrelVirtualMachine->>SquirrelThreadQueue: wakeup()
    SquirrelThreadQueue->>ScriptThread: resume
```

Sources: `src/squirrel/squirrel_thread_queue.cpp:1-75`(), `src/squirrel/squirrel_scheduler.hpp` (not shown, referenced), `src/squirrel/squirrel_virtual_machine.cpp:17-157`(), `src/squirrel/squirrel_environment.cpp:17-150`()

---

## 4. Serialization and Script Persistence

While the provided files do not expose a complete serialization system for persistent script state, the integration supports:

- Storing environment variables within the root table (`ssq::Table`), which can be serialized if needed.
- Tracking active script threads inside `SquirrelEnvironment` via `m_scripts` for cleanup.
- Garbage collecting threads that are no longer suspended to free resources (`garbage_collect()` in `SquirrelEnvironment`).

This design ensures that transient script state and environments can be managed carefully to avoid memory leaks or dangling objects. Scripts can be run dynamically and isolated per environment as needed for levels, cutscenes, or gameplay triggers.

Sources: `src/squirrel/squirrel_environment.cpp:102-110`()

---

## 5. SuperTux API Bindings: `supertux_api`

The `supertux_api.cpp` file (`src/squirrel/supertux_api.cpp`) implements the scripting API exposed to Squirrel scripts. It contains:

- Global functions like `display()`, `print_stacktrace()`, and gameplay-related commands.
- Accessors for game modes (`is_christmas()`), cutscene control (`start_cutscene()`, `end_cutscene()`, `check_cutscene()`).
- Waiting functions that interface with the `SquirrelEnvironment` or global `SquirrelVirtualMachine` to suspend/resume threads safely and conditionally depending on cutscene skipping.

This API is registered on VM construction by the call `register_supertux_scripting_api(m_vm);` in the `SquirrelVirtualMachine` constructor, making these bindings available to all scripts.

The API ensures that scripts have rich access to gameplay states and control, including ability to:

- Wait for a given number of seconds (with or without respecting cutscene skips).
- Wait until a screen transition occurs.
- Print debugging information or textual output to the in-game console.
- Start and stop skippable cutscenes with proper sound and state cleanup.

```mermaid
flowchart TD
  subgraph Squirrel API
    Display[display(object)]
    PrintStack[print_stacktrace(vm)]
    StartCutscene[start_cutscene()]
    EndCutscene[end_cutscene()]
    Wait[wait(vm, seconds, forced)]
    WaitScreen[wait_for_screenswitch(vm)]
  end

  SquirrelVirtualMachine-->|register_supertux_scripting_api|SquirrelAPI(Squirrel API)
  Scripts-->|invoke API functions|SquirrelAPI
```

Sources: `src/squirrel/supertux_api.cpp:1-219`(), `src/squirrel/squirrel_virtual_machine.cpp:93-94`()

---

## Summary Mermaid Diagram: Code Entities and Their Relationships

```mermaid
graph TD
  VM["SquirrelVirtualMachine\n(src/squirrel/squirrel_virtual_machine.cpp)"]
  Env["SquirrelEnvironment\n(src/squirrel/squirrel_environment.cpp)"]
  ThreadQ["SquirrelThreadQueue\n(src/squirrel/squirrel_thread_queue.cpp)"]
  Scheduler["SquirrelScheduler\n(src/squirrel/squirrel_scheduler.hpp)"]
  API["supertux_api Bindings\n(src/squirrel/supertux_api.cpp)"]

  VM --> Env : contains (reference to ssq::VM)
  VM --> ThreadQ : owns (screen switch queue)
  VM --> Scheduler : owns (global scheduling)
  VM --> API : registers on VM startup
  Env --> Scheduler : owns (local scheduling)
  Env --> ThreadQ : interacts indirectly through VM
  Env --> Scripts : manages running script threads
```

---

# Technical Details Summary

| Component               | Core Role                                                       | File Location (Lines)                    |
|------------------------|---------------------------------------------------------------|-----------------------------------------|
| `SquirrelVirtualMachine`| Singleton supporting Squirrel VM, scheduler, debugger, API    | `src/squirrel/squirrel_virtual_machine.cpp:17-157` |
| `SquirrelEnvironment`   | Encapsulates root table, manages scripts & local scheduler    | `src/squirrel/squirrel_environment.cpp:17-150` & `.hpp` |
| `SquirrelThreadQueue`   | Queues and resumes suspended script threads on events         | `src/squirrel/squirrel_thread_queue.cpp:1-75`          |
| `SquirrelScheduler`     | Schedules thread resumption based on game time                 | Not fully shown, referenced from above |
| `supertux_api`          | Exposes game engine functions & utilities to scripts          | `src/squirrel/supertux_api.cpp:1-219`                  |

---

# References

- `src/squirrel/squirrel_virtual_machine.cpp:17-157`  
- `src/squirrel/squirrel_environment.cpp:17-150`  
- `src/squirrel/squirrel_environment.hpp:33-77`  
- `src/squirrel/squirrel_thread_queue.cpp:1-75`  
- `src/squirrel/supertux_api.cpp:1-219`  

---

This concludes the detailed exposition of SuperTux's Squirrel VM integration, explaining the main C++ classes, data flow for script execution and thread scheduling, and how game logic is exposed to scripts via the SuperTux API.

---

# Page: Scripting in Levels

# 8.2 Scripting in Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/objects/keys/key_air.sprite
- data/images/objects/keys/key_earth.sprite
- data/images/objects/keys/key_fire.sprite
- data/images/objects/keys/key_water.sprite
- data/images/objects/keys/key_wood.sprite
- data/levels/world1/castle_cutscene.nut
- data/levels/world1/castle_cutscene.stl
- data/levels/world1/crystal_mine.nut
- data/levels/world1/default.nut
- data/levels/world1/intro.nut
- data/levels/world1/intro.stl
- data/levels/world1/yeti_cutscene.nut
- data/levels/world1/yeti_cutscene.stl
- data/levels/world2/ancient_ruin.stl
- data/levels/world2/default.nut
- data/levels/world2/granito_village.stl
- data/levels/world2/lost_sanctuary.stl
- data/scripts/console.nut
- data/scripts/default.nut
- src/object/endsequence.cpp
- src/object/endsequence.hpp
- src/object/endsequence_fireworks.cpp
- src/object/text_array_object.cpp
- src/object/text_array_object.hpp
- src/trigger/climbable.cpp
- src/trigger/climbable.hpp
- src/trigger/door.cpp
- src/trigger/door.hpp
- src/trigger/scripttrigger.cpp
- src/trigger/scripttrigger.hpp
- src/trigger/secretarea_trigger.cpp
- src/trigger/secretarea_trigger.hpp
- src/trigger/sequence_trigger.cpp
- src/trigger/sequence_trigger.hpp
- src/trigger/switch.cpp
- src/trigger/switch.hpp
- src/trigger/text_area.cpp
- src/trigger/text_area.hpp
- src/trigger/trigger_base.cpp
- src/trigger/trigger_base.hpp

</details>



This page documents how scripting is integrated into SuperTux level data using Squirrel (.nut) scripts, init-scripts, script triggers, sequence triggers, and cutscenes. It provides a technical deep dive into the implementation, data flow, key classes, and functions responsible for enabling scripted behavior within levels.

---

## Overview

SuperTux levels define gameplay environments composed of tilemaps, objects, triggers, and ambient settings. To facilitate dynamic and interactive experiences beyond static maps, SuperTux embeds Squirrel script integration within level definitions.

Scripts can be attached broadly in these ways:

- **Sector-level init-scripts:** Run automatically when a sector (a distinct level section) starts.
- **Script Triggers:** Special objects that execute script code on player events (touch or activate).
- **Sequence Triggers:** Triggers that run predefined sequences like cutscenes.
- **SecretArea Triggers, Switches, Doors, and other triggers:** Objects that can execute scripts on interaction.

Additionally, **cutscenes** are scripted sequences that control player movement, camera, text, and sounds to tell a story.

This page explains how these script types are specified, loaded, and executed within the game's level system.

---

## 1. Level Data and Init-Scripts

Each level is composed of one or more sectors. A sector definition may include an `(init-script "path/to/script.nut")` field which references a Squirrel script executed when the sector loads.

For example, in `data/levels/world1/intro.stl` (lines 13-20), the sector includes:

```lisp
(sector
  (name "main")
  (init-script "import(\"levels/world1/intro.nut\");
    logo <- FloatingImage(\"images/engine/menu/logo.png\");
    Text.set_anchor_point(ANCHOR_BOTTOM);
    Text.set_anchor_offset(0, -160);
    start_cutscene();
    trigger_state(\"start\");")
  ...
)
```

This init-script string is a multi-line Squirrel snippet that:

- Imports the modular Squirrel file `levels/world1/intro.nut`.
- Creates UI elements like `logo`.
- Sets text anchor points.
- Starts a cutscene sequence.
- Triggers a scripting state called `"start"`.

The init-script thus initializes state and triggers scripted sequences on level load.

**Data flow:**

- The level loader reads the sector data.
- The init-script string is passed to the Squirrel runtime.
- The Squirrel VM executes the script with access to game API objects (`Text`, `Camera`, `Effect`, etc.).
- This initiates scripted cutscenes or setup behavior.

_Sources:_ `data/levels/world1/intro.stl:13-20` , `data/levels/world1/intro.nut:1-204` 

---

## 2. Squirrel Scripts (.nut) for Cutscenes and Logic

The `.nut` scripts contain Squirrel functions describing sequences of scripted actions. For instance, `data/levels/world1/intro.nut` defines `initialize()` which manages:

- Tux's states (`deactivate`, add bonuses).
- Fading effects (`Effect.fade_in`, `wait`, `fade_out`).
- Camera movements (`Camera.scroll_to`).
- Playing sound effects and speech.
- Animations (Tux `walk`, `kick`, `jump`).
- On/off toggling visibility and states of scripted objects like `RADIO`, `PENNY`.
- Ending cutscenes (`end_cutscene()`) and level finish (`Level.finish(true)`).

This script runs inside a coroutine scheduler (`newthread(shake_bush_thread)`) to interleave multiple sequences asynchronously.

### Example snippet:

```nut
function initialize()
{
  Tux.deactivate();
  Tux.add_bonus("grow");
  Effect.fade_in(2);
  RADIO.set_action("quiet");
  ...
  wait(2);
  Text.set_text(_("Somewhere at the shores of Antarctica..."));
  Text.fade_in(1);
  wait(4);
  Text.fade_out(1);
  ...
  Level.finish(true);
}
```

This design enables rich scripted storylines and cutscenes to be authored declaratively in `.nut` files.

_Sources:_ `data/levels/world1/intro.nut:1-204`

---

## 3. Script Triggers: `ScriptTrigger` Class

`ScriptTrigger` objects are trigger zones placed inside levels that execute custom scripts on touch or activate events.

### Initialization

The constructor reads parameters from the `ReaderMapping` (typically parsed from level data):

- `script`: Squirrel code to execute.
- `button`: boolean indicating whether player must press activate button.
- `oneshot`: boolean to run script only once.

```cpp
ScriptTrigger::ScriptTrigger(const ReaderMapping& reader) :
  Trigger(Color(1.0f, 0.0f, 1.0f, 0.6f), reader),
  triggerevent(),
  script(),
  must_activate(false),
  oneshot(false),
  runcount(0)
{
  reader.get("script", script);
  reader.get("button", must_activate);
  reader.get("oneshot", oneshot);
  ...
  if (must_activate)
    triggerevent = EVENT_ACTIVATE;
  else
    triggerevent = EVENT_TOUCH;
}
```

### Event Handling

On player event (`EVENT_TOUCH` or `EVENT_ACTIVATE`), if conditions allow (oneshot check), it runs the script:

```cpp
void ScriptTrigger::event(Player& , EventType type)
{
  if (type != triggerevent || (oneshot && runcount >= 1))
    return;

  Sector::get().run_script(script, "ScriptTrigger");
  runcount++;
}
```

Here, `Sector::get().run_script()` sends the script code string to the Squirrel VM for execution in the current sector context.

### Object Editor Integration

`get_settings()` exposes the script and trigger type flags for editing within the level editor UI.

---

## 4. Sequence Triggers `SequenceTrigger` Class

Sequence triggers allow triggering predefined scripted sequences like end-of-level events or fireworks.

### Initialization and Data Members

```cpp
SequenceTrigger::SequenceTrigger(const ReaderMapping& reader) :
  Trigger(Color(1.0f, 0.0f, 0.0f, 0.6f), reader),
  triggerevent(EVENT_TOUCH),
  sequence(SEQ_ENDSEQUENCE),
  new_spawnpoint(),
  fade_tilemap(),
  fade()
{
  std::string sequence_name;
  if (reader.get("sequence", sequence_name))
    sequence = string_to_sequence(sequence_name);
  reader.get("new_spawnpoint", new_spawnpoint);
  reader.get("fade_tilemap", fade_tilemap);
  reader.get("fade", reinterpret_cast<int&>(fade));
}
```

- `sequence`: enum representing the sequence to run (e.g., end sequence, stop tux, fireworks).
- `new_spawnpoint`: optional position for player after sequence.
- `fade_tilemap`: tilemap used for fade effect.
- `fade`: fade type enum.

### Event Handling

On player touch event, the sequence trigger calls:

```cpp
void SequenceTrigger::event(Player& player, EventType type)
{
  if (type != triggerevent)
    return;

  auto data = SequenceData(new_spawnpoint, fade_tilemap, fade);
  player.trigger_sequence(sequence, &data);
}
```

This signals the player to run the requested sequence with additional data.

---

## 5. Special-purpose Triggers Running Scripts

Other triggers may execute scripts for specialized gameplay such as secret areas and switches.

### SecretAreaTrigger

Provides a secret area zone that shows a message, alters tilemaps and optionally executes a script.

On touch, it increments secret stats, plays sound, fades tilemap, and runs the script:

```cpp
void SecretAreaTrigger::event(Player& , EventType type)
{
  if (type == EVENT_TOUCH)
  {
    if (!message_displayed)
    {
      message_timer.start(MESSAGE_TIME);
      message_displayed = true;
      Sector::get().get_level().m_stats.increment_secrets();
      SoundManager::current()->play("sounds/welldone.ogg");

      if (!fade_tilemap.empty())
      {
        for (auto& tm : Sector::get().get_objects_by_type<TileMap>())
          if (tm.get_name() == fade_tilemap)
            tm.fade(0.0, 1.0);
      }

      if (!script.empty())
      {
        Sector::get().run_script(script, "SecretAreaScript");
      }
    }
  }
}
```

### Switch

A trigger that toggles its state and optionally runs "on" and "off" scripts on interaction.

When turning on:

```cpp
if (m_state == TURN_ON && m_sprite->animation_done()) {
  Sector::get().run_script(m_script, location.str());
  set_action("on", m_dir, 1);
  m_state = ON;
}
```

When turning off (bistable switches):

```cpp
if (m_state == TURN_OFF && m_sprite->animation_done()) {
  if (m_bistable) {
    Sector::get().run_script(m_off_script, location.str());
  }
  set_action("off", m_dir);
  m_state = OFF;
}
```

---

## 6. Scripting Execution Context and Data Flow

The core connection between triggers, sequences, and scripts and the scripting engine is mediated by `Sector` and `Player`:

- `Sector` holds level state and a Squirrel VM instance.
- `Sector::run_script(const std::string& script, const std::string& location)` evaluates script strings.
- `Player` can receive sequence trigger calls to start animations and scripted sequences.

### General flow diagram:

```mermaid
flowchart TD
  LevelData["Level Data (.stl)"]
  Sector["Sector"]
  InitScript["Init-Script (string)"]
  ScriptTrigger["ScriptTrigger"]
  SequenceTrigger["SequenceTrigger"]
  SecretAreaTrigger["SecretAreaTrigger"]
  SwitchTrigger["SwitchTrigger"]
  Player["Player"]
  SquirrelVM["Squirrel VM"]
  
  LevelData -->|init-script| Sector
  Sector -->|executes| InitScript
  ScriptTrigger -->|on event| Sector
  SecretAreaTrigger -->|on event| Sector
  SwitchTrigger -->|on event| Sector
  SequenceTrigger -->|on event| Player
  Sector -->|runs script| SquirrelVM
  Player -->|triggers sequence| SquirrelVM
```

_Sources:_ `src/trigger/scripttrigger.cpp:17-68`, `src/trigger/sequence_trigger.cpp:17-85`, `src/trigger/secretarea_trigger.cpp:17-121`, `src/trigger/switch.cpp:17-153`, `data/levels/world1/intro.stl:13-20`, `data/levels/world1/intro.nut:1-204`

---

## 7. Key Classes and Methods

| Class               | File                        | Role                                                                                       |
|---------------------|-----------------------------|--------------------------------------------------------------------------------------------|
| `ScriptTrigger`      | `src/trigger/scripttrigger.cpp` | Executes custom Squirrel scripts when player activates or touches a trigger zone.           |
| `SequenceTrigger`    | `src/trigger/sequence_trigger.cpp` | Runs predefined sequence states (cutscenes, events) when triggered.                         |
| `SecretAreaTrigger`  | `src/trigger/secretarea_trigger.cpp` | Specialized trigger that can display messages, fade tilemaps and run a script on activation. |
| `Switch`             | `src/trigger/switch.cpp`    | Toggleable trigger that plays animations; can run "on" and "off" scripts on state changes.  |
| `Sector`             | (implicit)                  | Represents a level sector; manages level loading and script execution context.              |
| `Player`             | (implicit)                  | Represents player character; triggers sequences and responds to trigger events.             |

---

## 8. Cutscene and Sequence Scripting in Action

The combination of init-scripts and sequence triggers enable complex cinematic cutscenes. The example `intro.nut` script schedules:

- Camera pans and scrolls.
- Text overlays with fading.
- Player actions like walk, jump, duck.
- Playing timed sound effects.
- Synchronizing concurrent actions using coroutine threads (`newthread`).

This script is launched by the sector's init-script, demonstrating how level data and scripting cooperate to present story-driven gameplay moments.

---

## 9. Summary

- Level files specify scripting hooks via `init-script` fields in sectors, running Squirrel code at load time.
- In-level trigger objects like `ScriptTrigger`, `SequenceTrigger`, `SecretAreaTrigger`, and `Switch` extend logic by running custom or predefined scripts on player interaction.
- Scripts are authored in Squirrel `.nut` files and can access various game API objects for animation, sound, text, and world manipulation.
- The game's `Sector` class integrates scripts into the level lifecycle, running them via a Squirrel VM.
- Scripted sequences (cutscenes) provide expressive storytelling by coordinating timed scripted actions and player states.

---

# Diagrams

### Diagram 1: Script Types and Code Entities in Level Data

```mermaid
flowchart TD
  subgraph Level Data
    STL[".stl file (Sector data)"]
    NUT[".nut script files"]
  end

  STL -->|contains| InitScript["(init-script) string / code snippet"]
  STL -->|contains| ScriptTriggers["ScriptTrigger objects (script string)"]
  STL -->|contains| SequenceTriggers["SequenceTrigger objects (sequence enum)"]
  STL -->|contains| SecretAreaTriggers["SecretAreaTrigger (script string + message)"]
  STL -->|contains| SwitchTriggers["Switch trigger (on/off scripts)"]

  InitScript -->|runs| Sector["Sector class"]
  ScriptTriggers -->|on event| Sector
  SequenceTriggers -->|on event| Player["Player object"]
  SecretAreaTriggers -->|on event| Sector
  SwitchTriggers -->|on event| Sector

  Sector -->|executes script| SquirrelVM["Squirrel VM instance"]

  NUT -.->|imported or executed| InitScript
  NUT -.->|contains logic for| ScriptTriggers
  NUT -.->|contains sequences for| SequenceTriggers
```

### Diagram 2: Event & Script Execution Flow in a Trigger

```mermaid
sequenceDiagram
  participant Player
  participant Trigger (e.g. ScriptTrigger)
  participant Sector
  participant SquirrelVM

  Player->>Trigger: Touch / Activate event
  Trigger->>Sector: run_script(script_code)
  Sector->>SquirrelVM: execute(script_code)
  SquirrelVM-->>Sector: script executed
  Sector-->>Trigger: script completion
```

---

# Code References

- `ScriptTrigger` - [src/trigger/scripttrigger.cpp:17-68]()
- `SequenceTrigger` - [src/trigger/sequence_trigger.cpp:17-84]()
- `SecretAreaTrigger` - [src/trigger/secretarea_trigger.cpp:17-120]()
- `Switch` - [src/trigger/switch.cpp:17-152]()
- Level data example sector with init-script - [data/levels/world1/intro.stl:13-20]()
- Cutscene script example - [data/levels/world1/intro.nut:1-204]()

---

This concludes the detailed technical description of scripting use inside SuperTux levels.

---

# Page: Add-on System

# Add-on System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/fonts/shadow.png
- data/images/engine/fonts/white.png
- src/addon/addon.cpp
- src/addon/addon.hpp
- src/addon/addon_manager.cpp
- src/addon/addon_manager.hpp
- src/addon/downloader.cpp
- src/addon/downloader.hpp
- src/supertux/menu/addon_browse_menu.cpp
- src/supertux/menu/addon_browse_menu.hpp
- src/supertux/menu/addon_menu.cpp
- src/supertux/menu/addon_menu.hpp
- src/supertux/menu/addon_preview_menu.cpp
- src/supertux/menu/addon_preview_menu.hpp
- src/supertux/menu/menu_storage.cpp
- src/supertux/menu/menu_storage.hpp
- src/util/file_system.cpp
- src/util/file_system.hpp
- tools/build-addon-index.py
- tools/font-add-border.py
- tools/levelconverter-0.0.6_0.0.7.py
- tools/levelconverter-0.1.3_0.2.0.pl
- tools/levelconverter-0.1.3_0.2.0.scm
- tools/sexpr.py
- tools/upload_supertux_wiki.sh

</details>



The Add-on System in SuperTux is designed to extend the game with additional content such as new worlds, levels, language packs, and resource packs. It provides a full management lifecycle for add-ons including discovery, downloading, installation, enabling/disabling, updating, and uninstallation.

This page offers a high-level overview of how add-ons work in SuperTux, how they are integrated with the rest of the system, and how you can create and manage them. Detailed technical information on the core classes and networking are provided in the child pages:
- [AddonManager & Repository](#9.1)
- [Downloader & Networking](#9.2)

---

## 9.1 How Add-ons Work

### Overview

Add-ons in SuperTux allow users to extend the game with various kinds of content. The system manages add-ons as packages with metadata and content, integrating them into the game through the PhysFS virtual filesystem.

The central component managing add-ons is the **AddonManager** class. It maintains information about both installed add-ons on the local machine and available add-ons in the online repository. It interacts with the **Downloader** class to fetch add-ons from the network and controls add-on installation, enabling, disabling, and uninstallation. The user interface for add-on management is provided by menus such as **AddonMenu**, **AddonBrowseMenu**, and **AddonPreviewMenu**.

---

### Core Classes and Their Roles

```mermaid
classDiagram
    class AddonManager {
        - Downloader m_downloader
        - string m_addon_directory
        - string m_repository_url
        - AddonMap m_installed_addons
        - AddonMap m_repository_addons
        + get_installed_addons() vector~string~
        + get_repository_addons() vector~string~
        + request_install_addon(AddonId) TransferStatusListPtr
        + uninstall_addon(AddonId)
        + enable_addon(AddonId)
        + disable_addon(AddonId)
        + check_online()
    }

    class Addon {
        - string m_id
        - int m_version
        - Type m_type
        - string m_title
        - string m_author
        - string m_description
        - string m_url
        - string m_md5
        - bool m_enabled
        + get_id() string
        + get_version() int
        + get_type() Type
        + get_title() string
        + is_enabled() bool
    }

    class Downloader {
        - map~TransferId, Transfer~ m_transfers
        + download(string, string)
        + request_download(string, string) TransferStatusPtr
        + update()
    }

    class TransferStatus {
        + file string
        + dltotal int
        + dlnow int
        + abort()
        + then(callback)
    }

    class AddonMenu {
        - vector~string~ m_installed_addons
        - unique_ptr~bool[]~ m_addons_enabled
        + check_for_updates()
        + menu_action(MenuItem&)
        + refresh()
    }

    AddonManager --> Downloader : uses
    AddonManager --> Addon : manages
    AddonMenu --> AddonManager : uses
    Downloader --> TransferStatus : creates
```

The **Addon** class encapsulates metadata information about a single add-on, such as its ID, version, type, author, URL, dependencies, and enabled status.

The **Downloader** handles network requests for downloading add-ons and their metadata, providing progress state through **TransferStatus**.

The **AddonMenu** is the primary user interface listing installed add-ons, available updates, and options to browse or install add-ons.

Sources: [src/addon/addon_manager.hpp:35-117](), [src/addon/addon.hpp:26-121](), [src/addon/downloader.hpp:34-114](), [src/supertux/menu/addon_menu.hpp:24-53]()

---

### Add-on Types Supported

SuperTux supports a variety of add-on types, each serving distinct purposes:

| Add-on Type       | Description                        |
|-------------------|----------------------------------|
| `WORLD`           | Complete new worlds with levels  |
| `WORLDMAP`        | Customized world maps             |
| `LEVELSET`        | Collections of levels             |
| `LANGUAGEPACK`    | Translation localizations         |
| `RESOURCEPACK`    | Graphics, sounds, other assets   |
| `WEAKRESOURCEPACK`| Low-priority resource packs      |
| `ADDON`           | General add-ons                  |

Sources: [src/addon/addon.hpp:32-41](), [src/addon/addon.cpp:34-96]()

---

## 9.2 Add-on Downloading and Installation

### Installation Workflow

The add-on installation process typically follows these steps:

1. **User Requests Installation**: Via menus, the user chooses an add-on to install.
2. **Download**: The AddonManager uses Downloader to fetch the add-on archive from the URL specified in the add-on metadata.
3. **Verification**: After download, the MD5 checksum is calculated and matched against the expected hash for integrity verification.
4. **Mounting & Loading Metadata**: The add-on archive is mounted with PhysFS, and metadata is loaded and parsed to confirm its contents.
5. **Dependency Resolution**: Dependencies listed in the add-on metadata are identified and requested for installation if needed.
6. **Enablement**: The add-on is enabled to be used by the game, mounting its contents and refreshing resource managers.

```mermaid
sequenceDiagram
    participant User
    participant AddonMenu
    participant AddonManager
    participant Downloader
    participant FileSystem

    User->>AddonMenu: Select "Install Add-on"
    AddonMenu->>AddonManager: request_install_addon(addon_id)
    AddonManager->>Downloader: request_download(addon.get_url(), install_filename)
    Downloader-->>AddonManager: TransferStatusPtr
    AddonManager->>AddonManager: request_install_addon_dependencies(addon)
    AddonManager-->>AddonMenu: TransferStatusListPtr
    AddonMenu->>DownloadDialog: Show download progress
    Downloader->>FileSystem: Download to install_filename
    Downloader-->>AddonManager: Download complete
    AddonManager->>FileSystem: Calculate MD5 hash
    AddonManager->>AddonManager: Verify MD5 matches repository_addon.get_md5()
    AddonManager->>FileSystem: Mount add-on to scan for info
    AddonManager->>AddonManager: add_installed_archive(install_filename, md5)
    AddonManager->>AddonManager: enable_addon(repository_addon.get_id())
    AddonManager-->>AddonMenu: Installation complete
    AddonMenu-->>User: Show success message
```

This process ensures safe and verified integration of new content while automatically managing dependencies.

Sources: [src/addon/addon_manager.cpp:294-365](), [src/addon/addon_manager.cpp:415-444](), [src/supertux/menu/addon_menu.cpp:164-204]()

---

### Enabling and Disabling Add-ons

Once installed, add-ons can be enabled or disabled:

- Enabling mounts the add-on archive via PhysFS so game data can be loaded.
- Disabling unmounts the add-on, making its content no longer accessible.
- Only one resource pack can be active at any time to avoid conflicts.
- Language packs require a game restart to become fully applied due to translation setup.

The AddonManager manages these transitions and signals resource managers to reload resources when add-ons are enabled or disabled.

Sources: [src/addon/addon_manager.cpp:536-618]()

---

### Uninstallation

Uninstallation removes an add-on by:

1. Disabling the add-on if currently enabled.
2. Removing its archive file from the add-on directory.
3. Updating internal lists to no longer include the add-on.

Sources: [src/addon/addon_manager.cpp:462-485]()

---

## 9.3 Add-on Repository and Update Checks

SuperTux uses an online repository to host add-ons. The repository file is a plain text `.nfo` file containing metadata about available add-ons, including IDs, versions, URLs, and dependencies.

### Checking for Updates

Players can check for updates to their installed add-ons by downloading the latest repository index and comparing versions and checksums.

```mermaid
sequenceDiagram
    participant User
    participant AddonMenu
    participant AddonManager
    participant Downloader
    
    User->>AddonMenu: Click "Check for updates"
    AddonMenu->>AddonManager: request_check_online()
    AddonManager->>Downloader: request_download(m_repository_url, ADDON_INFO_PATH)
    Downloader-->>AddonManager: TransferStatusPtr
    AddonManager-->>AddonMenu: TransferStatusPtr
    AddonMenu->>DownloadDialog: Show download progress
    Downloader-->>AddonManager: Download complete
    AddonManager->>AddonManager: parse_addon_infos(ADDON_INFO_PATH)
    AddonManager->>AddonManager: Update m_repository_addons
    AddonManager-->>AddonMenu: Update check complete
    AddonMenu->>AddonMenu: refresh()
    AddonMenu-->>User: Show updated add-on list
```

Sources: [src/addon/addon_manager.cpp:264-292](), [src/supertux/menu/addon_menu.cpp:206-232](), [src/addon/addon_manager.cpp:865-911]()

---

## 9.4 User Interface Integration

The add-on system includes several menu classes facilitating user interaction:

- **AddonMenu**: Lists installed add-ons, their enabled status, and available updates. Supports enabling/disabling/uninstalling add-ons and triggers update checks.
- **AddonBrowseMenu**: Allows browsing the online repository and installing add-ons.
- **AddonPreviewMenu**: Shows detailed add-on information and allows installation/uninstallation actions.
- **DownloadDialog**: Visualizes download progress of add-ons and shows error messages if needed.

```mermaid
flowchart TD
    MainMenu["Main Menu"] --> OptionsMenu["Options Menu"]
    OptionsMenu --> ExtrasMenu["Extras Menu"]
    ExtrasMenu --> AddonsMenu["Add-ons Menu (AddonMenu)"]
    ExtrasMenu --> LangPackMenu["Language Packs Menu (AddonMenu)"]
    
    AddonsMenu --> BrowseAddons["Browse Add-ons (AddonBrowseMenu)"]
    AddonsMenu --> InstallFromFile["Install from File (AddonFileInstallMenu)"]
    AddonsMenu --> CheckForUpdates["Check for Updates"]
    AddonsMenu --> ViewAddon["View Add-on (AddonPreviewMenu)"]
    
    BrowseAddons --> ViewRepositoryAddon["View Repository Add-on (AddonPreviewMenu)"]
    
    ViewAddon --> EnableAddon["Enable Add-on"]
    ViewAddon --> DisableAddon["Disable Add-on"]
    ViewAddon --> UninstallAddon["Uninstall Add-on"]
    
    ViewRepositoryAddon --> InstallAddon["Install Add-on"]
    
    InstallAddon --> DownloadDialog["Download Dialog"]
    CheckForUpdates --> DownloadDialog
```

Sources: [src/supertux/menu/addon_menu.cpp:40-205](), [src/supertux/menu/menu_storage.cpp:23-83]()

---

## 9.5 Special Add-on Types

### Language Packs

Language packs provide translations for the game and are treated specially:

- Enabling may require a game restart.
- When the user selects a new language unsupported by SuperTux core, the system automatically looks for and suggests related language packs.
- Language packs contribute directories to the dictionary manager for translation lookups.

```mermaid
sequenceDiagram
    participant User
    participant LanguageMenu
    participant AddonManager
    participant DictionaryManager
    
    User->>LanguageMenu: Change language
    LanguageMenu->>DictionaryManager: set_language(lang)
    LanguageMenu->>User: Refresh UI with new language
    
    alt Language is not English and language pack not installed
        LanguageMenu->>MenuManager: push_menu(LANGPACK_AUTO_UPDATE_MENU)
        MenuManager->>AddonBrowseMenu: Create langpacks_only=true
        AddonBrowseMenu->>User: Show language pack options
        User->>AddonBrowseMenu: Install language pack
        AddonBrowseMenu->>AddonManager: request_install_addon("language-pack")
        AddonManager-->>AddonBrowseMenu: Installation complete
        AddonManager->>DictionaryManager: Add language pack to search path
    end
```

Sources: [src/supertux/menu/language_menu.cpp:66-118](), [src/addon/addon_manager.cpp:578-580](), [src/addon/addon_manager.cpp:920-955]()

### Resource Packs

Resource packs provide custom graphics, sound, or other data that can override core game assets:

- Only one resource pack can be enabled at a time.
- When enabled, the resource pack overrides the base game resources by mounting its contents earlier in the PhysFS search path.

Sources: [src/addon/addon_manager.cpp:548-554]()

---

## 9.6 Add-on Development

Creating an add-on involves:

1. **Content Creation**: Build levels, worlds, graphics, scripts, or other assets.
2. **Metadata File**: Write a `.nfo` file describing the add-on’s ID, type, version, author, title, dependencies, and other info.
3. **Packaging**: Put content and metadata into a ZIP archive with a `.zip` file extension.
4. **Distribution**: Optionally submit the add-on to the official repository or share locally.
5. **Installation Support**: The AddonManager supports installing add-ons from local files as well for testing.

Supporting add-ons includes specifying dependencies, version numbers, and proper metadata so that the AddonManager can manage them correctly.

Sources: [src/addon/addon_manager.cpp:447-460](), [src/supertux/menu/addon_menu.cpp:179-181](), [src/addon/addon.cpp:124-191]()

---

## 9.7 Additional Integration Notes

### Configuration and Persistence

The AddonManager holds a reference to the vector of configured add-ons from the global configuration (`g_config->addons`). This allows enabling/disabling add-ons to persist between sessions.

### PhysFS Mounting

Add-ons are mounted and unmounted dynamically using PhysFS virtual filesystems, integrating external content directly into the game's file access mechanisms.

### Resource Refreshing

When add-ons that override game resources are enabled or disabled, the system forces relevant resource caches (textures, sounds) to reload so that changed content is reflected immediately.

---

## Summary

SuperTux's Add-on System is a powerful and flexible infrastructure that enables users and developers to extend the game with new worlds, languages, and assets. It includes:

- Centralized management through the **AddonManager**.
- Networked downloads through the **Downloader**.
- A variety of user interface menus for browsing, installing, and updating add-ons.
- Support for dependencies, version checks, and verification.
- Special handling for language and resource packs.
- Easy mechanisms for developers to create and distribute add-ons.

For detailed technical documentation on the core AddonManager, repository handling, and the downloader subsystem, refer to the child pages:
- [AddonManager & Repository](#9.1)
- [Downloader & Networking](#9.2)

---

# References

- [src/addon/addon_manager.cpp:1-221]()
- [src/addon/addon_manager.hpp:35-117]()
- [src/addon/addon.cpp:18-191]()
- [src/addon/addon.hpp:26-121]()
- [src/addon/downloader.cpp:1-273]()
- [src/addon/downloader.hpp:19-162]()
- [src/supertux/menu/addon_menu.cpp:1-193]()
- [src/supertux/menu/addon_menu.hpp:24-53]()
- [src/supertux/menu/addon_preview_menu.cpp:1-219]()
- [src/supertux/menu/menu_storage.cpp:1-212]()
- [src/util/file_system.cpp:1-267]()

---

# Page: AddonManager & Repository

# AddonManager & Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/addon/addon.cpp
- src/addon/addon.hpp
- src/addon/addon_manager.cpp
- src/addon/addon_manager.hpp
- src/addon/downloader.cpp
- src/addon/downloader.hpp
- src/supertux/menu/addon_browse_menu.cpp
- src/supertux/menu/addon_browse_menu.hpp
- src/supertux/menu/addon_menu.cpp
- src/supertux/menu/addon_menu.hpp
- src/supertux/menu/addon_preview_menu.cpp
- src/supertux/menu/addon_preview_menu.hpp
- src/supertux/menu/menu_storage.cpp
- src/supertux/menu/menu_storage.hpp
- src/util/file_system.cpp
- src/util/file_system.hpp

</details>



This page documents the implementation of the SuperTux add-on management system, focusing on the `AddonManager` class and its interaction with the add-on repository. It covers add-on metadata handling, index management, the lifecycle of installing/uninstalling add-ons, and the GUI menus related to add-ons within the game.

---

## Purpose and Scope

SuperTux's add-on system enables users to extend or modify the game experience dynamically by installing additional content such as levels, worlds, language packs, or resource packs. The core responsibilities of this subsystem include:

- Managing add-on metadata and indexing which add-ons are installed locally and which are available remotely via a repository.
- Providing functionality to install and uninstall add-ons, handle dependencies, and maintain the enabled/disabled state of add-ons.
- Integrating with the game's menu system to allow users to browse, preview, and manage add-ons interactively.

This page provides a detailed technical overview of the implementation, class responsibilities, data flow, and key functions involved in these tasks.

---

## 1. Core Classes and Data Structures

### 1.1 `Addon`

The `Addon` class encapsulates metadata about a single add-on. Its key data members and responsibilities include:

- Identification and metadata:
  - `m_id` (string): Unique identifier for the add-on.
  - `m_version` (int): Add-on version number.
  - `m_type` (enum `Addon::Type`): Type of add-on (e.g., `WORLD`, `WORLDMAP`, `LANGUAGEPACK`, `RESOURCEPACK`, `ADDON`).
  - `m_title`, `m_author`, `m_license`, `m_description`, `m_url`: Descriptive metadata for display and information.
  - `m_md5`: Checksum of the add-on archive for integrity and version comparison.
  - `m_screenshots_base_url` & `m_screenshots`: URLs for add-on screenshot previews.
  - `m_dependencies`: List of other add-on IDs required by this add-on.

- Installation status info:
  - `m_install_filename`: The physical filename where the add-on archive is installed.
  - `m_enabled`: Whether the add-on is currently enabled in the game.

- Parsing:
  The static factory methods `parse(const ReaderMapping&)` and `parse(const std::string&)` read add-on info from S-expression files (`.nfo`) and populate an `Addon` instance accordingly.
  
- Utility methods:
  - `is_levelset()`: Returns true if the add-on is a world, worldmap, or levelset type.
  - `overrides_data()`: Returns true if the add-on is a resource pack, which overrides game data.
  - `requires_restart()`: Returns true if the add-on is a language pack (requires game restart upon enablement).

[More details on Addon in `src/addon/addon.hpp:26-121` and `src/addon/addon.cpp:124-258`]

---

### 1.2 `AddonManager`

`AddonManager` is the central class managing the lifecycle and state of add-ons:

- **Data members:**
  - `m_addon_directory`: Filesystem directory where add-ons are stored.
  - `m_cache_directory`: Subdirectory for caching downloaded data like screenshots.
  - `m_repository_url`: URL of the remote add-on repository index file.
  - `m_addon_config`: Reference to the configuration vector tracking add-ons enabled by the user.
  - `m_installed_addons` and `m_repository_addons`: Maps of add-on IDs to `Addon` objects for locally installed and remotely available add-ons.
  - `m_downloader`: Object responsible for network downloading of add-ons and repository data.
  - `m_transfer_statuses`: Tracks current ongoing network transfers.

- **Construction & Initialization:**
  - On initialization, the add-on directory is created if necessary.
  - Calls `add_installed_addons()` internally to scan and load installed add-ons.
  - Reads local repository info file (`/addons/repository.nfo`) to populate available repository add-ons if present.
  - Can override the repository URL if configured.
  - Prepares the cache directory, clearing cached files if necessary.
  - Enables add-ons marked as enabled in config.

- **Functionality:**
  - Add-on enumeration:
    - `get_installed_addons()`
    - `get_repository_addons()`
  - Accessors for individual add-ons by ID:
    - `get_installed_addon(const AddonId&)`
    - `get_repository_addon(const AddonId&)`
  - Add-on installation and uninstallation:
    - `install_addon(const AddonId&)`
    - `uninstall_addon(const AddonId&)`
    - `install_addon_from_local_file(const std::string&)`
  - Handling dependencies with recursive installation requests.
  - Enabling and disabling add-ons, including handling special legacy add-ons.
  - Managing add-on updates by comparing MD5 checksums and versions versus the repository.
  - Downloading add-on screenshots and managing their cache.
  - Integrating with the networking downloader to request online repository updates or add-on fetches.

- **Private helpers:**
  - `add_installed_addons()`: Scans the add-on directory for installed archives.
  - `parse_addon_infos(const std::string&)`: Parses an `.nfo` metadata file with add-on information.
  - MD5 calculation for archives and files through `md5_from_file()` and `md5_from_archive()`.
  - Registering add-on directories for translations to affect dictionary loading.

[Full `AddonManager` definition and implementation spans `src/addon/addon_manager.hpp:34-117` and `src/addon/addon_manager.cpp:1-221` (partial shown)]

---

## 2. Add-on Metadata and Index Handling

- Add-on metadata is primarily stored in `.nfo` files, following S-expression syntax.
- The local repository index file `addons/repository.nfo` is read and parsed on startup to populate the repository add-on map.
- Each add-on's metadata includes user-displayable fields and information to check compatibility and versioning.
- Parsing happens via `Addon::parse()` methods, which rely on `util::ReaderMapping` and related classes.
- The manager maintains two maps:
  - `m_installed_addons`: Add-ons currently installed locally on the user's device.
  - `m_repository_addons`: Add-ons listed in the remote repository index.

- The MD5 checksum is essential for detecting whether an add-on has changed and if updates are available by comparing installed add-ons against repo entries.

---

## 3. Add-on Install / Uninstall Lifecycle

### Installation

- Triggered via:
  - `install_addon(const AddonId&)`
  - `request_install_addon(const AddonId&)` (returns a `TransferStatusListPtr` for async download)
  - `install_addon_from_local_file(const std::string&)`

- Installation steps:
  1. Download add-on archive from the repository (if not local).
  2. Verify integrity via MD5.
  3. Extract and place the archive in the add-on directory.
  4. Register the add-on in `m_installed_addons`.
  5. Enable the add-on if necessary.
  6. Install dependencies recursively with proper callback chaining.

- Use of `TransferStatusList` and `Downloader` classes allows asynchronous download with progress tracking and error handling.

### Uninstallation

- Triggered via `uninstall_addon(const AddonId&)`.
- The add-on archive file is removed from disk.
- The add-on is removed from `m_installed_addons`.
- The game's data is updated accordingly to reflect the removal, disabling the add-on.

---

## 4. Integration With Menus

Several menu classes enable user interaction with the add-on system:

### 4.1 `AddonMenu`

- Displays installed add-ons with update status.
- Class members:
  - `m_installed_addons`: Vector of installed add-on IDs.
  - `m_addons_enabled`: Array indicating enabled/disabled status per installed add-on.
  - `m_langpacks_only`: Filter to show only language packs or all add-ons.

- Key features:
  - Dynamically rebuilds menu content to show installed add-ons and highlights which have available updates by comparing local and repository MD5 versions.
  - Provides menu actions for:
    - Checking updates online.
    - Browsing the online add-on catalog.
    - Installing add-ons from file.
    - Enabling/disabling add-ons, installing updates, uninstalling, etc.
  - Provides appropriate menu entries for update actions or offline states.

[Implementation details in `src/supertux/menu/addon_menu.cpp:44-193` and its header `addon_menu.hpp`]

### 4.2 `AddonPreviewMenu`

- Displays detailed info about a single add-on, either installed or from the repository.
- Shows author, type, license, dependencies, description, screenshots.
- Supports actions to install, update, enable/disable, and uninstall.
- Uses the `AddonManager` to fetch details and perform operations.

[Implementation in `src/supertux/menu/addon_preview_menu.cpp`]

### 4.3 MenuStorage

- Registers add-on related menus (`ADDON_MENU`, `LANGPACK_MENU`).
- Provides factory method `create()` to instantiate menus based on enum identifiers.

---

## 5. Data Flow Summary

```mermaid
flowchart LR
  subgraph System["SuperTux Add-on System"]
    AM[AddonManager]
    DL[Downloader]
    REPO["Remote Repository (index-0_7.nfo)"]
    FS[Add-on Directory + Cache]
    MENU[Addon Menus]
    ADDON[Addon Metadata (.nfo)]

    REPO -- downloads --> AM
    AM -- loads/updates --> ADDON
    AM -- scans files --> FS
    AM -- downloads add-on files --> DL
    DL -- async download results --> AM
    AM -- provides add-on info --> MENU
    MENU -- user commands --> AM
  end
```

---

## 6. Key Functions and Methods Overview

| Function/Method                      | Description                                        | Location                                      |
|------------------------------------|--------------------------------------------------|-----------------------------------------------|
| `Addon::parse()`                   | Parses add-on metadata from `.nfo` file/S-expression | `src/addon/addon.cpp:124-192`                 |
| `AddonManager::AddonManager()`     | Constructor initializes state, loads installed add-ons, and repository index | `src/addon/addon_manager.cpp:144-217`         |
| `AddonManager::add_installed_addons()` | Scans add-on directory and adds installed add-ons | `src/addon/addon_manager.cpp` (not shown fully) |
| `AddonManager::get_installed_addon()`  | Returns installed add-on by ID                    | `src/addon/addon_manager.cpp:85-99`          |
| `AddonManager::get_repository_addon()` | Returns repository add-on by ID                   | `src/addon/addon_manager.cpp:85-99`          |
| `AddonManager::install_addon()`    | Installs add-on (local or download), handles dependencies | `src/addon/addon_manager.cpp` (not shown fully) |
| `AddonManager::uninstall_addon()`  | Uninstalls the given add-on                       | `src/addon/addon_manager.cpp` (not shown fully) |
| `AddonManager::enable_addon()`     | Enables a given add-on instance                    | `src/addon/addon_manager.cpp` (partial shown)|
| `AddonMenu::rebuild_menu()`        | Rebuilds the add-on menu showing installed add-ons and updates | `src/supertux/menu/addon_menu.cpp:67-168`    |
| `AddonMenu::menu_action()`         | Handles user interaction with add-on menu items  | `src/supertux/menu/addon_menu.cpp:170-193`   |

---

## 7. Add-on ID and Metadata Handling

The add-on ID system is strict to ensure safe lookup and consistent handling:

- IDs must contain only the characters in the set "-_0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz".
- Add-on types are enumerated and translated for display purposes.
- The menu strings that display add-on info use a utility to format text like `"Levelset "AddonName" by "Author""`.

```mermaid
graph LR
  A[User selects Addon from Menu] --> B{AddonManager}
  B --> C[get_installed_addon(id)]
  B --> D[get_repository_addon(id)]
  C --> E[Addon Object]
  D --> E
  E --> F{Metadata}
  F --> G["Title, Author, Version"]
  F --> H["Dependencies List"]
  F --> I["Screenshots URLs"]
```

Sources: `src/addon/addon.hpp:26-128`, `src/addon/addon.cpp:124-258`, `src/supertux/menu/addon_menu.cpp:44-193`

---

## 8. Addon Menus and User Interaction

User manages add-ons using:

- **AddonMenu** — Lists installed add-ons with status, highlights available updates.
- **AddonPreviewMenu** — Shows detailed info, allows installation, update, enable/disable.
- **AddonBrowseMenu** (not covered fully here) — Allows browsing the online repository catalog.

Menu identifiers and construction are defined in `MenuStorage`, providing integration points into the general menu system.

```mermaid
graph TD
  MenuStorage -->|MenuId::ADDON_MENU| AddonMenu
  AddonMenu --> AddonManager
  AddonMenu -->|Show details| AddonPreviewMenu
  AddonPreviewMenu --> AddonManager
  AddonManager --> Downloader
  Downloader -->|Download from repository| RemoteRepository
```

Sources: `src/supertux/menu/addon_menu.cpp:44-193`, `src/supertux/menu/menu_storage.cpp:31-211`

---

## 9. AddonManager and Downloader Interaction

The downloading of add-ons and repository data is managed asynchronously via the `Downloader` class, with `TransferStatus` and `TransferStatusList` to track individual and batch downloads.

- Downloads are initiated by the `AddonManager` for fetching add-ons or screenshots.
- Status callbacks allow UI menus to update progress and respond to completion or errors.
- Downloader uses libcurl when networking is enabled, or emscripten networking on web builds.

```mermaid
sequenceDiagram
  participant Menu as AddonMenu
  participant AM as AddonManager
  participant DL as Downloader
  participant Repo as Repository Server

  Menu->>AM: request_install_addon(addon_id)
  AM->>DL: request_download(RepositoryURL/addon_id.zip)
  DL->>Repo: GET addon zip file
  Repo-->>DL: send zip file
  DL-->>AM: download complete status
  AM->>AM: verify and install addon
  AM-->>Menu: update menu state
```

Sources: `src/addon/addon_manager.cpp:41-142`, `src/addon/downloader.cpp:1-273`, `src/addon/downloader.hpp:34-163`

---

## 10. Summary

The SuperTux add-on system is a robust feature enabling dynamic content extension through:

- Well-defined add-on metadata with parsing and validation.
- A centralized `AddonManager` coordinating add-on lifecycle, installation, enabling, and repository syncing.
- Integration with asynchronous download management to fetch remote data.
- User-facing GUI menus allowing browsing, installation, update checking, enabling/disabling, and uninstallation.
- Careful handling of add-on dependencies and user configuration persistence.

This design ensures a smooth user experience extends SuperTux’s gameplay while maintaining integrity and consistency of game data.

---

# References

- `src/addon/addon_manager.cpp:1-221`  
- `src/addon/addon_manager.hpp:34-117`  
- `src/addon/addon.cpp:124-258`  
- `src/addon/addon.hpp:26-128`  
- `src/supertux/menu/addon_menu.cpp:44-193`  
- `src/supertux/menu/addon_menu.hpp:24-54`  
- `src/supertux/menu/addon_preview_menu.cpp:1-219`  
- `src/supertux/menu/menu_storage.cpp:31-211`  
- `src/addon/downloader.cpp:1-273`  
- `src/addon/downloader.hpp:34-163`  
- `src/util/file_system.cpp:59-224`

---

# Page: Downloader & Networking

# 9.2 Downloader & Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/textscroller.png
- src/addon/addon.cpp
- src/addon/addon.hpp
- src/addon/addon_manager.cpp
- src/addon/addon_manager.hpp
- src/addon/downloader.cpp
- src/addon/downloader.hpp
- src/collision/collision_movement_manager.cpp
- src/gui/dialog.cpp
- src/gui/dialog.hpp
- src/gui/item_hl.cpp
- src/gui/menu_manager.cpp
- src/gui/menu_manager.hpp
- src/object/textscroller.cpp
- src/object/textscroller.hpp
- src/sdk/discord.cpp
- src/sdk/discord.hpp
- src/sdk/integration.cpp
- src/sdk/integration.hpp
- src/supertux/colorscheme.cpp
- src/supertux/colorscheme.hpp
- src/supertux/menu/addon_browse_menu.cpp
- src/supertux/menu/addon_browse_menu.hpp
- src/supertux/menu/addon_menu.cpp
- src/supertux/menu/addon_menu.hpp
- src/supertux/menu/addon_preview_menu.cpp
- src/supertux/menu/addon_preview_menu.hpp
- src/supertux/menu/contrib_levelset_menu.cpp
- src/supertux/menu/custom_menu_menu.cpp
- src/supertux/menu/download_dialog.cpp
- src/supertux/menu/download_dialog.hpp
- src/supertux/menu/integrations_menu.cpp
- src/supertux/menu/integrations_menu.hpp
- src/supertux/menu/menu_storage.cpp
- src/supertux/menu/menu_storage.hpp
- src/supertux/textscroller_screen.cpp
- src/supertux/textscroller_screen.hpp
- src/util/file_system.cpp
- src/util/file_system.hpp

</details>



This section delves into the implementation details of the SuperTux game's downloader and networking subsystems. It explains how the game uses the libcurl library to perform HTTP transfers, including download status tracking and integration with the graphical user interface for download dialogs. Additionally, it covers the incorporation of SDK integrations such as Discord for networking-related features. This page focuses on key classes, their data flows, and the interplay between menus, dialogs, and the downloader for add-on management and network operations.

---

## 9.2.1 Overview

SuperTux’s networking and downloading features are primarily concentrated around the handling of add-ons and game content retrieval from online repositories. The networking subsystem relies on:

- **libcurl**: Used for HTTP(S) transfers.
- **PHYSFS (PhysicsFS)**: The virtual filesystem used to manage file access, including downloads into a cache.
- **Downloader**: A class encapsulating download request management, transfers, and callbacks.
- **TransferStatus & TransferStatusList**: These track per-download progress and aggregate statuses for multiple simultaneous downloads.
- **Dialog system**: GUI dialogs are used to report download progress, errors, and user choices during network operations.
- **Menu integration**: Menus manage user interaction and trigger downloader operations.
- **SDK integration (Discord)**: Used for potential networking enhancements (covered briefly).

This subsystem enables add-ons to be checked, installed, updated, and managed while providing real-time feedback and error handling within the game GUI.

---

## 9.2.2 Downloader: Design and Implementation

### Core Classes

- **Downloader**  
  The Downloader class is the core manager for HTTP transfers. It abstracts interaction with libcurl CURL easy handles and manages multiple concurrent transfers, updating their progress and handling completion or errors.

- **Transfer**  
  A Transfer is associated with a specific download URL and a CURL handle. It performs data reception either to memory (string accumulation) or directly to a PHYSFS file handle for storing downloaded data.

- **TransferStatus**  
  Encapsulates the status of an individual transfer: bytes downloaded, total size, upload progress, errors, and associated callbacks.

- **TransferStatusList**  
  Maintains a collection of TransferStatus instances, used when multiple downloads are requested simultaneously (e.g., installing an add-on with dependencies). Handles callbacks when all transfers complete or when errors occur.

### Data Flow in Downloader

1. **Requesting a download**: The client (e.g., AddonManager) requests a download by providing a URL to the Downloader, which creates a `Transfer` object, initializes a curl handle, and associates a `TransferStatus`.

2. **Performing downloads**: Transfers are performed asynchronously or in the main loop, with progress updates being captured and stored within the `TransferStatus`.

3. **Writing received data**: For downloads to disk, a custom curl write callback (`my_curl_physfs_write`) writes data into a PHYSFS_file. For string downloads (e.g., fetching repository metadata), another callback (`my_curl_string_append`) accumulates data into a std::string.

4. **Status update and completion**: Progress counters (`dltotal`, `dlnow`) are updated per-transfer. Upon completion or failure, callbacks in `TransferStatusList` are invoked.

5. **Abort and retry**: Downloads can be aborted via the TransferStatus interface.

### Key Functions and Callbacks

- `my_curl_string_append` (libcurl write callback)  
  Appends received data to a `std::string` in memory, used for metadata downloads.

- `my_curl_physfs_write` (libcurl write callback)  
  Writes received data chunks directly to a PHYSFS_file on disk.

- `TransferStatus::abort()`  
  Allows cancellation of an ongoing download.

- `TransferStatusList::on_transfer_complete()`  
  Invoked when individual transfers finish; tracks overall success or failure and calls registered completion callbacks.

---

## 9.2.3 Add-on Downloading & Repository Checks

The **AddonManager** coordinates add-on installation, update checking, and downloading using the Downloader subsystem.

### AddonManager’s Networking Usage

- **Managing add-ons** involves querying an online repository (`m_repository_url`), downloading add-ons and their screenshots into cache directories.

- **Triggering Downloads**:  
  AddonManager uses `request_install_addon()` and related functions to enqueue downloads, each tracked via `TransferStatusListPtr`.

- **Transfer and Status Tracking**:  
  AddonManager keeps aggregated transfer statuses (`m_transfer_statuses`) and listens for completion or failure.

- **Cache Management**:  
  Ensures local cache directories exist for storing downloaded files.

### Repository Update Checks

- The repository `.nfo` metadata file is retrieved and parsed to discover available add-ons.

- The add-on list fetched is compared against installed add-on md5sums and versions to detect updates.

- Updates are reflected in GUI through AddonMenus.

---

## 9.2.4 GUI Integration: Download Dialog & Menus

### Download Dialog

- The **DownloadDialog** GUI component displays download progress to users and allows cancellation.

- It interfaces directly with `TransferStatus` and `TransferStatusList` objects to show accurate real-time transfer statistics (bytes downloaded, totals, speed, errors).

### Menu Manager and Addon Menus

- **MenuManager** handles the GUI state machine of menus and dialogs, managing dialog popups for downloads.

- The **AddonMenu** displays installed and available add-ons, checking via AddonManager for updates, and triggers downloads through menu actions.

- Menu actions like "Check for updates," "Browse Add-ons," and "Install from file" hook into downloader requests, showing download progress dialogs accordingly.

---

## 9.2.5 SDK Integrations (Discord)

- The networking subsystem also integrates external SDKs, notably Discord, facilitated through wrappers in `src/sdk/discord.cpp` and `src/sdk/integration.cpp`.

- These integrations may enrich multiplayer matchmaking, presence, or other social features. They reside as background services potentially interacting with the downloader for relevant networking functionality.

---

## 9.2.6 Architecture Diagrams

### System Overview: Downloader & Addon Management Components

```mermaid
graph TD
  Downloader["Downloader (libcurl)"]
  Transfer["Transfer (per download)"]
  TransferStatus["TransferStatus"]
  TransferStatusList["TransferStatusList"]
  AddonManager["AddonManager"]
  AddonMenu["AddonMenu (GUI)"]
  DownloadDialog["DownloadDialog (GUI)"]
  MenuManager["MenuManager"]
  DiscordSDK["Discord SDK Integration"]
  
  AddonManager --> Downloader
  Downloader --> Transfer
  Transfer --> TransferStatus
  TransferStatusList --> TransferStatus
  AddonManager --> TransferStatusList
  AddonMenu --> AddonManager
  AddonMenu --> MenuManager
  MenuManager --> DownloadDialog
  DownloadDialog --> TransferStatusList
  AddonManager --> DiscordSDK
```

### Data Flow for Add-on Download Request

```mermaid
sequenceDiagram
  participant GUI as AddonMenu/MenuManager
  participant AM as AddonManager
  participant DL as Downloader
  participant TS as TransferStatusList
  participant TSing as TransferStatus
  participant PHYSFS as PHYSFS (Virtual FS)

  GUI->>AM: request_install_addon(addon_id)
  AM->>DL: enqueue download requests
  DL->>TS: create TransferStatusList
  TS->>TSing: create TransferStatus per URL
  DL->>PHYSFS: open file to write
  DL->>libcurl: perform download with callbacks
  libcurl->>DL: write data (callback)
  DL->>PHYSFS: write bytes to file
  DL->>TSing: update bytes downloaded
  DL->>TS: on_transfer_complete callback
  TS->>AM: notify download completion
  AM->>GUI: update add-on list & menu
  GUI->>MenuManager: show DownloadDialog (progress)
```

---

## 9.2.7 Detailed Class and Function Remarks

### `addon/downloader.cpp`

- **`Transfer` class (lines 237- [src/addon/downloader.cpp:237-273]())**  
  Manages a single libcurl transfer session. Sets up CURL easy handle with URL, user-agent `"SuperTux/" PACKAGE_VERSION " libcURL"`. Uses callbacks for download data writing and progress updates.

- **Callbacks**  
  - `my_curl_string_append()` appends downloaded data to string buffers (line 45-52).  
  - `my_curl_physfs_write()` writes data directly to PHYSFS files during downloads (lines 55-68).

- **`TransferStatus` and `TransferStatusList` (lines 73-234)**  
  - Provides abstraction for individual and grouped download progress tracking.  
  - Supports aborting transfers and registering callbacks on completion or error.

- **Flow on transfer completion**: `TransferStatusList::on_transfer_complete()` (lines 157-199) calls registered callbacks for success/failure and resets the state.

---

### `addon/addon_manager.cpp` and `addon_manager.hpp`

- Manages the lifecycle of add-ons including downloading from repository, installation cache maintenance, enabling/disabling add-ons, and update checks.

- Holds `Downloader m_downloader` instance used for all online transfer activities.

- Loads add-on metadata from online `.nfo` files.

- Maintains two maps:
  - `m_installed_addons` — currently installed add-ons.
  - `m_repository_addons` — add-ons available in the online repository.

- Methods related to networking:
  - `check_online()` and `request_check_online()`: Check for repository updates.  
  - `request_install_addon(const AddonId& addon_id)`: Request downloads for a particular add-on.  
  - `request_download_addon_screenshots()`: Download add-on screenshots.  
  - Uses `TransferStatusList` to track multiple concurrent downloads.

---

### GUI and Menu Layer

- **AddonMenu [src/supertux/menu/addon_menu.cpp]** presents the add-on list and update status to the user.

- Menu item selection triggers downloader operations and shows progress dialogs.

- **MenuManager** manages active menus and dialogs including download dialogs, handling user input & drawing.

- Dialogs such as **DownloadDialog** use `TransferStatusList` to display real-time download stats and provide abort options.

---

## 9.2.8 Summary

The Downloader and Networking subsystem in SuperTux is built on libcurl and PHYSFS for robust, cross-platform HTTP downloads and local file management. It provides extensive tracking and management of transfer progress via `TransferStatus` and `TransferStatusList` classes.

Integration with add-on management and GUI menus allows seamless browsing, installation, and updating of add-ons with live progress feedback to the player. The architecture is designed to handle multiple concurrent downloads while ensuring that errors and cancellations are gracefully handled.

Additionally, SDK integrations like Discord are also tied into the networking framework to augment multiplayer and social features.

---

# References to Code

- AddonManager and AddonManager.hpp: [src/addon/addon_manager.cpp:1-221](), [src/addon/addon_manager.hpp:1-117]()
- AddonMenu: [src/supertux/menu/addon_menu.cpp:1-193]()
- Downloader and TransferStatus: [src/addon/downloader.cpp:1-273]()
- FileSystem utilities (used by downloader for local file operations): [src/util/file_system.cpp:1-267]()
- MenuManager (manages menus and dialogs including download dialogs): [src/gui/menu_manager.cpp:1-235](), [src/gui/menu_manager.hpp:1-126]()
- MenuStorage (factory for menus like AddonMenu): [src/supertux/menu/menu_storage.cpp:1-212]()
- Addon parsing (metadata handling for downloads): [src/addon/addon.cpp:1-257]()

---

This completes the full technical documentation for SuperTux's Downloader & Networking subsystem.

---

# Page: Localization & Assets

# Localization & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/AUTHORS
- data/credits.stxt
- data/levels/bonus1/messages.pot
- data/levels/misc/messages.pot
- data/levels/revenge_in_redmond/messages.pot
- data/levels/world1/messages.pot
- data/levels/world2/messages.pot
- data/levels/world3/messages.pot
- data/levels/world4/messages.pot
- data/locale/messages.pot
- data/music/antarctic/cavetheme.music
- data/music/antarctic/cavetheme.ogg
- data/music/antarctic/cavetheme_alt.music
- data/music/antarctic/cavetheme_alt.ogg
- data/music/antarctic/crystalmine_intro.music
- data/music/antarctic/crystalmine_intro.ogg
- data/music/antarctic/crystalmine_main.music
- data/music/antarctic/crystalmine_main.ogg
- data/music/antarctic/midday.music
- data/music/antarctic/midday.ogg
- data/music/antarctic/midday_alt.music
- data/music/antarctic/skylevel.music
- data/music/antarctic/skylevel.ogg
- data/music/antarctic/sunset.ogg
- data/music/antarctic/underwater.music
- data/music/antarctic/worldmap_ice.ogg

</details>



## Purpose and Scope

The Localization & Assets subsystem manages all externalized content required by SuperTux, separating translatable text strings and game data assets from hardcoded source logic. Localization relies on `gettext`-compatible standards handled through template and portable object files (`.pot`/`.po`), integrated at runtime via `tinygettext`. Game data assets—ranging from levels (`.stl`), worldmaps (`.stwm`), and sprites (`.sprite`) to music playlists (`.music`) and textual documents like credits (`.stxt`)—reside entirely within the `data/` directory tree and are parsed using custom S-expression reader stacks.

As a parent page, this document provides a high-level architectural overview of translation workflows and asset inventories. For deep implementation details, refer to the respective child pages:
- [Translation Workflow](#10.1)
- [Game Data & Asset Formats](#10.2)

Sources: `data/locale/messages.pot` [data/locale/messages.pot:1-65](), `data/credits.stxt` [data/credits.stxt:1-5]()

---

## 10.1. Translation Workflow

Localization in SuperTux permits translating user-facing strings, level dialogue, menus, and credits into multiple languages without modifying core engine binaries. String extraction tools parse source files and asset files (such as `.stxt` and level files) to generate standard `.pot` template files. Translators provide target translations via `.po` files, which are compiled or loaded at runtime using `tinygettext`. Continuous Integration (CI) pipelines automate string extraction and verification to prevent missing translation keys.

For detailed information on scripts like `makepot.sh` and `extract_strings.py`, gettext integrations, and CI localization jobs, see [Translation Workflow](#10.1).

```mermaid
title "TranslationPipeline"
graph TD
  SourceCode["C++ Files / .stxt / Levels"] --> ExtractScript["extract_strings.py / makepot.sh"]
  ExtractScript --> PotFile["data/locale/messages.pot"]
  PotFile --> PoFiles["Language .po Files"]
  PoFiles --> TinyGetText["tinygettext Engine"]
  TinyGetText --> Runtime["SuperTux Runtime UI"]
```

Sources: `data/locale/messages.pot` [data/locale/messages.pot:1-65](), `data/credits.stxt` [data/credits.stxt:1-12]()

---

## 10.2. Game Data & Asset Formats

All non-code game data resides under the `data/` directory and utilizes custom S-expression-based file formats or standard media codecs. This includes level layouts (`.stl`), worldmaps (`.stwm`), configuration text structures (`.stxt`), music descriptors (`.music`), and visual assets. For instance, credits are stored as structured text elements interpreted by the engine text renderer [data/credits.stxt:1-12](), while music tracks are paired with metadata files specifying loop points and author attributions [data/music/antarctic/skylevel.music:1-7]().

For a complete inventory of assets, custom file format grammars (`.sprite`, `.strf`, `.satc`, etc.), and licensing attribution details, see [Game Data & Asset Formats](#10.2).

```mermaid
title "AssetManagementSystem"
graph TD
  DataRoot["data/ Directory"] --> Credits["data/credits.stxt"]
  DataRoot --> MusicTracks["data/music/*.music"]
  DataRoot --> Levels["data/levels/**/*.stl"]
  Credits --> SExprParser["Reader / S-Expression Parser"]
  MusicTracks --> SExprParser
  Levels --> SExprParser
  SExprParser --> GameEngine["SuperTux Runtime Systems"]
```

Sources: `data/credits.stxt` [data/credits.stxt:1-15](), `data/music/antarctic/skylevel.music` [data/music/antarctic/skylevel.music:1-7](), `data/AUTHORS` [data/AUTHORS:1-10]()

---

# Page: Translation Workflow

# Translation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/flatpak.yml
- .gitignore
- .gitmodules
- data/levels/bonus1/da.po
- data/levels/bonus1/hu.po
- data/levels/bonus1/messages.pot
- data/levels/bonus1/sv.po
- data/levels/bonus1/zh_CN.po
- data/levels/misc/messages.pot
- data/levels/revenge_in_redmond/et.po
- data/levels/revenge_in_redmond/fi.po
- data/levels/revenge_in_redmond/ko.po
- data/levels/revenge_in_redmond/messages.pot
- data/levels/world1/ar.po
- data/levels/world1/ca.po
- data/levels/world1/da.po
- data/levels/world1/de.po
- data/levels/world1/es.po
- data/levels/world1/et.po
- data/levels/world1/fi.po
- data/levels/world1/fr.po
- data/levels/world1/hu.po
- data/levels/world1/it.po
- data/levels/world1/ko.po
- data/levels/world1/messages.pot
- data/levels/world1/nb.po
- data/levels/world1/nn.po
- data/levels/world1/ro.po
- data/levels/world1/sl.po
- data/levels/world1/sv.po
- data/levels/world1/zh_CN.po
- data/levels/world2/ar.po
- data/levels/world2/da.po
- data/levels/world2/de.po
- data/levels/world2/fi.po
- data/levels/world2/fr.po
- data/levels/world2/hu.po
- data/levels/world2/ko.po
- data/levels/world2/messages.pot
- data/levels/world2/nn.po
- data/levels/world2/sv.po
- data/levels/world2/zh_CN.po
- data/levels/world3/messages.pot
- data/levels/world4/messages.pot
- data/locale/bg.po
- data/locale/ca.po
- data/locale/cs.po
- data/locale/da.po
- data/locale/de.po
- data/locale/es.po
- data/locale/et.po
- data/locale/fi.po
- data/locale/fr.po
- data/locale/hu.po
- data/locale/it.po
- data/locale/ko.po
- data/locale/lt.po
- data/locale/messages.pot
- data/locale/nl.po
- data/locale/nn.po
- data/locale/pl.po
- data/locale/pt.po
- data/locale/pt_BR.po
- data/locale/ru.po
- data/locale/sl.po
- data/locale/sv.po
- data/locale/zh_CN.po
- mk/cmake/SuperTux/Emscripten.cmake
- mk/emscripten/AL/al.h
- mk/emscripten/AL/alc.h
- mk/flatpak/gen_flatpaks.sh
- mk/flatpak/org.supertux.template.yml.in
- src/squirrel/supertux_api.cpp
- src/util/reader.cpp
- src/util/reader.hpp

</details>



## Overview and Scope

The SuperTux localization system enables the game to support multiple natural languages across its user interface, level descriptions, credits, and interactive content. SuperTux relies on standard `gettext` paradigms implemented via `tinygettext` for runtime string lookup and translation catalogs. 

This page details the underlying architecture of translation files (`.pot` and `.po`), string extraction mechanisms (`makepot.sh`, `extract_strings.py`), code integration (`[src/object/music_object.hpp:41](), [src/supertux/menu/options_menu.cpp:161]()`), and automated CI localization synchronization.

Sources: [data/locale/messages.pot:1-65](), [data/locale/de.po:1-41]()

---

## Localization Architecture & Data Flow

SuperTux bridges compiled source code entities, level description files (`.stl`, `.stwm`), and UI definitions with natural language translation catalogs through standard template files.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A[src/supertux/menu/options_menu.cpp] -->|i18n macro| C(Source Strings)
        B[data/credits.stxt] -->|Text Assets| C
        L[data/levels/world1/info] -->|Level Data| C
    end

    subgraph "Extraction Tools"
        C -->|makepot.sh / extract_strings.py| D[data/locale/messages.pot]
        C -->|Extraction Pipeline| E[World .pot Files]
    end

    subgraph "Natural Language Space"
        D -->|Translation Platform| F[data/locale/de.po]
        D -->|Translation Platform| G[data/locale/cs.po]
        D -->|Translation Platform| H[data/locale/pt.po]
    end

    subgraph "Runtime Engine"
        F -->|tinygettext Catalog| I[SuperTux Runtime VM]
        G -->|tinygettext Catalog| I
        H -->|tinygettext Catalog| I
    end
```
Sources: [data/locale/messages.pot:1-65](), [data/locale/de.po:42-110]()

---

## Template (.pot) and Catalog (.po) Files

SuperTux uses `.pot` (Portable Object Template) files as master schemas containing untranslated message identifiers (`msgid`), paired with file path references pointing to source files and assets.

### File Structure
* **`messages.pot`**: The central localization template aggregating user interface strings, menu items, credits, and converter descriptions [data/locale/messages.pot:1-65]().
* **World-specific `.pot` files**: Located within world directories (e.g., `data/levels/world2/messages.pot`), these isolate level titles, cutscene scripts, and interactive text specific to individual level packs [data/levels/world2/messages.pot:20-40]().
* **Translation Catalogs (`.po`)**: Language-specific files (e.g., `data/locale/de.po` for German, `data/locale/cs.po` for Czech, `data/locale/pt.po` for Portuguese) provide the localized string translations (`msgstr`) [data/locale/de.po:42-50](), [data/locale/cs.po:32-40](), [data/locale/pt.po:43-52]().

```mermaid
graph LR
    subgraph "Template Definition"
        P1["data/locale/messages.pot"] -->|Defines msgid| P2["msgid \"Music\""]
    end
    subgraph "Catalog Mapping"
        P2 -->|Implemented in de.po| P3["msgstr \"Musik\""]
        P2 -->|Implemented in cs.po| P4["msgstr \"Hudba\""]
        P2 -->|Implemented in pt.po| P5["msgstr \"Música\""]
    end
```
Sources: [data/locale/messages.pot:104-107](), [data/locale/de.po:80-83](), [data/locale/cs.po:70-73](), [data/locale/pt.po:81-84]()

---

## Extraction Tools and Scripts

String extraction is handled by shell utilities and Python scripts that scan source code files, configuration schemas, and S-expression assets for translatable strings.

* **`makepot.sh`**: The top-level automation script that orchestrates the recreation of `.pot` templates across the repository. It invokes specialized text extraction tools over C++ source files, script blocks, and level components.
* **`extract_strings.py`**: A helper script utilized in the extraction pipeline to parse custom asset formats (such as `.stxt` credits, `.stl` levels, and `.stwm` worldmaps) and output standard gettext-compatible entries complete with correct file line references (`#: data/credits.stxt:11`) [data/locale/messages.pot:66-68]().

```mermaid
graph TD
    subgraph "Extraction Pipeline"
        S1[Source Files C++] -->|Scan i18n blocks| T1(makepot.sh)
        S2[Asset Files stxt/stl] -->|Parse tags| T2(extract_strings.py)
        T1 --> O[data/locale/messages.pot]
        T2 --> O
    end
```
Sources: [data/locale/messages.pot:66-68](), [data/locale/de.po:42-44]()

---

## Runtime Integration: gettext & tinygettext

At runtime, SuperTux does not link directly against standard system `gettext` for all platforms (ensuring cross-platform portability across Windows, Linux, Android, and macOS). Instead, it embeds `tinygettext`, a lightweight C++ library designed to parse compiled `.mo` binary catalogs or load `.po` text catalogs directly via the PhysFS virtual filesystem.

* **Catalog Loading**: The engine initializes `tinygettext::DictionaryManager` during startup, loading appropriate language files based on user configuration.
* **String Lookup**: Translatable strings throughout UI elements, such as options menus (`[src/supertux/menu/options_menu.cpp:161]()`) and sound object definitions (`[src/object/sound_object.hpp:40]()`), are wrapped to query the active dictionary context.

Sources: [data/locale/messages.pot:104-113](), [data/locale/de.po:80-89]()

---

## CI Translation Jobs and Synchronization

Localization updates are continuously integrated into the development workflow via automated GitHub Actions continuous integration pipelines and third-party translation platforms (such as Transifex, referenced in translation headers like `Language-Team: German`) [data/locale/de.po:35-36]().

* **Template Regeneration**: CI jobs periodically run extraction scripts to verify that `messages.pot` matches the current codebase string inventory.
* **Translation Pull & Push**: Translators contribute strings via localization web interfaces, and automated synchronization scripts commit updated `.po` translation files back into the repository under `data/locale/` and level directories.

Sources: [data/locale/de.po:28-40](), [.gitignore:62-66]()

---

# Page: Game Data & Asset Formats

# Game Data & Asset Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/AUTHORS
- data/credits.stxt
- data/fonts/zh-white-big.stf
- data/fonts/zh-white-small.stf
- data/fonts/zh-white.stf
- data/images/creatures/bouncing_snowball/bouncing_snowball.sprite
- data/images/creatures/flame/flame.sprite
- data/images/creatures/flame_fish/flame_fish.sprite
- data/images/creatures/flying_snowball/flying_snowball.sprite
- data/images/creatures/kugelblitz/kugelblitz.sprite
- data/images/creatures/mr_bomb/mr_bomb.sprite
- data/images/creatures/skullyhop/skullyhop.sprite
- data/images/creatures/snowball/smart-snowball.sprite
- data/images/creatures/snowball/snowball.sprite
- data/images/creatures/spidermite/spidermite.sprite
- data/images/engine/fonts/zh/shadow-big.png
- data/images/engine/fonts/zh/shadow-small.png
- data/images/engine/fonts/zh/shadow.png
- data/images/engine/fonts/zh/white-big.png
- data/images/engine/fonts/zh/white-small.png
- data/images/engine/fonts/zh/white.png
- data/images/tiles/castle/castle_wall.png
- data/images/tiles/snow/air.png
- data/images/tiles/snow/background2.png
- data/images/tiles/snow/background3.png
- data/images/tiles/snow/concave.png
- data/images/tiles/snow/convex.png
- data/images/tiles/snow/iceslick-displacement.png
- data/images/tiles/snow/iceslick.png
- data/images/tiles/snow/slope_transitions.png
- data/images/tiles/snow/snowmerge.png
- data/images/tiles/snow/special.png
- data/images/tiles/snow/special2.png
- data/images/tiles/snow/spike.png
- data/images/tiles/snow/unisolid2.png
- data/images/tiles/snow/variants.png
- data/levels/bonus1/castle_in_sky.stl
- data/levels/bonus1/cave_of_mirrors.stl
- data/levels/bonus1/crumbel_cavern.stl
- data/levels/bonus1/end_of_ice_age.stl
- data/levels/bonus1/fire_in_the_sky.stl
- data/levels/bonus1/fjerd.stl
- data/levels/bonus1/flanders_ice_field.stl
- data/levels/bonus1/high_gravity.stl
- data/levels/bonus1/ice_test.stl
- data/levels/bonus1/info
- data/levels/bonus1/lies.stl
- data/levels/bonus1/noloks_party_pit.stl
- data/levels/bonus1/refisherator.stl
- data/levels/bonus1/snowmans_land.stl
- data/levels/bonus1/snowy_sunset.stl
- data/levels/bonus1/tip_of_iceberg.stl
- data/levels/misc/credits.stl
- data/levels/misc/info
- data/levels/misc/menu_retro.stl
- data/levels/revenge_in_redmond/antarctica.stl
- data/levels/revenge_in_redmond/get_to_choppa.stl
- data/levels/revenge_in_redmond/info
- data/levels/revenge_in_redmond/intro.stl
- data/levels/revenge_in_redmond/long_office_nights.stl
- data/levels/revenge_in_redmond/outro.stl
- data/levels/revenge_in_redmond/redmond_headquarters.stl
- data/levels/revenge_in_redmond/where_my_super_cape.stl
- data/levels/revenge_in_redmond/who_is_gown.stl
- data/levels/revenge_in_redmond/worldmap.stwm
- data/levels/world1/antarctic_outpost.stl
- data/levels/world1/between_glaciers.stl
- data/levels/world1/crystal_mine.stl
- data/levels/world1/deep_dive_chill.stl
- data/levels/world1/entrance_cave.stl
- data/levels/world1/ice_in_the_hole.stl
- data/levels/world1/info
- data/levels/world1/into_stars.stl
- data/levels/world1/more_snowballs.stl
- data/levels/world1/night_chill.stl
- data/levels/world1/or_just_me.stl
- data/levels/world1/shattered_bridge.stl
- data/levels/world1/somewhat_smaller_bath.stl
- data/levels/world1/stone_cold.stl
- data/levels/world1/under_the_ice.stl
- data/levels/world2/ghosttree_boss.stl
- data/levels/world2/home_dead_home.stl
- data/music/antarctic/cavetheme.music
- data/music/antarctic/cavetheme.ogg
- data/music/antarctic/cavetheme_alt.music
- data/music/antarctic/cavetheme_alt.ogg
- data/music/antarctic/crystalmine_intro.music
- data/music/antarctic/crystalmine_intro.ogg
- data/music/antarctic/crystalmine_main.music
- data/music/antarctic/crystalmine_main.ogg
- data/music/antarctic/midday.music
- data/music/antarctic/midday.ogg
- data/music/antarctic/midday_alt.music
- data/music/antarctic/skylevel.music
- data/music/antarctic/skylevel.ogg
- data/music/antarctic/sunset.ogg
- data/music/antarctic/underwater.music
- data/music/antarctic/worldmap_ice.ogg

</details>



This page provides a technical inventory of the game data assets managed under the `data/` directory in SuperTux. It documents the custom file formats used for levels (`.stl`), level subsets (`info`), text scrollers and credits (`.stxt`), fonts (`.stf`), as well as how these assets are structured, referenced, and parsed by the engine.

---

## 1. Level Formats (`.stl`) and World Subsets (`info`)

SuperTux levels are serialized using a human-readable S-expression format rooted by the `supertux-level` token [data/levels/world1/entrance_cave.stl:1-3](). A level file encapsulates metadata, timing targets, statistics flags, and one or more `sector` definitions [data/levels/world1/entrance_cave.stl:1-15]().

Each sector defines its own isolated gameplay space containing environmental lighting, background layers, camera modes, tilemaps, paths, interactive objects, and badguys [data/levels/world1/entrance_cave.stl:14-260]().

```mermaid
graph TD
    LevelFile["data/levels/world1/entrance_cave.stl"] --> Root["supertux-level"]
    Root --> Meta["Metadata (name, author, license, target-time)"]
    Root --> Stats["Statistics Flags (enable-coins, enable-secrets)"]
    Root --> Sector["Sector Definition"]
    
    Sector --> Ambient["ambient-light"]
    Sector --> BgLayers["background layers (parallax, scroll speed)"]
    Sector --> Objects["GameObjects (bonusblock, dispenser, badguys)"]
    Sector --> PathSys["Path & Path Walkers"]
    Sector --> TileMaps["Tilemaps (solid #t / #f)"]

    style LevelFile fill:none,stroke:#000,stroke-width:2px
    style Root fill:none,stroke:#000,stroke-width:2px
    style Sector fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: S-expression hierarchical structure of SuperTux `.stl` level files.*

Sources: [data/levels/world1/entrance_cave.stl:1-260](), [data/levels/misc/credits.stl:1-215]()

World subsets and level packs group multiple levels together using an `info` file located in subset directories (e.g., `data/levels/bonus1/info`) [data/levels/bonus1/info:1-9](). These files use the `supertux-level-subset` root node to declare subset titles, descriptions, official/contrib type classifications, and required item thresholds [data/levels/bonus1/info:1-9]().

Sources: [data/levels/bonus1/info:1-9]()

---

## 2. Text Scrollers & Credits Format (`.stxt`)

The credits screen and text scrollers are powered by `.stxt` files structured with the `supertux-text` format [data/credits.stxt:1-4](). These files specify scrolling speed, background graphics, section headings, references, and individual contributor records [data/credits.stxt:1-110]().

```mermaid
graph TD
    StxtFile["data/credits.stxt"] --> SExpr["supertux-text"]
    SExpr --> HeaderConfig["(speed 80) / (image ...)"]
    SExpr --> ContentBlock["(content ...)"]
    
    ContentBlock --> Heading["(text (type 'heading') (string ...))"]
    ContentBlock --> Person["(person (name ...) (info ...))"]
    ContentBlock --> Blank["(blank N)"]

    style StxtFile fill:none,stroke:#000,stroke-width:2px
    style SExpr fill:none,stroke:#000,stroke-width:2px
    style ContentBlock fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: `.stxt` document layout for credits and text scrollers.*

Sources: [data/credits.stxt:1-110]()

---

## 3. Font Definition Formats (`.stf`)

SuperTux uses custom font configuration files ending in `.stf` to map bitmap character sheets and shadow layers to renderable fonts [data/fonts/zh-white.stf:1-8](). 

A typical font file configuration defines glyph dimensions, borders, text direction flags, and surface asset paths containing the character glyph grids and shadow textures [data/fonts/zh-white.stf:1-9]().

```mermaid
graph TD
    FontFile["data/fonts/zh-white.stf"] --> FontRoot["supertux-font"]
    FontRoot --> Metrics["Glyph Metrics (glyph-height, glyph-width, glyph-border)"]
    FontRoot --> Direction["Text Direction (rtl #f)"]
    FontRoot --> Surface["(surface ...)"]
    
    Surface --> GlyphPNG["Glyph Sheet (zh/white.png)"]
    Surface --> ShadowPNG["Shadow Sheet (zh/shadow.png)"]
    Surface --> Chars["Character Matrix (chars string blocks)"]

    style FontFile fill:none,stroke:#000,stroke-width:2px
    style FontRoot fill:none,stroke:#000,stroke-width:2px
    style Surface fill:none,stroke:#000,stroke-width:2px
```
*Diagram 3: Font asset configuration and surface binding architecture.*

Sources: [data/fonts/zh-white.stf:1-47]()

---

## 4. Asset Pipeline & Code Entity Binding

SuperTux resolves and loads all custom asset formats via virtual filesystem operations, binding text-based S-expression declarations to active game subsystems and entity managers at runtime.

```mermaid
graph TD
    VFS["PhysFS Virtual Filesystem"] --> Reader["Reader / S-Expression Parser"]
    
    Reader --> LevelParser["Level Parser (.stl)"]
    Reader --> StxtParser["Text Scroller Parser (.stxt)"]
    Reader --> FontParser["Font Parser (.stf)"]
    
    LevelParser --> SectorManager["Sector & GameObjectManager"]
    StxtParser --> TextScroller["TextScroller GameObject"]
    FontParser --> FontManager["Font Rendering Engine"]

    style VFS fill:none,stroke:#000,stroke-width:2px
    style Reader fill:none,stroke:#000,stroke-width:2px
    style SectorManager fill:none,stroke:#000,stroke-width:2px
```
*Diagram 4: Bridging asset files on disk to engine runtime subsystems.*

Sources: [data/levels/misc/credits.stl:167-170](), [data/levels/world1/entrance_cave.stl:14-16]()

---

# Page: Build System & Development

# Build System & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .ci_scripts/build_appimage.sh
- .ci_scripts/deploy.sh
- .ci_scripts/package.sh
- .github/workflows/gnulinux.yml
- .github/workflows/lint.yml
- .github/workflows/macos.yml
- .github/workflows/scripting.yml
- .github/workflows/translation_templates.yml
- .github/workflows/translations.yml
- .github/workflows/wasm.yml
- .github/workflows/wiki.yml
- .github/workflows/windows.yml
- CMakeLists.txt
- CONTRIBUTING.md
- INSTALL.md
- NEWS.md
- README.md
- flake.lock
- flake.nix
- guix.scm
- makedist.sh
- makepot.sh
- mk/cmake/SuperTux/BuildCPack.cmake
- mk/cmake/SuperTux/BuildInstall.cmake
- mk/cmake/SuperTux/WarningFlags.cmake
- mk/cppcheck/include/SDL.h
- mk/emscripten/template.html.in
- org.supertuxproject.SuperTux.metainfo.xml
- src/main.cpp
- src/port/emscripten.hpp
- src/supertux/error_handler.cpp
- src/supertux/error_handler.hpp
- src/util/gettext.hpp
- tools/extract_strings.py

</details>



This page serves as a high-level parent guide to SuperTux's build system, compilation options, CI/CD pipeline, contribution guidelines, development utilities, and testing framework. Detailed technical specifications, step-by-step instructions, and comprehensive workflows are documented in the respective child pages.

Sources: [CMakeLists.txt:20-33](), [INSTALL.md:1-50]()

---

## 11.1. Build Configuration

SuperTux uses a robust CMake-based build system to manage cross-platform compilation, external dependencies via `vcpkg` or system package managers, and third-party submodules [CMakeLists.txt:38-185](), [INSTALL.md:46-72](). Supported platform targets include Linux, Windows (MSVC/MinGW), macOS, Android, and WebAssembly (WASM via Emscripten).

```mermaid
flowchart TD
    subgraph "BuildConfiguration"
        CMakeFile["CMakeLists.txt"] --> CheckDeps["ConfigureChecks.cmake"]
        CheckDeps --> AddPkg["AddPackage.cmake"]
        AddPkg --> FindLib["Find Dependencies (fmt, glm, SDL3, PhysFS)"]
        FindLib --> GenBuild["Generate Build Targets (supertux2)"]
    end
    
    subgraph "PlatformTargets"
        GenBuild --> WinTarget["Windows MSI/Portable (.github/workflows/windows.yml)"]
        GenBuild --> LinuxTarget["Linux AppImage/Binaries (.github/workflows/gnulinux.yml)"]
        GenBuild --> MacTarget["macOS DMG (.github/workflows/macos.yml)"]
        GenBuild --> WebTarget["WebAssembly (.github/workflows/wasm.yml)"]
    end
    
    Sources: CMakeLists.txt:38-185, .github/workflows/windows.yml:29-50
```

For complete instructions on requirements, dependency trees, configuring build flags (`CMAKE_BUILD_TYPE`, `ENABLE_DISCORD`, `WERROR`), and cross-compiling across desktop and mobile targets, see [Build Configuration](#11.1).

Sources: [CMakeLists.txt:38-185](), [INSTALL.md:46-160]()

---

## 11.2. Continuous Integration

Automated continuous integration and deployment pipelines are driven via GitHub Actions to validate code health, compile across diverse toolchains, and package production-ready artifacts for public release [README.md:26-37](), [.github/workflows/windows.yml:18-45]().

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        Trigger["Workflow Trigger (push, pull_request)"] --> Checkout["actions/checkout@v4 (submodules: recursive)"]
        Checkout --> SetupDeps["Install/Restore Dependencies (vcpkg / apt)"]
        SetupDeps --> ConfigureCMake["cmake .. (ConfigBuild)"]
        ConfigureCMake --> BuildExec["cmake --build ."]
        BuildExec --> PackageArtifacts["CPack / Package Scripts (.ci_scripts/package.sh)"]
        PackageArtifacts --> UploadArtifact["actions/upload-artifact@v4"]
    end
    
    Sources: .github/workflows/windows.yml:45-124, .github/workflows/gnulinux.yml:50-204
```

For detailed documentation regarding workflow jobs, matrix configurations, static analysis linting (`.github/workflows/lint.yml`), packaging steps, and deployment targets, see [Continuous Integration](#11.2).

Sources: [.github/workflows/windows.yml:18-178](), [.github/workflows/gnulinux.yml:29-205](), [.github/workflows/lint.yml:17-57]()

---

## 11.3. Coding Standards

SuperTux enforces strict C++17 coding guidelines, naming conventions, and architectural best practices to maintain codebase coherence and cross-platform safety [CMakeLists.txt:58-61](). Contributors are expected to adhere to smart pointer memory management policies (`std::unique_ptr`), proper class finalization, and explicit warning configurations [INSTALL.md:123-130]().

For a full breakdown of code formatting rules, namespace organizations, contribution workflows, and pull request procedures, see [Coding Standards](#11.3).

Sources: [CMakeLists.txt:58-61](), [INSTALL.md:123-130]()

---

## 11.4. Development Tools

A variety of internal utilities, command-line flags, and helper scripts are provided within the codebase to aid debugging, asset conversion, documentation generation, and error tracing [src/supertux/error_handler.cpp:57-66]().

For documentation on using the in-game debug console, runtime flags, string extraction scripts (`tools/extract_strings.py`), localization template generators (`makepot.sh`), and backtrace analyzers (`ErrorHandler`), see [Development Tools](#11.4).

Sources: [src/supertux/error_handler.cpp:57-66](), [makepot.sh:1-56]()

---

## 11.5. Testing

SuperTux incorporates automated testing setups to verify engine logic and prevent regressions. Unit tests are structured to run independently or integrate directly into the CMake build target framework.

For details on unit test layouts under `tests/unit`, execution commands, code coverage configurations, and testing target options, see [Testing](#11.5).

Sources: [.github/workflows/gnulinux.yml:34-46](), [.github/workflows/gnulinux.yml:197-197]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .ci_scripts/build_appimage.sh
- .ci_scripts/deploy.sh
- .ci_scripts/package.sh
- .github/workflows/android.yml
- .github/workflows/flatpak.yml
- .github/workflows/gnulinux.yml
- .github/workflows/lint.yml
- .github/workflows/macos.yml
- .github/workflows/scripting.yml
- .github/workflows/translation_templates.yml
- .github/workflows/translations.yml
- .github/workflows/wasm.yml
- .github/workflows/wiki.yml
- .github/workflows/windows.yml
- .gitignore
- .gitmodules
- CMakeLists.txt
- external/findlocale/findlocale.c
- external/findlocale/findlocale.h
- makepot.sh
- mk/android/README.md
- mk/android/app/build.gradle
- mk/android/app/src/main/AndroidManifest.xml
- mk/android/app/src/main/java/org/supertux/supertux2/MainActivity.java
- mk/android/build.gradle
- mk/android/gradle/wrapper/gradle-wrapper.properties
- mk/cmake/SuperTux/Android.cmake
- mk/cmake/SuperTux/BuildCPack.cmake
- mk/cmake/SuperTux/BuildInstall.cmake
- mk/cmake/SuperTux/Emscripten.cmake
- mk/cppcheck/include/SDL.h
- mk/emscripten/AL/al.h
- mk/emscripten/AL/alc.h
- mk/emscripten/template.html.in
- mk/flatpak/gen_flatpaks.sh
- mk/flatpak/org.supertux.template.yml.in
- src/main.cpp
- src/port/emscripten.hpp
- src/squirrel/supertux_api.cpp
- src/supertux/error_handler.cpp
- src/supertux/error_handler.hpp
- src/util/gettext.hpp
- src/util/reader.cpp
- src/util/reader.hpp
- tools/extract_strings.py
- vcpkg.json

</details>



This page describes the build system used by SuperTux, focusing on how to configure and customize the build process for different platforms and with various options. For information about actually building and developing SuperTux, see [Build System & Development](#11).

## Overview

SuperTux uses CMake as its build system, supporting a wide range of platforms including Windows, macOS, Linux/Unix, Web (via Emscripten), and Android. The build system handles dependency management, platform-specific configurations, and various build options that customize the game's features.

### Build Process Diagram

```mermaid
flowchart TB
    subgraph "Prerequisites"
        CMake["CMake 3.22+"]
        Compilers["C++17 Compiler"]
        Dependencies["External Dependencies"]
    end

    subgraph "Configuration"
        CMakeConfigure["cmake .."]
        Options["Build Options"]
        PlatformConfig["Platform Configuration"]
    end

    subgraph "Build"
        Make["make/ninja/Visual Studio build"]
        Compile["Compile Source Files"]
        Link["Link Libraries"]
    end

    subgraph "Installation"
        Install["make install"]
        Package["CPack Packaging"]
        Deploy["Deployment"]
    end

    CMake --> CMakeConfigure
    Compilers --> CMakeConfigure
    Dependencies --> CMakeConfigure
    
    CMakeConfigure --> Options
    CMakeConfigure --> PlatformConfig
    Options --> Make
    PlatformConfig --> Make
    
    Make --> Compile
    Compile --> Link
    Link --> Install
    Install --> Package
    Package --> Deploy
```

Sources: [CMakeLists.txt:21-38](), [CMakeLists.txt:41-57]()

## Build Requirements

### Core Requirements

- **CMake**: Minimum version 3.22 [CMakeLists.txt:38]()
- **C++ Compiler**: Supporting C++17 standard [CMakeLists.txt:58-60]()
- **Source Code**: Clone the SuperTux repository with submodules [/.gitmodules:1-18]()
  ```bash
  git clone --recurse-submodules https://github.com/SuperTux/supertux.git
  ```

### Dependencies

SuperTux requires several external libraries to function properly, including SDL3, PhysFS, fmt, glm, FreeType, and Ogg/Vorbis. These are integrated via CMake find modules or `vcpkg` [CMakeLists.txt:172-185](), [/.github/workflows/macos.yml:87-105]().

```mermaid
graph TD
    subgraph "Core Dependencies"
        SDL3["SDL3, SDL3_image, SDL3_ttf"]
        OpenAL["openal-soft"]
        Ogg["libogg & libvorbis"]
        PhysFS["PhysFS"]
        GLM["GLM"]
        Fmt["fmt library"]
    end

    subgraph "Rendering & Text"
        OpenGL["OpenGL / GLEW / libepoxy"]
        Freetype["Freetype & libraqm"]
    end

    subgraph "Extra Features"
        CURL["libcurl (networking)"]
        Discord["Discord SDK (optional)"]
    end

    subgraph "Scripting & Data"
        Squirrel["SimpleSquirrel / Squirrel"]
        Tinygettext["Tinygettext"]
        SexpCpp["sexp-cpp"]
    end

    SuperTux --> CoreDependencies
    SuperTux --> RenderingText
    SuperTux --> ExtraFeatures
    SuperTux --> ScriptingData
```

Sources: [CMakeLists.txt:172-185](), [/.gitmodules:1-18]()

## Basic Build Configuration

SuperTux uses a standard CMake out-of-source build process:

1. Create a build directory:
   ```bash
   mkdir build && cd build
   ```

2. Configure the build with CMake:
   ```bash
   cmake ..
   ```

3. Build the project:
   ```bash
   cmake --build .
   ```

4. Install (optional):
   ```bash
   cmake --install . --prefix "/tmp/supertux"
   ```

Sources: [CMakeLists.txt:21-32](), [/.github/workflows/macos.yml:146-165]()

## Build Configuration Options

SuperTux provides numerous build options that can be configured using CMake flags specified during configuration:

```bash
cmake .. -DOPTION_NAME=VALUE
```

### Common Build Options

| Option | Description | Default |
|--------|-------------|---------|
| `CMAKE_BUILD_TYPE` | Build type (`Debug`, `Release`, `RelWithDebInfo`) | `RelWithDebInfo` |
| `ENABLE_DISCORD` | Enable Discord integration | `OFF` |
| `BUILD_TESTS` | Build the test suite | `OFF` |
| `SUPERTUX_LTO` | Use link-time optimizations | `OFF` |
| `SUPERTUX_CCACHE` | Prefer ccache launcher | `OFF` |
| `USE_STATIC_SIMPLESQUIRREL` | Statically link SimpleSquirrel library | Platform-dependent [CMakeLists.txt:132-136]() |

Sources: [CMakeLists.txt:102-136](), [/.github/workflows/gnulinux.yml:179-198]()

### Platform-specific Options

| Option | Description | Platforms |
|--------|-------------|-----------|
| `REMOVE_QUIT_BUTTON` | Remove quit button (useful on mobile devices) | Mobile / Emscripten [CMakeLists.txt:112-116]() |
| `HIDE_NONMOBILE_OPTIONS` | Hide options impractical on mobile | Mobile platforms [CMakeLists.txt:125-129]() |
| `STEAM_BUILD` | Prepare build for Steam | Release targets [CMakeLists.txt:118-120]() |
| `FLATPAK` | Produce a flatpak optimized build | Linux / Flatpak [CMakeLists.txt:42]() |

Sources: [CMakeLists.txt:42-130]()

## Platform-specific Build Configurations

SuperTux can be built on multiple platform environments, managed via CI pipelines and tailored scripts.

```mermaid
flowchart LR
    Build["SuperTux Build System"]
    
    subgraph "Desktop Platforms"
        Windows["Windows (Visual Studio / vcpkg)"]
        macOS["macOS (Clang / vcpkg)"]
        Linux["Linux (GCC / Clang / Make / Ninja)"]
    end
    
    subgraph "Mobile & Web Platforms"
        Android["Android (Gradle / NDK / SDL3)"]
        Emscripten["Emscripten (WASM / HTML5)"]
    end
    
    Build --> Desktop Platforms
    Build --> Mobile & Web Platforms
    
    Windows --> Packaging["MSI Installer / Portable ZIP"]
    macOS --> Packaging1["DMG Bundle"]
    Linux --> Packaging2["AppImage / Tarball"]
    Android --> Packaging3["APK / AAB"]
    Emscripten --> Packaging4["HTML / JS / WASM"]
```

Sources: [/.github/workflows/windows.yml](), [/.github/workflows/macos.yml](), [/.github/workflows/gnulinux.yml](), [/.github/workflows/android.yml](), [/.github/workflows/wasm.yml]()

### Windows Build

Windows builds target Visual Studio toolchains using `vcpkg` for dependency resolution [/.github/workflows/windows.yml:60-81]().
- Run CMake generator for Visual Studio with toolchain files:
  ```powershell
  cmake .. -G "Visual Studio 18 2026" -A x64 -DCMAKE_TOOLCHAIN_FILE="C:/vcpkg/scripts/buildsystems/vcpkg.cmake"
  ```

Sources: [/.github/workflows/windows.yml:109-116]()

### macOS Build

macOS builds utilize Clang and depend on `vcpkg` triplets (`x64-osx` or `arm64-osx`) [/.github/workflows/macos.yml:73-104]().
- CMake configuration specifies OS architecture and deployment targets:
  ```bash
  cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_TOOLCHAIN_FILE="$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake" -DVCPKG_TARGET_TRIPLET=arm64-osx
  ```

Sources: [/.github/workflows/macos.yml:150-160]()

### Linux/Unix Build

Linux builds support both GCC and Clang compilers, leveraging native package managers or 32-bit vcpkg integration [/.github/workflows/gnulinux.yml:37-136]().
- Standard configuration:
  ```bash
  cmake .. -DCMAKE_BUILD_TYPE=Release -DENABLE_DISCORD=ON
  ```

Sources: [/.github/workflows/gnulinux.yml:182-198]()

### Android Build

Android builds use Gradle via `mk/android/` alongside the Android NDK and SDL3 bootstrap scripts [/.github/workflows/android.yml:102-136]().
- Built via Gradle target inside `mk/android/`:
  ```bash
  ./gradlew assembleRelease -Pcpuarch="arm64-v8a"
  ```

Sources: [/.github/workflows/android.yml:102-138]()

### Web (Emscripten) Build

WebAssembly builds compile the game to run inside browsers via Emscripten, serving custom HTML templates [/.github/workflows/wasm.yml](), [mk/emscripten/template.html.in:1-9]().

Sources: [/.github/workflows/wasm.yml](), [mk/emscripten/template.html.in:1-9]()

## Installation Configuration

SuperTux installation paths vary according to the target OS conventions:

| Platform | Binary Location | Data Location |
|----------|----------------|---------------|
| Windows | `bin/` | `data/` [CMakeLists.txt:82-84]() |
| macOS (bundled) | `SuperTux.app/Contents/MacOS` | `SuperTux.app/Contents/Resources/data` [CMakeLists.txt:86-89]() |
| Linux / Unix | `games/` | `share/games/supertux2` [CMakeLists.txt:96-98]() |
| Android | APK internal | APK internal |
| Web | Emscripten Virtual FS | Preloaded bundle |

Sources: [CMakeLists.txt:81-100]()

## Continuous Integration

SuperTux uses GitHub Actions pipelines for automated builds, linting, packaging, and testing across platforms [/.github/workflows/gnulinux.yml](), [/.github/workflows/windows.yml](), [/.github/workflows/macos.yml]().

```mermaid
flowchart TD
    subgraph "CI Workflows"
        Linux["GNU/Linux CI"]
        Windows["Windows CI"]
        macOS["macOS CI"]
        Android["Android CI"]
        WASM["WebAssembly CI"]
    end

    subgraph "Artifact Packaging"
        LinuxPkg["AppImage / Tarball"]
        WinPkg["MSI Installer / Portable ZIP"]
        MacPkg["DMG Bundle"]
        AndroidPkg["Signed APK / AAB"]
        WasmPkg["HTML / JS / WASM"]
    end

    Linux --> LinuxPkg
    Windows --> WinPkg
    macOS --> MacPkg
    Android --> AndroidPkg
    WASM --> WasmPkg
```

Sources: [/.github/workflows/gnulinux.yml](), [/.github/workflows/windows.yml](), [/.github/workflows/macos.yml](), [/.github/workflows/android.yml](), [/.github/workflows/wasm.yml]()

## Advanced Configuration

### Custom Compiler Flags and Sanitizers

Additional compiler flags can be injected directly through standard CMake cache variables:
```bash
cmake .. -DCMAKE_CXX_FLAGS="-fno-strict-aliasing -Wall"
```
The codebase specifically injects `-fno-strict-aliasing` for GCC and Clang compilers [CMakeLists.txt:145-147]().

Sources: [CMakeLists.txt:145-147]()

### Error Handling & Stack Traces

Platform-specific error hooks are compiled into SuperTux to generate debug stack traces upon critical crashes (`SIGSEGV`, `SIGABRT`, or Windows SEH filters) [src/supertux/error_handler.cpp:57-66](). On Windows, DbgHelp APIs are used [src/supertux/error_handler.cpp:40-50](), whereas Unix systems utilize `execinfo.h` backtrace symbols [src/supertux/error_handler.cpp:51-55]().

Sources: [src/supertux/error_handler.cpp:40-66]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .ci_scripts/build_appimage.sh
- .ci_scripts/deploy.sh
- .ci_scripts/package.sh
- .github/workflows/android.yml
- .github/workflows/gnulinux.yml
- .github/workflows/lint.yml
- .github/workflows/macos.yml
- .github/workflows/scripting.yml
- .github/workflows/translation_templates.yml
- .github/workflows/translations.yml
- .github/workflows/wasm.yml
- .github/workflows/wiki.yml
- .github/workflows/windows.yml
- CMakeLists.txt
- external/findlocale/findlocale.c
- external/findlocale/findlocale.h
- makepot.sh
- mk/android/README.md
- mk/android/app/build.gradle
- mk/android/app/src/main/AndroidManifest.xml
- mk/android/app/src/main/java/org/supertux/supertux2/MainActivity.java
- mk/android/build.gradle
- mk/android/gradle/wrapper/gradle-wrapper.properties
- mk/cmake/SuperTux/Android.cmake
- mk/cmake/SuperTux/BuildCPack.cmake
- mk/cmake/SuperTux/BuildInstall.cmake
- mk/cppcheck/include/SDL.h
- mk/emscripten/template.html.in
- src/main.cpp
- src/port/emscripten.hpp
- src/supertux/error_handler.cpp
- src/supertux/error_handler.hpp
- src/util/gettext.hpp
- tools/extract_strings.py
- vcpkg.json

</details>



This page documents the Continuous Integration (CI) and Continuous Deployment (CD) pipelines used in SuperTux to automate building, testing, static code analysis, packaging, and asset distribution across supported target platforms.

## Overview & Architecture

SuperTux uses GitHub Actions workflows to execute platform-specific builds, linting checks, and translation updates. The system triggers on push events, pull requests, version tags [.github/workflows/gnulinux.yml:19-26](), and cron schedules.

```mermaid
flowchart TD
    subgraph Triggers["Trigger Space"]
        PR["Pull Request"]
        Push["Push Event"]
        Tag["Version Tag"]
    end

    subgraph WorkflowSpace["Workflow File Space"]
        LinuxWF[".github/workflows/gnulinux.yml"]
        WinWF[".github/workflows/windows.yml"]
        MacWF[".github/workflows/macos.yml"]
        AndroidWF[".github/workflows/android.yml"]
        LintWF[".github/workflows/lint.yml"]
    end

    subgraph CodeSpace["Core Build & Script Space"]
        CMake["CMakeLists.txt"]
        InstallScript["mk/cmake/SuperTux/BuildInstall.cmake"]
        PkgScript[".ci_scripts/package.sh"]
        CppcheckTool["danmar-cppcheck"]
    end

    PR --> LinuxWF & WinWF & MacWF & AndroidWF & LintWF
    Push --> LinuxWF & WinWF & MacWF & AndroidWF & LintWF
    Tag --> LinuxWF & WinWF & MacWF & AndroidWF

    LinuxWF --> CMake
    WinWF --> CMake
    MacWF --> CMake
    AndroidWF --> CMake
    
    CMake --> InstallScript
    InstallScript --> PkgScript
    LintWF --> CppcheckTool
```

Sources: [CMakeLists.txt:1-50](), [.github/workflows/gnulinux.yml:18-48](), [.github/workflows/windows.yml:18-45](), [.github/workflows/macos.yml:18-46](), [.github/workflows/android.yml:18-36](), [.github/workflows/lint.yml:17-32]()

## Workflow Configurations & Build Matrices

Platform workflows employ build matrices to evaluate different compiler toolchains, architectures, and target build types (`Debug`, `Release`, `RelWithDebInfo`).

- **GNU/Linux**: Runs on `ubuntu-26.04`, supporting 32-bit (`-m32`) and 64-bit architectures using both `gcc` and `clang` [.github/workflows/gnulinux.yml:30-48]().
- **Windows**: Executes on `windows-latest` using Visual Studio generators (`Visual Studio 18 2026`) [.github/workflows/windows.yml:44-109]() with `vcpkg` dependency integration [.github/workflows/windows.yml:60-81]().
- **macOS**: Targets `macos-15` with `arm64` and `x86_64` configurations [.github/workflows/macos.yml:31-46](), installing dependencies via Homebrew and `vcpkg` [.github/workflows/macos.yml:67-105]().
- **Android**: Compiles native libraries across `arm64-v8a`, `armeabi-v7a`, `x86`, and `x86_64` [.github/workflows/android.yml:31-36]() using the Android NDK and Gradle [.github/workflows/android.yml:116-139]().

```mermaid
flowchart TD
    subgraph MatrixSpace["Matrix Configuration"]
        MatrixOS["Matrix OS & Arch"]
        MatrixCompiler["Matrix Compiler"]
        MatrixType["Build Type"]
    end

    subgraph DependencySpace["Dependency Managers"]
        Vcpkg["vcpkg Triplet Config"]
        AptDeps["APT Package Manager"]
        Brew["Homebrew Packages"]
    end

    subgraph ExecutionSpace["Build Execution"]
        CMakeConfig["cmake .."]
        MakeBuild["make / cmake --build"]
        InstallTarget["cmake --install"]
    end

    MatrixOS --> Vcpkg & AptDeps & Brew
    MatrixCompiler & MatrixType --> CMakeConfig
    Vcpkg & AptDeps & Brew --> CMakeConfig
    CMakeConfig --> MakeBuild --> InstallTarget
```

Sources: [.github/workflows/gnulinux.yml:30-204](), [.github/workflows/windows.yml:31-124](), [.github/workflows/macos.yml:31-166](), [.github/workflows/android.yml:31-140]()

## Packaging and Deployment Pipelines

Once compilation and installations conclude into staging directories, packaging scripts bundle binaries, assets, and metadata into final distributable artifacts.

```mermaid
flowchart TD
    subgraph CodeSpace["Code & Script Entities"]
        CMakeLists["CMakeLists.txt"]
        BuildInstall["mk/cmake/SuperTux/BuildInstall.cmake"]
        PackageScript[".ci_scripts/package.sh"]
        BuildAppImage[".ci_scripts/build_appimage.sh"]
    end

    subgraph ArtifactSpace["Generated Artifacts"]
        AppImageOut["AppImage (.AppImage)"]
        MSIOut["Windows Installer (.msi)"]
        PortableOut["Portable Archive"]
        DMGOut["macOS Disk Image (.dmg)"]
        APKOut["Android Package (.apk)"]
    end

    CMakeLists --> BuildInstall
    BuildInstall --> PackageScript
    PackageScript --> AppImageOut & MSIOut & PortableOut & DMGOut
    PackageScript --> BuildAppImage --> AppImageOut
```

- **Linux Packaging**: The AppImage build process is managed by [.ci_scripts/build_appimage.sh]() called from [.ci_scripts/package.sh](), generating standalone binaries [.ci_scripts/package.sh:14-24]().
- **Windows Packaging**: `cpack` builds MSI installers using WIX configurations, while portable zips are created via `cmake --install` [.github/workflows/windows.yml:133-176]().
- **macOS Packaging**: Disk images (`.dmg`) are produced via CPack Bundle generators [.github/workflows/macos.yml:171-185](), [.ci_scripts/package.sh:5-7]().

Sources: [CMakeLists.txt:81-100](), [.ci_scripts/package.sh:1-27](), [mk/cmake/SuperTux/BuildInstall.cmake:1-125](), [.github/workflows/windows.yml:133-176](), [.github/workflows/macos.yml:171-185]()

## Static Analysis and Quality Control

Code linting and error handling safeguard runtime stability across platforms.

- **Linting**: Static analysis runs via [.github/workflows/lint.yml](), which downloads and compiles the latest `cppcheck` binary from source and performs exhaustive checks on the `src/` directory [.github/workflows/lint.yml:33-57]().
- **Error Handling & Stack Traces**: When fatal signals occur (`SIGSEGV`, `SIGABRT`) or structured exceptions trigger (`SetUnhandledExceptionFilter`), `ErrorHandler::set_handlers()` [src/supertux/error_handler.cpp:57-66]() registers callbacks. `ErrorHandler::get_stacktrace()` [src/supertux/error_handler.cpp:111-207]() utilizes platform mechanisms like `StackWalk64` on Windows and `backtrace` with `abi::__cxa_demangle` on UNIX systems to generate formatted crash logs.

Sources: [.github/workflows/lint.yml:33-57](), [src/supertux/error_handler.cpp:57-207]()

## Localization Translation Workflows

Translation templates are maintained automatically. The script `makepot.sh` extracts localizable strings using `xgettext` across C++ source files [.makepot.sh:6-10](), level credits [.makepot.sh:12-16](), objects [.makepot.sh:18-22](), converters [.makepot.sh:24-28](), and tilesets [.makepot.sh:30-34](), merging them into `data/locale/messages.pot` [makepot.sh:36-37]().

Sources: [makepot.sh:1-56]()

## Build System Integration

The CI runners interface directly with the root `CMakeLists.txt` build configuration [CMakeLists.txt:1-50](). Dependencies are located through `add_package` macro wrappers [CMakeLists.txt:172-185]() for libraries like `PhysFS`, `fmt`, `glm`, `SDL3`, and `OpenGL`. Installation paths are controlled via variables such as `INSTALL_SUBDIR_BIN` and `INSTALL_SUBDIR_SHARE` [CMakeLists.txt:81-100]().

Sources: [CMakeLists.txt:1-185](), [mk/cmake/SuperTux/BuildInstall.cmake:1-125]()

---

# Page: Coding Standards

# Coding Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CODINGSTYLE.md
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

</details>



## Purpose and Scope

This document details the coding standards, style guidelines, and contribution practices used in the SuperTux codebase. Adhering to these standards ensures consistency, readability, maintainability, and robust quality across all subsystems. 

Sources: [CODINGSTYLE.md:1-3](), [CONTRIBUTING.md:1-2]()

## Language and Compiler Support

SuperTux is written in C++17 and supports GCC, Clang, and MSVC compilers [CODINGSTYLE.md:5](). To maintain backward compatibility with older toolchains (such as GCC 5), specific C++17 features are restricted [CODINGSTYLE.md:7-8]():

- Generic lambda functions (e.g., `[](auto foo){}`) are prohibited [CODINGSTYLE.md:10]().
- Tuple constructors must be explicitly invoked, such as `std::tuple<int, int>{5, 6}`, rather than implicit brace initialization `{5, 6}` [CODINGSTYLE.md:11]().

Developers must compile code with maximum warning levels and treat warnings as errors prior to submitting pull requests [INSTALL.md:123-130](), [CODINGSTYLE.md:171-177]():

```console
cmake .. -DCMAKE_BUILD_TYPE=Release -DWARNINGS=ON -DWERROR=ON
```

Sources: [CODINGSTYLE.md:3-11](), [CODINGSTYLE.md:171-177](), [INSTALL.md:123-130]()

## Repository Structure

The project strictly separates generic engine code from game-specific logic [CODINGSTYLE.md:15-16](). Third-party dependencies are strictly isolated in `external/` rather than `src/` [CODINGSTYLE.md:18]() and must be managed via forks within the SuperTux GitHub organization when included as submodules [CODINGSTYLE.md:20-22]().

```mermaid
graph TD
    Root["SuperTux Repository"] --> Src["src/"]
    Root --> External["external/"]
    Root --> Data["data/"]
    
    Src --> Engine["Engine Code\n(Generic Subsystems)"]
    Src --> Game["Game Code\n(SuperTux Logic)"]
    
    External --> Squirrel["squirrel/\n(Squirrel VM)"]
    External --> TinyGetText["tinygettext/\n(Localization)"]
    External --> Sexp["sexp-cpp/\n(S-expressions)"]
```

Sources: [CODINGSTYLE.md:13-22]()

## File Formatting and Includes

### File Formatting
- Files must not contain trailing whitespace at the end of lines [CODINGSTYLE.md:26]().
- Developers should aim for a one-class-per-file layout, though small helper classes residing in the same file are acceptable [CODINGSTYLE.md:28]().

### Include Guidelines
Include directives must adhere to strict ordering and formatting rules to avoid circular dependencies and maintain clean paths:

```mermaid
flowchart TD
    subgraph "Include Order"
        A["1. Header file\n(in corresponding .cpp file)"] --> B["2. Base class header\n(in derived class header)"]
        B --> C["3. System includes\n(alphabetical, #include <>)"]
        C --> D["4. External includes\n(alphabetical, #include <>)"]
        D --> E["5. Local includes\n(alphabetical, #include '...')"]
    end
```

- `#include` paths must never contain `..` [CODINGSTYLE.md:32]().
- Local headers must be relative to the `src/` directory and use `#include "..."` [CODINGSTYLE.md:34-35]().
- External libraries from `external/` must use `#include <>` via CMake include paths [CODINGSTYLE.md:37-38]().
- Include guards must use `#pragma once` [CODINGSTYLE.md:57-61]().

Sources: [CODINGSTYLE.md:24-69]()

## Naming Conventions and Variables

Variables follow strict prefix conventions to denote scope and context across the codebase [CODINGSTYLE.md:66-69]():

| Prefix | Scope / Type | Example Identifier |
| :--- | :--- | :--- |
| `m_` | Member variable | `m_position`, `m_sprite` [CODINGSTYLE.md:68]() |
| `g_` | Global variable | `g_config`, `g_game_manager` [CODINGSTYLE.md:68]() |
| `s_` | Static variable | `s_instance`, `s_id_counter` [CODINGSTYLE.md:68-69]() |
| `d_` | DynamicScopeRef | `d_context`, `d_sector` [CODINGSTYLE.md:69]() |

Sources: [CODINGSTYLE.md:66-70]()

## Class Design and Memory Management

Classes must be marked as `final` unless explicitly designed for polymorphism [CODINGSTYLE.md:73-74](). Overriding virtual functions must carry the `override` specifier [CODINGSTYLE.md:76](). 

```mermaid
classDiagram
    class Foo {
        +public type declarations
        #protected type declarations
        -private type declarations
        +static staticMethods()
        +Foo()
        +~Foo()
        +virtual virtualMethod() override
        +nonVirtualMethod()
        -m_memberVariable
        -Foo(const Foo&) = delete
        -Foo& operator=(const Foo&) = delete
    }
```

### Memory Management
- Raw pointers and `new`/`delete` are discouraged; use `std::unique_ptr<>` and `std::make_unique<>` [CODINGSTYLE.md:126-127]().
- Use `std::shared_ptr<>` only when genuine data sharing is required [CODINGSTYLE.md:129-130]().
- Pass parameters by value, `&`, or `const&`. Use raw pointers (`*`) strictly when `nullptr` is a valid expected state [CODINGSTYLE.md:132-133]().
- Never pass smart pointers as `const std::unique_ptr<T>&`; dereference and pass as `const&` [CODINGSTYLE.md:135-136]().

Sources: [CODINGSTYLE.md:71-144]()

## Namespaces and Auto Usage

### Namespaces
Namespaces must be all lowercase, formatted without a preceding newline on the opening brace, and unindented inside [CODINGSTYLE.md:158-169]():

```cpp
namespace my_namespace {
...
} // namespace my_namespace
```

### Keyword `auto`
- Do not use `auto` for primitive types like `int`, `float`, or `std::string` [CODINGSTYLE.md:148]().
- Use `auto` only when types are obvious from context (e.g., `auto foo = Foo::create()`) or excessively verbose (e.g., iterators) [CODINGSTYLE.md:150-152]().
- Capture pointers explicitly as `auto*` [CODINGSTYLE.md:154]().
- Use `const auto&` in range-based loops to prevent redundant copies [CODINGSTYLE.md:156]().

Sources: [CODINGSTYLE.md:146-170]()

## Comments and Code Formatting

- Regular comments use `//` (even for multi-line blocks), avoiding `/* */` except for Doxygen documentation (`/** */`) [CODINGSTYLE.md:198-201]().
- Comments should explain *why* code exists rather than *what* it executes [CODINGSTYLE.md:191-193]().
- Translator notes must follow the `// l10n:` convention [CODINGSTYLE.md:203]().
- Control flow statements (`if`, `while`, `switch`, `for`) require a space before the opening parenthesis [CODINGSTYLE.md:226-236](), whereas function calls must not include a space between the name and parentheses [CODINGSTYLE.md:238-242]().

Sources: [CODINGSTYLE.md:189-243]()

## Contribution and Pull Request Practices

Contributors must adhere to established GitHub contribution guidelines:

- **Bug Reports:** File issues in English on GitHub, providing environment specifications, steps to reproduce, and core dumps or `gdb` backtraces when applicable [CONTRIBUTING.md:3-28]().
- **Commit Messages:** Summarize changes in under 72 characters on the first line, followed by a blank line and a detailed description [CONTRIBUTING.md:49-53](). Reference issues using `Closes #xyz` [CONTRIBUTING.md:54-56]().
- **Pull Requests:** Avoid merge commits within pull requests by using `git rebase`, squash related commits, and test code before submission [CONTRIBUTING.md:42-65]().

Sources: [CONTRIBUTING.md:3-67]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/fonts/shadow.png
- data/images/engine/fonts/white.png
- src/editor/tilebox.cpp
- src/editor/tilebox.hpp
- src/editor/toolbar_widget.cpp
- src/gui/mousecursor.cpp
- src/gui/mousecursor.hpp
- src/supertux/console.cpp
- src/supertux/console.hpp
- src/supertux/debug.cpp
- src/supertux/debug.hpp
- src/supertux/info_box.cpp
- src/supertux/info_box.hpp
- src/supertux/info_box_line.cpp
- src/supertux/info_box_line.hpp
- src/supertux/menu/debug_menu.cpp
- src/supertux/menu/debug_menu.hpp
- src/supertux/resources.cpp
- src/supertux/resources.hpp
- src/supertux/tile_manager.cpp
- src/supertux/tile_manager.hpp
- src/video/font_ptr.hpp
- tools/build-addon-index.py
- tools/font-add-border.py
- tools/levelconverter-0.0.6_0.0.7.py
- tools/levelconverter-0.1.3_0.2.0.pl
- tools/levelconverter-0.1.3_0.2.0.scm
- tools/sexpr.py
- tools/tilemanager/Application.cs
- tools/tilemanager/Lexer.cs
- tools/tilemanager/LispWriter.cs
- tools/tilemanager/Makefile
- tools/tilemanager/Parser.cs
- tools/tilemanager/README
- tools/tilemanager/TODO
- tools/tilemanager/Tile.cs
- tools/tilemanager/TileSet.cs
- tools/tilemanager/tiler.glade
- tools/upload_supertux_wiki.sh

</details>



This page documents the development tools, in-game console implementation, debug mechanisms, and utility scripts available in SuperTux to assist developers with testing, debugging, and asset management. For build configuration details, see [Build Configuration](#11.1).

## In-Game Console

The SuperTux in-game console provides a runtime command-line interface powered by the Squirrel scripting language. It enables developers to execute helper functions, inspect states, and manipulate gameplay objects on the fly.

### Architecture and Execution

The console subsystem is managed by `Console` and `ConsoleBuffer` in `src/supertux/console.hpp` and `src/supertux/console.cpp`. When commands are entered, `Console::execute_script` compiles and runs them inside a dedicated Squirrel thread (`ssq::VM`) initialized with a custom root table loaded from `scripts/console.nut` [src/supertux/console.cpp:143-191]().

```mermaid
flowchart TD
    subgraph "Console Core Space"
        CB["ConsoleBuffer::addLine"]
        Con["Console::execute_script"]
        VM["SquirrelVirtualMachine"]
        Nut["scripts/console.nut"]
    end
    
    subgraph "Game Entity Space"
        GameSession["GameSession"]
        Level["Level"]
        Sector["Sector"]
        Player["Player (Tux)"]
    end
    
    CB --> Con
    Con --> VM
    VM --> Nut
    Nut -->|"flip() / finish()"| Level
    Nut -->|"grow() / fire()"| Player
    Level --> Sector
    Sector --> Player
```
Sources: [src/supertux/console.hpp:33-131](), [src/supertux/console.cpp:143-191]()

### Console Commands

Common helper functions exposed via `scripts/console.nut` include:
- **Game State**: `flip()`, `finish()`, `edit()`, `play()`, `worldmapfinish()`
- **Player Status**: `grow()`, `shrink()`, `fire()`, `ice()`, `air()`, `earth()`, `make_invincible()`, `kill()`, `lifeup()`, `none()`
- **Utility**: `functions()`, `functions(obj)`

Sources: [src/supertux/console.cpp:143-191]()

---

## Debug Flags and Debug Menu

The `DebugMenu` class (`src/supertux/menu/debug_menu.cpp`) exposes runtime toggles and options for developers to inspect internal engine behaviors, rendering metrics, and physics collisions.

### Debug Menu Options

The debug menu provides interactive toggles for:
- **Game Speed**: Multipliers ranging from 5% to 3000% via `DebugMenu::DebugMenu` [src/supertux/menu/debug_menu.cpp:33-86]().
- **Collision Rects**: Toggles `g_debug.show_collision_rects` [src/supertux/menu/debug_menu.cpp:67]().
- **Worldmap Path**: Toggles `g_debug.show_worldmap_path` [src/supertux/menu/debug_menu.cpp:68]().
- **Resource Reloading**: Triggers `Resources::reload_all()` to hot-reload fonts, textures, sprites, and tilesets [src/supertux/menu/debug_menu.cpp:79-80](), [src/supertux/resources.cpp:34-42]().
- **Texture Cache Dump**: Calls `TextureManager::current()->debug_print()` [src/supertux/menu/debug_menu.cpp:82]().

```mermaid
flowchart TD
    subgraph "UI Space"
        DM["DebugMenu::DebugMenu"]
    end
    
    subgraph "Engine Debug Space"
        Config["g_config"]
        Debug["g_debug"]
        Res["Resources::reload_all"]
        TexMan["TextureManager::current"]
    end
    
    DM -->|"adjust speed"| Debug
    DM -->|"toggle colliders"| Debug
    DM -->|"reload assets"| Res
    DM -->|"dump cache"| TexMan
    DM -->|"save state"| Config
```
Sources: [src/supertux/menu/debug_menu.cpp:33-96](), [src/supertux/resources.cpp:34-42]()

---

## Development Utility Scripts and Tools

SuperTux includes standalone utilities located under `tools/` for asset pipeline management, tileset editing, and wiki maintenance.

### TileManager Tool

The `tilemanager` application located in `tools/tilemanager/` is a C#/GTK tool used to inspect, create, and modify SuperTux tilesets (`.strf` and `.stgt` files).

- **`Application.cs`**: Main GTK window controller handling tile set loading (`LoadTileSet`), image importing (`OnImportImage`), and tileset remapping [tools/tilemanager/Application.cs:9-140]().
- **Glade Interface**: Uses `tools/tilemanager/tiler.glade` to layout menus, dialogs, and drawing areas [tools/tilemanager/Application.cs:91-103](), [tools/tilemanager/tiler.glade:1-176]().

Sources: [tools/tilemanager/Application.cs:1-157](), [tools/tilemanager/tiler.glade:1-176]()

### Wiki Upload Script

The `tools/upload_supertux_wiki.sh` script automates uploading media files to the SuperTux MediaWiki instance via `curl` and cookie-based authentication.

```bash
./tools/upload_supertux_wiki.sh [--overwrite] filename.png "Description"
```

Sources: [tools/upload_supertux_wiki.sh:1-110]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .ci_scripts/build_appimage.sh
- .ci_scripts/deploy.sh
- .ci_scripts/package.sh
- .github/workflows/gnulinux.yml
- .github/workflows/lint.yml
- .github/workflows/macos.yml
- .github/workflows/scripting.yml
- .github/workflows/translation_templates.yml
- .github/workflows/translations.yml
- .github/workflows/wasm.yml
- .github/workflows/wiki.yml
- .github/workflows/windows.yml
- CMakeLists.txt
- makepot.sh
- mk/cmake/SuperTux/BuildCPack.cmake
- mk/cmake/SuperTux/BuildInstall.cmake
- mk/cppcheck/include/SDL.h
- mk/emscripten/template.html.in
- src/main.cpp
- src/math/rect.cpp
- src/math/rect.hpp
- src/math/rectf.cpp
- src/math/rectf.hpp
- src/math/size.cpp
- src/math/size.hpp
- src/math/sizef.cpp
- src/math/sizef.hpp
- src/port/emscripten.hpp
- src/supertux/error_handler.cpp
- src/supertux/error_handler.hpp
- src/util/gettext.hpp
- src/util/reader_collection.cpp
- src/util/reader_collection.hpp
- src/util/reader_document.cpp
- src/util/reader_document.hpp
- src/util/reader_iterator.cpp
- src/util/reader_iterator.hpp
- src/util/reader_mapping.cpp
- src/util/reader_mapping.hpp
- src/util/reader_object.cpp
- src/util/reader_object.hpp
- tools/extract_strings.py

</details>



## Purpose and Scope

The SuperTux testing framework provides automated validation for core engine components, mathematical structures, and utility parsers. Unit tests are located within the `tests/unit` directory tree and are integrated into the build configuration via CMake (`[CMakeLists.txt:38-50]`). The primary scope of testing is to ensure mathematical correctness, robust configuration parsing, and prevent regressions in fundamental subsystems without requiring a full graphical context or game loop initialization.

Sources: `[CMakeLists.txt:38-50]()`

## Test Directory Layout and Structure (`tests/unit`)

The test suite isolates functional units of the codebase. The directory layout maps directly to corresponding source modules under `src/`:

- `tests/unit/math/`: Validates vector operations, bounding boxes, and geometric routines such as `Rectf` (`[src/math/rectf.hpp:30-41]()`).
- `tests/unit/util/`: Tests S-expression parsing, data structures, and reader mapping logic (`[src/util/reader_mapping.cpp:30-35]()`).

Each test module links against specific source files to exercise edge cases, input boundary conditions, and state serialization.

Sources: `[src/math/rectf.hpp:30-41]`, `[src/util/reader_mapping.cpp:30-35]()`

## CMake Build Integration and Test Targets

Unit testing in SuperTux is controlled through CMake configuration flags. The build system defines options to toggle testing compilation, which can be disabled or enabled during configuration (`[.github/workflows/gnulinux.yml:197-197]()`).

Title: Test Target Build Flow
```mermaid
graph TD
    CMakeConfig["CMakeConfiguration"] --> CMakeLists["CMakeLists.txt"]
    CMakeLists --> BuildTestingOpt["BUILD_TESTING_Option"]
    BuildTestingOpt -->|Enabled| TestTarget["TestExecutableTarget"]
    TestTarget --> CTestRunner["CTestExecution"]
```
Sources: `[CMakeLists.txt:38-50]`, `[.github/workflows/gnulinux.yml:197-197]()`

When testing is active, the build system generates test executables and registers them with CTest, allowing developers to execute the test suites locally via `ctest` or through direct binary execution.

Sources: `[CMakeLists.txt:38-50]()`

## Core Coverage Areas and Code Entities

The test suite focuses on non-graphics subsystems that handle deterministic calculations and data serialization. Key entities covered by unit tests include:

1. **Math Types**: Geometric classes like `Rectf` (`[src/math/rectf.hpp:30-41]()`) are tested for intersection, containment (`[src/math/rectf.hpp:118-120]()`), scaling (`[src/math/rectf.hpp:162-170]()`), and coordinate transformations.
2. **Configuration and Readers**: S-expression document readers and mapping utilities such as `ReaderMapping` (`[src/util/reader_mapping.cpp:30-35]()`) are evaluated for robust type retrieval (`[src/util/reader_mapping.cpp:84-111]()`) and error handling on malformed asset files.

Title: Unit Test Component Coverage Map
```mermaid
graph TD
    TestSubsystem["tests/unit"] --> MathTests["Math Subsystem Tests"]
    TestSubsystem --> UtilTests["Utility Subsystem Tests"]
    MathTests --> RectfEntity["Rectf _src/math/rectf.hpp"]
    UtilTests --> ReaderMappingEntity["ReaderMapping _src/util/reader_mapping.cpp"]
    RectfEntity --> ContainsFunc["contains_src/math/rectf.hpp"]
    ReaderMappingEntity --> GetFunc["get_src/util/reader_mapping.cpp"]
```
Sources: `[src/math/rectf.hpp:30-170]`, `[src/util/reader_mapping.cpp:30-111]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/autotiles.satc
- data/images/tiles.strf
- src/editor/button_widget.cpp
- src/editor/button_widget.hpp
- src/editor/editor.cpp
- src/editor/editor.hpp
- src/editor/layers_widget.cpp
- src/editor/layers_widget.hpp
- src/editor/overlay_widget.cpp
- src/editor/overlay_widget.hpp
- src/editor/tool_icon.cpp
- src/editor/tool_icon.hpp
- src/editor/toolbox_widget.cpp
- src/editor/toolbox_widget.hpp
- src/object/draggable_region.cpp
- src/object/draggable_region.hpp
- src/object/player.cpp
- src/object/player.hpp
- src/supertux/autotile.cpp
- src/supertux/autotile.hpp
- src/supertux/autotile_parser.cpp
- src/supertux/autotile_parser.hpp
- src/supertux/game_object_iterator.cpp
- src/supertux/game_object_iterator.hpp
- src/supertux/game_object_manager.cpp
- src/supertux/game_object_manager.hpp
- src/supertux/game_session.cpp
- src/supertux/game_session.hpp
- src/supertux/level.cpp
- src/supertux/level.hpp
- src/supertux/level_parser.cpp
- src/supertux/level_parser.hpp
- src/supertux/levelintro.cpp
- src/supertux/levelintro.hpp
- src/supertux/levelset_screen.cpp
- src/supertux/levelset_screen.hpp
- src/supertux/menu/editor_level_menu.cpp
- src/supertux/menu/editor_level_select_menu.cpp
- src/supertux/menu/editor_level_select_menu.hpp
- src/supertux/menu/editor_levelset_menu.cpp
- src/supertux/menu/editor_levelset_menu.hpp
- src/supertux/menu/editor_levelset_select_menu.cpp
- src/supertux/menu/editor_levelset_select_menu.hpp
- src/supertux/menu/editor_menu.cpp
- src/supertux/menu/editor_menu.hpp
- src/supertux/menu/editor_objectgroup_menu.cpp
- src/supertux/menu/editor_sector_menu.cpp
- src/supertux/menu/editor_sector_menu.hpp
- src/supertux/menu/editor_sectors_menu.cpp
- src/supertux/menu/editor_sectors_menu.hpp
- src/supertux/menu/editor_tilegroup_menu.cpp
- src/supertux/savegame.cpp
- src/supertux/savegame.hpp
- src/supertux/sector.cpp
- src/supertux/sector.hpp
- src/supertux/sector_parser.cpp
- src/supertux/tile.cpp
- src/supertux/tile.hpp
- src/supertux/tile_set.cpp
- src/supertux/tile_set.hpp
- src/supertux/tile_set_parser.cpp
- src/supertux/tile_set_parser.hpp
- src/supertux/title_screen.cpp
- src/supertux/title_screen.hpp
- src/video/canvas.cpp
- src/video/canvas.hpp
- src/video/compositor.cpp
- src/video/compositor.hpp
- src/video/drawing_context.cpp
- src/video/drawing_context.hpp
- src/video/drawing_request.hpp
- src/video/drawing_transform.hpp
- src/video/gl/gl_painter.cpp
- src/video/gl/gl_painter.hpp
- src/video/null/null_painter.cpp
- src/video/null/null_painter.hpp
- src/video/painter.hpp
- src/video/sdl/sdl_painter.cpp
- src/video/sdl/sdl_painter.hpp
- src/worldmap/tux.cpp
- src/worldmap/tux.hpp
- src/worldmap/worldmap.cpp
- src/worldmap/worldmap.hpp
- src/worldmap/worldmap_state.cpp
- src/worldmap/worldmap_state.hpp

</details>



## Purpose and Scope
This page defines codebase-specific terms, terminology, architectural abbreviations, and file-format extensions used throughout the SuperTux engine and level editor. It serves as a technical reference linking conceptual domain names to their concrete C++ classes, data structures, and parser routines.

Sources: [`src/supertux/game_session.cpp:65-106]()`, [`src/editor/editor.hpp:52-54]()`

---

## Core Architecture Jargon

* **GameSession**: The primary runtime screen manager for active gameplay (`GameSession`). It coordinates the active level execution, player state tracking, respawns, pauses, and transition fades.
  Sources: [`src/supertux/game_session.cpp:65-106]()`, [`src/supertux/game_session.hpp:1-58]()`

* **Sector**: A subdivision of a `Level` (`Sector`). Each sector encapsulates its own set of `GameObject` instances, tilemaps, ambient lighting, physics constraints via `CollisionSystem`, and spatial boundary rules.
  Sources: [`src/supertux/sector.hpp:51-60]()`, [`src/supertux/sector.cpp:65-75]()`

* **Player (Tux)**: The primary interactive avatar class (`Player`) inheriting from `MovingSprite`. It manages player inputs, state machines (walking, running, swimming, jumping, small/big/flower bonuses), and hitboxes.
  Sources: [`src/object/player.hpp:50-51]()`, [`src/object/player.cpp:160-193]()`

* **BadGuy**: The abstract base class hierarchy for enemies and hazards in a sector (`BadGuy`).
  Sources: [`src/badguy/badguy.hpp:1-30]()`

* **COLGROUP**: Collision group bitmasks (`COLGROUP_MOVING`, `COLGROUP_STATIC`, `COLGROUP_MOVINGSTATIC`) determining how `MovingObject` instances interact during collision detection phases handled by `CollisionSystem`.
  Sources: [`src/supertux/sector.hpp:110-152]()`

Sources: [`src/supertux/game_session.cpp:65-106](), [`src/supertux/sector.hpp:51-60](), [`src/object/player.hpp:50-51]()`

---

## Editor and GUI Terminology

* **Editor**: The integrated level editing screen (`Editor`) inheriting from `Screen`. It hosts overlay tools, toolboxes, tile selectors, and handles live level testing loops.
  Sources: [`src/editor/editor.hpp:52-54](), [`src/editor/editor.cpp:122-189]()`

* **EditorOverlayWidget**: The central canvas overlay (`EditorOverlayWidget`) responsible for rendering mouse interactions, grid snapping, tile painting (`input_tile`, `input_autotile`), object dragging, and path editing.
  Sources: [`src/editor/overlay_widget.cpp:73-103]()`

* **EditorTilebox**: The UI widget container (`EditorTilebox`) managing tile selection grids, tilegroups, and object catalog categories within the editor toolbox.
  Sources: [`src/editor/editor.hpp:26-28]()`

Sources: [`src/editor/editor.hpp:52-54](), [`src/editor/editor.cpp:122-189](), [`src/editor/overlay_widget.cpp:73-103]()`

---

## File Formats & Extensions

SuperTux relies heavily on custom S-expression formats, JSON-like structures, and asset descriptors parsed via the PhysFS virtual filesystem stack.

| Extension | Description | Key Parsers / Handlers |
| :--- | :--- | :--- |
| **`.stl`** | SuperTux Level file containing S-expression level and sector definitions. | `LevelParser`, `SectorParser` |
| **`.stwm`** | SuperTux Worldmap file defining world navigation and level nodes. | `WorldMap`, `WorldMapSectorParser` |
| **`.sprite`** | Sprite configuration descriptor containing animations, actions, and graphic frames. | `Sprite`, `SpriteManager` |
| **`.strf`** | Tile definition and mapping file specifying attributes (solid, ice, water) and tile IDs. | `TileManager`, `TileSet` [`data/images/tiles.strf:1-17]()` |
| **`.satc`** | Autotile rule set configuration for automatic corner/edge tile matching. | `AutoTile` |
| **`.nut`** | Squirrel script source file used for level cutscenes, triggers, and scripting APIs. | `SquirrelVirtualMachine` |

Sources: [`data/images/tiles.strf:1-17]()`, [`src/worldmap/worldmap.cpp:92-120]()`

---

## System-to-Code Mapping Diagrams

### Game Session Execution Flow (Natural Language to Code Entity Space)
This diagram bridges conceptual game execution phases to their corresponding C++ classes and subsystems.

```mermaid
graph TD
  ActiveGame["Active Level Session"] -->|manages execution| GS[GameSession]
  GS -->|contains active area| SEC[Sector]
  SEC -->|updates and resolves| CS[CollisionSystem]
  SEC -->|ticks entities| PL[Player]
  SEC -->|hosts environment| BG[Background / MusicObject]
  PL -->|reads input from| IM[InputManager]
  GS -->|exposes scripting state| SVM[SquirrelVirtualMachine]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [`src/supertux/game_session.cpp:65-106](), [`src/supertux/sector.hpp:51-60](), [`src/object/player.hpp:50-51]()`

---

### Level Editor Architecture (Natural Language to Code Entity Space)
This diagram maps level editing constructs to their corresponding editor screen components and widget managers.

```mermaid
graph TD
  EditorWorkspace["Level Editor Screen"] -->|subclasses Screen| ED[Editor]
  ED -->|renders canvas and tools| EOW[EditorOverlayWidget]
  ED -->|manages widgets via toolbox| ETW[EditorToolboxWidget]
  ETW -->|manages tile selection| ETB[EditorTilebox]
  ED -->|persists via parser stack| LP[LevelParser]
  ED -->|modifies active world state| LEV[Level]
  LEV -->|contains multiple| SECT[Sector]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [`src/editor/editor.hpp:52-54](), [`src/editor/editor.cpp:122-189](), [`src/editor/overlay_widget.cpp:73-103]()`
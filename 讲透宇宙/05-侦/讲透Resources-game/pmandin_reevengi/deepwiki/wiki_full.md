# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [README](README)
- [configure.ac](configure.ac)
- [src/Makefile.am](src/Makefile.am)
- [src/g_common/game.c](src/g_common/game.c)
- [src/g_common/game.h](src/g_common/game.h)
- [src/g_common/room.c](src/g_common/room.c)
- [src/g_common/room.h](src/g_common/room.h)
- [src/main.c](src/main.c)
- [src/video.c](src/video.c)
- [src/video.h](src/video.h)
- [src/video_opengl.c](src/video_opengl.c)
- [src/view_background.c](src/view_background.c)
- [vs2005/config.h](vs2005/config.h)

</details>



## Purpose and Scope

`reevengi` is a cross-platform asset viewer and game engine implementation targeting Resident Evil 1, 2, and 3 assets [README:1-5](). It enables inspection and execution of original game data structures, including pre-rendered backgrounds (`.TIM`, `.BSS`), 3D skeletal models (`.EMD`), room layouts and collision data (`.RDT`), virtual machine room scripts (`.SCD`), and video streams (`.STR`).

This page serves as the parent overview of the engine's high-level architecture and source layout. Detailed technical documentation for runtime configuration, startup procedures, and view loops is delegated to the child pages:
- [Getting Started and Runtime Options](#1.1)
- [Application Lifecycle and View Modes](#1.2)

---

## High-Level Architecture

The engine initializes through `main()`, detects the specific Resident Evil title and version present in the asset directory, sets up the filesystem abstraction via PhysicsFS, initializes the chosen video backend, and enters the main viewer loop [src/main.c:71-220](). 

```mermaid
graph TD
  subgraph CodeEntitySpace ["Runtime Initialization & Execution Flow"]
    A["main (main.c:71)"] --> B["FS_Init / FS_AddArchive (filesystem.c:80)"]
    B --> C["game_ctor & game_reX_detect (main.c:87)"]
    C --> D["video_soft_init / video_opengl_init (main.c:146)"]
    D --> E["viewer_loop (main.c:222)"]
    E --> F["view_background_input (view_background.c:155)"]
  end
```

Sources: `[src/main.c:71-220]()`, `[src/view_background.c:155-263]()`, `[src/video.c:69-108]()`

---

## Source Directory Map

The codebase is structured into modular subsystems handling game logic, rendering backends, media decoding, and platform-independent utilities [src/Makefile.am:1-33]():

```mermaid
graph LR
  subgraph DirectoryMap ["Source Tree Subsystems"]
        ROOT["src/"] --> GCOM["g_common/ (Game & Room Abstractions)"]
        ROOT --> GRE1["g_re1/ (RE1 Parsers & RDT Sections)"]
        ROOT --> GRE2["g_re2/ (RE2 Parsers & ADT/EMS)"]
        ROOT --> GRE3["g_re3/ (RE3 Parsers & ARD/SLD)"]
        ROOT --> RCOM["r_common/ (Shared Render Structures)"]
        ROOT --> RSFT["r_soft/ (Software Rasterizer & SBuffer)"]
        ROOT --> ROGL["r_opengl/ (OpenGL Backend & Dyngl)"]
        ROOT --> CORE["Root files (main.c, video.c, filesystem.c)"]
  end
```

Sources: `[src/Makefile.am:1-33]()`

---

## Child Pages

For detailed information on specific subsystems and startup sequences, refer to the following child pages:

- **1.1 Getting Started and Runtime Options**: Covers building the project with autotools (`autogen.sh`, `configure`) or Visual Studio 2005, command-line execution arguments (`-basedir`, `-opengl`, `-width`, `-height`), logging facilities, and PhysicsFS patches required for reading Resident Evil 3 archive files (`rofs<n>.dat`).
- **1.2 Application Lifecycle and View Modes**: Details the startup flow in `src/main.c`, automatic game version detection (`game_ctor`, `game_re1_detect`), the core viewer update loop, background vs. movie playback view modes, and high-resolution timing/clock management.

Sources: `[src/main.c:71-220]()`, `[src/video.c:69-108]()`, `[README:1-143]()`

---

# Page: Getting Started and Runtime Options

# Getting Started and Runtime Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [COPYING](COPYING)
- [ChangeLog](ChangeLog)
- [INSTALL](INSTALL)
- [NEWS](NEWS)
- [README](README)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [diff/Makefile.am](diff/Makefile.am)
- [diff/physfs-2.0-rofs.diff](diff/physfs-2.0-rofs.diff)
- [diff/physfs-rofs.diff](diff/physfs-rofs.diff)
- [extra/emd.c](extra/emd.c)
- [extra/rdt.c](extra/rdt.c)
- [extra/tmd.c](extra/tmd.c)
- [src/log.c](src/log.c)
- [src/log.h](src/log.h)
- [src/parameters.c](src/parameters.c)
- [src/parameters.h](src/parameters.h)
- [vs2005/config.h](vs2005/config.h)

</details>



This page details the build configurations, compilation procedures via Autotools and Visual Studio 2005, runtime command-line argument processing, logging infrastructure, and the PhysicsFS patches required to support Resident Evil 3 `rofs` archives.

---

## 1. Build Systems and Compilation

`reevengi` supports two primary build mechanisms: Autotools (for Unix-like systems, MinGW, and Atari FreeMiNT) and a Visual Studio 2005 project for Win32 environments.

### Autotools Build Setup
The Autotools build system uses `autogen.sh` to bootstrap the build files:
* `autogen.sh` invokes `aclocal` with macro directories, `automake`, `autoheader`, and `autoconf` [autogen.sh:1-8]().
* `configure.ac` performs feature and library checks, verifying dependencies for SDL, SDL2, SDL_image, Zlib, PhysicsFS (`libphysfs`), Libxml2 (`libxml-2.0`), and FFmpeg libraries (`libavcodec`, `libavformat`, `libswscale`, `libavutil`) [configure.ac:1-239]().
* It establishes build-system compiler variables (`CC_FOR_BUILD`, `CFLAGS_FOR_BUILD`) to support cross-compilation scenarios [configure.ac:23-38]().

### Visual Studio 2005 Build Setup
For native Windows builds using Visual Studio 2005, a hardcoded configuration header is provided:
* `vs2005/config.h` defines package macros (`PACKAGE_NAME`, `PACKAGE_VERSION`), enables OpenGL and script disassembly (`ENABLE_OPENGL`, `ENABLE_SCRIPT_DISASM`), and maps the `inline` keyword to `_inline` for MSVC compatibility [vs2005/config.h:1-20]().

### Build Configuration Architecture

```mermaid
graph TD
    subgraph Natural Language Space
        A["Autotools Bootstrap"] --> B["Configure Script"]
        C["MSVC 2005 Project"] --> D["Hardcoded Config"]
    end
    subgraph Code Entity Space
        A --> E["autogen.sh"]
        B --> F["configure.ac"]
        C --> G["vs2005/reevengi.vcproj"]
        D --> H["vs2005/config.h"]
    end
```

**Sources:** `autogen.sh` [autogen.sh:1-8](), `configure.ac` [configure.ac:1-239](), `vs2005/config.h` [vs2005/config.h:1-20]()

---

## 2. Runtime Command-Line Parameters

Runtime configuration is managed through the `params_t` structure defined in `src/parameters.h` and instantiated globally in `src/parameters.c`.

### Data Structure and Parsing
* `params_t` holds flags for verbosity (`verbose`), logging target (`log_file`), asset root (`basedir`), view mode (`viewmode`), OpenGL usage (`use_opengl`), aspect ratio (`aspect_x`, `aspect_y`, `aspect_user`), dithering, bilinear filtering, video dimensions, frame-rate dumping, and initial stage/room/camera coordinates [src/parameters.h:31-50]().
* `CheckParm()` iterates over command-line arguments using `ParmPresent()` to locate flags, populating the global `params` structure [src/parameters.c:80-205]().
* `DisplayUsage()` prints help text detailing valid command-line flags and their default values [src/parameters.c:207-231]().

| Flag | Parameter Field | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `-basedir <path>` | `params.basedir` | `.` | Root directory containing game assets [src/parameters.c:35, 58, 114-117]() |
| `-movie` | `params.viewmode` | `VIEWMODE_BACKGROUND` | Switches engine mode to movie playback [src/parameters.c:59, 120-123]() |
| `-opengl` | `params.use_opengl` | `0` | Enables the OpenGL rendering backend [src/parameters.c:37, 60, 125-129]() |
| `-aspect <x>:<y>` | `params.aspect_x/_y` | `4:3` | Forces a specific display aspect ratio [src/parameters.c:38-39, 131-141]() |
| `-verbose <n>` | `params.verbose` | `0` | Sets log output verbosity level [src/parameters.c:36, 56, 102-105]() |
| `-logfile <file>` | `params.log_file` | `reevengi.log` | Specifies the destination log file path [src/parameters.c:57, 107-111]() |
| `-dumpscript` | `params.dump_script` | `0` | Enables bytecode disassembly when loading rooms [src/parameters.c:66, 174-180]() |

**Sources:** `src/parameters.h` [src/parameters.h:1-61](), `src/parameters.c` [src/parameters.c:1-231]()

---

## 3. Logging Subsystem

The logging module provides conditioned console output and file tracing.

### Implementation Details
* `logMsg()` accepts a verbosity threshold `level` and a `printf`-style format string [src/log.c:38-41]().
* If `params.verbose` is less than `level`, the message is suppressed [src/log.c:43-45]().
* When `use_ticks` is enabled via `logEnableTicks()`, timestamps are derived from `SDL_GetTicks()` and prefixed to output records [src/log.c:47-49, 76-79]().
* Messages are emitted to `stdout` and appended to `params.log_file` (with initial truncation on first write) [src/log.c:51-73]().

**Sources:** `src/log.c` [src/log.c:1-79]()

---

## 4. PhysicsFS Extensions for Resident Evil 3 (`rofs`)

To mount and read Resident Evil 3 archive files (`rofs<n>.dat`), `reevengi` relies on a custom PhysicsFS archiver patch (`diff/physfs-rofs.diff` and `diff/physfs-2.0-rofs.diff`).

### Core Structures and Decryption Workflow
* **`ROFSentry`**: Tracks individual file metadata, including `startPos`, `size`, compression flags, and block allocation tables (`block_alloc`, `block_startkey`, `block_length`) [diff/physfs-rofs.diff:42-55]().
* **`ROFSinfo`**: Manages archive-level entries and modification times [diff/physfs-rofs.diff:59-66]().
* **`ROFSfileinfo`**: Maintains active file read cursors, decryption state (`rofs_decrypt_t`), and decompression states (`rofs_depack_t`) [diff/physfs-rofs.diff:84-92]().
* **Decryption Logic**: Bytes are unmasked using a pseudo-random key stream generated by `rofs_next_key()`, indexed through a lookup table `base_array`, and applied via `rofs_decrypt_byte()` [diff/physfs-2.0-rofs.diff:126-165]().

### PhysicsFS Integration Architecture

```mermaid
graph TD
    subgraph Natural Language Space
        A["PhysicsFS Virtual File System"] --> B["ROFS Archive Mount"]
        B --> C["Block Decryption & Decompression"]
    end
    subgraph Code Entity Space
        A --> D["PHYSFS_init"]
        B --> E["ROFS_openArchive"]
        C --> F["rofs_decrypt_byte"]
        C --> G["rofs_depack_block"]
    end
```

**Sources:** `diff/physfs-rofs.diff` [diff/physfs-rofs.diff:1-197](), `diff/physfs-2.0-rofs.diff` [diff/physfs-2.0-rofs.diff:1-232]()

---

# Page: Application Lifecycle and View Modes

# Application Lifecycle and View Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile.am](src/Makefile.am)
- [src/clock.c](src/clock.c)
- [src/clock.h](src/clock.h)
- [src/main.c](src/main.c)
- [src/video.c](src/video.c)
- [src/video.h](src/video.h)
- [src/video_opengl.c](src/video_opengl.c)
- [src/view_background.c](src/view_background.c)
- [src/view_background.h](src/view_background.h)
- [src/view_movie.c](src/view_movie.c)
- [src/view_movie.h](src/view_movie.h)
- [src/view_movie_sdl2.c](src/view_movie_sdl2.c)

</details>



## Purpose and Scope

This page covers the execution flow of `reevengi`, starting from `main()` entry in `src/main.c`, initialization of subsystems, automated game version detection, and entering the main viewer loop. It details how the application handles background inspection versus movie playback view modes, rendering video backends (software vs OpenGL), and manages timing using the game clock subsystem.

---

## Application Initialization and Startup Flow (`main.c`)

When `reevengi` starts, execution begins in `main()` [src/main.c:71] (`src/main.c`). The bootstrap sequence performs parameter verification, initializes the virtual filesystem via PhysicsFS, automatically detects which Resident Evil title's assets are present, sets up the display backend, and enters the primary execution loop.

### Startup Sequence Diagram

```mermaid
graph TD
    A["main(argc, argv)"] --> B["CheckParm(argc, argv)"]
    B --> C["FS_Init(...)"]
    C --> D["FS_AddArchive(params.basedir)"]
    D --> E["game_ctor()"]
    E --> F["game_re1_detect / re2_detect / re3_detect"]
    F --> G{"Game Detected?"}
    G -- "No" --> H["FS_Shutdown & Exit"]
    G -- "Yes" --> I["game_reN_ctor()"]
    I --> J["SDL_Init(SDL_INIT_VIDEO)"]
    J --> K{"params.use_opengl?"}
    K -- "Yes" --> L["video_opengl_init & render_opengl_init"]
    K -- "No" --> M["video_soft_init & render_soft_init"]
    L --> N["video.setVideoMode(...)"]
    M --> N
    N --> O["game->load_font & menu->init"]
    O --> P["clockInit()"]
    P --> Q["View Mode Init (Background/Movie)"]
    Q --> R["viewer_loop() / viewer_update()"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#bbf,stroke:#333,stroke-width:2px
```
*Sources: [src/main.c:71-220]()*

---

## Game Detection and Dispatch

The application queries asset files in the virtual filesystem to identify the target Resident Evil installment. 

1. **`game_ctor()` [src/main.c:87]()**: Allocates a generic `game_t` structure with `major = GAME_UNKNOWN`.
2. **Detection Routines**:
   - `game_re1_detect(game)` [src/main.c:89]() searches for Resident Evil 1 specific directory structures or archives.
   - `game_re2_detect(game)` [src/main.c:92]() checks for RE2 assets.
   - `game_re3_detect(game)` [src/main.c:95]() checks for RE3 assets (`ARD`, `SLD`, etc.).
3. **Game Constructor Selection**: Once the major version is identified (`GAME_RE1`, `GAME_RE2`, or `GAME_RE3`), `main()` dispatches to the respective constructor (`game_re1_ctor`, `game_re2_ctor`, or `game_re3_ctor`) to bind runtime hooks [src/main.c:104-116]().

| Game Version | Detection Function | Constructor Function | Core Asset Containers |
| :--- | :--- | :--- | :--- |
| **Resident Evil 1** | `game_re1_detect` [src/main.c:89]() | `game_re1_ctor` [src/main.c:106]() | `RDT`, `PAK`, `EMD` |
| **Resident Evil 2** | `game_re2_detect` [src/main.c:92]() | `game_re2_ctor` [src/main.c:109]() | `RDT`, `ADT`, `EMS` |
| **Resident Evil 3** | `game_re3_detect` [src/main.c:95]() | `game_re3_ctor` [src/main.c:112]() | `ARD`, `SLD`, `RDT` |

*Sources: [src/main.c:87-116]()*

---

## The Viewer Loop and Frame Update

The core application loop [src/main.c:192-199]() alternates between polling event inputs via `viewer_loop()` and rendering updates via `viewer_update()`.

```mermaid
graph TD
    subgraph "Main Viewer Execution"
        A["viewer_loop()"] --> B{SDL_PollEvent}
        B -- "SDL_QUIT" --> C[Set Quit Flag]
        B -- "SDL_KEYDOWN / Input" --> D["view_background_input / view_movie_input"]
        B -- "SDL_WINDOWEVENT / RESIZE" --> E[Switch Video Mode]
        
        F["viewer_update()"] --> G{View Mode?}
        G -- "VIEWMODE_BACKGROUND" --> H["view_background_update() / draw()"]
        G -- "VIEWMODE_MOVIE" --> I["view_movie_update()"]
        H --> J["video.swapBuffers()"]
        I --> J
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [src/main.c:192-199](), [src/main.c:222-288]()*

---

## View Modes: Background vs. Movie

`reevengi` supports distinct operational view modes controlled by `params.viewmode` [src/main.c:118]().

### Background Mode (`VIEWMODE_BACKGROUND`)
* **Purpose**: Inspects static pre-rendered background rooms (`RDT`), cameras, 3D character skeletons (`EMD`), collision masks (`SCA`), and script triggers (`AOT`).
* **Initialization**: Handled by `view_background_init()` [src/view_background.c:145]().
* **Interactivity**: Users can navigate stages (`KEY_STAGE_UP`/`DOWN`), rooms (`KEY_ROOM_UP`/`DOWN`), cameras (`KEY_CAMERA_UP`/`DOWN`), and manipulate player models or debug views interactively via keyboard mappings [src/view_background.c:155-263]().

### Movie Mode (`VIEWMODE_MOVIE`)
* **Purpose**: Decodes and plays back game FMV cutscenes (`.STR` or container files) using FFmpeg (`libavformat` / `libavcodec`) and custom CD sector emulation [src/view_movie.c:33-42]().
* **Initialization**: Handled by `movie_init()` [src/view_movie.c:167](), which hooks backend-specific refresh, scaling, and update functions depending on whether software or OpenGL rendering is active.
* **CD Emulation**: Supports raw CD sector parsing (`RAW_CD_SECTOR_SIZE` = 2352 bytes, data size = 2048 bytes) for handling platform-specific movie containers [src/view_movie.c:71-78]().

*Sources: [src/view_background.c:145-263](), [src/view_movie.c:33-191]()*

---

## Clock and Timing Management

Timing is handled by a dedicated game clock implementation in `src/clock.c`. It abstracts `SDL_GetTicks()` to allow pausing, time scaling, and accurate elapsed time tracking during inspections.

### Clock Functions and State Flow

```mermaid
graph TD
    A["clockInit()"] --> B["running_time = 0, paused = 0"]
    B --> C["clockGet()"]
    C --> D{"paused?"}
    D -- "Yes" --> E[Return running_time]
    D -- "No" --> F[Return running_time + SDL_GetTicks() - end_pause]
    
    G["clockPause()"] --> H["paused = 1, start_pause = SDL_GetTicks()"]
    H --> I["running_time += start_pause - end_pause"]
    
    J["clockUnpause()"] --> K["paused = 0, end_pause = SDL_GetTicks()"]

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [src/clock.c:30-61](), [src/clock.h:27-40]()*

*Sources: [src/clock.c:30-70](), [src/clock.h:21-41]()*

---

# Page: Game Layer

# Game Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/g_common/Makefile.am](src/g_common/Makefile.am)
- [src/g_common/game.c](src/g_common/game.c)
- [src/g_common/game.h](src/g_common/game.h)
- [src/g_common/menu.c](src/g_common/menu.c)
- [src/g_common/menu.h](src/g_common/menu.h)
- [src/g_common/room.c](src/g_common/room.c)
- [src/g_common/room.h](src/g_common/room.h)
- [src/g_re2/emd.h](src/g_re2/emd.h)

</details>



## Purpose and Scope

The **Game Layer** forms the core state machine and abstraction layer of `reevengi`, providing generalized interfaces for handling game loops, room assets, camera controls, player entities, collision detection, and script dispatch across different major versions of Resident Evil titles. 

This page provides a high-level overview of how `reevengi` abstracts game titles via the `game_t` and `room_t` structures, and links to detailed child pages covering specific title implementations and asset pipelines.

```mermaid
graph TD
    A["Main Application"] --> B["game_t (src/g_common/game.h)"]
    B --> C["room_t (src/g_common/room.h)"]
    B --> D["player_t (src/g_common/player.h)"]
    B --> E["menu_t (src/g_common/menu.h)"]
    C --> F["Resident Evil 1 (Child 2.2)"]
    C --> G["Resident Evil 2 (Child 2.3)"]
    C --> H["Resident Evil 3 (Child 2.4)"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,H default;
```

Sources: `src/g_common/game.h:44-93`, `src/g_common/room.h:56-147`

---

## 2.1 Common Game and Room Model

The central runtime abstractions are defined in `src/g_common/game.h` and `src/g_common/room.h`. The `game_t` structure maintains global application states such as the active stage, room, camera indices, loaded font assets, player references, and debugging menus (`src/g_common/game.h:44-93`). Rooms are represented by `room_t`, which abstracts stage-room loading, background rendering, background masks, camera parameters, camswitches, door triggers, item locations, collision geometry, maps, and script execution (`src/g_common/room.h:56-147`).

For detailed information on these core models, stage navigation, scripting dispatch, and entity management, see [Common Game and Room Model](#2.1).

Sources: `src/g_common/game.h:44-93`, `src/g_common/room.h:56-147`

---

## 2.2 Resident Evil 1 Support

Resident Evil 1 support handles both PC and PlayStation (PS1) variants, managing platform-specific file detection and asset loading strategies. RDT (Room Data Table) files are parsed into distinct functional sections including camera geometry (`RVD`), room identification (`RID`), primitives (`PRI`), walkmesh collision (`SCA`), messages (`MSG`), and events (`EVT`), alongside PAK and EMD model containers.

For full technical details on RE1 asset loading and parsing, see [Resident Evil 1 Support](#2.2).

Sources: `src/g_common/game.h:26-31`

---

## 2.3 Resident Evil 2 Support

Resident Evil 2 support encompasses PC demo, full PC game, and PlayStation variants. It handles complex RDT parsing structures, ADT background archives, EMS model containers, and the decoding of in-game message texts and scripts.

For detailed parsing specifications and structure layouts, see [Resident Evil 2 Support](#2.3).

Sources: `src/g_common/game.h:26-31`

---

## 2.4 Resident Evil 3 Support

Resident Evil 3 support manages PC and PS1 versions, utilizing ARD/SLD container formats, raw CD image sector reading capabilities, and specialized RDT/SCA room and collision parsing.

For deeper technical documentation on RE3 data structures, see [Resident Evil 3 Support](#2.4).

Sources: `src/g_common/game.h:26-31`

---

# Page: Common Game and Room Model

# Common Game and Room Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/g_common/Makefile.am](src/g_common/Makefile.am)
- [src/g_common/game.c](src/g_common/game.c)
- [src/g_common/game.h](src/g_common/game.h)
- [src/g_common/menu.c](src/g_common/menu.c)
- [src/g_common/menu.h](src/g_common/menu.h)
- [src/g_common/player.c](src/g_common/player.c)
- [src/g_common/player.h](src/g_common/player.h)
- [src/g_common/room.c](src/g_common/room.c)
- [src/g_common/room.h](src/g_common/room.h)
- [src/g_common/room_camswitch.c](src/g_common/room_camswitch.c)
- [src/g_common/room_camswitch.h](src/g_common/room_camswitch.h)
- [src/g_common/room_door.c](src/g_common/room_door.c)
- [src/g_common/room_door.h](src/g_common/room_door.h)
- [src/g_common/room_item.c](src/g_common/room_item.c)
- [src/g_common/room_item.h](src/g_common/room_item.h)
- [src/g_common/room_map.c](src/g_common/room_map.c)
- [src/g_common/room_map.h](src/g_common/room_map.h)
- [src/g_common/room_script.c](src/g_common/room_script.c)
- [src/g_common/room_script.h](src/g_common/room_script.h)
- [src/g_re2/emd.h](src/g_re2/emd.h)

</details>



### Purpose and Scope

This page documents the common game and room abstraction layer implemented in the `src/g_common/` module (`[src/g_common/Makefile.am:1-13]()`). This layer provides the base architecture, state machines, and interfaces used across Resident Evil 1, 2, and 3 asset engines (`reevengi`), managing game state, room geometry, player entities, spatial triggers, debugging menus, and script dispatch routines.

Sources:
- `[src/g_common/Makefile.am:1-13]()`

---

## 1. Game Abstraction (`game_t`)

The core game state is encapsulated within the `game_t` structure (`[src/g_common/game.h:44-93]()`). It tracks the major engine version (`game_major_e`), minor variant flags, active stage/room/camera indices, and owns primary global subsystems including the player, active room, and debug menu.

```mermaid
graph TD
    subgraph "Game Lifecycle and State"
        A["game_ctor"] --> B["game_t"]
        B --> C["game_major_e major"]
        B --> D["room_s *room"]
        B --> E["player_s *player"]
        B --> F["menu_s *menu"]
        B --> G["setRoom(game_t*, int, int)"]
    end
```
*Diagram 1: Natural Language to Code Entity Space for `game_t` and Global Subsystems.*

Sources:
- `[src/g_common/game.h:26-93]()`
- `[src/g_common/game.c:82-130]()`

---

## 2. Room and Environment Abstraction (`room_t`)

The `room_t` structure (`[src/g_common/room.h:56-147]`) represents an individual room data file (RDT format). It uses a function-pointer table design pattern to abstract stage-specific implementations for background rendering, camera setup, collision checks, door/item tracking, and script execution.

```mermaid
graph TD
    subgraph "Room Structure and Submodules"
        R["room_t"] --> F["loadFile() / file buffer"]
        R --> C["Camera Subsystem (num_cameras, getCamera, setCamera)"]
        R --> S["Script Engine (scriptInit, scriptExecInst, scriptExec)"]
        R --> D["Doors & Items (doors, items, enterDoor)"]
        R --> M["Map & Collisions (room_map_init, checkCollision)"]
    end
```
*Diagram 2: Natural Language to Code Entity Space for `room_t` Function Pointers and Associated Submodules.*

When a room is loaded via `setRoom` (`[src/g_common/game.c:175-208]()`), the engine allocates the room (`[src/g_common/room.c:76-120]()`), loads its raw file data from PhysicsFS (`[src/g_common/room.c:138-171]()`), initializes spatial boundaries (`[src/g_common/room_map.c:105-140]()`), and dispatches initialization and runtime scripts (`[src/g_common/game.c:204-205]()`).

Sources:
- `[src/g_common/room.h:56-147]()`
- `[src/g_common/room.c:76-120]()`
- `[src/g_common/game.c:175-208]()`

---

## 3. Player Entity Model (`player_t`)

The `player_t` structure (`[src/g_common/player.h:39-79]()`) manages the player character's spatial position (`x, y, z`), orientation angle (`a`), skeleton models (`render_skel_s`), and animation states. 

Movement and kinematic routines (`[src/g_common/player.c:199-256]()`) compute real-time displacement using delta timestamps retrieved from `clockGet()` combined with trigonometric heading updates based on angle `a`.

Sources:
- `[src/g_common/player.h:39-79]()`
- `[src/g_common/player.c:69-119]()`
- `[src/g_common/player.c:199-256]()`

---

## 4. Debug Menu Overlay (`menu_t`)

The `menu_t` structure (`[src/g_common/menu.h:31-39]()`) implements an interactive on-screen debug overlay. Defined through static configuration arrays (`menu_item_t` in `[src/g_common/menu.c:77-99]()`), menu elements bind directly to internal game variables (such as stage indices, camera numbers, and player coordinates) via pointer resolution (`[src/g_common/menu.c:128-164]`).

Sources:
- `[src/g_common/menu.h:31-39]()`
- `[src/g_common/menu.c:77-164]()`

---

## 5. Spatial Subsystems: Camera Switches, Boundaries, and Maps

Spatial transitions and bounds checking are handled by submodules linked during room construction:
- **Camera Switches & Boundaries (`room_camswitch.c`)**: Evaluates polygon inclusion tests (`checkCamSwitch`, `checkBoundary`) against active player coordinates to trigger camera transitions or restrict movement (`[src/g_common/room_camswitch.c:70-181]()`).
- **Room Maps (`room_map.c`)**: Computes bounding boxes across all cameras, switch triggers, and boundaries (`[src/g_common/room_map.c:105-140]`). Supports rendering orthogonal 2D map overlays or perspective 3D room geometries (`[src/g_common/room_map.h:26-34]()`).

Sources:
- `[src/g_common/room_camswitch.c:70-181]()`
- `[src/g_common/room_map.c:105-140]()`
- `[src/g_common/room_map.h:26-34]()`

---

## 6. Script Dispatch and Room Operations

Room scripts are managed via function pointers in `room_t` (`[src/g_common/room.h:108-119]()`). Scripts are categorized into initialization scripts (`ROOM_SCRIPT_INIT`) executed once upon room load, and runtime scripts (`ROOM_SCRIPT_RUN`) executed continuously while the player occupies the room (`[src/g_common/room.h:26-27]()`). The underlying bytecode interpreters handle game events, conditional triggers, item pickups, and door operations.

Sources:
- `[src/g_common/room.h:26-27]()`
- `[src/g_common/room.h:108-119]()`

---

# Page: Resident Evil 1 Support

# Resident Evil 1 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/g_re1/emd.c](src/g_re1/emd.c)
- [src/g_re1/game_re1.c](src/g_re1/game_re1.c)
- [src/g_re1/game_re1.h](src/g_re1/game_re1.h)
- [src/g_re1/game_re1_pc.c](src/g_re1/game_re1_pc.c)
- [src/g_re1/game_re1_ps1.c](src/g_re1/game_re1_ps1.c)
- [src/g_re1/pak.c](src/g_re1/pak.c)
- [src/g_re1/pak.h](src/g_re1/pak.h)
- [src/g_re1/rdt.h](src/g_re1/rdt.h)
- [src/g_re1/rdt_msg.c](src/g_re1/rdt_msg.c)
- [src/g_re1/rdt_msg.h](src/g_re1/rdt_msg.h)
- [src/g_re1/rdt_pri.h](src/g_re1/rdt_pri.h)
- [src/g_re1/rdt_rid.c](src/g_re1/rdt_rid.c)
- [src/g_re1/rdt_rid.h](src/g_re1/rdt_rid.h)
- [src/g_re1/rdt_rvd.c](src/g_re1/rdt_rvd.c)
- [src/g_re1/rdt_rvd.h](src/g_re1/rdt_rvd.h)
- [src/g_re1/rdt_sca.c](src/g_re1/rdt_sca.c)
- [src/g_re1/rdt_sca.h](src/g_re1/rdt_sca.h)
- [src/g_re1/rdt_scd.h](src/g_re1/rdt_scd.h)
- [src/g_re1/rdt_scd_dump.h](src/g_re1/rdt_scd_dump.h)
- [src/g_re2/emd.c](src/g_re2/emd.c)
- [src/g_re3/emd.c](src/g_re3/emd.c)
- [src/g_re3/rdt.h](src/g_re3/rdt.h)
- [src/r_common/render_skel_list.c](src/r_common/render_skel_list.c)

</details>



## Purpose and Scope
This document covers the implementation of Resident Evil 1 (RE1) support within `reevengi`, detailing the detection mechanisms for PC and PlayStation 1 (PS1) editions, variant initialization, asset loading pipelines (PAK archives, BSS background files, EMD 3D models), and the parsing of Room Description Table (`.rdt`) container sub-sections including camera switches (`RVD`), scene collisions (`SCA`), text messages (`MSG`), and scripts (`EVT`).

---

## 1. Game Detection and Asset Loading (PC vs. PS1)

`reevengi` identifies RE1 installations by scanning the working directory for platform-specific files via `game_re1_detect` [src/g_re1/game_re1.c:71-87]. The detection logic checks for PC distribution indicators such as `capcom.ptc` under various country directories (`horr/usa`, `usa`, etc.) and PS1 binary indicators like `ntsc.exe`, `slps_002.22`, or `sles_002.00` [src/g_re1/game_re1.c:35-62].

```mermaid
graph TD
    A["game_re1_detect"] --> B{"File Exists?"}
    B -->|PC Path capcom.ptc| C["game_re1pc_ctor"]
    B -->|PS1 Path slus/sles/slps| D["game_re1ps1_ctor"]
    C --> E["room_re1pc_init"]
    D --> F["room_re1ps1_init"]
    E --> G["load_background (PAK)"]
    F --> H["load_background (BSS)"]
    G --> I["pak_depack & background_tim_load"]
    H --> J["background_bss_load"]

    subgraph "Code Space"
    C
    D
    E
    F
    G
    H
    I
    J
    end
```
*Sources: [src/g_re1/game_re1.c:35-87](), [src/g_re1/game_re1_pc.c:124-152](), [src/g_re1/game_re1_ps1.c:113-138]() *

Depending on the detected minor version (`GAME_RE1_PC_GAME`, `GAME_RE1_PS1_GAME`, `GAME_RE1_PS1_DEMO`, etc.), constructors allocate paths for rooms, enemy/player models (`EMD`), and movie containers (`.avi` for PC, `.str` for PS1):
* **PC Initialization**: `game_re1pc_ctor` sets up country code indices, movie lists, and font paths (`fontus.tim`) [src/g_re1/game_re1_pc.c:124-144]. Backgrounds are stored inside compressed `stageX/rcXYZ.pak` files. `load_pak_bg` reads the PhysFS stream (`FS_makeRWops`), unpacks it using `pak_depack`, and loads the resulting TIM image via `background_tim_load` [src/g_re1/game_re1_pc.c:233-252].
* **PS1 Initialization**: `game_re1ps1_ctor` configures PS1-specific movie arrays and model loaders [src/g_re1/game_re1_ps1.c:113-130]. Backgrounds are loaded from `.bss` files utilizing `background_bss_load` [src/g_re1/game_re1_ps1.c:191-211].

Sources: [src/g_re1/game_re1.c:35-117](), [src/g_re1/game_re1_pc.c:50-252](), [src/g_re1/game_re1_ps1.c:49-211]()

---

## 2. RDT Container Format and Sub-sections

Room layout, geometry, collision, cameras, and scripts in RE1 are encapsulated within `.rdt` files. The room constructor `rdt1_room_ctor` instantiates room parsing structures [src/g_re1/rdt.h:57], controlled by `rdt1_header_t` [src/g_re1/rdt.h:46-54]. The header exposes an array of offsets (`offsets[19]`) pointing to different functional blocks.

```mermaid
graph TD
    A["rdt1_header_t"] --> B["offsets[RDT1_OFFSET_CAM_SWITCHES] -> RVD"]
    A --> C["offsets[RDT1_OFFSET_COLLISION] -> SCA"]
    A --> D["offsets[RDT1_OFFSET_TEXT] -> MSG"]
    A --> E["offsets[RDT1_OFFSET_ROOM_SCRIPT] -> EVT/SCD"]
    B --> F["rdt1_rvd_getCamSwitch"]
    C --> G["rdt1_sca_init / rdt1_sca_drawMapCollision"]
    D --> H["rdt1_msg_getText"]
    E --> I["rdt1_scd_scriptDump"]

    subgraph "Code Space"
    A
    B
    C
    D
    E
    F
    G
    H
    I
    end
```
*Sources: [src/g_re1/rdt.h:46-54](), [src/g_re1/rdt_rvd.c:42-50](), [src/g_re1/rdt_sca.c:55-207](), [src/g_re1/rdt_msg.c:51-244]() *

### Key RDT Sub-sections
* **RVD (Camera Switches / Boundaries)**: Managed in `src/g_re1/rdt_rvd.c`. `rdt1_rvd_getNumCamSwitches` and `rdt1_rvd_getCamSwitch` parse transition rectangles (`rdt1_rvd_t`) that trigger camera changes or room boundaries when the player intersects them [src/g_re1/rdt_rvd.c:42-50].
* **RID (Room Image / Camera Descriptors)**: Contains view parameters, projection matrices, and camera positions for each camera angle in the room.
* **PRI (Priority Masks)**: Depth and sorting masks used by the software and hardware renderers to correctly draw characters behind background elements.
* **SCA (Scene Collision Array)**: Managed in `src/g_re1/rdt_sca.c`. `rdt1_sca_init` parses collision headers (`rdt1_sca_header_t`) and elements (`rdt1_sca_element_t`) defining walk-mesh rectangles and circles (`RDT_SCA_RECT`, `RDT_SCA_CIRC`) [src/g_re1/rdt_sca.c:36-95]. `rdt1_sca_drawMapCollision` renders wireframe debug shapes for the collision mesh [src/g_re1/rdt_sca.c:118-207].
* **MSG (Text Messages)**: Managed in `src/g_re1/rdt_msg.c`. `rdt1_msg_getText` decodes indexed text strings, handling control codes for carriage returns (`0x02`), pauses (`0x03`), questions (`0x08`), and localized accented characters [src/g_re1/rdt_msg.c:51-219]. Message block lengths are determined dynamically by `getTextBlockLength` [src/g_re1/rdt_msg.c:224-244].
* **EVT (Room Scripts / SCD Bytecode)**: Executable bytecode scripts handling object interactions, door transitions, and entity triggers, parsed via `rdt1_scd_scriptDump` [src/g_re1/rdt_scd_dump.h:33].

Sources: [src/g_re1/rdt.h:25-60](), [src/g_re1/rdt_rvd.c:37-126](), [src/g_re1/rdt_sca.c:35-207](), [src/g_re1/rdt_msg.c:29-244]()

---

## 3. PAK and EMD Formats

### PAK Archive Format
PC background assets (`.pak`) wrap standard TIM graphics files compressed using Capcom's proprietary LZ-based algorithm. `pak_depack` handles decompression of the input `SDL_RWops` stream into a raw memory buffer (`dstBuffer`) prior to parsing by `background_tim_load` [src/g_re1/game_re1_pc.c:233-252].

### EMD Model Format
3D skeletal models and enemy meshes (`.emd`) are parsed via `model_emd_load` for PC/PS1 models [src/g_re1/emd.c:123-154]. 

An EMD file contains:
1. **Embedded TIM Texture**: Located via directory offsets at the end of the file (`EMD_TIM`), loaded into a power-of-two `render_texture_t` via `texture->load_from_tim` [src/g_re1/emd.c:130-140].
2. **Skeleton & Hierarchy**: Extracted via `emd_load_render_skel` using `EMD_SKELETON` offsets, defining relative joint positions (`emd_skel_relpos_t`) and animation frames [src/g_re1/emd.c:156-187].
3. **Meshes**: Triangles and vertices (`emd_vertex_t`, `emd_triangle_t`) referenced under `EMD_MESHES`, mapping vertex arrays, normals, and UV texture coordinates onto `render_mesh_t` objects [src/g_re1/emd.c:188-250].

Sources: [src/g_re1/game_re1_pc.c:233-252](), [src/g_re1/emd.c:30-154](), [src/g_re1/emd.c:156-250]()

---

# Page: Resident Evil 2 Support

# Resident Evil 2 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/g_re1/rdt.c](src/g_re1/rdt.c)
- [src/g_re2/ems.c](src/g_re2/ems.c)
- [src/g_re2/ems.h](src/g_re2/ems.h)
- [src/g_re2/game_re2.c](src/g_re2/game_re2.c)
- [src/g_re2/game_re2.h](src/g_re2/game_re2.h)
- [src/g_re2/game_re2_pc_demo.c](src/g_re2/game_re2_pc_demo.c)
- [src/g_re2/game_re2_pc_game.c](src/g_re2/game_re2_pc_game.c)
- [src/g_re2/game_re2_pc_game.h](src/g_re2/game_re2_pc_game.h)
- [src/g_re2/game_re2_ps1.c](src/g_re2/game_re2_ps1.c)
- [src/g_re2/rdt.c](src/g_re2/rdt.c)
- [src/g_re2/rdt.h](src/g_re2/rdt.h)
- [src/g_re2/rdt_esp.h](src/g_re2/rdt_esp.h)
- [src/g_re2/rdt_lit.h](src/g_re2/rdt_lit.h)
- [src/g_re2/rdt_rid.c](src/g_re2/rdt_rid.c)
- [src/g_re2/rdt_rvd.c](src/g_re2/rdt_rvd.c)
- [src/g_re2/rdt_sca.c](src/g_re2/rdt_sca.c)
- [src/g_re2/rdt_sca.h](src/g_re2/rdt_sca.h)
- [src/g_re3/rdt.c](src/g_re3/rdt.c)

</details>



This page details the implementation of Resident Evil 2 support within `reevengi`, covering multi-platform variant detection (PC demo, PC full game, and PS1 variants), `RDT` room parsing, background depacking (`ADT`, `BSS`, and `ROOMCUT.BIN`), skeletal model loading (`EMD`/`EMS`), scene collision arrays (`SCA`), and message/script dispatch.

---

### 1. Variant Detection and Initialization

The engine detects Resident Evil 2 variants by scanning the base directory for signature files using the `game_detect` table defined in `src/g_re2/game_re2.c:35-67` [src/g_re2/game_re2.c:35-67](). The function `game_detect` iterates over known relative file paths (such as `pl0/zmovie/r108l.bin` for the PC Leon game or `slus_004.21` for the US PS1 release) and configures the `game_t` major and minor fields `[src/g_re2/game_re2.c:75-91]()`.

Once the specific variant is identified, `game_re2_ctor` instantiates the appropriate platform-specific handlers:
- **PS1 Variants**: Routed via `game_re2ps1_ctor` in `src/g_re2/game_re2_ps1.c:122-149` [src/g_re2/game_re2_ps1.c:122-149]().
- **PC Demo Variants**: Routed via `game_re2pcdemo_ctor` in `src/g_re2/game_re2_pc_demo.c:82-94` [src/g_re2/game_re2_pc_demo.c:82-94]().
- **PC Full Game Variants**: Routed via `game_re2pcgame_ctor` in `src/g_re2/game_re2_pc_game.c:126-179` [src/g_re2/game_re2_pc_game.c:126-179]().

```mermaid
graph TD
    A["game_re2_detect"] --> B["game_detect table"]
    B --> C{Variant Match?}
    C -->|PC Game Leon/Claire| D["game_re2pcgame_ctor"]
    C -->|PC Demo| E["game_re2pcdemo_ctor"]
    C -->|PS1 Variants| F["game_re2ps1_ctor"]
    D --> G["rdt2_room_ctor"]
    E --> G
    F --> G
```
*Sources: `src/g_re2/game_re2.c:35-123`, `src/g_re2/game_re2_ps1.c:122-149`, `src/g_re2/game_re2_pc_demo.c:82-94`, `src/g_re2/game_re2_pc_game.c:126-179`*

---

### 2. RDT Parsing and Room Architecture

Room files (`.RDT`) encapsulate geometry, cameras, lighting, collision data, text messages, and SCD bytecode scripts for a specific room. The room constructor `rdt2_room_ctor` in `src/g_re2/rdt.c:49-102` sets up function pointers for cameras (`getNumCameras`, `getCamera`), camera switches (`getNumCamSwitches`, `getCamSwitch`), masks (`initMasks`, `drawMasks`), text lookup (`getText`), collision querying, and script initialization.

The layout of an RDT file is defined by `rdt2_header_t` in `src/g_re2/rdt.h:44-50`:

| Field Index | Offset Constant | Description |
| :--- | :--- | :--- |
| `offsets[6]` | `RDT2_OFFSET_COLLISION` | Scene Collision Array (SCA) |
| `offsets[7]` | `RDT2_OFFSET_CAMERAS` | Camera Data (RID) |
| `offsets[8]` | `RDT2_OFFSET_CAM_SWITCHES` | Camera Switch Triggers (RVD) |
| `offsets[9]` | `RDT2_OFFSET_CAM_LIGHTS` | Camera Lighting (LIT) |
| `offsets[13]` | `RDT2_OFFSET_TEXT_LANG1` | Language 1 Text Messages |
| `offsets[14]` | `RDT2_OFFSET_TEXT_LANG2` | Language 2 Text Messages |
| `offsets[16]` | `RDT2_OFFSET_INIT_SCRIPT` | Room Initialization SCD Script |
| `offsets[17]` | `RDT2_OFFSET_ROOM_SCRIPT` | Room Main SCD Script |
| `offsets[18]` | `RDT2_OFFSET_ANIMS` | Animation / ESP Sprite Data |

*Sources: `src/g_re2/rdt.c:49-102`, `src/g_re2/rdt.h:25-50`*

---

### 3. Backgrounds and Compressed Formats

Resident Evil 2 uses varying container and compression formats for pre-rendered backgrounds depending on the target platform:

1. **PC Demo (`.adt`)**: Backgrounds and camera masks are stored in `common/stage%d/rc%d%02x%1x.adt` and loaded via `load_adt_bg` using `adt_depack` [src/g_re2/game_re2_pc_demo.c:137-167]().
2. **PS1 (`.bss`)**: PS1 backgrounds are stored as block-based stream files (`.bss`) under `common/bss/` or `res2/zcommon/bss%s/`, processed via `background_bss_load` [src/g_re2/game_re2_ps1.c:49-54, 175-197]().
3. **PC Full Game (`ROOMCUT.BIN`)**: The PC release aggregates all background cuts into a single archive file indexed by `init_images` [src/g_re2/game_re2_pc_game.c:55, 199-241](). Offset and length arrays are parsed from the header to extract individual background chunks on demand.

```mermaid
graph TD
    A["load_background"] --> B{Game Variant?}
    B -->|PC Demo| C["adt_depack (src/g_re2/game_re2_pc_demo.c)"]
    B -->|PS1 Game| D["background_bss_load (src/g_re2/game_re2_ps1.c)"]
    B -->|PC Full Game| E["init_images / ROOMCUT.BIN (src/g_re2/game_re2_pc_game.c)"]
    C --> F["render.createTexture"]
    D --> F
    E --> F
```
*Sources: `src/g_re2/game_re2_pc_demo.c:137-167`, `src/g_re2/game_re2_ps1.c:175-197`, `src/g_re2/game_re2_pc_game.c:199-241`*

---

### 4. Models, EMD, and EMS Formats

Player and enemy 3D models consist of skeletal hierarchies and polygonal meshes combined with texture blocks (`.TIM`). 
- **PC Demo/Game**: Models are loaded directly from loose files or extracted via `load_model` in `src/g_re2/game_re2_pc_demo.c:217-255` using separate `.emd` and `.tim` paths.
- **PS1 Formats**: PS1 assets often utilize multi-model container structures mapped by `ems_getModel` (`ems.c`/`ems.h`), where `load_model` extracts specific sub-offsets from the `.ems` index table before calling `model_emd2_load` [src/g_re2/game_re2_ps1.c:199-253]().

*Sources: `src/g_re2/game_re2_pc_demo.c:217-255`, `src/g_re2/game_re2_ps1.c:199-253`*

---

### 5. Scene Collision Array (SCA) and Message Decoding

Scene collision parsing (`rdt2_sca_init`, `rdt2_sca_drawMapCollision`, and `rdt2_sca_checkCollision`) evaluates floor bounds, walls, and walkable geometry using `rdt2_sca_header_t` and `rdt2_sca_element_t` structures defined in `src/g_re2/rdt_sca.c:38-50` [src/g_re2/rdt_sca.c:38-50](). Collisions support various geometric primitives (rectangles, triangles, ellipses, and circles) determined by the element type flags `[src/g_re2/rdt_sca.c:154-246]()`.

Text message decoding is handled during room post-load (`displayTexts` in `src/g_re2/rdt.c:118-143`) via language offsets (`RDT2_OFFSET_TEXT_LANG1` and `RDT2_OFFSET_TEXT_LANG2`), delegating string retrieval to `room->getText` `[src/g_re2/rdt.c:72, 130-142]()`.

*Sources: `src/g_re2/rdt_sca.c:38-246`, `src/g_re2/rdt.c:72, 118-143`*

---

# Page: Resident Evil 3 Support

# Resident Evil 3 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/g_re3/ard.c](src/g_re3/ard.c)
- [src/g_re3/ard.h](src/g_re3/ard.h)
- [src/g_re3/cd_raw.c](src/g_re3/cd_raw.c)
- [src/g_re3/game_re3.c](src/g_re3/game_re3.c)
- [src/g_re3/game_re3.h](src/g_re3/game_re3.h)
- [src/g_re3/game_re3_pc.c](src/g_re3/game_re3_pc.c)
- [src/g_re3/game_re3_ps1_game.c](src/g_re3/game_re3_ps1_game.c)
- [src/g_re3/rdt_sca.c](src/g_re3/rdt_sca.c)
- [src/g_re3/rdt_sca.h](src/g_re3/rdt_sca.h)
- [src/g_re3/sld.c](src/g_re3/sld.c)
- [src/g_re3/sld.h](src/g_re3/sld.h)

</details>



## Purpose and Scope

This page documents the implementation of Resident Evil 3: Nemesis (RE3) support within `reevengi`, covering both PC (demo and full game) and PlayStation 1 (PS1) variants. It details game version detection, archive container parsing (`ARD` and `ROFS`), compression algorithms (`SLD`), raw CD-ROM sector mappings, and room data structures including scene collision arrays (`SCA`).

Sources: `src/g_re3/game_re3.c:1-20`, `src/g_re3/game_re3_pc.c:1-20`, `src/g_re3/game_re3_ps1_game.c:1-21`

---

## Game Variants and Detection

The engine detects Resident Evil 3 editions by checking for specific executable or archive files inside the base directory using `game_detect_t` definitions [src/g_re3/game_re3.c:34-50](). The detection routine `game_re3_detect` iterates through known signatures to assign the major and minor game flags [src/g_re3/game_re3.c:58-74]().

Supported minor versions include:
- `GAME_RE3_PC_GAME`: Identified by `rofs2.dat` [src/g_re3/game_re3.c:35]()
- `GAME_RE3_PC_DEMO`: Identified by `rofs1.dat` [src/g_re3/game_re3.c:36]()
- `GAME_RE3_PS1_GAME`: Identified by regional executables such as `sles_025.30`, `slps_023.00`, or `slus_009.23` [src/g_re3/game_re3.c:38-46]()

```mermaid
graph TD
    start ["game_detect_t"] --> check {"game_file_exists()"}
    check -->|rofs2.dat| pc_game ["GAME_RE3_PC_GAME"]
    check -->|rofs1.dat| pc_demo ["GAME_RE3_PC_DEMO"]
    check -->|sles_xxx/slus_xxx| ps1_game ["GAME_RE3_PS1_GAME"]
    pc_game --> ctor ["game_re3pc_ctor()"]
    pc_demo --> ctor
    ps1_game --> ps1_ctor ["game_re3ps1game_ctor()"]
```
*Figure 1: RE3 Game Detection and Constructor Routing*

Sources: `src/g_re3/game_re3.c:34-74`, `src/g_re3/game_re3.h:26-31`

---

## PC Architecture and Virtual Filesystem

For the PC versions, asset streaming relies on `ROFS` archives (`rofs1.dat` through `rofs15.dat`) mounted during initialization in `game_re3pc_ctor` [src/g_re3/game_re3_pc.c:141-151](). Depending on whether it is a demo or full release, movie lists and model constraints are configured [src/g_re3/game_re3_pc.c:153-166]().

Background images for PC rooms are stored as JPEG files (`data_a/bss/r%d%02x%02x.jpg`) and loaded via `load_jpg_bg` using `SDL_RWops` and `SDL_image` [src/g_re3/game_re3_pc.c:62,218-244](). Room collision masks are stored in `.sld` containers [src/g_re3/game_re3_pc.c:63]().

Sources: `src/g_re3/game_re3_pc.c:62-175,218-244`

---

## PS1 Archive Room Data (ARD) Containers

PlayStation 1 room files are bundled into Archive Room Data (`.ard`) containers. The function `ard_loadRdtFile` extracts specific embedded sub-files (such as the Room Database / `RDT` file, designated by `RE3_ARD_RDT`) from the archive [src/g_re3/ard.c:39-42]().

The container format uses an `ard_header_t` to specify object counts, followed by `ard_object_t` entries detailing lengths aligned to 2048-byte (`0x800`) CD sectors [src/g_re3/ard.h:31-40](), [src/g_re3/ard.c:74-87]().

```mermaid
graph TD
    subgraph ARD_File ["ARD Container"]
        hdr["ard_header_t (count)"]
        obj0["ard_object_t (object 0)"]
        obj1["ard_object_t (object 1)"]
        objN["ard_object_t (RE3_ARD_RDT = 8)"]
        data["Embedded RDT Payload"]
    end
    hdr --> obj0
    obj0 --> obj1
    obj1 --> objN
    objN -->|Offset 0x800 Aligned| data
    ard_loadRdtFile["ard_loadRdtFile()"] --> ard_loadFile["ard_loadFile()"]
    ard_loadFile -->|Extracts| data
```
*Figure 2: ARD Object Extraction Pipeline*

Sources: `src/g_re3/ard.c:39-102`, `src/g_re3/ard.h:25-45`

---

## SLD Compression Format

Room masks and compressed data sections in RE3 make use of the `SLD` format. The depacker routine `sld_depack` processes an `SDL_RWops` stream to reconstruct uncompressed buffers [src/g_re3/sld.c:28-80]().

It parses a block count header (`numblocks`), reading control bytes where bit 7 (`start & 0x80`) indicates a literal copy of uncompressed bytes, and otherwise triggers a back-reference copy using an offset and length extracted from a 16-bit word [src/g_re3/sld.c:37-75]().

Sources: `src/g_re3/sld.c:28-80`, `src/g_re3/sld.h:24`

---

## Raw CD-ROM Layout

For certain PlayStation 1 variants (e.g., `sles_02530`), raw sector maps associate sector start addresses and counts with specific filenames (such as fonts and interface `.tim` assets) [src/g_re3/cd_raw.c:23-35](). The array `re3_sles_02530` defines the physical track layouts required when emulating direct storage access [src/g_re3/cd_raw.c:31-228]().

Sources: `src/g_re3/cd_raw.c:21-228`

---

## Room Database (RDT) and Scene Collision (SCA) Parsing

Room layout logic for RE3 builds upon standard `rdt3_room_ctor` structures [src/g_re3/game_re3.c:92](). Scene collision arrays (`SCA`) inside the `RDT` file are managed via `rdt3_sca_init`, `rdt3_sca_getNumCollisions`, and `rdt3_sca_drawMapCollision` [src/g_re3/rdt_sca.h:27-30]().

The collision header `rdt3_sca_header_t` provides the count of elements, and each `rdt3_sca_element_t` defines 3D bounding coordinates (`x1`, `z1`, `x2`, `z2`), floor height, collision type, and flags [src/g_re3/rdt_sca.c:34-45](). `rdt3_sca_drawMapCollision` translates these elements into wireframe quads using `render.quad_wf` [src/g_re3/rdt_sca.c:111-143]().

Sources: `src/g_re3/rdt_sca.c:32-144`, `src/g_re3/rdt_sca.h:22-32`

---

# Page: Script (SCD) Subsystem

# Script (SCD) Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [extra/Makefile.am](extra/Makefile.am)
- [extra/xml2scd.c](extra/xml2scd.c)
- [src/g_re2/rdt_msg.c](src/g_re2/rdt_msg.c)
- [src/g_re2/rdt_msg.h](src/g_re2/rdt_msg.h)
- [src/g_re2/rdt_scd.c](src/g_re2/rdt_scd.c)
- [src/g_re2/rdt_scd.h](src/g_re2/rdt_scd.h)
- [src/g_re2/rdt_scd_dump.c](src/g_re2/rdt_scd_dump.c)
- [src/g_re2/rdt_scd_dump.h](src/g_re2/rdt_scd_dump.h)
- [src/g_re2/scd2.xml](src/g_re2/scd2.xml)
- [vs2005/Makefile.am](vs2005/Makefile.am)

</details>



## Purpose and Scope

The Script (SCD) subsystem manages the room bytecode and event logic for Resident Evil titles within `reevengi`. SCD scripts handle room initialization, door transitions, item placement, AOT (Area Of Trigger) logic, and runtime cutscene execution. This page provides a high-level overview of how SCD specifications are parsed from XML definitions, compiled into C code structures, and executed by per-game parsers.

For detailed technical implementations, refer to the child pages:
- [xml2scd Code Generator](#3.1)
- [Per-Game SCD Parsers and Disassemblers](#3.2)

Sources: `src/g_re2/scd2.xml:1-17`, `src/g_re2/rdt_scd.c:1-40`

---

## 3.1 xml2scd Code Generator

The SCD subsystem relies on XML schema definitions (such as `src/g_re2/scd2.xml`) that formally describe opcode identifiers, parameter types, enums, and structural layouts for each game variant. The build tooling utilizes a dedicated generator utility, `extra/xml2scd.c`, compiled with libxml2 via `extra/Makefile.am`, to translate these XML definitions into C headers and source files (`.gen.h` and `.gen.c`).

These generated artifacts supply opcode constant macros (e.g., `INST_DOOR_AOT_SET`), union type definitions (`script_inst_t`), length lookup tables, and disassembly structures used directly by the engine during runtime parsing and script dumps.

Title: SCD Code Generation Pipeline
```mermaid
graph TD
  XML[""src/g_re2/scd2.xml""] --> GEN[""extra/xml2scd.c""]
  GEN --> HEADERS[""rdt_scd_defs.gen.h""]
  GEN --> TYPES[""rdt_scd_types.gen.h""]
  GEN --> LENGTHS[""rdt_scd_lengths.gen.c""]
  HEADERS --> ENGINE[""src/g_re2/rdt_scd.c""]
  TYPES --> ENGINE
  LENGTHS --> ENGINE
```

For details, see [xml2scd Code Generator](#3.1).

Sources: `extra/xml2scd.c:1-108`, `extra/Makefile.am:1-12`, `src/g_re2/rdt_scd.c:36-54`

---

## 3.2 Per-Game SCD Parsers and Disassemblers

Each game module implements routines to initialize, decode, execute, and disassemble the bytecode embedded within room description (`RDT`) files. Initialization functions like `rdt2_scd_scriptInit` locate room script offsets from the RDT header and establish instruction pointers, while `rdt2_scd_scriptGetInstLen` references generated instruction-length tables to advance through the bytecode stream.

Instruction execution dispatches opcodes such as `INST_DOOR_AOT_SET` and `INST_ITEM_AOT_SET` to instantiate interactive room entities like doors and items (`[src/g_re2/rdt_scd.c:121-186]()`). Furthermore, text and message blocks are decoded via modules like `rdt2_msg_getText` to map custom character encodings and escape sequences to readable strings (`[src/g_re2/rdt_msg.c:57-158]()`).

Title: SCD Script Execution and Parsing Flow
```mermaid
graph TD
  RDT[""rdt2_header_t in room_t""] --> INIT[""rdt2_scd_scriptInit""]
  INIT --> GETLEN[""rdt2_scd_scriptGetInstLen""]
  GETLEN --> EXEC[""rdt2_scd_scriptExecInst""]
  EXEC --> DOOR[""addDoor / room_door_t""]
  EXEC --> ITEM[""addItem / room_item_t""]
  RDT --> DUMP[""rdt2_scd_scriptDump""]
  RDT --> MSG[""rdt2_msg_getText""]
```

For details, see [Per-Game SCD Parsers and Disassemblers](#3.2).

Sources: `src/g_re2/rdt_scd.c:56-186`, `src/g_re2/rdt_scd_dump.c:39-140`, `src/g_re2/rdt_msg.c:57-158`

---

# Page: xml2scd Code Generator

# xml2scd Code Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [extra/Makefile.am](extra/Makefile.am)
- [extra/xml2scd.c](extra/xml2scd.c)
- [src/g_re1/Makefile.am](src/g_re1/Makefile.am)
- [src/g_re2/Makefile.am](src/g_re2/Makefile.am)
- [src/g_re3/Makefile.am](src/g_re3/Makefile.am)
- [vs2005/Makefile.am](vs2005/Makefile.am)

</details>



The `xml2scd` utility is a host-side code generator responsible for parsing Resident Evil script definition XML files (`scd1.xml`, `scd2.xml`, and `scd3.xml`) and translating them into C language headers and source modules (`.gen.h` and `.gen.c`). These generated artifacts provide the compile-time data structures, instruction opcode definitions, formatting/dumping routines, and execution length calculators used by the SCD script engine across Resident Evil 1, 2, and 3.

---

## 1. Tool Architecture and Command-Line Interface

The generator application is implemented in `extra/xml2scd.c`. It initializes the `libxml2` parser library, loads the target XML document, and branches execution based on a single command-line flag specifying the desired output type.

The entry point `main()` verifies argument counts, initializes the XML parser via `xmlInitParser()`, parses the file path provided in `argv[1]`, and checks `argv[2]` for generation targets [`extra/xml2scd.c:68-108`](). XPath queries are constructed using `xpathSearch()` to query nodes such as `/scd/inst` and `/scd/enum` [`extra/xml2scd.c:110-124`]().

```mermaid
graph TD
  A["CLIInput"] --> B["main(int argc, char **argv)"]
  B --> C["xmlParseFile(argv[1])"]
  C --> D["xpathSearch(xmlDocPtr doc, xmlChar *xpath)"]
  D --> E{"argv[2] Flag"}
  E -->|"--defines"| F["generateDefines(doc)"]
  E -->|"--types"| G["generateTypes(doc)"]
  E -->|"--enums"| H["generateEnums(doc)"]
  E -->|"--dumps"| I["generateDumps(doc)"]
  E -->|"--lengths"| J["generateLengths(doc)"]
  E -->|"--rewiki"| K["generateRewiki(doc)"]

  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style F fill:#fff,stroke:#000,stroke-width:2px
  style G fill:#fff,stroke:#000,stroke-width:2px
  style H fill:#fff,stroke:#000,stroke-width:2px
  style I fill:#fff,stroke:#000,stroke-width:2px
  style J fill:#fff,stroke:#000,stroke-width:2px
  style K fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Control flow and execution dispatch in `extra/xml2scd.c`.*

Sources: `extra/xml2scd.c:68-124`

---

## 2. Code Generation Modes

The generator supports six distinct output modes corresponding to command-line parameters. Each targets specific aspects of the C integration layer for SCD bytecode processing.

| Flag | Generator Function | Output Target | Description |
| :--- | :--- | :--- | :--- |
| `--defines` | `generateDefines()` | `rdt_scd_defs.gen.h` | Outputs C `#define` macros mapping instruction names to opcode IDs [`extra/xml2scd.c:126-166`](). |
| `--types` | `generateTypes()` | `rdt_scd_types.gen.h` | Generates per-instruction C structs (`script_inst_<name>_t`) and a unified union (`script_inst_t`) [`extra/xml2scd.c:168-240`](). |
| `--enums` | `generateEnums()` | `rdt_scd_enums.gen.c` | Generates lookup tables and structures for instruction-specific enumerations [`extra/xml2scd.c:242-266`](). |
| `--dumps` | `generateDumps()` | `rdt_scd_dumps.gen.c` | Generates disassembly/string-dumping formatting logic for debugging bytecode. |
| `--lengths` | `generateLengths()` | `rdt_scd_lengths.gen.c` | Generates instruction size calculation routines. |
| `--rewiki` | `generateRewiki()` | Documentation | Exports internal representations to wiki format. |

### Defines and Types Generation
* `generateDefines()` searches for `/scd/inst` nodes, extracts the `name` and `id` attributes, converts the name to uppercase, and emits `#define INST_<UPPER> <id>` statements [`extra/xml2scd.c:126-166`]().
* `generateTypes()` calls `generateTypeUnions()` and iterates over instructions to output `script_inst_<name>_t` typedef structures followed by a master union `script_inst_u` containing a leading `Uint8 opcode` field [`extra/xml2scd.c:168-240`]().

```mermaid
graph TD
  A["scdN.xml"] --> B["generateDefines"]
  A --> C["generateTypes"]
  A --> D["generateEnums"]
  A --> E["generateDumps"]
  A --> F["generateLengths"]
  B --> G["rdt_scd_defs.gen.h"]
  C --> H["rdt_scd_types.gen.h"]
  D --> I["rdt_scd_enums.gen.c"]
  E --> J["rdt_scd_dumps.gen.c"]
  F --> K["rdt_scd_lengths.gen.c"]

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
  style F fill:#fff,stroke:#000,stroke-width:2px
  style G fill:#fff,stroke:#000,stroke-width:2px
  style H fill:#fff,stroke:#000,stroke-width:2px
  style I fill:#fff,stroke:#000,stroke-width:2px
  style J fill:#fff,stroke:#000,stroke-width:2px
  style K fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Translation pipeline from `scdN.xml` to generated C entities.*

Sources: `extra/xml2scd.c:126-240`, `src/g_re1/Makefile.am:14-34`

---

## 3. Build System Integration

The `xml2scd` tool must be built for the host architecture (even when cross-compiling the target codebase) because it executes during the build process to generate source files.

### Host Tool Compilation (`extra/Makefile.am`)
The `extra/Makefile.am` rules compile `xml2scd.c` using build-machine variables (`CC_FOR_BUILD`, `CFLAGS_FOR_BUILD`, `LDFLAGS_FOR_BUILD`) and link against host `libxml2` and `zlib` libraries [`extra/Makefile.am:1-10`]().

```Makefile
xml2scd.o:	$(xml2scd_SOURCES)
	$(CC_FOR_BUILD) $(CFLAGS_FOR_BUILD) $(LIBXML_CFLAGS) -c $< -o $@

xml2scd$(EXEEXT):	xml2scd.o
	$(CCLD_FOR_BUILD) $(LDFLAGS_FOR_BUILD) -o $@ $<  $(LIBXML_LIBS) $(ZLIB_LIBS_FOR_BUILD)
```

### Game Library Rules (`src/g_reN/Makefile.am`)
Each game directory (`src/g_re1/`, `src/g_re2/`, `src/g_re3/`) references `xml2scd` and specifies rule dependencies ensuring generated headers and sources are built prior to compiling the core game libraries [`src/g_re1/Makefile.am:10-34`, `src/g_re2/Makefile.am:11-35`, `src/g_re3/Makefile.am:10-34`]().

For instance, in `src/g_re1/Makefile.am`, target dependencies dictate that `rdt_scd_dump.c` and `rdt_scd.c` depend on the generated `.gen.h` and `.gen.c` files [`src/g_re1/Makefile.am:14-19`](). The pattern rules invoke `xml2scd` with appropriate command-line flags [`src/g_re1/Makefile.am:20-34`]():

```Makefile
rdt_scd_defs.gen.h:	$(SCD_XML) $(XML2SCD)
	$(XML2SCD) $< --defines > $@

rdt_scd_types.gen.h:	$(SCD_XML) $(XML2SCD)
	$(XML2SCD) $< --types > $@

rdt_scd_dumps.gen.c:	$(SCD_XML) $(XML2SCD)
	$(XML2SCD) $< --dumps > $@

rdt_scd_lengths.gen.c:	$(SCD_XML) $(XML2SCD)
	$(XML2SCD) $< --lengths > $@

rdt_scd_enums.gen.c:	$(SCD_XML) $(XML2SCD)
	$(XML2SCD) $< --enums > $@
```

Sources: `extra/Makefile.am:1-10`, `src/g_re1/Makefile.am:10-34`, `src/g_re2/Makefile.am:11-35`, `src/g_re3/Makefile.am:10-34`

---

# Page: Per-Game SCD Parsers and Disassemblers

# Per-Game SCD Parsers and Disassemblers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/re2-bytecode.txt](extra/re2-bytecode.txt)
- [src/g_re1/rdt_evt.h](src/g_re1/rdt_evt.h)
- [src/g_re1/rdt_evt_dump.c](src/g_re1/rdt_evt_dump.c)
- [src/g_re1/rdt_evt_dump.h](src/g_re1/rdt_evt_dump.h)
- [src/g_re1/rdt_scd.c](src/g_re1/rdt_scd.c)
- [src/g_re1/rdt_scd_dump.c](src/g_re1/rdt_scd_dump.c)
- [src/g_re1/scd1.xml](src/g_re1/scd1.xml)
- [src/g_re2/rdt_msg.c](src/g_re2/rdt_msg.c)
- [src/g_re2/rdt_msg.h](src/g_re2/rdt_msg.h)
- [src/g_re2/rdt_scd.c](src/g_re2/rdt_scd.c)
- [src/g_re2/rdt_scd.h](src/g_re2/rdt_scd.h)
- [src/g_re2/rdt_scd_dump.c](src/g_re2/rdt_scd_dump.c)
- [src/g_re2/rdt_scd_dump.h](src/g_re2/rdt_scd_dump.h)
- [src/g_re2/scd2.xml](src/g_re2/scd2.xml)
- [src/g_re3/rdt_scd.c](src/g_re3/rdt_scd.c)
- [src/g_re3/rdt_scd.h](src/g_re3/rdt_scd.h)
- [src/g_re3/rdt_scd_dump.c](src/g_re3/rdt_scd_dump.c)
- [src/g_re3/rdt_scd_dump.h](src/g_re3/rdt_scd_dump.h)
- [src/g_re3/scd3.xml](src/g_re3/scd3.xml)

</details>



## Purpose and Scope

This page details the implementation of game-specific Script Control Data (SCD) bytecode parsers, initialization routines, instruction length calculators, execution handlers (managing doors, items, and Area of Trigger [AOT] events), and script dumpers for Resident Evil 1, 2, and 3 within `reevengi`.

---

## 1. SCD Initialization

Each game handles room script initialization differently based on its RDT container layout. The `scriptInit` function pointers are populated during room loading to set up the instruction pointer (`this->cur_inst`), script length (`this->script_length`), and offset state (`this->cur_inst_offset`).

* **Resident Evil 1 (`rdt1`)**: `rdt1_scd_scriptInit` accesses `rdt1_header_t` to find either the initialization script or the runtime room script via `RDT1_OFFSET_INIT_SCRIPT` or `RDT1_OFFSET_ROOM_SCRIPT` [src/g_re1/rdt_scd.c:56-86](). It reads a 16-bit length prefix directly from the script pointer.
* **Resident Evil 2 (`rdt2`)**: `rdt2_scd_scriptInit` utilizes `rdt2_header_t`, calculating script lengths dynamically by searching for the next smaller or sequential header offset in the RDT structure [src/g_re2/rdt_scd.c:56-104](). The start of the script contains an array of function offsets.
* **Resident Evil 3 (`rdt3`)**: `rdt3_scd_scriptInit` implements a parallel parsing strategy matching the `rdt2` header conventions [src/g_re3/rdt_scd.c:264-278]().

```mermaid
graph TD
    A["Room Loading"] --> B["rdt1_scd_scriptInit"]
    A --> C["rdt2_scd_scriptInit"]
    A --> D["rdt3_scd_scriptInit"]
    B --> E["Read_rdt1_header_t"]
    C --> F["Read_rdt2_header_t"]
    D --> F
    E --> G["Extract_Uint16_Length"]
    F --> H["Calculate_Script_Length_Via_Offsets"]
    G --> I["Set_cur_inst_and_length"]
    H --> I
```
*Sources: [src/g_re1/rdt_scd.c:56-86](), [src/g_re2/rdt_scd.c:56-104](), [src/g_re3/rdt_scd.c:264-278]()*

---

## 2. Instruction Length Resolution

Because SCD bytecode includes both fixed-size instructions and variable-length structures, each game defines an instruction length resolver function.

* **`rdt1_scd_scriptGetInstLen`**: Iterates through a static `inst_length` mapping table generated from definitions, and handles variable-length opcodes such as `INST_17`, `INST_28`, and `INST_33` based on internal instruction payload bytes [src/g_re1/rdt_scd.c:88-159]().
* **`rdt2_scd_scriptGetInstLen`**: Performs standard table lookups against `inst_length` to return the size in bytes of the current instruction pointer `curInstPtr` [src/g_re2/rdt_scd.c:106-119]().

```mermaid
graph TD
    A["rdtN_scd_scriptGetInstLen"] --> B["Iterate_inst_length_table"]
    B --> C{"Opcode Match Found?"}
    C -->|Yes| D["Return Fixed Length"]
    C -->|No| E{"Variable Length Opcode?"}
    E -->|Yes| F["Inspect Payload Bytes e.g. curInstPtr[num]"]
    F --> G["Calculate Variable Length"]
    E -->|No| H["Return 0"]
```
*Sources: [src/g_re1/rdt_scd.c:88-159](), [src/g_re2/rdt_scd.c:106-119]()*

---

## 3. Script Execution and AOT / Door / Item Handling

During room ticks or initialization, SCD instructions are executed via `scriptExecInst` to register interactive triggers like doors, items, and AOT zones into the room abstraction (`room_t`).

* **RE1 Execution (`rdt1_scd_scriptExecInst`)**: Interprets `INST_DOOR_SET` to extract bounding boxes (`x`, `y`, `w`, `h`), target coordinates, stage/room indices, and registers them via `this->addDoor()` [src/g_re1/rdt_scd.c:161-231]().
* **RE2 Execution (`rdt2_scd_scriptExecInst`)**: Handles `INST_DOOR_AOT_SET` and `INST_ITEM_AOT_SET`. It maps RDT coordinate systems (swapping `y` and `z` where appropriate) and invokes `this->addDoor()` or `this->addItem()` [src/g_re2/rdt_scd.c:121-186]().

```mermaid
graph TD
    A["scriptExecInst"] --> B{"Instruction Opcode"}
    B -->|INST_DOOR_SET / INST_DOOR_AOT_SET| C["Parse door_set_t struct"]
    C --> D["Extract Bounds & Target Room/Stage"]
    D --> E["Call this->addDoor()"]
    B -->|INST_ITEM_AOT_SET| F["Parse item_aot_set_t struct"]
    F --> G["Extract Item Type & Position"]
    G --> H["Call this->addItem()"]
```
*Sources: [src/g_re1/rdt_scd.c:161-231](), [src/g_re2/rdt_scd.c:121-186]()*

---

## 4. Script Dumping and Disassembly

When script disassembly is enabled (`ENABLE_SCRIPT_DISASM`), dedicated dumper modules translate binary SCD bytecodes into human-readable logs.

* **RE1 Dumper (`rdt1_scd_scriptDump`)**: Locates script headers, parses block trees recursively using `rdt1_scd_DumpBlock`, and prints instruction mnemonics and parameters via `logMsg` [src/g_re1/rdt_scd_dump.c:80-215](). Event-specific scripts are handled by `rdt1_evt_scriptDump` [src/g_re1/rdt_evt_dump.c:140-198]().
* **RE2 Dumper (`rdt2_scd_scriptDump`)**: Iterates through function offset arrays, manages block indentation via `reindent`, and processes bitarray name bindings [src/g_re2/rdt_scd_dump.c:139-196](). Text messages referenced in scripts are decoded using `rdt2_msg_getText` [src/g_re2/rdt_msg.c:57-158]().
* **RE3 Dumper (`rdt3_scd_scriptDump`)**: Parses function arrays from `rdt2_header_t`, evaluates control flow structures (`INST_IF`, `INST_ENDIF`), and resolves interactive text prompts (`INST_SEL_EVT_ON`, `INST_MESSAGE_ON`) [src/g_re3/rdt_scd_dump.c:67-259]().

```mermaid
graph TD
    A["scriptDump / scriptDumpBlock"] --> B["Read Script Header & Offsets"]
    B --> C["Determine Function / Block Length"]
    C --> D["Loop Through Bytecode Instructions"]
    D --> E["Call scriptGetInstLen"]
    E --> F["Match against rdt_scd_dumps.gen.c"]
    F --> G["Format Parameters & Indentation"]
    G --> H["Output via logMsg"]
```
*Sources: [src/g_re1/rdt_scd_dump.c:80-215](), [src/g_re1/rdt_evt_dump.c:140-198](), [src/g_re2/rdt_scd_dump.c:139-196](), [src/g_re2/rdt_msg.c:57-158](), [src/g_re3/rdt_scd_dump.c:67-259]()*

---

# Page: Rendering Architecture

# Rendering Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r_common/Makefile.am](src/r_common/Makefile.am)
- [src/r_common/render.c](src/r_common/render.c)
- [src/r_common/render.h](src/r_common/render.h)
- [src/r_opengl/Makefile.am](src/r_opengl/Makefile.am)
- [src/r_opengl/render.c](src/r_opengl/render.c)
- [src/r_soft/Makefile.am](src/r_soft/Makefile.am)
- [src/r_soft/render.c](src/r_soft/render.c)
- [src/r_soft/render_texture.c](src/r_soft/render_texture.c)

</details>



## Purpose and Scope

This page provides an overview of the rendering architecture in `reevengi`. The engine uses a polymorphic rendering abstraction (`render_t`) that decouples high-level geometry submission and asset management from backend-specific drawing implementations. Rendering can be executed via a custom software rasterizer (`r_soft`) or an OpenGL hardware backend (`r_opengl`), with shared data structures and helpers residing in `r_common`.

For low-level details, refer to the following child pages:
- [Video Backends and Display](#4.1) — video_t abstraction, software surfaces vs OpenGL context, viewport/aspect, dirty rects, screenshots.
- [Common Render Objects](#4.2) — `render_texture`, `render_mesh`, `render_skel`, bitmaps, masks, text, lists and misc helpers in `r_common`.
- [Software Renderer](#4.3) — Overview of `r_soft`: matrices, dithering, masks, bitmaps and the SBuffer rasterizer.
- [OpenGL Renderer](#4.4) — `r_opengl` backend: dynamic GL loading (`dyngl`), textures, skel/mesh, bitmaps, masks.

---

## The Renderer Abstraction (`render_t`)

The core of the rendering system is the `render_t` structure defined in `[src/r_common/render.h:68-139]()`. It functions as an interface containing function pointers for frame lifecycle control, matrix operations, rendering states, and asset factory methods:

```mermaid
graph TD
    subgraph "Code Entity Space: Rendering Abstraction"
        A["render_t"] --> B["render_init()"]
        B --> C["render_soft_init()"]
        B --> D["render_opengl_init()"]
        
        C --> E["src/r_soft/render.c"]
        D --> F["src/r_opengl/render.c"]
        
        A --> G["createTexture()"]
        A --> B1["createMesh()"]
        A --> I["createSkel()"]
        A --> J["createMask()"]
    end
```
*Sources: [src/r_common/render.h:68-139](), [src/r_common/render.c:82-138](), [src/r_soft/render.c:114-167](), [src/r_opengl/render.c:100-140]()*

Base initialization sets up default wireframe modes, matrix stacks, and unpopulated stubs [src/r_common/render.c:82-138](). Concrete backends override these function pointers during their initialization phase.

---

## Rendering Subsystems and Backends

The architecture separates common data management from backend-specific rasterization pipelines.

```mermaid
graph TD
    subgraph "Code Entity Space: Pipeline Architecture"
        Client["Game / Room Logic"] --> Common["r_common Module"]
        Common --> RenderT["render_t Interface"]
        
        RenderT --> Soft["r_soft Module"]
        RenderT --> OpenGL["r_opengl Module"]
        
        Soft --> SBuffer["draw_sbuffer.c Rasterizer"]
        Soft --> M68K["span_textured.m68k.inc.c"]
        
        OpenGL --> Dyngl["dyngl.c Dynamic Loader"]
        OpenGL --> GL["SDL_opengl.h Context"]
    end
```
*Sources: [src/r_common/Makefile.am:1-13](), [src/r_soft/Makefile.am:1-17](), [src/r_opengl/Makefile.am:1-15]()*, [src/r_common/render.h:68-139]()

### 1. Common Render Objects (`r_common`)
The common layer implements platform-independent containers and managers for textures, meshes, skeletons, masks, bitmaps, and text rendering. These objects are managed via utility lists (`render_texture_list.c`, `render_skel_list.c`) and exposed through standard allocation routines [src/r_common/Makefile.am:1-13](). For details, see [Common Render Objects](#4.2).

### 2. Software Renderer (`r_soft`)
The software backend provides a complete software pipeline including matrix calculations, perspective correction, dithering, and span-based rasterization [src/r_soft/render.c:45-167](), [src/r_soft/Makefile.am:1-17](). It uses an SBuffer (segment/span buffer) algorithm for z-buffer hidden surface removal across various bit depths (8, 16, 24, 32 bpp), optionally leveraging optimized Motorola 68k assembly routines. For details, see [Software Renderer](#4.3).

### 3. OpenGL Renderer (`r_opengl`)
The OpenGL backend maps `render_t` primitives directly to OpenGL hardware calls [src/r_opengl/render.c:100-249](), [src/r_opengl/Makefile.am:1-15](). It features dynamic function loading through `dyngl.c` to handle various OpenGL driver environments, hardware-accelerated texture binding, and matrix stack emulation. For details, see [OpenGL Renderer](#4.4).

### 4. Video Backends and Display (`video.h`)
The display layer abstracts window creation, surface management, aspect ratio correction, viewport scaling, dirty rectangle tracking for software frame updates, and screenshot generation [src/r_soft/render.c:213-219](), [src/r_opengl/render.c:169-172](). For details, see [Video Backends and Display](#4.1).

---
*Sources: [src/r_common/render.h:68-139](), [src/r_common/render.c:82-138](), [src/r_soft/render.c:114-167](), [src/r_opengl/render.c:100-140]()

---

# Page: Video Backends and Display

# Video Backends and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile.am](src/Makefile.am)
- [src/main.c](src/main.c)
- [src/r_soft/dirty_rects.c](src/r_soft/dirty_rects.c)
- [src/r_soft/dirty_rects.h](src/r_soft/dirty_rects.h)
- [src/video.c](src/video.c)
- [src/video.h](src/video.h)
- [src/video_opengl.c](src/video_opengl.c)
- [src/view_background.c](src/view_background.c)

</details>



## Purpose and Scope
This page documents the video rendering, window management, and display architecture of `reevengi`. It covers the backend-agnostic `video_t` interface, the bifurcation between software-rendered surfaces and hardware-accelerated OpenGL contexts, window resizing, viewport and aspect ratio scaling, dirty rectangle tracking, and screenshot capabilities.

Sources: `src/video.h:1-78()`, `src/video.c:1-108()`

---

## The `video_t` Abstraction Layer
The engine decouples application logic and renderers from platform-specific windowing APIs via the `video_t` structure defined in `src/video.h`. This structure encapsulates display parameters (dimensions, color depth, flags, frame counters), platform window handles (`SDL_Window`, `SDL_Renderer`, `SDL_Texture`, `SDL_GLContext`), and function pointers that polymorphic backends implement.

```mermaid
graph TD
    main_c["main.c"] -->|instantiates| video_t["video_t (src/video.h)"]
    video_t -->|dispatches via pointers| backend_methods["video_t Function Pointers"]
    backend_methods -->|setVideoMode| setVideo_impl["setVideoMode (src/video.c & src/video_opengl.c)"]
    backend_methods -->|swapBuffers| swap_impl["swapBuffers (src/video.c & src/video_opengl.c)"]
    backend_methods -->|shutDown| shutdown_impl["shutDown (src/video.c)"]
    backend_methods -->|screenShot| screenshot_impl["screenShot (src/video.c)"]
```
Sources: `src/video.h:28-62()`, `src/main.c:55-55()`, `src/video.c:69-108()`

---

## Software Surfaces vs. OpenGL Context
During startup in `src/main.c`, the engine evaluates runtime command-line parameters to determine whether to use software rendering or hardware-accelerated OpenGL [src/main.c:138-148]().

### Software Backend (`video_soft_init`)
Initialized via `video_soft_init`, the software backend targets standard SDL surfaces (`SDL_Surface`). It configures default dimensions (fallback to 320x240 for SDL 1.2 or 640x480 for SDL 2.0), allocates dirty rectangle tracking structures, and initializes dithering tables [src/video.c:69-108]().

### OpenGL Backend (`video_opengl_init`)
Initialized via `video_opengl_init`, the OpenGL backend dynamically loads the OpenGL library using `dyngl_load` [src/video_opengl.c:56-64](). It requests specific GL attributes (color bit depths, double buffering, 16-bit depth buffer) and creates an `SDL_GLContext` attached to an `SDL_Window` [src/video_opengl.c:92-114](). It queries OpenGL driver vendor, renderer, version strings, and checks for texture extension support (`GL_ARB_texture_rectangle`, `GL_EXT_texture_rectangle`, etc.) [src/video_opengl.c:203-233]().

Sources: `src/main.c:138-148()`, `src/video.c:69-108()`, `src/video_opengl.c:56-90()`

---

## Viewport and Aspect Ratio Management
The display subsystem manages aspect ratio correction to properly scale fixed-resolution background imagery and 3D geometry onto arbitrary window resolutions. 

- `video_detect_aspect()` calculates the horizontal and vertical aspect ratios (`params.aspect_x`, `params.aspect_y`) [src/video.h:64-64](), [src/video.c:98-100]().
- `initViewport()` configures the `SDL_Rect viewport` member of `video_t`, aligning rendering coordinates to maintain correct proportions across window resizing events [src/video.h:40-49](), [src/video.c:64-64]().

Sources: `src/video.h:40-64()`, `src/video.c:64-100()`

---

## Dirty Rectangles Optimization
To optimize software rendering performance, `reevengi` implements a dirty rectangle tracking system defined in `src/r_soft/dirty_rects.h` and implemented in `src/r_soft/dirty_rects.c`.

The screen is partitioned into 16x16 macroblocks (`markers`), stored within `dirty_rects_t` [src/r_soft/dirty_rects.h:28-35]():
- `resize()` scales the tracking grid when resolution changes, aligning dimensions to 16-pixel boundaries [src/r_soft/dirty_rects.c:72-94]().
- `setDirty()` marks specific bounding boxes as modified, ensuring only changed regions are updated during frame presentation [src/r_soft/dirty_rects.c:96-128]().
- `upload_rects` tracks regions requiring re-uploading to video RAM [src/r_soft/dirty_rects.h:40-40]().

```mermaid
graph TD
    render_update["Software Render Update"] -->|calls setDirty| dirty_rects_t["dirty_rects_t (src/r_soft/dirty_rects.h)"]
    dirty_rects_t -->|marks 16x16 blocks| markers["Uint8 markers array (src/r_soft/dirty_rects.c)"]
    markers -->|processed by| updateDirtyRects["updateDirtyRects (src/video.c)"]
    updateDirtyRects -->|flushes rects to screen| SDL_UpdateWindowSurfaceRects["SDL_UpdateWindowSurfaceRects"]
```
Sources: `src/r_soft/dirty_rects.h:26-48()`, `src/r_soft/dirty_rects.c:41-137()`, `src/video.c:61-61()`

---

## Frame Presentation and Screenshots
Frame presentation and auxiliary output operations are handled uniformly via function pointers in `video_t`:

- **Swap Buffers (`swapBuffers`)**: For software mode, copies pixel data or updates window surface rects. For OpenGL mode, executes buffer swapping (e.g., `SDL_GL_SwapWindow` or platform equivalents) [src/video.c:184-202](), [src/video_opengl.c:47-47]().
- **Screenshots (`screenShot`)**: Triggered via user input (F1 key in `main.c`), capturing the current backbuffer or window surface and writing it to disk while incrementing `num_screenshot` [src/main.c:241-243](), [src/video.h:38-46]().

Sources: `src/main.c:241-243()`, `src/video.h:38-46()`, `src/video.c:184-202()`, `src/video_opengl.c:46-49()`

---

# Page: Common Render Objects

# Common Render Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r_common/.cvsignore](src/r_common/.cvsignore)
- [src/r_common/r_misc.c](src/r_common/r_misc.c)
- [src/r_common/r_misc.h](src/r_common/r_misc.h)
- [src/r_common/render_bitmap.c](src/r_common/render_bitmap.c)
- [src/r_common/render_mesh.c](src/r_common/render_mesh.c)
- [src/r_common/render_mesh.h](src/r_common/render_mesh.h)
- [src/r_common/render_skel.c](src/r_common/render_skel.c)
- [src/r_common/render_skel_list.h](src/r_common/render_skel_list.h)
- [src/r_common/render_text.h](src/r_common/render_text.h)
- [src/r_common/render_texture.c](src/r_common/render_texture.c)
- [src/r_common/render_texture.h](src/r_common/render_texture.h)
- [src/r_common/render_texture_list.c](src/r_common/render_texture_list.c)
- [src/r_common/render_texture_list.h](src/r_common/render_texture_list.h)
- [src/r_opengl/render_mesh.c](src/r_opengl/render_mesh.c)
- [src/r_opengl/render_texture.c](src/r_opengl/render_texture.c)
- [src/r_soft/render_mesh.c](src/r_soft/render_mesh.c)

</details>



## Purpose and Scope

The `r_common` subsystem provides platform- and backend-agnostic data structures, helper utilities, and abstract object models used by both the software renderer (`r_soft`) and the OpenGL renderer (`r_opengl`). These common render objects encompass 3D textures (`render_texture_t`), 3D polygonal geometry (`render_mesh_t`), hierarchical skeletal models (`render_skel_t`), 2D bitmaps (`render_bitmap_t`), and global tracking lists for resource management. 

Sources: `src/r_common/render_texture.h()`, `src/r_common/render_mesh.h()`, `src/r_common/render_bitmap.c()`

---

## 1. Texture Management (`render_texture_t`)

Textures are represented by the `render_texture_t` structure, which manages pixel data, palette lookup tables (up to `MAX_TEX_PALETTE`), power-of-two (POT) boundary constraints, and backend upload handlers.

### Core Data Structure and Flags
The texture descriptor stores dimensions, bytes-per-pixel (`bpp`), pitch, and multiple palettes in screen format. Texture creation flags include:
- `RENDER_TEXTURE_MUST_POT`: Forces dimensions to be powers of two.
- `RENDER_TEXTURE_CACHEABLE`: Enables cached versions for rescaling or dithering.
- `RENDER_TEXTURE_KEEPPALETTE`: Prevents remapping texture palettes to the global video palette.

```c
render_texture_t *tex = render_texture_create(flags);
```
Sources: `src/r_common/render_texture.h:26-78()`, `src/r_common/render_texture.c:71-124()`

### Resizing and Pixel Operations
When a texture changes size or is initially allocated, `render_texture_create()` initializes function pointers for resizing (`resize`, `prepare_resize`), loading from TIM files (`load_from_tim`), and surface copying (`load_from_surf`). Bounding dimensions (`pitchw`, `pitchh`) are calculated via `prepare_resize()` if power-of-two alignment is required.

Sources: `src/r_common/render_texture.c:157-237()`, `src/r_common/render_texture.h:41-54()`

### OpenGL Integration
The OpenGL backend extends `render_texture_t` into `render_texture_gl_t`, overriding the `upload`, `update`, and `download` function pointers to manage `GL_TEXTURE_2D` texture objects and color tables (`GL_COLOR_INDEX8_EXT` or pixel maps).

```mermaid
graph TD
    A["render_texture_create"] --> B["render_texture_t base struct"]
    B --> C["render_texture_gl_create"]
    C --> D["render_texture_gl_t extension"]
    D --> E["gl.GenTextures"]
    D --> F["gl.TexImage2D"]
    
    sub5["Sources"]
    sub5 --- S1["src/r_common/render_texture.c:71-124"]
    sub5 --- S2["src/r_opengl/render_texture.c:57-94"]
```
Sources: `src/r_opengl/render_texture.c:57-113()`, `src/r_common/render_texture.h:41-73()`

---

## 2. 3D Mesh Structures (`render_mesh_t`)

The `render_mesh_t` structure encapsulates polygonal 3D objects, holding vertex, normal, and texture coordinate arrays along with lists of triangles and quads.

### Arrays and Primitives
Meshes manage vertex attributes through `render_mesh_array_t` structures, supporting both byte and short component types (`RENDER_ARRAY_BYTE`, `RENDER_ARRAY_SHORT`). Primitives are stored as:
- `render_mesh_tri_t`: Contains indices for 3 vertices, normals, texture coordinates, texture palette index (`txpal`), and an alpha flag (`has_alpha`).
- `render_mesh_quad_t`: Contains indices for 4 vertices, normals, texture coordinates, palette index, and alpha flag.

Arrays are populated via `setArray()`, while triangles and quads are added via `addTriangle()` and `addQuad()`.

```mermaid
graph TD
    A["render_mesh_create"] --> B["render_mesh_t"]
    B --> C["render_mesh_array_t vertex"]
    B --> D["render_mesh_array_t normal"]
    B --> E["render_mesh_array_t texcoord"]
    B --> F["render_mesh_tri_t triangles"]
    B --> G["render_mesh_quad_t quads"]
    B --> H["render_texture_t texture"]
    
    sub6["Sources"]
    sub6 --- S1["src/r_common/render_mesh.c:51-76"]
    sub6 --- S2["src/r_common/render_mesh.h:71-96"]
```
Sources: `src/r_common/render_mesh.h:43-96()`, `src/r_common/render_mesh.c:51-231()`

### Alpha Testing and Transparency
The function `checkHasAlpha()` scans polygon texture regions to determine if any referenced palette indices contain transparent pixels (`has_alpha`), allowing software and hardware renderers to handle transparency appropriately.

Sources: `src/r_common/render_mesh.c:234-265()`

### Renderer Implementations
- **Software Renderer (`src/r_soft/render_mesh.c`)**: Iterates through triangles and quads, transforming vertices and invoking `render.triangle()` or `render.quad()`.
- **OpenGL Renderer (`src/r_opengl/render_mesh.c`)**: Compiles geometry into compiled display lists using `gl.NewList()` and `gl.CallList()`.

Sources: `src/r_soft/render_mesh.c:59-180()`, `src/r_opengl/render_mesh.c:115-256()`

---

## 3. Skeletal Models (`render_skel_t`)

Skeletons represent hierarchical animated 3D models (such as player characters and enemies loaded from EMD assets). The `render_skel_t` structure manages a collection of meshes arranged in a parent-child bone hierarchy.

### Hierarchy and Animation Control
- **`addMesh()`**: Appends a `render_mesh_t` along with local translation offsets (`x`, `y`, `z`).
- **`draw()` / `drawBones()`**: Recursively traverses the bone hierarchy using `getChild()`, applying matrix pushes/pops, local translations, and rotations derived from animation frames.
- **Animation Getters**: Functions like `getNumAnims()`, `setAnimFrame()`, `getAnimPosition()`, `getAnimSpeed()`, and `getAnimAngles()` query frame data from the raw EMD file buffer (`emd_file`).

```mermaid
graph TD
    A["render_skel_create"] --> B["render_skel_t"]
    B --> C["render_skel_mesh_t meshes"]
    B --> D["emd_file buffer"]
    B --> E["draw / drawBones"]
    E --> F["getChild"]
    E --> G["getAnimAngles"]
    E --> H["render.push_matrix / translate / rotate"]
    H --> I["mesh->draw"]
    
    sub7["Sources"]
    sub7 --- S1["src/r_common/render_skel.c:57-95"]
    sub7 --- S2["src/r_common/render_skel.c:186-258"]
```
Sources: `src/r_common/render_skel.c:57-258()`

---

## 4. 2D Bitmaps, Text, and Masking (`render_bitmap_t`)

The 2D rendering interface (`render_bitmap_t`) handles flat blitting operations used for backgrounds, fonts, and UI elements.

### Initialization and State Functions
Initialized via `render_bitmap_init()`, the interface exposes function pointers within the global `render.bitmap` struct:
- `clipSource(x, y, w, h)`: Defines source rectangle clipping on the active texture.
- `clipDest(x, y, w, h)`: Defines destination viewport rectangle.
- `setScaler(srcw, srch, dstw, dsth)`: Configures scaling ratios.
- `setDepth(enabled, depth)`: Sets depth testing parameters and Z-depth value.
- `setMasking(enabled)`: Toggles conditional bitmasking for background overlay rendering.
- `drawImage()`: Executes the draw operation.

Sources: `src/r_common/render_bitmap.c:44-116()`

---

## 5. Resource Lists and Miscellaneous Helpers

To facilitate resource tracking, cleanup, and hardware re-upload across video mode switches or window resizes, `r_common` maintains global lists:

- **Texture List (`src/r_common/render_texture_list.c`)**: Tracks allocated `render_texture_t` instances. `list_render_texture_add()` registers textures, `list_render_texture_remove()` unregisters them, and `list_render_texture_download()` forces texture downloads/releases during context resets.
- **Skeleton List (`src/r_common/render_skel_list.h`)**: Manages model tracking and hardware context re-uploads.
- **Miscellaneous Helpers (`src/r_common/r_misc.c`)**: Provides utility functions such as power-of-two calculations (`logbase2`).

Sources: `src/r_common/render_texture_list.c:36-113()`, `src/r_common/render_skel_list.h:21-42()`

---

# Page: Software Renderer

# Software Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background_bss.h](src/background_bss.h)
- [src/depack_mdec.c](src/depack_mdec.c)
- [src/g_re2/adt.c](src/g_re2/adt.c)
- [src/g_re2/adt.h](src/g_re2/adt.h)
- [src/r_common/render.c](src/r_common/render.c)
- [src/r_common/render.h](src/r_common/render.h)
- [src/r_common/render_mask.c](src/r_common/render_mask.c)
- [src/r_common/render_mask.h](src/r_common/render_mask.h)
- [src/r_common/render_text.c](src/r_common/render_text.c)
- [src/r_opengl/render.c](src/r_opengl/render.c)
- [src/r_soft/.cvsignore](src/r_soft/.cvsignore)
- [src/r_soft/dither.c](src/r_soft/dither.c)
- [src/r_soft/dither.h](src/r_soft/dither.h)
- [src/r_soft/matrix.c](src/r_soft/matrix.c)
- [src/r_soft/matrix.h](src/r_soft/matrix.h)
- [src/r_soft/render.c](src/r_soft/render.c)
- [src/r_soft/render_bitmap.c](src/r_soft/render_bitmap.c)
- [src/r_soft/render_mask.c](src/r_soft/render_mask.c)
- [src/r_soft/render_mask.h](src/r_soft/render_mask.h)

</details>



## Purpose and Scope

This page provides a high-level overview of the software rendering subsystem (`r_soft`), which implements the `render_t` interface for software-based rasterization using SDL surfaces. It covers core math utilities, dithering routines, background masks, 2D bitmaps, and introduces the SBuffer rasterizer architecture.

For deep technical details on span generation and assembly optimizations, refer to the child pages:
- [SBuffer Rasterizer](#4.3.1)
- [Per-Depth Span Routines and m68k Assembly](#4.3.2)

Sources: `src/r_soft/render.c:114-167`

---

## 1. Core Software Renderer Subsystems

The software renderer initialization function `render_soft_init` wires up backend function pointers for texture management, mesh creation, matrix stacks, and bitmap operations `[src/r_soft/render.c:114-167]()`. 

```mermaid
graph TD
  A["render_soft_init"] --> B["render_texture_soft_create"]
  A --> C["render_mesh_soft_create"]
  A --> D["render_mask_soft_create"]
  A --> E["render_bitmap_soft_init"]
  A --> F["draw_init_sbuffer"]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style B fill:#fff,stroke:#333,stroke-width:1px
  style C fill:#fff,stroke:#333,stroke-width:1px
  style D fill:#fff,stroke:#333,stroke-width:1px
  style E fill:#fff,stroke:#333,stroke-width:1px
  style F fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 1: Initialization mapping of software renderer subsystems inside `render_soft_init`.*

Sources: `src/r_soft/render.c:114-167`

### Matrices and Transforms

Matrix calculations are handled in `matrix.c` and `matrix.h`. The subsystem maintains standard 4x4 transformation matrices for projection (`mtx_setProjection`), orthographic views (`mtx_setOrtho`), camera look-at (`mtx_setLookAt`), and arbitrary rotations (`mtx_setRotation`) `[src/r_soft/matrix.c:38-226](), [src/r_soft/matrix.h:39-55]()`. It also provides utilities for frustum clipping and ray picking `[src/r_soft/matrix.h:60-86]()`.

Sources: `src/r_soft/matrix.c:38-226`, `src/r_soft/matrix.h:39-86`

### Floyd-Steinberg Dithering

The dithering module (`dither.c`) provides error-diffusion routines to convert truecolor (16/24/32-bit) framebuffers down to paletted formats (such as the standard 216-color palette used by retro asset configurations). The `dither` function iterates over source surface pixels, computes nearest palette color indices, and propagates quantization errors to neighboring pixels `[src/r_soft/dither.c:78-160]()`.

Sources: `src/r_soft/dither.c:78-160`

### Background Masks

Background image masks and depth zones are managed by `render_mask_soft_create` and associated functions in `render_mask.c` `[src/r_soft/render_mask.c:61-96]()`. The subsystem uses an SBuffer-like row/segment data structure (`mask_row_t` and `mask_seg_t`) to track transparent and opaque segments alongside depth values for correct occlusion testing against 3D models `[src/r_soft/render_mask.h:32-63]()`.

Sources: `src/r_soft/render_mask.c:61-96`, `src/r_soft/render_mask.h:32-63`

### 2D Bitmaps and Scalers

The 2D bitmap subsystem (`render_bitmap.c`) initializes through `render_bitmap_soft_init` and handles scaling, source/destination clipping, and blitting of background images, UI elements, and fonts `[src/r_soft/render_bitmap.c:66-73]()`. The `setScaler` function dynamically allocates and computes coordinate scaling lookup tables for resizing operations `[src/r_soft/render_bitmap.c:95-146]()`.

Sources: `src/r_soft/render_bitmap.c:66-74`, `src/r_soft/render_bitmap.c:95-146`

---

## 2. Rasterization Architecture and SBuffer Overview

The software renderer relies on a custom span-buffer (`SBuffer`) rasterizer to render filled and textured polygons with per-pixel depth testing. 

```mermaid
graph TD
  A["render_startFrame"] --> B["draw.startFrame"]
  B --> C["Polygon Rasterization & Z-Buffer Test"]
  C --> D["SBuffer Span Generation"]
  D --> E["render_endFrame"]
  E --> F["draw.endFrame"]

  style A fill:#fff,stroke:#333,stroke-width:1px
  style B fill:#fff,stroke:#333,stroke-width:1px
  style C fill:#fff,stroke:#333,stroke-width:2px
  style D fill:#fff,stroke:#333,stroke-width:2px
  style E fill:#fff,stroke:#333,stroke-width:1px
  style F fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2: Frame rendering lifecycle involving `render_startFrame`, span rasterization, and `render_endFrame`.*

### Child Page Links

- For details on the span/segment buffer algorithm, z-testing, span generation cases, and surface flushing, see [SBuffer Rasterizer](#4.3.1).
- For details on 8/16/24/32-bit `draw_sbuffer` variants, span rendering include files, and assembly routines, see [Per-Depth Span Routines and m68k Assembly](#4.3.2).

Sources: `src/r_soft/render.c:180-200`

---

# Page: SBuffer Rasterizer

# SBuffer Rasterizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r_soft/draw.c](src/r_soft/draw.c)
- [src/r_soft/draw.h](src/r_soft/draw.h)
- [src/r_soft/draw_sbuffer.c](src/r_soft/draw_sbuffer.c)
- [src/r_soft/draw_sbuffer.h](src/r_soft/draw_sbuffer.h)
- [src/r_soft/draw_sbuffer16.h](src/r_soft/draw_sbuffer16.h)
- [src/r_soft/draw_sbuffer24.h](src/r_soft/draw_sbuffer24.h)
- [src/r_soft/draw_sbuffer32.h](src/r_soft/draw_sbuffer32.h)
- [src/r_soft/draw_sbuffer8.h](src/r_soft/draw_sbuffer8.h)

</details>



## Purpose and Scope

The SBuffer (Segment/Span Buffer) rasterizer is the core software rendering subsystem in `reevengi` (`src/r_soft/`), responsible for scanline-based polygon rasterization, depth testing (`z-testing`), and fragment sorting for Resident Evil background and character geometry. It manages screen rows using discrete segment and span structures to handle occlusions and render primitives across 8-bit, 16-bit, 24-bit, and 32-bit color depths.

Sources: `[src/r_soft/draw_sbuffer.c:1-128]`, `[src/r_soft/draw_sbuffer.h:1-56]()`

---

## Data Structures and Memory Layout

The SBuffer architecture organizes screen rasterization per scanline row using static/dynamic arrays bounded by `MAX_SEGMENTS` and `MAX_SPANS`.

* `sbuffer_point_t`: Defines vertex attributes at segment endpoints, including screen coordinate `x`, RGB color floats (`r`, `g`, `b`), texture coordinates (`u`, `v`), and inverse depth `w` (`1/z`) `[src/r_soft/draw_sbuffer.h:34-40]()`.
* `sbuffer_segment_t`: Represents a rasterized line segment on a scanline, storing rendering parameters (`render_mode`, `tex_num_pal`, `masking`), a pointer to `render_texture_t`, and `start`/`end` `sbuffer_point_t` structures `[src/r_soft/draw_sbuffer.h:43-50]()`.
* `sbuffer_span_t`: Represents a contiguous span interval (`x1` to `x2`) on a row, referencing a segment `id` and chaining to the `next` span `[src/r_soft/draw_sbuffer.c:72-76]()`.
* `sbuffer_row_t`: Manages the collection of segments (`segment[]`) and spans (`span[]`) for a single vertical scanline row, keeping track of `num_segs`, `num_spans`, and `first_span` `[src/r_soft/draw_sbuffer.c:78-86]()`.

```mermaid
graph TD
  sbuffer_row_t["sbuffer_row_t"] -->|contains arrays| sbuffer_segment_t["sbuffer_segment_t[]"]
  sbuffer_row_t -->|contains arrays| sbuffer_span_t["sbuffer_span_t[]"]
  sbuffer_segment_t -->|stores endpoints| sbuffer_point_t["sbuffer_point_t (start/end)"]
  sbuffer_span_t -->|references| sbuffer_segment_t
  sbuffer_segment_t -->|points to| render_texture_t["render_texture_t"]
```

Sources: `[src/r_soft/draw_sbuffer.c:56-86]`, `[src/r_soft/draw_sbuffer.h:30-50]()`

---

## Span/Segment Buffer Algorithm and Z-Testing

When geometry primitives (triangles, quads, or polygons) are submitted via `polyFill`, `polyGouraud`, or `polyTexture`, the rasterizer breaks them down into horizontal line intervals. Each scanline row processes incoming segments against existing spans using a depth test (`z-testing`).

The function pointer `gen_seg_spans` is configured at initialization to point to either `gen_seg_spans_ztest` or `gen_seg_spans_noztest` `[src/r_soft/draw_sbuffer.c:119-149]()`. 

```mermaid
graph TD
  subgraph CodeEntitySpace ["SBuffer Control Flow"]
    A[draw_init_sbuffer] -->|sets callback| B["gen_seg_spans = gen_seg_spans_ztest"]
    C[draw_poly_sbuffer] -->|generates hlines| D[gen_seg_spans]
    D --> E{Z-Test Enabled?}
    E -->|Yes| F[gen_seg_spans_ztest]
    E -->|No| G[gen_seg_spans_noztest]
    F --> H[flush_sbuffer]
    G --> H
    H --> I[draw_render_fill / draw_render_gouraud / draw_render_textured]
  end
```

Sources: `[src/r_soft/draw_sbuffer.c:119-152]`, `[src/r_soft/draw_sbuffer.c:192-233]()`

---

## Span Generation and Clipping Cases

When inserting a new segment into a row's span list, the algorithm compares the depth (`w` value) of the incoming segment against existing spans. This yields specific geometric overlap cases, defined by segment relationship constants:

* `SEG1_FRONT`: The new segment is entirely in front of the existing span (occludes it).
* `SEG1_BEHIND`: The new segment is entirely behind the existing span (discarded or clipped).
* `SEG1_CLIP_LEFT`: Partial overlap where the new segment extends past the left edge of the existing span.
* `SEG1_CLIP_RIGHT`: Partial overlap where the new segment extends past the right edge of the existing span.

Constants such as `MAX_SEGMENTS` (128), `MAX_SPANS` (256), and `SPAN_INVALID` (-1) govern buffer limits and state tracking during these clipping evaluations `[src/r_soft/draw_sbuffer.c:56-64]()`.

Sources: `[src/r_soft/draw_sbuffer.c:56-87]`, `[src/r_soft/draw_sbuffer.c:119-120]()`

---

## Flush to Surface and Rendering Backends

Once all primitives for a frame have been decomposed into spans across all rows, `flush_sbuffer` iterates through `sbuffer_rows` and draws the final pixels to the target `SDL_Surface` `[src/r_soft/draw_sbuffer.c:112]()`. 

The drawing operation dispatches to specific rendering functions based on color depth (8, 16, 24, or 32 bits) and perspective correction mode (`PERSCORR_LINE`, `PERSCORR_P16`, `PERSCORR_PIX`, or `NO_PERSCORR`) `[src/r_soft/draw_sbuffer.c:192-233]()`.

| Color Depth | Fill Routine | Gouraud Routine | Textured Routine (Sample) |
| :--- | :--- | :--- | :--- |
| **8-bit** | `draw_render_fill8` `[src/r_soft/draw_sbuffer8.h:31]()` | `draw_render_gouraud8_pc0` `[src/r_soft/draw_sbuffer8.h:33]()` | `draw_render_textured8_pc0trans` `[src/r_soft/draw_sbuffer8.h:42]()` |
| **16-bit** | `draw_render_fill16` `[src/r_soft/draw_sbuffer16.h:31]()` | `draw_render_gouraud16_pc1` `[src/r_soft/draw_sbuffer16.h:34]()` | `draw_render_textured16_pc1trans` `[src/r_soft/draw_sbuffer16.h:43]()` |
| **24-bit** | `draw_render_fill24` `[src/r_soft/draw_sbuffer24.h:31]()` | `draw_render_gouraud24_pc1` `[src/r_soft/draw_sbuffer24.h:34]()` | `draw_render_textured24_pc2trans` `[src/r_soft/draw_sbuffer24.h:44]()` |
| **32-bit** | `draw_render_fill32` `[src/r_soft/draw_sbuffer32.h:31]()` | `draw_render_gouraud32_pc1` `[src/r_soft/draw_sbuffer32.h:34]()` | `draw_render_textured32_pc3trans` `[src/r_soft/draw_sbuffer32.h:45]()` |

For 68k-based targets, optimized assembly routines (e.g., `draw_render_textured16_pc1opaquem68k`) are conditionally compiled into the pipeline `[src/r_soft/draw_sbuffer.c:201-204]`, `[src/r_soft/draw_sbuffer8.h:47-52]()`.

Sources: `[src/r_soft/draw_sbuffer.c:192-244]`, `[src/r_soft/draw_sbuffer8.h:31-52]`, `[src/r_soft/draw_sbuffer16.h:31-52]`, `[src/r_soft/draw_sbuffer24.h:31-47]`, `[src/r_soft/draw_sbuffer32.h:31-47]`

---

# Page: Per-Depth Span Routines and m68k Assembly

# Per-Depth Span Routines and m68k Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r_soft/draw_sbuffer16.c](src/r_soft/draw_sbuffer16.c)
- [src/r_soft/draw_sbuffer24.c](src/r_soft/draw_sbuffer24.c)
- [src/r_soft/draw_sbuffer32.c](src/r_soft/draw_sbuffer32.c)
- [src/r_soft/draw_sbuffer8.c](src/r_soft/draw_sbuffer8.c)
- [src/r_soft/span_fill.inc.c](src/r_soft/span_fill.inc.c)
- [src/r_soft/span_gouraud.inc.c](src/r_soft/span_gouraud.inc.c)
- [src/r_soft/span_textured.inc.c](src/r_soft/span_textured.inc.c)
- [src/r_soft/span_textured16.m68k.inc.c](src/r_soft/span_textured16.m68k.inc.c)
- [src/r_soft/span_textured8.m68k.inc.c](src/r_soft/span_textured8.m68k.inc.c)
- [src/r_soft/span_textured8nopal.m68k.inc.c](src/r_soft/span_textured8nopal.m68k.inc.c)

</details>



## Purpose and Scope
This page details the implementation of the per-depth drawing variants (`draw_sbuffer8.c`, `draw_sbuffer16.c`, `draw_sbuffer24.c`, and `draw_sbuffer32.c`), the template-like include files (`span_fill.inc.c`, `span_gouraud.inc.c`, and `span_textured.inc.c`), and the Motorola 68k (`m68k`) assembly-optimized rendering routines used by the software renderer (`r_soft`) in `reevengi`.

---

## 1. Color Depth (BPP) Variant Architecture

The SBuffer software renderer generates spans and dispatches them to color depth-specific routines. Rather than duplicating span rasterization logic across 8-bit, 16-bit, 24-bit, and 32-bit targets, `reevengi` uses a macro-based inclusion pattern. Each depth-specific C file defines canvas-dependent macros (`BPP`, `PIXEL_TYPE`, `TEXTURE_PIXEL_TYPE`, `WRITE_PIXEL`, `WRITE_PIXEL_GONEXT`, `PIXEL_GONEXT`, and `PIXEL_FROM_RGB`) and then includes shared implementation files.

- `src/r_soft/draw_sbuffer8.c`: Configures 8-bit indexed color drawing using nearest-index dithering [src/r_soft/draw_sbuffer8.c:1-104]().
- `src/r_soft/draw_sbuffer16.c`: Configures 16-bit high-color drawing [src/r_soft/draw_sbuffer16.c:1-104]().
- `src/r_soft/draw_sbuffer24.c`: Configures 24-bit true-color drawing with endian-aware RGB byte swapping macros [src/r_soft/draw_sbuffer24.c:1-115]().
- `src/r_soft/draw_sbuffer32.c`: Configures 32-bit direct-color drawing [src/r_soft/draw_sbuffer32.c:1-100]().

```mermaid
graph TD
    subgraph "Color Depth Files"
        B8["draw_sbuffer8.c"]
        B16["draw_sbuffer16.c"]
        B24["draw_sbuffer24.c"]
        B32["draw_sbuffer32.c"]
    end

    subgraph "Shared Include Templates"
        SF["span_fill.inc.c"]
        SG["span_gouraud.inc.c"]
        ST["span_textured.inc.c"]
    end

    subgraph "Hardware Assembly Units"
        M8["span_textured8.m68k.inc.c"]
        M16["span_textured16.m68k.inc.c"]
    end

    B8 --> SF
    B8 --> SG
    B8 --> ST
    B8 --> M8

    B16 --> SF
    B16 --> SG
    B16 --> ST
    B16 --> M16

    B24 --> SF
    B24 --> SG
    B24 --> ST

    B32 --> SF
    B32 --> SG
    B32 --> ST

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: SBuffer BPP macro injection and include architecture linking depth files to shared span algorithms.*

Sources: `[src/r_soft/draw_sbuffer8.c:1-104](), [src/r_soft/draw_sbuffer16.c:1-104](), [src/r_soft/draw_sbuffer24.c:1-115](), [src/r_soft/draw_sbuffer32.c:1-100]()`

---

## 2. Core Span Rendering Include Files

The shared include files implement specific rasterization operations: flat filling, Gouraud shading, and texture mapping. Function names are dynamically generated using preprocessor concatenation macros (`FNDEF2`, `FNDEF3`, `FNDEF4`).

### 2.1 Span Fill (`span_fill.inc.c`)
Implements `draw_render_fill` [src/r_soft/span_fill.inc.c:16-37](). It takes segment start parameters, evaluates optional perspective correction on the base color components (`r`, `g`, `b`), maps them to surface pixel format using `PIXEL_FROM_RGB`, and rapidly loops across the span width writing pixels via `WRITE_PIXEL_GONEXT`.

### 2.2 Gouraud Shading (`span_gouraud.inc.c`)
Implements color-interpolated shading variants (`draw_render_gouraud_pc0`, `_pc1`, and `_pc3`) [src/r_soft/span_gouraud.inc.c:1-131](). 
- `_pc0`: Linear RGB interpolation across the span.
- `_pc1` / `_pc3`: Perspective-correct interpolation dividing by depth value `w` during step evaluation.

### 2.3 Texture Mapping (`span_textured.inc.c`)
Implements texture-mapped span variants (`draw_render_textured_BPP_pcX_SUFFIX`) [src/r_soft/span_textured.inc.c:1-272](). 
- Supports `opaque` and `trans` (alpha testing/transparency) pixel writing macros.
- Handles paletted textures (looking up indices through `tex->palettes` and `tex->alpha_palettes`) as well as direct-color textures [src/r_soft/span_textured.inc.c:67-102]().
- Implements perspective correction modes (`_pc0` for affine, `_pc1` for 1/w division at endpoints, and `_pc2` for 16-pixel block subdivision).

```mermaid
graph TD
    subgraph "Span Include Implementation Code Entities"
        SF_INC["span_fill.inc.c\ndraw_render_fill"]
        SG_INC["span_gouraud.inc.c\ndraw_render_gouraud_pc0/pc1/pc3"]
        ST_INC["span_textured.inc.c\ndraw_render_textured_BPP_pc0/pc1/pc2"]
    end

    subgraph "Execution Flow"
        SBUF["sbuffer_segment_t"] --> SF_INC
        SBUF --> SG_INC
        SBUF --> ST_INC
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Code Entity Space mapping for span rasterization include routines.*

Sources: `[src/r_soft/span_fill.inc.c:1-37](), [src/r_soft/span_gouraud.inc.c:1-131](), [src/r_soft/span_textured.inc.c:1-272]()`

---

## 3. Motorola 68k (`m68k`) Assembly Optimizations

When compiled for `__GNUC__` and `__m68k__`, specialized assembly routines are included to accelerate textured span rendering on Motorola 680x0 systems equipped with a Floating Point Unit (FPU).

### 3.1 8-bit Assembly Routines (`span_textured8.m68k.inc.c`)
- Defines `draw_render_textured8_pc0opaquem68k` and `draw_render_textured8_pc1opaquem68k` [src/r_soft/span_textured8.m68k.inc.c:5-193]().
- Uses inline FPU instructions (`fmove`, `fsglmul`, `fsgldiv`) to compute fixed-point initial values (`ui`, `vi`, `dui`, `dvi`) and subpixel offsets.
- Unrolls inner loops in assembly, utilizing dual-pixel writes, bit manipulation (`roll`, `lsrw`), and address register indirect with displacement.

### 3.2 16-bit Assembly Routines (`span_textured16.m68k.inc.c`)
- Defines `draw_render_textured16_pc0opaquem68k`, `draw_render_textured16_pc1opaquem68k`, and `draw_render_textured16_pc2opaquem68k` [src/r_soft/span_textured16.m68k.inc.c:3-293]().
- Manages 16-bit destination surface writes with loop decrementing via `dbra` (`bpls 0b`) instructions for maximum retro-hardware throughput.

Sources: `[src/r_soft/span_textured8.m68k.inc.c:1-191](), [src/r_soft/span_textured16.m68k.inc.c:1-293]()`

---

# Page: OpenGL Renderer

# OpenGL Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/g_re1/rdt_pri.c](src/g_re1/rdt_pri.c)
- [src/g_re2/rdt_pri.c](src/g_re2/rdt_pri.c)
- [src/g_re2/rdt_pri.h](src/g_re2/rdt_pri.h)
- [src/g_re2/rdt_rid.h](src/g_re2/rdt_rid.h)
- [src/g_re2/rdt_rvd.h](src/g_re2/rdt_rvd.h)
- [src/r_common/render_bitmap.h](src/r_common/render_bitmap.h)
- [src/r_opengl/.cvsignore](src/r_opengl/.cvsignore)
- [src/r_opengl/dyngl.c](src/r_opengl/dyngl.c)
- [src/r_opengl/dyngl.h](src/r_opengl/dyngl.h)
- [src/r_opengl/dyngl_gl.c](src/r_opengl/dyngl_gl.c)
- [src/r_opengl/dyngl_gl.h](src/r_opengl/dyngl_gl.h)
- [src/r_opengl/dyngl_glext.c](src/r_opengl/dyngl_glext.c)
- [src/r_opengl/dyngl_glext.h](src/r_opengl/dyngl_glext.h)
- [src/r_opengl/render.h](src/r_opengl/render.h)
- [src/r_opengl/render_bitmap.c](src/r_opengl/render_bitmap.c)
- [src/r_opengl/render_bitmap.h](src/r_opengl/render_bitmap.h)
- [src/r_opengl/render_mask.c](src/r_opengl/render_mask.c)
- [src/r_opengl/render_mask.h](src/r_opengl/render_mask.h)
- [src/r_opengl/render_mesh.h](src/r_opengl/render_mesh.h)
- [src/r_opengl/render_skel.c](src/r_opengl/render_skel.c)
- [src/r_opengl/render_skel.h](src/r_opengl/render_skel.h)
- [src/r_opengl/render_texture.h](src/r_opengl/render_texture.h)
- [src/r_soft/render.h](src/r_soft/render.h)
- [src/r_soft/render_bitmap.h](src/r_soft/render_bitmap.h)

</details>



## Purpose and Scope

The `r_opengl` backend provides hardware-accelerated rendering for `reevengi` using OpenGL. It replaces or supplements the software rasterizer (`r_soft`) by implementing dynamic OpenGL function loading (`dyngl`), hardware-accelerated 2D bitmap and font blitting, 3D skeletal animations and meshes, and camera-specific room background masking (`PRI` data).

Sources: `[src/r_opengl/render_bitmap.c:1-20]()`, `[src/r_opengl/render_skel.c:1-20]()`, `[src/r_opengl/render_mask.c:1-20]()`

---

## 1. Dynamic OpenGL Loading (`dyngl`)

To ensure runtime compatibility across platforms without linking directly against static OpenGL libraries where undesirable, `r_opengl` uses a dynamic loading abstraction module called `dyngl`. 

*   `src/r_opengl/dyngl.c` and `src/r_opengl/dyngl.h` manage loading the dynamic library context.
*   `src/r_opengl/dyngl_gl.c` and `src/r_opengl/dyngl_glext.c` resolve core OpenGL functions and extensions dynamically.

```mermaid
graph TD
    subcode["Code Entity Space"]
    MainApp["main.c"] --> InitGL["dyngl_init()"]
    InitGL --> LoadLib["dlopen / SDL_LoadObject"]
    LoadLib --> ResolveSymbols["dyngl_gl.c / dyngl_glext.c"]
    ResolveSymbols --> GlStruct["gl struct function pointers"]
    
    style MainApp fill:none,stroke:none
    style InitGL fill:none,stroke:none
    style LoadLib fill:none,stroke:none
    style ResolveSymbols fill:none,stroke:none
    style GlStruct fill:none,stroke:none
```
*Diagram 1: Dynamic OpenGL Loading Flow*

Sources: `[src/r_opengl/dyngl.c:1-50]()`, `[src/r_opengl/dyngl_gl.c:1-50]()`

---

## 2. 2D Bitmaps, Fonts, and Clipping (`render_bitmap.c`)

The 2D rendering subsystem handles backgrounds, UI elements, and fonts by mapping them onto OpenGL textured quads. The initialization function `render_bitmap_opengl_init()` registers the custom `drawImage` callback into the global `render` structure [src/r_opengl/render_bitmap.c:45-50]().

### Clipping and Projection Pipeline
Before submitting geometry, `drawImage()` performs robust clipping on both source textures and destination viewport boundaries [src/r_opengl/render_bitmap.c:52-119](). It then configures an orthogonal projection matrix matching the screen dimensions via `gl.Ortho()` [src/r_opengl/render_bitmap.c:137-139]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    CallDraw["render.bitmap.drawImage()"] --> ClipSrc["Clip source rect against tex->w / tex->h"]
    ClipSrc --> ClipDst["Clip destination rect against video.viewport"]
    ClipDst --> ProjSetup["gl.MatrixMode(GL_PROJECTION) \n gl.Ortho(...)"]
    ProjSetup --> TexXform["gl.MatrixMode(GL_TEXTURE) \n gl.Translatef / gl.Scalef"]
    TexXform --> DrawQuad["gl.Begin(GL_QUADS) ... gl.End()"]

    style CallDraw fill:none,stroke:none
    style ClipSrc fill:none,stroke:none
    style ClipDst fill:none,stroke:none
    style ProjSetup fill:none,stroke:none
    style TexXform fill:none,stroke:none
    style DrawQuad fill:none,stroke:none
```
*Diagram 2: 2D Bitmap Rendering and Transformation Flow*

Sources: `[src/r_opengl/render_bitmap.c:45-190]()`

---

## 3. 3D Skeletons and Meshes (`render_skel.c`, `render_mesh.h`)

Model hierarchies (Resident Evil `EMD` assets) are rendered via the skeletal renderer. 

### Skeleton Creation and Overrides
The function `render_skel_gl_create()` allocates a `render_skel_gl_t` structure, wraps standard software skeleton creation, and hooks the drawing routine to `draw()` [src/r_opengl/render_skel.c:53-81]().

```c
render_skel_t *render_skel_gl_create(void *emd_file, Uint32 emd_length, struct render_texture_s *texture);
```
*Definition: [src/r_opengl/render_skel.c:53]()*

### Render Modes
The `draw()` function inspects `render.render_mode` to configure OpenGL state before delegating to `gl_skel->softDraw()` [src/r_opengl/render_skel.c:83-118]():

| Render Mode Macro | OpenGL State Configuration | Source Line Reference |
| :--- | :--- | :--- |
| `RENDER_WIREFRAME` | `gl.PolygonMode(GL_FRONT_AND_BACK, GL_LINE)` | [src/r_opengl/render_skel.c:91-93]() |
| `RENDER_FILLED` | `gl.ShadeModel(GL_FLAT)` | [src/r_opengl/render_skel.c:94-96]() |
| `RENDER_GOURAUD` | `gl.ShadeModel(GL_SMOOTH)` | [src/r_opengl/render_skel.c:97-99]() |
| `RENDER_TEXTURED` | Enables `gl_tex->textureTarget` and sets texture matrices | [src/r_opengl/render_skel.c:100-114]() |

Sources: `[src/r_opengl/render_skel.c:53-134]()`, `[src/r_opengl/render_skel.h:34-44]()`

---

## 4. Background Masking (`render_mask.c`)

Resident Evil rooms use depth and occlusion masks (`PRI` format) to determine whether character models appear in front of or behind background elements. 

### Mask Object Initialization
`render_mask_opengl_create()` allocates a `render_mask_gl_t` container holding an array of geometry zones (`render_mask_gl_zone_t`) [src/r_opengl/render_mask.c:52-75](), [src/r_opengl/render_mask.h:31-45]().

### Execution of `drawMask`
When `drawMask()` is invoked, it disables dithering and dirty rectangles, binds the mask texture, enables color masking (`gl.ColorMask`), and renders screen-space quad zones with depth testing enabled [src/r_opengl/render_mask.c:125-169]().

Sources: `[src/r_opengl/render_mask.c:52-170]`, `[src/r_opengl/render_mask.h:31-50]()`

---

# Page: Assets, I/O and Media

# Assets, I/O and Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background_tim.c](src/background_tim.c)
- [src/background_tim.h](src/background_tim.h)
- [src/filesystem.c](src/filesystem.c)
- [src/filesystem.h](src/filesystem.h)
- [src/physfsrwops.c](src/physfsrwops.c)
- [src/physfsrwops.h](src/physfsrwops.h)

</details>



The Assets, I/O, and Media subsystem provides the foundation for reading Resident Evil game data across various platforms and formats. It encapsulates filesystem abstraction via PhysicsFS, integration with SDL through custom RWops, background image and palette decoding (such as TIM and BSS), and movie playback handling.

As a parent page, this section offers a high-level architectural view. For deep technical details, refer to the child pages:
- [Virtual Filesystem](#5.1)
- [Background Images and Depackers](#5.2)
- [Movie Playback](#5.3)

---

## 5.1 Virtual Filesystem

The virtual filesystem layer abstracts file access across native host directories and compressed game archives (such as `.PAK`, `.DAT`, or `.ISO` images). Powered by PhysicsFS [src/filesystem.c:2-3] and bridged to SDL via custom `SDL_RWops` helpers [src/physfsrwops.c:1-21], it provides case-insensitive file resolution and unified loading routines.

Archives are mounted dynamically at runtime, allowing the engine to transparently query assets without knowing whether they reside loosely on disk or inside packed containers.

```mermaid
graph TD
    A["ApplicationLayer"] --> B["FS_Load(const char *filename, PHYSFS_sint64 *filelength)"]
    A --> C["FS_makeRWops(const char *filename)"]
    B --> D["PHYSFSEXT_locateCorrectCase(char *filename2)"]
    C --> D
    D --> E["PHYSFS_openRead(const char *filename2)"]
    E --> F["PHYSFSRWOPS_makeRWops(PHYSFS_File *handle)"]
    F --> G["SDL_RWops"]
    
    sub_title["Figure 1: VFS and SDL_RWops Bridge Architecture"]
```
*Sources: `[src/filesystem.c:56-250]()`, `[src/physfsrwops.c:52-229]()`*

For details, see [Virtual Filesystem](#5.1).

---

## 5.2 Background Images and Depackers

Resident Evil static pre-rendered backgrounds are stored in custom image containers—primarily PlayStation TIM files [src/background_tim.h:26-44] or BSS formats—often requiring specialized palette conversions, bit-depth handling (4-bit, 8-bit, 15-bit, or 24-bit) [src/background_tim.c:71-91], and MDEC/VLC/IDCT block depacking. 

The loader parses file headers, manages color palettes, handles surface creation via SDL [src/background_tim.c:129], and prepares raw pixel data for ingestion by the active video renderer backend.

```mermaid
graph TD
    A["SDL_RWops *src"] --> B["background_tim_load(SDL_RWops *src, int row_offset)"]
    B --> C["SDL_RWread header & tim_header_t"]
    C --> D{"tim_header.type"}
    D -->|TIM_TYPE_BPP4| E["Decode 4-bit Palette & Pixels"]
    D -->|TIM_TYPE_BPP8| F["Decode 8-bit Palette & Pixels"]
    D -->|TIM_TYPE_BPP15| G["Decode 15-bit Direct Color"]
    E --> H["SDL_CreateRGBSurface(...)"]
    F --> H
    G --> H
    H --> I["SDL_Surface *surface"]

    sub_title["Figure 2: TIM Background Loading Pipeline"]
```
*Sources: `[src/background_tim.c:36-247]`, `[src/background_tim.h:21-55]`*

For details, see [Background Images and Depackers](#5.2).

---

## 5.3 Movie Playback

The movie playback subsystem manages full-motion video (FMV) streams commonly found in Resident Evil titles. It interfaces with FFmpeg for container demuxing and video decoding, implementing custom input/output hooks to feed sector-based CD streams and presenting decoded frames through SDL or OpenGL display contexts.

For details, see [Movie Playback](#5.3).

---

# Page: Virtual Filesystem

# Virtual Filesystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diff/Makefile.am](diff/Makefile.am)
- [diff/physfs-2.0-rofs.diff](diff/physfs-2.0-rofs.diff)
- [diff/physfs-rofs.diff](diff/physfs-rofs.diff)
- [extra/emd.c](extra/emd.c)
- [extra/rdt.c](extra/rdt.c)
- [extra/tmd.c](extra/tmd.c)
- [src/filesystem.c](src/filesystem.c)
- [src/filesystem.h](src/filesystem.h)
- [src/g_common/fs_ignorecase.c](src/g_common/fs_ignorecase.c)
- [src/g_common/fs_ignorecase.h](src/g_common/fs_ignorecase.h)
- [src/physfsrwops.c](src/physfsrwops.c)
- [src/physfsrwops.h](src/physfsrwops.h)

</details>



## Purpose and Scope
The Virtual Filesystem (VFS) subsystem in `reevengi` provides a unified, platform-independent asset access layer built on top of **PhysicsFS**. It handles directory searches, archive mounting, transparent case-insensitive path resolution for legacy Resident Evil assets, integration with SDL via `SDL_RWops`, and custom archive decryption/decompression for Resident Evil 3 (`rofs` format).

Sources: `src/filesystem.c`, `src/filesystem.h`, `src/physfsrwops.c`, `src/physfsrwops.h`, `src/g_common/fs_ignorecase.c`, `diff/physfs-rofs.diff`

---

## Core Initialization and File Loading

The filesystem layer is initialized via `FS_Init()`, which bootstraps PhysicsFS, sets the base write directory, and prepares search paths. Asset loading is handled by `FS_Load()`, which automatically corrects path casing before opening files, queries file lengths, allocates a memory buffer, and reads the file payload using PhysicsFS primitives (`PHYSFS_read` or `PHYSFS_readBytes` depending on the detected PhysicsFS version).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Start["Main Startup"] --> Init["FS_Init(char *argv0)"]
    Init --> Mount["FS_AddArchive(const char *filename)"]
    Mount --> Load["FS_Load(const char *filename, PHYSFS_sint64 *filelength)"]
    Load --> Locate["PHYSFSEXT_locateCorrectCase(char *filename2)"]
    Locate --> Open["PHYSFS_openRead(char *filename2)"]
    Open --> Read["PHYSFS_readBytes / PHYSFS_read"]
    Read --> Buffer["Return allocated buffer"]

    style Start fill:#fff,stroke:#333,stroke-width:2px
    style Init fill:#fff,stroke:#333,stroke-width:2px
    style Mount fill:#fff,stroke:#333,stroke-width:2px
    style Load fill:#fff,stroke:#333,stroke-width:2px
    style Locate fill:#fff,stroke:#333,stroke-width:2px
    style Open fill:#fff,stroke:#333,stroke-width:2px
    style Read fill:#fff,stroke:#333,stroke-width:2px
    style Buffer fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: VFS Initialization and Asset Loading Data Flow*

Sources: `src/filesystem.c:56-184`, `src/filesystem.h:30-37`

---

## Case-Insensitive Path Lookup (`fs_ignorecase.c`)

Resident Evil assets often contain mixed or incorrect casing across different platforms (PC vs. PlayStation). To prevent file-not-found errors on case-sensitive filesystems (such as Linux/Unix), `reevengi` incorporates Ryan C. Gordon's PhysicsFS ignorecase extension.

The function `PHYSFSEXT_locateCorrectCase()` parses path components sequentially, invoking `locateOneElement()` on each directory segment. If an exact match is not found, it enumerates the directory contents via `PHYSFS_enumerateFiles()` and performs a case-insensitive comparison using `caseInsensitiveStringCompare()`, rewriting the buffer in-place with the correct on-disk case.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Input["PHYSFSEXT_locateCorrectCase(char *buf)"] --> Loop["Iterate path components split by /"]
    Loop --> Locate["locateOneElement(char *buf)"]
    Locate --> Exact{"PHYSFS_exists(buf)"}
    Exact -- Yes --> Success["Return match"]
    Exact -- No --> Enum["PHYSFS_enumerateFiles(dir)"]
    Enum --> Cmp["caseInsensitiveStringCompare(*i, ptr)"]
    Cmp -- Match found --> Overwrite["strcpy(ptr, *i)"]
    Overwrite --> Success

    style Input fill:#fff,stroke:#333,stroke-width:2px
    style Loop fill:#fff,stroke:#333,stroke-width:2px
    style Locate fill:#fff,stroke:#333,stroke-width:2px
    style Exact fill:#fff,stroke:#333,stroke-width:2px
    style Success fill:#fff,stroke:#333,stroke-width:2px
    style Enum fill:#fff,stroke:#333,stroke-width:2px
    style Cmp fill:#fff,stroke:#333,stroke-width:2px
    style Overwrite fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Case-Insensitive Path Resolution Logic*

Sources: `src/g_common/fs_ignorecase.c:32-112`, `src/g_common/fs_ignorecase.h:55-78`

---

## SDL `RWops` Integration (`physfsrwops.c`)

To allow media loaders (such as FFmpeg or image decoders) that expect standard SDL I/O abstractions to read seamlessly from PhysicsFS virtual files or archives, `reevengi` bridges PhysicsFS file handles (`PHYSFS_File`) to `SDL_RWops` structures.

The bridge implements custom function pointers for seeking, reading, writing, and closing:
- `physfsrwops_seek()`: Handles `SEEK_SET`, `SEEK_CUR`, and `SEEK_END` by translating offsets to PhysicsFS calls (`PHYSFS_tell`, `PHYSFS_fileLength`, `PHYSFS_seek`).
- `physfsrwops_read()`: Reads binary blocks using `PHYSFS_readBytes` (or `PHYSFS_read` for older PhysicsFS versions).
- `physfsrwops_write()`: Writes binary blocks using `PHYSFS_writeBytes` or `PHYSFS_write`.
- `physfsrwops_close()`: Closes the underlying PhysicsFS file handle and frees the `SDL_RWops` structure.

```c
SDL_RWops *FS_makeRWops(const char *filename)
{
	PHYSFS_file	*curfile;
	char *filename2;
	// ... case correction and opening ...
	return PHYSFSRWOPS_makeRWops(curfile);
}
```
Sources: `src/filesystem.c:228-250`, `src/physfsrwops.c:52-250`, `src/physfsrwops.h:48-84`

---

## Resident Evil 3 Archive Support (`rofs`)

Resident Evil 3 PC archives (`rofs<n>.dat`) use a custom container format with encrypted blocks and LZSS compression. PhysicsFS is patched via `diff/physfs-rofs.diff` to register a custom archiver (`__PHYSFS_ArchiveInfo_ROFS` and `__PHYSFS_DirFunctions_ROFS`).

### Archive Structure and Decryption Pipeline
When a file inside a `rofs` archive is opened, the VFS initializes block decryption using a keyed pseudorandom number generator (`rofs_next_key`) driven by a static `base_array`, followed by LZSS block decompression.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Open["ROFS_openRead(DirHandle *h, const char *name, int *exist)"] --> DecInit["rofs_decrypt_block_init(fvoid *opaque)"]
    DecInit --> NextKey["rofs_next_key(PHYSFS_uint32 *key)"]
    NextKey --> DecByte["rofs_decrypt_byte(fvoid *opaque, PHYSFS_uint8 value)"]
    DecByte --> DepackInit["rofs_depack_block_init(fvoid *opaque)"]
    DepackInit --> Depack["rofs_depack_block(fvoid *opaque, void *buffer, srcLen, dstLen)"]
    Depack --> Output["Decrypted & Decompressed Asset Data"]

    style Open fill:#fff,stroke:#333,stroke-width:2px
    style DecInit fill:#fff,stroke:#333,stroke-width:2px
    style NextKey fill:#fff,stroke:#333,stroke-width:2px
    style DecByte fill:#fff,stroke:#333,stroke-width:2px
    style DepackInit fill:#fff,stroke:#333,stroke-width:2px
    style Depack fill:#fff,stroke:#333,stroke-width:2px
    style Output fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 3: ROFS Decryption and Decompression Pipeline*

### Key ROFS Structures
- `ROFSentry`: Defines entry metadata, start positions, size, compression flags, and block allocation tables (`block_alloc`, `block_startkey`, `block_length`).
- `ROFSinfo`: Holds root archive metadata, entry counts, and directory entry arrays.
- `rofs_decrypt_t`: Tracks block decryption state, current key, xor key, and base index pointers.
- `rofs_depack_t`: Manages LZSS bit streams, dictionary buffers, and unpacking states (`ROFS_STATE_UNPACK_BYTE`, `ROFS_STATE_UNPACK_BLOCK`, `ROFS_STATE_COPY_BLOCK`).

Sources: `diff/physfs-rofs.diff:42-123`, `diff/physfs-2.0-rofs.diff:58-122`

---

# Page: Background Images and Depackers

# Background Images and Depackers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background_bss.c](src/background_bss.c)
- [src/background_bss.h](src/background_bss.h)
- [src/background_tim.c](src/background_tim.c)
- [src/background_tim.h](src/background_tim.h)
- [src/depack_mdec.c](src/depack_mdec.c)
- [src/depack_mdec.h](src/depack_mdec.h)
- [src/depack_vlc.c](src/depack_vlc.c)
- [src/depack_vlc.h](src/depack_vlc.h)
- [src/g_re2/adt.c](src/g_re2/adt.c)
- [src/g_re2/adt.h](src/g_re2/adt.h)
- [src/idctfst.c](src/idctfst.c)
- [src/idctfst.h](src/idctfst.h)
- [src/r_soft/render_bitmap.c](src/r_soft/render_bitmap.c)

</details>



## Purpose and Scope

This page details the background image subsystem in `reevengi`, covering how static room backgrounds are loaded, depacked, and transferred to the rendering pipeline. It focuses on TIM image parsing, BSS background streaming containers, VLC (Variable Length Coding) / MDEC (Macroblock Decoder) / IDCT (Inverse Discrete Cosine Transform) depackers, RE2 ADT background decompression, and their integration into render textures.

---

## 1. Background Container Formats and Loaders (TIM and BSS)

The engine handles multiple background asset formats depending on the game title and asset source. The two primary static background pathways are TIM (PlayStation texture format) and BSS (PlayStation MDEC-compressed background streams).

### TIM Background Loading

TIM files are parsed via `background_tim_load()` [src/background_tim.c:36-247] using header structures defined in `src/background_tim.h` [src/background_tim.h:36-49]. 

The loader reads the `tim_header_t` [src/background_tim.h:36-44], validates the `MAGIC_TIM` signature (`0x10`) [src/background_tim.h:26], and determines the bits-per-pixel type (`TIM_TYPE_BPP4`, `TIM_TYPE_BPP8`, or `TIM_TYPE_BPP15`) [src/background_tim.h:28-32]. Depending on the type, palettes are loaded and converted into SDL color arrays, and pixel data is mapped into an `SDL_Surface` [src/background_tim.c:94-230].

```mermaid
graph TD
    A["SDL_RWops *src"] --> B["background_tim_load"]
    B --> C["tim_header_t check"]
    C -->|MAGIC_TIM| D{"tim_header->type"}
    D -->|TIM_TYPE_BPP4| E["Load 4-bit Palette & Pixels"]
    D -->|TIM_TYPE_BPP8| F["Load 8-bit Palette & Pixels"]
    D -->|TIM_TYPE_BPP15| G["Load 15-bit Direct Pixels"]
    E --> H["SDL_CreateRGBSurface"]
    F --> H
    G --> H
    H --> I["SDL_Surface *surface"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/background_tim.c:36-247](), [src/background_tim.h:21-55]()*

### BSS Background Loading

BSS files contain camera-specific background chunks compressed with VLC and MDEC. `background_bss_load()` [src/background_bss.c:50-65] opens the BSS file through the virtual filesystem and invokes `background_vlc_load()` [src/background_bss.c:67-91].

The file offset is adjusted based on `game->num_camera` and `chunk_size` [src/background_bss.c:73]. The stream is then passed through the VLC depacker (`vlc_depack`) and subsequently decoded from MDEC format (`mdec_depack`) [src/background_bss.c:75-99]. The resulting surface is loaded into a render texture assigned to `game->room->background` [src/background_bss.c:102-108].

```mermaid
graph TD
    A["background_bss_load"] --> B["FS_makeRWops"]
    B --> C["background_vlc_load"]
    C --> D["SDL_RWseek to Camera Chunk"]
    D --> E["vlc_depack"]
    E --> F["SDL_RWFromMem"]
    F --> G["background_mdec_load"]
    G --> H["mdec_depack"]
    H --> I["mdec_surface"]
    I --> J["render.createTexture"]
    J --> K["load_from_surf"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/background_bss.c:50-116]()*

---

## 2. Depackers: VLC, MDEC, IDCT, and ADT

Background streams in Resident Evil assets rely on specialized PlayStation-era compression algorithms.

### Variable Length Coding (VLC) Depacker

`vlc_depack()` [src/depack_vlc.c:224] processes bit streams using Huffman-like tables (`VLCtab0` through `VLCtab6`, `DC_Ytab0`, `DC_UVtab0`) [src/depack_vlc.c:89-197]. It uses a bit-buffer macro expansion (`Show_Bits`, `Flush_Buffer`) [src/depack_vlc.c:46-56] to extract quantized Discrete Cosine Transform (DCT) coefficients from compressed chunks.

*Sources: [src/depack_vlc.c:1-391](), [src/depack_vlc.h:24]()*

### Macroblock Decoder (MDEC) and IDCT

`mdec_depack()` [src/depack_mdec.c:227] consumes the VLC output and reconstructs macroblocks. 
1. `iqtab_init()` initializes quantization matrices using `bs_iqtab` and `aanscales` [src/depack_mdec.c:86-95, 217-225].
2. `rl2blk()` parses run-length encoded blocks, dequantizes coefficients, and calls `IDCT()` to perform the inverse discrete cosine transform [src/depack_mdec.c:114-143]. `IDCT()` is defined via `idctfst.h` [src/idctfst.h:30].
3. `yuv2rgb24()` converts the resulting YUV macroblocks into 24-bit RGB values using fixed-point color conversion coefficients (`MULR`, `MULG`, `MULB`) and rounding tables (`ROUND`) [src/depack_mdec.c:145-194].
4. `mdec_surface()` converts the RGB buffer into an `SDL_Surface` [src/depack_mdec.h:27].

```mermaid
graph TD
    A["mdec_depack"] --> B["iqtab_init"]
    B --> C["dec_dct_out"]
    C --> D["rl2blk"]
    D --> E["IDCT Inverse Transform"]
    E --> F["yuv2rgb24 Conversion"]
    F --> G["mdec_surface"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/depack_mdec.c:63-254](), [src/depack_mdec.h:21-29](), [src/idctfst.h:21-32]()*

### ADT Background Depacker (Resident Evil 2)

Resident Evil 2 background archives use ADT compression. `adt_depack()` [src/g_re2/adt.c:31] and `adt_surface()` [src/g_re2/adt.h:31-39] handle bitfield-based Huffman tree reconstruction (`unpackArray_t`, `node_t`) [src/g_re2/adt.c:50-68] to unpack background blocks. `readSrcBits`, `readSrcOneBit`, and `readSrcBitfieldArray` navigate the compressed bit stream to rebuild pixel data [src/g_re2/adt.c:109-159].

*Sources: [src/g_re2/adt.c:1-511](), [src/g_re2/adt.h:21-41]()*

---

## 3. Pipeline: From Depacked Asset to Renderer

Once background images are decoded into `SDL_Surface` or raw memory buffers, they are encapsulated into render textures and integrated into the viewport rendering loop.

```mermaid
graph TD
    A["background_tim_load / mdec_surface"] --> B["SDL_Surface"]
    B --> C["game->room->background"]
    C --> D["render_texture_t"]
    D --> E["render_bitmap_soft_init"]
    E --> F["setScaler / drawImage"]
    F --> G["Video Backend Display"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/background_bss.c:102-108](), [src/r_soft/render_bitmap.c:66-73]()*

Background textures are bound to `game->room->background` [src/background_bss.c:104]. During the render phase, the software bitmap renderer (`render_bitmap_soft_init`) manages scaling (`setScaler`) and blitting (`drawImage`) with source and destination clipping against `video.viewport` [src/r_soft/render_bitmap.c:66-203].

*Sources: [src/background_bss.c:50-116](), [src/r_soft/render_bitmap.c:66-203]()*

---

# Page: Movie Playback

# Movie Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/view_background.h](src/view_background.h)
- [src/view_movie.c](src/view_movie.c)
- [src/view_movie.h](src/view_movie.h)
- [src/view_movie_sdl2.c](src/view_movie_sdl2.c)

</details>



## Purpose and Scope

This page documents the movie playback subsystem in `reevengi`, which handles the decoding and rendering of video cutscenes (typically `.STR` or container files) from Resident Evil assets. The implementation relies on FFmpeg libraries (`libavformat`, `libavcodec`, `libswscale`) for stream demuxing and decoding, implements custom Virtual Filesystem (VFS) and CD sector emulation layers via `SDL_RWops`, and supports multiple presentation backends including SDL1 overlays, SDL2 textures, and OpenGL textures.

Sources: `src/view_movie.c`, `src/view_movie.h`, `src/view_movie_sdl2.c`

---

## Architecture and Data Flow

The movie subsystem initializes based on runtime parameters and backend configuration (Software vs. OpenGL, SDL1 vs. SDL2). It wraps FFmpeg's format and codec contexts inside the global `view_movie_t` structure [src/view_movie.h:28-40] and interfaces with custom read/seek callbacks (`movie_ioread` and `movie_ioseek`) to stream data from `SDL_RWops` [src/view_movie.c:118,150-151].

```mermaid
graph TD
    subgraph "Filesystem & IO"
        A["filesystem.h"] --> B["SDL_RWops *movie_src"]
        B --> C["movie_ioread"]
        B --> D["movie_ioseek"]
    end
    subgraph "FFmpeg Core"
        C --> E["AVIOContext"]
        D --> E
        E --> F["AVFormatContext *fmt_ctx"]
        F --> G["AVCodecContext"]
        G --> H["sws_scale / Decoded AVFrame"]
    end
    subgraph "Presentation Backends"
        H --> I["movie_refresh_soft (SDL1 YUV)"]
        H --> J["movie_refresh_soft_sdl2 (SDL2 YV12)"]
        H --> K["movie_refresh_opengl (OpenGL Texture)"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Movie playback architecture and data flow linking file I/O, FFmpeg contexts, and display backends.*

Sources: `src/view_movie.c`, `src/view_movie.h`, `src/view_movie_sdl2.c`

---

## Custom IO and CD Sector Emulation

Game movies stored on PlayStation or PC CD-ROM assets often include raw CD sector headers or specific container magic numbers. The movie subsystem implements sector emulation and custom stream buffering to parse these formats correctly.

### Sector Emulation
- **`check_emul_cd`**: Probes the input file stream to detect whether raw CD sectors (`RAW_CD_SECTOR_SIZE` of 2352 bytes) are present versus standard data sectors (`DATA_CD_SECTOR_SIZE` of 2048 bytes) [src/view_movie.c:72-73, 146].
- **`STR_MAGIC`**: Checks for the stream magic identifier (`0x60010180`) to validate `.STR` movie files [src/view_movie.c:80].

### FFmpeg Custom IO Callbacks
Instead of relying on FFmpeg's default file opening routines, `reevengi` wires custom I/O pointers (`AVIOContext`) using `SDL_RWops`:
- **`movie_ioread`**: Reads blocks of data into the FFmpeg buffer via `SDL_RWread` [src/view_movie.c:150].
- **`movie_ioseek`**: Manages seek operations within the virtual file stream via `SDL_RWseek` [src/view_movie.c:151].

Sources: `src/view_movie.c`

---

## FFmpeg Decoding Pipeline

The decoding process is managed inside `src/view_movie.c` and hooks into FFmpeg's decoding structures. 

- **Initialization**: `movie_init()` checks parameters (`params.use_opengl`) and configures function pointers inside the global `view_movie` (`view_movie_t`) struct for refreshing, stopping, scaling, and updating frames [src/view_movie.c:167-191]. For SDL2 builds, `view_movie_init_sdl2()` re-binds these handlers to SDL2-specific render functions [src/view_movie_sdl2.c:67-73].
- **Scaling and Conversion**: Decoded frames (`AVFrame`) are converted using `sws_scale()` under the control of `img_convert_ctx` (`SwsContext`), mapping source pixel formats to target YUV / RGBA buffers [src/view_movie.c:114, src/view_movie_sdl2.c:113-143].

Sources: `src/view_movie.c`, `src/view_movie_h`, `src/view_movie_sdl2.c`

---

## Frame Presentation Backends

Frames are transferred to the screen using one of three pathways depending on the active video configuration:

```mermaid
graph TD
    subgraph "Presentation Dispatch"
        L["view_movie_update"] --> M{"Backend Type"}
        M -->|SDL1 Software| N["SDL_CreateYUVOverlay"]
        M -->|SDL2 Software| O["movie_scale_frame_soft_sdl2 / SDL_UpdateYUVTexture"]
        M -->|OpenGL| P["movie_refresh_opengl / render.createTexture"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Dispatch flow for movie frame updates across software and hardware-accelerated backends.*

### Software Rendering (SDL1 & SDL2)
- **SDL1 (`movie_refresh_soft`)**: Allocates a YUV overlay (`SDL_CreateYUVOverlay`) using `SDL_YV12_OVERLAY` tied to the target surface [src/view_movie.c:207-228].
- **SDL2 (`view_movie_sdl2.c`)**: Uses `SDL_CreateTexture` with `SDL_PIXELFORMAT_YV12` and updates texture data via `SDL_UpdateYUVTexture` before rendering with `SDL_RenderCopy` [src/view_movie_sdl2.c:75-148].

### OpenGL Rendering
- **`movie_refresh_opengl`**: Creates an RGBA surface from the codec dimensions and wraps it inside a `render_texture_t` object using `render.createTexture(0)` and `vid_texture->load_from_surf(...)` [src/view_movie.c:231-262].

Sources: `src/view_movie.c`, `src/view_movie_sdl2.c`, `src/view_background.h`

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [README](README)
- [autotools/compile](autotools/compile)
- [autotools/config.guess](autotools/config.guess)
- [autotools/config.sub](autotools/config.sub)
- [autotools/depcomp](autotools/depcomp)
- [autotools/install-sh](autotools/install-sh)
- [autotools/missing](autotools/missing)
- [configure.ac](configure.ac)
- [vs2005/config.h](vs2005/config.h)

</details>



This page provides an overview of the build tooling, IDE projects, code generators, and auxiliary scripts used to compile and interact with the `reevengi` codebase. The project supports cross-platform compilation via GNU Autotools for Unix-like environments and MinGW, as well as a native project configuration for Microsoft Visual Studio 2005.

```mermaid
graph TD
    BuildRoot["Build System Architecture"] --> AutotoolsNode["Autotools Build"]
    BuildRoot --> MSVCNode["Visual Studio Build"]
    AutotoolsNode --> ConfigAc["configure.ac"]
    AutotoolsNode --> MakeAm["Makefile.am Layout"]
    MSVCNode --> VsConfig["vs2005/config.h"]
    MSVCNode --> SlnFile["VS2005 Solution"]
```
Sources: `configure.ac` [configure.ac:1-239], `vs2005/config.h` [vs2005/config.h:1-21]

---

## 6.1 Autotools Build

The primary build system for Unix, Linux, and cross-compilation targets is based on GNU Autotools. The root configuration is driven by `configure.ac`, which checks for mandatory libraries such as SDL, PhysicsFS, and Zlib, while optionally detecting SDL_image, FFmpeg, and Libxml2 [configure.ac:1-239]. Helper scripts such as `autotools/compile`, `autotools/depcomp`, and `autotools/install-sh` manage dependency tracking and target installation across diverse POSIX shells.

For detailed information on Autoconf options, `m4` macros, directory-specific `Makefile.am` configurations, and cross-compilation workflows, see [Autotools Build](#6.1).

Sources: `configure.ac` [configure.ac:1-239], `autotools/compile` [autotools/compile:1-295]

---

## 6.2 Visual Studio Build

For Windows development using Microsoft Visual Studio, `reevengi` provides a dedicated IDE solution structure. Because MSVC does not dynamically generate configuration headers through Autotools, a hardcoded configuration file (`vs2005/config.h`) defines package metadata, OpenGL enablement, and compiler-specific workarounds (such as mapping `inline` to `_inline`) [vs2005/config.h:1-21]. 

For details on the `vs2005` solution configuration, project files (`.vcproj`), and integration rules for bytecode generators, see [Visual Studio Build](#6.2).

Sources: `vs2005/config.h` [vs2005/config.h:1-21], `ChangeLog` [ChangeLog:18-19]

---

## 6.3 Extra Tools and Blender Importers

```mermaid
graph TD
    ToolingRoot["Extra Tooling & Importers"] --> PythonImporters["Blender Python Importers"]
    ToolingRoot --> StandaloneUtils["Standalone Dumpers"]
    PythonImporters --> EmdImport["emd_import.py"]
    PythonImporters --> TmdImport["tmd_import.py"]
    StandaloneUtils --> RdtDump["rdt_dump"]
    StandaloneUtils --> BytecodeNotes["Bytecode Data Files"]
```
Sources: `README` [README:1-162], `AUTHORS` [AUTHORS:1-43]

Auxiliary utilities and asset exchange scripts are located outside the primary core engine directories. These include Python-based importers designed for Blender to load model and mesh formats (such as EMD, TMD, and PLD), as well as standalone diagnostic dumpers for inspecting raw room and texture containers.

For comprehensive documentation regarding the `extra/` python scripts, asset dumpers, and bytecode definitions, see [Extra Tools and Blender Importers](#6.3).

Sources: `README` [README:1-162], `AUTHORS` [AUTHORS:1-43]

---

# Page: Autotools Build

# Autotools Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [README](README)
- [autotools/compile](autotools/compile)
- [autotools/config.guess](autotools/config.guess)
- [autotools/config.sub](autotools/config.sub)
- [autotools/depcomp](autotools/depcomp)
- [autotools/install-sh](autotools/install-sh)
- [autotools/missing](autotools/missing)
- [configure.ac](configure.ac)
- [m4/ax_check_define.m4](m4/ax_check_define.m4)
- [m4/sdl.m4](m4/sdl.m4)
- [m4/zlib.m4](m4/zlib.m4)
- [src/r_common/Makefile.am](src/r_common/Makefile.am)
- [src/r_opengl/Makefile.am](src/r_opengl/Makefile.am)
- [src/r_soft/Makefile.am](src/r_soft/Makefile.am)
- [src/r_soft/render_texture.c](src/r_soft/render_texture.c)
- [vs2005/config.h](vs2005/config.h)

</details>



The build system for `reevengi` relies on GNU Autotools (`autoconf`, `automake`) to manage platform configuration, dependency detection, conditional compilation flags, and cross-compilation environments. This page documents the configuration options defined in `configure.ac`, custom M4 macros, helper scripts located in the `autotools/` directory, per-directory `Makefile.am` layouts, and cross-compilation support.

## 1. Configure Options and Initialization (`configure.ac`)

The master configuration script `configure.ac` initializes the package `reevengi`, version `0.19`, and specifies `src/main.c` as a sanity check for source directory integrity [configure.ac:4-10](). 

### Key Environment Checks and Options
- **Cross-Compilation Detection:** Detects if the build is cross-compiling (`$cross_compiling`), establishing separate compilation variables for the build host (`CC_FOR_BUILD`, `CCLD_FOR_BUILD`, `CFLAGS_FOR_BUILD`, `LDFLAGS_FOR_BUILD`) vs. the target host [configure.ac:23-37]().
- **Architecture Tuning (m68k):** Checks for target `m68k` hosts and appends `-D__m68k__` to both `CFLAGS` and `CCASFLAGS` when appropriate [configure.ac:48-57]().
- **SDL & SDL2 Selection:** Supports `--enable-sdl2` (default=yes), invoking `AM_PATH_SDL2` or falling back to `AM_PATH_SDL` (v1.2.0) [configure.ac:80-94]().
- **SDL_image & Zlib:** Uses pkg-config or fallback header/library checks (`CHECK_ZLIB()`, `SDL2_image`, `SDL_image`) to enable image loading capabilities (`HAVE_SDLIMAGE`) [configure.ac:98-141]().
- **PhysicsFS Integration:** Checks for PhysicsFS libraries and headers (`physfs.h`, `PHYSFS_init`), defining `HAVE_PHYSFS` and checking for error code APIs [configure.ac:143-178]().
- **XML Support:** Checks for `libxml-2.0` via pkg-config to define `HAVE_LIBXML` [configure.ac:180-186]().
- **Optional Renderers & Subsystems:** 
  - `--enable-opengl` (default=yes) defines `ENABLE_OPENGL` [configure.ac:190-205]().
  - `--enable-movies` (default=yes) checks for `libavcodec`, `libavformat`, `libswscale`, and `libavutil`, defining `ENABLE_MOVIES` [configure.ac:221-234]().
  - `--enable-script-disasm` (default=yes) enables script disassembly [configure.ac:238-239]().

```mermaid
graph TD
    A["configure.ac"] --> B["AC_CANONICAL_HOST"]
    B --> C{Cross Compiling?}
    C -- Yes --> D["Configure CC_FOR_BUILD / CFLAGS_FOR_BUILD"]
    C -- No --> E["Use Target CC / CFLAGS"]
    A --> F["Dependency Checks"]
    F --> F1["AM_PATH_SDL2 / AM_PATH_SDL"]
    F --> F2["CHECK_ZLIB()"]
    F --> F3["PHYSFS_init / libphysfs"]
    F --> F4["libxml-2.0 (LIBXML)"]
    F --> F5["FFmpeg (AVCODEC/AVFORMAT/SWSCALE/AVUTIL)"]
    A --> G["Feature Flags"]
    G --> G1["ENABLE_OPENGL"]
    G --> G2["ENABLE_MOVIES"]
    G --> G3["HAVE_SDLIMAGE"]
```
*Sources: [configure.ac:1-239]()*

---

## 2. M4 Macros and Helper Scripts

Custom and third-party M4 macros reside in the `m4/` directory, while helper scripts required by Automake are stored in `autotools/`.

- **M4 Macros (`m4/`)**:
  - `m4/sdl.m4`: Provides `AM_PATH_SDL` and `AM_PATH_SDL2` macros to detect SDL installations, compiler flags, and link requirements.
  - `m4/zlib.m4`: Defines `CHECK_ZLIB()` for locating `zlib` headers and libraries.
  - `m4/ax_check_define.m4`: Implements `AC_CHECK_DEFINE` to inspect preprocessor macro definitions (such as `__m68k__`).
- **Autotools Helper Scripts (`autotools/`)**:
  - `autotools/compile`: A wrapper script that adjusts compilation flags for compilers that do not natively understand `-c -o` (e.g., Microsoft Visual C++ `cl`) [autotools/compile:1-262]().
  - `autotools/missing`: A common fallback wrapper that handles missing or outdated GNU build tools (such as `aclocal`, `autoconf`, `automake`) during maintainer-mode builds [autotools/missing:1-204]().
  - `autotools/config.guess` & `autotools/config.sub`: Canonical host triplet detection utilities.
  - `autotools/install-sh`: Safe fallback installation script.

```mermaid
graph TD
    subnames["Autotools Helper & Macro Space"]
    subnames --> M1["m4/sdl.m4"]
    subnames --> M2["m4/zlib.m4"]
    subnames --> M3["m4/ax_check_define.m4"]
    subnames --> S1["autotools/compile"]
    subnames --> S2["autotools/missing"]
    subnames --> S3["autotools/config.guess"]
    subnames --> S4["autotools/config.sub"]
    
    M1 -->|Informs| AC["configure.ac"]
    M2 -->|Informs| AC
    M3 -->|Informs| AC
    S1 -->|Wraps| CC["Compiler Invocation"]
```
*Sources: [configure.ac:1-239](), [autotools/compile:1-262](), [autotools/missing:1-204]()*, and `m4/sdl.m4`, `m4/zlib.m4`, `m4/ax_check_define.m4`.

---

## 3. Per-Directory `Makefile.am` Layout

The build is partitioned hierarchically using static library targets (`noinst_LIBRARIES`) defined in subdirectories. These are linked together into the final `reevengi` executable.

### Renderer Subdirectories
- **Software Renderer (`src/r_soft/Makefile.am`)**: Builds `libr_soft.a` containing rasterization, S-Buffer algorithms, texturing, and m68k assembly include modules [src/r_soft/Makefile.am:1-17]().
- **OpenGL Renderer (`src/r_opengl/Makefile.am`)**: Builds `libr_opengl.a` containing dynamic GL loading (`dyngl.c`), meshes, masks, and skeletal rendering objects [src/r_opengl/Makefile.am:1-15]().
- **Common Render Objects (`src/r_common/Makefile.am`)**: Builds `libr_common.a` providing shared math, textures, text rendering, and skeleton routines [src/r_common/Makefile.am:1-13]().

```mermaid
graph TD
    Root["Top-Level Makefile.am"] --> RS["src/r_soft/Makefile.am\n(libr_soft.a)"]
    Root --> RO["src/r_opengl/Makefile.am\n(libr_opengl.a)"]
    Root --> RC["src/r_common/Makefile.am\n(libr_common.a)"]
    
    RS -->|Sources| RS_SRC["dirty_rects.c dither.c draw_sbuffer.c\nmatrix.c span_*.inc.c"]
    RO -->|Sources| RO_SRC["dyngl.c render_bitmap.c render_skel.c"]
    RC -->|Sources| RC_SRC["render_text.c render_mesh.c r_misc.c"]
```
*Sources: [src/r_soft/Makefile.am:1-17](), [src/r_opengl/Makefile.am:1-15](), [src/r_common/Makefile.am:1-13]()*

---

## 4. Cross-Compilation Support

Cross-compilation is managed through standard Autoconf host specifications (`--host=...`) and environment isolation for build-time tools:

- **Build vs. Target separation**: When `cross_compiling` is enabled, variables `CC_FOR_BUILD` and associated flags are explicitly set to native toolchains, ensuring that utilities (such as any pre-processors or code generators) can execute on the host machine while target object files are compiled with the cross-compiler [configure.ac:23-37]().
- **Platform-specific libraries**: Special target checks (e.g., Atari FreeMiNT `-mint*`) append platform-specific dependencies like `-ltiff -ljpeg -lpng` to `SYS_SDLIMAGE_ADDLIBS` [configure.ac:61-68]().

*Sources: [configure.ac:23-68]()*.

---

# Page: Visual Studio Build

# Visual Studio Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/Makefile.nmake](extra/Makefile.nmake)
- [extra/xml2scd.vcproj](extra/xml2scd.vcproj)
- [src/g_common/libg_common.vcproj](src/g_common/libg_common.vcproj)
- [src/g_re1/libg_re1.vcproj](src/g_re1/libg_re1.vcproj)
- [src/g_re1/xml_libg_re1.vcproj](src/g_re1/xml_libg_re1.vcproj)
- [src/g_re2/libg_re2.vcproj](src/g_re2/libg_re2.vcproj)
- [src/g_re2/xml_libg_re2.vcproj](src/g_re2/xml_libg_re2.vcproj)
- [src/g_re3/libg_re3.vcproj](src/g_re3/libg_re3.vcproj)
- [src/g_re3/xml_libg_re3.vcproj](src/g_re3/xml_libg_re3.vcproj)
- [src/reevengi.vcproj](src/reevengi.vcproj)
- [vs2005/reevengi.sln](vs2005/reevengi.sln)

</details>



## Purpose and Scope
This section covers the Visual Studio 2005 (`VS2005`) build system configuration for `reevengi`. It details the solution structure (`reevengi.sln`), individual project files (`.vcproj`), compiler and preprocessor definitions (including the hardcoded configuration header layout), and the integration of NMake rules (`Makefile.nmake`) for generating SCD bytecode parser definitions via the `xml2scd` tool.

Sources: `vs2005/reevengi.sln:1-100` [], `src/reevengi.vcproj:1-100` []

---

## 1. Solution and Project Topology
The Visual Studio solution file `vs2005/reevengi.sln` aggregates the main executable console application, multiple game-specific and rendering libraries, the `xml2scd` utility compiler, and specialized NMake wrapper projects responsible for generating source code from XML script definitions.

```mermaid
graph TD
    sub-graph-sol["Solution Entity Space"]
        Sol["reevengi.sln"] --> Exe["reevengi.vcproj"]
        Sol --> LibCommon["libg_common.vcproj"]
        Sol --> LibRE1["libg_re1.vcproj"]
        Sol --> LibRE2["libg_re2.vcproj"]
        Sol --> LibRE3["libg_re3.vcproj"]
        Sol --> LibRCommon["libr_common.vcproj"]
        Sol --> LibRSoft["libr_soft.vcproj"]
        Sol --> LibROpengl["libr_opengl.vcproj"]
        Sol --> ToolXml2Scd["xml2scd.vcproj"]
        Sol --> MakeRE1["xml_libg_re1.vcproj"]
        Sol --> MakeRE2["xml_libg_re2.vcproj"]
        Sol --> MakeRE3["xml_libg_re3.vcproj"]
    end
    sub-graph-code["Code Entity Mapping"]
        Exe --> MainCode["src/main.c"]
        LibCommon --> GameCommonCode["src/g_common/game.c"]
        LibRE1 --> GameRE1Code["src/g_re1/game_re1.c"]
        LibRE2 --> GameRE2Code["src/g_re2/game_re2.c"]
        LibRE3 --> GameRE3Code["src/g_re3/game_re3.c"]
        ToolXml2Scd --> Xml2ScdCode["extra/xml2scd.c"]
        MakeRE1 --> NMakeCode["extra/Makefile.nmake"]
    end
    Sol -.-> SolConfig["GlobalSection(SolutionConfigurationPlatforms)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Solution Topology bridging Natural Language solution definitions to `vs2005/reevengi.sln` and `.vcproj` projects.*

Sources: `vs2005/reevengi.sln:1-45` [], `src/g_common/libg_common.vcproj:145-190` []

---

## 2. Build Configurations and Compiler Definitions
The build setup supports four distinct solution configurations defined in `vs2005/reevengi.sln`: `Debug|Win32`, `Debug-ffmpeg|Win32`, `Release|Win32`, and `Release-ffmpeg|Win32`. 

Projects such as `src/reevengi.vcproj` and `src/g_common/libg_common.vcproj` specify preprocessor definitions, additional include paths pointing to the local `vs2005` configuration directory, and external link dependencies.

| Configuration | Preprocessor Flags | Dependent Libraries / Link Inputs |
| :--- | :--- | :--- |
| `Debug\|Win32` | `_CRT_SECURE_NO_DEPRECATE`, `HAVE_CONFIG_H`, `WIN32`, `_DEBUG`, `_CONSOLE` | `SDL.lib`, `SDLmain.lib`, `physfs.lib`, `advapi32.lib` |
| `Debug-ffmpeg\|Win32` | `_CRT_SECURE_NO_DEPRECATE`, `HAVE_CONFIG_H`, `WIN32`, `_DEBUG`, `_CONSOLE`, `ENABLE_MOVIES=1` | `SDL.lib`, `SDLmain.lib`, `physfs.lib`, `advapi32.lib`, `avcodec.lib`, `avformat.lib`, `avutil.lib` |
| `Release\|Win32` | `_CRT_SECURE_NO_DEPRECATE`, `HAVE_CONFIG_H`, `WIN32`, `NDEBUG`, `_CONSOLE` | `SDL.lib`, `SDLmain.lib`, `physfs.lib`, `advapi32.lib` |
| `Release-ffmpeg\|Win32` | `_CRT_SECURE_NO_DEPRECATE`, `HAVE_CONFIG_H`, `WIN32`, `NDEBUG`, `_CONSOLE`, `ENABLE_MOVIES=1` | `SDL.lib`, `SDLmain.lib`, `physfs.lib`, `advapi32.lib`, `avcodec.lib`, `avformat.lib`, `avutil.lib` |

Sources: `src/reevengi.vcproj:17-100` [], `src/g_common/libg_common.vcproj:17-80` []

---

## 3. SCD Code Generation and NMake Integration
Because Resident Evil script opcodes vary per title, the build process generates parsing headers and lookup tables from XML definitions (`scd1.xml`, `scd2.xml`, `scd3.xml`) prior to compiling the game libraries. This is orchestrated through Visual Studio Makefile projects (`xml_libg_re1.vcproj`, `xml_libg_re2.vcproj`, `xml_libg_re3.vcproj`) which invoke `extra/Makefile.nmake` via `nmake`.

```mermaid
sequenceDiagram
    participant VS as "VisualStudio IDE"
    participant MakeProj as "xml_libg_re1.vcproj"
    participant NMake as "Makefile.nmake"
    participant Tool as "xml2scd.exe"

    VS->>MakeProj: "Trigger Build (VCNMakeTool)"
    MakeProj->>NMake: "nmake /f Makefile.nmake SCD_XML=scd1.xml all"
    Note over NMake,Tool: "Depends on xml2scd build target completing first"
    NMake->>Tool: "xml2scd.exe scd1.xml --defines > rdt_scd_defs.gen.h"
    NMake->>Tool: "xml2scd.exe scd1.xml --types > rdt_scd_types.gen.h"
    NMake->>Tool: "xml2scd.exe scd1.xml --dumps > rdt_scd_dumps.gen.c"
    NMake->>Tool: "xml2scd.exe scd1.xml --lengths > rdt_scd_lengths.gen.c"
    NMake->>Tool: "xml2scd.exe scd1.xml --enums > rdt_scd_enums.gen.c"
    Tool-->>NMake: "Generated C/H Files"
    NMake-->>VS: "Ready for libg_re1 Compilation"
```
*Figure 2: Sequence of SCD code generation steps managed by the NMake build integration.*

Sources: `extra/Makefile.nmake:1-28` [], `src/g_re1/xml_libg_re1.vcproj:18-37` []

---

# Page: Extra Tools and Blender Importers

# Extra Tools and Blender Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/emd_import.py](extra/emd_import.py)
- [extra/pld_import.py](extra/pld_import.py)
- [extra/re1-pdemox.dat](extra/re1-pdemox.dat)
- [extra/re2-bytecode.txt](extra/re2-bytecode.txt)
- [extra/tmd_import.py](extra/tmd_import.py)

</details>



The purpose and scope of this page cover the auxiliary Python scripts found in the `extra/` directory of the `reevengi` codebase. These utilities include Blender 2.41-compatible importers for Resident Evil model formats (`EMD`, `PLD`/`PLW`, and PS1 `TMD`), alongside raw data format notes, layout definitions (`re1-pdemox.dat`), and bytecode mapping references (`re2-bytecode.txt`).

---

## 1. Blender Model Importers (`emd`, `pld`, `tmd`)

The `extra/` directory contains legacy Blender importer scripts written for Blender 2.41 using the `NMesh` API. These scripts allow reverse-engineers to load character, enemy, and item models directly into a 3D workspace for inspection.

### EMD and PLD/PLW Importers

The scripts `extra/emd_import.py` and `extra/pld_import.py` share nearly identical logic for parsing Resident Evil enemy (`EMD`) and player/actor (`PLD`/`PLW`) model containers. 

* **`readMeshRelativePosition()`**: Parses header offsets to extract root relative transformation positions for hierarchical sub-meshes (`[extra/emd_import.py:61-79]`, `[extra/pld_import.py:61-79]()`).
* **`add_mesh()`**: Reads vertex lists, normal indices, texture coordinate (UV) lists, and face index buffers for both triangles and quads (`[extra/emd_import.py:80-204]`, `[extra/pld_import.py:80-204]()`). Vertices are scaled down (`/ 100.0`) and mapped into `Blender.NMesh.Vert` instances. UV coordinates are scaled against texture dimensions (`gTextureWidth`, `gTextureHeight`).

```mermaid
graph TD
    A["File Read"] --> B["readMeshRelativePosition"]
    B --> C["add_mesh"]
    C --> D["Extract Vertex Offsets"]
    C --> E["Extract UV Offsets"]
    C --> F["Extract Face Offsets"]
    D --> G["NMesh.Vert Appends"]
    E --> H["UV List Calculation"]
    F --> I["NMesh.Face Construction"]
    I --> J["Blender Raw Mesh Output"]
```
*Sources: `extra/emd_import.py:61-204` [extra/emd_import.py:61-204](), `extra/pld_import.py:61-204` [extra/pld_import.py:61-204]()*

### TMD Importer

The `extra/tmd_import.py` script targets PlayStation 1 (PS1) `TMD` 3D model files. 

* **`addMesh()`**: Unpacks the 12-byte TMD header, vertex offsets, normal offsets, and primitive offsets (`[extra/tmd_import.py:46-55]()`).
* **Primitive Parsing**: Iterates through primitives, checking `pri_type` flags to identify flat-shaded or gouraud-shaded triangles and quads (`[extra/tmd_import.py:80-199]()`).
    * `0x20` / `0x22`: Coloured triangles (`[extra/tmd_import.py:89-108]()`).
    * `0x24`: Gouraud-shaded triangles (`[extra/tmd_import.py:109-138]()`).
    * `0x28`: Coloured quads (`[extra/tmd_import.py:139-161]()`).
    * `0x2c`: Gouraud-shaded quads (`[extra/tmd_import.py:162-199]()`).

```mermaid
graph TD
    A["tmd_import.py"] --> B["addMesh"]
    B --> C["Read Vertices"]
    B --> D["Read Normals"]
    B --> E["Read Primitives pri_offset"]
    E --> F{"Check pri_type"}
    F -->|0x20/0x22| G["Coloured Triangle"]
    F -->|0x24| H["Gouraud Triangle"]
    F -->|0x28| I["Coloured Quad"]
    F -->|0x2c| H["Gouraud Quad"]
    G --> J["Append NMesh.Face"]
    H --> J
    I --> J
```
*Sources: `extra/tmd_import.py:46-199` [extra/tmd_import.py:46-199]()*

---

## 2. Bytecode and Data File Notes

Auxiliary text files in the `extra/` folder document raw structure layouts and bytecode initializations discovered during reverse engineering.

### Resident Evil 2 Bytecode Map

The file `extra/re2-bytecode.txt` maps room index identifiers to their initial bytecode usage or starting routine names (e.g., `room1000`, `room1010`, `room3050`) across Resident Evil 2 rooms (`[extra/re2-bytecode.txt:1-153]()`). This assisted developers in understanding script execution entry points for specific background rooms.

```mermaid
graph TD
    A["re2-bytecode.txt"] --> B["Room Index 0x00..0x0F"]
    A --> C["Room Index 0x10..0x8E"]
    B --> D["room1000 / room1010 Mapping"]
    C --> E["room3050 / room6040 Routine Binding"]
```
*Sources: `extra/re2-bytecode.txt:1-154` [extra/re2-bytecode.txt:1-153]()*

### Resident Evil 1 Demo Data Structure

The file `extra/re1-pdemox.dat` provides a C structure definition (`re1_pdemo_t`) outlining the player and game state layout for Resident Evil 1 demo builds (`[extra/re1-pdemox.dat:1-20]()`). It maps fields such as `room`, `stage`, equipped weapons, character selection (`0` for Chris, `1` for Jill), and 3D world coordinates (`player_x`, `player_z`, `player_a`).

```mermaid
graph TD
    A["re1-pdemox.dat"] --> B["re1_pdemo_t Structure"]
    B --> C["Uint8 room / stage"]
    B --> D["Uint8 equipped_weapon"]
    B --> E["Uint16 character"]
    B --> F["Uint16 player_x / player_z / player_a"]
```
*Sources: `extra/re1-pdemox.dat:1-21` [extra/re1-pdemox.dat:1-20]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [README](README)
- [configure.ac](configure.ac)
- [src/g_common/game.c](src/g_common/game.c)
- [src/g_common/game.h](src/g_common/game.h)
- [src/g_common/room.c](src/g_common/room.c)
- [src/g_common/room.h](src/g_common/room.h)
- [src/g_re2/rdt_msg.c](src/g_re2/rdt_msg.c)
- [src/g_re2/rdt_msg.h](src/g_re2/rdt_msg.h)
- [src/g_re2/rdt_scd.c](src/g_re2/rdt_scd.c)
- [src/g_re2/rdt_scd.h](src/g_re2/rdt_scd.h)
- [src/g_re2/rdt_scd_dump.c](src/g_re2/rdt_scd_dump.c)
- [src/g_re2/rdt_scd_dump.h](src/g_re2/rdt_scd_dump.h)
- [src/g_re2/scd2.xml](src/g_re2/scd2.xml)
- [src/r_soft/draw.c](src/r_soft/draw.c)
- [src/r_soft/draw.h](src/r_soft/draw.h)
- [src/r_soft/draw_sbuffer.c](src/r_soft/draw_sbuffer.c)
- [src/view_background.h](src/view_background.h)
- [src/view_movie.c](src/view_movie.c)
- [src/view_movie.h](src/view_movie.h)
- [src/view_movie_sdl2.c](src/view_movie_sdl2.c)
- [vs2005/config.h](vs2005/config.h)

</details>



## Purpose and Scope
This page provides precise technical definitions for domain-specific terms, file formats, rendering structures, and subsystem flags used across the `reevengi` codebase. Each entry details its role, data flow, and direct source code file pointers.

---

## Technical Definitions (A-Z)

### ADT
A specialized asset container format utilized in Resident Evil 2 for grouping data files.
* **Sources:** `ChangeLog:1-137`

### AOT (Area of Trigger)
Script trigger zones embedded within room definitions that handle interactive elements such as doors, item pickups, and scripted event boundaries.
* **Sources:** `src/g_common/room.h:120-134`

### ARD
Archive container format used in Resident Evil 3 to pack room scripts, layouts, and associated resources.
* **Sources:** `configure.ac:1-239`

### Bit Arrays
Global and room-specific bit flags tracked by the SCD runtime interpreter to manage game states (e.g., character selection, difficulty, door unlocks, puzzle states).
* **Sources:** `src/g_re2/rdt_scd_dump.c:69-121`

### BSS
Background segment/surface graphic format or chunk processed during background loading routines.
* **Sources:** `README:1-162`

### Camswitch (Camera Switch)
Spatial transition triggers defined within rooms that switch the active fixed camera angle when the player crosses specific boundary coordinates.
* **Sources:** `src/g_common/room.h:86-90`, `src/g_common/room.c:110`

### Dirty Rects
A software rendering optimization technique tracking modified screen regions (`dirty_rects.h`) to restrict pixel copying and redraw operations only to updated areas.
* **Sources:** `src/r_soft/draw_sbuffer.c:35-36`

### Emul_cd (CD Sector Emulation)
Emulation layer for raw CD-ROM sector reads (`RAW_CD_SECTOR_SIZE`, `DATA_CD_SECTOR_SIZE`) required when streaming movie data or reading from uncompressed image sectors.
* **Sources:** `src/view_movie.c:72-79`, `src/view_movie.c:122-123`

### EMD
Entity Model Data; the 3D model format used for characters, enemies, and interactive objects across Resident Evil titles, combining a bone hierarchy (`render_skel`) with geometry meshes (`render_mesh`).
* **Sources:** `src/g_common/game.c:38-40`, `ChangeLog:46-47`

### MDEC
Macroblock Decoder; the PlayStation hardware-accelerated video decoding format used for `.STR` movie files.
* **Sources:** `src/view_movie.c:72-97`

### PAK
Archive container format used across Resident Evil 1, 2, and 3 to bundle game assets into single file structures.
* **Sources:** `ChangeLog:1-137`

### Perscorr (Perspective Correction)
Texture mapping perspective correction modes (`PERSCORR_LINE`, `PERSCORR_P16`, `PERSCORR_PIX`, `NO_PERSCORR`) applied during software span rasterization.
* **Sources:** `src/r_soft/draw_sbuffer.c:198-232`

### PhysFS (PhysicsFS)
Virtual filesystem abstraction library used throughout the engine for unified file access, case-insensitive path resolution, and archive mounting.
* **Sources:** `configure.ac:143-178`, `README:28-32`

### RDT (Room Description Table)
The core room file format container (`room_t`) holding headers, camera definitions (`room_camera_t`), background images, background masks (`bg_mask`), collision data, and bytecode scripts (`cur_inst`).
* **Sources:** `src/g_common/room.h:54-147`, `src/g_common/room.c:138-171`

### Render Objects (`render_skel`, `render_mesh`, `render_texture`)
Shared rendering abstractions: `render_skel` manages bone transform hierarchies, `render_mesh` holds polygon primitives and vertex lists, and `render_texture` wraps image surfaces for video backends.
* **Sources:** `src/g_common/game.c:38-40`, `src/g_common/room.h:78-79`

### Rofs
Resident Evil 3 PC archive file format (`rofs<n>.dat`) mounted via PhysicsFS using specialized path patches.
* **Sources:** `README:28-32`, `ChangeLog:131-133`

### SCD (Scenario Code / Room Script)
Bytecode format interpreted by room scripts (`ROOM_SCRIPT_INIT`, `ROOM_SCRIPT_RUN`) to control room logic, entity spawning, and event triggers.
* **Sources:** `src/g_common/room.h:26-28`, `src/g_common/room.h:109-118`, `src/g_re2/rdt_scd_dump.c:139-196`

### SBuffer (Span Buffer Rasterizer)
Software rendering rasterization engine utilizing scanline segments (`sbuffer_segment_t`) and span lists (`sbuffer_span_t`) for z-tested polygon drawing.
* **Sources:** `src/r_soft/draw_sbuffer.c:68-86`, `src/r_soft/draw_sbuffer.c:128-152`

### SLD
Stage layout data container files used in Resident Evil 3 to organize room networks and stage properties.
* **Sources:** `configure.ac:1-239`

### Stage / Room / Camera
The primary hierarchical indices of the game world: `stage` represents a chapter or zone (1–7), `room` identifies a specific room within that stage, and `camera` selects a fixed viewpoint matrix inside that room.
* **Sources:** `src/g_common/room.h:60`, `src/g_common/room.h:81-84`, `src/g_common/game.c:101-103`

### STR_MAGIC
Magic number constant (`0x60010180`) identifying PlayStation movie stream sector headers.
* **Sources:** `src/view_movie.c:80`

### TIM
PlayStation (PS1) image and texture container format used for background backgrounds and UI elements.
* **Sources:** `README:1-162`

### VLC
Variable Length Coding / Huffman decoding routines used alongside MDEC for stream decompression during movie playback.
* **Sources:** `src/view_movie.c:33-42`

### Xml2scd
Code generator tool that translates XML instruction definitions (`scd2.xml`) into generated C header types, enums, and length tables.
* **Sources:** `ChangeLog:4-5`, `configure.ac:238-240`, `src/g_re2/scd2.xml:1-17`

---

## Subsystem Architecture Mappings

### Diagram: Rendering and Rasterization Architecture
```mermaid
graph TD
  A["Natural Language: SBuffer"] --> B["Code: draw_init_sbuffer"]
  A2["Natural Language: Perscorr"] --> C["Code: draw.correctPerspective"]
  A3["Natural Language: Dirty Rects"] --> D["Code: dirty_rects.h"]
  B --> E["Code: sbuffer_row_t"]
  C --> F["Code: PERSCORR_LINE / PERSCORR_P16 / PERSCORR_PIX"]
  E --> G["Code: gen_seg_spans_ztest"]
  
  subsources["Sources: src/r_soft/draw_sbuffer.c, src/r_soft/dirty_rects.h"]
  style subsources stroke-width:0px
```
* **Sources:** `src/r_soft/draw_sbuffer.c:35-152`, `src/r_soft/draw_sbuffer.c:198-232`

### Diagram: Game World and Room Management
```mermaid
graph TD
  NL1["Natural Language: RDT"] --> C1["Code: room_t"]
  NL2["Natural Language: SCD Script"] --> C2["Code: rdt2_scd_scriptDump"]
  NL3["Natural Language: Camswitch"] --> C3["Code: room_camswitch_init"]
  NL4["Natural Language: Stage/Room/Camera"] --> C4["Code: game_t.num_stage / room.num_cameras"]

  C1 --> C5["Code: room_ctor"]
  C2 --> C6["Code: scriptExecInst"]
  C3 --> C7["Code: checkCamSwitch"]
  C4 --> C8["Code: setRoom"]

  subsources["Sources: src/g_common/room.h, src/g_common/game.c, src/g_re2/rdt_scd_dump.c"]
  style subsources stroke-width:0px
```
* **Sources:** `src/g_common/room.h:54-147`, `src/g_common/room.c:76-120`, `src/g_common/game.c:101-208`, `src/g_re2/rdt_scd_dump.c:139-196`
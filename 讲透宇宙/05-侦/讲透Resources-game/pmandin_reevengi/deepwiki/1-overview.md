<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · page 1 Overview · fetched 2026-11-16 -->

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


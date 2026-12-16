<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 7 Content Management · fetched 2026-11-12 -->

# Content Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- command.c
- command.h
- config.def.keybinds.h
- content.h
- core_info.c
- core_info.h
- cores/libretro-net-retropad/net_retropad_core.c
- cores/libretro-net-retropad/remotepad.h
- disk_control_interface.c
- disk_control_interface.h
- disk_index_file.c
- gfx/video_driver.c
- gfx/video_driver.h
- input/drivers/test_input.c
- input/drivers_joypad/test_joypad.c
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- libretro-common/formats/json/rjson.c
- libretro-common/include/formats/rjson.h
- libretro-common/include/formats/rjson_stream.h
- manual_content_scan.c
- manual_content_scan.h
- playlist.c
- playlist.h
- runloop.c
- runloop.h
- runtime_file.c
- runtime_file.h
- tasks/task_content.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c

</details>



RetroArch's Content Management system handles how game ROMs, disc images, and other content files are loaded, processed, and presented to cores. This document covers the file handling, content loading, database scanning, and compression/decompression mechanisms that enable RetroArch to load various content types.

## Task System
RetroArch uses an asynchronous task system to perform long-running I/O operations without blocking the main thread. This system manages the lifecycle of background operations like content loading, database scanning, and HTTP transfers.

- **Task Queue**: Managed via `task_queue` functions, allowing tasks to run in parallel or serially.
- **Non-Blocking I/O (NBIO)**: Utilizes non-blocking file handles to perform iterative file reads, preventing frame drops during large file loads [tasks/task_save.c:76-90]().
- **Lifecycle**: Tasks use `retro_task_t` structures which include a `handler` for execution and a `callback` for completion.
- **State Management**: The system tracks task progress and allows for cancellation or cleanup through specific task handlers [tasks/task_save.c:136-148]().

For details, see [Task System](#7.1).

Sources: [tasks/tasks_internal.h:1-20](), [tasks/task_save.c:76-90]()

## Content Loading Pipeline
The content loading pipeline is responsible for resolving paths, handling subsystems, and preparing data for the libretro core.

- **Path Resolution**: Determines if content is inside an archive (using the `#` delimiter) or on the local filesystem [tasks/task_content.c:196-230]().
- **Memory Loading**: Content can be loaded entirely into memory or passed as a path if the core requires `need_fullpath` [tasks/task_content.c:131-133]().
- **Soft Patching**: Supports on-the-fly application of IPS, BPS, UPS, and xDelta patches during the load process [tasks/task_content.c:134-138]().
- **Override System**: Allows for extension-specific overrides to modify how certain file types are handled by the frontend [tasks/task_content.c:232-260]().

For details, see [Content Loading Pipeline](#7.2).

Sources: [tasks/task_content.c:118-159](), [tasks/task_content.c:232-260]()

## HTTP and Image Processing
RetroArch includes a robust system for network transfers and image decoding, used for thumbnails, box art, and the online updater.

- **HTTP Transfers**: Handled by background tasks, supporting GET/POST and custom headers for interacting with content mirrors.
- **Image Decoding**: Custom iterative decoders for PNG and JPEG allow images to be decoded over several frames to maintain UI responsiveness [gfx/video_driver.h:34-38]().
- **HDR Screenshots**: Supports capturing high-dynamic-range content into 48-bit RGB PNG files with appropriate color-space metadata [tasks/task_screenshot.c:178-191]().
- **Encoder Efficiency**: Image encoders are designed to be "pure" (bytes in -> bytes out) to allow for flexible memory management or streaming directly to disk [tasks/task_screenshot.c:107-134]().

For details, see [HTTP and Image Processing](#7.3).

Sources: [gfx/video_driver.h:34-38](), [tasks/task_screenshot.c:97-105](), [tasks/task_screenshot.c:178-191]()

## Core Loading and Management
This subsystem manages the lifecycle of libretro cores, from metadata parsing to dynamic library loading.

- **Core Info**: Parses `.info` files (often via JSON cache) to determine core capabilities, supported extensions, and firmware requirements [core_info.c:55-70]().
- **Dynamic Loading**: Loads core dynamic libraries and binds the libretro API symbols [runloop.h:28-29]().
- **Subsystem Handling**: Manages complex loading scenarios where a core requires multiple content files (e.g., Super Game Boy or arcade systems) [runloop.h:49-54]().
- **Core Options**: Bridges the frontend configuration system to the core's internal variables [runloop.h:169-173]().

For details, see [Core Loading and Management](#7.4).

Sources: [core_info.c:88-103](), [runloop.h:49-54](), [runloop.h:169-173]()

## Playlists and Database
The playlist and database system organizes content and provides the "Explore" and "History" views.

- **Playlists**: Stored in JSON format, managing content paths, core associations, and metadata [playlist.c:77-103]().
- **Content Scanning**: Iterates through directories, matching file CRCs or serials against metadata databases.
- **Manual Scan**: Allows for scanning content without database matches by using directory names and file extensions [playlist.c:55-67]().
- **Caching**: Playlists can be cached in memory to speed up menu navigation, with invalidation logic for external file changes [playlist.c:132-137]().

For details, see [Playlists and Database](#7.5).

Sources: [playlist.c:77-103](), [playlist.c:55-67](), [playlist.c:132-137]()

## System Relationships

```mermaid
flowchart TD
    subgraph "Task System [tasks_internal.h]"
        TQ["task_queue"]
        TC["task_content.c"]
        TS["task_save.c"]
    end

    subgraph "Core Management [core_info.h]"
        CI["core_info.c"]
        RL["runloop.c"]
    end

    subgraph "Content Storage [playlist.h]"
        PL["playlist.c"]
        RF["runtime_file.c"]
    end

    TC --> CI : "Get core info for ext"
    TC --> RL : "Init core runloop"
    TC --> PL : "Update History/Favorites"
    PL --> RF : "Log play time"
    TS --> RL : "Serialize state"
    TQ --> TC : "Push load task"
```

Sources: [tasks/task_content.c:91-110](), [runloop.h:119-123](), [playlist.c:36-40]()

## Entity Mapping

| System Name | Code Entities (Structs/Files) |
| :--- | :--- |
| **Content State** | `content_state_t` [tasks/task_content.c:175](), `struct content_information_ctx` [tasks/task_content.c:141]() |
| **Task Management** | `retro_task_t` [runloop.h:47](), `save_task_state_t` [tasks/task_save.c:136]() |
| **Playlist Entry** | `struct playlist_entry` [playlist.c:83](), `playlist_t` [playlist.c:77]() |
| **Core Metadata** | `core_info_t` [core_info.c:65](), `core_info_state_t` [core_info.c:96]() |
| **Screenshot Task** | `screenshot_task_state_t` [tasks/task_screenshot.c:74]() |

Sources: [tasks/task_content.c:141-159](), [playlist.c:77-103](), [core_info.c:88-103](), [tasks/task_save.c:136-148]()

---


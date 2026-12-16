# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGES.md
- README.md
- config.def.h
- configuration.c
- configuration.h
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- libretro-common/features/features_cpu.c
- libretro-common/include/features/features_cpu.h
- libretro-common/include/libretro.h
- libretro-common/include/retro_miscellaneous.h
- libretro-common/samples/encodings/crc32/Makefile
- libretro-common/samples/encodings/crc32/crc32_test.c
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- msg_hash.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h

</details>



RetroArch is a modular frontend application for the libretro API. It serves as a host for libretro-compatible cores (emulators, game engines, and media players), providing a unified interface, driver abstraction, and high-level feature set across a vast array of platforms.

## Application Structure

RetroArch's entry point is `main()` in [retroarch.c:240-250](), which delegates initialization to `retroarch_main_init()` [retroarch.c:140](). This function prepares subsystems before the application enters its main execution loop, `runloop_iterate()` [runloop.c:5950]().

### Application Entry and Main Loop

```mermaid
graph TD
    main["main()<br/>retroarch.c"] --> init["retroarch_main_init()<br/>retroarch.c:140"]
    init --> drivers["drivers_init()"]
    init --> menu["menu_driver_init()"]
    init --> tasks["task_queue_init()"]
    init --> core_check["Check for content"]
    
    core_check -->|Content specified| load_content["task_push_content_load_default()"]
    core_check -->|No content| menu_mode["Enter menu mode"]
    
    load_content --> core_load["core_load_game()"]
    
    init --> runloop["runloop_iterate()<br/>runloop.c:5950"]
    
    runloop --> input_poll["input_poll_callback<br/>runloop.c:2850"]
    input_poll --> core_run["retro_run()<br/>libretro.h"]
    core_run --> callbacks["Core callbacks"]
    callbacks --> video_cb["video_cb"]
    callbacks --> audio_cb["audio_cb"]
    callbacks --> input_state_cb["input_state_cb"]
    
    runloop -->|Check exit| quit_check{RUNLOOP_TIME_TO_EXIT?}
    quit_check -->|No| runloop
    quit_check -->|Yes| main_quit["retroarch_main_quit()<br/>retroarch.c:142"]
```

Sources: [retroarch.c:140-142](), [runloop.c:5950-6100](), [runloop.h:77-78](), [retroarch.h:132-140]()

The global application state is encapsulated in `struct rarch_state` [retroarch.h:96-116]() and `runloop_state_t` [runloop.h:164-304]().

| Structure | Key Members | Purpose |
|-----------|-------------|---------|
| `rarch_state` | `flags`, `path_config`, `path_libretro` | Global configuration and path state. |
| `runloop_state_t` | `current_core`, `system`, `msg_queue` | Active core metadata and runtime messaging. |
| `input_driver_state_t` | `current_driver`, `primary_joypad` | Active input driver and device states. |

Sources: [retroarch.h:96-116](), [runloop.h:164-304](), [input/input_driver.c:407-414]()

## Driver Architecture

RetroArch abstracts platform-specific hardware interactions (video, audio, input) through a driver interface pattern. Each subsystem defines a driver struct (e.g., `video_driver_t`, `input_driver_t`) containing function pointers for lifecycle and per-frame operations.

### Driver Interface Pattern

```mermaid
graph TD
    subgraph "Driver Registration"
        input_drivers["input_drivers[]<br/>configuration.c:205-231"]
        joypad_drivers["joypad_drivers[]<br/>configuration.c:234-259"]
        video_drivers["video_drivers[]<br/>configuration.c:105-145"]
    end
    
    subgraph "Driver Initialization"
        find_driver["driver_find_index()"]
        init_func["driver->init()"]
        find_driver --> init_func
    end
    
    subgraph "Runtime Driver State"
        input_st["input_driver_state_t<br/>input/input_driver.h:177"]
        video_st["video_driver_state_t<br/>gfx/video_driver.h:98"]
    end
    
    subgraph "Example: Input Drivers"
        input_drivers --> input_udev["INPUT_UDEV"]
        input_drivers --> input_android["INPUT_ANDROID"]
        input_drivers --> input_cocoa["INPUT_COCOA"]
        input_drivers --> input_null["INPUT_NULL<br/>configuration.c:231"]
    end
    
    init_func --> input_st
    init_func --> video_st
```

Sources: [configuration.c:105-145](), [configuration.c:205-231](), [configuration.c:234-259](), [gfx/video_driver.h:98-136](), [input/input_driver.h:177-191]()

### Input Driver Example
The input system manages physical devices and maps them to the virtual **RetroPad** abstraction. The `input_driver_state_t` [input/input_driver.h:177-191]() tracks the active driver and joypad mappings.

- **Input Driver**: Handles high-level OS input events (e.g., `udev`, `dinput`).
- **Joypad Driver**: Handles specific controller hardware polling and rumble (e.g., `xinput`, `hid`).

Sources: [configuration.c:205-231](), [configuration.c:234-259](), [input/input_driver.h:177-191]()

## Menu System

The menu system is a sophisticated UI layer that runs on top of the core or as a standalone interface. It supports multiple "drivers" (XMB, Ozone, RGUI) to accommodate different display types and input methods.

### Menu Components and Display Lists

The menu uses `file_list_t` to maintain a navigation stack. Content is dynamically generated via `menu_displaylist_ctl()` [menu/menu_displaylist.c:1000-1000]().

```mermaid
graph TD
    subgraph "Display List Generation"
        displaylist["menu_displaylist_ctl()<br/>menu/menu_displaylist.c:1000"]
        displaylist --> parse_settings["menu_displaylist_parse_settings_enum()<br/>menu/menu_displaylist.c:1000"]
        displaylist --> filebrowser["filebrowser_parse()<br/>menu/menu_displaylist.c:1000"]
    end
    
    subgraph "Menu Callback System"
        cbs["menu_file_list_cbs_t<br/>menu/menu_cbs.h:100"]
        cbs --> action_ok["menu_cbs_ok<br/>menu/cbs/menu_cbs_ok.c:178"]
        cbs --> action_left["menu_cbs_left/right<br/>menu/cbs/menu_cbs_ok.c:178"]
    end
    
    subgraph "Overlay Tasks"
        task_overlay["task_push_overlay_load_default()<br/>tasks/task_overlay.c"]
        task_overlay --> overlay_loader["overlay_loader_t<br/>tasks/task_overlay.c:41"]
    end
```

Sources: [menu/menu_displaylist.c:1000-1000](), [menu/menu_cbs.h:100-100](), [menu/cbs/menu_cbs_ok.c:178-178](), [tasks/task_overlay.c:41-60]()

## Advanced Features

RetroArch includes advanced subsystems that extend standard emulation:

*   **Netplay**: Rollback-based multiplayer using the `netplay_t` architecture [retroarch.c:170-171]().
*   **RetroAchievements**: Integration with the `rcheevos` library for trophy support [retroarch.c:156-159]().
*   **Overlay System**: A task-driven system for rendering touch controls or borders, managed via `tasks/task_overlay.c` [tasks/task_overlay.c:1-250]().
*   **Shaders**: Comprehensive support for Slang, GLSL, and HLSL filter chains [retroarch.c:95-97]().

## Platform Support

RetroArch features extensive platform-specific frontends:
*   **Apple Platforms**: Specialized drivers for iOS/tvOS/macOS including `coreaudio3` [configuration.c:168]() and `avfoundation` [configuration.c:266]().
*   **Android**: Support for Play Feature Delivery [retroarch.c:105-106]().
*   **Consoles**: Dedicated builds for 3DS [retroarch.c:151-153](), Switch [retroarch.c:99-101](), Vita [configuration.c:124](), PS2 [configuration.c:125](), and more.

## Command and Event System

RetroArch implements a `command_event()` dispatcher [command.h:42]() to handle both internal logic and external triggers.

```mermaid
graph TD
    subgraph "Event Sources"
        net_cmd["network_command_poll()<br/>command.c:212"]
        stdin_cmd["command_stdin_new()"]
    end
    
    subgraph "Dispatcher"
        cmd_event["command_event()<br/>command.h:42"]
        event_enum["enum event_command<br/>command.h:42"]
    end
    
    net_cmd --> cmd_event
    stdin_cmd --> cmd_event
    
    cmd_event --> CMD_EVENT_LOAD_STATE["CMD_EVENT_LOAD_STATE"]
    cmd_event --> CMD_EVENT_SAVE_STATE["CMD_EVENT_SAVE_STATE"]
    cmd_event --> CMD_EVENT_QUIT["CMD_EVENT_QUIT"]
```

Sources: [command.c:212-234](), [command.h:42-212]()

## Summary of Core Files

*   **[retroarch.c]()**: Main application entry and lifecycle management.
*   **[runloop.c]()**: Core execution logic and frame-by-frame processing.
*   **[input/input_driver.c]()**: Abstraction layer for all input devices.
*   **[gfx/video_driver.c]()**: Management of graphics contexts and frame output.
*   **[command.c]()**: External control and internal event dispatching.

Sources: [retroarch.c:1-20](), [runloop.c:1-20](), [gfx/video_driver.c:1-33]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- command.c
- command.h
- config.def.h
- config.def.keybinds.h
- configuration.c
- configuration.h
- content.h
- gfx/video_driver.c
- gfx/video_driver.h
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- libretro-common/features/features_cpu.c
- libretro-common/include/features/features_cpu.h
- libretro-common/include/libretro.h
- libretro-common/include/retro_miscellaneous.h
- libretro-common/samples/encodings/crc32/Makefile
- libretro-common/samples/encodings/crc32/crc32_test.c
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- msg_hash.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h
- runloop.c
- runloop.h
- tasks/task_content.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c

</details>



RetroArch's core architecture centers around the libretro API, which provides a clean interface between the frontend (RetroArch) and pluggable cores (emulators/game engines). This page documents the fundamental systems: the application lifecycle, the main loop, core loading, and the command/event infrastructure.

For driver subsystems (video, audio, input), see [Driver Architecture](#4). For the build system and platform detection, see [Build System](#3).

## Global State and Key Structures

RetroArch maintains several global state structures that coordinate the application:

| Structure | File | Purpose |
|-----------|------|---------|
| `rarch_state` | [retroarch.h:123-127]() | Top-level application state, paths, and connection info. |
| `runloop_state_t` | [runloop.h:164-304]() | Main loop state, core management, frame timing, and runtime tracking. |
| `input_driver_state_t` | [input/input_driver.h:100-104]() | Input subsystem state, including button mappings and joypad info. |
| `settings_t` | [configuration.h:30-34]() | Global configuration settings structure. |

Sources: [retroarch.h:123-127](), [runloop.h:164-304](), [input/input_driver.h:100-104](), [configuration.h:30-34]()

## Application Lifecycle

```mermaid
graph TB
    main["main()<br/>retroarch.c"] --> retroarch_main_init["retroarch_main_init()<br/>Parse CLI args, load config"]
    retroarch_main_init --> drivers_init["drivers_init()<br/>Initialize video/audio/input"]
    drivers_init --> menu_driver_init["menu_driver_init()<br/>Initialize menu system"]
    menu_driver_init --> runloop_iterate_loop["Main Loop: runloop_iterate()"]
    
    runloop_iterate_loop --> check_menu{Menu Active?}
    check_menu -->|Yes| menu_driver_iterate["menu_driver_iterate()"]
    check_menu -->|No| core_run["Core Execution"]
    
    menu_driver_iterate --> runloop_iterate_loop
    core_run --> runloop_iterate_loop
    
    runloop_iterate_loop --> quit_check{Quit?}
    quit_check -->|Yes| retroarch_main_quit["retroarch_main_quit()"]
    quit_check -->|No| runloop_iterate_loop
    
    retroarch_main_quit --> cleanup["Cleanup: uninit drivers, save config"]
    cleanup --> exit["Exit"]
```

The application lifecycle begins with `main()` in [retroarch.c:20-256](), which calls `retroarch_main_init()` [retroarch.c:9811](). This function:

1. Parses command-line arguments.
2. Loads the configuration file (typically `retroarch.cfg`).
3. Initializes logging and verbosity settings.
4. Sets up platform-specific resources.
5. Initializes the driver subsystems (video, audio, input, etc.) via `drivers_init()` [retroarch.c:9811]().
6. Initializes the menu system (if enabled) via `menu_driver_init()` [retroarch.c:9811]().

After initialization, control passes to the main loop via `runloop_iterate()` [retroarch.c:9811](), which runs until a quit condition is met. On exit, `retroarch_main_quit()` [retroarch.c:9811]() performs cleanup.

Sources: [retroarch.c:20-256](), [retroarch.c:9811](), [runloop.c:1-330]()

## Libretro API Integration

RetroArch communicates with cores through the libretro API, defined in `libretro.h`. The API consists of:

| Component | Description |
|-----------|-------------|
| Core Functions | `retro_init()`, `retro_deinit()`, `retro_run()`, etc. |
| Callback Registration | `retro_set_video_refresh()`, `retro_set_audio_sample()`, etc. |
| Environment Callback | `retro_set_environment()` - bidirectional communication. |
| System Info | `retro_get_system_info()` - core metadata. |

The `runloop` structure [runloop.h:164-304]() stores the current core and its runtime context:

```c
struct runloop
{
   struct retro_core_t current_core;     /* Currently loaded core */
   retro_time_t core_run_time;           /* Total execution time */
   // ... other fields
};
```

The `retro_core_t` structure (in [core.h:30-34]()) holds function pointers to all libretro API functions used by the frontend to control the core.

Sources: [runloop.h:164-304](), [core.h:30-34](), [libretro.h]()

## Core Loading and Symbol Resolution

Core loading happens in [dynamic.c:30-34]() for dynamically loaded cores. The key mechanism is symbol resolution using the `SYMBOL()` macro (defined at [runloop.c:258-262]()) which populates the `retro_core_t` structure.

The `CORE_SYMBOLS()` macro defines all required libretro functions that must be resolved from a core's shared library.

For statically linked cores (internal cores), symbols are assigned directly:
```c
#define SYMBOL(x) current_core->x = x
```
This is used for built-in cores like `ffmpeg`, `imageviewer`, or `net-retropad` [runloop.c:264-283]().

**`libretro_get_environment_info()`**: Before fully initializing a core, RetroArch may call `libretro_get_environment_info()` to query core capabilities like no-content support or subsystem definitions [runloop.c:536-556]().

Sources: [runloop.c:258-316](), [runloop.c:536-626](), [dynamic.c:30-34]()

## Core Initialization Sequence

```mermaid
sequenceDiagram
    participant Content as "Content Loading"
    participant Runloop as "runloop_state_t"
    participant Core as "current_core"
    participant Callbacks as "Callback Functions"
    
    Content->>Runloop: "Load core request"
    Runloop->>Core: "retro_init()"
    Runloop->>Core: "retro_set_environment(runloop_environment_cb)"
    Core-->>Runloop: "Environment queries (optional)"
    
    Runloop->>Core: "retro_set_video_refresh(video_driver_frame)"
    Runloop->>Core: "retro_set_audio_sample(audio_driver_sample)"
    Runloop->>Core: "retro_set_audio_sample_batch(audio_driver_sample_batch)"
    Runloop->>Core: "retro_set_input_poll(input_driver_poll)"
    Runloop->>Core: "retro_set_input_state(input_state_wrap)"
    
    Content->>Core: "retro_load_game(game_info)"
    Core-->>Content: "Success/Failure"
    
    Note over Runloop: Enter main loop
    
    loop Every Frame
        Runloop->>Core: "retro_run()"
        Core->>Callbacks: "video_driver_frame(pixels, width, height)"
        Core->>Callbacks: "audio_driver_sample_batch(samples, frames)"
        Core->>Callbacks: "input_state_wrap(port, device, index, id)"
    end
```

The callback functions registered with the core bridge core output to RetroArch drivers:

| Callback | Implementation | Purpose |
|----------|----------------|---------|
| `video_refresh` | `video_driver_frame()` | Core sends rendered frame data. |
| `audio_sample` | `audio_driver_sample()` | Core sends single audio sample. |
| `audio_sample_batch` | `audio_driver_sample_batch()` | Core sends batch of audio samples. |
| `input_poll` | `input_driver_poll()` | Core requests input hardware polling. |
| `input_state` | `input_state_wrap()` | Core queries specific RetroPad input state. |

Sources: [runloop.c:329-556](), [gfx/video_driver.c:1-104](), [audio/audio_driver.c:1-104](), [input/input_driver.c:1-104]()

## Environment Callback System

The environment callback `runloop_environment_cb` [runloop.c:322-322]() is the primary bidirectional communication channel. Cores call this function to query capabilities or request frontend features.

**Common Environment Commands**:

| Command | Purpose |
|---------|---------|
| `RETRO_ENVIRONMENT_SET_VARIABLES` | Core defines user options (Core Options). |
| `RETRO_ENVIRONMENT_SET_HW_RENDER` | Request hardware context (OpenGL/Vulkan). |
| `RETRO_ENVIRONMENT_SET_GEOMETRY` | Update screen resolution/aspect ratio. |
| `RETRO_ENVIRONMENT_SET_SUBSYSTEM_INFO` | Define multi-content subsystems [runloop.c:405-514](). |

Sources: [runloop.c:405-515](), [libretro.h]()

## Main Loop: `runloop_iterate()`

The main loop is implemented in `runloop_iterate()` [runloop.c:81-81](). It handles per-frame execution, frame timing, and state transitions (Pause, Menu, etc.).

**`runloop_state_t` Flags**:
The `runloop_state_t.flags` field tracks execution state using bitmasks [runloop.h:96-130]():
- `RUNLOOP_FLAG_PAUSED`: Execution is suspended.
- `RUNLOOP_FLAG_FASTMOTION`: Fast-forwarding is active.
- `RUNLOOP_FLAG_CORE_RUNNING`: A core is currently loaded and active.

**Exit Conditions**:
The `RUNLOOP_TIME_TO_EXIT` macro [runloop.h:77-77]() defines when the loop should terminate, such as when `RUNLOOP_FLAG_SHUTDOWN_INITIATED` is set or the quit key is pressed.

For details, see [Main Loop and Runloop](#2.1).

Sources: [runloop.c:1-330](), [runloop.h:77-130]()

## Command and Event System

RetroArch can be controlled externally via UDP, stdin, or Unix sockets using the `command_t` interface.

**Command Architecture**:
- `command_network_new()`: Initializes the UDP command interface [command.c:245-245]().
- `command_event()`: The central dispatcher for all frontend events (reset, quit, toggle menu) [command.h:42-42]().

For details, see [Command and Event System](#2.2).

Sources: [command.c:1-726](), [command.h:42-283]()

## Configuration System

The configuration system handles the `settings_t` structure and persistence via `retroarch.cfg`.

- `config_load()`: Parses the configuration file.
- `retroarch_override_setting_set()`: Manages runtime overrides for settings [retroarch.h:123-127]().

For details, see [Configuration System](#2.3).

Sources: [configuration.c:1-104](), [retroarch.h:123-127]()

---

# Page: Main Loop and Runloop

# Main Loop and Runloop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- command.c
- command.h
- config.def.h
- config.def.keybinds.h
- configuration.c
- configuration.h
- content.h
- gfx/video_driver.c
- gfx/video_driver.h
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- libretro-db/README.md
- libretro-db/bintree.c
- libretro-db/bintree.h
- libretro-db/c_converter.c
- libretro-db/libretrodb.c
- libretro-db/libretrodb.h
- libretro-db/libretrodb_tool.c
- libretro-db/lua/dat_converter.lua
- libretro-db/lua/lua_converter.c
- libretro-db/lua/testlib.c
- libretro-db/query.c
- libretro-db/query.h
- libretro-db/rmsgpack.c
- libretro-db/rmsgpack.h
- libretro-db/rmsgpack_dom.c
- libretro-db/rmsgpack_dom.h
- libretro-db/rmsgpack_test.c
- libretro-db/samples/libretrodb/libretrodb_parser_test.c
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h
- runahead.c
- runloop.c
- runloop.h
- samples/tasks/database/database_index_test.c
- tasks/task_content.c
- tasks/task_movie.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c

</details>



This document explains the core execution loop of RetroArch, focusing on the `runloop_iterate()` function and the `runloop_state` structure that manages per-frame execution. The runloop is the heart of RetroArch, orchestrating core execution, input polling, video/audio output, and event processing.

For information about the command and event system, see section 2.2. For configuration management, see section 2.3.

## Overview

The runloop is implemented primarily in [runloop.c]() and controlled through the `runloop_iterate()` function. This function is called once per frame and handles input polling, core execution, menu processing, and synchronization.

**Main Execution Flow**

```mermaid
flowchart TB
    A["retroarch_main_init()<br/>retroarch.c"] --> B["runloop_iterate()<br/>runloop.c"]
    B --> C["input_poll()<br/>input_driver.c"]
    C --> D["current_core.retro_run()<br/>runloop.c"]
    D --> E{Menu Active?}
    E -->|Yes| F["menu_driver_iterate()<br/>menu_driver.c"]
    E -->|No| G["Skip Menu"]
    F --> H["audio/video sync"]
    G --> H
    H --> I["command_event() processing<br/>command.c"]
    I --> J{Exit Condition?}
    J -->|Continue| B
    J -->|Exit| K["retroarch_main_quit()<br/>retroarch.c"]
```

Sources: [retroarch.c:1340-1442](), [runloop.c:112-130](), [runloop.h:81-86]()

## Runloop State Structure

Execution state is maintained within the `struct runloop` (often referred to as `runloop_state`). It tracks the active core, timing variables, and execution flags.

**Key State Structure: struct runloop**

```mermaid
classDiagram
    class runloop {
        +current_core: retro_core_t
        +core_runtime_usec: retro_time_t
        +frame_limit_last_time: retro_time_t
        +frame_time_last: retro_usec_t
        +flags: uint32_t
        +msg_queue: msg_queue_t
        +msg_queue_lock: slock_t*
    }
    
    class retro_core_t {
        +retro_run: function_t
        +retro_init: function_t
        +retro_deinit: function_t
        +retro_load_game: function_t
    }
    
    runloop --> retro_core_t
```

Sources: [runloop.h:164-304](), [runloop.c:258-285]()

### Runloop Flags

The `flags` field in `struct runloop` uses bit flags defined in `enum runloop_flags` to track the internal state of the execution loop.

| Flag | Purpose |
|------|---------|
| `RUNLOOP_FLAG_CORE_RUNNING` | Core is actively executing content. [runloop.h:114]() |
| `RUNLOOP_FLAG_PAUSED` | Execution is paused by the user. [runloop.h:125]() |
| `RUNLOOP_FLAG_SHUTDOWN_INITIATED` | Shutdown sequence has been triggered. [runloop.h:113]() |
| `RUNLOOP_FLAG_SLOWMOTION` | Slow motion execution mode is active. [runloop.h:123]() |
| `RUNLOOP_FLAG_FASTMOTION` | Fast forward execution mode is active. [runloop.h:124]() |
| `RUNLOOP_FLAG_IDLE` | System is in an idle state (usually in menu). [runloop.h:126]() |

Sources: [runloop.h:96-130]()

## The runloop_iterate() Function

The `runloop_iterate()` function is the entry point for a single frame of execution. It coordinates between the libretro core and the RetroArch drivers.

**Per-Frame Execution Sequence**

```mermaid
sequenceDiagram
    participant RL as "runloop_iterate()"
    participant Input as "input_driver_poll()"
    participant Core as "retro_run()"
    participant Video as "video_driver_frame()"
    participant Audio as "audio_driver_sample_batch()"
    
    RL->>Input: Poll hardware state
    RL->>RL: Check Pause/Step state
    
    alt Not Paused
        RL->>Core: Execute frame logic
        Core->>RL: video_cb()
        RL->>Video: Push frame to GPU
        Core->>RL: audio_sample_batch_cb()
        RL->>Audio: Push samples to buffer
    end
    
    RL->>RL: Process Task Queue
    RL->>RL: Handle frame timing/sleep
```

Sources: [runloop.c:112-130](), [runloop.h:81-86](), [retroarch.h:140-142]()

## Core Execution Lifecycle

The libretro core is executed through function pointers stored in `current_core`. These symbols are loaded dynamically or linked statically depending on the build configuration.

### Core Symbols

The `retro_core_t` structure contains the libretro API entry points used by the runloop:

| Function Pointer | libretro API Equivalent |
|-----------------|-------------------------|
| `retro_init` | `retro_init` |
| `retro_deinit` | `retro_deinit` |
| `retro_run` | `retro_run` |
| `retro_load_game` | `retro_load_game` |
| `retro_unload_game` | `retro_unload_game` |

Sources: [runloop.c:258-285](), [runloop.h:176]()

### Core Callbacks

RetroArch provides callback functions to the core during `retro_load_game`. The core invokes these during `retro_run()` to output data.

- **Video**: Core calls `video_cb`, which RetroArch routes to the active `video_driver_t`. [gfx/video_driver.c:1-15]()
- **Audio**: Core calls `audio_sample_batch_cb`, which RetroArch routes to the `audio_driver_t`. [runloop.c:129]()
- **Input**: Core calls `input_poll_cb` and `input_state_cb` to retrieve user input. [input/input_driver.c:170-178]()

## Frame Timing and Synchronization

The runloop manages timing to ensure the core runs at its intended frame rate, or faster/slower based on user overrides.

### Fast Forward and Slow Motion

Fast forward and slow motion modify the frame rate through the `fastmotion_overrides` mechanism.

- **Fast Forward**: Sets `RUNLOOP_FLAG_FASTMOTION`. The runloop typically disables VSync and frame limiting to run the core as fast as the hardware allows. [runloop.h:124-135]()
- **Slow Motion**: Sets `RUNLOOP_FLAG_SLOWMOTION`. The runloop inserts additional delays or manipulates the frame time to reduce execution speed. [runloop.h:123]()

### Frame Limit and Sleep

The runloop uses `frame_limit_minimum_time` and `frame_limit_last_time` to calculate how long to sleep between iterations to maintain the target FPS.

Sources: [runloop.h:172-173](), [runloop.c:112-130]()

## Exit Condition Checks

The runloop determines if execution should stop using the `RUNLOOP_TIME_TO_EXIT` macro.

**Exit Criteria:**
1. `RUNLOOP_FLAG_SHUTDOWN_INITIATED` is set (via environment callback or menu). [runloop.h:113]()
2. A quit hotkey is pressed. [runloop.h:77]()
3. The maximum frame count (`max_frames`) is reached. [runloop.h:77]()
4. The core requested a shutdown via `RETRO_ENVIRONMENT_SHUTDOWN`. [runloop.h:114]()

Sources: [runloop.h:77](), [runloop.h:113-114]()

## Message Queue

The runloop maintains a thread-safe message queue for on-screen display (OSD) notifications.

- **Structure**: `msg_queue_t` within `struct runloop`. [runloop.h:194]()
- **Locking**: Protected by `msg_queue_lock` using `slock_lock` and `slock_unlock`. [runloop.h:56-57]()
- **Usage**: Messages are pushed to the queue and rendered by the video driver or menu driver during the iteration. [runloop.h:324-329]()

Sources: [runloop.h:56-61](), [runloop.h:194](), [libretro-common/rthreads/rthreads.c:91-98]()

---

# Page: Command and Event System

# Command and Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- command.c
- command.h
- config.def.keybinds.h
- content.h
- gfx/video_driver.c
- gfx/video_driver.h
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- network/net_logger.c
- runloop.c
- runloop.h
- tasks/task_content.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c
- verbosity.c
- verbosity.h

</details>



## Purpose and Scope

The Command and Event System provides mechanisms for controlling RetroArch both externally (via network, stdin, or Unix sockets) and internally (via event dispatch). This system enables remote control, scripting, hotkey handling, and coordinated state changes throughout the application.

This page covers:
- **Command Interface**: External command input via UDP, stdin, and Unix domain sockets.
- **Event Dispatcher**: Internal event routing via `command_event()`.
- **Command-to-Event Flow**: How external commands trigger internal events.

For information about input device handling and hotkeys, see [Input Drivers](#4.3). For menu-triggered actions, see [Menu Callback System](#6.5).

---

## System Architecture Overview

The following diagram illustrates the flow from external command sources through the parsing layer to the internal event dispatcher.

### Code Entity Space: Command Flow
```mermaid
graph TB
    subgraph "External Command Sources"
        UDP["UDP Network Socket<br/>(Port 55355)"]
        STDIN["Standard Input<br/>(stdin)"]
        UDS["Unix Domain Socket<br/>(Lakka only)"]
    end
    
    subgraph "Command Interface Layer"
        NetCmd["command_network_t<br/>command_network_poll()"]
        StdinCmd["command_stdin_t<br/>command_stdin_poll()"]
        UDSCmd["command_uds_t<br/>command_uds_poll()"]
    end
    
    subgraph "Command Processing"
        Parser["command_parse_msg()"]
        SubParser["command_parse_sub_msg()"]
        GetArg["command_get_arg()"]
        ActionMap["action_map[] Handlers"]
    end
    
    subgraph "Event Dispatch"
        EventEnum["enum event_command<br/>CMD_EVENT_*"]
        CmdEvent["command_event()<br/>(retroarch.c)"]
    end
    
    UDP --> NetCmd
    STDIN --> StdinCmd
    UDS --> UDSCmd
    
    NetCmd --> Parser
    StdinCmd --> Parser
    UDSCmd --> Parser
    
    Parser --> SubParser
    SubParser --> GetArg
    GetArg --> ActionMap
    
    ActionMap --> EventEnum
    EventEnum --> CmdEvent
```

**Sources**: [command.c:1-200](), [command.h:1-100](), [retroarch.c:118-118]()

---

## Command Interface Components

### Command Handler Structure

The base command handler structure abstracts different command input sources. Implementation-specific data is stored in `userptr`.

```mermaid
classDiagram
    class command_t {
        +void* userptr
        +command_poller_t poll
        +command_replier_t replier
        +command_destructor_t destroy
        +bool state[RARCH_BIND_LIST_END]
    }
    
    class command_network_t {
        +int net_fd
        +struct sockaddr_storage cmd_source
        +socklen_t cmd_source_len
    }
    
    class command_stdin_t {
        +size_t stdin_buf_ptr
        +char stdin_buf[4096]
    }
    
    command_t o-- command_network_t : userptr
    command_t o-- command_stdin_t : userptr
```

**Sources**: [command.h:304-324](), [command.c:182-190](), [command.c:275-282]()

### Network Command Interface (UDP)

The network command interface listens on UDP port 55355 by default. It uses non-blocking sockets to receive datagrams.

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Initialization** | `command_network_new()` | Creates UDP socket, binds to port [command.c:245-272]() |
| **Polling** | `command_network_poll()` | Receives datagrams via `recvfrom()` [command.c:221-243]() |
| **Parsing** | `command_parse_msg()` | Tokenizes newline-separated commands [command.c:178-188]() |
| **Response** | `network_command_reply()` | Sends reply via `sendto()` [command.c:201-208]() |

**Sources**: [command.c:191-272](), [command.h:326-326]()

### Standard Input Interface (STDIN)

The stdin interface reads commands from standard input, useful for piping commands from other processes.

- **Buffer Management**: Uses a 4096-byte buffer (`CMD_BUF_SIZE`) [command.c:72]().
- **Polling**: `command_stdin_poll()` reads from `stdin_stream` and looks for newline delimiters [command.c:306-344]().
- **Implementation**: If a complete line is found, it is passed to `command_parse_msg()` [command.c:337]().

**Sources**: [command.c:284-344](), [command.c:347-374]()

### Unix Domain Socket Interface (UDS)

The UDS interface is primarily used in Lakka for inter-process communication.

- **Initialization**: `command_uds_new()` creates a Unix domain socket and binds it to a specified path [command.c:586-613]().
- **Polling**: `command_uds_poll()` reads from the UDS socket [command.c:540-562]().
- **Parsing**: Received messages are parsed by `command_parse_msg()` [command.c:559]().

**Sources**: [command.c:531-613]()

---

## Command Parsing and Execution

### Command Mapping

Commands are matched against two primary maps in `command.c`:
1. **`map[]`**: Simple commands that set a boolean flag in the `command_t` state array [command.c:112-113]().
2. **`action_map[]`**: Commands that require arguments and trigger a callback function [command.c:126-127]().

### Action Handler Execution

When a command with an argument is parsed, the system invokes an action handler. For example, loading a state slot:

```mermaid
sequenceDiagram
    participant P as command_parse_sub_msg()
    participant G as command_get_arg()
    participant A as action_map[i].action()
    participant E as command_event()
    
    P->>G: Extract "LOAD_STATE 1"
    G-->>P: Found LOAD_STATE, Arg="1"
    P->>A: command_load_state_slot(handle, "1")
    A->>E: command_event(CMD_EVENT_LOAD_STATE, NULL)
```

**Sources**: [command.c:107-167](), [command.c:745-792]()

---

## Event System

### Event Dispatcher (`command_event`)

The `command_event()` function in `retroarch.c` is the central dispatcher for all internal state changes. It takes an `enum event_command` and optional data.

| Event Category | Examples | File Reference |
|----------------|----------|----------------|
| **Core Lifecycle** | `CMD_EVENT_RESET`, `CMD_EVENT_UNLOAD_CORE` | [command.h:42-60]() |
| **State/SRAM** | `CMD_EVENT_SAVE_STATE`, `CMD_EVENT_SRAM_SAVE` | [command.h:62-85]() |
| **Audio/Video** | `CMD_EVENT_VIDEO_SET_ASPECT`, `CMD_EVENT_AUDIO_STOP` | [command.h:114-140]() |
| **Netplay** | `CMD_EVENT_NETPLAY_INIT`, `CMD_EVENT_NETPLAY_DISCONNECT` | [command.h:185-200]() |

### Code Entity Space: Dispatcher Logic
```mermaid
graph LR
    subgraph "Event Source"
        H["Hotkey"]
        M["Menu"]
        N["NetCMD"]
    end
    
    subgraph "Dispatcher (retroarch.c)"
        CE["command_event()"]
    end
    
    subgraph "Subsystems"
        V["video_driver_t"]
        A["audio_driver_t"]
        C["retro_core_t"]
    end
    
    H --> CE
    M --> CE
    N --> CE
    
    CE -- "CMD_EVENT_REINIT" --> V
    CE -- "CMD_EVENT_AUDIO_STOP" --> A
    CE -- "CMD_EVENT_RESET" --> C
```

**Sources**: [retroarch.c:118-118](), [command.h:42-283](), [retroarch.h:79-91]()

---

## Internal Event Handling Details

### Post-State-Load Cleanup
When a state is loaded, `command_post_state_loaded()` is called to synchronize subsystems. It handles:
- **Achievements**: Pausing hardcore mode if a state is loaded [command.c:76-84]().
- **Netplay**: Notifying the netplay driver of the state change [command.c:85-87]().
- **Video**: Resetting the frame time counter if configured [command.c:88-95]().

### Driver Reinitialization
The event `CMD_EVENT_REINIT` triggers a full driver tear-down and rebuild. This is typically used when settings like the video driver or resolution change.
- It calls `drivers_init()` with `DRIVERS_CMD_ALL` [retroarch.h:79-91]() in `runloop_iterate()` [runloop.c:1000-1000]().

**Sources**: [command.c:74-101](), [retroarch.h:79-91](), [runloop.c:1000-1000]()

---

## Command Reference Summary

| Interface | Default Config | Implementation |
|-----------|----------------|----------------|
| **Network (UDP)** | `network_cmd_enable = true` | `command_network_new()` [command.c:245]() |
| **STDIN** | `stdin_cmd_enable = true` | `command_stdin_new()` [command.c:347]() |
| **UDS (Unix)** | Lakka specific | `command_uds_new()` [command.c:586]() |

**Sources**: [command.c:245-613](), [retroarch.c:282-290]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/Settings-Checks.yml
- config.def.h
- configuration.c
- configuration.h
- intl/h2json.py
- intl/json2h.py
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- libretro-common/file/config_file.c
- libretro-common/include/file/config_file.h
- libretro-common/samples/encodings/base64/Makefile
- libretro-common/samples/encodings/base64/unbase64_test.c
- libretro-common/samples/file/archive_file/Makefile
- libretro-common/samples/file/archive_file/archive_zip_test.c
- libretro-common/samples/file/config_file/Makefile
- libretro-common/samples/file/config_file/config_file_test.c
- libretro-common/samples/file/file_path/Makefile
- libretro-common/samples/file/file_path/fill_pathname_test.c
- libretro-common/samples/file/file_path/path_resolve_realpath_test.c
- libretro-common/samples/file/vfs_cdrom/Makefile
- libretro-common/samples/file/vfs_cdrom/cdrom_cuesheet_overflow_test.c
- libretro-common/samples/formats/json/Makefile
- libretro-common/samples/formats/json/rjson_test.c
- libretro-common/samples/formats/xml/Makefile
- libretro-common/samples/net/Makefile
- libretro-common/samples/net/net_http_test.c
- libretro-common/samples/net/net_ifinfo_test.c
- libretro-common/samples/streams/rzip/Makefile
- libretro-common/samples/streams/rzip/rzip.c
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.cfg
- retroarch.h
- tools/msg_hash_name_harness.py
- tools/settings_migrate_group.py
- tools/settings_migrate_selftest.py

</details>



## Purpose and Scope

The Configuration System manages all user-configurable settings in RetroArch, including video options, audio settings, input configurations, core options, and paths. It handles loading settings from configuration files, applying defaults, managing runtime modifications, and persisting changes. The system implements a sophisticated override hierarchy that allows settings to be specialized per-core, per-game, or per-content-directory.

This page covers the core configuration infrastructure and file handling. For details on how settings are presented and modified through the UI, see Settings Management. For command-based configuration changes, see Command and Event System.

## Core Data Structure

### The settings_t Structure

All RetroArch configuration is centralized in the `settings_t` structure, which organizes settings into type-specific categories for efficient access and modification.

```mermaid
graph TB
    subgraph "settings_t Structure"
        Settings["settings_t [configuration.h:125]"]
        
        Settings --> Sizes["sizes [configuration.h:135]"]
        Settings --> Ints["ints [configuration.h:230]"]
        Settings --> Uints["uints [configuration.h:137]"]
        Settings --> Floats["floats [configuration.h:270]"]
        Settings --> Bools["bools [configuration.h:320]"]
        Settings --> Arrays["arrays [configuration.h:547]"]
        Settings --> Paths["paths [configuration.h:646]"]
        Settings --> Flags["flags [configuration.h:101]"]
        
        Sizes --> SizeExamples["rewind_buffer_size"]
        Ints --> IntExamples["state_slot<br/>replay_slot<br/>netplay_check_frames"]
        Uints --> UintExamples["video_swap_interval<br/>audio_latency<br/>input_max_users"]
        Floats --> FloatExamples["video_scale<br/>audio_volume<br/>input_analog_sensitivity"]
        Bools --> BoolExamples["video_vsync<br/>audio_enable<br/>menu_pause_libretro"]
        Arrays --> ArrayExamples["video_driver[32]<br/>audio_driver[32]<br/>menu_driver[32]"]
        Paths --> PathExamples["directory_system<br/>directory_screenshot<br/>path_libretro_info"]
    end
    
    GlobalPtr["config_get_ptr() [configuration.c:113]"] --> Settings
```

**Sources:** [configuration.h:125-826](), [configuration.c:113-116]()

### Configuration Modification Macros

The system provides type-safe macros for modifying settings, which automatically set the `SETTINGS_FLG_MODIFIED` flag for persistence tracking:

```mermaid
graph LR
    subgraph "Configuration Macros [configuration.h:42]"
        SetFloat["configuration_set_float()"]
        SetBool["configuration_set_bool()"]
        SetUint["configuration_set_uint()"]
        SetInt["configuration_set_int()"]
        SetString["configuration_set_string()"]
    end
    
    SetFloat --> ModFlag["Sets SETTINGS_FLG_MODIFIED [configuration.h:101]"]
    SetBool --> ModFlag
    SetUint --> ModFlag
    SetInt --> ModFlag
    SetString --> ModFlag
    
    ModFlag --> SaveTrigger["Triggers save on exit<br/>if config_save_on_exit enabled"]
```

**Sources:** [configuration.h:42-71](), [configuration.h:101-103]()

## Configuration File System

### File Locations and Hierarchy

RetroArch uses a hierarchical configuration system with multiple file layers. The precedence moves from general (global) to specific (game).

```mermaid
graph TB
    subgraph "Configuration File Hierarchy"
        MainConfig["retroarch.cfg<br/>(Global Configuration)"]
        CoreConfig["Core Override<br/>[corename].cfg"]
        DirConfig["Content Dir Override<br/>[corename]/[dirname].cfg"]
        GameConfig["Game Override<br/>[corename]/[gamename].cfg"]
        
        MainConfig --> CoreConfig
        CoreConfig --> DirConfig
        DirConfig --> GameConfig
        
        CoreConfig -.-> CoreSpecific["Core-specific settings<br/>override global"]
        DirConfig -.-> DirSpecific["Directory-specific settings<br/>override core"]
        GameConfig -.-> GameSpecific["Game-specific settings<br/>override all above"]
    end
    
    LoadOrder["override_type [configuration.h:83]"] --> MainConfig
    MainConfig --> Order1["OVERRIDE_CORE"]
    Order1 --> Order2["OVERRIDE_CONTENT_DIR"]
    Order2 --> Order3["OVERRIDE_GAME"]
```

**Sources:** [configuration.h:83-90](), [configuration.c:1-50]()

### Configuration Loading Process

Loading is managed by `config_load_file`, which first populates defaults and then parses the configuration file into a `config_file_t` object.

```mermaid
sequenceDiagram
    participant Main as retroarch_main_init
    participant ConfigLoad as config_load_file
    participant Parse as config_file_new_from_path_to_string
    participant Apply as config_set_defaults
    
    Main->>ConfigLoad: Load configuration
    ConfigLoad->>Apply: config_set_defaults() [configuration.c:105]
    Apply->>Apply: Populate settings_t from config.def.h
    
    ConfigLoad->>Parse: config_file_new_from_path_to_string()
    Parse->>Parse: Parse retroarch.cfg key-values
    Parse-->>ConfigLoad: Parsed config_file_t
    
    ConfigLoad->>ConfigLoad: Apply parsed values to settings_t
```

**Sources:** [configuration.c:105-150](), [libretro-common/file/config_file.c:1-100]()

## Default Configuration Values

### The config.def.h System

Default values are defined in `config.def.h` using platform-specific conditional compilation. These are applied during the initialization of the `settings_t` structure.

```mermaid
graph TB
    subgraph "Default Value Resolution [config.def.h]"
        ConfigDef["config.def.h"]
        
        ConfigDef --> PlatformCheck{"Platform Detection"}
        
        PlatformCheck --> Mobile["RARCH_MOBILE [config.def.h:90]<br/>DEFAULT_POINTER_ENABLE=true"]
        PlatformCheck --> Desktop["Desktop [config.def.h:210]<br/>DEFAULT_MOUSE_ENABLE=true"]
        PlatformCheck --> Console["Console [config.def.h:70]<br/>DEFAULT_ASPECT_RATIO=1.7778f"]
        
        Mobile --> Defaults["Default Values Applied"]
        Desktop --> Defaults
        Console --> Defaults
        
        Defaults --> Categories["Categories"]
        Categories --> VideoDef["Video Defaults [config.def.h:172]"]
        Categories --> AudioDef["Audio Defaults [config.def.h:245]"]
        Categories --> InputDef["Input Defaults [config.def.h:217]"]
    end
```

**Sources:** [config.def.h:65-250](), [configuration.c:105-150]()

## Runtime Configuration Management

### Settings Modification with Validation

The `setting_set_with_string_representation()` function in `menu_setting.c` provides type-safe setting updates with range enforcement and validation.

```mermaid
graph TB
    subgraph "Setting Modification Process [menu/menu_setting.c:383]"
        SetString["setting_set_with_string_representation"]
        
        SetString --> TypeCheck{"Setting Type?"}
        
        TypeCheck --> IntType["ST_INT"]
        TypeCheck --> UintType["ST_UINT"]
        TypeCheck --> FloatType["ST_FLOAT"]
        TypeCheck --> BoolType["ST_BOOL"]
        
        IntType --> ParseInt["Parse string to int"]
        UintType --> ParseUint["Parse string to uint"]
        FloatType --> ParseFloat["Parse string to float"]
        
        RangeCheck{"Range Check"} -->|SD_FLAG_ENFORCE_MINRANGE| Min["Enforce Minimum"]
        RangeCheck -->|SD_FLAG_ENFORCE_MAXRANGE| Max["Enforce Maximum"]
        
        ParseInt --> RangeCheck
        ParseUint --> RangeCheck
        ParseFloat --> RangeCheck
        
        RangeCheck --> SetValue["Update settings_t field"]
        SetValue --> ChangeHandler{"Has change_handler?"}
        ChangeHandler -->|Yes| CallHandler["Execute handler callback"]
    end
```

**Sources:** [menu/menu_setting.c:383-498](), [menu/menu_setting.h:1-100]()

## Configuration Persistence

### Override File Management

RetroArch supports saving "Overrides" which are partial configuration files containing only the differences between the current core/game settings and the global configuration.

| Override Action | Trigger Function | File Location |
|-----------------|------------------|---------------|
| Save Core Override | `ACTION_OK_LOAD_OVERRIDE_FILE` | `config/[Core Name]/[Core Name].cfg` |
| Save Game Override | `ACTION_OK_LOAD_OVERRIDE_FILE` | `config/[Core Name]/[Game Name].cfg` |
| Save Remap File | `ACTION_OK_LOAD_REMAPPING_FILE` | `config/remaps/[Core Name]/[Game Name].rmp` |

**Sources:** [menu/cbs/menu_cbs_ok.c:125-152](), [configuration.h:83-90]()

### Key Functions Reference

| Function | Location | Purpose |
|----------|----------|---------|
| `config_get_ptr()` | [configuration.c:113]() | Returns global settings pointer. |
| `config_set_defaults()` | [configuration.c:105]() | Resets settings to `config.def.h` values. |
| `setting_set_with_string_representation()` | [menu/menu_setting.c:383]() | Validates and applies string values to settings. |
| `menu_setting_find()` | [menu/menu_setting.c:100]() | Searches the global setting list by label. |
| `config_file_new_from_path_to_string()` | [libretro-common/file/config_file.c]() | Core parser for `.cfg` files. |

**Sources:** [configuration.c:113-116](), [menu/menu_setting.c:383-498](), [menu/menu_setting.c:100-150]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitlab-ci.yml
- Makefile
- Makefile.common
- Makefile.dingux
- Makefile.lfx000
- Makefile.libnx
- Makefile.msvc
- Makefile.orbis
- Makefile.rg350
- Makefile.rg350_odbeta
- Makefile.win
- configure
- griffin/griffin.c
- qb/config.comp.sh
- qb/config.libs.sh
- qb/config.moc.sh
- qb/config.params.sh
- qb/qb.comp.sh
- qb/qb.init.sh
- qb/qb.libs.sh
- qb/qb.make.sh
- qb/qb.moc.sh
- qb/qb.params.sh
- qb/qb.system.sh

</details>



## Overview

The RetroArch build system is a custom shell-based configure-and-make infrastructure designed to support cross-platform compilation across numerous operating systems and hardware configurations. The build system automatically detects available libraries, compiler capabilities, and platform features, then generates appropriate configuration files for compilation.

This page documents the build process orchestration and compilation configuration. For platform-specific implementation details, see [Platform-Specific Implementations](#8). For individual driver compilation, see [Driver Architecture](#4).

## Build System Architecture

The build system consists of three main layers: the **qb (quickbuild) configure system**, **Makefile infrastructure**, and **conditional compilation logic**.

```mermaid
graph TB
    User[Developer/User]
    Configure["configure script<br/>(qb/qb.*.sh)"]
    ConfigMk["config.mk<br/>(Makefile variables)"]
    ConfigH["config.h<br/>(C preprocessor defines)"]
    Makefile["Makefile<br/>(Build orchestration)"]
    MakefileCommon["Makefile.common<br/>(Conditional OBJ lists)"]
    Griffin["griffin/*.c<br/>(Unity builds)"]
    Compilation["Compilation Process"]
    
    User -->|"./configure --enable-X"| Configure
    Configure -->|generates| ConfigMk
    Configure -->|generates| ConfigH
    ConfigMk -->|included by| Makefile
    ConfigH -->|"#include config.h"| Compilation
    Makefile -->|includes| MakefileCommon
    MakefileCommon -->|"ifeq (HAVE_X, 1)"| Compilation
    Griffin -->|"optional unity build"| Compilation
    
    subgraph "qb System Components"
        QbInit["qb.init.sh<br/>Utility functions"]
        QbParams["qb.params.sh<br/>Parse arguments"]
        QbSystem["qb.system.sh<br/>OS detection"]
        QbComp["qb.comp.sh<br/>Compiler detection"]
        QbLibs["qb.libs.sh<br/>Library checking"]
        QbMoc["qb.moc.sh<br/>Qt MOC detection"]
        QbMake["qb.make.sh<br/>Generate configs"]
        
        Configure -.includes.-> QbInit
        Configure -.includes.-> QbParams
        Configure -.includes.-> QbSystem
        Configure -.includes.-> QbComp
        Configure -.includes.-> QbLibs
        Configure -.includes.-> QbMoc
        Configure -.includes.-> QbMake
    end
    
    subgraph "Configuration Libraries"
        ConfigLibs["config.libs.sh<br/>Feature detection"]
        ConfigParams["config.params.sh<br/>Default values"]
        ConfigComp["config.comp.sh<br/>Language settings"]
        ConfigMoc["config.moc.sh<br/>Qt configuration"]
        
        QbLibs -.sources.-> ConfigLibs
        QbParams -.sources.-> ConfigParams
        QbComp -.sources.-> ConfigComp
        QbMoc -.sources.-> ConfigMoc
    end
```
**Sources:** [configure:1-17](), [qb/qb.libs.sh:1-50](), [qb/qb.params.sh:1-165](), [Makefile:1-11]()

## Configure Script Execution Flow

The `configure` script (located at `configure`) is the entry point for setting up the build environment. It orchestrates a series of shell scripts (`qb/*.sh`) to detect system capabilities, compilers, and libraries. This process populates `HAVE_*` variables which determine the final build configuration.

```mermaid
sequenceDiagram
    participant User
    participant configure
    participant qb.params.sh
    participant qb.system.sh
    participant qb.comp.sh
    participant qb.libs.sh
    participant config.mk
    participant config.h
    
    User->>configure: ./configure --enable-vulkan --disable-qt
    configure->>qb.params.sh: parse_input()
    qb.params.sh->>qb.params.sh: Set USER_VULKAN=yes, USER_QT=no (from qb/config.params.sh)
    qb.params.sh-->>configure: Parsed options
    
    configure->>qb.system.sh: Detect OS
    qb.system.sh->>qb.system.sh: uname -s, check CROSS_COMPILE (from qb/qb.system.sh)
    qb.system.sh-->>configure: OS=Linux/Win32/Darwin/etc
    
    configure->>qb.comp.sh: Check compilers
    qb.comp.sh->>qb.comp.sh: test_compiler(CC, CXX) (from qb/qb.comp.sh)
    qb.comp.sh->>qb.comp.sh: Compile test programs (.tmp.c, .tmp.cxx)
    qb.comp.sh-->>configure: CC=gcc, CXX=g++, HAVE_CC=yes
    
    configure->>qb.libs.sh: Check libraries
    loop For each feature defined in qb/config.libs.sh
        qb.libs.sh->>qb.libs.sh: check_pkgconf() or check_lib()
        qb.libs.sh->>qb.libs.sh: Compile test program with -lvulkan (if applicable)
        qb.libs.sh->>qb.libs.sh: Set HAVE_VULKAN=yes/no
    end
    qb.libs.sh-->>configure: All HAVE_* variables set
    
    configure->>config.mk: create_config_make() (from qb/qb.make.sh)
    config.mk-->>configure: HAVE_VULKAN = 1, VULKAN_LIBS = -lvulkan
    
    configure->>config.h: create_config_header() (from qb/qb.make.sh)
    config.h-->>configure: #define HAVE_VULKAN 1
```
The `configure` script is a shell script that sources various `qb/*.sh` files to perform its tasks. For a detailed breakdown of how features are detected and `config.h`/`config.mk` are generated, see [Configure Script and Feature Detection](#3.1).
**Sources:** [configure:1-17](), [qb/qb.params.sh:89-165](), [qb/qb.libs.sh:207-267]()

## Feature Detection System

The `qb/` scripts are responsible for detecting system capabilities, available libraries, and compiler features. This detection process populates `HAVE_*` variables, which are then used for conditional compilation.

### Library Detection Functions

The `qb` system provides multiple functions for detecting libraries and capabilities:

| Function | Purpose | Detection Method |
|----------|---------|------------------|
| `check_pkgconf` | Find library via pkg-config | Queries `pkg-config --modversion` [qb/qb.libs.sh:207-267]() |
| `check_lib` | Direct library compilation test | Links test program with library [qb/qb.libs.sh:145-205]() |
| `check_header` | Check for header existence | Compiles include directive [qb/qb.libs.sh:269-299]() |
| `check_enabled` | Conditional feature enable | Checks dependency satisfaction [qb/qb.libs.sh:60-89]() |
| `check_platform` | Platform-specific feature | Validates OS compatibility [qb/qb.libs.sh:96-133]() |

For a detailed explanation of these functions and the `HAVE_` macro generation, see [Configure Script and Feature Detection](#3.1).
**Sources:** [qb/qb.libs.sh:60-299]()

## Configuration Output Files

The `configure` script generates two primary output files that drive the compilation process: `config.h` and `config.mk`.

### config.h Generation

The `config.h` header file contains preprocessor defines for all detected features. These `#define` statements are used throughout the C/C++ codebase for conditional compilation. The generation logic handles C89 compatibility by wrapping modern features in version checks, controlled by `C89_*` variables.
**Sources:** [qb/qb.libs.sh:385-429](), [qb/config.params.sh:1-160]()

### config.mk Generation

The `config.mk` file provides Makefile variables such as `CC`, `CFLAGS`, and `HAVE_*` toggles, allowing the main `Makefile` to include these settings. This file acts as an interface between the `configure` script's detections and the `make` utility.
**Sources:** [qb/qb.libs.sh:431-502](), [Makefile:11-11]()

## Makefile Structure

The core compilation logic is managed by a set of Makefiles, primarily `Makefile` and `Makefile.common`, along with platform-specific Makefiles.

### Main Makefile Components

```mermaid
graph LR
    Makefile["Makefile"]
    ConfigMk["config.mk<br/>(generated)"]
    MakefileCommon["Makefile.common"]
    ObjFiles["Object Files<br/>$(OBJDIR)/%.o"]
    Target["$(TARGET)<br/>(retroarch binary)"]
    
    Makefile -->|include| ConfigMk
    Makefile -->|include| MakefileCommon
    MakefileCommon -->|"OBJ += ..."| ObjFiles
    ConfigMk -->|"HAVE_* variables"| MakefileCommon
    MakefileCommon -->|"ifeq (HAVE_X, 1)"| ObjFiles
    ObjFiles -->|linked into| Target
    
    subgraph "Compilation Rules"
        CRule["$(OBJDIR)/%.o: %.c"]
        CxxRule["$(OBJDIR)/%.o: %.cpp"]
        ObjcRule["$(OBJDIR)/%.o: %.m"]
    end
    
    Makefile -.defines.-> CRule
    Makefile -.defines.-> CxxRule
    Makefile -.defines.-> ObjcRule
```
**Sources:** [Makefile:11-73](), [Makefile:254-268]()

### Build Variables and Flags

The `Makefile` sets up compilation variables based on detected features and debug mode:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `TARGET` | Output binary name | `retroarch` or `retroarch_angle` [Makefile:18-22]() |
| `OBJDIR` | Object file directory | `obj-unix/release` or `obj-unix/debug` [Makefile:40-49]() |
| `DEF_FLAGS` | Default compiler flags | `-Wall -Wsign-compare -I.` [Makefile.common:7-16]() |
| `DEFINES` | Preprocessor defines | `-DHAVE_CONFIG_H -DRARCH_INTERNAL` [Makefile:28-33]() |

**Sources:** [Makefile:18-51]()

## Conditional Compilation in Makefile.common

The `Makefile.common` file is central to the build system's flexibility. It contains extensive conditional logic that dynamically constructs the list of object files (`OBJ`) and compiler flags (`DEFINES`, `LIBS`) based on the `HAVE_*` variables set by the `configure` script.

### Feature-Based Object File Selection

`Makefile.common` uses `ifeq ($(HAVE_FEATURE), 1)` directives to include or exclude source files from the build. This allows features to be compiled only when their dependencies are met and they are explicitly enabled.

```makefile
# Example of object selection from Makefile.common
ifeq ($(HAVE_NETLOGGER), 1)
   DEFINES += -DHAVE_LOGGER
   OBJ += network/net_logger.o
endif

ifeq ($(HAVE_PATCH), 1)
   DEFINES += -DHAVE_PATCH
   OBJ     += tasks/task_patch.o
   ifeq ($(HAVE_XDELTA), 1)
      DEFINES += -DHAVE_XDELTA
      OBJ     += $(LIBRETRO_COMM_DIR)/encodings/encoding_vcdiff.o
   endif
endif
```
**Sources:** [Makefile.common:118-121](), [Makefile.common:252-260]()

### Platform-Specific Compilation

`Makefile.common` also includes logic for platform-specific adjustments, such as adding framework libraries for macOS or specific object files for Linux. This ensures that the build adapts to the target operating system.

```makefile
# From Makefile.common:130-172
ifneq ($(findstring Darwin,$(OS)),)
   OSX := 1
   LIBS += -framework AppKit
   ARCHFLAGS=
   MINVERFLAGS=
   ifeq ($(shell uname -p),arm)
      MINVERFLAGS = -mmacosx-version-min=10.15 # macOS  (Metal, ARM 64bit)
   else ifeq ($(HAVE_METAL),1)
      MINVERFLAGS = -mmacosx-version-min=10.13 # macOS  (Metal, x86 64bit)
   endif
   DEF_FLAGS += $(MINVERFLAGS) $(ARCHFLAGS)
   LDFLAGS   += $(MINVERFLAGS) $(ARCHFLAGS)
else
   OSX := 0
endif

ifneq ($(findstring Linux,$(OS)),)
   LIBS += -lrt
   OBJ += input/drivers/linuxraw_input.o \
          input/common/linux_common.o \
          input/drivers_joypad/linuxraw_joypad.o
   HAVE_UNIX = 1
endif
```
For more details on how platform-specific compilation is handled, including the use of dedicated Makefiles like `Makefile.libnx` or `Makefile.orbis`, see [Platform Detection and Compilation](#3.2).
**Sources:** [Makefile.common:130-187]()

## Griffin Unity Build System

The Griffin build system provides an alternative compilation mode that combines many source files into a single translation unit for faster compilation. This strategy can significantly reduce build times by minimizing redundant header parsing and optimizing inter-file function calls.

### Griffin File Structure

The `griffin/griffin.c` file acts as a "unity build" master file. Instead of compiling each `.c` file individually, `griffin.c` directly `#include`s other `.c` files. This effectively merges them into one large source file for the compiler.

```c
// From griffin/griffin.c
#include "../verbosity.c"
#include "../compat/compat_getopt.c"
#include "../libretro-common/file/archive_file.c"
#ifdef HAVE_7ZIP
#include "../libretro-common/file/archive_file_7z.c"
#endif
```
When `GRIFFIN_BUILD` is enabled (e.g., in `Makefile.msvc` or `Makefile.orbis`), the build system compiles `griffin/griffin.c` and potentially `griffin/griffin_cpp.o` instead of the individual object files. This is particularly useful for platforms with slower I/O or compilers that benefit from larger translation units.
**Sources:** [griffin/griffin.c:76-219](), [Makefile.msvc:3-4](), [Makefile.msvc:187-189](), [Makefile.orbis:3-4](), [Makefile.orbis:34-42]()

## Git Version Integration

The build system automatically incorporates the current Git commit hash into the compiled binary for version identification. It checks for a `.git/index` to determine if it's building within a Git repository. To optimize builds, it caches the Git version in `git-version.cache` and only triggers a recompilation of `version_git.c` if the commit hash changes. This ensures that the version information is always up-to-date without unnecessary rebuilds.
**Sources:** [Makefile.common:206-232]()

## Summary

The RetroArch build system consists of:

1.  **qb configure system**: Shell-based feature detection generating `config.mk` and `config.h`. For details, see [Configure Script and Feature Detection](#3.1).
2.  **Makefile.common**: Conditional logic building the object file list based on `HAVE_*` variables.
3.  **Main Makefile**: Compilation rules, flags management, and installation targets.
4.  **Griffin unity builds**: Optional single-translation-unit compilation for faster builds.
5.  **Platform-specific logic**: Handles OS and architecture differences (e.g., macOS versioning, Linux drivers). For details, see [Platform Detection and Compilation](#3.2).
**Sources:** [configure:1-17](), [Makefile:1-11](), [Makefile.common:1-255](), [griffin/griffin.c:1-219]()

---

# Page: Configure Script and Feature Detection

# Configure Script and Feature Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- Makefile.common
- configure
- griffin/griffin.c
- qb/config.comp.sh
- qb/config.libs.sh
- qb/config.moc.sh
- qb/config.params.sh
- qb/qb.comp.sh
- qb/qb.init.sh
- qb/qb.libs.sh
- qb/qb.make.sh
- qb/qb.moc.sh
- qb/qb.params.sh
- qb/qb.system.sh

</details>



This document explains the configure script and feature detection system used to build RetroArch. This system detects available libraries, compilers, and platform capabilities, then generates configuration files that control compilation. For information about conditional compilation using the generated configurations, see [Platform Detection and Compilation](#3.2).

## Purpose and Scope

The configure script (`configure`) is a POSIX shell script that:
- Detects the operating system and architecture.
- Locates available compilers and build tools.
- Tests for library availability using `pkg-config` or compilation tests.
- Checks for optional features and platform capabilities.
- Generates `config.mk` (Make variables) and `config.h` (C preprocessor defines).

The script is modular, with functionality split across multiple files in the `qb/` directory. All detection logic uses shell scripting rather than autoconf or CMake.

Sources: [configure:1-17](), [qb/qb.libs.sh:1-504]()

## Configure Script Flow

```mermaid
graph TB
    Start["./configure"] --> Init["qb/qb.init.sh<br/>Load utility functions"]
    Init --> Params["qb/qb.params.sh<br/>Parse command-line args"]
    Params --> System["qb/qb.system.sh<br/>Detect OS/platform"]
    System --> Comp["qb/qb.comp.sh<br/>Detect compilers"]
    Comp --> Libs["qb/qb.libs.sh<br/>Feature detection"]
    Libs --> Moc["qb/qb.moc.sh<br/>Detect Qt moc tool"]
    Moc --> Make["qb/qb.make.sh<br/>Generate config files"]
    Make --> ConfigMk["config.mk"]
    Make --> ConfigH["config.h"]
    
    Libs --> ConfigLibs["qb/config.libs.sh<br/>Feature checks"]
    ConfigLibs --> CheckLib["check_lib()"]
    ConfigLibs --> CheckPkg["check_pkgconf()"]
    ConfigLibs --> CheckVal["check_val()"]
    
    ConfigMk --> Makefile["Makefile includes config.mk"]
    ConfigH --> Compilation["C files include config.h"]
```

Sources: [configure:1-17](), [qb/qb.libs.sh:1-504]()

## Script Organization

The configure system is split into modular shell scripts in the `qb/` directory:

| Script | Purpose | Key Functions |
|--------|---------|---------------|
| `qb/qb.init.sh` | Utility functions | `die()`, `exists()`, `match()` |
| `qb/qb.params.sh` | Command-line parsing | `parse_input()`, `print_help()` |
| `qb/qb.system.sh` | OS/platform detection | Platform detection logic |
| `qb/qb.comp.sh` | Compiler detection | `test_compiler()` |
| `qb/qb.libs.sh` | Check function library | `check_lib()`, `check_pkgconf()`, etc. |
| `qb/qb.moc.sh` | Qt moc detection | moc tool testing |
| `qb/qb.make.sh` | Output generation | `create_config_make()`, `create_config_header()` |
| `qb/config.libs.sh` | Feature detection | Actual feature checks |
| `qb/config.params.sh` | Default parameters | `HAVE_*` variable defaults |

Each script is sourced in order by the main `configure` script. Scripts use shell variables to communicate state.

Sources: [configure:5-17](), [qb/qb.init.sh:1-72](), [qb/qb.params.sh:1-158]()

## Command-Line Interface

```mermaid
graph LR
    User["User runs configure"] --> Args["Command-line arguments"]
    Args --> Enable["--enable-FEATURE"]
    Args --> Disable["--disable-FEATURE"]
    Args --> With["--with-LIBRARY=path"]
    Args --> Prefix["--prefix=PATH"]
    
    Enable --> UserVar["USER_FEATURE=yes"]
    Disable --> UserVar2["USER_FEATURE=no"]
    
    UserVar --> Check["Feature detection"]
    UserVar2 --> Check
    
    Check --> HaveVar["HAVE_FEATURE=yes/no/auto"]
    HaveVar --> ConfigFiles["config.mk & config.h"]
```

Users can control feature detection with flags like:
- `--enable-vulkan` / `--disable-vulkan` - Force enable/disable a feature.
- `--with-libretro="-lretro"` - Specify library paths.
- `--prefix=/usr/local` - Set installation prefix.

The script parses these into `USER_*` variables that override automatic detection.

Sources: [qb/qb.params.sh:89-158](), [qb/config.params.sh:1-213]()

## Feature Detection Architecture

```mermaid
graph TB
    ConfigParams["qb/config.params.sh<br/>Default HAVE_* = auto"] --> ConfigLibs["qb/config.libs.sh<br/>Feature detection logic"]
    
    ConfigLibs --> CheckFunction["Check Functions"]
    CheckFunction --> CheckPkgconf["check_pkgconf()<br/>Use pkg-config"]
    CheckFunction --> CheckLib["check_lib()<br/>Compile test"]
    CheckFunction --> CheckVal["check_val()<br/>Try both methods"]
    CheckFunction --> CheckHeader["check_header()<br/>Header existence"]
    CheckFunction --> CheckMacro["check_macro()<br/>Macro defined"]
    CheckFunction --> CheckSwitch["check_switch()<br/>Compiler flag"]
    
    CheckPkgconf --> PkgConfig["pkg-config --libs X"]
    CheckLib --> CompileTest["gcc -o test test.c -lX"]
    
    CheckPkgconf --> Result["HAVE_X=yes/no<br/>X_CFLAGS=...<br/>X_LIBS=..."]
    CheckLib --> Result
    CheckVal --> Result
    
    Result --> Define["add_define()<br/>CONFIG_DEFINES<br/>MAKEFILE_DEFINES"]
```

The detection process:
1. Load defaults from `qb/config.params.sh` (all features start as `auto` or specified defaults).
2. Override with user-supplied `--enable`/`--disable` flags.
3. Run detection checks in `qb/config.libs.sh`.
4. Set `HAVE_*` variables to `yes` or `no`.
5. Collect compiler flags in `*_CFLAGS` and linker flags in `*_LIBS`.
6. Generate output files via `qb/qb.make.sh`.

Sources: [qb/config.libs.sh:1-850](), [qb/qb.libs.sh:14-32](), [qb/config.params.sh:1-213]()

## Core Check Functions

### check_pkgconf()

Uses `pkg-config` to find library information.

```mermaid
graph LR
    Input["check_pkgconf ALSA alsa 1.0"] --> PkgExists["pkg-config --exists alsa"]
    PkgExists --> Version["pkg-config --atleast-version=1.0 alsa"]
    Version --> GetFlags["pkg-config --cflags alsa<br/>pkg-config --libs alsa"]
    GetFlags --> SetVars["HAVE_ALSA=yes<br/>ALSA_CFLAGS=...<br/>ALSA_LIBS=..."]
```

**Parameters:**
- `$1` - `HAVE_*` variable name (e.g., `ALSA`).
- `$2` - Package name(s) for pkg-config (e.g., `alsa`).
- `$3` - Minimum version (optional).
- `$4` - Error message (optional).

Sources: [qb/qb.libs.sh:207-267]()

### check_lib()

Tests library availability by compiling and linking a test program.

```mermaid
graph LR
    Input["check_lib '' DYLIB -ldl dlopen"] --> GenCode["Generate test.c with dlopen() call"]
    GenCode --> Compile["gcc -o test test.c -ldl"]
    Compile --> Success{"Success?"}
    Success -->|Yes| SetYes["HAVE_DYLIB=yes<br/>DYLIB_LIBS=-ldl"]
    Success -->|No| SetNo["HAVE_DYLIB=no"]
```

**Parameters:**
- `$1` - Language (`''` for C, `cxx` for C++).
- `$2` - `HAVE_*` variable name.
- `$3` - Library flags (e.g., `-ldl`).
- `$4` - Function to test (optional).
- `$5` - Extra libraries (optional).
- `$6` - Header includes (optional).
- `$7` - Include directory (optional).
- `$8` - Critical error message (optional).

Sources: [qb/qb.libs.sh:135-205]()

### check_val()

Combines `check_pkgconf()` and `check_lib()` - tries pkg-config first, falls back to compilation test.

```mermaid
graph TB
    Start["check_val '' ZLIB -lz '' zlib"] --> TryPkg["check_pkgconf ZLIB zlib"]
    TryPkg --> PkgResult{"pkg-config found?"}
    PkgResult -->|Yes| Done["HAVE_ZLIB=yes"]
    PkgResult -->|No| TryLib["check_lib '' ZLIB -lz"]
    TryLib --> Done2["HAVE_ZLIB=yes/no"]
```

This is the most commonly used check function as it handles both modern (pkg-config) and legacy (direct linking) library detection.

Sources: [qb/qb.libs.sh:364-383]()

### check_header()

Tests if header files can be included.

```mermaid
graph LR
    Input["check_header '' EGL EGL/egl.h"] --> GenCode["Generate test.c with #include"]
    GenCode --> Compile["gcc -o test test.c"]
    Compile --> Success{"Success?"}
    Success -->|Yes| SetYes["HAVE_EGL=yes"]
    Success -->|No| SetNo["HAVE_EGL=no"]
```

Sources: [qb/qb.libs.sh:269-299]()

### check_switch()

Tests if a compiler flag is supported.

```mermaid
graph LR
    Input["check_switch '' C99 -std=gnu99"] --> Compile["gcc -std=gnu99 -Werror -o test test.c"]
    Compile --> Success{"Success?"}
    Success -->|Yes| SetFlags["HAVE_C99=yes<br/>C99_CFLAGS=-std=gnu99"]
    Success -->|No| SetNo["HAVE_C99=no"]
```

Sources: [qb/qb.libs.sh:338-362]()

## Platform and OS Detection

```mermaid
graph TB
    Start["qb/qb.system.sh"] --> Uname["uname -s<br/>uname -m"]
    Uname --> Platform["PLATFORM_NAME<br/>ARCHITECTURE_NAME"]
    Platform --> CrossCompile{"CROSS_COMPILE set?"}
    CrossCompile -->|Yes| CrossOS["Detect from triplet<br/>*-mingw32 = Win32<br/>*-msdosdjgpp = DOS"]
    CrossCompile -->|No| NativeOS["Detect from uname<br/>Linux/BSD/Darwin/etc"]
    CrossOS --> SetOS["OS variable"]
    NativeOS --> SetOS
    SetOS --> CheckDist["Check /etc/lsb-release<br/>for Linux distro"]
```

Detected values:
- `OS` - `Linux`, `Win32`, `Darwin`, `BSD`, `Haiku`, `Cygwin`, `DOS`, `SunOS`.
- `PLATFORM_NAME` - Output of `uname -s`.
- `ARCHITECTURE_NAME` - Output of `uname -m`.

Platform-specific behavior is controlled by shell conditionals like `[ "$OS" = 'Linux' ]` in `qb/config.libs.sh`.

Sources: [qb/qb.system.sh:1-31](), [qb/config.libs.sh:41-59]()

## Compiler Detection

```mermaid
graph TB
    Start["qb/qb.comp.sh"] --> TestC["Test C compiler"]
    TestC --> CCSet{"CC variable set?"}
    CCSet -->|Yes| TestUserCC["Test user's $CC"]
    CCSet -->|No| SearchCC["Search for gcc, cc, clang"]
    TestUserCC --> CCWorks{"Compiles?"}
    SearchCC --> CCWorks
    CCWorks -->|Yes| HaveCC["HAVE_CC=yes<br/>CC=compiler"]
    CCWorks -->|No| NoCC["HAVE_CC=no"]
    
    HaveCC --> TestCXX["Test C++ compiler"]
    NoCC --> TestCXX
    TestCXX --> CXXSet{"CXX variable set?"}
    CXXSet -->|Yes| TestUserCXX["Test user's $CXX"]
    CXXSet -->|No| SearchCXX["Search for g++, c++, clang++"]
    TestUserCXX --> CXXWorks{"Compiles?"}
    SearchCXX --> CXXWorks
    CXXWorks -->|Yes| HaveCXX["HAVE_CXX=yes<br/>CXX=compiler"]
    CXXWorks -->|No| NoCXX["HAVE_CXX=no"]
```

The script tests compilers by creating a simple test program and attempting to compile it:
- **C test:** `int main(void) { puts("Hai world!"); return 0; }` [qb/qb.comp.sh:13-15]()
- **C++ test:** `int main() { std::cout << "Hai guise" << std::endl; return 0; }` [qb/qb.comp.sh:76-78]()

Additional tools detected:
- `WINDRES`: Windows resource compiler (Win32 only). [qb/qb.comp.sh:115-125]()
- `PKG_CONF_PATH`: `pkg-config` or `pkgconf` executable. [qb/qb.comp.sh:127-136]()
- `MOC`: Qt Meta-Object Compiler (if enabled). [qb/qb.moc.sh:19-65]()

Sources: [qb/qb.comp.sh:1-136](), [qb/qb.moc.sh:1-68]()

## Library Detection Examples

### Example: OpenGL Detection

```mermaid
graph TB
    Start["check_lib '' OPENGL -lGL"] --> Platform{OS?}
    Platform -->|Darwin| CheckFramework["check_lib '' OPENGL<br/>'-framework OpenGL'"]
    Platform -->|Win32| CheckWin["check_lib '' OPENGL<br/>-lopengl32"]
    Platform -->|Linux| CheckLinux["check_lib '' OPENGL -lGL"]
    
    CheckFramework --> CheckHeader["check_header '' OPENGL<br/>'OpenGL/gl.h'"]
    CheckWin --> CheckHeader2["check_header '' OPENGL<br/>'GL/gl.h'"]
    CheckLinux --> CheckHeader2
    
    CheckHeader --> Result["HAVE_OPENGL=yes/no"]
    CheckHeader2 --> Result
```

Sources: [qb/config.libs.sh:431-461]()

### Example: FFmpeg Detection

```mermaid
graph TB
    Start["check_enabled THREADS FFMPEG"] --> CheckThreads{"HAVE_THREADS?"}
    CheckThreads -->|No| Disable["HAVE_FFMPEG=no"]
    CheckThreads -->|Yes| CheckLibs["Check individual libraries"]
    
    CheckLibs --> Avcodec["check_val '' AVCODEC<br/>-lavcodec '' libavcodec 57"]
    Avcodec --> Avformat["check_val '' AVFORMAT<br/>-lavformat '' libavformat 57"]
    Avformat --> Avdevice["check_val '' AVDEVICE<br/>-lavdevice '' libavdevice 57"]
    Avdevice --> Swresample["check_val '' SWRESAMPLE<br/>-lswresample '' libswresample 2"]
    Swresample --> Avutil["check_val '' AVUTIL<br/>-lavutil '' libavutil 55"]
    Avutil --> Swscale["check_val '' SWSCALE<br/>-lswscale '' libswscale 4"]
    
    Swscale --> AllPresent{"All found?"}
    AllPresent -->|Yes| Enable["HAVE_FFMPEG=yes"]
    AllPresent -->|No| Disable2["HAVE_FFMPEG=no"]
```

Sources: [qb/config.libs.sh:489-508]()

## Output File Generation

### config.h Generation
`config.h` is generated to provide C preprocessor macros.

```mermaid
graph LR
    HAVE_Vars["HAVE_* variables"] --> CreateHeader["create_config_header config.h"]
    CreateHeader --> Guards["#ifndef QB_CONFIG_H__<br/>#define QB_CONFIG_H__"]
    Guards --> Defines["For each HAVE_X=yes:<br/>#define HAVE_X 1"]
    Defines --> ConfigDefines["CONFIG_DEFINES:<br/>#define KEY VALUE"]
    ConfigDefines --> EndGuard["#endif"]
    EndGuard --> ConfigH["config.h"]
```

Sources: [qb/qb.make.sh:1-13]()

### config.mk Generation
`config.mk` is generated for the Makefile to include.

```mermaid
graph LR
    HAVE_Vars["HAVE_* variables"] --> CreateMake["create_config_make config.mk"]
    CreateMake --> CompilerVars["CC = gcc<br/>CXX = g++<br/>CFLAGS = ..."]
    CompilerVars --> HaveVars["HAVE_X = 1 or 0"]
    HaveVars --> FlagVars["X_CFLAGS = ...<br/>X_LIBS = ..."]
    FlagVars --> MakefileDefines["MAKEFILE_DEFINES"]
    MakefileDefines --> ConfigMk["config.mk"]
```

Sources: [qb/qb.make.sh:13](), [Makefile:11]()

## Integration with Build System

The generated files control both:
1. **Make-level decisions** (via `config.mk` included in `Makefile`): determines which objects to compile and libraries to link. [Makefile:11]()
2. **Preprocessor-level decisions** (via `config.h` included in `.c` files): enables/disables code paths. [Makefile.common:6-50]()

For example, `Makefile.common` uses `ifeq ($(HAVE_STACK_USAGE), 1)` to conditionally add compiler flags [Makefile.common:6-8](), and `griffin/griffin.c` uses `#if defined(HAVE_OPENGL) && defined(HAVE_ANGLE)` to define other `HAVE_` macros [griffin/griffin.c:41-51]().

Sources: [Makefile:11](), [Makefile.common:6-50](), [griffin/griffin.c:41-51]()

## Variable Naming Conventions

| Variable Pattern | Purpose | Example |
|-----------------|---------|---------|
| `HAVE_*` | Feature availability result | `HAVE_ZLIB=yes` [qb/config.params.sh:115]() |
| `USER_*` | User-provided override | `USER_ZLIB=no` [qb/qb.params.sh:114]() |
| `*_CFLAGS` | C compiler flags | `ZLIB_CFLAGS=-I/usr/include` [qb/qb.libs.sh:246]() |
| `*_LIBS` | Linker flags | `ZLIB_LIBS=-lz` [qb/qb.libs.sh:247]() |
| `C89_*` | C89 compatibility flag | `C89_FFMPEG=no` [qb/config.params.sh:62]() |
| `CXX_*` | C++ requirement flag | `CXX_WAYLAND=no` [qb/config.params.sh:109]() |

Sources: [qb/config.params.sh:1-213](), [qb/qb.libs.sh:396-420]()

## Helper Functions

The `qb/qb.init.sh` script provides core utilities:
- `die()`: Print error/warning and optionally exit. [qb/qb.init.sh:7-16]()
- `exists()`: Find executables in `$PATH`. [qb/qb.init.sh:18-51]()
- `match()`: Test if value matches list. [qb/qb.init.sh:53-67]()

Sources: [qb/qb.init.sh:1-72]()

---

# Page: Platform Detection and Compilation

# Platform Detection and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/webOS.yml
- .gitlab-ci.yml
- Makefile
- Makefile.common
- Makefile.ctr
- Makefile.ctr.salamander
- Makefile.dingux
- Makefile.dos
- Makefile.emscripten
- Makefile.griffin
- Makefile.lfx000
- Makefile.libnx
- Makefile.miyoo
- Makefile.msvc
- Makefile.ngc
- Makefile.openpandora
- Makefile.orbis
- Makefile.ps2.salamander
- Makefile.psl1ght
- Makefile.psl1ght.salamander
- Makefile.psp1
- Makefile.psp1.salamander
- Makefile.retrofw
- Makefile.rg350
- Makefile.rg350_odbeta
- Makefile.rs90
- Makefile.vita
- Makefile.vita.salamander
- Makefile.webos
- Makefile.wii
- Makefile.wii.salamander
- Makefile.wiiu
- Makefile.win
- configure
- dist-scripts/dist-cores.sh
- frontend/drivers/platform_emscripten.c
- griffin/griffin.c
- input/common/wayland_common_webos.c
- pkg/android/phoenix-common/jni/Android.mk
- pkg/emscripten/README.md
- pkg/msvc/RetroArch-360/RetroArch-360.vcxproj
- pkg/msvc/RetroArch-Xbox1/RetroArch-Xbox1.vcproj
- pkg/msvc/msvc-2003/RetroArch-msvc2003.vcproj
- pkg/msvc/msvc-2005/RetroArch-msvc2005.vcproj
- pkg/msvc/msvc-2008/RetroArch-msvc2008.vcproj
- pkg/msvc/msvc-2010/RetroArch-msvc2010.vcxproj
- pkg/msvc/msvc-2012/RetroArch-msvc2012.vcxproj
- pkg/msvc/msvc-2013/RetroArch-msvc2013.vcxproj
- pkg/msvc/msvc-2015/RetroArch-msvc2015.vcxproj
- pkg/msvc/msvc-2017/RetroArch-msvc2017.vcxproj
- pkg/msvc/msvc-2019/RetroArch-msvc2019.vcxproj
- pkg/msvc/msvc-2022/RetroArch-msvc2022.vcxproj
- pkg/msvc/msvc-6/RetroArch/RetroArch.dsp
- pkg/wii/meta.xml
- pkg/wiiu/meta.xml
- qb/config.comp.sh
- qb/config.libs.sh
- qb/config.moc.sh
- qb/config.params.sh
- qb/qb.comp.sh
- qb/qb.init.sh
- qb/qb.libs.sh
- qb/qb.make.sh
- qb/qb.moc.sh
- qb/qb.params.sh
- qb/qb.system.sh
- version.h

</details>



## Purpose and Scope

This page documents RetroArch's build system, specifically:
- How the system detects the operating system and target platform across diverse environments (Unix, Windows, and Consoles).
- The conditional compilation system using `HAVE_*` preprocessor macros.
- Griffin unified compilation units for optimized, single-unit builds.
- Platform-specific build infrastructures, including MSVC project files and specialized Makefiles for consoles (3DS, Switch, Vita, etc.).

## Overview

RetroArch supports an extensive range of platforms. For desktop environments (Linux, macOS, BSD), it uses a shell-based configure system (located in the `qb/` directory). For consoles and mobile platforms, it often relies on specialized Makefiles (e.g., `Makefile.ctr`, `Makefile.libnx`) or project files (MSVC for Windows/Xbox). The build system uses preprocessor macros to conditionally compile platform-specific code paths.

## Platform Detection and Build Orchestration

RetroArch employs different strategies for detection depending on the build environment.

### Desktop Unix and MinGW
The main entry point is the `configure` script, which orchestrates detection phases via scripts in the `qb/` directory.

```mermaid
graph TB
    Configure["configure"]
    
    Configure --> Init["qb/qb.init.sh<br/>Utility Functions"]
    Init --> Params["qb/qb.params.sh<br/>Parse Command-Line Args"]
    Params --> System["qb/qb.system.sh<br/>Detect OS & Architecture"]
    System --> Compiler["qb/qb.comp.sh<br/>Test C/C++ Compilers"]
    Compiler --> Libs["qb/qb.libs.sh<br/>Check Libraries & Features"]
    Libs --> Make["qb/qb.make.sh<br/>Generate config.mk & config.h"]
    
    Make --> ConfigMk["config.mk<br/>Makefile Variables"]
    Make --> ConfigH["config.h<br/>Preprocessor Defines"]
```

Sources: [qb/qb.libs.sh:1-134](), [qb/qb.params.sh:1-169]()

### Console and Cross-Platform Detection (Makefile.griffin)
For console ports and cross-platform builds using the Griffin strategy, `Makefile.griffin` performs manual detection based on `uname -s` and environment variables.

| Variable | Logic / Source | Resulting `platform` |
|----------|----------------|----------------------|
| `EMSCRIPTEN` | If not empty | `emscripten` |
| `uname -s` | Contains "Darwin" | `osx` |
| `uname -s` | Contains "MINGW" or "win" | `win` |
| `platform` | Default fallback | `unix` |

Sources: [Makefile.griffin:29-45](), [dist-scripts/dist-cores.sh:9-136]()

## Platform-Specific Build Systems

### Console Makefiles
Consoles utilize dedicated Makefiles that define platform-specific flags, toolchains (e.g., DevkitPro), and packaging steps.

*   **Nintendo 3DS (`Makefile.ctr`)**: Sets up the `arm-none-eabi-` toolchain, defines `ARM11` and `_3DS`, and manages the creation of `.3dsx`, `.3ds`, and `.cia` files using `bannertool` and `makerom` [Makefile.ctr:237-250](). It also includes specific object files for 3DS system functions like `ctr/ctr_system.o` and `ctr/ctr_memory.o` [Makefile.ctr:34-35]().
*   **Nintendo Switch (`Makefile.libnx`)**: Targets `armv8-a` (Cortex-A57), defines `__SWITCH__`, and links against `libnx` and specialized portlibs like `lEGL` and `lglapi` [Makefile.libnx:14-158]().
*   **PlayStation 2 (`Makefile.ps2`)**: Defines `PS2` and `RARCH_CONSOLE`, and includes specific object files for PS2 platform drivers like `frontend/drivers/platform_ps2.o` [Makefile.common:201-203]().
*   **Wii U (`Makefile.wiiu`)**: Defines `WIIU` and `__WUT__`, and includes object files for Wii U specific components like `wiiu/main.o` and `wiiu/system/memory.o` [Makefile.wiiu:40-41]().
*   **Emscripten (`Makefile.emscripten`)**: Defines `HAVE_EMSCRIPTEN` and sets up flags for WebAssembly compilation, including `EXPORTED_FUNCTIONS` and `EXPORTED_RUNTIME_METHODS` for JavaScript interoperability [Makefile.emscripten:40-148]().

Sources: [Makefile.ctr:1-250](), [Makefile.libnx:1-158](), [Makefile.common:201-203](), [Makefile.wiiu:1-245](), [Makefile.emscripten:1-223]()

### Windows and Xbox (MSVC)
RetroArch maintains project files for nearly every version of Visual Studio to support legacy Windows (98/XP) and modern platforms. These project files (`.vcproj`, `.vcxproj`) define compiler settings, preprocessor definitions, and linked libraries.

```mermaid
graph LR
    subgraph "MSVC Project Hierarchy"
        VS2003["pkg/msvc/msvc-2003/RetroArch-msvc2003.vcproj<br/>Target: Win32/98/XP"]
        VS2005["pkg/msvc/msvc-2005/RetroArch-msvc2005.vcproj<br/>Target: Win32"]
        VS2010["pkg/msvc/msvc-2010/RetroArch-msvc2010.vcxproj<br/>Target: Win32/x64"]
        VS2019["pkg/msvc/msvc-2019/RetroArch-msvc2019.vcxproj<br/>Target: Win32/x64/ARM/ARM64"]
    end

    VS2003 --> Defines2003["HAVE_D3D8, HAVE_OPENGL1"]
    VS2019 --> Defines2019["HAVE_VULKAN, HAVE_D3D11, HAVE_D3D12"]
```

The `.gitlab-ci.yml` also shows how MSVC builds are orchestrated, including setting up environment variables and using `rcedit` for icon manipulation [`.gitlab-ci.yml:96-128`]().

Sources: [pkg/msvc/msvc-2003/RetroArch-msvc2003.vcproj:24](), [pkg/msvc/msvc-2005/RetroArch-msvc2005.vcproj:45](), [pkg/msvc/msvc-2019/RetroArch-msvc2019.vcxproj:137-140](), [`.gitlab-ci.yml:96-128`]()

## Griffin Compilation Strategy

Griffin is a "Unity Build" or "Single Compilation Unit" strategy. Instead of compiling hundreds of small `.c` files into individual `.o` objects, the system compiles one or two massive files that `#include` all other source files. This strategy is often enabled for console platforms where build times and binary sizes are critical, or where toolchain limitations make traditional modular compilation less efficient.

### Griffin Architecture

```mermaid
graph TD
    subgraph "Griffin Build Process"
        A[Makefile.griffin] --> B{Platform-specific<br/>DEFINES}
        B --> C[griffin/griffin.c]
        B --> D[griffin/griffin_cpp.cpp]
        B --> E[griffin/griffin_glslang.cpp]
        
        C --> F[#include "../libretro-common/compat/compat_snprintf.c"]
        C --> G[#include "../verbosity.c"]
        C --> H[#include "../libretro-common/file/archive_file.c"]
        C --> I[#include "../runtime_file.c"]
        
        D --> J[#include "../ui/drivers/ui_qt.cpp"]
        D --> K[#include "../gfx/drivers/shader_vulkan.cpp"]
        
        E --> L[#include "../gfx/drivers/glslang/glslang.cpp"]
        
        F & G & H & I & J & K & L --> M[Single Object File<br/>(e.g., griffin.o, griffin_cpp.o)]
        M --> N[RetroArch Executable]
    end
```

The `griffin.c` file, for example, includes a vast array of source files from `libretro-common`, `compat`, `network`, `file`, `streams`, `encodings`, `features`, `memory`, and other core RetroArch components [griffin/griffin.c:71-201](). This effectively merges all these `.c` files into a single translation unit.

Sources: [griffin/griffin.c:71-201](), [Makefile.griffin:105-115](), [Makefile.ctr:54-78]()

### Benefits and Constraints
*   **Performance**: Drastically reduces linker overhead and allows the compiler to perform aggressive cross-file optimizations (Inlining, Constant Propagation) without LTO.
*   **Compatibility**: Used for console ports (Wii, GameCube, 3DS, Wii U) where toolchain overhead for many small files is high [dist-scripts/dist-cores.sh:73-82](), [Makefile.wiiu:110-134]().
*   **Conflict Handling**: Griffin requires careful management of `static` functions and global symbols to avoid collisions, as all code exists in the same translation unit scope. This is why some features like SSL might be incompatible with Griffin builds due to `static` flag conflicts [Makefile.ctr:70-71]().

## Conditional Compilation System

RetroArch uses `HAVE_*` preprocessor macros to toggle features and platform-specific logic.

### Macro Flow in Build Systems

1.  **Makefile Selection**: The platform Makefile (e.g., `Makefile.ctr`) sets a variable like `HAVE_CHEEVOS = 1` [Makefile.ctr:108]().
2.  **Define Injection**: This variable is converted into a compiler flag: `DEFINES += -DHAVE_CHEEVOS` [Makefile.ctr:58](). This is often handled by `Makefile.common` which processes `HAVE_*` variables and adds them to the `DEFINES` variable [Makefile.common:56-66]().
3.  **Source Filtering**: In `Makefile.common`, objects are added based on these flags:
    ```makefile
    ifeq ($(HAVE_RMP3), 1)
       DEFINES += -DHAVE_RMP3
       OBJ += $(LIBRETRO_COMM_DIR)/formats/mp3/rmp3.o
    endif
    ```
    [Makefile.common:235-238]()
4.  **Code Branching**: Inside C/C++ files, code is wrapped in `#ifdef HAVE_CHEEVOS`.

Sources: [Makefile.ctr:54-116](), [Makefile.common:56-66](), [Makefile.common:235-238]()

### Key Platform Macros

| Macro | Purpose |
|-------|---------|
| `RARCH_CONSOLE` | Enables console-specific optimizations/UI [Makefile.griffin:11]() |
| `RARCH_INTERNAL` | Indicates compilation of the frontend itself (vs. a core) [Makefile.ctr:192]() |
| `HAVE_GRIFFIN` | Enables the Griffin single-unit build path [Makefile.ctr:56]() |
| `HAVE_STATIC_DUMMY` | Used for platforms that link a "dummy" core statically [Makefile.libnx:141]() |
| `HAVE_MMAP_WIN32` | Enables Win32 memory mapping functions [griffin/griffin.c:57-65]() |
| `HAVE_COMPRESSION` | Always enabled in Griffin builds, uses built-in inflate/deflate [griffin/griffin.c:39]() |

Sources: [Makefile.ctr:192-193](), [Makefile.libnx:22](), [Makefile.griffin:11](), [griffin/griffin.c:39](), [griffin/griffin.c:57-65]()

## Summary of Compilation Units

| Platform | Build Tool | Primary Entry Point | Strategy |
|----------|------------|---------------------|----------|
| **Linux/macOS** | Make / Shell | `Makefile` | Standard (Modular) |
| **Windows** | MSVC | `.sln` / `.vcxproj` | Griffin (usually) |
| **3DS** | Make | `Makefile.ctr` | Modular or Griffin |
| **Switch** | Make | `Makefile.libnx` | Modular |
| **Wii/NGC** | Make | `Makefile.griffin` | Griffin |
| **Emscripten** | Make | `Makefile.emscripten` | Modular |

Sources: [dist-scripts/dist-cores.sh:144-152](), [Makefile.griffin:96-100](), [Makefile.libnx:14-18](), [Makefile.emscripten:1-223]()

---

# Page: Driver Architecture

# Driver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- audio/audio_driver.c
- audio/audio_driver.h
- command.c
- command.h
- config.def.keybinds.h
- content.h
- frontend/frontend_driver.c
- frontend/frontend_driver.h
- gfx/video_driver.c
- gfx/video_driver.h
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- libretro-common/audio/audio_mix.c
- libretro-common/audio/audio_mixer.c
- libretro-common/include/audio/audio_mix.h
- libretro-common/include/audio/audio_mixer.h
- libretro-common/include/retro_endianness.h
- runloop.c
- runloop.h
- tasks/task_audio_mixer.c
- tasks/task_content.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c
- tasks/task_translation.c

</details>



RetroArch uses a modular driver architecture to abstract hardware-specific details across many platforms. This page explains how the driver system is organized, how different drivers are implemented and registered, and how they interact with RetroArch's core systems and with one another.

RetroArch's architecture includes drivers for video output, audio processing, input handling, and other specialized functions. This modular approach allows RetroArch to support numerous platforms while maintaining a consistent interface for the application logic.

## Driver Types and Organization

RetroArch organizes drivers into several categories, each with an associated bitmask for initialization control. The driver types are defined in [driver.h:32-46]():

| Driver Type | Purpose | Interface Structure |
|------------|---------|-------------------|
| `DRIVER_AUDIO` | Audio output | `audio_driver_t` |
| `DRIVER_VIDEO` | Video rendering | `video_driver_t` |
| `DRIVER_INPUT` | Input polling | `input_driver_t` |
| `DRIVER_CAMERA` | Camera input | `camera_driver_t` |
| `DRIVER_LOCATION` | GPS/location | `location_driver_t` |
| `DRIVER_MENU` | UI rendering | `menu_ctx_driver_t` |
| `DRIVERS_VIDEO_INPUT` | Combined video+input | N/A |
| `DRIVER_BLUETOOTH` | Bluetooth devices | `bluetooth_driver_t` |
| `DRIVER_WIFI` | WiFi management | `wifi_driver_t` |
| `DRIVER_LED` | LED control | `led_driver_t` |
| `DRIVER_MIDI` | MIDI I/O | `midi_driver_t` |
| `DRIVER_MICROPHONE` | Microphone input | `microphone_driver_t` |

Each driver type has a corresponding bitmask (e.g., `DRIVER_AUDIO_MASK = 1 << DRIVER_AUDIO`) used in [driver.h:48-62]() to control batch initialization and cleanup operations.

Sources: [driver.h:32-62]()

## Driver Selection and Fallback Mechanism

RetroArch implements a robust driver selection and fallback system to ensure functionality across diverse hardware configurations.

### Driver Finding Process

Driver selection uses the `driver_find_index()` function defined in [driver.h:125-134](), which searches through driver arrays by comparing the identifier string. The search process involves looking up user preferences in the `settings_t` structure and iterating through available drivers until a match is found.

### Fallback Initialization

When the preferred driver fails, the system falls back to alternative implementations. This is common in video initialization where hardware context creation might fail for a specific API.

**Video Driver Fallback Flow**
```mermaid
graph TD
    Start["video_driver_find_driver"]
    Pref["Try user preference<br>from settings->arrays.video_driver"]
    Init["Call driver->init()"]
    Success{"Init<br>successful?"}
    Store["Store in video_st->current_video<br>video_st->data"]
    Next["Try next in<br>video_drivers[] array"]
    Null["Fall back to<br>video_null driver"]
    End["Driver ready"]
    
    Start --> Pref
    Pref --> Init
    Init --> Success
    Success -->|"Yes"| Store
    Success -->|"No"| Next
    Next --> Init
    Store --> End
    Next -->|"All failed"| Null
    Null --> End
```
Sources: [gfx/video_driver.c:101-102]()

### Null Driver Implementations

Each driver type provides a null implementation as the ultimate fallback. These provide no-op implementations that allow the runloop to continue without crashing when hardware support is missing.

| Driver Type | Null Implementation | Location |
|------------|-------------------|----------|
| Video | `video_null` | [gfx/video_driver.c:121-139]() |
| Audio | `audio_null` | [audio/audio_driver.c:134-149]() |
| Input | `input_null` | [input/input_driver.c:205-217]() |

Sources: [gfx/video_driver.c:121-139](), [input/input_driver.c:205-217](), [audio/audio_driver.c:134-149]()

### Driver Registration Arrays

Drivers are registered in compile-time arrays, with conditional compilation directives (`#ifdef HAVE_...`) controlling which drivers are available on each platform.

**Video Driver Array**
The `gfx_ctx_gl_drivers` array in [gfx/video_driver.c:141-219]() lists available OpenGL/GLES context drivers, ordered by priority. Similarly, other graphics APIs have their own arrays.

**Audio Driver Array**
The `audio_drivers` array in [audio/audio_driver.c:151-253]() lists available audio drivers, such as ALSA, WASAPI, and CoreAudio.

**Input Driver Array**
The `input_drivers` array in [input/input_driver.c:219-299]() lists available input drivers, including udev, dinput, and Android-specific implementations.

Sources: [gfx/video_driver.c:141-219](), [audio/audio_driver.c:151-253](), [input/input_driver.c:219-299]()

## Driver System Architecture

### High-Level Driver Organization

```mermaid
graph TD
    subgraph "RetroArch Core"
        Main["retroarch_main_init()<br>retroarch.h"]
        Runloop["runloop_iterate()<br>runloop.c"]
        Settings["settings_t<br>configuration.h"]
    end
    
    subgraph "Driver Management"
        InitDrivers["drivers_init()<br>driver.h"]
        UninitDrivers["driver_uninit()<br>driver.h"]
        FindDriver["driver_find_index()<br>driver.h"]
    end
    
    subgraph "Video Subsystem"
        VideoState["video_driver_state_t<br>gfx/video_driver.h"]
        CurrentVideoDriver["video_driver_t* current_video"]
        GraphicsContextDriver["gfx_ctx_driver_t* gfx_ctx"]
    end

    subgraph "Audio Subsystem"
        AudioState["audio_driver_state_t<br>audio/audio_driver.h"]
        CurrentAudioDriver["audio_driver_t* current_audio"]
    end

    subgraph "Input Subsystem"
        InputState["input_driver_state_t<br>input/input_driver.h"]
        CurrentInputDriver["input_driver_t* current_input"]
    end
    
    Main --> InitDrivers
    InitDrivers --> FindDriver
    FindDriver --> VideoState
    FindDriver --> AudioState
    FindDriver --> InputState
    Runloop --> CurrentVideoDriver
    Runloop --> CurrentAudioDriver
    Runloop --> CurrentInputDriver
    VideoState --> CurrentVideoDriver
    VideoState --> GraphicsContextDriver
```

Sources: [driver.h:125-168](), [retroarch.h](), [runloop.c](), [gfx/video_driver.h](), [audio/audio_driver.h](), [input/input_driver.h]()

## Driver Categories (Child Pages)

For detailed technical specifications of each driver subsystem, see the following pages:

### [Video Drivers](#4.1)
Covers the `video_driver_t` interface, post-processing filters, and the Post-Processing Shader (Slang/GLSL) pipeline. It details how the `gfx_ctx_driver_t` abstracts platform windowing (X11, Win32, Cocoa) from the rendering backend (Vulkan, GL, D3D).

### [Audio Drivers](#4.2)
Explains the `audio_driver_t` interface, sample conversion from the core's native format to the driver's requirements, and the resampling pipeline. Includes details on the threaded audio wrapper and platform backends like ALSA, WASAPI, and CoreAudio.

### [Input Drivers](#4.3)
Details the `input_driver_t` and `input_device_driver_t` (joypad) interfaces. Explains the polling mechanism, the RetroPad abstraction, and how autoconfig profiles are used to map physical buttons to logical IDs.

### [Input Remapping and Overlays](#4.4)
Explains the high-level input features built on top of the drivers, including the touchscreen overlay system and the core-specific input remapping system (`.rmp` files).

## Driver Context and State Management

Each driver type maintains a global state structure that holds the current driver instance and context data.

| Driver Type | State Structure | Location |
|------------|----------------|----------|
| Video | `video_driver_state_t` | [gfx/video_driver.h:776]() |
| Audio | `audio_driver_state_t` | [audio/audio_driver.h:170]() |
| Input | `input_driver_state_t` | [input/input_driver.h:177]() |

The `driver_lifetime_flags` parameter in `drivers_init()` and `driver_uninit()` controls special behavior during reinitialization. The `DRIVER_LIFETIME_RESET` flag [driver.h:94]() indicates that drivers are being reset rather than fully torn down, which is essential for preserving core-accessible handles during configuration changes.

Sources: [driver.h:74-95,149,167](), [gfx/video_driver.h:776](), [audio/audio_driver.h:170](), [input/input_driver.h:177]()

---

# Page: Video Drivers

# Video Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- command.c
- command.h
- config.def.keybinds.h
- content.h
- gfx/display_servers/dispserv_win32.c
- gfx/display_servers/dispserv_x11.c
- gfx/drivers/caca_gfx.c
- gfx/drivers/ctr_gfx.c
- gfx/drivers/dispmanx_gfx.c
- gfx/drivers/drm_gfx.c
- gfx/drivers/exynos_gfx.c
- gfx/drivers/fpga_gfx.c
- gfx/drivers/gdi_gfx.c
- gfx/drivers/gx_gfx.c
- gfx/drivers/network_gfx.c
- gfx/drivers/oga_gfx.c
- gfx/drivers/omap_gfx.c
- gfx/drivers/psp1_gfx.c
- gfx/drivers/sdl2_gfx.c
- gfx/drivers/sdl_gfx.c
- gfx/drivers/sixel_gfx.c
- gfx/drivers/sunxi_gfx.c
- gfx/drivers/vg.c
- gfx/drivers/vga_gfx.c
- gfx/drivers/xshm_gfx.c
- gfx/drivers/xvideo.c
- gfx/video_crt_switch.c
- gfx/video_crt_switch.h
- gfx/video_display_server.h
- gfx/video_driver.c
- gfx/video_driver.h
- gfx/video_thread_wrapper.c
- gfx/video_thread_wrapper.h
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- runloop.c
- runloop.h
- tasks/task_content.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c

</details>



This page documents the video driver subsystem in RetroArch, which is responsible for rendering content, menus, and overlays to the screen. The video driver architecture provides a clean abstraction layer over various graphics APIs, allowing RetroArch to support multiple rendering backends across different platforms.

## Architecture Overview

The video driver system uses a modular design with three key abstraction layers:

1.  **Video Driver Interface** (`video_driver_t`): Defines the API that all video driver implementations must support.
2.  **Graphics Context Drivers** (`gfx_ctx_driver_t`): Handle platform-specific window/surface creation and graphics API binding (WGL, EGL, Vulkan WSI).
3.  **Display Servers** (`video_display_server_t`): Manage OS-level display features like resolution switching, window decorations, and screen orientation.

### System Interaction Diagram

The following diagram illustrates how the core runloop interacts with the video drivers and display servers.

```mermaid
graph TD
    subgraph "Runloop & Control"
        R["runloop_iterate<br>(runloop.c)"] --> VDC["video_driver_frame<br>(video_driver.c)"]
        CMD["command_event<br>(command.c)"] --> VCTL["video_driver_ctl"]
    end
    
    subgraph "Driver Abstraction"
        VDC --> VD["video_driver_t<br>Backend Implementation"]
        VD --> VWRAP["video_thread_wrapper_t<br>(Optional Threading)"]
    end
    
    subgraph "Platform Integration"
        VD --> CTX["gfx_ctx_driver_t<br>(Context Management)"]
        VD --> DS["video_display_server_t<br>(OS Display Integration)"]
    end

    subgraph "Specific Entities"
        VD -.-> V_VK["video_vulkan"]
        VD -.-> V_GL["video_gl2"]
        CTX -.-> C_X11["gfx_ctx_x"]
        CTX -.-> C_WGL["gfx_ctx_wgl"]
        DS -.-> DS_X11["dispserv_x11"]
        DS -.-> DS_WIN["dispserv_win32"]
    end
```

Sources: [gfx/video_driver.c:343-469](), [runloop.c:1-200](), [command.c:74-101]().

## Video Driver Interface

All video drivers implement the `video_driver_t` structure. This interface abstracts the rendering lifecycle from the frontend.

```mermaid
classDiagram
    class video_driver_t {
        +init(video_info_t* video, input_driver_t** input, void** input_data) void*
        +frame(void* data, const void* frame, unsigned width, unsigned height, uint64_t frame_count, unsigned pitch, const char* msg, video_frame_info_t* video_info) bool
        +set_nonblock_state(void* data, bool toggle, bool adaptive_vsync_enabled, unsigned swap_interval) void
        +alive(void* data) bool
        +focus(void* data) bool
        +set_shader(void* data, enum rarch_shader_type type, const char* path) bool
        +free(void* data) void
        +ident const char*
        +poke_interface(void* data, const video_poke_interface_t** iface) void
    }
```

Key functions include:
*   `frame`: The primary entry point for pushing a new frame from the core to the display [gfx/video_driver.h:702-710]().
*   `poke_interface`: Provides a way to access driver-specific extensions (textures, HDR, HW render interfaces) [gfx/video_driver.h:772-773]().

Sources: [gfx/video_driver.h:693-774]().

## Threaded Video Wrapper

RetroArch implements a "threaded video" mode to decouple the core's execution from the GPU's command processing. This is handled by a wrapper that implements the `video_driver_t` interface and proxies calls to a background thread.

*   **Activation**: Controlled by `VIDEO_DRIVER_IS_THREADED_INTERNAL` macro [gfx/video_driver.h:74-78](). This macro checks if threading is enabled (`video_st->threaded`), if the context is not hardware-accelerated, and if the render context is not main-thread-only.
*   **Implementation**: Located in `video_thread_wrapper.c`. It uses a command queue to send rendering tasks to the driver thread.
*   **Latency**: While it improves performance/smoothness, it typically adds one frame of input latency.

Sources: [gfx/video_thread_wrapper.c:1-100](), [gfx/video_driver.h:74-78]().

## Display Servers and CRT Switching

The `video_display_server_t` interface handles OS-level display adjustments. A significant feature is **CRT SwitchRes**, which allows RetroArch to change the physical monitor resolution to match the original console's resolution (e.g., 240p).

### CRT Resolution Switching Flow

```mermaid
sequenceDiagram
    participant C as Core
    participant R as Runloop
    participant DS as dispserv_x11.c
    participant XR as XRandR (OS)

    C->>R: retro_set_geometry(width, height)
    R->>DS: video_display_server_set_resolution
    DS->>DS: Generate Modeline (pixel clock, hfp, vbp)
    DS->>XR: XRRCreateMode
    DS->>XR: XRRAddOutputMode
    DS->>XR: XRRSetCrtcConfig
    DS-->>R: Resolution Switched
```

The `dispserv_x11_t` structure holds state for X11 display server operations, including `crt_rrmode` for XRandR mode information and `flags` to track state like `DISPSERV_X11_FLAG_CRT_EN` [gfx/display_servers/dispserv_x11.c:51-64](). The `x11_display_server_set_resolution` function is responsible for generating modelines and applying them via XRandR [gfx/display_servers/dispserv_x11.c:93-223]().

Sources: [gfx/display_servers/dispserv_x11.c:93-223](), [gfx/video_crt_switch.c:1-50](), [gfx/display_servers/dispserv_x11.c:51-64]().

## Backend Implementation Summary

RetroArch supports a massive array of backends, ranging from modern 3D APIs to legacy console-specific hardware.

| API / Platform | Driver Identifier | Source File |
| :--- | :--- | :--- |
| **Vulkan** | `video_vulkan` | `gfx/drivers/vulkan.c` |
| **OpenGL (Core)** | `video_gl3` | `gfx/drivers/gl3.c` |
| **OpenGL (Legacy)** | `video_gl2` | `gfx/drivers/gl.c` |
| **Direct3D 11/12** | `video_d3d11`, `video_d3d12` | `gfx/drivers/d3d11.c`, `d3d12.c` |
| **Nintendo 3DS** | `video_ctr` | `gfx/drivers/ctr_gfx.c` |
| **PlayStation Vita** | `video_vita2d` | `gfx/drivers/vita2d_gfx.c` |
| **GDI (Windows)** | `video_gdi` | `gfx/drivers/gdi_gfx.c` |
| **VGA (DOS/PC)** | `video_vga` | `gfx/drivers/vga_gfx.c` |
| **SDL** | `video_sdl` | `gfx/drivers/sdl_gfx.c` |
| **SDL2** | `video_sdl2` | `gfx/drivers/sdl2_gfx.c` |
| **DRM/KMS** | `video_drm` | `gfx/drivers/drm_gfx.c` |
| **Dispmanx (Raspberry Pi)** | `video_dispmanx` | `gfx/drivers/dispmanx_gfx.c` |
| **Caca (ASCII Art)** | `video_caca` | `gfx/drivers/caca_gfx.c` |
| **Sixel (Terminal Graphics)** | `video_sixel` | `gfx/drivers/sixel_gfx.c` |
| **Network (Remote Framebuffer)** | `video_network` | `gfx/drivers/network_gfx.c` |
| **PSP1** | `video_psp1` | `gfx/drivers/psp1_gfx.c` |
| **Exynos (Samsung SoCs)** | `video_exynos` | `gfx/drivers/exynos_gfx.c` |
| **FPGA** | `video_fpga` | `gfx/drivers/fpga_gfx.c` |
| **OMAP (TI SoCs)** | `video_omap` | `gfx/drivers/omap_gfx.c` |
| **Sunxi (Allwinner SoCs)** | `video_sunxi` | `gfx/drivers/sunxi_gfx.c` |
| **XVideo** | `video_xvideo` | `gfx/drivers/xvideo.c` |
| **XShm** | `video_xshm` | `gfx/drivers/xshm_gfx.c` |
| **Odroid Go Advance** | `video_oga` | `gfx/drivers/oga_gfx.c` |
| **GX (Wii/GameCube)** | `video_gx` | `gfx/drivers/gx_gfx.c` |

Sources: [gfx/video_driver.c:343-469](), [gfx/drivers/ctr_gfx.c:117-207](), [gfx/drivers/gdi_gfx.c:1-50](), [gfx/drivers/sdl_gfx.c](), [gfx/drivers/sdl2_gfx.c](), [gfx/drivers/drm_gfx.c](), [gfx/drivers/dispmanx_gfx.c](), [gfx/drivers/caca_gfx.c](), [gfx/drivers/sixel_gfx.c](), [gfx/drivers/network_gfx.c](), [gfx/drivers/psp1_gfx.c](), [gfx/drivers/exynos_gfx.c](), [gfx/drivers/fpga_gfx.c](), [gfx/drivers/omap_gfx.c](), [gfx/drivers/sunxi_gfx.c](), [gfx/drivers/xvideo.c](), [gfx/drivers/xshm_gfx.c](), [gfx/drivers/oga_gfx.c](), [gfx/drivers/gx_gfx.c]().

## Graphics Context Management

The `gfx_ctx_driver_t` is the bridge between the Video Driver and the Windowing System. It handles the "boilerplate" of graphics:
*   **Context Creation**: `init` and `bind_api` [gfx/video_driver.h:506-512]().
*   **Buffer Swapping**: `swap_buffers` [gfx/video_driver.h:565-566]().
*   **Input Driver Association**: Many context drivers (like X11 or Wayland) also initialize their corresponding input drivers [gfx/video_driver.h:568-571]().

### Context Selection Logic
RetroArch maintains prioritized lists of contexts for each API. For example, the `gfx_ctx_gl_drivers` array lists various OpenGL context implementations, including `orbis_ctx`, `vita_ctx`, `gfx_ctx_ps3`, `switch_ctx`, `gfx_ctx_videocore`, `gfx_ctx_mali_fbdev`, `gfx_ctx_vivante_fbdev`, `gfx_ctx_opendingux_fbdev`, `gfx_ctx_sdl3_gl`, `gfx_ctx_wgl`, `gfx_ctx_uwp`, `gfx_ctx_wayland`, `gfx_ctx_x`, `gfx_ctx_x_egl`, `gfx_ctx_go2_drm`, `gfx_ctx_drm`, `gfx_ctx_android`, `gfx_ctx_qnx`, `gfx_ctx_cocoagl`, `gfx_ctx_sdl_gl`, `gfx_ctx_osmesa`, `gfx_ctx_emscripten`, and `gfx_ctx_emscripten_webgl` [gfx/video_driver.c:141-218]().

Sources: [gfx/video_driver.h:504-614](), [gfx/video_driver.c:141-218]().

## Video Driver State

The global video state is managed in `video_driver_state_t`.

```mermaid
classDiagram
    class video_driver_state_t {
        +video_driver_t* current_video
        +void* data
        +gfx_ctx_driver_t* current_video_context
        +video_display_server_t* display_server
        +uint32_t flags
        +float aspect_ratio
        +bool threaded
    }
```

The `flags` field (using `enum video_driver_state_flags`) tracks status like `VIDEO_FLAG_DEFERRED_VIDEO_CTX_DRIVER_SET_FLAGS`, `VIDEO_FLAG_WINDOW_TITLE_UPDATE`, `VIDEO_FLAG_WIDGETS_PAUSED`, `VIDEO_FLAG_WIDGETS_FASTMOTION`, `VIDEO_FLAG_WIDGETS_SLOWMOTION`, `VIDEO_FLAG_WIDGETS_REWINDING`, `VIDEO_FLAG_STARTED_FULLSCREEN`, `VIDEO_FLAG_USE_RGBA`, `VIDEO_FLAG_HDR_SUPPORT`, `VIDEO_FLAG_CACHE_CONTEXT`, `VIDEO_FLAG_ACTIVE`, `VIDEO_FLAG_STATE_OUT_RGB32`, `VIDEO_FLAG_CRT_SWITCHING_ACTIVE`, `VIDEO_FLAG_FORCE_FULLSCREEN`, `VIDEO_FLAG_IS_SWITCHING_DISPLAY_MODE`, `VIDEO_FLAG_SHADER_PRESETS_NEED_RELOAD`, `VIDEO_FLAG_CLI_SHADER_DISABLE`, `VIDEO_FLAG_RUNAHEAD_IS_ACTIVE`, `VIDEO_FLAG_HDR10_SUPPORT`, `VIDEO_FLAG_SCRGB_SUPPORT`, `VIDEO_FLAG_GPU_DEVICE_LOST`, and `VIDEO_FLAG_THREAD_WRAPPER_ACTIVE` [gfx/video_driver.h:86-129]().

Sources: [gfx/video_driver.h:776-880](), [gfx/video_driver.c:471](), [gfx/video_driver.h:86-129]().

---

# Page: Audio Drivers

# Audio Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/MSYS2.yml
- .github/workflows/Windows-ARM64.yml
- audio/audio_driver.c
- audio/audio_driver.h
- audio/common/mmdevice_common.c
- audio/common/mmdevice_common.h
- audio/common/mmdevice_common_inline.h
- audio/drivers/alsa.c
- audio/drivers/alsa_qsa.c
- audio/drivers/coreaudio.c
- audio/drivers/coreaudio3.m
- audio/drivers/ctr_csnd_audio.c
- audio/drivers/ctr_dsp_audio.c
- audio/drivers/dsound.c
- audio/drivers/gx_audio.c
- audio/drivers/jack.c
- audio/drivers/openal.c
- audio/drivers/opensl.c
- audio/drivers/oss.c
- audio/drivers/ps3_audio.c
- audio/drivers/psp_audio.c
- audio/drivers/pulse.c
- audio/drivers/roar.c
- audio/drivers/rsound.c
- audio/drivers/sdl_audio.c
- audio/drivers/wasapi.c
- audio/drivers/wiiu_audio.c
- audio/drivers/xaudio.c
- audio/drivers/xaudio.h
- audio/drivers/xaudio27.h
- audio/drivers/xaudio29.h
- audio/drivers_resampler/cc_resampler.c
- libretro-common/audio/audio_mix.c
- libretro-common/audio/audio_mixer.c
- libretro-common/audio/conversion/float_to_s16.c
- libretro-common/audio/conversion/s16_to_float.c
- libretro-common/audio/resampler/audio_resampler.c
- libretro-common/audio/resampler/drivers/nearest_resampler.c
- libretro-common/audio/resampler/drivers/sinc_resampler.c
- libretro-common/formats/audio_transfer.c
- libretro-common/formats/dds/rdds.c
- libretro-common/formats/flac/rflac.c
- libretro-common/formats/flac/rflac_internal.h
- libretro-common/formats/libchdr/libchdr_flac.c
- libretro-common/formats/mod/rmodtracker.c
- libretro-common/formats/mp3/rmp3.c
- libretro-common/formats/vorbis/rvorbis.c
- libretro-common/formats/wav/rwav.c
- libretro-common/include/audio/audio_mix.h
- libretro-common/include/audio/audio_mixer.h
- libretro-common/include/audio/audio_resampler.h
- libretro-common/include/audio/conversion/float_to_s16.h
- libretro-common/include/audio/conversion/s16_to_float.h
- libretro-common/include/formats/audio.h
- libretro-common/include/formats/rdds.h
- libretro-common/include/formats/rflac.h
- libretro-common/include/formats/rmodtracker.h
- libretro-common/include/formats/rmp3.h
- libretro-common/include/formats/rvorbis.h
- libretro-common/include/formats/rwav.h
- libretro-common/include/libchdr/flac.h
- libretro-common/include/math/float_minmax.h
- libretro-common/include/retro_endianness.h
- play_feature_delivery/play_feature_delivery.c
- tasks/task_audio_mixer.c
- tasks/task_translation.c

</details>



This page documents RetroArch's audio driver architecture, which provides a platform-abstraction layer for audio output. Audio drivers handle the actual playback of audio samples generated by libretro cores, applying resampling, DSP effects, and mixing before sending audio data to the operating system's audio subsystem.

For information about audio input (microphones), see the Microphone Driver documentation. For audio mixer functionality (sound effects, background music), see the AudioMixer subsystem within this page.

## Purpose and Scope

Audio drivers in RetroArch serve several critical functions:

- **Platform Abstraction**: Provide a unified interface for audio output across different operating systems and hardware.
- **Sample Processing**: Convert, resample, and process audio samples from cores before playback.
- **Timing Control**: Manage audio/video synchronization and support rate control for smooth emulation via dynamic resampler adjustments.
- **Threading**: Optionally run audio in a separate thread to reduce latency and improve performance.
- **Format Conversion**: Handle different sample formats (int16, float) and channel configurations.

The audio driver subsystem sits between the libretro core (which generates audio samples) and the platform's native audio API.

Sources: [audio/audio_driver.h:1-45](), [audio/audio_driver.c:1-80]()

## Audio Driver Interface

### Core Structure

All audio drivers in RetroArch implement the `audio_driver_t` interface, which defines the contract for audio output:

```mermaid
classDiagram
    class audio_driver_t {
        +init(device, rate, latency, block_frames, new_rate) void*
        +write(data, buf, size) ssize_t
        +stop(data) bool
        +start(data, is_shutdown) bool
        +alive(data) bool
        +set_nonblock_state(data, toggle) void
        +free(data) void
        +use_float(data) bool
        +ident const char*
        +device_list_new(data) void*
        +device_list_free(data, data2) void
        +write_avail(data) size_t
        +buffer_size(data) size_t
        +write_raw(data, samples, frames, input_rate, rate_adjust, volume) ssize_t
    }
    
    class audio_alsa {
        <<implements audio_driver_t>>
    }
    
    class audio_wasapi {
        <<implements audio_driver_t>>
    }
    
    class audio_coreaudio {
        <<implements audio_driver_t>>
    }
    
    audio_driver_t <|.. audio_alsa
    audio_driver_t <|.. audio_wasapi
    audio_driver_t <|.. audio_coreaudio
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `init` | Creates and initializes the audio driver with specified parameters. [audio/audio_driver.h:108-109]() |
| `write` | Writes interleaved audio samples (LRLRLR...) to the output buffer. [audio/audio_driver.h:136-136]() |
| `stop` | Pauses audio playback temporarily. [audio/audio_driver.h:152-152]() |
| `start` | Resumes audio playback from paused state. [audio/audio_driver.h:168-168]() |
| `alive` | Checks if the audio driver is currently running. [audio/audio_driver.h:179-179]() |
| `set_nonblock_state` | Enables/disables non-blocking writes for fast-forward. [audio/audio_driver.h:190-190]() |
| `free` | Deallocates driver resources. [audio/audio_driver.h:193-193]() |
| `use_float` | Reports whether driver accepts float samples (vs int16). [audio/audio_driver.h:196-196]() |
| `write_avail` | Returns available buffer space for writing. [audio/audio_driver.h:208-208]() |
| `write_raw` | Optional. Writes raw int16 samples with driver-side resampling. [audio/audio_driver.h:211-211]() |

Sources: [audio/audio_driver.h:102-211]()

### Available Audio Drivers

RetroArch includes platform-specific audio drivers selected at compile time:

```mermaid
graph TB
    subgraph "Linux Audio Drivers"
        ALSA["audio_alsa (alsa.c)"]
        ALSAThread["audio_alsathread (alsathread.c)"]
        Pulse["audio_pulse (pulse.c)"]
        PipeWire["audio_pipewire (pipewire.c)"]
        JACK["audio_jack (jack.c)"]
        TinyALSA["audio_tinyalsa (tinyalsa.c)"]
        OSS["audio_oss (oss.c)"]
        RSound["audio_rsound (rsound.c)"]
        AudioIO["audio_audioio (audioio.c)"]
    end
    
    subgraph "Windows Audio Drivers"
        WASAPI["audio_wasapi (wasapi.c)"]
        XAudio["audio_xa (xaudio.c)"]
        DSound["audio_dsound (dsound.c)"]
        ASIO["audio_asio (asio.c)"]
    end
    
    subgraph "macOS/iOS Audio Drivers"
        CoreAudio["audio_coreaudio (coreaudio.c)"]
        CoreAudio3["audio_coreaudio3 (coreaudio3.m)"]
    end
    
    subgraph "Cross-Platform Drivers"
        SDL["audio_sdl (sdl_audio.c)"]
        SDL3["audio_sdl3 (sdl_audio.c)"]
        OpenAL["audio_openal (openal.c)"]
        OpenSL["audio_opensl (opensl.c)"]
        Roar["audio_roar (roar.c)"]
    end
    
    subgraph "Console/Embedded Drivers"
        PS3["audio_ps3 (ps3_audio.c)"]
        PSP["audio_psp (psp_audio.c)"]
        PS2["audio_ps2 (ps2_audio.c)"]
        Orbis["audio_psp (orbis_audio.c)"]
        Vita["audio_psp (vita_audio.c)"]
        Switch["audio_switch (switch_audio.c)"]
        SwitchThread["audio_switch_thread (switch_audio.c)"]
        SwitchLibnxAudren["audio_switch_libnx_audren (switch_libnx_audren.c)"]
        SwitchLibnxAudrenThread["audio_switch_libnx_audren_thread (switch_libnx_audren.c)"]
        WiiU["audio_ax (wiiu_audio.c)"]
        CTRCSND["audio_ctr_csnd (ctr_csnd_audio.c)"]
        CTR DSP["audio_ctr_dsp (ctr_dsp_audio.c)"]
        CTR DSP Thread["audio_ctr_dsp_thread (ctr_dsp_audio.c)"]
        Xenon["audio_xenon360 (xenon_audio.c)"]
        Gekko["audio_gx (gx_audio.c)"]
    end
    
    subgraph "Web Drivers"
        RWebAudio["audio_rwebaudio (rwebaudio.c)"]
        AudioWorklet["audio_audioworklet (audioworklet.c)"]
    end

    subgraph "Special Purpose"
        Null["audio_null (audio_driver.c)"]
    end
```

**Driver Selection:**
Drivers are registered in the `audio_drivers[]` array. The system selects the best available driver at runtime based on the `audio_driver` configuration string. [audio/audio_driver.c:151-253]()

Sources: [audio/audio_driver.c:151-253]()

## Audio Driver State

### State Structure

The audio driver maintains a central state structure, `audio_driver_state_t`, which coordinates all audio operations:

```mermaid
graph TD
    subgraph "audio_driver_state_t (audio/audio_driver.h)"
        CurrentDriver["current_audio (audio_driver_t*)"]
        ContextData["context_audio_data (void*)"]
        
        subgraph "Processing Buffers"
            InputData["input_data (float*)"]
            OutputBuf["output_samples_buf (float*)"]
            ConvBuf["output_samples_conv_buf (int16_t*)"]
        end
        
        subgraph "Resampling"
            Resampler["resampler (retro_resampler_t*)"]
            ResamplerData["resampler_data (void*)"]
            SrcRatio["src_ratio_curr (double)"]
        end
        
        subgraph "DSP Processing"
            DSP["dsp (retro_dsp_filter_t*)"]
        end
        
        subgraph "Mixer"
            MixerStreams["mixer_streams[64] (audio_mixer_stream_t)"]
        end
    end
```

**Key State Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `current_audio` | `const audio_driver_t*` | Active audio driver implementation. [audio/audio_driver.h:230-230]() |
| `context_audio_data` | `void*` | Driver-specific context/state. [audio/audio_driver.h:231-231]() |
| `output_samples_buf` | `float*` | Scratch buffer for audio output processing. [audio/audio_driver.h:224-225]() |
| `resampler` | `const retro_resampler_t*` | Current resampler implementation. [audio/audio_driver.h:235-235]() |
| `src_ratio_curr` | `double` | Current resampling ratio used for A/V sync. [audio/audio_driver.h:214-214]() |

Sources: [audio/audio_driver.h:211-271]()

## Audio Processing Pipeline

### Sample Flow

Audio samples flow through multiple processing stages before reaching the hardware:

```mermaid
graph LR
    Core["Libretro Core"] --> Callback["audio_driver_sample_batch"]
    Callback --> S16toFloat["s16_to_float"]
    S16toFloat --> DSP["DSP Filter Chain"]
    DSP --> Resample["Resampler (sinc/nearest/CC)"]
    Resample --> Mixer["Audio Mixer (System Sounds)"]
    Mixer --> FloattoS16["float_to_s16"]
    FloattoS16 --> Write["driver->write()"]
```

**Implementation Details:**
- **Resampling**: Handles the conversion from core sample rate to driver sample rate. The `sinc` resampler is the high-quality default. [libretro-common/audio/resampler/drivers/sinc_resampler.c:73-90]()
- **Rate Adjustment**: RetroArch adjusts the `src_ratio_curr` dynamically to keep the driver's audio buffer at approximately 50% saturation. [audio/drivers/wasapi.c:19-22]()
- **SIMD Optimizations**: Critical paths like volume mixing and format conversion use SIMD (SSE/NEON). [libretro-common/audio/audio_mix.c:48-50](), [audio/audio_driver.c:98-109]()

Sources: [audio/audio_driver.c:33-50](), [libretro-common/audio/audio_mix.c:41-71]()

## Platform-Specific Drivers

### WASAPI (Windows)
The WASAPI driver (`audio_wasapi`) uses `IAudioClient` and `IAudioRenderClient`. It supports both Shared and Exclusive modes. Note that WASAPI does not implement `write_raw` because its internal resampling configuration is locked at initialization. [audio/drivers/wasapi.c:18-32]()

Sources: [audio/drivers/wasapi.c:18-32]()

### XAudio (Windows)
The XAudio driver (`audio_xa`) uses `IXAudio2` for audio output. It manages a ring buffer of `MAX_BUFFERS` (16) sub-buffers. The `xaudio2_write_available` function calculates the available space, taking into account the current staging sub-buffer. [audio/drivers/xaudio.c:59-77](), [audio/drivers/xaudio.c:199-205]()

Sources: [audio/drivers/xaudio.c:59-77](), [audio/drivers/xaudio.c:199-205]()

### CoreAudio (Apple)
The CoreAudio driver (`audio_coreaudio`) supports dynamic rate changes via `AudioConverterSetProperty`, allowing it to implement the `write_raw` fast path. It uses `AudioUnit` for output. [audio/drivers/wasapi.c:29-32](), [audio/drivers/coreaudio.c:60-74]()

Sources: [audio/drivers/wasapi.c:29-32](), [audio/drivers/coreaudio.c:60-74]()

### ALSA (Linux)
The ALSA driver (`audio_alsa`) is the standard for Linux. A threaded variant (`audio_alsathread`) is also available to improve performance on some systems. [audio/audio_driver.c:153-156]()

Sources: [audio/audio_driver.c:153-156]()

### Console Drivers (Wii U / PSP)
- **Wii U (`audio_ax`)**: Uses the `AX` library. It manages a circular buffer and handles underruns by stopping playback until the buffer fills. [audio/drivers/wiiu_audio.c:30-48]()
- **PSP/Vita (`audio_psp`)**: Uses `sceAudioOut` or `sceAudioSRC`. It employs a worker thread (`psp_audio_mainloop`) to handle the hardware output loop. [audio/drivers/psp_audio.c:44-64]()

Sources: [audio/drivers/wiiu_audio.c:29-55](), [audio/drivers/psp_audio.c:86-126]()

## Audio Mixer

The Audio Mixer allows RetroArch to play multiple sounds (e.g., menu music, notification sounds) simultaneously without core intervention.

```mermaid
graph TD
    subgraph "Audio Mixer (libretro-common/audio/audio_mixer.c)"
        Sound["audio_mixer_sound_t<br/>(WAV/OGG/MP3/FLAC/MOD/AAC/Opus)"]
        Voice["audio_mixer_voice_t<br/>(Active Instance)"]
        MixerMix["audio_mixer_mix()<br/>(The Mixing Loop)"]
    end
    
    Sound --> Voice
    Voice --> MixerMix
    MixerMix --> Output["Driver Output Buffer"]
```

**Key Components:**
- **Voices**: Up to 8 simultaneous voices (`AUDIO_MIXER_MAX_VOICES`). [libretro-common/audio/audio_mixer.c:103-103]()
- **Supported Formats**: WAV (rwav), OGG (rvorbis), MP3 (rmp3), FLAC (rflac), Opus (ropus), AAC (raac), and MOD/XM/S3M (rmodtracker). These are handled via the `audio_transfer` interface for streaming. [libretro-common/audio/audio_mixer.c:85-90](), [libretro-common/formats/audio_transfer.c:23-29]()
- **Resampling**: Each voice has its own resampler instance to match the system output rate. [libretro-common/audio/audio_mixer.c:170-172]()
- **Threading**: Under `HAVE_THREADS`, each voice carries a lock (`slock_lock`, `slock_unlock`) for thread-safe access. [libretro-common/audio/audio_mixer.c:95-101]()

Sources: [libretro-common/audio/audio_mixer.c:78-201](), [tasks/task_audio_mixer.c:99-129](), [libretro-common/formats/audio_transfer.c:23-29]()

## Resampler Backends

RetroArch supports several resampler backends, defined by the `retro_resampler_t` interface:

| Backend | Description | Quality |
|---------|-------------|---------|
| `sinc` | Windowed Sinc implementation with Kaiser/Lanczos windows. [libretro-common/audio/resampler/drivers/sinc_resampler.c:23-23]() | Highest |
| `nearest` | Nearest-neighbor interpolation. [audio/audio_driver.c:45-46]() | Lowest |
| `CC` | Catmull-Rom Spline interpolation. [audio/audio_driver.c:47-48]() | Medium |

The `sinc` resampler uses SIMD optimizations (SSE, AVX, NEON) for its convolution loops. [libretro-common/audio/resampler/drivers/sinc_resampler.c:124-125]()

Sources: [libretro-common/audio/resampler/drivers/sinc_resampler.c:1-90](), [libretro-common/include/audio/audio_resampler.h:1-50](), [audio/audio_driver.c:45-48]()

## Threading Model

RetroArch can run audio in a separate thread via the `audio_thread_wrapper`. This is essential for preventing audio crackling when the main loop (video/input) experiences jitter.

- **Wrapper**: The `audio_thread_t` wraps a standard `audio_driver_t`. [audio/audio_driver.c:62-63]()
- **Synchronization**: Uses `slock_t` and `scond_t` (portable mutexes and condition variables) to coordinate between the runloop and the audio hardware thread. [audio/drivers/dsound.c:34-36](), [audio/drivers/psp_audio.c:49-52]()

Sources: [audio/audio_driver.c:62-63](), [audio/drivers/psp_audio.c:86-126](), [audio/drivers/dsound.c:232-270]()

---

# Page: Input Drivers

# Input Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- input/connect/joypad_connection.c
- input/connect/joypad_connection.h
- input/drivers/android_input.c
- input/drivers/ctr_input.c
- input/drivers/dinput.c
- input/drivers/gx_input.c
- input/drivers/linuxraw_input.c
- input/drivers/ps2_input.c
- input/drivers/ps3_input.c
- input/drivers/ps4_input.c
- input/drivers/psp_input.c
- input/drivers/qnx_input.c
- input/drivers/rwebinput_input.c
- input/drivers/sdl_input.c
- input/drivers/switch_input.c
- input/drivers/udev_input.c
- input/drivers/uwp_input.c
- input/drivers/wayland_input.c
- input/drivers/winraw_input.c
- input/drivers/x11_input.c
- input/drivers/xdk_xinput_input.c
- input/drivers_hid/btstack_hid.c
- input/drivers_hid/iohidmanager_hid.c
- input/drivers_hid/libusb_hid.c
- input/drivers_hid/wiiu_hid.c
- input/drivers_hid/wiiusb_hid.c
- input/drivers_joypad/ctr_joypad.c
- input/drivers_joypad/dinput_joypad.c
- input/drivers_joypad/gx_joypad.c
- input/drivers_joypad/linuxraw_joypad.c
- input/drivers_joypad/mfi_joypad.m
- input/drivers_joypad/parport_joypad.c
- input/drivers_joypad/ps2_joypad.c
- input/drivers_joypad/ps3_joypad.c
- input/drivers_joypad/ps4_joypad.c
- input/drivers_joypad/psp_joypad.c
- input/drivers_joypad/qnx_joypad.c
- input/drivers_joypad/sdl_joypad.c
- input/drivers_joypad/switch_joypad.c
- input/drivers_joypad/udev_joypad.c
- input/drivers_joypad/wiiu/hidpad_driver.c
- input/drivers_joypad/wiiu/kpad_driver.c
- input/drivers_joypad/wiiu/pad_functions.c
- input/drivers_joypad/wiiu/wpad_driver.c
- input/drivers_joypad/wiiu_joypad.c
- input/drivers_joypad/xdk_joypad.c
- input/drivers_joypad/xinput_hybrid_joypad.c
- input/drivers_joypad/xinput_joypad.c
- input/include/hid_driver.h
- input/include/wiiu/hid.h
- input/include/wiiu/input.h
- input/include/xfree86_keycodes.h
- input/input_autodetect_builtin.c
- input/input_keymaps.c
- input/input_keymaps.h
- tasks/task_autodetect.c
- wiiu/main.c

</details>



## Purpose and Scope

Input Drivers provide the platform-specific implementations for polling and managing input devices in RetroArch. This page documents the input driver architecture, including the `input_driver_t` interface, joypad abstraction layer, input state management, and the device autoconfig system.

For information about input remapping and overlays, see [Input Remapping and Overlays](#4.4). For details on how input integrates with the main execution loop, see [Main Loop and Runloop](#2.1).

---

## Architecture Overview

RetroArch's input system operates on a two-tier driver architecture: a primary input driver for platform-specific device access (keyboard, mouse, sensors), and a joypad driver for gamepad abstraction. This separation allows input drivers to focus on OS-level events while delegating gamepad handling to specialized joypad drivers.

### Input System Context

```mermaid
graph TB
    subgraph "Core Execution Space"
        Runloop["runloop_iterate()"]
        InputPoll["input_poll_callback"]
        InputState["input_state_callback"]
    end
    
    subgraph "Input Driver Layer (Code Entities)"
        InputDriverSt["input_driver_state_t<br/>(Global State)"]
        CurrentDriver["current_driver<br/>(input_driver_t*)"]
        CurrentData["current_data<br/>(driver instance)"]
        PrimaryJoypad["primary_joypad<br/>(input_device_driver_t*)"]
        SecondaryJoypad["secondary_joypad<br/>(input_device_driver_t*)"]
    end
    
    subgraph "Platform Drivers"
        InputUdev["udev_input.c"]
        InputX["x11_input.c"]
        InputWayland["wayland_input.c"]
        InputWinraw["winraw_input.c"]
        InputDinput["dinput.c"]
        InputSDL["sdl_input.c"]
        InputAndroid["android_input.c"]
    end
    
    subgraph "Joypad Drivers"
        UdevJoypad["udev_joypad.c"]
        XInputJoypad["xinput_joypad.c"]
        DinputJoypad["dinput_joypad.c"]
        SDLJoypad["sdl_joypad.c"]
    end
    
    Runloop --> InputPoll
    InputPoll --> CurrentDriver
    Runloop --> InputState
    InputState --> CurrentDriver
    
    CurrentDriver --> InputDriverSt
    InputDriverSt --> CurrentData
    InputDriverSt --> PrimaryJoypad
    InputDriverSt --> SecondaryJoypad
    
    CurrentData --> InputUdev
    CurrentData --> InputX
    CurrentData --> InputWayland
    CurrentData --> InputWinraw
    CurrentData --> InputDinput
    CurrentData --> InputSDL
    CurrentData --> InputAndroid
    
    PrimaryJoypad --> UdevJoypad
    PrimaryJoypad --> XInputJoypad
    PrimaryJoypad --> DinputJoypad
    PrimaryJoypad --> SDLJoypad
```

**Sources:** [input/input_driver.h:398-500](), [input/input_driver.c:407-414](), [input/drivers/android_input.c:146-163](), [input/drivers/udev_input.c:242-260]()

---

## Input Driver Interface

The `input_driver_t` structure defines the contract that all input drivers must implement. Each platform provides its own implementation of this interface.

### Core Interface Methods

```mermaid
graph LR
    subgraph "input_driver_t Interface"
        Init["init()<br/>Initialize driver"]
        Poll["poll()<br/>Poll all devices"]
        InputState["input_state()<br/>Query device state"]
        Free["free()<br/>Cleanup resources"]
        SetSensor["set_sensor_state()<br/>Enable sensors"]
        GetSensor["get_sensor_input()<br/>Read sensor data"]
        GetCaps["get_capabilities()<br/>Query features"]
    end
    
    subgraph "Driver Lifecycle"
        DriverInit["drivers_init()"]
        FindDriver["input_driver_find_driver()"]
        DriverDeinit["uninit_input()"]
    end
    
    DriverInit --> FindDriver
    FindDriver --> Init
    Init --> Poll
    Poll --> InputState
    DriverDeinit --> Free
```

**Sources:** [input/input_driver.h:398-500](), [input/input_driver.c:2230-2400]()

### Input Driver Structure Definition

The interface is defined in [input/input_driver.h:398-500](). Major implementations include:

*   **udev**: Uses `epoll` or `kqueue` to monitor `/dev/input/` events for keyboards, mice, and touchscreens [input/drivers/udev_input.c:42-49]().
*   **Android**: Handles `AInputEvent` via Gingerbread or default polling mechanisms, managing multi-touch and sensors [input/drivers/android_input.c:172-182]().
*   **DirectInput**: Uses `IDirectInput8_CreateDevice` for keyboard and mouse access on Windows [input/drivers/dinput.c:149-173]().
*   **WinRaw**: Utilizes the Windows `GetRawInputDeviceList` and `WM_INPUT` messages for high-performance mouse and keyboard tracking [input/drivers/winraw_input.c:193-214]().

**Sources:** [input/input_driver.h:398-500](), [input/drivers/udev_input.c:42-49](), [input/drivers/android_input.c:172-182](), [input/drivers/dinput.c:149-173](), [input/drivers/winraw_input.c:193-214]()

---

## Joypad Driver Interface

Joypad drivers (`input_device_driver_t`) handle gamepad-specific functionality. This allows a single input driver to work with multiple joypad backends (e.g., `udev_input` using `udev_joypad`).

### Joypad Driver Interface Components

| Method | Purpose | Implementation Example |
|--------|---------|------------------------|
| `init` | Initialize joypad system | `udev_joypad_init` [input/drivers_joypad/udev_joypad.c:145-169]() |
| `query_pad` | Check if pad is connected | `xinput_joypad_query` [input/drivers_joypad/xinput_joypad.c:136-137]() |
| `button` | Check digital button state | `dinput_joypad_button` [input/drivers_joypad/dinput_joypad.c:186-193]() |
| `axis` | Read analog axis value | `psp_joypad_axis` [input/drivers_joypad/psp_joypad.c:186-191]() |
| `poll` | Update device states | `xinput_joypad_poll` [input/drivers_joypad/xinput_joypad.c:140-141]() |
| `set_rumble` | Control vibration | `udev_set_rumble_gain` [input/drivers_joypad/udev_joypad.c:172-199]() |

**Sources:** [input/input_driver.h:516-600](), [input/drivers_joypad/udev_joypad.c:72-111](), [input/drivers_joypad/xinput_joypad.c:111-137](), [input/drivers_joypad/udev_joypad.c:172-199](), [input/drivers_joypad/psp_joypad.c:186-191](), [input/drivers_joypad/dinput_joypad.c:186-193]()

---

## Device Autoconfig System

When a joypad is detected, RetroArch attempts to load an autoconfig file (`.cfg`) to map physical hardware buttons to the virtual RetroPad.

### Autoconfig Matching Logic

The system uses "affinity" scores to find the best configuration match in `task_autodetect.c`:
1.  **VID+PID Match**: High affinity (30 points) [tasks/task_autodetect.c:156-174]().
2.  **Device Name Match**: Medium affinity (20 points) [tasks/task_autodetect.c:176-185]().
3.  **Physical Port Match**: Adds 10 points for specific hardware locations [tasks/task_autodetect.c:187-201]().

```mermaid
graph TD
    Start["Device Plugged In"] --> GetMeta["Get VID, PID, Name"]
    GetMeta --> SearchFiles["Scan Autoconfig Dirs"]
    SearchFiles --> CalcAffinity["input_autoconfigure_tuple_affinity()"]
    CalcAffinity --> BestMatch{"Highest Affinity?"}
    BestMatch -->|Score > 0| ApplyConfig["Apply Button/Axis Binds"]
    BestMatch -->|Score = 0| Fallback["Use Default/Manual Binds"]
```

**Sources:** [tasks/task_autodetect.c:115-212](), [tasks/task_autodetect.c:217-220]()

---

## Input State Polling and Optimization

Input state is typically polled once per frame in the main runloop. To optimize performance, joypad drivers often cache the state of all buttons and axes during the `poll()` call.

### State Aggregation Pipeline

1.  **Poll Phase**: `input_driver_poll()` calls the active driver's `poll()` method.
2.  **Android Example**: `android_input_poll()` updates `android_key_state` arrays for all connected pads [input/drivers/android_input.c:95-104]().
3.  **DInput Example**: `dinput_poll()` calls `IDirectInputDevice8_GetDeviceState` to refresh the `kb_state` and mouse data [input/drivers/dinput.c:224-250]().
4.  **Query Phase**: When the core requests state via `input_state_cb`, the driver performs bitwise lookups or axis scaling.
    *   **Axis Scaling**: `udev_compute_axis` converts raw kernel values (min/max) to the libretro range (-32767 to 32767) [input/drivers_joypad/udev_joypad.c:124-134]().

**Sources:** [input/drivers/android_input.c:95-104](), [input/drivers/dinput.c:224-250](), [input/drivers_joypad/udev_joypad.c:124-134]()

---

## HID Subsystem

The HID (Human Interface Device) subsystem provides a standardized way to communicate with USB and Bluetooth peripherals across platforms like macOS, WiiU, and Linux.

### HID Driver Structure

Drivers like `iohidmanager_hid` (macOS) use `IOHIDManager` to track device lifecycle and reports.

```mermaid
graph TB
    subgraph "HID Entity Mapping"
        HIDManager["IOHIDManager (macOS API)"]
        HIDDriver["iohidmanager_hid.c"]
        Adapter["iohidmanager_hid_adapter"]
        Slot["joypad_connection_t"]
    end
    
    HIDManager -->|Device Callback| HIDDriver
    HIDDriver -->|Allocates| Adapter
    Adapter -->|Binds to| Slot
    Slot -->|Reports to| JoypadDriver["hid_joypad"]
```

**Sources:** [input/drivers_hid/iohidmanager_hid.c:41-49](), [input/drivers_hid/iohidmanager_hid.c:50-65](), [input/connect/joypad_connection.c:139-172]()

### Joypad Connection Management

The `joypad_connection.c` module manages the mapping between raw HID devices and RetroArch input ports. It maintains a `pad_map` of known Vendor/Product IDs for specialized controllers like the Sony DualShock 4 or Nintendo Wii U Pro Controller [input/connect/joypad_connection.c:28-110]().

**Sources:** [input/connect/joypad_connection.c:28-110](), [input/connect/joypad_connection.c:173-208]()

---

## Platform-Specific Implementation Details

### Linux (udev/x11)
*   **udev_input**: Handles keyboards, mice, and touchscreens. Includes sophisticated multi-touch tracking logic (e.g., `udev_touch_event_type`) [input/drivers/udev_input.c:188-195]().
*   **x11_input**: Uses `XInput2` for multi-mouse support and `XQueryKeymap` for keyboard state [input/drivers/x11_input.c:44-71]().

### Windows (dinput/winraw/xinput)
*   **dinput**: Standard legacy support for wide hardware compatibility [input/drivers/dinput.c:88-103]().
*   **winraw**: Bypasses the Windows message queue for mice to reduce latency [input/drivers/winraw_input.c:83-98]().
*   **xinput**: Specifically optimized for Xbox 360/One controllers, supporting separate triggers and the Guide button [input/drivers_joypad/xinput_joypad.c:17-24]().

### Mobile (Android/iOS)
*   **Android**: Maps Android `AKEYCODE` values to RetroKeys and handles sensor data (accelerometer/gyroscope) [input/drivers/android_input.c:106-112]().
*   **iOS/macOS**: Uses `iohidmanager_hid` for robust, deterministic button ID allocation [input/drivers_hid/iohidmanager_hid.c:121-132]().

**Sources:** [input/drivers/udev_input.c:188-195](), [input/drivers/x11_input.c:44-71](), [input/drivers/dinput.c:88-103](), [input/drivers/winraw_input.c:83-98](), [input/drivers_joypad/xinput_joypad.c:17-24](), [input/drivers/android_input.c:106-112](), [input/drivers_hid/iohidmanager_hid.c:121-132]()

---

# Page: Input Remapping and Overlays

# Input Remapping and Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- command.c
- command.h
- config.def.keybinds.h
- content.h
- gfx/video_driver.c
- gfx/video_driver.h
- input/drivers/android_input.c
- input/drivers/ctr_input.c
- input/drivers/dinput.c
- input/drivers/gx_input.c
- input/drivers/linuxraw_input.c
- input/drivers/ps3_input.c
- input/drivers/psp_input.c
- input/drivers/qnx_input.c
- input/drivers/rwebinput_input.c
- input/drivers/sdl_input.c
- input/drivers/udev_input.c
- input/drivers/wayland_input.c
- input/drivers/winraw_input.c
- input/drivers/x11_input.c
- input/drivers/xdk_xinput_input.c
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- runloop.c
- runloop.h
- tasks/task_content.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c

</details>



## Purpose and Scope

This document explains RetroArch's input remapping and overlay systems. Input remapping allows users to rebind controls at global, core, or game-specific levels without modifying core options. Overlays provide on-screen touch controls for devices without physical gamepads.

For information about the base input driver architecture and polling, see [Input Drivers](#4.3). For configuration management, see [Configuration System](#2.3).

---

## Input Remapping System

### Overview

The input remapping system translates physical input bindings to core-expected inputs, stored separately from the main configuration. This allows per-game or per-core control customization without affecting global settings.

**Remap Hierarchy (highest to lowest priority):**
1. Game-specific remap
2. Content directory remap  
3. Core-specific remap
4. Global bindings (from main config)

Sources: [runloop.h:107-112](), [input/input_driver.c:41-43]()

### Remap Levels and File Locations

```mermaid
graph TB
    subgraph "Remap Priority Chain"
        GameRemap["Game Remap<br/>content_name.rmp"]
        DirRemap["Content Dir Remap<br/>content_dir.rmp"]
        CoreRemap["Core Remap<br/>core_name.rmp"]
        GlobalBinds["Global Bindings<br/>retroarch.cfg"]
    end
    
    subgraph "Runtime Resolution"
        InputQuery["input_state() call"]
        CheckGame{"Game remap<br/>active?"}
        CheckDir{"Dir remap<br/>active?"}
        CheckCore{"Core remap<br/>active?"}
        UseGlobal["Use global bindings"]
        ApplyRemap["Apply remap translation"]
    end
    
    GameRemap --> CheckGame
    DirRemap --> CheckDir
    CoreRemap --> CheckCore
    GlobalBinds --> UseGlobal
    
    InputQuery --> CheckGame
    CheckGame -->|Yes| ApplyRemap
    CheckGame -->|No| CheckDir
    CheckDir -->|Yes| ApplyRemap
    CheckDir -->|No| CheckCore
    CheckCore -->|Yes| ApplyRemap
    CheckCore -->|No| UseGlobal
```

**Remap File Storage:**
- **Core remaps:** `config/remaps/[core_name]/[core_name].rmp`
- **Game remaps:** `config/remaps/[core_name]/[content_name].rmp`
- **Directory remaps:** `config/remaps/[core_name]/[content_dir_name].rmp`

Sources: [runloop.h:107-112](), [retroarch.c:152-153]()

### Remap File Format

Remap files use the same INI-style format as `retroarch.cfg`, but only contain input binding overrides.

**Key Remap Settings:**
| Setting Pattern | Description |
|----------------|-------------|
| `input_player[N]_[btn]` | Keyboard key binding for button |
| `input_player[N]_btn_[btn]` | Joypad button index |
| `input_player[N]_axis_[axis]` | Joypad axis binding |
| `input_player[N]_analog_dpad_mode` | Analog-to-dpad conversion mode |

Sources: [input/input_driver.c:134-160](), [config.def.keybinds.h:1-500]()

### Remap Loading and Activation

```mermaid
sequenceDiagram
    participant Content as Content Load
    participant Runloop as runloop_state_t
    participant RemapSys as Input Remapping
    participant InputDrv as input_driver_st
    
    Content->>Runloop: Content loaded
    Runloop->>RemapSys: input_remapping_load_file()
    
    RemapSys->>RemapSys: Check game-specific remap
    alt Game remap exists
        RemapSys->>RemapSys: Load [content].rmp
        RemapSys->>Runloop: Set RUNLOOP_FLAG_REMAPS_GAME_ACTIVE
    else No game remap
        RemapSys->>RemapSys: Check content dir remap
        alt Dir remap exists
            RemapSys->>RemapSys: Load [dir].rmp
            RemapSys->>Runloop: Set RUNLOOP_FLAG_REMAPS_CONTENT_DIR_ACTIVE
        else No dir remap
            RemapSys->>RemapSys: Check core remap
            alt Core remap exists
                RemapSys->>RemapSys: Load [core].rmp
                RemapSys->>Runloop: Set RUNLOOP_FLAG_REMAPS_CORE_ACTIVE
            end
        end
    end
    
    RemapSys->>InputDrv: Update input_config_binds[]
    RemapSys->>InputDrv: Set INP_FLAG_REMAPPING_CACHE_ACTIVE
```

**Remap Flags in `runloop_flags`:**
- `RUNLOOP_FLAG_REMAPS_CORE_ACTIVE` (1 << 12)
- `RUNLOOP_FLAG_REMAPS_GAME_ACTIVE` (1 << 13)
- `RUNLOOP_FLAG_REMAPS_CONTENT_DIR_ACTIVE` (1 << 14)

Sources: [runloop.h:111-114](), [input/input_driver.h:186-186]()

---

## Overlay System

### Overlay Purpose and Architecture

Overlays provide on-screen touchscreen controls by rendering transparent button/stick images and mapping touch coordinates to input events.

**Core Overlay Components:**

| Component | Code Entity | Description |
|-----------|------|-------------|
| Main State | `input_overlay_t` | Main overlay state structure [input/input_overlay.h:367-383]() |
| Overlay Config | `struct overlay` | Single overlay configuration [input/input_overlay.h:254-307]() |
| Descriptor | `struct overlay_desc` | Individual button/control descriptor [input/input_overlay.h:202-252]() |
| Loader Task | `overlay_loader_t` | Async overlay loading task state [tasks/task_overlay.c:41-60]() |

Sources: [input/input_overlay.h:1-400](), [tasks/task_overlay.c:41-60]()

### Overlay Types and Hitboxes

```mermaid
graph TB
    subgraph "Overlay Descriptor Types"
        DescType["overlay_desc.type"]
        
        TypeButtons["OVERLAY_TYPE_BUTTONS"]
        TypeAnalogL["OVERLAY_TYPE_ANALOG_LEFT"]
        TypeAnalogR["OVERLAY_TYPE_ANALOG_RIGHT"]
        TypeDpad["OVERLAY_TYPE_DPAD_AREA"]
        TypeAbxy["OVERLAY_TYPE_ABXY_AREA"]
        TypeKbd["OVERLAY_TYPE_KEYBOARD"]
    end
    
    subgraph "Hitbox Detection"
        HitBox["hitbox enum"]
        Radial["OVERLAY_HITBOX_RADIAL"]
        Rect["OVERLAY_HITBOX_RECT"]
    end
    
    DescType --> TypeButtons
    DescType --> TypeAnalogL
    DescType --> TypeAnalogR
    DescType --> TypeDpad
    
    Radial --> HitBox
    Rect --> HitBox
```

**Overlay Descriptor Structure:**
The `struct overlay_desc` contains the logic for hit detection and input mapping.
- `hitbox`: Defines the shape (Radial/Rect) [input/input_overlay.h:204-204]().
- `type`: Defines the logical control type (Analog/Button/Keyboard) [input/input_overlay.h:205-205]().
- `button_mask`: Libretro buttons to trigger [input/input_overlay.h:218-218]().

Sources: [input/input_overlay.h:202-252](), [tasks/task_overlay.c:119-217]()

### Overlay Loading Pipeline

The loading process is managed as a `retro_task_t` to avoid blocking the main thread during image decoding.

```mermaid
sequenceDiagram
    participant Task as task_overlay_load
    participant Loader as overlay_loader_t
    participant Config as config_file_t
    participant Images as Image Loader
    
    Task->>Loader: Initialize state machine
    Loader->>Config: config_file_new(overlay_path)
    Loader->>Loader: Set state to OVERLAY_STATUS_DEFERRED_LOADING_IMAGE
    
    loop For each image in config
        Loader->>Images: image_texture_load()
    end
    
    Loader->>Loader: task_overlay_load_desc()
    Note right of Loader: Populate hitboxes and masks
    
    Loader->>Task: OVERLAY_STATUS_DEFERRED_DONE
```

Sources: [tasks/task_overlay.c:54-55](), [tasks/task_overlay.c:108-167]()

### Eightway Area Configuration

Eightway areas (dpad/abxy) support diagonal input with configurable sensitivity using slope thresholds.

**Eightway Configuration Structure:**
Defined in `overlay_eightway_config_t` [input/input_overlay.h:185-200]().
- `up`, `down`, `left`, `right`: Cardinal button masks.
- `up_right`, `up_left`, `down_right`, `down_left`: Diagonal button masks.

Sources: [tasks/task_overlay.c:219-232](), [input/input_overlay.h:185-200]()

---

## Hotkey System

### Enable Hotkey Mechanism

RetroArch uses an "enable hotkey" button to prevent accidental activation of hotkeys during gameplay.

```mermaid
graph TB
    subgraph "Hotkey Processing"
        CheckEnable{"input_st->flags & INP_FLAG_BLOCK_HOTKEY"}
        CheckHotkey{"Is Hotkey ID pressed?"}
    end
    
    subgraph "Logic Flow"
        Poll["input_driver_poll()"]
        Process["command_event()"]
    end
    
    Poll --> CheckEnable
    CheckEnable -->|False| CheckHotkey
    CheckHotkey -->|True| Process
```

**Enable Hotkey Logic:**
The hotkey blocking mechanism is checked via `CHECK_INPUT_DRIVER_BLOCK_HOTKEY` [input/input_driver.c:123-132](). If the enable hotkey button is held, `INP_FLAG_BLOCK_LIBRETRO_INPUT` (1 << 4) is set to prevent the core from receiving these inputs [input/input_driver.h:183-183]().

Sources: [input/input_driver.c:112-132](), [input/input_driver.h:182-184]()

### Button Combo Detection

RetroArch supports button combinations (e.g., L3+R3) for triggering the menu.

**Combo Logic:**
- `HOLD_BTN_DELAY_SEC`: 2 seconds [input/input_driver.c:82-82]().
- Common combos: `RETRO_DEVICE_ID_JOYPAD_START` + `RETRO_DEVICE_ID_JOYPAD_SELECT`.

Sources: [input/input_driver.c:82-82](), [input/input_driver.c:134-160]()

---

## Integration and Data Flow

### Complete Input Processing Flow

```mermaid
graph TB
    subgraph "Input Aggregation"
        Driver["input_driver_t"]
        Overlay["input_overlay_t"]
        Remote["input_remote"]
    end
    
    subgraph "Translation"
        Remap["input_remapping.c"]
        Hotkey["command.c"]
    end
    
    subgraph "Output"
        Runloop["runloop_iterate()"]
        Core["retro_run()"]
    end
    
    Driver --> Remap
    Overlay --> Remap
    Remote --> Remap
    
    Remap --> Hotkey
    Hotkey --> Runloop
    Runloop --> Core
```

Sources: [input/input_driver.c:168-199](), [runloop.c:176-189](), [command.c:42-100]()

### Key Data Structures Reference

| Structure | File | Purpose |
|-----------|------|---------|
| `input_driver_t` | [input/input_driver.h:187-199]() | Interface for platform input drivers |
| `input_overlay_t` | [input/input_overlay.h:367-383]() | Runtime overlay state |
| `overlay_loader_t` | [tasks/task_overlay.c:41-60]() | State machine for async overlay loading |
| `retro_keybind_set` | [input/input_driver.c:164-165]() | Array of binds for all users |

Sources: [input/input_driver.h:187-199](), [input/input_overlay.h:367-383](), [tasks/task_overlay.c:41-60]()

---

# Page: Graphics Contexts and Rendering

# Graphics Contexts and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- command.c
- command.h
- config.def.keybinds.h
- content.h
- gfx/common/vulkan_common.c
- gfx/common/vulkan_common.h
- gfx/drivers/d3d10.c
- gfx/drivers/d3d11.c
- gfx/drivers/d3d12.c
- gfx/drivers/gl1.c
- gfx/drivers/gl2.c
- gfx/drivers/gl3.c
- gfx/drivers/gx2_gfx.c
- gfx/drivers/metal.m
- gfx/drivers/rsx_gfx.c
- gfx/drivers/switch_nx_gfx.c
- gfx/drivers/vulkan.c
- gfx/drivers_shader/glslang_util.c
- gfx/drivers_shader/glslang_util.h
- gfx/drivers_shader/shader_gl3.cpp
- gfx/drivers_shader/shader_gl3.h
- gfx/drivers_shader/shader_vulkan.cpp
- gfx/drivers_shader/shader_vulkan.h
- gfx/drivers_shader/slang_process.cpp
- gfx/drivers_shader/slang_process.h
- gfx/video_driver.c
- gfx/video_driver.h
- griffin/griffin_cpp.cpp
- griffin/griffin_glslang.cpp
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- runloop.c
- runloop.h
- tasks/task_content.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c

</details>



This page documents RetroArch's graphics context abstraction layer and rendering architecture. It covers the separation between graphics API backends (video drivers) and platform-specific context management, the initialization flow, and the frame rendering pipeline.

## Overview

RetroArch separates graphics functionality into two primary layers:

1.  **Video Drivers** (`video_driver_t`) - Implement graphics API-specific rendering (Vulkan, OpenGL, D3D, Metal).
2.  **Graphics Contexts** (`gfx_ctx_driver_t`) - Handle platform-specific window/surface creation and context management (WGL, GLX, EGL, etc.).

This separation allows RetroArch to support multiple graphics APIs across different platforms by combining any compatible video driver with any compatible graphics context driver.
Sources: [gfx/video_driver.h:511-781](), [gfx/video_driver.c:100-469]()

## Architecture Overview

The following diagram illustrates how the Libretro core's video output is routed through the driver and context layers to the platform-specific display server.

```mermaid
graph TB
    subgraph "Core Layer"
        Core["Libretro Core"]
        VideoCB["video_cb callback"]
    end
    
    subgraph "Driver Layer (video_driver_t)"
        VideoDriver["video_driver_t Interface"]
        VulkanDriver["video_vulkan"]
        GL2Driver["video_gl2"]
        GL1Driver["video_gl1"]
        D3D11Driver["video_d3d11"]
        MetalDriver["video_metal"]
    end
    
    subgraph "Context Layer (gfx_ctx_driver_t)"
        CtxDriver["gfx_ctx_driver_t Interface"]
        VulkanCtx["Vulkan Contexts"]
        GLCtx["OpenGL Contexts"]
    end
    
    subgraph "Platform Layer (Display Servers)"
        Win32["Win32 / WGL"]
        X11["X11 / GLX / EGL"]
        Wayland["Wayland / EGL"]
        Cocoa["Cocoa / Metal"]
        Android["Android / EGL"]
        DRM["DRM / KMS / EGL"]
    end
    
    Core --> VideoCB
    VideoCB --> VideoDriver
    VideoDriver --> VulkanDriver
    VideoDriver --> GL2Driver
    VideoDriver --> GL1Driver
    VideoDriver --> D3D11Driver
    VideoDriver --> MetalDriver
    
    VulkanDriver --> CtxDriver
    GL2Driver --> CtxDriver
    GL1Driver --> CtxDriver
    D3D11Driver --> CtxDriver
    MetalDriver --> CtxDriver
    
    CtxDriver --> VulkanCtx
    CtxDriver --> GLCtx
    
    VulkanCtx --> Win32
    VulkanCtx --> X11
    VulkanCtx --> Wayland
    VulkanCtx --> Android
    
    GLCtx --> Win32
    GLCtx --> X11
    GLCtx --> Wayland
    GLCtx --> Cocoa
    GLCtx --> Android
    GLCtx --> DRM
```

Sources: [gfx/video_driver.h:511-781](), [gfx/video_driver.c:344-469]()

## Graphics Context Interface

The `gfx_ctx_driver_t` structure defines the platform-specific graphics context interface. It is responsible for bridging the gap between a generic graphics API (like OpenGL) and the OS-specific windowing system.

```mermaid
graph LR
    subgraph "gfx_ctx_driver_t [gfx/video_driver.h]"
        Init["init()<br/>Create context"]
        BindAPI["bind_api()<br/>Bind GL/VK/etc"]
        SetVideoMode["set_video_mode()<br/>Create window"]
        SwapBuffers["swap_buffers()<br/>Present frame"]
        SwapInterval["swap_interval()<br/>Set vsync"]
        GetProcAddr["get_proc_address()<br/>Load functions"]
        CheckWindow["check_window()<br/>Handle events"]
        InputDriver["input_driver()<br/>Get input"]
    end
    
    Init --> BindAPI
    BindAPI --> SetVideoMode
    SetVideoMode --> SwapBuffers
    SwapInterval --> SwapBuffers
    GetProcAddr --> SwapBuffers
    CheckWindow --> SwapBuffers
    InputDriver --> CheckWindow
```

### Key Context Operations

| Function | Purpose | Returns |
|----------|---------|---------|
| `init` | Creates graphics context | Opaque context handle |
| `bind_api` | Binds graphics API (OpenGL, Vulkan, etc.) | Success boolean |
| `set_video_mode` | Creates window/surface at resolution | Success boolean |
| `swap_buffers` | Presents rendered frame to display | void |
| `swap_interval` | Sets vsync interval (0=off, 1=on, -1=adaptive) | void |
| `get_proc_address` | Loads graphics API function pointers | Function pointer |
| `check_window` | Processes window events, checks resize/quit | void |

Sources: [gfx/video_driver.h:511-621]()

## Video Driver Interface

The `video_driver_t` structure defines the graphics API-specific rendering interface. While the context handles the window, the driver handles the actual draw calls and GPU resource management.

### Available Video Drivers

The `video_drivers[]` array lists all available video drivers compiled into the binary:

| Driver | API | Platform Support |
|--------|-----|------------------|
| `video_vulkan` | Vulkan | Cross-platform (PC, Android, Switch) |
| `video_gl_core` | OpenGL 3.2+ Core | Desktop (PC) |
| `video_gl` | OpenGL / GLES | Cross-platform (PC, Mobile, Consoles) |
| `video_metal` | Metal | Apple (macOS, iOS, tvOS) |
| `video_d3d11` | Direct3D 11 | Windows, Xbox |
| `video_d3d12` | Direct3D 12 | Windows, Xbox |

Sources: [gfx/video_driver.c:344-469](), [gfx/video_driver.h:700-781]()

## Context Initialization Flow

The initialization process follows a strict sequence to ensure the window is ready before the rendering driver attempts to allocate GPU resources.

1.  **Context Selection**: `video_context_driver_init_first()` finds a compatible context for the platform.
2.  **Context Creation**: `gfx_ctx_driver_t::init()` creates the platform window handle.
3.  **API Binding**: `bind_api()` initializes the graphics API (e.g., `eglBindAPI` for EGL).
4.  **Driver Initialization**: `video_driver_t::init()` creates API-specific resources (Command buffers, descriptor sets).
5.  **Mode Setting**: `set_video_mode()` configures resolution, refresh rate, and fullscreen state.

Sources: [gfx/video_driver.c:904-936](), [gfx/video_driver.c:1272-1502]()

## OpenGL Context Management

OpenGL contexts are highly platform-specific and often rely on a common EGL layer for mobile and embedded platforms.

*   **EGL Common Layer**: Shared logic for EGL initialization, context creation, and surface management used by Android, Wayland, and DRM backends. See [gfx/common/egl_common.c:132-165]() for DLL loading and [gfx/common/egl_common.c:368-450]() for context initialization.
*   **WGL (Windows)**: Handles the bootstrap process for Windows, including extension loading for modern core profiles.
*   **Metal (Apple)**: Though a separate API, the Metal driver for Apple platforms follows a similar context management pattern within the Apple application lifecycle.

For details, see [OpenGL Context Management](#5.2).

Sources: [gfx/common/egl_common.c:1-150](), [gfx/common/egl_common.h:54-68]()

## Vulkan Graphics System

The Vulkan system requires explicit management of the Swapchain, WSI (Window System Integration) backends, and per-frame resource synchronization.

*   **WSI Backends**: Support for Win32, X11, Wayland, and Android surfaces.
*   **Mailbox Emulation**: RetroArch can emulate mailbox presentation to reduce input latency on platforms where native mailbox support is missing. This is handled by `vulkan_emulated_mailbox_acquire_next_image` and `vulkan_emulated_mailbox_acquire_next_image_blocking` [gfx/common/vulkan_common.c:198-224]().
*   **Resource Management**: Handles per-frame command buffers and semaphores to ensure the CPU doesn't overwrite data currently being read by the GPU.

For details, see [Vulkan Graphics System](#5.1).

Sources: [gfx/common/vulkan_common.c:452-1170](), [gfx/common/vulkan_common.h:324-366](), [gfx/common/vulkan_common.c:198-224]()

## Shader Systems

RetroArch features a robust shader pipeline that supports multiple formats (Slang, GLSL, HLSL) and complex multi-pass filter chains.

*   **Slang**: The modern standard using SPIR-V, supported by Vulkan, Metal, and D3D11/12.
*   **GLSL/HLSL**: Legacy support for OpenGL and D3D9/11 backends.
*   **Filter Chains**: Allows for sophisticated effects like CRT simulation, upscaling (Super-xBR), and color correction.

For details, see [Shader Systems](#5.3).

Sources: [gfx/video_defines.h:257-285]()

## Font Rendering

RetroArch supports multiple font backends to render the On-Screen Display (OSD) and menu text.

*   **Raster Fonts**: API-specific implementations (e.g., `vulkan_raster_font`, `gl2_raster_font`) that render glyphs from a texture atlas.
*   **Renderer Drivers**: High-level drivers like FreeType, CoreText, or STB Unicode for generating glyph bitmaps.

```mermaid
graph TB
    subgraph "Font Renderer Drivers [gfx/font_driver.c]"
        FT["freetype_font_renderer"]
        CT["coretext_font_renderer"]
        STB["stb_unicode_font_renderer"]
        BM["bitmap_font_renderer"]
    end
    
    subgraph "API Rasterizers"
        VKR["vulkan_raster_font"]
        GLR["gl2_raster_font"]
        D3DR["d3d11_font"]
    end
    
    FT --> VKR
    STB --> GLR
    BM --> D3DR
```

Sources: [gfx/font_driver.c:31-75](), [gfx/font_driver.h:32-48]()

---

# Page: Vulkan Graphics System

# Vulkan Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gfx/common/d3dcompiler_common.c
- gfx/common/d3dcompiler_common.h
- gfx/common/dxgi_common.c
- gfx/common/dxgi_common.h
- gfx/common/vulkan_common.c
- gfx/common/vulkan_common.h
- gfx/drivers/d3d10.c
- gfx/drivers/d3d11.c
- gfx/drivers/d3d12.c
- gfx/drivers/gl1.c
- gfx/drivers/gl2.c
- gfx/drivers/gl3.c
- gfx/drivers/gx2_gfx.c
- gfx/drivers/metal.m
- gfx/drivers/rsx_gfx.c
- gfx/drivers/switch_nx_gfx.c
- gfx/drivers/vulkan.c
- gfx/drivers_shader/glslang_util.c
- gfx/drivers_shader/glslang_util.h
- gfx/drivers_shader/shader_gl3.cpp
- gfx/drivers_shader/shader_gl3.h
- gfx/drivers_shader/shader_vulkan.cpp
- gfx/drivers_shader/shader_vulkan.h
- gfx/drivers_shader/slang_process.cpp
- gfx/drivers_shader/slang_process.h
- griffin/griffin_cpp.cpp
- griffin/griffin_glslang.cpp

</details>



## Purpose and Scope

This document describes RetroArch's Vulkan graphics backend implementation, which provides modern GPU-accelerated rendering using the Vulkan API. The system handles Vulkan context initialization, device management, swapchain operations, memory management, and shader processing through the Slang filter chain system.

The Vulkan driver is designed for high performance and low overhead, implementing a modern rendering pipeline with explicit resource management and per-frame synchronization.

## System Architecture

The Vulkan graphics system is organized into several key subsystems spanning driver logic, common Vulkan utilities, and shader processing.

### Component Overview

Title: Vulkan Graphics System Architecture
```mermaid
graph TB
    subgraph "Vulkan Driver (gfx/drivers/vulkan.c)"
        VKDriver["vk_t<br/>Main Driver State"]
        VKFrame["vulkan_gfx_frame()<br/>Frame Processing"]
        VKInit["vulkan_gfx_init()<br/>Driver Initialization"]
    end
    
    subgraph "Context Management (gfx/common/vulkan_common.c)"
        VKContext["vulkan_context_t<br/>Device Context"]
        VKContextInit["vulkan_context_init()<br/>Instance/Device Setup"]
        VKSwapchain["vulkan_create_swapchain()<br/>Swapchain Management"]
        VKAcquire["vulkan_acquire_next_image()<br/>Image Acquisition"]
    end
    
    subgraph "Shader System (shader_vulkan.cpp)"
        FilterChain["vulkan_filter_chain_t<br/>Shader Chain"]
        VKPass["Pass<br/>Single Shader Pass"]
        FB["Framebuffer<br/>Render Targets"]
    end
    
    subgraph "Memory Management"
        BufferChain["vk_buffer_chain<br/>Dynamic Buffers"]
        DescManager["vk_descriptor_manager<br/>Descriptor Sets"]
        VKTexture["vk_texture<br/>Texture Resources"]
    end
    
    subgraph "Mailbox Emulation"
        Mailbox["vulkan_emulated_mailbox<br/>Thread Structure"]
        MailboxLoop["vulkan_emulated_mailbox_loop()<br/>Worker Thread"]
    end
    
    VKDriver --> VKContext
    VKDriver --> FilterChain
    VKDriver --> BufferChain
    
    VKInit --> VKContextInit
    VKFrame --> VKAcquire
    VKFrame --> FilterChain
    
    VKContextInit --> Mailbox
    Mailbox --> MailboxLoop
    
    FilterChain --> VKPass
    VKPass --> FB
    VKPass --> DescManager
```
Sources: [gfx/drivers/vulkan.c:224-315](), [gfx/common/vulkan_common.c:191-258](), [gfx/common/vulkan_common.h:149-185]()

### Key Data Structures

The main driver state is held in the `vk_t` structure:

| Structure Member | Type | Purpose |
|-----------------|------|---------|
| `context` | `vulkan_context_t*` | Vulkan device context and WSI state |
| `filter_chain` | `vulkan_filter_chain_t*` | Active shader filter chain |
| `chain` | `struct vk_per_frame*` | Resources for each frame in flight |
| `backbuffer` | `struct vk_image*` | Swapchain images and framebuffers |
| `staging` | `struct vk_texture` | Staging area for CPU-to-GPU transfers |

Sources: [gfx/drivers/vulkan.c:224-315](), [gfx/drivers/vulkan.c:188-198]()

## Context Initialization

### Instance and Device Creation

Initialization occurs in `vulkan_context_init()` [gfx/common/vulkan_common.c:688-844](), which orchestrates instance creation, physical device selection, and logical device setup.

Title: Vulkan Context Initialization Flow
```mermaid
sequenceDiagram
    participant Driver as vulkan_gfx_init
    participant Common as vulkan_context_init
    participant Instance as Instance Wrapper
    participant GPU as GPU Selection
    participant Device as Logical Device
    
    Driver->>Common: Request Context
    Common->>Instance: vulkan_context_create_instance_wrapper()
    Instance->>Instance: Load VK_KHR_surface
    Instance-->>Common: VkInstance
    
    Common->>GPU: vulkan_context_init_gpu()
    GPU->>GPU: vkEnumeratePhysicalDevices()
    GPU-->>Common: VkPhysicalDevice
    
    Common->>Device: vulkan_context_init_device()
    Device->>Device: Find Graphics Queue Family
    Device->>Device: Enable VK_KHR_swapchain
    Device->>Device: vkCreateDevice()
    Device-->>Common: VkDevice & VkQueue
```
Sources: [gfx/common/vulkan_common.c:452-521](), [gfx/common/vulkan_common.c:688-844](), [gfx/common/vulkan_common.c:856-970]()

### GPU Selection
The system supports multiple GPUs and allows selection via `vulkan_context_init_gpu()` [gfx/common/vulkan_common.c:452-521](). It queries properties for all available physical devices and selects based on the `vulkan_gpu_index` setting.

Sources: [gfx/common/vulkan_common.c:452-521]()

## Swapchain Management

### Swapchain Creation
Swapchain creation in `vulkan_create_swapchain()` [gfx/common/vulkan_common.c:1520-1899]() handles WSI (Window System Integration) complexity:
1. **Surface Formats**: Prefers `VK_FORMAT_B8G8R8A8_UNORM` or `VK_FORMAT_R8G8B8A8_UNORM`.
2. **Present Modes**: Prefers `VK_PRESENT_MODE_MAILBOX_KHR` for low latency, falling back to `FIFO`.
3. **HDR Support**: If `VULKAN_HDR_SWAPCHAIN` is defined [gfx/drivers/vulkan.c:146]() and supported, it attempts to use `VK_COLOR_SPACE_EXTENDED_SRGB_LINEAR_EXT` or `VK_COLOR_SPACE_HDR10_ST2084_EXT`.

Sources: [gfx/common/vulkan_common.c:1520-1899](), [gfx/drivers/vulkan.c:146]()

### Mailbox Emulation
On platforms like Windows and Apple (macOS/iOS), native mailbox present mode is often unavailable or buggy. RetroArch implements `vulkan_emulated_mailbox` [gfx/common/vulkan_common.c:175]() to simulate this behavior using a dedicated worker thread. The worker thread's main loop is `vulkan_emulated_mailbox_loop()` [gfx/common/vulkan_common.c:260-309]().

Title: Mailbox Emulation Threading
```mermaid
graph LR
    subgraph "Main Thread"
        Acquire["vulkan_emulated_mailbox_acquire_next_image_blocking()"]
    end
    
    subgraph "Worker Thread"
        Loop["vulkan_emulated_mailbox_loop()"]
        VKAcquire["vkAcquireNextImageKHR()"]
    end
    
    Acquire -- "Signal REQUEST_ACQUIRE" --> Loop
    Loop -- "Execute Blocking Call" --> VKAcquire
    VKAcquire -- "Acquired Index" --> Loop
    Loop -- "Signal ACQUIRED" --> Acquire
```
Sources: [gfx/common/vulkan_common.c:135-189](), [gfx/common/vulkan_common.c:191-258](), [gfx/common/vulkan_common.c:260-309]()

## Buffer and Texture Handling

### Memory Types and Textures
Textures are managed via `vk_texture` [gfx/drivers/vulkan.c:203]() and categorized by `vk_texture_type` [gfx/common/vulkan_common.h:123]():
- `VULKAN_TEXTURE_STREAMED`: Linear texture for frequent CPU updates.
- `VULKAN_TEXTURE_STAGING`: Temporary buffer for uploading to optimal textures.
- `VULKAN_TEXTURE_DYNAMIC`: Optimally tiled texture updated via staging.
- `VULKAN_TEXTURE_READBACK`: Used for GPU-to-CPU transfers (e.g., screenshots).

Sources: [gfx/common/vulkan_common.h:123-142](), [gfx/drivers/vulkan.c:203]()

### Dynamic Buffer Management
The `vk_buffer_chain` [gfx/common/vulkan_common.h:383]() provides a ring-buffer mechanism for dynamic VBO and UBO data. This avoids frequent allocations by sub-allocating from large `VkBuffer` blocks.

Sources: [gfx/common/vulkan_common.h:383](), [gfx/drivers/vulkan.c:192-193]()

## Shader System and Filter Chain

The Vulkan driver uses the Slang shader system, implemented in `shader_vulkan.cpp` [gfx/drivers_shader/shader_vulkan.cpp]().

### Filter Chain Execution
The `vulkan_filter_chain_t` [gfx/drivers_shader/shader_vulkan.h:100]() manages multiple shader passes. Each `Pass` contains its own pipeline, descriptor sets, and framebuffers. The `vulkan_initialize_render_pass()` function [gfx/drivers_shader/shader_vulkan.cpp:73-119]() sets up the render pass for a single pass.

Title: Shader Pass Data Flow
```mermaid
graph TD
    Input["Input Texture<br/>(Core Frame)"]
    subgraph "vulkan_filter_chain_t"
        Pass0["Pass 0<br/>VkPipeline"]
        Pass1["Pass 1<br/>VkPipeline"]
        FB0["Framebuffer 0"]
        FB1["Framebuffer 1"]
    end
    Output["Swapchain Image"]
    
    Input --> Pass0
    Pass0 --> FB0
    FB0 --> Pass1
    Pass1 --> FB1
    FB1 --> Output
```
Sources: [gfx/drivers_shader/shader_vulkan.cpp:383-475](), [gfx/drivers_shader/shader_vulkan.cpp:1734-1903](), [gfx/drivers_shader/shader_vulkan.cpp:73-119](), [gfx/drivers_shader/shader_vulkan.h:100]()

### Descriptor Management
Descriptors are managed per-frame to ensure that the GPU is not reading a descriptor set that the CPU is currently modifying. The `vk_descriptor_manager` [gfx/common/vulkan_common.h:383]() handles the allocation and rotation of `VkDescriptorSet` from pools. The `VULKAN_PASS_SET_TEXTURE_BATCHED` macro [gfx/drivers_shader/shader_vulkan.cpp:49-69]() is used to batch texture descriptor writes.

Sources: [gfx/drivers_shader/shader_vulkan.cpp:40-69](), [gfx/common/vulkan_common.h:383]()

## Parity with D3D11/D3D12
The Vulkan driver shares design philosophies with the D3D11 and D3D12 backends in RetroArch:
- **HDR Swapchain**: Like `d3d11.c` [gfx/drivers/d3d11.c:104]() and `d3d12.c` [gfx/drivers/d3d12.c:113](), Vulkan supports high dynamic range output with configurable nits and color spaces. The `VULKAN_HDR_SWAPCHAIN` macro [gfx/drivers/vulkan.c:146]() enables this feature.
- **Resource Barriers**: Similar to D3D12's `D3D12_RESOURCE_TRANSITION` macro [gfx/drivers/d3d12.c:88-98](), Vulkan uses `VkImageMemoryBarrier` for layout transitions (e.g., `VULKAN_IMAGE_LAYOUT_TRANSITION` macro [gfx/common/vulkan_common.h:69-70]()).
- **Waitable Swapchains**: Vulkan's mailbox emulation [gfx/common/vulkan_common.c:175]() serves a similar purpose to D3D's waitable swapchain objects for latency reduction, as indicated by `D3D11_ST_FLAG_WAITABLE_SWAPCHAINS` [gfx/drivers/d3d11.c:93]() and `D3D12_ST_FLAG_WAITABLE_SWAPCHAINS` [gfx/drivers/d3d12.c:115]().

Sources: [gfx/drivers/d3d11.c:90-110](), [gfx/drivers/d3d12.c:86-96](), [gfx/common/vulkan_common.h:49-70](), [gfx/drivers/vulkan.c:146](), [gfx/drivers/d3d12.c:88-98](), [gfx/common/vulkan_common.h:69-70](), [gfx/common/vulkan_common.c:175](), [gfx/drivers/d3d11.c:93](), [gfx/drivers/d3d12.c:115]()

---

# Page: OpenGL Context Management

# OpenGL Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- gfx/common/d3d9_common.c
- gfx/common/d3d9_common.h
- gfx/common/d3d_common.c
- gfx/common/d3d_common.h
- gfx/common/gl_common.c
- gfx/common/gl_common.h
- gfx/common/wayland/generate_wayland_protos.sh
- gfx/common/wayland_common.c
- gfx/common/wayland_common.h
- gfx/common/win32_common.c
- gfx/common/win32_common.h
- gfx/common/x11_common.c
- gfx/common/x11_common.h
- gfx/drivers/d3d8.c
- gfx/drivers/d3d9cg.c
- gfx/drivers/d3d9hlsl.c
- gfx/drivers_context/android_ctx.c
- gfx/drivers_context/drm_ctx.c
- gfx/drivers_context/emscriptenegl_ctx.c
- gfx/drivers_context/khr_display_ctx.c
- gfx/drivers_context/mali_fbdev_ctx.c
- gfx/drivers_context/opendingux_fbdev_ctx.c
- gfx/drivers_context/osmesa_ctx.c
- gfx/drivers_context/ps3_ctx.c
- gfx/drivers_context/qnx_ctx.c
- gfx/drivers_context/sdl_gl_ctx.c
- gfx/drivers_context/vc_egl_ctx.c
- gfx/drivers_context/vivante_fbdev_ctx.c
- gfx/drivers_context/w_vk_ctx.c
- gfx/drivers_context/wayland_ctx.c
- gfx/drivers_context/wayland_vk_ctx.c
- gfx/drivers_context/wgl_ctx.c
- gfx/drivers_context/x_ctx.c
- gfx/drivers_context/x_vk_ctx.c
- gfx/drivers_context/xegl_ctx.c
- gfx/drivers_shader/shader_gl_cg.c
- gfx/drivers_shader/shader_glsl.c
- input/common/wayland_common.c
- input/common/wayland_common.h
- ui/drivers/ui_win32.c
- ui/drivers/ui_win32.h
- ui/ui_companion_driver.c
- ui/ui_companion_driver.h

</details>



This page documents RetroArch's OpenGL context management system, which provides platform-abstraction for creating and managing OpenGL/OpenGL ES rendering contexts across different operating systems and windowing systems. This includes context creation, API binding, swap buffer control, and window management.

For information about the Vulkan graphics system, see [5.1](). For shader system details, see [5.3](). For overall video driver architecture, see [4.1]().

## Overview

RetroArch abstracts OpenGL context creation and management through the `gfx_ctx_driver_t` interface, allowing the same video driver code to work across Windows (WGL), Linux (X11/Wayland/KMS), macOS/iOS (Cocoa), Android, and other platforms. The context driver handles platform-specific windowing system integration, OpenGL version negotiation, and presentation control.

Sources: [gfx/video_driver.h:511-621](), [gfx/video_driver.c:100-173]()

## Context Driver Interface

The `gfx_ctx_driver_t` structure defines the interface that all OpenGL context implementations must provide:

```mermaid
classDiagram
    class gfx_ctx_driver_t {
        +init() void*
        +destroy() void
        +get_api() enum gfx_ctx_api
        +bind_api() bool
        +swap_interval() void
        +set_video_mode() bool
        +get_video_size() void
        +get_refresh_rate() float
        +swap_buffers() void
        +check_window() void
        +has_focus() bool
        +suppress_screensaver() bool
        +input_driver() void
        +get_proc_address() gfx_ctx_proc_t
        +show_mouse() void
        +get_flags() uint32_t
        +set_flags() void
        +bind_hw_render() void
        +make_current() void
        +ident const char*
    }
    
    class PlatformImplementations {
        <<drivers>>
    }
    
    class gfx_ctx_wgl {
        +Windows WGL
    }
    
    class gfx_ctx_x {
        +X11 GLX
    }
    
    class gfx_ctx_x_egl {
        +X11 EGL
    }
    
    class gfx_ctx_cocoagl {
        +macOS/iOS Cocoa
    }
    
    class gfx_ctx_wayland {
        +Wayland EGL
    }
    
    class gfx_ctx_drm {
        +KMS/DRM
    }
    
    gfx_ctx_driver_t <|.. gfx_ctx_wgl
    gfx_ctx_driver_t <|.. gfx_ctx_x
    gfx_ctx_driver_t <|.. gfx_ctx_x_egl
    gfx_ctx_driver_t <|.. gfx_ctx_wayland
    gfx_ctx_driver_t <|.. gfx_ctx_drm
```

**Key Interface Functions:**

| Function | Purpose |
|----------|---------|
| `init()` | Creates context, returns opaque handle |
| `bind_api()` | Binds OpenGL/ES version (e.g., GL 3.3, ES 3.0) |
| `set_video_mode()` | Creates window/surface with specified resolution |
| `swap_buffers()` | Presents rendered frame to screen |
| `swap_interval()` | Controls vsync (0=off, 1=on, -1=adaptive) |
| `get_proc_address()` | Retrieves OpenGL function pointers |
| `bind_hw_render()` | Enables hardware rendering for cores |
| `make_current()` | Makes context current on calling thread |

Sources: [gfx/video_driver.h:511-621]()

## Available Context Drivers

RetroArch includes context drivers for numerous platforms, selected at compile-time and runtime:

```mermaid
graph TB
    subgraph "Platform Context Drivers"
        WindowsWGL["Windows<br/>gfx_ctx_wgl"]
        WindowsEGL["Windows<br/>gfx_ctx_w_egl"]
        WindowsVulkan["Windows<br/>gfx_ctx_w_vk"]
        X11GLX["X11 + GLX<br/>gfx_ctx_x"]
        X11EGL["X11 + EGL<br/>gfx_ctx_xegl"]
        X11Vulkan["X11 + Vulkan<br/>gfx_ctx_x_vk"]
        WaylandEGL["Wayland + EGL<br/>gfx_ctx_wayland"]
        WaylandVulkan["Wayland + Vulkan<br/>gfx_ctx_wayland_vk"]
        KMS["KMS/DRM<br/>gfx_ctx_drm"]
        CocoaGL["macOS/iOS<br/>gfx_ctx_cocoagl"]
        AndroidEGL["Android<br/>gfx_ctx_android"]
        SDLEGL["SDL2<br/>gfx_ctx_sdl_gl"]
        EmscriptenEGL["Emscripten<br/>gfx_ctx_emscriptenegl"]
        MaliFBDEV["Mali FBDEV<br/>gfx_ctx_mali_fbdev"]
        VivanteFBDEV["Vivante FBDEV<br/>gfx_ctx_vivante_fbdev"]
        OpenDinguxFBDEV["OpenDingux FBDEV<br/>gfx_ctx_opendingux_fbdev"]
        OSMesa["OSMesa<br/>gfx_ctx_osmesa"]
        QNX["QNX<br/>gfx_ctx_qnx"]
        KHRDisplay["KHR Display<br/>gfx_ctx_khr_display"]
        PS3["PlayStation 3<br/>gfx_ctx_ps3"]
        Null["Null Context<br/>gfx_ctx_null"]
    end
    
    DriverArray["gfx_ctx_gl_drivers[]<br/>video_driver.c:100-173"]
    
    WindowsWGL --> DriverArray
    WindowsEGL --> DriverArray
    WindowsVulkan --> DriverArray
    X11GLX --> DriverArray
    X11EGL --> DriverArray
    X11Vulkan --> DriverArray
    WaylandEGL --> DriverArray
    WaylandVulkan --> DriverArray
    KMS --> DriverArray
    CocoaGL --> DriverArray
    AndroidEGL --> DriverArray
    SDLEGL --> DriverArray
    EmscriptenEGL --> DriverArray
    MaliFBDEV --> DriverArray
    VivanteFBDEV --> DriverArray
    OpenDinguxFBDEV --> DriverArray
    OSMesa --> DriverArray
    QNX --> DriverArray
    KHRDisplay --> DriverArray
    PS3 --> DriverArray
    Null --> DriverArray
```

**Context Driver Selection Priority:**

The array `gfx_ctx_gl_drivers[]` defines the order in which context drivers are tried. Platform-specific drivers are conditionally compiled based on `HAVE_*` macros. At runtime, RetroArch iterates through available drivers until one successfully initializes.

Sources: [gfx/video_driver.c:100-173]()

## Context Initialization Flow

The context initialization process involves multiple steps across video driver and context driver layers:

```mermaid
sequenceDiagram
    participant VideoDriver as Video Driver<br/>(gl2.c, gl3.c, etc)
    participant ContextAPI as video_context_driver_init
    participant ContextDriver as gfx_ctx_driver_t<br/>(platform-specific)
    participant Platform as Platform APIs<br/>(WGL/GLX/EGL/etc)
    
    VideoDriver->>ContextAPI: Initialize context
    Note over ContextAPI: video_context_driver_init_first()
    
    loop For each driver in gfx_ctx_gl_drivers[]
        ContextAPI->>ContextDriver: ctx->bind_api(GL version)
        ContextDriver->>Platform: Request GL context
        
        alt API binding succeeds
            Platform-->>ContextDriver: Context capabilities
            ContextDriver-->>ContextAPI: true
            ContextAPI->>ContextDriver: ctx->init(video_driver_data)
            ContextDriver->>Platform: Create window/surface
            Platform-->>ContextDriver: Context handle
            ContextDriver-->>ContextAPI: ctx_data
            
            opt Hardware rendering enabled
                ContextAPI->>ContextDriver: ctx->bind_hw_render()
                Note over ContextDriver: Enable shared context<br/>for libretro cores
            end
            
            ContextAPI-->>VideoDriver: Context ready
        else API binding fails
            ContextDriver-->>ContextAPI: false
            Note over ContextAPI: Try next driver
        end
    end
```

**Initialization Steps:**

1.  **Driver Selection**: `video_context_driver_init_first()` iterates through `gfx_ctx_gl_drivers[]`.
2.  **API Binding**: Each driver's `bind_api()` checks if it can provide the requested OpenGL version.
3.  **Context Creation**: `init()` creates the actual rendering context and window.
4.  **Function Loading**: `get_proc_address()` retrieves OpenGL extension function pointers.
5.  **HW Render Setup**: `bind_hw_render()` enables shared contexts for libretro cores requiring hardware acceleration.

Sources: [gfx/video_driver.c:904-936](), [gfx/video_driver.h:511-621]()

## Core Context Operations

### Swap Buffer Control

The context driver manages frame presentation and vsync:

```mermaid
graph LR
    Render["Video Driver<br/>Frame Rendering"] --> CheckInterval["Check swap_interval setting"]
    CheckInterval --> SwapCall["ctx->swap_buffers(ctx_data)"]
    SwapCall --> PlatformSwap["Platform Swap:<br/>SwapBuffers (WGL)<br/>glXSwapBuffers (GLX)<br/>eglSwapBuffers (EGL)"]
    
    VSync["VSync Configuration"] --> SetInterval["ctx->swap_interval(ctx_data, interval)"]
    SetInterval --> PlatformInterval["Platform VSync:<br/>wglSwapIntervalEXT<br/>glXSwapIntervalEXT<br/>eglSwapInterval"]
```

**Swap Interval Values:**

| Value | Behavior |
|-------|----------|
| `0` | No vsync (immediate) |
| `1` | Standard vsync (one frame per vertical blank) |
| `-1` | Adaptive vsync (tear if frame late, otherwise sync) |

Sources: [gfx/video_driver.h:527-528](), [gfx/video_driver.h:576-577]()

### Window Management

Context drivers integrate with the platform windowing system. For example, in X11, RetroArch handles fullscreen hints and window class attributes via `x11_set_net_wm_fullscreen_hint()` and `x11_set_window_class()` [gfx/common/x11_common.c:146-191]().

```mermaid
graph TB
    subgraph "Window Lifecycle"
        CreateWindow["set_video_mode()<br/>Create window/surface"]
        GetSize["get_video_size()<br/>Query current size"]
        CheckWindow["check_window()<br/>Process events"]
        SetResize["set_resize()<br/>Acknowledge resize"]
        HasFocus["has_focus()<br/>Check window focus"]
        ShowMouse["show_mouse()<br/>Control cursor visibility"]
        Screensaver["suppress_screensaver()<br/>Prevent sleep"]
        UpdateTitle["update_window_title()<br/>Set title text"]
        Destroy["destroy()<br/>Clean up"]
    end
    
    CreateWindow --> GetSize
    GetSize --> CheckWindow
    CheckWindow --> SetResize
    CheckWindow --> HasFocus
    CheckWindow --> ShowMouse
    CheckWindow --> Screensaver
    CheckWindow --> UpdateTitle
    UpdateTitle --> Destroy
```

**Window Event Processing:**

The `check_window()` function is called each frame to:
- Poll for resize events.
- Check for quit/close events.
- Update window dimensions.
- Handle focus changes.

Sources: [gfx/video_driver.h:559-560](), [gfx/video_driver.h:554-555](), [gfx/video_driver.h:564]()

## Platform-Specific Context Details

### Windows (WGL)

RetroArch uses a bootstrap process to initialize WGL. It dynamically loads `opengl32.dll` and retrieves core functions. For modern OpenGL, it creates a dummy context to fetch `wglCreateContextAttribsARB()` [gfx/drivers_context/wgl_ctx.c:134-210](). The `win32_setup_pixel_format()` function is crucial for configuring the pixel format of the rendering context [gfx/drivers_context/wgl_ctx.c:215](). Input handling for WGL contexts is managed through `wnd_proc_wgl_common()`, `wnd_proc_wgl_dinput()`, and `wnd_proc_wgl_winraw()` [gfx/drivers_context/wgl_ctx.c:122-127]().

Sources: [gfx/drivers_context/wgl_ctx.c:1-256](), [gfx/common/win32_common.c:248-253](), [ui/drivers/ui_win32.c:103-107]()

### Linux X11 (GLX/EGL)

For X11, RetroArch supports both GLX and EGL for OpenGL context creation.
-   **GLX**: The `gfx_ctx_x` driver uses GLX. It checks for GLX extensions like `GLX_ARB_create_context` to create modern OpenGL contexts [gfx/drivers_context/x_ctx.c:124-161](). It also handles X11 window properties such as `_NET_WM_STATE_FULLSCREEN` for proper fullscreen behavior [gfx/common/x11_common.c:123-157]().
-   **EGL**: The `gfx_ctx_xegl` driver uses EGL on X11, leveraging `egl_init_context()` for initialization [gfx/drivers_context/xegl_ctx.c:190-220]().

Sources: [gfx/drivers_context/x_ctx.c:1-171](), [gfx/common/x11_common.c:1-1079](), [gfx/drivers_context/xegl_ctx.c:1-220]()

### Linux Wayland (EGL/Vulkan)

The Wayland context (`gfx_ctx_wayland`) uses EGL for context creation. It manages a `wl_egl_window` which is resized when the Wayland compositor sends configuration events [gfx/drivers_context/wayland_ctx.c:76-97](). It supports fractional scaling and idle inhibition [gfx/drivers_context/wayland_ctx.c:125-139](). The `gfx_ctx_wayland_vk` driver provides Vulkan support for Wayland.

Sources: [gfx/drivers_context/wayland_ctx.c:1-116](), [gfx/common/wayland_common.c:1-1516](), [input/common/wayland_common.c:1-36](), [gfx/drivers_context/wayland_vk_ctx.c:1-116]()

### Linux DRM/KMS

The DRM context (`gfx_ctx_drm`) provides a console-based OpenGL experience without a window manager. It uses GBM (Generic Buffer Management) to create surfaces and handles page flipping via `drmModePageFlip` [gfx/drivers_context/drm_ctx.c:67-82]().

Sources: [gfx/drivers_context/drm_ctx.c:1-82]()

### Android (EGL)

The Android context (`gfx_ctx_android`) uses EGL for OpenGL ES context creation. It integrates with the Android NDK's native window system (`ANativeWindow`) to manage surfaces.

Sources: [gfx/drivers_context/android_ctx.c:1-116]()

### Apple Platforms (Metal/Cocoa)

While legacy support for OpenGL exists on macOS via Cocoa, modern Apple platforms utilize the **Metal** driver.
-   **Metal**: The Metal driver [gfx/drivers/metal.m:1-60]() is the primary graphics API for modern Apple platforms.
    -   **HDR Management**: Metal supports High Dynamic Range (HDR) by configuring `CAMetalLayer` with `MTLPixelFormatRGBA16Float` (scRGB) or `MTLPixelFormatRGB10A2Unorm` (HDR10) [gfx/drivers/metal.m:141-187]().
    -   **Platform Protocol**: It integrates with the `ApplePlatform` protocol to handle screen metrics and orientation [gfx/drivers/metal.m:69-71]().
-   **Cocoa GL**: The `gfx_ctx_cocoagl` driver provides OpenGL support on macOS using Cocoa.

Sources: [gfx/drivers/metal.m:1-200]()

## Direct3D Context Management (Legacy/Console)

For non-OpenGL platforms like Xbox or legacy Windows, RetroArch implements similar context management for Direct3D 8/9.
-   **D3D8**: Uses `Direct3DCreate8` and manages a `LPDIRECT3DDEVICE8` [gfx/drivers/d3d8.c:192-238](). It defines specific pixel formats like `D3DFMT_LIN_R5G6B5` for Xbox [gfx/drivers/d3d8.c:84-93]().
-   **D3D9**: Supports multiple shader backends (HLSL, Cg) and handles device resets when the window state changes [gfx/drivers/d3d9hlsl.c:186-204](), [gfx/common/d3d9_common.c:161-193](). The `d3d9_hlsl_renderchain_t` and `d3d9_cg_renderchain_t` structures manage rendering passes and textures for HLSL and Cg shaders respectively [gfx/drivers/d3d9hlsl.c:186-204](), [gfx/drivers/d3d9cg.c:181-199]().

Sources: [gfx/drivers/d3d8.c:88-146](), [gfx/drivers/d3d9hlsl.c:1-8417](), [gfx/drivers/d3d9cg.c:1-5049](), [gfx/common/d3d9_common.h:44-93](), [gfx/common/d3d_common.c:1-90]()

---

# Page: Shader Systems

# Shader Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- file_path_special.c
- file_path_special.h
- gfx/common/gl_common.c
- gfx/common/gl_common.h
- gfx/common/vulkan_common.c
- gfx/common/vulkan_common.h
- gfx/drivers/d3d10.c
- gfx/drivers/d3d11.c
- gfx/drivers/d3d12.c
- gfx/drivers/gl1.c
- gfx/drivers/gl2.c
- gfx/drivers/gl3.c
- gfx/drivers/gx2_gfx.c
- gfx/drivers/metal.m
- gfx/drivers/rsx_gfx.c
- gfx/drivers/switch_nx_gfx.c
- gfx/drivers/vulkan.c
- gfx/drivers_shader/glslang_util.c
- gfx/drivers_shader/glslang_util.h
- gfx/drivers_shader/shader_gl3.cpp
- gfx/drivers_shader/shader_gl3.h
- gfx/drivers_shader/shader_gl_cg.c
- gfx/drivers_shader/shader_glsl.c
- gfx/drivers_shader/shader_vulkan.cpp
- gfx/drivers_shader/shader_vulkan.h
- gfx/drivers_shader/slang_process.cpp
- gfx/drivers_shader/slang_process.h
- gfx/video_shader_parse.c
- gfx/video_shader_parse.h
- griffin/griffin_cpp.cpp
- griffin/griffin_glslang.cpp
- libretro-common/file/file_path.c
- libretro-common/file/retro_dirent.c
- libretro-common/include/encodings/win32.h
- libretro-common/include/file/file_path.h
- libretro-common/include/lists/dir_list.h
- libretro-common/include/retro_dirent.h
- libretro-common/lists/dir_list.c
- menu/menu_dirwalk.c
- menu/menu_dirwalk.h
- samples/menu/dirwalk/Makefile

</details>



RetroArch implements a shader filter chain system that applies visual effects to emulated game output. The system supports multiple shader formats (Slang, GLSL, HLSL, CG) and graphics APIs (Vulkan, OpenGL, Direct3D, Metal). This page documents the shader compilation pipeline, filter chain architecture, and runtime reflection system.

## Shader Filter Chain Overview

The shader system is built around the concept of a filter chain - a series of shader passes where each pass processes the output of the previous pass. The implementation is split into backend-specific filter chains (Vulkan, OpenGL, etc.) and common infrastructure for parsing and reflection.

### Diagram: Shader Filter Chain Architecture
```mermaid
graph TB
    subgraph "Input"
        CoreOutput["Core Frame Output<br>video_cb()"]
    end
    
    subgraph "Filter Chain Structure"
        FilterChain["vulkan_filter_chain_t<br>or gl3_filter_chain_t"]
        Pass0["Pass #0<br>class Pass"]
        Pass1["Pass #1<br>class Pass"]
        PassN["Pass #N<br>class Pass"]
        CommonRes["CommonResources<br>UBO/VBO/Textures"]
    end
    
    subgraph "Shader Compilation"
        SlangSource[".slang Source"]
        GLSLSource[".glsl Source"]
        Glslang["glslang::compile_spirv()"]
        SPIRV["SPIR-V Binary"]
        Reflection["slang_reflection"]
    end
    
    subgraph "Runtime Resources"
        Framebuffer["class Framebuffer"]
        Texture["vulkan_filter_chain_texture"]
        Pipeline["VkPipeline"]
        DescriptorSet["VkDescriptorSet"]
    end
    
    CoreOutput --> FilterChain
    FilterChain --> Pass0
    FilterChain --> CommonRes
    Pass0 --> Pass1
    Pass1 --> PassN
    PassN --> Output["Final Output"]
    
    SlangSource --> Glslang
    GLSLSource --> Glslang
    Glslang --> SPIRV
    SPIRV --> Reflection
    Reflect --> Pass0
    
    Pass0 --> Framebuffer
    Pass0 --> Pipeline
    Pass0 --> DescriptorSet
    CommonRes --> Texture
```
Sources: [gfx/drivers/vulkan.c:188-198](), [gfx/drivers/vulkan.c:224-232](), [gfx/drivers_shader/shader_vulkan.h:46-50]()

## Shader Formats and Backend Mapping

RetroArch supports multiple shader languages, each targeting different graphics APIs. The Slang format uses SPIR-V as an intermediate representation, allowing cross-compilation to multiple backends.

| Shader Type | Extension | Preset | Backend Implementation | Compilation Path |
|-------------|-----------|--------|------------------------|------------------|
| Slang | `.slang` | `.slangp` | `vulkan_filter_chain`, `d3d11_filter_chain`, `d3d12_filter_chain`, `metal_filter_chain` | Slang → glslang → SPIR-V → spirv_cross |
| GLSL | `.glsl` | `.glslp` | `shader_glsl.c` | GLSL → Native Driver Compiler |
| HLSL | `.hlsl` | `.hlslp` | Direct3D backends | HLSL → d3dcompiler_common |
| Cg | `.cg` | `.cgp` | `shader_gl_cg.c` | Cg → Cg compiler |

### Diagram: Slang Compilation Pipeline
```mermaid
graph LR
    SlangFile[".slang File"] --> ReadShader["glslang_read_shader_file()"]
    ReadShader --> ExpandIncludes["Process #include"]
    ExpandIncludes --> BuildStage["build_stage_source()"]
    BuildStage --> ParseMeta["glslang_parse_meta()"]
    ParseMeta --> Compile["glslang::compile_spirv()"]
    Compile --> SPIRV["SPIR-V uint32_t[]"]
    SPIRV --> Reflect["slang_reflect()"]
    Reflect --> CrossCompile["spirv_cross::Compiler"]
    CrossCompile --> Backend["Backend Shader"]
```
Sources: [gfx/video_shader_parse.c:55-57](), [gfx/drivers/d3d11.c:71-73](), [gfx/drivers/d3d12.c:75-77](), [gfx/drivers_shader/shader_glsl.c:35-43](), [gfx/drivers/metal.m:59-61]()

## Vulkan Filter Chain Architecture

The Vulkan implementation uses a structured approach to manage shader passes and descriptors. The `vulkan_filter_chain_t` acts as the primary orchestrator.

### Diagram: Vulkan Filter Chain Class Structure
```mermaid
graph TB
    subgraph "vulkan_filter_chain Structure"
        Chain["vulkan_filter_chain_t"]
        Passes["Pass** passes"]
        Common["CommonResources common"]
        DescriptorManager["vk_descriptor_manager"]
    end
    
    subgraph "Pass Implementation"
        PassStruct["struct Pass"]
        Framebuffer["Framebuffer* framebuffer"]
        Pipeline["VkPipeline pipeline"]
        PipelineLayout["VkPipelineLayout pipeline_layout"]
        Reflection["slang_reflection reflection"]
    end
    
    subgraph "vk_per_frame Structure"
        PerFrame["struct vk_per_frame"]
        VBO["struct vk_buffer_chain vbo"]
        UBO["struct vk_buffer_chain ubo"]
        DescManager["struct vk_descriptor_manager"]
        Cmd["VkCommandBuffer cmd"]
    end
    
    Chain --> Passes
    Chain --> Common
    PassStruct --> Framebuffer
    PassStruct --> Pipeline
    PerFrame --> VBO
    PerFrame --> UBO
```
Sources: [gfx/drivers/vulkan.c:188-198](), [gfx/drivers/vulkan.c:224-232](), [gfx/common/vulkan_common.h:26-29]()

### Pass Execution Flow

Each shader pass manages its own state and transitions. The execution flow within `vulkan.c` and associated shader drivers involves:

1.  **Uniform Updates**: Uniforms are written to buffer chains (VBO/UBO) using `VULKAN_WRITE_QUAD_VBO` or `VULKAN_SET_UNIFORM_BUFFER`.
2.  **Descriptor Management**: `vk_descriptor_manager` handles the allocation and binding of descriptor sets for textures and buffers.
3.  **Pipeline Binding**: The appropriate `VkPipeline` is bound based on the current pass requirements.
4.  **Command Recording**: Commands are recorded into the `VkCommandBuffer` for the current frame, including render pass begin/end and draw calls.
Sources: [gfx/drivers/vulkan.c:66-104](), [gfx/drivers/vulkan.c:188-198](), [gfx/common/vulkan_common.h:71-89]()

## Shader Compilation and Reflection

### Slang to SPIR-V Compilation

The compilation pipeline for Slang shaders involves processing metadata and stage-specific code.

1.  **Wildcard Replacement**: `video_shader_replace_wildcards` replaces tokens like `$CORE$`, `$GAME$`, or `$VID-DRV$` with runtime values.
2.  **Path Resolution**: `fill_pathname_expanded_and_absolute` ensures all shader paths are valid for the current OS.
3.  **SPIR-V Generation**: Shaders are compiled into SPIR-V, which is then used for reflection and backend-specific pipeline creation.

### Diagram: Slang Shader Compilation Flow
```mermaid
graph TB
    SlangFile[".slang File"]
    ReplaceWildcards["video_shader_replace_wildcards()"]
    ResolvePath["fill_pathname_expanded_and_absolute()"]
    SPIRVCompile["slang_process SPIR-V pipeline"]
    Reflection["slang_reflection"]
    
    SlangFile --> ReplaceWildcards
    ReplaceWildcards --> ResolvePath
    ResolvePath --> SPIRVCompile
    SPIRVCompile --> Reflection
```
Sources: [gfx/video_shader_parse.c:141-160](), [gfx/video_shader_parse.c:110-120](), [gfx/video_shader_parse.c:55-57]()

### Wildcard System

The wildcard system allows shader presets to be dynamic based on the content being played or the hardware environment. The `video_shader_replace_wildcards_impl` function [gfx/video_shader_parse.c:141-160]() performs the actual replacement.

| Token | ID | Description |
|-------|----|-------------|
| `$CONTENT-DIR$` | `RARCH_WILDCARD_CONTENT_DIR` | Directory of the loaded content |
| `$CORE$` | `RARCH_WILDCARD_CORE` | Name of the active core |
| `$GAME$` | `RARCH_WILDCARD_GAME` | Name of the loaded game |
| `$VID-DRV$` | `RARCH_WILDCARD_VIDEO_DRIVER` | Active video driver (vulkan, gl, etc.) |
| `$VID-DRV-PRESET-EXT$` | `RARCH_WILDCARD_VIDEO_DRIVER_PRESET_EXT` | File extension for presets specific to the video driver |
| `$VID-DRV-SHADER-EXT$` | `RARCH_WILDCARD_VIDEO_DRIVER_SHADER_EXT` | File extension for shaders specific to the video driver |
| `$CORE-REQ-ROT$` | `RARCH_WILDCARD_CORE_REQUESTED_ROTATION` | Core's requested rotation |
| `$VID-ALLOW-CORE-ROT$` | `RARCH_WILDCARD_VIDEO_ALLOW_CORE_ROTATION` | Whether core rotation is allowed by video settings |
| `$VID-USER-ROT$` | `RARCH_WILDCARD_VIDEO_USER_ROTATION` | User-defined video rotation |
| `$VID-FINAL-ROT$` | `RARCH_WILDCARD_VIDEO_FINAL_ROTATION` | Final video rotation after all adjustments |
| `$SCREEN-ORIENT$` | `RARCH_WILDCARD_SCREEN_ORIENTATION` | Current screen orientation |
| `$VIEW-ASPECT-ORIENT$` | `RARCH_WILDCARD_VIEWPORT_ASPECT_ORIENTATION` | Viewport aspect ratio orientation |
| `$CORE-ASPECT-ORIENT$` | `RARCH_WILDCARD_CORE_ASPECT_ORIENTATION` | Core aspect ratio orientation |
| `$PRESET-DIR$` | `RARCH_WILDCARD_PRESET_DIR` | Directory of the current shader preset |
| `$PRESET$` | `RARCH_WILDCARD_PRESET` | Name of the current shader preset |

Sources: [gfx/video_shader_parse.c:64-81](), [gfx/video_shader_parse.c:144-160]()

## GLSL Backend Details

The GLSL backend (`shader_glsl.c`) supports both legacy and modern OpenGL. It maintains a cache of VBOs and manages uniforms through a dedicated `shader_uniforms` structure.

-   **Uniform Mapping**: `gl_glsl_get_uniform` and `gl_glsl_get_attrib` map shader symbols to locations.
-   **Prefix Handling**: The system checks for both standard names and "ruby" prefixed names (e.g., `rubyInputSize`).
-   **State Tracking**: `glsl_shader_data_t` tracks active attributes, textures, and matrix data across passes.
Sources: [gfx/drivers_shader/shader_glsl.c:56-65](), [gfx/drivers_shader/shader_glsl.c:89-126](), [gfx/drivers_shader/shader_glsl.c:181-195](), [gfx/drivers_shader/shader_glsl.c:202-223]()

## Shader Preset Format

Shader preset files (`.slangp`, `.glslp`, `.cgp`) define the structure of the filter chain.

-   **Simple Presets**: A single shader file can be used as a preset.
-   **Reference Presets**: Presets can reference other presets up to a depth of `SHADER_MAX_REFERENCE_DEPTH` [gfx/video_shader_parse.c:62]().
-   **Parameterization**: Presets define pass counts, scaling factors (source vs viewport), and texture wrapping modes.
Sources: [gfx/video_shader_parse.c:59-62](), [gfx/video_shader_parse.h:26-40]()

## Framebuffer and Texture Management

### Vulkan Texture Pipeline

Textures in Vulkan are categorized by their usage pattern via `vk_texture_type`:

| Type | Usage |
|------|-------|
| `VULKAN_TEXTURE_STREAMED` | Sampled linear texture |
| `VULKAN_TEXTURE_DYNAMIC` | Optimally tiled, updated via staging |
| `VULKAN_TEXTURE_STAGING` | Used for host-to-device copies |
| `VULKAN_TEXTURE_STATIC` | Uploaded once |
| `VULKAN_TEXTURE_READBACK` | Used for GPU-to-host transfers |

Sources: [gfx/common/vulkan_common.h:114-142](), [gfx/drivers/vulkan.c:166-187]()

### Swapchain and Mailbox Emulation

For drivers with performance issues, RetroArch implements `vulkan_emulated_mailbox`. This uses a dedicated thread and fences to manage image acquisition without blocking the main render loop. The `vulkan_emulated_mailbox_acquire_next_image_blocking` function [gfx/common/vulkan_common.c:226-240]() handles blocking acquisition, while `vulkan_emulated_mailbox_acquire_next_image` [gfx/common/vulkan_common.c:198-224]() provides a non-blocking alternative. The `VULKAN_MAILBOX_ACQUIRE_TIMEOUT_NS` [gfx/common/vulkan_common.c:172]() defines the timeout for image acquisition.
Sources: [gfx/common/vulkan_common.c:115-133](), [gfx/common/vulkan_common.c:191-207](), [gfx/common/vulkan_common.h:163-169]()

## Summary of Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `video_shader_replace_wildcards_impl` | `gfx/video_shader_parse.c` | Replaces `$` tokens in shader paths with runtime values. |
| `fill_pathname_expanded_and_absolute` | `gfx/video_shader_parse.c` | Resolves relative paths and expands special root paths for shaders. |
| `vulkan_emulated_mailbox_acquire_next_image` | `gfx/common/vulkan_common.c` | Non-blocking acquisition of the next swapchain image for mailbox emulation. |
| `gl_glsl_get_uniform` | `gfx/drivers_shader/shader_glsl.c` | Locates GLSL uniforms within a shader program, including prefix fallback. |
| `path_get_archive_delim` | `libretro-common/file/file_path.c` | Finds the delimiter for content inside archive files (e.g., `#` in `archive.zip#content.rom`). |

Sources: [gfx/video_shader_parse.c:141-160](), [gfx/video_shader_parse.c:110-120](), [gfx/common/vulkan_common.c:198-224](), [gfx/drivers_shader/shader_glsl.c:202-223](), [libretro-common/file/file_path.c:163-210]()

---

# Page: Menu System

# Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.def.h
- configuration.c
- configuration.h
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/drivers/materialui.c
- menu/drivers/ozone.c
- menu/drivers/rgui.c
- menu/drivers/xmb.c
- menu/menu_cbs.h
- menu/menu_defines.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_driver.c
- menu/menu_driver.h
- menu/menu_setting.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h

</details>



The RetroArch Menu System provides the user interface for navigating content, configuring settings, and accessing RetroArch's features. It uses a modular architecture with pluggable menu drivers that offer different visual styles while maintaining consistent functionality.

## Menu System Architecture

RetroArch's menu system follows a driver-based design pattern, with a common interface implemented by multiple specialized drivers.

### Architecture Diagram

```mermaid
graph TD
    A["menu_state_get_ptr()<br/>struct menu_state"] --> B["menu_display_ctx_driver_t"]
    A --> C["menu_input_pointer_t<br/>menu_input.c"]
    A --> D["file_list_t<br/>menu_entries"]
    A --> E["rarch_setting_t<br/>menu_setting.c"]
    
    A --> F["menu_file_list_cbs_t"]
    F --> F1["action_ok<br/>menu_cbs_ok.c"]
    F --> F2["action_left/right<br/>menu_cbs_left.c"]
    F --> F3["action_get_title<br/>menu_cbs_title.c"]
    F --> F4["action_sublabel<br/>menu_cbs_sublabel.c"]
    F --> F5["action_deferred_push<br/>menu_cbs_deferred_push.c"]
    
    A --> G["menu_ctx_driver_t"]
    G --> H1["rgui_menu_ctx_driver<br/>rgui.c"]
    G --> H2["menu_ctx_xmb<br/>xmb.c"]
    G --> H3["menu_ctx_mui<br/>materialui.c"]
    G --> H4["menu_ctx_ozone<br/>ozone.c"]
    
    D --> I["menu_displaylist_ctl()<br/>menu_displaylist.c"]
    I --> I1["filebrowser_parse()"]
    I --> I2["menu_displaylist_parse_settings_enum()"]
```

Sources: [menu/menu_driver.c:269-275](), [menu/menu_driver.h:199-216](), [menu/menu_input.c](), [menu/menu_entries.c](), [menu/menu_setting.c:376-497](), [menu/cbs/menu_cbs_ok.c:113-230](), [menu/menu_displaylist.c:191-535]()

### Menu Driver System

The menu driver system consists of:

1.  **Menu Driver Manager** (`menu_driver.c`): Coordinates all menu-related operations through `menu_state_get_ptr()` and routes calls to the active driver.
2.  **Menu Driver Interface** (`menu_ctx_driver_t`): Defines the API that all menu drivers must implement.
3.  **Menu Driver Implementations**: Various visual styles (RGUI, XMB, MaterialUI, Ozone).

The `menu_ctx_driver_t` structure defines the following function pointers:
*   `init()` / `free()` - Initialization/deinitialization.
*   `render()` - Frame rendering.
*   `frame()` - Per-frame updates.
*   `populate_entries()` - Menu population.
*   `toggle()` - Menu state transitions.
*   `navigation_set()` / `navigation_clear()` - Navigation handling.
*   `environ()` - Driver-specific environment queries.

For details, see [Menu Drivers](#6.2).

Sources: [menu/menu_driver.h:199-216](), [menu/menu_driver.c:269-275](), [menu/drivers/rgui.c](), [menu/drivers/xmb.c:522-537](), [menu/drivers/materialui.c](), [menu/drivers/ozone.c]()

## Core Components

### Menu Display and Visual Elements

The menu display component (`menu_display.c`) provides rendering functionality, while the widgets system (`gfx_widgets.c`) handles overlay elements. The system manages textures, animations (via `gfx_animation.c`), and font rendering.

For details, see [Thumbnails and Visual Elements](#6.6).

Sources: [menu/menu_display.c](), [gfx/gfx_animation.c](), [menu/drivers/xmb.c:118-213]()

### Menu Input and Navigation

The menu input system (`menu_input.c`) processes user input for menu navigation, including keyboard, gamepad, and pointer/gesture detection. It maintains the navigation stack and handles search filtering.

For details, see [Menu Input and Navigation](#6.3).

Sources: [menu/menu_input.c](), [menu/menu_input.h:45-62]()

### Settings Management

The menu settings system (`menu_setting.c`) defines RetroArch's configuration options through the `rarch_setting_t` structure. Settings are organized in a hierarchical structure that maps to the menu's navigation layout, populated via macros like `CONFIG_BOOL()`, `CONFIG_UINT()`, and `CONFIG_FLOAT()`.

For details, see [Settings Management](#6.4).

Sources: [menu/menu_setting.c:376-497](), [menu/menu_setting.c:174-237](), [configuration.h:105-250]()

### Display List Generation

The display list system (`menu_displaylist.c`) populates menus with content dynamically. It handles filesystem browsing via `filebrowser_parse()` and maps settings enumerations to menu entries. The `menu_displaylist_state` struct manages the current file browser type, accessible via `filebrowser_get_type()` and modifiable by `filebrowser_set_type()`.

For details, see [Display List Generation](#6.1).

Sources: [menu/menu_displaylist.c:191-535](), [menu/menu_displaylist.c:173-189](), [menu/menu_displaylist.h:30-175]()

### Callback System

The callback system binds action handlers (OK, Left, Right, Start) to menu entries through the `menu_file_list_cbs_t` structure. These callbacks determine what happens when a user interacts with a menu item. For example, `menu_cbs_ok.c` contains the implementations for various `action_ok` functions, such as `action_ok_load_preset` or `action_ok_load_core`.

For details, see [Menu Callback System](#6.5).

Sources: [menu/cbs/menu_cbs_ok.c:113-230](), [menu/menu_cbs.h](), [menu/cbs/menu_cbs_sublabel.c:70-98]()

## Internationalization

The menu system supports multiple languages through a message hash system.

### Message Hash Architecture

```mermaid
graph LR
    A["enum msg_hash_enums<br/>msg_hash.h"] --> B["msg_hash_to_str()"]
    B --> C{"Current Language"}
    C -->|"English"| D["msg_hash_us.c<br/>MSG_HASH() macros"]
    C -->|"French"| E["msg_hash_fr.c"]
    C -->|"German"| F["msg_hash_de.c"]
    C -->|"Spanish"| G["msg_hash_es.c"]
    C -->|"Japanese"| H["msg_hash_ja.c"]
    C -->|"Other"| I["12+ more languages"]
    
    D --> J["Localized String"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

**Key Components**:
1.  **Enum Definitions** (`msg_hash.h`): Defines `enum msg_hash_enums` with values like `MENU_ENUM_LABEL_VALUE_MAIN_MENU`. [msg_hash.h:124-541]()
2.  **Translation Files** (`intl/msg_hash_us.h`): Maps enum values to localized strings using `MSG_HASH()` macros. [intl/msg_hash_us.h:25-69]()
3.  **Runtime Selection**: `msg_hash_to_str()` looks up the enum value in the current language table based on `user_language` setting. [configuration.h:255]()

Sources: [msg_hash.h:124-541](), [intl/msg_hash_us.h:25-69](), [configuration.h:255]()

## Menu Navigation Structure

RetroArch's menu is organized hierarchically, typically starting from the Main Menu and branching into specialized submenus.

```mermaid
graph TD
    A["Main Menu"] --> B["Load Core"]
    A --> C["Load Content"]
    A --> D["Settings"]
    A --> E["Online Updater"]
    A --> F["Information"]
    A --> G["Quit"]
    
    D --> D1["Drivers"]
    D --> D2["Video"]
    D --> D3["Audio"]
    D --> D4["Input"]
    D --> D5["Core"]
    D --> D6["User Interface"]
    
    C --> C1["File Browser"]
    C --> C2["Favorites"]
    C --> C3["History"]
    C --> C4["Playlists"]
```

Sources: [intl/msg_hash_us.h:25-241](), [menu/menu_displaylist.c:191-535]()

---

# Page: Display List Generation

# Display List Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.def.h
- configuration.c
- configuration.h
- file_path_special.c
- file_path_special.h
- gfx/video_shader_parse.c
- gfx/video_shader_parse.h
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- libretro-common/file/file_path.c
- libretro-common/file/retro_dirent.c
- libretro-common/include/encodings/win32.h
- libretro-common/include/file/file_path.h
- libretro-common/include/lists/dir_list.h
- libretro-common/include/retro_dirent.h
- libretro-common/lists/dir_list.c
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_dirwalk.c
- menu/menu_dirwalk.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h
- samples/menu/dirwalk/Makefile

</details>



Display list generation is the subsystem responsible for dynamically populating menu content in RetroArch. It determines what entries appear in each menu screen based on the current context, available files, settings, core information, and user search criteria.

For information about how these display lists are rendered by different menu drivers, see Menu Drivers. For information about the callback system that handles user interactions with display list entries, see Menu Callback System. For information about settings data structures, see Settings Management.

## Purpose and Scope

Display list generation serves as the bridge between RetroArch's data sources (filesystem, settings, core info, playlists) and the visual menu interface. When a user navigates to a menu screen, the display list generator:

1.  Determines what type of content to show based on the menu context.
2.  Retrieves and filters the relevant data.
3.  Formats entries with labels, sublabels, and metadata.
4.  Applies search filters if active.
5.  Populates a `file_list_t` structure that menu drivers render.

This system enables RetroArch to present diverse content types (files, settings, playlists, core information) through a unified menu interface via the `menu_displaylist_ctl` dispatcher.

Sources: [menu/menu_displaylist.c:1-100](), [menu/menu_displaylist.h:1-60]()

## Core Data Structures

### Display List Info Structure

The `menu_displaylist_info_t` structure carries all context needed to generate a display list:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `list` | `file_list_t*` | Target list to populate with entries. |
| `path` | `char*` | Current path or context identifier. |
| `label` | `char*` | Menu label identifying the list type. |
| `type` | `unsigned` | Entry type identifier. |
| `directory_ptr` | `size_t` | Directory navigation state. |
| `enum_idx` | `enum msg_hash_enums` | Message hash enum for localization. |

Sources: [menu/menu_displaylist.h:200-250]()

### Display List Control States

The `enum menu_displaylist_ctl_state` defines all possible display list types handled by `menu_displaylist_ctl`. Major categories include:

**File Browser Lists**
*   `DISPLAYLIST_FILE_BROWSER_SELECT_DIR` - Directory selection.
*   `DISPLAYLIST_FILE_BROWSER_SELECT_FILE` - File selection.
*   `DISPLAYLIST_SCAN_DIRECTORY_LIST` - Scan directory for content.

**Settings Lists**
*   `DISPLAYLIST_SETTINGS_ALL` - All settings categories.
*   `DISPLAYLIST_VIDEO_SETTINGS_LIST` - Video configuration.
*   `DISPLAYLIST_AUDIO_SETTINGS_LIST` - Audio configuration.

**Content Lists**
*   `DISPLAYLIST_CORES` - Available cores.
*   `DISPLAYLIST_DATABASE_PLAYLISTS` - Playlist entries.
*   `DISPLAYLIST_DATABASE_QUERY` - Database query results.

**Information Lists**
*   `DISPLAYLIST_INFORMATION_LIST` - System information display.
*   `DISPLAYLIST_CORE_INFO` - Detailed core information.

Sources: [menu/menu_displaylist.h:57-198]()

### Parse Types

The `enum menu_displaylist_parse_type` specifies how settings entries should be filtered during list generation:

| Parse Type | Applicable To | Purpose |
| :--- | :--- | :--- |
| `PARSE_ONLY_BOOL` | Boolean settings | Display toggle options. |
| `PARSE_ONLY_INT` | Integer settings | Display numeric values. |
| `PARSE_ONLY_FLOAT` | Float settings | Display decimal values. |
| `PARSE_ONLY_STRING` | String settings | Display text values. |
| `PARSE_ONLY_PATH` | File paths | Display path selection. |
| `PARSE_ONLY_DIR` | Directory paths | Display directory selection. |
| `PARSE_ONLY_BIND` | Input binds | Display button mappings. |

Sources: [menu/menu_displaylist.h:38-55]()

## Display List Generation Flow

The following diagram illustrates the interaction between the menu driver and the display list generation logic.

### Display List Generation Sequence
```mermaid
sequenceDiagram
    participant MenuDriver as "menu_ctx_driver_t (e.g. Ozone/XMB)"
    participant DisplayList as "menu_displaylist_ctl()"
    participant Parser as "Type-Specific Parser"
    participant FileList as "file_list_t"
    participant Callbacks as "menu_cbs_init()"

    MenuDriver->>DisplayList: Request list (DISPLAYLIST_STATE, info)
    DisplayList->>DisplayList: Dispatch based on state
    
    alt File Browser Path
        DisplayList->>Parser: filebrowser_parse()
        Parser->>Parser: dir_list_initialize()
        Parser->>Parser: Filter by extensions/search
        Parser->>FileList: Append directory/file entries
    else Settings Path
        DisplayList->>Parser: menu_displaylist_parse_settings_enum()
        Parser->>Parser: Iterate rarch_setting_t list
        Parser->>Parser: Check visibility/parse type
        Parser->>FileList: Append setting entries
    else Core Info Path
        DisplayList->>Parser: menu_displaylist_parse_core_info()
        Parser->>Parser: Format core_info_t metadata
        Parser->>FileList: Append info entries
    end
    
    Parser-->>DisplayList: Entry count
    DisplayList->>Callbacks: menu_cbs_init()
    Callbacks->>FileList: Bind menu_file_list_cbs_t to entries
    DisplayList-->>MenuDriver: List populated and processed
```
Sources: [menu/menu_displaylist.c:191-535](), [menu/menu_cbs.h:1-50](), [menu/menu_displaylist.h:255-265]()

## File Browser Parsing

The `filebrowser_parse()` function generates directory and file listings for file browser menus. It handles both standard filesystems and compressed archives.

### File Browser Types

The file browser operates in different modes tracked by `menu_displist_st.filebrowser_types`:

| Mode | Purpose | Special Entries |
| :--- | :--- | :--- |
| `FILEBROWSER_SCAN_DIR` | Content scanning | "Scan This Directory" action. |
| `FILEBROWSER_SELECT_DIR` | Directory selection | "Use This Directory" action. |
| `FILEBROWSER_SELECT_FILE` | File selection | Filters based on core extensions. |
| `FILEBROWSER_SELECT_FILE_SUBSYSTEM` | Subsystem content | Uses subsystem-specific extensions. |

Sources: [menu/menu_displaylist.c:167-194]()

### File Browser Architecture

```mermaid
graph TB
    Input["filebrowser_parse()"] --> CheckCompressed{path_is_compressed_file?}
    
    CheckCompressed -->|Yes| ArchiveList["file_archive_get_file_list_noalloc()"]
    CheckCompressed -->|No| DirList["dir_list_initialize()"]
    
    ArchiveList --> FilterExt["Filter by extensions"]
    DirList --> FilterExt
    
    FilterExt --> SubsystemCheck{Subsystem mode?}
    SubsystemCheck -->|Yes| SubsystemExt["Use subsystem ROM extensions"]
    SubsystemCheck -->|No| NormalExt["Use standard extensions"]
    
    SubsystemExt --> Sort["dir_list_sort()"]
    NormalExt --> Sort
    
    Sort --> IterateEntries["Iterate dir_list_t entries"]
    IterateEntries --> CheckType{Entry type}
    
    CheckType -->|Directory| AddDir["Add FILE_TYPE_DIRECTORY"]
    CheckType -->|Archive| AddArchive["Add FILE_TYPE_CARCHIVE"]
    CheckType -->|File| CheckMedia{path_is_media_type?}
    
    CheckMedia -->|Music| AddMusic["Add FILE_TYPE_MUSIC"]
    CheckMedia -->|Movie| AddMovie["Add FILE_TYPE_MOVIE"]
    CheckMedia -->|Image| AddImage["Add FILE_TYPE_IMAGE"]
    CheckMedia -->|Plain| AddPlain["Add type_default"]
    
    AddDir --> SearchFilter["Apply menu_entries_search_get_terms()"]
    AddArchive --> SearchFilter
    AddMusic --> SearchFilter
    AddMovie --> SearchFilter
    AddImage --> SearchFilter
    AddPlain --> SearchFilter
    
    SearchFilter --> AppendEntry["menu_entries_append()"]
    AppendEntry --> NextEntry{More entries?}
    NextEntry -->|Yes| IterateEntries
    NextEntry -->|No| AddParent["Add FILE_TYPE_PARENT_DIRECTORY"]
```
Sources: [menu/menu_displaylist.c:191-535]()

### Extension Filtering and Search

**Extension Filtering**
*   **Subsystem Filtering**: For subsystem content, extensions are retrieved from `subsystem->roms[id].valid_extensions` [menu/menu_displaylist.c:224-290]().
*   **Core-Based Filtering**: When loading content, extensions are retrieved from `core_info_t->supported_extensions_list` [menu/menu_displaylist.c:410-464]().

**Search Term Filtering**
When search terms are active (via `menu_entries_search_get_terms()`), each entry is tested against the terms. Only entries matching **all** search terms are included in the final `file_list_t` [menu/menu_displaylist.c:369-390]().

## Settings Display List Generation

Settings menus are generated by parsing the internal setting list and filtering based on visibility and type.

### Settings Visibility Logic

Settings visibility in the menu depends on several factors:
1.  **Parse Type**: A setting is only included if it matches the requested `enum menu_displaylist_parse_type` [menu/menu_displaylist.h:38-55]().
2.  **Advanced Settings**: Settings marked with advanced flags are hidden unless `settings->bools.menu_show_advanced_settings` is enabled [configuration.c:383-498]().
3.  **Kiosk Mode**: Settings can be hidden when Kiosk Mode is active [configuration.c:383-498]().
4.  **Platform Support**: Settings are conditionally compiled or hidden based on hardware support (e.g., `HAVE_LAKKA`, `HAVE_NETWORKING`) [configuration.c:383-498]().

### Setting Entry Components

Each entry generated for a setting includes:
*   **Label**: Internal identifier string.
*   **Value**: Current state formatted by `get_string_representation` [menu/menu_setting.c:383-498]().
*   **Sublabel**: Additional description text provided by `menu_action_sublabel_generic` [menu/cbs/menu_cbs_sublabel.c:1-100]().

## Core Information Display Lists

The `menu_displaylist_parse_core_info()` function generates metadata views for libretro cores, including license, author, and firmware requirements.

### Firmware Information Parsing

Firmware requirements are parsed from the core's info file [menu/menu_displaylist.c:784-934]():
*   **Status Indicators**: Entries show "Missing, Required", "Missing, Optional", or "Present".
*   **MD5 Verification**: The system attempts to verify firmware files against known MD5 hashes found in the core notes.
*   **Pathing**: Firmware is searched in the directory specified by `settings->paths.directory_system`.

### Savestate Support Levels

Core savestate capabilities are categorized during list generation [menu/menu_displaylist.c:748-782]():
*   `CORE_INFO_SAVESTATE_DISABLED`: No savestate support.
*   `CORE_INFO_SAVESTATE_BASIC`: Standard save/load support.
*   `CORE_INFO_SAVESTATE_SERIALIZED`: Support for rewind and netplay.
*   `CORE_INFO_SAVESTATE_DETERMINISTIC`: Full determinism for netplay.

## Deferred Display List Population

RetroArch uses a "deferred push" mechanism to populate submenus only when they are accessed, preventing unnecessary processing of deep menu trees.

### Deferred Push Mechanism

Functions in `menu_cbs_deferred_push.c` handle the transition to sub-lists:
*   `deferred_push_dlist()`: The core function that calls `menu_displaylist_ctl()` with a specific state and then processes the result [menu/cbs/menu_cbs_deferred_push.c:64-73]().
*   **Macros**: `GENERIC_DEFERRED_PUSH(name, type)` is used to define handlers for common lists like `DISPLAYLIST_SETTINGS_ALL` or `DISPLAYLIST_CORES` [menu/cbs/menu_cbs_deferred_push.c:51-56]().

Sources: [menu/cbs/menu_cbs_deferred_push.c:80-150]()

## Entry Enumeration System

The `enum msg_hash_enums` system is the primary way RetroArch identifies and localizes menu entries.

### Mapping Settings to Menu Entries
```mermaid
graph LR
    subgraph "Natural Language Space"
        DisplayName["'Main Menu'"]
        Sublabel["'Quickly access all relevant in-game settings.'"]
    end

    subgraph "Code Entity Space"
        Enum["MENU_ENUM_LABEL_VALUE_MAIN_MENU"]
        HashLBL["MENU_ENUM_LABEL_MAIN_MENU"]
        Setting["rarch_setting_t"]
    end

    Enum -- "msg_hash_to_str()" --> DisplayName
    HashLBL -- "msg_hash_get_help_us_enum()" --> Sublabel
    Setting -- "enum_idx" --> Enum
    Setting -- "setting->name" --> HashLBL
```
Sources: [intl/msg_hash_us.h:25-28](), [intl/msg_hash_us.c:31-60](), [menu/menu_setting.c:383-498]()

### Action Handling via Enum
When an entry is generated, `menu_cbs_init()` binds function pointers based on the `enum_idx` or `type` [menu/cbs/menu_cbs_ok.c:1-200]():
*   **OK Action**: Handled by `menu_cbs_ok` callbacks (e.g., `action_ok_load_core`).
*   **Sublabel**: Handled by `menu_cbs_sublabel` callbacks (e.g., `menu_action_sublabel_file_browser_core`).
*   **Title**: Handled by `menu_cbs_title` callbacks (e.g., `action_get_title_fill_search_filter_default`).

Sources: [menu/cbs/menu_cbs_ok.c:118-153](), [menu/cbs/menu_cbs_sublabel.c:75-103](), [menu/cbs/menu_cbs_title.c:96-133]()

---

# Page: Menu Drivers

# Menu Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gfx/gfx_animation.c
- gfx/gfx_animation.h
- menu/drivers/materialui.c
- menu/drivers/ozone.c
- menu/drivers/rgui.c
- menu/drivers/xmb.c
- menu/menu_driver.c
- menu/menu_driver.h

</details>



This page documents the `menu_ctx_driver_t` interface and its various implementations in RetroArch. Menu drivers are responsible for rendering the user interface and handling menu interactions. The architecture separates high-level menu logic (selection buffers, entry lists) from the low-level rendering and animation systems unique to each driver.

## Menu Driver Interface

The core of the menu system is the `menu_ctx_driver_t` structure. It provides a standard set of hooks that the RetroArch main loop calls to initialize, update, and render the UI.

```mermaid
classDiagram
    class menu_ctx_driver_t {
        +init(void* userdata)
        +free(void* userdata)
        +render(void* userdata, bool is_idle)
        +frame(void* userdata)
        +iterate(void* userdata)
        +context_reset()
        +context_destroy()
        +populate_entries()
        +set_texture()
        +list_insert()
        +list_free()
        +environ_cb()
    }

    class XMB_Driver { <<implementation>> }
    class Ozone_Driver { <<implementation>> }
    class RGUI_Driver { <<implementation>> }
    class MaterialUI_Driver { <<implementation>> }

    menu_ctx_driver_t <|-- XMB_Driver
    menu_ctx_driver_t <|-- Ozone_Driver
    menu_ctx_driver_t <|-- RGUI_Driver
    menu_ctx_driver_t <|-- MaterialUI_Driver
```

Sources: [menu/menu_driver.h:1-49](), [menu/menu_driver.c:1-50]()

### The Context Generation Counter
A critical component of the menu state machine is the `context_generation` counter. This value is incremented whenever the underlying graphics context (OpenGL, Vulkan, etc.) is destroyed or recreated. Menu drivers use this to invalidate and reload textures, fonts, and vertex buffers during a `context_reset()` call.

## RGUI: Framebuffer-Based Implementation

RGUI is designed for low-resource environments. Unlike other drivers that use a hardware-accelerated vertex pipeline, RGUI primarily operates on a software-rendered 16-bit (RGB565) framebuffer.

| Feature | Specification |
| :--- | :--- |
| **Resolution** | Minimum 256x192, Maximum 560x[Dynamic] [menu/drivers/rgui.c:83-86]() |
| **Pixel Format** | RGB565 (16-bit) [menu/drivers/rgui.c:236-243]() |
| **Rounding** | Width rounded to nearest 2 (or 4 on Wii) [menu/drivers/rgui.c:71-81]() |
| **Font** | Built-in bitmap fonts (6x10, 10x10) [menu/drivers/rgui.c:57-61]() |

RGUI utilizes a "dirty flag" system (`RGUI_FLAG_BG_MODIFIED`) to avoid re-rendering the entire background unless the menu content or selection changes, significantly reducing CPU overhead on consoles like the Wii or 3DS.

Sources: [menu/drivers/rgui.c:71-105](), [menu/drivers/rgui.c:252-260]()

## MaterialUI: DIP Scaling and Touch Layouts

MaterialUI is optimized for mobile devices and high-DPI displays. It implements a "Device Independent Pixel" (DIP) scaling system to ensure the UI remains usable regardless of screen density.

### DIP Scaling System
The base unit is defined as `MUI_DIP_BASE_UNIT_SIZE` (212.0f) [menu/drivers/materialui.c:90](), which corresponds to a standard 22-inch 96 DPI display. All UI elements (icons, margins, font sizes) are scaled relative to this base unit based on the current screen resolution and reported DPI.

```mermaid
flowchart LR
    subgraph "Scaling Pipeline"
        A["Screen Resolution"] --> C["Scaling Factor"]
        B["DPI / User Scale"] --> C
        C --> D["MUI_DIP_BASE_UNIT"]
        D --> E["Final Pixel Dimensions"]
    end
    
    E --> F["Icon Size"]
    E --> G["Margin Width"]
    E --> H["Font Size"]
```

Sources: [menu/drivers/materialui.c:66-70](), [menu/drivers/materialui.c:168-191]()

## XMB and Ozone: Node Animation System

XMB (XrossMediaBar) and Ozone share a sophisticated animation system built on `gfx_animation.c`. This system handles smooth transitions, alpha fading, and "ticker" text (scrolling text for long titles).

### Animation State and Easing
Animations are enqueued as "tweens" using `gfx_animation_push()`. Each tween defines a subject (float pointer), a target value, a duration, and an easing function.

| Driver | Primary Easing (XY) | Primary Easing (Alpha) |
| :--- | :--- | :--- |
| **XMB** | `EASING_OUT_QUAD` [menu/drivers/xmb.c:100]() | `EASING_OUT_CIRC` [menu/drivers/xmb.c:99]() |
| **Ozone** | `EASING_OUT_QUAD` [menu/drivers/ozone.c:91]() | `EASING_OUT_CIRC` [menu/drivers/ozone.c:90]() |

Sources: [menu/drivers/xmb.c:74-75](), [menu/drivers/ozone.c:69-71](), [gfx/gfx_animation.h:46-92]()

### Ticker System
The ticker system handles text that exceeds the available field width. It supports two main modes:
1.  **Bounce**: Text scrolls to the end, pauses, and scrolls back.
2.  **Loop**: Text scrolls off-screen and wraps around, separated by a spacer (e.g., ` | `).

XMB and Ozone use "Smooth Tickers," which update every frame based on a pixel-index (`ticker_pixel_idx`) rather than a character-index, allowing for sub-character movement.

Sources: [gfx/gfx_animation.h:97-102](), [gfx/gfx_animation.c:32-44](), [menu/drivers/xmb.c:105-115]()

## Implementation Comparison

| Feature | XMB | Ozone | MaterialUI | RGUI |
| :--- | :--- | :--- | :--- | :--- |
| **Rendering** | Hardware (GL/Vulkan/etc) | Hardware (GL/Vulkan/etc) | Hardware (GL/Vulkan/etc) | Software (Framebuffer) |
| **Navigation** | Horizontal/Vertical | Sidebar/Vertical | List/Grid (Touch) | Simple List |
| **Animations** | Heavy (Ribbon/Zoom) | Medium (Slide/Alpha) | Light (Slide) | None/Particles |
| **Thumbnails** | 2 Streams | 2 Streams | Multi-Layout | 1 (Scaled) |

### Key Functions and Data Flow

1.  **`menu_driver_iterate()`**: The main entry point for the menu logic. It checks for input and updates the internal state of the current driver. [menu/menu_driver.c:1-47]()
2.  **`menu_driver_render()`**: Triggers the visual output. In hardware-accelerated drivers, this sets up projection matrices and calls the `gfx_display` API. [menu/menu_driver.h:1-49]()
3.  **`context_reset()`**: Re-initializes textures. For XMB, this involves loading the icon theme and ribbon shaders. For Ozone, it loads the sidebar and system icons. [menu/drivers/xmb.c:1-40](), [menu/drivers/ozone.c:1-40]()

```mermaid
sequenceDiagram
    participant Main as "Main Loop"
    participant MD as "Menu Driver (e.g., XMB)"
    participant Anim as "GFX Animation System"
    participant Disp as "GFX Display Driver"

    Main->>MD: "menu_driver_iterate()"
    MD->>Anim: "gfx_animation_update()"
    Anim-->>MD: "Updated float values (Alpha, X/Y)"
    Main->>MD: "menu_driver_render()"
    MD->>Disp: "gfx_display_draw_quad()"
    MD->>Disp: "gfx_display_draw_text()"
```

Sources: [gfx/gfx_animation.c:243-248](), [menu/menu_driver.c:1-50](), [menu/drivers/xmb.c:1-40]()

---

# Page: Menu Input and Navigation

# Menu Input and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- menu/cbs/menu_cbs_scan.c
- menu/cbs/menu_cbs_select.c
- menu/drivers/materialui.c
- menu/drivers/ozone.c
- menu/drivers/rgui.c
- menu/drivers/xmb.c
- menu/menu_driver.c
- menu/menu_driver.h
- menu/menu_entries.h
- menu/menu_explore.c

</details>



## Purpose and Scope

This page provides an in-depth technical review of RetroArch's menu input and navigation subsystem. It explains the mechanisms for processing input events from various devices, including pointer and gesture detection, managing the navigation stack via file lists, the key bind state machine, search filtering of menu entries, and integration of the Explore view—a metadata-driven navigation system.

The goal is to detail the flow from raw input to menu actions, highlight crucial data structures such as `menu_event`, the navigation stack (`file_list_t`), selection buffers, and demonstrate how the system adapts across different menu drivers and input methods.

---

## Overview

The menu input and navigation layer translates hardware input (keyboard, joystick/gamepad, mouse, touchscreen) into unified menu commands, which then manipulate the menu stack represented primarily by a stack of `file_list_t` objects. Pointer input includes mouse and touchscreen, the latter supporting gesture detection based on configurable thresholds.

Menu navigation maintains a back-stack allowing hierarchical navigation, while search filtering lets users quickly find entries. The Explore view merges database results with menu navigation to allow metadata search and filtering.

---

## Input Device Abstraction

### Input Types Supported

Input devices are abstracted to allow consistent menu interaction:

- **Keyboard & Gamepad**: Using libretro input APIs.
- **Mouse**: Enumerated hardware mouse states (`menu_input_mouse_hw_id`) includes axes, buttons, and wheels.
- **Touchscreen**: Supports gestures like taps, short/long presses, swipes with defined detection thresholds.

Pointer types are enumerated as:

```c
enum menu_pointer_type
{
   MENU_POINTER_DISABLED = 0,
   MENU_POINTER_MOUSE,
   MENU_POINTER_TOUCHSCREEN
};
```

Mouse hardware IDs detail position, buttons, and scroll wheels:

```c
enum menu_input_mouse_hw_id
{
   MENU_MOUSE_X_AXIS = 0,
   MENU_MOUSE_Y_AXIS,
   MENU_MOUSE_LEFT_BUTTON,
   MENU_MOUSE_RIGHT_BUTTON,
   MENU_MOUSE_WHEEL_UP,
   MENU_MOUSE_WHEEL_DOWN,
   MENU_MOUSE_HORIZ_WHEEL_UP,
   MENU_MOUSE_HORIZ_WHEEL_DOWN,
   MENU_MOUSE_HW_LAST
};
```

Sources: [menu/menu_input.h:100-125]()

---

## Pointer Input Processing and Gesture Detection

### `menu_input_pointer_t` Structure

The pointer input state tracks position, movement, press duration, directional presses, and scroll acceleration:

```c
typedef struct menu_input_pointer
{
   retro_time_t press_duration;  /* microseconds pointer held down */
   float        y_accel;         /* y-axis scroll acceleration (used for momentum) */
   enum menu_pointer_type type;  /* type of pointer device */
   enum menu_input_pointer_press_direction press_direction;
   int16_t      x;               /* current pointer X position */
   int16_t      y;               /* current pointer Y position */
   int16_t      dx;              /* distance dragged from start X */
   int16_t      dy;              /* distance dragged from start Y */
   uint16_t     flags;           /* pointer flags */
} menu_input_pointer_t;
```

The system also keeps hardware state in `menu_input_pointer_hw_state_t` with flags indicating active, pressed, dragged, or action states (press select, cancel, directional presses).

Sources: [menu/menu_input.h:200-225]()

### Press Direction Detection and Continuous Navigation

Directions are identified for up, down, left, right based on pointer drag distance and cross-axis tolerance, allowing continuous movement while holding the pointer in a direction.

Enum for press direction:

```c
enum menu_input_pointer_press_direction
{
   MENU_INPUT_PRESS_DIRECTION_NONE = 0,
   MENU_INPUT_PRESS_DIRECTION_UP,
   MENU_INPUT_PRESS_DIRECTION_DOWN,
   MENU_INPUT_PRESS_DIRECTION_LEFT,
   MENU_INPUT_PRESS_DIRECTION_RIGHT
};
```

Repeat intervals adaptively accelerate from a maximum delay of 500 ms to a minimum of 100 ms based on the distance dragged:

- `MENU_INPUT_PRESS_DIRECTION_DELAY_MAX` = 500,000 usec
- `MENU_INPUT_PRESS_DIRECTION_DELAY_MIN` = 100,000 usec

This enables smooth scrolling or navigation when holding a pointer direction with varying speed.

Sources: [menu/menu_input.h:40-90](), [menu/menu_input.h:120-135]()

### Gesture Types and Timing Thresholds

Gestures detected are:

- **Tap**: brief press and release
- **Short Press**: hold between 200ms and 1s
- **Long Press**: >1s hold
- **Swipe**: quick movement in one direction (up/down/left/right)

Timing constants (in microseconds):

| Constant                          | Value     | Description                          |
|----------------------------------|-----------|------------------------------------|
| `MENU_INPUT_PRESS_TIME_SHORT`    | 200,000   | Tap vs short press threshold       |
| `MENU_INPUT_PRESS_TIME_LONG`     | 1,000,000 | Short vs long press threshold      |
| `MENU_INPUT_SWIPE_TIMEOUT`       | 500,000   | Maximum swipe allowed duration     |
| `MENU_INPUT_HIDE_CURSOR_DELAY`   | 4,000,000 | Cursor auto-hide after inactivity  |
| `MENU_INPUT_HORIZ_WHEEL_DELAY`   | 250,000   | Filtering horizontal wheel repeats |
| `MENU_INPUT_Y_ACCEL_RESET_DELAY` | 50,000    | Scroll momentum reset interval     |

Sources: [menu/menu_input.h:35-66]()

### DPI-Based Physical Thresholds

Pointer movement thresholds are scaled by device DPI for consistent physical gesture sizes:

| Threshold                               | Multiple of DPI | Purpose                                               |
|---------------------------------------|-----------------|-----------------------------------------------------|
| `MENU_INPUT_DPI_THRESHOLD_DRAG`       | 0.1             | Distinguish drag vs stationary                       |
| `MENU_INPUT_DPI_THRESHOLD_PRESS_DIRECTION_MIN` | 0.5             | Minimum drag distance for press direction            |
| `MENU_INPUT_DPI_THRESHOLD_PRESS_DIRECTION_MAX` | 1.4             | Maximum drag distance valid for press direction      |
| `MENU_INPUT_DPI_THRESHOLD_PRESS_DIRECTION_TANGENT` | 0.35            | Maximum cross-axis drag tolerated for press direction|
| `MENU_INPUT_DPI_THRESHOLD_SWIPE`      | 0.55            | Minimum drag distance to trigger swipe               |
| `MENU_INPUT_DPI_THRESHOLD_SWIPE_TANGENT` | 0.45            | Maximum cross-axis drag allowed for swipe            |

Sources: [menu/menu_input.h:72-100]()

### Y-Axis Scroll Acceleration

Momentum scrolling is achieved via decay of scroll acceleration each frame using:

```c
#define MENU_INPUT_Y_ACCEL_DECAY_FACTOR 0.96f
```

If no new scroll input occurs for more than 50 ms (`MENU_INPUT_Y_ACCEL_RESET_DELAY`), acceleration is reset to zero.

This creates smooth decelerating scrolling animations in pointer-driven menus.

Sources: [menu/menu_input.h:63-68](), [menu/menu_input.h:210-215]()

---

## Navigation Stack and File Lists

### Navigation Model

The menu navigation relies on a stack of `file_list_t` objects, each representing a menu level — such as a directory, playlist, or settings category. Pushing a new menu creates a new file list on the stack; popping returns to the previous layer.

This stack allows backtracking and hierarchical menu traversal.

Core related functions and macros:

- `menu_entries_get_last_stack` — get current top of the stack
- `menu_entries_pop_stack` — pop one level off
- `menu_entries_flush_stack` — clear down to a specified level
- `menu_entries_append` — add element to the list
- `menu_entries_prepend` — add element at front

Example navigation flow:

```mermaid
graph TB
  A["Main Menu (file_list_t)"] --> B["User selects Settings"]
  B --> C["Push Settings (file_list_t) to stack"]
  C --> D["Settings Menu"]
  D --> E["User selects Video Settings"]
  E --> F["Push Video Settings (file_list_t)"]
  F --> G["Video Menu"]
  G --> H["User presses Back"]
  H --> I["Pop stack to Settings Menu"]
  I --> D
  D --> J["User presses Back"]
  J --> K["Pop stack to Main Menu"]
  K --> A
```

Sources: [menu/menu_entries.h:166-171]()

### Stack Frame Contents

Each `file_list_t` stack frame holds details:

- `path`: string path of current directory or context
- `label`: menu label for display
- `enum_idx`: internationalized string enum key
- `idx`: index of currently selected entry
- `list_size`: number of entries in the list

The selection buffer tracks which entry is highlighted within the current list frame.

Sources: [menu/menu_entries.h:87-99](), [menu/menu_driver.h:72-80]()

---

## Menu Entries and Selection

### menu_entry_t Structure

Menu entries are represented with:

```c
typedef struct menu_entry
{
   size_t entry_idx;                     /* Index within parent list */
   unsigned idx;                        /* Visual index */
   unsigned type;                       /* Entry type */
   unsigned spacing;                    /* Entry spacing */
   enum msg_hash_enums enum_idx;        /* String enumeration index */
   uint8_t setting_type;                /* Setting data type */
   uint8_t flags;                      /* Entry display/modifier flags */
   char sublabel[MENU_LABEL_MAX_LENGTH];  /* Sub-label or description */
   char path[NAME_MAX_LENGTH];          /* Entry path */
   char label[MENU_LABEL_MAX_LENGTH];   /* Entry title label */
   char rich_label[MENU_LABEL_MAX_LENGTH]; /* Alternate label with formatting */
   char value[NAME_MAX_LENGTH];         /* Entry value string */
   char password_value[NAME_MAX_LENGTH]; /* Obscured password, if applicable */
} menu_entry_t;
```

They represent the core unit of menu selections and are passed to action handlers.

Sources: [menu/menu_entries.h:108-124]()

### Entry Retrieval and Action Execution

- `menu_entry_get()` retrieves entry details for a given menu position.
- `menu_entry_action()` performs an action (e.g. navigation, value change) on a menu entry.

These functions are key to connecting selection input to menu state changes.

Sources: [menu/menu_entries.h:210-220]()

---

## Search Filtering System

### menu_search_terms_t Structure

Search filtering enables narrowing the displayed menu entries by textual terms. The structure holds multiple search terms:

```c
typedef struct menu_search_terms
{
   size_t size;                                          /* Number of active terms */
   char terms[MENU_SEARCH_FILTER_MAX_TERMS][MENU_SEARCH_FILTER_MAX_LENGTH];
} menu_search_terms_t;
```

Where `MENU_SEARCH_FILTER_MAX_TERMS` is 8, and each term can be up to 64 characters.

Sources: [menu/menu_entries.h:103-107]()

### Search API

The search subsystem includes functions:

- `menu_entries_search_get_terms()` — returns current search terms.
- `menu_entries_search_pop()` — clears search filter and restores full list.
- `menu_entries_list_search()` — finds entries matching search text for navigation.
- `menu_entries_search_append_terms_string()` — helper to format search text.

The search terms are stored within the `menu_file_list_cbs_t` structure associated with each menu list.

Sources: [menu/menu_entries.h:183-208]()

---

## Input Binding State Machine

### `menu_bind_state` Struct

The menu input system includes a state machine for remapping controller input bindings:

```c
struct menu_bind_state
{
   rarch_timer_t timer_timeout;          /* Timeout timer for binding */
   rarch_timer_t timer_hold;             /* Hold detection timer */
   struct retro_keybind *output;         /* Output binding being configured */
   struct menu_bind_state_port state[MAX_USERS];  /* Per-user binding state */
   struct menu_bind_axis_state axis_state[MAX_USERS]; /* Current axis state */
   unsigned user;                        /* User index */
   unsigned port;                        /* Port index */
};
```

This structure tracks current progress in capturing button/axis/key inputs during control remapping.

Sources: [menu/menu_input.h:165-183]()

### Controller Configuration Flow

The typical flow:

```mermaid
sequenceDiagram
    participant User
    participant Menu as "menu_driver.c"
    participant BindState as "menu_bind_state"
    participant Input as "input_driver.c"

    User->>Menu: Open Configure Controls
    Menu->>BindState: Initialize bind state and read rested_axes
    loop For each control to bind
        Menu->>User: Prompt "Press button for <action>"
        BindState->>Input: Poll for input events
        Input->>BindState: Detect key/axis/button
        BindState->>Menu: Assign binding, advance order
    end
```

Timeouts and hold timers ensure no blocking wait, allowing skipping or retries.

Sources: [menu/menu_input.h:147-183](), [menu/menu_driver.c:90-231]()

---

## Key Descriptors for Input Configuration

RetroArch maintains a global mapping from `RETROK_` keycodes to human-readable string names used in input binding UI.

Defined as:

```c
struct key_desc key_descriptors[RARCH_MAX_KEYS] = {
   {RETROK_BACKSPACE, "Backspace"},
   {RETROK_TAB, "Tab"},
   ...
   {RETROK_a, "A"},
   ...
};
```

This array helps display meaningful key names when configuring input.

Sources: [menu/menu_driver.c:124-238]()

---

## Explore View Integration

The Explore view provides advanced navigation using metadata from the content database, letting users browse by developer, publisher, genre, year, and other criteria.

### Explore State

The `explore_state` struct holds:

- An arena allocator for memory management.
- Lists of `explore_entry_t` representing matched content.
- Filters and active search criteria.
- Categorization per Explore categories (developer, genre, etc.).

```c
struct explore_state
{
   ex_arena arena;
   explore_string_t **by[EXPLORE_CAT_COUNT];
   explore_entry_t *entries;
   playlist_t **playlists;
   uintptr_t *icons;

   unsigned view_levels;
   char view_search[1024];
   uint8_t view_op[EXPLORE_CAT_COUNT];
   bool view_use_split[EXPLORE_CAT_COUNT];
   unsigned view_cats[EXPLORE_CAT_COUNT];
   explore_string_t* view_match[EXPLORE_CAT_COUNT];
   uint32_t view_idx_min[EXPLORE_CAT_COUNT];
   uint32_t view_idx_max[EXPLORE_CAT_COUNT];
};
```

It interacts with the libretrodb database and generates menu entries dynamically based on filters.

Sources: [menu/menu_explore.c:100-139]()

---

## Driver-Specific Input and Navigation Behavior

Each menu driver tailors navigation and input handling according to its UI paradigm:

| Driver       | Navigation Handling Description                                           | Source                    |
|--------------|---------------------------------------------------------------------------|---------------------------|
| **XMB**      | Horizontal "ribbon" layout; includes tab switching with repeat delay of 99ms (XMB_TAB_SWITCH_REPEAT_DELAY). Uses `file_list_t` stack for navigation hierarchy. | [menu/drivers/xmb.c]()    |
| **MaterialUI**| Material Design style scrolling with DPI scaling, momentum using acceleration factors; scroll animations defined by MUI_ANIM_DURATION_SCROLL (166ms). | [menu/drivers/materialui.c]() |
| **Ozone**    | Sidebar and entry list distinction with fixed dimensions; manages on-screen entry tracking and filtering for navigation. | [menu/drivers/ozone.c]()  |
| **RGUI**     | Terminal style fixed-width layout; handles entry value max lengths and input differently for terminal environments. | [menu/drivers/rgui.c]()   |

These implementations use the shared input and navigation APIs but adapt rendering and gesture response accordingly.

---

## Summary

RetroArch's menu input and navigation system is a comprehensive layer managing diverse input sources, hierarchical menu navigation via a robust file list stack, pointer gesture detection optimized by DPI, and search filtering for quick access. It integrates input binding tools and advanced browsing modes like the Explore view for databases. The menu drivers implement specialized behavior suited to their UI paradigms on top of this shared infrastructure.

---

## Mermaid Diagrams

### Input Device and Pointer State Mapping

```mermaid
classDiagram
    class "menu_input_pointer_t" {
        +retro_time_t press_duration
        +float y_accel
        +enum menu_pointer_type type
        +enum menu_input_pointer_press_direction press_direction
        +int16_t x, y, dx, dy
        +uint16_t flags
    }

    class "menu_input_pointer_hw_state_t" {
        +uint16_t flags
        +int16_t x, y
        +int16_t dx, dy
    }

    class "menu_input_mouse_hw_id" {
        <<enumeration>>
        +MENU_MOUSE_X_AXIS
        +MENU_MOUSE_Y_AXIS
        +MENU_MOUSE_LEFT_BUTTON
        +MENU_MOUSE_RIGHT_BUTTON
        +MENU_MOUSE_WHEEL_UP
        +MENU_MOUSE_WHEEL_DOWN
        +MENU_MOUSE_HORIZ_WHEEL_UP
        +MENU_MOUSE_HORIZ_WHEEL_DOWN
    }

    "menu_input_pointer_t" -- "menu_input_pointer_hw_state_t" : encapsulates
    "menu_input_pointer_hw_state_t" <.. "menu_input_mouse_hw_id" : uses
```

Sources: [menu/menu_input.h:100-225]()

---

### Navigation Stack and Menu Entry Flow

```mermaid
flowchart LR
    subgraph Navigation Stack
        direction TB
        ML1[file_list_t: Main Menu]
        ML2[file_list_t: Settings]
        ML3[file_list_t: Video Settings]
    end

    Start[User action] --> |Select Settings| ML2
    ML2 --> |Stack Push| ML3
    ML3 --> |User presses Back| ML2
    ML2 --> |User presses Back| ML1

    subgraph Menu Entry Actions
        entry[menu_entry_t]
        getEntry(menu_entry_get)
        actEntry(menu_entry_action)
    end

    ML3 --> entry --> getEntry --> actEntry
```

Sources: [menu/menu_entries.h:87-182]()

---

# Sources

- menu/menu_input.h:1-274
- menu/menu_entries.h:1-221
- menu/menu_driver.c:90-231
- menu/menu_explore.c:41-139
- menu/menu_driver.h:50-100
- menu/drivers/xmb.c:1-100
- menu/drivers/materialui.c:1-100
- menu/drivers/ozone.c:1-100
- menu/drivers/rgui.c:1-100

---

# Page: Settings Management

# Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/Settings-Checks.yml
- config.def.h
- configuration.c
- configuration.h
- intl/h2json.py
- intl/json2h.py
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- menu/menu_setting.h
- msg_hash.h
- msg_hash_lbl_str.h
- pkg/msvc/RetroArch-msvc2017.sln
- pkg/msvc/RetroArch-msvc2019.sln
- pkg/msvc/msvc-2017/RetroArch-msvc2017.vcxproj.filters
- pkg/msvc/msvc-2017/readme-build-qt.txt
- pkg/msvc/msvc-2019/RetroArch-msvc2019.vcxproj.filters
- pkg/msvc/msvc-2019/readme-build-qt.txt
- retroarch.c
- retroarch.h
- setting_list.h
- tools/msg_hash_name_harness.py
- tools/settings_migrate_group.py
- tools/settings_migrate_selftest.py
- ui/drivers/ui_qt.cpp
- ui/drivers/ui_qt.h
- ui/drivers/ui_qt_widgets.cpp
- ui/drivers/ui_qt_widgets.h

</details>



This document explains how RetroArch manages its configuration settings—covering how settings are defined, displayed in the menu system, and interacted with by users. It details the implementation of the `rarch_setting_t` structure, the `setting_list` interface, and the mapping of settings to configuration keys.

## System Overview

RetroArch's settings management system provides a structured way to define, display, organize, and manipulate configuration options. The system handles different types of settings (boolean, integer, float, string, etc.), organizes them into logical categories, and provides consistent UI interaction.

### Code-to-System Mapping
The following diagram maps high-level system components to their specific code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Config["Configuration Persistence"]
        SettingsUI["Menu Settings UI"]
        SettingEntry["Individual Setting"]
    end

    subgraph "Code Entity Space"
        Config --> configuration_c["configuration.c"]
        Config --> settings_t["struct settings"]
        
        SettingsUI --> menu_setting_c["menu_setting.c"]
        SettingsUI --> menu_displaylist_c["menu_displaylist.c"]
        
        SettingEntry --> rarch_setting_t["struct rarch_setting_t"]
        SettingEntry --> menu_file_list_cbs_t["struct menu_file_list_cbs_t"]
    end
```

Sources:
- [configuration.c:1-50]()
- [configuration.h:125-764]()
- [menu/menu_setting.c:1-100]()
- [menu/menu_displaylist.c:1-100]()
- [menu/menu_cbs.h:1-100]()

## Settings Structure

All RetroArch settings are stored in a single large structure called `settings`, defined in `configuration.h`. This structure organizes settings by their data types to optimize memory layout and access patterns.

```mermaid
graph TD
    Settings["settings (Main Structure)"] --> Bools["bools (Boolean)"]
    Settings --> Ints["ints (Integer)"]
    Settings --> Uints["uints (Unsigned Integer)"]
    Settings --> Floats["floats (Float)"]
    Settings --> Sizes["sizes (size_t)"]
    Settings --> Arrays["arrays (Char Arrays)"]
    Settings --> Paths["paths (File Paths)"]
```

For example, a boolean setting like "Video Fullscreen" is stored in `settings->bools.video_fullscreen`, while a string setting like the video driver name is stored in `settings->arrays.video_driver`.

Sources:
- [configuration.h:125-764]()

## Setting Definition and Registration

Settings are defined and registered using specialized macros in `menu_setting.c`. These macros populate `rarch_setting_t` objects and append them to the `setting_list`.

### The rarch_setting_t Structure
This structure contains the metadata for a single setting, including its type, label, current value pointer, and change handlers.

### Setting Definition Macros
Macros like `CONFIG_BOOL`, `CONFIG_INT`, and `CONFIG_STRING` encapsulate the complexity of setting up a setting with all its properties.

```mermaid
graph LR
    subgraph "Registration Macros"
        CONFIG_BOOL["CONFIG_BOOL"]
        CONFIG_INT["CONFIG_INT"]
        CONFIG_UINT["CONFIG_UINT"]
        CONFIG_FLOAT["CONFIG_FLOAT"]
    end
    
    CONFIG_BOOL --> |"calls"| config_bool["config_bool()"]
    config_bool --> |"populates"| Setting["rarch_setting_t"]
    
    Setting --> Name["Label Enum"]
    Setting --> Type["ST_BOOL, ST_INT, etc."]
    Setting --> Target["Value Pointer"]
    Setting --> Handler["change_handler"]
```

Each setting macro typically requires:
- A pointer to the target variable in `settings`.
- A label enum (from `msg_hash_lbl.h`).
- A default value (from `config.def.h`).
- Optional min/max values and step sizes.
- Read/Write handlers for specific logic.

Sources:
- [menu/menu_setting.c:189-223]()
- [menu/menu_setting.h:1-100]()
- [setting_list.h:1-50]()
- [config.def.h:1-250]()

## Menu Display of Settings

Settings are organized and displayed in the menu through the menu displaylist system. The displaylist generation involves mapping `MENU_ENUM_LABEL` values to their localized strings and sublabels.

### Display Flow
1. **Request**: The user navigates to a settings category.
2. **Controller**: `menu_displaylist_ctl` is called.
3. **Parsing**: The system iterates through the registered settings.
4. **Filtering**: Settings are filtered based on visibility flags (e.g., `SD_FLAG_ADVANCED` if advanced settings are hidden).
5. **Appending**: Valid settings are added to the `file_list_t` used by the menu driver.

Sublabels are handled via the `menu_cbs_sublabel` interface, which looks up help text or status information associated with a specific menu entry.

Sources:
- [menu/menu_displaylist.c:170-242]()
- [menu/cbs/menu_cbs_sublabel.c:70-105]()
- [intl/msg_hash_us.h:74-148]()

## Value Modification and Persistence

### User Interaction
Users interact with settings primarily through the `action_left` and `action_right` callbacks defined in the `menu_file_list_cbs_t` structure.

- **Boolean Settings**: Toggles the value using `configuration_set_bool`.
- **Numeric Settings**: Increments/decrements using `configuration_set_uint` or `configuration_set_int`.
- **String/Path Settings**: Triggers `action_ok` to open a keyboard or file browser.

### Persistence Logic
RetroArch uses a key-value pair system for persistence. When a setting is modified via the `configuration_set_*` macros, it is marked with `SETTINGS_FLG_MODIFIED`.

```mermaid
sequenceDiagram
    participant User
    participant Menu as Menu Driver
    participant CBS as menu_cbs_ok.c / menu_cbs_right.c
    participant Settings as settings structure
    participant Disk as retroarch.cfg

    User->>Menu: Press Right on Setting
    Menu->>CBS: action_right()
    CBS->>Settings: configuration_set_uint()
    Note over Settings: SETTINGS_FLG_MODIFIED bit set
    Note over Settings: On Quit or Manual Save
    Settings->>Disk: config_save_file()
```

Sources:
- [configuration.h:42-70]()
- [menu/cbs/menu_cbs_ok.c:177-233]()
- [configuration.c:97-104]()

## Overrides and Contextual Settings

RetroArch supports a hierarchical configuration system where global settings can be overridden at different levels:
1. **Global**: `retroarch.cfg`
2. **Core**: Core-specific overrides.
3. **Directory**: Content directory overrides.
4. **Game**: Game-specific overrides.

The `override_type` enum defines these levels, and `retroarch_override_setting_set` allows the system to lock specific settings during a session to prevent them from being overwritten by global saves.

Sources:
- [configuration.h:83-90]()
- [retroarch.h:122-126]()
- [configuration.c:105-145]()

## Key Functions and Entities

| Function/Entity | Role |
| :--- | :--- |
| `rarch_setting_t` | The core structure representing a single setting's metadata. |
| `setting_list_t` | A dynamic list structure containing all registered `rarch_setting_t` objects. |
| `config_get_ptr()` | Returns a pointer to the global `settings` instance. |
| `MSG_HASH` | Macro used to map settings to localized strings and help text. |
| `configuration_set_bool` | Macro that updates a boolean setting and marks the config as modified. |

Sources:
- [setting_list.h:1-100]()
- [configuration.h:42-70]()
- [msg_hash.h:54-83]()
- [retroarch.c:189-210]()

---

# Page: Menu Callback System

# Menu Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.def.h
- configuration.c
- configuration.h
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_get_value.c
- menu/cbs/menu_cbs_left.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_right.c
- menu/cbs/menu_cbs_start.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h

</details>



The Menu Callback System provides the flexible event handling mechanism that allows menu entries to respond to user input. It uses function pointers to decouple menu item behavior from the menu navigation framework, enabling different menu entries to perform different actions in response to the same input events (OK, Cancel, Left, Right, Start, etc.).

For information about how menu entries are generated and displayed, see [6.1 Display List Generation](). For details on menu input processing, see [6.3 Menu Input and Navigation](). For the settings data model, see [6.4 Settings Management]().

## System Overview

Each menu entry maintains a set of callback function pointers through the `menu_file_list_cbs_t` structure. When a user performs an action (pressing a button, scrolling, etc.), the menu system invokes the appropriate callback function for the currently selected entry. This architecture allows identical input events to trigger different behaviors depending on the context and entry type.

The callback system handles:
- **Action handlers**: Responding to user button presses (OK, Cancel, directional input, Start).
- **Display handlers**: Generating text for values, sublabels, and titles.
- **Navigation handlers**: Controlling menu flow and list transitions via deferred pushes.

### Menu Callback System Architecture
```mermaid
graph TB
    subgraph "Menu Entry Data"
        Entry["file_list_t entry"]
        CBS["menu_file_list_cbs_t*<br/>Callback structure"]
    end
    
    subgraph "Callback Function Pointers"
        ActionOK["action_ok()<br/>Confirm/select entry"]
        ActionCancel["action_cancel()<br/>Back/cancel"]
        ActionLeft["action_left()<br/>Decrease value"]
        ActionRight["action_right()<br/>Increase value"]
        ActionStart["action_start()<br/>Reset to default"]
        GetValue["get_value()<br/>Display current value"]
        GetTitle["get_title()<br/>Display entry title"]
        Sublabel["sublabel()<br/>Display description"]
        DeferredPush["deferred_push()<br/>Navigate to sublist"]
    end
    
    subgraph "Initialization"
        MenuCBSInit["menu_cbs_init()<br/>Initialize callbacks for entry"]
        BindByType["menu_cbs_init_bind_*()<br/>Type-specific binding"]
    end
    
    Entry --> CBS
    CBS --> ActionOK
    CBS --> ActionCancel
    CBS --> ActionLeft
    CBS --> ActionRight
    CBS --> ActionStart
    CBS --> GetValue
    CBS --> GetTitle
    CBS --> Sublabel
    CBS --> DeferredPush
    
    MenuCBSInit --> BindByType
    BindByType --> CBS
```
Sources: [menu/menu_cbs.h:67-201](), [menu/menu_displaylist.c:91-91]()

## Callback Types

The system defines several categories of callbacks, each serving a distinct purpose in menu interaction.

### Action Callbacks

Action callbacks respond to user input and modify state or trigger navigation.

| Callback | Purpose | Common Usage |
|----------|---------|--------------|
| `action_ok` | Confirm/activate entry | Load content, apply setting, navigate to submenu |
| `action_cancel` | Cancel/go back | Return to previous menu, discard changes |
| `action_left` | Decrease/previous | Decrement setting value, cycle options backward |
| `action_right` | Increase/next | Increment setting value, cycle options forward |
| `action_start` | Reset/default | Restore default setting value |
| `action_select` | Alternative action | Open input binding dialog, show help |

### Display Callbacks

Display callbacks generate text strings shown in the menu UI.

| Callback | Purpose | Return Value |
|----------|---------|--------------|
| `action_get_value` | Current value text | String representation of setting value (e.g., "ON", "1920x1080") |
| `action_get_title` | Entry title | Menu entry title text |
| `action_sublabel` | Description text | Detailed description shown below entry |

### Navigation Callbacks

Navigation callbacks control menu flow and list population.

| Callback | Purpose | Behavior |
|----------|---------|----------|
| `deferred_push` | Submenu generation | Populate and navigate to a new display list |
| `refresh` | List update | Regenerate current menu list |

Sources: [menu/menu_cbs.h:67-201]()

## Callback Structure

The `menu_file_list_cbs_t` structure stores all callback function pointers for a menu entry. It acts as the bridge between the menu's data representation and its interactive logic.

### Callback Structure Layout
```mermaid
graph LR
    subgraph "menu_file_list_cbs_t Structure"
        ActionGroup["Action Callbacks"]
        DisplayGroup["Display Callbacks"]
        NavGroup["Navigation Callbacks"]
        MetaGroup["Metadata"]
        
        ActionGroup --> ActionOK["action_ok"]
        ActionGroup --> ActionCancel["action_cancel"]
        ActionGroup --> ActionLeft["action_left"]
        ActionGroup --> ActionRight["action_right"]
        ActionGroup --> ActionStart["action_start"]
        
        DisplayGroup --> GetValue["action_get_value"]
        DisplayGroup --> GetTitle["action_get_title"]
        DisplayGroup --> Sublabel["action_sublabel"]
        
        NavGroup --> DeferredPush["deferred_push"]
        NavGroup --> Refresh["refresh"]
        
        MetaGroup --> SettingPtr["setting<br/>rarch_setting_t*"]
        MetaGroup --> EnumIdx["enum_idx"]
    end
```
Sources: [menu/menu_cbs.h:67-201]()

## Callback Initialization

Callbacks are initialized when menu entries are created. The initialization process binds specific callback functions based on the entry's type, label, and context. This is typically handled via `menu_cbs_init()`.

### Callback Initialization Sequence
```mermaid
sequenceDiagram
    participant Display as menu_displaylist.c
    participant Entry as file_list_t
    participant Init as menu_cbs.c
    participant BindOK as menu_cbs_ok.c
    participant BindLeft as menu_cbs_left.c
    participant BindValue as menu_cbs_get_value.c
    participant BindSublabel as menu_cbs_sublabel.c
    
    Display->>Entry: Append menu entry
    Display->>Init: menu_cbs_init(entry, type, label)
    
    Init->>BindOK: menu_cbs_init_bind_ok()
    BindOK->>BindOK: Check entry label/type
    BindOK->>BindOK: Set action_ok pointer
    BindOK-->>Init: Done
    
    Init->>BindLeft: menu_cbs_init_bind_left()
    BindLeft->>BindLeft: Determine setting type
    BindLeft-->>Init: Done
    
    Init->>BindValue: menu_cbs_init_bind_get_string_representation()
    BindValue->>BindValue: Set action_get_value pointer
    BindValue-->>Init: Done
    
    Init->>BindSublabel: menu_cbs_init_bind_sublabel()
    BindSublabel->>BindSublabel: Lookup sublabel enum
    BindSublabel-->>Init: Done
    
    Init-->>Display: Entry callbacks ready
```
Sources: [menu/menu_displaylist.c:91-91](), [menu/cbs/menu_cbs_ok.c:155-243]()

### Initialization by Entry Type

The callback initialization examines multiple attributes of a menu entry to determine which callback functions to bind:

1. **Label-based binding**: String label matching (e.g., `MENU_ENUM_LABEL_CORE_LIST`).
2. **Type-based binding**: Numeric type matching (e.g., `FILE_TYPE_DIRECTORY`).
3. **Enum-based binding**: Enumeration value matching (e.g., `MENU_ENUM_LABEL_VIDEO_DRIVER`).

Sources: [menu/cbs/menu_cbs_ok.c:250-539]()

## Action Callback Implementations

### Action OK Callbacks
The OK action handles confirmation, navigation, and state changes. Common patterns include `generic_action_ok_command()` for event dispatching and `generic_action_ok_displaylist_push()` for menu navigation.

### Common Action OK Patterns
```mermaid
graph TB
    subgraph "Action OK Implementation"
        OKFile["menu/cbs/menu_cbs_ok.c"]
    end
    
    subgraph "Common OK Action Patterns"
        Pattern1["generic_action_ok_command()<br/>Execute command event"]
        Pattern2["generic_action_ok_displaylist_push()<br/>Navigate to submenu"]
        Pattern3["action_ok_download_generic()<br/>Download content"]
        Pattern4["action_ok_load_*()<br/>Load file/preset/config"]
    end
    
    OKFile --> Pattern1
    OKFile --> Pattern2
    OKFile --> Pattern3
    OKFile --> Pattern4
    
    Pattern1 --> Cmd["command_event()"]
    Pattern2 --> Display["menu_displaylist_ctl()"]
    Pattern3 --> Task["task_push_http_transfer()"]
```
Sources: [menu/cbs/menu_cbs_ok.c:168-175](), [menu/cbs/menu_cbs_ok.c:212-227]()

### Action Left/Right Callbacks
Left and right actions typically modify setting values. The implementation uses helper functions that understand different setting types, such as `setting_uint_action_left_default()`.

Sources: [menu/cbs/menu_cbs_left.c:1-100](), [menu/cbs/menu_cbs_right.c:1-100]()

## Display Callback Implementations

### Get Value Callbacks
The `action_get_value` callback returns the current value of a setting as a display string.

### Get Value String Formatting
```mermaid
graph TB
    GetValue["action_get_value callback invoked"]
    
    GetValue --> CheckType["Determine setting type"]
    
    CheckType --> FormatBool["Format boolean:<br/>ON/OFF"]
    CheckType --> FormatUint["Format unsigned int:<br/>snprintf()"]
    CheckType --> FormatEnum["Format enum:<br/>msg_hash_to_str()"]
    
    FormatBool --> Return["Return formatted string"]
    FormatUint --> Return
    FormatEnum --> Return
```
Sources: [menu/cbs/menu_cbs_get_value.c:126-142](), [menu/cbs/menu_cbs_get_value.c:161-178]()

### Sublabel Callbacks
Sublabel callbacks provide detailed descriptions for menu entries. These are typically bound to message hash enums using the `DEFAULT_SUBLABEL_MACRO`.

### Sublabel Generation
```mermaid
graph LR
    Sublabel["action_sublabel callback"]
    
    Sublabel --> StaticSublabel["Static sublabel:<br/>msg_hash_to_str()"]
    Sublabel --> DynamicSublabel["Dynamic sublabel:<br/>Context-specific text"]
    
    DynamicSublabel --> CoreInfo["menu_action_sublabel_file_browser_core"]
    DynamicSublabel --> Contentless["menu_action_sublabel_contentless_core"]
    
    StaticSublabel --> Return["Return sublabel string"]
    CoreInfo --> Return
    Contentless --> Return
```
Sources: [menu/cbs/menu_cbs_sublabel.c:70-75](), [menu/cbs/menu_cbs_sublabel.c:77-105](), [menu/cbs/menu_cbs_sublabel.c:107-190]()

## Example: Settings Entry Callbacks

A typical boolean setting entry demonstrates the full callback system interaction.

### Boolean Setting Callback Chain
```mermaid
graph TB
    Setting["Boolean Setting Entry"]
    
    Setting --> ActionLeft["action_left:<br/>Toggle Value"]
    Setting --> ActionRight["action_right:<br/>Toggle Value"]
    Setting --> ActionStart["action_start:<br/>Reset to Default"]
    Setting --> GetValue["action_get_value:<br/>'ON' / 'OFF'"]
    Setting --> Sublabel["action_sublabel:<br/>Description text"]
    
    ActionLeft --> ChangeHandler["Call setting->change_handler()"]
    ChangeHandler --> MarkModified["settings->flags |= SETTINGS_FLG_MODIFIED"]
```
Sources: [configuration.h:48-52](), [configuration.h:99-101]()

---

# Page: Thumbnails and Visual Elements

# Thumbnails and Visual Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gfx/drivers_font_renderer/coretext.c
- gfx/drivers_font_renderer/freetype.c
- gfx/drivers_font_renderer/stb.c
- gfx/font_driver.c
- gfx/font_driver.h
- gfx/gfx_animation.c
- gfx/gfx_animation.h
- gfx/gfx_display.c
- gfx/gfx_display.h
- gfx/gfx_thumbnail.c
- gfx/gfx_thumbnail.h
- gfx/gfx_widgets.c
- gfx/gfx_widgets.h
- gfx/video_defines.h
- gfx/widgets/gfx_widget_achievement_popup.c
- gfx/widgets/gfx_widget_generic_message.c
- gfx/widgets/gfx_widget_leaderboard_display.c
- gfx/widgets/gfx_widget_libretro_message.c
- gfx/widgets/gfx_widget_load_content_animation.c
- gfx/widgets/gfx_widget_progress_message.c
- gfx/widgets/gfx_widget_screenshot.c
- gfx/widgets/gfx_widget_volume.c
- libretro-common/formats/data_transfer.c
- libretro-common/include/formats/data_transfer.h
- libretro-common/include/memmap.h
- libretro-common/memmap/memmap.c
- libretro-common/samples/formats/data_transfer/Makefile
- libretro-common/samples/formats/data_transfer/data_transfer_prefix_test.c
- libretro-common/samples/formats/data_transfer/data_transfer_source_test.c
- libretro-common/samples/formats/data_transfer/data_transfer_window_test.c
- samples/gfx/font_lifecycle/Makefile
- samples/gfx/font_lifecycle/font_create_test.c
- samples/gfx/font_lifecycle/font_lifecycle_test.c
- samples/gfx/font_lifecycle/stubs_retroarch.c
- samples/gfx/gfx_thumbnail_anim/stubs_retroarch.c
- samples/gfx/gfx_thumbnail_preview/.gitignore
- samples/gfx/gfx_thumbnail_preview/Makefile
- samples/gfx/gfx_thumbnail_preview/gfx_thumbnail_preview_test.c
- samples/gfx/gfx_thumbnail_preview/harness.h
- samples/gfx/gfx_thumbnail_preview/mkfixtures.py
- samples/gfx/gfx_thumbnail_preview/settings_layout_uut.c
- samples/gfx/gfx_thumbnail_preview/stubs_retroarch.c
- settings/settings_def_notification_font_path.h
- settings/settings_def_notification_positions.h

</details>



**Purpose and Scope**

This page documents RetroArch's thumbnail loading pipeline, visual asset management, icon systems, and the `gfx_widgets` subsystem. It covers the technical implementation of asynchronous image loading, font rendering backends, and the ticker animation system used for on-screen notifications and menu elements.

## Thumbnail System Overview

The thumbnail system provides asynchronous loading and display of preview images for playlist entries, savestates, and other content.

### Core Thumbnail Architecture

```mermaid
graph TB
    subgraph "Thumbnail Management [gfx/gfx_thumbnail.c]"
        ThumbPath["gfx_thumbnail_path_data_t<br/>Path Management"]
        ThumbStruct["gfx_thumbnail_t<br/>Thumbnail Container"]
        ThumbState["gfx_thumbnail_status<br/>PENDING/AVAILABLE/MISSING"]
    end
    
    subgraph "Task System Integration [tasks/task_image.c]"
        ImageTask["task_push_image_load()<br/>tasks/task_image.c"]
        NBIOHandle["nbio_image_handle<br/>Image Loading State"]
        ImageHandler["task_image_load_handler()<br/>Task Processor"]
    end
    
    subgraph "Image Processing [libretro-common/formats]"
        ImageTransfer["image_transfer_new()<br/>Format Detection"]
        FormatProc["Format-Specific Processing<br/>rjpeg_process_image()<br/>rpng_process_image()"]
        TextureConv["image_texture_color_convert()<br/>RGBA Conversion"]
    end
    
    ThumbPath --> ThumbStruct
    ThumbStruct --> ThumbState
    
    ThumbState --> ImageTask
    ImageTask --> NBIOHandle
    NBIOHandle --> ImageHandler
    
    ImageHandler --> ImageTransfer
    ImageTransfer --> FormatProc
    FormatProc --> TextureConv
    
    TextureConv --> GPU["video_driver_texture_load()"]
```

Sources: [gfx/gfx_thumbnail.c:130-142](), [gfx/gfx_thumbnail.h:1-100](), [gfx/gfx_thumbnail.c:192-206]()

### Loading and Synchronization
Thumbnail status is synchronized across threads using atomic operations to ensure the video thread sees valid texture data once the status is set to `AVAILABLE`. Reads and writes go through the `retro_atomic` API because the `.status` field is atomically-typed [gfx/gfx_thumbnail.c:74-98]().

| Macro | Implementation | Purpose |
|-------|----------------|---------|
| `GFX_THUMB_STATUS_STORE` | `retro_atomic_store_release_int` | Publishes texture/width/height writes [gfx/gfx_thumbnail.c:112-116]() |
| `GFX_THUMB_STATUS_LOAD` | `retro_atomic_load_acquire_int` | Pairs with store to ensure visibility [gfx/gfx_thumbnail.c:118-122]() |

Sources: [gfx/gfx_thumbnail.c:74-126]()

## The Widget Subsystem (gfx_widgets)

The `gfx_widgets` system handles high-quality on-screen overlays including achievement popups, volume bars, and task progress indicators. Unlike the standard OSD, widgets support complex animations and theme-aware scaling.

### Widget Architecture and Components

```mermaid
classDiagram
    class dispgfx_widget_t {
        +fifo_buffer_t msg_queue
        +disp_widget_msg_t* current_msgs
        +gfx_widget_fonts_t gfx_widget_fonts
        +uintptr_t gfx_widgets_icons_textures
        +unsigned last_video_width
        +unsigned last_video_height
    }
    class disp_widget_msg_t {
        +char* msg
        +retro_task_t* task_ptr
        +float msg_transition_animation
        +float alpha
        +float unfold
        +int8_t task_progress
    }
    class gfx_widget_t {
        +init()
        +free()
        +context_reset()
        +context_destroy()
        +layout()
        +frame()
    }
    dispgfx_widget_t "1" *-- "4" disp_widget_msg_t : current_msgs
    dispgfx_widget_t ..> gfx_widget_t : executes
```

Sources: [gfx/gfx_widgets.h:198-250](), [gfx/gfx_widgets.h:171-196](), [gfx/gfx_widgets.c:93-110]()

### Key Widget Implementations
RetroArch defines a standard list of widgets processed during the video frame [gfx/gfx_widgets.c:93-110]():

*   **Achievement Popups**: Managed via `gfx_widget_achievement_popup`, handling a queue of unlocked achievements with "unfold" animations [gfx/gfx_widgets.c:103]().
*   **Screenshots**: Handles the "flash" effect and thumbnail preview of captured frames [gfx/gfx_widgets.c:99]().
*   **Load Content Animation**: Provides the sliding "system and core" intro animation when starting content [gfx/widgets/gfx_widget_load_content_animation.c:40-48]().
*   **Volume/Mute**: Displays horizontal bars for audio level changes [gfx/gfx_widgets.c:101]().

Sources: [gfx/gfx_widgets.c:93-110](), [gfx/widgets/gfx_widget_load_content_animation.c:40-96]()

## Font Rendering and Backends

RetroArch abstracts font rendering through the `font_renderer_driver_t` and `font_renderer_t` interfaces, supporting both rasterized bitmap fonts and vector-based fonts via FreeType or STB.

### Font Pipeline

```mermaid
graph LR
    subgraph "Frontend API [gfx/font_driver.c]"
        Init["font_driver_init_first()"]
        Render["font_driver_render_msg()"]
    end
    
    subgraph "Render Backends [gfx/font_driver.h]"
        GL["gfx_display_ctx_gl"]
        VK["gfx_display_ctx_vulkan"]
        D3D["gfx_display_ctx_d3d11"]
    end
    
    subgraph "Glyph Providers [gfx/font_driver.h]"
        FT["freetype_renderer_driver"]
        STB["stb_renderer_driver"]
        BMP["bitmap_renderer_driver"]
    end
    
    Init --> Render
    Render --> GL
    GL --> FT
    GL --> STB
```

Sources: [gfx/font_driver.h:32-48](), [gfx/font_driver.h:52-110](), [gfx/font_driver.h:112-139]()

### Shared Font Memory Management
RetroArch optimizes memory by sharing font file bytes. Multiple fonts built from the same file (e.g., different sizes) share a single buffer via `font_file_ref_t` [gfx/font_driver.c:34-59]().
*   **Locking**: Uses `retro_atomic_cas_int` for a race-free spinlock during font initialization [gfx/font_driver.c:91-100]().
*   **Borrowing**: Renderers like FreeType "borrow" the font data, allowing the frontend to free the buffer only after the last font instance is destroyed [gfx/font_driver.h:98-109]().

Sources: [gfx/font_driver.c:34-100](), [gfx/font_driver.h:98-109]()

### Renderer Drivers
| Backend | Capability | Implementation File |
|---------|------------|---------------------|
| **FreeType** | High-quality vector glyphs, FontConfig support | `gfx/drivers_font_renderer/freetype.c` [gfx/drivers_font_renderer/freetype.c:85-97]() |
| **STB** | Cleanroom TrueType rasterizer with SSE2/NEON resolve | `gfx/drivers_font_renderer/stb.c` [gfx/drivers_font_renderer/stb.c:32-51]() |

Sources: [gfx/drivers_font_renderer/freetype.c:85-97](), [gfx/drivers_font_renderer/stb.c:32-51]()

## Display and Scaling (gfx_display)

The `gfx_display` module handles low-level primitive drawing and coordinate transformations.

### DPI-Aware Scaling
RetroArch uses a "fuzzy" scaling logic to determine the appropriate UI size across different display types [gfx/gfx_display.c:125-215]():
1.  **Baseline**: Targets a 1080p display (`DIAGONAL_PIXELS_1080P`) [gfx/gfx_display.h:40]().
2.  **Monitor Mode** (<= 24"): Uses fixed DPI scaling based on `REFERENCE_DPI` (96.0) [gfx/gfx_display.c:43]().
3.  **TV Mode** (> 32"): Uses pixel-relative scaling (fixed fraction of screen).
4.  **Transition Area** (24" - 32"): Linearly interpolates between DPI and pixel scaling [gfx/gfx_display.c:213-216]().

Sources: [gfx/gfx_display.c:41-43](), [gfx/gfx_display.c:125-216](), [gfx/gfx_display.h:36-40]()

### Coordinate Systems
The `gfx_display_ctx_draw_t` structure defines the metadata for a single draw call, including textures, vertices, and the `pipeline_id` for specialized shaders [gfx/gfx_display.h:145-164]().

Sources: [gfx/gfx_display.h:145-164]()

## Animation and Ticker System

Visual elements use a centralized animation system to handle transitions and text scrolling.

### Ticker Animation
The ticker system allows long text (e.g., song titles or long file names) to scroll within a fixed width.
*   **State Management**: Tracks `ticker_idx`, `ticker_slow_idx`, and `ticker_pixel_idx` for smooth scrolling [gfx/gfx_animation.c:32-44]().
*   **Easing**: Supports multiple easing functions including `linear`, `in_out_quad`, `in_cubic`, and `out_expo` [gfx/gfx_animation.c:52-235]().

### Widget Layout Update
When icons are loaded or the screen resolution changes, `gfx_widgets_update_icon_layout()` recomputes padding, scissor start positions, and text offsets to ensure visual consistency [gfx/gfx_widgets.c:55-87]().

Sources: [gfx/gfx_widgets.c:55-87](), [gfx/gfx_animation.c:32-235](), [gfx/gfx_widgets.h:171-196]()

---

# Page: Content Management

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

# Page: Task System

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CODING-GUIDELINES
- Doxyfile
- audio/audio_thread_wrapper.c
- cores/libretro-webm/webm_core.c
- libretro-common/Makefile.test
- libretro-common/compat/compat_ifaddrs.c
- libretro-common/compat/fopen_utf8.c
- libretro-common/dynamic/dylib.c
- libretro-common/file/file_path_io.c
- libretro-common/file/nbio/nbio_intf.c
- libretro-common/file/nbio/nbio_linux.c
- libretro-common/file/nbio/nbio_stdio.c
- libretro-common/file/nbio/nbio_unixmmap.c
- libretro-common/file/nbio/nbio_windowsmmap.c
- libretro-common/formats/image_texture.c
- libretro-common/formats/image_transfer.c
- libretro-common/formats/mp4/rmp4.c
- libretro-common/formats/mp4/rmp4_video.c
- libretro-common/formats/webm/rwebm.c
- libretro-common/formats/webm/rwebm_video.c
- libretro-common/include/clamping.h
- libretro-common/include/compat/fnmatch.h
- libretro-common/include/compat/fopen_utf8.h
- libretro-common/include/compat/getopt.h
- libretro-common/include/compat/ifaddrs.h
- libretro-common/include/file/nbio.h
- libretro-common/include/formats/image.h
- libretro-common/include/formats/rmp4.h
- libretro-common/include/formats/rmp4_video.h
- libretro-common/include/formats/rwebm.h
- libretro-common/include/formats/rwebm_video.h
- libretro-common/include/net/net_ifinfo.h
- libretro-common/include/queues/task_queue.h
- libretro-common/include/rthreads/rthreads.h
- libretro-common/net/net_ifinfo.c
- libretro-common/queues/task_queue.c
- libretro-common/rthreads/rthreads.c
- libretro-common/samples/file/nbio/Makefile
- libretro-common/samples/file/nbio/nbio_test.c
- tasks/task_file_transfer.c
- tasks/task_file_transfer.h
- tasks/task_image.c
- tasks/tasks_internal.h

</details>



The task system provides asynchronous execution of long-running operations in RetroArch. It manages a queue of tasks that can run on background threads or be processed incrementally on the main thread, handling operations such as content loading, HTTP transfers, image processing, and archive decompression. The system provides progress tracking, cancellation support, and completion callbacks.

## Purpose and Architecture

The task system decouples time-consuming operations from the main execution loop, allowing RetroArch to remain responsive during operations like downloading files, loading large archives, or processing images. Tasks are managed through a centralized queue that handles scheduling, progress reporting, and cleanup.

### Core Task Queue Architecture

```mermaid
graph TB
    subgraph "Task Queue Core (task_queue.c)"
        TQ["task_queue_t<br/>(tasks_running / tasks_finished)"]
        TPush["task_queue_push()"]
        TFind["task_queue_find()"]
        TGather["retro_task_internal_gather()"]
    end
    
    subgraph "Task Structure (task_queue.h)"
        RT["retro_task_t"]
        Handler["handler()<br/>Per-frame execution"]
        Callback["callback()<br/>Completion"]
        Cleanup["cleanup()<br/>Resource free"]
        State["void *state<br/>Task-specific data"]
        UserData["void *user_data"]
        Flags["flags<br/>FINISHED/CANCELLED/MUTE"]
        Progress["progress<br/>-1 or 0-100"]
    end
    
    subgraph "Threading (rthreads.c)"
        Worker["worker_thread"]
        WLoop["task_queue_handler()"]
        Lock["running_lock / finished_lock"]
    end
    
    TPush --> TQ
    WLoop --> Handler
    Handler --> RT
    TGather --> Callback
    TGather --> Cleanup
    
    TQ -.protected by.-> Lock
    Worker -.runs.-> WLoop
```

**Sources:** [libretro-common/queues/task_queue.c:46-50](), [libretro-common/include/queues/task_queue.h:133-210](), [libretro-common/queues/task_queue.c:68-92]()

The task queue maintains two primary lists: `tasks_running` and `tasks_finished` [libretro-common/queues/task_queue.c:68-69](). When threading is enabled via `HAVE_THREADS`, a dedicated worker thread executes handlers from the running queue [libretro-common/queues/task_queue.c:89-90](), while the main thread periodically calls `retro_task_internal_gather()` to process completions and execute callbacks [libretro-common/queues/task_queue.c:212-224]().

### Task Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Created: task_init()
    Created --> Queued: task_queue_push()
    
    Queued --> Running: task_queue_put(tasks_running)
    
    Running --> Running: handler() executes pass
    Running --> Finished: handler() sets<br/>RETRO_TASK_FLG_FINISHED
    Running --> Cancelled: task_queue_cancel()<br/>RETRO_TASK_FLG_CANCELLED
    
    Finished --> FinishedQueue: Move to tasks_finished
    Cancelled --> FinishedQueue: Move to tasks_finished
    
    FinishedQueue --> CallbackExecuted: retro_task_internal_gather()
    CallbackExecuted --> Cleanup: cleanup() invoked
    Cleanup --> [*]: Task freed
```

**Sources:** [libretro-common/queues/task_queue.c:155-188](), [libretro-common/queues/task_queue.c:212-224](), [libretro-common/include/queues/task_queue.h:104-124]()

Each task progresses through distinct lifecycle phases defined by the `retro_task_flags` enum [libretro-common/include/queues/task_queue.h:96-124]().

## Task Structure and Components

The `retro_task_t` structure defines the interface for all units of work.

### Task Components

| Component | Type | Purpose |
|-----------|------|---------|
| `handler` | `retro_task_handler_t` | Main body of work; called repeatedly until finished [libretro-common/include/queues/task_queue.h:158]() |
| `callback` | `retro_task_callback_t` | Executed on the main thread after the task finishes [libretro-common/include/queues/task_queue.h:174]() |
| `cleanup` | `retro_task_handler_t` | Final resource release after callback [libretro-common/include/queues/task_queue.h:184]() |
| `state` | `void *` | Persistent state for the task's lifetime [libretro-common/include/queues/task_queue.h:206]() |
| `task_data` | `void *` | Data returned from task to callback [libretro-common/include/queues/task_queue.h:192]() |
| `progress` | `int8_t` | Completion percentage (-1 = indeterminate) [libretro-common/include/queues/task_queue.h:225]() |
| `when` | `retro_time_t` | Scheduled start time in microseconds [libretro-common/include/queues/task_queue.h:144]() |

**Sources:** [libretro-common/include/queues/task_queue.h:133-240]()

## Threading and Non-Blocking I/O

The task system relies on `rthreads` for background execution and `NBIO` for asynchronous file access.

### Threading Model

RetroArch uses a platform-agnostic threading abstraction (`sthread_t`) defined in `rthreads.c` [libretro-common/rthreads/rthreads.c:134-142]().

*   **Worker Thread:** If `HAVE_THREADS` is defined, the system spawns a `worker_thread` to process tasks [libretro-common/queues/task_queue.c:89]().
*   **Synchronization:** Access to the queues is protected by multiple locks: `running_lock`, `finished_lock`, and `property_lock` (`slock_t`) [libretro-common/queues/task_queue.c:84-87]().
*   **Generation Counter Pattern:** Used extensively in the menu system (e.g., `menu_ctx_driver_t`) to invalidate stale tasks. Tasks check their local generation against a global counter; if they mismatch, the task is typically invalidated to prevent stale callbacks from modifying state.

**Sources:** [libretro-common/queues/task_queue.c:82-92](), [libretro-common/rthreads/rthreads.c:134-151]()

### Non-Blocking I/O (NBIO)

The NBIO subsystem allows tasks to perform file I/O without stalling the worker thread or the main loop. A shared per-frame I/O window is implemented in `task_file_transfer.c` to bound work per tick [tasks/tasks_internal.h:60-72]().

```mermaid
graph LR
    NBIO["NBIO Interface<br/>(nbio_intf.c)"]
    Linux["nbio_linux.c<br/>(io_submit/io_getevents)"]
    Stdio["nbio_stdio.c<br/>(fread/fwrite chunks)"]
    MmapUnix["nbio_unixmmap.c<br/>(mmap/MAP_SHARED)"]
    MmapWin["nbio_windowsmmap.c<br/>(CreateFileMapping)"]
    
    NBIO --> Linux
    NBIO --> Stdio
    NBIO --> MmapUnix
    NBIO --> MmapWin
```

**Sources:** [libretro-common/file/nbio/nbio_stdio.c:48-63](), [tasks/tasks_internal.h:53-58](), [tasks/task_file_transfer.c:89-96]()

| Backend | Mechanism | Best For |
|---------|-----------|----------|
| **Stdio** | `fread`/`fwrite` in 64KB chunks | Portability; uses `NBIO_DEFAULT_CHUNK_SIZE` [libretro-common/file/nbio/nbio_stdio.c:44-47]() |
| **Budgeted I/O** | `nbio_budget_t` | Spreading I/O over frames to avoid frame drops [tasks/tasks_internal.h:73-78]() |

### NBIO Lifecycle in Tasks

Handlers that perform bounded work per tick use the `nbio_budget_t` pattern:
1.  **Open:** `task_nbio_slice_open(nbio_budget_t *b)` claims a share of the per-frame window [tasks/tasks_internal.h:80]().
2.  **Budget Check:** `task_nbio_slice_within_budget(void *ud, size_t avail, size_t len)` is consulted between work items [tasks/tasks_internal.h:84]().
3.  **Iterate:** `data_transfer_iterate_while` performs the actual I/O until the budget is spent [tasks/task_file_transfer.c:147-148]().
4.  **Close:** `task_nbio_slice_close(nbio_budget_t *b)` charges back the time spent [tasks/tasks_internal.h:81]().

**Sources:** [tasks/tasks_internal.h:60-85](), [tasks/task_file_transfer.c:130-156]()

## Task Handler Patterns

Handlers are the core logic of a task. They must be re-entrant and non-blocking.

### Image Processing Task

Image tasks (PNG, JPEG, WebP, etc.) use a specialized handle `nbio_image_handle` to manage incremental decoding [tasks/task_image.c:60-73](). They use a shared `image_decode_slice` to prevent multiple concurrent decodes from saturating the CPU in a single frame [tasks/task_image.c:77-109]().

```c
static int task_image_process(
      struct nbio_image_handle *image,
      unsigned *width,
      unsigned *height)
{
   // Iteratively decodes pixels until IMAGE_PROCESS_END
   return image_transfer_process(
         image->handle, image->type,
         &image->ti.pixels, image->size, width, height,
         image->ti.supports_rgba);
}
```

**Sources:** [tasks/task_image.c:166-188](), [libretro-common/include/formats/image.h:35-47]()

### Progress and Messaging

The system uses `task_queue_push_progress()` to update the UI [libretro-common/queues/task_queue.c:115](). If `task->title` is set and the task is not muted, it pushes status messages (e.g., "100%: Task finished") to the frontend [libretro-common/queues/task_queue.c:124-141](). Platform-specific indicators (like Win32 taskbar progress) are handled via `task_window_progress_cb` [tasks/task_file_transfer.c:42-49]().

**Sources:** [libretro-common/queues/task_queue.c:115-153](), [tasks/tasks_internal.h:96]()

## Internal Implementation Details

### Task Queue Management

The `task_queue_put` function ensures that tasks are inserted in chronological order based on their `when` timestamp [libretro-common/queues/task_queue.c:155-188](). This allows for scheduled tasks that do not run immediately.

### Memory Management

*   **Task Structure:** Managed by the queue and retired in `retro_task_internal_retire_callback` [libretro-common/queues/task_queue.c:212]().
*   **Cleanup:** The `cleanup` handler is where the task releases its internal `state` [libretro-common/queues/task_queue.c:203-211](). This is split from the callback to avoid race conditions with concurrent `find()` operations [libretro-common/queues/task_queue.c:203-211]().

**Sources:** [libretro-common/queues/task_queue.c:191-224](), [libretro-common/include/queues/task_queue.h:177-184]()

---

# Page: Content Loading Pipeline

# Content Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- command.c
- command.h
- config.def.keybinds.h
- content.h
- gfx/video_driver.c
- gfx/video_driver.h
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- libretro-common/cdrom/cdrom.c
- libretro-common/encodings/encoding_utf.c
- libretro-common/encodings/encoding_vcdiff.c
- libretro-common/file/archive_file.c
- libretro-common/file/archive_file_7z.c
- libretro-common/file/archive_file_zlib.c
- libretro-common/formats/cdfs/cdfs.c
- libretro-common/include/cdrom/cdrom.h
- libretro-common/include/encodings/encoding_vcdiff.h
- libretro-common/include/encodings/utf.h
- libretro-common/include/file/archive_file.h
- libretro-common/include/formats/cdfs.h
- libretro-common/include/lists/file_list.h
- libretro-common/include/lists/string_list.h
- libretro-common/include/media/media_detect_cd.h
- libretro-common/include/streams/file_stream.h
- libretro-common/include/streams/file_stream_transforms.h
- libretro-common/include/vfs/vfs.h
- libretro-common/include/vfs/vfs_implementation.h
- libretro-common/include/vfs/vfs_implementation_cdrom.h
- libretro-common/lists/file_list.c
- libretro-common/lists/string_list.c
- libretro-common/media/media_detect_cd.c
- libretro-common/samples/encodings/vcdiff/vcdiff_test.c
- libretro-common/streams/file_stream.c
- libretro-common/streams/file_stream_transforms.c
- libretro-common/vfs/vfs_implementation.c
- libretro-common/vfs/vfs_implementation_cdrom.c
- libretro-common/vfs/vfs_implementation_uwp.cpp
- runloop.c
- runloop.h
- samples/tasks/patch_stream/Makefile
- samples/tasks/patch_stream/patch_stream_test.c
- tasks/patch_stream.c
- tasks/patch_stream.h
- tasks/task_content.c
- tasks/task_decompress.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_patch.c
- tasks/task_save.c
- tasks/task_screenshot.c

</details>



## Purpose and Scope

This document describes RetroArch's content loading pipeline, which handles the process of loading ROM files, disk images, and other content from the filesystem (or network) and preparing them for execution by libretro cores. The pipeline handles file type detection, archive extraction, memory loading, soft patching, and content validation.

For information about the task system that executes content loading asynchronously, see [7.1 Task System](). For details on core loading and the libretro API bridge, see [7.4 Core Loading and Management]().

## Pipeline Overview

The content loading pipeline follows this general sequence:

```mermaid
flowchart TB
    subgraph "Entry Points"
        A["User selects content<br/>(menu_cbs_ok.c)"]
        B["CLI: retroarch content.rom<br/>(retroarch.c)"]
        C["Drag & Drop<br/>(platform drivers)"]
    end
    
    subgraph "File Detection"
        D["path_get_archive_delim()<br/>Check for archive"]
        E["path_is_compressed_file()<br/>Detect compression"]
        F["content_ctx->valid_extensions<br/>Extension matching"]
    end
    
    subgraph "Task Creation [task_content.c]"
        G["task_push_load_content_with_new_core_from_menu()"]
        H["content_load_state_t"]
        I["task_load_content_callback()"]
    end
    
    subgraph "Content Processing [task_content.c]"
        J["content_file_load()<br/>:915-1145"]
        K["content_file_get_path()<br/>:800-869"]
        L["content_file_load_into_memory()<br/>:660-748"]
        M["file_archive_compressed_read()<br/>Extract if needed"]
        N["patch_content()<br/>IPS/BPS/UPS/XDELTA"]
        O["encoding_crc32()<br/>Calculate CRC"]
    end
    
    subgraph "Core Integration"
        P["content_file_list_set_info()<br/>:468-633"]
        Q["retro_game_info<br/>retro_game_info_ext"]
        R["core_load_game()<br/>core.c"]
        S["retro_load_game()<br/>Core callback"]
    end
    
    A --> G
    B --> G
    C --> G
    
    G --> H
    H --> I
    I --> J
    
    J --> K
    K --> D
    K --> E
    D --> M
    E --> M
    
    J --> L
    L --> F
    L --> N
    N --> O
    
    J --> P
    P --> Q
    Q --> R
    R --> S
```

**Sources:** [tasks/task_content.c:915-1145](), [tasks/task_content.c:800-869](), [tasks/task_content.c:660-748](), [libretro-common/file/file_path.c:172-220]()

## Content File Information Structures

RetroArch maintains detailed information about loaded content files using several interconnected structures:

### Core Structures

| Structure | Purpose | Location |
|-----------|---------|----------|
| `content_file_info_t` | Internal representation of a single content file with all metadata | [tasks/task_content.c:298-348]() |
| `content_file_list_t` | Container for multiple content files (subsystems) | [tasks/task_content.c:411-447]() |
| `retro_game_info` | Standard libretro structure passed to cores | [libretro-common/include/libretro.h:1200-1206]() |
| `retro_game_info_ext` | Extended info with archive paths and metadata | [libretro-common/include/libretro.h:1210-1224]() |
| `content_file_override_t` | Per-extension loading behavior overrides | [tasks/task_content.c:162-179]() |

```mermaid
classDiagram
    class content_file_info_t {
        +char* full_path
        +char* archive_path
        +char* archive_file
        +char* dir
        +char* name
        +char* ext
        +void* data
        +size_t data_size
        +bool file_in_archive
        +bool persistent_data
    }
    
    class content_file_list_t {
        +content_file_info_t* entries
        +size_t size
        +retro_game_info* game_info
        +retro_game_info_ext* game_info_ext
        +string_list_t* temporary_files
    }
    
    class retro_game_info {
        +const char* path
        +const void* data
        +size_t size
        +const char* meta
    }
    
    class retro_game_info_ext {
        +const char* full_path
        +const char* archive_path
        +const char* archive_file
        +const char* dir
        +const char* name
        +const char* ext
        +const void* data
        +size_t size
        +bool file_in_archive
        +bool persistent_data
    }
    
    content_file_list_t "1" --> "*" content_file_info_t
    content_file_list_t "1" --> "*" retro_game_info
    content_file_list_t "1" --> "*" retro_game_info_ext
    content_file_info_t ..> retro_game_info : populates
    content_file_info_t ..> retro_game_info_ext : populates
```

**Sources:** [tasks/task_content.c:298-348](), [tasks/task_content.c:411-447](), [libretro-common/include/libretro.h:1200-1224]()

## File Type Detection and Path Handling

The pipeline distinguishes between regular files, compressed archives, and files inside archives using specific path delimiters.

### Path Processing

```mermaid
flowchart LR
    A["Input Path"] --> B{"Contains '#'?"}
    B -->|Yes| C["path_get_archive_delim()<br/>Split at delimiter"]
    B -->|No| D{"File extension<br/>matches archive?"}
    
    C --> E["archive_path<br/>parent.zip"]
    C --> F["archive_file<br/>game.rom"]
    
    D -->|Yes| G["path_is_compressed_file()<br/>Returns true"]
    D -->|No| H["Regular file path"]
    
    G --> I["file_archive_get_file_list()<br/>List internal files"]
    I --> J["Match valid_extensions"]
    J --> K["Build complete path:<br/>parent.zip#game.rom"]
    
    E --> L["Extract metadata"]
    F --> L
    H --> L
    K --> L
    
    L --> M["content_file_info_t<br/>populated"]
```

The function `content_file_get_path()` at [tasks/task_content.c:800-869]() handles this detection:

1. Checks if path contains the archive delimiter `#` via `path_get_archive_delim()` [libretro-common/file/file_path.c:172-220]().
2. Calls `path_is_compressed_file()` to detect archive formats like ZIP, 7Z, and APK.
3. If extraction is allowed, it lists archive contents with `file_archive_get_file_list()`.
4. Selects the first matching file based on `valid_extensions`.
5. Constructs the complete path: `archive.zip#internal_file.rom`.

**Sources:** [tasks/task_content.c:800-869](), [libretro-common/file/file_path.c:172-220](), [tasks/task_content.c:751-798]()

## Task-Based Loading Architecture

Content loading operates asynchronously through the task queue system. The main task function `task_load_content_callback()` orchestrates the process.

```mermaid
stateDiagram-v2
    [*] --> CONTENT_LOAD_PENDING
    
    CONTENT_LOAD_PENDING --> CONTENT_LOAD_LOADING_CORE : task_load_content_callback()
    CONTENT_LOAD_LOADING_CORE --> CONTENT_LOAD_LOADING_CONTENT : Core loaded
    CONTENT_LOAD_LOADING_CONTENT --> CONTENT_LOAD_LOADING_CONTENT : content_file_load()
    
    CONTENT_LOAD_LOADING_CONTENT --> CONTENT_LOAD_SUCCESS : All files loaded
    CONTENT_LOAD_LOADING_CONTENT --> CONTENT_LOAD_ERROR : Load failed
    
    CONTENT_LOAD_SUCCESS --> [*] : core_load_game()
    CONTENT_LOAD_ERROR --> [*] : Display error
    
    note right of CONTENT_LOAD_LOADING_CONTENT
        For each content file:
        - content_file_get_path()
        - content_file_apply_overrides()
        - content_file_load_into_memory()
        - content_file_list_set_info()
    end note
```

**Sources:** [tasks/task_content.c:915-1145]()

## Content Processing

### Memory vs Fullpath Loading

Cores request content via the `retro_system_info` structure. RetroArch decides whether to load the file into RAM or provide a path based on the `need_fullpath` flag.

| Mode | Flag | Behavior |
|------|------|----------|
| **Memory** | `need_fullpath = false` | Content loaded into RAM buffer | 
| **Fullpath** | `need_fullpath = true` | Only file path provided to core |

The loading decision logic is implemented at [tasks/task_content.c:971-1093]():

- **Memory Path**: Uses `content_file_load_into_memory()` [tasks/task_content.c:660-748](). It reads the file via `filestream_read_file()` or extracts it from an archive using `file_archive_compressed_read()`.
- **Fullpath Path**: If the file is compressed, it is extracted to a cache directory using `content_file_extract_from_archive()` [tasks/task_content.c:751-798]().

**Sources:** [tasks/task_content.c:660-748](), [tasks/task_content.c:751-798](), [tasks/task_content.c:971-1093]()

### Soft Patching

RetroArch can automatically apply patches to content before passing it to cores. The `patch_content()` function supports formats like IPS, BPS, UPS, and XDELTA.

Patch detection and preference logic is defined in the `content_information_ctx` flags [tasks/task_content.c:129-159](). The process follows:
1. Only applied to the primary content file (index 0).
2. Patch file is located by searching for a file with the same base name but a patch extension (e.g., `.ips`, `.bps`).
3. If applied, the CRC32 is calculated from the resulting patched data.

**Sources:** [tasks/task_content.c:694-716](), [tasks/task_content.c:129-159]()

### CRC32 Calculation

Content CRC32 values are calculated for achievement tracking (Cheevos) and content verification.

| Scenario | Timing | Location |
|----------|--------|----------|
| Content in memory | Immediate | [tasks/task_content.c:726-729]() |
| Fullpath mode | Deferred | [tasks/task_content.c:736-738]() |

**Sources:** [tasks/task_content.c:724-742]()

## Content File Override System

Cores can specify per-file-extension loading requirements using `retro_system_content_info_override`.

```mermaid
flowchart LR
    A["Core provides<br/>retro_system_content_info_override[]"] --> B["content_file_override_set()<br/>:212-270"]
    B --> C["Parse extensions:<br/>split by '|'"]
    C --> D["Store in<br/>content_override_list"]
    
    D --> E["content_file_apply_overrides()<br/>:871-905"]
    
    E --> F["Match file extension"]
    F --> G["Override attributes:<br/>need_fullpath<br/>persistent_data"]
    
    G --> H["Update BLCK_* flags"]
```

The override system is applied at [tasks/task_content.c:871-905]() before processing each content file.

**Sources:** [tasks/task_content.c:232-280](), [tasks/task_content.c:871-905]()

## Subsystem Content Handling

Some cores support loading multiple files simultaneously via subsystems (e.g., Super Game Boy). This logic is handled in `content_file_init_subsystem()` and processed in the main loading loop [tasks/task_content.c:1147-1189]().

1. The `SUBSYSTEM_MAX_SUBSYSTEMS` limit is set to 20 [runloop.h:50]().
2. Each ROM slot has its own `valid_extensions`.
3. All files are marked as required (`BLCK_REQUIRED`).
4. The `retro_load_game_special()` callback is used instead of `retro_load_game()`.

**Sources:** [tasks/task_content.c:1147-1189](), [runloop.h:50-53]()

## Archive Decompression Tasks

For compressed archives, decompression runs as a separate task via `task_push_decompress()`.

```mermaid
stateDiagram-v2
    [*] --> ARCHIVE_TRANSFER_INIT
    
    ARCHIVE_TRANSFER_INIT --> ITERATING : file_archive_parse_file_iterate()
    
    ITERATING --> ITERATING : For each file in archive
    ITERATING --> COMPLETED : ret == 0
    ITERATING --> ERROR : ret != 0 or cancelled
    
    note right of ITERATING
        Callbacks:
        - file_decompressed()
        - file_decompressed_subdir()
        - file_decompressed_target_file()
    end note
    
    COMPLETED --> [*] : decompress_task_data_t
    ERROR --> [*] : Error string
```

**Sources:** [tasks/task_decompress.c:145-231](), [tasks/task_decompress.c:256-355]()

## HTTP Content Loading

Content can be loaded over HTTP using `task_push_http_transfer_file()`. This uses a state machine to manage connection establishment and data transfer.

```mermaid
flowchart TB
    A["task_push_http_transfer_file()"] --> B["task_push_http_transfer_generic()"]
    
    B --> C["net_http_connection_new()"]
    C --> D["HTTP_STATUS_CONNECTION_TRANSFER"]
    
    D --> E["task_http_transfer_handler()<br/>:131-207"]
    E --> F{"Status?"}
    
    F -->|CONNECTION_TRANSFER| G["task_http_con_iterate_transfer()"]
    F -->|TRANSFER| I["task_http_iterate_transfer()<br/>:106-129"]
    
    I --> L["net_http_update()"]
```

**Sources:** [tasks/task_http.c:106-207](), [tasks/task_http.c:239-311]()

## Image Loading Pipeline

Image content (PNG, JPEG, TGA, BMP) follows a specialized loading path to avoid blocking the main thread.

```mermaid
flowchart LR
    A["task_push_image_load()<br/>:393-475"] --> B["Create nbio_image_handle"]
    
    B --> C["IMAGE_STATUS_WAIT"]
    C --> D["task_file_load_handler()"]
    
    D --> E["cb_nbio_image_thumbnail()<br/>:195-237"]
    E --> F["image_transfer_new()"]
    F --> G["image_transfer_start()"]
    
    G --> H["IMAGE_STATUS_TRANSFER"]
    H --> I["image_transfer_iterate()"]
```

Image decoding is time-sliced based on the refresh rate (`frame_duration`) [tasks/task_image.c:280-391](). SIMD acceleration is used in `rpng.c` for filters [libretro-common/formats/png/rpng.c:174-230]().

**Sources:** [tasks/task_image.c:393-475](), [tasks/task_image.c:280-391](), [libretro-common/formats/png/rpng.c:174-230]()

---

# Page: HTTP and Image Processing

# HTTP and Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/Cross-libc-vfs-samples.yml
- .github/workflows/Linux-libretro-common-samples.yml
- CODING-GUIDELINES
- cores/libretro-webm/webm_core.c
- libretro-common/file/rbmp_file.c
- libretro-common/file/rpng_file.c
- libretro-common/formats/bmp/rbmp.c
- libretro-common/formats/bmp/rbmp_encode.c
- libretro-common/formats/image_texture.c
- libretro-common/formats/image_transfer.c
- libretro-common/formats/jpeg/rjpeg.c
- libretro-common/formats/mp4/rmp4.c
- libretro-common/formats/mp4/rmp4_video.c
- libretro-common/formats/png/rpng.c
- libretro-common/formats/png/rpng_encode.c
- libretro-common/formats/tga/rtga.c
- libretro-common/formats/webm/rwebm.c
- libretro-common/formats/webm/rwebm_video.c
- libretro-common/include/formats/image.h
- libretro-common/include/formats/rbmp.h
- libretro-common/include/formats/rjpeg.h
- libretro-common/include/formats/rmp4.h
- libretro-common/include/formats/rmp4_video.h
- libretro-common/include/formats/rpng.h
- libretro-common/include/formats/rwebm.h
- libretro-common/include/formats/rwebm_video.h
- libretro-common/include/net/net_http.h
- libretro-common/net/net_http.c
- libretro-common/samples/file/vfs/Makefile
- libretro-common/samples/file/vfs/filestream_rbuf_fault_test.c
- libretro-common/samples/file/vfs/rbuf_fault_hooks.h
- libretro-common/samples/file/vfs/vfs_bulk_read_test.c
- libretro-common/samples/formats/bench/Makefile
- libretro-common/samples/formats/bmp/Makefile
- libretro-common/samples/formats/bmp/rbmp_encode_test.c
- libretro-common/samples/formats/cdfs/Makefile
- libretro-common/samples/formats/jpeg/Makefile
- libretro-common/samples/formats/jpeg/rjpeg_test.c
- libretro-common/samples/formats/png/Makefile
- libretro-common/samples/formats/png/rpng_roundtrip_test.c
- libretro-common/test/formats/test_rjpeg.c
- samples/formats/image_decode_fuzz/Makefile
- samples/formats/image_decode_fuzz/image_decode_fuzz_test.c
- samples/tasks/http/Makefile.dedup
- samples/tasks/http/Makefile.stress
- samples/tasks/http/Makefile.task_lifetime
- samples/tasks/http/http_task_lifetime_test.c
- samples/tasks/http/http_transfer_stress_test.c
- samples/tasks/http/http_url_dedup_test.c
- tasks/task_core_backup.c
- tasks/task_core_updater.c
- tasks/task_file_transfer.c
- tasks/task_file_transfer.h
- tasks/task_http.c
- tasks/task_http_emscripten.c
- tasks/task_image.c
- tasks/task_pl_thumbnail_download.c
- tasks/task_playlist_manager.c
- tasks/tasks_internal.h

</details>



This page documents RetroArch's asynchronous HTTP transfer and image processing subsystems. These systems enable downloading files from remote servers and decoding various image formats for use in thumbnails, overlays, and other visual assets. Both subsystems are built on top of RetroArch's task queue system.

For information about the general task system architecture, see [Task System](#7.1). For content loading which may use HTTP transfers, see [Content Loading Pipeline](#7.2).

## HTTP Transfer System

The HTTP transfer system provides asynchronous network operations for downloading files, querying server resources, and performing WebDAV operations. All HTTP operations execute as background tasks without blocking the main thread.

### HTTP Task Structure

```mermaid
graph TB
    subgraph "HTTP Task Components"
        HttpTask["retro_task_t<br/>HTTP Task"]
        HttpHandle["http_handle_t<br/>Task State"]
        Connection["http_connection_t<br/>Network Connection"]
        NetHttp["http_t<br/>Protocol Handler"]
    end
    
    subgraph "HTTP States"
        ConnTransfer["HTTP_STATUS_CONNECTION_TRANSFER<br/>Establishing Connection"]
        ConnParse["HTTP_STATUS_CONNECTION_TRANSFER_PARSE<br/>Connection Complete"]
        Transfer["HTTP_STATUS_TRANSFER<br/>Downloading Data"]
    end
    
    subgraph "Transfer Data"
        TransferData["http_transfer_data_t"]
        DataBuffer["char *data<br/>Response Body"]
        Headers["string_list *headers<br/>HTTP Headers"]
        Status["int status<br/>HTTP Status Code"]
    end
    
    HttpTask -->|state| HttpHandle
    HttpHandle -->|connection.handle| Connection
    HttpHandle -->|handle| NetHttp
    HttpHandle -->|status| ConnTransfer
    ConnTransfer -->|task_http_con_iterate_transfer| ConnParse
    ConnParse -->|cb_http_conn_default| Transfer
    Transfer -->|task_http_iterate_transfer| TransferData
    TransferData --> DataBuffer
    TransferData --> Headers
    TransferData --> Status
```

Sources: [tasks/task_http.c:30-54](), [tasks/task_http.c:73-81](), [tasks/tasks_internal.h:99-105](), [libretro-common/net/net_http.c:169-182]()

The HTTP task handler manages connection establishment and data transfer through a state machine implemented in `task_http_transfer_handler()`:

| State | Purpose | Handler Function |
|-------|---------|------------------|
| `HTTP_STATUS_CONNECTION_TRANSFER` | Establishing TCP connection | `task_http_con_iterate_transfer()` |
| `HTTP_STATUS_CONNECTION_TRANSFER_PARSE` | Connection complete callback | `task_http_conn_iterate_transfer_parse()` |
| `HTTP_STATUS_TRANSFER` | Receiving HTTP response | `task_http_iterate_transfer()` |

Sources: [tasks/task_http.c:110-131](), [tasks/task_http.c:169-192](), [tasks/task_http.c:194-224]()

### HTTP Request Types

RetroArch supports various HTTP request methods through specialized task creation functions. These functions wrap the underlying `net_http` logic into the `retro_task_t` infrastructure.

**GET Requests:**
- `task_push_http_transfer()`: Standard GET request [tasks/tasks_internal.h:107-108]().
- `task_push_http_transfer_with_user_agent()`: GET with a custom User-Agent string [tasks/tasks_internal.h:110-111]().

**POST Requests:**
- `task_push_http_post_transfer()`: Standard POST with data [tasks/tasks_internal.h:116-117]().
- `task_push_http_post_transfer_with_headers()`: POST with custom HTTP headers [tasks/tasks_internal.h:122-123]().

**WebDAV Operations:**
RetroArch includes specific tasks for WebDAV protocols, often used for cloud synchronization:
- `task_push_webdav_stat()`: Retrieves resource metadata [tasks/tasks_internal.h:130-131]().
- `task_push_webdav_mkdir()`: Creates remote directories [tasks/tasks_internal.h:132-133]().
- `task_push_webdav_put()`: Uploads file data [tasks/tasks_internal.h:134-135]().
- `task_push_webdav_delete()`: Removes remote resources [tasks/tasks_internal.h:136-137]().
- `task_push_webdav_move()`: Renames or moves remote resources [tasks/tasks_internal.h:138-139]().

### Duplicate Request Prevention

The HTTP system prevents concurrent downloads of the same URL for GET requests through `task_http_finder()`. This finder function checks if a task with the same URL is already queued. A key fix involved using a dynamically allocated `connection_url` to avoid truncation issues that previously caused the guard to fail on long URLs (like those for thumbnails) [tasks/task_http.c:55-70]().

Sources: [tasks/task_http.c:226-233]()

## Image Loading and Processing

The image loading system supports asynchronous decoding of PNG, JPEG, BMP, TGA, and even video containers (MP4/WebM) acting as still images. It uses a multi-frame processing model to ensure the UI remains responsive.

### Image Task Architecture

```mermaid
graph TB
    subgraph "Image Task State"
        ImageTask["retro_task_t<br/>task_image_load_handler"]
        NBIO["nbio_handle_t<br/>File I/O State"]
        ImageHandle["nbio_image_handle<br/>Decode State"]
        TextureImage["texture_image<br/>Output Buffer"]
    end
    
    subgraph "Image Status States"
        Wait["IMAGE_STATUS_WAIT<br/>Initialization"]
        Transfer["IMAGE_STATUS_TRANSFER<br/>Iterative Decode"]
        ProcessTransfer["IMAGE_STATUS_PROCESS_TRANSFER<br/>Multi-frame Processing"]
    end
    
    subgraph "Image Type Handlers"
        PNG["rpng.c<br/>PNG Decoder"]
        JPEG["rjpeg.c<br/>JPEG Decoder"]
        MP4["rmp4_video.c<br/>MP4 Still Decoder"]
    end
    
    ImageTask -->|state| NBIO
    NBIO -->|data| ImageHandle
    ImageHandle -->|ti| TextureImage
    ImageHandle -->|status| Wait
    Wait --> Transfer
    Transfer --> ProcessTransfer
    
    ImageHandle -->|image_transfer_process| PNG
    ImageHandle -->|image_transfer_process| JPEG
    ImageHandle -->|image_transfer_process| MP4
```

Sources: [tasks/task_image.c:44-51](), [tasks/task_image.c:60-73](), [libretro-common/formats/image_transfer.c:57-91]()

### Iterative PNG and JPEG Decoding

To maintain a consistent frame rate, RetroArch implements iterative decoders. Instead of decoding the entire image in one blocking call, the decoder processes chunks of data and yields control back to the main loop.

#### RPNG (PNG Decoder)
The `rpng` implementation supports iterative processing and SIMD acceleration (SSE2 and NEON) for filter reconstruction.
- **SIMD Filters**: Optimized paths for `PNG_FILTER_UP`, `SUB`, `AVERAGE`, and `PAETH` [libretro-common/formats/png/rpng.c:49-58]().
- **Branchless Paeth**: Uses a branchless implementation of the Paeth predictor to improve performance on platforms without SIMD by avoiding unpredictable branches [libretro-common/formats/png/rpng.c:80-93]().
- **Iterative Logic**: The decoder tracks progress via `rpng_process` and can resume decoding from the last scanline, yielding `IMAGE_PROCESS_NEXT` if the time budget is exceeded [libretro-common/formats/png/rpng.c:174-195]().

#### RJPEG (JPEG Decoder)
The `rjpeg` implementation is derived from `stb_image` but modified for iterative decoding.
- **State Machine**: Uses `rjpeg_iter_state` to track progress through header parsing, MCU-row entropy decoding, and progressive scans [libretro-common/formats/jpeg/rjpeg.c:98-106]().
- **SIMD Acceleration**: Includes SSE2/NEON optimizations for IDCT, upsampling, and YCbCr-to-RGBA conversion [libretro-common/formats/jpeg/rjpeg.c:33-38]().

### Image Upscaling

Images can be automatically upscaled using nearest-neighbor resampling if they fall below a specified threshold. This is common for small icons or thumbnails that need to fill a larger UI element. The system caps upscaling at `UPSCALE_MAX_PIXELS` (256 MiB) to prevent memory exhaustion [tasks/task_image.c:75]().

Sources: [tasks/task_image.c:259-298]()

## Decompression and Security

RetroArch provides an asynchronous decompression task for extracting archives (ZIP, 7z, etc.), primarily used by the Core Updater and for content extraction.

### Zip Slip Protection
To prevent directory traversal attacks where a malicious archive contains paths like `../../etc/passwd`, RetroArch implements "Zip Slip" protection. The function `archive_name_is_safe` validates every entry name in an archive before extraction, rejecting absolute paths, drive letters, and any path segment containing `..` [tasks/task_decompress.c:39-73]().

### Core Updater Integration
The core updater uses a combination of HTTP transfers and decompression. It includes a "sliced CRC" mechanism to calculate local core checksums without stalling the UI. Instead of hashing a 200MB core in one frame, it hashes `CORE_CRC_CHUNK` (256 KB) per tick until finished [tasks/task_core_updater.c:52-66]().

Sources: [tasks/task_core_updater.c:89-125](), [tasks/task_core_updater.c:210-225]()

## Data Flow: Content Download and Display

The following diagram illustrates the flow from a remote URL to a displayed image in the menu.

```mermaid
sequenceDiagram
    participant UI as Menu/UI
    participant HT as task_push_http_transfer
    participant Net as net_http.c
    participant DT as task_push_decompress
    participant IT as task_push_image_load
    participant RP as rpng.c / rjpeg.c

    UI->>HT: Request Thumbnail URL
    HT->>Net: net_http_new()
    loop Every Frame
        Net->>Net: net_http_update()
    end
    Net-->>HT: HTTP Data (ZIP/PNG)
    HT->>UI: Task Callback (Data)
    
    alt is Archive
        UI->>DT: task_push_decompress(buffer)
        DT->>DT: archive_name_is_safe() Check
        DT-->>UI: Extraction Complete
    end

    UI->>IT: task_push_image_load(file_path)
    IT->>RP: image_transfer_process()
    loop Iterative Decode
        RP-->>IT: IMAGE_PROCESS_NEXT
    end
    IT->>IT: upscale_image() (if needed)
    IT-->>UI: Task Callback (texture_image)
```

Sources: [tasks/task_http.c:169-192](), [tasks/task_image.c:166-188](), [libretro-common/formats/image_transfer.c:107-113](), [tasks/task_decompress.c:39-73]()

---

# Page: Core Loading and Management

# Core Loading and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core_info.c
- core_info.h
- cores/dynamic_dummy.c
- cores/libretro-ffmpeg/Makefile
- cores/libretro-ffmpeg/Makefile.common
- cores/libretro-ffmpeg/ffmpeg_core.c
- cores/libretro-net-retropad/net_retropad_core.c
- cores/libretro-net-retropad/remotepad.h
- disk_control_interface.c
- disk_control_interface.h
- disk_index_file.c
- input/drivers/test_input.c
- input/drivers_joypad/test_joypad.c
- libretro-common/encodings/encoding_base64.c
- libretro-common/formats/json/rjson.c
- libretro-common/gfx/scaler/pixconv.c
- libretro-common/gfx/scaler/scaler.c
- libretro-common/gfx/scaler/scaler_filter.c
- libretro-common/gfx/scaler/scaler_int.c
- libretro-common/include/encodings/base64.h
- libretro-common/include/formats/rjson.h
- libretro-common/include/formats/rjson_stream.h
- libretro-common/include/gfx/scaler/pixconv.h
- libretro-common/include/gfx/scaler/scaler.h
- libretro-common/include/gfx/scaler/scaler_int.h
- libretro-db/README.md
- libretro-db/bintree.c
- libretro-db/bintree.h
- libretro-db/c_converter.c
- libretro-db/libretrodb.c
- libretro-db/libretrodb.h
- libretro-db/libretrodb_tool.c
- libretro-db/lua/dat_converter.lua
- libretro-db/lua/lua_converter.c
- libretro-db/lua/testlib.c
- libretro-db/query.c
- libretro-db/query.h
- libretro-db/rmsgpack.c
- libretro-db/rmsgpack.h
- libretro-db/rmsgpack_dom.c
- libretro-db/rmsgpack_dom.h
- libretro-db/rmsgpack_test.c
- libretro-db/samples/libretrodb/libretrodb_parser_test.c
- manual_content_scan.c
- manual_content_scan.h
- playlist.c
- playlist.h
- record/drivers/record_ffmpeg.c
- record/record_driver.c
- record/record_driver.h
- runahead.c
- runtime_file.c
- runtime_file.h
- samples/tasks/database/database_index_test.c
- tasks/task_movie.c

</details>



This document explains how RetroArch dynamically loads libretro cores, queries their capabilities, manages core options, and bridges communication between the frontend and core through the libretro API. This covers the lifecycle from loading a core library file (.so/.dll/.dylib) through symbol resolution, environment callbacks, and runtime management of internal cores and advanced frame timing features.

## Overview

RetroArch operates as a frontend that loads emulator and game engine implementations ("cores") as dynamic libraries. Each core implements the libretro API, a standardized interface that defines how the frontend and core communicate. The core loading and management system handles:

- **Dynamic library loading**: Opening .so (Linux), .dll (Windows), or .dylib (macOS) files at runtime.
- **Symbol resolution**: Locating and binding libretro API functions from the loaded library.
- **Internal cores**: Managing built-in functionality such as `ffmpeg`, `imageviewer`, and `net-retropad`.
- **Environment callbacks**: Providing a bidirectional communication channel for runtime requests.
- **Core options**: Managing user-configurable settings exposed by cores.
- **Core information database**: Maintaining metadata about available cores via `.info` files.
- **Advanced Timing**: Managing `runahead` and `preemptive_frames` for latency reduction.

Sources: [core_info.c:96-103](), [core_info.h:145-155]()

## Dynamic Core Loading

### Library Loading Process

When RetroArch needs to load a core, it follows a specific sequence to safely load the dynamic library and resolve all required symbols.

```mermaid
sequenceDiagram
    participant User
    participant RetroArch as "retroarch_main_init"
    participant Loader as "load_dynamic_core"
    participant LibHandle as "dylib_load"
    participant SymbolBind as "SYMBOL Macro"
    participant Core as "Libretro Core"
    
    User->>RetroArch: Launch with core specified
    RetroArch->>Loader: load_dynamic_core(path)
    
    Note over Loader: Resolve absolute path
    Loader->>Loader: path_resolve_realpath()
    
    Loader->>LibHandle: dylib_load(path)
    LibHandle-->>Loader: lib_handle
    
    Note over Loader,SymbolBind: Load all libretro symbols
    
    loop For each required symbol
        Loader->>SymbolBind: SYMBOL(retro_init)
        SymbolBind->>LibHandle: dylib_proc(lib_handle, "retro_init")
        LibHandle-->>SymbolBind: function pointer
        SymbolBind->>Core: Store in current_core
    end
    
    Loader-->>RetroArch: Success
    
    RetroArch->>Core: retro_set_environment(callback)
    RetroArch->>Core: retro_init()
```

**Internal Core Handling**
RetroArch supports "internal" cores which are compiled directly into the binary rather than loaded as dynamic libraries. These are often used for media playback or specialized networking.
- **FFmpeg Core**: Handles video/audio playback and spectrum visualization [cores/libretro-ffmpeg/ffmpeg_core.c:62-65](). It defines `libretro_ffmpeg_` prefixes when compiled as internal [cores/libretro-ffmpeg/ffmpeg_core.c:73-78]().
- **Net-Retropad**: Allows remote input over network sockets, mapping RetroPad descriptors to network messages [cores/libretro-net-retropad/net_retropad_core.c:40-43]().

Sources: [cores/libretro-ffmpeg/ffmpeg_core.c:62-78](), [cores/libretro-net-retropad/net_retropad_core.c:38-43]()

## Core System Information

### Core Info Files and Parsing
RetroArch maintains `.info` files for each core describing its capabilities. The `core_info.c` module is responsible for parsing these files into `core_info_t` structures.

```mermaid
graph TB
    InfoDir["Core Info Directory"]
    InfoFiles["*.info files"]
    Parser["core_info_init_list()"]
    Cache["core_info_cache_list_t"]
    CoreInfoList["core_info_state_t"]
    
    InfoDir-->InfoFiles
    InfoFiles-->Parser
    Parser-->|"RJSON Parser"| Cache
    Cache-->CoreInfoList
    
    subgraph "core_info_t Structure"
        Path["path"]
        DisplayName["display_name"]
        Extensions["supported_extensions"]
        Firmware["core_info_firmware_t*"]
        SaveLevel["savestate_support_level"]
        Flags["uint8_t flags"]
    end
    
    CoreInfoList-->Path
    CoreInfoList-->DisplayName
    CoreInfoList-->Extensions
    CoreInfoList-->Firmware
    CoreInfoList-->SaveLevel
    CoreInfoList-->Flags
```

**Core Info Cache**
To improve startup performance, core info is cached in a JSON format (`core_info.cache`). The parser uses `rjson` to process these files [core_info.c:24-25]().
- `core_info_state_t`: Global singleton structure holding the current core list [core_info.c:96-103]().
- `core_info_cache_list_t`: A list structure used to hold cached core data during the JSON parsing phase [core_info.c:63-70]().
- `CCJSONContext`: Context used by the RJSON stream parser to map JSON keys like `authors` or `core_name` to `core_info_t` members [core_info.c:72-85]().

Sources: [core_info.c:63-103](), [core_info.h:86-116](), [core_info.c:150-202]()

### Savestate Support Levels
Cores report their savestate capabilities, which determines if advanced features like rewind or netplay are available:
- `CORE_INFO_SAVESTATE_BASIC` (1): Standard savestates.
- `CORE_INFO_SAVESTATE_SERIALIZED` (2): Required for Rewind.
- `CORE_INFO_SAVESTATE_DETERMINISTIC` (3): Required for Netplay and Runahead.

Sources: [core_info.h:40-43]()

## Advanced Execution Management

### Latency Reduction: Runahead and Preemptive Frames
RetroArch implements sophisticated frame execution strategies to reduce input latency by running the core multiple times per frame or predicting input.

| Feature | Implementation File | Purpose |
|---------|---------------------|---------|
| **Runahead** | `runahead.c` | Runs the core multiple times, discarding audio/video for earlier frames to reach a future state faster. |
| **Secondary Core** | `runahead.c` | Creates a second instance of the core to handle state rollback without impacting the main thread [runahead.c:191-227](). |
| **Preemptive Frames** | `runahead.c` | Similar to runahead but specifically optimized for cores with deterministic states to "pre-calculate" frames. |

These features require the core to support `CORE_INFO_SAVESTATE_DETERMINISTIC`. Runahead uses `dylib_load` to create a secondary library handle for the same core file to ensure isolated state [runahead.c:214-225]().

Sources: [runahead.c:148-227](), [core_info.h:212-216]()

## Playlists and Runtime Logging

### Core-Content Association
Playlists (`playlist.c`) store the association between a content path and a specific core path [playlist.h:118-124]().
- `playlist_entry`: Contains the `core_path`, `core_name`, and subsystem metadata [playlist.h:118-130]().
- `playlist_t`: The internal structure (`content_playlist`) which tracks defaults and entries [playlist.c:77-103]().
- `playlist_init()`: Loads a playlist from disk, using `rjson` for parsing the JSON format [playlist.c:157-187]().

### Runtime Logging
RetroArch tracks how long a core has been running a specific piece of content using `runtime_file.c`.
- `RtlJSONContext`: Context for parsing `runtime`, `play_count`, and `last_played` fields from JSON logs [runtime_file.c:52-59]().
- `runtime_log_read_file()`: Reads the log file and uses `strtoul` to convert time strings (HH:MM:SS) into internal counters [runtime_file.c:110-205]().

Sources: [playlist.c:77-103](), [playlist.h:118-147](), [runtime_file.c:52-59](), [runtime_file.c:110-205]()

## Recording and FFmpeg Integration

RetroArch includes a specialized recording driver system (`record_driver.c`) that often interfaces with the internal FFmpeg core.

```mermaid
graph LR
    RA["RetroArch Runloop"]
    RecDriver["record_driver.c"]
    FFMux["record_ffmpeg.c"]
    LibAV["LibAV/FFmpeg Libraries"]

    RA-->|"push_video/audio"| RecDriver
    RecDriver-->|"ffmpeg_init"| FFMux
    FFMux-->|"av_interleaved_write_frame"| LibAV
```

- **FFmpeg Muxer**: The `record_ffmpeg.c` driver handles encoding video and audio streams using `libavcodec` and `libavformat` [record/drivers/record_ffmpeg.c:51-64]().
- **Configurable Quality**: The `ff_config_param` struct defines encoding parameters like `video_bit_rate`, `threads`, and `out_pix_fmt` [record/drivers/record_ffmpeg.c:178-201]().
- **History Integration**: Successfully finished recordings are pushed to a "video history" playlist using `command_playlist_push_write` [record/record_driver.c:155-168]().

Sources: [record/record_driver.c:49-59](), [record/drivers/record_ffmpeg.c:171-201](), [record/record_driver.c:155-168]()

## Database Queries and Metadata
The `libretro-db` subsystem allows querying metadata about cores and content using a MessagePack-based database format.
- `libretrodb_t`: Handle for a database file, tracking the root offset and entry count [libretro-db/libretrodb.c:75-90]().
- `query_ctx`: Holds the evaluation state for complex queries, including intermediate results to prevent data races during concurrent walks [libretro-db/query.c:76-92]().
- **Query Engine**: Supports logical operators like `query_func_operator_or` and `query_func_operator_and` to filter records [libretro-db/query.c:191-223]().

Sources: [libretro-db/libretrodb.c:75-90](), [libretro-db/query.c:76-92](), [libretro-db/query.c:191-223]()

---

# Page: Playlists and Database

# Playlists and Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core_info.c
- core_info.h
- cores/libretro-net-retropad/net_retropad_core.c
- cores/libretro-net-retropad/remotepad.h
- database_info.c
- database_info.h
- disk_control_interface.c
- disk_control_interface.h
- disk_index_file.c
- input/drivers/test_input.c
- input/drivers_joypad/test_joypad.c
- libretro-common/formats/json/rjson.c
- libretro-common/include/formats/rjson.h
- libretro-common/include/formats/rjson_stream.h
- libretro-common/include/string/stdstring.h
- libretro-common/string/stdstring.c
- libretro-db/README.md
- libretro-db/bintree.c
- libretro-db/bintree.h
- libretro-db/c_converter.c
- libretro-db/libretrodb.c
- libretro-db/libretrodb.h
- libretro-db/libretrodb_tool.c
- libretro-db/lua/dat_converter.lua
- libretro-db/lua/lua_converter.c
- libretro-db/lua/testlib.c
- libretro-db/query.c
- libretro-db/query.h
- libretro-db/rmsgpack.c
- libretro-db/rmsgpack.h
- libretro-db/rmsgpack_dom.c
- libretro-db/rmsgpack_dom.h
- libretro-db/rmsgpack_test.c
- libretro-db/samples/libretrodb/libretrodb_parser_test.c
- manual_content_scan.c
- manual_content_scan.h
- menu/menu_explore.c
- playlist.c
- playlist.h
- runahead.c
- runtime_file.c
- runtime_file.h
- samples/tasks/database/database_index_test.c
- tasks/task_database.c
- tasks/task_database_cue.c
- tasks/task_database_cue.h
- tasks/task_movie.c

</details>



This document provides a technical overview of RetroArch's playlist system, content scanning engine, and database integration. These subsystems manage content metadata, track usage statistics, and enable advanced browsing features like the Explore view.

## 1. Playlist System Architecture

Playlists in RetroArch are managed primarily via `playlist.c`. They are stored as JSON-formatted files with the `.lpl` extension.

### 1.1 Data Structures
The core of the system is the `content_playlist` structure (aliased as `playlist_t`), which contains an array of `playlist_entry` objects and configuration metadata.

```mermaid
classDiagram
    class playlist_t {
        +playlist_entry* entries
        +playlist_config_t config
        +char* default_core_path
        +char* default_core_name
        +uint8_t flags
        +playlist_sort_mode sort_mode
    }
    class playlist_entry {
        +char* path
        +char* label
        +char* core_path
        +char* core_name
        +char* db_name
        +char* crc32
        +char* subsystem_ident
        +runtime_log_t* runtime_status
    }
    playlist_t "1" *-- "many" playlist_entry : contains
```

- **content_playlist**: Manages the lifecycle of a playlist file, including metadata like sort modes and thumbnail display settings. [playlist.c:77-103]()
- **playlist_entry**: Stores metadata for a single content item, including the filesystem path and associated core. [playlist.h:118-135]()
- **playlist_config_t**: Holds parameters for loading/saving, such as compression and path fixing. [playlist.h:103-112]()

### 1.2 Key Functions
- `playlist_init()`: Allocates and initializes a new playlist object from a configuration. [playlist.c:1347-1383]()
- `playlist_write_file()`: Serializes the playlist to disk using the `rjson` writer. [playlist.c:1666-1755]()
- `playlist_get_index()`: Retrieves a specific entry by index. [playlist.c:1865-1875]()
- `playlist_update_runtime()`: Updates play count and last played time for an entry. [playlist.c:2860-2884]()

Sources:
- [playlist.c:77-103]()
- [playlist.h:103-135]()
- [playlist.c:1347-1383]()

## 2. Content Scanning and Database Matching

Content scanning is the process of identifying files and matching them against the `libretro-db` metadata collection.

### 2.1 Identification Methods
The scanner identifies content using two primary methods:
1.  **CRC32 Checksum**: For ROM-based systems. [tasks/task_database.c:835-850]()
2.  **Serial Extraction**: For disc-based systems (e.g., PS1, Saturn, Wii). [tasks/task_database_cue.c:186-260]()

### 2.2 Scan Flow
Scanning is handled as an asynchronous task to prevent blocking the UI. The process involves walking directories and checking databases.

```mermaid
sequenceDiagram
    participant T as task_database_iterate
    participant C as task_database_cue_get_serial
    participant D as libretrodb_cursor_read
    participant P as playlist_push

    T->>T: Scan Directory/Archive
    T->>C: If Disc-based, extract Serial
    C-->>T: Return Serial (e.g. SLUS-00001)
    T->>D: Query .rdb for Serial/CRC
    D-->>T: Return Metadata (Name, Developer, etc)
    T->>P: Add entry to Playlist
```

### 2.3 Disc Serial Detection
Specialized logic in `task_database_cue.c` handles disc images. It searches for system-specific magic numbers and license strings.
- **Magic Numbers**: The `MAGIC_NUMBERS` array defines offsets and strings for Wii, GameCube, Saturn, and PlayStation. [tasks/task_database_cue.c:58-75]()
- **Serial Probing**: Deep inspection of tracks to find serial identifiers. [tasks/task_database_cue.c:562-600]()

Sources:
- [tasks/task_database.c:835-850]()
- [tasks/task_database_cue.c:58-75]()
- [tasks/task_database_cue.c:562-600]()

## 3. LibretroDB Query Engine

`libretro-db` is a custom, lightweight database format using `rmsgpack` (MessagePack) serialization.

### 3.1 Query Syntax and Evaluation
The query engine in `libretro-db/query.c` supports a functional query language evaluated against `rmsgpack_dom_value` objects.
- **Equality**: `func_equals` matches a specific field value. [libretro-db/query.c:162-189]()
- **Logical Operators**: `query_func_operator_and` and `query_func_operator_or` combine filters. [libretro-db/query.c:191-244]()
- **Running Extremes**: Functions like `query_func_min` and `query_func_max` use a `query_ctx` to track values across rows. [libretro-db/query.c:76-92]()

### 3.2 Database Access
- `libretrodb_open()`: Opens a `.rdb` file and validates the header. [libretro-db/libretrodb.c:195-233]()
- `libretrodb_cursor_read()`: Iterates through records that match a specific `libretrodb_query_t`. [libretro-db/libretrodb.c:363-398]()

Sources:
- [libretro-db/query.c:76-92]()
- [libretro-db/query.c:162-189]()
- [libretro-db/libretrodb.c:195-233]()

## 4. Runtime Tracking

RetroArch tracks content usage via `runtime_file.c`.

### 4.1 Data Points
Usage data is stored in JSON format, typically within the `playlists/logs/` directory.
- **Runtime**: Total time spent in-game (hours:minutes:seconds). [runtime_file.c:191-205]()
- **Last Played**: Timestamp of the last session. [runtime_file.c:220-255]()
- **Play Count**: Number of times the content has been launched. [runtime_file.c:258-271]()

### 4.2 Serialization
The `runtime_log_t` structure is serialized using `rjson`.
- `runtime_log_read_file()`: Parses the log file using `RtlJSONObjectMemberHandler` and `RtlJSONStringHandler`. [runtime_file.c:110-183]()
- `runtime_log_save()`: Writes the current session's data to the log file. [runtime_file.c:587-630]()

Sources:
- [runtime_file.c:52-59]()
- [runtime_file.c:110-183]()
- [runtime_file.c:587-630]()

## 5. Explore View

The Explore view (`menu/menu_explore.c`) provides a cross-playlist browsing interface by aggregating metadata from all scanned content.

### 5.1 Category Mapping
The view maps database keys to menu categories defined in the `explore_by_info` array.
- **Metadata Keys**: Includes `developer`, `publisher`, `releaseyear`, `genre`, and `achievements`. [menu/menu_explore.c:144-165]()
- **Data Types**: Categories are flagged as `is_company`, `is_numeric`, or `is_boolean` to determine how they are displayed and filtered. [menu/menu_explore.c:142]()

### 5.2 State Management
The `explore_state` structure caches all playlist entries and their associated metadata strings in an arena allocator for performance. [menu/menu_explore.c:115-136]()

Sources:
- [menu/menu_explore.c:115-136]()
- [menu/menu_explore.c:144-165]()

## 6. Manual Content Scan

Manual scanning (`manual_content_scan.c`) allows users to create playlists without relying on database checksum matches.

### 6.1 Configuration
The `scan_settings_t` structure holds parameters such as recursion, archive searching, and DAT file usage. [manual_content_scan.c:41-57]()

### 6.2 Implementation
- **DAT Support**: If a DAT file is provided, the scanner matches filenames against the DAT to retrieve proper labels. [manual_content_scan.c:91-92]()
- **Task Integration**: The manual scan is converted into a task configuration via `manual_content_scan_get_task_config()`. [manual_content_scan.c:427-465]()

Sources:
- [manual_content_scan.c:41-57]()
- [manual_content_scan.c:427-465]()

---

# Page: Platform-Specific Implementations

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile.ps2
- audio/drivers/ps2_audio.c
- audio/drivers/tinyalsa.c
- frontend/drivers/platform_ctr.c
- frontend/drivers/platform_darwin.m
- frontend/drivers/platform_gx.c
- frontend/drivers/platform_orbis.c
- frontend/drivers/platform_ps2.c
- frontend/drivers/platform_ps3.c
- frontend/drivers/platform_psp.c
- frontend/drivers/platform_qnx.c
- frontend/drivers/platform_switch.c
- frontend/drivers/platform_unix.c
- frontend/drivers/platform_unix.h
- frontend/drivers/platform_uwp.c
- frontend/drivers/platform_wiiu.c
- frontend/drivers/platform_win32.c
- frontend/drivers/platform_xdk.c
- frontend/frontend_driver.c
- frontend/frontend_driver.h
- gfx/display_servers/dispserv_android.c
- gfx/drivers/ps2_gfx.c
- gfx/drivers_context/android_vk_ctx.c
- pkg/android/phoenix-common/src/com/retroarch/browser/preferences/util/UserPreferences.java
- pkg/android/phoenix-common/src/com/retroarch/browser/retroactivity/RetroActivityCommon.java
- pkg/android/phoenix-jelly-bean/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix-jelly-bean/src/com/retroarch/browser/retroactivity/RetroActivityFuture.java
- pkg/android/phoenix-legacy/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix/src/com/retroarch/browser/retroactivity/RetroActivityFuture.java

</details>



This document provides an overview of RetroArch's platform-specific implementation architecture. It explains how RetroArch adapts to different operating systems, consoles, and hardware platforms while maintaining a consistent core experience. For information about the driver architecture itself, see [Driver Architecture](#4).

## Platform Architecture Overview

RetroArch supports a wide range of platforms through a modular architecture that separates core functionality from platform-specific implementations. This is primarily achieved through the `frontend_ctx_driver_t` interface, which abstracts system-level operations.

```mermaid
flowchart TD
    subgraph "RetroArch Core"
        A["Main Application Logic"]
    end
    
    subgraph "Frontend Driver Layer [frontend_ctx_driver_t]"
        B["frontend_ctx_drivers[]"]
        B --> C1["Windows (platform_win32.c)"]
        B --> C2["Apple (platform_darwin.m)"]
        B --> C3["3DS (platform_ctr.c)"]
        B --> C4["PSP/Vita (platform_psp.c)"]
        B --> C5["Wii U (platform_wiiu.c)"]
        B --> C6["PS2 (platform_ps2.c)"]
        B --> C7["Unix/Linux (platform_unix.c)"]
    end
    
    subgraph "Platform Specific Assets"
        D["g_defaults.dirs"]
        D --> E1["Default Paths (saves, states)"]
        D --> E2["Core Locations"]
    end
    
    A --> B
    B --> D
```

Sources:
- [frontend/frontend_driver.h:34-83]()
- [frontend/frontend_driver.c:79-136]()
- [frontend/drivers/platform_win32.c:1-60]()
- [frontend/drivers/platform_darwin.m:1-87]()

## Frontend Driver System

The frontend driver is the core abstraction layer that handles platform-specific initialization, environment setup, and system-level operations. Each supported platform implements a `frontend_ctx_driver_t` that conforms to the common interface.

```mermaid
classDiagram
    class frontend_ctx_driver_t {
        +init(void *data)
        +deinit(void *data)
        +environment_get(int *argc, char *argv[])
        +get_os(char *s, size_t len)
        +get_architecture()
        +get_powerstate()
        +parse_drive_list(void *data, bool load_content)
        +get_cpu_model_name()
    }

    class platform_implementations {
        +frontend_ctx_win32
        +frontend_ctx_darwin
        +frontend_ctx_ctr
        +frontend_ctx_ps2
        +frontend_ctx_unix
    }

    frontend_ctx_driver_t <|-- platform_implementations
```

### Frontend Driver Responsibilities

The frontend driver handles platform-specific operations such as:

1.  **Environment setup**: Setting up `g_defaults` paths for saves, system data, and configurations.
2.  **OS information**: Providing details via `get_os` and `get_architecture`.
3.  **Power state management**: Handling battery status and power saving modes.
4.  **Process control**: Managing process spawning and forking for core switching.
5.  **Path handling**: Parsing drive lists for the file browser.

Sources:
- [frontend/frontend_driver.h:41-77]()
- [frontend/drivers/platform_win32.c:451-484]()
- [frontend/drivers/platform_unix.c:1745-1774]()
- [frontend/drivers/platform_ps2.c:60-116]()

## Platform-Specific Implementations

### Apple Platforms (macOS, iOS, tvOS)
Apple platforms use Objective-C (`.m`) to interface with Cocoa and CocoaTouch. The driver handles differences between macOS (AppKit) and iOS (UIKit), such as directory structures (Documents vs. Application Support).

For details, see [Apple Platforms (macOS, iOS, tvOS)](#8.1).

Sources:
- [frontend/drivers/platform_darwin.m:153-169]()
- [frontend/drivers/platform_darwin.m:41-55]()

### Windows Platform
The Windows implementation handles version detection from legacy Windows to Windows 11 and manages features like DWM (Desktop Window Manager) composition and SAPI/NVDA for accessibility.

Sources:
- [frontend/drivers/platform_win32.c:275-375]()
- [frontend/drivers/platform_win32.c:111-116]()

### Unix and Android
The Unix driver covers Linux, BSD, and Android. On Android, it interfaces with the `android_app` state [frontend/drivers/platform_unix.c:126-127]() and handles specific storage permissions [frontend/drivers/platform_unix.c:125]() and sustained performance modes [frontend/drivers/platform_unix.c:97]().

Sources:
- [frontend/drivers/platform_unix.c:105-130]()
- [frontend/drivers/platform_unix.c:214-253]()

### Console Platforms (Nintendo, PlayStation)
Console drivers are highly specialized to handle restricted environments:
*   **3DS (CTR)**: Manages dual-screen framebuffers and homebrew (.3dsx) vs. CIA execution [frontend/drivers/platform_ctr.c:68-74]().
*   **Switch (libnx)**: Implements CPU overclocking profiles and applet hook callbacks for focus management [frontend/drivers/platform_switch.c:118-184]().
*   **PS2**: Handles Input/Output Processor (IOP) resets [frontend/drivers/platform_ps2.c:118-130]() and specific HDD partition mounting via `getMountInfo` [frontend/drivers/platform_ps2.c:141-173]().
*   **Wii U**: Configures default directories relative to the SD card path [frontend/drivers/platform_wiiu.c:66]() and manages environment settings via `frontend_wiiu_get_env_settings` [frontend/drivers/platform_wiiu.c:103]().

## Graphics Context by Platform

Each platform requires a specific graphics context implementation (`gfx_ctx_driver_t`) to interface with the underlying hardware (e.g., WGL for Windows, Cocoa GL for macOS, EGL for Android). For the PS2, this involves direct `gsKit` integration [gfx/drivers/ps2_gfx.c:22-25]().

For details, see [Graphics Context by Platform](#8.2).

Sources:
- [gfx/drivers_context/wgl_ctx.c:1-50]()
- [gfx/drivers/ps2_gfx.c:114-125]()

## Build Configuration by Platform

RetroArch uses a modular build system where platform-specific Makefiles define `HAVE_` macros to enable or disable features based on platform capabilities.

For details, see [Build Configuration by Platform](#8.3).

| Platform | Makefile | Key Defines |
| :--- | :--- | :--- |
| Wii U | `Makefile.wiiu` | `WIIU`, `__WUT__`, `HAVE_GX2` |
| Emscripten | `Makefile.emscripten` | `EMSCRIPTEN`, `HAVE_RWEBAUDIO` |
| PS2 | `Makefile.ps2` | `PS2`, `HAVE_GSKIT`, `HAVE_RGUI` [Makefile.ps2:40-61]() |
| Vita | `Makefile.vita` | `VITA`, `HAVE_VITAGLES` |

Sources:
- [Makefile.wiiu:188-191]()
- [Makefile.ps2:1-80]()
- [frontend/frontend_driver.c:178-221]()

## Summary

RetroArch's platform-specific implementations provide a comprehensive abstraction layer that enables consistent functionality across a wide range of platforms while leveraging platform-specific features and optimizations. The modular architecture separates core functionality from platform-specific code, allowing RetroArch to be ported to new platforms by implementing the required interfaces.

---

# Page: Apple Platforms (macOS, iOS, tvOS)

# Apple Platforms (macOS, iOS, tvOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- gfx/common/vksym.h
- gfx/drivers_context/cocoa_gl_ctx.m
- gfx/drivers_context/cocoa_vk_ctx.m
- griffin/griffin_objc.m
- pkg/android/phoenix-legacy/AndroidManifest.xml
- pkg/android/phoenix/AndroidManifest.xml
- pkg/apple/AppIntents/RetroArchAppShortcuts.swift
- pkg/apple/AppStore.xcconfig
- pkg/apple/BaseConfig.xcconfig
- pkg/apple/GitLabCI.xcconfig
- pkg/apple/OSX/Info.plist
- pkg/apple/OSX/Info_AppStore.plist
- pkg/apple/OSX/Info_Metal.plist
- pkg/apple/OSX/modules/.gitignore
- pkg/apple/OpenGL_GitLabCI.xcconfig
- pkg/apple/RetroArch.xcodeproj/project.pbxproj
- pkg/apple/RetroArch.xcworkspace/contents.xcworkspacedata
- pkg/apple/RetroArchAppStore.entitlements
- pkg/apple/RetroArchCI.entitlements
- pkg/apple/RetroArchWidgetExtension/RetroArchWidgetExtension.intentdefinition
- pkg/apple/RetroArch_Metal.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_OSX107.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_PPC.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS10.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS10_static.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS11.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS11_Metal.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS11_static.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS13.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS6.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS8.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS9-Info.plist
- pkg/apple/RetroArch_iOS9.xcodeproj/project.pbxproj
- pkg/apple/fastlane/Fastfile
- pkg/apple/fastlane/README.md
- pkg/apple/iOS/AppStore.xcconfig
- pkg/apple/iOS/RetroArchiOS.entitlements
- pkg/apple/iOS/fw.tmpl
- pkg/apple/make-frameworks.sh
- pkg/apple/tvOS/RetroArchTV.entitlements
- pkg/apple/update-cores.sh
- travis-deploy-key.enc
- travis_metal_deploy.sh
- ui/drivers/cocoa/apple_platform.h
- ui/drivers/cocoa/cocoa_common.h
- ui/drivers/cocoa/cocoa_common.m
- ui/drivers/ui_cocoa.m
- ui/drivers/ui_cocoatouch.m
- version.all
- version.dtd

</details>



This page documents RetroArch's implementation on Apple platforms, including macOS, iOS, and tvOS. It covers the platform-specific UI drivers, graphics context management, application lifecycle, event handling, and build system configuration.

---

## Architecture Overview

RetroArch supports Apple platforms through a unified codebase with platform-specific implementations bridged by the `ApplePlatform` protocol.

Title: Apple Platform Architecture
```mermaid
graph TB
    subgraph "RetroArch Core"
        Core["retroarch.c<br/>Main Loop"]
        UICompanion["UI Companion<br/>Driver System"]
        GfxContext["Graphics Context<br/>Driver System"]
        Input["Input Driver<br/>System"]
    end
    
    subgraph "Apple Platform Layer"
        Protocol["ApplePlatform Protocol<br/>apple_platform.h"]
        CocoaCommon["cocoa_common.m<br/>Shared Utilities"]
    end
    
    subgraph "macOS Implementation"
        OSXApp["RetroArch_OSX<br/>ui_cocoa.m"]
        OSXWindow["RAWindow Management"]
        OSXView["CocoaView NSView"]
    end
    
    subgraph "iOS/tvOS Implementation"
        iOSApp["RetroArch_iOS<br/>ui_cocoatouch.m"]
        iOSView["CocoaView UIViewController"]
        TouchHandling["Touch & Gesture<br/>Handling"]
    end
    
    subgraph "Graphics Contexts"
        CocoaGL["cocoa_gl_ctx.m<br/>OpenGL Context"]
        CocoaVK["cocoa_vk_ctx.m<br/>Vulkan/Metal Context"]
    end
    
    Core --> UICompanion
    Core --> GfxContext
    Core --> Input
    
    UICompanion --> Protocol
    Protocol --> OSXApp
    Protocol --> iOSApp
    
    OSXApp --> CocoaCommon
    iOSApp --> CocoaCommon
    
    OSXApp --> OSXWindow
    OSXApp --> OSXView
    iOSApp --> iOSView
    iOSApp --> TouchHandling
    
    GfxContext --> CocoaGL
    GfxContext --> CocoaVK
    
    CocoaGL --> OSXView
    CocoaGL --> iOSView
    CocoaVK --> OSXView
    CocoaVK --> iOSView
```
Sources: [ui/drivers/ui_cocoa.m:77-184](), [ui/drivers/ui_cocoatouch.m:105-187](), [ui/drivers/cocoa/apple_platform.h:46-67]()

---

## Platform Abstraction Protocol

The `ApplePlatform` protocol provides a unified interface for platform-specific operations. It is defined in `ui/drivers/cocoa/apple_platform.h`.

Title: ApplePlatform Class Space
```mermaid
classDiagram
    class ApplePlatform {
        <<protocol>>
        +renderView id
        +hasFocus bool
        +viewType apple_view_type_t
        +setVideoMode(mode)
        +setCursorVisible(v)
        +setDisableDisplaySleep(disable)
    }
    
    class apple_view_type_t {
        <<enumeration>>
        APPLE_VIEW_TYPE_NONE
        APPLE_VIEW_TYPE_OPENGL_ES
        APPLE_VIEW_TYPE_OPENGL
        APPLE_VIEW_TYPE_VULKAN
        APPLE_VIEW_TYPE_METAL
    }
    
    class RetroArch_OSX {
        -NSWindow* _window
        -apple_view_type_t _vt
        -NSView* _renderView
        +setupMainWindow()
        +updateWindowedSize()
    }
    
    class RetroArch_iOS {
        -UIView* _renderView
        -apple_view_type_t _vt
        -UIWindow* window
        +showGameView()
    }
    
    ApplePlatform <|.. RetroArch_OSX
    ApplePlatform <|.. RetroArch_iOS
    ApplePlatform --> apple_view_type_t
```

The protocol defines properties and methods implemented by `RetroArch_OSX` and `RetroArch_iOS`:

| Property/Method | Purpose |
|----------------|---------|
| `renderView` | Returns the current rendering view (NSView or UIView) [ui/drivers/cocoa/apple_platform.h:51]() |
| `hasFocus` | Indicates if the application is currently focused [ui/drivers/cocoa/apple_platform.h:53]() |
| `viewType` | Current graphics backend type (OpenGL, Vulkan, Metal) [ui/drivers/cocoa/apple_platform.h:55]() |
| `setVideoMode:` | Configures display resolution and fullscreen mode [ui/drivers/cocoa/apple_platform.h:57]() |
| `setCursorVisible:` | Shows or hides the mouse cursor [ui/drivers/cocoa/apple_platform.h:59]() |
| `setDisableDisplaySleep:` | Controls screen saver and display sleep [ui/drivers/cocoa/apple_platform.h:61]() |

Sources: [ui/drivers/cocoa/apple_platform.h:46-67](), [ui/drivers/ui_cocoa.m:86-90](), [ui/drivers/ui_cocoatouch.m:98-103]()

---

## Application Lifecycle

### macOS Application Entry

The macOS application utilizes a `CFRunLoopObserver` to bridge the Cocoa runloop with RetroArch's `runloop_iterate`.

Title: macOS Application Startup Sequence
```mermaid
sequenceDiagram
    participant OS as macOS
    participant Main as main()
    participant NSApp as NSApplication
    participant Delegate as RetroArch_OSX
    participant RACore as runloop_iterate()
    participant Observer as rarch_draw_observer
    
    OS->>Main: Launch application
    Main->>NSApp: NSApplicationMain()
    NSApp->>Delegate: applicationDidFinishLaunching:
    
    Delegate->>Delegate: Setup window
    Delegate->>Delegate: Initialize CocoaView
    Delegate->>Delegate: rarch_main(argc, argv)
    
    Delegate->>Observer: rarch_start_draw_observer()
    Observer->>Observer: Create CFRunLoopObserver
    Observer->>Observer: Add to main run loop
    
    loop Every Frame
        Observer->>Observer: CFRunLoop triggers kCFRunLoopBeforeWaiting
        Observer->>RACore: runloop_iterate()
        RACore->>RACore: Core execution
        Observer->>Observer: task_queue_check()
    end
```

1. **Draw Observer**: `rarch_start_draw_observer` creates a `CFRunLoopObserver` attached to `kCFRunLoopCommonModes` [ui/drivers/cocoa/cocoa_common.m:164-175]().
2. **Main Loop**: The observer `rarch_draw_observer` triggers `runloop_iterate()` each frame [ui/drivers/cocoa/cocoa_common.m:133-162]().
3. **Window Management**: `RAWindow` (managed in `ui_cocoa.m`) handles the window lifecycle, focus, and visibility [ui/drivers/ui_cocoa.m:92-184]().

Sources: [ui/drivers/cocoa/cocoa_common.m:133-185](), [ui/drivers/ui_cocoa.m:92-184]()

### iOS/tvOS Application Entry

iOS and tvOS utilize `CADisplayLink` for frame timing, synchronized with the display refresh rate.

1. **Display Link**: The `step:` method is called by `CADisplayLink`, which then calls `runloop_iterate()` [ui/drivers/cocoa/cocoa_common.m:197-224]().
2. **Active State Check**: The loop ensures `UIApplicationStateActive` before processing [ui/drivers/cocoa/cocoa_common.m:200-201]().
3. **Fast-Forwarding**: If `RUNLOOP_FLAG_FASTMOTION` is set, it falls back to the `rarch_draw_observer` to bypass display link throttling [ui/drivers/cocoa/cocoa_common.m:215-220]().

Sources: [ui/drivers/ui_cocoatouch.m:766-823](), [ui/drivers/cocoa/cocoa_common.m:188-224]()

---

## View Management

### CocoaView Implementation

The `CocoaView` class is the primary rendering surface. It acts as a singleton accessed via `[CocoaView get]` [ui/drivers/cocoa/cocoa_common.m:226-253]().

| Platform | Base Class | Features |
|----------|-----------|---------|
| macOS | `NSView` | Supports `scrollWheel` and `CALayer` scaling [ui/drivers/cocoa/cocoa_common.m:189-194]() |
| iOS | `UIView` | Implements `GCDWebUploaderDelegate` and `UIGestureRecognizerDelegate` [ui/drivers/cocoa/cocoa_common.m:123-128]() |

Sources: [ui/drivers/cocoa/cocoa_common.m:117-253](), [ui/drivers/cocoa/cocoa_common.h:51-93]()

---

## Graphics Context Management

### OpenGL Context (cocoa_gl_ctx.m)

The `cocoa_gl` context driver handles context creation for both macOS (NSOpenGL) and iOS (EAGL).

- **Threading**: Backing-size publication for threaded video is handled via `cocoa_gl_backing_size` to allow the video thread to read dimensions lock-free [gfx/drivers_context/cocoa_gl_ctx.m:94]().
- **macOS Update**: `cocoa_gl_gfx_ctx_update` calls `[g_ctx update]` on the main thread [gfx/drivers_context/cocoa_gl_ctx.m:150-157]().
- **iOS Initialization**: `glkitview_init` manages the `GLKView` lifecycle and framebuffer binding [gfx/drivers_context/cocoa_gl_ctx.m:160-188]().

Sources: [gfx/drivers_context/cocoa_gl_ctx.m:1-200]()

### Vulkan/Metal Context (cocoa_vk_ctx.m)

The Vulkan context driver (`cocoa_vk`) initializes a `CAMetalLayer` to serve as the surface for Vulkan rendering via MoltenVK.

Sources: [gfx/drivers_context/cocoa_vk_ctx.m:172-297]()

---

## Event Handling

### Touch and Orientation

- **Touch Handling**: `handle_touch_event` processes `UITouch` data, scaling coordinates to the native scale of the screen [ui/drivers/ui_cocoatouch.m:211-235]().
- **Notch/Screen Orientation**: Handled through the `CocoaView` and `ApplePlatform` protocol to adjust the viewport based on safe area insets.

Sources: [ui/drivers/ui_cocoatouch.m:211-235]()

---

## Build System Configuration

RetroArch on Apple platforms uses a modular build configuration via `.xcconfig` files and specialized Xcode projects for different OS versions.

| File | Purpose |
|-----------|------|
| `pkg/apple/BaseConfig.xcconfig` | Global build flags and feature defines (e.g., `HAVE_METAL`, `HAVE_COREAUDIO`) [pkg/apple/BaseConfig.xcconfig:1-177]() |
| `pkg/apple/RetroArch_Metal.xcodeproj` | macOS project targeting Metal/Vulkan [pkg/apple/RetroArch_Metal.xcodeproj/project.pbxproj:1-100]() |
| `pkg/apple/RetroArch_iOS13.xcodeproj` | Modern iOS project with Top Shelf and JIT support [pkg/apple/RetroArch_iOS13.xcodeproj/project.pbxproj:1-100]() |

**Architecture Specifics**:
- `arch=x86_64`: Enables `HAVE_SSE` [pkg/apple/BaseConfig.xcconfig:105]().
- `arch=arm64`: Enables `__ARM_NEON__` and `HAVE_NEON` [pkg/apple/BaseConfig.xcconfig:106]().

Sources: [pkg/apple/BaseConfig.xcconfig:1-177](), [pkg/apple/RetroArch_Metal.xcodeproj/project.pbxproj:1-100]()

---

# Page: Graphics Context by Platform

# Graphics Context by Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- emscripten/library_platform_emscripten.js
- gfx/common/vksym.h
- gfx/common/wayland/generate_wayland_protos.sh
- gfx/common/wayland_common.c
- gfx/common/wayland_common.h
- gfx/common/win32_common.c
- gfx/common/win32_common.h
- gfx/common/x11_common.c
- gfx/common/x11_common.h
- gfx/drivers_context/android_ctx.c
- gfx/drivers_context/cocoa_gl_ctx.m
- gfx/drivers_context/cocoa_vk_ctx.m
- gfx/drivers_context/drm_ctx.c
- gfx/drivers_context/emscriptenegl_ctx.c
- gfx/drivers_context/emscriptenwebgl_ctx.c
- gfx/drivers_context/khr_display_ctx.c
- gfx/drivers_context/mali_fbdev_ctx.c
- gfx/drivers_context/opendingux_fbdev_ctx.c
- gfx/drivers_context/osmesa_ctx.c
- gfx/drivers_context/ps3_ctx.c
- gfx/drivers_context/qnx_ctx.c
- gfx/drivers_context/sdl_gl_ctx.c
- gfx/drivers_context/vc_egl_ctx.c
- gfx/drivers_context/vivante_fbdev_ctx.c
- gfx/drivers_context/w_vk_ctx.c
- gfx/drivers_context/wayland_ctx.c
- gfx/drivers_context/wayland_vk_ctx.c
- gfx/drivers_context/wgl_ctx.c
- gfx/drivers_context/x_ctx.c
- gfx/drivers_context/x_vk_ctx.c
- gfx/drivers_context/xegl_ctx.c
- griffin/griffin_objc.m
- input/common/wayland_common.c
- input/common/wayland_common.h
- pkg/apple/BaseConfig.xcconfig
- pkg/apple/RetroArch_Metal.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS13.xcodeproj/project.pbxproj
- pkg/emscripten/libretro-thread/index.html
- pkg/emscripten/libretro-thread/libretro.js
- pkg/emscripten/libretro-thread/libretro.worker.js
- pkg/emscripten/libretro/index.html
- pkg/emscripten/libretro/libretro.css
- pkg/emscripten/libretro/libretro.js
- ui/drivers/cocoa/apple_platform.h
- ui/drivers/cocoa/cocoa_common.h
- ui/drivers/cocoa/cocoa_common.m
- ui/drivers/ui_cocoa.m
- ui/drivers/ui_cocoatouch.m
- ui/drivers/ui_win32.c
- ui/drivers/ui_win32.h
- ui/ui_companion_driver.c
- ui/ui_companion_driver.h

</details>



## Purpose and Scope

This document explains how RetroArch abstracts platform-specific graphics context creation and management through the `gfx_ctx_driver_t` interface. A graphics context provides the bridge between RetroArch's video drivers (OpenGL, Vulkan, D3D11, Metal) and the underlying platform's window system, handling surface creation, swapchain management, and buffer presentation.

For information about the video driver layer that sits above graphics contexts, see [Video Drivers](#4.1). For platform-specific Vulkan rendering implementation details, see [Vulkan Graphics System](#5.1). For shader compilation and processing, see [Shader Systems](#5.3).

## Graphics Context Driver Interface

RetroArch defines a platform-agnostic graphics context interface through the `gfx_ctx_driver_t` structure. This abstraction allows the same video driver code to work across different operating systems and windowing systems.

### Graphics Context Driver Structure

```mermaid
graph TB
    subgraph "Graphics Context Abstraction"
        GfxCtxDriver["gfx_ctx_driver_t<br/>Context Driver Interface"]
        
        Init["init()<br/>Initialize context"]
        Destroy["destroy()<br/>Cleanup context"]
        BindAPI["bind_api()<br/>Select graphics API"]
        SetVideoMode["set_video_mode()<br/>Configure output"]
        SwapBuffers["swap_buffers()<br/>Present frame"]
        SwapInterval["swap_interval()<br/>Control vsync"]
        GetProcAddress["get_proc_address()<br/>Load functions"]
        CheckWindow["check_window()<br/>Handle events"]
        
        GfxCtxDriver --> Init
        GfxCtxDriver --> Destroy
        GfxCtxDriver --> BindAPI
        GfxCtxDriver --> SetVideoMode
        GfxCtxDriver --> SwapBuffers
        GfxCtxDriver --> SwapInterval
        GfxCtxDriver --> GetProcAddress
        GfxCtxDriver --> CheckWindow
    end
    
    subgraph "Platform Implementations"
        CocoaGL["gfx_ctx_cocoagl<br/>macOS/iOS OpenGL"]
        CocoaVK["gfx_ctx_cocoavk<br/>macOS/iOS Vulkan"]
        X11GL["gfx_ctx_x_gl<br/>Linux X11 OpenGL"]
        Wayland["gfx_ctx_wayland<br/>Linux Wayland"]
        Win32["gfx_ctx_wgl<br/>Windows WGL"]
        DRM["gfx_ctx_drm<br/>KMS/DRM"]
    end
    
    GfxCtxDriver -.implements.-> CocoaGL
    GfxCtxDriver -.implements.-> CocoaVK
    GfxCtxDriver -.implements.-> X11GL
    GfxCtxDriver -.implements.-> Wayland
    GfxCtxDriver -.implements.-> Win32
    GfxCtxDriver -.implements.-> DRM
```

**Sources:** [gfx/drivers_context/cocoa_gl_ctx.m:591-639](), [gfx/drivers_context/x_ctx.c:450-488](), [gfx/drivers_context/wayland_ctx.c:705](), [gfx/drivers_context/wgl_ctx.c:835-877](), [gfx/drivers_context/drm_ctx.c:830-872]()

## Platform Context Implementations

### Windows (Win32/WGL)

The Windows implementation primarily uses `wgl_ctx.c` for OpenGL and `w_vk_ctx.c` for Vulkan. The WGL bootstrap process involves setting up a pixel format on a Device Context (`HDC`) and managing cached contexts to avoid expensive re-initialization.

**Win32 Context Data Flow**

```mermaid
graph LR
    subgraph "Win32 Windowing"
        MainWin["main_window (ui_window_win32_t)"]
        WinProc["wnd_proc_wgl_common"]
        Win32Common["win32_common.c"]
    end

    subgraph "WGL Context (wgl_ctx.c)"
        WGLInit["create_gl_context()"]
        WGLHRC["win32_hrc (HGLRC)"]
        WGLHDC["win32_hdc (HDC)"]
        SwapInt["p_swap_interval"]
    end

    MainWin -->|hwnd| WGLInit
    WGLInit -->|wglCreateContext| WGLHRC
    WGLInit -->|GetDC| WGLHDC
    Win32Common -->|win32_setup_pixel_format| WGLHDC
```

The `create_gl_context` function [gfx/drivers_context/wgl_ctx.c:199-254]() checks for cached contexts via `video_driver_cache_context_ack_set()` and establishes the `win32_hrc` handle.

**Sources:** [gfx/drivers_context/wgl_ctx.c:139-150](), [gfx/drivers_context/wgl_ctx.c:199-254](), [gfx/common/win32_common.c:190-207](), [gfx/common/win32_common.c:253-254]()

### Apple Platforms (macOS, iOS, tvOS)

Apple platforms support multiple graphics contexts through the `ApplePlatform` protocol. The platform layer dynamically manages views for OpenGL, Vulkan (via MoltenVK), and Metal.

**Apple Platform View Type Architecture**

```mermaid
graph TB
    subgraph "ApplePlatform Protocol"
        ApplePlatform["ApplePlatform protocol<br/>apple_platform global"]
        SetViewType["setViewType:<br/>Switch rendering backend"]
        RenderView["renderView property<br/>Current rendering view"]
    end
    
    subgraph "View Type Enum"
        ViewTypes["apple_view_type_t"]
        OPENGL["APPLE_VIEW_TYPE_OPENGL"]
        OPENGLES["APPLE_VIEW_TYPE_OPENGL_ES"]
        METAL["APPLE_VIEW_TYPE_METAL"]
        VULKAN["APPLE_VIEW_TYPE_VULKAN"]
    end
    
    subgraph "Context Drivers"
        CocoaGLCtx["cocoa_gl_ctx.m<br/>gfx_ctx_cocoagl"]
        CocoaVKCtx["cocoa_vk_ctx.m<br/>gfx_ctx_cocoavk"]
        
        GLContext["NSOpenGLContext (macOS)<br/>EAGLContext (iOS)"]
        VKSurface["VkSurfaceKHR<br/>VK_EXT_metal_surface"]
    end
    
    SetViewType --> OPENGL
    SetViewType --> OPENGLES
    SetViewType --> METAL
    SetViewType --> VULKAN
    
    OPENGL --> CocoaGLCtx
    OPENGLES --> CocoaGLCtx
    VULKAN --> CocoaVKCtx
    
    CocoaGLCtx --> GLContext
    CocoaVKCtx --> VKSurface
```

**Sources:** [ui/drivers/cocoa/apple_platform.h:26-67](), [gfx/drivers_context/cocoa_gl_ctx.m:74-82](), [ui/drivers/ui_cocoa.m:87-91]()

#### Cocoa OpenGL Context
The Cocoa OpenGL context (`cocoa_gl_ctx.m`) handles `NSOpenGLContext` on macOS and `EAGLContext` on iOS/tvOS. A key feature is `cocoa_gl_backing_size` [gfx/drivers_context/cocoa_gl_ctx.m:94](), an atomic variable used to publish backing sizes from the main thread to the video worker thread for threaded video stability.

**Sources:** [gfx/drivers_context/cocoa_gl_ctx.m:346-460](), [gfx/drivers_context/cocoa_gl_ctx.m:50-56](), [gfx/drivers_context/cocoa_gl_ctx.m:94-102]()

### Linux (X11 and Wayland)

#### X11 Context
The X11 context (`x_ctx.c`) uses GLX. It manages the `glx_win` and `ctx` handles [gfx/drivers_context/x_ctx.c:77-78](). It uses `XInternAtom` to handle `_NET_WM_STATE_FULLSCREEN` for proper window manager integration [gfx/common/x11_common.c:127-128]().

**Sources:** [gfx/drivers_context/x_ctx.c:76-81](), [gfx/common/x11_common.c:123-141](), [gfx/common/x11_common.c:193-214]()

#### Wayland Context
The Wayland context (`wayland_ctx.c`) leverages EGL. It resizes the `wl_egl_window` via `wl_egl_window_resize` in response to shell configure events [gfx/drivers_context/wayland_ctx.c:80-91]().

**Sources:** [gfx/drivers_context/wayland_ctx.c:76-92](), [gfx/drivers_context/wayland_ctx.c:145-227]()

### DRM/KMS Context

The DRM/KMS context (`drm_ctx.c`) is for environment without window servers. It utilizes `gbm_surface` as the native window for EGL [gfx/drivers_context/drm_ctx.c:70]().

**DRM/KMS Rendering Pipeline**

```mermaid
graph TB
    subgraph "DRM/KMS Implementation"
        DRMData["gfx_ctx_drm_data_t"]
        GBMDev["gbm_device"]
        GBMSurf["gbm_surface"]
        EGL["egl_common.c"]
    end

    subgraph "Display Output"
        FB["drm_fb"]
        PageFlip["drmModePageFlip()"]
    end

    DRMData -->|owns| GBMDev
    DRMData -->|owns| GBMSurf
    GBMSurf -->|NativeWindow| EGL
    EGL -->|eglSwapBuffers| FB
    FB -->|Present| PageFlip
```

**Sources:** [gfx/drivers_context/drm_ctx.c:67-82](), [gfx/drivers_context/drm_ctx.c:241-285](), [gfx/drivers_context/drm_ctx.c:646-674]()

## EGL Common Layer

Platforms like Android, Wayland, and DRM share `egl_common.c` for standardized EGL lifecycle management, including `egl_init_context` and `egl_terminate` [gfx/common/egl_common.c]().

**Sources:** [gfx/drivers_context/wayland_ctx.c:215-227](), [gfx/drivers_context/android_ctx.c:1-150]()

## Platform-Specific Considerations

### macOS Threaded Video
To handle AppKit's main-thread-only requirements, RetroArch uses `cocoa_main_thread_sync` [gfx/drivers_context/cocoa_gl_ctx.m:102]() to marshal calls like `clearDrawable` to the main thread while the video thread waits or continues.

**Sources:** [gfx/drivers_context/cocoa_gl_ctx.m:193-213](), [ui/drivers/ui_cocoa.m:139-145]()

### iOS/tvOS Display Link
iOS/tvOS platforms use `CADisplayLink` via the `step:` selector [ui/drivers/cocoa/cocoa_common.m:197-223]() to synchronize the RetroArch `runloop_iterate` with the screen's refresh rate.

**Sources:** [ui/drivers/cocoa/cocoa_common.m:197-223](), [ui/drivers/ui_cocoatouch.m:1-50]()

---

# Page: Build Configuration by Platform

# Build Configuration by Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile.ctr
- Makefile.ctr.salamander
- Makefile.emscripten
- Makefile.openpandora
- Makefile.ps2
- Makefile.ps2.salamander
- Makefile.psl1ght
- Makefile.psl1ght.salamander
- Makefile.psp1.salamander
- Makefile.vita
- Makefile.vita.salamander
- Makefile.wii.salamander
- Makefile.wiiu
- audio/drivers/ps2_audio.c
- audio/drivers/tinyalsa.c
- dist-scripts/dist-cores.sh
- frontend/drivers/platform_ctr.c
- frontend/drivers/platform_darwin.m
- frontend/drivers/platform_emscripten.c
- frontend/drivers/platform_gx.c
- frontend/drivers/platform_orbis.c
- frontend/drivers/platform_ps2.c
- frontend/drivers/platform_ps3.c
- frontend/drivers/platform_psp.c
- frontend/drivers/platform_qnx.c
- frontend/drivers/platform_switch.c
- frontend/drivers/platform_unix.c
- frontend/drivers/platform_unix.h
- frontend/drivers/platform_uwp.c
- frontend/drivers/platform_wiiu.c
- frontend/drivers/platform_win32.c
- frontend/drivers/platform_xdk.c
- gfx/display_servers/dispserv_android.c
- gfx/drivers/ps2_gfx.c
- gfx/drivers_context/android_vk_ctx.c
- gfx/drivers_context/uwp_egl_ctx.c
- libretro-common/include/retro_timers.h
- libretro-common/include/time/rtime.h
- libretro-common/time/rtime.c
- menu/menu_setting.h
- pkg/android/phoenix-common/src/com/retroarch/browser/preferences/util/UserPreferences.java
- pkg/android/phoenix-common/src/com/retroarch/browser/retroactivity/RetroActivityCommon.java
- pkg/android/phoenix-jelly-bean/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix-jelly-bean/src/com/retroarch/browser/retroactivity/RetroActivityFuture.java
- pkg/android/phoenix-legacy/AndroidManifest.xml
- pkg/android/phoenix-legacy/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix/.gitignore
- pkg/android/phoenix/AndroidManifest.xml
- pkg/android/phoenix/build.gradle
- pkg/android/phoenix/gradle.properties
- pkg/android/phoenix/gradle/wrapper/gradle-wrapper.jar
- pkg/android/phoenix/gradle/wrapper/gradle-wrapper.properties
- pkg/android/phoenix/gradlew
- pkg/android/phoenix/gradlew.bat
- pkg/android/phoenix/module_template/AndroidManifest.xml
- pkg/android/phoenix/module_template/build.gradle
- pkg/android/phoenix/src/com/retroarch/browser/debug/CoreSideloadActivity.java
- pkg/android/phoenix/src/com/retroarch/browser/retroactivity/RetroActivityFuture.java
- pkg/android/play-core-impl/com/retroarch/playcore/PlayCoreManager.java
- pkg/android/play-core-impl/com/retroarch/playcore/RetroArchApplication.java
- pkg/android/play-core-stub/com/retroarch/playcore/PlayCoreManager.java
- pkg/android/play-core-stub/com/retroarch/playcore/RetroArchApplication.java
- pkg/apple/OSX/Info.plist
- pkg/apple/OSX/Info_Metal.plist
- pkg/apple/RetroArch_iOS10.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS10_static.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS11.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS11_Metal.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS11_static.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS6.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS8.xcodeproj/project.pbxproj
- pkg/apple/RetroArch_iOS9-Info.plist
- pkg/ctr/Makefile.cores
- pkg/ctr/assets/a5200.png
- pkg/ctr/assets/a5200_banner.png
- pkg/ctr/assets/bluemsx.png
- pkg/ctr/assets/bluemsx_banner.png
- pkg/ctr/assets/mame2003_plus.png
- pkg/ctr/assets/mame2003_plus_banner.png
- pkg/ctr/assets/pokemini.png
- pkg/ctr/assets/pokemini_banner.png
- pkg/ctr/assets/race.png
- pkg/ctr/assets/race_banner.png
- pkg/emscripten/README.md
- pkg/msvc/RetroArch-msvc2017.sln
- pkg/msvc/RetroArch-msvc2019.sln
- pkg/msvc/msvc-2017/RetroArch-msvc2017.vcxproj.filters
- pkg/msvc/msvc-2017/readme-build-qt.txt
- pkg/msvc/msvc-2019/RetroArch-msvc2019.vcxproj.filters
- pkg/msvc/msvc-2019/readme-build-qt.txt
- pkg/wii/meta.xml
- pkg/wiiu/meta.xml
- setting_list.h
- ui/drivers/ui_qt.cpp
- ui/drivers/ui_qt.h
- ui/drivers/ui_qt_widgets.cpp
- ui/drivers/ui_qt_widgets.h
- uwp/uwp_func.h
- uwp/uwp_main.cpp
- uwp/uwp_main.h
- version.all
- version.dtd
- version.h

</details>



RetroArch supports an extensive array of platforms ranging from modern desktop OSs and mobile devices to legacy game consoles and web browsers. This support is achieved through a modular build system that utilizes conditional compilation, platform-specific Makefiles, and specialized SDK integrations.

## Android Build Configuration (Phoenix)

The Android port of RetroArch (codenamed "Phoenix") is built using the Gradle build system and the Android NDK. It utilizes a hybrid architecture where the UI is managed by Java code, while the core logic and libretro integration reside in C/C++ via the `ANativeActivity` interface.

### Gradle and Manifest Configuration
The build is orchestrated by `build.gradle` files which define dependencies and ABIs. The `AndroidManifest.xml` defines critical platform requirements:

*   **Graphics:** Requires OpenGL ES 2.0 via `<uses-feature android:glEsVersion="0x00020000" />` [pkg/android/phoenix/AndroidManifest.xml:7-7]().
*   **Permissions:** Requests `MANAGE_EXTERNAL_STORAGE`, `INTERNET`, and `VIBRATE` [pkg/android/phoenix/AndroidManifest.xml:12-14]().
*   **Activity Lifecycle:** The `RetroActivityFuture` is the primary entry point for the native code, mapping to the `retroarch-activity` library and the `ANativeActivity_onCreate` entry point [pkg/android/phoenix/AndroidManifest.xml:32-35]().

### Android Code Entity Mapping

```mermaid
graph TD
    subgraph "Java Layer (com.retroarch.browser)"
        A["RetroArchApplication"] --> B["MainMenuActivity (Alias)"]
        B --> C["RetroActivityFuture"]
    end

    subgraph "JNI / Native Bridge"
        C -- "android.app.lib_name" --> D["libretroarch-activity.so"]
        D -- "ANativeActivity_onCreate" --> E["Native Runloop (platform_unix.c)"]
    end

    subgraph "Native Platform Logic"
        E --> F["android_app_write_cmd()"]
        E --> G["android_run_events()"]
    end
```

Sources: [pkg/android/phoenix/AndroidManifest.xml:2-72](), [frontend/drivers/platform_unix.c:227-247]()

## Nintendo Console Platforms

### Nintendo Wii U
The Wii U port uses `Makefile.wiiu` and can be built as a standard Homebrew Launcher ELF or an RPX (Wii U executable format) [Makefile.wiiu:3-4]().

*   **Compilation Units:** Conditional compilation handles `GRIFFIN_BUILD` (single unit) versus standard builds [Makefile.wiiu:110-182]().
*   **Platform Drivers:** Uses `frontend/drivers/platform_wiiu.c` for environment settings, path initialization (e.g., `sd:/retroarch/`), and drive list parsing [frontend/drivers/platform_wiiu.c:75-194]().
*   **Graphics:** Implements specialized GX2 shaders for menu effects like `bokeh`, `snow`, and `ribbon` [Makefile.wiiu:100-109]().

### Nintendo 3DS (CTR)
The 3DS port uses `Makefile.ctr` and `Makefile.cores` to manage unique metadata for every libretro core, including `APP_UNIQUE_ID` and `APP_PRODUCT_CODE` [pkg/ctr/Makefile.cores:1-200]().

## Sony PlayStation Platforms (PS2/Vita)

### PlayStation 2 (PS2SDK)
The PS2 port requires extensive I/O processor (IOP) management and custom driver loading.

*   **IOP Management:** `reset_IOP()` initializes RPC and patches the IOP to allow loading custom modules (IRX) [frontend/drivers/platform_ps2.c:118-130]().
*   **Driver Initialization:** `init_drivers()` loads essential modules for `fileXio`, `memcard`, `usb`, and `mx4sio` [frontend/drivers/platform_ps2.c:175-180]().
*   **Graphics:** Uses `gsKit` for the Emotion Engine. The `ps2_video_t` struct manages `GSGLOBAL` and `GSTEXTURE` objects for core and menu rendering [gfx/drivers/ps2_gfx.c:76-113]().

### PlayStation 2 Build Data Flow

```mermaid
graph LR
    subgraph "EE (Emotion Engine)"
        A["platform_ps2.c"] --> B["init_drivers()"]
        B --> C["init_usb_driver()"]
        B --> D["init_mx4sio_driver()"]
        A --> E["gsKit_init()"]
    end

    subgraph "IOP (I/O Processor)"
        C --> F["usbd.irx"]
        D --> G["mx4sio.irx"]
    end

    subgraph "Hardware"
        F --> H["USB Ports"]
        G --> I["SD via Memory Card Slot"]
    end
```

Sources: [frontend/drivers/platform_ps2.c:118-186](), [gfx/drivers/ps2_gfx.c:76-113]()

### PlayStation Vita
The Vita port shares logic with the PSP driver in `platform_psp.c` but uses `psp2` headers for power management and system parameters [frontend/drivers/platform_psp.c:25-30](). It initializes default directories in `ux0:/data/retroarch/` [frontend/drivers/platform_psp.c:97-97]().

## Emscripten (Web Player)

The Web Player uses Emscripten to cross-compile the codebase into WebAssembly.

*   **Platform Logic:** `frontend/drivers/platform_emscripten.c` handles the browser-based environment.
*   **Build System:** `Makefile.emscripten` defines the compilation flags required for Wasm output.

## UWP and Xbox

The Universal Windows Platform (UWP) build targets Windows 10/11 and Xbox consoles (One/Series).

*   **Platform Implementation:** `frontend/drivers/platform_uwp.c` handles the WinRT application lifecycle.
*   **Entry Point:** `uwp/uwp_main.cpp` provides the `IFrameworkView` implementation required for UWP apps.

## Qt Desktop UI Companion

The Qt UI (`WIMP`) is a desktop companion interface available on Windows, Linux, and macOS. It is enabled by `HAVE_QT`.

*   **Architecture:** It runs alongside the main RetroArch process, communicating via the `ui_companion_driver` interface [ui/drivers/ui_qt.cpp:74-74]().
*   **Thumbnail Loading:** Uses a threaded `ThumbnailLoader` class which inherits from `QThread`. It utilizes `image_texture_load` to decode images without blocking the UI thread [ui/drivers/ui_qt.h:120-204]().
*   **Styling:** Supports dynamic themes via Qt stylesheets (`qt_theme_default_stylesheet`, `qt_theme_dark_stylesheet`) [ui/drivers/ui_qt.cpp:179-230]().

## Build Flags and SDK Summary

| Platform | Toolchain / SDK | Key Build Flags | Path Defaults |
| :--- | :--- | :--- | :--- |
| **Android** | Gradle / NDK | `HAVE_VULKAN`, `HAVE_SAF` | App Private Dir |
| **Wii U** | WUT / devkitPPC | `WIIU`, `HAVE_GX2` | `sd:/retroarch/` |
| **PS2** | PS2SDK | `PS2`, `HAVE_GSKIT` | `host:`, `mass:`, `pfs:` |
| **Windows** | MSVC / MinGW | `_WIN32`, `HAVE_D3D11` | `%APPDATA%\RetroArch` |
| **macOS/iOS** | Xcode | `OSX`, `IOS`, `HAVE_METAL` | `~/Documents/RetroArch` |

Sources: [frontend/drivers/platform_win32.c:77-95](), [frontend/drivers/platform_darwin.m:131-154](), [frontend/drivers/platform_wiiu.c:106-144](), [frontend/drivers/platform_ps2.c:60-116]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/Settings-Checks.yml
- config.def.h
- configuration.c
- configuration.h
- intl/h2json.py
- intl/json2h.py
- intl/msg_hash_ar.h
- intl/msg_hash_ast.h
- intl/msg_hash_be.h
- intl/msg_hash_ca.h
- intl/msg_hash_chs.h
- intl/msg_hash_cht.h
- intl/msg_hash_cs.h
- intl/msg_hash_de.h
- intl/msg_hash_el.h
- intl/msg_hash_eo.h
- intl/msg_hash_es.h
- intl/msg_hash_fi.h
- intl/msg_hash_fr.h
- intl/msg_hash_ga.h
- intl/msg_hash_gl.h
- intl/msg_hash_hu.h
- intl/msg_hash_it.h
- intl/msg_hash_ja.h
- intl/msg_hash_ko.h
- intl/msg_hash_lbl.h
- intl/msg_hash_nl.h
- intl/msg_hash_pl.h
- intl/msg_hash_pt_br.h
- intl/msg_hash_pt_pt.h
- intl/msg_hash_ru.h
- intl/msg_hash_sk.h
- intl/msg_hash_sv.h
- intl/msg_hash_tr.h
- intl/msg_hash_uk.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- intl/msg_hash_vn.h
- intl/progress.h
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_setting.c
- msg_hash.h
- msg_hash_lbl_str.h
- retroarch.c
- retroarch.h
- tools/msg_hash_name_harness.py
- tools/settings_migrate_group.py
- tools/settings_migrate_selftest.py

</details>



This document explains RetroArch's internationalization (i18n) system, which provides multi-language support across the frontend. It covers the architecture of the message hash system, the Crowdin-based translation workflow, UTF-8 handling for non-Latin scripts, and the maturity metrics used to track language coverage.

## Overview

RetroArch's internationalization system is built on a high-performance message lookup architecture. Instead of using traditional `gettext` (.po/.mo) files which can be heavy for console platforms or rely on external libraries, RetroArch uses a specialized string table (`msg_hash_strtab_t`) system. Translations are compiled into the binary as packed constant string tables, ensuring zero relocations and minimal memory overhead, as languages that are never activated do not become memory-resident.

The system manages:
- **UI Strings**: Labels for menu items, buttons, and tabs.
- **Sublabels**: Descriptive text appearing under menu entries.
- **Contextual Help**: Detailed instructions displayed when a user requests help for a specific setting.
- **Maturity Tracking**: Metrics on translation completeness and approval.

Sources: [msg_hash.h:56-71](), [intl/progress.h:1-172]()

## Architecture and Data Flow

The system uses a unique identifier (enum `msg_hash_enums`) for every string. These identifiers are mapped to localized strings using the `MSG_HASH` macro and resolved via the `msg_hash_strtab_lookup` function.

### Logic to Entity Mapping

The following diagram bridges the "Natural Language Space" (what the user sees) to the "Code Entity Space" (how the developer interacts with the strings).

**Title: i18n Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        ENUM["msg_hash_enums (MENU_ENUM_LABEL_VALUE_MAIN_MENU)"]
        STRTAB["msg_hash_strtab_t"]
        INDEX["msg_hash_strtab_index_t"]
        LOOKUP["msg_hash_strtab_lookup()"]
    end

    subgraph "Natural Language Space"
        EN["Main Menu"]
        FR["Menu principal"]
        RU["Главное меню"]
        JA["メインメニュー"]
    end

    ENUM --> LOOKUP
    STRTAB --> LOOKUP
    INDEX --> LOOKUP
    
    LOOKUP -- "msg_hash_us.c" --> EN
    LOOKUP -- "msg_hash_fr.h" --> FR
    LOOKUP -- "msg_hash_ru.h" --> RU
    LOOKUP -- "msg_hash_ja.h" --> JA

    subgraph "Runtime Resolution"
        LANG_SET["settings->uints.menu_language"]
        ACTIVATE["msg_hash_set_uint(MSG_HASH_USER_LANGUAGE, lang)"]
    end

    LANG_SET --> ACTIVATE
    ACTIVATE --> LOOKUP
    LOOKUP -- "Returns const char*" --> UI["Menu Display"]
```
Sources: [msg_hash.h:87-116](), [intl/msg_hash_ru.h:15-80](), [retroarch.c:9811]()

### Label, Sublabel, and Help Hierarchy

RetroArch strings are often grouped into a hierarchy to provide a rich user interface. A single setting typically has three to four associated strings defined via the `MENU_LABEL` or `MENU_LBL_H` macros:
1.  **Label**: The short name of the setting.
2.  **Sublabel**: A brief description appearing below the label.
3.  **Help**: A verbose explanation of the functionality.

Example implementation in Russian:
[intl/msg_hash_ru.h:191-193]()
```c
/* ad397ac8 */
"Этот параметр позволяет выбрать, какое ядро RetroArch будет использовать."
/* 5468d309 */
"Загрузить ядро"
```
In the code, these are resolved by the menu callback system, specifically `menu_cbs_sublabel.c` and `menu_cbs_title.c`.

Sources: [msg_hash.h:74-84](), [menu/cbs/menu_cbs_sublabel.c:70-75](), [menu/cbs/menu_cbs_title.c:38-45]()

## Translation Workflow and Crowdin

RetroArch utilizes **Crowdin** for community translations. This is a strict requirement: manual modifications to `msg_hash_*.h` files (except for the base English file `msg_hash_us.h`) are prohibited because they are machine-generated by `intl/json2h.py`.

**Title: Translation Lifecycle**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant US as "msg_hash_us.h"
    participant CRW as "Crowdin Platform"
    participant TR as "Community Translators"
    participant PY as "intl/json2h.py"
    participant INT as "intl/msg_hash_*.h"

    Dev->>US: Add new MSG_HASH(ID, "string")
    US->>CRW: Automated Sync (Source)
    TR->>CRW: Translate and Approve
    CRW->>PY: Export JSON
    PY->>INT: Generate Packed String Tables
    INT->>Dev: Compile-ready localized headers
```
Sources: [intl/msg_hash_us.h:9-21](), [intl/msg_hash_ru.h:1-10](), [intl/msg_hash_fr.h:1-10]()

## Technical Implementation Details

### Packed String Tables and Indexing
To minimize memory usage, translations (other than English) are stored as "Packed Blobs". A `msg_hash_strtab_t` contains a single `blob` where all strings are concatenated. An index is built eagerly on language activation to allow $O(1)$ lookups.

[msg_hash.h:88-97]()
```c
typedef struct msg_hash_strtab
{
   const uint32_t     *ids;  /* one id per row */
   const char *const  *strs; /* NULL when blob is used */
   uint32_t            count;
   const char         *blob; /* packed encoding */
} msg_hash_strtab_t;
```
The function `msg_hash_strtab_index_build` walks the blob once to recover offsets and populate the `id_slots` lookup table.

Sources: [msg_hash.h:88-110](), [intl/msg_hash_ru.h:15-140]()

### UTF-8 and Non-Latin Script Handling
RetroArch mandates UTF-8 for all translation files. To ensure compatibility with MSVC compilers (which may default to local codepages), every translation header includes a pragma to force UTF-8 interpretation.

[intl/msg_hash_us.h:1-7]()
```c
#if defined(_MSC_VER) && !defined(_XBOX) && (_MSC_VER >= 1500 && _MSC_VER < 1900)
#if (_MSC_VER >= 1700)
#pragma execution_character_set("utf-8")
#endif
#pragma warning(disable:4566)
#endif
```
Sources: [intl/msg_hash_us.h:1-7](), [intl/msg_hash_ru.h:4-13](), [intl/msg_hash_ja.h:1-7]()

### Progress and Maturity Metrics
The file `intl/progress.h` tracks translation health via two metrics per language:
1.  `_TRANSLATED`: Percentage of strings with a translation.
2.  `_APPROVED`: Percentage of strings reviewed/approved on Crowdin.

| Language | Translated % | Approved % |
| :--- | :--- | :--- |
| French | 100 | 100 |
| Spanish | 100 | 96 |
| Russian | 98 | 7 |
| Japanese | 82 | 0 |
| Chinese (Simplified) | 89 | 37 |

Sources: [intl/progress.h:49-51](), [intl/progress.h:61-63](), [intl/progress.h:93-95](), [intl/progress.h:125-127](), [intl/progress.h:165-167]()

## Language Coverage Summary

RetroArch supports over 40 languages across various scripts:
- **Latin**: English (US/UK), French, German, Spanish, Italian, Portuguese, etc.
- **Cyrillic**: Russian, Belarusian, Ukrainian, Bulgarian.
- **East Asian (CJK)**: Chinese (Simplified/Traditional), Japanese, Korean.
- **RTL**: Arabic, Hebrew, Persian.
- **Others**: Greek, Thai, Vietnamese, Turkish, Asturian, Esperanto, Galician.

Sources: [intl/progress.h:1-172](), [intl/msg_hash_ar.h:1-10](), [intl/msg_hash_th.h:1-10](), [intl/msg_hash_vn.h:1-10]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cheevos/cheevos.c
- cheevos/cheevos.h
- cheevos/cheevos_client.c
- cheevos/cheevos_client.h
- cheevos/cheevos_locals.h
- cheevos/cheevos_menu.c
- cheevos/cheevos_menu.h
- network/cloud_sync/google_drive.c
- network/cloud_sync/s3.c
- network/cloud_sync/webdav.c
- network/cloud_sync_driver.c
- network/cloud_sync_driver.h
- network/netplay/README
- network/netplay/netplay.h
- network/netplay/netplay_defines.h
- network/netplay/netplay_frontend.c
- network/netplay/netplay_nsnetservice.m
- network/netplay/netplay_private.h
- tasks/task_cloudsync.c

</details>



This page provides a high-level overview of RetroArch's advanced feature set, which extends the frontend's capabilities beyond basic emulation. These features include synchronized online multiplayer, achievement tracking, cloud-based save synchronization, and deep internationalization.

Advanced features are typically implemented as asynchronous background tasks using the `retro_task_t` system to ensure the main runloop remains responsive. [tasks/tasks_internal.h:1-100]()

## Netplay System

Netplay is RetroArch's implementation of online multiplayer, allowing users to play games together over a network by synchronizing game states between instances.

### Architecture
The netplay system uses a client-server model where one instance acts as the host and others connect as clients. It utilizes a sophisticated rollback architecture, maintaining a ring of state buffers to synchronize deterministic cores. [network/netplay/README:20-40](). To facilitate connections through firewalls, RetroArch supports MITM (Man-In-The-Middle) relay servers and NAT traversal (UPnP/PMP). [network/netplay/netplay_frontend.c:208-214](), [network/natt.c:1-50]().

### Technical Components
*   **Protocol**: Defined by `netplay_cmd` constants such as `NETPLAY_CMD_INPUT`, `NETPLAY_CMD_SYNC`, and `NETPLAY_CMD_CRC` for state verification. [network/netplay/netplay_private.h:95-201]()
*   **Discovery**: Supports LAN scanning via `DISCOVERY_QUERY_MAGIC` to find local rooms. [network/netplay/netplay_frontend.c:141-143]()
*   **Spectating**: Allows users to join sessions without sending input via `NETPLAY_CMD_SPECTATE`. [network/netplay/netplay_private.h:128-130]()

```mermaid
flowchart TB
    subgraph "Netplay Logic (Code Entities)"
        A["netplay_frontend.c"] -->|"Manages"| B["netplay_t (State Struct)"]
        B --> C["netplay_private.h (Command Protocol)"]
        A --> D["natt.c (NAT Traversal / UPnP)"]
        A --> E["netplay_rooms_parse (Lobby API)"]
    end
    
    subgraph "Communication Layer"
        F["net_socket.h (TCP/UDP)"]
        G["mitm_server_t (Relay Servers)"]
        H["Discord Presence (HAVE_DISCORD)"]
    end

    A --- F
    B --- G
    B --- H
```

For detailed technical information on synchronization, relay servers, and NAT traversal, see **[Netplay System](#10.1)**.

Sources: [network/netplay/netplay_frontend.c:132-211](), [network/netplay/netplay_private.h:95-201](), [network/netplay/README:1-60]()

## RetroAchievements Integration

RetroArch integrates with the RetroAchievements.org API to provide trophy-like achievements for classic games. This system relies on the `rcheevos` library to evaluate memory-based triggers in real-time.

### Integration Points
The integration is primarily handled in `cheevos.c`, which manages the client logic, and `cheevos_client.c`, which handles HTTP API communication via `rc_client_t`. [cheevos/cheevos.c:83-115]()

*   **Hardcore Mode**: Managed via `hardcore_allowed` and `hardcore_being_enabled` flags to disable features like savestates and cheats. [cheevos/cheevos_locals.h:122-125]()
*   **Memory Mapping**: The `rc_libretro_memory_regions_t` structure maps achievement addresses to core memory. [cheevos/cheevos_locals.h:86]()
*   **Rich Presence**: Uses `rcheevos_get_richpresence` to generate status strings based on in-game memory values. [cheevos/cheevos.h:59]()

For technical details on the evaluation engine and API communication, see **[RetroAchievements Integration](#10.2)**.

Sources: [cheevos/cheevos.c:1-115](), [cheevos/cheevos_locals.h:83-130](), [cheevos/cheevos_client.c:92-144]()

## Cloud Sync and Online Features

RetroArch supports modern online features including cloud-based save synchronization and an integrated online updater for cores, assets, and databases.

### Cloud Synchronization
The cloud sync system uses a state machine (`task_cloud_sync_phase`) to handle asynchronous uploads and downloads to various backends. [tasks/task_cloudsync.c:46-55]()

| Backend | Implementation Detail |
| :--- | :--- |
| **WebDAV** | Generic support via `webdav_state_t` with Digest/Basic auth. [network/cloud_sync/webdav.c:49-65]() |
| **S3** | Amazon S3 and Cloudflare R2 support with multipart upload logic. [network/cloud_sync/s3.c:29-80]() |
| **Google Drive** | Integrated driver for Google storage via `google_drive.c`. |
| **Conflict Resolution** | Managed via `conflict_resolution` modes (keep local vs server). [tasks/task_cloudsync.c:86-88]() |

### Online Updater
The online updater leverages the task system to fetch manifest files and compressed packages. It includes automated core updating, thumbnail downloading, and playlist database management. [tasks/tasks_internal.h:1-200]()

```mermaid
flowchart LR
    subgraph "Cloud Sync Pipeline"
        A["task_cloudsync.c"] -->|"State Machine"| B["task_cloud_sync_state_t"]
        B --> C{"cloud_sync_driver.h"}
        C --> D["webdav.c"]
        C --> E["s3.c"]
        C --> F["google_drive.c"]
    end
```

For details on sync backends and conflict resolution, see **[Cloud Sync and Online Features](#10.3)**.

Sources: [tasks/task_cloudsync.c:46-92](), [network/cloud_sync/webdav.c:49-94](), [network/cloud_sync/s3.c:55-80]()

## Internationalization (i18n)

RetroArch features a robust message hash system that supports dozens of languages, including non-Latin scripts.

### The Message Hash System
UI strings are never hardcoded as literals in the menu drivers. Instead, they are referenced via the `MSG_HASH()` macro, which retrieves the appropriate translation from a language-specific header file. [intl/msg_hash_us.h:1-50]()

### Translation Maturity
The project tracks translation progress and approval status in `progress.h`. Several languages maintain 100% translation coverage, ensuring a localized experience across the global user base. [intl/progress.h:33-163]()

Sources: [intl/progress.h:1-164](), [intl/msg_hash_us.h:1-100]()

---

# Page: Netplay System

# Netplay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- libretro-common/include/net/net_compat.h
- libretro-common/include/net/net_http.h
- libretro-common/include/net/net_socket.h
- libretro-common/net/net_compat.c
- libretro-common/net/net_http.c
- libretro-common/net/net_socket.c
- libretro-common/net/net_socket_ssl_bear.c
- libretro-common/net/net_socket_ssl_mbed.c
- network/natt.c
- network/netplay/README
- network/netplay/netplay.h
- network/netplay/netplay_frontend.c
- network/netplay/netplay_private.h
- samples/tasks/http/Makefile.dedup
- samples/tasks/http/Makefile.stress
- samples/tasks/http/Makefile.task_lifetime
- samples/tasks/http/http_task_lifetime_test.c
- samples/tasks/http/http_transfer_stress_test.c
- samples/tasks/http/http_url_dedup_test.c
- tasks/task_core_backup.c
- tasks/task_core_updater.c
- tasks/task_http.c
- tasks/task_http_emscripten.c
- tasks/task_netplay_lan_scan.c
- tasks/task_netplay_nat_traversal.c
- tasks/task_pl_thumbnail_download.c
- tasks/task_playlist_manager.c
- tasks/task_wifi.c
- tools/ranetplayer/Makefile
- tools/ranetplayer/README
- tools/ranetplayer/ranetplayer.c

</details>



The Netplay System enables multiplayer gaming over network connections by synchronizing emulation state and inputs between multiple RetroArch instances. This system supports a rollback-based synchronization model, relay server infrastructure for NAT traversal, and a centralized lobby system.

## System Overview

RetroArch netplay operates by expecting input to come delayed from the network, then rewinding and re-playing with the delayed input to maintain a consistent state across all participants [network/netplay/README:14-18](). It requires deterministic cores, identical content/cores on all sides, and primarily joypad-based input [network/netplay/README:1-9]().

### Core Architecture and State Machine

The system uses a ring of state buffers to manage frames [network/netplay/README:20-21](). Each buffer tracks three primary pointers:
*   **Self**: The current local emulation frame [network/netplay/README:28-31]().
*   **Other**: The last frame where all participants were in perfect sync [network/netplay/README:32-35]().
*   **Unread**: The first frame for which remote player data has not yet been received [network/netplay/README:37-39]().

#### Netplay Data Flow

```mermaid
graph TB
    subgraph "Local Instance (netplay_t)"
        InputNet["input_state_net()<br/>Combines local/remote input"]
        Runloop["runloop_iterate()<br/>Main execution"]
        StateBuf["State Buffer Ring<br/>Savestates + Input history"]
    end

    subgraph "Network Layer (netplay_frontend.c)"
        Send["netplay_send_packet()<br/>Distribute input/state"]
        Recv["netplay_recv_packet()<br/>Process incoming CMDs"]
    end

    subgraph "External Entities"
        Peer["Remote Peer<br/>RetroArch Instance"]
        Relay["MITM Relay Server<br/>(nyc, madrid, etc)"]
        Lobby["Lobby Server<br/>Room management"]
    end

    Runloop -->|Poll| InputNet
    InputNet -->|Read/Write| StateBuf
    Runloop -->|Serialize| StateBuf
    StateBuf -->|Sync| Send
    Send --> Peer
    Peer --> Recv
    Recv -->|Update| StateBuf
    
    Send -.->|Tunnel| Relay
    Relay -.-> Peer
    
    Send -.->|Announce| Lobby
```
Sources: [network/netplay/README:20-47](), [network/netplay/netplay_frontend.c:204-214](), [network/netplay/netplay_private.h:83-201]()

## Protocol and Commands

The netplay protocol uses 32-bit command identifiers followed by a 32-bit payload size in network byte order [network/netplay/README:135-138]().

### Key Protocol Commands (netplay_cmd)
| Command | Hex | Purpose |
| :--- | :--- | :--- |
| `NETPLAY_CMD_INPUT` | `0x0003` | Sends local input data for a specific frame [network/netplay/netplay_private.h:109](). |
| `NETPLAY_CMD_SYNC` | `0x0023` | Initial synchronization (SRAM, frame count) [network/netplay/netplay_private.h:126](). |
| `NETPLAY_CMD_LOAD_SAVESTATE` | `0x0042` | Forces a client to load a specific state [network/netplay/netplay_private.h:149](). |
| `NETPLAY_CMD_STALL` | `0x0045` | Requests a fast client to wait for a slow peer [network/netplay/netplay_private.h:158](). |
| `NETPLAY_CMD_CRC` | `0x0040` | Sends a hash of the state to verify synchronization [network/netplay/netplay_private.h:142](). |

Sources: [network/netplay/netplay_private.h:95-201]()

## NAT Traversal and Discovery

RetroArch implements multiple strategies to bypass firewalls and facilitate connections.

### NAT Traversal (natt.c)
The system utilizes UPnP and NAT-PMP to automatically map ports on the local router. The implementation scores available network interfaces and selects the one closest to the gateway [tasks/task_netplay_nat_traversal.c:36-162]().
*   **Key Function**: `task_netplay_nat_traversal_handler()` manages the discovery and port mapping state machine [tasks/task_netplay_nat_traversal.c:164-240]().
*   **Discovery**: The system uses `NAT_TRAVERSAL_STATUS_DISCOVERY` to initiate SSDP searches [tasks/task_netplay_nat_traversal.c:176-183]().

### LAN Discovery
For local networks, RetroArch uses UDP broadcasts on port 55435 (`RARCH_DISCOVERY_PORT`) [network/netplay/netplay_private.h:36]().
*   **Discovery Magics**: Uses `DISCOVERY_QUERY_MAGIC` (RANQ) and `DISCOVERY_RESPONSE_MAGIC` (RANS) to identify peers [network/netplay/netplay_frontend.c:141-142]().
*   **Implementation**: Discovery sockets `lan_ad_server_fd` and `lan_ad_client_fd` are tracked in the global networking state [network/netplay/netplay.h:162-163]().

### MITM Relay Servers
When direct P2P fails, RetroArch can tunnel traffic through a relay server.
*   **Predefined Servers**: Includes `nyc`, `madrid`, `saopaulo`, and `singapore` [network/netplay/netplay_frontend.c:208-214]().
*   **Magic Headers**: Uses `MITM_SESSION_MAGIC` (RATS), `MITM_LINK_MAGIC` (RATL), and `MITM_ADDR_MAGIC` (RATA) for relay negotiation [network/netplay/netplay_frontend.c:145-147]().

## Content and Room Management

### Room Parsing
Lobby data is represented by the `netplay_room` structure, containing metadata for matchmaking [network/netplay/netplay.h:70-97]().
*   **Fields**: Includes `gamecrc`, `mitm_session`, `host_method`, and `has_password` [network/netplay/netplay.h:74-92]().
*   **Parser**: `netplay_rooms_parse()` processes lobby data into the internal `netplay_rooms` list [network/netplay/netplay.h:189-192]().

### HTTP and Update Integration
Netplay often interacts with the `net_http` module for lobby updates and core/content downloads.
*   **HTTP Tasks**: `task_http_transfer_handler` manages non-blocking HTTP requests for netplay rooms and other online features [tasks/task_http.c:194-224]().
*   **Sink Mechanism**: The system supports streaming HTTP data directly to disk via `net_http_sink_t` to minimize memory overhead [libretro-common/net/net_http.c:171-181]().

Sources: [network/netplay/netplay.h:70-171](), [tasks/task_http.c:194-224](), [libretro-common/net/net_http.c:122-154]()

## Synchronization and Rollback

### The Rollback Loop
The system ensures synchronization by loading save states when a desync is detected or when delayed remote input arrives.
1.  **Capture**: Every frame, the core state is serialized into the ring buffer [network/netplay/README:61-62]().
2.  **Simulation**: If remote input is missing, RetroArch predicts input based on the last known state [network/netplay/README:67-70]().
3.  **Correction**: When real input arrives, if it differs from the prediction, the system loads the state from the `Other` frame and "replays" the core up to the current frame [network/netplay/README:75-82]().

### BSV Replay System
Netplay leverages the BSV format for recording and replaying input streams. This is integrated into the synchronization logic to allow "Catch-up" execution where the core runs without video/audio output to synchronize state [network/netplay/README:78-83]().

## Implementation Details

### Important Files
*   `network/netplay/netplay_frontend.c`: Primary entry point for netplay logic and socket management [network/netplay/netplay_frontend.c:1]().
*   `network/netplay/netplay_private.h`: Definition of the protocol, command IDs, and internal state structures [network/netplay/netplay_private.h:1]().
*   `tasks/task_netplay_nat_traversal.c`: Background task for UPnP/NAT-PMP negotiation [tasks/task_netplay_nat_traversal.c:1]().
*   `libretro-common/net/net_socket.c`: Platform-agnostic socket abstraction used by netplay [libretro-common/net/net_socket.c:1]().

### Performance Considerations
*   **TCP_NODELAY**: Netplay sockets are set to `TCP_NODELAY` to disable Nagle's algorithm and reduce jitter [network/netplay/netplay_frontend.c:89-96]().
*   **Stall Detection**: The system monitors `MAX_SERVER_STALL_TIME_USEC` (5 seconds) to detect hung peers and prevent local UI freezes [network/netplay/netplay_private.h:47]().

### Synchronization Diagram: Code Entity Space

```mermaid
classDiagram
    class netplay_t {
        +uint32_t self_frame_count
        +uint32_t other_frame_count
        +uint32_t read_frame_count
        +size_t buffer_size
    }
    class net_driver_state_t {
        +netplay_t* data
        +netplay_room* room_list
        +int lan_ad_server_fd
        +int lan_ad_client_fd
    }
    class netplay_cmd {
        <<enumeration>>
        NETPLAY_CMD_INPUT
        NETPLAY_CMD_SYNC
        NETPLAY_CMD_CRC
        NETPLAY_CMD_STALL
    }
    
    net_driver_state_t "1" *-- "1" netplay_t : manages
    netplay_t "1" -- "*" netplay_cmd : dispatches
    netplay_t ..> net_socket_t : uses for I/O
```
Sources: [network/netplay/netplay.h:140-171](), [network/netplay/netplay_private.h:18-201](), [network/netplay/netplay_frontend.c:222-227]()

---

# Page: RetroAchievements Integration

# RetroAchievements Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- audio/drivers/switch_audio.c
- audio/drivers/switch_audio_compat.h
- audio/drivers/switch_libnx_audren_audio.c
- audio/drivers/switch_libnx_audren_thread_audio.c
- audio/drivers/switch_thread_audio.c
- audio/librsound.c
- cheevos/cheevos.c
- cheevos/cheevos.h
- cheevos/cheevos_client.c
- cheevos/cheevos_client.h
- cheevos/cheevos_locals.h
- cheevos/cheevos_menu.c
- cheevos/cheevos_menu.h
- cheevos/cheevos_rvz.c
- deps/libsmb2/lib/dcerpc-lsa.c
- deps/libsmb2/lib/dcerpc.c
- deps/libsmb2/lib/init.c
- deps/libsmb2/lib/libsmb2.c
- deps/libsmb2/lib/ntlmssp.c
- deps/libsmb2/lib/pdu.c
- deps/libsmb2/lib/smb2-cmd-query-directory.c
- deps/libsmb2/lib/smb2-data-file-info.c
- deps/libsmb2/lib/smb3-seal.c
- deps/libsmb2/lib/socket.c
- deps/libsmb2/lib/sync.c
- deps/libsmb2/lib/unicode.c
- libretro-common/file/archive_file_zstd.c
- libretro-common/hash/lrc_hash.c
- libretro-common/include/lrc_hash.h
- libretro-common/utils/md5.c

</details>



The RetroAchievements integration in RetroArch provides support for unlocking achievements, tracking leaderboards, and displaying player progress while playing supported cores. This system connects to the RetroAchievements.org service to download achievement definitions, monitor game memory in real-time via the `rcheevos` library, and submit achievement unlocks and leaderboard scores.

## System Architecture

The RetroAchievements system (internally "cheevos") is a modular subsystem that bridges libretro core memory with the `rcheevos` evaluation engine. It utilizes the RetroArch task system for non-blocking network operations and the graphics widget system for visual feedback.

### Core Components and Code Entities

```mermaid
graph TB
    subgraph "Logic Layer (cheevos/)"
        CMain["cheevos.c<br/>Main Logic & Callbacks"]
        CClient["cheevos_client.c<br/>HTTP API Dispatcher"]
        CMenu["cheevos_menu.c<br/>Menu Entry Management"]
        CLocals["cheevos_locals.h<br/>rcheevos_locals_t State"]
        CRVZ["cheevos_rvz.c<br/>RVZ/WIA Hashing Support"]
    end
    
    subgraph "Evaluation Layer (deps/rcheevos/)"
        RCRuntime["rc_runtime.c<br/>rc_runtime_t Engine"]
        RCHash["rc_hash.c<br/>Game Identification"]
        RCLibretro["rc_libretro.c<br/>Memory Mapping Bridge"]
        RCApi["rc_api_runtime.c<br/>Server Protocol"]
    end
    
    subgraph "RetroArch Subsystems"
        Tasks["tasks_internal.h<br/>Async HTTP Tasks"]
        Runloop["runloop.c<br/>Main Loop Integration"]
        Widgets["gfx_widgets.c<br/>Achievement Popups"]
        LRC_Hash["lrc_hash.c<br/>SHA/MD5 Implementations"]
    end

    CMain -->|Manages| CLocals
    CMain -->|Calls| RCRuntime
    CMain -->|Calls| RCLibretro
    CClient -->|Pushes| Tasks
    CClient -->|Uses| RCApi
    Runloop -->|Triggers| CMain
    CMain -->|Notifies| Widgets
    CMain -->|Uses| CRVZ
    CRVZ -->|Calls| LRC_Hash
    
    style CMain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RCRuntime fill:#f9f9f9,stroke:#333,stroke-width:2px
```
**Sources:** [cheevos/cheevos.c:87-115](), [cheevos/cheevos_locals.h:83-129](), [cheevos/cheevos_rvz.c:16-28]()

### Global State Management
The system state is encapsulated in the `rcheevos_locals_t` structure, which holds the `rc_client_t` instance, memory region mappings, and UI state.

| Field | Type | Description |
|-------|------|-------------|
| `client` | `rc_client_t*` | Primary handle for the `rcheevos` library state. |
| `memory` | `rc_libretro_memory_regions_t` | Mapping of achievement addresses to core memory pointers. |
| `hardcore_allowed` | `bool` | Flag indicating if current settings permit hardcore mode. |
| `menuitems` | `rcheevos_menuitem_t*` | Array of achievements currently displayed in the Quick Menu. |
| `load_generation` | `retro_atomic_int_t` | Atomic counter to drop stale background load completions. |

**Sources:** [cheevos/cheevos_locals.h:83-129](), [cheevos/cheevos.c:87-115]()

## Game Identification (rhash)

Before achievements can be loaded, the game must be identified using a unique hash. The `rhash` component of `rcheevos` handles this by scanning content.

- **Hashing Logic**: Located in `deps/rcheevos/include/rc_hash.h`.
- **RVZ/WIA Support**: Special handling for Dolphin compressed formats is implemented in `cheevos_rvz.c`, which parses `rvz_header_1_t` and `rvz_header_2_t` to extract disc headers and raw data for hashing. [cheevos/cheevos_rvz.c:134-165]()
- **Hash Implementations**: RetroArch provides high-performance SHA-256 and MD5 implementations in `libretro-common/hash/lrc_hash.c` and `libretro-common/utils/md5.c`, utilizing SIMD (SSE2/NEON) where available. [libretro-common/hash/lrc_hash.c:58-114]()

## Memory Mapping and Evaluation

The integration relies on translating abstract achievement addresses into physical pointers within the libretro core's memory space.

### Memory Initialization Flow
1. **Core Memory Query**: `rcheevos_get_core_memory_info` calls `core_get_memory` to retrieve `retro_ctx_memory_info_t`. [cheevos/cheevos.c:143-161]()
2. **Region Mapping**: `rcheevos_init_memory` processes the core's memory map (`retro_memory_map`) to identify regions like System RAM or Save RAM. [cheevos/cheevos.c:163-197]()
3. **Pointer Retrieval**: `rcheevos_patch_address` uses `rc_libretro_memory_find` to return a `uint8_t*` for a specific achievement address. [cheevos/cheevos.c:199-206]()

### Evaluation Engine (rcheevos)
The `rc_runtime_t` engine evaluates triggers every frame.

- **Trigger Evaluation**: Triggers are processed during the runloop via the `rcheevos_test()` call. [cheevos/cheevos.h:37]()
- **Measured Progress**: Achievements with progress bars use the `measured_progress` field in `rc_client_achievement_t` to update the UI. [cheevos/cheevos_menu.c:66-70]()

## Hardcore Mode and Enforcement

Hardcore mode ensures achievements are earned without the use of "cheating" features like Save States or Rewind.

- **Hardcore Active**: Checked via `rcheevos_hardcore_active()`. [cheevos/cheevos.h:46]()
- **Pause/Toggle**: `rcheevos_pause_hardcore` and `rcheevos_toggle_hardcore_paused` manage the temporary suspension of hardcore mode if illegal features are accessed. [cheevos/cheevos.h:43-45]()
- **Allowed Check**: `hardcore_allowed` is set to `false` if the system detects settings like cheats or certain core options that invalidate hardcore. [cheevos/cheevos_locals.h:122]()

## HTTP Client and API Integration

All server communication is routed through `cheevos_client.c` using the `rc_api` runtime and RetroArch's asynchronous task system.

```mermaid
sequenceDiagram
    participant RA as RetroArch (cheevos_client.c)
    participant Task as Task Queue (retro_task_t)
    participant Net as net_http
    participant Srv as RetroAchievements.org

    RA->>Task: task_push_http_transfer()
    Task->>Net: Send HTTP Request (GET/POST)
    Net->>Srv: API Call (Login, Unlock, Score)
    Srv-->>Net: JSON Response
    Net-->>Task: http_transfer_data_t
    Task->>RA: rcheevos_client_http_task_callback()
    RA->>RA: rc_api_parse_..._response()
```

- **User Agent**: Constructed in `rcheevos_get_user_agent`, combining `PACKAGE_VERSION`, OS info from the frontend driver, and the active core library name/version. [cheevos/cheevos_client.c:92-144]()
- **API Dispatch**: `rcheevos_client_http_task_callback` parses the `http_transfer_data_t` and passes it back to the `rcheevos` library via `rc_client_server_callback_t`. [cheevos/cheevos_client.c:246-258]()
- **Logging**: The system provides `rcheevos_log_url` and `rcheevos_log_post_url` which can filter sensitive parameters like passwords (`p=`) or tokens (`t=`) before writing to the log. [cheevos/cheevos_client.c:187-234]()

**Sources:** [cheevos/cheevos_client.c:92-144](), [cheevos/cheevos_client.c:246-258]()

## UI and Menu Integration

The Achievements menu displays the current game's progress and allows management of hardcore mode.

- **Menu Item Allocation**: `rcheevos_menu_allocate` dynamically manages the `rcheevos_menuitem_t` array, using `realloc` to expand capacity in blocks of 32. [cheevos/cheevos_menu.c:112-157]()
- **Badge Textures**: `rcheevos_get_badge_texture` retrieves textures for achievement icons. It supports grayscale conversion for locked achievements via `menu_badge_grayscale`. [cheevos/cheevos_menu.c:170-209]()
- **Rich Presence**: `rcheevos_get_richpresence` evaluates the game's rich presence script to generate a status string. [cheevos/cheevos.h:59]()

### Achievement States in Menu
| State | Description |
|-------|-------------|
| `RC_CLIENT_ACHIEVEMENT_STATE_LOCKED` | Achievement is active but not yet earned. |
| `RC_CLIENT_ACHIEVEMENT_STATE_UNLOCKED` | Achievement has been successfully earned. |
| `RC_CLIENT_ACHIEVEMENT_STATE_ACTIVE` | Currently being tracked (e.g., for "Almost There" indicators). |

**Sources:** [cheevos/cheevos_menu.c:49-78](), [cheevos/cheevos_locals.h:72-79]()

## Leaderboards and Progress

Leaderboards track values like high scores or fastest times.

- **Trackers**: Real-time display of leaderboard progress via `rcheevos_leaderboard_trackers_visibility_changed`. [cheevos/cheevos.h:53]()
- **Evaluation**: The `rcheevos` library handles the logic for starting and submitting leaderboards based on memory triggers.
- **Serialization**: The state of achievements and leaderboards is preserved across save states via `rcheevos_get_serialized_data` and `rcheevos_set_serialized_data`. [cheevos/cheevos.h:31-33]()

**Sources:** [cheevos/cheevos.h:53](), [cheevos/cheevos.h:31-33]()

---

# Page: Cloud Sync and Online Features

# Cloud Sync and Online Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai/game_ai.c
- ai/game_ai.h
- deps/libsmb2/examples/smb2-share-enum.c
- deps/libsmb2/include/libsmb2-private.h
- deps/libsmb2/include/smb2/libsmb2-dcerpc-srvsvc.h
- deps/libsmb2/include/smb2/libsmb2.h
- deps/libsmb2/include/smb2/smb2.h
- deps/libsmb2/lib/smb2-cmd-query-info.c
- deps/libsmb2/lib/smb2-cmd-write.c
- libretro-common/include/net/net_http.h
- libretro-common/net/net_http.c
- libretro-common/vfs/vfs_implementation_smb.c
- libretro-common/vfs/vfs_implementation_smb.h
- network/cloud_sync/google_drive.c
- network/cloud_sync/s3.c
- network/cloud_sync/smb.c
- network/cloud_sync/webdav.c
- network/cloud_sync_driver.c
- network/cloud_sync_driver.h
- network/netplay/netplay_defines.h
- network/netplay/netplay_nsnetservice.m
- samples/tasks/http/Makefile.dedup
- samples/tasks/http/Makefile.stress
- samples/tasks/http/Makefile.task_lifetime
- samples/tasks/http/http_task_lifetime_test.c
- samples/tasks/http/http_transfer_stress_test.c
- samples/tasks/http/http_url_dedup_test.c
- tasks/task_cloudsync.c
- tasks/task_core_backup.c
- tasks/task_core_updater.c
- tasks/task_http.c
- tasks/task_http_emscripten.c
- tasks/task_pl_thumbnail_download.c
- tasks/task_playlist_manager.c

</details>



This page documents RetroArch's cloud synchronization architecture and online content delivery systems. These features leverage an asynchronous task-based system to handle network I/O, file transfers, and state management without blocking the main runloop.

---

## Cloud Sync Architecture

RetroArch implements a bidirectional synchronization system primarily used for saves, states, and configuration files. The core logic resides in a state machine that coordinates between local manifests and remote server states.

### Task State Machine

The cloud sync process is managed by `task_cloudsync.c` using the `task_cloud_sync_state_t` structure. It progresses through several discrete phases to ensure data integrity and resolve conflicts.

| Phase | Code Entity | Description |
|:---|:---|:---|
| **Begin** | `CLOUD_SYNC_PHASE_BEGIN` | Initializes the sync task and checks driver availability. |
| **Fetch Manifest** | `CLOUD_SYNC_PHASE_FETCH_SERVER_MANIFEST` | Downloads the `manifest.server` from the backend to identify remote changes. |
| **Read Local** | `CLOUD_SYNC_PHASE_READ_LOCAL_MANIFEST` | Reads `manifest.local` to determine the state of the last successful sync. |
| **Build Current** | `CLOUD_SYNC_PHASE_BUILD_CURRENT_MANIFEST` | Scans the local filesystem to generate a manifest of current files. |
| **Diff** | `CLOUD_SYNC_PHASE_DIFF` | Compares Local, Server, and Current manifests to decide on Upload, Download, or Conflict. |
| **Update** | `CLOUD_SYNC_PHASE_UPDATE_MANIFESTS` | Executes file transfers and writes updated manifest files. |

**Diagram: Cloud Sync Task Lifecycle**

```mermaid
graph TD
    subgraph "task_cloudsync.c"
        START["task_cloud_sync_handler()"] --> INIT["CLOUD_SYNC_PHASE_BEGIN"]
        INIT --> FETCH["CLOUD_SYNC_PHASE_FETCH_SERVER_MANIFEST"]
        FETCH --> READ["CLOUD_SYNC_PHASE_READ_LOCAL_MANIFEST"]
        READ --> BUILD["CLOUD_SYNC_PHASE_BUILD_CURRENT_MANIFEST"]
        BUILD --> DIFF["CLOUD_SYNC_PHASE_DIFF"]
        
        DIFF -->|Upload| UP["task_cloud_sync_upload_current_file()"]
        DIFF -->|Download| DL["task_cloud_sync_fetch_server_file()"]
        DIFF -->|Next Item| DIFF
        
        UP --> FINISH["CLOUD_SYNC_PHASE_UPDATE_MANIFESTS"]
        DL --> FINISH
        FINISH --> END["CLOUD_SYNC_PHASE_END"]
    end

    subgraph "cloud_sync_driver.h"
        FETCH -.-> D_GET["driver->get()"]
        UP -.-> D_PUT["driver->put()"]
        DL -.-> D_GET
    end
```

Sources: [tasks/task_cloudsync.c:46-55](), [tasks/task_cloudsync.c:57-92](), [tasks/task_cloudsync.c:162-186]()

### Conflict Resolution

Conflict resolution is handled during the `CLOUD_SYNC_PHASE_DIFF` phase. The system compares file hashes (CRC32) stored in the manifests using the `CS_FILE_HASH` macro.

- **Non-Destructive Sync**: By default, RetroArch avoids overwriting newer local files unless the conflict resolution mode is explicitly set.
- **Resolution Modes**:
    - `0`: None (Skip conflicts).
    - `1`: Keep Local (Upload local version to server via `task_cloud_sync_upload_current_file`).
    - `2`: Keep Server (Download server version to local via `task_cloud_sync_fetch_server_file`).

Sources: [tasks/task_cloudsync.c:43-45](), [tasks/task_cloudsync.c:87-91](), [tasks/task_cloudsync.c:156-157]()

---

## Cloud Sync Backends

RetroArch abstracts cloud providers through the `cloud_sync_driver_t` interface.

### WebDAV Implementation
The WebDAV driver (`network/cloud_sync/webdav.c`) supports Basic and Digest authentication.

- **Authentication**: `webdav_create_digest_auth()` parses `WWW-Authenticate` headers to generate MD5-based response hashes.
- **State Management**: Uses `webdav_state_t` to store credentials, realms, and nonces.

Sources: [network/cloud_sync/webdav.c:49-65](), [network/cloud_sync/webdav.c:148-236]()

### Google Drive Implementation
The Google Drive backend (`network/cloud_sync/google_drive.c`) uses OAuth2 device flow for authentication.

- **Folder Resolution**: `gdrive_folder_walk_t` handles recursive folder lookups or creation by walking path segments.
- **Caching**: `gdrive_folder_entry_t` caches folder IDs to reduce API calls during sync.

Sources: [network/cloud_sync/google_drive.c:82-99](), [network/cloud_sync/google_drive.c:122-130]()

### Amazon S3 and Cloudflare R2
The S3 driver (`network/cloud_sync/s3.c`) supports AWS Signature Version 4.

- **Multipart Uploads**: `s3_calculate_multipart_plan()` calculates part sizes for large files (minimum 5MB per AWS spec).
- **URL Parsing**: `s3_parse_url()` handles both virtual-hosted and path-style layouts, including specific Cloudflare R2 logic.

Sources: [network/cloud_sync/s3.c:29-36](), [network/cloud_sync/s3.c:98-129](), [network/cloud_sync/s3.c:133-196]()

---

## Online Updater and Content Management

### Core Updater Pipeline
The core updater manages core lists and downloads via `task_core_updater.c`.

**Diagram: Core Download and Backup Flow**

```mermaid
sequenceDiagram
    participant CU as "task_core_updater.c"
    participant CB as "task_core_backup.c"
    participant HT as "task_http.c"
    participant VFS as "vfs_implementation.c"

    CU->>HT: task_push_http_transfer(index_url)
    HT-->>CU: core_updater_list_t
    CU->>CB: task_push_core_backup(local_core)
    Note over CB: CORE_BACKUP_ITERATE
    CB->>VFS: Write .bak / .zip
    CU->>HT: task_push_http_download_file(core_url)
```

Sources: [tasks/task_core_updater.c:101-125](), [tasks/task_core_backup.c:89-104](), [tasks/task_core_backup.c:106-136]()

### Playlist Manager and Thumbnails
The `task_playlist_manager.c` and `task_pl_thumbnail_download.c` handle playlist-related network tasks.

- **Playlist Sanitization**: `pl_manager_parse_step()` uses non-blocking I/O (`nbio_budget_t`) to parse large JSON playlists without stalling the UI.
- **Thumbnail Fetching**: `task_pl_thumbnail_get_thumbnail_paths()` constructs remote URLs using `FILE_PATH_CORE_THUMBNAILS_URL` and local system names.

Sources: [tasks/task_playlist_manager.c:81-113](), [tasks/task_pl_thumbnail_download.c:170-245]()

---

## Network Layer and Driver Support

### HTTP Transfer System
The underlying transport is `net_http.c`. It provides a connection pooling mechanism.

- **Draining**: `NET_HTTP_DRAIN_BUDGET` (256KB) bounds the amount of data processed per frame to prevent dropped frames in unthreaded builds.
- **Sinks**: `task_http_file_sink()` allows streaming HTTP bodies directly to disk via `filestream_write`, minimizing memory overhead.

Sources: [libretro-common/net/net_http.c:81-82](), [tasks/task_http.c:78-89]()

### SMB/Samba VFS
RetroArch includes an SMB VFS backend (`vfs_implementation_smb.c`) leveraging `libsmb2`.

- **Context Pooling**: `smb_context_pool` manages multiple SMB contexts for concurrent access.
- **Healing**: `smb_heal_if_dead()` detects transport failures via `smb2_echo` and transparently reconnects.

Sources: [libretro-common/vfs/vfs_implementation_smb.c:37-44](), [libretro-common/vfs/vfs_implementation_smb.c:142-162](), [libretro-common/vfs/vfs_implementation_smb.c:221-226]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGES.md
- Makefile
- Makefile.common
- command.c
- command.h
- config.def.h
- config.def.keybinds.h
- configuration.c
- configuration.h
- configure
- content.h
- gfx/video_driver.c
- gfx/video_driver.h
- griffin/griffin.c
- input/input_defines.h
- input/input_driver.c
- input/input_driver.h
- input/input_overlay.h
- intl/msg_hash_lbl.h
- intl/msg_hash_us.c
- intl/msg_hash_us.h
- libretro-common/features/features_cpu.c
- libretro-common/include/features/features_cpu.h
- libretro-common/include/libretro.h
- libretro-common/include/retro_miscellaneous.h
- libretro-common/samples/encodings/crc32/Makefile
- libretro-common/samples/encodings/crc32/crc32_test.c
- menu/cbs/menu_cbs_deferred_push.c
- menu/cbs/menu_cbs_ok.c
- menu/cbs/menu_cbs_sublabel.c
- menu/cbs/menu_cbs_title.c
- menu/drivers/materialui.c
- menu/drivers/ozone.c
- menu/drivers/rgui.c
- menu/drivers/xmb.c
- menu/menu_cbs.h
- menu/menu_displaylist.c
- menu/menu_displaylist.h
- menu/menu_driver.c
- menu/menu_driver.h
- menu/menu_setting.c
- msg_hash.c
- msg_hash.h
- msg_hash_lbl_str.h
- qb/config.comp.sh
- qb/config.libs.sh
- qb/config.moc.sh
- qb/config.params.sh
- qb/qb.comp.sh
- qb/qb.init.sh
- qb/qb.libs.sh
- qb/qb.make.sh
- qb/qb.moc.sh
- qb/qb.params.sh
- qb/qb.system.sh
- retroarch.c
- retroarch.h
- runloop.c
- runloop.h
- tasks/task_content.c
- tasks/task_netplay_find_content.c
- tasks/task_overlay.c
- tasks/task_save.c
- tasks/task_screenshot.c

</details>



This glossary provides definitions for codebase-specific terms, jargon, and abbreviations used throughout the RetroArch project. It is intended to assist onboarding engineers in navigating the complex interactions between the frontend, the libretro API, and platform-specific drivers.

---

## 1. Core Libretro Concepts

### Libretro API
The fundamental interface between the frontend (RetroArch) and the backend (Cores). It defines a set of callbacks for video, audio, and input, as well as environment commands for advanced features.
*   **Code Pointers:** `libretro.h` [libretro-common/include/libretro.h:1-3000](), `retroarch.c` [retroarch.c:75-76]()

### Core
A dynamic library (DLL, SO, or DyLib) that implements the libretro API. Cores are usually emulators, game engines, or media players. Cores are managed via the `core_info_t` and `core_type` structures.
*   **Code Pointers:** `core_info.c` [retroarch.c:187](), `dynamic.c` [retroarch.c:188]()

### RetroPad
A standardized virtual controller abstraction provided by libretro. It maps physical inputs from various devices into a consistent layout including a D-pad, 4 face buttons, 4 shoulders, 2 analog sticks, and Start/Select.
*   **Code Pointers:** `input/input_driver.c` [input/input_driver.c:150-176](), `RETRO_DEVICE_ID_JOYPAD_B` [input/input_driver.c:155]()

---

## 2. Driver Architecture Terms

### Driver (Abstraction Layer)
RetroArch uses a "driver" pattern to abstract platform-specific APIs. Each driver type (video, audio, input, etc.) defines a struct of function pointers that must be implemented by specific backends.
*   **Code Pointers:** `driver.h` [retroarch.c:190](), `video_driver_t` [gfx/video_driver.h:36-100](), `audio_driver_t` [audio/audio_driver.h:1-200]()

### Context Driver (`gfx_ctx_driver_t`)
Specifically handles the "glue" between the operating system's windowing system (WGL, EGL, GLX, Cocoa) and the graphics API (OpenGL, Vulkan).
*   **Code Pointers:** `gfx/video_driver.c` [gfx/video_driver.c:141-220](), `gfx_ctx_driver_t` [gfx/video_driver.h:1-200]()

### RetroArch State (`struct rarch_state`)
A comprehensive global structure containing the entire runtime state of the application, including driver handles, configuration, and runloop variables.
*   **Code Pointers:** `retroarch.h` [retroarch.h:1-220](), `retroarch.c` [retroarch.c:220]()

---

## 3. Graphics & Shader Terminology

### Filter Chain
The sequence of shader passes applied to a video frame. In RetroArch, this is managed by the video driver and can include complex multi-pass effects defined in presets (`.slangp`, `.glslp`).
*   **Code Pointers:** `video_shader_parse.c` [gfx/video_driver.c:74](), `video_shader_ctx_t` [gfx/video_driver.h:1-200]()

### Slang / GLSL / HLSL
The three primary shader formats supported. **Slang** is the modern standard, using SPIR-V for Vulkan, D3D10/11/12, and Metal.
*   **Code Pointers:** `FILE_TYPE_SHADER_SLANG` [msg_hash.h:172](), `FILE_TYPE_SHADER_GLSL` [msg_hash.h:173]()

### Swapchain
The collection of buffers used by the graphics API to present frames to the screen. In Vulkan, this is often managed through WSI (Window System Integration).
*   **Code Pointers:** `gfx/drivers/vulkan.c`, `gfx/common/vulkan_common.c`

---

## 4. Menu & UI Vocabulary

### Menu Driver (`menu_ctx_driver_t`)
The rendering logic for the Graphical User Interface. Examples include **XMB** (Horizontal PlayStation-like), **Ozone** (Switch-like), and **RGUI** (Low-resolution/Classic).
*   **Code Pointers:** `menu/menu_driver.c` [menu/menu_driver.c:1-100](), `menu/drivers/xmb.c` [menu/drivers/xmb.c:43-44]()

### Display List
A dynamically generated list of entries shown in the menu. It is populated by the `menu_displaylist_ctl` system based on the current context (e.g., Settings, File Browser).
*   **Code Pointers:** `menu/menu_displaylist.c` [menu/menu_displaylist.c:170-240](), `file_list_t` [menu/menu_driver.c:1-200]()

### Ticker
An animation system used to scroll long text strings within menu items when the label exceeds the available width.
*   **Code Pointers:** `TICKER_CPM` [menu/drivers/xmb.c:127](), `TICKER_LINE_DURATION_US` [menu/drivers/xmb.c:130]()

---

## 5. Input & System Terms

### Autoconfig
The system that matches connected gamepads against a database of profiles (`.cfg` files) to automatically map physical buttons to the RetroPad.
*   **Code Pointers:** `input/input_driver.c` [input/input_driver.c:181](), `input_autoconf_binds` [input/input_driver.c:181]()

### Runloop
The core execution cycle of RetroArch. It handles polling input, running one frame of the libretro core, and presenting video/audio via `runloop_iterate`.
*   **Code Pointers:** `runloop.c` [runloop.c:1-100](), `runloop_iterate` [runloop.h:1-100]()

### Task (`retro_task_t`)
An asynchronous operation (e.g., downloading a file, scanning a directory, patching a ROM) that runs without blocking the main runloop.
*   **Code Pointers:** `tasks/task_content.c` [tasks/task_content.c:1-100](), `task_queue.o` [Makefile.common:250]()

---

## 6. Implementation Diagrams

### Driver Selection Flow
This diagram bridges the natural language "Select Video Driver" to the code entities that manage driver lifecycle.

```mermaid
graph TD
    "User Config" -->|"video_driver"| "settings_t"
    "settings_t" -->|"config_get_ptr()"| "video_driver_init_internal"
    "video_driver_init_internal" -->|"find_video_driver()"| "video_driver_t"
    "video_driver_t" -->|"init()"| "gfx_ctx_driver_t"
    "gfx_ctx_driver_t" -->|"bind_api()"| "Graphics Context (WGL/EGL/X11)"
```
**Sources:** `gfx/video_driver.c` [gfx/video_driver.c:105-220](), `retroarch.c` [retroarch.c:188-210](), `configuration.h` [configuration.h:1-100]()

### Content Loading Pipeline
Mapping the "Load Content" action to the internal Task and Runloop entities.

```mermaid
graph LR
    "Menu/CLI" -->|"task_push_content_load_default()"| "tasks/task_content.c"
    "tasks/task_content.c" -->|"content_file_load()"| "retro_task_t"
    "retro_task_t" -->|"handler()"| "runloop_init_libretro_symbols()"
    "runloop_init_libretro_symbols()" -->|"dylib_proc()"| "Core Binary"
    "Core Binary" -->|"retro_load_game()"| "Runloop Active"
```
**Sources:** `tasks/task_content.c` [tasks/task_content.c:251](), `runloop.c` [runloop.c:1-200](), `retroarch.c` [retroarch.c:184-188]()

---

## 7. Common Abbreviations

| Abbreviation | Full Term | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **VFS** | Virtual File System | Abstraction for file I/O (local, zip, cloud, smb). | `vfs_implementation.c` [retroarch.c:76-77]() |
| **DIP** | Device Independent Pixel | Scaling unit used to ensure UI consistency across resolutions. | `materialui.c` [menu/drivers/materialui.c:1-100]() |
| **UDS** | Unix Domain Socket | Communication method for external commands in Lakka/Linux. | `command.c` [command.c:1-100]() |
| **BPS/IPS** | Patch Formats | Soft-patching methods applied to ROMs during load. | `tasks/task_patch.c` [Makefile.common:253-255]() |
| **WSI** | Window System Integration | Vulkan-specific context handling for surface presentation. | `vulkan_common.c` [gfx/video_driver.c:105-120]() |

**Sources:** `retroarch.c` [retroarch.c:76-77](), `menu/drivers/materialui.c` [menu/drivers/materialui.c:1-100](), `command.c` [command.c:1-100](), `Makefile.common` [Makefile.common:253-261]()
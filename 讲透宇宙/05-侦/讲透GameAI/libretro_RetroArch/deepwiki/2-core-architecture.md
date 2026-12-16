<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 2 Core Architecture · fetched 2026-11-12 -->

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


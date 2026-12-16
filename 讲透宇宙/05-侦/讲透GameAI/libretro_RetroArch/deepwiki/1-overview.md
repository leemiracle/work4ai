<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 1 Overview · fetched 2026-11-12 -->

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


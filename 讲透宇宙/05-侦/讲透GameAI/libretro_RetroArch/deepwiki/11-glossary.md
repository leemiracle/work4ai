<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 11 Glossary · fetched 2026-11-12 -->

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
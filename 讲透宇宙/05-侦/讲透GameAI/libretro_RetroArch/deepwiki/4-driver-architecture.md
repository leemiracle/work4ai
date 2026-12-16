<!-- source: DeepWiki mcp.deepwiki.com · repo libretro/RetroArch · page 4 Driver Architecture · fetched 2026-11-12 -->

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


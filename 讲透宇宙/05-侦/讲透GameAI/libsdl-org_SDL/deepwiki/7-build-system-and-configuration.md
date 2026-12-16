<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 7 Build System and Configuration · fetched 2026-11-12 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- cmake/PreseedDOSCache.cmake
- cmake/PreseedEmscriptenCache.cmake
- cmake/PreseedMSVCCache.cmake
- cmake/PreseedNokiaNGageCache.cmake
- cmake/macros.cmake
- cmake/sdlchecks.cmake
- include/SDL3/SDL.h
- include/SDL3/SDL_stdinc.h
- include/SDL3/SDL_version.h
- include/build_config/SDL_build_config.h.cmake
- src/core/windows/version.rc
- src/stdlib/SDL_string.c
- test/testautomation_stdlib.c

</details>



This page covers SDL3's overall build system structure: how it is configured, what outputs it produces, how platform capabilities are detected, and how the results are encoded into the compiled library. It provides an orientation to the build infrastructure as a whole.

For the CMake configuration system in depth, see [CMake Configuration System](#7.1). For non-CMake build files (Xcode, Visual Studio, Android.mk), see [Platform-Specific Build Systems](#7.2). For the dynamic API dispatch layer, see [Dynamic API System](#7.3). For version macros and metadata, see [Version Management and Metadata](#7.4).

---

## Overview

SDL3 uses CMake as its primary build system, with a minimum required version of 3.16 [CMakeLists.txt:1](). The top-level [CMakeLists.txt:8]() declares the project as `SDL3` at version `3.5.0`. For platforms that do not use CMake (iOS, macOS Xcode workflows, Android NDK builds), handwritten project files and static header configurations exist under `Xcode/` and `include/build_config/`.

The build system has three major responsibilities:

1.  **Detecting capabilities** — Probing the host compiler, OS, and installed libraries to determine what SDL features can be built.
2.  **Configuring feature flags** — Writing the results into `SDL_build_config.h`, which is included by all SDL source files to gate compilation of drivers and subsystems.
3.  **Producing outputs** — Building the shared library (`SDL3-shared`), static library (`SDL3-static`), test support library (`SDL3_test`), optional examples, and installation packaging.

---

## Build Outputs

The CMake build can produce up to three library targets, controlled by the `SDL_SHARED` and `SDL_STATIC` options:

| CMake Target | Alias | Description |
|---|---|---|
| `SDL3-shared` | `SDL3::SDL3-shared` | Dynamically linked `.so`/`.dll`/`.dylib` |
| `SDL3-static` | `SDL3::SDL3-static` | Statically linked archive |
| `SDL3_test` | `SDL3::SDL3_test` | Static test helper library |
| `SDL3::SDL3` | _(alias)_ | Points to shared if available, else static |

The default behavior is to build only the shared library. If `BUILD_SHARED_LIBS` is set in the CMake cache, it overrides the defaults. Some platforms (Emscripten, Vita, PSP, PS2, N3DS, RISCOS, Nokia N-Gage) have specific availability for shared vs static builds.

**Sources:** [CMakeLists.txt:194-236](), [CMakeLists.txt:474-517]()

---

## Subsystem Feature Flags

SDL subsystems are each controlled by a CMake `option()` and translate into a `_DISABLED` preprocessor define when turned off.

**Subsystem definition pattern** — [CMakeLists.txt:242-254]():

```cmake
macro(define_sdl_subsystem _name)
  ...
  cmake_dependent_option(SDL_${_uname} "Enable the ${_name} subsystem" ...)
endmacro()
```

**Defined subsystems** — [CMakeLists.txt:256-267]():

| CMake Option | Depends On | Preprocessor When Disabled |
|---|---|---|
| `SDL_AUDIO` | — | `SDL_AUDIO_DISABLED` |
| `SDL_VIDEO` | — | `SDL_VIDEO_DISABLED` |
| `SDL_GPU` | `SDL_VIDEO` | `SDL_GPU_DISABLED` |
| `SDL_RENDER` | `SDL_VIDEO` | `SDL_RENDER_DISABLED` |
| `SDL_CAMERA` | `SDL_VIDEO` | `SDL_CAMERA_DISABLED` |
| `SDL_JOYSTICK` | — | `SDL_JOYSTICK_DISABLED` |
| `SDL_HAPTIC` | — | `SDL_HAPTIC_DISABLED` |
| `SDL_HIDAPI` | — | `SDL_HIDAPI_DISABLED` |
| `SDL_POWER` | — | `SDL_POWER_DISABLED` |
| `SDL_SENSOR` | — | `SDL_SENSOR_DISABLED` |
| `SDL_DIALOG` | — | `SDL_DIALOG_DISABLED` |

These flags flow through to `SDL_build_config.h.cmake` via `#cmakedefine` directives. See [include/build_config/SDL_build_config.h.cmake:254-266]().

---

## Build Configuration Header

The central artifact of the build configuration process is `SDL_build_config.h`. It is generated at configure time from a template and records every capability discovered during CMake probing.

**Routing diagram — which header gets used:**

```mermaid
flowchart TD
    A["SDL_build_config.h\n(include/build_config/)"] --> B{"Platform define"}
    B --> C["SDL_PLATFORM_WIN32\n→ SDL_build_config_windows.h"]
    B --> D["SDL_PLATFORM_WINGDK\n→ SDL_build_config_wingdk.h"]
    B --> E["SDL_PLATFORM_XBOXONE/SERIES\n→ SDL_build_config_xbox.h"]
    B --> F["SDL_PLATFORM_MACOS\n→ SDL_build_config_macos.h"]
    B --> G["SDL_PLATFORM_IOS\n→ SDL_build_config_ios.h"]
    B --> H["SDL_PLATFORM_ANDROID\n→ SDL_build_config_android.h"]
    B --> I["USING_GENERATED_CONFIG_H\n→ CMake-generated header"]
    B --> J["fallback\n→ SDL_build_config_minimal.h"]
```

**Sources:** [include/build_config/SDL_build_config.h:34-56]()

When built with CMake, `USING_GENERATED_CONFIG_H` is defined as a private compile definition and the generated header takes precedence. If the non-CMake static headers are used, the dispatch file routes based on compiler-defined platform macros.

---

## Static Platform Config Headers

For platforms that do not use CMake, SDL ships handwritten configuration headers in `include/build_config/`. Each one statically defines the feature set appropriate for that platform.

| Header File | Platform |
|---|---|
| `SDL_build_config_windows.h` | Win32 MSVC/MinGW |
| `SDL_build_config_wingdk.h` | Windows GDK (Xbox Series, Win) |
| `SDL_build_config_xbox.h` | Xbox One / Xbox Series |
| `SDL_build_config_macos.h` | macOS (Cocoa builds) |
| `SDL_build_config_ios.h` | iOS, tvOS, visionOS |
| `SDL_build_config_android.h` | Android NDK |
| `SDL_build_config_minimal.h` | New/unknown platforms |

Each file defines `HAVE_*` macros for C library functions, platform headers, and driver selectors such as `SDL_AUDIO_DRIVER_WASAPI`, `SDL_VIDEO_DRIVER_WINDOWS`, `SDL_THREAD_WINDOWS`, etc.

**Example — Windows config excerpt** ([include/build_config/SDL_build_config_windows.h:218-243]()):

```c
#define SDL_AUDIO_DRIVER_WASAPI 1
#define SDL_VIDEO_DRIVER_WINDOWS 1
#define SDL_GPU_D3D12 1
#define SDL_THREAD_WINDOWS 1
```

**Sources:** [include/build_config/SDL_build_config_windows.h](), [include/build_config/SDL_build_config_ios.h](), [include/build_config/SDL_build_config_android.h](), [include/build_config/SDL_build_config_macos.h](), [include/build_config/SDL_build_config_minimal.h]()

---

## CMake Helper Modules

The root `CMakeLists.txt` includes a set of purpose-specific helper modules from the `cmake/` directory:

**Module structure diagram:**

```mermaid
flowchart LR
    CMakeLists["CMakeLists.txt"] --> macros["cmake/macros.cmake"]
    CMakeLists --> sdlchecks["cmake/sdlchecks.cmake"]
    CMakeLists --> sdlcommands["cmake/sdlcommands.cmake"]
    CMakeLists --> sdlcompilers["cmake/sdlcompilers.cmake\nSDL_DetectCompiler()"]
    CMakeLists --> sdlcpu["cmake/sdlcpu.cmake\nSDL_DetectTargetCPUArchitectures()"]
    CMakeLists --> sdlplatform["cmake/sdlplatform.cmake\nSDL_DetectCMakePlatform()"]
    CMakeLists --> sdlmanpages["cmake/sdlmanpages.cmake"]
    CMakeLists --> gitrev["cmake/GetGitRevisionDescription.cmake"]
    CMakeLists --> thirdparty["cmake/3rdparty.cmake"]
    CMakeLists --> preseed["cmake/PreseedMSVCCache.cmake\ncmake/PreseedEmscriptenCache.cmake"]
```

**Sources:** [CMakeLists.txt:68-82]()

-   `sdlchecks.cmake` — Provides the capability detection macros (`CheckALSA`, `CheckPulseAudio`, `CheckPipewire`, etc.) [cmake/sdlchecks.cmake:100-171]().
-   `sdlcompilers.cmake` — Detects the compiler environment [CMakeLists.txt:83]().
-   `sdlcpu.cmake` — Detects the target CPU architecture [CMakeLists.txt:84]().
-   `sdlplatform.cmake` — Detects the target OS [CMakeLists.txt:130]().

---

## Capability Detection Flow

The `cmake/sdlchecks.cmake` file contains macros invoked during configuration to probe for optional libraries and system features. Each macro follows a consistent pattern: check for the library, set `HAVE_*` variables, add source files, and set preprocessor defines.

**Pattern for an audio driver check (e.g., `CheckALSA`):**

```mermaid
flowchart TD
    A["CheckALSA() called"] --> B{"SDL_ALSA option ON?"}
    B -- "No" --> Z["HAVE_ALSA = FALSE"]
    B -- "Yes" --> C["find_package(ALSA MODULE)"]
    C --> D{"ALSA_FOUND?"}
    D -- "No" --> E["warning: alsa dev library missing"]
    D -- "Yes" --> F["sdl_glob_sources(src/audio/alsa/*.c)"]
    F --> G["set SDL_AUDIO_DRIVER_ALSA 1"]
    G --> H{"SDL_ALSA_SHARED\n+ HAVE_SDL_LOADSO?"}
    H -- "Yes" --> I["FindLibraryAndSONAME(asound)\nSet SDL_AUDIO_DRIVER_ALSA_DYNAMIC"]
    H -- "No" --> J["sdl_link_dependency(alsa LIBS ALSA::ALSA)"]
```

**Sources:** [cmake/sdlchecks.cmake:100-135]()

The `FindLibraryAndSONAME` helper [cmake/sdlchecks.cmake:8-50]() resolves the full path to a shared library and extracts the SONAME. This is used to populate dynamic driver defines embedded in `SDL_build_config.h` that SDL uses at runtime to `dlopen()` libraries by name.

---

## Shared Library Versioning

SDL3 uses two versioning schemes for its shared library output, computed from the project version [CMakeLists.txt:95-116]():

**Linux SO versioning** (`SDL_SO_VERSION`):
- Major is fixed at `0` (incremented only on ABI break) [CMakeLists.txt:97]().
- Minor and patch track the project version directly [CMakeLists.txt:98-99]().
- Produces `libSDL3.so.0.MINOR.PATCH`.

**macOS/iOS dylib versioning** (`SDL_DYLIB_CURRENT_VERSION` / `SDL_DYLIB_COMPAT_VERSION`):
The compatibility and current versions are calculated based on whether the minor version is even (stable) or odd (development) [CMakeLists.txt:102-112]().

---

## Xcode Project

For Apple platforms, `Xcode/SDL/SDL.xcodeproj/project.pbxproj` is a handwritten Xcode project that enumerates all source files explicitly. It has three notable aggregate targets:

| Xcode Target | Purpose |
|---|---|
| `SDL3.xcframework` | Builds the multi-platform XCFramework [Xcode/SDL/SDL.xcodeproj/project.pbxproj:22-32]() |
| `SDL3.dmg` | Packages the framework into a distributable disk image [Xcode/SDL/SDL.xcodeproj/project.pbxproj:10-21]() |

The Xcode project uses `Xcode/SDL/Info-Framework.plist` for framework metadata [Xcode/SDL/Info-Framework.plist:1-29](). Feature gating in these builds is handled via static headers like `SDL_build_config_ios.h`.

---

## Android Build and Metadata

For Android, `SDLActivity.java` serves as the entry point [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:63](). It handles version reporting [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java:65-67]() and library loading.

On Windows, version metadata is embedded via `src/core/windows/version.rc`, which defines `FILEVERSION` and `PRODUCTVERSION` using the 3.5.0.0 format [src/core/windows/version.rc:12-31]().

**Sources:** [android-project/app/src/main/java/org/libsdl/app/SDLActivity.java](), [src/core/windows/version.rc](), [include/SDL3/SDL_version.h]()

---


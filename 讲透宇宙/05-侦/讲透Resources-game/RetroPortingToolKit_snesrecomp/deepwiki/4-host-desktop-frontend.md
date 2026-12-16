<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · page 4 Host / Desktop Frontend · fetched 2026-11-16 -->

# Host / Desktop Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/runner.cmake](runner/runner.cmake)
- [runner/src/desktop/config.h](runner/src/desktop/config.h)
- [runner/src/desktop/host_main.c](runner/src/desktop/host_main.c)
- [runner/src/desktop/mmx23_host_main.inc](runner/src/desktop/mmx23_host_main.inc)
- [runner/src/desktop/mmx_config.c](runner/src/desktop/mmx_config.c)

</details>



## Purpose and Scope

The **Host / Desktop Frontend** provides the native desktop application container for recompiled SNES games. It bridges the platform-agnostic runtime and generated C code with operating system windows, graphics drivers, audio devices, physical inputs, and interactive UI overlays. 

The primary desktop entry point and main loop infrastructure are implemented in `runner/src/desktop/host_main.c` [runner/src/desktop/host_main.c:1-12] and adapted via game-specific modules such as `runner/src/desktop/mmx23_host_main.inc` [runner/src/desktop/mmx23_host_main.inc:1-95]. Build integration and SDL framework discovery are handled via `runner/runner.cmake` [runner/runner.cmake:1-135], while configuration management, hotkey mapping, and persistent settings are governed by `runner/src/desktop/config.h` [runner/src/desktop/config.h:1-190] and `runner/src/desktop/mmx_config.c` [runner/src/desktop/mmx_config.c:1-179].

```mermaid
graph TD
    HostMain["host_main.c"] --> Config["config.h / mmx_config.c"]
    HostMain --> GameAdapter["mmx23_host_main.inc"]
    GameAdapter --> HostGameStruct["SnesDesktopHostGame"]
    RunnerCMake["runner.cmake"] --> BuildTarget["Executable Target"]
    BuildTarget --> HostMain
```
**Sources:** `runner/runner.cmake:1-135`, `runner/src/desktop/host_main.c:1-12`, `runner/src/desktop/config.h:1-10`, `runner/src/desktop/mmx_config.c:1-10`, `runner/src/desktop/mmx23_host_main.inc:1-15`

---

## 4.1 Host Main Loop and Build Integration

The host main loop orchestrates the execution lifecycle of a recompiled project, managing initialization sequences, configuration seeding, real-time audio streaming callbacks, and frame presentation pacing. CMake integration is provided through `runner.cmake`, which handles cross-platform target configuration, sysroot environment detection, and conditional fetching or linking of the pinned SDL backend (SDL3 or SDL2) [runner/runner.cmake:21-125]. 

Post-mortem reporting and crash pipelines capture system state when faults occur during execution. Game projects register metadata, hooks for frame preparation, and rendering dimensions through the `SnesDesktopHostGame` structure passed to the desktop entry routines [runner/src/desktop/mmx23_host_main.inc:71-92].

For details, see [Host Main Loop and Build Integration](#4.1).

**Sources:** `runner/runner.cmake:21-125`, `runner/src/desktop/host_main.c:1-100`, `runner/src/desktop/mmx23_host_main.inc:71-92`

---

## 4.2 Graphics Backends and Overlays

The graphics subsystem supports rendering through SDL surfaces or native OpenGL contexts with custom GLSL shaders [runner/src/desktop/config.h:47-51]. It manages frame presentation timing, VSync options, widescreen aspect ratio adjustments, and visual enhancement features such as frame blending [runner/src/desktop/config.h:97-108]. 

On-Screen Display (OSD), save-state selection menus, rewind filmstrip controls, and UI overlays are drawn over the emulated SNES framebuffer without mutating guest RAM or PPU state registers. The host also handles widescreen background extension flags and HUD alignment anchors [runner/src/desktop/mmx23_host_main.inc:20-60].

For details, see [Graphics Backends and Overlays](#4.2).

**Sources:** `runner/src/desktop/host_main.c:160-177`, `runner/src/desktop/config.h:47-114`, `runner/src/desktop/mmx23_host_main.inc:20-60`

---

## 4.3 Launcher, ROM Verification and Input Binding

Before booting straight into emulation, the frontend can present an integrated graphical launcher for configuration management, ROM file selection, and player profile setup [runner/src/desktop/config.h:79-88]. ROM files are validated against expected cryptographic identities using SHA-256 and CRC-32 checksum structures stored in the game descriptor [runner/src/desktop/host_main.c:198-204].

Input mapping translates raw SDL keyboard events and physical gamepad inputs into emulated controller states. Keyboard hotkeys and gamepad button layouts are parsed from `config.ini` files using hash lookups (`KeyMapHash_Add`, `FindCmdForSdlKey`), supporting deadzone configurations, player slot assignments, and automatic migration of legacy default key bindings [runner/src/desktop/mmx_config.c:36-170].

For details, see [Launcher, ROM Verification and Input Binding](#4.3).

```mermaid
graph TD
    LauncherEntry["Launcher / CLI Args"] --> VerifyRom["DecodeRomIdentity (sha256/crc32)"]
    VerifyRom --> LoadCfg["ParseConfigFile (config.h)"]
    LoadCfg --> InitInput["FindCmdForSdlKey / GamepadInit"]
    InitInput --> RunGameLoop["host_main.c Main Loop"]
```
**Sources:** `runner/src/desktop/host_main.c:198-204`, `runner/src/desktop/config.h:53-138`, `runner/src/desktop/mmx_config.c:36-170`

---


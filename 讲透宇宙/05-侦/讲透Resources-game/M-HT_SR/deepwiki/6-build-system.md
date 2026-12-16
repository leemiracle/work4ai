<!-- source: DeepWiki mcp.deepwiki.com · repo M-HT/SR · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/bssborder.csv](SR-games/Albion/SR/bssborder.csv)
- [SR-games/Albion/SR/compact_source.py](SR-games/Albion/SR/compact_source.py)
- [SR-games/Albion/SR/compact_source_arm.py](SR-games/Albion/SR/compact_source_arm.py)
- [SR/README.md](SR/README.md)
- [SR/SConstruct](SR/SConstruct)
- [SR/SR_defs.h](SR/SR_defs.h)
- [SR/SR_loader.c](SR/SR_loader.c)
- [SR/SR_vars.h](SR/SR_vars.h)
- [SRW/README.md](SRW/README.md)
- [SRW/SConstruct](SRW/SConstruct)
- [SRW/container_helpers.cpp](SRW/container_helpers.cpp)
- [games/Albion/SR-Main/Albion-music-xmiplayer.c](games/Albion/SR-Main/Albion-music-xmiplayer.c)
- [games/Albion/SR-Main/SConstruct](games/Albion/SR-Main/SConstruct)
- [games/Albion/smk_play/SConstruct](games/Albion/smk_play/SConstruct)
- [games/Septerra Core/SR-Septerra/SConstruct](games/Septerra Core/SR-Septerra/SConstruct)
- [games/Warcraft/SR-War/SConstruct](games/Warcraft/SR-War/SConstruct)
- [games/X-Com - Terror from the Deep/SR-Xcom2/SConstruct](games/X-Com - Terror from the Deep/SR-Xcom2/SConstruct)
- [games/X-Com - Ufo Defense/SR-Xcom1/SConstruct](games/X-Com - Ufo Defense/SR-Xcom1/SConstruct)
- [scaler-plugins/komp-x64-windows-MSVC.cmd](scaler-plugins/komp-x64-windows-MSVC.cmd)
- [scaler-plugins/komp-x86-windows-MSVC.cmd](scaler-plugins/komp-x86-windows-MSVC.cmd)

</details>



The SR project utilizes an **SCons-based** build system to manage the compilation of its various components, including the recompiler tools, game-specific runtimes, and modular plugins. The system is designed for cross-platform support, handling differences between Windows (MSVC/MinGW), Linux (GCC/Clang), and various ARM-based handhelds like the Pyra or Pandora.

### Core Build Variables

Across all subprojects, a set of common build variables is used to control the compilation process. These are typically defined in `SConstruct` files and can be overridden via command-line arguments or a `custom.py` file.

| Variable | Type | Description |
| :--- | :--- | :--- |
| `device` | Enum | Target architecture/OS (e.g., `pc-linux`, `pc-windows`, `arm-linux`, `pc64-linux`). |
| `debug` | Enum | Debug level: `0` (Release), `1` (Debug symbols), `2` (Debug symbols + `__DEBUG__` define). |
| `llasm` | Bool | If `True`, compiles the [LLASM: Low-Level Assembly Intermediate Representation](#2.3) version instead of native assembly. |
| `ptrofs` | Bool | Enables 64-bit offset pointers (`PTROFS_64BIT`) for LLASM builds. |
| `speexdsp`| Enum | Enables `speexdsp` library for high-quality audio resampling. |
| `mingw` | Bool | Forces the use of the MinGW toolchain on Windows. |

**Sources:**
- [games/Septerra Core/SR-Septerra/SConstruct:27-40]()
- [games/Albion/SR-Main/SConstruct:27-39]()
- [games/X-Com - Ufo Defense/SR-Xcom1/SConstruct:27-43]()

### Platform Detection Logic

The build system automatically detects the host platform if the `device` variable is not explicitly provided. It uses `env['PLATFORM']` and `os.uname()` to categorize the target into one of the supported device profiles.

```mermaid
graph TD
    Start["SConstruct Execution"] --> CheckDevice{"'device' set?"}
    CheckDevice -- "No" --> DetectOS{"Detect OS (env['PLATFORM'])"}
    DetectOS -- "win32" --> SetWin["device = 'pc-windows'"]
    DetectOS -- "darwin" --> DetectMac{"Check os.uname()[4]"}
    DetectMac -- "x86_64" --> SetMac64["device = 'pc64-darwin'"]
    DetectMac -- "arm64" --> SetMacArm["device = 'arm64-darwin'"]
    DetectOS -- "posix" --> DetectArch{"Check os.uname()[4]"}
    DetectArch -- "x86_64/amd64" --> SetLin64["device = 'pc64-linux'"]
    DetectArch -- "aarch64" --> SetLinArm64["device = 'arm64-linux'"]
    DetectArch -- "arm*" --> SetLinArm["device = 'arm-linux'"]
    CheckDevice -- "Yes" --> ApplySettings["Apply Device Settings"]
    SetWin --> ApplySettings
    SetLin64 --> ApplySettings
```

**Sources:**
- [games/Septerra Core/SR-Septerra/SConstruct:50-72]()
- [games/Albion/SR-Main/SConstruct:51-73]()

### Library Dependencies

The build system manages dependencies based on the target `device`. Common libraries include:
- **SDL2**: Used for windowing, input, and basic audio across all games [games/Septerra Core/SR-Septerra/SConstruct:135-136]().
- **mpg123 / libquicktime**: Used by Septerra Core for media playback [games/Septerra Core/SR-Septerra/SConstruct:135]().
- **SDL2_mixer**: Used by Albion and Warcraft for audio management [games/Albion/SR-Main/SConstruct:136]().
- **Judy**: An optional dependency for the recompiler tools (`SR` and `SRW`) to optimize internal mapping containers [SR/SConstruct:31-43]().

### Sub-script Composition

The project structure separates the recompiler tools, game runtimes, and plugins into distinct directories, each with its own `SConstruct` or compilation script.

1.  **Recompiler Tools**: `SR` (DOS) and `SRW` (Windows) use SCons to compile the recompiler engine, linking against `udis86` for disassembly [SR/SConstruct:81-85]().
2.  **Game Runtimes**: Located in `games/`, these scripts handle complex logic such as 64-bit memory mapping (using `-Wl,-Ttext-segment,0x10000000` to keep code in the lower 4GB) and architecture-specific assembly inclusion [games/Albion/SR-Main/SConstruct:158-167]().
3.  **Plugins**: Audio and scaler plugins often use shell scripts (`komp-*.sh`) or batch files (`komp-*.cmd`) for simplified compilation across multiple toolchains without requiring SCons globally for every small plugin [scaler-plugins/komp-x86-windows-MSVC.cmd:2-6]().

### Child Page Overview

For more detailed information on specific build configurations, refer to the following sub-pages:

*   **[Game Build Configuration](#6.1)**: Detailed breakdown of per-game `SConstruct` files, 64-bit address space constraints, and multi-executable handling (e.g., X-Com Geoscape vs. Tactical).
*   **[Recompiler and Plugin Build Scripts](#6.2)**: Technical details on building the `SR`/`SRW` tools and the cross-platform compilation scripts for audio and scaler plugins.

**Sources:**
- [games/Septerra Core/SR-Septerra/SConstruct:1-180]()
- [SR/SConstruct:1-86]()
- [scaler-plugins/komp-x86-windows-MSVC.cmd:1-34]()

---


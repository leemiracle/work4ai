<!-- source: DeepWiki mcp.deepwiki.com · repo M-HT/SR · page 3 Game Runtime Layer · fetched 2026-11-16 -->

# Game Runtime Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/Albion-proc-events.c](games/Albion/SR-Main/Albion-proc-events.c)
- [games/Albion/SR-Main/Game_config.c](games/Albion/SR-Main/Game_config.c)
- [games/Albion/SR-Main/Game_thread.c](games/Albion/SR-Main/Game_thread.c)
- [games/Albion/SR-Main/Game_vars.h](games/Albion/SR-Main/Game_vars.h)
- [games/Albion/SR-Main/llasm/Game-asm.c](games/Albion/SR-Main/llasm/Game-asm.c)
- [games/Albion/SR-Main/main.c](games/Albion/SR-Main/main.c)
- [games/Albion/release/linux/Albion.cfg](games/Albion/release/linux/Albion.cfg)
- [games/Albion/release/windows/Albion.cfg](games/Albion/release/windows/Albion.cfg)
- [games/Warcraft/SR-War/Game_config.c](games/Warcraft/SR-War/Game_config.c)
- [games/Warcraft/SR-War/Game_defs.h](games/Warcraft/SR-War/Game_defs.h)
- [games/Warcraft/SR-War/Game_thread.c](games/Warcraft/SR-War/Game_thread.c)
- [games/Warcraft/SR-War/Game_vars.h](games/Warcraft/SR-War/Game_vars.h)
- [games/Warcraft/SR-War/Warcraft-int.c](games/Warcraft/SR-War/Warcraft-int.c)
- [games/Warcraft/SR-War/Warcraft-proc-events.c](games/Warcraft/SR-War/Warcraft-proc-events.c)
- [games/Warcraft/SR-War/display/pc.c](games/Warcraft/SR-War/display/pc.c)
- [games/Warcraft/SR-War/input/pc.c](games/Warcraft/SR-War/input/pc.c)
- [games/Warcraft/SR-War/main.c](games/Warcraft/SR-War/main.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-proc-events.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-proc-events.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/main.c](games/X-Com - Terror from the Deep/SR-Xcom2/main.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-proc-events.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-proc-events.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/main.c](games/X-Com - Ufo Defense/SR-Xcom1/main.c)

</details>



The **Game Runtime Layer** consists of C/C++ wrapper code located in the `games/` directory. This layer provides a modern host environment for the recompiled game logic, bridging the gap between the static recompiler output and modern operating systems. It handles the main execution loop, platform-specific abstractions (via SDL2), memory management, and high-level subsystems like audio, video, and file I/O.

### Shared Runtime Architecture

While each game has a unique engine, they share a common architectural pattern to handle the transition from a single-threaded DOS/Win32 environment to a multi-threaded modern environment.

*   **Threading Model**: Most runtimes utilize a multi-threaded approach to separate game logic from time-sensitive tasks. Typically, this includes a `MainThread` for recompiled code, a `TimerThread` for periodic interrupts, and a `FlipThread` (or `DisplayThread`) for screen presentation [games/Albion/SR-Main/Game_thread.c]().
*   **Event Loop**: The runtime uses an SDL2 event loop to process input and system messages. It uses custom **Event Codes** (e.g., `EC_DISPLAY_FLIP_START`, `EC_PROGRAM_QUIT`) to communicate between threads [games/Albion/SR-Main/Albion-proc-events.c:79-84]().
*   **Memory Management**: Recompiled games often require a specific memory layout. The runtime manages this via `x86_malloc` and maintains internal tables for DOS-style memory allocation [games/Albion/SR-Main/Game_vars.h:59]().
*   **Virtual File System (VFS)**: A custom VFS layer [virtualfs.c]() maps original game file paths to modern case-sensitive or redirected paths on the host system.

For details, see [Shared Runtime Architecture](#3.1).

### System Overview Diagram

The following diagram illustrates how the C-based runtime wraps the recompiled assembly code and interfaces with host libraries.

```mermaid
graph TD
    subgraph "Host OS (Linux/Windows/macOS)"
        SDL2["SDL2 Library"]
        AudioPlugin["MIDI/Audio Plugins"]
        ScalerPlugin["Scaler Plugins (hqx/xBRZ)"]
    end

    subgraph "Game Runtime Layer (C/C++ Wrapper)"
        MainLoop["main.c (Entry Point)"]
        Config["Game_ReadConfig()"]
        VFS["virtualfs.c"]
        Input["Game_ProcessKEvents()"]
        Display["Game_FlipScreen()"]
        
        subgraph "Thread Management"
            T1["MainThread (Game Logic)"]
            T2["TimerThread (Interrupts)"]
            T3["FlipThread (Rendering)"]
        end
    end

    subgraph "Recompiled Code (Generated)"
        ASM["Recompiled x86/ARM/LLVM"]
        Vars["Game_vars.h (Shared State)"]
    end

    MainLoop --> Config
    MainLoop --> T1
    T1 --> ASM
    ASM <--> Vars
    Vars <--> Display
    Display --> ScalerPlugin
    Display --> SDL2
    Input --> SDL2
    ASM --> VFS
    ASM --> AudioPlugin
```
**Sources:** [games/Albion/SR-Main/main.c:182-208](), [games/Albion/SR-Main/Game_thread.c](), [games/Albion/SR-Main/Game_vars.h:55-120]()

### Supported Game Runtimes

The project provides specific runtimes for several classic titles, each addressing unique engine requirements.

#### [Albion Runtime](#3.2)
Emulates the **BBOPM** software renderer and provides a high-resolution "Enhanced 3D Engine" overlay. It handles complex memory management for the original game's `BBBASMEM` and `BBDOS` systems and includes a custom Smacker video player [games/Albion/SR-Main/main.c:43-55]().

#### [X-Com (UFO Defense and Terror from the Deep) Runtime](#3.3)
Supports both *UFO Defense* and *Terror from the Deep*. It features a multi-executable architecture to switch between **Geoscape**, **Tactical**, and **Intro** modules [games/X-Com - Ufo Defense/SR-Xcom1/main.c:184-203](). It also includes a `gmcat2mid` converter for MT-32 music support.

#### [Warcraft: Orcs & Humans Runtime](#3.4)
Provides compatibility for various versions (Floppy, CD, GOG). It emulates the **Miles Sound System (AIL)** and implements a triple-buffered texture pipeline to ensure smooth rendering on modern displays [games/Warcraft/SR-War/main.c:43-57]().

#### [Septerra Core Runtime](#3.5)
Unlike the DOS titles, this runtime emulates a subset of the **Win32 API** (DirectDraw, DirectSound, Kernel32) to support the recompiled Windows executable. It includes a wrapper for the **QuickTime Media Layer (QTML)** used for cutscenes.

#### [Battle Isle 3 Runtime](#3.6)
Wraps three distinct executables (`ms_figtr`, `sdi_1r`, `wc_figtr`) and emulates the Blue Byte (**BB**) library suite, including `BBAVI` for video and `SDImidi` for music.

### Runtime Configuration

All runtimes utilize a unified configuration system. Settings are read from a `.cfg` file (e.g., `Albion.cfg`) during initialization [games/Albion/SR-Main/Game_config.c:52-74]().

| Category | Key Examples | Purpose |
| :--- | :--- | :--- |
| **Display** | `Display_Fullscreen`, `Display_Scaling` | Controls window mode and filtering [games/Albion/release/windows/Albion.cfg:52-57](). |
| **Audio** | `Audio_MIDI_Subsystem`, `Audio_Sample_Rate` | Selects audio backends and quality [games/Albion/release/windows/Albion.cfg:22-28](). |
| **Input** | `Input_GameController`, `Keys_WSAD` | Configures controller support and key remapping [games/Albion/release/windows/Albion.cfg:95-105](). |
| **Subsystem** | `Display_AdvancedScaler` | Selects plugins like `hqx` or `xbrz` [games/Albion/release/windows/Albion.cfg:58](). |

### Input Subsystem Mapping

The runtime maps modern SDL2 events to the internal state expected by the recompiled x86 code.

```mermaid
graph LR
    subgraph "SDL2 Event Space"
        SDLK["SDL_KEYDOWN (SDLK_w)"]
        SDLM["SDL_MOUSEBUTTONDOWN"]
        SDLC["SDL_CONTROLLERAXISMOTION"]
    end

    subgraph "Runtime Logic (input/pc.c)"
        Proc["Game_ProcessKEvents()"]
        Map["scancode_table"]
        Emu["EmulateKey()"]
    end

    subgraph "Game Logic Space"
        X86_IF["X86_InterruptFlag"]
        KQueue["Game_EventKQueue"]
        MTable["Game_MouseTable"]
    end

    SDLK --> Proc
    Proc --> Map
    Map --> KQueue
    SDLM --> Emu
    Emu --> KQueue
    SDLC --> Proc
    KQueue --> X86_IF
```
**Sources:** [games/Albion/SR-Main/Albion-proc-events.c:34-114](), [games/Warcraft/SR-War/input/pc.c:63-74](), [games/Albion/SR-Main/Game_vars.h:58-69]()

**Sources:**
- Entry point and display init: [games/Albion/SR-Main/main.c:1-208]()
- Global state variables: [games/Albion/SR-Main/Game_vars.h:51-135]()
- Configuration parsing: [games/Albion/SR-Main/Game_config.c:52-108]()
- Input event processing: [games/Albion/SR-Main/Albion-proc-events.c:34-156]()
- X-Com window management: [games/X-Com - Ufo Defense/SR-Xcom1/main.c:184-203]()
- Controller emulation: [games/Warcraft/SR-War/input/pc.c:160-228]()

---


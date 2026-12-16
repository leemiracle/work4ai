<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · page 6 Additional Features · fetched 2026-11-12 -->

# Additional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/AudioCommon/AlsaSoundStream.cpp
- Source/Core/AudioCommon/AlsaSoundStream.h
- Source/Core/AudioCommon/AudioCommon.cpp
- Source/Core/AudioCommon/AudioCommon.h
- Source/Core/AudioCommon/Mixer.cpp
- Source/Core/AudioCommon/Mixer.h
- Source/Core/AudioCommon/NullSoundStream.cpp
- Source/Core/AudioCommon/NullSoundStream.h
- Source/Core/AudioCommon/OpenALStream.cpp
- Source/Core/AudioCommon/OpenALStream.h
- Source/Core/AudioCommon/OpenSLESStream.cpp
- Source/Core/AudioCommon/OpenSLESStream.h
- Source/Core/AudioCommon/PulseAudioStream.cpp
- Source/Core/AudioCommon/PulseAudioStream.h
- Source/Core/AudioCommon/SoundStream.h
- Source/Core/AudioCommon/WaveFile.cpp
- Source/Core/AudioCommon/WaveFile.h
- Source/Core/Core/AchievementManager.cpp
- Source/Core/Core/AchievementManager.h
- Source/Core/Core/Config/AchievementSettings.cpp
- Source/Core/Core/Config/AchievementSettings.h
- Source/Core/Core/HW/AudioInterface.cpp
- Source/Core/Core/HW/AudioInterface.h
- Source/Core/DolphinQt/Achievements/AchievementBox.cpp
- Source/Core/DolphinQt/Achievements/AchievementBox.h
- Source/Core/DolphinQt/Achievements/AchievementHeaderWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementHeaderWidget.h
- Source/Core/DolphinQt/Achievements/AchievementLeaderboardWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementLeaderboardWidget.h
- Source/Core/DolphinQt/Achievements/AchievementProgressWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementProgressWidget.h
- Source/Core/DolphinQt/Achievements/AchievementSettingsWidget.cpp
- Source/Core/DolphinQt/Achievements/AchievementSettingsWidget.h
- Source/Core/DolphinQt/Achievements/AchievementsWindow.cpp
- Source/Core/DolphinQt/Achievements/AchievementsWindow.h

</details>



This page documents supplementary features in Dolphin that enhance the core emulation experience, including achievements, audio pipelines, input management, and developer utilities.

## RetroAchievements Integration

Dolphin includes integration with RetroAchievements.org via the `AchievementManager` [Source/Core/Core/AchievementManager.h:61](). This system monitors game memory to trigger achievement unlocks, track leaderboards, and update rich presence status.

### Hardcore Mode Enforcement
Hardcore mode is a central feature of RetroAchievements that ensures an authentic experience by disabling emulator-specific advantages. When active, `AchievementManager::IsHardcoreModeActive()` [Source/Core/Core/AchievementManager.cpp:382-385]() enforces the following:
- **Save States**: Loading states is blocked; only saving is allowed.
- **Speed Controls**: Emulation speeds below 100% and frame advance are disabled.
- **Modifications**: Cheats, Action Replay codes, and Gecko codes are filtered unless they appear in the approved list [Source/Core/Core/AchievementManager.cpp:389-416]().

### Component Architecture

```mermaid
graph TD
    subgraph "Core Logic"
        AM["AchievementManager"] --> |"Uses"| RCC["rc_client (rcheevos)"]
        AM --> |"Validates"| APH["AchievementApprovedHash.h"]
    end

    subgraph "Memory & State"
        AM --> |"Read"| MEM["Memmap / MMU"]
        AM --> |"Sync"| CW["Config::AddConfigChangedCallback"]
    end

    subgraph "UI & Feedback"
        AM --> |"Notify"| OSD["OnScreenDisplay"]
        AM --> |"Data Source"| AW["AchievementsWindow"]
        AW --> AHW["AchievementHeaderWidget"]
        AW --> ASW["AchievementSettingsWidget"]
    end

    RCC --> |"API Calls"| RAS["RetroAchievements.org"]
```

Sources:
- [Source/Core/Core/AchievementManager.cpp:58-99]()
- [Source/Core/Core/AchievementManager.h:61-180]()
- [Source/Core/DolphinQt/Achievements/AchievementsWindow.cpp:27-44]()

For details, see [RetroAchievements](#6.1).

## Audio Emulation

The audio subsystem handles the transformation of raw samples from the DSP (Digital Signal Processor) and AI (Audio Interface) into output for various backends.

### Audio Pipeline and Mixer
The `Mixer` class [Source/Core/AudioCommon/Mixer.h:18]() is responsible for combining multiple audio streams, including:
- **DMA Audio**: Standard game audio from RAM.
- **Streaming Audio (DTK)**: Audio streamed directly from the disc.
- **Peripheral Audio**: Sounds from Wiimote speakers or GBA link cables [Source/Core/AudioCommon/Mixer.cpp:163-178]().

### Backends
Dolphin supports multiple platform-specific backends through the `SoundStream` abstraction [Source/Core/AudioCommon/SoundStream.h]():
- **Cubeb**: Default cross-platform backend.
- **OpenAL**: High-performance backend with surround support [Source/Core/AudioCommon/OpenALStream.cpp:95-125]().
- **WASAPI/ALSA/PulseAudio**: Platform-specific backends for Windows and Linux [Source/Core/AudioCommon/AudioCommon.cpp:29-46]().

Sources:
- [Source/Core/AudioCommon/Mixer.cpp:36-60]()
- [Source/Core/AudioCommon/AudioCommon.cpp:48-69]()
- [Source/Core/Core/HW/AudioInterface.cpp:73-94]()

For details, see [Audio Emulation](#6.2).

## Input System

Dolphin's input system abstracts physical hardware into emulated GameCube Controllers and Wiimotes.

### Architecture Entities

```mermaid
classDiagram
    class ControllerInterface {
        <<Singleton>>
        +Initialize()
        +UpdateInput()
    }
    class ControllerEmu {
        +ParseExpression()
        +Update()
    }
    class GCPad {
        +GetState()
    }
    class Wiimote {
        +GetState()
    }

    ControllerInterface --> ControllerEmu : "Provides backends (SDL, DInput)"
    ControllerEmu --> GCPad : "Maps to"
    ControllerEmu --> Wiimote : "Maps to"
```

The system uses a `ControllerEmu` expression parser to allow complex mappings and calibration. It also supports "Passthrough" modes for real Wiimotes and GBA hardware.

For details, see [Input System](#6.3).

## Cheats, Patches, and HLE

Dolphin provides high-level emulation (HLE) for OS functions and a robust engine for game modifications.

- **HLE System**: Intercepts standard OS calls (like file I/O or threading) to execute native C++ code instead of emulated PowerPC instructions, significantly improving performance.
- **Cheat Engines**: Supports **Action Replay** and **Gecko** codes. The `PatchEngine` [Source/Core/Core/AchievementManager.cpp:35]() applies game-specific fixes at runtime.
- **FIFO Player**: A tool for capturing and replaying graphics command streams for debugging and performance analysis.

For details, see [Cheats, Patches, and HLE](#6.4).

## Debugging and Developer Tools

Dolphin includes a comprehensive suite of tools for reverse engineering and emulator development.

### Debugger UI
The Qt-based debugger provides:
- **Code View**: Disassembly of PowerPC instructions.
- **Memory View**: Real-time hex editor for emulated RAM.
- **Breakpoints**: Support for instruction and data breakpoints (watchpoints).

### Advanced Utilities
- **PPCSymbolDB**: Manages function names and symbols for games, supporting map files and automated signature scanning.
- **GDB Stub**: Allows remote debugging of games using standard GDB-compatible clients.
- **DolphinTool**: A command-line utility for disc image manipulation and verification.

For details, see [Debugging and Developer Tools](#6.5).

---


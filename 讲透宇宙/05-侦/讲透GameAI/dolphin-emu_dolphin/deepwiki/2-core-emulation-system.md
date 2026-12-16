<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · page 2 Core Emulation System · fetched 2026-11-12 -->

# Core Emulation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Core/BootManager.cpp
- Source/Core/Core/Config/MainSettings.cpp
- Source/Core/Core/Config/MainSettings.h
- Source/Core/Core/ConfigLoaders/IsSettingSaveable.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.cpp
- Source/Core/Core/ConfigLoaders/MovieConfigLoader.h
- Source/Core/Core/ConfigManager.cpp
- Source/Core/Core/ConfigManager.h
- Source/Core/Core/Core.cpp
- Source/Core/Core/Core.h
- Source/Core/Core/HW/CPU.cpp
- Source/Core/Core/HW/CPU.h
- Source/Core/Core/HW/DVD/DVDInterface.cpp
- Source/Core/Core/HW/DVD/DVDInterface.h
- Source/Core/Core/HW/DVD/DVDThread.cpp
- Source/Core/Core/HW/DVD/DVDThread.h
- Source/Core/Core/HW/HW.cpp
- Source/Core/Core/HW/Memmap.cpp
- Source/Core/Core/HW/Memmap.h
- Source/Core/Core/HW/VideoInterface.cpp
- Source/Core/Core/HW/VideoInterface.h
- Source/Core/Core/IOS/DI/DI.cpp
- Source/Core/Core/IOS/DI/DI.h
- Source/Core/Core/Movie.cpp
- Source/Core/Core/Movie.h
- Source/Core/Core/PowerPC/MMU.cpp
- Source/Core/Core/PowerPC/MMU.h
- Source/Core/Core/System.cpp
- Source/Core/Core/System.h

</details>



The Core Emulation System is the central component of Dolphin that manages the overall emulation process, coordinating various subsystems to accurately reproduce the behavior of GameCube and Wii consoles. It handles initialization, execution control, synchronization, and state management of the emulator.

For details on game loading and hardware initialization, see [Boot Process](#2.1). For information about the CPU emulation specifically, see [CPU Emulation](#2.2). For timing details, see [Configuration System](#2.4). For save state functionality, see [State Management](#2.3).

## Architecture Overview

The Core Emulation System serves as the central hub that coordinates all emulation activities and ensures proper interaction between different components such as CPU emulation, hardware emulation, audio processing, and video rendering.

```mermaid
graph TD
    subgraph "Core Emulation System"
        Core["Core::System"]
        CoreInit["Core::Init()"]
        CoreRun["Core::EmuThread()"]
        CoreState["Core::State"]
        CoreStop["Core::Stop()"]
    end

    [Core::System] --> CoreInit
    [Core::System] --> CoreRun
    [Core::System] --> CoreState
    [Core::System] --> CoreStop

    CoreInit --> |"Initializes"| HW["Core::HW"]
    CoreInit --> |"Initializes"| PowerPC["Core::PowerPC"]
    CoreInit --> |"Initializes"| VideoBackend["VideoBackendBase"]
    CoreInit --> |"Initializes"| DSP["Core::DSP"]

    CoreRun --> |"Starts"| CPUThread["tls_is_cpu_thread"]
    CoreRun --> |"Optionally starts"| GPUThread["tls_is_gpu_thread"]

    CPUThread --> |"Executes"| PowerPC
    GPUThread --> |"Executes"| VideoBackend

    CoreState --> |"Reports to"| Host["Core::Host"]
    CoreStop --> |"Stops"| CPUThread
    CoreStop --> |"Stops"| GPUThread

    PowerPC --> |"Accesses"| MemMap["Memory::MemoryManager"]
    HW --> |"Manages"| DVD["DVD::DVDInterface"]
    HW --> |"Manages"| SI["SerialInterface::CSIDevice"]
    HW --> |"Manages"| EXI["ExpansionInterface::CEXI"]
```

Sources: [Source/Core/Core/Core.cpp:94-135](), [Source/Core/Core/Core.cpp:218-251](), [Source/Core/Core/System.h:35-100]()

## Initialization Process

The initialization process begins with `Core::Init()`, which sets up all necessary subsystems for emulation. It is typically called by the `BootManager::BootCore()` function when a game is started.

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant Boot as BootManager::BootCore
    participant Core as Core::Init
    participant HW as Core::HW
    participant PowerPC as PowerPC::PowerPCManager
    participant Video as VideoBackendBase

    UI->>Boot: Start Game
    Boot->>Core: Core::Init(system, boot, wsi)
    Core->>Video: PopulateBackendInfo(wsi)
    Core->>Video: PrepareWindow(prepared_wsi)
    
    Note over Core: s_state.store(State::Starting)
    Core->>Core: std::thread(EmuThread)
    
    Note over Core: EmuThread starts
    Core->>HW: system.Initialize()
    Core->>Boot: CBoot::BootUp()
    
    alt Dual Core Mode
        Core->>Core: s_emu_thread (GPU role)
        Core->>Core: s_cpu_thread (CPU role)
    else Single Core Mode
        Core->>PowerPC: Run()
    end
```

Sources: [Source/Core/Core/Core.cpp:218-251](), [Source/Core/Core/BootManager.cpp:48-159](), [Source/Core/Core/BootManager.cpp:188-200]()

## State Management System

The Core Emulation System maintains the current state of the emulator, which can be queried and modified through the `Core::GetState()` and `Core::SetState()` functions. The system supports the following states:

| State | Description |
|-------|-------------|
| `Uninitialized` | The emulator is not initialized |
| `Paused` | Emulation is paused (Running state + CPU stepping) |
| `Running` | Emulation is running |
| `Stopping` | Emulation is in the process of stopping |
| `Starting` | Emulation is in the process of starting |

The state is internally stored in the `s_state` atomic variable. For more details, see [State Management](#2.3).

Sources: [Source/Core/Core/Core.cpp:111-114](), [Source/Core/Core/Core.cpp:185-199]()

## Threading Model

The Core Emulation System supports two threading models, determined by the `MAIN_CPU_THREAD` setting:

1. **Single Core Mode**: CPU and GPU emulation run on the same thread sequentially.
2. **Dual Core Mode**: CPU and GPU emulation run on separate threads. The `EmuThread` typically takes the role of the GPU thread, while a separate thread is spawned for the CPU.

```mermaid
graph TD
    subgraph "Dual Core Mode [tls_is_cpu_thread]"
        CPU_T["CPU Thread"]
        FIFO_B["Fifo::Buffer"]
        GPU_T["GPU Thread [tls_is_gpu_thread]"]
        
        CPU_T -->|"Push Commands"| FIFO_B
        FIFO_B -->|"Pop Commands"| GPU_T
    end
```

Sources: [Source/Core/Core/Core.cpp:129-133](), [Source/Core/Core/Core.cpp:237-239](), [Source/Core/Core/Config/MainSettings.cpp:65-66]()

## Configuration Management

The Core Emulation System uses a layered configuration system managed by the `SConfig` singleton. Settings can be loaded from and saved to disk using `SConfig::LoadSettings()` and `SConfig::SaveSettings()`.

```mermaid
graph TD
    subgraph "Configuration System [SConfig]"
        Base["Base Layer"]
        GameINI["Game INI Layer"]
        User["User Layer"]
        MovieL["Movie Layer"]
        NetplayL["NetPlay Layer"]
    end
    
    SConfig --> Base
    SConfig --> GameINI
    SConfig --> User
    SConfig --> MovieL
    SConfig --> NetplayL
```

The system uses `Config::LayerType` to define the search order and priority of settings. For details, see [Configuration System](#2.4).

Sources: [Source/Core/Core/ConfigManager.cpp:61-95](), [Source/Core/Core/ConfigManager.h:42-133](), [Source/Core/Core/BootManager.cpp:80-88]()

## Memory and Hardware Integration

The core coordinates interaction between the emulated PowerPC CPU and the hardware components via the Memory Management Unit (MMU) and Memory-Mapped I/O (MMIO).

* **Memory Management**: Handled by `Memory::MemoryManager`, which manages physical RAM regions (MEM1, MEM2) and provides "fastmem" optimizations.
* **MMIO**: Hardware registers are mapped into the address space via `Memory::MemoryManager::InitMMIO()`.
* **Hardware Components**: Subsystems like `DVD::DVDInterface` and `VideoInterface::VideoInterfaceManager` register their MMIO ranges during initialization.

Sources: [Source/Core/Core/HW/Memmap.cpp:64-86](), [Source/Core/Core/HW/Memmap.cpp:88-118](), [Source/Core/Core/PowerPC/MMU.cpp:192-231](), [Source/Core/Core/HW/VideoInterface.cpp:201-228]()

## Determinism and NetPlay

The core supports deterministic execution modes required for NetPlay and TAS (Tool-Assisted Speedruns). This is toggled via `Core::UpdateWantDeterminism()`. When active, certain optimizations (like some JIT behaviors) are disabled to ensure every client or playback instance produces the same result.

For more details, see [NetPlay and Determinism](#2.5).

Sources: [Source/Core/Core/Core.cpp:211-215](), [Source/Core/Core/BootManager.cpp:161-163](), [Source/Core/Core/Movie.cpp:226-234]()

---


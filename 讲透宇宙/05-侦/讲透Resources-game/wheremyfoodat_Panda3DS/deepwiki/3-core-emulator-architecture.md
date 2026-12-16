<!-- source: DeepWiki mcp.deepwiki.com · repo wheremyfoodat/Panda3DS · page 3 Core Emulator Architecture · fetched 2026-11-16 -->

# Core Emulator Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/emulator.hpp](include/emulator.hpp)
- [include/kernel/config_mem.hpp](include/kernel/config_mem.hpp)
- [include/memory.hpp](include/memory.hpp)
- [src/core/kernel/memory_management.cpp](src/core/kernel/memory_management.cpp)
- [src/core/memory.cpp](src/core/memory.cpp)
- [src/emulator.cpp](src/emulator.cpp)

</details>



This document details the core architecture of the Panda3DS emulator, focusing on the central components that make up the emulation system and how they interact. It provides a technical overview of the emulator's design and structure. For information about specific subsystems like graphics rendering or service implementations, see the [Graphics System](#4) and [Service System](#5) pages.

## Emulator Core Components

The Panda3DS emulator is designed around a set of interconnected core components that work together to provide 3DS emulation.

### Core Components Overview

```mermaid
graph TD
    subgraph "Core System"
        Emulator["Emulator"] --> Memory["Memory System"]
        Emulator --> CPU["CPU/ARM11 Core"]
        Emulator --> GPU["GPU"]
        Emulator --> Kernel["Kernel"]
        Emulator --> ServiceManager["Service Manager"]
        Emulator --> Scheduler["Scheduler"]
        Emulator --> AudioDevice["Audio Device"]
        Emulator --> CheatsManager["Cheats Manager"]
        Emulator --> LuaManager["Lua Manager"]
        
        Memory --> FCRAM["FCRAM"]
        Memory --> VRAM["VRAM"]
        Memory --> DSP_Memory["DSP Memory"]
        
        CPU --> Dynarmic["Dynarmic ARM Recompiler"]
        
        Kernel --> Threads["Thread Manager"]
        Kernel --> MemMgmt["Memory Management"]
        Kernel --> IPC["IPC System"]
    end
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-35]()

## Emulator Class

The `Emulator` class is the central orchestrator of the emulation process. It initializes, manages, and coordinates all the key subsystems.

```mermaid
classDiagram
    class Emulator {
        -EmulatorConfig config
        -CPU cpu
        -GPU gpu
        -Memory memory
        -Kernel kernel
        -std::unique_ptr~Audio::DSPCore~ dsp
        -Scheduler scheduler
        -Crypto::AESEngine aesEngine
        -AudioDevice audioDevice
        -Cheats cheats
        -LuaManager lua
        -bool running
        +reset(ReloadOption)
        +runFrame()
        +pollScheduler()
        +loadROM(path)
        +resume()
        +pause()
    }
    
    Emulator --> CPU : "owns"
    Emulator --> GPU : "owns"
    Emulator --> Memory : "owns"
    Emulator --> Kernel : "owns"
    Emulator --> "Audio::DSPCore" : "owns"
    Emulator --> Scheduler : "owns"
    Emulator --> AESEngine : "owns"
    Emulator --> AudioDevice : "owns"
    Emulator --> Cheats : "owns"
    Emulator --> LuaManager : "owns"
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-35]()

The `Emulator` class is constructed with specific initialization order to ensure proper dependency setup. It maintains ownership of all major subsystems and manages their lifecycle.

Key responsibilities include:
- Initializing all subsystems
- Managing the emulation lifecycle (reset, pause, resume)
- Coordinating frame execution
- Handling scheduler events
- Loading and managing ROM files

## Memory System Architecture

The Memory system is responsible for managing the emulated device's memory, including FCRAM (Fast Cycle RAM), VRAM (Video RAM), and DSP memory. It implements a page-based memory mapping system for efficient memory access.

```mermaid
classDiagram
    class Memory {
        -u8* fcram
        -u8* dspRam
        -u8* vram
        -std::vector~uintptr_t~ readTable
        -std::vector~uintptr_t~ writeTable
        -std::vector~MemoryInfo~ memoryInfo
        -std::bitset~FCRAM_PAGE_COUNT~ usedFCRAMPages
        +read8(u32 vaddr)
        +read16(u32 vaddr)
        +read32(u32 vaddr)
        +write8(u32 vaddr, u8 value)
        +write16(u32 vaddr, u16 value)
        +write32(u32 vaddr, u32 value)
        +allocateMemory(...)
        +queryMemory(u32 vaddr)
    }
    
    class VirtualAddrs {
        +static constexpr u32 ExecutableStart
        +static constexpr u32 StackTop
        +static constexpr u32 NormalHeapStart
        +static constexpr u32 LinearHeapStartOld
        +static constexpr u32 LinearHeapStartNew
        +static constexpr u32 TLSBase
        +static constexpr u32 VramStart
        +static constexpr u32 DSPMemStart
    }
    
    class PhysicalAddrs {
        +static constexpr u32 VRAM
        +static constexpr u32 FCRAM
        +static constexpr u32 DSP_RAM
    }
    
    Memory --> VirtualAddrs : "uses"
    Memory --> PhysicalAddrs : "uses"
```

Sources: [include/memory.hpp:17-302](), [src/core/memory.cpp:16-541]()

### Memory Address Space

The memory system emulates the 3DS's virtual and physical address spaces:

| Memory Region | Virtual Address Range | Description |
|---------------|----------------------|-------------|
| Executable    | 0x00100000-0x04000000 | Program code and static data |
| Stack         | Below 0x10000000      | Main thread stack (grows downward) |
| Normal Heap   | 0x08000000-...       | Application heap memory |
| Linear Heap   | 0x14000000-0x1C000000 (old) or 0x30000000-0x40000000 (new) | Linear memory for hardware access |
| TLS           | 0xFF400000-...       | Thread Local Storage |
| VRAM          | 0x1F000000-0x1F600000 | Video memory |
| DSP Memory    | 0x1FF00000-0x1FF80000 | DSP code and data memory |

Sources: [include/memory.hpp:28-56]()

### Memory Mapping System

Panda3DS implements a page-based memory mapping system with 4KB pages:

```
readTable[page_index] = pointer_to_physical_memory
writeTable[page_index] = pointer_to_physical_memory
```

This provides efficient memory access with appropriate read/write permissions and allows memory to be mapped and unmapped dynamically.

Sources: [src/core/memory.cpp:89-257]()

### Configuration Memory

The 3DS uses special memory addresses for system configuration, which Panda3DS emulates:

| Address     | Description |
|-------------|-------------|
| 0x1FF80002  | Kernel version minor |
| 0x1FF80003  | Kernel version major |
| 0x1FF80014  | Environment info |
| 0x1FF80040  | App memory allocation |
| 0x1FF80060  | Firmware info |
| 0x1FF81080  | 3D slider state |
| 0x1FF81085  | Battery state |

Sources: [include/kernel/config_mem.hpp:1-41](), [src/core/memory.cpp:96-124]()

## Kernel System

The Kernel system implements the 3DS operating system kernel functionality, managing processes, threads, memory, system calls and services.

```mermaid
graph TD
    subgraph "Kernel"
        K["Kernel"] --> MM["Memory Management"]
        K --> TM["Thread Management"]
        K --> SVC["SVC Handler"]
        K --> SM["Service Manager"]
        K --> IPC["IPC System"]
        K --> RM["Resource Manager"]
        
        MM --> CM["controlMemory()"]
        MM --> QM["queryMemory()"]
        MM --> MMB["mapMemoryBlock()"]
        
        TM --> TC["Thread Creation"]
        TM --> TS["Thread Scheduling"]
        TM --> TE["Thread Events"]
        
        IPC --> SR["SendReceive"]
        IPC --> Reply["Reply"]
        
        SM --> Services["System Services"]
    end
```

Sources: [src/core/kernel/memory_management.cpp:1-226]()

### Memory Management

The kernel provides memory management through system calls:

- `controlMemory`: Allocates, frees, or changes the permissions of memory blocks
- `queryMemory`: Returns information about a memory region
- `mapMemoryBlock`: Maps a shared memory block into the process's address space

Sources: [src/core/kernel/memory_management.cpp:38-158]()

## Emulation Lifecycle and Flow

The emulation process follows a specific flow, managed by the Emulator class:

```mermaid
flowchart TD
    A["Constructor"] --> B["Initialize Subsystems"]
    B --> C["Reset State"]
    
    C --> D{"Load ROM?"}
    D -- "Yes" --> E["Load ROM"]
    D -- "No" --> F["Wait for ROM"]
    
    E --> G["Resume Emulation"]
    G --> H["Run Frame Loop"]
    H --> I["CPU Frame Execution"]
    I --> J["GPU Display"]
    J --> K["Poll Scheduler"]
    
    K --> L{"Events Pending?"}
    L -- "Yes" --> M["Handle Events"]
    M --> H
    L -- "No" --> H
    
    subgraph "Event Handling"
        M --> N["VBlank"]
        M --> O["Timer Updates"]
        M --> P["DSP Audio Frame"]
        M --> Q["Other Events"]
    end
```

Sources: [src/emulator.cpp:60-194]()

### Initialization and Reset

The emulator initializes all subsystems during construction and can reset them to a clean state:

```
Emulator::Emulator()
    : config(getConfigPath()), 
      kernel(cpu, memory, gpu, config), 
      cpu(memory, kernel, *this), 
      gpu(memory, config), 
      memory(cpu.getTicksRef(), config),
      cheats(memory, kernel.getServiceManager().getHID()), 
      audioDevice(config.audioDeviceConfig), 
      lua(*this)
```

The reset function reinitializes the system state:

```
void Emulator::reset(ReloadOption reload) {
    cpu.reset();
    gpu.reset();
    memory.reset();
    dsp->reset();
    scheduler.reset();
    kernel.reset();
    // ...
}
```

Sources: [src/emulator.cpp:21-47](), [src/emulator.cpp:60-92]()

### Frame Execution

The emulator operates on a frame-by-frame basis:

```
void Emulator::runFrame() {
    if (running) {
        cpu.runFrame(); // Run 1 frame of instructions
        gpu.display();  // Display graphics
        
        // Run cheats if any are loaded
        if (cheats.haveCheats()) {
            cheats.run();
        }
    } else if (romType != ROMType::None) {
        // If paused but game loaded, still display framebuffer
        gpu.display();
    }
}
```

Sources: [src/emulator.cpp:137-151]()

### Scheduler and Event Handling

The scheduler manages timing-based events like VBlank interrupts, timer updates, and DSP audio frames:

```
void Emulator::pollScheduler() {
    auto& events = scheduler.events;
    
    // Pop events until there's none pending anymore
    while (scheduler.currentTimestamp >= scheduler.nextTimestamp) {
        // Read event timestamp and type, pop it from the scheduler and handle it
        auto [time, eventType] = std::move(*events.begin());
        events.erase(events.begin());
        
        scheduler.updateNextTimestamp();
        
        switch (eventType) {
            case Scheduler::EventType::VBlank:
                // Signal that we've reached the end of a frame
                frameDone = true;
                lua.signalEvent(LuaEvent::Frame);
                
                // Send VBlank interrupts
                ServiceManager& srv = kernel.getServiceManager();
                srv.sendGPUInterrupt(GPUInterrupt::VBlank0);
                srv.sendGPUInterrupt(GPUInterrupt::VBlank1);
                
                // Queue next VBlank event
                scheduler.addEvent(Scheduler::EventType::VBlank, time + CPU::ticksPerSec / 60);
                break;
                
            case Scheduler::EventType::UpdateTimers: 
                kernel.pollTimers(); 
                break;
                
            case Scheduler::EventType::RunDSP:
                dsp->runAudioFrame(time);
                break;
                
            // ...
        }
    }
}
```

Sources: [src/emulator.cpp:153-194]()

## ROM Loading Process

Panda3DS supports multiple ROM formats with different loading procedures:

```mermaid
flowchart TD
    A["loadROM()"] --> B{"Determine Format"}
    
    B -- ".3ds, .cci" --> C["loadNCSD()"]
    B -- ".cxi, .app, .ncch" --> D["loadCXI()"]
    B -- ".3dsx" --> E["load3DSX()"]
    B -- ".elf, .axf" --> F["loadELF()"]
    
    C --> G["AES Decryption if needed"]
    D --> G
    
    G --> H["Map to Memory"]
    E --> H
    F --> H
    
    H --> I["Set CPU Entrypoint"]
    I --> J["Resume Emulation"]
```

Sources: [src/emulator.cpp:222-279]()

### Memory Allocation Process

When loading a ROM, the memory system allocates and maps the required memory regions:

1. Code memory is allocated for the executable
2. Thread stack is allocated
3. Thread Local Storage (TLS) is set up
4. Heap memory is initialized

The memory system tracks all allocations using the `memoryInfo` vector, which stores information about each memory block:

```
struct MemoryInfo {
    u32 baseAddr; // Base virtual address
    u32 size;     // Size of allocation
    u32 perms;    // Permissions (read/write/execute)
    u32 state;    // Memory state
};
```

Sources: [include/memory.hpp:82-91](), [src/core/memory.cpp:299-398]()

## Build Configuration and Settings

Panda3DS can be built with various configurations to enable or disable features and optimize for different platforms:

| Option | Description |
|--------|-------------|
| ENABLE_OPENGL | Enable OpenGL rendering backend |
| ENABLE_VULKAN | Enable Vulkan rendering backend |
| ENABLE_METAL | Enable Metal rendering backend |
| ENABLE_LUAJIT | Enable Lua scripting support |
| ENABLE_QT_GUI | Use Qt GUI instead of SDL frontend |
| DISABLE_PANIC_DEV | Reduce number of assertion checks |
| GPU_DEBUG_INFO | Enable additional GPU debugging |

Sources: [CMakeLists.txt:48-68]()

## Conclusion

The Core Emulator Architecture of Panda3DS is built around a set of specialized components that work together to provide 3DS emulation. The Emulator class serves as the central coordinator, managing the Memory system, CPU emulation, GPU rendering, and Kernel services. The emulation process follows a frame-based approach with event scheduling to handle timing-sensitive operations.

Understanding this architecture provides the foundation for diving into more specific subsystems like the [Graphics System](#4), [Service System](#5), and [Audio System](#6).

---


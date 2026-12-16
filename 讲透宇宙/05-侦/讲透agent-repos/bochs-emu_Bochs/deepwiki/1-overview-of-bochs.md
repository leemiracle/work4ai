<!-- source: DeepWiki mcp.deepwiki.com · repo bochs-emu/Bochs · page 1 Overview of Bochs · fetched 2026-11-19 -->

# Overview of Bochs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/.bochsrc](bochs/.bochsrc)
- [bochs/CHANGES](bochs/CHANGES)
- [bochs/PARAM_TREE.txt](bochs/PARAM_TREE.txt)
- [bochs/bochs.h](bochs/bochs.h)
- [bochs/config.cc](bochs/config.cc)
- [bochs/doc/docbook/user/user.dbk](bochs/doc/docbook/user/user.dbk)
- [bochs/doc/man/bochsrc.5](bochs/doc/man/bochsrc.5)
- [bochs/gui/siminterface.cc](bochs/gui/siminterface.cc)
- [bochs/gui/siminterface.h](bochs/gui/siminterface.h)
- [bochs/gui/textconfig.cc](bochs/gui/textconfig.cc)
- [bochs/logio.cc](bochs/logio.cc)
- [bochs/main.cc](bochs/main.cc)
- [bochs/param_names.h](bochs/param_names.h)

</details>



Bochs is an open-source x86 PC emulator that simulates a complete Intel x86 computer system. It emulates the CPU, memory, I/O devices, and BIOS, allowing users to run various operating systems within the emulated environment. This document provides an overview of the Bochs architecture, its core components, and how they interact to create a complete system emulation.

Unlike virtualization solutions that rely on the host CPU's hardware features for acceleration, Bochs performs full software emulation of every instruction, making it slower but more portable across different host architectures. This approach allows Bochs to run on non-x86 platforms while still emulating x86 hardware.

For information about building and configuring Bochs, see [Building and Configuration](#1.1).

## Core Architecture

Bochs is designed around a central simulation interface that coordinates all components of the emulated system. The architecture follows a modular approach with clear separation between the user interface, device emulation, and CPU simulation.

```mermaid
graph TB
    subgraph "Core Components"
        SIM["Simulator Interface<br/>(bx_simulator_interface_c)"]
        CPU["CPU Emulation<br/>(BX_CPU_C)"]
        MEM["Memory Management<br/>(BX_MEM_C)"]
        DEV["Device Manager<br/>(bx_devices_c)"]
        GUI["GUI Interface<br/>(bx_gui_c)"]
    end
    
    subgraph "Configuration"
        CONFIG["Configuration System<br/>(param_tree)"]
        PARAMS["Parameter Tree<br/>(bx_list_c, bx_param_*)"]
    end
    
    subgraph "I/O Devices"
        PCI["PCI Subsystem"]
        VGA["VGA/Display"]
        DISK["Storage Devices"]
        NET["Network Devices"]
        USB["USB Controllers"]
        AUDIO["Audio Devices"]
    end
    
    SIM --> CPU
    SIM --> MEM
    SIM --> DEV
    SIM --> GUI
    SIM --> CONFIG
    
    CONFIG --> PARAMS
    
    DEV --> PCI
    DEV --> VGA
    DEV --> DISK
    DEV --> NET
    DEV --> USB
    DEV --> AUDIO
    
    CPU --> MEM
    VGA --> GUI
```

Sources: [bochs/gui/siminterface.h:1-104](), [bochs/bochs.h:1-100](), [bochs/main.cc:1-100](), [bochs/config.cc:1-100]()

## Simulator Interface

The simulator interface (`bx_simulator_interface_c`) is the central coordination point in Bochs. It provides a clean API for communication between the configuration interface, GUI, and the emulation core. This design allows different user interfaces to interact with the emulation without direct access to internal components.

```mermaid
classDiagram
    class bx_simulator_interface_c {
        +set_notify_callback()
        +get_param()
        +register_configuration_interface()
        +configuration_interface()
        +begin_simulation()
        +quit_sim()
        +save_state()
        +restore_hardware()
    }
    
    class bx_real_sim_c {
        -bxevent_callback
        -registered_ci_name
        -rt_conf_entries
        -init_done
        +set_notify_callback()
        +get_param()
        +register_configuration_interface()
        +configuration_interface()
        +begin_simulation()
        +quit_sim()
        +save_state()
        +restore_hardware()
    }
    
    bx_simulator_interface_c <|-- bx_real_sim_c
    
    bx_real_sim_c --> "1" bx_param_c : accesses
    bx_real_sim_c --> "*" config_interface : manages
```

The simulator interface is implemented as an abstract class (`bx_simulator_interface_c`) with a concrete implementation (`bx_real_sim_c`). This separation allows for different implementations of the interface while maintaining a consistent API. The global variable `SIM` provides access to the simulator interface throughout the codebase.

Sources: [bochs/gui/siminterface.h:85-254](), [bochs/gui/siminterface.cc:35-70]()

## Parameter System

Bochs uses a hierarchical parameter system to manage configuration settings. Parameters are organized in a tree structure, which simplifies configuration management and enables features like save/restore.

```mermaid
graph TD
    subgraph "Parameter Classes"
        PARAM["bx_param_c<br/>(Base Class)"]
        NUM["bx_param_num_c<br/>(Numeric Parameters)"]
        BOOL["bx_param_bool_c<br/>(Boolean Parameters)"]
        ENUM["bx_param_enum_c<br/>(Enumeration Parameters)"]
        STRING["bx_param_string_c<br/>(String Parameters)"]
        LIST["bx_list_c<br/>(Parameter Container)"]
    end
    
    PARAM --> NUM
    PARAM --> BOOL
    PARAM --> ENUM
    PARAM --> STRING
    PARAM --> LIST
    
    subgraph "Parameter Tree Example"
        ROOT["root_param"]
        CPU["cpu"]
        MEM["memory"]
        DISP["display"]
        
        CPU_MODEL["model"]
        CPU_COUNT["count"]
        CPU_IPS["ips"]
        
        MEM_SIZE["guest"]
        MEM_HOST["host"]
    end
    
    ROOT --> CPU
    ROOT --> MEM
    ROOT --> DISP
    
    CPU --> CPU_MODEL
    CPU --> CPU_COUNT
    CPU --> CPU_IPS
    
    MEM --> MEM_SIZE
    MEM --> MEM_HOST
```

The parameter system is used for:
1. Configuration settings (loaded from `.bochsrc` or set via UI)
2. Runtime state management
3. Save/restore functionality
4. Device state inspection in the debugger

Each parameter has properties like name, description, default value, and constraints. Parameters can also have callback functions that are triggered when their values change.

Sources: [bochs/param_names.h:1-50](), [bochs/PARAM_TREE.txt:1-50](), [bochs/config.cc:86-148]()

## CPU Emulation

The CPU emulation is one of the core components of Bochs. It interprets and executes x86 instructions one by one, maintaining the state of registers and flags.

```mermaid
flowchart TD
    subgraph "CPU Execution Loop"
        FETCH["Fetch Instruction"]
        DECODE["Decode Instruction"]
        EXECUTE["Execute Instruction"]
        UPDATE["Update CPU State"]
        CHECK["Check for Events"]
    end
    
    FETCH --> DECODE
    DECODE --> EXECUTE
    EXECUTE --> UPDATE
    UPDATE --> CHECK
    CHECK -->|No Events| FETCH
    CHECK -->|Event Pending| HANDLE["Handle Event"]
    HANDLE --> FETCH
    
    subgraph "CPU State"
        REGS["General Registers"]
        FLAGS["EFLAGS Register"]
        SEG["Segment Registers"]
        CR["Control Registers"]
        MSR["Model-Specific Registers"]
    end
    
    EXECUTE --> REGS
    EXECUTE --> FLAGS
    EXECUTE --> SEG
    EXECUTE --> CR
    EXECUTE --> MSR
```

Key features of the CPU emulation:
- Support for multiple CPU models (from 386 to modern x86-64 processors)
- Emulation of CPU extensions (MMX, SSE, AVX, etc.)
- Support for protected mode, long mode, and virtualization extensions
- Multi-processor emulation (SMP)

The CPU emulation is implemented in the `BX_CPU_C` class, with one instance per emulated CPU core. In SMP mode, multiple CPU objects are created and scheduled by the main simulation loop.

Sources: [bochs/cpu/cpu.h](), [bochs/main.cc:90-102]()

## Memory Management

Memory management in Bochs is handled by the `BX_MEM_C` class, which provides the interface between the CPU and the emulated physical memory.

```mermaid
flowchart LR
    subgraph "Memory Access Flow"
        CPU["CPU"]
        TLB["Translation Lookaside Buffer"]
        PAGING["Paging Unit"]
        PHYS["Physical Memory Manager<br/>(BX_MEM_C)"]
        RAM["Host Memory"]
        ROM["ROM Images"]
    end
    
    CPU -->|"Linear Address"| TLB
    TLB -->|"Cache Hit"| PHYS
    TLB -->|"Cache Miss"| PAGING
    PAGING -->|"Physical Address"| PHYS
    PAGING -->|"Update"| TLB
    
    PHYS -->|"Read/Write"| RAM
    PHYS -->|"Read"| ROM
```

The memory subsystem handles:
- Allocation of host memory for guest RAM
- Loading and management of ROM images (BIOS, VGA BIOS)
- Memory-mapped I/O for device interaction
- Address translation and paging

Memory access in Bochs follows the x86 memory model, including segmentation and paging when enabled. The Translation Lookaside Buffer (TLB) caches recent address translations to improve performance.

Sources: [bochs/memory/memory.h](), [bochs/bochs.h:212]()

## Device Management

The device manager (`bx_devices_c`) coordinates all emulated devices and handles I/O operations between them and the CPU.

```mermaid
graph TB
    subgraph "Device Manager"
        DEVICES["bx_devices_c"]
        IO["I/O Handler System"]
        IRQ["Interrupt Controller"]
        TIMER["Timer System"]
    end
    
    subgraph "Core Devices"
        PIC["Programmable Interrupt Controller"]
        PIT["Programmable Interval Timer"]
        CMOS["CMOS/RTC"]
        DMA["DMA Controller"]
        KBD["Keyboard Controller"]
    end
    
    subgraph "Storage Devices"
        FDD["Floppy Disk Controller"]
        ATA["ATA/IDE Controller"]
        CDROM["CD-ROM Device"]
        USB_STORAGE["USB Storage Devices"]
    end
    
    subgraph "Display Devices"
        VGA_CORE["VGA Core"]
        CIRRUS["Cirrus Logic SVGA"]
        VOODOO["3dfx Voodoo Graphics"]
    end
    
    DEVICES --> IO
    DEVICES --> IRQ
    DEVICES --> TIMER
    
    IO --> PIC
    IO --> PIT
    IO --> CMOS
    IO --> DMA
    IO --> KBD
    IO --> FDD
    IO --> ATA
    
    IRQ --> PIC
    
    ATA --> CDROM
    
    DEVICES --> VGA_CORE
    DEVICES --> CIRRUS
    DEVICES --> VOODOO
```

The device manager provides:
- Registration and initialization of device models
- I/O port and memory-mapped I/O handling
- Interrupt routing between devices and CPU
- Timer management for device synchronization

Devices in Bochs can be implemented as built-in components or as plugins, allowing for a modular architecture. Each device typically registers I/O handlers for its ports and memory regions during initialization.

Sources: [bochs/iodev/iodev.h](), [bochs/config.cc:370-407]()

## Plugin System

Bochs uses a plugin architecture to support modular components that can be loaded at runtime. This allows for flexibility in configuration and easier extension of the emulator.

```mermaid
graph TB
    subgraph "Plugin System"
        PLUGIN_CTL["Plugin Controller"]
        PLUGIN_LOAD["Plugin Loader"]
        PLUGIN_REG["Plugin Registry"]
    end
    
    subgraph "Plugin Types"
        GUI["GUI Plugins"]
        CONFIG["Config Interface Plugins"]
        VGA["VGA Extension Plugins"]
        OPTIONAL["Optional Device Plugins"]
        NETWORK["Network Plugins"]
        SOUND["Sound Plugins"]
        USB["USB Plugins"]
    end
    
    PLUGIN_CTL --> PLUGIN_LOAD
    PLUGIN_LOAD --> PLUGIN_REG
    
    PLUGIN_REG --> GUI
    PLUGIN_REG --> CONFIG
    PLUGIN_REG --> VGA
    PLUGIN_REG --> OPTIONAL
    PLUGIN_REG --> NETWORK
    PLUGIN_REG --> SOUND
    PLUGIN_REG --> USB
```

The plugin system supports various types of plugins:
- GUI plugins (display libraries)
- Configuration interfaces
- VGA extensions (Cirrus Logic, Voodoo)
- Optional devices (sound cards, network adapters)
- USB controllers and devices
- Disk image handlers
- Network backends

Plugins are loaded at startup based on configuration settings and can be controlled through the `plugin_ctrl` option in the configuration file.

Sources: [bochs/config.cc:370-413](), [bochs/.bochsrc:5-19]()

## Configuration Interface

The configuration interface provides a way for users to view and modify Bochs settings. Multiple interfaces are supported, including text-based and graphical options.

```mermaid
flowchart TD
    subgraph "Configuration Interfaces"
        TEXT["Text Interface<br/>(textconfig)"]
        WIN32["Win32 Native Interface<br/>(win32config)"]
        WX["wxWidgets Interface<br/>(wx)"]
    end
    
    subgraph "Configuration Flow"
        INIT["Initialize Parameters"]
        LOAD["Load Configuration<br/>(.bochsrc)"]
        UI["Present User Interface"]
        APPLY["Apply Configuration"]
        START["Start Simulation"]
    end
    
    INIT --> LOAD
    LOAD --> UI
    UI -->|"User Changes"| APPLY
    APPLY --> START
    
    UI --> TEXT
    UI --> WIN32
    UI --> WX
```

The configuration process includes:
1. Setting default parameter values
2. Loading settings from the `.bochsrc` file
3. Processing command-line arguments
4. Presenting a configuration interface if needed
5. Applying the final configuration before starting the simulation

The configuration interface is selected using the `config_interface` parameter, with options including `textconfig`, `win32config`, and `wx`.

Sources: [bochs/gui/textconfig.cc:1-50](), [bochs/.bochsrc:20-39](), [bochs/main.cc:309-345]()

## GUI System

The GUI system in Bochs provides the display output and handles user input for the emulated machine. Multiple GUI backends are supported for different platforms.

```mermaid
graph TB
    subgraph "GUI System"
        GUI_BASE["bx_gui_c<br/>(Abstract Base Class)"]
        HEADERBAR["Headerbar"]
        DISPLAY["Display Area"]
        KEYMAP["Keyboard Mapping"]
        MOUSE["Mouse Handling"]
    end
    
    subgraph "GUI Implementations"
        X11["X11 GUI"]
        WIN32["Win32 GUI"]
        SDL["SDL GUI"]
        SDL2["SDL2 GUI"]
        CARBON["Carbon GUI (macOS)"]
        TERM["Terminal GUI"]
        RFB["RFB (VNC) GUI"]
        WX["wxWidgets GUI"]
        NOGUI["No GUI"]
    end
    
    GUI_BASE --> HEADERBAR
    GUI_BASE --> DISPLAY
    GUI_BASE --> KEYMAP
    GUI_BASE --> MOUSE
    
    GUI_BASE --> X11
    GUI_BASE --> WIN32
    GUI_BASE --> SDL
    GUI_BASE --> SDL2
    GUI_BASE --> CARBON
    GUI_BASE --> TERM
    GUI_BASE --> RFB
    GUI_BASE --> WX
    GUI_BASE --> NOGUI
```

The GUI system provides:
- Display of the emulated VGA output
- Keyboard and mouse input handling
- Status indicators and control buttons in the headerbar
- Optional features like fullscreen mode and screen capture

The GUI implementation is selected using the `display_library` parameter, with options including `x`, `win32`, `sdl`, `sdl2`, `wx`, and others depending on the platform and build options.

Sources: [bochs/.bochsrc:42-104](), [bochs/gui/siminterface.cc:192-202]()

## Event System

Bochs uses an event system to handle communication between different components, particularly between the simulator and the user interface.

```mermaid
sequenceDiagram
    participant CPU as CPU
    participant DEV as Devices
    participant SIM as Simulator Interface
    participant GUI as GUI
    participant CI as Config Interface
    
    CPU->>SIM: Execute Instruction
    SIM->>DEV: I/O Operation
    DEV->>SIM: Generate Event (e.g., VGA Update)
    SIM->>GUI: Notify Event
    GUI->>SIM: User Input Event
    SIM->>CPU: Process Input
    
    CPU->>SIM: Exception/Panic
    SIM->>CI: Ask User for Action
    CI->>SIM: User Response
    SIM->>CPU: Continue/Reset/Quit
```

Events in Bochs can be:
- Synchronous: Require a response before continuing (e.g., configuration queries, error handling)
- Asynchronous: Don't require immediate response (e.g., keyboard input, display updates)

The event system is implemented using callback functions and event structures, allowing for flexible communication between components without tight coupling.

Sources: [bochs/gui/siminterface.h:152-227](), [bochs/gui/siminterface.cc:131-133]()

## Logging System

Bochs includes a comprehensive logging system that can output debug, info, warning, error, and panic messages from different components of the emulator.

```mermaid
graph TB
    subgraph "Logging System"
        LOGFUNC["logfunctions"]
        IOFUNC["iofunctions"]
        ACTIONS["Log Actions"]
    end
    
    subgraph "Log Levels"
        DEBUG["DEBUG"]
        INFO["INFO"]
        WARN["WARN"]
        ERROR["ERROR"]
        PANIC["PANIC"]
    end
    
    subgraph "Action Types"
        IGNORE["Ignore"]
        REPORT["Report"]
        WARN_ACT["Warn"]
        ASK["Ask"]
        FATAL["Fatal"]
    end
    
    LOGFUNC --> IOFUNC
    LOGFUNC --> ACTIONS
    
    ACTIONS --> DEBUG
    ACTIONS --> INFO
    ACTIONS --> WARN
    ACTIONS --> ERROR
    ACTIONS --> PANIC
    
    DEBUG --> IGNORE
    INFO --> REPORT
    WARN --> WARN_ACT
    ERROR --> REPORT
    PANIC --> ASK
    PANIC --> FATAL
```

The logging system provides:
- Different log levels (DEBUG, INFO, WARN, ERROR, PANIC)
- Configurable actions for each log level (ignore, report, warn, ask, fatal)
- Per-device logging control
- Output to file or console
- Optional GUI log viewer

Log settings can be configured in the `.bochsrc` file or through the configuration interface, allowing users to control the verbosity and behavior of the logging system.

Sources: [bochs/logio.cc:1-100](), [bochs/doc/man/bochsrc.5:1-50]()

## Startup and Initialization

The startup process in Bochs involves several stages of initialization before the actual simulation begins.

```mermaid
flowchart TD
    START["main()"] --> INIT_SIM["Initialize Simulator Interface"]
    INIT_SIM --> PARSE_CMD["Parse Command Line"]
    PARSE_CMD --> READ_RC["Read Configuration File"]
    READ_RC --> CONFIG_UI["Configuration Interface"]
    CONFIG_UI --> INIT_HW["Initialize Hardware"]
    INIT_HW --> LOAD_BIOS["Load BIOS and ROM Images"]
    LOAD_BIOS --> INIT_CPU["Initialize CPU"]
    INIT_CPU --> INIT_MEM["Initialize Memory"]
    INIT_MEM --> INIT_DEV["Initialize Devices"]
    INIT_DEV --> INIT_GUI["Initialize GUI"]
    INIT_GUI --> BEGIN_SIM["Begin Simulation"]
    BEGIN_SIM --> CPU_LOOP["CPU Execution Loop"]
```

The initialization process includes:
1. Setting up the simulator interface
2. Processing command-line arguments
3. Reading the configuration file (`.bochsrc`)
4. Presenting a configuration interface if needed
5. Initializing hardware components (CPU, memory, devices)
6. Loading BIOS and ROM images
7. Starting the simulation loop

The startup behavior can be controlled with command-line options like `-q` (quick start), `-f` (specify config file), or `-n` (no configuration file).

Sources: [bochs/main.cc:309-362](), [bochs/main.cc:561-574]()

## Summary

Bochs provides a complete x86 emulation environment with a modular, plugin-based architecture. The key components include:

1. **Simulator Interface**: Central coordination point for all components
2. **Parameter System**: Hierarchical configuration management
3. **CPU Emulation**: Instruction-level emulation of x86 processors
4. **Memory Management**: Emulation of physical memory and address translation
5. **Device Management**: Coordination of emulated hardware devices
6. **Plugin System**: Support for modular, loadable components
7. **Configuration Interface**: User interface for setting up the emulator
8. **GUI System**: Display output and user input handling
9. **Event System**: Communication between components
10. **Logging System**: Diagnostic and debugging output

This architecture allows Bochs to provide accurate emulation of x86 hardware across different host platforms, making it valuable for operating system development, legacy software preservation, and educational purposes.

Sources: [bochs/doc/docbook/user/user.dbk:34-102]()

---


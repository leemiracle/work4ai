# Page: Overview of Bochs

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

# Page: Building and Configuration

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/Makefile.in](bochs/Makefile.in)
- [bochs/README](bochs/README)
- [bochs/TODO](bochs/TODO)
- [bochs/build/win32/bochs.manifest](bochs/build/win32/bochs.manifest)
- [bochs/config.h.in](bochs/config.h.in)
- [bochs/configure](bochs/configure)
- [bochs/configure.ac](bochs/configure.ac)

</details>



This document explains how to build the Bochs emulator from source code and configure it both at build time and runtime. It covers the essential options and steps needed to compile, install, and run Bochs with your desired configuration.

For information about the general Bochs architecture, see [Overview of Bochs](#1). For CPU-specific configuration, see [CPU Emulation](#2).

## Build Process Overview

Building Bochs follows the GNU autotools build system pattern using autoconf-generated scripts and makefiles. The build process transforms configure.ac and Makefile.in templates into platform-specific build files.

### Build System Architecture

```mermaid
flowchart TB
    subgraph "Source Templates"
        CA[configure.ac] --> CONF[configure]
        MI[Makefile.in] --> MF[Makefile]
        CHI[config.h.in] --> CH[config.h]
    end
    
    subgraph "Build Process"
        CONF --> |"./configure --options"| CH
        CONF --> |"generates"| MF
        MF --> |"make"| BINS["bochs@EXE@<br/>bximage@EXE@<br/>plugins"]
        BINS --> |"make install"| INST["$(bindir)/bochs<br/>$(sharedir)/BIOS<br/>$(plugdir)/*.so"]
    end
    
    subgraph "Runtime Files"
        BOCHSRC[".bochsrc"] --> RUN["./bochs"]
        BIOS["BIOS-bochs-*<br/>VGABIOS-*"] --> RUN
        INST --> RUN
    end
```

The configure script [configure:1-50]() processes command-line options and system detection to generate platform-specific configuration files. Key generated files include `config.h` with feature definitions and `Makefile` with build rules.

Sources: [configure.ac:1-50](), [configure:1-100](), [Makefile.in:1-50](), [config.h.in:1-50]()

## Prerequisites

Before building Bochs, you need the following:

- C++ compiler (GCC or compatible)
- Standard development tools (make, etc.)
- Required libraries depending on chosen GUI:
  - X11 libraries (for X11 display)
  - SDL or SDL2 development libraries (for SDL display)
  - wxWidgets (for wxWidgets interface)
  - Other optional libraries (e.g., networking, USB support)

Sources: [README](file:///bochs/README), [configure.ac](file:///bochs/configure.ac)

## Build-Time Configuration

The `configure` script customizes how Bochs is built through command-line options. These options control which features are compiled into Bochs and how they work.

### Build-Time Configuration Options

The `configure` script processes command-line options defined in `configure.ac` and sets corresponding preprocessor definitions in `config.h`. Key configuration categories include:

#### Core Architecture Options

| Configure Option | config.h Define | Description |
|------------------|-----------------|-------------|
| `--prefix=PATH` | - | Installation prefix (default: /usr/local) |
| `--enable-cpu-level=N` | `BX_CPU_LEVEL` | CPU support level (3-6) |
| `--enable-x86-64` | `BX_SUPPORT_X86_64` | 64-bit instruction support |
| `--enable-smp` | `BX_SUPPORT_SMP` | SMP/multiprocessor support |
| `--enable-plugins` | `BX_PLUGINS` | Dynamic plugin loading |
| `--enable-debugger` | `BX_DEBUGGER` | Internal debugger support |
| `--enable-fpu` | `BX_SUPPORT_FPU` | Floating-point unit emulation |

#### Advanced CPU Features

| Configure Option | config.h Define | Default |
|------------------|-----------------|---------|
| `--enable-avx` | `BX_SUPPORT_AVX` | no |
| `--enable-vmx` | `BX_SUPPORT_VMX` | no |
| `--enable-svm` | `BX_SUPPORT_SVM` | no |
| `--enable-3dnow` | `BX_SUPPORT_3DNOW` | no |
| `--enable-alignment-check` | `BX_SUPPORT_ALIGNMENT_CHECK` | no |

The configure script [configure.ac:575-616]() validates CPU level dependencies and sets appropriate preprocessor definitions in [config.h.in:114-119]().

Sources: [configure.ac:575-700](), [config.h.in:114-150](), [configure.ac:37-42]()

### Display Library Configuration

Display libraries are selected at configure time and compiled as plugins or linked statically. The configuration system [configure.ac:121-137]() ensures only one primary GUI is enabled by default.

#### Display Library Options

| Configure Option | config.h Define | Plugin Support | Platform |
|------------------|-----------------|----------------|----------|
| `--with-x11` | `BX_WITH_X11` | Yes | Unix/Linux |
| `--with-sdl` | `BX_WITH_SDL` | Yes | Cross-platform |
| `--with-sdl2` | `BX_WITH_SDL2` | Yes | Cross-platform |
| `--with-wx` | `BX_WITH_WX` | Yes | Cross-platform |
| `--with-win32` | `BX_WITH_WIN32` | Yes | Windows |
| `--with-term` | `BX_WITH_TERM` | Yes | Text terminal |
| `--with-rfb` | `BX_WITH_RFB` | Yes | VNC client |
| `--with-vncsrv` | `BX_WITH_VNCSRV` | Yes | VNC server |
| `--with-nogui` | `BX_WITH_NOGUI` | Yes | Headless |

#### GUI Plugin Architecture

```mermaid
flowchart LR
    subgraph "GUI Plugin Interface"
        GBASE["bx_gui_c base class"]
        GPLUG["gui plugin loader"]
    end
    
    subgraph "Platform Implementations"
        X11["gui/x.cc<br/>bx_x_gui_c"]
        SDL["gui/sdl.cc<br/>bx_sdl_gui_c"]
        WIN32["gui/win32.cc<br/>bx_win32_gui_c"]
        WX["gui/wxmain.cc<br/>bx_wx_gui_c"]
        TERM["gui/term.cc<br/>bx_term_gui_c"]
        RFB["gui/rfb.cc<br/>bx_rfb_gui_c"]
    end
    
    GBASE --> X11
    GBASE --> SDL
    GBASE --> WIN32
    GBASE --> WX
    GBASE --> TERM
    GBASE --> RFB
    
    GPLUG --> GBASE
```

The DEFAULT_GUI variable [configure.ac:53-137]() is set based on target platform, and the chosen GUI library's link options are stored in GUI_LINK_OPTS variables.

Sources: [configure.ac:288-300](), [configure.ac:121-137](), [Makefile.in:96-111]()

### Device and Plugin Configuration

Device support is configured through feature flags that enable compilation of specific hardware emulation modules. Many devices can be built as plugins when `--enable-plugins` is used.

#### I/O Device Options

| Configure Option | config.h Define | Plugin Path | Dependencies |
|------------------|-----------------|-------------|--------------|
| `--enable-pci` | `BX_SUPPORT_PCI` | iodev/pci.so | None |
| `--enable-ne2000` | `BX_SUPPORT_NE2K` | iodev/ne2k.so | Networking |
| `--enable-e1000` | `BX_SUPPORT_E1000` | iodev/e1000.so | PCI |
| `--enable-cdrom` | `BX_SUPPORT_CDROM` | iodev/cdrom.so | None |
| `--enable-sb16` | `BX_SUPPORT_SB16` | iodev/sb16.so | Sound |
| `--enable-es1370` | `BX_SUPPORT_ES1370` | iodev/es1370.so | PCI, Sound |
| `--enable-gameport` | `BX_SUPPORT_GAMEPORT` | iodev/gameport.so | None |
| `--enable-busmouse` | `BX_SUPPORT_BUSMOUSE` | iodev/busmouse.so | None |

#### USB Controller Options

| Configure Option | config.h Define | Plugin Path | USB Version |
|------------------|-----------------|-------------|-------------|
| `--enable-usb-uhci` | `BX_SUPPORT_USB_UHCI` | iodev/usb_uhci.so | USB 1.1 |
| `--enable-usb-ohci` | `BX_SUPPORT_USB_OHCI` | iodev/usb_ohci.so | USB 1.1 |
| `--enable-usb-ehci` | `BX_SUPPORT_USB_EHCI` | iodev/usb_ehci.so | USB 2.0 |
| `--enable-usb-xhci` | `BX_SUPPORT_USB_XHCI` | iodev/usb_xhci.so | USB 3.0 |

#### Graphics Device Options

| Configure Option | config.h Define | Plugin Path | Description |
|------------------|-----------------|-------------|-------------|
| `--enable-clgd54xx` | `BX_SUPPORT_CLGD54XX` | iodev/display/svga_cirrus.so | Cirrus Logic SVGA |
| `--enable-voodoo` | `BX_SUPPORT_VOODOO` | iodev/display/voodoo.so | 3dfx Voodoo 1/2/3 |

The plugin system [configure.ac:438-485]() uses libtool for dynamic library management when `BX_PLUGINS=1` is defined in [config.h.in:216]().

Sources: [configure.ac:785-850](), [config.h.in:805-850](), [configure.ac:438-485]()

### Example Configure Commands

Basic Bochs with X11 display:
```
./configure --with-x --enable-debugger
```

Full-featured Bochs with SDL and modern CPU support:
```
./configure --with-sdl --enable-cpu-level=6 --enable-x86-64 --enable-smp \
  --enable-ne2000 --enable-pci --enable-usb --enable-usb-ohci --enable-cdrom
```

Bochs with wxWidgets GUI:
```
./configure --with-wx --enable-cpu-level=6 --enable-x86-64 --enable-plugins
```

Sources: [configure](file:///bochs/configure), [main.cc](file:///bochs/main.cc)

## Building and Installation Process

The build process uses make targets defined in [Makefile.in:172-248]() to compile libraries, link binaries, and optionally build plugins.

### Build Target Dependencies

```mermaid
flowchart TB
    subgraph "Primary Targets"
        BOCHS["bochs@EXE@<br/>Main emulator binary"]
        BXIMAGE["bximage@EXE@<br/>Disk image utility"]
        PLUGINS["bochs_plugins<br/>Dynamic libraries"]
    end
    
    subgraph "Library Dependencies"
        LIBCPU["cpu/libcpu.a"]
        LIBMEM["memory/libmemory.a"] 
        LIBIODEV["iodev/libiodev.a"]
        LIBGUI["gui/libgui.a"]
        LIBDEBUG["bx_debug/libdebug.a"]
        LIBHDIMG["iodev/hdimage/libhdimage.a"]
        LIBUSB["iodev/usb/libusb.a"]
        LIBNET["iodev/network/libnetwork.a"]
        LIBSOUND["iodev/sound/libsound.a"]
    end
    
    subgraph "Object Files"
        MAINOBJS["main.o config.o<br/>pc_system.o plugin.o"]
        CPUOBJS["CPU instruction<br/>emulation objects"]
        IOOBJS["Device emulation<br/>objects"]
    end
    
    LIBCPU --> BOCHS
    LIBMEM --> BOCHS
    LIBIODEV --> BOCHS
    LIBGUI --> BOCHS
    LIBDEBUG --> BOCHS
    LIBHDIMG --> BOCHS
    LIBUSB --> BOCHS
    LIBNET --> BOCHS
    LIBSOUND --> BOCHS
    MAINOBJS --> BOCHS
    
    LIBHDIMG --> BXIMAGE
    
    LIBIODEV --> PLUGINS
    LIBGUI --> PLUGINS
```

### Build Commands

Standard build sequence:
```bash
make                    # Build bochs and bximage
make bochs_plugins     # Build plugin libraries (if --enable-plugins)
make install           # Install to prefix location
```

Platform-specific plugin targets:
```bash
make .win32_dll_plugin_target    # Windows DLL plugins
make install_libtool_plugins     # Install libtool-managed plugins
make install_dll_plugins         # Install Windows DLL plugins
```

### Installation Layout

The `make install` target [Makefile.in:388-428]() installs files to locations based on autoconf directory variables:

| File Type | Install Location | Files |
|-----------|------------------|-------|
| Binaries | `$(bindir)` | bochs, bximage, bxhub |
| BIOS files | `$(sharedir)` | BIOS-bochs-*, VGABIOS-* |
| Plugins | `$(plugdir)` | *.so, *.dll libraries |
| Documentation | `$(docdir)` | README, COPYING, etc. |
| Man pages | `$(mandir)` | bochs.1, bochsrc.5 |
| Keymaps | `$(sharedir)/keymaps` | *.map files |

Sources: [Makefile.in:172-248](), [Makefile.in:388-450](), [Makefile.in:22-36]()

## Runtime Configuration

Once Bochs is built, you need to configure it for each simulation you run. This is done primarily through the `.bochsrc` configuration file.

### Configuration System Architecture

The Bochs configuration system uses a hierarchical parameter tree managed by the `bx_simulator_interface_c` class and accessed through multiple configuration interfaces.

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        BOCHSRC[".bochsrc file<br/>bx_read_configuration()"]
        CMDLINE["Command Line<br/>main.cc parse"]
        DEFAULTS["Built-in Defaults<br/>config.cc"]
    end
    
    subgraph "Configuration Processing"
        SIMIF["bx_simulator_interface_c<br/>SIM global object"]
        PARAMS["bx_param_c tree<br/>bx_list_c hierarchy"]
        
        BOCHSRC --> SIMIF
        CMDLINE --> SIMIF
        DEFAULTS --> SIMIF
        SIMIF --> PARAMS
    end
    
    subgraph "Configuration Interfaces"
        TEXTCFG["textconfig<br/>bx_textconfig_c"]
        WIN32CFG["win32config<br/>win32dialog.cc"]
        WXCFG["wxconfig<br/>wxmain.cc"]
        
        SIMIF --> TEXTCFG
        SIMIF --> WIN32CFG  
        SIMIF --> WXCFG
    end
    
    subgraph "Device Configuration"
        DEVICES["Device Classes<br/>bx_devices_c"]
        CPU_CFG["CPU Config<br/>BX_CPU_C"]
        MEM_CFG["Memory Config<br/>BX_MEM_C"]
        
        PARAMS --> DEVICES
        PARAMS --> CPU_CFG
        PARAMS --> MEM_CFG
    end
```

The `bx_simulator_interface_c` class serves as the central configuration manager, maintaining the parameter tree and interfacing with both configuration sources and target devices.

Sources: [config.cc:1-100](), [main.cc:1-50](), [bochs.h:100-150]()

### Parameter Tree Structure

Bochs configuration parameters are organized in a hierarchical `bx_param_c` tree structure managed by `bx_list_c` containers. The tree is built during initialization and accessed through the global `SIM` object.

```mermaid
flowchart TB
    subgraph "Root Parameter List"
        ROOT["SIM->get_param('.')<br/>bx_list_c root"]
    end
    
    subgraph "Major Parameter Groups"
        ROOT --> GENERAL["general<br/>BXP_GENERAL"]
        ROOT --> CPU["cpu<br/>BXP_CPU"]  
        ROOT --> MEMORY["memory<br/>BXP_MEMORY"]
        ROOT --> CLOCKSYNC["clock<br/>BXP_CLOCK"]
        ROOT --> PCI["pci<br/>BXP_PCI"]
        ROOT --> DISPLAY["display_library<br/>BXP_DISPLAYLIB"]
    end
    
    subgraph "Device Parameters"
        ROOT --> BIOSIMG["romimage<br/>BXP_ROM_PATH"]
        ROOT --> VGABIOS["vgaromimage<br/>BXP_VGA_ROM_PATH"]
        ROOT --> ATA0["ata.0<br/>BXP_ATA0"]
        ROOT --> ATA1["ata.1<br/>BXP_ATA1"] 
        ROOT --> FLOPPYA["floppya<br/>BXP_FLOPPYA"]
        ROOT --> FLOPPYB["floppyb<br/>BXP_FLOPPYB"]
        ROOT --> BOOT["boot<br/>BXP_BOOTDRIVE"]
        ROOT --> LOG["log<br/>BXP_LOG"]
        ROOT --> KEYBOARD["keyboard<br/>BXP_KEYBOARD"]
        ROOT --> MOUSE["mouse<br/>BXP_MOUSE"]
    end
    
    subgraph "Parameter Types"
        PNUM["bx_param_num_c<br/>Numeric values"]
        PSTR["bx_param_string_c<br/>String values"] 
        PBOOL["bx_param_bool_c<br/>Boolean values"]
        PENUM["bx_param_enum_c<br/>Enumerated values"]
        PLIST["bx_param_c list<br/>Hierarchical groups"]
    end
```

Parameter names are defined as constants in the codebase and accessed using `SIM->get_param()` with hierarchical paths like `"ata.0.master.type"`.

Sources: [config.cc:100-200](), [config.h.in:300-400]()

### Configuration Interfaces

Bochs provides multiple configuration interfaces that interact with the parameter tree through the simulator interface. The active interface is determined by the `config_interface` parameter and platform availability.

#### Configuration Interface Classes

```mermaid
flowchart TB
    subgraph "Base Interface"
        SIM["bx_simulator_interface_c<br/>Global SIM object"]
        PLIST["bx_param_c tree<br/>Parameter hierarchy"]
    end
    
    subgraph "Text Interface"
        TXTCFG["bx_textconfig_c<br/>Text-based config"]
        TXTMENU["Text menus<br/>Parameter editing"]
        
        SIM --> TXTCFG
        TXTCFG --> TXTMENU
    end
    
    subgraph "Platform GUIs"
        WIN32CFG["win32_config_dialog<br/>Native Windows"]
        WXCFG["ConfigMainDialog<br/>wxWidgets GUI"]
        
        SIM --> WIN32CFG
        SIM --> WXCFG
    end
    
    subgraph "Runtime Config"
        RTCFG["Runtime config<br/>Device changes"]
        FLOPPY["Floppy/CD changes<br/>Media insertion"]
        
        SIM --> RTCFG
        RTCFG --> FLOPPY
    end
    
    SIM --> PLIST
```

#### Configuration Interface Selection

| Interface | config.h Define | Availability | Description |
|-----------|-----------------|--------------|-------------|
| `textconfig` | `BX_USE_TEXTCONFIG` | Always | Console-based menus |
| `win32config` | `BX_USE_WIN32CONFIG` | Windows | Native dialog boxes |
| `wx` | `BX_WITH_WX` | When wxWidgets enabled | Cross-platform GUI |

The configuration interface is initialized in [main.cc]() and selected based on the `config_interface` parameter or platform defaults [config.h.in:372-373]().

Sources: [config.h.in:301-315](), [config.h.in:372-373](), [main.cc:100-150]()

### The .bochsrc File

The `.bochsrc` file contains all runtime configuration parameters. Bochs looks for this file in:

1. The current directory
2. User's home directory
3. A location specified with the `-f` command line option

Key sections in a typical `.bochsrc` file:

| Section | Description |
|---------|-------------|
| display_library | GUI to use (x, win32, sdl, etc.) |
| cpu | CPU model, count, IPS, etc. |
| memory | Memory size and configuration |
| romimage | Path to BIOS ROM image |
| vgaromimage | Path to VGA BIOS ROM image |
| boot | Boot device order |
| ata, floppy | Disk configuration |
| log | Logging settings |
| keyboard, mouse | Input device settings |
| sound | Sound card settings |
| network | Network card configuration |
| pci | PCI bus configuration |

Sources: [.bochsrc](file:///bochs/.bochsrc), [bochsrc.5](file:///bochs/doc/man/bochsrc.5)

### Essential Configuration Parameters

#### CPU Configuration

```
cpu: model=core2_penryn_t9600, count=1, ips=50000000, reset_on_triple_fault=1
```

- `model` - Predefined CPU model to emulate
- `count` - Number of CPUs for SMP
- `ips` - Instructions per second (simulation speed)

#### Memory Configuration

```
memory: guest=512, host=256
```

- `guest` - Amount of RAM to emulate (MB)
- `host` - How much host RAM to allocate (MB)

#### BIOS and Boot Configuration

```
romimage: file=$BXSHARE/BIOS-bochs-latest
vgaromimage: file=$BXSHARE/VGABIOS-lgpl-latest
boot: cdrom, disk, floppy
```

#### Disk Images

```
ata0-master: type=disk, path="c.img", mode=flat
ata0-slave: type=cdrom, path="cdrom.iso", status=inserted
floppya: 1_44=a.img, status=inserted
```

#### Display Configuration

```
display_library: sdl
vga: extension=vbe
```

Sources: [.bochsrc](file:///bochs/.bochsrc), [config.cc](file:///bochs/config.cc)

## Starting and Running Bochs

Bochs startup is handled by the `main()` function which processes command-line arguments, loads configuration, and starts the simulation loop.

### Command-Line Processing

```mermaid
flowchart TB
    subgraph "Startup Sequence"
        MAIN["main() entry<br/>main.cc"]
        ARGS["Command line parsing<br/>bx_init_main()"]
        CONFIG["Configuration loading<br/>bx_read_configuration()"]
        INIT["Device initialization<br/>bx_init_hardware()"]
        LOOP["Simulation loop<br/>bx_cpu_loop()"]
    end
    
    subgraph "Configuration Sources"
        DEFRC["Default .bochsrc<br/>Current directory"]
        FILERC["Specified config<br/>-f option"]
        CMDOPT["Command options<br/>Inline parameters"]
    end
    
    subgraph "Configuration Interface"
        SIMIF["SIM interface<br/>Configuration prompts"]
        CFGUI["Config GUI<br/>Parameter editing"]
    end
    
    MAIN --> ARGS
    ARGS --> CONFIG
    CONFIG --> INIT
    INIT --> LOOP
    
    DEFRC --> CONFIG
    FILERC --> CONFIG
    CMDOPT --> CONFIG
    
    CONFIG --> SIMIF
    SIMIF --> CFGUI
```

### Command-Line Options

| Option | Description | Example |
|--------|-------------|---------|
| `-f configfile` | Specify configuration file | `./bochs -f linux.bochsrc` |
| `-q` | Quick start (skip config menu) | `./bochs -q` |
| `-n` | Don't try default .bochsrc | `./bochs -n -f custom.bochsrc` |
| `'param: value'` | Override config parameters | `./bochs 'memory: guest=1024'` |

### Runtime Configuration Examples

Basic startup with default configuration:
```bash
./bochs
```

Specify configuration file and skip startup menu:
```bash
./bochs -f myconfig.bochsrc -q
```

Override memory and boot settings:
```bash
./bochs 'memory: guest=512' 'boot: cdrom'
```

Quick disk image change:
```bash
./bochs 'ata0-master: type=disk, path=newdisk.img, mode=flat'
```

The configuration parameter syntax follows the same format as `.bochsrc` file entries and is processed by the parameter tree system.

Sources: [main.cc:1-100](), [config.cc:1-50](), [bochs.h:50-100]()

## Runtime Configuration Changes

Some parameters can be changed while Bochs is running:

1. Floppy disk images
2. CD-ROM images and status
3. Logging settings
4. Some USB device settings

Access these through the runtime menu (usually via the header bar buttons).

Sources: [gui/siminterface.cc](file:///bochs/gui/siminterface.cc)

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Missing BIOS files | Set $BXSHARE environment variable or use absolute paths |
| Configuration errors | Check the log output for specific error messages |
| Missing libraries | Install development packages for required libraries |
| Performance issues | Adjust the `ips` parameter or CPU settings |
| GUI not working | Try a different display_library option |

Sources: [README](file:///bochs/README), [CHANGES](file:///bochs/CHANGES)

## Conclusion

Building and configuring Bochs involves two distinct phases: build-time configuration through the configure script and runtime configuration through the .bochsrc file. The build process determines what features are available, while the runtime configuration determines how those features behave in a specific simulation.

By properly configuring both aspects, you can tailor Bochs to your specific needs, whether it's emulating a simple DOS environment or a complex multi-processor system running modern operating systems.

---

# Page: CPU Emulation

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/cpu/bit.cc](bochs/cpu/bit.cc)
- [bochs/cpu/cpu.h](bochs/cpu/cpu.h)

</details>



This page provides an overview of the CPU emulation architecture in Bochs, focusing on the central `BX_CPU_C` class and its responsibilities. The CPU emulation is one of the core components of the Bochs x86 emulator, responsible for executing instructions and maintaining the processor state.

For information about specific CPU features like memory management and paging, see [CPU Core and Registers](#2.1) and [Memory Management and Paging](#2.3). For instruction execution details, see [Instruction Decoding and Execution](#2.2).

## CPU Architecture Overview

The Bochs CPU emulator implements a complete x86 processor with support for various CPU modes and features. The emulation is centered around the `BX_CPU_C` class, which maintains the processor state and handles instruction execution.

```mermaid
graph TD
    subgraph "CPU Core Components"
        CPU["BX_CPU_C Class<br/>Main CPU Implementation"]
        REGS["General Registers<br/>gen_reg[]"]
        FLAGS["EFLAGS Register<br/>eflags, oszapc"]
        SEG["Segment Registers<br/>sregs[]"]
        CR["Control Registers<br/>cr0, cr2, cr3, cr4"]
        MSR["Model-Specific Registers<br/>msr"]
    end

    subgraph "Execution Pipeline"
        FETCH["Instruction Fetch<br/>fetchDecode32/64"]
        DECODE["Instruction Decode<br/>bxInstruction_c"]
        EXEC["Instruction Execute<br/>CPU Functions"]
        NEXT["Next Instruction<br/>BX_NEXT_INSTR"]
    end

    subgraph "Memory Interface"
        TLB["Translation Lookaside Buffer<br/>DTLB, ITLB"]
        ICACHE["Instruction Cache<br/>iCache"]
        ADDR_XLAT["Address Translation<br/>address_xlation"]
    end

    CPU --> REGS
    CPU --> FLAGS
    CPU --> SEG
    CPU --> CR
    CPU --> MSR
    
    CPU --> FETCH
    FETCH --> DECODE
    DECODE --> EXEC
    EXEC --> NEXT
    NEXT --> FETCH
    
    CPU --> TLB
    CPU --> ICACHE
    CPU --> ADDR_XLAT
```

Sources: [bochs/cpu/cpu.h:394-396], [bochs/cpu/cpu.h:920-935], [bochs/cpu/cpu.h:944-947], [bochs/cpu/cpu.h:974-980], [bochs/cpu/cpu.h:989-1002]

## CPU State Management

The `BX_CPU_C` class maintains the complete state of the CPU, including registers, flags, and various control structures. This state is used during instruction execution and is updated as instructions are processed.

### Register Organization

The CPU registers are organized into several categories:

| Register Type | Description | Implementation |
|---------------|-------------|----------------|
| General Purpose | RAX, RBX, RCX, RDX, RSP, RBP, RSI, RDI, R8-R15 | `gen_reg[]` array |
| Segment | CS, DS, ES, FS, GS, SS | `sregs[]` array |
| System | GDTR, IDTR, LDTR, TR | `gdtr`, `idtr`, `ldtr`, `tr` |
| Control | CR0, CR2, CR3, CR4 | `cr0`, `cr2`, `cr3`, `cr4` |
| Debug | DR0-DR7 | `dr[]` array, `dr6`, `dr7` |
| EFLAGS | Status and control flags | `eflags` and `oszapc` |
| MSRs | Model-specific registers | `msr` structure |
| FPU/SIMD | x87 FPU, MMX, SSE, AVX registers | `the_i387`, `vmm[]` array |

Sources: [bochs/cpu/cpu.h:920-935], [bochs/cpu/cpu.h:974-980], [bochs/cpu/cpu.h:982-986], [bochs/cpu/cpu.h:989-1002], [bochs/cpu/cpu.h:1057-1082]

### CPU Modes

Bochs supports all x86 CPU operating modes:

```mermaid
graph LR
    subgraph "CPU Modes"
        REAL["Real Mode<br/>BX_MODE_IA32_REAL"]
        V8086["Virtual 8086 Mode<br/>BX_MODE_IA32_V8086"]
        PROT["Protected Mode<br/>BX_MODE_IA32_PROTECTED"]
        COMPAT["Long Compatibility Mode<br/>BX_MODE_LONG_COMPAT"]
        LONG64["Long 64-bit Mode<br/>BX_MODE_LONG_64"]
    end

    REAL -- "CR0.PE=1<br/>EFLAGS.VM=1" --> V8086
    REAL -- "CR0.PE=1<br/>EFLAGS.VM=0" --> PROT
    PROT -- "EFER.LMA=1<br/>CS.L=0" --> COMPAT
    PROT -- "EFER.LMA=1<br/>CS.L=1" --> LONG64
```

Sources: [bochs/cpu/cpu.h:361-367], [bochs/cpu/cpu.h:1223-1224]

## Instruction Execution Pipeline

The CPU emulation follows a fetch-decode-execute cycle for instruction processing:

```mermaid
flowchart TD
    START["CPU Loop Start"] --> FETCH["Fetch Instruction<br/>From Memory"]
    FETCH --> DECODE["Decode Instruction<br/>bxInstruction_c"]
    DECODE --> EXECUTE["Execute Instruction<br/>Call Handler Function"]
    EXECUTE --> NEXT["BX_NEXT_INSTR<br/>Advance to Next Instruction"]
    NEXT --> CHECK["Check for Events<br/>Interrupts, Exceptions"]
    CHECK -- "No Events" --> FETCH
    CHECK -- "Event Pending" --> HANDLE["Handle Event<br/>Interrupt/Exception"]
    HANDLE --> FETCH
```

Sources: [bochs/cpu/cpu.h:1264-1277], [bochs/cpu/cpu.h:1327-1341]

### Instruction Fetch and Decode

The CPU fetches instructions from memory using the current instruction pointer (EIP/RIP) and decodes them into an internal representation (`bxInstruction_c`). The instruction cache (`iCache`) helps improve performance by caching recently decoded instructions.

Key components involved in instruction fetch and decode:

1. **Instruction Pointer**: Tracks the current execution position (EIP/RIP)
2. **Instruction Cache**: Caches decoded instructions to avoid repeated decoding
3. **Page Translation**: Converts linear addresses to physical addresses
4. **Instruction Decoder**: Parses x86 instruction bytes into executable form

Sources: [bochs/cpu/cpu.h:1264-1267], [bochs/cpu/cpu.h:1327-1341]

### Instruction Execution

Once an instruction is decoded, the CPU executes it by calling the appropriate handler function. These functions are implemented as methods of the `BX_CPU_C` class and are responsible for:

1. Reading operands from registers or memory
2. Performing the operation
3. Writing results back to registers or memory
4. Updating flags
5. Advancing to the next instruction

The CPU supports a wide range of instructions, from basic arithmetic and logic operations to complex system management instructions.

Sources: [bochs/cpu/cpu.h:1430-2116]

## Memory Access and Address Translation

The CPU emulation includes mechanisms for memory access and address translation, which are crucial for implementing the x86 memory model.

```mermaid
graph TD
    subgraph "Memory Access Flow"
        LINEAR["Linear Address<br/>From Instruction"]
        TLB["TLB Lookup<br/>DTLB/ITLB"]
        PAGING["Paging Translation<br/>If TLB Miss"]
        PHYSICAL["Physical Address"]
        MEMORY["Memory Access<br/>Read/Write Data"]
    end

    LINEAR --> TLB
    TLB -- "TLB Hit" --> PHYSICAL
    TLB -- "TLB Miss" --> PAGING
    PAGING --> PHYSICAL
    PHYSICAL --> MEMORY
```

Key components for memory access:

1. **Translation Lookaside Buffers (TLBs)**: Cache for address translations
   - `DTLB`: Data TLB for data accesses
   - `ITLB`: Instruction TLB for instruction fetches

2. **Address Translation**: Converts linear addresses to physical addresses
   - Handles segmentation and paging
   - Implements protection checks

3. **Memory Interface**: Reads and writes physical memory

Sources: [bochs/cpu/cpu.h:1326-1329], [bochs/cpu/cpu.h:1343-1361]

## Exception Handling

The CPU emulation implements the x86 exception model, which includes various types of exceptions such as faults, traps, and aborts.

```mermaid
graph TD
    subgraph "Exception Handling"
        DETECT["Exception Detection<br/>During Instruction Execution"]
        VECTOR["Determine Exception Vector<br/>and Error Code"]
        HANDLER["Invoke Exception Handler<br/>Based on IDT Entry"]
        RESUME["Resume Execution<br/>At Handler or Next Instruction"]
    end

    DETECT --> VECTOR
    VECTOR --> HANDLER
    HANDLER --> RESUME
```

Common exception types:

| Exception | Vector | Type | Description |
|-----------|--------|------|-------------|
| Divide Error | 0 | Fault | Division by zero |
| Debug | 1 | Fault/Trap | Debugging exception |
| Breakpoint | 3 | Trap | INT3 instruction |
| Overflow | 4 | Trap | INTO instruction |
| BOUND Range | 5 | Fault | BOUND instruction |
| Invalid Opcode | 6 | Fault | Undefined opcode |
| Device Not Available | 7 | Fault | FPU not available |
| Double Fault | 8 | Abort | Second exception during handler |
| Page Fault | 14 | Fault | Page not present or protection violation |

Sources: [bochs/cpu/cpu.h:322-342], [bochs/cpu/cpu.h:355-358]

## CPU Features and Extensions

The Bochs CPU emulation supports various CPU features and extensions, which can be enabled or disabled based on the configured CPU level.

```mermaid
graph TD
    subgraph "CPU Features"
        BASE["Base x86 Features<br/>Basic Instructions"]
        FPU["Floating Point Unit<br/>x87 Instructions"]
        MMX["MMX Technology<br/>SIMD Integer"]
        SSE["SSE Extensions<br/>SIMD Floating Point"]
        AVX["AVX Extensions<br/>256/512-bit SIMD"]
        VIRT["Virtualization<br/>VMX/SVM"]
    end

    BASE --> FPU
    FPU --> MMX
    MMX --> SSE
    SSE --> AVX
    BASE --> VIRT
```

Feature support is tracked using bitmasks:

```
ia_extensions_bitmask[]: Tracks supported ISA extensions
vmx_extensions_bitmask: Tracks supported VMX features
svm_extensions_bitmask: Tracks supported SVM features
```

The CPU state includes flags to track which features are currently enabled:

```
cpu_state_use_ok: Format of BX_FETCH_MODE_*
```

Methods to check and set feature availability:

```
set_fpu_mmx_ok() / get_fpu_mmx_ok(): FPU/MMX availability
set_sse_ok() / get_sse_ok(): SSE availability
set_avx_ok() / get_avx_ok(): AVX availability
```

Sources: [bochs/cpu/cpu.h:902-918], [bochs/cpu/cpu.h:1229-1253]

## Event Handling

The CPU emulation includes an event system for handling asynchronous events such as interrupts, exceptions, and other special conditions.

```mermaid
flowchart TD
    subgraph "Event System"
        PENDING["Pending Events<br/>pending_event"]
        MASK["Event Mask<br/>event_mask"]
        ASYNC["Async Event Flag<br/>async_event"]
        CHECK["Check Events<br/>Between Instructions"]
    end

    PENDING --> CHECK
    MASK --> CHECK
    CHECK -- "Unmasked Event" --> HANDLE["Handle Event<br/>Interrupt/Exception"]
    CHECK -- "No Unmasked Events" --> NEXT["Continue Execution"]
```

Event types include:

- Hardware interrupts (NMI, INTR)
- Software interrupts (INT n)
- Exceptions (faults, traps, aborts)
- Special events (SMI, INIT)
- Virtualization events (VMX/SVM)

Methods for event handling:

```
signal_event(): Mark an event as pending
clear_event(): Clear a pending event
mask_event(): Mask an event type
unmask_event(): Unmask an event type
is_pending(): Check if an event is pending
```

Sources: [bochs/cpu/cpu.h:1168-1218]

## Multi-Processor Support

Bochs supports multi-processor emulation through the SMP configuration option. When SMP is enabled, multiple CPU instances are created and managed.

```mermaid
graph TD
    subgraph "SMP Architecture"
        CPUS["CPU Array<br/>bx_cpu_array"]
        CPU0["CPU 0<br/>BX_CPU(0)"]
        CPU1["CPU 1<br/>BX_CPU(1)"]
        CPUn["CPU n<br/>BX_CPU(n)"]
        APIC["Local APIC<br/>Per CPU"]
    end

    CPUS --> CPU0
    CPUS --> CPU1
    CPUS --> CPUn
    CPU0 --> APIC
    CPU1 --> APIC
    CPUn --> APIC
```

In SMP mode:
- Each CPU has a unique ID (`bx_cpuid`)
- CPUs communicate through APIC mechanisms
- Each CPU runs independently with its own state

Sources: [bochs/cpu/cpu.h:202-206], [bochs/cpu/cpu.h:466-470]

## Debugging Support

The CPU emulation includes extensive debugging facilities to aid in development and troubleshooting.

```mermaid
graph TD
    subgraph "Debugging Facilities"
        BREAK["Breakpoints<br/>break_point"]
        TRACE["Instruction Tracing<br/>trace, trace_reg, trace_mem"]
        WATCH["Memory Watchpoints<br/>watchpoint"]
        GUARD["Guard Points<br/>guard_found"]
    end

    BREAK --> HANDLE["Debug Exception<br/>When Breakpoint Hit"]
    TRACE --> LOG["Generate Trace<br/>For Instructions/Memory"]
    WATCH --> NOTIFY["Notify When<br/>Memory Address Accessed"]
    GUARD --> STOP["Stop Simulation<br/>At Guard Point"]
```

Debugging features include:

- Instruction tracing
- Register tracing
- Memory access tracing
- Breakpoints
- Watchpoints
- Mode change detection

Sources: [bochs/cpu/cpu.h:859-875], [bochs/cpu/cpu.h:1288-1302]

## Summary

The CPU emulation in Bochs provides a complete implementation of the x86 architecture, supporting all CPU modes, instructions, and features. The emulation is centered around the `BX_CPU_C` class, which maintains the processor state and handles instruction execution.

Key aspects of the CPU emulation include:

1. Register and flag management
2. Instruction fetch, decode, and execution
3. Memory access and address translation
4. Exception and interrupt handling
5. Support for CPU extensions (FPU, MMX, SSE, AVX, etc.)
6. Multi-processor support
7. Debugging facilities

For more detailed information about specific aspects of the CPU emulation, refer to the related pages:
- [CPU Core and Registers](#2.1)
- [Instruction Decoding and Execution](#2.2)
- [Memory Management and Paging](#2.3)
- [Exceptions and Protected Mode](#2.4)
- [Advanced CPU Features](#2.5)

---

# Page: CPU Core and Registers

# CPU Core and Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/cpu/bit.cc](bochs/cpu/bit.cc)
- [bochs/cpu/cpu.h](bochs/cpu/cpu.h)

</details>



This document describes the CPU core architecture and register organization in the Bochs x86 emulator. It covers the general-purpose registers, flags register, segment registers, and control registers that form the foundation of the emulated CPU state. For information about instruction decoding and execution, see [Instruction Decoding and Execution](#2.2).

## Overview of CPU State

The Bochs emulator implements a complete x86 CPU with support for various CPU modes and extensions. The core CPU state is encapsulated in the `BX_CPU_C` class, which maintains all registers and execution state required for accurate x86 emulation.

Sources: [bochs/cpu/cpu.h:893-1341]()

## Register Organization

The x86 architecture provides several types of registers, each serving specific purposes in program execution. Bochs implements these registers as part of the `BX_CPU_C` class.

```mermaid
graph TD
    subgraph "CPU Register Categories"
        GPR["General Purpose Registers"]
        EFLAGS["EFLAGS Register"]
        SEG["Segment Registers"]
        CTRL["Control Registers"]
        DEBUG["Debug Registers"]
        SYS["System Registers"]
    end

    GPR --> GPR8["8-bit: AL, BL, CL, DL, etc."]
    GPR --> GPR16["16-bit: AX, BX, CX, DX, etc."]
    GPR --> GPR32["32-bit: EAX, EBX, ECX, EDX, etc."]
    GPR --> GPR64["64-bit: RAX, RBX, RCX, RDX, etc."]

    EFLAGS --> STATUS["Status Flags: CF, PF, AF, ZF, SF, OF"]
    EFLAGS --> CONTROL["Control Flags: DF, IF, TF"]
    EFLAGS --> SYSTEM["System Flags: IOPL, NT, RF, VM, AC, VIF, VIP, ID"]

    SEG --> SREG["CS, DS, ES, FS, GS, SS"]
    
    CTRL --> CR["CR0, CR2, CR3, CR4"]
    
    SYS --> GDTR["GDTR (Global Descriptor Table Register)"]
    SYS --> IDTR["IDTR (Interrupt Descriptor Table Register)"]
    SYS --> LDTR["LDTR (Local Descriptor Table Register)"]
    SYS --> TR["TR (Task Register)"]
    
    DEBUG --> DR["DR0-DR7 (Debug Registers)"]
```

Sources: [bochs/cpu/cpu.h:920-934](), [bochs/cpu/cpu.h:944](), [bochs/cpu/cpu.h:973-980](), [bochs/cpu/cpu.h:982-986](), [bochs/cpu/cpu.h:989-1002]()

### General Purpose Registers

The general-purpose registers are the primary working registers for arithmetic, logical, and data movement operations. Bochs implements these registers in the `gen_reg` array within the `BX_CPU_C` class.

```mermaid
graph TD
    subgraph "General Purpose Registers"
        subgraph "16-bit Mode"
            AX["AX"] --- AH["AH"] & AL["AL"]
            BX["BX"] --- BH["BH"] & BL["BL"]
            CX["CX"] --- CH["CH"] & CL["CL"]
            DX["DX"] --- DH["DH"] & DL["DL"]
            SI["SI"]
            DI["DI"]
            BP["BP"]
            SP["SP"]
            IP["IP"]
        end
        
        subgraph "32-bit Mode"
            EAX["EAX"] --- AX2["AX"]
            EBX["EBX"] --- BX2["BX"]
            ECX["ECX"] --- CX2["CX"]
            EDX["EDX"] --- DX2["DX"]
            ESI["ESI"] --- SI2["SI"]
            EDI["EDI"] --- DI2["DI"]
            EBP["EBP"] --- BP2["BP"]
            ESP["ESP"] --- SP2["SP"]
            EIP["EIP"] --- IP2["IP"]
        end
        
        subgraph "64-bit Mode"
            RAX["RAX"] --- EAX2["EAX"]
            RBX["RBX"] --- EBX2["EBX"]
            RCX["RCX"] --- ECX2["ECX"]
            RDX["RDX"] --- EDX2["EDX"]
            RSI["RSI"] --- ESI2["ESI"]
            RDI["RDI"] --- EDI2["EDI"]
            RBP["RBP"] --- EBP2["EBP"]
            RSP["RSP"] --- ESP2["ESP"]
            RIP["RIP"] --- EIP2["EIP"]
            R8["R8"]
            R9["R9"]
            R10["R10"]
            R11["R11"]
            R12["R12"]
            R13["R13"]
            R14["R14"]
            R15["R15"]
        end
    end
```

The general-purpose registers are implemented using a union structure that allows access to different parts of the same register. For example, the 64-bit RAX register can be accessed as the 32-bit EAX, 16-bit AX, or 8-bit AL and AH registers.

```
typedef struct {
  union {
    struct {
      union {
        Bit16u rx;
        struct {
          Bit8u rl;
          Bit8u rh;
        } byte;
      };
      Bit16u word_filler;
      Bit32u dword_filler;
    } word;
    Bit64u rrx;
    struct {
      Bit32u erx;  // lo 32 bits
      Bit32u hrx;  // hi 32 bits
    } dword;
  };
} bx_gen_reg_t;
```

Sources: [bochs/cpu/cpu.h:704-747](), [bochs/cpu/cpu.h:45-104](), [bochs/cpu/cpu.h:934]()

### Register Access Macros

Bochs provides a set of macros to simplify access to the CPU registers. These macros handle the complexity of accessing different parts of registers and ensure proper behavior in both 32-bit and 64-bit modes.

For 8-bit registers:
```
#define AL (BX_CPU_THIS_PTR gen_reg[0].word.byte.rl)
#define CL (BX_CPU_THIS_PTR gen_reg[1].word.byte.rl)
#define DL (BX_CPU_THIS_PTR gen_reg[2].word.byte.rl)
#define BL (BX_CPU_THIS_PTR gen_reg[3].word.byte.rl)
#define AH (BX_CPU_THIS_PTR gen_reg[0].word.byte.rh)
#define CH (BX_CPU_THIS_PTR gen_reg[1].word.byte.rh)
#define DH (BX_CPU_THIS_PTR gen_reg[2].word.byte.rh)
#define BH (BX_CPU_THIS_PTR gen_reg[3].word.byte.rh)
```

For 16-bit registers:
```
#define AX (BX_CPU_THIS_PTR gen_reg[0].word.rx)
#define CX (BX_CPU_THIS_PTR gen_reg[1].word.rx)
#define DX (BX_CPU_THIS_PTR gen_reg[2].word.rx)
#define BX (BX_CPU_THIS_PTR gen_reg[3].word.rx)
#define SP (BX_CPU_THIS_PTR gen_reg[4].word.rx)
#define BP (BX_CPU_THIS_PTR gen_reg[5].word.rx)
#define SI (BX_CPU_THIS_PTR gen_reg[6].word.rx)
#define DI (BX_CPU_THIS_PTR gen_reg[7].word.rx)
```

For 32-bit registers:
```
#define EAX (BX_CPU_THIS_PTR gen_reg[0].dword.erx)
#define ECX (BX_CPU_THIS_PTR gen_reg[1].dword.erx)
#define EDX (BX_CPU_THIS_PTR gen_reg[2].dword.erx)
#define EBX (BX_CPU_THIS_PTR gen_reg[3].dword.erx)
#define ESP (BX_CPU_THIS_PTR gen_reg[4].dword.erx)
#define EBP (BX_CPU_THIS_PTR gen_reg[5].dword.erx)
#define ESI (BX_CPU_THIS_PTR gen_reg[6].dword.erx)
#define EDI (BX_CPU_THIS_PTR gen_reg[7].dword.erx)
```

For 64-bit registers (in x86-64 mode):
```
#define RAX (BX_CPU_THIS_PTR gen_reg[0].rrx)
#define RCX (BX_CPU_THIS_PTR gen_reg[1].rrx)
#define RDX (BX_CPU_THIS_PTR gen_reg[2].rrx)
#define RBX (BX_CPU_THIS_PTR gen_reg[3].rrx)
#define RSP (BX_CPU_THIS_PTR gen_reg[4].rrx)
#define RBP (BX_CPU_THIS_PTR gen_reg[5].rrx)
#define RSI (BX_CPU_THIS_PTR gen_reg[6].rrx)
#define RDI (BX_CPU_THIS_PTR gen_reg[7].rrx)
#define R8  (BX_CPU_THIS_PTR gen_reg[8].rrx)
#define R9  (BX_CPU_THIS_PTR gen_reg[9].rrx)
#define R10 (BX_CPU_THIS_PTR gen_reg[10].rrx)
#define R11 (BX_CPU_THIS_PTR gen_reg[11].rrx)
#define R12 (BX_CPU_THIS_PTR gen_reg[12].rrx)
#define R13 (BX_CPU_THIS_PTR gen_reg[13].rrx)
#define R14 (BX_CPU_THIS_PTR gen_reg[14].rrx)
#define R15 (BX_CPU_THIS_PTR gen_reg[15].rrx)
```

Sources: [bochs/cpu/cpu.h:45-104]()

### EFLAGS Register

The EFLAGS register contains various flags that indicate the status of operations, control CPU behavior, and reflect the CPU's current state. Bochs implements EFLAGS as a 32-bit value in the `BX_CPU_C` class.

```mermaid
graph LR
    subgraph "EFLAGS Register (32 bits)"
        CF["CF\nBit 0\nCarry Flag"]
        PF["PF\nBit 2\nParity Flag"]
        AF["AF\nBit 4\nAuxiliary Flag"]
        ZF["ZF\nBit 6\nZero Flag"]
        SF["SF\nBit 7\nSign Flag"]
        TF["TF\nBit 8\nTrap Flag"]
        IF["IF\nBit 9\nInterrupt Flag"]
        DF["DF\nBit 10\nDirection Flag"]
        OF["OF\nBit 11\nOverflow Flag"]
        IOPL["IOPL\nBits 12-13\nI/O Privilege Level"]
        NT["NT\nBit 14\nNested Task"]
        RF["RF\nBit 16\nResume Flag"]
        VM["VM\nBit 17\nVirtual 8086 Mode"]
        AC["AC\nBit 18\nAlignment Check"]
        VIF["VIF\nBit 19\nVirtual Interrupt Flag"]
        VIP["VIP\nBit 20\nVirtual Interrupt Pending"]
        ID["ID\nBit 21\nIdentification Flag"]
    end
```

The EFLAGS register is implemented as a 32-bit value in the `BX_CPU_C` class:

```
Bit32u eflags; // Raw 32-bit value in x86 bit position.
```

Bochs provides a set of accessor methods for manipulating individual flags in the EFLAGS register:

```
BX_SMF BX_CPP_INLINE unsigned getB_CF(void) { return BX_CPU_THIS_PTR oszapc.getB_CF(); }
BX_SMF BX_CPP_INLINE unsigned get_CF(void) { return BX_CPU_THIS_PTR oszapc.get_CF(); }
BX_SMF BX_CPP_INLINE void set_CF(bool val) { BX_CPU_THIS_PTR oszapc.set_CF(val); }
BX_SMF BX_CPP_INLINE void clear_CF(void) { BX_CPU_THIS_PTR oszapc.clear_CF(); }
BX_SMF BX_CPP_INLINE void assert_CF(void) { BX_CPU_THIS_PTR oszapc.assert_CF(); }
```

Sources: [bochs/cpu/cpu.h:944](), [bochs/cpu/cpu.h:605-621](), [bochs/cpu/cpu.h:1378-1412]()

### Lazy Flags Implementation

Bochs uses a "lazy flags" approach for arithmetic flags (OF, SF, ZF, AF, PF, CF) to improve performance. Instead of updating all flags after each arithmetic operation, Bochs stores the result and operation type, then calculates the flag values only when they are needed.

```
// lazy arithmetic flags state
bx_lazyflags_entry oszapc;
```

This approach significantly improves performance by avoiding unnecessary flag calculations when the flags are not used by subsequent instructions.

Sources: [bochs/cpu/cpu.h:947](), [bochs/cpu/lazy_flags.h]()

### Segment Registers

Segment registers are used in x86 architecture for memory segmentation. Bochs implements six segment registers (CS, DS, ES, FS, GS, SS) as part of the `BX_CPU_C` class.

```mermaid
graph TD
    subgraph "Segment Register Structure"
        SEG["Segment Register"]
        SEG --> SEL["Selector"]
        SEG --> CACHE["Descriptor Cache"]
        
        SEL --> INDEX["Index"]
        SEL --> TI["Table Indicator"]
        SEL --> RPL["Requested Privilege Level"]
        
        CACHE --> BASE["Base Address"]
        CACHE --> LIMIT["Segment Limit"]
        CACHE --> AR["Access Rights"]
    end
```

Each segment register consists of a visible part (the selector) and a hidden part (the descriptor cache):

```
/* user segment register set */
bx_segment_reg_t sregs[6];

/* system segment registers */
bx_global_segment_reg_t gdtr; /* global descriptor table register */
bx_global_segment_reg_t idtr; /* interrupt descriptor table register */
bx_segment_reg_t ldtr; /* local descriptor table register */
bx_segment_reg_t tr; /* task register */
```

The segment register structure includes both the selector value and the cached descriptor information:

```
typedef struct {
  Bit16u selector;
  bx_descriptor_t cache;
} bx_segment_reg_t;
```

Sources: [bochs/cpu/cpu.h:973-980](), [bochs/cpu/descriptor.h]()

### Control Registers

Control registers (CR0, CR2, CR3, CR4) determine the operating mode of the processor and the characteristics of the currently executing task. Bochs implements these registers as part of the `BX_CPU_C` class.

```mermaid
graph TD
    subgraph "Control Registers"
        CR0["CR0: Operating Mode Control"]
        CR2["CR2: Page Fault Linear Address"]
        CR3["CR3: Page Directory Base"]
        CR4["CR4: Extensions Control"]
        
        CR0 --> PE["PE: Protected Mode Enable"]
        CR0 --> MP["MP: Monitor Coprocessor"]
        CR0 --> EM["EM: Emulation"]
        CR0 --> TS["TS: Task Switched"]
        CR0 --> ET["ET: Extension Type"]
        CR0 --> NE["NE: Numeric Error"]
        CR0 --> WP["WP: Write Protect"]
        CR0 --> AM["AM: Alignment Mask"]
        CR0 --> NW["NW: Not Write-through"]
        CR0 --> CD["CD: Cache Disable"]
        CR0 --> PG["PG: Paging"]
        
        CR3 --> PDBR["Page Directory Base Register"]
        CR3 --> PCD["PCD: Page-level Cache Disable"]
        CR3 --> PWT["PWT: Page-level Write-Through"]
        
        CR4 --> VME["VME: Virtual-8086 Mode Extensions"]
        CR4 --> PVI["PVI: Protected-Mode Virtual Interrupts"]
        CR4 --> TSD["TSD: Time Stamp Disable"]
        CR4 --> DE["DE: Debugging Extensions"]
        CR4 --> PSE["PSE: Page Size Extensions"]
        CR4 --> PAE["PAE: Physical Address Extension"]
        CR4 --> MCE["MCE: Machine Check Enable"]
        CR4 --> PGE["PGE: Page Global Enable"]
        CR4 --> PCE["PCE: Performance-Monitoring Counter Enable"]
        CR4 --> OSFXSR["OSFXSR: OS FXSAVE/FXRSTOR Support"]
        CR4 --> OSXMMEXCPT["OSXMMEXCPT: OS Unmasked Exception Support"]
    end
```

The control registers are implemented as follows:

```
/* Control registers */
bx_cr0_t cr0;
bx_address cr2;
bx_address cr3;
#if BX_CPU_LEVEL >= 5
bx_cr4_t cr4;
Bit32u cr4_suppmask;
```

Sources: [bochs/cpu/cpu.h:989-1002](), [bochs/cpu/crregs.h]()

### Debug Registers

Debug registers (DR0-DR7) are used to control the debug operation of the processor. Bochs implements these registers as part of the `BX_CPU_C` class.

```
/* debug registers DR0-DR7 */
bx_address dr[4]; /* DR0-DR3 */
bx_dr6_t dr6;
bx_dr7_t dr7;

Bit32u debug_trap; // holds DR6 value (16bit) to be set
```

Sources: [bochs/cpu/cpu.h:982-986]()

## CPU Modes

The x86 architecture supports several operating modes. Bochs tracks the current CPU mode using the `cpu_mode` field in the `BX_CPU_C` class.

```mermaid
graph TD
    subgraph "CPU Operating Modes"
        REAL["Real Mode\n(BX_MODE_IA32_REAL)"]
        V8086["Virtual 8086 Mode\n(BX_MODE_IA32_V8086)"]
        PROT["Protected Mode\n(BX_MODE_IA32_PROTECTED)"]
        COMPAT["Long Compatibility Mode\n(BX_MODE_LONG_COMPAT)"]
        LONG["Long 64-bit Mode\n(BX_MODE_LONG_64)"]
        
        REAL --> V8086["Set VM flag in EFLAGS"]
        REAL --> PROT["Set PE bit in CR0"]
        PROT --> COMPAT["Set LMA in EFER, PE in CR0, CS.L=0"]
        PROT --> LONG["Set LMA in EFER, PE in CR0, CS.L=1"]
    end
```

The CPU modes are defined as an enumeration:

```
enum BxCpuMode {
  BX_MODE_IA32_REAL = 0,        // CR0.PE=0                |
  BX_MODE_IA32_V8086 = 1,       // CR0.PE=1, EFLAGS.VM=1   | EFER.LMA=0
  BX_MODE_IA32_PROTECTED = 2,   // CR0.PE=1, EFLAGS.VM=0   |
  BX_MODE_LONG_COMPAT = 3,      // EFER.LMA = 1, CR0.PE=1, CS.L=0
  BX_MODE_LONG_64 = 4           // EFER.LMA = 1, CR0.PE=1, CS.L=1
};
```

Sources: [bochs/cpu/cpu.h:361-367](), [bochs/cpu/cpu.h:1224]()

## Conditional Flag Operations

Bochs implements a set of conditional operations based on the EFLAGS register. These are used for conditional jumps, conditional moves, and set byte instructions.

The following table shows the conditions and their corresponding flag checks:

| Condition | Mnemonic | Flag Check |
|-----------|----------|------------|
| Overflow | O | OF = 1 |
| No Overflow | NO | OF = 0 |
| Below/Carry | B/C | CF = 1 |
| Not Below/Not Carry | NB/NC | CF = 0 |
| Equal/Zero | E/Z | ZF = 1 |
| Not Equal/Not Zero | NE/NZ | ZF = 0 |
| Below or Equal | BE | CF = 1 or ZF = 1 |
| Not Below or Equal | NBE | CF = 0 and ZF = 0 |
| Sign | S | SF = 1 |
| Not Sign | NS | SF = 0 |
| Parity/Parity Even | P/PE | PF = 1 |
| Not Parity/Parity Odd | NP/PO | PF = 0 |
| Less Than | L | SF ≠ OF |
| Not Less Than | NL | SF = OF |
| Less or Equal | LE | ZF = 1 or SF ≠ OF |
| Not Less or Equal | NLE | ZF = 0 and SF = OF |

Bochs implements these conditions in the `SET` instructions, which set a byte to 1 if the condition is true, or 0 if the condition is false:

```
void BX_CPP_AttrRegparmN(1) BX_CPU_C::SETO_EbR(bxInstruction_c *i)
{
  BX_WRITE_8BIT_REGx(i->dst(), i->extend8bitL(), getB_OF());
  BX_NEXT_INSTR(i);
}

void BX_CPP_AttrRegparmN(1) BX_CPU_C::SETNO_EbR(bxInstruction_c *i)
{
  BX_WRITE_8BIT_REGx(i->dst(), i->extend8bitL(), !getB_OF());
  BX_NEXT_INSTR(i);
}
```

Sources: [bochs/cpu/bit.cc:29-301]()

## Extended Register State

In addition to the basic x86 registers, Bochs also implements extended register state for floating-point, MMX, SSE, AVX, and other extensions.

```mermaid
graph TD
    subgraph "Extended Register State"
        FPU["FPU Registers (ST0-ST7)"]
        MMX["MMX Registers (MM0-MM7)"]
        XMM["XMM Registers (XMM0-XMM15/31)"]
        YMM["YMM Registers (YMM0-YMM15/31)"]
        ZMM["ZMM Registers (ZMM0-ZMM31)"]
        MXCSR["MXCSR Control Register"]
        OPMASK["Opmask Registers (K0-K7)"]
    end
```

These extended registers are implemented as follows:

```
#if BX_SUPPORT_FPU
  i387_t the_i387;
#endif

#if BX_CPU_LEVEL >= 6
  // Vector register set
  // vmm0-vmmN: up to 32 vector registers
  // vtmp: temp register
#if BX_SUPPORT_EVEX
  bx_zmm_reg_t vmm[BX_XMM_REGISTERS+1] BX_CPP_AlignN(64);
#else
#if BX_SUPPORT_AVX
  bx_ymm_reg_t vmm[BX_XMM_REGISTERS+1] BX_CPP_AlignN(32);
#else
  bx_xmm_reg_t vmm[BX_XMM_REGISTERS+1] BX_CPP_AlignN(16);
#endif
#endif

  bx_mxcsr_t mxcsr;
  Bit32u mxcsr_mask;

#if BX_SUPPORT_EVEX
  bx_gen_reg_t opmask[8];
#endif
```

Sources: [bochs/cpu/cpu.h:1057-1081](), [bochs/cpu/xmm.h](), [bochs/cpu/i387.h]()

## CPU State Management

Bochs provides methods for saving and restoring the CPU state, which is essential for features like task switching, system management mode, and virtualization.

```
void initialize(void);
void after_restore_state(void);
void register_state(void);
static Bit64s param_save_handler(void *devptr, bx_param_c *param);
static void param_restore_handler(void *devptr, bx_param_c *param, Bit64s val);
```

Sources: [bochs/cpu/cpu.h:1418-1428]()

## Conclusion

The CPU core and register implementation in Bochs provides a complete emulation of the x86 architecture's register set. This includes general-purpose registers, EFLAGS, segment registers, control registers, and extended register state for various extensions like FPU, MMX, SSE, and AVX.

The implementation uses various techniques to balance accuracy and performance, such as the lazy flags approach for arithmetic flags. The register organization closely mirrors the physical x86 architecture, allowing for accurate emulation of x86 instructions and behavior.

---

# Page: Instruction Decoding and Execution

# Instruction Decoding and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/cpu/decoder/decoder.h](bochs/cpu/decoder/decoder.h)
- [bochs/cpu/decoder/disasm.cc](bochs/cpu/decoder/disasm.cc)
- [bochs/cpu/decoder/features.h](bochs/cpu/decoder/features.h)
- [bochs/cpu/decoder/fetchdecode.h](bochs/cpu/decoder/fetchdecode.h)
- [bochs/cpu/decoder/fetchdecode32.cc](bochs/cpu/decoder/fetchdecode32.cc)
- [bochs/cpu/decoder/fetchdecode64.cc](bochs/cpu/decoder/fetchdecode64.cc)
- [bochs/cpu/decoder/fetchdecode_opmap.h](bochs/cpu/decoder/fetchdecode_opmap.h)
- [bochs/cpu/decoder/ia_opcodes.def](bochs/cpu/decoder/ia_opcodes.def)
- [bochs/cpu/decoder/ia_opcodes.h](bochs/cpu/decoder/ia_opcodes.h)
- [bochs/cpu/decoder/instr.h](bochs/cpu/decoder/instr.h)

</details>



This document explains how Bochs decodes and executes x86 instructions. It covers the process from fetching raw instruction bytes to creating a decoded instruction object that can be executed by the CPU emulator. For information about CPU core and register structures, see [CPU Core and Registers](#2.1). For information about memory management and paging, see [Memory Management and Paging](#2.3).

## Overview of Instruction Processing Pipeline

The Bochs x86 emulator implements a multi-stage pipeline for processing instructions:

1. **Instruction Fetch**: Reading raw instruction bytes from memory
2. **Instruction Decode**: Parsing the instruction bytes into a structured representation
3. **Instruction Execution**: Executing the decoded instruction

```mermaid
flowchart LR
    A["Fetch Instruction Bytes"] --> B["Decode Instruction"]
    B --> C["Create bxInstruction_c Object"]
    C --> D["Execute Instruction"]
    D --> A
```

Sources: [bochs/cpu/decoder/fetchdecode32.cc:1-72](). [bochs/cpu/decoder/fetchdecode64.cc:1-50]()

## Instruction Representation

Bochs represents each decoded instruction using the `bxInstruction_c` class, which contains all the information needed to execute an instruction.

```mermaid
classDiagram
    class bxInstruction_c {
        +metaInfo: struct
        +metaData[8]: Bit8u
        +modRMForm: union
        +execute1: BxExecutePtr_tR
        +handlers: union
        +getIaOpcode(): unsigned
        +ilen(): unsigned
        +seg(): unsigned
        +sibBase(): unsigned
        +sibIndex(): unsigned
        +sibScale(): unsigned
        +displ32s(): Bit32s
        +Id(): Bit32u
        +Iw(): Bit16u
        +Ib(): Bit8u
    }
```

Sources: [bochs/cpu/decoder/instr.h:49-411]()

The `bxInstruction_c` class contains:

- **Opcode information**: The internal opcode identifier and instruction length
- **Operand information**: Source and destination registers, memory references
- **Execution handlers**: Function pointers to the execution code
- **Prefixes**: Information about instruction prefixes (LOCK, REP, etc.)
- **Addressing information**: Segment, base, index, and scale for memory operands

Sources: [bochs/cpu/decoder/instr.h:49-411]()

## Instruction Decoding Process

### Fetch and Decode Entry Points

The main entry points for instruction decoding are:

- `fetchDecode32`: For 32-bit mode instructions
- `fetchDecode64`: For 64-bit mode instructions (when x86-64 support is enabled)

```mermaid
flowchart TD
    A["CPU Execution Loop"] --> B{"CPU Mode?"}
    B -->|"32-bit mode"| C["fetchDecode32()"]
    B -->|"64-bit mode"| D["fetchDecode64()"]
    C --> E["Create bxInstruction_c"]
    D --> E
    E --> F["Return to Execution Loop"]
```

Sources: [bochs/cpu/decoder/fetchdecode32.cc:1-72](). [bochs/cpu/decoder/fetchdecode64.cc:1-50]()

### Decoder Tables and Structures

The decoder uses a set of tables to map instruction bytes to their internal representation:

1. **Opcode Maps**: Tables that map raw opcode bytes to instruction handlers
2. **Decode Descriptors**: Structures that define how to decode each opcode
3. **Instruction Definition Table**: Defines properties of each instruction

```mermaid
flowchart LR
    A["Raw Opcode Byte"] --> B["Opcode Map Table"]
    B --> C["Decode Descriptor"]
    C --> D["Decoder Function"]
    D --> E["Instruction Definition"]
    E --> F["bxInstruction_c Object"]
```

Sources: [bochs/cpu/decoder/fetchdecode32.cc:115-372](). [bochs/cpu/decoder/ia_opcodes.def:1-100]()

### Opcode Definition System

Bochs uses a macro-based system to define all x86 instructions in the `ia_opcodes.def` file. Each instruction is defined using the `bx_define_opcode` macro:

```
bx_define_opcode(BX_IA_ADD_EbGb, "add", "addb", &BX_CPU_C::ADD_EbGbM, &BX_CPU_C::ADD_GbEbR, 0, OP_Eb, OP_Gb, OP_NONE, OP_NONE, BX_LOCKABLE)
```

This defines:
- Internal opcode name (`BX_IA_ADD_EbGb`)
- Mnemonic names ("add", "addb")
- Execution functions for memory and register forms
- ISA requirements
- Operand types and sources
- Special attributes (e.g., `BX_LOCKABLE` for instructions that can use the LOCK prefix)

Sources: [bochs/cpu/decoder/ia_opcodes.def:1-100](). [bochs/cpu/decoder/fetchdecode.h:23-207]()

## Instruction Decoding Steps

The instruction decoding process follows these steps:

```mermaid
flowchart TD
    A["Start Decoding"] --> B["Parse Prefixes"]
    B --> C["Determine Opcode Type"]
    C --> D["Parse ModR/M Byte (if present)"]
    D --> E["Parse SIB Byte (if present)"]
    E --> F["Parse Displacement (if present)"]
    F --> G["Parse Immediate (if present)"]
    G --> H["Assign Execution Handlers"]
    H --> I["Return Decoded Instruction"]
```

Sources: [bochs/cpu/decoder/fetchdecode32.cc:1-72](). [bochs/cpu/decoder/fetchdecode64.cc:1-50]()

### 1. Prefix Parsing

Instruction prefixes modify the behavior of the instruction and include:

| Prefix Type | Examples | Effect |
|-------------|----------|--------|
| Legacy Prefixes | 0xF0 (LOCK), 0xF2/0xF3 (REP) | Modify instruction behavior |
| Segment Overrides | 0x26 (ES), 0x2E (CS), etc. | Override default segment |
| Operand Size | 0x66 | Toggle between 16/32-bit operand size |
| Address Size | 0x67 | Toggle between 16/32-bit address size |
| REX Prefixes (64-bit) | 0x40-0x4F | Extend registers in 64-bit mode |
| VEX/XOP/EVEX | 0xC4, 0xC5, 0x8F, 0x62 | Vector extensions |

Sources: [bochs/cpu/decoder/fetchdecode32.cc:357-361](). [bochs/cpu/decoder/fetchdecode64.cc:374-377]()

### 2. Opcode Decoding

After parsing prefixes, the decoder reads the opcode byte(s) and determines the instruction type:

- **Single-byte opcodes**: 0x00-0xFF
- **Two-byte opcodes**: 0x0F followed by another byte
- **Three-byte opcodes**: 0x0F 0x38/0x3A followed by another byte
- **VEX/XOP/EVEX encoded opcodes**: Special prefix bytes followed by opcode bytes

The decoder uses lookup tables to find the appropriate decoder function for each opcode:

```mermaid
flowchart TD
    A["Read Opcode Byte"] --> B{"Is it 0x0F?"}
    B -->|"No"| C["Single-byte Opcode"]
    B -->|"Yes"| D["Read Next Byte"]
    D --> E{"Is it 0x38/0x3A?"}
    E -->|"No"| F["Two-byte Opcode"]
    E -->|"Yes"| G["Read Next Byte"]
    G --> H["Three-byte Opcode"]
    
    C --> I["Look up in decode32_descriptor"]
    F --> I
    H --> I
    
    I --> J["Call Appropriate Decoder Function"]
```

Sources: [bochs/cpu/decoder/fetchdecode32.cc:115-372](). [bochs/cpu/decoder/fetchdecode64.cc:132-389]()

### 3. ModR/M and SIB Parsing

Many instructions use a ModR/M byte to specify operands:

- **Mod field** (bits 7-6): Addressing mode
- **Reg field** (bits 5-3): Register operand or opcode extension
- **R/M field** (bits 2-0): Register or memory operand

If the ModR/M byte indicates a complex memory addressing mode, a SIB (Scale-Index-Base) byte follows:

- **Scale field** (bits 7-6): Scale factor for index (1, 2, 4, or 8)
- **Index field** (bits 5-3): Index register
- **Base field** (bits 2-0): Base register

```mermaid
flowchart TD
    A["Parse ModR/M Byte"] --> B{"Mod Field"}
    B -->|"11b"| C["Register-to-Register"]
    B -->|"00b/01b/10b"| D["Memory Operand"]
    D --> E{"R/M Field = 100b?"}
    E -->|"Yes"| F["Parse SIB Byte"]
    E -->|"No"| G["Direct Register Addressing"]
    F --> H["Compute Memory Address"]
    G --> H
```

Sources: [bochs/cpu/decoder/fetchdecode32.cc:71-72](). [bochs/cpu/decoder/fetchdecode64.cc:45-61]()

### 4. Displacement and Immediate Parsing

After ModR/M and SIB bytes, the instruction may include:

- **Displacement**: An offset added to the address calculation (8, 16, or 32 bits)
- **Immediate**: A constant value used as an operand (8, 16, 32, or 64 bits)

The size of these fields depends on the instruction and addressing mode.

Sources: [bochs/cpu/decoder/fetchdecode.h:168-184]()

### 5. Execution Handler Assignment

The final step assigns execution handlers to the instruction:

- `execute1`: Function to resolve memory addresses (for memory operands)
- `execute2`: Function to execute the instruction

For register-only instructions, `execute1` directly points to the execution function.

Sources: [bochs/cpu/decoder/instr.h:53-62]()

## Instruction Execution

Once decoded, the instruction is executed by calling the assigned execution handlers:

1. If the instruction has memory operands, `execute1` is called to resolve the address
2. Then `execute2` is called to perform the actual operation

```mermaid
flowchart TD
    A["CPU Execution Loop"] --> B["Fetch and Decode Instruction"]
    B --> C["Create bxInstruction_c Object"]
    C --> D{"Has Memory Operands?"}
    D -->|"Yes"| E["Call execute1 to Resolve Address"]
    D -->|"No"| F["Call execute2 Directly"]
    E --> F
    F --> G["Update CPU State"]
    G --> A
```

Sources: [bochs/cpu/decoder/instr.h:53-62]()

## Instruction Opcode Map

Bochs uses a comprehensive opcode map to define all supported x86 instructions. The following table shows a small sample of the opcode mapping:

| Opcode | Mnemonic | Internal Name | Operands |
|--------|----------|---------------|----------|
| 00 | ADD | BX_IA_ADD_EbGb | r/m8, r8 |
| 01 | ADD | BX_IA_ADD_EwGw/BX_IA_ADD_EdGd | r/m16, r16 or r/m32, r32 |
| 03 | ADD | BX_IA_ADD_GwEw/BX_IA_ADD_GdEd | r16, r/m16 or r32, r/m32 |
| 05 | ADD | BX_IA_ADD_AXIw/BX_IA_ADD_EAXId | AX, imm16 or EAX, imm32 |
| 80 /0 | ADD | BX_IA_ADD_EbIb | r/m8, imm8 |
| 81 /0 | ADD | BX_IA_ADD_EwIw/BX_IA_ADD_EdId | r/m16, imm16 or r/m32, imm32 |

Sources: [bochs/cpu/decoder/ia_opcodes.def:102-222]()

## Special Instruction Handling

### Instruction Extensions (VEX/EVEX)

Modern x86 extensions like AVX and AVX-512 use special encoding schemes:

- **VEX prefix**: Used for AVX instructions (128/256-bit vectors)
- **EVEX prefix**: Used for AVX-512 instructions (512-bit vectors)

These prefixes encode additional information:
- Vector length
- Register operands
- Masking and rounding control

```mermaid
flowchart TD
    A["Detect VEX/EVEX Prefix"] --> B["Parse Prefix Fields"]
    B --> C["Set Vector Length"]
    C --> D["Set Register Operands"]
    D --> E["Set Masking/Rounding (EVEX)"]
    E --> F["Decode Rest of Instruction"]
```

Sources: [bochs/cpu/decoder/fetchdecode32.cc:313-314](). [bochs/cpu/decoder/fetchdecode64.cc:330-331]()

### Handling of Instruction Idioms

Bochs optimizes certain common instruction patterns, such as:

- `XOR reg, reg`: Recognized as a special "zero idiom" to clear a register
- `SUB reg, reg`: Also recognized as a "zero idiom"

These are assigned special execution handlers for better performance.

Sources: [bochs/cpu/decoder/ia_opcodes.def:224-231]()

## Conclusion

The instruction decoding and execution system in Bochs provides a flexible and comprehensive framework for emulating the x86 instruction set. The decoder handles the complex x86 instruction encoding, including legacy instructions and modern extensions like AVX and AVX-512. The execution handlers then implement the behavior of each instruction, allowing Bochs to accurately emulate x86 processors.

---

# Page: Memory Management and Paging

# Memory Management and Paging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/cpu/access.cc](bochs/cpu/access.cc)
- [bochs/cpu/cpu.cc](bochs/cpu/cpu.cc)
- [bochs/cpu/cpudb/intel/corei7_icelake-u.txt](bochs/cpu/cpudb/intel/corei7_icelake-u.txt)
- [bochs/cpu/cpuid.cc](bochs/cpu/cpuid.cc)
- [bochs/cpu/cpuid.h](bochs/cpu/cpuid.h)
- [bochs/cpu/crregs.cc](bochs/cpu/crregs.cc)
- [bochs/cpu/faststring.cc](bochs/cpu/faststring.cc)
- [bochs/cpu/init.cc](bochs/cpu/init.cc)
- [bochs/cpu/io.cc](bochs/cpu/io.cc)
- [bochs/cpu/msr.cc](bochs/cpu/msr.cc)
- [bochs/cpu/paging.cc](bochs/cpu/paging.cc)
- [bochs/cpu/proc_ctrl.cc](bochs/cpu/proc_ctrl.cc)
- [bochs/cpu/smm.cc](bochs/cpu/smm.cc)
- [bochs/cpu/string.cc](bochs/cpu/string.cc)
- [bochs/cpu/svm.cc](bochs/cpu/svm.cc)
- [bochs/cpu/svm.h](bochs/cpu/svm.h)
- [bochs/cpu/vmcs.cc](bochs/cpu/vmcs.cc)
- [bochs/cpu/vmexit.cc](bochs/cpu/vmexit.cc)
- [bochs/cpu/vmx.cc](bochs/cpu/vmx.cc)
- [bochs/cpu/vmx.h](bochs/cpu/vmx.h)
- [bochs/memory/memory-bochs.h](bochs/memory/memory-bochs.h)
- [bochs/memory/memory.cc](bochs/memory/memory.cc)
- [bochs/memory/misc_mem.cc](bochs/memory/misc_mem.cc)

</details>



This document covers the memory management and paging mechanisms in Bochs, focusing on how the CPU emulation handles virtual-to-physical address translation, TLB (Translation Lookaside Buffer) management, and page fault handling. For information about physical memory management and allocation, see [Memory Initialization](#3).

## Overview

The Bochs emulator implements a complete x86 memory management system, including segmentation and paging. This document focuses on the paging aspects, which translate linear addresses to physical addresses. The paging system supports all x86 paging modes:

- 32-bit paging (4KB pages)
- PAE paging (Page Address Extension)
- PSE paging (Page Size Extension with 4MB pages)
- Long mode paging (4-level paging with 4KB, 2MB, and 1GB pages)
- 5-level paging (when LA57 is enabled)

Sources: [bochs/cpu/paging.cc:42-101](), [bochs/cpu/paging.cc:83-100]()

## Paging Structures

The x86 architecture uses a hierarchical paging structure to translate linear addresses to physical addresses. Depending on the paging mode, this can involve up to 5 levels of page tables.

```mermaid
flowchart TD
    subgraph "Paging Hierarchy"
        CR3["CR3 Register"] --> PML5["PML5 Table<br/>(5-level paging)"]
        PML5 --> PML4["PML4 Table"]
        PML4 --> PDPT["Page Directory<br/>Pointer Table"]
        PDPT --> PD["Page Directory"]
        PD --> PT["Page Table"]
        PT --> PA["Physical Address"]
    end

    subgraph "Page Size Options"
        PS1["4KB Page<br/>(Standard)"]
        PS2["2MB Page<br/>(PSE/PAE)"]
        PS3["1GB Page<br/>(Long Mode)"]
    end

    PD --> PS2
    PDPT --> PS3
    PT --> PS1
```

Sources: [bochs/cpu/paging.cc:542-548](), [bochs/cpu/paging.cc:83-100]()

### Page Table Entry Format

Page table entries contain flags that control access permissions and other attributes:

| Bit(s) | Name | Description |
|--------|------|-------------|
| 0 | Present (P) | If 0, page is not in memory |
| 1 | Read/Write (R/W) | If 0, write access not allowed |
| 2 | User/Supervisor (U/S) | If 0, user-mode access not allowed |
| 3 | Page-Level Write-Through (PWT) | Controls caching policy |
| 4 | Page-Level Cache-Disable (PCD) | Controls caching policy |
| 5 | Accessed (A) | Set by CPU when page is accessed |
| 6 | Dirty (D) | Set by CPU when page is written to |
| 7 | Page Size (PS) | If 1, refers to a large page |
| 8 | Global (G) | Page is global (not flushed on CR3 load) |
| 9-11 | Available | Available for system software |
| 12-51 | Physical Page Number | Physical address of the page |
| 52-62 | Reserved | Must be zero |
| 63 | Execute-Disable (NX) | If 1, code execution not allowed |

Sources: [bochs/cpu/paging.cc:102-176](), [bochs/cpu/paging.cc:585-667]()

## TLB Implementation

The Translation Lookaside Buffer (TLB) is a cache that stores recent virtual-to-physical address translations to avoid the overhead of page table walks. Bochs implements separate TLBs for instruction fetches (ITLB) and data accesses (DTLB).

### TLB Entry Structure

Each TLB entry contains:

```mermaid
classDiagram
    class TLB_Entry {
        +lpf: Linear Page Frame
        +ppf: Physical Page Frame
        +hostPageAddr: Host Memory Pointer
        +accessBits: Access Permissions
    }
    
    note for TLB_Entry "lpf: Linear page address\nppf: Physical page address\nhostPageAddr: Direct pointer to emulated memory\naccessBits: Cached access rights"
```

The `accessBits` field encodes the access permissions for the page:

- Bit 31: Global page flag
- Bits 0-3: Access permissions (read/write for user/supervisor)

Sources: [bochs/cpu/paging.cc:329-381](), [bochs/cpu/paging.cc:389-390]()

### TLB Operations

The TLB is managed through several key operations:

1. **TLB Lookup**: Performed on every memory access to check if the translation is cached
2. **TLB Fill**: Occurs on TLB miss, performs page table walk and caches the result
3. **TLB Flush**: Invalidates all TLB entries (e.g., when CR3 is loaded)
4. **TLB Entry Invalidation**: Invalidates specific TLB entries (e.g., INVLPG instruction)

```mermaid
flowchart TD
    A["Memory Access<br/>Linear Address"] --> B{"TLB Lookup"}
    B -->|"Hit"| C["Use Cached Translation"]
    B -->|"Miss"| D["Page Table Walk"]
    D --> E["Fill TLB Entry"]
    E --> C
    
    F["CR3 Load"] --> G["TLB Flush"]
    H["INVLPG Instruction"] --> I["TLB Entry Invalidation"]
```

Sources: [bochs/cpu/paging.cc:395-454](), [bochs/cpu/cpu.cc:613-724]()

## Address Translation Process

The address translation process converts a linear address to a physical address through the following steps:

```mermaid
flowchart TD
    A["Linear Address"] --> B{"TLB Lookup"}
    B -->|"Hit"| C["Physical Address<br/>from TLB"]
    B -->|"Miss"| D["Page Table Walk"]
    
    subgraph "Page Table Walk"
        E["Get CR3 Value"] --> F["Access Page Directory"]
        F --> G{"Page Size?"}
        G -->|"Large Page"| H["Calculate Physical Address<br/>Using Large Page Offset"]
        G -->|"Small Page"| I["Access Page Table"]
        I --> J["Calculate Physical Address<br/>Using Page Offset"]
    end
    
    D --> K["Check Access Rights"]
    K -->|"Allowed"| L["Update TLB"]
    K -->|"Denied"| M["Generate Page Fault"]
    L --> C
```

Sources: [bochs/cpu/paging.cc:827-912](), [bochs/cpu/paging.cc:503-540]()

### Long Mode Address Translation

In long mode (64-bit mode), the address translation process uses 4-level paging by default, with an optional 5th level when LA57 is enabled:

1. CR3 points to the PML4 table (or PML5 table if LA57 is enabled)
2. The linear address is split into multiple fields to index into each level of the paging structure
3. Each level can terminate early if a large page is encountered (2MB or 1GB)

```mermaid
flowchart LR
    subgraph "Linear Address (48-bit)"
        LA1["Sign Extension<br/>Bits 63:48"] --- LA2["PML4 Index<br/>Bits 47:39"] --- LA3["PDPT Index<br/>Bits 38:30"] --- LA4["PD Index<br/>Bits 29:21"] --- LA5["PT Index<br/>Bits 20:12"] --- LA6["Page Offset<br/>Bits 11:0"]
    end
```

Sources: [bochs/cpu/paging.cc:827-912](), [bochs/cpu/paging.cc:846-847]()

## Page Fault Handling

When a page fault occurs during address translation, Bochs generates a page fault exception with an error code that indicates the cause of the fault:

| Bit | Name | Description |
|-----|------|-------------|
| 0 | P | 0: Non-present page, 1: Page protection violation |
| 1 | W/R | 0: Read access, 1: Write access |
| 2 | U/S | 0: Supervisor mode, 1: User mode |
| 3 | RSVD | 1: Reserved bit violation |
| 4 | I/D | 1: Instruction fetch (NX or SMEP violation) |
| 5 | PK | 1: Protection key violation |
| 6 | SS | 1: Shadow stack access |

The page fault handler:
1. Sets CR2 to the faulting linear address
2. Pushes an error code on the stack
3. Transfers control to the page fault handler (vector #14)

Sources: [bochs/cpu/paging.cc:491-501](), [bochs/cpu/paging.cc:503-540]()

## Access Rights Checking

Before allowing a memory access, Bochs checks if the access is permitted based on:

1. The page's U/S (User/Supervisor) bit
2. The page's R/W (Read/Write) bit
3. The current CPL (Current Privilege Level)
4. The CR0.WP (Write Protect) bit
5. Various CPU features like SMAP, SMEP, and protection keys

The following table shows the access rights checking logic:

| CPL | CR0.WP | Page U/S | Page R/W | Read Access | Write Access |
|-----|--------|----------|----------|-------------|--------------|
| 0-2 | 0 | 0 | 0 | Allowed | Allowed |
| 0-2 | 0 | 0 | 1 | Allowed | Allowed |
| 0-2 | 0 | 1 | 0 | Allowed | Allowed |
| 0-2 | 0 | 1 | 1 | Allowed | Allowed |
| 0-2 | 1 | 0 | 0 | Allowed | Not Allowed |
| 0-2 | 1 | 0 | 1 | Allowed | Allowed |
| 0-2 | 1 | 1 | 0 | Allowed | Not Allowed |
| 0-2 | 1 | 1 | 1 | Allowed | Allowed |
| 3 | X | 0 | X | Not Allowed | Not Allowed |
| 3 | X | 1 | 0 | Allowed | Not Allowed |
| 3 | X | 1 | 1 | Allowed | Allowed |

Sources: [bochs/cpu/paging.cc:266-284](), [bochs/cpu/paging.cc:698-752]()

## Advanced Paging Features

### Protection Keys

When protection keys are enabled (CR4.PKE=1), each page can be assigned a 4-bit protection key. The PKRU register controls access permissions for each key:

- Each key has two bits in PKRU: Access Disable (AD) and Write Disable (WD)
- If AD=1, all accesses to pages with that key are blocked
- If WD=1, writes to pages with that key are blocked

Sources: [bochs/cpu/paging.cc:776-824]()

### Shadow Stack Protection (CET)

When Control-flow Enforcement Technology (CET) is enabled, shadow stack pages have special protection:

- Shadow stack pages must have R/W=0 and Dirty=1 in the leaf page table entry
- Shadow stack accesses are checked against a different set of permission rules

Sources: [bochs/cpu/paging.cc:700-721]()

### SMAP and SMEP

Supervisor Mode Access Prevention (SMAP) and Supervisor Mode Execution Prevention (SMEP) provide additional protection:

- SMAP prevents supervisor mode from accessing user pages (can be temporarily overridden with EFLAGS.AC=1)
- SMEP prevents supervisor mode from executing code on user pages

Sources: [bochs/cpu/paging.cc:740-749]()

## TLB Management Instructions

The x86 architecture provides several instructions for managing the TLB:

| Instruction | Description |
|-------------|-------------|
| INVLPG | Invalidates a single TLB entry |
| MOV to CR3 | Flushes the entire TLB (except global pages) |
| MOV to CR4 (PGE bit) | Flushes the entire TLB including global pages |

Sources: [bochs/cpu/paging.cc:437-454](), [bochs/cpu/paging.cc:456-489]()

## Memory Type Management

Bochs supports memory type management through:

1. Page Attribute Table (PAT)
2. Memory Type Range Registers (MTRRs)

These mechanisms control the caching behavior of memory accesses:

- Uncacheable (UC)
- Write Combining (WC)
- Write Through (WT)
- Write Protected (WP)
- Write Back (WB)

The memory type is determined by combining the PAT, PCD, and PWT bits from the page table entries.

Sources: [bochs/cpu/paging.cc:757-771](), [bochs/cpu/msr.cc:69-103]()

## Implementation Details

### TLB Implementation

The TLB in Bochs is implemented as a direct-mapped cache with a hash function to map linear addresses to TLB entries. The TLB is split into instruction TLB (ITLB) and data TLB (DTLB) to improve performance.

```mermaid
flowchart TD
    A["Linear Address"] --> B["Hash Function"]
    B --> C["TLB Index"]
    C --> D{"TLB Entry Match?"}
    D -->|"Yes"| E["Return Physical Address"]
    D -->|"No"| F["Page Table Walk"]
    F --> G["Update TLB Entry"]
    G --> E
```

Sources: [bochs/cpu/cpu.cc:613-724](), [bochs/cpu/paging.cc:395-454]()

### A/D Bit Emulation

Bochs emulates the Accessed (A) and Dirty (D) bits in page table entries:

- The A bit is set when a page is accessed (read, write, or execute)
- The D bit is set when a page is written to
- These updates are performed atomically using locked read-modify-write operations

Sources: [bochs/cpu/paging.cc:917-942]()

## Interaction with Other Subsystems

### Segmentation

Before paging translation occurs, the segmentation unit converts logical addresses to linear addresses:

```mermaid
flowchart LR
    A["Logical Address<br/>(Segment:Offset)"] --> B["Segmentation Unit"]
    B --> C["Linear Address"]
    C --> D["Paging Unit"]
    D --> E["Physical Address"]
```

Sources: [bochs/cpu/access.cc:47-66]()

### Virtual Machine Extensions

When VMX or SVM is active, additional translation layers may be involved:

1. **VMX Extended Page Tables (EPT)**: Translates guest physical addresses to host physical addresses
2. **SVM Nested Page Tables (NPT)**: Similar to EPT but for AMD's virtualization

```mermaid
flowchart TD
    A["Guest Linear Address"] --> B["Guest Paging"]
    B --> C["Guest Physical Address"]
    C --> D{"VMX/SVM Active?"}
    D -->|"Yes"| E["EPT/NPT Translation"]
    D -->|"No"| F["Host Physical Address"]
    E --> F
```

Sources: [bochs/cpu/paging.cc:850-856](), [bochs/cpu/vmx.cc:439-465]()

## Debugging and Statistics

Bochs provides several mechanisms for debugging and analyzing the paging subsystem:

1. **TLB Statistics**: Counts of TLB lookups, hits, and misses
2. **Page Fault Debugging**: Detailed information about page fault causes
3. **Memory Access Tracing**: Tracing of memory accesses and translations

Sources: [bochs/cpu/init.cc:260-272](), [bochs/cpu/paging.cc:534-537]()

---

# Page: Exceptions and Protected Mode

# Exceptions and Protected Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/cpu/call_far.cc](bochs/cpu/call_far.cc)
- [bochs/cpu/ctrl_xfer16.cc](bochs/cpu/ctrl_xfer16.cc)
- [bochs/cpu/ctrl_xfer32.cc](bochs/cpu/ctrl_xfer32.cc)
- [bochs/cpu/ctrl_xfer64.cc](bochs/cpu/ctrl_xfer64.cc)
- [bochs/cpu/ctrl_xfer_pro.cc](bochs/cpu/ctrl_xfer_pro.cc)
- [bochs/cpu/descriptor.h](bochs/cpu/descriptor.h)
- [bochs/cpu/exception.cc](bochs/cpu/exception.cc)
- [bochs/cpu/flag_ctrl.cc](bochs/cpu/flag_ctrl.cc)
- [bochs/cpu/flag_ctrl_pro.cc](bochs/cpu/flag_ctrl_pro.cc)
- [bochs/cpu/iret.cc](bochs/cpu/iret.cc)
- [bochs/cpu/jmp_far.cc](bochs/cpu/jmp_far.cc)
- [bochs/cpu/protect_ctrl.cc](bochs/cpu/protect_ctrl.cc)
- [bochs/cpu/ret_far.cc](bochs/cpu/ret_far.cc)
- [bochs/cpu/segment_ctrl_pro.cc](bochs/cpu/segment_ctrl_pro.cc)
- [bochs/cpu/soft_int.cc](bochs/cpu/soft_int.cc)
- [bochs/cpu/tasking.cc](bochs/cpu/tasking.cc)
- [bochs/cpu/vm8086.cc](bochs/cpu/vm8086.cc)

</details>



This document explains how the Bochs x86 emulator handles exceptions and protected mode operations. It covers the mechanisms for exception handling, interrupt processing, privilege level transitions, and task switching in protected mode. For information about memory management and paging, see [Memory Management and Paging](#2.3). For advanced CPU features like virtualization, see [Advanced CPU Features](#2.5).

## Exception Handling Overview

The x86 architecture defines various types of exceptions that can occur during program execution. Bochs implements these exceptions according to the Intel specifications, handling both hardware exceptions (like page faults, divide errors) and software exceptions (like INT instructions).

```mermaid
flowchart TD
    A["Exception Occurs"] --> B["Determine Exception Type"]
    B --> C{"Is Protected Mode?"}
    C -->|"Yes"| D["protected_mode_int()"]
    C -->|"No"| E["real_mode_int()"]
    D --> F["Push State on Stack"]
    E --> G["Push State on Stack"]
    F --> H["Load New CS:IP from IDT"]
    G --> H
    H --> I["Execute Exception Handler"]
```

Exceptions in Bochs are categorized into three main types:

| Exception Type | Description | Examples |
|----------------|-------------|----------|
| Benign | Simple exceptions | Divide Error (#DE), Breakpoint (#BP) |
| Contributory | More severe exceptions | General Protection (#GP), Invalid TSS (#TS) |
| Page Fault | Memory-related exceptions | Page Fault (#PF) |

Double fault (#DF) occurs when the processor encounters a second exception while trying to handle a first exception.

Sources: [bochs/cpu/exception.cc:840-896](bochs/cpu/exception.cc:840-896)

## Exception Handling Mechanism

When an exception occurs, Bochs follows these steps:

1. Determine the exception type and error code (if any)
2. Save the current execution state
3. Look up the exception handler in the Interrupt Descriptor Table (IDT)
4. Transfer control to the exception handler

```mermaid
flowchart TD
    A["exception()"] --> B["Determine if Error Code Needed"]
    B --> C["Save Current State (EIP, CS, EFLAGS)"]
    C --> D{"Protected Mode?"}
    D -->|"Yes"| E["protected_mode_int()"]
    D -->|"No"| F["real_mode_int()"]
    E --> G["Check IDT Limits"]
    G --> H["Fetch Gate Descriptor"]
    H --> I["Check Descriptor Privileges"]
    I --> J["Push Error Code if Needed"]
    J --> K["Transfer Control to Handler"]
```

The exception handling code in Bochs is primarily implemented in the `exception()` function, which determines the appropriate action based on the current CPU mode.

Sources: [bochs/cpu/exception.cc:935-1008](bochs/cpu/exception.cc:935-1008)

## Interrupt Descriptor Table (IDT)

The IDT is a data structure that maps interrupt and exception vectors to their handlers. In protected mode, each entry in the IDT can be one of the following types:

- Task gate
- Interrupt gate
- Trap gate

```mermaid
classDiagram
    class IDT_Entry {
        +Offset_15_0 : 16 bits
        +Segment_Selector : 16 bits
        +Reserved : 5 bits
        +Flags : 3 bits
        +Type : 4 bits
        +DPL : 2 bits
        +Present : 1 bit
        +Offset_31_16 : 16 bits
    }
    
    class Gate_Types {
        <<enumeration>>
        TASK_GATE
        INTERRUPT_GATE
        TRAP_GATE
    }
    
    IDT_Entry --> Gate_Types
```

The IDT is referenced through the IDTR register, which contains the base address and limit of the IDT.

Sources: [bochs/cpu/exception.cc:295-338](bochs/cpu/exception.cc:295-338)

## Protected Mode Interrupts

In protected mode, interrupts are handled differently than in real mode. The `protected_mode_int()` function processes interrupts in protected mode, performing privilege checks and state transitions.

```mermaid
flowchart TD
    A["protected_mode_int()"] --> B["Check IDT Limits"]
    B --> C["Fetch Gate Descriptor"]
    C --> D{"Gate Type?"}
    D -->|"Task Gate"| E["Task Switch"]
    D -->|"Interrupt/Trap Gate"| F["Check Privileges"]
    F --> G{"Privilege Change?"}
    G -->|"Yes"| H["Stack Switch"]
    G -->|"No"| I["Push State on Current Stack"]
    H --> J["Push State on New Stack"]
    I --> K["Load CS:EIP from Gate"]
    J --> K
    K --> L["Clear IF if Interrupt Gate"]
```

Key steps in protected mode interrupt handling:

1. Validate the interrupt vector against IDT limits
2. Fetch the gate descriptor from the IDT
3. Perform privilege checks
4. If necessary, switch to a new stack
5. Save the current execution state
6. Transfer control to the interrupt handler

Sources: [bochs/cpu/exception.cc:284-729](bochs/cpu/exception.cc:284-729)

## Privilege Levels and Protection

The x86 architecture implements a protection mechanism using privilege levels (0-3), with 0 being the most privileged. Bochs enforces these privilege rules during exception handling and control transfers.

```mermaid
flowchart TD
    A["Control Transfer"] --> B{"Destination Privilege Level?"}
    B -->|"DPL < CPL"| C["More Privileged"]
    B -->|"DPL = CPL"| D["Same Privilege"]
    B -->|"DPL > CPL"| E["Less Privileged"]
    C --> F["Stack Switch Required"]
    F --> G["Use TSS Stack Pointer"]
    D --> H["Use Current Stack"]
    E --> I["General Protection Fault"]
    G --> J["Push Old SS:ESP"]
    J --> K["Push EFLAGS, CS, EIP"]
    H --> K
    K --> L["Load New CS:EIP"]
```

When transferring control to a different privilege level, Bochs performs these checks:

1. Verify that the code segment descriptor is valid
2. Check that the destination privilege level (DPL) is appropriate
3. If moving to a more privileged level, switch to the appropriate stack from the TSS
4. Save the current execution state on the stack
5. Load the new code segment and instruction pointer

Sources: [bochs/cpu/exception.cc:433-665](bochs/cpu/exception.cc:433-665), [bochs/cpu/segment_ctrl_pro.cc:29-77](bochs/cpu/segment_ctrl_pro.cc:29-77)

## Task Switching

Task switching is a mechanism for context switching in the x86 architecture. Bochs implements task switching through the `task_switch()` function.

```mermaid
flowchart TD
    A["task_switch()"] --> B["Check TSS Limits"]
    B --> C["Save Current Task State"]
    C --> D["Update Task Register"]
    D --> E["Set TS Flag in CR0"]
    E --> F["Load New Task State"]
    F --> G["Load New Registers"]
    G --> H["Load New Segment Registers"]
    H --> I["Load New CR3 if Needed"]
```

During a task switch, Bochs:

1. Saves the current task state to the current TSS
2. Updates the task register to point to the new TSS
3. Sets the TS flag in CR0
4. Loads the new task state from the new TSS
5. Loads the new register values, including segment registers
6. If paging is enabled, loads the new CR3 value

Sources: [bochs/cpu/tasking.cc:113-567](bochs/cpu/tasking.cc:113-567)

## Control Transfer Instructions

Bochs implements several instructions for control transfer in protected mode, including:

- CALL (near and far)
- JMP (near and far)
- RET (near and far)
- IRET

```mermaid
flowchart TD
    A["Control Transfer Instructions"] --> B["Near Transfers"]
    A --> C["Far Transfers"]
    B --> D["CALL_Jd/CALL_EdR"]
    B --> E["JMP_Jd/JMP_EdR"]
    B --> F["RETnear"]
    C --> G["CALL_Ap/CALL_Mp"]
    C --> H["JMP_Ap/JMP_Mp"]
    C --> I["RETfar"]
    C --> J["IRET"]
    G --> K["call_protected()"]
    H --> L["jump_protected()"]
    I --> M["return_protected()"]
    J --> N["iret_protected()"]
```

### Far Calls and Jumps

Far calls and jumps in protected mode involve:

1. Checking the destination selector and descriptor
2. Verifying privilege levels
3. Handling special cases like call gates
4. Performing the control transfer

Sources: [bochs/cpu/call_far.cc:29-228](bochs/cpu/call_far.cc:29-228), [bochs/cpu/jmp_far.cc:29-63](bochs/cpu/jmp_far.cc:29-63)

### IRET Instruction

The IRET instruction returns from an interrupt or exception handler. In protected mode, it:

1. Restores the saved CS:EIP and EFLAGS
2. If returning to a different privilege level, also restores SS:ESP
3. Performs privilege checks
4. Handles special cases like returning to V8086 mode

Sources: [bochs/cpu/iret.cc:29-196](bochs/cpu/iret.cc:29-196)

## Gate Descriptors

Gate descriptors are special descriptors used for controlled transfers between privilege levels. Bochs supports several types of gates:

- Call gates
- Interrupt gates
- Trap gates
- Task gates

```mermaid
classDiagram
    class Gate_Descriptor {
        +Offset_15_0 : 16 bits
        +Segment_Selector : 16 bits
        +Param_Count : 5 bits
        +Reserved : 3 bits
        +Type : 4 bits
        +DPL : 2 bits
        +Present : 1 bit
        +Offset_31_16 : 16 bits
    }
    
    class Gate_Types {
        <<enumeration>>
        CALL_GATE_286
        CALL_GATE_386
        INTERRUPT_GATE_286
        INTERRUPT_GATE_386
        TRAP_GATE_286
        TRAP_GATE_386
        TASK_GATE
    }
    
    Gate_Descriptor --> Gate_Types
```

### Call Gates

Call gates provide a controlled way to transfer control between different privilege levels. When using a call gate, Bochs:

1. Checks the call gate descriptor
2. Verifies privilege levels
3. Switches stacks if necessary
4. Transfers control to the target code segment

Sources: [bochs/cpu/call_far.cc:230-570](bochs/cpu/call_far.cc:230-570)

### Interrupt and Trap Gates

Interrupt and trap gates are used for interrupt and exception handling. The difference is that interrupt gates clear the IF flag (disabling interrupts), while trap gates do not.

Sources: [bochs/cpu/exception.cc:314-324](bochs/cpu/exception.cc:314-324), [bochs/cpu/exception.cc:717-722](bochs/cpu/exception.cc:717-722)

## Segment Descriptors and Selectors

Segment descriptors and selectors are fundamental to protected mode operation. Bochs implements the descriptor tables (GDT and LDT) and the selector mechanism.

```mermaid
classDiagram
    class Selector {
        +Value : 16 bits
        +Index : 13 bits
        +TI : 1 bit
        +RPL : 2 bits
    }
    
    class Descriptor {
        +Base : 32 bits
        +Limit : 20 bits
        +Type : 4 bits
        +S : 1 bit
        +DPL : 2 bits
        +P : 1 bit
        +AVL : 1 bit
        +DB : 1 bit
        +G : 1 bit
    }
    
    Selector --> Descriptor : references
```

Segment selectors consist of:
- Index (bits 3-15): Identifies the descriptor in the GDT or LDT
- TI (bit 2): Table Indicator (0 = GDT, 1 = LDT)
- RPL (bits 0-1): Requested Privilege Level

Sources: [bochs/cpu/descriptor.h:41-48](bochs/cpu/descriptor.h:41-48), [bochs/cpu/segment_ctrl_pro.cc:275-281](bochs/cpu/segment_ctrl_pro.cc:275-281)

## Segment Loading and Validation

When loading a segment register, Bochs validates the selector and descriptor, checking:

1. Descriptor type (code, data, system)
2. Privilege levels
3. Presence bit
4. Segment limits

```mermaid
flowchart TD
    A["load_seg_reg()"] --> B{"Protected Mode?"}
    B -->|"Yes"| C["Parse Selector"]
    B -->|"No"| D["Real Mode Loading"]
    C --> E["Fetch Descriptor"]
    E --> F{"Segment Type?"}
    F -->|"SS"| G["Check SS Requirements"]
    F -->|"Other"| H["Check General Requirements"]
    G --> I["Check DPL = CPL"]
    G --> J["Check Writable Data Segment"]
    H --> K["Check DPL ≥ CPL for Data/Non-Conforming Code"]
    I --> L["Load Segment Register"]
    J --> L
    K --> L
    D --> L
```

Sources: [bochs/cpu/segment_ctrl_pro.cc:27-209](bochs/cpu/segment_ctrl_pro.cc:27-209)

## Software Interrupts

Software interrupts (INT n, INT3, INTO) are handled differently from hardware exceptions. In protected mode, software interrupts require:

1. The code segment DPL to be less than or equal to the CPL
2. The gate descriptor DPL to be greater than or equal to the CPL

```mermaid
flowchart TD
    A["INT Instruction"] --> B["Check Vector in IDT Limits"]
    B --> C["Fetch Gate Descriptor"]
    C --> D{"Protected Mode?"}
    D -->|"Yes"| E["Check Software INT Privileges"]
    D -->|"No"| F["Real Mode INT"]
    E --> G["Gate DPL ≥ CPL"]
    G --> H["Process Interrupt"]
    F --> H
```

Sources: [bochs/cpu/soft_int.cc:127-196](bochs/cpu/soft_int.cc:127-196)

## V8086 Mode Considerations

When operating in Virtual 8086 mode, Bochs handles interrupts and exceptions with special considerations:

1. If IOPL < 3, most privileged instructions cause a General Protection fault
2. Software interrupts may be redirected through the virtual interrupt flag mechanism
3. IRET to V8086 mode requires special handling

Sources: [bochs/cpu/vm8086.cc:43-196](bochs/cpu/vm8086.cc:43-196)

## EFLAGS Register Management

The EFLAGS register contains important flags that affect exception handling and protected mode operation:

- IF (Interrupt Flag): Controls whether external interrupts are recognized
- TF (Trap Flag): Enables single-step mode
- IOPL (I/O Privilege Level): Controls access to I/O instructions
- NT (Nested Task): Indicates that the current task is nested within another task
- VM (Virtual 8086 Mode): Enables Virtual 8086 mode

```mermaid
classDiagram
    class EFLAGS {
        +CF : Carry Flag
        +PF : Parity Flag
        +AF : Auxiliary Flag
        +ZF : Zero Flag
        +SF : Sign Flag
        +TF : Trap Flag
        +IF : Interrupt Flag
        +DF : Direction Flag
        +OF : Overflow Flag
        +IOPL : I/O Privilege Level
        +NT : Nested Task
        +RF : Resume Flag
        +VM : Virtual 8086 Mode
        +AC : Alignment Check
        +VIF : Virtual Interrupt Flag
        +VIP : Virtual Interrupt Pending
        +ID : ID Flag
    }
```

Bochs implements special handling for EFLAGS modifications, ensuring that protected mode rules are enforced.

Sources: [bochs/cpu/flag_ctrl_pro.cc:32-64](bochs/cpu/flag_ctrl_pro.cc:32-64), [bochs/cpu/flag_ctrl.cc:63-196](bochs/cpu/flag_ctrl.cc:63-196)

## Summary

Bochs implements a comprehensive system for handling exceptions and protected mode operations in accordance with the x86 architecture specifications. The implementation includes:

1. Exception handling for all defined x86 exceptions
2. Protected mode interrupt processing
3. Privilege level transitions
4. Task switching
5. Segment descriptor and selector management
6. Control transfer instructions (CALL, JMP, RET, IRET)
7. Gate descriptors (call gates, interrupt gates, trap gates, task gates)
8. V8086 mode support
9. EFLAGS register management

This system ensures that the Bochs emulator accurately reproduces the behavior of real x86 processors in protected mode, including all the protection mechanisms and privilege checks.

---

# Page: Advanced CPU Features

# Advanced CPU Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/cpu/3dnow.cc](bochs/cpu/3dnow.cc)
- [bochs/cpu/3dnow_rcp.cc](bochs/cpu/3dnow_rcp.cc)
- [bochs/cpu/cpu.cc](bochs/cpu/cpu.cc)
- [bochs/cpu/cpuid.cc](bochs/cpu/cpuid.cc)
- [bochs/cpu/cpuid.h](bochs/cpu/cpuid.h)
- [bochs/cpu/crregs.cc](bochs/cpu/crregs.cc)
- [bochs/cpu/crregs.h](bochs/cpu/crregs.h)
- [bochs/cpu/init.cc](bochs/cpu/init.cc)
- [bochs/cpu/load.cc](bochs/cpu/load.cc)
- [bochs/cpu/mmx.cc](bochs/cpu/mmx.cc)
- [bochs/cpu/msr.cc](bochs/cpu/msr.cc)
- [bochs/cpu/paging.cc](bochs/cpu/paging.cc)
- [bochs/cpu/proc_ctrl.cc](bochs/cpu/proc_ctrl.cc)
- [bochs/cpu/smm.cc](bochs/cpu/smm.cc)
- [bochs/cpu/sse.cc](bochs/cpu/sse.cc)
- [bochs/cpu/sse_move.cc](bochs/cpu/sse_move.cc)
- [bochs/cpu/sse_pfp.cc](bochs/cpu/sse_pfp.cc)
- [bochs/cpu/sse_rcp.cc](bochs/cpu/sse_rcp.cc)
- [bochs/cpu/svm.cc](bochs/cpu/svm.cc)
- [bochs/cpu/svm.h](bochs/cpu/svm.h)
- [bochs/cpu/vmcs.cc](bochs/cpu/vmcs.cc)
- [bochs/cpu/vmexit.cc](bochs/cpu/vmexit.cc)
- [bochs/cpu/vmx.cc](bochs/cpu/vmx.cc)
- [bochs/cpu/vmx.h](bochs/cpu/vmx.h)
- [bochs/cpu/xmm.h](bochs/cpu/xmm.h)
- [bochs/cpu/xsave.cc](bochs/cpu/xsave.cc)

</details>



This page documents the advanced CPU features supported by Bochs, focusing on virtualization extensions (VMX/SVM), SIMD instruction sets (SSE/AVX/AMX), and other modern CPU capabilities. For information about basic CPU functionality, see [CPU Core and Registers](#2.1). For memory management and paging, see [Memory Management and Paging](#2.3).

## Overview of Advanced CPU Features

Bochs emulates a wide range of advanced x86 CPU features beyond the basic instruction set. These features are enabled based on the configured CPU model and can be individually controlled through the CPUID configuration.

```mermaid
flowchart TD
    subgraph "Advanced CPU Features"
        VIRT["Virtualization Extensions
              - VMX (Intel VT-x)
              - SVM (AMD-V)"]
        
        SIMD["SIMD Extensions
              - SSE/SSE2/SSE3/SSSE3
              - SSE4.1/SSE4.2
              - AVX/AVX2/AVX-512
              - AMX"]
        
        OTHER["Other Advanced Features
               - XSAVE/XRSTOR
               - Protection Keys
               - CET (Control-flow Enforcement)
               - SCA Mitigations"]
    end
    
    CPUID["CPUID Subsystem
           - Feature Detection
           - Feature Control"]
    
    CPU_INIT["CPU Initialization
              - Feature Bitmasks
              - MSR Setup"]
    
    CPUID --> VIRT
    CPUID --> SIMD
    CPUID --> OTHER
    
    CPU_INIT --> CPUID
```

Sources:
- [bochs/cpu/cpuid.h:38-99]()
- [bochs/cpu/init.cc:46-226]()
- [bochs/cpu/cpu.cc:356-408]()

## CPU Feature Management

Bochs manages CPU features through a flexible extension mechanism. Each CPU feature is represented by a bit in the `ia_extensions_bitmask` array, allowing features to be individually enabled or disabled.

### Feature Initialization and Detection

During CPU initialization, the appropriate features are enabled based on the selected CPU model. The CPUID subsystem then exposes these features to the emulated software through the CPUID instruction.

```mermaid
flowchart LR
    INIT["CPU Initialization"] --> BITMASK["Set ia_extensions_bitmask"]
    BITMASK --> CPUID_INIT["Initialize CPUID Module"]
    CPUID_INIT --> MSR_INIT["Initialize MSRs"]
    
    GUEST["Guest Software"] --> CPUID_INSTR["CPUID Instruction"]
    CPUID_INSTR --> FEATURE_CHECK["Check Feature Support"]
    FEATURE_CHECK --> REPORT["Report Features to Guest"]
```

Sources:
- [bochs/cpu/init.cc:46-226]()
- [bochs/cpu/cpuid.cc:46-84]()
- [bochs/cpu/proc_ctrl.cc:101-131]()

### Feature Control and Configuration

Features can be added or removed from a CPU model using the `add_remove_cpuid_features` method, which allows for customization of the CPU capabilities.

```cpp
// Example of how features are enabled/disabled
void bx_cpuid_t::enable_cpu_extension(unsigned extension) {
  ia_extensions_bitmask[extension / 32] |= (1 << (extension % 32));
}

void bx_cpuid_t::disable_cpu_extension(unsigned extension) {
  ia_extensions_bitmask[extension / 32] &= ~(1 << (extension % 32));
}
```

Sources:
- [bochs/cpu/cpuid.h:90-99]()
- [bochs/cpu/init.cc:140-173]()

## Virtualization Extensions

Bochs supports both Intel VMX (VT-x) and AMD SVM (AMD-V) virtualization technologies, allowing for hardware-assisted virtualization within the emulated environment.

### Intel VMX (VT-x)

VMX provides hardware support for virtualization, allowing for more efficient execution of virtual machines. Key components include:

```mermaid
flowchart TD
    subgraph "VMX Architecture"
        VMCS["VMCS (Virtual Machine Control Structure)
              - Guest State Area
              - Host State Area
              - VM Execution Control Fields
              - VM Exit Control Fields
              - VM Entry Control Fields"]
        
        VMXON["VMXON Instruction
               - Enter VMX Operation"]
        
        VMXOFF["VMXOFF Instruction
                - Exit VMX Operation"]
        
        VMLAUNCH["VMLAUNCH/VMRESUME
                  - VM Entry"]
        
        VMEXIT["VM Exit
                - Return to VMM"]
    end
    
    VMXON --> VMCS
    VMCS --> VMLAUNCH
    VMLAUNCH --> VMEXIT
    VMEXIT --> VMLAUNCH
    VMEXIT -.-> VMXOFF
```

The VMX implementation in Bochs includes:

1. **VMCS Management**: Handling of the Virtual Machine Control Structure that controls VMX operation
2. **VMX Instructions**: Support for VMX instructions like VMXON, VMXOFF, VMLAUNCH, VMRESUME
3. **VM Exit Handling**: Processing of various VM exit conditions
4. **Extended Page Tables (EPT)**: Support for memory virtualization

Sources:
- [bochs/cpu/vmx.h:23-1155]()
- [bochs/cpu/vmx.cc:32-446]()
- [bochs/cpu/vmexit.cc:32-60]()

### AMD SVM (AMD-V)

SVM is AMD's virtualization technology, providing similar capabilities to Intel's VMX:

```mermaid
flowchart TD
    subgraph "SVM Architecture"
        VMCB["VMCB (Virtual Machine Control Block)
              - Guest State
              - Control Area"]
        
        VMRUN["VMRUN Instruction
               - Enter Guest Mode"]
        
        VMEXIT["#VMEXIT
                - Exit to Host"]
        
        INTERCEPT["Intercept Configuration
                   - Instruction Intercepts
                   - Exception Intercepts"]
    end
    
    VMRUN --> VMCB
    VMCB --> INTERCEPT
    INTERCEPT --> VMEXIT
    VMEXIT --> VMRUN
```

The SVM implementation includes:

1. **VMCB Management**: Handling of the Virtual Machine Control Block
2. **SVM Instructions**: Support for instructions like VMRUN, VMSAVE, VMLOAD
3. **Nested Paging**: Hardware-assisted address translation for guests

Sources:
- [bochs/cpu/svm.h:9-175]()
- [bochs/cpu/svm.cc:29-48]()

## SIMD Extensions

Bochs supports various SIMD (Single Instruction, Multiple Data) instruction set extensions that allow for parallel processing of data.

### SSE (Streaming SIMD Extensions)

SSE and its successors (SSE2, SSE3, SSSE3, SSE4) provide 128-bit registers (XMM0-XMM15) and instructions for parallel floating-point and integer operations.

```mermaid
flowchart TD
    subgraph "SSE Architecture"
        XMM["XMM Registers (128-bit)
             - XMM0 through XMM15"]
        
        MXCSR["MXCSR Control/Status Register
               - Rounding Control
               - Exception Masks"]
        
        INSTR["SSE Instructions
               - Packed/Scalar Operations
               - Data Movement
               - Conversions"]
    end
    
    CPU_STATE["CPU State Management"] --> XMM
    CPU_STATE --> MXCSR
    
    XMM --> INSTR
    MXCSR --> INSTR
```

Key SSE features in Bochs:

1. **XMM Register Emulation**: Support for 128-bit XMM registers
2. **MXCSR Management**: Control and status register for SSE operations
3. **Instruction Support**: Implementation of various SSE instruction sets

Sources:
- [bochs/cpu/sse_move.cc:29-41]()
- [bochs/cpu/sse.cc:1-14]()
- [bochs/cpu/sse_pfp.cc:1-22]()
- [bochs/cpu/xmm.h:1-8]()

### AVX (Advanced Vector Extensions)

AVX extends SSE with 256-bit registers (YMM0-YMM15) and new instructions. AVX-512 further extends this to 512-bit registers (ZMM0-ZMM31).

```mermaid
flowchart TD
    subgraph "AVX Architecture"
        YMM["YMM Registers (256-bit)
             - YMM0 through YMM15
             - Lower 128 bits alias to XMM"]
        
        ZMM["ZMM Registers (512-bit, AVX-512)
             - ZMM0 through ZMM31
             - Lower 256 bits alias to YMM"]
        
        OPMASK["Opmask Registers (AVX-512)
                - k0 through k7"]
        
        INSTR["AVX Instructions
               - VEX/EVEX Prefixed
               - Enhanced Operations"]
    end
    
    XCR0["XCR0 Register
           - Feature Enable Control"]
    
    XCR0 --> YMM
    XCR0 --> ZMM
    XCR0 --> OPMASK
    
    YMM --> INSTR
    ZMM --> INSTR
    OPMASK --> INSTR
```

Bochs implements AVX with:

1. **Extended Register State**: Support for YMM and ZMM registers
2. **XSAVE/XRSTOR**: Extended state save/restore mechanism
3. **VEX/EVEX Encoding**: Support for vector instruction encoding

Sources:
- [bochs/cpu/proc_ctrl.cc:515-556]()
- [bochs/cpu/xsave.cc:37-42]()

### AMX (Advanced Matrix Extensions)

AMX is a newer extension that provides tile-based matrix operations for AI and machine learning workloads.

```mermaid
flowchart TD
    subgraph "AMX Architecture"
        TMUL["Tile Matrix Multiply Unit"]
        TILES["Tile Registers"]
        TILECFG["Tile Configuration Register"]
        
        INSTR["AMX Instructions
               - TILELOAD/TILESTORE
               - TDPBF16PS (Tile Dot Product)"]
    end
    
    XCR0["XCR0 Register
           - XTILECFG/XTILEDATA bits"]
    
    XCR0 --> TILECFG
    XCR0 --> TILES
    
    TILECFG --> TMUL
    TILES --> TMUL
    TMUL --> INSTR
```

Bochs implements AMX with:

1. **Tile Register Emulation**: Support for tile-based operations
2. **AMX Instructions**: Implementation of AMX instruction set
3. **CPUID Support**: Reporting of AMX capabilities

Sources:
- [bochs/cpu/init.cc:214-219]()
- [bochs/cpu/cpuid.cc:272-306]()

## XSAVE Framework

The XSAVE framework provides a mechanism for saving and restoring processor state components beyond the basic register set.

```mermaid
flowchart TD
    subgraph "XSAVE Framework"
        XSAVE_INSTR["XSAVE/XRSTOR Instructions"]
        XSAVEOPT["XSAVEOPT Instruction
                  - Optimized State Saving"]
        XSAVEC["XSAVEC Instruction
                - Compacted State Format"]
        XSAVES["XSAVES/XRSTORS Instructions
                - Supervisor State"]
    end
    
    XCR0["XCR0 Register
           - Feature Component Bits"]
    
    STATE["Processor State Components
            - x87 FPU (bit 0)
            - SSE (bit 1)
            - AVX (bit 2)
            - MPX (bits 3-4)
            - AVX-512 (bits 5-7)
            - PT (bit 8)
            - PKRU (bit 9)
            - CET (bits 11-12)
            - AMX (bits 17-18)"]
    
    XCR0 --> STATE
    STATE --> XSAVE_INSTR
    STATE --> XSAVEOPT
    STATE --> XSAVEC
    STATE --> XSAVES
```

The XSAVE implementation in Bochs includes:

1. **State Component Management**: Handling of various processor state components
2. **XCR0 Register**: Control register for enabling XSAVE features
3. **XSAVE Variants**: Support for XSAVEOPT, XSAVEC, and XSAVES instructions

Sources:
- [bochs/cpu/xsave.cc:37-42]()
- [bochs/cpu/cpuid.cc:206-268]()
- [bochs/cpu/init.cc:210-212]()

## Protection Keys

Protection Keys provide a mechanism for user-space applications to restrict access to memory pages without requiring kernel intervention.

```mermaid
flowchart TD
    subgraph "Protection Keys"
        PKRU["PKRU Register
               - Per-Key Access Rights"]
        
        PKRS["PKRS Register (Supervisor)
               - Supervisor Protection Keys"]
        
        PTE["Page Table Entries
             - 4-bit Protection Key Field"]
        
        INSTR["Protection Key Instructions
               - RDPKRU/WRPKRU
               - RDPKRS/WRPKRS"]
    end
    
    PTE --> ACCESS["Memory Access Check"]
    PKRU --> ACCESS
    PKRS --> ACCESS
    
    INSTR --> PKRU
    INSTR --> PKRS
```

Bochs implements Protection Keys with:

1. **PKRU/PKRS Registers**: Registers controlling access rights
2. **Page Table Integration**: Protection key field in page tables
3. **Access Checking**: Enforcement of protection key restrictions

Sources:
- [bochs/cpu/paging.cc:776-824]()
- [bochs/cpu/init.cc:410-413]()
- [bochs/cpu/msr.cc:136-138]()

## Control-flow Enforcement Technology (CET)

CET provides hardware-enforced protection against control-flow hijacking attacks.

```mermaid
flowchart TD
    subgraph "CET Components"
        IBT["Indirect Branch Tracking
             - ENDBRANCH Instructions
             - Legacy Compatibility"]
        
        SSP["Shadow Stack Protection
             - Shadow Stack Pointer (SSP)
             - Return Address Protection"]
        
        INTR["Interrupt Shadow Stack
              - Protection During Interrupts"]
    end
    
    MSR["CET Control MSRs
          - IA32_U_CET (User Mode)
          - IA32_S_CET (Supervisor Mode)"]
    
    SSP_REGS["Shadow Stack Pointer Registers
              - One per Privilege Level"]
    
    MSR --> IBT
    MSR --> SSP
    SSP --> INTR
    SSP_REGS --> SSP
```

Bochs implements CET with:

1. **Shadow Stack**: Support for shadow stack operations
2. **Indirect Branch Tracking**: Enforcement of ENDBRANCH instructions
3. **CET MSRs**: Control registers for CET features

Sources:
- [bochs/cpu/cpu.cc:306-316]()
- [bochs/cpu/init.cc:350-354]()
- [bochs/cpu/init.cc:515-523]()
- [bochs/cpu/msr.cc:116-125]()

## Side-Channel Attack Mitigations

Bochs includes support for hardware mitigations against side-channel attacks like Spectre and Meltdown.

```mermaid
flowchart TD
    subgraph "SCA Mitigations"
        IBRS["Indirect Branch Restricted Speculation"]
        STIBP["Single Thread Indirect Branch Predictors"]
        SSBD["Speculative Store Bypass Disable"]
        ARCH_CAP["Architecture Capabilities"]
    end
    
    MSR_SPEC_CTRL["MSR_IA32_SPEC_CTRL"]
    MSR_PRED_CMD["MSR_IA32_PRED_CMD"]
    MSR_ARCH_CAP["MSR_IA32_ARCH_CAPABILITIES"]
    
    MSR_SPEC_CTRL --> IBRS
    MSR_SPEC_CTRL --> STIBP
    MSR_SPEC_CTRL --> SSBD
    MSR_PRED_CMD --> IBPB["Indirect Branch Prediction Barrier"]
    MSR_ARCH_CAP --> ARCH_CAP
```

The implementation includes:

1. **Speculation Control MSRs**: Registers to control speculative execution
2. **Architecture Capabilities**: Reporting of hardware mitigation support
3. **CPUID Reporting**: Exposure of mitigation features to software

Sources:
- [bochs/cpu/msr.cc:147-151]()
- [bochs/cpu/init.cc:525-527]()

## Feature Detection and Compatibility

Bochs provides mechanisms for software to detect and use advanced CPU features through the CPUID instruction and MSRs.

```mermaid
flowchart TD
    subgraph "Feature Detection"
        CPUID_BASIC["CPUID Basic Leaves
                     - Vendor ID
                     - Feature Flags"]
        
        CPUID_EXT["CPUID Extended Leaves
                   - Extended Features
                   - Advanced Features"]
        
        CPUID_STRUCT["CPUID Structured Leaves
                      - Feature-Specific Information"]
    end
    
    SOFTWARE["Guest Software"] --> CPUID_INSTR["CPUID Instruction"]
    CPUID_INSTR --> CPUID_BASIC
    CPUID_INSTR --> CPUID_EXT
    CPUID_INSTR --> CPUID_STRUCT
    
    CPUID_BASIC --> FEATURE_USE["Feature Usage"]
    CPUID_EXT --> FEATURE_USE
    CPUID_STRUCT --> FEATURE_USE
```

Key aspects of feature detection:

1. **CPUID Leaves**: Various CPUID leaves for different feature sets
2. **Feature Flags**: Bit flags indicating support for specific features
3. **MSR Access**: Additional feature information through MSRs

Sources:
- [bochs/cpu/cpuid.cc:131-175]()
- [bochs/cpu/proc_ctrl.cc:101-131]()

## Conclusion

Bochs provides comprehensive support for advanced x86 CPU features, allowing for accurate emulation of modern processors. These features are managed through a flexible extension mechanism and exposed to guest software through standard interfaces like CPUID and MSRs.

The implementation of these features enables Bochs to run modern operating systems and applications that rely on advanced CPU capabilities, including virtualization software, SIMD-optimized code, and security-enhanced applications.

---

# Page: BIOS and Boot Process

# BIOS and Boot Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/bios/BIOS-bochs-latest](bochs/bios/BIOS-bochs-latest)
- [bochs/bios/BIOS-bochs-legacy](bochs/bios/BIOS-bochs-legacy)
- [bochs/bios/Makefile.in](bochs/bios/Makefile.in)
- [bochs/bios/acpi-dsdt.dsl](bochs/bios/acpi-dsdt.dsl)
- [bochs/bios/acpi-dsdt.hex](bochs/bios/acpi-dsdt.hex)
- [bochs/bios/apmbios.S](bochs/bios/apmbios.S)
- [bochs/bios/makesym.perl](bochs/bios/makesym.perl)
- [bochs/bios/rombios.c](bochs/bios/rombios.c)
- [bochs/bios/rombios.h](bochs/bios/rombios.h)
- [bochs/bios/rombios32.c](bochs/bios/rombios32.c)
- [bochs/bios/rombios32.ld](bochs/bios/rombios32.ld)
- [bochs/bios/rombios32start.S](bochs/bios/rombios32start.S)
- [bochs/build/batch-build.perl](bochs/build/batch-build.perl)

</details>



This page provides an overview of the BIOS implementation and boot process in the Bochs emulator. It covers how the BIOS initializes the system, loads the operating system, and transitions control to it. For detailed information about BIOS implementation specifics, see [BIOS Implementation](#3.1), and for more details on the boot sequence, see [Boot Process and Initialization](#3.2).

## Overview of the BIOS in Bochs

The Bochs BIOS is a critical component that provides the initial firmware interface between hardware and software. It consists of two main parts:

1. **16-bit Legacy BIOS** - Traditional x86 BIOS code that runs in real mode
2. **32-bit BIOS Extension** - Additional BIOS functionality that runs in protected mode

The BIOS is responsible for initializing hardware, performing the Power-On Self Test (POST), setting up interrupt vectors, and loading the boot loader from a storage device.

```mermaid
flowchart TD
    subgraph "BIOS Components"
        BIOS16["16-bit Legacy BIOS<br/>rombios.c"]
        BIOS32["32-bit BIOS Extension<br/>rombios32.c"]
        ACPI["ACPI Tables<br/>acpi-dsdt.dsl"]
    end
    
    subgraph "Boot Process"
        POST["Power-On Self Test"]
        HWDETECT["Hardware Detection"]
        HWCONFIG["Hardware Configuration"]
        BOOTDEV["Boot Device Selection"]
        BOOTLOAD["Boot Loader Loading"]
        OSBOOT["OS Boot"]
    end
    
    BIOS16 --> POST
    BIOS16 --> HWDETECT
    BIOS16 --> HWCONFIG
    BIOS16 --> BOOTDEV
    BIOS16 --> BOOTLOAD
    
    BIOS32 --> ACPI
    BIOS32 --> HWDETECT
    
    BOOTLOAD --> OSBOOT
```

Sources: [bochs/bios/rombios.c:21-54](), [bochs/bios/rombios32.c:5-21]()

## BIOS Organization and Structure

The Bochs BIOS is organized into several key files:

| File | Description |
|------|-------------|
| rombios.c | Main 16-bit BIOS implementation |
| rombios32.c | 32-bit BIOS extension for advanced features |
| rombios32start.S | Assembly startup code for 32-bit BIOS |
| BIOS-bochs-latest | Combined binary image of 16-bit and 32-bit BIOS |
| BIOS-bochs-legacy | Legacy 16-bit only BIOS binary |
| acpi-dsdt.dsl | ACPI DSDT table definition |

The BIOS image is built using a combination of tools including:
- BCC (Bruce's C Compiler) for 16-bit code
- GCC for 32-bit code
- AS86 for 16-bit assembly

```mermaid
flowchart TD
    subgraph "BIOS Build Process"
        SRC16["16-bit Source<br/>rombios.c"]
        SRC32["32-bit Source<br/>rombios32.c"]
        ASM32["32-bit Assembly<br/>rombios32start.S"]
        ACPI["ACPI Tables<br/>acpi-dsdt.dsl"]
        
        BCC["BCC Compiler"]
        GCC["GCC Compiler"]
        AS86["AS86 Assembler"]
        IASL["IASL Compiler"]
        
        BIN16["rombios16.bin"]
        BIN32["rombios32.bin"]
        ACPIBIN["acpi-dsdt.hex"]
        
        FINAL["BIOS-bochs-latest"]
    end
    
    SRC16 --> BCC
    BCC --> BIN16
    
    SRC32 --> GCC
    ASM32 --> GCC
    ACPI --> IASL
    IASL --> ACPIBIN
    ACPIBIN --> GCC
    
    GCC --> BIN32
    
    BIN16 --> FINAL
    BIN32 --> FINAL
```

Sources: [bochs/bios/Makefile.in:61-118](), [bochs/bios/rombios.c:119-156]()

## BIOS Memory Layout

The BIOS code and data are organized in specific memory regions according to the x86 architecture requirements:

```mermaid
flowchart TD
    subgraph "Memory Layout"
        direction TB
        BIOS["BIOS ROM<br/>0xE0000-0xFFFFF"]
        EBDA["Extended BIOS Data Area<br/>0x9FC00-0x9FFFF"]
        BDA["BIOS Data Area<br/>0x400-0x4FF"]
        IVT["Interrupt Vector Table<br/>0x0-0x3FF"]
        BOOT["Boot Sector<br/>0x7C00-0x7DFF"]
    end
    
    subgraph "BIOS ROM Components"
        direction TB
        BIOS32CODE["32-bit BIOS Code<br/>0xE0000-0xEFFFF"]
        BIOS16CODE["16-bit BIOS Code<br/>0xF0000-0xFFFFF"]
        RESETVEC["Reset Vector<br/>0xFFFF0-0xFFFFF"]
    end
    
    BIOS --> BIOS32CODE
    BIOS --> BIOS16CODE
    BIOS16CODE --> RESETVEC
```

Sources: [bochs/bios/rombios32.ld:6-11](), [bochs/bios/rombios.h:127-144]()

## Boot Process Flow

The boot process in Bochs follows the standard x86 boot sequence:

```mermaid
sequenceDiagram
    participant CPU as "CPU"
    participant BIOS as "BIOS"
    participant HW as "Hardware"
    participant BOOT as "Boot Device"
    participant OS as "Operating System"
    
    Note over CPU,BIOS: System Power On
    
    CPU->>BIOS: Jump to Reset Vector (0xFFFF0)
    BIOS->>BIOS: Initialize CPU and Memory
    BIOS->>HW: Detect Hardware
    BIOS->>HW: Initialize Hardware
    BIOS->>BIOS: Setup Interrupt Vectors
    BIOS->>BIOS: Setup BIOS Data Area
    BIOS->>BIOS: Setup Extended BIOS Data Area
    BIOS->>BOOT: Read Boot Sector (INT 19h)
    BOOT->>BIOS: Return Boot Sector
    BIOS->>OS: Transfer Control to Boot Sector (0x7C00)
    OS->>OS: Boot Process Continues
```

Sources: [bochs/bios/rombios.c:897-926](), [bochs/bios/rombios.c:26-52]()

## Key BIOS Entry Points

The BIOS provides several key entry points that are used during the boot process and by the operating system:

| Entry Point | Address | Description |
|-------------|---------|-------------|
| Reset Vector | 0xFFFF0 | CPU starts execution here on power-on |
| INT 19h | 0xE6F2 | Boot loader service |
| INT 13h | 0xEC59/0xE3FE | Disk services (floppy/hard disk) |
| INT 10h | 0xF065 | Video services |
| INT 16h | 0xE82E | Keyboard services |
| INT 15h | 0xF859 | System services |
| POST Entry | 0xE05B | Power-On Self Test |

Sources: [bochs/bios/rombios.c:24-52]()

## BIOS Initialization Sequence

When the system powers on, the BIOS follows a specific initialization sequence:

1. CPU starts execution at the reset vector (0xFFFF0)
2. BIOS performs basic CPU initialization
3. Memory detection and initialization
4. 32-bit BIOS extension initialization (if available)
5. Hardware detection and initialization
6. Setup interrupt vectors and BIOS data areas
7. Initialize key hardware components:
   - DMA controllers
   - PIC (Programmable Interrupt Controller)
   - PIT (Programmable Interval Timer)
   - CMOS/RTC (Real-Time Clock)
   - Keyboard controller
   - Video adapter
   - Storage controllers
8. Display BIOS information
9. Boot device selection
10. Load boot sector via INT 19h

```mermaid
flowchart TD
    RESET["Reset Vector<br/>0xFFFF0"] --> CPUINIT["CPU Initialization"]
    CPUINIT --> MEMINIT["Memory Detection<br/>and Initialization"]
    MEMINIT --> BIOS32INIT["32-bit BIOS Extension<br/>Initialization"]
    BIOS32INIT --> HWDETECT["Hardware Detection"]
    HWDETECT --> INTSETUP["Setup Interrupt Vectors"]
    INTSETUP --> BDASETUP["Setup BIOS Data Areas"]
    BDASETUP --> HWINIT["Hardware Initialization"]
    
    subgraph "Hardware Initialization"
        DMAINIT["DMA Controllers"]
        PICINIT["PIC"]
        PITINIT["PIT"]
        RTCINIT["CMOS/RTC"]
        KBDINIT["Keyboard"]
        VIDEOINIT["Video"]
        DISKINIT["Storage Controllers"]
    end
    
    HWINIT --> DMAINIT
    HWINIT --> PICINIT
    HWINIT --> PITINIT
    HWINIT --> RTCINIT
    HWINIT --> KBDINIT
    HWINIT --> VIDEOINIT
    HWINIT --> DISKINIT
    
    HWINIT --> BIOSINFO["Display BIOS Information"]
    BIOSINFO --> BOOTSEL["Boot Device Selection"]
    BOOTSEL --> INT19["INT 19h - Load Boot Sector"]
    INT19 --> BOOTSEC["Transfer Control to Boot Sector"]
```

Sources: [bochs/bios/rombios.c:897-926](), [bochs/bios/rombios32.c:1005-1100]()

## Boot Device Selection

The BIOS supports booting from various devices:

1. Floppy disk
2. Hard disk
3. CD-ROM (via El Torito extension)
4. Network (PXE)

The boot device selection is controlled by the CMOS settings and can be configured through the Bochs configuration file. The BIOS checks each device in the configured order until it finds a bootable device.

```mermaid
flowchart TD
    INT19["INT 19h<br/>Boot Loader Service"] --> BOOTORDER["Check Boot Order"]
    
    BOOTORDER --> TRYFLOPPY["Try Floppy Disk"]
    TRYFLOPPY -->|Bootable| LOADFLOPPY["Load Floppy Boot Sector"]
    TRYFLOPPY -->|Not Bootable| TRYHARDDISK["Try Hard Disk"]
    
    TRYHARDDISK -->|Bootable| LOADHARDDISK["Load Hard Disk Boot Sector"]
    TRYHARDDISK -->|Not Bootable| TRYCDROM["Try CD-ROM"]
    
    TRYCDROM -->|Bootable| LOADELTORITO["Load El Torito Boot Image"]
    TRYCDROM -->|Not Bootable| TRYNETWORK["Try Network Boot"]
    
    TRYNETWORK -->|Bootable| LOADPXE["Load PXE Boot Image"]
    TRYNETWORK -->|Not Bootable| BOOTFAIL["Boot Failure"]
    
    LOADFLOPPY --> TRANSFER["Transfer Control to Boot Code"]
    LOADHARDDISK --> TRANSFER
    LOADELTORITO --> TRANSFER
    LOADPXE --> TRANSFER
    
    BOOTFAIL --> DISPLAYERROR["Display Boot Error"]
```

Sources: [bochs/bios/rombios.c:897-926](), [bochs/bios/rombios.c:64-115]()

## El Torito CD-ROM Boot Support

Bochs BIOS includes support for booting from CD-ROM using the El Torito specification:

```mermaid
flowchart TD
    CDBOOT["CD-ROM Boot<br/>cdrom_boot()"] --> CHECKCD["Check for ATAPI CD-ROM"]
    CHECKCD -->|Not Found| CDFAIL["CD Boot Failure"]
    CHECKCD -->|Found| READBOOT["Read Boot Record"]
    
    READBOOT --> CHECKELTORITO["Check El Torito Signature"]
    CHECKELTORITO -->|Invalid| CDFAIL
    CHECKELTORITO -->|Valid| READCATALOG["Read Boot Catalog"]
    
    READCATALOG --> CHECKBOOTABLE["Check Bootable Flag"]
    CHECKBOOTABLE -->|Not Set| CDFAIL
    CHECKBOOTABLE -->|Set| READBOOTIMAGE["Read Boot Image"]
    
    READBOOTIMAGE --> EMULATIONTYPE["Check Emulation Type"]
    
    EMULATIONTYPE -->|Floppy| EMULATEFLOPPY["Emulate Floppy"]
    EMULATIONTYPE -->|Hard Disk| EMULATEHARDDISK["Emulate Hard Disk"]
    EMULATIONTYPE -->|No Emulation| NOEMULATION["No Emulation"]
    
    EMULATEFLOPPY --> TRANSFER["Transfer Control to Boot Image"]
    EMULATEHARDDISK --> TRANSFER
    NOEMULATION --> TRANSFER
```

Sources: [bochs/bios/rombios.c:64-115](), [bochs/bios/rombios.c:951-952]()

## BIOS Data Structures

The BIOS uses several key data structures to manage system configuration and state:

### BIOS Data Area (BDA)

Located at memory address 0x400, the BDA contains information about hardware configuration and system state.

```c
typedef struct {
  unsigned char filler1[0x400];
  unsigned char filler2[0x6c];
  Bit16u ticks_low;
  Bit16u ticks_high;
  Bit8u  midnight_flag;
} bios_data_t;
```

### Extended BIOS Data Area (EBDA)

Located at memory address 0x9FC00, the EBDA contains additional configuration data for advanced features.

```c
typedef struct {
  Bit8u size;
  unsigned char filler0[0x21];
  Bit16u mouse_driver_offset;
  Bit16u mouse_driver_seg;
  Bit8u mouse_flag1;
  Bit8u mouse_flag2;
  Bit8u mouse_data[0x08];
  unsigned char filler1[0x0D];

  // FDPT - Can be split into data members if needed
  unsigned char fdpt0[0x10];
  unsigned char fdpt1[0x10];

  unsigned char filler2[0xC4];

  // ATA Driver data
  ata_t   ata;

  // El Torito Emulation data
  cdemu_t cdemu;
} ebda_data_t;
```

Sources: [bochs/bios/rombios.c:605-732](), [bochs/bios/rombios.h:127-144]()

## BIOS Interrupt Services

The BIOS provides various services through software interrupts:

| Interrupt | Description | Key Functions |
|-----------|-------------|--------------|
| INT 10h | Video Services | Set video mode, write characters, get cursor position |
| INT 11h | Equipment List | Get equipment configuration |
| INT 12h | Memory Size | Get conventional memory size |
| INT 13h | Disk Services | Read/write sectors, get disk parameters |
| INT 14h | Serial Services | Initialize port, send/receive data |
| INT 15h | System Services | Memory size, device configuration, power management |
| INT 16h | Keyboard Services | Read keystrokes, get keyboard status |
| INT 17h | Printer Services | Print character, get printer status |
| INT 19h | Boot Loader | Load operating system |
| INT 1Ah | Time Services | Get/set time, get ticks since midnight |

Each interrupt service is implemented as a function in the BIOS code:

```mermaid
flowchart TD
    subgraph "BIOS Interrupt Handlers"
        INT10["int10_function()<br/>Video Services"]
        INT13HD["int13_harddisk()<br/>Hard Disk Services"]
        INT13FD["int13_diskette_function()<br/>Floppy Services"]
        INT13CD["int13_cdrom()<br/>CD-ROM Services"]
        INT15["int15_function()<br/>System Services"]
        INT16["int16_function()<br/>Keyboard Services"]
        INT19["int19_function()<br/>Boot Loader"]
        INT1A["int1a_function()<br/>Time Services"]
    end
    
    subgraph "Interrupt Vector Table"
        IVT10["INT 10h Vector"]
        IVT13["INT 13h Vector"]
        IVT15["INT 15h Vector"]
        IVT16["INT 16h Vector"]
        IVT19["INT 19h Vector"]
        IVT1A["INT 1Ah Vector"]
    end
    
    IVT10 --> INT10
    IVT13 --> INT13HD
    IVT13 --> INT13FD
    IVT13 --> INT13CD
    IVT15 --> INT15
    IVT16 --> INT16
    IVT19 --> INT19
    IVT1A --> INT1A
```

Sources: [bochs/bios/rombios.c:887-900](), [bochs/bios/rombios.c:24-52]()

## 32-bit BIOS Extension

The 32-bit BIOS extension provides advanced functionality that is difficult to implement in 16-bit code:

1. ACPI table generation
2. PCI configuration
3. Memory mapping (MTRR setup)
4. SMP (multiprocessor) initialization
5. Advanced power management

The 32-bit BIOS is loaded at address 0xE0000 and is executed before the traditional 16-bit BIOS code.

```mermaid
flowchart TD
    ENTRY["_start<br/>32-bit Entry Point"] --> CLEARBSS["Clear BSS Section"]
    CLEARBSS --> COPYDATA["Copy Data Section"]
    COPYDATA --> INIT["rombios32_init()"]
    
    INIT --> CPUPROBE["cpu_probe()<br/>Detect CPU Features"]
    CPUPROBE --> MTRR["setup_mtrr()<br/>Setup Memory Mapping"]
    MTRR --> ACPI["acpi_bios_init()<br/>Initialize ACPI Tables"]
    ACPI --> MPINIT["mptable_init()<br/>Initialize MP Tables"]
    MPINIT --> SMMINIT["smm_init()<br/>Initialize SMM"]
    SMMINIT --> PCIINIT["pci_bios_init()<br/>Initialize PCI BIOS"]
    PCIINIT --> RETURN["Return to 16-bit BIOS"]
```

Sources: [bochs/bios/rombios32.c:32-47](), [bochs/bios/rombios32.c:1005-1100]()

## ACPI Support

The Bochs BIOS includes ACPI (Advanced Configuration and Power Interface) support through tables generated by the 32-bit BIOS extension:

1. RSDP (Root System Description Pointer)
2. RSDT (Root System Description Table)
3. FACP (Fixed ACPI Description Table)
4. DSDT (Differentiated System Description Table)
5. MADT (Multiple APIC Description Table)
6. HPET (High Precision Event Timer) Table

The DSDT is defined in ASL (ACPI Source Language) in the file `acpi-dsdt.dsl` and compiled into AML (ACPI Machine Language) during the build process.

```mermaid
flowchart TD
    ACPIINIT["acpi_bios_init()"] --> ALLOCMEM["Allocate Memory for Tables"]
    ALLOCMEM --> BUILDRSDP["Build RSDP"]
    BUILDRSDP --> BUILDRSDT["Build RSDT"]
    BUILDRSDT --> BUILDFACP["Build FACP"]
    BUILDFACP --> BUILDDSDT["Include DSDT"]
    BUILDDSDT --> BUILDMADT["Build MADT"]
    BUILDMADT --> BUILDHPET["Build HPET"]
    
    subgraph "ACPI Tables"
        RSDP["RSDP<br/>Root System Description Pointer"]
        RSDT["RSDT<br/>Root System Description Table"]
        FACP["FACP<br/>Fixed ACPI Description Table"]
        DSDT["DSDT<br/>Differentiated System Description Table"]
        MADT["MADT<br/>Multiple APIC Description Table"]
        HPET["HPET<br/>High Precision Event Timer Table"]
    end
    
    BUILDRSDP --> RSDP
    BUILDRSDT --> RSDT
    BUILDFACP --> FACP
    BUILDDSDT --> DSDT
    BUILDMADT --> MADT
    BUILDHPET --> HPET
    
    RSDP -->|Points to| RSDT
    RSDT -->|Contains pointers to| FACP
    RSDT -->|Contains pointers to| MADT
    RSDT -->|Contains pointers to| HPET
    FACP -->|Points to| DSDT
```

Sources: [bochs/bios/acpi-dsdt.dsl:1-18](), [bochs/bios/rombios32.c:1005-1100]()

## Multiprocessor Support

The Bochs BIOS includes support for multiprocessor systems through:

1. MP tables generation
2. AP (Application Processor) initialization
3. APIC (Advanced Programmable Interrupt Controller) setup

```mermaid
flowchart TD
    MPINIT["mptable_init()"] --> BUILDMPFP["Build MP Floating Pointer"]
    BUILDMPFP --> BUILDMPC["Build MP Configuration Table"]
    BUILDMPC --> BUILDPROC["Build Processor Entries"]
    BUILDPROC --> BUILDBUS["Build Bus Entries"]
    BUILDBUS --> BUILDIOAPIC["Build I/O APIC Entries"]
    BUILDIOAPIC --> BUILDINT["Build Interrupt Entries"]
    
    SMPINIT["smp_init()"] --> WAKEAP["Wake Application Processors"]
    WAKEAP --> SETUPMSR["Setup MSRs for APs"]
    SETUPMSR --> WAITINIT["Wait for AP Initialization"]
```

Sources: [bochs/bios/rombios32start.S:50-80](), [bochs/bios/rombios32.c:1005-1100]()

## Conclusion

The Bochs BIOS provides a complete implementation of the standard PC BIOS functionality, allowing the emulator to boot various operating systems. The combination of 16-bit legacy BIOS code and 32-bit BIOS extensions enables support for modern features like ACPI and multiprocessor systems while maintaining compatibility with traditional BIOS interfaces.

The boot process follows the standard x86 sequence, starting with the CPU executing code at the reset vector, performing hardware initialization, and ultimately loading the operating system boot loader from a selected boot device.

---

# Page: BIOS Implementation

# BIOS Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/bios/BIOS-bochs-latest](bochs/bios/BIOS-bochs-latest)
- [bochs/bios/BIOS-bochs-legacy](bochs/bios/BIOS-bochs-legacy)
- [bochs/bios/Makefile.in](bochs/bios/Makefile.in)
- [bochs/bios/acpi-dsdt.dsl](bochs/bios/acpi-dsdt.dsl)
- [bochs/bios/acpi-dsdt.hex](bochs/bios/acpi-dsdt.hex)
- [bochs/bios/apmbios.S](bochs/bios/apmbios.S)
- [bochs/bios/makesym.perl](bochs/bios/makesym.perl)
- [bochs/bios/rombios.c](bochs/bios/rombios.c)
- [bochs/bios/rombios.h](bochs/bios/rombios.h)
- [bochs/bios/rombios32.c](bochs/bios/rombios32.c)
- [bochs/bios/rombios32.ld](bochs/bios/rombios32.ld)
- [bochs/bios/rombios32start.S](bochs/bios/rombios32start.S)
- [bochs/build/batch-build.perl](bochs/build/batch-build.perl)

</details>



This page documents the BIOS implementation in Bochs, focusing on the structure and functionality of the BIOS ROM code. The BIOS (Basic Input/Output System) provides the initial firmware that runs when the emulated system boots, initializing hardware and providing services to the operating system through software interrupts.

For information about the boot process and system initialization, see [Boot Process and Initialization](#3.2).

## Overview

The Bochs BIOS is a critical component that emulates the firmware found in real PC systems. It consists of two main parts:

1. **16-bit Legacy BIOS** - Traditional BIOS code that runs in real mode
2. **32-bit BIOS Extension** - Additional code for modern features like ACPI, SMP, and memory management

```mermaid
graph TB
    subgraph "BIOS Architecture"
        BOOT["System Boot Entry Point<br/>0xFFFF0"]
        ROM16["16-bit Legacy BIOS<br/>rombios.c"]
        ROM32["32-bit BIOS Extension<br/>rombios32.c"]
        INT["Interrupt Handlers<br/>INT 10h, 13h, etc."]
        ACPI["ACPI Tables<br/>acpi-dsdt.dsl"]
        
        BOOT --> ROM16
        ROM16 --> INT
        ROM16 --> ROM32
        ROM32 --> ACPI
    end
```

Sources: [bochs/bios/rombios.c:21-54](), [bochs/bios/rombios32.c:5-21]()

## BIOS File Structure

The Bochs BIOS is composed of several key files:

| File | Description |
|------|-------------|
| rombios.c | Main 16-bit BIOS implementation with interrupt handlers |
| rombios32.c | 32-bit BIOS extension for modern features |
| rombios32start.S | Assembly startup code for 32-bit BIOS |
| acpi-dsdt.dsl | ACPI DSDT (Differentiated System Description Table) |
| apmbios.S | Advanced Power Management BIOS implementation |

The build process combines these files to create the final BIOS ROM images:

```mermaid
flowchart TD
    subgraph "BIOS Build Process"
        ROMBIOS["rombios.c<br/>Main BIOS Source"]
        APM["apmbios.S<br/>APM BIOS"]
        ROMBIOS32["rombios32.c<br/>32-bit Extension"]
        ROMBIOS32S["rombios32start.S<br/>32-bit Startup"]
        ACPI["acpi-dsdt.dsl<br/>ACPI Tables"]
        
        ROMBIOS --> BCC["BCC Compiler"]
        APM --> BCC
        BCC --> AS86["AS86 Assembler"]
        AS86 --> ROM16["rombios16.bin<br/>16-bit BIOS Image"]
        
        ROMBIOS32 --> GCC["GCC Compiler"]
        ROMBIOS32S --> GCC
        ACPI --> IASL["IASL Compiler"]
        IASL --> ACPIHEX["acpi-dsdt.hex"]
        ACPIHEX --> GCC
        
        GCC --> LD["Linker"]
        LD --> ROM32["rombios32.bin<br/>32-bit BIOS Image"]
        
        ROM16 --> BIOSSUMS["biossums<br/>Checksum Utility"]
        ROM32 --> BIOSSUMS
        
        BIOSSUMS --> FINAL["BIOS-bochs-latest<br/>Final BIOS Image"]
    end
```

Sources: [bochs/bios/Makefile.in:75-118]()

## Memory Layout

The BIOS code is mapped to specific memory regions in the emulated system:

```mermaid
graph TD
    subgraph "BIOS Memory Layout"
        direction TB
        
        subgraph "Low Memory"
            IVT["Interrupt Vector Table<br/>0x00000-0x003FF"]
            BDA["BIOS Data Area<br/>0x00400-0x004FF"]
            EBDA["Extended BIOS Data Area<br/>0x9FC00-0x9FFFF"]
            IPL["IPL Boot Table<br/>0x9FF00-0x9FFFF"]
        end
        
        subgraph "ROM Area"
            OPTION["Option ROMs<br/>0xC0000-0xEFFFF"]
            ROM32["32-bit BIOS<br/>0xE0000-0xEFFFF"]
            ROM16["16-bit BIOS<br/>0xF0000-0xFFFFF"]
            RESET["Reset Vector<br/>0xFFFF0-0xFFFFF"]
        end
        
        IVT --> BDA
        BDA --> EBDA
        EBDA --> IPL
        OPTION --> ROM32
        ROM32 --> ROM16
        ROM16 --> RESET
    end
```

Sources: [bochs/bios/rombios.h:127-140](), [bochs/bios/rombios32.ld:6-11]()

## 16-bit BIOS Implementation

The 16-bit BIOS provides the core functionality through a set of interrupt handlers and service routines.

### Entry Points

The BIOS defines several key entry points:

```mermaid
graph LR
    subgraph "BIOS Entry Points"
        RESET["Reset Vector<br/>0xFFFF0"]
        POST["POST Entry<br/>0xE05B"]
        INT10["Video Services<br/>INT 10h"]
        INT13["Disk Services<br/>INT 13h"]
        INT15["System Services<br/>INT 15h"]
        INT16["Keyboard Services<br/>INT 16h"]
        INT19["Boot Services<br/>INT 19h"]
    end
    
    RESET --> POST
    POST --> INT10
    POST --> INT13
    POST --> INT15
    POST --> INT16
    POST --> INT19
```

Sources: [bochs/bios/rombios.c:24-54]()

### Interrupt Handlers

The BIOS implements various interrupt handlers to provide services to the operating system:

| Interrupt | Function | Description |
|-----------|----------|-------------|
| INT 10h | Video Services | Text and graphics display functions |
| INT 13h | Disk Services | Disk read/write and drive parameter functions |
| INT 14h | Serial Services | Serial port communications |
| INT 15h | System Services | Memory size, device configuration, power management |
| INT 16h | Keyboard Services | Keyboard input and status |
| INT 17h | Printer Services | Printer output and status |
| INT 19h | Boot Services | Bootstrap loader |
| INT 1Ah | Time Services | Real-time clock functions |

Sources: [bochs/bios/rombios.c:887-901]()

### Data Structures

The BIOS uses several key data structures to manage system state:

```c
// BIOS Data Area structure
typedef struct {
  unsigned char filler1[0x400];
  unsigned char filler2[0x6c];
  Bit16u ticks_low;
  Bit16u ticks_high;
  Bit8u  midnight_flag;
} bios_data_t;

// Extended BIOS Data Area structure
typedef struct {
  Bit8u size;
  unsigned char filler0[0x21];
  Bit16u mouse_driver_offset;
  Bit16u mouse_driver_seg;
  Bit8u mouse_flag1;
  Bit8u mouse_flag2;
  Bit8u mouse_data[0x08];
  // ... more fields ...
  ata_t ata;  // ATA driver data
  cdemu_t cdemu;  // CD emulation data
} ebda_data_t;
```

Sources: [bochs/bios/rombios.c:605-731]()

## 32-bit BIOS Extension

The 32-bit BIOS extension provides support for modern features like ACPI, SMP, and advanced memory management.

### Initialization

The 32-bit BIOS is initialized from the 16-bit BIOS and starts with the following sequence:

```mermaid
flowchart TD
    START["_start<br/>Entry Point"] --> CLEAR["Clear BSS Section"]
    CLEAR --> COPY["Copy Data Section"]
    COPY --> INIT["rombios32_init<br/>Main Initialization"]
    INIT --> CPU["CPU Detection<br/>cpu_probe()"]
    CPU --> MTRR["MTRR Setup<br/>setup_mtrr()"]
    MTRR --> ACPI["ACPI Tables<br/>acpi_bios_init()"]
    ACPI --> SMP["SMP Configuration<br/>smp_init()"]
    SMP --> PCI["PCI BIOS<br/>pci_bios_init()"]
```

Sources: [bochs/bios/rombios32start.S:32-47](), [bochs/bios/rombios32.c:468-476]()

### ACPI Implementation

The ACPI (Advanced Configuration and Power Interface) implementation includes:

1. RSDP (Root System Description Pointer)
2. RSDT (Root System Description Table)
3. FADT (Fixed ACPI Description Table)
4. DSDT (Differentiated System Description Table)

The DSDT is defined in the `acpi-dsdt.dsl` file and compiled to AML (ACPI Machine Language) code.

Sources: [bochs/bios/acpi-dsdt.dsl:19-26](), [bochs/bios/rombios32.c:1000-1100]()

### SMP Support

The 32-bit BIOS provides SMP (Symmetric Multi-Processing) support through:

1. MP Floating Pointer Structure
2. MP Configuration Table
3. AP (Application Processor) boot code

```mermaid
flowchart TD
    subgraph "SMP Initialization"
        MPINIT["smp_init()"] --> MPFP["Create MP Floating Pointer"]
        MPFP --> MPTABLE["Build MP Configuration Table"]
        MPTABLE --> APBOOT["Setup AP Boot Code"]
        APBOOT --> WAKEUP["Wake Up APs"]
    end
```

Sources: [bochs/bios/rombios32start.S:50-80](), [bochs/bios/rombios32.c:1200-1300]()

## BIOS Services Implementation

### Disk Services (INT 13h)

The INT 13h handler provides disk access services including:

1. Read/write sectors
2. Get drive parameters
3. Drive reset and status
4. Extended disk functions

For ATA/ATAPI devices, the BIOS includes a comprehensive driver with support for:

```mermaid
graph TD
    subgraph "INT 13h Disk Services"
        INT13["int13_handler"] --> DISPATCH["Function Dispatcher"]
        DISPATCH --> HD["Hard Disk<br/>int13_harddisk()"]
        DISPATCH --> FD["Floppy Disk<br/>int13_diskette_function()"]
        DISPATCH --> CD["CD-ROM<br/>int13_cdrom()"]
        DISPATCH --> ELTORITO["El Torito Boot<br/>int13_eltorito()"]
        
        HD --> ATA["ATA Driver<br/>ata_cmd_data_io()"]
        CD --> ATAPI["ATAPI Driver<br/>atapi_cmd_packet()"]
    end
```

Sources: [bochs/bios/rombios.c:888-892](), [bochs/bios/rombios.c:930-942]()

### Video Services (INT 10h)

The INT 10h handler provides video services including:

1. Set video mode
2. Set/read cursor position
3. Write character/string
4. Read/write pixel
5. Scroll screen

Sources: [bochs/bios/rombios.c:40-42]()

### System Services (INT 15h)

The INT 15h handler provides system services including:

1. Memory size reporting
2. A20 gate control
3. Advanced Power Management (APM)
4. Mouse and device configuration
5. Extended memory access

The APM functionality is implemented in `apmbios.S` with support for:

1. Power state management
2. System standby/suspend
3. Power status reporting

Sources: [bochs/bios/rombios.c:894](), [bochs/bios/apmbios.S:1-20]()

## Boot Process

The BIOS boot process follows these steps:

```mermaid
sequenceDiagram
    participant CPU as "CPU"
    participant BIOS as "BIOS ROM"
    participant POST as "POST Routine"
    participant INT19 as "INT 19h Boot"
    participant MBR as "MBR/Boot Sector"
    
    CPU->>BIOS: Reset Vector (0xFFFF0)
    BIOS->>POST: Initialize Hardware
    POST->>POST: Detect Memory
    POST->>POST: Initialize Devices
    POST->>INT19: Call INT 19h
    INT19->>INT19: Scan Boot Devices
    INT19->>MBR: Load Boot Sector
    MBR->>MBR: Execute Boot Code
```

For more details on the boot process, see [Boot Process and Initialization](#3.2).

Sources: [bochs/bios/rombios.c:897]()

## El Torito CD-ROM Boot Support

The BIOS includes support for El Torito CD-ROM booting with the following features:

1. Boot catalog parsing
2. Emulation modes (floppy, hard disk)
3. No-emulation mode
4. Multiple boot image support

```mermaid
flowchart TD
    subgraph "El Torito Boot Process"
        CDBOOT["cdrom_boot()"] --> DETECT["Detect ATAPI CD-ROM"]
        DETECT --> READBOOT["Read Boot Record"]
        READBOOT --> CATALOG["Parse Boot Catalog"]
        CATALOG --> EMULATION["Setup Emulation Mode"]
        EMULATION --> LOADIMG["Load Boot Image"]
        LOADIMG --> INT19["Return to INT 19h"]
    end
```

Sources: [bochs/bios/rombios.c:64-115](), [bochs/bios/rombios.c:951-952]()

## BIOS Configuration and Customization

The BIOS can be customized through several mechanisms:

1. Compile-time options in `rombios.h`
2. CMOS settings accessed through port 0x70/0x71
3. BIOS build date configuration

Key configuration options include:

```c
// From rombios.h
#define BX_ROMBIOS32     1       // Enable 32-bit BIOS extension
#define BX_USE_PS2_MOUSE 1       // Enable PS/2 mouse support
#define BX_SUPPORT_FLOPPY 1      // Enable floppy disk support
#define BX_PCIBIOS       1       // Enable PCI BIOS support
#define BX_APM           1       // Enable APM support
#define BX_PNPBIOS       1       // Enable PnP BIOS support
#define BX_USE_ATADRV    1       // Enable ATA/ATAPI driver
#define BX_ELTORITO_BOOT 1       // Enable El Torito boot
```

Sources: [bochs/bios/rombios.h:24-110](), [bochs/bios/Makefile.in:50-51]()

## Conclusion

The Bochs BIOS implementation provides a comprehensive emulation of PC BIOS functionality, supporting both legacy 16-bit real mode operation and modern 32-bit features. It includes support for all standard BIOS services through interrupt handlers, as well as advanced features like ACPI, SMP, and El Torito CD-ROM booting.

The modular design with separate 16-bit and 32-bit components allows for compatibility with legacy software while still providing modern capabilities needed by contemporary operating systems.

---

# Page: Boot Process and Initialization

# Boot Process and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/.bochsrc](bochs/.bochsrc)
- [bochs/CHANGES](bochs/CHANGES)
- [bochs/PARAM_TREE.txt](bochs/PARAM_TREE.txt)
- [bochs/bios/BIOS-bochs-latest](bochs/bios/BIOS-bochs-latest)
- [bochs/bios/BIOS-bochs-legacy](bochs/bios/BIOS-bochs-legacy)
- [bochs/bios/Makefile.in](bochs/bios/Makefile.in)
- [bochs/bios/acpi-dsdt.dsl](bochs/bios/acpi-dsdt.dsl)
- [bochs/bios/acpi-dsdt.hex](bochs/bios/acpi-dsdt.hex)
- [bochs/bios/apmbios.S](bochs/bios/apmbios.S)
- [bochs/bios/makesym.perl](bochs/bios/makesym.perl)
- [bochs/bios/rombios.c](bochs/bios/rombios.c)
- [bochs/bios/rombios.h](bochs/bios/rombios.h)
- [bochs/bios/rombios32.c](bochs/bios/rombios32.c)
- [bochs/bios/rombios32.ld](bochs/bios/rombios32.ld)
- [bochs/bios/rombios32start.S](bochs/bios/rombios32start.S)
- [bochs/bochs.h](bochs/bochs.h)
- [bochs/build/batch-build.perl](bochs/build/batch-build.perl)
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



This page describes the boot process and initialization sequence in Bochs, from the initial power-on state to the point where control is transferred to an operating system. It covers the BIOS initialization sequence, memory setup, hardware detection, and boot device selection. For information about the BIOS implementation itself, see [BIOS Implementation](#3.1).

## Overview of the Boot Process

The Bochs boot process follows the standard x86 architecture boot sequence, with emulator-specific enhancements. When the emulated machine is powered on, execution begins with the 32-bit portion of the BIOS (`rombios32.c`) before transitioning to the 16-bit legacy BIOS code that ultimately passes control to the boot loader.

### Boot Sequence Diagram

```mermaid
flowchart TD
    subgraph "Initial_Boot"
        PowerOn["Power-On"] --> ResetVector["CPU starts execution at Reset Vector\n(0xFFFFFFF0)"]
        ResetVector --> Rombios32["32-bit BIOS Initialization\n(_start in rombios32start.S)"]
    end
    
    subgraph "Hardware_Init"
        Rombios32 --> Rombios32Init["rombios32_init()\nMain 32-bit initialization"]
        Rombios32Init --> CPUDetect["cpu_probe()\n- Model identification\n- Feature detection"]
        CPUDetect --> MemSetup["setup_mtrr()\n- RAM detection\n- EBDA allocation\n- Memory caching config"]
        MemSetup --> ACPITables["acpi_bios_init()\n- Create RSDT, FACP, DSDT tables"]
        ACPITables --> PICInit["setup_pir_table()\nPIC Initialization"]
        PICInit --> DeviceInit["init_bios_area()\n- PCI bus\n- IDE controllers\n- Video adapter\n- Input devices"]
    end
    
    subgraph "POST"
        DeviceInit --> POST["POST Entry Point (0xe05b)\n- Memory test\n- Hardware check"]
        POST --> BIOSServices["init_boot_vectors()\n- INT handlers\n- Equipment check"]
    end
    
    subgraph "Boot_Selection"
        BIOSServices --> BootSequence["int19_function()\nBoot Sequence Setup"]
        BootSequence --> INT19h["INT 19h Boot Load"]
        INT19h --> BootDevice{"Bootable\nDevice?"}
        BootDevice -->|"Yes"| LoadBootSector["int13_harddisk()/int13_diskette_function()\nLoad Boot Sector into 0x7C00"]
        BootDevice -->|"No"| BootFailure["Boot Failure\nDisplay error message"]
        LoadBootSector --> TransferControl["Transfer Control\nto Boot Sector\n(JMP 0:7C00)"]
    end
    
    TransferControl --> OS["Operating System Boot Loader"]
```

Sources: [bochs/bios/rombios32.c:1092-1217](), [bochs/bios/rombios32start.S:32-47](), [bochs/bios/rombios.c:6696-6800](), [bochs/bios/rombios.c:9350-9450]()

## 32-bit BIOS Initialization

When Bochs starts, execution begins with the 32-bit BIOS code at address 0xE0000. This handles essential hardware initialization that's easier to perform with 32-bit code:

```mermaid
flowchart TD
    Start["Entry at 0xE0000\n_start in rombios32start.S"] --> ClearBSS["clear_bss()\nClear BSS Section"]
    ClearBSS --> CopyData["copy_data()\nCopy Data Section"]
    CopyData --> Init32["rombios32_init()\nMain 32-bit initialization"]
    
    Init32 --> CPUProbe["cpu_probe()\nIdentify CPU features"]
    CPUProbe --> UUIDProbe["uuid_probe()\nGet system UUID"]
    UUIDProbe --> MTRRSetup["setup_mtrr()\nConfigure memory caching"]
    MTRRSetup --> SMPInit["smp_init()\nInitialize multiple CPUs"]
    SMPInit --> ACPIInit["acpi_bios_init()\nCreate ACPI tables"]
    ACPIInit --> PICInit["setup_pir_table()\nPIC configuration"]
    PICInit --> BiosTablesFinish["bios_table_end_addr\nFinalize BIOS tables"]
    BiosTablesFinish --> MemCopy["copy_bios_ram()\nCopy BIOS to shadow RAM"]
    MemCopy --> JumpBIOS16["Jump to 16-bit BIOS\n(0xFFFF0)"]
```

Sources: [bochs/bios/rombios32start.S:32-47](), [bochs/bios/rombios32.c:1092-1217](), [bochs/bios/rombios32.c:468-613]()

The 32-bit initialization sequence performs several critical tasks:

1. **CPU Detection**: The `cpu_probe()` function uses the `CPUID` instruction to identify processor model and features, storing this information for later use by the BIOS.

2. **Memory Configuration**: The `setup_mtrr()` function configures Memory Type Range Registers for proper memory caching, which is essential for optimal performance.

3. **ACPI Tables**: The `acpi_bios_init()` function creates ACPI tables including:
   - RSDT (Root System Description Table)
   - FACP (Fixed ACPI Description Table)
   - DSDT (Differentiated System Description Table)
   - HPET (High Precision Event Timer) table if enabled

4. **SMP Support**: The `smp_init()` function initializes additional CPUs if multiple processors are configured, setting up the APIC (Advanced Programmable Interrupt Controller) for multi-processor support.

5. **PCI System**: The initialization code sets up the PCI configuration space and detects PCI devices, creating the PIR (PCI Interrupt Routing) table.

After completing these tasks, the code calls `copy_bios_ram()` to copy the BIOS to shadow RAM and then jumps to the 16-bit BIOS at address 0xFFFF0.

Sources: [bochs/bios/rombios32.c:468-613](), [bochs/bios/rombios32.c:1092-1217](), [bochs/bios/rombios32.c:700-850]()

## Memory Map and Layout

During boot, Bochs establishes the standard x86 memory layout. The memory map is defined in the BIOS code and initialized during the boot process:

```mermaid
flowchart TD
    subgraph "Memory_Layout"
        direction TB
        IVT["Interrupt Vector Table\n(0x00000-0x003FF)"]
        BDA["BIOS Data Area\n(0x00400-0x004FF)"]
        Conv["Conventional Memory\n(0x00500-0x9FBFF)"]
        EBDA["Extended BIOS Data Area\n(0x9FC00-0x9FFFF)"]
        VGA["VGA Display Memory\n(0xA0000-0xBFFFF)"]
        ROM["Option ROMs\n(0xC0000-0xEFFFF)"]
        BIOS["System BIOS\n(0xF0000-0xFFFFF)"]
    end
```

Sources: [bochs/bios/rombios.h:127-141](), [bochs/bios/rombios32.c:480-520]()

Key memory regions include:

| Region | Address Range | Size | Purpose | Code Reference |
|--------|---------------|------|---------|----------------|
| IVT | 0x00000-0x003FF | 1 KB | Interrupt Vector Table | `SET_INT_VECTOR` macro |
| BDA | 0x00400-0x004FF | 256 bytes | BIOS Data Area (equipment flags, timers) | `write_byte_DS(BDA_*)` |
| Conventional Memory | 0x00500-0x9FBFF | ~639 KB | Usable RAM for DOS and applications | - |
| EBDA | 0x9FC00-0x9FFFF | 1 KB | Extended BIOS Data Area (for mouse, ATA, etc.) | `ebda_data_t` struct |
| IPL Table | 0x9FF00-0x9FFFF | 134 bytes | Initial Program Loader boot table | `ipl_entry_t` struct |
| VGA Memory | 0xA0000-0xBFFFF | 128 KB | Video display memory | - |
| Option ROMs | 0xC0000-0xEFFFF | 192 KB | Adapter ROMs (video BIOS, etc.) | `rom_scan()` function |
| System BIOS | 0xF0000-0xFFFFF | 64 KB | Main system BIOS code | - |

The memory layout is established through several initialization functions:

1. The 32-bit BIOS code in `rombios32.c` sets up the initial memory map and configures memory caching through the `setup_mtrr()` function.

2. The `init_bios_area()` function in the 16-bit BIOS initializes the BIOS Data Area (BDA) with equipment information and system configuration.

3. The Extended BIOS Data Area (EBDA) is initialized and structured according to the `ebda_data_t` struct, which contains data for various subsystems like ATA/IDE, mouse, and floppy controllers.

4. The Initial Program Loader (IPL) table is set up in the EBDA to manage the boot device sequence.

Sources: [bochs/bios/rombios.h:127-144](), [bochs/bios/rombios32.c:480-520](), [bochs/bios/rombios.c:605-732]()

## POST (Power-On Self Test)

The Power-On Self Test (POST) is implemented in the 16-bit BIOS code and begins at the entry point defined at address 0xe05b. The POST sequence performs basic hardware checks and initializes system components:

```mermaid
flowchart TD
    POST_Entry["POST Entry Point (0xe05b)"] --> MemTest["memory_test()\nVerify RAM integrity"]
    MemTest --> EquipCheck["equipment_check()\nIdentify hardware components"]
    EquipCheck --> InterruptSetup["init_vectors()\nSet up interrupt handlers"]
    InterruptSetup --> PICInit["init_pic()\nProgram 8259 PIC"]
    PICInit --> TimerInit["timer_tick_init()\nConfigure system timer"]
    TimerInit --> KeyboardInit["keyboard_init()\nInitialize keyboard controller"]
    KeyboardInit --> VideoInit["video_init()\nConfigure video adapter"]
    VideoInit --> DriveInit["drive_init()\nDetect and initialize storage devices"]
    DriveInit --> BootVectorInit["init_boot_vectors()\nSet up boot device sequence"]
    BootVectorInit --> CompletePost["post_complete()\nSignal POST completion"]
```

Sources: [bochs/bios/rombios.c:6696-6800](), [bochs/bios/rombios.c:7200-7350]()

The POST process includes several key steps:

1. **Memory Test**: The `memory_test()` function verifies that the system memory is functioning correctly by writing and reading test patterns.

2. **Equipment Check**: The `equipment_check()` function identifies installed hardware components and sets appropriate flags in the BIOS Data Area (BDA).

3. **Interrupt Setup**: The `init_vectors()` function initializes the Interrupt Vector Table (IVT) with handlers for various BIOS services:
   - INT 10h: Video services
   - INT 13h: Disk services
   - INT 14h: Serial port services
   - INT 16h: Keyboard services
   - INT 17h: Printer services
   - INT 19h: Boot loader
   - INT 1Ah: Time services

4. **Device Initialization**: Various functions configure peripheral devices:
   - `init_pic()`: Programs the 8259 Programmable Interrupt Controller
   - `timer_tick_init()`: Sets up the system timer (PIT 8254)
   - `keyboard_init()`: Initializes the keyboard controller
   - `video_init()`: Configures the video adapter
   - `drive_init()`: Detects and initializes storage devices

5. **Boot Vector Initialization**: The `init_boot_vectors()` function sets up the boot device sequence in the IPL table.

The POST progress is indicated via port output for debugging, using the `HALT` macro to send diagnostic codes to port 0x80 or the `PANIC_PORT`.

Sources: [bochs/bios/rombios.c:26-52](), [bochs/bios/rombios.c:6696-6800](), [bochs/bios/rombios.c:7200-7350](), [bochs/bios/rombios.c:182-193]()

## Boot Device Selection and Loading

After completing the initialization tasks, the BIOS selects a boot device according to the configured boot sequence. This process is handled by the `int19_function()` which is invoked through the INT 19h vector:

```mermaid
flowchart TD
    StartBoot["int19_function()\nINT 19h Handler"] --> CheckBootSeq["get_boot_vector()\nRetrieve IPL entries"]
    CheckBootSeq --> LoopDevices["for(ipl_entry in ipl_table)\nLoop Through Boot Devices"]
    LoopDevices --> DeviceType{"ipl_entry.type?"}
    
    DeviceType -->|"0x01 (Floppy)"| TryFloppy["int13_diskette_function()\nTry Floppy Boot"]
    DeviceType -->|"0x02 (Hard Disk)"| TryHD["int13_harddisk()\nTry Hard Disk Boot"]
    DeviceType -->|"0x03 (CD-ROM)"| TryCDROM["int13_cdrom()/cdemu_boot()\nTry CD-ROM Boot"]
    DeviceType -->|"0x80 (Network)"| TryNetwork["int13_eltorito()/pxe_boot()\nTry Network Boot"]
    
    TryFloppy --> BootSuccess{"carry_flag == 0?"}
    TryHD --> BootSuccess
    TryCDROM --> BootSuccess
    TryNetwork --> BootSuccess
    
    BootSuccess -->|"Yes"| ReadBootSector["read_boot_sector()\nLoad to 0x7C00"]
    BootSuccess -->|"No"| NextDevice["ipl_entry++\nTry Next Device"]
    NextDevice --> LoopDevices
    
    ReadBootSector --> CheckSignature["check_signature()\nVerify 0xAA55 at offset 0x1FE"]
    CheckSignature --> ValidBoot{"valid?"}
    ValidBoot -->|"Yes"| JumpBootSector["JMP_FAR(0, 0x7C00)\nTransfer Control to Boot Sector"]
    ValidBoot -->|"No"| NextDevice
    
    JumpBootSector --> OSBoot["OS Boot Loader Starts"]
```

Sources: [bochs/bios/rombios.c:9350-9450](), [bochs/bios/rombios.c:8900-9000]()

The boot device selection process uses the IPL (Initial Program Loader) table, which is defined by the `ipl_entry_t` structure:

```c
typedef struct {
  Bit16u type;         // Device type (floppy, HD, CD, network)
  Bit16u flags;        // Boot flags
  Bit32u vector;       // INT vector for booting
  Bit32u description;  // Device description pointer
  Bit32u reserved;     // Reserved
} ipl_entry_t;
```

The IPL table is:
- Located at memory segment 0x9FF0
- Contains up to 8 boot device entries
- Each entry has a device type and information for accessing the device
- Device types include:
  - 0x01: Floppy disk
  - 0x02: Hard disk
  - 0x03: CD-ROM
  - 0x80: Network (PXE/BEV)

The boot process follows these steps:
1. The `int19_function()` retrieves the IPL entries using `get_boot_vector()`
2. For each entry, it attempts to boot from the corresponding device
3. If successful, it loads the boot sector to address 0x7C00
4. It verifies the boot signature (0xAA55) at offset 0x1FE
5. If valid, it transfers control to the boot sector with a far jump to 0:7C00

If no bootable device is found, the BIOS displays an error message and may enter a loop or halt the system.

Sources: [bochs/bios/rombios.h:133-144](), [bochs/bios/rombios.c:9350-9450](), [bochs/bios/rombios.c:8900-9000]()

## El Torito CD-ROM Booting

Bochs supports El Torito CD-ROM booting, which allows booting from CD/DVD media. This functionality is implemented in the `cdemu_boot()` and `int13_eltorito()` functions:

```mermaid
flowchart TD
    StartCDROM["cdemu_boot()\nStart CD-ROM boot process"] --> CheckCDROM["check_cdrom()\nVerify ATAPI device"]
    CheckCDROM --> ReadVolumeDescriptor["read_volume_descriptor()\nRead ISO9660 structures"]
    ReadVolumeDescriptor --> CheckElTorito{"check_eltorito()\nFind boot record"}
    
    CheckElTorito -->|"Found"| ReadBootCatalog["read_boot_catalog()\nLoad boot catalog"]
    CheckElTorito -->|"Not Found"| BootFailure["set_error(5)\nBoot failure"]
    
    ReadBootCatalog --> ValidateCatalog{"validate_catalog()\nCheck header/checksum"}
    ValidateCatalog -->|"Valid"| GetBootEntry["get_boot_entry()\nFind bootable entry"]
    ValidateCatalog -->|"Invalid"| CatalogError["set_error(8)\nCatalog error"]
    
    GetBootEntry --> CheckEmulation{"entry.media_type?"}
    CheckEmulation -->|"0x00 (No Emulation)"| LoadNoEmul["load_no_emulation()\nDirect boot"]
    CheckEmulation -->|"0x01 (1.2MB Floppy)"| LoadFloppy["load_floppy_emulation()\nCreate virtual floppy"]
    CheckEmulation -->|"0x02 (1.44MB Floppy)"| LoadFloppy
    CheckEmulation -->|"0x03 (2.88MB Floppy)"| LoadFloppy
    CheckEmulation -->|"0x04 (Hard Disk)"| LoadHD["load_harddisk_emulation()\nCreate virtual HD"]
    
    LoadNoEmul --> SetupInt13["setup_int13_handler()\nInstall INT 13h handler"]
    LoadFloppy --> SetupInt13
    LoadHD --> SetupInt13
    
    SetupInt13 --> ReturnBoot["return_to_int19()\nContinue boot process"]
```

Sources: [bochs/bios/rombios.c:8000-8300](), [bochs/bios/rombios.c:8400-8600]()

The El Torito boot process involves several key steps:

1. **CD-ROM Detection**: The `check_cdrom()` function verifies that an ATAPI CD-ROM device is present and accessible.

2. **Volume Descriptor Reading**: The `read_volume_descriptor()` function reads the ISO9660 volume descriptors from the CD-ROM, looking for:
   - Primary Volume Descriptor with signature "CD001"
   - Boot Record with "EL TORITO SPECIFICATION" signature

3. **Boot Catalog Processing**: If a bootable CD is found, the BIOS:
   - Loads the boot catalog using `read_boot_catalog()`
   - Validates the catalog header and checksum with `validate_catalog()`
   - Finds a bootable entry with `get_boot_entry()`

4. **Emulation Setup**: Based on the boot entry's media type, the BIOS sets up the appropriate emulation:
   - For floppy emulation (types 0x01, 0x02, 0x03), it creates a virtual floppy drive in memory with the boot image
   - For hard disk emulation (type 0x04), it creates a virtual hard disk
   - For no emulation (type 0x00), it loads the boot image directly

5. **INT 13h Handler Installation**: The `setup_int13_handler()` function installs a custom INT 13h handler that redirects disk operations to the emulated media.

The El Torito implementation in Bochs uses the `cdemu_t` structure in the EBDA to store the emulation state:

```c
typedef struct {
  Bit8u  active;         // 0=inactive, 1=active
  Bit8u  media;          // 1=1.2M, 2=1.44M, 3=2.88M, 4=HDD
  Bit8u  emulated_drive; // drive to emulate (0=A:, 1=B:, 0x80=C:, 0x81=D:)
  Bit8u  controller_index; // index into EBDA controller list
  Bit16u load_segment;   // segment to load boot image
  Bit32u ilba;           // LBA of boot image
  Bit16u sector_count;   // size of boot image in sectors
  Bit8u  vdevice;        // virtual device to boot from
  Bit8u  reserved[7];    // padding
} cdemu_t;
```

Sources: [bochs/bios/rombios.c:64-116](), [bochs/bios/rombios.c:682-698](), [bochs/bios/rombios.c:8000-8300](), [bochs/bios/rombios.c:8400-8600]()

## Key Data Structures

Several critical data structures are used during the boot process:

### EBDA (Extended BIOS Data Area)

The EBDA is a 1KB area at the top of conventional memory that contains:

```c
typedef struct {
  Bit8u size;
  // Mouse driver data
  Bit16u mouse_driver_offset;
  Bit16u mouse_driver_seg;
  Bit8u mouse_flag1;
  Bit8u mouse_flag2;
  Bit8u mouse_data[0x08];
  
  // Floppy Disk Parameter Tables
  unsigned char fdpt0[0x10];
  unsigned char fdpt1[0x10];
  
  // ATA/IDE driver data
  ata_t ata;
  
  // CD-ROM El Torito data
  cdemu_t cdemu;
} ebda_data_t;
```

Sources: [bochs/bios/rombios.c:605-732]()

### IPL (Initial Program Loader) Table

The IPL table manages the boot device sequence:

```c
typedef struct {
  Bit16u type;         // Device type (floppy, HD, CD, network)
  Bit16u flags;        // Boot flags
  Bit32u vector;       // INT vector for booting
  Bit32u description;  // Device description pointer
  Bit32u reserved;     // Reserved
} ipl_entry_t;
```

Sources: [bochs/bios/rombios.h:133-144](), [bochs/bios/rombios.c:852-858]()

## Conclusion

The Bochs boot process follows the standard x86 architecture boot sequence, with initialization divided between 32-bit and 16-bit BIOS code. The 32-bit portion handles CPU detection, memory configuration, and modern hardware setup, while the 16-bit portion provides backward compatibility and traditional BIOS services.

This carefully orchestrated sequence ensures that the emulated system properly initializes all hardware components before attempting to boot an operating system, mimicking the behavior of a real x86 computer.

Sources: [bochs/bios/rombios.c:21-54](), [bochs/bios/rombios32.c:1092-1217](), [bochs/bios/rombios.h:127-145]()

---

# Page: Device Emulation

## IRQ Handling System

Devices in Bochs can generate interrupts to signal the CPU. The IRQ handling system routes these interrupts through the PIC (Programmable Interrupt Controller) to the CPU.

### IRQ Registration and Routing

```mermaid
graph TD
    subgraph "IRQ Handling System"
        Device["Device<br>(e.g., keyboard, serial)"]
        DeviceManager["Device Manager<br>(bx_devices_c)"]
        PIC["PIC<br>(bx_pic_c)"]
        CPU["CPU"]
        
        Device -->|"1. DEV_register_irq(irq, name)"| DeviceManager
        Device -->|"2. DEV_pic_raise_irq(irq)"| PIC
        PIC -->|"3. Generate interrupt"| CPU
        Device -->|"4. DEV_pic_lower_irq(irq)"| PIC
    end
```

The IRQ handling process involves:
1. Devices register their IRQs with `DEV_register_irq()`
2. When a device needs to signal an interrupt, it calls `DEV_pic_raise_irq()`
3. The PIC processes the interrupt and signals the CPU if appropriate
4. When the interrupt is handled, the device calls `DEV_pic_lower_irq()`

Example from the keyboard controller:
```c
DEV_register_irq(1, "8042 Keyboard controller");
DEV_register_irq(12, "8042 Keyboard controller (PS/2 mouse)");
```

Sources: [bochs/iodev/devices.cc:649-685](), [bochs/iodev/keyboard.cc:111-112](), [bochs/plugin.h:207-211]()
# Device Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/extplugin.h](bochs/extplugin.h)
- [bochs/iodev/devices.cc](bochs/iodev/devices.cc)
- [bochs/iodev/iodev.h](bochs/iodev/iodev.h)
- [bochs/iodev/keyboard.cc](bochs/iodev/keyboard.cc)
- [bochs/iodev/keyboard.h](bochs/iodev/keyboard.h)
- [bochs/plugin.cc](bochs/plugin.cc)
- [bochs/plugin.h](bochs/plugin.h)

</details>



This page provides an overview of the device emulation subsystem in Bochs. Device emulation is a core component that implements virtual hardware devices like keyboards, disk controllers, video cards, and networking adapters. For information about CPU emulation, see [CPU Emulation](2), and for information about specific devices such as VGA emulation, see [Display and Graphics](4.2).

## Device Emulation Architecture

The device emulation in Bochs is built around a plugin architecture, allowing devices to be loaded dynamically. At its core is a central device manager (`bx_devices_c`) that coordinates all device instances and handles I/O operations between the emulated CPU and devices.

```mermaid
graph TD
    subgraph "Device Emulation Architecture"
        DevManager["Device Manager<br>(bx_devices_c)"]
        DevModel["Device Model Base Class<br>(bx_devmodel_c)"]
        Plugins["Plugin System"]
        IOHandlers["I/O Handlers"]
        
        DevManager --> |"manages"| DeviceInstances
        DevModel --> |"inherited by"| DeviceInstances
        Plugins --> |"loads"| DeviceInstances
        DeviceInstances --> |"register"| IOHandlers
        CPU --> |"I/O operations"| IOHandlers
        IOHandlers --> |"dispatch to"| DeviceInstances
    end
    
    subgraph "Device Instances"
        CoreDevices["Core Devices<br>(PIC, PIT, CMOS, etc.)"]
        StorageDevices["Storage Devices<br>(Floppy, HDD, CD-ROM)"]
        InputDevices["Input Devices<br>(Keyboard, Mouse)"]
        VideoDevices["Video Devices<br>(VGA, Cirrus, Voodoo)"]
        NetworkDevices["Network Devices<br>(NE2K, E1000)"]
        AudioDevices["Audio Devices<br>(SB16, ES1370)"]
        USBDevices["USB Controllers<br>(UHCI, OHCI, EHCI, xHCI)"]
        PCISystem["PCI Subsystem"]
    end
```

Sources: [bochs/iodev/iodev.h:85-99](), [bochs/iodev/devices.cc:54-89]()

### Device Manager

The device manager (`bx_devices_c`) is the central coordinator for all device emulation in Bochs. It manages device initialization, I/O handlers, and IRQ routing. All device instances register their I/O handlers with the device manager.

Key responsibilities of the device manager:
- Initializing all devices during system startup
- Registering I/O port handlers for devices
- Routing IRQs between devices and the CPU
- Managing removable devices (keyboard, mouse)
- Handling timer events for devices

```mermaid
graph TD
    subgraph "Device Manager Components"
        bx_devices["bx_devices_c<br>(Main Device Manager)"]
        io_handlers["I/O Port Handlers<br>read_port_to_handler[]/write_port_to_handler[]"]
        irq_routing["IRQ Routing<br>irq_handler_name[]"]
        timers["Device Timers<br>timer_handle"]
        removable["Removable Devices<br>bx_keyboard[]/bx_mouse[]"]
        
        bx_devices --> io_handlers
        bx_devices --> irq_routing
        bx_devices --> timers
        bx_devices --> removable
        bx_devices --> device_plugins
    end
    
    subgraph "Device Plugins"
        device_plugins["Devices Implemented as Plugins"]
        core_devices["Core Devices<br>PLUGTYPE_CORE"]
        standard_devices["Standard Devices<br>PLUGTYPE_STANDARD"]
        optional_devices["Optional Devices<br>PLUGTYPE_OPTIONAL"]
        
        device_plugins --> core_devices
        device_plugins --> standard_devices
        device_plugins --> optional_devices
    end
```

Sources: [bochs/iodev/devices.cc:54-89](), [bochs/iodev/devices.cc:116-182](), [bochs/iodev/iodev.h:383-623]()

### Device Model Base Class

All device models in Bochs inherit from the `bx_devmodel_c` base class, which defines a common interface for all devices. This base class includes virtual methods for initialization, reset, and state management.

```mermaid
classDiagram
    class bx_devmodel_c {
        +init() void
        +reset(unsigned type) void
        +register_state() void
        +after_restore_state() void
        +debug_dump(int argc, char **argv) void
    }
    
    class bx_pci_device_c {
        +pci_read_handler(Bit8u address, unsigned io_len) Bit32u
        +pci_write_handler(Bit8u address, Bit32u value, unsigned io_len) void
        +pci_bar_change_notify() void
        +init_pci_conf(Bit16u vid, Bit16u did, Bit8u rev, Bit32u classc, Bit8u headt, Bit8u intpin) void
        +init_bar_io(Bit8u num, Bit16u size, bx_read_handler_t rh, bx_write_handler_t wh, const Bit8u *mask) void
        +init_bar_mem(Bit8u num, Bit32u size, memory_handler_t rh, memory_handler_t wh) void
    }
    
    class bx_keyb_c {
        +gen_scancode(Bit32u key) void
        +get_elements() Bit8u
        +mouse_motion(int delta_x, int delta_y, int delta_z, unsigned button_state, bool absxy) void
    }
    
    bx_devmodel_c <|-- bx_pci_device_c
    bx_devmodel_c <|-- bx_keyb_c
    bx_devmodel_c <|-- bx_vga_c
    bx_devmodel_c <|-- bx_hard_drive_c
    bx_pci_device_c <|-- bx_pci_ide_c
    bx_pci_device_c <|-- bx_acpi_ctrl_c
```

Sources: [bochs/iodev/iodev.h:85-99](), [bochs/iodev/iodev.h:157-191](), [bochs/iodev/keyboard.h:40-197]()

## Plugin System for Devices

Bochs uses a flexible plugin system for device emulation, allowing devices to be loaded dynamically. This modular approach makes it easier to maintain and extend the system with new device implementations.

### Plugin Types

The plugin system categorizes plugins into several types:

| Plugin Type | Constant | Description | Examples |
|-------------|----------|-------------|----------|
| CORE | PLUGTYPE_CORE | Essential components | cmos, dma, pic, pit |
| VGA | PLUGTYPE_VGA | Video adapters | vga, svga_cirrus, voodoo |
| STANDARD | PLUGTYPE_STANDARD | Standard devices | floppy, harddrv, keyboard |
| OPTIONAL | PLUGTYPE_OPTIONAL | Optional add-ons | sb16, ne2k, usb_ohci |
| GUI | PLUGTYPE_GUI | User interfaces | sdl, win32, x |
| SOUND | PLUGTYPE_SND | Audio backends | alsa, oss, win |
| NETWORK | PLUGTYPE_NET | Network backends | tuntap, vnet, slirp |
| USB | PLUGTYPE_USB | USB device models | usb_hid, usb_msd, usb_hub |
| IMAGE | PLUGTYPE_IMG | Disk image formats | vmware3, vpc, vbox |

### Plugin Registration and Loading

Devices register themselves with the system using the `PLUGIN_ENTRY_FOR_MODULE` macro, which defines an entry point for the plugin. The plugin is then loaded by the plugin system using functions like `PLUG_load_plugin()`.

```mermaid
sequenceDiagram
    participant Core as "Bochs Core"
    participant Plugin as "Plugin System"
    participant Device as "Device Plugin"
    
    Core->>Plugin: plugin_startup()
    Core->>Plugin: PLUG_load_plugin(name, type)
    Plugin->>Device: plugin_entry(plugin, type, PLUGIN_INIT)
    Device->>Core: BX_REGISTER_DEVICE_DEVMODEL(plugin, type, device, name)
    Device->>Core: DEV_register_ioread_handler()/DEV_register_iowrite_handler()
```

The plugin entry function handles different modes:
- `PLUGIN_PROBE` - Returns the plugin type
- `PLUGIN_INIT` - Initializes the plugin
- `PLUGIN_FINI` - Cleans up when unloading
- `PLUGIN_FLAGS` - Returns plugin flags

Sources: [bochs/plugin.h:30-40](), [bochs/plugin.h:59-78](), [bochs/plugin.cc:370-431](), [bochs/iodev/keyboard.cc:59-72]()

## I/O Handling Mechanism

Devices in Bochs register I/O handlers to respond to port I/O operations from the emulated CPU. The device manager maintains tables of read and write handlers for each I/O port address.

### I/O Handler Registration

```mermaid
graph TD
    subgraph "I/O Handler Registration"
        Device["Device Object"]
        DeviceManager["Device Manager<br>(bx_devices_c)"]
        PortHandlers["Port Handler Tables<br>read_port_to_handler[]/write_port_to_handler[]"]
        CPU["Emulated CPU"]
        
        Device -->|"DEV_register_ioread_handler()"| DeviceManager
        Device -->|"DEV_register_iowrite_handler()"| DeviceManager
        DeviceManager -->|"maps handler to"| PortHandlers
        CPU -->|"inp() - IN instruction"| PortHandlers
        CPU -->|"outp() - OUT instruction"| PortHandlers
        PortHandlers -->|"calls handler function"| Device
    end
```

Each device registers its I/O handlers using functions like:
- `DEV_register_ioread_handler` - For port read operations
- `DEV_register_iowrite_handler` - For port write operations
- `DEV_register_ioread_handler_range` - For a range of read ports
- `DEV_register_iowrite_handler_range` - For a range of write ports

These functions map specific I/O ports to handler functions in the device class. The handler registration system supports:
- Individual port registration
- Port ranges
- Default handlers for unmapped ports
- Handler masks for partial port access (byte, word, dword)

Sources: [bochs/iodev/devices.cc:687-964](), [bochs/plugin.h:97-106](), [bochs/iodev/devices.cc:1083-1131]()

## Standard Device Models

Bochs includes a wide range of standard device models that emulate the hardware components of a typical PC. These devices work together to provide a complete system emulation.

### Core System Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| PIC | pic | bx_pic_c | Programmable Interrupt Controller (8259A) |
| PIT | pit | bx_pit_c | Programmable Interval Timer (8254) |
| CMOS/RTC | cmos | bx_cmos_c | CMOS RAM and Real-Time Clock |
| DMA | dma | bx_dma_c | Direct Memory Access Controller (8237A) |
| PCI | pci | bx_pci_bridge_c | PCI Host Bridge |
| PCI-ISA | pci2isa | bx_pci2isa_c | PCI to ISA Bridge (PIIX) |
| ACPI | acpi | bx_acpi_ctrl_c | Advanced Configuration and Power Interface |
| IOAPIC | ioapic | bx_ioapic_c | I/O Advanced Programmable Interrupt Controller |

### Input/Output Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| Keyboard | keyboard | bx_keyb_c | AT/PS2 Keyboard Controller |
| Mouse | busmouse | bx_busm_c | PS/2 Mouse (integrated in keyboard controller) |
| Serial | serial | bx_serial_c | Serial Port (16550A UART) |
| Parallel | parallel | bx_parallel_c | Parallel Port |
| Speaker | speaker | bx_speaker_c | PC Speaker |
| Gameport | gameport | bx_gameport_c | Game Controller Port |

### Storage Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| Floppy | floppy | bx_floppy_c | Floppy Disk Controller |
| IDE/ATA | harddrv | bx_hard_drive_c | IDE Hard Disk Controller |
| PCI IDE | pci_ide | bx_pci_ide_c | PCI IDE Controller |
| CDROM | - | - | CD-ROM Drive (via IDE/ATAPI) |

### Video Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| VGA | vga | bx_vga_c | Standard VGA Adapter |
| Cirrus | svga_cirrus | bx_svga_cirrus_c | Cirrus Logic SVGA |
| Voodoo | voodoo | bx_voodoo_c | 3dfx Voodoo Graphics |

### Network Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| NE2000 | ne2k | bx_ne2k_c | NE2000 Network Card |
| E1000 | e1000 | bx_e1000_c | Intel E1000 Gigabit Ethernet |
| PCIPNIC | pcipnic | bx_pcipnic_c | PCI Pseudo NIC |

### USB System

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| UHCI | usb_uhci | bx_usb_uhci_c | USB 1.1 UHCI Controller |
| OHCI | usb_ohci | bx_usb_ohci_c | USB 1.1 OHCI Controller |
| EHCI | usb_ehci | bx_usb_ehci_c | USB 2.0 EHCI Controller |
| xHCI | usb_xhci | bx_usb_xhci_c | USB 3.0 xHCI Controller |

Sources: [bochs/plugin.h:43-78](), [bochs/iodev/devices.cc:250-277](), [bochs/iodev/devices.cc:396-396]()

## Device Initialization Process

The initialization of devices in Bochs follows a specific sequence to ensure proper setup of the emulated hardware.

```mermaid
sequenceDiagram
    participant CPU as "CPU/Memory"
    participant DM as "Device Manager"
    participant Core as "Core Devices"
    participant PCI as "PCI System"
    participant Optional as "Optional Devices"
    
    CPU->>DM: bx_devices_c::init(BX_MEM_C *mem)
    DM->>DM: Register default I/O handlers
    DM->>DM: Initialize keyboard/mouse structures
    DM->>DM: bx_virt_timer.init() / bx_slowdown_timer.init()
    
    alt PCI Enabled
        DM->>PCI: Check PCI chipset type (i430FX/i440FX/i440BX)
        DM->>PCI: Process PCI advanced options
        DM->>PCI: PLUG_load_plugin(pci, PLUGTYPE_CORE)
        DM->>PCI: PLUG_load_plugin(pci2isa, PLUGTYPE_CORE)
        opt ACPI Enabled
            DM->>PCI: PLUG_load_plugin(acpi, PLUGTYPE_STANDARD)
        end
        opt HPET Enabled
            DM->>PCI: PLUG_load_plugin(hpet, PLUGTYPE_STANDARD)
        end
    end
    
    DM->>Core: PLUG_load_plugin(cmos, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(dma, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(pic, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(pit, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(floppy, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(vga, PLUGTYPE_VGA)
    
    opt APIC Enabled
        DM->>Core: PLUG_load_plugin(ioapic, PLUGTYPE_STANDARD)
    end
    
    DM->>Core: PLUG_load_plugin(keyboard, PLUGTYPE_STANDARD)
    
    opt Hard Drive Enabled
        DM->>Optional: PLUG_load_plugin(harddrv, PLUGTYPE_STANDARD)
    end
    
    DM->>DM: Register system control port (0x92)
    DM->>DM: Setup CMOS memory size values
    DM->>DM: bx_init_plugins() - Call init() on all devices
    DM->>DM: DEV_cmos_checksum() - Compute CMOS checksum
```

The initialization process is driven by the `bx_devices_c::init()` method, which:
1. Sets up memory interfaces and default I/O handlers
2. Initializes the timer system
3. Loads and initializes core device plugins
4. Sets up the PCI system if enabled
5. Initializes optional devices based on configuration
6. Calls the `init()` method on all registered devices

Sources: [bochs/iodev/devices.cc:116-396](), [bochs/plugin.cc:833-846]()

## Plugin Control and Configuration

Bochs allows controlling which device plugins are loaded through the `plugin_ctrl` configuration parameter. This provides flexibility in customizing the emulated hardware environment.

### Plugin Loading System

The plugin system in Bochs is implemented in `plugin.cc` and provides functions for loading, unloading, and managing plugins. Key functions include:

- `plugin_startup()` - Initializes the plugin system
- `bx_load_plugin()` - Loads a specific plugin
- `bx_unload_plugin()` - Unloads a plugin
- `bx_init_plugins()` - Calls init() on all loaded plugins
- `bx_reset_plugins()` - Resets all plugins during system reset

### Configurable Plugins

Default plugins loaded automatically:
- unmapped (I/O ports not mapped to any device)
- biosdev (BIOS disk services)
- speaker (PC speaker)
- extfpuirq (FPU IRQ)
- parallel (Parallel port)
- serial (Serial port)
- gameport (Game controller port)
- iodebug (I/O debugging support when the debugger is enabled)

Additional plugins that can be controlled:
- e1000 (Intel E1000 network adapter)
- es1370 (ES1370 sound card)
- ne2k (NE2000 network card)
- pcidev (Host PCI device mapping)
- pcipnic (PCI pseudo NIC)
- sb16 (Sound Blaster 16)
- usb_ehci (USB 2.0 controller)
- usb_ohci (USB 1.1 controller)
- usb_uhci (USB 1.1 controller)
- usb_xhci (USB 3.0 controller)
- voodoo (3dfx Voodoo graphics)

Example from a bochsrc file:
```
plugin_ctrl: unmapped=0, e1000=1 # unload 'unmapped' and load 'e1000'
```

Sources: [bochs/plugin.cc:614-649](), [bochs/plugin.cc:782-825](), [bochs/plugin.cc:833-846]()

## Device Registration and I/O Handling

Devices in Bochs need to register their I/O handlers with the device manager to receive and process I/O operations from the emulated CPU.

### I/O Handler Registration Process

```mermaid
graph TD
    subgraph "Device Registration Process"
        Device["Device Object<br>(e.g., bx_keyb_c)"]
        DeviceManager["Device Manager<br>(bx_devices_c)"]
        PortMap["Port to Handler Mapping<br>read_port_to_handler[]/write_port_to_handler[]"]
        HandlerList["Handler Linked Lists<br>io_read_handlers/io_write_handlers"]
        
        Device -->|"1. DEV_register_ioread_handler()"| DeviceManager
        Device -->|"2. DEV_register_iowrite_handler()"| DeviceManager
        DeviceManager -->|"3. Creates handler struct"| HandlerList
        DeviceManager -->|"4. Maps port to handler"| PortMap
        CPU -->|"5. inp()/outp() - IN/OUT instruction"| PortMap
        PortMap -->|"6. Calls handler function"| Device
    end
```

The I/O handling is based on callback functions defined in the device class. When registering an I/O handler, a device provides:
- The device object (`this_ptr`)
- The callback function (`f`)
- The I/O port address (`addr`)
- The device name (`name`) for debugging
- A mask (`mask`) for partial port access (byte, word, dword)

Example from the keyboard controller:
```c
DEV_register_ioread_handler(this, read_handler, 0x0060, "8042 Keyboard controller", 1);
DEV_register_ioread_handler(this, read_handler, 0x0064, "8042 Keyboard controller", 1);
DEV_register_iowrite_handler(this, write_handler, 0x0060, "8042 Keyboard controller", 1);
DEV_register_iowrite_handler(this, write_handler, 0x0064, "8042 Keyboard controller", 1);
```

Sources: [bochs/iodev/devices.cc:687-803](), [bochs/iodev/keyboard.cc:114-121](), [bochs/iodev/devices.cc:1083-1131]()

## PCI Subsystem

The PCI subsystem in Bochs emulates different chipsets: i430FX, i440FX, or i440BX. Each chipset consists of a host bridge (Northbridge) and a PCI-to-ISA bridge (Southbridge).

```mermaid
graph TD
    subgraph "PCI System Architecture"
        HostBridge["PCI Host Bridge<br>(bx_pci_bridge_c)"]
        ISABridge["PCI-to-ISA Bridge<br>(bx_pci2isa_c)"]
        PCIBus["PCI Bus<br>(Slots 0-5)"]
        
        HostBridge -->|"connects"| CPU
        HostBridge -->|"manages"| PCIBus
        PCIBus -->|"slot 0"| ISABridge
        ISABridge -->|"connects"| ISADevices
        PCIBus -->|"slots 1-5"| PCIDevices
    end
    
    subgraph "ISA Devices"
        ISADevices["Legacy ISA Devices"]
        PIC["PIC<br>(8259A)"]
        PIT["PIT<br>(8254)"]
        DMA["DMA<br>(8237A)"]
        CMOS["CMOS/RTC"]
        
        ISADevices --> PIC
        ISADevices --> PIT
        ISADevices --> DMA
        ISADevices --> CMOS
    end
    
    subgraph "PCI Devices"
        PCIDevices["PCI Devices"]
        PCIVGA["PCI VGA<br>(slot 1)"]
        PCIIDE["PCI IDE<br>(slot 2)"]
        PCINetwork["Network<br>(slot 3)"]
        PCIAudio["Audio<br>(slot 4)"]
        PCIUSB["USB<br>(slot 5)"]
        
        PCIDevices --> PCIVGA
        PCIDevices --> PCIIDE
        PCIDevices --> PCINetwork
        PCIDevices --> PCIAudio
        PCIDevices --> PCIUSB
    end
```

### PCI Device Base Class

PCI devices in Bochs inherit from the `bx_pci_device_c` base class, which provides common PCI functionality:
- PCI configuration space access via `pci_read_handler()` and `pci_write_handler()`
- Memory and I/O BAR (Base Address Register) management
- PCI command interpretation
- ROM image loading

### PCI Configuration

The PCI configuration can be controlled through the bochsrc file, including:
- Enabling/disabling PCI with `pci: enabled=1`
- Selecting the chipset with `pci: chipset=i440fx`
- Assigning devices to specific PCI slots with `pci.slot.1=cirrus`
- Advanced options like disabling ACPI or HPET with `pci: advopts="noacpi,nohpet"`

The device manager (`bx_devices_c`) maintains PCI-related data structures:
- `pci.handler_id[]` - Maps PCI bus/device/function to handler index
- `pci.pci_handler[]` - Array of PCI device handlers
- `pci.slot_used[]` - Tracks which PCI slots are in use
- `pci.map_slot_to_dev` - Maps slot numbers to device numbers

Sources: [bochs/iodev/iodev.h:157-191](), [bochs/iodev/devices.cc:284-317](), [bochs/iodev/devices.cc:374-394]()

## Extending Bochs with Custom Devices

Bochs's plugin architecture makes it possible to add new device emulations. To create a new device plugin:

1. Create a new device class derived from `bx_devmodel_c`
2. Implement required methods (init, reset, etc.)
3. Create a plugin entry point using `PLUGIN_ENTRY_FOR_MODULE`
4. Register the device with `BX_REGISTER_DEVICE_DEVMODEL`
5. Register I/O handlers with the device manager

### Basic Plugin Structure

```c
class my_device_c : public bx_devmodel_c {
  // Device implementation
};

PLUGIN_ENTRY_FOR_MODULE(my_device) {
  if (mode == PLUGIN_INIT) {
    my_device = new my_device_c();
    BX_REGISTER_DEVICE_DEVMODEL(plugin, type, my_device, "my_device");
    return 0;
  } else if (mode == PLUGIN_PROBE) {
    return PLUGTYPE_OPTIONAL;
  }
  return 0;
}
```

### Device States and Save/Restore Support

For proper save/restore functionality, devices should implement:
- `register_state()` - Register device state parameters
- `after_restore_state()` - Handle any post-restore actions

This ensures that device state is properly saved and restored when using Bochs's snapshot feature.

Sources: [bochs/iodev/keyboard.cc:58-65](), [bochs/iodev/pci.cc:45-50]()

---

# Page: Device Management and Plugins

# Device Management and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/extplugin.h](bochs/extplugin.h)
- [bochs/iodev/devices.cc](bochs/iodev/devices.cc)
- [bochs/iodev/iodev.h](bochs/iodev/iodev.h)
- [bochs/iodev/keyboard.cc](bochs/iodev/keyboard.cc)
- [bochs/iodev/keyboard.h](bochs/iodev/keyboard.h)
- [bochs/plugin.cc](bochs/plugin.cc)
- [bochs/plugin.h](bochs/plugin.h)

</details>



This document describes the device management system and plugin architecture in Bochs, which together form the foundation for emulating hardware devices. The device management system coordinates all emulated devices, handles I/O and IRQ routing, and manages device registration, while the plugin architecture enables modular and extensible device implementation.

For information about specific device implementations, refer to the respective pages in section [4](#4) of the documentation.

## 1. Plugin Architecture Overview

Bochs implements a plugin architecture to support dynamic and static loading of devices, interfaces, and other components. This modular approach allows clean separation of core emulator logic from device-specific code, making the codebase more maintainable and extensible.

```mermaid
graph TD
    subgraph "Plugin System Architecture"
        PluginManager["Plugin Manager<br>plugin.cc"]
        PluginTypes["Plugin Types<br>CORE, STANDARD, OPTIONAL, etc."]
        PluginReg["Plugin Registration"]
        PluginEntry["Plugin Entry Points<br>plugin_entry()"]
        DeviceReg["Device Registration<br>BX_REGISTER_DEVICE_DEVMODEL()"]
        
        PluginManager --> PluginTypes
        PluginManager --> PluginReg
        PluginReg --> PluginEntry
        PluginEntry --> DeviceReg
    end
    
    subgraph "Device Manager"
        DeviceManager["Device Manager<br>bx_devices_c"]
        DeviceStubs["Device Stubs"]
        IOHandlers["I/O Handlers"]
        IRQHandlers["IRQ Handlers"]
        
        DeviceManager --> DeviceStubs
        DeviceManager --> IOHandlers
        DeviceManager --> IRQHandlers
    end
    
    DeviceReg ---> DeviceManager
```

Sources:
- [plugin.h:29-68]()
- [plugin.cc:44-103]()
- [extplugin.h:30-72]()

### Plugin Types and Categories

Bochs supports several plugin types, each serving different purposes in the emulator architecture:

| Plugin Type | Value | Description |
|-------------|-------|-------------|
| PLUGTYPE_CORE | 0x01 | Essential system components (PCI, PIC, DMA, etc.) |
| PLUGTYPE_STANDARD | 0x02 | Standard devices included in most configurations |
| PLUGTYPE_OPTIONAL | 0x04 | Optional devices that can be enabled/disabled |
| PLUGTYPE_VGA | 0x08 | Video graphics adapters |
| PLUGTYPE_USB | 0x40 | USB controllers and devices |
| PLUGTYPE_CI | 0x80 | Configuration interfaces |
| PLUGTYPE_GUI | 0x100 | User interface implementations |
| PLUGTYPE_IMG | 0x200 | Disk image format handlers |
| PLUGTYPE_NET | 0x400 | Network device implementations |
| PLUGTYPE_SND | 0x800 | Sound device implementations |

Sources:
- [extplugin.h:30-41]()
- [plugin.h:43-79]()

### Plugin Loading and Initialization

The plugin system supports both dynamic and static loading depending on compilation options. The loading process follows these steps:

```mermaid
sequenceDiagram
    participant Bochs as "Bochs Initialization"
    participant PluginMgr as "Plugin Manager"
    participant Plugin as "Plugin"
    participant DevMgr as "Device Manager"
    participant Device as "Device Object"
    
    Bochs->>PluginMgr: plugin_startup()
    Note over PluginMgr: Initialize plugin system
    
    alt Dynamic Loading (BX_PLUGINS=1)
        Bochs->>PluginMgr: plugins_search()
        PluginMgr->>PluginMgr: Discover available plugins
        Bochs->>PluginMgr: bx_load_plugin(name, type)
        PluginMgr->>Plugin: Load plugin library
        PluginMgr->>Plugin: plugin_entry(PLUGIN_INIT)
    else Static Linking (BX_PLUGINS=0)
        Bochs->>Plugin: lib*_plugin_entry(PLUGIN_INIT)
    end
    
    Plugin->>Device: Create device instance
    Plugin->>DevMgr: BX_REGISTER_DEVICE_DEVMODEL()
    DevMgr->>Device: init()
    Device->>DevMgr: Register I/O handlers
    Device->>DevMgr: Register IRQ lines
```

Sources:
- [plugin.cc:104-245]()
- [plugin.cc:451-600]()
- [plugin.h:86-95]()

## 2. Device Management System

The central component of the device management system is the `bx_devices_c` class defined in `iodev/devices.cc`. This singleton class manages the lifecycle of all emulated devices and coordinates their interactions.

### The Device Manager Structure

```mermaid
classDiagram
    class bx_devices_c {
        +init(BX_MEM_C *mem)
        +reset(unsigned type)
        +register_state()
        +after_restore_state()
        +register_io_read_handler()
        +register_io_write_handler()
        +register_irq()
        +unregister_irq()
        +inp(Bit16u addr, unsigned io_len)
        +outp(Bit16u addr, Bit32u value, unsigned io_len)
        -io_handler_struct io_read_handlers
        -io_handler_struct io_write_handlers
        -io_handler_struct **read_port_to_handler
        -io_handler_struct **write_port_to_handler
        -char *irq_handler_name[BX_MAX_IRQS]
    }
    
    class device_t {
        +const char *name
        +plugin_t *plugin
        +Bit16u plugtype
        +bx_devmodel_c *devmodel
        +device_t *next
    }
    
    class bx_devmodel_c {
        +init()
        +reset(unsigned type)
        +register_state()
        +after_restore_state()
    }
    
    bx_devices_c --> bx_devmodel_c : contains stubs
    device_t --> bx_devmodel_c : contains
    device_t --> plugin_t : references
```

Sources:
- [iodev/iodev.h:383-623]()
- [iodev/devices.cc:54-623]()
- [plugin.h:282-292]()

### Device Initialization and Reset

The device manager handles the initialization and reset of all registered devices:

1. **Initialization (`bx_devices_c::init`)**:
   - Called during Bochs startup
   - Initializes core device stubs
   - Registers I/O handlers and IRQ lines
   - Sets up CMOS memory configuration
   - Loads and initializes all plugins
   - Verifies device presence

2. **Reset (`bx_devices_c::reset`)**:
   - Called when the emulated system resets
   - Resets the memory system state
   - Resets all initialized plugins
   - Releases any captured input resources

Sources:
- [iodev/devices.cc:116-395]()
- [iodev/devices.cc:397-410]()

## 3. I/O and IRQ Management

The device management system provides a comprehensive framework for devices to register I/O handlers and IRQ lines, ensuring proper routing of I/O operations and interrupt signals.

### I/O Handler Registration

Devices register I/O handlers for specific port addresses or port ranges. The device manager maintains mapping tables for both read and write operations.

```mermaid
graph TD
    subgraph "I/O Handler Registration Process"
        Device["Device"] 
        RegFunc["register_io_*_handler()\nMethods"]
        HandlerTable["I/O Handler Tables"]
        PortMap["Port-to-Handler Maps\nread_port_to_handler[]\nwrite_port_to_handler[]"]
        IOFunc["Device I/O Functions"]
        
        Device --> RegFunc
        RegFunc --> HandlerTable
        HandlerTable --> PortMap
        PortMap -.-> IOFunc
    end
    
    subgraph "I/O Operation Flow"
        CPU["CPU Emulation"]
        DEV_inp["inp()\nbx_devices_c::inp()"]
        DEV_outp["outp()\nbx_devices_c::outp()"]
        Lookup["Handler Lookup"]
        DevHandler["Device Handler Function"]
        
        CPU --> DEV_inp
        CPU --> DEV_outp
        DEV_inp --> Lookup
        DEV_outp --> Lookup
        Lookup --> DevHandler
    end
```

The I/O handler registration system supports:
- Single port registration
- Port range registration
- Default handlers for unmapped ports
- Prioritized handlers with masks

Sources:
- [iodev/devices.cc:686-963]()
- [iodev/devices.cc:1083-1129]()

### IRQ Management

The IRQ management system allows devices to register interrupt lines and handles the proper routing of interrupt signals to the emulated CPU:

1. Devices register IRQ lines using `register_irq()`
2. Devices assert/deassert IRQ lines as needed
3. The device manager routes signals to the appropriate interrupt controller
4. The CPU responds to interrupt signals

Sources:
- [iodev/devices.cc:648-684]()

## 4. Plugin to Device Binding

The plugin system and device manager work together to establish bindings between plugins and the devices they implement.

### Device Registration Process

When a plugin is loaded, it typically follows this sequence:

1. Plugin creates device instance(s)
2. Plugin registers device with the device manager using `BX_REGISTER_DEVICE_DEVMODEL`
3. Device manager stores the registration and calls device's `init()` method
4. Device registers its resources (I/O ports, IRQs, memory)

```mermaid
sequenceDiagram
    participant PluginMgr as "Plugin Manager"
    participant Plugin as "Plugin Implementation"
    participant DevMgr as "Device Manager"
    participant Device as "Device Instance"
    
    PluginMgr->>Plugin: plugin_entry(PLUGIN_INIT)
    Plugin->>Device: Create new device
    Plugin->>DevMgr: BX_REGISTER_DEVICE_DEVMODEL()
    DevMgr->>DevMgr: Store device registration
    
    DevMgr->>Device: init()
    Device->>DevMgr: register_io_read_handler()
    Device->>DevMgr: register_io_write_handler()
    Device->>DevMgr: register_irq()
    
    Device->>Device: Internal initialization
```

The `PLUGIN_ENTRY_FOR_MODULE` macro defines the standard plugin entry point function, creating a consistent interface for all plugin types.

Sources:
- [plugin.cc:685-723]()
- [plugin.h:371-407]()
- [iodev/keyboard.cc:59-72]() (example)

### Device Model Base Class

All device implementations inherit from the `bx_devmodel_c` base class, which defines the standard interface for device initialization, reset, and state management:

```cpp
class bx_devmodel_c : public logfunctions {
  public:
  virtual ~bx_devmodel_c() {}
  virtual void init(void) {}
  virtual void reset(unsigned type) {}
  virtual void register_state(void) {}
  virtual void after_restore_state(void) {}
};
```

This base class ensures a consistent lifecycle for all devices, regardless of their implementation details.

Sources:
- [iodev/iodev.h:85-99]()

## 5. Standard Plugin Implementation Pattern

Most device plugins in Bochs follow a common pattern for implementation and integration with the device manager:

```mermaid
graph TD
    ModuleEntry["PLUGIN_ENTRY_FOR_MODULE()"] -->|"Initial entry point"| PluginEntry["plugin_entry()"]
    
    PluginEntry -->|"PLUGIN_PROBE"| ReturnType["Return plugin type"]
    PluginEntry -->|"PLUGIN_FLAGS"| ReturnFlags["Return plugin flags"]
    PluginEntry -->|"PLUGIN_INIT"| CreateDevice["Create device instance"]
    
    CreateDevice --> Register["BX_REGISTER_DEVICE_DEVMODEL()"]
    Register --> DeviceInit["Device init()"]
    
    DeviceInit --> RegisterIO["Register I/O handlers"]
    DeviceInit --> RegisterIRQ["Register IRQs"]
    DeviceInit --> InitMemory["Initialize memory structures"]
    DeviceInit --> RegisterState["Register state variables"]
```

A typical plugin implementation includes:

1. **Plugin Entry Function**:
   - Defined with `PLUGIN_ENTRY_FOR_MODULE` macro
   - Handles initialization, finalization, and probing

2. **Device Class**:
   - Inherits from `bx_devmodel_c` or an appropriate stub class
   - Implements device-specific functionality
   - Registers handlers with the device manager

3. **I/O Handlers**:
   - Read and write handlers for I/O ports
   - Registration with the device manager

4. **State Registration**:
   - Methods to save and restore device state

Sources:
- [iodev/keyboard.cc:59-77]()
- [plugin.h:371-407]()
- [extplugin.h:44-47]()

## 6. Example: PCI Plugin Implementation

The PCI subsystem in Bochs is implemented as a core plugin and serves as a good example of a complex device implementation:

```mermaid
graph TD
    subgraph "PCI Plugin Implementation"
        PCIEntry["PLUGIN_ENTRY_FOR_MODULE(pci)"]
        PCIBridge["bx_pci_bridge_c"]
        PCIDevice["bx_pci_device_c<br>Base class"]
        
        PCIEntry --> PCIBridge
        PCIBridge -.->|"inherits from"| PCIDevice
        
        PCIBridge -->|"registers"| IOHandlers["I/O Handlers<br>0xCF8-0xCFF"]
        PCIBridge -->|"manages"| PCIDevices["PCI Devices Registry"]
        PCIBridge -->|"implements"| PCIConfig["PCI Configuration Space"]
        
        PCIDevices -->|"includes"| PCIToISA["PCI-to-ISA Bridge"]
        PCIDevices -->|"includes"| PCIIDE["PCI IDE Controller"]
        PCIDevices -->|"includes"| OtherDevices["Other PCI Devices..."]
    end
```

Key aspects of the PCI plugin:

1. Plugin entry registers the PCI bridge as a core device
2. PCI bridge handles configuration space accesses
3. PCI devices inherit from bx_pci_device_c base class
4. Devices register with the PCI bridge during initialization

Sources:
- [iodev/pci.cc:45-56]()
- [iodev/pci.cc:79-205]()
- [iodev/pci.h:43-71]()
- [iodev/pci2isa.cc:44-68]()

## 7. Example: Keyboard Controller Plugin

The keyboard controller illustrates a standard device plugin implementation:

```mermaid
graph TD
    subgraph "Keyboard Plugin Architecture"
        KbdEntry["PLUGIN_ENTRY_FOR_MODULE(keyboard)"]
        KbdDevice["bx_keyb_c<br>Keyboard Controller"]
        DeviceReg["BX_REGISTER_DEVICE_DEVMODEL()"]
        
        KbdEntry -->|"creates"| KbdDevice
        KbdEntry -->|"registers"| DeviceReg
        
        KbdDevice -->|"registers"| IOPorts["I/O Ports<br>0x60, 0x64"]
        KbdDevice -->|"registers"| IRQs["IRQ 1 (keyboard)<br>IRQ 12 (mouse)"]
        KbdDevice -->|"implements"| PS2["PS/2 Controller<br>Keyboard & Mouse"]
        KbdDevice -->|"registers"| DefaultHandlers["Default Keyboard/Mouse<br>Handlers"]
    end
```

The keyboard controller plugin:

1. Creates the keyboard controller device
2. Registers I/O ports for the 8042 controller
3. Registers IRQ lines for keyboard and mouse
4. Implements PS/2 keyboard and mouse protocols
5. Registers default keyboard and mouse handlers

Sources:
- [iodev/keyboard.cc:59-77]()
- [iodev/keyboard.cc:107-188]()
- [iodev/keyboard.h:40-197]()

## 8. Plugin and Device Macros

Bochs provides a set of macros to simplify plugin and device implementation, providing consistent interfaces regardless of whether plugins are compiled statically or dynamically:

| Macro | Purpose |
|-------|---------|
| `PLUGIN_ENTRY_FOR_MODULE(mod)` | Defines the plugin entry point function |
| `BX_REGISTER_DEVICE_DEVMODEL()` | Registers a device with the device manager |
| `DEV_register_ioread_handler()` | Registers an I/O read handler |
| `DEV_register_iowrite_handler()` | Registers an I/O write handler |
| `DEV_register_irq()` | Registers an IRQ line |
| `DEV_pic_raise_irq()` | Raises an IRQ line |
| `DEV_pic_lower_irq()` | Lowers an IRQ line |
| `PLUG_load_plugin(name,type)` | Loads a plugin of specified type |
| `PLUG_device_present(name)` | Checks if a device plugin is loaded |

These macros abstract the implementation details and allow the same code to work in both plugin and non-plugin builds.

Sources:
- [plugin.h:80-237]()
- [plugin.h:371-407]()
- [plugin.cc:60-240]()

## Conclusion

The device management and plugin architecture in Bochs provides a flexible framework for implementing and managing emulated hardware devices. The plugin system allows for modular device implementation, while the device manager coordinates device interactions and resource allocation. This architecture enables Bochs to accurately emulate a wide variety of hardware configurations while maintaining a clean and maintainable codebase.

---

# Page: Display and Graphics

# Display and Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/iodev/display/banshee.cc](bochs/iodev/display/banshee.cc)
- [bochs/iodev/display/svga_cirrus.cc](bochs/iodev/display/svga_cirrus.cc)
- [bochs/iodev/display/svga_cirrus.h](bochs/iodev/display/svga_cirrus.h)
- [bochs/iodev/display/vga.cc](bochs/iodev/display/vga.cc)
- [bochs/iodev/display/vga.h](bochs/iodev/display/vga.h)
- [bochs/iodev/display/vgacore.cc](bochs/iodev/display/vgacore.cc)
- [bochs/iodev/display/vgacore.h](bochs/iodev/display/vgacore.h)
- [bochs/iodev/display/voodoo.cc](bochs/iodev/display/voodoo.cc)
- [bochs/iodev/display/voodoo.h](bochs/iodev/display/voodoo.h)
- [bochs/iodev/display/voodoo_data.h](bochs/iodev/display/voodoo_data.h)
- [bochs/iodev/display/voodoo_func.h](bochs/iodev/display/voodoo_func.h)
- [bochs/iodev/display/voodoo_main.h](bochs/iodev/display/voodoo_main.h)
- [bochs/iodev/display/voodoo_types.h](bochs/iodev/display/voodoo_types.h)

</details>



This documentation covers the graphics emulation subsystems in Bochs. It describes the VGA emulation core, the various supported graphics card models, and how the graphics systems interact with other components of the emulator. For information about specific GUI backends and host system integration, see the User Interface page [5](#5).

## Overview

Bochs includes emulation for several graphics adapters:

1. **Standard VGA** - Basic VGA functionality based on the ISA/PCI VGA standard
2. **Cirrus Logic** - SVGA cards with hardware acceleration (CLGD5430/5446)
3. **3dfx Voodoo** - 3D acceleration cards including Voodoo 1/2, Voodoo Banshee, and Voodoo 3

The graphics subsystem is built on a modular architecture with a common VGA core that supports standard VGA functionality, with additional card-specific extensions for more advanced features. The system handles both memory-mapped framebuffer access and I/O port-based register access.

```mermaid
graph TD
    subgraph "Bochs Graphics Subsystem"
        GUI["GUI Abstraction Layer"]
        
        subgraph "VGA Core"
            VGACore["bx_vgacore_c\nBasic VGA Functionality"]
        end
        
        subgraph "Graphics Cards"
            StandardVGA["bx_vga_c\nStandard VGA"]
            Cirrus["bx_svga_cirrus_c\nCirrus Logic SVGA"]
            Voodoo["Voodoo Graphics Emulation"]
        end
        
        subgraph "Voodoo Variants"
            Voodoo12["bx_voodoo_1_2_c\nVoodoo 1/2"]
            Banshee["bx_banshee_c\nVoodoo Banshee/Voodoo 3"]
            VoodooVGA["bx_voodoo_vga_c\nVoodoo VGA Component"]
        end
        
        VGACore --> StandardVGA
        VGACore --> Cirrus
        VGACore --> VoodooVGA
        VoodooVGA --> Banshee
        Voodoo --> Voodoo12
        Voodoo --> Banshee
        
        StandardVGA --> GUI
        Cirrus --> GUI
        Banshee --> GUI
        Voodoo12 --> GUI
    end
```

Sources: [iodev/display/vgacore.h](), [iodev/display/vga.h](), [iodev/display/svga_cirrus.h](), [iodev/display/voodoo.h]()

## VGA Core

The VGA core provides the foundation for all graphics emulation in Bochs. It's implemented by the `bx_vgacore_c` class which handles:

- VGA register emulation
- Memory-mapped framebuffer access
- Text and graphics mode rendering
- Palette management
- Display timing and refresh

```mermaid
classDiagram
    class bx_vgacore_c {
        +init()
        +reset(type)
        +mem_read(addr)
        +mem_write(addr, value)
        +update()
        +refresh_display()
        +redraw_area(x0, y0, width, height)
        -s: vga_state
    }
    
    class bx_vga_c {
        +init_vga_extension()
        +pci_write_handler()
    }
    
    class bx_svga_cirrus_c {
        +init_vga_extension()
        +svga_update_mode()
        +bitblt operations
    }
    
    class bx_voodoo_vga_c {
        +init_vga_extension()
        +get_crtc_params()
    }
    
    bx_vgacore_c <|-- bx_vga_c
    bx_vgacore_c <|-- bx_svga_cirrus_c
    bx_vgacore_c <|-- bx_voodoo_vga_c
```

Sources: [iodev/display/vgacore.cc](), [iodev/display/vgacore.h]()

### Memory Handling

VGA memory access is handled through memory read/write handlers that map into the physical address space (typically at 0xA0000-0xBFFFF). The memory layout varies based on the current video mode:

| Address Range | Usage |
|---------------|-------|
| 0xA0000-0xAFFFF | EGA/VGA graphics modes |
| 0xB0000-0xB7FFF | Monochrome text mode |
| 0xB8000-0xBFFFF | Color text mode |

The emulated VGA memory is divided into tiles for efficient rendering, with a typical tile size of 16x24 pixels. Only tiles that have changed are redrawn during screen updates.

Sources: [iodev/display/vgacore.cc:97-123](), [iodev/display/vgacore.cc:368-380]()

### Display Update Process

The display update mechanism follows these steps:

1. Changes to VGA memory or registers are tracked
2. A timer triggers periodic calls to `update()` 
3. Changed tiles are identified and marked for redraw
4. The `redraw_area()` method converts pixel data to host format
5. The GUI interface displays the updated region

```mermaid
sequenceDiagram
    participant CPU as Guest CPU
    participant VGA as VGA Emulation
    participant Timer as Update Timer
    participant GUI as GUI Backend
    
    CPU->>VGA: Write to VGA memory/registers
    VGA->>VGA: Mark affected tiles as dirty
    Timer->>VGA: Trigger update()
    VGA->>VGA: Check for dirty tiles
    VGA->>GUI: Send updated tile data
    GUI->>GUI: Render to host display
```

Sources: [iodev/display/vgacore.cc:264-270](), [iodev/display/vgacore.cc:540-557]()

## Graphics Adapter Implementations

### Standard VGA

The standard VGA implementation (`bx_vga_c`) extends the core with:

- PCI bus interface
- VESA BIOS Extensions (VBE) for higher resolutions
- Extended color depths (8, 15, 16, 24, 32 bpp)

VBE support allows Bochs to display graphics at resolutions up to 1600x1200, well beyond the standard VGA limits.

Sources: [iodev/display/vga.cc:77-158](), [iodev/display/vga.h:28-73]()

### Cirrus Logic SVGA

The Cirrus Logic implementation (`bx_svga_cirrus_c`) emulates the CLGD5430/5446 SVGA cards with:

- Hardware acceleration for BitBLT operations
- Linear framebuffer support
- Higher resolutions and color depths
- Memory-mapped registers for acceleration

A key feature is the BitBLT engine that accelerates common 2D operations like:
- Screen-to-screen blits
- Pattern fills
- Color expansion
- Transparent blits

Sources: [iodev/display/svga_cirrus.cc:242-344](), [iodev/display/svga_cirrus.h:67-247]()

### 3dfx Voodoo Graphics

The Voodoo implementation is the most complex graphics subsystem in Bochs, providing 3D acceleration through several card models:

1. **Voodoo 1/2** (`bx_voodoo_1_2_c`) - Original 3D accelerators
2. **Voodoo Banshee/Voodoo 3** (`bx_banshee_c`) - Integrated 2D/3D accelerators

The Voodoo architecture includes:

```mermaid
graph TD
    subgraph "Voodoo Architecture"
        FBI["FBI (Frame Buffer Interface)"]
        TMU["TMU (Texture Mapping Unit)"]
        PCI["PCI Interface"]
        FIFO["Command FIFO"]
        
        PCI --> FIFO
        FIFO --> FBI
        FIFO --> TMU
        TMU --> FBI
        FBI --> FrameBuffer["Frame Buffer"]
    end
```

The Voodoo implementation handles complex 3D rendering operations including:
- Triangle rasterization
- Texture mapping and filtering
- Alpha blending
- Z-buffering
- Fog effects

Sources: [iodev/display/voodoo.cc:246-288](), [iodev/display/banshee.cc:135-209](), [iodev/display/voodoo.h:58-224]()

#### Voodoo Banshee/Voodoo 3 Specific Features

The Banshee and Voodoo 3 models add:
- Integrated 2D/3D acceleration
- Hardware cursor
- Video overlay
- Extended 2D BitBLT operations

The Banshee implementation provides a combined VGA core and 3D accelerator, allowing for seamless switching between 2D and 3D modes.

Sources: [iodev/display/banshee.cc:136-169](), [iodev/display/voodoo.h:122-190]()

## Hardware Acceleration

### BitBLT Operations (Cirrus)

The Cirrus SVGA emulation includes a BitBLT engine that accelerates common 2D operations:

| Operation | Description |
|-----------|-------------|
| Screen-to-screen | Copy regions within framebuffer |
| Pattern fill | Fill regions with patterns |
| Color expansion | Expand 1bpp data to current color |
| Transparent | Copy with transparent color key |

The BitBLT operations significantly improve performance for window movement, scrolling, and other common GUI operations.

Sources: [iodev/display/svga_cirrus.cc:1123-1340]()

### 3D Acceleration (Voodoo)

The Voodoo implementation provides hardware-accelerated 3D features:

- Triangle setup and rasterization
- Texture mapping with filtering
- Alpha blending and fogging
- Z-buffer depth testing
- Perspective correction

```mermaid
flowchart TD
    Setup["Triangle Setup\n(Vertex Processing)"]
    Raster["Rasterization\n(Fragment Generation)"]
    Texture["Texture Mapping\n(Lookup and Filter)"]
    Blend["Blending\n(Alpha, Fog)"]
    Frame["Framebuffer\n(Color/Depth Write)"]
    
    Setup --> Raster
    Raster --> Texture
    Texture --> Blend
    Blend --> Frame
```

The 3D pipeline is implemented in the Voodoo subsystem through a series of specialized rendering functions and state management.

Sources: [iodev/display/voodoo_func.h:83-226](), [iodev/display/voodoo_data.h:50-108]()

## Display Output and GUI Integration

All graphics implementations connect to the Bochs GUI abstraction layer, which provides a common interface for different host platforms. The GUI interface handles:

- Display initialization and mode setting
- Converting emulated pixel formats to host formats
- Mouse and keyboard input
- Optional features like hardware cursor support

The tiled update approach minimizes bandwidth by only transferring changed regions of the screen to the host GUI.

```mermaid
sequenceDiagram
    participant VGA as VGA Emulation
    participant Core as GUI Core
    participant Backend as GUI Backend
    
    VGA->>VGA: Detect changed tiles
    VGA->>Core: Call graphics_tile_update() for changed tiles
    Core->>Backend: Platform-specific rendering
    Backend->>Backend: Map to host window
```

Sources: [iodev/display/vgacore.cc:609-674](), [iodev/display/voodoo.cc:533-679]()

## Configuration and Runtime Settings

Graphics adapter selection and configuration is done through Bochs configuration settings:

```
display:
  vga: extension=vbe    # Standard VGA with VBE
  vga: extension=cirrus # Cirrus SVGA 
  vga: extension=voodoo # Voodoo Graphics
  voodoo: enabled=1     # Enable Voodoo
  voodoo: model=voodoo1 # Voodoo model (voodoo1, voodoo2, banshee, voodoo3)
```

Each adapter type supports various runtime configuration options through I/O registers or memory-mapped registers depending on the card type.

Sources: [iodev/display/voodoo.cc:91-116](), [iodev/display/vgacore.cc:240-271]()

---

# Page: VGA Emulation

# VGA Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/iodev/display/banshee.cc](bochs/iodev/display/banshee.cc)
- [bochs/iodev/display/svga_cirrus.cc](bochs/iodev/display/svga_cirrus.cc)
- [bochs/iodev/display/svga_cirrus.h](bochs/iodev/display/svga_cirrus.h)
- [bochs/iodev/display/vga.cc](bochs/iodev/display/vga.cc)
- [bochs/iodev/display/vga.h](bochs/iodev/display/vga.h)
- [bochs/iodev/display/vgacore.cc](bochs/iodev/display/vgacore.cc)
- [bochs/iodev/display/vgacore.h](bochs/iodev/display/vgacore.h)
- [bochs/iodev/display/voodoo.cc](bochs/iodev/display/voodoo.cc)
- [bochs/iodev/display/voodoo.h](bochs/iodev/display/voodoo.h)
- [bochs/iodev/display/voodoo_data.h](bochs/iodev/display/voodoo_data.h)
- [bochs/iodev/display/voodoo_func.h](bochs/iodev/display/voodoo_func.h)
- [bochs/iodev/display/voodoo_main.h](bochs/iodev/display/voodoo_main.h)
- [bochs/iodev/display/voodoo_types.h](bochs/iodev/display/voodoo_types.h)

</details>



This document provides technical details about the VGA (Video Graphics Array) emulation in Bochs. It covers the standard VGA implementation's core architecture, memory organization, register access, and display update mechanisms. For information about specific graphics extensions like Cirrus Logic SVGA, see [Display and Graphics](#4.2), and for advanced 3D accelerated options, see [Advanced Graphics](#4.2.2).

## VGA Emulation Architecture

The VGA emulation in Bochs is implemented through a hierarchy of classes that provide increasing levels of functionality:

```mermaid
classDiagram
    class bx_vgacore_c {
        +init()
        +mem_read(addr)
        +mem_write(addr, value)
        +read_handler(address, io_len)
        +write_handler(address, value, io_len)
        +update()
        +vga_timer_handler(this_ptr)
        +vertical_timer_handler(this_ptr)
        +set_update_timer(usec)
        +start_vertical_timer()
    }
    class bx_vga_c {
        +init_vga_extension()
        +reset(type)
        +mem_read_handler(addr, len, data, param)
        +mem_write_handler(addr, len, data, param)
        +vbe_read_handler(this_ptr, address, io_len)
        +vbe_write_handler(this_ptr, address, value, io_len)
    }
    class bx_svga_cirrus_c {
        +init_vga_extension()
        +svga_update()
        +svga_init_members()
        +svga_reset_bitblt()
        +svga_bitblt()
    }
    class bx_voodoo_base_c {
        +init()
        +start_fifo_thread()
        +update()
        +set_tile_updated(xti, yti, flag)
        +refresh_display(this_ptr, redraw)
        +redraw_area(x0, y0, width, height)
    }
    
    bx_vgacore_c <|-- bx_vga_c
    bx_vgacore_c <|-- bx_svga_cirrus_c
    bx_vgacore_c <|-- bx_voodoo_base_c
```

The core architecture revolves around `bx_vgacore_c`, which implements the basic VGA functionality, with derived classes extending this functionality for specific VGA implementations. The `bx_vgacore_c` class provides the foundation for all VGA emulation, handling memory access, I/O port operations, and display updates. The derived classes add specialized functionality for different VGA implementations:

- `bx_vga_c`: Standard VGA implementation with optional VESA BIOS Extensions (VBE)
- `bx_svga_cirrus_c`: Cirrus Logic SVGA implementation with enhanced graphics capabilities
- `bx_voodoo_base_c`: Base class for 3dfx Voodoo Graphics emulation

Sources: [bochs/iodev/display/vgacore.h:83-116](), [bochs/iodev/display/vga.h:91-114](), [bochs/iodev/display/svga_cirrus.h:60-93](), [bochs/iodev/display/voodoo.h:58-92]()

## VGA Memory and Registers

VGA hardware provides a specific memory organization and register set that Bochs emulates accurately:

```mermaid
graph TD
    subgraph "VGA_Core_Components"
        mem["VGA Memory (s.memory)<br>text/graphics data"]
        crtc["CRTC Registers (s.CRTC.reg[])<br>Cathode Ray Tube Controller"]
        seq["Sequencer Registers (s.sequencer)"]
        gfx["Graphics Controller (s.graphics_ctrl)"]
        attr["Attribute Controller (s.attribute_ctrl)"]
        dac["DAC (s.pel)<br>Digital-to-Analog Converter"]
    end
    
    subgraph "Memory_Organization"
        tmode["Text Mode<br>Character/Attribute data"]
        gmode["Graphics Mode<br>Pixel data in planes"]
        cmap["Character Maps<br>(s.charmap_address1/2)"]
    end
    
    mem --> tmode
    mem --> gmode
    tmode --> cmap
    
    crtc --> mem
    seq --> mem
    gfx --> mem
    attr --> mem
    dac --> output["Display Output"]
    mem --> output
```

### Memory Organization

The VGA memory is organized differently depending on the current display mode:

- **Text Mode**: Memory contains character codes and attribute data (colors, blinking)
  - Each character position requires 2 bytes (character code + attribute byte)
  - Character data is stored in the `s.text_buffer` array
  - Character maps (font data) are stored in VGA memory at locations specified by `s.charmap_address1` and `s.charmap_address2`

- **Graphics Mode**: Memory stores pixel data arranged in color planes
  - Up to 4 planes in standard VGA (1 bit per plane = 16 colors)
  - Plane selection controlled by `s.sequencer.map_mask` and `s.graphics_ctrl.read_map_select`
  - Memory access modes include: Chain-4, Odd/Even, and Planar modes

- **Memory Size**: Typically 256KB in standard VGA, expandable in extensions
  - Stored in `s.memory` array with size `s.memsize`
  - Memory access is masked by `s.vgamem_mask` (typically 0x3FFFF for 256KB)

The way memory is accessed is controlled by the Graphics Controller's memory mapping registers (`s.graphics_ctrl.memory_mapping`), which determine how CPU addresses are translated to VGA memory addresses.

Sources: [bochs/iodev/display/vgacore.cc:130-145](), [bochs/iodev/display/vgacore.h:286-308](), [bochs/iodev/display/vgacore.cc:434-491](), [bochs/iodev/display/vgacore.cc:493-586]()

### Register Sets

VGA has several register sets, each controlling different aspects of the display:

| Register Set | I/O Ports | Bochs Structure | Purpose |
|--------------|-----------|-----------------|---------|
| CRTC | 0x3B4/0x3B5 or 0x3D4/0x3D5 | `s.CRTC` | Display timing and screen size |
| Sequencer | 0x3C4/0x3C5 | `s.sequencer` | Memory access and clocking |
| Graphics Controller | 0x3CE/0x3CF | `s.graphics_ctrl` | Memory mapping and bit operations |
| Attribute Controller | 0x3C0/0x3C1 | `s.attribute_ctrl` | Color palette and video enable |
| DAC | 0x3C8/0x3C9 | `s.pel` | Color output control |
| Miscellaneous | 0x3C2 | `s.misc_output` | Synchronization and I/O address selection |

These registers are accessed through I/O ports and are implemented in Bochs via the `read_handler` and `write_handler` methods. The I/O handlers are registered in the `init_iohandlers` method, which sets up handlers for all VGA I/O ports.

Key register fields include:

- **CRTC**: Controls display timing parameters like horizontal/vertical sync, display enable, and cursor position
  - `s.CRTC.reg[0x00-0x18]`: Various timing parameters
  - `s.CRTC.address`: Index register for CRTC access
  - `s.CRTC.write_protect`: Write protection flag

- **Sequencer**: Controls memory access modes and clocking
  - `s.sequencer.map_mask`: Plane write enable mask
  - `s.sequencer.char_map_select`: Character map selection
  - `s.sequencer.extended_mem`: Extended memory flag
  - `s.sequencer.chain_four`: Chain-4 mode flag

- **Graphics Controller**: Controls memory mapping and data operations
  - `s.graphics_ctrl.memory_mapping`: Memory mapping mode
  - `s.graphics_ctrl.read_map_select`: Plane read selection
  - `s.graphics_ctrl.write_mode`: Write mode (0-3)
  - `s.graphics_ctrl.read_mode`: Read mode (0-1)

- **Attribute Controller**: Controls color palette and video output
  - `s.attribute_ctrl.palette_reg[16]`: Color palette registers
  - `s.attribute_ctrl.mode_ctrl`: Mode control register
  - `s.attribute_ctrl.video_enabled`: Video output enable flag

Sources: [bochs/iodev/display/vgacore.cc:208-236](), [bochs/iodev/display/vgacore.cc:274-307](), [bochs/iodev/display/vgacore.cc:603-1086]()

## Initialization and Operation

The VGA emulation in Bochs is initialized through several steps:

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant VGACore as "bx_vgacore_c"
    participant VGAExt as "VGA Extension"
    participant GUI as "GUI System"
    participant Timer as "Timer System"
    participant Memory as "Memory System"
    
    Main->>VGACore: init()
    VGACore->>VGACore: init_standard_vga()
    Note over VGACore: Initialize VGA registers and memory
    VGACore->>Memory: DEV_register_memory_handlers(mem_read_handler, mem_write_handler)
    Note over Memory: Register handlers for 0xA0000-0xBFFFF
    VGACore->>VGACore: init_iohandlers(read_handler, write_handler)
    Note over VGACore: Register I/O port handlers
    VGACore->>VGACore: init_systemtimer()
    VGACore->>Timer: register_timer(update_timer_id)
    VGACore->>Timer: register_timer(vertical_timer_id)
    VGACore->>VGAExt: init_vga_extension()
    Note over VGAExt: Initialize VGA extension (if any)
    VGACore->>GUI: init_gui()
    Note over GUI: Initialize GUI interface
    VGACore->>VGACore: set_update_timer(update_interval)
    VGACore->>VGACore: start_vertical_timer()
```

### Core Initialization

The initialization process in `bx_vgacore_c::init()` includes:

1. Setting up the core VGA state with default values in `init_standard_vga()`
   - Initializes all VGA registers with default values
   - Sets up memory for VGA frame buffer (`s.memory`)
   - Sets up text buffer and snapshot memory
   - Registers memory handlers for the VGA memory range (0xA0000-0xBFFFF)

2. Registering I/O handlers in `init_iohandlers()`
   - Sets up handlers for all VGA I/O ports (0x3B4-0x3B5, 0x3BA, 0x3C0-0x3CF, 0x3D4-0x3D5, 0x3DA)
   - Each port is mapped to the appropriate read/write handler

3. Initializing the timer system in `init_systemtimer()`
   - Registers the update timer (`update_timer_id`) for screen refresh
   - Registers the vertical timer (`vertical_timer_id`) for vertical sync emulation
   - Sets up the update interval based on configuration

4. Setting up the GUI interface in `init_gui()`
   - Initializes the GUI system with the maximum resolution and tile size
   - Prepares the display for output

5. Initializing VGA extensions (if any) through `init_vga_extension()`
   - Called by derived classes to add extended functionality

The core VGA state includes registers for the CRTC, Sequencer, Graphics Controller, Attribute Controller, and DAC, as well as memory for the VGA frame buffer.

Sources: [bochs/iodev/display/vgacore.cc:97-126](), [bochs/iodev/display/vgacore.cc:130-184](), [bochs/iodev/display/vgacore.cc:208-236](), [bochs/iodev/display/vgacore.cc:239-271]()

### Memory Access

VGA memory access is controlled through the `mem_read_handler` and `mem_write_handler` methods, which translate CPU memory accesses to VGA memory accesses based on the current VGA mode and register settings.

```mermaid
flowchart TD
    CPU["CPU Memory Access<br>0xA0000-0xBFFFF"] --> MemHandler["mem_read_handler/<br>mem_write_handler"]
    MemHandler --> MemAccess["mem_read/mem_write"]
    MemAccess --> GraphicsMode{"Graphics Mode?"}
    
    GraphicsMode -->|Yes| MemMapping{"Memory Mapping<br>s.graphics_ctrl.memory_mapping"}
    GraphicsMode -->|No| TextMode["Text Mode Access<br>s.text_buffer"]
    
    MemMapping -->|0| Mode0["Odd/Even Mode<br>s.sequencer.odd_even_dis"]
    MemMapping -->|1| Mode1["Chain-4 Mode<br>s.sequencer.chain_four"]
    MemMapping -->|2| Mode2["Sequential Mode"]
    
    Mode0 --> PlaneSelect["Plane Selection<br>s.graphics_ctrl.read_map_select"]
    Mode1 --> ByteSelect["Byte Selection<br>(addr & 0x03)"]
    Mode2 --> DirectAccess["Direct Memory Access"]
    
    PlaneSelect --> MemoryArray["VGA Memory Array<br>s.memory"]
    ByteSelect --> MemoryArray
    DirectAccess --> MemoryArray
    TextMode --> MemoryArray
```

The actual implementation of memory access is in `mem_read` and `mem_write`, which handle the complexities of VGA memory addressing modes:

- **Planar Mode (Odd/Even)**: 
  - Memory is organized into 4 color planes
  - Each plane contributes 1 bit to each pixel's color
  - Read access selects a plane via `s.graphics_ctrl.read_map_select`
  - Write access can modify multiple planes based on `s.sequencer.map_mask`
  - Controlled by `s.sequencer.odd_even_dis` (0 = enabled)

- **Chain-4 Mode**: 
  - Byte-sequential access where each byte goes to a different plane
  - Address bits 0-1 select the plane (0-3)
  - Simplifies access for 256-color modes
  - Controlled by `s.sequencer.chain_four` (1 = enabled)

- **Sequential Mode**:
  - Direct access to memory without plane translation
  - Used for text modes and some graphics modes

The memory write operation also depends on the write mode (`s.graphics_ctrl.write_mode`):
- Mode 0: Write data is rotated, masked with `s.graphics_ctrl.bitmask`, and combined with latched data
- Mode 1: Latched data is written directly
- Mode 2: Each bit in the value selects between background and foreground color
- Mode 3: Data is ANDed with `s.graphics_ctrl.bitmask`, then XORed with rotated data

Sources: [bochs/iodev/display/vgacore.cc:434-491](), [bochs/iodev/display/vgacore.cc:493-586](), [bochs/iodev/display/vgacore.h:286-308]()

### Display Update Process

The display is updated through a two-step process:

1. A timer regularly calls `vga_timer_handler`, which updates the display if needed
2. The `update` method performs the actual screen update based on the current VGA state

The update process involves:

```mermaid
flowchart TD
    Timer["Timer System"] -->|"Calls (100ms)"| VGATimerHandler["vga_timer_handler()"]
    VGATimerHandler -->|"Check s.vga_override"| Override{"VGA Override?"}
    Override -->|"No"| Update["update()"]
    Override -->|"Yes"| ExtUpdate["Extension update()"]
    
    Update -->|"Check s.graphics_ctrl.graphics_alpha"| DisplayMode{"Display Mode?"}
    DisplayMode -->|"Text (0)"| TextMode["Text Mode Update"]
    DisplayMode -->|"Graphics (1)"| GraphicsMode["Graphics Mode Update"]
    
    TextMode -->|"Check s.text_buffer_updated"| TextUpdate{"Text Updated?"}
    TextUpdate -->|"Yes"| TextSnapshot["get_text_snapshot()"]
    TextSnapshot -->|"Update s.text_snapshot"| TextDraw["text_update()"]
    
    GraphicsMode -->|"Check vga_tile_updated[]"| TileUpdate{"Tile Updated?"}
    TileUpdate -->|"Yes"| CalculatePixel["get_vga_pixel()"]
    CalculatePixel -->|"For each pixel"| GraphicsDraw["graphics_tile_update()"]
    
    TextDraw --> GUI["GUI System"]
    GraphicsDraw --> GUI
    ExtUpdate --> GUI
```

The update process is optimized to only update areas of the screen that have changed, using a tile-based approach where the screen is divided into tiles and only modified tiles are redrawn:

1. **Timer-Based Updates**:
   - `vga_timer_handler` is called at regular intervals (controlled by `update_interval`)
   - It checks if the VGA is in override mode (`s.vga_override`) and calls the appropriate update method

2. **Text Mode Updates**:
   - If `s.text_buffer_updated` is true, the text buffer has changed
   - `get_text_snapshot` copies the current text buffer to `s.text_snapshot`
   - The GUI's `text_update` method is called to update the display

3. **Graphics Mode Updates**:
   - The screen is divided into tiles (typically 16x24 pixels)
   - Each tile's update status is tracked in `s.vga_tile_updated[]`
   - For each updated tile, `get_vga_pixel` calculates the pixel values
   - The GUI's `graphics_tile_update` method is called to update the display

4. **Pixel Calculation**:
   - `get_vga_pixel` handles the complex task of converting VGA memory to pixel values
   - It accounts for the current graphics mode, color planes, and palette
   - Different logic is used for different graphics modes (CGA, EGA, VGA)

The vertical sync is simulated using the `vertical_timer_handler`, which is called at the vertical refresh rate to simulate the VGA's vertical retrace period.

Sources: [bochs/iodev/display/vgacore.cc:2162-2282](), [bochs/iodev/display/vgacore.cc:2283-2427](), [bochs/iodev/display/vgacore.cc:1088-1183](), [bochs/iodev/display/vgacore.cc:239-271]()

## I/O Port Handling

VGA I/O port access is handled through the `read_handler` and `write_handler` methods, which process accesses to the various VGA register sets based on the port address.

```mermaid
flowchart TD
    CPU["CPU I/O Access"] -->|"Port Address"| IOHandler["read_handler/write_handler"]
    
    IOHandler -->|"0x3B4-0x3B5<br>0x3D4-0x3D5"| CRTC["CRTC Handler<br>s.CRTC"]
    IOHandler -->|"0x3C4-0x3C5"| SEQ["Sequencer Handler<br>s.sequencer"]
    IOHandler -->|"0x3CE-0x3CF"| GC["Graphics Controller Handler<br>s.graphics_ctrl"]
    IOHandler -->|"0x3C0-0x3C1"| AC["Attribute Controller Handler<br>s.attribute_ctrl"]
    IOHandler -->|"0x3C8-0x3C9"| DAC["DAC Handler<br>s.pel"]
    IOHandler -->|"0x3C2-0x3C3<br>0x3CC"| MISC["Miscellaneous Handler<br>s.misc_output"]
    IOHandler -->|"0x3BA<br>0x3DA"| STATUS["Status Register"]
    
    CRTC -->|"Index/Data"| CRTCRegisters["CRTC Registers<br>s.CRTC.reg[0x00-0x18]"]
    SEQ -->|"Index/Data"| SEQRegisters["Sequencer Registers<br>s.sequencer.reg[0x00-0x04]"]
    GC -->|"Index/Data"| GCRegisters["Graphics Controller Registers<br>s.graphics_ctrl.reg[0x00-0x08]"]
    AC -->|"Index/Data"| ACRegisters["Attribute Controller Registers<br>s.attribute_ctrl.palette_reg[0x00-0x0F]"]
    DAC -->|"Index/Data"| DACRegisters["DAC Registers<br>s.pel.data[0-255]"]
    MISC --> MiscRegisters["Miscellaneous Registers<br>s.misc_output"]
    STATUS --> StatusReg["Status Register<br>(read-only)"]
    
    CRTCRegisters --> VGAState["VGA State Update"]
    SEQRegisters --> VGAState
    GCRegisters --> VGAState
    ACRegisters --> VGAState
    DACRegisters --> VGAState
    MiscRegisters --> VGAState
    
    VGAState -->|"Mode Change"| UpdateMode["Update Display Mode"]
    VGAState -->|"Palette Change"| UpdatePalette["Update Color Palette"]
    VGAState -->|"Register Change"| SetDirty["Set Update Flags"]
```

The port handlers are registered in `init_iohandlers`, which sets up handlers for all VGA I/O ports in the range 0x3B0-0x3DF. These handlers then delegate to register-specific handlers for the CRTC, Sequencer, Graphics Controller, Attribute Controller, and DAC.

Key aspects of I/O port handling:

1. **Index/Data Port Pairs**:
   - Most VGA registers are accessed through index/data port pairs
   - The index port selects a register, and the data port reads/writes its value
   - For example, CRTC uses 0x3D4 (index) and 0x3D5 (data)

2. **CRTC Registers** (0x3B4/0x3B5 or 0x3D4/0x3D5):
   - The address is selected by `s.misc_output.color_emulation` (0 = monochrome, 1 = color)
   - Index is stored in `s.CRTC.address`
   - Registers control display timing, cursor, and screen dimensions

3. **Sequencer Registers** (0x3C4/0x3C5):
   - Index is stored in `s.sequencer.index`
   - Controls memory access modes and character map selection

4. **Graphics Controller Registers** (0x3CE/0x3CF):
   - Index is stored in `s.graphics_ctrl.index`
   - Controls memory mapping, bit operations, and color compare

5. **Attribute Controller Registers** (0x3C0/0x3C1):
   - Uses a flip-flop mechanism (`s.attribute_ctrl.flip_flop`) to determine if the access is index or data
   - Controls color palette and video output

6. **DAC Registers** (0x3C8/0x3C9):
   - Uses a state machine (`s.pel.dac_state`) to track read/write operations
   - Controls color output through RGB triplets

7. **Status Register** (0x3BA or 0x3DA):
   - Read-only register providing status information
   - Reading resets the Attribute Controller flip-flop

Each register access can trigger updates to the display state, such as mode changes, palette updates, or setting flags to indicate that the display needs to be redrawn.

Sources: [bochs/iodev/display/vgacore.cc:208-236](), [bochs/iodev/display/vgacore.cc:603-1086](), [bochs/iodev/display/vgacore.h:286-308]()

## Display Mode Handling

The VGA supports multiple display modes, controlled by the various register sets. The mode determines how memory is organized and how the display is drawn.

```mermaid
flowchart TD
    subgraph "Display_Mode_Control"
        GraphicsAlpha["s.graphics_ctrl.graphics_alpha<br>0=Text Mode, 1=Graphics Mode"]
        MemoryMapping["s.graphics_ctrl.memory_mapping<br>Memory Access Mode"]
        Chain4["s.sequencer.chain_four<br>Chain-4 Mode"]
        OddEven["s.sequencer.odd_even_dis<br>Odd/Even Mode"]
        LineCompare["s.line_compare<br>Split Screen"]
    end
    
    subgraph "Text_Mode_Components"
        CharMap["Character Maps<br>s.charmap_address1/2"]
        TextBuffer["Text Buffer<br>s.text_buffer"]
        Attributes["Attribute Handling<br>s.attribute_ctrl"]
        Cursor["Cursor Control<br>s.CRTC.reg[0x0A-0x0F]"]
    end
    
    subgraph "Graphics_Mode_Components"
        Planes["Color Planes<br>Up to 4 planes"]
        ReadMode["s.graphics_ctrl.read_mode<br>0=Direct, 1=Compare"]
        WriteMode["s.graphics_ctrl.write_mode<br>0-3"]
        BitMask["s.graphics_ctrl.bitmask<br>Bit Manipulation"]
        SetReset["s.graphics_ctrl.set_reset<br>Bit Setting"]
    end
    
    GraphicsAlpha -->|"0"| TextMode["Text Mode Processing"]
    GraphicsAlpha -->|"1"| GraphicsMode["Graphics Mode Processing"]
    
    TextMode --> TextBuffer
    TextMode --> CharMap
    TextMode --> Attributes
    TextMode --> Cursor
    
    GraphicsMode --> MemoryMapping
    MemoryMapping -->|"0"| OddEven
    MemoryMapping -->|"1"| Chain4
    MemoryMapping -->|"2"| DirectMode["Direct Mode"]
    
    GraphicsMode --> Planes
    GraphicsMode --> ReadMode
    GraphicsMode --> WriteMode
    GraphicsMode --> BitMask
    GraphicsMode --> SetReset
    
    LineCompare --> SplitScreen["Split Screen<br>Different modes above/below"]
```

### Text Mode

In text mode (`s.graphics_ctrl.graphics_alpha = 0`), memory contains character codes and attribute bytes:

- Each character position on screen requires two bytes:
  - One byte for the character code (ASCII or extended character set)
  - One byte for attributes (foreground/background colors, blinking, etc.)
- Character data is stored in `s.text_buffer`
- Character data is translated to pixel data using the character generator
- Character maps (fonts) are selected by `s.sequencer.char_map_select`
- Character map addresses are stored in `s.charmap_address1` and `s.charmap_address2`
- Cursor position and appearance are controlled by CRTC registers 0x0A-0x0F
- Text mode resolution is typically 80x25 characters (720x400 pixels)

### Graphics Modes

In graphics modes (`s.graphics_ctrl.graphics_alpha = 1`), memory directly contains pixel data, organized into color planes:

- Memory organization depends on `s.graphics_ctrl.memory_mapping`:
  - 0: Odd/Even mode (controlled by `s.sequencer.odd_even_dis`)
  - 1: Chain-4 mode (controlled by `s.sequencer.chain_four`)
  - 2: Direct mode (sequential memory access)
- The number of planes and how they are accessed depends on the specific graphics mode
- Pixel data is read using `s.graphics_ctrl.read_mode`:
  - 0: Direct read from selected plane
  - 1: Color compare mode (returns result of comparison)
- Pixel data is written using `s.graphics_ctrl.write_mode` (0-3)
- Bit manipulation is controlled by `s.graphics_ctrl.bitmask`
- Color selection is controlled by `s.graphics_ctrl.set_reset` and `s.graphics_ctrl.enable_set_reset`

Common graphics modes include:
- CGA-compatible modes (320x200 with 4 colors, 640x200 with 2 colors)
- EGA-compatible modes (up to 640x350 with 16 colors)
- VGA-specific modes (up to 640x480 with 16 colors, 320x200 with 256 colors)

The mode setting is handled by the `write` method, which processes writes to the various VGA registers that control the display mode. Key registers for mode setting include:
- `s.graphics_ctrl.graphics_alpha`: Text/Graphics selection
- `s.attribute_ctrl.mode_ctrl`: Various mode control bits
- `s.sequencer.reg[1]`: Clocking mode
- `s.CRTC.reg[0x00-0x18]`: Display timing parameters

Sources: [bochs/iodev/display/vgacore.cc:603-1086](), [bochs/iodev/display/vgacore.cc:2010-2160](), [bochs/iodev/display/vgacore.cc:1088-1183]()

## Host System Integration

The VGA emulation in Bochs interfaces with the host system through the GUI subsystem, which is initialized in `init_gui`:

```mermaid
flowchart TD
    subgraph "VGA_Emulation"
        VGACore["bx_vgacore_c"]
        Update["update()"]
        TextSnapshot["get_text_snapshot()"]
        VGAPixel["get_vga_pixel()"]
        PaletteUpdate["palette_change_common()"]
    end
    
    subgraph "GUI_Subsystem"
        GUIInterface["bx_gui_c Interface"]
        GraphicsTile["graphics_tile_update()"]
        TextUpdate["text_update()"]
        PaletteChange["palette_change()"]
        MouseKeyboard["keyboard/mouse handlers"]
    end
    
    subgraph "Host_System"
        DisplayDriver["Host Display Driver"]
        InputDevices["Host Input Devices"]
    end
    
    VGACore --> Update
    Update -->|"Graphics Mode"| VGAPixel
    Update -->|"Text Mode"| TextSnapshot
    VGACore -->|"Palette Changes"| PaletteUpdate
    
    VGAPixel --> GraphicsTile
    TextSnapshot --> TextUpdate
    PaletteUpdate --> PaletteChange
    
    GraphicsTile --> GUIInterface
    TextUpdate --> GUIInterface
    PaletteChange --> GUIInterface
    
    GUIInterface --> DisplayDriver
    InputDevices --> MouseKeyboard
    MouseKeyboard --> GUIInterface
```

The GUI subsystem provides an abstraction layer that allows Bochs to work with various host systems (Windows, Linux, macOS) and display technologies. It handles both drawing to the screen and capturing user input.

The primary interface points between the VGA emulation and the GUI are:

1. **Graphics Mode Interface**:
   - `graphics_tile_update` - Updates a rectangular area of pixels
   - Called from `update()` when in graphics mode
   - Passes pixel data calculated by `get_vga_pixel()`
   - Uses a tile-based approach for efficiency (only updated tiles are redrawn)

2. **Text Mode Interface**:
   - `text_update` - Updates a rectangular area in text mode
   - Called from `update()` when in text mode
   - Passes character and attribute data from `get_text_snapshot()`
   - Host system renders the characters using its own font rendering

3. **Palette Interface**:
   - `palette_change_common` - Updates the color palette
   - Called when DAC registers are modified
   - Translates VGA color values to host system color format

4. **Configuration Interface**:
   - `init_gui` - Initializes the GUI subsystem with display parameters
   - Sets up the maximum resolution and tile size
   - Configures the GUI based on command-line options

5. **Input Interface**:
   - The GUI subsystem captures keyboard and mouse input
   - Input events are passed to the appropriate device emulation
   - Not directly handled by the VGA emulation

The GUI abstraction allows Bochs to support multiple display technologies (X11, Win32, SDL, etc.) without changing the VGA emulation code. Each GUI implementation provides the same interface functions but implements them differently for the specific host platform.

Sources: [bochs/iodev/display/vgacore.cc:187-206](), [bochs/iodev/display/vgacore.cc:2162-2282](), [bochs/iodev/display/vgacore.cc:372-386]()

## VGA State Management

The VGA emulation maintains a comprehensive state representation that includes all registers and memory. This state is saved and restored during system checkpoints to ensure proper emulation continuity.

```mermaid
flowchart TD
    subgraph "VGA_State_Components"
        CoreState["bx_vgacore_c::s Structure"]
        CRTC["s.CRTC<br>Display Timing"]
        Sequencer["s.sequencer<br>Memory Access"]
        GraphicsCtrl["s.graphics_ctrl<br>Memory Mapping"]
        AttributeCtrl["s.attribute_ctrl<br>Color Control"]
        DAC["s.pel<br>Color Output"]
        MiscOutput["s.misc_output<br>Sync Control"]
        Memory["s.memory<br>VGA Memory"]
        TextBuffer["s.text_buffer<br>Text Mode Data"]
    end
    
    subgraph "State_Management"
        RegisterState["vgacore_register_state()<br>Register all state components"]
        SaveState["SIM->save_state()<br>Save state to file"]
        RestoreState["SIM->restore_state()<br>Restore state from file"]
        AfterRestore["after_restore_state()<br>Post-restore processing"]
    end
    
    CoreState --> CRTC
    CoreState --> Sequencer
    CoreState --> GraphicsCtrl
    CoreState --> AttributeCtrl
    CoreState --> DAC
    CoreState --> MiscOutput
    CoreState --> Memory
    CoreState --> TextBuffer
    
    RegisterState --> SaveState
    RestoreState --> AfterRestore
    
    CRTC --> RegisterState
    Sequencer --> RegisterState
    GraphicsCtrl --> RegisterState
    AttributeCtrl --> RegisterState
    DAC --> RegisterState
    MiscOutput --> RegisterState
    Memory --> RegisterState
    TextBuffer --> RegisterState
    
    AfterRestore -->|"Update Palette"| PaletteUpdate["Update Color Palette"]
    AfterRestore -->|"Calculate Timing"| TimingUpdate["Calculate Retrace Timing"]
    AfterRestore -->|"Force Redraw"| Redraw["Redraw Display"]
```

The state is registered using the `vgacore_register_state` method, which creates a state structure containing all VGA registers and memory. This state can be saved to and restored from a snapshot file.

Key state components include:

1. **Register State**:
   - CRTC registers (`s.CRTC.reg[]`): Display timing and cursor control
   - Sequencer registers (`s.sequencer`): Memory access modes and clocking
   - Graphics Controller registers (`s.graphics_ctrl`): Memory mapping and bit operations
   - Attribute Controller registers (`s.attribute_ctrl`): Color palette and video enable
   - DAC registers (`s.pel`): Color output control
   - Miscellaneous Output register (`s.misc_output`): Synchronization and I/O address selection

2. **Memory State**:
   - VGA memory (`s.memory`): The main VGA memory array
   - Text buffer (`s.text_buffer`): Buffer for text mode data
   - Text snapshot (`s.text_snapshot`): Snapshot of text mode data for comparison

3. **Display State**:
   - Line offset (`s.line_offset`): Bytes per scan line
   - Line compare (`s.line_compare`): Split screen position
   - Vertical display end (`s.vertical_display_end`): Last displayed scan line
   - Character map addresses (`s.charmap_address1/2`): Font selection
   - Display timing parameters (`s.htotal_usec`, `s.vtotal_usec`): Horizontal and vertical timing

After state restoration, the `after_restore_state` method is called to:
1. Update the color palette in the GUI
2. Recalculate display timing parameters
3. Force a complete redraw of the display

The state management system ensures that the VGA emulation can be saved and restored with perfect fidelity, allowing for system snapshots and migration.

Sources: [bochs/iodev/display/vgacore.cc:273-370](), [bochs/iodev/display/vgacore.cc:372-386](), [bochs/iodev/display/vgacore.h:286-308]()

## Conclusion

The VGA emulation in Bochs provides a faithful reproduction of the behavior of a real VGA controller, including all standard modes and features. It forms the foundation for the more advanced graphics capabilities provided by the extended VGA implementations.

The modular architecture allows for different VGA implementations (standard VGA, Cirrus Logic SVGA, 3dfx Voodoo) while sharing common core functionality. This approach ensures compatibility with a wide range of software while providing options for enhanced graphics capabilities.

Sources: [bochs/iodev/display/vgacore.cc](), [bochs/iodev/display/vga.cc](), [bochs/iodev/display/vgacore.h](), [bochs/iodev/display/vga.h]()

---

# Page: Advanced Graphics (Cirrus and Voodoo)

# Advanced Graphics (Cirrus and Voodoo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/iodev/display/banshee.cc](bochs/iodev/display/banshee.cc)
- [bochs/iodev/display/svga_cirrus.cc](bochs/iodev/display/svga_cirrus.cc)
- [bochs/iodev/display/svga_cirrus.h](bochs/iodev/display/svga_cirrus.h)
- [bochs/iodev/display/vga.cc](bochs/iodev/display/vga.cc)
- [bochs/iodev/display/vga.h](bochs/iodev/display/vga.h)
- [bochs/iodev/display/vgacore.cc](bochs/iodev/display/vgacore.cc)
- [bochs/iodev/display/vgacore.h](bochs/iodev/display/vgacore.h)
- [bochs/iodev/display/voodoo.cc](bochs/iodev/display/voodoo.cc)
- [bochs/iodev/display/voodoo.h](bochs/iodev/display/voodoo.h)
- [bochs/iodev/display/voodoo_data.h](bochs/iodev/display/voodoo_data.h)
- [bochs/iodev/display/voodoo_func.h](bochs/iodev/display/voodoo_func.h)
- [bochs/iodev/display/voodoo_main.h](bochs/iodev/display/voodoo_main.h)
- [bochs/iodev/display/voodoo_types.h](bochs/iodev/display/voodoo_types.h)

</details>



This document covers the advanced graphics capabilities in Bochs, specifically the Cirrus Logic and 3dfx Voodoo graphics adapters. These extensions provide enhanced graphics capabilities beyond the standard VGA implementation. For information about the standard VGA implementation, see [VGA Emulation](#4.2.1).

## Overview

Bochs supports two advanced graphics adapters:

1. **Cirrus Logic** - Emulates the CL-GD5430 (ISA) or CL-GD5446 (PCI) SVGA chips
2. **3dfx Voodoo** - Emulates several Voodoo models:
   - Voodoo 1 (SST-1)
   - Voodoo 2 (SST-2)
   - Voodoo Banshee
   - Voodoo 3

Both adapters extend the standard VGA capabilities with higher resolutions, color depths, and additional features like hardware acceleration for 2D (Cirrus) or 3D (Voodoo) operations.

Sources: [bochs/iodev/display/svga_cirrus.cc:1-36](), [bochs/iodev/display/voodoo.cc:1-60]()

## Architecture

```mermaid
graph TD
    subgraph "Core VGA System"
        VGACORE["bx_vgacore_c<br>(Base VGA Class)"]
    end

    subgraph "Advanced Graphics Extensions"
        CIRRUS["bx_svga_cirrus_c<br>(Cirrus Logic)"]
        VOODOO_BASE["bx_voodoo_base_c<br>(Voodoo Base)"]
        VOODOO_12["bx_voodoo_1_2_c<br>(Voodoo 1/2)"]
        BANSHEE["bx_banshee_c<br>(Voodoo Banshee/3)"]
        VOODOO_VGA["bx_voodoo_vga_c<br>(Voodoo VGA)"]
    end

    VGACORE --> CIRRUS
    VGACORE --> VOODOO_VGA
    VOODOO_BASE --> VOODOO_12
    VOODOO_BASE --> BANSHEE

    subgraph "Hardware Interfaces"
        PCI["PCI Bus Interface"]
        ISA["ISA Bus Interface"]
        MMIO["Memory-Mapped I/O"]
        LFB["Linear Framebuffer"]
    end

    CIRRUS --> PCI
    CIRRUS --> ISA
    CIRRUS --> MMIO
    VOODOO_12 --> PCI
    BANSHEE --> PCI
    BANSHEE --> MMIO
    BANSHEE --> LFB
    
    subgraph "Rendering Features"
        BLT["2D BitBLT<br>Operations"]
        TEXTURE["Texture Mapping"]
        TRIANGLE["Triangle Rendering"]
        HWCURSOR["Hardware Cursor"]
    end

    CIRRUS --> BLT
    CIRRUS --> HWCURSOR
    VOODOO_12 --> TEXTURE
    VOODOO_12 --> TRIANGLE
    BANSHEE --> BLT
    BANSHEE --> TEXTURE
    BANSHEE --> TRIANGLE
    BANSHEE --> HWCURSOR
```

Sources: [bochs/iodev/display/vgacore.h:83-196](), [bochs/iodev/display/svga_cirrus.h:60-170](), [bochs/iodev/display/voodoo.h:58-141]()

## Cirrus Logic Graphics

The Cirrus Logic graphics adapter emulates either the CL-GD5430 (ISA) or CL-GD5446 (PCI) SVGA chips, providing enhanced 2D graphics capabilities.

### Features

- Resolutions up to 1600x1200
- Color depths: 8, 15, 16, 24, and 32 bits per pixel
- Hardware cursor
- BitBLT (Bit Block Transfer) hardware acceleration
- Memory sizes: 2MB (ISA) or 4MB (PCI)

### Architecture

```mermaid
graph TD
    subgraph "Cirrus Logic Core"
        CIRRUS_CORE["bx_svga_cirrus_c"]
        SEQUENCER["Sequencer Registers<br>(0x3C4-0x3C5)"]
        CRTC["CRTC Registers<br>(0x3D4-0x3D5)"]
        CONTROL["Graphics Controller<br>(0x3CE-0x3CF)"]
        HIDDEN_DAC["Hidden DAC Registers"]
    end

    subgraph "Hardware Acceleration"
        BITBLT["BitBLT Engine"]
        BLT_SRC["Source Data"]
        BLT_DST["Destination"]
        BLT_PAT["Pattern"]
        BLT_MMIO["Memory-Mapped I/O<br>Registers"]
    end

    CIRRUS_CORE --> SEQUENCER
    CIRRUS_CORE --> CRTC
    CIRRUS_CORE --> CONTROL
    CIRRUS_CORE --> HIDDEN_DAC
    CIRRUS_CORE --> BITBLT

    BITBLT --> BLT_SRC
    BITBLT --> BLT_DST
    BITBLT --> BLT_PAT
    BITBLT --> BLT_MMIO

    subgraph "Memory Management"
        VRAM["Video RAM<br>(2MB/4MB)"]
        BANK["Bank Switching"]
        LFB["Linear Framebuffer"]
    end

    CIRRUS_CORE --> VRAM
    CIRRUS_CORE --> BANK
    CIRRUS_CORE --> LFB
```

Sources: [bochs/iodev/display/svga_cirrus.cc:232-356](), [bochs/iodev/display/svga_cirrus.h:60-170]()

### BitBLT Operations

The Cirrus Logic adapter supports hardware-accelerated BitBLT (Bit Block Transfer) operations, which are used for fast copying, filling, and manipulating rectangular areas of graphics memory.

| Operation Type | Description | Control Register Bits |
|----------------|-------------|----------------------|
| Screen-to-Screen | Copy from one area of video memory to another | `CIRRUS_BLTMODE_MEMSYSDEST` = 0, `CIRRUS_BLTMODE_MEMSYSSRC` = 0 |
| CPU-to-Screen | Copy from system memory to video memory | `CIRRUS_BLTMODE_MEMSYSSRC` = 1 |
| Screen-to-CPU | Copy from video memory to system memory | `CIRRUS_BLTMODE_MEMSYSDEST` = 1 |
| Color Expansion | Expand monochrome data to color | `CIRRUS_BLTMODE_COLOREXPAND` = 1 |
| Pattern Fill | Fill using 8x8 pattern | `CIRRUS_BLTMODE_PATTERNCOPY` = 1 |
| Transparent Compare | Skip pixels matching transparent color | `CIRRUS_BLTMODE_TRANSPARENTCOMP` = 1 |
| Solid Fill | Fill with solid color | `CIRRUS_BLTMODEEXT_SOLIDFILL` = 1 |

Sources: [bochs/iodev/display/svga_cirrus.cc:102-148](), [bochs/iodev/display/svga_cirrus.cc:1000-1200]()

### Register Map

The Cirrus Logic adapter uses the standard VGA register set with extensions:

| Register Range | Access Port | Description |
|----------------|-------------|-------------|
| 0x00-0x18 | 0x3C4/0x3C5 | Standard VGA Sequencer |
| 0x19-0x1F | 0x3C4/0x3C5 | Cirrus Extensions (Memory Configuration, etc.) |
| 0x00-0x18 | 0x3D4/0x3D5 | Standard VGA CRTC |
| 0x19-0x27 | 0x3D4/0x3D5 | Cirrus Extensions (Extended Display, etc.) |
| 0x00-0x08 | 0x3CE/0x3CF | Standard VGA Graphics Controller |
| 0x09-0x39 | 0x3CE/0x3CF | Cirrus Extensions (BitBLT, etc.) |

Key BitBLT registers:

| Register | Address | Description |
|----------|---------|-------------|
| BLT Mode | 0x30 (GR) | BitBLT mode control |
| BLT Status | 0x31 (GR) | BitBLT status and start trigger |
| BLT ROP | 0x32 (GR) | Raster operation (ROP) code |
| BLT Mode Extension | 0x33 (GR) | Additional BitBLT mode flags |
| BLT Transparent Color | 0x34/0x35 (GR) | Color key for transparent operations |
| BLT Background Color | 0x00-0x03 (MMIO) | Background color for color expansion |
| BLT Foreground Color | 0x04-0x07 (MMIO) | Foreground color for color expansion |

Sources: [bochs/iodev/display/svga_cirrus.cc:70-148](), [bochs/iodev/display/svga_cirrus.cc:150-165]()

## 3dfx Voodoo Graphics

The Voodoo graphics adapter emulates several models from the 3dfx Voodoo family, providing 3D acceleration capabilities.

### Supported Models

| Model | Class | Features | Memory |
|-------|-------|----------|--------|
| Voodoo 1 (SST-1) | `bx_voodoo_1_2_c` | Basic 3D acceleration | 4MB (2MB texture, 2MB framebuffer) |
| Voodoo 2 (SST-2) | `bx_voodoo_1_2_c` | Enhanced 3D, dual TMU | 8MB (4MB texture, 4MB framebuffer) |
| Voodoo Banshee | `bx_banshee_c` | Integrated 2D/3D | 16MB shared |
| Voodoo 3 | `bx_banshee_c` | Enhanced 2D/3D | 16MB shared |

Sources: [bochs/iodev/display/voodoo.cc:93-174](), [bochs/iodev/display/voodoo_main.h:44-58]()

### Architecture

```mermaid
graph TD
    subgraph "Voodoo Core Components"
        FBI["FBI (Framebuffer Interface)"]
        TMU0["TMU0 (Texture Mapping Unit)"]
        TMU1["TMU1 (Texture Mapping Unit)<br>(Voodoo 2 only)"]
        PCI_INTERFACE["PCI Interface"]
        FIFO["Command FIFO"]
        REGISTERS["Register Set"]
    end

    subgraph "Banshee/Voodoo3 Additional Components"
        VGA["Integrated VGA Core<br>(bx_voodoo_vga_c)"]
        D2D["2D Graphics Engine"]
        VIDEO["Video Overlay"]
    end

    subgraph "Memory Subsystems"
        FB_MEM["Framebuffer Memory"]
        TEX_MEM["Texture Memory"]
        LFB["Linear Framebuffer"]
        CMDFIFO["Command FIFO Memory<br>(Voodoo 2+)"]
    end

    FBI --> FB_MEM
    FBI --> LFB
    TMU0 --> TEX_MEM
    TMU1 --> TEX_MEM
    FIFO --> FBI
    PCI_INTERFACE --> REGISTERS
    REGISTERS --> FBI
    REGISTERS --> TMU0
    REGISTERS --> TMU1
    
    VGA --> FBI
    D2D --> FBI
    VIDEO --> FBI
    CMDFIFO --> FIFO
```

Sources: [bochs/iodev/display/voodoo.h:58-141](), [bochs/iodev/display/voodoo_data.h:121-262]()

### 3D Rendering Pipeline

The Voodoo 3D rendering pipeline processes triangles through several stages:

```mermaid
flowchart TD
    CMD["Command Processing<br>(Register Writes/FIFO)"]
    SETUP["Triangle Setup<br>(Compute Gradients)"]
    RASTER["Rasterization<br>(Convert to Fragments)"]
    
    subgraph "Per-Fragment Operations"
        TEX0["TMU0 Texturing"]
        TEX1["TMU1 Texturing<br>(Voodoo 2 only)"]
        COLOR["Color Combine"]
        FOG["Fog Processing"]
        ALPHA["Alpha Blending"]
        DEPTH["Depth (Z) Test"]
        MASK["Color/Depth Masking"]
    end
    
    FB["Framebuffer Write"]
    
    CMD --> SETUP
    SETUP --> RASTER
    RASTER --> TEX1
    TEX1 --> TEX0
    TEX0 --> COLOR
    COLOR --> FOG
    FOG --> ALPHA
    ALPHA --> DEPTH
    DEPTH --> MASK
    MASK --> FB
```

Sources: [bochs/iodev/display/voodoo_func.h:83-226](), [bochs/iodev/display/voodoo_data.h:121-262]()

### Banshee/Voodoo3 2D Acceleration

The Banshee and Voodoo3 models include a 2D graphics engine similar to the Cirrus Logic BitBLT engine:

| Operation | Description |
|-----------|-------------|
| Screen-to-Screen BLT | Copy between areas of video memory |
| Host-to-Screen BLT | Copy from system memory to video memory |
| Pattern Fill | Fill using pattern |
| Solid Fill | Fill with solid color |
| Line Drawing | Draw lines with various styles |
| Polygon Fill | Fill polygons |
| Color Expansion | Expand monochrome to color |
| Transparent BLT | Copy with transparency |

Sources: [bochs/iodev/display/banshee.cc:167-185](), [bochs/iodev/display/banshee.cc:1000-1200]()

### Hardware Cursor

Both the Voodoo Banshee/3 and Cirrus Logic adapters support hardware cursors:

| Feature | Cirrus Logic | Voodoo Banshee/3 |
|---------|--------------|------------------|
| Size | 64x64 | 32x32 or 64x64 |
| Color Modes | Monochrome | 2-color or ARGB |
| Positioning | X/Y registers | X/Y registers |
| Visibility | Enable/disable | Enable/disable |
| Hot Spot | Fixed | Programmable |

Sources: [bochs/iodev/display/banshee.cc:382-544](), [bochs/iodev/display/svga_cirrus.cc:88-91]()

## Register Interfaces

### Cirrus Logic Registers

The Cirrus Logic adapter uses the standard VGA register interface with extensions:

```mermaid
graph LR
    subgraph "I/O Port Access"
        SEQ_IDX["Sequencer Index<br>0x3C4"]
        SEQ_DATA["Sequencer Data<br>0x3C5"]
        GRC_IDX["Graphics Controller Index<br>0x3CE"]
        GRC_DATA["Graphics Controller Data<br>0x3CF"]
        CRTC_IDX["CRTC Index<br>0x3D4"]
        CRTC_DATA["CRTC Data<br>0x3D5"]
    end

    subgraph "Memory-Mapped Access"
        VGA_MMIO["VGA MMIO<br>0xB8000-0xB8FFF"]
        BLT_MMIO["BitBLT MMIO<br>0xB8000-0xB8FFF"]
    end

    subgraph "Memory Access"
        VGA_MEM["VGA Memory Window<br>0xA0000-0xAFFFF"]
        LFB["Linear Framebuffer<br>(PCI BAR0)"]
    end

    SEQ_IDX --> SEQ_DATA
    GRC_IDX --> GRC_DATA
    CRTC_IDX --> CRTC_DATA
```

Sources: [bochs/iodev/display/svga_cirrus.cc:107-165](), [bochs/iodev/display/svga_cirrus.cc:209-237]()

### Voodoo Registers

The Voodoo adapters use a different register interface:

```mermaid
graph TD
    subgraph "Voodoo 1/2 Interface"
        MEM_MAP["Memory-Mapped Registers<br>0xFC000000-0xFCFFFFFF"]
        LFB1["Linear Framebuffer<br>0xE0000000-0xE1FFFFFF"]
        TEX_MEM["Texture Memory<br>0xE4000000-0xE5FFFFFF"]
    end

    subgraph "Banshee/Voodoo3 Interface"
        IO_REG["I/O Registers<br>0x03D0-0x03DF"]
        MEM_REG["Memory-Mapped Registers<br>(PCI BAR0 + 0x800000)"]
        LFB2["Linear Framebuffer<br>(PCI BAR0)"]
        MMIO["2D/3D MMIO<br>(PCI BAR1)"]
    end
```

Key register groups for Voodoo:

| Address Range | Description |
|---------------|-------------|
| 0x000-0x03F | Triangle Setup |
| 0x040-0x07F | Triangle Gradients |
| 0x080-0x0FF | Triangle Drawing |
| 0x100-0x13F | Rendering Configuration |
| 0x140-0x17F | Stipple and Color Patterns |
| 0x1C0-0x1CF | FIFO Management |
| 0x200-0x23F | Video Timing (Voodoo 1/2) |
| 0x200-0x23F | 2D Registers (Banshee/3) |

Sources: [bochs/iodev/display/voodoo_data.h:121-262](), [bochs/iodev/display/voodoo.cc:93-174]()

## Implementation Details

### Cirrus Logic Implementation

The Cirrus Logic implementation is contained in the `bx_svga_cirrus_c` class, which extends the base `bx_vgacore_c` class. Key components include:

1. **Register Emulation**: Implements the extended Cirrus Logic registers
2. **BitBLT Engine**: Hardware-accelerated 2D operations
3. **Memory Management**: Bank switching and linear framebuffer access
4. **Hardware Cursor**: Cursor overlay on the display

The BitBLT engine supports various operations including screen-to-screen copies, pattern fills, color expansion, and transparent operations.

Sources: [bochs/iodev/display/svga_cirrus.cc:232-356](), [bochs/iodev/display/svga_cirrus.cc:1000-1200]()

### Voodoo Implementation

The Voodoo implementation is more complex, with several classes:

1. **bx_voodoo_base_c**: Base class for all Voodoo models
2. **bx_voodoo_1_2_c**: Implements Voodoo 1 and Voodoo 2
3. **bx_banshee_c**: Implements Voodoo Banshee and Voodoo 3
4. **bx_voodoo_vga_c**: VGA component for Banshee/Voodoo 3

The implementation includes:

1. **3D Rendering Pipeline**: Triangle setup, rasterization, texturing, etc.
2. **FIFO Management**: Command and data FIFO handling
3. **2D Acceleration**: For Banshee/Voodoo 3
4. **Memory Management**: Framebuffer, texture memory, and LFB

Sources: [bochs/iodev/display/voodoo.cc:93-174](), [bochs/iodev/display/banshee.cc:135-210]()

### Threading Model

The Voodoo implementation uses a separate thread for processing the command FIFO:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant FIFO as "FIFO Thread"
    participant Render as "Rendering"
    
    Main->>FIFO: Start FIFO Thread
    activate FIFO
    
    loop FIFO Processing
        Main->>FIFO: Write Command/Data
        FIFO->>FIFO: Wait for Commands
        FIFO->>Render: Process Command
        Render-->>FIFO: Complete Rendering
    end
    
    Main->>FIFO: Vertical Retrace
    FIFO->>Render: Swap Buffers
    Render-->>Main: Update Display
```

Sources: [bochs/iodev/display/voodoo.cc:180-243](), [bochs/iodev/display/voodoo.cc:523-531]()

## Configuration

### Cirrus Logic Configuration

To enable the Cirrus Logic adapter, set the following in the Bochs configuration:

```
display_library: x, options="gui_debug"
vga: extension=cirrus
```

For PCI mode (CL-GD5446):

```
pci: enabled=1, chipset=i440fx
vga: extension=cirrus
```

Sources: [bochs/iodev/display/svga_cirrus.cc:232-356]()

### Voodoo Configuration

To enable the Voodoo adapter, set the following in the Bochs configuration:

```
display_library: x, options="gui_debug"
vga: extension=voodoo
voodoo: enabled=1, model=voodoo1
```

Available models:
- voodoo1
- voodoo2
- banshee
- voodoo3

Sources: [bochs/iodev/display/voodoo.cc:93-117]()

## Performance Considerations

Both advanced graphics adapters have performance implications:

1. **Memory Usage**: 
   - Cirrus Logic: 2-4MB
   - Voodoo: 4-16MB

2. **CPU Overhead**:
   - BitBLT operations offload CPU for 2D operations
   - 3D rendering can be CPU-intensive, especially for complex scenes

3. **Threading**:
   - Voodoo uses a separate thread for command processing
   - Can impact multi-core performance

Sources: [bochs/iodev/display/voodoo.cc:180-243](), [bochs/iodev/display/svga_cirrus.cc:232-356]()

## Limitations and Known Issues

### Cirrus Logic Limitations

- Limited to 4MB of video memory
- Some advanced BitBLT modes not fully implemented
- No 3D acceleration

Sources: [bochs/iodev/display/svga_cirrus.cc:26-36]()

### Voodoo Limitations

- Voodoo 1/2:
  - No 2D acceleration
  - Limited to 800x600 resolution
  - Must be used with standard VGA

- Banshee/Voodoo3:
  - Some 2D acceleration features incomplete
  - Pattern stretching not fully implemented
  - Some pixel format conversions not supported

Sources: [bochs/iodev/display/banshee.cc:60-72](), [bochs/iodev/display/voodoo.cc:59-60]()

## Debugging

Both adapters support debugging through the Bochs debugger:

```
vgadump cirrus    # Dump Cirrus Logic state
vgadump voodoo    # Dump Voodoo state
```

The Voodoo implementation also includes extensive logging options that can be enabled by modifying the debug flags in `voodoo_func.h`.

Sources: [bochs/iodev/display/voodoo_func.h:47-59](), [bochs/iodev/display/svga_cirrus.cc:263-266]()

---

# Page: Storage Controllers

# Storage Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/aclocal.m4](bochs/aclocal.m4)
- [bochs/iodev/harddrv.cc](bochs/iodev/harddrv.cc)
- [bochs/iodev/harddrv.h](bochs/iodev/harddrv.h)

</details>



This page documents the storage controller emulation in Bochs, focusing on the implementation of IDE/ATA controllers and their attached storage devices (hard disks and CD-ROMs). For information about other I/O devices, see [Device Emulation](#4) and for specific details about display devices, see [Display and Graphics](#4.2).

## Overview

The storage controller subsystem in Bochs provides emulation of IDE/ATA controllers, allowing the emulated system to interact with virtualized hard disks and CD-ROM drives. The subsystem supports features like:

- Multiple IDE channels (primary and secondary)
- Master and slave devices on each channel
- Hard disk drive emulation using disk image files
- CD-ROM drive emulation
- ATA and ATAPI command processing
- PIO and DMA data transfer modes

Sources: [bochs/iodev/harddrv.h:21-274](), [bochs/iodev/harddrv.cc:1-110]()

## Architecture

The storage controller subsystem is organized around several key components that work together to provide the emulation functionality.

### Class Hierarchy

```mermaid
graph TD
    subgraph "Storage Controller Class Hierarchy"
        DevStub["bx_hard_drive_stub_c"]
        HardDrive["bx_hard_drive_c<br>(Main controller class)"]
        DevStub --> HardDrive
    end
    
    subgraph "Plugin System"
        Devices["bx_devices_c<br>(Device manager)"]
        Plugin["plugin_t<br>(Plugin system)"]
        Devices --> HardDrive
        Plugin --> HardDrive
    end
```

Sources: [bochs/iodev/harddrv.h:169-172](), [bochs/iodev/harddrv.cc:112-124]()

### Key Data Structures

The storage controller emulation consists of several nested data structures that represent the hardware components:

```mermaid
graph TD
    subgraph "Storage Controller Data Structures"
        HardDrive["bx_hard_drive_c"]
        Channel["channel_t[BX_MAX_ATA_CHANNEL]<br>(IDE channels)"]
        Drive["drive_t[2]<br>(Master/Slave)"]
        Controller["controller_t<br>(Device controller)"]
        HDD["hdimage<br>(Hard disk image)"]
        CDROM["cdrom_t<br>(CD-ROM device)"]
        ATAPI["atapi_t<br>(ATAPI command handler)"]
        Sense["sense_info_t<br>(ATAPI sense data)"]
        
        HardDrive --> Channel
        Channel --> Drive
        Drive --> Controller
        Drive --> HDD
        Drive --> CDROM
        Drive --> ATAPI
        Drive --> Sense
    end
```

Sources: [bochs/iodev/harddrv.h:232-267](), [bochs/iodev/harddrv.h:45-167](), [bochs/iodev/harddrv.h:109-123]()

## Storage Device Types

Bochs supports two primary types of storage devices connected to IDE controllers:

| Device Type | Identifier | Description |
|-------------|------------|-------------|
| Hard Disk   | IDE_DISK   | Emulates a standard ATA hard disk drive using a disk image file |
| CD-ROM      | IDE_CDROM  | Emulates an ATAPI CD-ROM drive |
| None        | IDE_NONE   | No device attached to the channel |

Each device type has specific initialization procedures and command handling behaviors:

### Hard Disk Drives

Hard disk drives are emulated using disk image files specified in the configuration. The system supports various disk geometries and translation modes:

1. **Image Initialization**: During startup, disk images are opened and their geometries (cylinders, heads, sectors per track) are obtained either from the image itself or from configuration.

2. **Geometry Handling**: 
   - Images with embedded geometry use their own CHS values
   - For images without geometry, the system either uses configured values or autodetects based on file size

3. **Translation Modes**: The system supports several BIOS translation modes to handle larger disks:
   - No translation (CHS)
   - LBA (Logical Block Addressing)
   - Large/ECHS (Extended CHS)
   - Recalculated CHS (RECHS)

```mermaid
flowchart TD
    subgraph "Hard Disk Initialization Flow"
        Config["Configuration Parameters<br>cylinders, heads, spt"]
        ImageOpen["Open Disk Image<br>hdimage->open()"]
        GeometryCheck{"Image Has<br>Geometry?"}
        UseImageGeom["Use Image Geometry<br>CHS from image"]
        AutoDetect{"Auto-detect<br>Enabled?"}
        CalcCylinders["Calculate Cylinders<br>Based on heads/spt"]
        UseConfigGeom["Use Configured Geometry"]
        
        Config --> ImageOpen
        ImageOpen --> GeometryCheck
        GeometryCheck -->|"Yes"| UseImageGeom
        GeometryCheck -->|"No"| AutoDetect
        AutoDetect -->|"Yes"| CalcCylinders
        AutoDetect -->|"No"| UseConfigGeom
    end
```

Sources: [bochs/iodev/harddrv.cc:293-361](), [bochs/iodev/harddrv.cc:519-534]()

### CD-ROM Drives

CD-ROM drives are emulated as ATAPI devices:

1. **Initialization**: CD-ROM devices are set up with ATAPI command support and sense information
   
2. **Media Management**: Support for media insertion/ejection and status tracking
   
3. **Command Processing**: ATAPI-specific command processing for CD-ROM operations

```mermaid
flowchart TD
    subgraph "CD-ROM Device Structure"
        CDROM["cdrom_t Structure"]
        Ready["ready: Media Present Flag"]
        Locked["locked: Media Lock Status"]
        CDDriver["cd: CD-ROM Driver Instance"]
        MaxLBA["max_lba: Maximum Logical Block"]
        CurrLBA["curr_lba: Current Position"]
        NextLBA["next_lba: Next Read Position"]
        Remaining["remaining_blocks: Transfer Count"]
        
        CDROM --> Ready
        CDROM --> Locked
        CDROM --> CDDriver
        CDROM --> MaxLBA
        CDROM --> CurrLBA
        CDROM --> NextLBA
        CDROM --> Remaining
    end
```

Sources: [bochs/iodev/harddrv.cc:368-431](), [bochs/iodev/harddrv.h:134-146](), [bochs/iodev/harddrv.h:148-153]()

## Controller Implementation

### Channel and Device Organization

```mermaid
graph TD
    subgraph "IDE Controller Organization"
        IDE["IDE Controller Emulation<br>bx_hard_drive_c"]
        Primary["Primary Channel<br>channels[0]"]
        Secondary["Secondary Channel<br>channels[1]"]
        
        MasterP["Master Device<br>drives[0]"]
        SlaveP["Slave Device<br>drives[1]"]
        
        MasterS["Master Device<br>drives[0]"]
        SlaveS["Slave Device<br>drives[1]"]
        
        IDE --> Primary
        IDE --> Secondary
        
        Primary --> MasterP
        Primary --> SlaveP
        
        Secondary --> MasterS
        Secondary --> SlaveS
        
        RegSet1["I/O Register Set 1<br>ioaddr1 (0x1F0-0x1F7)"]
        RegSet2["I/O Register Set 2<br>ioaddr2 (0x3F6-0x3F7)"]
        IRQ["Interrupt Line<br>irq (14/15)"]
        
        Primary --> RegSet1
        Primary --> RegSet2
        Primary --> IRQ
    end
```

Each IDE channel in Bochs is configured with two sets of I/O registers and an interrupt line:

1. **Primary I/O Register Set** (ioaddr1): Base address for data and control registers (typically 0x1F0-0x1F7 for primary channel)
2. **Secondary I/O Register Set** (ioaddr2): Additional control registers (typically 0x3F6-0x3F7 for primary channel)
3. **Interrupt Line** (irq): The interrupt line used for the channel (typically IRQ 14 for primary, IRQ 15 for secondary)

The I/O addresses and IRQ lines are configurable and are set up during initialization:

```mermaid
flowchart TD
    subgraph "Channel Initialization"
        Config["Read Channel Configuration<br>ata.X.resources"]
        Enabled{"Channel<br>Enabled?"}
        SetupIO["Configure I/O Addresses<br>ioaddr1, ioaddr2"]
        SetupIRQ["Configure IRQ Line<br>irq"]
        RegisterIRQ["Register IRQ Handler<br>DEV_register_irq()"]
        RegisterIO["Register I/O Handlers<br>DEV_register_ioread/write_handler()"]
        Skip["Skip Channel Setup"]
        
        Config --> Enabled
        Enabled -->|"Yes"| SetupIO
        Enabled -->|"No"| Skip
        SetupIO --> SetupIRQ
        SetupIRQ --> RegisterIRQ
        RegisterIRQ --> RegisterIO
    end
```

Sources: [bochs/iodev/harddrv.cc:183-207](), [bochs/iodev/harddrv.cc:215-236]()

### Controller Register Set

The ATA controller register set is implemented as follows:

| Register | I/O Address | Description |
|----------|-------------|-------------|
| Data | Base+0 | Data register for PIO transfers |
| Error/Features | Base+1 | Reports errors / sets features |
| Sector Count | Base+2 | Number of sectors to transfer |
| Sector Number | Base+3 | Starting sector number or LBA bits 0-7 |
| Cylinder Low | Base+4 | Cylinder bits 0-7 or LBA bits 8-15 |
| Cylinder High | Base+5 | Cylinder bits 8-15 or LBA bits 16-23 |
| Drive/Head | Base+6 | Drive select, head number or LBA bits 24-27 |
| Status/Command | Base+7 | Status register (read) / Command register (write) |
| Alt Status/Device Control | Base2+6 | Alternate status (read) / Device control (write) |

The controller status register contains several important bits that indicate the device state:

```mermaid
flowchart LR
    subgraph "Status Register Bits"
        Bit7["Bit 7: BUSY<br>Controller is busy"]
        Bit6["Bit 6: DRDY<br>Drive ready"]
        Bit5["Bit 5: DF<br>Write fault"]
        Bit4["Bit 4: DSC<br>Seek complete"]
        Bit3["Bit 3: DRQ<br>Data request"]
        Bit2["Bit 2: CORR<br>Corrected data"]
        Bit1["Bit 1: IDX<br>Index pulse"]
        Bit0["Bit 0: ERR<br>Error occurred"]
    end
```

The controller implementation maintains these status bits in the `controller_t` structure, which is updated during command execution:

```c
struct {
  bool busy;           // bit 7
  bool drive_ready;    // bit 6
  bool write_fault;    // bit 5
  bool seek_complete;  // bit 4
  bool drq;            // bit 3
  bool corrected_data; // bit 2
  bool index_pulse;    // bit 1
  bool err;            // bit 0
  unsigned index_pulse_count;
} status;
```

Sources: [bochs/iodev/harddrv.h:45-106](), [bochs/iodev/harddrv.cc:760-1137](), [bochs/iodev/harddrv.h:46-56]()

## Command Processing

The storage controller processes commands through a series of steps, depending on the command type and device type:

```mermaid
flowchart TD
    subgraph "Command Processing Flow"
        WritePort["Write to Command Register<br>write_handler()"] --> CommandParsing["Parse Command<br>current_command"]
        CommandParsing --> CommandType{"Command Type?"}
        
        CommandType -->|"ATA Commands"| ATACommand["Process ATA Command"]
        CommandType -->|"ATAPI Commands"| ATAPICommand["Process ATAPI Command<br>PACKET (0xA0)"]
        
        ATACommand --> DataPhase{"Data Transfer?"}
        ATAPICommand --> ATAPIPacket["Wait for ATAPI Packet<br>buffer_index >= PACKET_SIZE"]
        ATAPIPacket --> DataPhase
        
        DataPhase -->|"Yes"| Transfer["Data Transfer (PIO/DMA)<br>buffer handling"]
        DataPhase -->|"No"| Completion["Command Completion<br>status update"]
        
        Transfer --> Completion
        Completion --> Interrupt["Generate Interrupt<br>raise_interrupt()"]
    end
```

### ATA Command Handling

ATA commands are processed directly by the controller implementation:

1. Write to command register triggers command execution
2. Controller updates status registers (busy flag, etc.)
3. For data transfer commands, the emulation prepares data buffer
4. Data is transferred using PIO or DMA modes
5. Completion triggers an interrupt if not disabled

The most commonly used ATA commands include:

| Command | Code | Description |
|---------|------|-------------|
| READ SECTORS | 0x20 | Read sectors using PIO mode |
| READ SECTORS EXT | 0x24 | Read sectors using 48-bit LBA |
| WRITE SECTORS | 0x30 | Write sectors using PIO mode |
| WRITE SECTORS EXT | 0x34 | Write sectors using 48-bit LBA |
| READ MULTIPLE | 0xC4 | Read multiple sectors at once |
| WRITE MULTIPLE | 0xC5 | Write multiple sectors at once |
| READ DMA | 0xC8 | Read sectors using DMA |
| WRITE DMA | 0xCA | Write sectors using DMA |
| IDENTIFY DEVICE | 0xEC | Get device information |
| SET FEATURES | 0xEF | Set device features |
| EXECUTE DEVICE DIAGNOSTIC | 0x90 | Perform device diagnostic |
| DEVICE RESET | 0x08 | Reset device |

The command processing is implemented in the `write_handler` method, which handles writes to the command register and other controller registers:

```mermaid
flowchart TD
    subgraph "ATA Command Execution"
        WriteCmd["Write to Command Register<br>write_handler()"]
        CmdType{"Command<br>Type?"}
        ReadCmd["Read Command<br>(0x20, 0x24, 0xC4, etc.)"]
        WriteCmd["Write Command<br>(0x30, 0x34, 0xC5, etc.)"]
        IdentifyCmd["IDENTIFY DEVICE<br>(0xEC)"]
        
        WriteCmd --> CmdType
        CmdType -->|"Read"| ReadCmd
        CmdType -->|"Write"| WriteCmd
        CmdType -->|"Identify"| IdentifyCmd
        
        ReadCmd --> PrepBuffer["Prepare Buffer<br>ide_read_sector()"]
        WriteCmd --> WaitData["Wait for Data<br>buffer_index"]
        IdentifyCmd --> FillIdent["Fill Identity Data<br>identify_drive()"]
        
        PrepBuffer --> SetDRQ["Set DRQ<br>status.drq = 1"]
        WaitData --> WriteData["Write Data to Buffer<br>buffer[buffer_index]"]
        FillIdent --> SetDRQ
        
        WriteData --> CheckComplete{"Buffer<br>Full?"}
        CheckComplete -->|"Yes"| WriteToImage["Write to Disk Image<br>ide_write_sector()"]
        CheckComplete -->|"No"| Continue["Continue Receiving"]
        
        SetDRQ --> RaiseInt["Raise Interrupt<br>raise_interrupt()"]
        WriteToImage --> RaiseInt
    end
```

Sources: [bochs/iodev/harddrv.cc:662-718](), [bochs/iodev/harddrv.cc:1157-1644](), [bochs/iodev/harddrv.cc:1229-1302]()

### ATAPI Command Handling

ATAPI commands are processed differently:

1. The PACKET command (0xA0) initiates ATAPI command processing
2. The host sends a 12-byte command packet
3. The device (usually CD-ROM) processes the command
4. Data transfer occurs if needed
5. Status and sense information is updated
6. Completion triggers an interrupt

```mermaid
flowchart TD
    subgraph "ATAPI Command Processing"
        PacketCmd["PACKET Command (0xA0)<br>write_handler()"]
        WaitPacket["Wait for Command Packet<br>buffer_index"]
        PacketComplete{"Packet<br>Complete?"}
        ExtractCmd["Extract ATAPI Command<br>buffer[0]"]
        
        PacketCmd --> WaitPacket
        WaitPacket --> PacketComplete
        PacketComplete -->|"No"| WaitPacket
        PacketComplete -->|"Yes"| ExtractCmd
        
        ExtractCmd --> CmdType{"Command<br>Type?"}
        
        CmdType -->|"TEST UNIT READY<br>(0x00)"| TestReady["Check Media Status"]
        CmdType -->|"REQUEST SENSE<br>(0x03)"| ReqSense["Prepare Sense Data"]
        CmdType -->|"READ (10)<br>(0x28)"| ReadData["Read CD-ROM Data"]
        CmdType -->|"READ CAPACITY<br>(0x25)"| ReadCap["Get Medium Capacity"]
        CmdType -->|"PREVENT/ALLOW<br>(0x1E)"| LockMedia["Lock/Unlock Media"]
        
        TestReady --> UpdateStatus["Update Status<br>sense_key, asc"]
        ReqSense --> PrepBuffer["Prepare Response Buffer"]
        ReadData --> SetupRead["Setup Read Parameters<br>next_lba, remaining_blocks"]
        ReadCap --> FillCap["Fill Capacity Data"]
        LockMedia --> SetLock["Set locked Flag"]
        
        UpdateStatus --> RaiseInt["Raise Interrupt<br>raise_interrupt()"]
        PrepBuffer --> ReadyToSend["Ready to Send<br>ready_to_send_atapi()"]
        SetupRead --> StartRead["Start Read Operation<br>seek_timer()"]
        FillCap --> ReadyToSend
        SetLock --> RaiseInt
        
        ReadyToSend --> RaiseInt
        StartRead --> RaiseInt
    end
```

Common ATAPI commands include:

| Command | Code | Description |
|---------|------|-------------|
| TEST UNIT READY | 0x00 | Check if unit is ready |
| REQUEST SENSE | 0x03 | Get sense information |
| READ (10) | 0x28 | Read data from medium |
| READ (12) | 0xA8 | Read data with additional parameters |
| READ CAPACITY | 0x25 | Get medium capacity |
| READ CD | 0xBE | Read CD-specific formats |
| PREVENT/ALLOW MEDIUM REMOVAL | 0x1E | Lock/unlock medium |
| START/STOP UNIT | 0x1B | Start/stop media, load/eject |
| MODE SENSE | 0x5A | Get device parameters |
| GET EVENT STATUS NOTIFICATION | 0x4A | Get media change status |

The ATAPI command processing is implemented in the `write_handler` method when handling the PACKET command (0xA0):

Sources: [bochs/iodev/harddrv.cc:1304-1385](), [bochs/iodev/harddrv.cc:649-717](), [bochs/iodev/harddrv.cc:942-1022]()

## Data Transfer Mechanisms

Storage controllers in Bochs support two primary methods of data transfer:

### PIO (Programmed I/O) Mode

In PIO mode, data is transferred through the data register:

1. Host reads/writes the data register repeatedly
2. Controller manages the data buffer and counts the transferred bytes
3. Status register indicates when the data register is ready

```mermaid
flowchart TD
    subgraph "PIO Read Operation"
        ReadCmd["READ Command<br>(0x20, 0xC4, etc.)"]
        PrepBuffer["Prepare Data Buffer<br>ide_read_sector()"]
        SetDRQ["Set DRQ Flag<br>status.drq = 1"]
        RaiseInt["Raise Interrupt<br>raise_interrupt()"]
        
        ReadCmd --> PrepBuffer
        PrepBuffer --> SetDRQ
        SetDRQ --> RaiseInt
        
        HostRead["Host Reads Data Register<br>read_handler(0x1F0)"]
        GetData["Return Data from Buffer<br>buffer[buffer_index]"]
        IncIndex["Increment buffer_index"]
        CheckComplete{"Buffer<br>Complete?"}
        
        HostRead --> GetData
        GetData --> IncIndex
        IncIndex --> CheckComplete
        CheckComplete -->|"No"| HostRead
        CheckComplete -->|"Yes"| NextSector["Prepare Next Sector<br>or Clear DRQ"]
    end
```

The PIO data transfer is implemented in the `read_handler` method for read operations and in the `write_handler` method for write operations:

Sources: [bochs/iodev/harddrv.cc:760-894](), [bochs/iodev/harddrv.cc:1229-1302]()

### DMA (Direct Memory Access) Mode

In DMA mode, data is transferred directly to/from memory:

1. Host sets up DMA descriptors in memory
2. Controller reads/writes data directly to/from system memory
3. Completion is signaled by an interrupt

```mermaid
flowchart TD
    subgraph "DMA Operation"
        DMACmd["DMA Command<br>(0xC8, 0xCA, etc.)"]
        PrepBuffer["Prepare Data Buffer<br>ide_read_sector()"]
        SetDRQ["Set DRQ Flag<br>status.drq = 1"]
        
        DMACmd --> PrepBuffer
        PrepBuffer --> SetDRQ
        
        StartDMA["Start DMA Transfer<br>bmdma_start_transfer()"]
        TransferData["Transfer Data to/from Memory<br>bmdma_read/write_sector()"]
        CompleteTransfer["Complete Transfer<br>bmdma_complete()"]
        
        SetDRQ --> StartDMA
        StartDMA --> TransferData
        TransferData --> CompleteTransfer
        CompleteTransfer --> ClearBusy["Clear Busy Flag<br>status.busy = 0"]
        ClearBusy --> RaiseInt["Raise Interrupt<br>raise_interrupt()"]
    end
```

Bochs supports both Multi-word DMA (MDMA) and Ultra DMA (UDMA) modes for compatibility with real hardware. The controller tracks the supported and current DMA modes in the `mdma_mode` and `udma_mode` fields:

```c
Bit8u mdma_mode;  // Supported Multi-word DMA modes
Bit8u udma_mode;  // Supported Ultra DMA modes
```

Sources: [bochs/iodev/harddrv.h:90-91](), [bochs/iodev/harddrv.cc:685-688](), [bochs/iodev/harddrv.cc:175-179]()

## System Integration

### CMOS Integration

The storage controller updates the CMOS settings to provide BIOS access to drive information:

1. Hard drive types and geometries are stored in CMOS
2. Translation modes are configured in CMOS
3. BIOS uses this information during boot

```mermaid
flowchart TD
    subgraph "CMOS Configuration for Hard Drives"
        CheckCMOS{"Using CMOS<br>Image?"}
        SkipCMOS["Skip CMOS Setup<br>(Use CMOS Image)"]
        SetupHD0["Configure First HD<br>CMOS 0x19-0x23"]
        SetupHD1["Configure Second HD<br>CMOS 0x1A, 0x24-0x2C"]
        SetupTrans["Configure Translation<br>CMOS 0x39-0x3A"]
        
        CheckCMOS -->|"Yes"| SkipCMOS
        CheckCMOS -->|"No"| SetupHD0
        SetupHD0 --> SetupHD1
        SetupHD1 --> SetupTrans
        
        SetupHD0 --> HD0Regs["Set CMOS Registers:<br>- Type (0x19)<br>- Cylinders (0x1B-0x1C)<br>- Heads (0x1D)<br>- Sectors/Track (0x23)"]
        SetupHD1 --> HD1Regs["Set CMOS Registers:<br>- Type (0x1A)<br>- Cylinders (0x24-0x25)<br>- Heads (0x26)<br>- Sectors/Track (0x2C)"]
        SetupTrans --> TransMode["Set Translation Mode:<br>- None (0)<br>- LBA (1)<br>- Large (2)<br>- Recalculated (3)"]
    end
```

Sources: [bochs/iodev/harddrv.cc:448-562]()

### Interrupt Handling

Interrupts are used to signal command completion:

1. Each IDE channel has an IRQ line (typically IRQ 14 for primary, IRQ 15 for secondary)
2. Commands raise an interrupt when they complete
3. The interrupt can be disabled through the Device Control Register

```mermaid
flowchart TD
    subgraph "Interrupt Handling"
        CmdComplete["Command Completion"]
        CheckIRQDisable{"IRQ<br>Disabled?"}
        RaiseIRQ["Raise IRQ<br>DEV_pic_raise_irq()"]
        NoIRQ["Skip Interrupt"]
        ReadStatus["Read Status Register<br>read_handler(0x1F7)"]
        LowerIRQ["Lower IRQ<br>DEV_pic_lower_irq()"]
        
        CmdComplete --> CheckIRQDisable
        CheckIRQDisable -->|"No"| RaiseIRQ
        CheckIRQDisable -->|"Yes"| NoIRQ
        RaiseIRQ --> ReadStatus
        ReadStatus --> LowerIRQ
    end
```

The interrupt handling is implemented in the `raise_interrupt` method, which checks if interrupts are disabled before raising the IRQ:

```c
void bx_hard_drive_c::raise_interrupt(Bit8u channel)
{
  if (!BX_SELECTED_CONTROLLER(channel).control.disable_irq) {
    DEV_pic_raise_irq(BX_HD_THIS channels[channel].irq);
  }
}
```

Reading the status register automatically lowers the interrupt:

```c
if (port == 0x07) {
  DEV_pic_lower_irq(BX_HD_THIS channels[channel].irq);
}
```

Sources: [bochs/iodev/harddrv.cc:212-214](), [bochs/iodev/harddrv.cc:573-576](), [bochs/iodev/harddrv.cc:268-271](), [bochs/iodev/harddrv.cc:1117-1120]()

## Configuration

The storage controller configuration in Bochs allows for:

1. Enabling/disabling IDE channels
2. Setting I/O addresses and IRQ lines
3. Configuring attached devices (type, geometry, image file)
4. Setting translation modes and other parameters

For each device, you can configure:

| Setting | Description |
|---------|-------------|
| type | Device type (none, disk, cdrom) |
| mode | Image mode (flat, sparse, etc.) |
| path | Path to the disk/CD-ROM image file |
| cylinders, heads, spt | Geometry for disk images |
| sect_size | Sector size (typically 512 bytes) |
| translation | Address translation mode (none, lba, large, rechs) |
| biosdetect | BIOS detection method |
| status | Media status for CD-ROM (inserted/ejected) |
| journal | Journal file for undoable disk images |

```mermaid
flowchart TD
    subgraph "Storage Controller Configuration"
        Config["Bochs Configuration"]
        
        ChannelConfig["Channel Configuration<br>ata.X.resources"]
        DeviceConfig["Device Configuration<br>ata.X.master/slave"]
        
        ChannelParams["Channel Parameters:<br>- enabled<br>- ioaddr1<br>- ioaddr2<br>- irq"]
        DeviceParams["Device Parameters:<br>- type<br>- mode<br>- path<br>- cylinders/heads/spt<br>- translation<br>- status"]
        
        Config --> ChannelConfig
        Config --> DeviceConfig
        
        ChannelConfig --> ChannelParams
        DeviceConfig --> DeviceParams
        
        ChannelParams --> InitChannel["Initialize Channel<br>register I/O handlers"]
        DeviceParams --> InitDevice["Initialize Device<br>open image file"]
        
        InitChannel --> SetupInterrupts["Setup Interrupts<br>register IRQ handler"]
        InitDevice --> SetupGeometry["Setup Geometry<br>configure disk parameters"]
        
        SetupGeometry --> UpdateCMOS["Update CMOS<br>store disk information"]
    end
```

The configuration process is handled during initialization in the `init` method, which reads the configuration parameters and sets up the channels and devices accordingly:

Sources: [bochs/iodev/harddrv.cc:183-207](), [bochs/iodev/harddrv.cc:283-444](), [bochs/iodev/harddrv.cc:448-562]()

## Runtime Features

The storage controller implementation provides several runtime features:

1. **CD-ROM Media Change**: CD-ROM media can be changed at runtime
2. **Status Updates**: Status updates are reflected in the status bar
3. **Seek Time Emulation**: Realistic timing for disk operations

Sources: [bochs/iodev/harddrv.cc:725-746](), [bochs/iodev/harddrv.cc:649-718]()

---

# Page: Interrupt Controllers

# Interrupt Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/cpu/apic.cc](bochs/cpu/apic.cc)
- [bochs/cpu/apic.h](bochs/cpu/apic.h)
- [bochs/iodev/ioapic.cc](bochs/iodev/ioapic.cc)
- [bochs/iodev/ioapic.h](bochs/iodev/ioapic.h)
- [bochs/iodev/pic.cc](bochs/iodev/pic.cc)
- [bochs/iodev/pic.h](bochs/iodev/pic.h)

</details>



This document covers the implementation of interrupt controllers in Bochs, explaining the different interrupt controller types and how they work together to handle interrupts in the emulated x86 system. The focus is on the implementation of the 8259 PIC (Programmable Interrupt Controller), Local APIC (Advanced Programmable Interrupt Controller), and I/O APIC, their initialization, operation, and interaction within the emulator.

## Overview of Interrupt Controllers

The Bochs emulator implements three types of interrupt controllers to accurately emulate x86 systems:

1. **8259 PIC** - The legacy programmable interrupt controller used in early x86 systems, arranged in a master/slave configuration
2. **Local APIC** - Advanced controller integrated into each CPU, providing sophisticated interrupt handling and inter-processor communication
3. **I/O APIC** - System-level controller that routes external interrupts to the appropriate processor's Local APIC

These components form a comprehensive interrupt handling subsystem that supports both simple single-processor configurations and complex multi-processor systems.

```mermaid
flowchart TD
    subgraph "Hardware Devices"
        dev1["Device 1"]
        dev2["Device 2"]
        dev3["Device 3"]
    end

    subgraph "Interrupt Controllers"
        pic["8259 PIC<br>(bx_pic_c)"]
        ioapic["I/O APIC<br>(bx_ioapic_c)"]
        apic1["Local APIC 0<br>(bx_local_apic_c)"]
        apic2["Local APIC 1<br>(bx_local_apic_c)"]
    end

    subgraph "Processors"
        cpu0["CPU 0<br>(BX_CPU_C)"]
        cpu1["CPU 1<br>(BX_CPU_C)"]
    end

    dev1 --> pic
    dev2 --> pic
    dev1 --> ioapic
    dev2 --> ioapic
    dev3 --> ioapic
    
    pic --> cpu0
    ioapic --> apic1
    ioapic --> apic2
    
    apic1 --> cpu0
    apic2 --> cpu1
    
    apic1 <--> |"IPI<br>Inter-Processor<br>Interrupts"| apic2
```

Sources: [bochs/cpu/apic.h:23-48](), [bochs/iodev/ioapic.h:23-38](), [bochs/iodev/pic.h:21-57]()

## 8259 PIC Implementation

The 8259 PIC is the legacy interrupt controller found in original IBM PC architecture. Bochs implements it as a pair of chips in a master/slave configuration.

### Architecture

```mermaid
flowchart TD
    subgraph "Master PIC (IRQs 0-7)"
        m_imr["IMR<br>Interrupt Mask Register"]
        m_irr["IRR<br>Interrupt Request Register"]
        m_isr["ISR<br>In-Service Register"]
        m_ctrl["Control Logic"]
        m_ports["I/O Ports 0x20-0x21"]
    end

    subgraph "Slave PIC (IRQs 8-15)"
        s_imr["IMR<br>Interrupt Mask Register"]
        s_irr["IRR<br>Interrupt Request Register"]
        s_isr["ISR<br>In-Service Register"]
        s_ctrl["Control Logic"]
        s_ports["I/O Ports 0xA0-0xA1"]
    end

    irq0_7["IRQ 0-7<br>Devices"] --> m_irr
    irq8_15["IRQ 8-15<br>Devices"] --> s_irr
    
    s_ctrl --> |"IRQ 2"| m_irr
    
    m_ctrl <--> m_imr
    m_ctrl <--> m_irr
    m_ctrl <--> m_isr
    m_ctrl <--> m_ports
    
    s_ctrl <--> s_imr
    s_ctrl <--> s_irr
    s_ctrl <--> s_isr
    s_ctrl <--> s_ports
    
    m_ctrl --> |"INT"| cpu["CPU"]
```

Sources: [bochs/iodev/pic.cc:65-122](), [bochs/iodev/pic.h:32-56]()

### Implementation in Bochs

The 8259 PIC is implemented in the `bx_pic_c` class, which maintains the state for both master and slave PICs. Each PIC has:

- **IMR (Interrupt Mask Register)** - Masks (disables) specific interrupt lines
- **IRR (Interrupt Request Register)** - Shows pending interrupt requests
- **ISR (In-Service Register)** - Shows interrupts currently being serviced
- **Configuration settings** - Such as auto-EOI, priority modes, etc.

The PIC structure in Bochs contains the following key fields:

```
typedef struct {
  bool master;              // Whether this is the master or slave PIC
  Bit8u interrupt_offset;   // Vector offset (0x08 for master, 0x70 for slave)
  Bit8u imr;                // Interrupt mask register (1=masked)
  Bit8u isr;                // In-service register
  Bit8u irr;                // Interrupt request register
  Bit8u IRQ_in[8];          // State of each IRQ pin
  bool INT;                 // INT request pin of PIC
  Bit8u lowest_priority;    // Current lowest priority IRQ
  bool special_mask;        // Special mask mode
  bool auto_eoi;            // Automatic End Of Interrupt mode
  Bit8u edge_level;         // Bitmap for IRQ mode (0=edge, 1=level)
  // ... other configuration fields
} bx_pic_t;
```

Sources: [bochs/iodev/pic.h:32-56](), [bochs/iodev/pic.cc:77-121]()

### Interrupt Handling Process

The interrupt handling process in the 8259 PIC involves:

1. **IRQ assertion** - When a device raises an IRQ line, the corresponding bit in the IRR is set
2. **Priority evaluation** - PIC checks if the interrupt is masked (IMR) and compares priority with currently serviced interrupts (ISR)
3. **Interrupt signaling** - If appropriate, the PIC asserts the INT line to the CPU
4. **CPU acknowledgment** - CPU acknowledges with INTA cycles, PIC provides the vector
5. **Service and EOI** - CPU services the interrupt and sends EOI (End Of Interrupt) to the PIC when done

This procedure is implemented in functions like `pic_service()` and `IAC()` in the PIC class.

Sources: [bochs/iodev/pic.cc:550-663]()

## Local APIC

The Local APIC is an advanced interrupt controller integrated into each CPU. In Bochs, it's implemented in the `bx_local_apic_c` class.

### Architecture and Memory Map

The Local APIC uses memory-mapped registers starting at a base address (typically 0xFEE00000). It contains numerous registers for interrupt management, inter-processor communication, and timer control.

```mermaid
classDiagram
    class bx_local_apic_c {
        +bx_phy_address base_addr
        +unsigned mode
        +bool xapic
        +Bit32u xapic_ext
        +Bit32u apic_id
        +Bit32u apic_version_id
        +Bit32u task_priority
        +Bit32u ldr
        +Bit32u dest_format
        +Bit32u isr[8]
        +Bit32u tmr[8]
        +Bit32u irr[8]
        +Bit32u ier[8]
        +Bit32u error_status
        +Bit32u lvt[APIC_LVT_ENTRIES]
        +bool timer_active
        +Bit32u timer_initial
        +Bit32u timer_current
        +deliver(vector, delivery_mode, trig_mode)
        +trigger_irq(vector, trig_mode, bypass_irr_isr)
        +acknowledge_int()
        +service_local_apic()
        +write_spurious_interrupt_register(value)
        +receive_EOI(value)
        +receive_SEOI(vec)
        +set_tsc_deadline(value)
    }
```

Key registers include:
- **ID Register** - Stores the Local APIC ID (0x020)
- **Task Priority Register (TPR)** - Controls task priority (0x080)
- **Interrupt Command Register (ICR)** - Controls IPI sending (0x300/0x310)
- **LVT Registers** - Control local interrupt sources (0x320-0x370)
- **Timer Registers** - Control the local timer (0x380-0x3E0)

Sources: [bochs/cpu/apic.h:138-293](), [bochs/cpu/apic.cc:172-213]()

### Interrupt Delivery Modes

The Local APIC supports various interrupt delivery modes that define how interrupts are delivered:

| Delivery Mode | Value | Description |
|---------------|-------|-------------|
| Fixed | 0 | Deliver to processor(s) in destination field |
| Lowest Priority | 1 | Deliver to processor with lowest priority |
| SMI | 2 | System Management Interrupt |
| NMI | 4 | Non-Maskable Interrupt |
| INIT | 5 | INIT IPI (resets processor) |
| SIPI | 6 | Startup IPI (starts processor execution) |
| ExtINT | 7 | External Interrupt from 8259 PIC |

These modes are defined in the code as enumeration values.

Sources: [bochs/cpu/apic.h:115-125](), [bochs/cpu/apic.cc:829-862]()

### Interrupt Handling Process

```mermaid
flowchart TD
    ext["External Interrupt<br>or IPI"] --> irr["Set bit in IRR<br>(Interrupt Request Register)<br>trigger_irq()"]
    irr --> check["service_local_apic()<br>Check priorities"]
    check --> masked{"Is interrupt<br>masked?"}
    masked -->|"Yes"| end["End - No interrupt"]
    masked -->|"No"| priority{"Higher priority<br>than current?"}
    priority -->|"No"| end
    priority -->|"Yes"| intr["Assert INTR to CPU<br>signal_event(BX_EVENT_PENDING_LAPIC_INTR)"]
    intr --> ack["CPU Acknowledges<br>acknowledge_int()"]
    ack --> isr["Move from IRR to ISR<br>(In-Service Register)"]
    ack --> deliver["Deliver vector to CPU"]
    deliver --> exec["CPU executes<br>interrupt handler"]
    exec --> eoi["EOI from CPU<br>receive_EOI() or receive_SEOI()"]
    eoi --> clear["Clear bit in ISR<br>service next interrupt"]
```

The Local APIC maintains several registers to track interrupt status:
- **IRR (Interrupt Request Register)** - Tracks pending interrupts
- **ISR (In-Service Register)** - Tracks interrupts being serviced
- **TMR (Trigger Mode Register)** - Indicates level-triggered (vs. edge-triggered) interrupts

Sources: [bochs/cpu/apic.cc:801-926](), [bochs/cpu/apic.cc:718-761]()

### Local APIC Timer

The Local APIC includes a programmable timer that can generate periodic or one-shot interrupts. It has:

- **Initial Count Register** - Sets timer value
- **Current Count Register** - Current timer count (read-only)
- **Divide Configuration Register** - Controls the timer frequency
- **LVT Timer Register** - Controls timer interrupt delivery

The timer can operate in periodic or one-shot mode and is implemented using Bochs' internal timing system.

Sources: [bochs/cpu/apic.cc:1029-1167]()

### Inter-Processor Interrupts (IPIs)

Local APICs can send interrupts to other processors using Inter-Processor Interrupts (IPIs). This is done by writing to the Interrupt Command Register (ICR).

IPIs can be sent with various delivery modes (as listed above) and can target:
- A specific processor (Physical destination mode)
- A group of processors (Logical destination mode)
- All processors (Broadcast)
- All processors except self

This mechanism is essential for SMP functionality, allowing processors to communicate with each other.

Sources: [bochs/cpu/apic.cc:653-697]()

## I/O APIC

The I/O APIC is responsible for routing interrupts from peripheral devices to the appropriate Local APIC.

### Architecture

```mermaid
classDiagram
    class bx_ioapic_c {
        +bool enabled
        +bx_phy_address base_addr
        +Bit32u id
        +Bit32u ioregsel
        +Bit32u intin
        +Bit32u irr
        +bx_io_redirect_entry_t ioredtbl[BX_IOAPIC_NUM_PINS]
        +set_enabled(enabled, base_offset)
        +set_irq_level(int_in, level)
        +receive_eoi(vector)
        +service_ioapic()
        +read_aligned(address)
        +write_aligned(address, value)
    }
    
    class bx_io_redirect_entry_t {
        +Bit32u lo
        +Bit32u hi
        +destination()
        +is_masked()
        +trigger_mode()
        +remote_irr()
        +pin_polarity()
        +delivery_status()
        +destination_mode()
        +delivery_mode()
        +vector()
        +set_delivery_status()
        +clear_delivery_status()
    }
    
    bx_ioapic_c --> bx_io_redirect_entry_t : contains
```

The I/O APIC has a memory-mapped interface starting at 0xFEC00000 and contains:
- A register select register (IOREGSEL)
- A data register (IOWIN)
- A set of redirection table entries (one per interrupt pin)

Sources: [bochs/iodev/ioapic.h:39-112](), [bochs/iodev/ioapic.cc:124-156]()

### Redirection Table

The key component of the I/O APIC is its redirection table, which controls how interrupts are routed. Each entry contains:

- **Vector** - Interrupt vector delivered to the target processor
- **Delivery Mode** - How the interrupt should be delivered (fixed, lowest priority, etc.)
- **Destination Mode** - Physical (specific processor) or logical (group of processors)
- **Delivery Status** - Whether the interrupt is pending delivery
- **Polarity** - Active high or active low
- **Trigger Mode** - Edge-triggered or level-triggered
- **Mask** - Whether the interrupt is masked (disabled)
- **Destination** - Target processor ID(s)

The I/O APIC redirection table entry is implemented as a class with accessor methods:

```
class bx_io_redirect_entry_t {
  Bit32u hi, lo;  // High and low 32 bits of the 64-bit entry

public:
  Bit8u destination() const { return (Bit8u)(hi >> 24); }
  bool is_masked() const { return (bool)((lo >> 16) & 1); }
  Bit8u trigger_mode() const { return (Bit8u)((lo >> 15) & 1); }
  bool remote_irr() const { return (bool)((lo >> 14) & 1); }
  Bit8u pin_polarity() const { return (Bit8u)((lo >> 13) & 1); }
  bool delivery_status() const { return (bool)((lo >> 12) & 1); }
  Bit8u destination_mode() const { return (Bit8u)((lo >> 11) & 1); }
  Bit8u delivery_mode() const { return (Bit8u)((lo >> 8) & 7); }
  Bit8u vector() const { return (Bit8u)(lo & 0xff); }
  
  void set_delivery_status() { lo |= (1<<12); }
  void clear_delivery_status() { lo &= ~(1<<12); }
  // ... other methods
};
```

Sources: [bochs/iodev/ioapic.h:39-72](), [bochs/iodev/ioapic.cc:101-119]()

### Interrupt Routing Process

When a device raises an interrupt, the I/O APIC:

1. Sets the corresponding bit in its internal IRR
2. Consults the redirection table entry for that interrupt
3. Formats an interrupt message based on the redirection entry
4. Delivers the message to the target Local APIC(s) via the APIC bus
5. Tracks delivery status and re-delivers if needed

This process is implemented in the `service_ioapic()` method.

Sources: [bochs/iodev/ioapic.cc:299-334]()

## APIC Bus and System Integration

The APIC bus is a logical communication channel connecting the I/O APIC and Local APICs.

### Interrupt Message Delivery

```mermaid
flowchart TD
    subgraph "Message Components"
        vector["Vector<br>(0-255)"]
        dest["Destination<br>(APIC ID or Logical Address)"]
        dm["Delivery Mode<br>(Fixed, Lowest Priority, etc.)"]
        tm["Trigger Mode<br>(Edge or Level)"]
        ldm["Destination Mode<br>(Physical or Logical)"]
        level["Level<br>(for Level-triggered)"]
    end
    
    device["Device"] --> ioapic["I/O APIC<br>service_ioapic()"]
    ioapic --> |"Format Message"| bus["APIC Bus<br>apic_bus_deliver_interrupt()"]
    
    vector --> bus
    dest --> bus
    dm --> bus
    tm --> bus
    ldm --> bus
    level --> bus
    
    bus --> lapic["Target Local APIC(s)<br>deliver()"]
    lapic --> cpu["Target CPU<br>signal_event()"]
```

The APIC bus delivery functions are implemented in the following files:
- `apic_bus_deliver_interrupt()` - Delivers to specific destination
- `apic_bus_deliver_lowest_priority()` - Delivers to processor with lowest priority
- `apic_bus_broadcast_interrupt()` - Delivers to all processors

Sources: [bochs/cpu/apic.cc:44-147](), [bochs/iodev/ioapic.cc:299-334]()

### EOI (End of Interrupt) Processing

End of Interrupt processing is critical for completing the interrupt cycle:

1. When a CPU finishes processing an interrupt, it writes to the Local APIC's EOI register
2. The Local APIC clears the corresponding bit in its ISR
3. If the interrupt was level-triggered, the Local APIC sends an EOI message to the I/O APIC
4. The I/O APIC clears its internal state for that interrupt

This process is implemented in the `receive_EOI()` method of the Local APIC and the `receive_eoi()` method of the I/O APIC.

Sources: [bochs/cpu/apic.cc:718-739](), [bochs/iodev/ioapic.cc:294-297]()

## Interaction with CPU

The interrupt controllers interact with the CPU primarily through:

1. **INTR Signal** - 8259 PIC and Local APIC can assert the CPU's INTR line
2. **Interrupt Vectors** - The controllers provide interrupt vectors to the CPU
3. **EOI Writing** - CPU writes to EOI registers to signal completion
4. **Memory-Mapped Access** - CPU reads/writes APIC registers via memory access

The integration is implemented through the `BX_CPU_C` class which connects to the interrupt controllers.

Sources: [bochs/cpu/apic.cc:172-213](), [bochs/cpu/apic.cc:902-926]()

## Summary

The interrupt controllers in Bochs provide a comprehensive implementation of x86 interrupt handling systems, supporting everything from legacy 8259 PIC operation to modern multi-processor configurations with Local APICs and I/O APICs. This implementation includes all the key features of these controllers, such as interrupt prioritization, inter-processor communication, and the various delivery modes required for x86 system operation.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/gui/gui.cc](bochs/gui/gui.cc)
- [bochs/gui/gui.h](bochs/gui/gui.h)
- [bochs/gui/rfb.cc](bochs/gui/rfb.cc)
- [bochs/gui/sdl.cc](bochs/gui/sdl.cc)
- [bochs/gui/sdl2.cc](bochs/gui/sdl2.cc)
- [bochs/gui/vncsrv.cc](bochs/gui/vncsrv.cc)
- [bochs/gui/win32.cc](bochs/gui/win32.cc)
- [bochs/gui/wx.cc](bochs/gui/wx.cc)
- [bochs/gui/x.cc](bochs/gui/x.cc)

</details>



This document provides an overview of the Bochs user interface system, which is responsible for displaying the emulated machine's output and handling user input. The UI system in Bochs offers a flexible architecture that supports multiple display implementations while providing a consistent interface for interacting with the emulator.

## Overview

The Bochs UI system is built around a pluggable architecture that allows different GUI implementations to be selected at runtime. Each GUI implementation handles:

1. Display of VGA output (text and graphics modes)
2. Keyboard and mouse input
3. Status indicators and control buttons 
4. Clipboard operations

```mermaid
graph TD
    subgraph "GUI Architecture"
        bx_gui_c["bx_gui_c (Base Class)"]
        
        win32["bx_win32_gui_c (Windows)"]
        x11["bx_x_gui_c (X11)"]
        sdl["bx_sdl_gui_c (SDL)"]
        sdl2["bx_sdl2_gui_c (SDL2)"]
        wx["bx_wx_gui_c (wxWidgets)"]
        rfb["bx_rfb_gui_c (RFB/VNC)"]
        
        bx_gui_c --> win32
        bx_gui_c --> x11
        bx_gui_c --> sdl
        bx_gui_c --> sdl2
        bx_gui_c --> wx
        bx_gui_c --> rfb
        
        keymap["bx_keymap_c (Keyboard Mapping)"]
        bx_gui_c --- keymap
    end
```

Sources: [gui/gui.h:126-405](), [gui/gui.cc:137-168]()

## Core Interface Components

### GUI Base Class

The `bx_gui_c` class defined in `gui.h` provides the abstract interface that all GUI implementations must implement. It contains both virtual methods that must be overridden by specific implementations and common functionality that works across all implementations.

Key components of the base class include:

- Virtual methods for initialization, display updates, and event handling
- Common functionality for headerbar and statusbar management
- Methods for palette manipulation and dimension updates
- Keyboard and mouse handling capabilities

```mermaid
classDiagram
    class bx_gui_c {
        +specific_init(int argc, char** argv, unsigned header_bar_y)
        +text_update(Bit8u* old_text, Bit8u* new_text, ...)
        +graphics_tile_update(Bit8u* tile, unsigned x, unsigned y)
        +handle_events()
        +flush()
        +clear_screen()
        +palette_change(Bit8u index, Bit8u r, Bit8u g, Bit8u b)
        +dimension_update(unsigned x, unsigned y, ...)
        +mouse_enabled_changed_specific(bool val)
        +exit()
        +set_display_mode(disp_mode_t newmode)
        +statusbar_setitem_specific(int element, bool active, bool w)
        +get_toggle_info()
        +mouse_toggle_check(Bit32u key, bool pressed)
    }
    
    class bx_win32_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_x_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_sdl_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_sdl2_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_wx_gui_c {
        <<implements bx_gui_c>>
    }
    
    class bx_rfb_gui_c {
        <<implements bx_gui_c>>
    }
    
    bx_gui_c <|-- bx_win32_gui_c
    bx_gui_c <|-- bx_x_gui_c
    bx_gui_c <|-- bx_sdl_gui_c
    bx_gui_c <|-- bx_sdl2_gui_c
    bx_gui_c <|-- bx_wx_gui_c
    bx_gui_c <|-- bx_rfb_gui_c
```

Sources: [gui/gui.h:126-405](), [gui/gui.cc:137-168]()

### Headerbar

The headerbar is a common UI element across all GUI implementations that provides buttons for controlling the emulator. The headerbar typically includes:

- Floppy drive status and eject buttons
- CD-ROM status and eject buttons
- Mouse capture toggle
- Power/reset buttons
- Screenshot capability
- Clipboard operations (copy/paste)
- Configuration access

```mermaid
graph LR
    subgraph "Headerbar Layout"
        direction LR
        A["Floppy A"] --- B["Floppy B"]
        B --- C["CD-ROM"]
        C --- D["Mouse"]
        D --- E["..."]
        E --- F["User"]
        F --- G["Copy"]
        G --- H["Paste"]
        H --- I["Snapshot"]
        I --- J["Config"]
        J --- K["Save/Restore"]
        K --- L["Reset"]
        L --- M["Power"]
    end
```

Sources: [gui/gui.cc:215-322](), [gui/gui.h:280-298]()

### Statusbar

The statusbar displays indicators for various system states and activities. It appears at the bottom of the GUI window and can show:

- Device activity indicators (disk, network)
- LED indicators (Caps Lock, Num Lock, Scroll Lock)
- Performance information (IPS - Instructions Per Second)
- Custom status messages

The statusbar is implemented using a simple text-based approach with optional highlighting for active indicators.

```mermaid
graph LR
    subgraph "Statusbar Components"
        direction LR
        A["Mouse Status"] --- B["IPS Display"]
        B --- C["Disk Activity"]
        C --- D["Network Activity"]
        D --- E["USB Activity"]
        E --- F["Caps Lock"]
        F --- G["Num Lock"]
        G --- H["Scroll Lock"]
    end
```

Sources: [gui/gui.cc:343-444](), [gui/win32.cc:1056-1075](), [gui/x.cc:391-430](), [gui/sdl.cc:122-183]()

## Display System

Bochs supports two primary display modes:

1. **Text Mode**: Character-based display using a bitmap font
2. **Graphics Mode**: Pixel-based display for graphical output

### Text Mode

In text mode, the display is updated by drawing characters from a bitmap font. The base implementation includes:

- Character drawing with foreground and background colors
- Cursor rendering
- Support for text attributes (blinking, underline, etc.)
- Character set selection

Each GUI implementation renders text using platform-specific methods while following the common interface.

```mermaid
graph TD
    subgraph "Text Mode Display Pipeline"
        VGA_TEXT["VGA Text Buffer"] -->|character data| TEXT_UPDATE["text_update()"]
        TEXT_UPDATE -->|character info| DRAW_CHAR["draw_char()"]
        DRAW_CHAR -->|bitmap rendering| SCREEN["Screen Update"]
        VGA_CHARMAP["VGA Character Map"] -->|font data| DRAW_CHAR
    end
```

Sources: [gui/gui.h:156-158](), [gui/win32.cc:52-54](), [gui/x.cc:64-67](), [gui/gui.cc:198-202]()

### Graphics Mode

In graphics mode, the display is updated using bit-mapped graphics. The interface provides methods for:

- Tile-based updates for efficiency
- Full-screen updates when necessary
- Support for different color depths (8bpp, 16bpp, 24bpp, 32bpp)
- Dynamic resolution changes

```mermaid
flowchart TD
    VGA["VGA Emulation"] -->|bitmap data| GUI["GUI Implementation"]
    GUI -->|update request| REFRESH["Screen Refresh"]
    GUI -->|palette changes| COLOR["Color Translation"]
    GUI -->|dimension changes| RESIZE["Window Resize"]
    REFRESH --> DISPLAY["Physical Display"]
    COLOR --> DISPLAY
    RESIZE --> DISPLAY
```

Sources: [gui/gui.cc:203-204](), [gui/gui.h:136-137](), [gui/gui.h:342-348]()

## Input Handling

### Keyboard

The keyboard subsystem handles user keyboard input and translates it to the appropriate scancodes for the emulated machine. Key components include:

- Keyboard mapping between host and guest
- Support for international keyboards
- Modifier key handling (Shift, Ctrl, Alt)
- Special key combinations for GUI control

The `bx_keymap_c` class provides mapping between host key codes and Bochs internal key codes.

```mermaid
graph TD
    subgraph "Keyboard Input Flow"
        HOST_KEY["Host Key Event"] -->|platform specific| GUI_KEY["GUI Key Handler"]
        GUI_KEY -->|key_event()| KEYMAP["bx_keymap_c"]
        KEYMAP -->|BX_KEY_* codes| KBD_CTRL["Keyboard Controller"]
        KBD_CTRL -->|scancodes| GUEST_OS["Guest OS"]
        
        MOD_KEYS["Modifier Keys"] -->|set_modifier_keys()| GUI_KEY
    end
```

Sources: [gui/keymap.cc:39-108](), [gui/win32.cc:216-477](), [gui/x.cc:174-295](), [gui/gui.cc:191-192](), [gui/gui.cc:783-809]()

### Mouse

The mouse handling system manages:

- Mouse movement (relative and absolute modes)
- Button clicks
- Mouse wheel events
- Mouse capture (confining the mouse to the emulator window)
- Mouse toggle shortcuts to release capture

A key feature is the mouse capture mode, which can be toggled using configurable key combinations:

```mermaid
graph TD
    subgraph "Mouse Toggle Options"
        TOGGLE_METHOD["toggle_method"] -->|BX_MOUSE_TOGGLE_CTRL_MB| CTRL_MB["CTRL + Middle Button"]
        TOGGLE_METHOD -->|BX_MOUSE_TOGGLE_CTRL_F10| CTRL_F10["CTRL + F10"]
        TOGGLE_METHOD -->|BX_MOUSE_TOGGLE_CTRL_ALT| CTRL_ALT["CTRL + ALT"]
        TOGGLE_METHOD -->|BX_MOUSE_TOGGLE_CTRL_ALT_G| CTRL_ALT_G["CTRL + ALT + G"]
        TOGGLE_METHOD -->|BX_MOUSE_TOGGLE_F12| F12["F12"]
    end
```

Sources: [gui/gui.cc:729-775](), [gui/win32.cc:433-571](), [gui/x.cc:132-136](), [gui/gui.h:68-83](), [gui/gui.cc:192-214]()

## GUI Implementations

### Win32 (Windows)

The Windows GUI implementation (`bx_win32_gui_c`) provides native Windows support using the Win32 API. It offers:

- Hardware acceleration where available
- Native clipboard integration
- Windows-specific keyboard mapping
- Multiple window support
- Headerbar and statusbar implementation using Windows controls

```mermaid
graph TD
    subgraph "Win32 GUI Components"
        WIN_MAIN["stInfo.mainWnd (Main Window)"]
        WIN_SIM["stInfo.simWnd (Simulation Window)"]
        WIN_TB["hwndTB (Toolbar)"]
        WIN_SB["hwndSB (Status Bar)"]
        
        WIN_MAIN --> WIN_SIM
        WIN_MAIN --> WIN_TB
        WIN_MAIN --> WIN_SB
        
        WIN_PROC["mainWndProc()"] -->|window messages| WIN_MAIN
        SIM_PROC["simWndProc()"] -->|window messages| WIN_SIM
        
        UI_THREAD["UIThread()"] -->|creates| WIN_MAIN
    end
```

Sources: [gui/win32.cc:47-62](), [gui/win32.cc:138-205](), [gui/win32.cc:906-1056](), [gui/win32.cc:1086-1180]()

### X11 (Unix/Linux)

The X11 implementation (`bx_x_gui_c`) provides GUI support for Unix-like systems with X Window System:

- Standard X11 event handling
- Support for various X11 visual types
- X11 clipboard integration
- Support for XRandR extension

```mermaid
graph TD
    subgraph "X11 GUI Components"
        X_DISPLAY["bx_x_display"]
        X_WIN["win (X Window)"]
        X_GC["gc (Graphics Context)"]
        X_COLORMAP["default_cmap"]
        
        X_DISPLAY --> X_WIN
        X_DISPLAY --> X_GC
        X_DISPLAY --> X_COLORMAP
        
        X_EVENT["XEvent"] -->|event handling| X_WIN
        X_BITMAP["XCreateBitmapFromData()"] -->|headerbar buttons| X_WIN
    end
```

Sources: [gui/x.cc:59-74](), [gui/x.cc:98-166](), [gui/x.cc:577-1056]()

### SDL and SDL2

The SDL implementations (`bx_sdl_gui_c` and `bx_sdl2_gui_c`) provide cross-platform support using the Simple DirectMedia Layer:

- Hardware acceleration where available
- Cross-platform compatibility
- Support for fullscreen mode
- Gamepad/joystick support in some configurations

```mermaid
graph TD
    subgraph "SDL GUI Components"
        SDL_WINDOW["window (SDL2) / sdl_screen (SDL)"]
        SDL_SURFACE["sdl_screen / sdl_fullscreen"]
        SDL_EVENTS["SDL_Event handling"]
        
        SDL_WINDOW --> SDL_SURFACE
        SDL_EVENTS -->|input processing| SDL_WINDOW
        
        SDL_TOGGLE["sdl_fullscreen_toggle"] -->|switch mode| SDL_WINDOW
    end
```

Sources: [gui/sdl.cc:47-62](), [gui/sdl2.cc:46-61](), [gui/sdl.cc:87-120](), [gui/sdl2.cc:87-128]()

### wxWidgets

The wxWidgets implementation (`bx_wx_gui_c`) is unique as it provides both:
1. A display window for the emulation
2. A configuration interface for setting up Bochs

```mermaid
graph TD
    subgraph "wxWidgets Implementation"
        wxApp["MyApp (wxApp)"]
        wxFrame["MyFrame (wxFrame)"]
        wxPanel["MyPanel (Emulation Display)"]
        
        wxDialogs["Configuration Dialogs"]
        simThread["SimThread (Emulation Thread)"]
        
        wxApp --> wxFrame
        wxFrame --> wxPanel
        wxFrame --> wxDialogs
        wxFrame --> simThread
        
        simThread --> bx_wx_gui["bx_wx_gui_c"]
        bx_wx_gui --> wxPanel
        
        wxScreen["wxScreen (framebuffer)"] -->|display data| wxPanel
        wxPanel -->|OnPaint()| wxScreen
    end
```

Sources: [gui/wx.cc:88-102](), [gui/wxmain.cc:146-155](), [gui/wx.cc:122-152](), [gui/wx.cc:211-227]()

### Remote Display (RFB/VNC)

Bochs supports remote display using RFB (Remote Framebuffer) protocol through the `bx_rfb_gui_c` implementation:

- Standard VNC protocol support
- Network-accessible display
- Optional security features
- Support for various VNC clients

```mermaid
graph TD
    subgraph "RFB/VNC Implementation"
        RFB_SERVER["RFB Server Socket"]
        RFB_CLIENT["Client Connection"]
        RFB_SCREEN["rfbScreen (framebuffer)"]
        
        RFB_SERVER -->|accept| RFB_CLIENT
        RFB_CLIENT -->|HandleRfbClient()| RFB_PROTOCOL["RFB Protocol Handler"]
        RFB_PROTOCOL -->|SendUpdate()| RFB_SCREEN
        
        RFB_EVENTS["rfbKeyboardEvent[]"] -->|input events| RFB_PROTOCOL
    end
```

Sources: [gui/rfb.cc:52-70](), [gui/rfb.cc:104-173](), [gui/rfb.cc:182-197]()

## Clipboard Integration

Bochs provides clipboard integration allowing text to be copied and pasted between the host and guest systems:

- Copy text from emulator to host clipboard
- Paste text from host clipboard to emulator
- Graphical and text mode support
- Unicode text support in some implementations

```mermaid
graph TD
    subgraph "Clipboard Operations"
        COPY_HANDLER["copy_handler()"] -->|make_text_snapshot()| TEXT_BUFFER["Text Snapshot"]
        TEXT_BUFFER -->|set_clipboard_text()| HOST_CLIPBOARD["Host Clipboard"]
        
        PASTE_HANDLER["paste_handler()"] -->|get_clipboard_text()| HOST_CLIPBOARD
        HOST_CLIPBOARD -->|DEV_kbd_paste_bytes()| GUEST_KBD["Guest Keyboard"]
    end
```

Sources: [gui/gui.cc:494-516](), [gui/gui.cc:685-701](), [gui/gui.cc:519-540]()

## Mouse Modes

Bochs supports two mouse modes:

1. **Relative Mode**: Mouse movements are captured as relative deltas (traditional mode)
2. **Absolute Mode**: Mouse position is translated directly to guest coordinates (useful for modern operating systems)

The absolute mouse mode is particularly useful for operating systems that support USB tablet devices, providing a more natural pointing experience without requiring mouse capture.

```mermaid
graph TD
    subgraph "Mouse Mode Implementation"
        SET_MODE["set_mouse_mode_absxy()"] -->|mode parameter| GUI_IMPL["GUI Implementation"]
        GUI_IMPL -->|true| ABS_MODE["Absolute Mode (USB Tablet)"]
        GUI_IMPL -->|false| REL_MODE["Relative Mode (PS/2 Mouse)"]
        
        ABS_MODE -->|direct coordinates| GUEST_OS["Guest OS"]
        REL_MODE -->|movement deltas| GUEST_OS
    end
```

Sources: [gui/gui.h:184](), [gui/win32.cc:58](), [gui/x.cc:74](), [gui/sdl.cc:58](), [gui/wx.cc:98]()

## Command Mode and GUI Console

Bochs provides a command mode and GUI console for interacting with the emulator:

- Command mode allows executing Bochs commands without using the debugger
- GUI console provides a text interface within the GUI window
- Both features are accessible through keyboard shortcuts

```mermaid
graph TD
    subgraph "Command Mode and Console"
        CMD_MODE["command_mode"] -->|set_command_mode()| GUI_IMPL["GUI Implementation"]
        GUI_CONSOLE["console"] -->|console_refresh()| GUI_IMPL
        
        KEY_EVENT["Key Event"] -->|F7 key| CMD_MODE
        GUI_CONSOLE -->|bx_printf()| CONSOLE_OUT["Console Output"]
        GUI_CONSOLE -->|bx_gets()| CONSOLE_IN["Console Input"]
    end
```

Sources: [gui/gui.h:237-246](), [gui/gui.cc:877-885](), [gui/gui.h:222-236]()

## Display Modes

Bochs supports different display modes for different contexts:

1. **DISP_MODE_SIM**: Normal simulation display mode
2. **DISP_MODE_CONFIG**: Configuration interface display mode
3. **DISP_MODE_CONTROL**: Control panel display mode

These modes allow the GUI to switch between different display contexts, particularly useful for implementations like wxWidgets that provide both simulation and configuration interfaces.

```mermaid
graph TD
    subgraph "Display Modes"
        SET_MODE["set_display_mode()"] -->|DISP_MODE_SIM| SIM_MODE["Simulation Mode"]
        SET_MODE -->|DISP_MODE_CONFIG| CONFIG_MODE["Configuration Mode"]
        SET_MODE -->|DISP_MODE_CONTROL| CONTROL_MODE["Control Panel Mode"]
        
        SIM_MODE -->|normal operation| VGA_OUT["VGA Output"]
        CONFIG_MODE -->|configuration dialogs| CONFIG_UI["Configuration UI"]
        CONTROL_MODE -->|control panel| CONTROL_UI["Control Panel UI"]
    end
```

Sources: [gui/gui.h:169](), [gui/gui.cc:877-885](), [gui/gui.h:137]()

## Plugin Architecture

The GUI system in Bochs is implemented as a plugin architecture, allowing:

- Dynamic selection of GUI implementation at runtime
- Loading only the required GUI components
- Support for custom GUI implementations

Each GUI implementation registers itself using the `IMPLEMENT_GUI_PLUGIN_CODE` macro, which sets up the necessary entry points for the plugin system.

Sources: [gui/gui.cc:50-54](), [gui/win32.cc:66-67](), [gui/x.cc:89-90]()

## Display Modes

Bochs supports different display modes for different contexts:

1. **DISP_MODE_SIM**: Normal simulation display mode
2. **DISP_MODE_CONFIG**: Configuration interface display mode
3. **DISP_MODE_CONTROL**: Control panel display mode

These modes allow the GUI to switch between different display contexts, particularly useful for implementations like wxWidgets that provide both simulation and configuration interfaces.

Sources: [gui/gui.h:124-164](), [gui/gui.cc:877-885]()

## Extending the UI System

To create a new GUI implementation, you need to:

1. Create a new class derived from `bx_gui_c`
2. Implement all required virtual methods
3. Register the GUI using the `IMPLEMENT_GUI_PLUGIN_CODE` macro
4. Add necessary platform-specific code for display and input handling

The modular design makes it relatively straightforward to add support for new windowing systems or display technologies.

Sources: [gui/gui.h:126-191](), [gui/win32.cc:47-67](), [gui/x.cc:59-90]()

---

# Page: GUI Architecture

# GUI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/gui/gui.cc](bochs/gui/gui.cc)
- [bochs/gui/gui.h](bochs/gui/gui.h)
- [bochs/gui/rfb.cc](bochs/gui/rfb.cc)
- [bochs/gui/sdl.cc](bochs/gui/sdl.cc)
- [bochs/gui/sdl2.cc](bochs/gui/sdl2.cc)
- [bochs/gui/vncsrv.cc](bochs/gui/vncsrv.cc)
- [bochs/gui/win32.cc](bochs/gui/win32.cc)
- [bochs/gui/wx.cc](bochs/gui/wx.cc)
- [bochs/gui/x.cc](bochs/gui/x.cc)

</details>



This document describes the design and implementation of the GUI (Graphical User Interface) subsystem in Bochs. The GUI layer serves as the interface between the user and the emulated machine, handling display output, user input, and providing controls for managing the emulator.

## Overview

The Bochs GUI architecture follows a plugin-based design that enables support for multiple display technologies while maintaining a consistent interface to the core emulation. This modular approach allows Bochs to operate with various GUI implementations (Windows, SDL, X11, etc.) without modifying the core emulation code.

```mermaid
graph TD
    subgraph "Bochs Emulator"
        Core["Emulator Core"]
        VGA["VGA Emulation"]
        KBD["Keyboard Controller"]
        MOUSE["Mouse Controller"]
        
        Core --> VGA
        Core --> KBD
        Core --> MOUSE
    end
    
    subgraph "GUI Subsystem"
        BaseGUI["bx_gui_c Abstract Base Class"]
        Win32["bx_win32_gui_c"]
        SDL["bx_sdl_gui_c"]
        SDL2["bx_sdl2_gui_c"]
        X11["bx_x_gui_c"]
        WX["bx_wx_gui_c"]
        RFB["bx_rfb_gui_c"]
        
        BaseGUI --> Win32
        BaseGUI --> SDL
        BaseGUI --> SDL2
        BaseGUI --> X11
        BaseGUI --> WX
        BaseGUI --> RFB
    end
    
    VGA -->|"Display Data"| BaseGUI
    BaseGUI -->|"Input Events"| KBD
    BaseGUI -->|"Input Events"| MOUSE
```

The GUI subsystem has several key responsibilities:
- Rendering text and graphics from the emulated VGA display
- Capturing keyboard and mouse input and sending it to the emulated devices
- Providing a header bar with control buttons (floppy, CD-ROM, power, etc.)
- Displaying status information in a status bar

Sources: [bochs/gui/gui.h:116-130](), [bochs/gui/gui.cc:50-54]()

## The Base GUI Class

At the core of the GUI architecture is the `bx_gui_c` abstract base class, which defines a consistent interface that all GUI implementations must implement.

```mermaid
classDiagram
    class bx_gui_c {
        +init(argc, argv, max_xres, max_yres, tilewidth, tileheight)
        +specific_init(argc, argv, headerbar_y)*
        +text_update(old_text, new_text, cursor_x, cursor_y, tm_info)*
        +graphics_tile_update(tile, x, y)*
        +handle_events()*
        +flush()*
        +clear_screen()*
        +dimension_update(x, y, fheight, fwidth, bpp)*
        +mouse_enabled_changed_specific(val)*
        +headerbar_bitmap(bmap_id, alignment, callback)*
        +statusbar_setitem(element, active, w)
        +draw_char(ch, fc, bc, xc, yc, fw, fh, fx, fy, gfxcharw9, cs, ce, curs, font2)
        -framebuffer
        -palette[256]
        -statusitem[BX_MAX_STATUSITEMS]
        -disp_mode
        -new_gfx_api
        -new_text_api
        -guest_textmode
        -guest_xres
        -guest_yres
        -guest_bpp
    }
```

The `bx_gui_c` class provides:
- Virtual methods that must be implemented by platform-specific GUI classes
- Common functionality for all GUI implementations
- Management of shared resources like the header bar and status bar
- Handling of both text and graphics modes
- Support for different display modes (simulation, configuration)

A global instance of the GUI object is available as `bx_gui`, which points to the currently active GUI implementation.

Sources: [bochs/gui/gui.h:126-405](), [bochs/gui/gui.cc:137-171]()

## Plugin System and Initialization

Each GUI implementation is integrated using the Bochs plugin system:

```mermaid
sequenceDiagram
    participant SIM as Bochs Simulator
    participant Plugin as GUI Plugin
    participant GUI as GUI Implementation
    
    SIM->>Plugin: Load plugin
    Plugin->>SIM: Register GUI implementation
    SIM->>GUI: init(argc, argv, max_xres, max_yres, x_tilesize, y_tilesize)
    GUI->>GUI: specific_init(argc, argv, headerbar_y)
    GUI->>GUI: Create headerbar bitmaps
    GUI->>GUI: Register statusbar items
    GUI->>GUI: Set up event handlers
```

The initialization process:
1. The plugin registers the GUI implementation when loaded
2. The simulator calls the GUI's `init` method with display parameters
3. The GUI initializes platform-specific resources in `specific_init`
4. The GUI sets up the header bar, status bar, and event handlers

Each GUI implementation uses macros to integrate with the plugin system:
- `DECLARE_GUI_VIRTUAL_METHODS()` - Declares the required virtual methods
- `DECLARE_GUI_NEW_VIRTUAL_METHODS()` - Declares newer API methods
- `IMPLEMENT_GUI_PLUGIN_CODE(name)` - Registers the GUI as a plugin

Sources: [bochs/gui/gui.cc:173-340](), [bochs/gui/win32.cc:66-67](), [bochs/gui/sdl.cc:66-67](), [bochs/gui/gui.h:406-432]()

## Display Rendering

The GUI subsystem handles two display modes: text mode and graphics mode.

### Text Mode

In text mode, the GUI renders characters using built-in fonts:

```mermaid
graph LR
    VGA["VGA Emulation"] -->|"Character Data"| GUI["GUI Base Class"]
    GUI -->|"Characters + Attributes"| Specific["Platform-specific GUI"]
    Specific -->|"draw_char()"| Screen["Display"]
    
    subgraph "Character Rendering"
        Fonts["vga_charmap[2][0x2000]"] -->|"Used by"| RenderChar["draw_char()"]
        TextInfo["tm_info (bx_vga_tminfo_t)"] -->|"Cursor, Attributes"| RenderChar
    end
```

The text mode process:
1. The VGA emulation provides character data and attributes
2. The GUI translates this into characters, colors, and cursor position
3. The platform-specific implementation renders the text to the screen using the `draw_char` method

The newer text API allows for more precise character rendering with support for:
- Different font sizes and positions
- Cursor rendering
- Support for two different fonts
- Blinking text

Sources: [bochs/gui/gui.cc:198-203](), [bochs/gui/win32.cc:52-58](), [bochs/gui/sdl.cc:532-583]()

### Graphics Mode

In graphics mode, the GUI receives pixel data directly from the VGA emulation:

```mermaid
graph LR
    VGA["VGA Emulation"] -->|"Pixel Data"| GUI["GUI Base Class"]
    GUI -->|"Tile Updates"| Specific["Platform-specific GUI"]
    Specific -->|"Render Pixels"| Screen["Display"]
    
    subgraph "Graphics Rendering"
        PixelData["framebuffer"] -->|"Used by"| RenderTile["graphics_tile_update()"]
        TileInfo["bx_svga_tileinfo_t"] -->|"Format Info"| RenderTile
    end
```

The graphics mode process:
1. The VGA emulation provides pixel data for changed regions
2. The GUI sends this data to the platform-specific implementation as tiles
3. The platform-specific code renders the pixels to the screen

The newer graphics API provides additional capabilities:
- Support for different color depths (8, 16, 24, 32 bpp)
- Tile-based updates for efficiency
- In-place updates to avoid unnecessary copying

Sources: [bochs/gui/gui.cc:204-206](), [bochs/gui/gui.h:151-153](), [bochs/gui/sdl.cc:594-602]()

## Input Handling

The GUI captures user input and translates it into events for the emulated system:

```mermaid
graph TD
    subgraph "Host System"
        OS["Operating System"] -->|"Raw Input Events"| Specific["Platform-specific GUI"]
    end
    
    subgraph "Bochs GUI"
        Specific -->|"Translated Events"| Input["Input Processing"]
        Input -->|"BX_KEY_* Symbols"| KBD["Keyboard Controller"]
        Input -->|"Movement and Buttons"| MOUSE["Mouse Controller"]
    end
    
    subgraph "Input Processing"
        KeyMap["bx_keymap (keymap.cc)"] 
        MouseToggle["mouse_toggle_check()"]
        ModifierKeys["get_modifier_keys()"]
        SpecialKeys["Command Mode Logic"]
    end
```

Key aspects of input handling:
- Translation between host key codes and Bochs internal key codes (`BX_KEY_*` constants)
- Mouse capture mode for confining the mouse to the emulation window
- Support for toggling mouse capture using configurable key combinations
- Tracking of modifier keys (Shift, Ctrl, Alt, Caps Lock)
- Special key combinations for controlling the emulator

The mouse toggle feature allows users to switch between capturing mouse input for the guest OS and using it normally in the host OS. This can be configured to use different key combinations:
- Ctrl+Middle button
- Ctrl+F10
- Ctrl+Alt
- Ctrl+Alt+G
- F12

Sources: [bochs/gui/gui.cc:729-775](), [bochs/gui/win32.cc:487-520](), [bochs/gui/gui.h:69-83]()

## GUI Components

### Header Bar

The header bar provides buttons for controlling the emulator:

```mermaid
graph LR
    subgraph "Header Bar Components"
        FA["floppyA_hbar_id"] 
        FB["floppyB_hbar_id"]
        CD["cdrom1_hbar_id"]
        Mouse["mouse_hbar_id"]
        Config["config_hbar_id"]
        Snapshot["snapshot_hbar_id"]
        Copy["copy_hbar_id"]
        Paste["paste_hbar_id"]
        Power["power_hbar_id"]
        Reset["reset_hbar_id"]
        User["user_hbar_id"]
        SaveRestore["save_restore_hbar_id"]
    end
    
    FA -->|"Click"| FAHandler["floppyA_handler()"]
    FB -->|"Click"| FBHandler["floppyB_handler()"]
    CD -->|"Click"| CDHandler["cdrom1_handler()"]
    Mouse -->|"Click"| MouseHandler["toggle_mouse_enable()"]
    Config -->|"Click"| ConfigHandler["config_handler()"]
    Snapshot -->|"Click"| SnapshotHandler["snapshot_handler()"]
    Copy -->|"Click"| CopyHandler["copy_handler()"]
    Paste -->|"Click"| PasteHandler["paste_handler()"]
    Power -->|"Click"| PowerHandler["power_handler()"]
    Reset -->|"Click"| ResetHandler["reset_handler()"]
    User -->|"Click"| UserHandler["userbutton_handler()"]
    SaveRestore -->|"Click"| SaveRestoreHandler["save_restore_handler()"]
```

Each button in the header bar:
- Is represented by a bitmap image created with `create_bitmap()`
- Is registered with `headerbar_bitmap()` which returns a handle
- Has an associated handler function
- Can display different states (e.g., floppy inserted vs. ejected) using `replace_bitmap()`

The header bar is initialized during the GUI's `init()` method, where all the standard buttons are created and their handlers are registered.

Sources: [bochs/gui/gui.cc:215-322](), [bochs/gui/gui.cc:386-466](), [bochs/gui/gui.h:280-298]()

### Status Bar

The status bar displays information about the emulated system:

```mermaid
graph LR
    subgraph "Status Bar Components"
        Info["statusitem[0] (Info)"]
        LED1["statusitem[1] (Floppy LED)"]
        LED2["statusitem[2] (Hard Disk LED)"]
        LED3["statusitem[3] (CD-ROM LED)"]
        IPS["IPS Display"]
    end
    
    Timer["led_timer_handler()"] -->|"Update"| LED["led_timer()"]
    LED -->|"Set Status Item"| StatusBar["statusbar_setitem()"]
    StatusBar -->|"Platform-specific"| SpecificStatus["statusbar_setitem_specific()"]
```

Status bar features:
- LEDs for device activity (floppy, hard disk, CD-ROM)
- Display of instructions per second (IPS) when enabled
- Custom status messages
- Support for up to 10 status items (`BX_MAX_STATUSITEMS`)
- Timer-based updates for device activity indicators

Each GUI implementation provides its own `statusbar_setitem_specific()` method to render status items according to the platform's capabilities.

Sources: [bochs/gui/gui.cc:336-340](), [bochs/gui/win32.cc:1056-1084](), [bochs/gui/sdl.cc:122-196](), [bochs/gui/gui.h:314-323]()

## Platform-Specific Implementations

Bochs includes several GUI implementations for different platforms:

```mermaid
graph TD
    subgraph "bx_gui_c Base Class"
        BaseGUI["bx_gui_c (gui.cc/gui.h)"]
    end
    
    subgraph "Platform Implementations"
        Win32["bx_win32_gui_c (win32.cc)"]
        SDL["bx_sdl_gui_c (sdl.cc)"]
        SDL2["bx_sdl2_gui_c (sdl2.cc)"]
        X11["bx_x_gui_c (x.cc)"]
        WX["bx_wx_gui_c (wx.cc)"]
        RFB["bx_rfb_gui_c (rfb.cc)"]
    end
    
    BaseGUI --> Win32
    BaseGUI --> SDL
    BaseGUI --> SDL2
    BaseGUI --> X11
    BaseGUI --> WX
    BaseGUI --> RFB
```

### Windows (win32.cc)

The Windows implementation uses the Win32 API:
- Creates a native Windows application window
- Handles Windows messages and events through a dedicated UI thread
- Renders using GDI (Graphics Device Interface)
- Implements mouse capture and keyboard handling specific to Windows

Sources: [bochs/gui/win32.cc:47-67](), [bochs/gui/win32.cc:907-1056]()

### SDL (sdl.cc, sdl2.cc)

The SDL implementations use the Simple DirectMedia Layer:
- Cross-platform support (Windows, Linux, macOS)
- Hardware-accelerated rendering
- Standardized input handling
- Support for fullscreen mode
- SDL2 implementation adds improved window management and event handling

Sources: [bochs/gui/sdl.cc:47-67](), [bochs/gui/sdl2.cc:47-62]()

### X11 (x.cc)

The X11 implementation uses the X Window System:
- Support for Unix/Linux systems
- Handling of X events
- Support for multiple displays
- X11-specific color management and window properties

Sources: [bochs/gui/x.cc:59-85]()

### wxWidgets (wx.cc)

The wxWidgets implementation provides:
- Cross-platform support with native look and feel
- Integration with the wxWidgets configuration interface
- Enhanced dialog capabilities
- Support for the debugger GUI on Windows

Sources: [bochs/gui/wx.cc:88-102]()

### RFB (rfb.cc)

The RFB implementation allows remote access:
- Network-based GUI using the RFB protocol (Remote FrameBuffer)
- Support for VNC clients
- Headless operation (no local display required)
- Server-based architecture that accepts client connections

Sources: [bochs/gui/rfb.cc:52-70]()

## Display Data Flow

The flow of display data through the GUI system:

```mermaid
sequenceDiagram
    participant VGA as VGA Emulation
    participant CORE as Bochs Core
    participant GUI as GUI Base Class
    participant SPECIFIC as Platform GUI
    participant DISPLAY as Physical Display
    
    VGA->>CORE: Update Display Data
    CORE->>GUI: Notify GUI
    
    alt Text Mode (New API)
        GUI->>SPECIFIC: draw_char(ch, fc, bc, xc, yc, fw, fh, fx, fy, gfxcharw9, cs, ce, curs, font2)
        SPECIFIC->>SPECIFIC: Render character with attributes
    else Text Mode (Legacy API)
        GUI->>SPECIFIC: text_update(old_text, new_text, cursor_x, cursor_y, tm_info)
        GUI->>GUI: text_update_common() processes changes
        SPECIFIC->>SPECIFIC: draw_char() for each character
    else Graphics Mode (New API)
        GUI->>SPECIFIC: graphics_tile_update_in_place(x, y, w, h)
        SPECIFIC->>SPECIFIC: Update region directly
    else Graphics Mode (Legacy API)
        GUI->>SPECIFIC: graphics_tile_update(tile, x, y)
        GUI->>GUI: graphics_tile_update_common() processes tile
        SPECIFIC->>SPECIFIC: Render pixels directly
    end
    
    SPECIFIC->>DISPLAY: Update Screen
    GUI->>GUI: flush()
```

The display data flow has evolved to support both legacy and new APIs:
- The new text API provides more precise character rendering with support for different fonts and cursor styles
- The new graphics API allows for more efficient updates and supports different color depths
- The `flush()` method ensures that all pending updates are sent to the display

Sources: [bochs/gui/gui.cc:198-206](), [bochs/gui/gui.cc:342-347](), [bochs/gui/gui.h:151-158]()

## Input Data Flow

The flow of input data through the GUI system:

```mermaid
sequenceDiagram
    participant USER as User
    participant OS as Host OS
    participant SPECIFIC as Platform GUI
    participant GUI as GUI Base Class
    participant KBD as Keyboard Controller
    participant MOUSE as Mouse Controller
    
    USER->>OS: Press Key/Move Mouse
    OS->>SPECIFIC: OS-specific Event (WM_KEYDOWN, SDL_KEYDOWN, etc.)
    
    alt Keyboard Event
        SPECIFIC->>SPECIFIC: Translate to BX_KEY_* code
        SPECIFIC->>GUI: key_event(keycode, press_release)
        GUI->>GUI: Check for special combinations
        GUI->>KBD: DEV_kbd_gen_scancode(key)
    else Mouse Event
        SPECIFIC->>SPECIFIC: Process Mouse Movement
        SPECIFIC->>GUI: mouse_toggle_check() for capture toggle
        SPECIFIC->>MOUSE: DEV_mouse_motion(dx, dy, dz, buttons)
    end
```

Key input processing features:
- Platform-specific code translates native key codes to Bochs key codes (`BX_KEY_*`)
- Special key combinations are checked for emulator control functions
- Mouse capture can be toggled with configurable key combinations
- Modifier keys (Shift, Ctrl, Alt) are tracked for special combinations

Sources: [bochs/gui/win32.cc:481-520](), [bochs/gui/gui.cc:191-211](), [bochs/gui/gui.cc:729-775]()

## Conclusion

The GUI architecture in Bochs showcases a well-designed plugin system that allows for multiple display technologies while maintaining a consistent interface to the core emulation. This modular approach enables Bochs to work on various platforms with different display capabilities, from direct hardware access to network-based remote displays.

For information about specific GUI implementations like wxWidgets configuration interface, see [Platform-Specific GUIs](#5.2).

---

# Page: Platform-Specific GUIs

# Platform-Specific GUIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/gui/gui.cc](bochs/gui/gui.cc)
- [bochs/gui/gui.h](bochs/gui/gui.h)
- [bochs/gui/rfb.cc](bochs/gui/rfb.cc)
- [bochs/gui/sdl.cc](bochs/gui/sdl.cc)
- [bochs/gui/sdl2.cc](bochs/gui/sdl2.cc)
- [bochs/gui/vncsrv.cc](bochs/gui/vncsrv.cc)
- [bochs/gui/win32.cc](bochs/gui/win32.cc)
- [bochs/gui/wx.cc](bochs/gui/wx.cc)
- [bochs/gui/wxdialog.cc](bochs/gui/wxdialog.cc)
- [bochs/gui/wxdialog.h](bochs/gui/wxdialog.h)
- [bochs/gui/wxmain.cc](bochs/gui/wxmain.cc)
- [bochs/gui/wxmain.h](bochs/gui/wxmain.h)
- [bochs/gui/x.cc](bochs/gui/x.cc)

</details>



This page documents the platform-specific GUI implementations in Bochs. Each GUI backend provides a concrete implementation of the abstract `bx_gui_c` class, adapting Bochs' display, keyboard, and mouse functionality to different windowing systems and platforms. For information about the general GUI architecture, see [GUI Architecture](#5.1).

## Overview

Bochs supports multiple GUI backends through a plugin architecture. Each GUI backend implements the same interface (`bx_gui_c`) but uses different underlying technologies to create windows, handle input, and display output.

The following diagram shows the relationship between the core Bochs simulator and the various GUI backends:

```mermaid
graph TD
    subgraph "Core Bochs Simulator"
        SIM["SIM->get_gui()"]
        BX_GUI["bx_gui (global pointer)"]
        GUI_BASE["bx_gui_c (abstract base class)"]
    end
    
    subgraph "Platform-Specific GUI Implementations"
        WIN32["bx_win32_gui_c"]
        X11["bx_x_gui_c"]
        SDL["bx_sdl_gui_c"]
        SDL2["bx_sdl2_gui_c"]
        RFB["bx_rfb_gui_c (VNC)"]
        WX["bx_wx_gui_c"]
    end
    
    SIM --> BX_GUI
    BX_GUI --> GUI_BASE
    GUI_BASE --> WIN32
    GUI_BASE --> X11
    GUI_BASE --> SDL
    GUI_BASE --> SDL2
    GUI_BASE --> RFB
    GUI_BASE --> WX
```

Sources: [gui/gui.cc:50-54](). [gui/win32.cc:47-66](). [gui/x.cc:59-90](). [gui/sdl.cc:47-67](). [gui/sdl2.cc:46-67](). [gui/rfb.cc:52-75](). [gui/wx.cc:88-115]().

## Common Interface

All GUI backends implement the same interface defined in the `bx_gui_c` abstract base class. This includes methods for:

- Initialization and shutdown
- Text and graphics display updates
- Keyboard and mouse input handling
- Status bar and header bar management
- Clipboard operations
- Configuration dialogs

```mermaid
classDiagram
    class bx_gui_c {
        +specific_init(int argc, char **argv, unsigned headerbar_y)
        +text_update(Bit8u *old_text, Bit8u *new_text, ...)
        +graphics_tile_update(Bit8u *tile, unsigned x, unsigned y)
        +handle_events()
        +flush()
        +clear_screen()
        +palette_change(Bit8u index, Bit8u red, Bit8u green, Bit8u blue)
        +dimension_update(unsigned x, unsigned y, ...)
        +mouse_enabled_changed_specific(bool val)
        +exit()
        +statusbar_setitem_specific(int element, bool active, bool w)
        +get_clipboard_text(Bit8u **bytes, Bit32s *nbytes)
        +set_clipboard_text(char *snapshot, Bit32u len)
    }
    
    class bx_win32_gui_c {
        +specific_init()
        +text_update()
        +graphics_tile_update()
        +handle_events()
        +mouse_enabled_changed_specific()
        +exit()
        +...other methods
    }
    
    class bx_x_gui_c {
        +specific_init()
        +text_update()
        +graphics_tile_update()
        +handle_events()
        +mouse_enabled_changed_specific()
        +exit()
        +...other methods
    }
    
    bx_gui_c <|-- bx_win32_gui_c
    bx_gui_c <|-- bx_x_gui_c
    bx_gui_c <|-- bx_sdl_gui_c
    bx_gui_c <|-- bx_sdl2_gui_c
    bx_gui_c <|-- bx_rfb_gui_c
    bx_gui_c <|-- bx_wx_gui_c
```

Sources: [gui/gui.h:126-169](). [gui/win32.cc:47-66](). [gui/x.cc:59-90](). [gui/sdl.cc:47-67](). [gui/sdl2.cc:46-67](). [gui/rfb.cc:52-75](). [gui/wx.cc:88-115]().

## GUI Initialization Process

The following diagram shows the initialization process for GUI backends:

```mermaid
sequenceDiagram
    participant main as "main()"
    participant sim as "SIM"
    participant plugin as "Plugin System"
    participant gui as "GUI Backend"
    
    main->>sim: SIM->init_all()
    sim->>plugin: load_plugin(PLUGTYPE_GUI)
    plugin->>gui: IMPLEMENT_GUI_PLUGIN_CODE()
    gui->>sim: Register GUI instance
    sim->>gui: bx_gui->init(argc, argv, headerbar_y)
    gui->>gui: specific_init(argc, argv, headerbar_y)
    gui->>gui: Create window, initialize graphics
    gui->>gui: Register event handlers
```

Sources: [gui/gui.cc:173-340](). [gui/win32.cc:630-768](). [gui/x.cc:578-1056](). [gui/sdl.cc:396-470](). [gui/sdl2.cc:396-470](). [gui/rfb.cc:214-315](). [gui/wx.cc:171-227]().

## Windows GUI (win32.cc)

The Windows GUI backend uses the Win32 API to create windows, handle input, and display output.

Key features:
- Native Windows look and feel
- Support for fullscreen mode
- Mouse capture for seamless mouse integration
- Clipboard integration
- Status bar with LED indicators
- Toolbar with common operations

```mermaid
graph TD
    subgraph "Windows GUI Components"
        WIN_MAIN["Main Window (stInfo.mainWnd)"]
        WIN_SIM["Simulation Window (stInfo.simWnd)"]
        WIN_TB["Toolbar (hwndTB)"]
        WIN_SB["Status Bar (hwndSB)"]
        
        THREAD["Worker Thread (UIThread)"]
        EVENTS["Event Queue (keyevents)"]
        BITMAP["Memory Bitmap (MemoryBitmap)"]
    end
    
    WIN_MAIN --> WIN_SIM
    WIN_MAIN --> WIN_TB
    WIN_MAIN --> WIN_SB
    
    THREAD --> WIN_MAIN
    EVENTS --> THREAD
    BITMAP --> WIN_SIM
    
    subgraph "Event Handling"
        WM_KEY["WM_KEYDOWN/WM_KEYUP"]
        WM_MOUSE["WM_MOUSEMOVE/WM_*BUTTON*"]
        WM_PAINT["WM_PAINT"]
        
        HOOK["Keyboard Hook (LowLevelKeyboardProc)"]
    end
    
    WM_KEY --> EVENTS
    WM_MOUSE --> EVENTS
    WM_PAINT --> BITMAP
    HOOK --> WM_KEY
```

Sources: [gui/win32.cc:47-66](). [gui/win32.cc:630-768](). [gui/win32.cc:771-903](). [gui/win32.cc:906-1056](). [gui/win32.cc:1086-1180](). [gui/win32.cc:1220-1285]().

## X11 GUI (x.cc)

The X11 GUI backend uses the X Window System to create windows, handle input, and display output on Unix-like systems.

Key features:
- Works on most Unix-like systems with X11
- Support for private colormap
- Mouse capture for seamless mouse integration
- Support for XRandR extension for resolution detection
- Status bar with LED indicators

```mermaid
graph TD
    subgraph "X11 GUI Components"
        X_DISPLAY["X Display (bx_x_display)"]
        X_WINDOW["X Window (win)"]
        X_GC["Graphics Context (gc, gc_inv)"]
        X_IMAGE["X Image (ximage)"]
        
        X_COLORMAP["Colormap (default_cmap)"]
        X_FONT["VGA Font (vgafont)"]
    end
    
    X_DISPLAY --> X_WINDOW
    X_DISPLAY --> X_GC
    X_GC --> X_WINDOW
    X_IMAGE --> X_WINDOW
    X_COLORMAP --> X_DISPLAY
    X_FONT --> X_GC
    
    subgraph "Event Handling"
        X_EVENT["X Events (XEvent)"]
        X_KEY["KeyPress/KeyRelease"]
        X_MOUSE["ButtonPress/ButtonRelease/MotionNotify"]
        X_EXPOSE["Expose"]
    end
    
    X_EVENT --> X_KEY
    X_EVENT --> X_MOUSE
    X_EVENT --> X_EXPOSE
    X_KEY --> X_WINDOW
    X_MOUSE --> X_WINDOW
    X_EXPOSE --> X_WINDOW
```

Sources: [gui/x.cc:59-90](). [gui/x.cc:578-1056](). [gui/x.cc:1058-1196](). [gui/x.cc:1198-1370](). [gui/x.cc:1372-1500]().

## SDL GUI (sdl.cc and sdl2.cc)

The SDL GUI backends use the Simple DirectMedia Layer (SDL) library to create windows, handle input, and display output. There are two versions: one for SDL 1.2 and one for SDL 2.0.

Key features:
- Cross-platform (Windows, macOS, Linux, etc.)
- Hardware acceleration support
- Fullscreen mode
- Mouse capture for seamless mouse integration
- Status bar with LED indicators

```mermaid
graph TD
    subgraph "SDL GUI Components"
        SDL_WINDOW["SDL Window (window)"]
        SDL_SURFACE["SDL Surface (sdl_screen)"]
        SDL_FULLSCREEN["Fullscreen Surface (sdl_fullscreen)"]
        
        SDL_PALETTE["Color Palette (sdl_palette)"]
        SDL_BITMAPS["Bitmaps (sdl_bitmaps)"]
    end
    
    SDL_WINDOW --> SDL_SURFACE
    SDL_WINDOW --> SDL_FULLSCREEN
    SDL_PALETTE --> SDL_SURFACE
    SDL_BITMAPS --> SDL_SURFACE
    
    subgraph "Event Handling"
        SDL_EVENT["SDL Events (SDL_Event)"]
        SDL_KEY["SDL_KEYDOWN/SDL_KEYUP"]
        SDL_MOUSE["SDL_MOUSEMOTION/SDL_MOUSE*"]
        SDL_QUIT["SDL_QUIT"]
    end
    
    SDL_EVENT --> SDL_KEY
    SDL_EVENT --> SDL_MOUSE
    SDL_EVENT --> SDL_QUIT
    SDL_KEY --> SDL_WINDOW
    SDL_MOUSE --> SDL_WINDOW
    SDL_QUIT --> SDL_WINDOW
```

Sources: [gui/sdl.cc:47-67](). [gui/sdl.cc:396-470](). [gui/sdl.cc:472-570](). [gui/sdl.cc:572-670](). [gui/sdl2.cc:46-67](). [gui/sdl2.cc:396-470](). [gui/sdl2.cc:472-570]().

## RFB GUI (rfb.cc)

The RFB (Remote Framebuffer) GUI backend implements the VNC protocol, allowing remote access to the Bochs display.

Key features:
- Remote access via VNC clients
- Support for multiple encodings
- Password protection
- Status bar with LED indicators
- Cross-platform

```mermaid
graph TD
    subgraph "RFB GUI Components"
        RFB_SOCKET["Socket (sGlobal)"]
        RFB_THREAD["RFB Thread"]
        RFB_SCREEN["Screen Buffer (rfbScreen)"]
        RFB_PALETTE["Color Palette (rfbPalette)"]
        
        RFB_UPDATE["Update Region (rfbUpdateRegion)"]
        RFB_EVENTS["Keyboard/Mouse Events (rfbKeyboardEvent)"]
    end
    
    RFB_THREAD --> RFB_SOCKET
    RFB_THREAD --> RFB_SCREEN
    RFB_PALETTE --> RFB_SCREEN
    RFB_UPDATE --> RFB_SCREEN
    RFB_EVENTS --> RFB_THREAD
    
    subgraph "VNC Protocol"
        RFB_HANDSHAKE["Handshake"]
        RFB_INIT["Initialization"]
        RFB_NORMAL["Normal Operation"]
        
        RFB_FB_UPDATE["FramebufferUpdate"]
        RFB_KEY_EVENT["KeyEvent"]
        RFB_POINTER_EVENT["PointerEvent"]
    end
    
    RFB_HANDSHAKE --> RFB_INIT
    RFB_INIT --> RFB_NORMAL
    RFB_NORMAL --> RFB_FB_UPDATE
    RFB_NORMAL --> RFB_KEY_EVENT
    RFB_NORMAL --> RFB_POINTER_EVENT
    
    RFB_FB_UPDATE --> RFB_SCREEN
    RFB_KEY_EVENT --> RFB_EVENTS
    RFB_POINTER_EVENT --> RFB_EVENTS
```

Sources: [gui/rfb.cc:52-75](). [gui/rfb.cc:214-315](). [gui/rfb.cc:317-370](). [gui/rfb.cc:372-450](). [gui/rfb.cc:452-550]().

## wxWidgets GUI (wx.cc and wxmain.cc)

The wxWidgets GUI backend uses the wxWidgets library to create a cross-platform GUI with advanced features like configuration dialogs and debugging tools.

Key features:
- Cross-platform (Windows, macOS, Linux, etc.)
- Advanced configuration dialogs
- Integrated debugger (on some platforms)
- Status bar with LED indicators
- Toolbar with common operations
- Clipboard integration

```mermaid
graph TD
    subgraph "wxWidgets GUI Components"
        WX_FRAME["MyFrame (theFrame)"]
        WX_PANEL["MyPanel (thePanel)"]
        WX_TOOLBAR["Toolbar"]
        WX_STATUSBAR["Status Bar"]
        
        WX_MENU["Menu Bar"]
        WX_DIALOGS["Configuration Dialogs"]
    end
    
    WX_FRAME --> WX_PANEL
    WX_FRAME --> WX_TOOLBAR
    WX_FRAME --> WX_STATUSBAR
    WX_FRAME --> WX_MENU
    WX_FRAME --> WX_DIALOGS
    
    subgraph "Event Handling"
        WX_EVENTS["wxEvents"]
        WX_KEY["KeyDown/KeyUp"]
        WX_MOUSE["MouseEvents"]
        WX_PAINT["PaintEvent"]
        WX_TIMER["TimerEvent"]
    end
    
    WX_EVENTS --> WX_KEY
    WX_EVENTS --> WX_MOUSE
    WX_EVENTS --> WX_PAINT
    WX_EVENTS --> WX_TIMER
    
    WX_KEY --> WX_PANEL
    WX_MOUSE --> WX_PANEL
    WX_PAINT --> WX_PANEL
    WX_TIMER --> WX_PANEL
    
    subgraph "Simulation Thread"
        WX_SIM_THREAD["SimThread"]
        WX_BX_EVENTS["BxEvent Queue"]
    end
    
    WX_SIM_THREAD --> WX_FRAME
    WX_BX_EVENTS --> WX_SIM_THREAD
    WX_PANEL --> WX_BX_EVENTS
```

Sources: [gui/wx.cc:88-115](). [gui/wx.cc:171-227](). [gui/wx.cc:229-355](). [gui/wx.cc:357-387](). [gui/wxmain.cc:146-155](). [gui/wxmain.cc:162-185](). [gui/wxmain.cc:313-358](). [gui/wxmain.cc:361-470]().

## GUI Selection and Configuration

The GUI backend is selected at compile time or runtime through the configuration interface. The following options are available:

| GUI Backend | Configuration Value | Description |
|-------------|---------------------|-------------|
| Win32       | `win32`             | Native Windows GUI |
| X11         | `x`                 | X Window System GUI |
| SDL         | `sdl`               | SDL 1.2 GUI |
| SDL2        | `sdl2`              | SDL 2.0 GUI |
| RFB         | `rfb`               | VNC Remote Framebuffer GUI |
| wxWidgets   | `wx`                | wxWidgets GUI |

Each GUI backend can be configured with additional options passed through the command line or configuration file. Common options include:

- `hideIPS`: Hide the IPS (Instructions Per Second) display
- `nokeyrepeat`: Disable key repeat
- `cmdmode`: Enable command mode (accessible via F7 key)
- `no_gui_console`: Disable the GUI console

Sources: [gui/gui.cc:662-675](). [gui/win32.cc:662-675](). [gui/x.cc:634-642](). [gui/sdl.cc:456-465](). [gui/sdl2.cc:456-465](). [gui/rfb.cc:239-257]().

## Event Handling

All GUI backends implement event handling to process keyboard and mouse input and forward it to the Bochs simulator. The following diagram shows the general event flow:

```mermaid
sequenceDiagram
    participant GUI as "GUI Backend"
    participant SIM as "Bochs Simulator"
    participant DEV as "Device Emulation"
    
    GUI->>GUI: Receive platform event (key press, mouse move, etc.)
    GUI->>GUI: Convert to Bochs event format
    GUI->>SIM: Forward event to simulator
    SIM->>DEV: Process event (keyboard controller, mouse, etc.)
    DEV->>SIM: Update device state
    SIM->>GUI: Request display update (if needed)
    GUI->>GUI: Update display
```

Each GUI backend implements its own event handling mechanism based on the underlying platform:

- **Win32**: Uses Windows messages (WM_KEYDOWN, WM_MOUSEMOVE, etc.)
- **X11**: Uses X events (KeyPress, ButtonPress, MotionNotify, etc.)
- **SDL/SDL2**: Uses SDL events (SDL_KEYDOWN, SDL_MOUSEMOTION, etc.)
- **RFB**: Uses VNC protocol messages (KeyEvent, PointerEvent)
- **wxWidgets**: Uses wxEvents (wxKeyEvent, wxMouseEvent, etc.)

Sources: [gui/win32.cc:1220-1285](). [gui/x.cc:1372-1500](). [gui/sdl.cc:572-670](). [gui/sdl2.cc:572-670](). [gui/rfb.cc:317-370](). [gui/wx.cc:229-355]().

## Display Updates

All GUI backends implement display update mechanisms to show the Bochs display output. There are two main types of updates:

1. **Text Mode Updates**: Used when the emulated system is in text mode
2. **Graphics Mode Updates**: Used when the emulated system is in graphics mode

The following diagram shows the general display update flow:

```mermaid
sequenceDiagram
    participant VGA as "VGA Emulation"
    participant GUI as "GUI Backend"
    participant DISP as "Platform Display"
    
    VGA->>GUI: text_update() or graphics_tile_update()
    GUI->>GUI: Convert to platform-specific format
    GUI->>DISP: Update display
    
    Note over VGA,DISP: Text Mode Update
    VGA->>GUI: text_update(old_text, new_text, cursor_x, cursor_y, tm_info)
    GUI->>GUI: Draw characters using platform-specific methods
    GUI->>DISP: Update display
    
    Note over VGA,DISP: Graphics Mode Update
    VGA->>GUI: graphics_tile_update(tile, x, y)
    GUI->>GUI: Copy tile data to platform-specific buffer
    GUI->>DISP: Update display
```

Each GUI backend implements its own display update mechanism based on the underlying platform:

- **Win32**: Uses GDI functions (BitBlt, StretchBlt)
- **X11**: Uses X drawing functions (XPutImage)
- **SDL/SDL2**: Uses SDL surface operations
- **RFB**: Sends FramebufferUpdate messages to VNC clients
- **wxWidgets**: Uses wxImage and wxBitmap

Sources: [gui/win32.cc:1248-1265](). [gui/x.cc:1198-1370](). [gui/sdl.cc:672-770](). [gui/sdl2.cc:672-770](). [gui/rfb.cc:452-550](). [gui/wx.cc:211-227]().

## Status Bar and Header Bar

Most GUI backends implement a status bar and header bar to display information and provide controls:

- **Header Bar**: Contains buttons for common operations (reset, power, floppy/CD-ROM eject, etc.)
- **Status Bar**: Displays status information (floppy/CD-ROM activity, keyboard LEDs, IPS, etc.)

```mermaid
graph TD
    subgraph "Header Bar Components"
        HB_FLOPPY_A["Floppy A Button"]
        HB_FLOPPY_B["Floppy B Button"]
        HB_CDROM["CD-ROM Button"]
        HB_MOUSE["Mouse Capture Button"]
        HB_RESET["Reset Button"]
        HB_POWER["Power Button"]
        HB_CONFIG["Config Button"]
        HB_SNAPSHOT["Snapshot Button"]
        HB_COPY["Copy Button"]
        HB_PASTE["Paste Button"]
        HB_USER["User Button"]
    end
    
    subgraph "Status Bar Components"
        SB_INFO["Information Text"]
        SB_FLOPPY_A["Floppy A LED"]
        SB_FLOPPY_B["Floppy B LED"]
        SB_CDROM["CD-ROM LED"]
        SB_HDD["Hard Drive LED"]
        SB_NETWORK["Network LED"]
        SB_USB["USB LED"]
        SB_CAPS["Caps Lock LED"]
        SB_NUM["Num Lock LED"]
        SB_SCROLL["Scroll Lock LED"]
        SB_IPS["IPS Display"]
    end
```

Sources: [gui/gui.cc:254-322](). [gui/win32.cc:1058-1075](). [gui/x.cc:389-430](). [gui/sdl.cc:122-183](). [gui/sdl2.cc:131-197](). [gui/rfb.cc:195-196](). [gui/wxmain.cc:430-438]().

## Mouse Integration

All GUI backends implement mouse integration to allow the mouse to be used in the emulated system. This typically involves:

1. **Mouse Capture**: Capturing the mouse to allow it to be used exclusively by the emulated system
2. **Mouse Movement**: Converting host mouse movements to emulated mouse movements
3. **Mouse Buttons**: Converting host mouse button presses to emulated mouse button presses

Most GUI backends support two mouse modes:

1. **Relative Mode**: Mouse movements are reported as relative deltas (traditional mode)
2. **Absolute Mode**: Mouse positions are reported as absolute coordinates (used by some guest OSes)

```mermaid
stateDiagram-v2
    [*] --> Uncaptured
    Uncaptured --> Captured: Toggle Mouse Capture
    Captured --> Uncaptured: Toggle Mouse Capture
    
    state Uncaptured {
        [*] --> Normal
        Normal --> Normal: Mouse moves freely
    }
    
    state Captured {
        [*] --> Relative
        Relative --> Absolute: Set absolute mode
        Absolute --> Relative: Set relative mode
        
        state Relative {
            [*] --> Center
            Center --> Moved: Mouse movement
            Moved --> Center: Warp pointer back to center
        }
        
        state Absolute {
            [*] --> Position
            Position --> Position: Report absolute coordinates
        }
    }
```

Sources: [gui/win32.cc:526-571](). [gui/x.cc:432-488](). [gui/sdl.cc:324-357](). [gui/sdl2.cc:324-357](). [gui/rfb.cc:317-370](). [gui/wx.cc:229-355]().

## Keyboard Handling

All GUI backends implement keyboard handling to convert host key presses to emulated key presses. This typically involves:

1. **Key Translation**: Converting host key codes to Bochs key codes
2. **Modifier Keys**: Handling modifier keys (Shift, Ctrl, Alt, etc.)
3. **Special Keys**: Handling special keys (F-keys, cursor keys, etc.)

```mermaid
graph TD
    subgraph "Keyboard Handling Process"
        HOST_KEY["Host Key Event"]
        KEY_TRANS["Key Translation"]
        BX_KEY["Bochs Key Code"]
        KEY_EVENT["Bochs Key Event"]
        KBD_CTRL["Keyboard Controller Emulation"]
    end
    
    HOST_KEY --> KEY_TRANS
    KEY_TRANS --> BX_KEY
    BX_KEY --> KEY_EVENT
    KEY_EVENT --> KBD_CTRL
    
    subgraph "Key Translation Tables"
        WIN32_TABLE["Win32 Key Table"]
        X11_TABLE["X11 Key Table"]
        SDL_TABLE["SDL Key Table"]
        RFB_TABLE["RFB Key Table"]
        WX_TABLE["wxWidgets Key Table"]
    end
    
    KEY_TRANS --> WIN32_TABLE
    KEY_TRANS --> X11_TABLE
    KEY_TRANS --> SDL_TABLE
    KEY_TRANS --> RFB_TABLE
    KEY_TRANS --> WX_TABLE
```

Sources: [gui/win32.cc:216-477](). [gui/x.cc:174-295](). [gui/sdl.cc:186-321](). [gui/sdl2.cc:200-335](). [gui/rfb.cc:317-370](). [gui/wx.cc:375-387]().

## Clipboard Integration

Some GUI backends implement clipboard integration to allow copying and pasting text between the host and the emulated system:

- **Copy**: Copy text from the emulated system to the host clipboard
- **Paste**: Paste text from the host clipboard to the emulated system

```mermaid
sequenceDiagram
    participant HOST as "Host Clipboard"
    participant GUI as "GUI Backend"
    participant SIM as "Bochs Simulator"
    participant KBD as "Keyboard Emulation"
    
    Note over HOST,KBD: Copy Operation
    SIM->>GUI: make_text_snapshot()
    GUI->>GUI: Create text snapshot from VGA memory
    GUI->>HOST: set_clipboard_text()
    
    Note over HOST,KBD: Paste Operation
    GUI->>HOST: get_clipboard_text()
    HOST->>GUI: Return clipboard text
    GUI->>SIM: DEV_kbd_paste_bytes()
    SIM->>KBD: Generate key events for each character
```

Sources: [gui/gui.cc:519-701](). [gui/win32.cc:1086-1180](). [gui/x.cc:1058-1196](). [gui/sdl.cc:772-870](). [gui/sdl2.cc:772-870](). [gui/wx.cc:389-450]().

## Configuration Dialogs

Some GUI backends (particularly wxWidgets) implement configuration dialogs to allow changing Bochs settings without editing configuration files:

- **Device Configuration**: Configure devices (CPU, memory, disks, etc.)
- **Runtime Configuration**: Change settings while Bochs is running
- **Logging Configuration**: Configure logging options

```mermaid
graph TD
    subgraph "wxWidgets Configuration Dialogs"
        CONFIG_MAIN["Main Configuration Dialog"]
        CONFIG_CPU["CPU Configuration"]
        CONFIG_MEM["Memory Configuration"]
        CONFIG_DISK["Disk Configuration"]
        CONFIG_DISPLAY["Display Configuration"]
        CONFIG_NETWORK["Network Configuration"]
        CONFIG_SOUND["Sound Configuration"]
        CONFIG_LOG["Logging Configuration"]
    end
    
    CONFIG_MAIN --> CONFIG_CPU
    CONFIG_MAIN --> CONFIG_MEM
    CONFIG_MAIN --> CONFIG_DISK
    CONFIG_MAIN --> CONFIG_DISPLAY
    CONFIG_MAIN --> CONFIG_NETWORK
    CONFIG_MAIN --> CONFIG_SOUND
    CONFIG_MAIN --> CONFIG_LOG
```

Sources: [gui/wxdialog.cc:98-176](). [gui/wxdialog.cc:210-257](). [gui/wxmain.cc:313-358](). [gui/wxmain.cc:1000-1100]().

## Conclusion

The platform-specific GUI backends in Bochs provide a flexible way to interact with the emulated system on different platforms. Each backend implements the same interface but uses different underlying technologies to create windows, handle input, and display output.

The choice of GUI backend depends on the host platform, desired features, and personal preference. The wxWidgets backend provides the most advanced features, including configuration dialogs and debugging tools, while the other backends may offer better performance or platform integration.

---

# Page: Configuration Interface

# Configuration Interface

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
- [bochs/gui/paramtree.cc](bochs/gui/paramtree.cc)
- [bochs/gui/paramtree.h](bochs/gui/paramtree.h)
- [bochs/gui/scrollwin.cc](bochs/gui/scrollwin.cc)
- [bochs/gui/scrollwin.h](bochs/gui/scrollwin.h)
- [bochs/gui/siminterface.cc](bochs/gui/siminterface.cc)
- [bochs/gui/siminterface.h](bochs/gui/siminterface.h)
- [bochs/gui/textconfig.cc](bochs/gui/textconfig.cc)
- [bochs/gui/win32dialog.h](bochs/gui/win32dialog.h)
- [bochs/gui/win32paramdlg.cc](bochs/gui/win32paramdlg.cc)
- [bochs/gui/win32paramdlg.h](bochs/gui/win32paramdlg.h)
- [bochs/gui/win32res.h](bochs/gui/win32res.h)
- [bochs/gui/wxdialog.cc](bochs/gui/wxdialog.cc)
- [bochs/gui/wxdialog.h](bochs/gui/wxdialog.h)
- [bochs/gui/wxmain.cc](bochs/gui/wxmain.cc)
- [bochs/gui/wxmain.h](bochs/gui/wxmain.h)
- [bochs/logio.cc](bochs/logio.cc)
- [bochs/main.cc](bochs/main.cc)
- [bochs/param_names.h](bochs/param_names.h)
- [bochs/win32res.rc](bochs/win32res.rc)

</details>



The Configuration Interface (CI) in Bochs provides a way for users to view and modify various settings that control the behavior of the Bochs emulator. Unlike the VGA display window (which shows the emulated screen output), the Configuration Interface focuses solely on managing the emulator's configuration parameters both before the simulation begins and during runtime.

This page describes the architecture and implementation of the Configuration Interface system in Bochs, including its various implementations, how parameters are organized, and how it interacts with the rest of the emulator.

## Architecture Overview

The Configuration Interface is built with a clear separation from the simulation core. All communication between the CI and the simulator happens through a layer called the Simulator Interface (siminterface).

### Configuration Interface Architecture

```mermaid
graph TD
    User["User"] --> CI["Configuration Interface"]
    CI --> SI["Simulator Interface (SIM)"]
    SI --> Simulator["Bochs Simulator"]

    subgraph "CI Implementations"
        Text["textconfig (text-based)"]
        WX["wx (wxWidgets GUI)"]
        Win32["win32config (Windows GUI)"]
    end

    CI --> Text
    CI --> WX
    CI --> Win32

    subgraph "Parameter Tree"
        PT["bx_list_c (root_param)"]
    end

    SI --> PT
    PT --> Simulator

    subgraph "Events System"
        Events["BxEvent Queue"]
    end

    SI <--> Events
    Events <--> CI
```

This architecture has several key components:

1. **Parameter Tree**: A hierarchical structure organizing all configurable parameters using `bx_param_c` derived classes
2. **Simulator Interface**: Communication layer between CI and simulator through the global `SIM` object
3. **CI Implementations**: Different interfaces for user interaction (text, GUI-based) implemented as plugins
4. **Events System**: Handles communication between CI and simulator using `BxEvent` structures

Sources: [gui/siminterface.h:21-81](), [main.cc:309-345](), [gui/siminterface.cc:69-253]()

## Simulator Interface

The Simulator Interface (`siminterface`) is the communication layer between the Configuration Interface and the Bochs simulator core. It provides a clean API that's accessed through a global variable called `SIM`.

Key classes in the Simulator Interface:
- `bx_simulator_interface_c`: Base interface class that defines the API
- `bx_real_sim_c`: Actual implementation that connects to the simulator

The separation provided by the `siminterface` allows configuration interfaces to be developed without direct knowledge of the simulator internals - they interact only with the `SIM` object.

### Simulator Interface Class Hierarchy

```mermaid
classDiagram
    class bx_simulator_interface_c {
        +get_param(pname, base)
        +get_param_num(pname, base)
        +get_param_string(pname, base)
        +get_param_bool(pname, base)
        +get_param_enum(pname, base)
        +configuration_interface(name, command)
        +begin_simulation(argc, argv)
        +register_runtime_config_handler(dev, handler)
        +set_notify_callback(func, arg)
    }
    
    class bx_real_sim_c {
        -bxevent_handler bxevent_callback
        -void* bxevent_callback_data
        -config_interface_callback_t ci_callback
        -rt_conf_entry_t* rt_conf_entries
        -bool init_done
        -bool ci_started
        -jmp_buf* quit_context
        +get_param(pname, base)
        +configuration_interface(name, command)
        +begin_simulation(argc, argv)
        +register_runtime_config_handler(dev, handler)
    }
    
    bx_simulator_interface_c <|-- bx_real_sim_c
```

The `bx_real_sim_c` class implements all the virtual methods defined in the base class, providing the actual functionality to interact with the simulator. It maintains the parameter tree, handles events, and manages the configuration interface lifecycle.

Sources: [gui/siminterface.cc:69-253](), [gui/siminterface.h:82-103](), [gui/siminterface.cc:293-341]()

## Parameter Tree

Configuration parameters in Bochs are organized in a hierarchical tree structure. This replaced a flat list approach in Bochs 2.3 to support features like save/restore and to make the parameter organization more logical.

Each parameter has a path like `memory.standard.ram.guest` which indicates its position in the tree hierarchy. Parameters can be of several types:

- Numeric (`bx_param_num_c`): integers, floating-point values
- Boolean (`bx_param_bool_c`): on/off values
- String (`bx_param_string_c`): text values
- Enum (`bx_param_enum_c`): selection from predefined options
- List (`bx_list_c`): container for other parameters

### Parameter Tree Structure

```mermaid
graph TD
    Root["root_param"] --> General["general"]
    Root --> CPU["cpu"]
    Root --> Memory["memory"]
    Root --> Display["display"]
    Root --> Keyboard["keyboard_mouse"]
    Root --> Boot["boot_params"]
    Root --> Ports["ports"]
    Root --> PCI["pci"]
    Root --> Menu["menu"]

    General --> ConfigIf["config_interface"]
    General --> StartMode["start_mode"]
    General --> PluginCtrl["plugin_ctrl"]

    CPU --> Model["model"]
    CPU --> AddFeatures["add_features"]
    CPU --> ExcludeFeatures["exclude_features"]
    CPU --> Cores["n_cores"]
    CPU --> Processors["n_processors"]
    CPU --> Threads["n_threads"]
    CPU --> IPS["ips"]

    Memory --> StandardMem["standard"]
    StandardMem --> RAM["ram"]
    StandardMem --> ROM["rom"]
    RAM --> Size["guest"]
    RAM --> HostSize["host"]
    RAM --> BlockSize["block_size"]

    Display --> DisplayLib["display_library"]
    Display --> DisplayOptions["displaylib_options"]
    Display --> VGAExt["vga_extension"]
    
    Menu --> Runtime["runtime"]
```

The parameter tree is initialized in `bx_init_options()` and populated with all the configurable parameters. The tree is accessed through the `SIM->get_param()` method, which takes a parameter path and returns the corresponding parameter object.

Sources: [PARAM_TREE.txt](), [param_names.h](), [config.cc:511-740]()

## Available Configuration Interfaces

Bochs supports multiple CI implementations to accommodate different user preferences and platforms. These are implemented as plugins that register themselves with the simulator interface.

### Text Configuration Interface

The text configuration interface (`textconfig`) provides a menu-driven, text-based interface for configuring Bochs. It's implemented as a plugin and is always compiled in (unless Bochs is compiled for wxWidgets only).

Key features:
- Works on all platforms
- Minimal dependencies
- Menu-driven interface
- Can be used for runtime configuration

The text interface presents a series of hierarchical menus that allow the user to navigate through the parameter tree and modify settings. It's implemented in `textconfig.cc` and registers itself with the simulator interface using:

```cpp
SIM->register_configuration_interface("textconfig", text_ci_callback, NULL);
```

The interface is organized into several menus:
- Main menu (BX_CI_START_MENU)
- Configuration options (BX_CI_START_OPTS)
- Simulation start (BX_CI_START_SIMULATION)
- Runtime options (BX_CI_RUNTIME)

Sources: [gui/textconfig.cc:29-37](), [gui/textconfig.cc:73-91](), [gui/textconfig.cc:97-106]()

### wxWidgets Configuration Interface

The wxWidgets interface (`wx`) provides a graphical configuration interface with dialogs, menus, and a toolbar. It's more user-friendly than the text interface and supports all the same functionality.

Key features:
- Cross-platform GUI
- Dialog-based parameter editing
- Toolbar for common actions
- Integrated with wxWidgets display window

When using the wxWidgets configuration interface, you must also use the wxWidgets display library. The interface is implemented in `wxmain.cc` and `wxdialog.cc`.

The wxWidgets interface uses custom dialog classes like:
- `ParamDialog`: For editing parameters
- `LogOptionsDialog`: For configuring logging options
- `AdvancedLogOptionsDialog`: For advanced logging configuration

Sources: [gui/wxmain.cc:23-52](), [gui/wxdialog.cc](), [gui/wxmain.cc:1000-1100]()

### Win32 Configuration Interface

The Win32 interface (`win32config`) is a Windows-specific GUI for configuring Bochs. It's the default on Windows platforms.

Key features:
- Native Windows look and feel
- Windows-specific GUI controls
- Default on Windows platforms

The Win32 interface is implemented in `win32paramdlg.cc` and uses Windows API functions to create dialog boxes and controls. It registers dialog lists for parameter groups and creates appropriate controls based on parameter types.

Sources: [gui/win32paramdlg.cc:41-105](), [gui/win32paramdlg.h](), [gui/win32dialog.h]()

## Events System

The events system handles communication between the CI and simulator, which is especially important when they run in different threads or processes. Events are passed using data structures rather than direct function calls.

Events come in two varieties:
- **Synchronous**: Require a response before the sender can continue
- **Asynchronous**: The sender continues immediately after sending

### Event Flow

```mermaid
sequenceDiagram
    participant User
    participant CI as "Configuration Interface"
    participant SI as "Simulator Interface (SIM)"
    participant Sim as "Bochs Simulator"

    User->>CI: Change memory size
    CI->>SI: get_param_num("memory.standard.ram.guest")
    SI->>CI: Return parameter object
    CI->>SI: param->set(new_value)
    SI->>Sim: Update memory configuration

    Sim->>SI: Create BX_SYNC_EVT_LOG_DLG event
    SI->>CI: Call notify_callback(event)
    CI->>User: Display log dialog
    User->>CI: Choose action
    CI->>SI: Return event with action
    SI->>Sim: Continue with chosen action
```

The event system is implemented using the `BxEvent` structure, which contains a union of different event types. The simulator interface sets up a notify callback function that the CI implements to handle events:

```cpp
void bx_real_sim_c::set_notify_callback(bxevent_handler func, void *arg)
{
  bxevent_callback = func;
  bxevent_callback_data = arg;
}
```

Events are defined in `siminterface.h` with types like:
- `BX_SYNC_EVT_GET_PARAM`: Get parameter value
- `BX_SYNC_EVT_ASK_PARAM`: Ask user for parameter value
- `BX_SYNC_EVT_LOG_DLG`: Display log message dialog
- `BX_ASYNC_EVT_KEY`: Key press event
- `BX_ASYNC_EVT_MOUSE`: Mouse event

Sources: [gui/siminterface.h:151-227](), [gui/siminterface.cc:1130-1180]()

## Configuration Interface Selection

The configuration interface to use is itself a configuration parameter. It can be specified in the `.bochsrc` file:

```
config_interface: textconfig    # Use text-based interface
# or
config_interface: wx            # Use wxWidgets interface
# or 
config_interface: win32config   # Use Win32 interface (Windows only)
```

Bochs determines which CI to use at startup based on this parameter, and loads the appropriate plugin. This happens in the `bxmain()` function in `main.cc`:

```cpp
// read a param to decide which config interface to start.
// If one exists, start it.  If not, just begin.
bx_param_enum_c *ci_param = SIM->get_param_enum(BXPN_SEL_CONFIG_INTERFACE);
const char *ci_name = ci_param->get_selected();
#if BX_WITH_WX
if (!strcmp(ci_name, "wx")) {
  PLUG_load_plugin_var("wx", PLUGTYPE_GUI);
}
else
#endif
{
  PLUG_load_plugin_var(ci_name, PLUGTYPE_CI);
}
ci_param->set_enabled(0);
int status = SIM->configuration_interface(ci_name, CI_START);
```

The available configuration interfaces are determined at startup by scanning for plugins of type `PLUGTYPE_CI`:

```cpp
void bx_init_config_interface_list()
{
  Bit8u i, count = 0;

  count = PLUG_get_plugins_count(PLUGTYPE_CI);
  config_interface_list = (const char**) malloc((count + 1) * sizeof(char*));
  for (i = 0; i < count; i++) {
    config_interface_list[i] = PLUG_get_plugin_name(PLUGTYPE_CI, i);
  }
  config_interface_list[count] = NULL;
  // move default config_intergface to the top of the list
  if (strcmp(config_interface_list[0], BX_DEFAULT_CONFIG_INTERFACE)) {
    for (i = 1; i < count; i++) {
      if (!strcmp(config_interface_list[i], BX_DEFAULT_CONFIG_INTERFACE)) {
        config_interface_list[i] = config_interface_list[0];
        config_interface_list[0] = BX_DEFAULT_CONFIG_INTERFACE;
        break;
      }
    }
  }
}
```

Sources: [main.cc:325-339](), [config.cc:414-434]()

## Runtime vs. Startup Configuration

Some Bochs parameters can only be changed before the simulation starts, while others can be modified during runtime. The runtime-modifiable parameters are organized in a special "runtime" menu that's accessible while the simulation is running.

### Runtime Configuration Architecture

```mermaid
graph TD
    SIM["SIM (bx_simulator_interface_c)"] --> Register["register_runtime_config_handler()"]
    Register --> Handler["rt_conf_handler_t"]
    
    SIM --> Update["update_runtime_options()"]
    Update --> Menu["menu.runtime"]
    
    Menu --> FloppyA["floppya"]
    Menu --> FloppyB["floppyb"]
    Menu --> CDROM["cdrom"]
    Menu --> USB["usb"]
    Menu --> Log["log"]
    Menu --> Misc["misc"]
    
    Handler --> Device["Device-specific handler"]
    Device --> DeviceParams["Device parameters"]
```

### Startup-only parameters:
- Memory size (`memory.standard.ram.guest`)
- CPU model (`cpu.model`)
- Number of processors/cores (`cpu.n_processors`, `cpu.n_cores`)
- PCI configuration (`pci.*`)
- Most hardware device settings

### Runtime-modifiable parameters:
- Floppy/CD-ROM disk images (`floppya.*`, `floppyb.*`, `ata.*.cdrom.*`)
- Instructions per second (`cpu.ips`)
- Logging options (`log.*`)
- Mouse/keyboard settings (`keyboard_mouse.*`)
- USB device settings (`ports.usb.*`)

The Runtime option menu is available in all CI implementations and provides access to the parameters that can be safely changed while the simulation is running. Devices can register runtime configuration handlers using:

```cpp
int bx_real_sim_c::register_runtime_config_handler(void *dev, rt_conf_handler_t handler)
{
  rt_conf_entry_t *entry = new rt_conf_entry_t;
  entry->id = ++rt_conf_id;
  entry->device = dev;
  entry->handler = handler;
  entry->next = NULL;
  
  // Add to linked list of handlers
  if (rt_conf_entries == NULL) {
    rt_conf_entries = entry;
  } else {
    rt_conf_entry_t *temp = rt_conf_entries;
    while (temp->next) {
      temp = temp->next;
    }
    temp->next = entry;
  }
  return entry->id;
}
```

Sources: [gui/textconfig.cc:73-91](), [gui/siminterface.cc:1890-1915](), [gui/siminterface.cc:1930-1950]()

## Configuration Files

Bochs uses a configuration file called `.bochsrc` to store parameter settings. This file can be edited manually or through the Configuration Interface.

The file format consists of parameter names followed by their values:

```
# Example .bochsrc file
config_interface: wx
cpu: model=core2_penryn_t9600, count=1, ips=50000000, reset_on_triple_fault=1
memory: guest=512, host=256, block_size=512
display_library: sdl, options=fullscreen,hideIPS
```

The Configuration Interface can load settings from this file and save changes back to it. This allows users to create different configurations for different virtual machines.

### Configuration File Processing

```mermaid
flowchart TD
    Start["Bochs Startup"] --> CheckRC["Check for .bochsrc"]
    CheckRC --> ParseRC["parse_bochsrc()"]
    ParseRC --> ParseLine["parse_line_formatted()"]
    ParseLine --> FindParam["SIM->get_param()"]
    FindParam --> SetParam["param->set()"]
    
    SetParam --> CmdLine["Parse command line options"]
    CmdLine --> StartCI["Start Configuration Interface"]
    StartCI --> BeginSim["Begin Simulation"]
```

The configuration file is processed during Bochs startup. The `parse_bochsrc()` function reads the file line by line, and each line is parsed to extract parameter names and values. The parameters are then set in the parameter tree using the simulator interface.

Command line options can override settings from the configuration file, and the Configuration Interface can further modify the settings before the simulation begins.

The configuration file can also include other configuration files using the `#include` directive, allowing for modular configuration setups.

Sources: [.bochsrc](), [config.cc:62-148](), [main.cc:1000-1100](), [doc/man/bochsrc.5:1-100]()

## Plugin Architecture

The Configuration Interface in Bochs is implemented using a plugin architecture. This allows different CIs to be loaded dynamically at runtime.

Each CI is implemented as a plugin that registers itself with the simulator:

```cpp
PLUGIN_ENTRY_FOR_MODULE(textconfig)
{
  if (mode == PLUGIN_INIT) {
    SIM->register_configuration_interface("textconfig", text_ci_callback, NULL);
    SIM->set_notify_callback(textconfig_notify_callback, NULL);
  } else if (mode == PLUGIN_PROBE) {
    return (int)PLUGTYPE_CI;
  }
  return 0; // Success
}
```

### Configuration Interface Plugin System

```mermaid
flowchart TD
    Plugin["PLUGIN_ENTRY_FOR_MODULE()"] --> Init["PLUGIN_INIT mode"]
    Plugin --> Probe["PLUGIN_PROBE mode"]
    
    Init --> Register["SIM->register_configuration_interface()"]
    Register --> Callback["text_ci_callback"]
    
    Init --> SetNotify["SIM->set_notify_callback()"]
    SetNotify --> NotifyCallback["textconfig_notify_callback"]
    
    Probe --> ReturnType["Return PLUGTYPE_CI"]
    
    Load["PLUG_load_plugin_var()"] --> PluginInit["Plugin initialization"]
    PluginInit --> Register
    
    SIM["SIM->configuration_interface()"] --> Callback
```

The plugin system is initialized during Bochs startup, and the appropriate CI plugin is loaded based on the user's configuration. The plugin registers a callback function that the simulator interface calls to interact with the configuration interface.

The configuration interface callback function handles different commands:
- `CI_START`: Start the configuration interface
- `CI_RUNTIME_CONFIG`: Show runtime configuration options
- `CI_SHUTDOWN`: Shut down the configuration interface

Each plugin must also register a notify callback function that handles events from the simulator, such as log messages and parameter queries.

Sources: [gui/textconfig.cc:97-106](), [main.cc:325-339](), [gui/siminterface.cc:1800-1850]()

## Summary

The Configuration Interface in Bochs provides a flexible system for viewing and modifying the many parameters that control the emulator's behavior. Its modular design allows for different interface implementations while maintaining a clean separation from the simulator core through the Simulator Interface layer.

The parameter tree organizes the many configuration options in a logical hierarchy, and the events system enables communication between the CI and the simulator. Multiple CI implementations (text, wxWidgets, Win32) provide options for different user preferences and platforms, all using the same underlying architecture.

Sources: [gui/siminterface.h:21-52](), [PARAM_TREE.txt](), [config.cc]()

---

# Page: Debugging Facilities

# Debugging Facilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/bx_debug/dbg_breakpoints.cc](bochs/bx_debug/dbg_breakpoints.cc)
- [bochs/bx_debug/dbg_main.cc](bochs/bx_debug/dbg_main.cc)
- [bochs/bx_debug/debug.h](bochs/bx_debug/debug.h)
- [bochs/cpu/debugstuff.cc](bochs/cpu/debugstuff.cc)

</details>



The Bochs emulator includes a powerful set of debugging facilities to assist in low-level system and software development. This page provides an overview of the debugger architecture, command interface, and key debugging capabilities available in Bochs. For more detailed information about specific debugger commands and their syntax, see [Internal Debugger](#6.1).

## Debugger Architecture

The Bochs debugging system is conditionally compiled with the `BX_DEBUGGER` macro and can be enabled at build time. It integrates tightly with the CPU emulation to provide real-time debugging and inspection capabilities.

### Debugger Core Components

```mermaid
graph TD
    subgraph "Debugger Core"
        dbgMain["bx_dbg_main"]
        userInput["bx_dbg_user_input_loop"]
        cmdInterp["bx_dbg_interpret_line"]
        parser["bxparse"]
        lexer["bxlex"]
    end
    
    subgraph "Breakpoint System"
        breakpoints["Breakpoint Management"]
        vbreak["Virtual Address Breakpoints<br>(CS:EIP)"]
        lbreak["Linear Address Breakpoints"]
        pbreak["Physical Address Breakpoints"]
        wpoints["Memory Watchpoints<br>(Read/Write)"]
    end
    
    subgraph "CPU Interfacing"
        execHooks["Execution Hooks"]
        memHooks["Memory Access Hooks"]
        excepHooks["Exception/Interrupt Hooks"]
    end
    
    subgraph "UI Integration"
        txtUI["Text UI<br>(readline support)"]
        guiDBG["GUI Debugger<br>(Optional)"]
    end
    
    dbgMain --> userInput
    userInput --> cmdInterp
    cmdInterp --> parser
    parser --> lexer
    
    dbgMain --> breakpoints
    breakpoints --> vbreak
    breakpoints --> lbreak
    breakpoints --> pbreak
    breakpoints --> wpoints
    
    dbgMain --> execHooks
    dbgMain --> memHooks
    dbgMain --> excepHooks
    
    userInput --> txtUI
    userInput --> guiDBG
```

The debugger initialization happens in `bx_dbg_init()` which sets up the default state for the debugger, including batch DMA settings, guard flags, and auto-disassemble options. The main debugger entry point is `bx_dbg_main()`, which initializes the debugger log, sets up signal handlers, and enters the user input loop.

Sources: [bochs/bx_debug/dbg_main.cc:214-232](), [bochs/bx_debug/debug.h:29-85](), [bochs/bx_debug/dbg_breakpoints.cc:26-301](), [bochs/bx_debug/dbg_main.cc:329-359]()

## Debugger-CPU Integration

The Bochs debugger hooks into the CPU emulation at various points to monitor execution, check for breakpoints, and analyze memory accesses.

### Execution Flow and Breakpoint Handling

```mermaid
sequenceDiagram
    participant CPU as "CPU Emulation"
    participant BP as "Breakpoint System"
    participant WP as "Watchpoint System"
    participant DBG as "Debugger Core"
    participant UI as "User Interface"
    
    Note over CPU,UI: Normal Execution
    CPU->>BP: Check instruction breakpoints
    BP-->>CPU: Continue if no breakpoint hit
    CPU->>WP: Check memory watchpoints on access
    WP-->>CPU: Continue if no watchpoint hit
    
    Note over CPU,UI: Breakpoint Hit
    CPU->>BP: Instruction matches breakpoint
    BP->>DBG: Notify breakpoint hit
    DBG->>UI: Display current state
    UI->>DBG: Wait for user command
    DBG->>CPU: Resume execution when requested
    
    Note over CPU,UI: Exception/Interrupt
    CPU->>DBG: Notify exception (bx_dbg_exception)
    DBG-->>CPU: Continue execution
    CPU->>DBG: Notify interrupt (bx_dbg_interrupt)
    DBG-->>CPU: Continue execution
```

The debugger receives notifications from the CPU through callback functions:
- `bx_dbg_exception()` - Called when CPU generates an exception
- `bx_dbg_interrupt()` - Called when an interrupt occurs
- `bx_dbg_halt()` - Called when CPU enters halt state
- `bx_dbg_lin_memory_access()` - Called on linear memory accesses
- `bx_dbg_phy_memory_access()` - Called on physical memory accesses

Memory watchpoints are checked through the `bx_dbg_check_memory_watchpoints()` function, which is called on every memory access when watchpoints are enabled.

Sources: [bochs/bx_debug/dbg_main.cc:549-588](), [bochs/bx_debug/dbg_main.cc:609-633](), [bochs/bx_debug/dbg_main.cc:687-777]()

## Command Interface and User Interaction

The Bochs debugger provides a command-line interface for interacting with the emulator. Commands can be entered directly or loaded from script files.

### Command Processing Flow

```mermaid
graph TD
    subgraph "Command Flow"
        input["User Input<br>(stdin/GUI)"]
        lexParse["Lexical Analysis & Parsing<br>(bx_add_lex_input, bxparse)"]
        cmdExec["Command Execution<br>(Command-specific functions)"]
        result["Result Display<br>(dbg_printf)"]
    end
    
    subgraph "Command Categories"
        execCtrl["Execution Control<br>continue, step, etc."]
        breaks["Breakpoint Management<br>vbreak, lbreak, pbreak"]
        inspect["System Inspection<br>info, examine, disassemble"]
        memMgmt["Memory Management<br>setmem, writemem, etc."]
        tracing["Tracing & Logging<br>trace, trace-reg, trace-mem"]
    end
    
    input --> lexParse
    lexParse --> cmdExec
    cmdExec --> result
    
    cmdExec --> execCtrl
    cmdExec --> breaks
    cmdExec --> inspect
    cmdExec --> memMgmt
    cmdExec --> tracing
```

The command processing flow begins with `bx_dbg_user_input_loop()` which reads input from the user or script file. The input is then passed to `bx_dbg_interpret_line()` which adds it to the lexical analyzer with `bx_add_lex_input()` and calls `bxparse()` to parse and execute the command.

The debugger supports command history and readline functionality when compiled with libreadline support. It also supports nested script files through the `source` command, which is handled by `bx_nest_infile()`.

Sources: [bochs/bx_debug/dbg_main.cc:307-367](), [bochs/bx_debug/dbg_main.cc:369-464](), [bochs/bx_debug/dbg_main.cc:466-488]()

### Key Command Categories

| Category | Example Commands | Description | Implementation |
|----------|-----------------|-------------|----------------|
| Execution Control | `continue`, `step`, `quit` | Control execution flow | `bx_dbg_continue_command()`, `bx_dbg_stepN_command()`, `bx_dbg_quit_command()` |
| Breakpoints | `vbreak`, `lbreak`, `pbreak` | Set breakpoints | `bx_dbg_vbreakpoint_command()`, `bx_dbg_lbreakpoint_command()`, `bx_dbg_pbreakpoint_command()` |
| CPU State | `info registers`, `info flags` | Display CPU state | `bx_dbg_info_registers_command()`, `bx_dbg_info_flags()` |
| Memory | `x` (examine), `setmem`, `writemem` | View/modify memory | `bx_dbg_examine_command()`, `bx_dbg_setpmem_command()`, `bx_dbg_writemem_command()` |
| Debugging | `trace`, `trace-reg`, `trace-mem` | Enable tracing | `bx_dbg_trace_command()`, `bx_dbg_trace_reg_command()`, `bx_dbg_trace_mem_command()` |
| Disassembly | `disassemble`, `u` (unassemble) | Disassemble code | `bx_dbg_disassemble_command()` |

Sources: [bochs/bx_debug/dbg_main.cc:1290-1315](), [bochs/bx_debug/debug.h:94-176]()

## Breakpoint and Watchpoint System

The Bochs debugger supports several types of breakpoints and watchpoints to monitor program execution and memory access.

### Types of Breakpoints

| Type | Command | Description | Implementation |
|------|---------|-------------|----------------|
| Virtual | `vbreak CS:EIP` | Breaks on specific CS:EIP combination | `bx_dbg_vbreakpoint_command()` |
| Linear | `lbreak ADDR` | Breaks when linear address is executed | `bx_dbg_lbreakpoint_command()` |
| Physical | `pbreak ADDR` | Breaks when physical address is executed | `bx_dbg_pbreakpoint_command()` |
| Mode | `modebp` | Breaks on CPU mode switches | `bx_dbg_modebp_command()` |
| VMExit | `vmexitbp` | Breaks on VM exits (with VMX) | `bx_dbg_vmexitbp_command()` |
| Time | `tb` | Breaks after specific time period | `bx_dbg_timebp_command()` |

The breakpoint system is implemented through the `bx_guard_t` structure, which contains arrays for different types of breakpoints:

```mermaid
graph TD
    subgraph "bx_guard_t Structure"
        guard["bx_guard_t"]
        iaddr["iaddr (Instruction Address Breakpoints)"]
        vir["vir[] (Virtual Breakpoints)"]
        lin["lin[] (Linear Breakpoints)"]
        phy["phy[] (Physical Breakpoints)"]
        flags["guard_for (Enabled Breakpoint Types)"]
    end
    
    guard --> iaddr
    iaddr --> vir
    iaddr --> lin
    iaddr --> phy
    guard --> flags
```

Each breakpoint type has a corresponding implementation function that adds the breakpoint to the appropriate array and updates the `guard_for` flags to enable checking for that type of breakpoint.

### Watchpoints for Memory Access

The debugger can monitor read and write accesses to physical memory addresses:

```
watch [read|write] ADDR [LEN]
```

Watchpoints are stored in the global arrays `read_watchpoint[]` and `write_watchpoint[]`. When a memory access matches a watchpoint, execution is paused (unless watchpoint continuation is enabled with `watch continue`).

Memory access checking is performed by `bx_dbg_check_memory_watchpoints()`, which is called from the memory access hooks `bx_dbg_lin_memory_access()` and `bx_dbg_phy_memory_access()`.

Sources: [bochs/bx_debug/dbg_main.cc:598-607](), [bochs/bx_debug/dbg_main.cc:609-641](), [bochs/bx_debug/dbg_breakpoints.cc:211-301](), [bochs/bx_debug/debug.h:233-313]()

## CPU and Memory Inspection

Bochs provides comprehensive facilities for examining CPU state and memory contents.

### Register State Display

The debugger can display different categories of registers through the `info registers` command with various flags:

| Command | Register Type | Description | Implementation |
|---------|---------------|-------------|----------------|
| `info registers` | General Purpose | RAX/EAX, RBX/EBX, etc. | `bx_dbg_info_registers_command(BX_INFO_GENERAL_PURPOSE_REGS)` |
| `info registers fpu` | FPU | Floating-point registers (ST0-ST7) | `bx_dbg_print_fpu_state()` |
| `info registers mmx` | MMX | MMX registers (MM0-MM7) | `bx_dbg_print_mmx_state()` |
| `info registers sse` | SSE | XMM registers | `bx_dbg_print_sse_state()` |
| `info registers ymm` | AVX | YMM registers | `bx_dbg_print_avx_state(BX_VL256)` |
| `info registers zmm` | AVX-512 | ZMM registers | `bx_dbg_print_avx_state(BX_VL512)` |
| `info registers amx` | AMX | AMX tile registers | `bx_dbg_print_amx_state()` |

The register display functions access CPU state through the Bochs parameter tree, using `SIM->get_param_num()` to retrieve register values from the appropriate CPU.

```mermaid
graph TD
    subgraph "Register Display Commands"
        infoRegs["info registers"]
        gpRegs["General Purpose Registers"]
        fpuRegs["FPU Registers"]
        mmxRegs["MMX Registers"]
        sseRegs["SSE Registers"]
        avxRegs["AVX Registers"]
        amxRegs["AMX Registers"]
    end
    
    subgraph "Implementation Functions"
        infoRegsCmd["bx_dbg_info_registers_command()"]
        printFpu["bx_dbg_print_fpu_state()"]
        printMmx["bx_dbg_print_mmx_state()"]
        printSse["bx_dbg_print_sse_state()"]
        printAvx["bx_dbg_print_avx_state()"]
        printAmx["bx_dbg_print_amx_state()"]
    end
    
    infoRegs --> infoRegsCmd
    infoRegsCmd --> gpRegs
    infoRegsCmd --> fpuRegs
    infoRegsCmd --> mmxRegs
    infoRegsCmd --> sseRegs
    infoRegsCmd --> avxRegs
    infoRegsCmd --> amxRegs
    
    fpuRegs --> printFpu
    mmxRegs --> printMmx
    sseRegs --> printSse
    avxRegs --> printAvx
    amxRegs --> printAmx
```

Sources: [bochs/bx_debug/dbg_main.cc:807-948](), [bochs/bx_debug/dbg_main.cc:1176-1284](), [bochs/bx_debug/debug.h:138-146]()

### Memory Examination

Memory can be inspected using the `x` (examine) command with various format options:

```
x /[format][size] ADDR
```

Where:
- Format can be x (hex), d (decimal), u (unsigned), o (octal), t (binary), or c (char)
- Size can be b (byte), h (half-word), w (word), g (giant word)

The memory examination is implemented in `bx_dbg_examine_command()`, which uses `bx_dbg_read_linear()` or `bx_dbg_phy_indirect()` to read memory contents based on the address type. The memory contents are then formatted according to the specified format and size.

Memory can also be saved or loaded using:
- `writemem FILENAME LADDR LEN` - Save memory to a file
- `loadmem FILENAME LADDR` - Load memory from a file
- `setpmem ADDR LEN VAL` - Set physical memory to a value

Sources: [bochs/bx_debug/dbg_main.cc:645-693](), [bochs/bx_debug/dbg_main.cc:1424-1492]()

## Tracing and Logging

Bochs provides several facilities for tracing execution and logging system events.

### Trace Types

| Command | Description | Implementation |
|---------|-------------|----------------|
| `trace on` | Traces all instructions executed | `bx_dbg_trace_command(true)` |
| `trace-reg on` | Traces register changes | `bx_dbg_trace_reg_command(true)` |
| `trace-mem on` | Traces memory accesses | `bx_dbg_trace_mem_command(true)` |

Each trace command sets a corresponding flag in the CPU object:
- `trace` - Controls instruction tracing
- `trace_reg` - Controls register tracing
- `trace_mem` - Controls memory access tracing

The trace output includes detailed information about each instruction executed, register changes, or memory accesses, depending on the trace type enabled.

### Memory Access Tracing

When memory access tracing is enabled, the debugger logs details about each read and write through the `bx_dbg_lin_memory_access()` and `bx_dbg_phy_memory_access()` functions:

```
[CPU0 RD]: LIN 0x10000 PHY 0x10000 (len=4, MEM): 0x12345678
[CPU0 WR]: LIN 0x20000 PHY 0x20000 (len=1, MEM): 0x42
```

The memory access hooks also check for watchpoints by calling `bx_dbg_check_memory_watchpoints()`.

### Debugger Logging

The debugger can log all commands and output to a file specified by the `debugger_log_filename` parameter. Output is written using the `dbg_printf()` function, which writes to both the debugger log file and the debugger output interface.

```mermaid
graph TD
    subgraph "Tracing System"
        traceCmd["trace command"]
        traceRegCmd["trace-reg command"]
        traceMemCmd["trace-mem command"]
        cpuTrace["CPU.trace flag"]
        cpuTraceReg["CPU.trace_reg flag"]
        cpuTraceMem["CPU.trace_mem flag"]
        memAccess["Memory Access"]
        memAccessHook["bx_dbg_lin/phy_memory_access()"]
        output["dbg_printf() Output"]
        logFile["Debugger Log File"]
    end
    
    traceCmd --> cpuTrace
    traceRegCmd --> cpuTraceReg
    traceMemCmd --> cpuTraceMem
    
    memAccess --> memAccessHook
    cpuTraceMem --> memAccessHook
    memAccessHook --> output
    output --> logFile
```

Sources: [bochs/bx_debug/dbg_main.cc:1296-1315](), [bochs/bx_debug/dbg_main.cc:695-777](), [bochs/bx_debug/dbg_main.cc:138-150](), [bochs/bx_debug/dbg_main.cc:244-254]()

## Command Mapping (User Space to Code Space)

This diagram shows how user-facing commands map to internal code functions in the debugger. The command parser (`bxparse`) identifies commands and calls the appropriate implementation functions.

```mermaid
graph LR
    subgraph "User Commands"
        cmd1["continue"]
        cmd2["step N"]
        cmd3["vbreak CS:EIP"]
        cmd4["lbreak ADDR"]
        cmd5["pbreak ADDR"]
        cmd6["info registers"]
        cmd7["examine /fmt ADDR"]
        cmd8["trace on/off"]
        cmd9["modebp"]
        cmd10["vmexitbp"]
        cmd11["watch read/write ADDR"]
    end
    
    subgraph "Bochs Code Functions"
        func1["bx_dbg_continue_command()"]
        func2["bx_dbg_stepN_command()"]
        func3["bx_dbg_vbreakpoint_command()"]
        func4["bx_dbg_lbreakpoint_command()"]
        func5["bx_dbg_pbreakpoint_command()"]
        func6["bx_dbg_info_registers_command()"]
        func7["bx_dbg_examine_command()"]
        func8["bx_dbg_trace_command()"]
        func9["bx_dbg_modebp_command()"]
        func10["bx_dbg_vmexitbp_command()"]
        func11["bx_dbg_watch()"]
    end
    
    cmd1 --> func1
    cmd2 --> func2
    cmd3 --> func3
    cmd4 --> func4
    cmd5 --> func5
    cmd6 --> func6
    cmd7 --> func7
    cmd8 --> func8
    cmd9 --> func9
    cmd10 --> func10
    cmd11 --> func11
```

The command processing flow:
1. User enters a command
2. `bx_dbg_user_input_loop()` reads the command
3. `bx_dbg_interpret_line()` passes it to the lexer/parser
4. `bxparse()` parses the command and calls the appropriate function
5. The function executes the command and outputs results via `dbg_printf()`

Sources: [bochs/bx_debug/dbg_main.cc:307-367](), [bochs/bx_debug/debug.h:94-176](), [bochs/bx_debug/dbg_main.cc:1290-1422]()

## Conditional Breakpoints

Bochs supports conditional breakpoints, allowing breakpoints to be triggered only when a specified condition is true:

```
vbreak CS:EIP if CONDITION
lbreak ADDR if CONDITION
pbreak ADDR if CONDITION
```

The condition can be any expression that evaluates to a boolean value. For example:

```
vbreak 0x1000:0x1234 if EAX == 0x42
```

This breakpoint will only trigger if EAX contains the value 0x42 when execution reaches CS:EIP 0x1000:0x1234.

Conditions are stored as strings in the breakpoint structure and evaluated when the breakpoint is hit using `bx_dbg_eval_condition()`. The condition string is prepared by the `prepare_condition()` function, which adds a newline character to the end of the condition string to ensure proper parsing.

```mermaid
graph TD
    subgraph "Conditional Breakpoint Flow"
        bpCmd["Breakpoint Command<br>with Condition"]
        prepCond["prepare_condition()"]
        storeCond["Store in Breakpoint Structure"]
        bpHit["Breakpoint Hit"]
        evalCond["bx_dbg_eval_condition()"]
        decision{"Condition True?"}
        stop["Stop Execution"]
        cont["Continue Execution"]
    end
    
    bpCmd --> prepCond
    prepCond --> storeCond
    bpHit --> evalCond
    evalCond --> decision
    decision -->|"Yes"| stop
    decision -->|"No"| cont
```

Sources: [bochs/bx_debug/dbg_breakpoints.cc:200-210](), [bochs/bx_debug/debug.h:176]()

## Integration with Bochs GUI

The debugger can operate in either text mode or through a graphical user interface (GUI). When using the GUI:

- Commands can be entered through the GUI's command input
- Results are displayed in the GUI's output area
- The CPU state can be visualized in the GUI
- Memory and disassembly can be viewed in dedicated windows

The code detects whether a GUI debugger is available through `SIM->has_debug_gui()` and adapts its behavior accordingly. When a GUI debugger is present, the debugger gets commands from the GUI using `SIM->debug_get_next_command()` instead of reading from stdin.

```mermaid
graph TD
    subgraph "Debugger UI Integration"
        getCmd["bx_get_command()"]
        hasGui{"SIM->has_debug_gui()?"}
        guiCmd["SIM->debug_get_next_command()"]
        readlineCmd["readline() or fgets()"]
        processCmd["Process Command"]
        outputResult["dbg_printf() Output"]
        guiDisplay["GUI Display"]
        textDisplay["Text Console Display"]
    end
    
    getCmd --> hasGui
    hasGui -->|"Yes"| guiCmd
    hasGui -->|"No"| readlineCmd
    guiCmd --> processCmd
    readlineCmd --> processCmd
    processCmd --> outputResult
    outputResult --> guiDisplay
    outputResult --> textDisplay
```

The debugger also handles Ctrl-C interrupts differently based on whether a GUI is present. With a GUI, it checks if the interrupt is coming from the simulator thread to avoid GUI deadlocks.

Key integration points:
- `SIM->has_debug_gui()` - Checks if a GUI debugger is available
- `SIM->debug_get_next_command()` - Gets commands from the GUI
- `SIM->debug_puts()` - Sends output to the GUI
- `bx_debug_ctrlc_handler()` - Handles Ctrl-C interrupts

Sources: [bochs/bx_debug/dbg_main.cc:268-273](), [bochs/bx_debug/dbg_main.cc:369-394](), [bochs/bx_debug/dbg_main.cc:523-547](), [bochs/bx_debug/dbg_main.cc:138-150]()

## Conclusion

The Bochs debugger provides a comprehensive set of tools for debugging system-level code, operating systems, and applications running in the emulated environment. Its tight integration with the CPU emulation allows for precise control and inspection of the emulated system state.

For specific details on debugger commands and usage, refer to the [Internal Debugger](#6.1) and [Logging and Tracing](#6.2) pages.

---

# Page: Internal Debugger

# Internal Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/bx_debug/dbg_breakpoints.cc](bochs/bx_debug/dbg_breakpoints.cc)
- [bochs/bx_debug/dbg_main.cc](bochs/bx_debug/dbg_main.cc)
- [bochs/bx_debug/debug.h](bochs/bx_debug/debug.h)
- [bochs/cpu/debugstuff.cc](bochs/cpu/debugstuff.cc)

</details>



The Bochs Internal Debugger is a built-in debugging facility that allows users to inspect and control the emulated system at runtime. It provides capabilities for examining CPU state, memory contents, setting breakpoints, single-stepping through code, and more. This document explains how to use the debugger, describes its architecture, and details its various features.

For information about general logging features, see [Logging and Tracing](#6.2).

## Overview of the Debugger Architecture

The Internal Debugger is an integral part of Bochs, available when compiled with the `BX_DEBUGGER` preprocessor macro enabled. It provides a command-line interface for debugging the emulated machine, with capabilities similar to those found in native debuggers like GDB.

```mermaid
graph TD
    subgraph "Debugger Components"
        UserInterface["Command Interface<br>bx_dbg_user_input_loop()"]
        CommandParser["Command Parser<br>bxparse()"]
        CommandInterpreter["Command Interpreter<br>bx_dbg_interpret_line()"]
        BreakpointManager["Breakpoint Manager<br>bx_guard_t"]
        WatchpointManager["Watchpoint Manager<br>bx_watchpoint"]
        CPUInterface["CPU Interface<br>dbg_cpu_list[]"]
    end
    
    subgraph "Bochs Core"
        CPU["CPU Emulation<br>BX_CPU_C"]
        Memory["Memory System"]
        Devices["Device Emulation"]
    end
    
    UserInterface --> CommandParser
    CommandParser --> CommandInterpreter
    CommandInterpreter --> BreakpointManager
    CommandInterpreter --> WatchpointManager
    CommandInterpreter --> CPUInterface
    
    CPUInterface --> CPU
    WatchpointManager --> Memory
    BreakpointManager --> CPU
    CPU --> Memory
    CPU --> Devices
```

Sources: [bochs/bx_debug/dbg_main.cc:283-306](), [bochs/bx_debug/dbg_main.cc:212-232](), [bochs/bx_debug/debug.h:242-312]()

## Debugger Initialization and Main Loop

The debugger is initialized during Bochs startup and enters a command loop when activated. The debugger can be started automatically when Bochs launches or when certain conditions (like breakpoints) are hit.

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Command Interface"
    participant Parser as "Command Parser"
    participant Interpreter as "Command Interpreter"
    participant CPU as "CPU Emulation"
    
    Note over Interface: Debugger starts with bx_dbg_main()
    Interface->>Interface: Initialize debugger
    loop Command Loop
        User->>Interface: Enter command
        Interface->>Parser: bx_add_lex_input(cmd)
        Parser->>Interpreter: bxparse()
        Interpreter->>CPU: Execute command
        CPU->>Interpreter: Return result
        Interpreter->>Interface: Display result
    end
```

The main entry point for the debugger is `bx_dbg_main()`, which initializes the debugger and enters the command processing loop. The function `bx_dbg_user_input_loop()` repeatedly reads commands from the user, processes them, and displays the results.

The initialization process in `bx_dbg_init()` sets up the debugger state, including:
- Initializing DMA batch settings
- Setting up guard structures for breakpoints
- Configuring default display formats and disassembly settings

Sources: [bochs/bx_debug/dbg_main.cc:214-228](), [bochs/bx_debug/dbg_main.cc:235-304](), [bochs/bx_debug/dbg_main.cc:313-366]()

## Command Processing

Commands are processed through several stages:

1. Command input is read from stdin, a script file, or the GUI using `bx_get_command()`
2. The input is lexically analyzed and parsed with `bx_add_lex_input()` and `bxparse()`
3. The parsed command is interpreted and executed via `bx_dbg_interpret_line()`
4. Results are displayed to the user through `dbg_printf()`

The debugger supports multiple input sources:
- Standard input for interactive use
- Script files via the `source` command (nested up to `BX_INFILE_DEPTH` levels)
- GUI debugger interface when available

The debugger also supports command extensions through the `bx_dbg_extensions()` function, allowing for customization and expansion of the debugger's capabilities.

```mermaid
flowchart TD
    subgraph "Command Processing Flow"
        Input["Input Sources<br>stdin/file/GUI"]
        GetCmd["bx_get_command()"]
        LexInput["bx_add_lex_input()"]
        Parse["bxparse()"]
        Interpret["bx_dbg_interpret_line()"]
        Execute["Command Execution"]
        Output["dbg_printf()"]
    end
    
    Input --> GetCmd
    GetCmd --> LexInput
    LexInput --> Parse
    Parse --> Interpret
    Interpret --> Execute
    Execute --> Output
    
    subgraph "Input Sources"
        StdIn["Standard Input"]
        ScriptFile["Script Files"]
        GUI["GUI Interface"]
    end
    
    StdIn --> Input
    ScriptFile --> Input
    GUI --> Input
```

Sources: [bochs/bx_debug/dbg_main.cc:307-311](), [bochs/bx_debug/dbg_main.cc:369-463](), [bochs/bx_debug/dbg_main.cc:138-150]()

## Breakpoint Types and Management

The debugger supports three types of breakpoints:

1. **Virtual breakpoints** - Set at a specific CS:EIP location using `vbreak`
2. **Linear breakpoints** - Set at a linear memory address using `lbreak`
3. **Physical breakpoints** - Set at a physical memory address using `pbreak`

```mermaid
graph TD
    subgraph "Breakpoint Commands"
        SetBreak["Set Breakpoint<br>vbreak/lbreak/pbreak"]
        DelBreak["Delete Breakpoint<br>del"]
        EnableBreak["Enable Breakpoint<br>bpe"]
        DisableBreak["Disable Breakpoint<br>bpd"]
        ListBreak["List Breakpoints<br>info break"]
    end
    
    subgraph "bx_guard_t Structure"
        VirtualBreakpoints["Virtual Breakpoints<br>vir[BX_DBG_MAX_VIR_BPOINTS]"]
        LinearBreakpoints["Linear Breakpoints<br>lin[BX_DBG_MAX_LIN_BPOINTS]"]
        PhysicalBreakpoints["Physical Breakpoints<br>phy[BX_DBG_MAX_PHY_BPOINTS]"]
    end
    
    SetBreak --> VirtualBreakpoints
    SetBreak --> LinearBreakpoints
    SetBreak --> PhysicalBreakpoints
    
    DelBreak --> VirtualBreakpoints
    DelBreak --> LinearBreakpoints
    DelBreak --> PhysicalBreakpoints
    
    EnableBreak --> VirtualBreakpoints
    EnableBreak --> LinearBreakpoints
    EnableBreak --> PhysicalBreakpoints
    
    DisableBreak --> VirtualBreakpoints
    DisableBreak --> LinearBreakpoints
    DisableBreak --> PhysicalBreakpoints
    
    ListBreak --> VirtualBreakpoints
    ListBreak --> LinearBreakpoints
    ListBreak --> PhysicalBreakpoints
```

Breakpoints can also be conditional, meaning they only trigger when a specified condition is met. Conditions are expressions that are evaluated when the breakpoint is hit. If the expression evaluates to true, the breakpoint is triggered; otherwise, execution continues.

The debugger also supports special breakpoint types:
- **Mode breakpoints** (`modebp`) - Break when CPU mode changes
- **VMExit breakpoints** (`vmexitbp`) - Break on VM exits (when VMX is enabled)
- **Time breakpoints** (`timebp`) - Break after a specific amount of simulation time

Each breakpoint is assigned a unique ID when created, which is used for enabling, disabling, or deleting the breakpoint later.

Sources: [bochs/bx_debug/debug.h:242-277](), [bochs/bx_debug/dbg_breakpoints.cc:26-346](), [bochs/bx_debug/dbg_main.cc:1404-1422](), [bochs/bx_debug/dbg_main.cc:1326-1375]()

## Breakpoint Implementation

Breakpoints are stored in the `bx_guard_t` structure, which contains arrays for each type of breakpoint. Each breakpoint has a unique ID, a target address, an enabled flag, and an optional condition.

When a breakpoint is hit, the debugger pauses execution and gives control to the user, displaying information about the current CPU state and allowing the user to inspect memory, registers, etc.

```mermaid
classDiagram
    class bx_guard_t {
        +unsigned guard_for
        +struct ibreak
        +bool interrupt_requested
        +struct report
        +struct async
        +struct async_changes_pending
    }
    
    class ibreak {
        +unsigned num_virtual
        +struct vbreak vir[BX_DBG_MAX_VIR_BPOINTS]
        +unsigned num_linear
        +struct lbreak lin[BX_DBG_MAX_LIN_BPOINTS]
        +unsigned num_physical
        +struct pbreak phy[BX_DBG_MAX_PHY_BPOINTS]
    }
    
    class vbreak {
        +Bit32u cs
        +bx_address eip
        +unsigned bpoint_id
        +bool enabled
        +char* condition
    }
    
    class lbreak {
        +bx_address addr
        +unsigned bpoint_id
        +bool enabled
        +char* condition
    }
    
    class pbreak {
        +bx_phy_address addr
        +unsigned bpoint_id
        +bool enabled
        +char* condition
    }
    
    bx_guard_t *-- ibreak
    ibreak *-- vbreak
    ibreak *-- lbreak
    ibreak *-- pbreak
```

The `guard_for` field in the `bx_guard_t` structure uses bit flags to indicate which types of breakpoints are active:
- `BX_DBG_GUARD_IADDR_VIR` (0x0001) - Virtual breakpoints
- `BX_DBG_GUARD_IADDR_LIN` (0x0002) - Linear breakpoints
- `BX_DBG_GUARD_IADDR_PHY` (0x0004) - Physical breakpoints
- `BX_DBG_GUARD_ICOUNT` (0x0010) - Instruction count guard

When breakpoints are added or removed, the `bx_dbg_breakpoint_changed()` function updates the `guard_for` field to reflect the current state of breakpoints.

Sources: [bochs/bx_debug/debug.h:233-313](), [bochs/bx_debug/dbg_breakpoints.cc:29-51](), [bochs/bx_debug/dbg_breakpoints.cc:200-301]()

## Watchpoints

Watchpoints are similar to breakpoints but trigger on memory access rather than code execution. The debugger supports two types of watchpoints:

1. **Read watchpoints** - Trigger when memory is read
2. **Write watchpoints** - Trigger when memory is written

```mermaid
graph TD
    subgraph "Watchpoint Commands"
        SetWatch["Set Watchpoint<br>watch/rwatch/wwatch"]
        DelWatch["Delete Watchpoint<br>unwatch"]
        ListWatch["List Watchpoints<br>info watch"]
        WatchContinue["Watchpoint Continue<br>watch continue"]
    end
    
    subgraph "Watchpoint Storage"
        ReadWatchpoints["Read Watchpoints<br>read_watchpoint[BX_DBG_MAX_WATCHPONTS]"]
        WriteWatchpoints["Write Watchpoints<br>write_watchpoint[BX_DBG_MAX_WATCHPONTS]"]
        WatchpointContinueFlag["watchpoint_continue flag"]
    end
    
    SetWatch --> ReadWatchpoints
    SetWatch --> WriteWatchpoints
    
    DelWatch --> ReadWatchpoints
    DelWatch --> WriteWatchpoints
    
    ListWatch --> ReadWatchpoints
    ListWatch --> WriteWatchpoints
    
    WatchContinue --> WatchpointContinueFlag
    
    MemoryAccess["Memory Access<br>bx_dbg_lin_memory_access()<br>bx_dbg_phy_memory_access()"]
    CheckWatchpoints["bx_dbg_check_memory_watchpoints()"]
    
    MemoryAccess --> CheckWatchpoints
    CheckWatchpoints --> ReadWatchpoints
    CheckWatchpoints --> WriteWatchpoints
```

When a memory access is performed, the `bx_dbg_check_memory_watchpoints()` function is called to check if any watchpoints should be triggered. If a watchpoint is hit, the debugger pauses execution and gives control to the user, similar to a breakpoint.

The `bx_watchpoint` structure is simple, containing just the physical address and length of the watched memory region:

```
struct bx_watchpoint {
  bx_phy_address addr;
  Bit32u len;
};
```

The `watchpoint_continue` flag can be set to allow execution to continue even when watchpoints are hit, which is useful for logging memory accesses without stopping execution.

Sources: [bochs/bx_debug/dbg_main.cc:606-641](), [bochs/bx_debug/dbg_main.cc:695-711](), [bochs/bx_debug/dbg_main.cc:713-777](), [bochs/bx_debug/debug.h:315-323]()

## Memory and Register Examination

The debugger provides commands for examining memory and registers:

### Memory Examination

| Command | Description | Function |
|---------|-------------|----------|
| `x /nfu addr` | Examine linear memory | `bx_dbg_examine_command()` |
| `xp /nfu addr` | Examine physical memory | `bx_dbg_examine_command()` |
| `setpmem addr size val` | Set physical memory | `bx_dbg_setpmem_command()` |
| `writemem file addr len` | Write memory to a file | `bx_dbg_writemem_command()` |
| `loadmem file addr` | Load memory from a file | `bx_dbg_loadmem_command()` |
| `crc addr1 addr2` | Compute CRC32 checksum | `bx_dbg_crc_command()` |

The memory examination commands use format specifiers similar to GDB:
- `n` - Number of items to display
- `f` - Format (x=hex, d=decimal, u=unsigned, o=octal, t=binary, c=char, s=string)
- `u` - Unit size (b=byte, h=halfword, w=word, g=giant word)

### Register Examination

| Command | Description | Function |
|---------|-------------|----------|
| `info registers` | Show general-purpose registers | `bx_dbg_info_registers_command()` |
| `info fpu` | Show FPU registers | `bx_dbg_print_fpu_state()` |
| `info mmx` | Show MMX registers | `bx_dbg_print_mmx_state()` |
| `info sse` | Show SSE registers | `bx_dbg_print_sse_state()` |
| `info ymm` | Show YMM registers (AVX) | `bx_dbg_print_avx_state()` |
| `info zmm` | Show ZMM registers (AVX-512) | `bx_dbg_print_avx_state()` |
| `info amx` | Show AMX registers | `bx_dbg_print_amx_state()` |
| `info segment` | Show segment registers | `bx_dbg_info_segment_regs_command()` |
| `info control` | Show control registers | `bx_dbg_info_control_regs_command()` |
| `info debug` | Show debug registers | `bx_dbg_info_debug_regs_command()` |
| `info flags` | Show CPU flags | `bx_dbg_info_flags()` |

The register examination functions access CPU state through parameter lists, allowing the debugger to work with multiple CPUs in SMP configurations.

```mermaid
flowchart TD
    subgraph "Memory Examination"
        ExamineCmd["bx_dbg_examine_command()"]
        ReadLinear["bx_dbg_read_linear()"]
        ReadPhysical["BX_MEM->dbg_fetch_mem()"]
        FormatOutput["Format and Display"]
    end
    
    subgraph "Register Examination"
        InfoRegisters["bx_dbg_info_registers_command()"]
        GetParamList["dbg_cpu_list[]"]
        GetRegValue["SIM->get_param_num()"]
        FormatRegOutput["Format and Display"]
    end
    
    ExamineCmd --> ReadLinear
    ReadLinear --> ReadPhysical
    ReadPhysical --> FormatOutput
    
    InfoRegisters --> GetParamList
    GetParamList --> GetRegValue
    GetRegValue --> FormatRegOutput
```

Sources: [bochs/bx_debug/dbg_main.cc:645-693](), [bochs/bx_debug/dbg_main.cc:807-1284](), [bochs/bx_debug/debug.h:138-154]()

## CPU State Inspection

The debugger allows detailed inspection of CPU state, including registers, flags, and execution mode. Several helper functions format this information in a readable way:

- `stringify_EFLAGS()` - Format EFLAGS register bits (ID, VIP, VIF, AC, VM, RF, etc.)
- `stringify_CR0()` - Format CR0 register bits (PG, CD, NW, AC, WP, etc.)
- `stringify_CR4()` - Format CR4 register bits (SMAP, SMEP, VMX, PAE, etc.)
- `stringify_MSR_EFER()` - Format EFER MSR bits (FFXSR, NXE, LMA, LME, SCE)
- `stringify_XCR0()` - Format XCR0 register bits (ZMM, YMM, SSE, FPU, etc.)

The debugger can also display CPU mode information using:
- `cpu_mode_string()` - Converts CPU mode to string ("real mode", "v8086 mode", "protected mode", etc.)
- `cpu_state_string()` - Converts CPU state to string ("active", "halted", "in shutdown", etc.)

```mermaid
flowchart TD
    subgraph "CPU State Inspection"
        InfoFlags["bx_dbg_info_flags()"]
        InfoControl["bx_dbg_info_control_regs_command()"]
        InfoSegment["bx_dbg_info_segment_regs_command()"]
        InfoDebug["bx_dbg_info_debug_regs_command()"]
    end
    
    subgraph "Helper Functions"
        StringifyEFLAGS["stringify_EFLAGS()"]
        StringifyCR0["stringify_CR0()"]
        StringifyCR4["stringify_CR4()"]
        StringifyEFER["stringify_MSR_EFER()"]
        StringifyXCR0["stringify_XCR0()"]
        CPUModeString["cpu_mode_string()"]
        CPUStateString["cpu_state_string()"]
    end
    
    InfoFlags --> StringifyEFLAGS
    InfoControl --> StringifyCR0
    InfoControl --> StringifyCR4
    InfoControl --> StringifyEFER
    InfoControl --> StringifyXCR0
    
    subgraph "CPU Mode/State"
        ShowCPUMode["BX_CPU_THIS_PTR get_cpu_mode()"]
        ShowCPUState["BX_CPU_THIS_PTR activity_state"]
    end
    
    ShowCPUMode --> CPUModeString
    ShowCPUState --> CPUStateString
```

The CPU state inspection functions provide detailed information about the current state of the CPU, which is essential for debugging low-level code. The `debug()` method in the `BX_CPU_C` class provides a comprehensive dump of CPU state, including registers, flags, segment registers, and control registers.

Sources: [bochs/cpu/debugstuff.cc:31-146](), [bochs/cpu/debugstuff.cc:199-228](), [bochs/cpu/debugstuff.cc:230-366](), [bochs/bx_debug/dbg_main.cc:1027-1039](), [bochs/bx_debug/dbg_main.cc:1089-1132]()

## Disassembly

The debugger can disassemble code at any location in memory, showing the assembly instructions that would be executed. The disassembly feature supports 16-bit, 32-bit, and 64-bit code, and can display both Intel and AT&T syntax.

```mermaid
flowchart TD
    subgraph "Disassembly Process"
        DisasmCommand["Disassemble Command<br>disasm/u"]
        FetchMemory["bx_dbg_read_linear()<br>BX_MEM->dbg_fetch_mem()"]
        Disassembler["disasm()<br>bxInstruction_c"]
        FormatOutput["Format Output<br>bx_disasm_tbuf"]
        DisplayResult["dbg_printf()"]
    end
    
    DisasmCommand --> FetchMemory
    FetchMemory --> Disassembler
    Disassembler --> FormatOutput
    FormatOutput --> DisplayResult
    
    subgraph "Disassembly Settings"
        SyntaxSetting["disasm_syntax_intel"]
        DisasmSize["bx_debugger.disassemble_size"]
        AutoDisasm["bx_debugger.auto_disassemble"]
    end
    
    SyntaxSetting --> Disassembler
    DisasmSize --> DisasmCommand
    AutoDisasm --> DisasmCommand
```

When disassembling, the debugger fetches memory from the appropriate location, passes it to the disassembler, and formats the output for display. The disassembly shows the address, opcode bytes, and assembly instruction.

The disassembly process involves:
1. Translating the linear address to a physical address using `dbg_xlate_linear2phy()`
2. Fetching the instruction bytes from memory
3. Disassembling the instruction using the appropriate mode (16/32/64-bit)
4. Formatting and displaying the result

The debugger maintains several settings for disassembly:
- `disasm_syntax_intel` - Controls whether to use Intel or AT&T syntax
- `bx_debugger.disassemble_size` - Number of instructions to disassemble
- `bx_debugger.auto_disassemble` - Whether to automatically disassemble after each step

Sources: [bochs/cpu/debugstuff.cc:150-197](), [bochs/bx_debug/dbg_main.cc:125-129](), [bochs/bx_debug/debug.h:348]()

## Execution Control

The debugger provides several commands for controlling the execution of the emulated system:

- `c` / `cont` - Continue execution until a breakpoint is hit
- `s` / `step [count]` - Step one or more instructions
- `n` / `next` - Step over (execute function calls as a single step)
- `set reg=val` - Set register value
- `modebp` - Break on CPU mode change
- `vmexitbp` - Break on VM exit (when VMX is enabled)
- `timebp [abs] time` - Break after a specific amount of simulation time

```mermaid
flowchart TD
    subgraph "Execution Control Flow"
        Start["Start Debugging"]
        UserInput["User Input Loop<br>bx_dbg_user_input_loop()"]
        Continue["Continue Execution<br>bx_dbg_continue_command()"]
        Step["Step Instruction<br>bx_dbg_stepN_command()"]
        Next["Step Over<br>bx_dbg_step_over_command()"]
        
        subgraph "Special Breakpoints"
            TimeBreak["Time Breakpoint<br>bx_dbg_timebp_command()"]
            ModeBreak["Mode Breakpoint<br>bx_dbg_modebp_command()"]
            VMExitBreak["VMExit Breakpoint<br>bx_dbg_vmexitbp_command()"]
        end
        
        subgraph "Break Events"
            Breakpoint["Hit Breakpoint"]
            Watchpoint["Hit Watchpoint"]
            CtrlC["Ctrl-C<br>bx_debug_ctrlc_handler()"]
        end
    end
    
    Start --> UserInput
    UserInput --> Continue
    UserInput --> Step
    UserInput --> Next
    UserInput --> TimeBreak
    UserInput --> ModeBreak
    UserInput --> VMExitBreak
    
    Continue --> Breakpoint
    Continue --> Watchpoint
    Continue --> CtrlC
    
    Step --> UserInput
    Next --> UserInput
    Breakpoint --> UserInput
    Watchpoint --> UserInput
    TimeBreak --> UserInput
    ModeBreak --> UserInput
    VMExitBreak --> UserInput
    CtrlC --> UserInput
```

The execution control commands allow the user to run the emulated system at various speeds, from continuous execution to single-stepping, making it easier to debug complex issues.

The `sim_running` parameter indicates whether the simulation is currently running or waiting for user input. This parameter is used by the GUI to update its display accordingly.

Time breakpoints are implemented using the Bochs timer system. The `timebp_timer` is registered with `bx_pc_system` and triggers when the specified time is reached. Multiple time breakpoints can be queued and will be processed in order.

The debugger also supports interrupting execution with Ctrl-C, which sets the `interrupt_requested` flag in the `bx_guard` structure. This flag is checked during execution, and if set, the debugger regains control.

Sources: [bochs/bx_debug/dbg_main.cc:119-131](), [bochs/bx_debug/dbg_main.cc:523-547](), [bochs/bx_debug/dbg_main.cc:1326-1375](), [bochs/bx_debug/dbg_main.cc:1404-1422](), [bochs/bx_debug/debug.h:94-105]()

## Debugger Commands Reference

Here's a comprehensive table of the most commonly used debugger commands:

| Category | Command | Description | Function |
|----------|---------|-------------|----------|
| **Help** | `help` | Show help information | `bx_dbg_print_help()` |
| **Execution** | `c` / `cont` | Continue execution | `bx_dbg_continue_command()` |
| | `s` / `step [count]` | Step one or more instructions | `bx_dbg_stepN_command()` |
| | `n` / `next` | Step over (execute function calls as a single step) | `bx_dbg_step_over_command()` |
| | `q` / `quit` | Exit the debugger and Bochs | `bx_dbg_quit_command()` |
| **Breakpoints** | `vbreak addr` | Set virtual breakpoint at CS:EIP | `bx_dbg_vbreakpoint_command()` |
| | `lbreak addr` | Set linear breakpoint at linear address | `bx_dbg_lbreakpoint_command()` |
| | `pbreak addr` | Set physical breakpoint at physical address | `bx_dbg_pbreakpoint_command()` |
| | `info break` | Show breakpoint information | `bx_dbg_info_bpoints_command()` |
| | `del n` | Delete breakpoint number n | `bx_dbg_del_breakpoint_command()` |
| | `bpe n` | Enable breakpoint number n | `bx_dbg_en_dis_breakpoint_command()` |
| | `bpd n` | Disable breakpoint number n | `bx_dbg_en_dis_breakpoint_command()` |
| | `modebp` | Break on CPU mode change | `bx_dbg_modebp_command()` |
| | `vmexitbp` | Break on VM exit | `bx_dbg_vmexitbp_command()` |
| | `timebp [abs] time` | Break at specific simulation time | `bx_dbg_timebp_command()` |
| **Watchpoints** | `watch r\|w addr` | Set a watchpoint | `bx_dbg_watch()` |
| | `unwatch [addr]` | Remove watchpoint(s) | `bx_dbg_unwatch()` |
| | `watch continue` | Continue on watchpoints | `bx_dbg_watchpoint_continue()` |
| **Memory** | `x /nfu addr` | Examine memory | `bx_dbg_examine_command()` |
| | `xp /nfu addr` | Examine physical memory | `bx_dbg_examine_command()` |
| | `setpmem addr size val` | Set physical memory | `bx_dbg_setpmem_command()` |
| | `writemem file addr len` | Write memory to a file | `bx_dbg_writemem_command()` |
| | `loadmem file addr` | Load memory from a file | `bx_dbg_loadmem_command()` |
| | `crc addr1 addr2` | Compute CRC32 checksum | `bx_dbg_crc_command()` |
| **Registers** | `info registers` | Show general-purpose registers | `bx_dbg_info_registers_command()` |
| | `info fpu` | Show FPU registers | `bx_dbg_print_fpu_state()` |
| | `info mmx` | Show MMX registers | `bx_dbg_print_mmx_state()` |
| | `info sse` | Show SSE registers | `bx_dbg_print_sse_state()` |
| | `info ymm` | Show YMM registers (AVX) | `bx_dbg_print_avx_state()` |
| | `info zmm` | Show ZMM registers (AVX-512) | `bx_dbg_print_avx_state()` |
| | `info segment` | Show segment registers | `bx_dbg_info_segment_regs_command()` |
| | `info control` | Show control registers | `bx_dbg_info_control_regs_command()` |
| | `info debug` | Show debug registers | `bx_dbg_info_debug_regs_command()` |
| | `set reg=val` | Set register value | Various set functions |
| **Disassembly** | `u [/count] [addr]` | Disassemble code | `bx_dbg_disassemble_command()` |
| | `disasm [/count] [addr]` | Disassemble code | `bx_dbg_disassemble_command()` |
| | `disasm mode` | Toggle disassembly syntax | `bx_dbg_disassemble_switch_mode()` |
| **Tracing** | `trace on\|off` | Enable/disable tracing | `bx_dbg_trace_command()` |
| | `trace-reg on\|off` | Enable/disable register tracing | `bx_dbg_trace_reg_command()` |
| | `trace-mem on\|off` | Enable/disable memory tracing | `bx_dbg_trace_mem_command()` |
| **Stack** | `print-stack [count]` | Show stack contents | `bx_dbg_print_stack_command()` |
| | `where` | Show stack backtrace | `bx_dbg_where_command()` |
| **Symbols** | `load-symbols file` | Load symbols from file | `bx_dbg_symbol_command()` |
| | `info symbols` | Show symbol information | `bx_dbg_info_symbols_command()` |
| **Misc** | `ptime` | Print current time (in ticks) | `bx_dbg_ptime_command()` |
| | `show` | Show various settings | `bx_dbg_show_command()` |
| | `calc expr` | Calculate expression | `bx_dbg_calc_command()` |
| | `cpu n` | Switch to CPU n | `switch_dbg_cpu()` |

Sources: [bochs/bx_debug/debug.h:62-201](), [bochs/bx_debug/dbg_main.cc:212-228](), [bochs/bx_debug/dbg_main.cc:1290-1422]()

## Using the Debugger Effectively

Here are some tips for using the Bochs internal debugger effectively:

1. **Use conditional breakpoints** to stop execution only when specific conditions are met, reducing the need for manual stepping.
2. **Set watchpoints** on critical memory locations to detect when they are modified.
3. **Use the trace feature** to log instructions, registers, or memory accesses for later analysis.
4. **Examine the stack** using `print-stack` to understand the call history.
5. **Use the `where` command** to see a backtrace of function calls.
6. **Load symbol files** to make debugging easier by associating addresses with symbolic names.
7. **Use script files** to automate common debugging tasks.

## Conclusion

The Bochs internal debugger is a powerful tool for debugging code running inside the emulated environment. It provides a wide range of features for examining and controlling the execution of the emulated system, making it easier to diagnose and fix issues in operating systems, boot loaders, and other low-level software.

The debugger is particularly useful for debugging code that runs in privileged modes or interacts directly with hardware, which can be difficult to debug with conventional tools. By providing direct access to the emulated CPU, memory, and devices, the Bochs debugger allows developers to gain deep insights into the behavior of their code.

---

# Page: Logging and Tracing

# Logging and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/.bochsrc](bochs/.bochsrc)
- [bochs/CHANGES](bochs/CHANGES)
- [bochs/PARAM_TREE.txt](bochs/PARAM_TREE.txt)
- [bochs/bochs.h](bochs/bochs.h)
- [bochs/bx_debug/dbg_breakpoints.cc](bochs/bx_debug/dbg_breakpoints.cc)
- [bochs/bx_debug/dbg_main.cc](bochs/bx_debug/dbg_main.cc)
- [bochs/bx_debug/debug.h](bochs/bx_debug/debug.h)
- [bochs/config.cc](bochs/config.cc)
- [bochs/cpu/debugstuff.cc](bochs/cpu/debugstuff.cc)
- [bochs/doc/docbook/user/user.dbk](bochs/doc/docbook/user/user.dbk)
- [bochs/doc/man/bochsrc.5](bochs/doc/man/bochsrc.5)
- [bochs/gui/siminterface.cc](bochs/gui/siminterface.cc)
- [bochs/gui/siminterface.h](bochs/gui/siminterface.h)
- [bochs/gui/textconfig.cc](bochs/gui/textconfig.cc)
- [bochs/logio.cc](bochs/logio.cc)
- [bochs/main.cc](bochs/main.cc)
- [bochs/param_names.h](bochs/param_names.h)

</details>



Bochs provides a comprehensive logging and tracing system that allows users to monitor the emulator's operations, debug issues, and trace execution paths. This document explains how the logging and tracing facilities work in Bochs, how to configure them, and how to use them effectively for debugging and analysis. For information about using the interactive debugger, see [Internal Debugger](#6.1).

## Logging System Architecture

Bochs implements a flexible logging system that allows different components of the emulator to generate log messages with various severity levels, which can then be filtered and directed to appropriate outputs based on user configuration.

Logging System Overview

```mermaid
graph TD
    A["Emulation Components<br>(CPU, Devices, etc.)"] --> |"Generate<br>Log Messages"| B["logfunc_t Instances"]
    B --> |"Forward Messages"| C["iofunctions Class"]
    C --> |"Process Messages"| D{"Log Level<br>Filter"}
    D --> |"Based on Action Setting"| E["File Output"]
    D --> |"Based on Action Setting"| F["Console Output"]
    D --> |"Based on Action Setting"| G["GUI Alert"]
    D --> |"Based on Action Setting"| H["Simulation<br>Termination"]
    
    subgraph "Log Message Sources"
        A
    end
    
    subgraph "Logging Infrastructure"
        B
        C
        D
    end
    
    subgraph "Outputs"
        E
        F
        G
        H
    end
```

### Log Levels and Actions

The Bochs logging system is based on two key concepts:

1. **Log Levels**: Indicate the severity of the message
2. **Log Actions**: Specify what action to take when a message of a particular level is encountered

#### Log Levels

Bochs defines five log levels, in ascending order of severity:

| Level | Description | Typical Use |
|-------|-------------|-------------|
| DEBUG | Detailed debugging information | Low-level details for developers |
| INFO  | Informational messages | Normal operations and status |
| WARN  | Warning messages | Potential issues that don't prevent operation |
| ERROR | Error conditions | Recoverable errors |
| PANIC | Critical errors | Unrecoverable errors that terminate emulation |

The log level names are defined in the `iofunctions::getlevel()` method:

```mermaid
classDiagram
    class iofunctions {
        +getlevel(int i) const
        +getaction(int i) const
        +isaction(const char* val) const
    }
    note for iofunctions "Defines log levels:\nDEBUG, INFO, WARN, ERROR, PANIC"
```

#### Log Actions

For each log level, Bochs can be configured to take one of the following actions:

| Action | Description |
|--------|-------------|
| ignore | Ignore the message entirely |
| report | Record the message in the log file |
| warn   | Display a warning and record in log |
| ask    | Ask the user what to do |
| fatal  | Terminate the emulation |

Sources: [logio.cc:44-76](bochs/logio.cc:44-76)

## Configuring Logging

### Basic Configuration in bochsrc

Logging in Bochs can be configured through entries in the bochsrc configuration file. The most basic configuration involves specifying a log file:

```
log: filename=bochs.log
```

You can also specify a global default log action:

```
log: action=report
```

### Component-Specific Logging Configuration

Bochs allows you to configure logging actions for specific components and log levels. This is done using the `logfn` configuration option in the bochsrc file:

```
# Configure all components' INFO messages to be reported
logfn: info=report

# Configure CPU debug messages to be ignored
logfn: cpu.debug=ignore

# Configure PCI errors to terminate the simulation
logfn: pci.error=fatal
```

The format is `logfn: device[.level]=action` where:
- `device` is a component name like 'cpu', 'pci', 'memory', etc.
- `level` is one of the log levels (debug, info, warn, error, panic)
- `action` is one of the log actions (ignore, report, warn, ask, fatal)

The logfn options are processed in the main configuration system:

```mermaid
flowchart TD
    A["bochsrc file"] --> B["config.cc parse_line_formatted()"]
    B --> C["logfn lists in SIM"]
    C --> D["iofunctions::set_log_action()"]
    D --> E["Component-specific log settings"]
```

### Log Prefix Configuration

You can customize the format of log messages by setting the log prefix:

```
log: prefix=%t%e%d
```

The prefix string can contain special format characters:

| Format | Description |
|--------|-------------|
| %t     | Timestamp |
| %i     | Simulation time in ticks |
| %e     | Event/message type |
| %d     | Device/component name |

The default log prefix is set to `%t%e%d` in the `iofunctions::init()` method.

Sources: [config.cc:581-586](bochs/config.cc:581-586), [logio.cc:94](bochs/logio.cc:94), [bochsrc.5:3010-3070](bochs/doc/man/bochsrc.5:3010-3070)

## Debug Logging Configuration

In addition to the regular logging system, Bochs provides a separate logger for the debugger. This is configured with:

```
debugger_log: debugger.log
```

The debugger log captures interactions with the built-in debugger, including commands and their output. The debugger log is initialized in `bx_dbg_main()` and uses the `debugger_log_filename` parameter.

Logging Configuration Flow

```mermaid
flowchart LR
    subgraph "Configuration Options"
        A["log: filename=bochs.log"]
        B["log: action=report"]
        C["logfn: cpu.debug=report"]
        D["debugger_log: debugger.log"]
    end
    
    subgraph "Logging System"
        E["iofunctions Class"]
        F["Filtering Logic"]
    end
    
    subgraph "Output Files"
        G["bochs.log"]
        H["debugger.log"]
    end
    
    A --> |"Sets"| G
    B --> |"Configures"| F
    C --> |"Configures"| F
    D --> |"Sets"| H
    
    E --> |"Writes To"| G
    E --> F
    F --> |"Determines what<br>gets logged"| G
```

The debugger log is implemented in the `dbg_printf()` function, which writes to both the debugger log file and sends output to the simulator interface:

```mermaid
flowchart TD
    A["dbg_printf()"] --> B["Write to debugger_log file"]
    A --> C["SIM->debug_puts()"]
    C --> D["GUI debugger or console"]
```

Sources: [dbg_main.cc:138-150](bochs/bx_debug/dbg_main.cc:138-150), [dbg_main.cc:242-254](bochs/bx_debug/dbg_main.cc:242-254)

## Runtime Log Control

Bochs allows you to control logging at runtime through the configuration interface:

1. **Runtime Menu**: Press the 'Config' button in the Bochs GUI or use keyboard shortcut
2. **Select Log Options**: Navigate to the log options section
3. **Modify Settings**: Change log actions for specific components and levels

You can also access log control options through the text-based configuration interface:

```
<bochs:5> log
```

followed by commands to configure logging.

The runtime configuration interface is implemented in the `textconfig` plugin, which registers itself with the simulator interface during initialization:

```mermaid
flowchart TD
    A["PLUGIN_ENTRY_FOR_MODULE(textconfig)"] --> B["SIM->register_configuration_interface()"]
    B --> C["text_ci_callback()"]
    C --> D["bx_log_options()"]
    D --> E["Change log settings at runtime"]
```

The runtime log options menu allows you to:
- View current log settings
- Change log actions for specific device/level combinations
- Set default log actions for each level
- Save settings to a configuration file

Sources: [textconfig.cc:97-106](bochs/gui/textconfig.cc:97-106), [textconfig.cc:1112-1113](bochs/gui/textconfig.cc:1112-1113)

## Tracing Facilities

Tracing is a specialized form of logging that follows specific execution paths or events in detail. Bochs provides extensive tracing capabilities for CPU instructions, memory access, and I/O operations.

### CPU Tracing

CPU tracing enables detailed logging of CPU operations, including instruction execution, register changes, and flags. Configure CPU tracing in bochsrc:

```
cpu: trace=on
```

or enable it in the debugger with the `trace on` command.

When CPU tracing is enabled, Bochs generates detailed logs of each instruction executed, showing opcodes, operands, and effects on registers and flags.

The CPU tracing functionality is implemented in the `bx_dbg_trace_command()` function, which sets the `trace` flag in the CPU object:

```mermaid
flowchart TD
    A["trace on command"] --> B["bx_dbg_trace_command(true)"]
    B --> C["BX_CPU(dbg_cpu)->trace = 1"]
    C --> D["CPU logs each instruction"]
```

### Memory Tracing

Memory access tracing logs all memory reads and writes. This is extremely useful for debugging memory-related issues. Enable memory tracing in the debugger:

```
trace-mem on
```

Memory trace output shows the address accessed, the data read or written, and which component performed the access.

The memory tracing is controlled by the `bx_dbg_trace_mem_command()` function, which sets the global `bx_dbg.mem_trace` flag.

### I/O Tracing

I/O tracing logs all port input and output operations, which is useful for debugging device interactions:

```
trace-io on
```

I/O trace output includes the port number, the data transferred, and the direction (in/out).

The I/O tracing is implemented through the `bx_dbg.io_trace` flag, which is checked during I/O operations.

Sources: [dbg_main.cc:95-97](bochs/bx_debug/dbg_main.cc:95-97), [debug.h:66-68](bochs/bx_debug/debug.h:66-68)

## Logging Implementation Details

### Core Classes

The logging system is implemented through several key classes:

1. **iofunctions**: Base class that provides core logging functionality
   - Manages log file handles
   - Implements log filtering based on levels and actions
   - Maintains the list of logging functions

2. **logfunctions**: Provides component-specific logging
   - Each component creates its own logfunctions instance
   - Provides convenience methods like `ldebug()`, `linfo()`, `lwarn()`, `lerror()`, `lpanic()`

3. **logfunc_t**: Represents a component's logging capability
   - Links a component name to the logging system
   - Provides component-specific filtering

The relationship between these classes is shown below:

Logging System Class Diagram

```mermaid
classDiagram
    class iofunctions {
        +FILE* logfd
        +char logfn[BX_PATHNAME_LEN]
        +char logprefix[BX_PATHNAME_LEN]
        +logfunc_t* logfn_list[MAX_LOGFNS]
        +int n_logfn
        +init()
        +init_log(FILE* fs)
        +add_logfn(logfunc_t* fn)
        +remove_logfn(logfunc_t* fn)
        +set_log_action(int level, int action)
        +getlevel(int level) const
        +getaction(int action) const
        +isaction(const char* val) const
        +flush()
    }
    
    class logfunc_t {
        +iofunctions* logio
        +const char* name
        +const char* prefix
        +int onoff[N_LOGLEV]
        +put(const char* name, const char* prefix)
        +ldebug(const char* fmt, ...)
        +linfo(const char* fmt, ...)
        +lwarn(const char* fmt, ...)
        +lerror(const char* fmt, ...)
        +lpanic(const char* fmt, ...)
        +setonoff(int level, int onoff)
    }
    
    class logfunctions {
        +static int default_onoff[N_LOGLEV]
        +static const char* level_name[N_LOGLEV]
        +static void set_default_action(int level, int action)
        +static int get_default_action(int level)
    }
    
    iofunctions "1" -- "0..*" logfunc_t : contains >
    logfunctions --|> iofunctions : extends
```

The logging system is initialized in the `iofunctions::init()` method, which sets up the default log prefix and creates the main log object. Each component in Bochs creates its own `logfunc_t` instance to handle its specific logging needs.

Sources: [logio.cc:37-121](bochs/logio.cc:37-121), [logio.cc:85-99](bochs/logio.cc:85-99)

### Log Message Flow

When a component generates a log message:

1. The component calls a logging method (e.g., `ldebug()`, `linfo()`, `lwarn()`)
2. The method checks if the message should be processed based on the configured action for the component and level
3. If the message is to be processed, it is formatted with the configured prefix
4. The message is written to the log file and/or displayed based on the action
5. For severe levels (PANIC) or certain actions (ASK, FATAL), additional handling occurs

Log Message Processing Flow

```mermaid
flowchart TD
    A["Component calls ldebug()/linfo()/etc."] --> B{"Check if level\nis enabled"}
    B -->|"No"| C["Return (no logging)"]
    B -->|"Yes"| D["Format message with prefix"]
    D --> E["iofunctions::log_msg()"]
    E --> F{"Determine action\nbased on level"}
    F -->|"ignore"| G["Do nothing"]
    F -->|"report"| H["Write to log file"]
    F -->|"warn"| I["Display warning + log"]
    F -->|"ask"| J["Prompt user + log"]
    F -->|"fatal"| K["Terminate simulation"]
```

This flow allows for highly configurable and targeted logging, where users can focus on specific components or issues of interest while ignoring others.

The actual message processing happens in the `logfunc_t` methods like `ldebug()`, which check the component's specific log settings before forwarding to the central logging system:

```
logfunc_t::ldebug() -> check onoff[LOGLEV_DEBUG] -> iofunctions::log_msg()
```

Sources: [logio.cc:150-250](bochs/logio.cc:150-250), [logio.cc:322-346](bochs/logio.cc:322-346)

## Practical Usage Examples

Here are some common logging configurations for specific scenarios:

### Debugging CPU Issues

```
# Enable detailed CPU logging
logfn: cpu.debug=report
logfn: cpu.info=report

# Enable instruction tracing
cpu: trace=on
```

### Troubleshooting Device Problems

```
# Enable detailed logging for a specific device (e.g., keyboard)
logfn: keyboard.debug=report
logfn: keyboard.info=report
logfn: keyboard.error=report

# Also log I/O operations which might help with device communication
logfn: pic.debug=report
```

### Performance Analysis

```
# Log only errors and panics to avoid performance impact from excessive logging
log: action=ignore
logfn: error=report
logfn: panic=ask
```

### Finding Memory Corruption

```
# Enable memory access tracing in the debugger with commands:
# trace-mem on
# Continue execution until corruption is detected
```

Sources: [.bochsrc:3010-3090](bochs/.bochsrc:3010-3090)

## Conclusion

The Bochs logging and tracing system provides powerful capabilities for monitoring, debugging, and analyzing the emulator's behavior. By understanding and properly configuring the various logging options, users can gain valuable insights into the internal workings of the emulated system and efficiently troubleshoot issues.

Whether you're debugging an OS, analyzing performance, or just learning how x86 systems work, Bochs' logging and tracing facilities are essential tools that provide visibility into the emulation process.